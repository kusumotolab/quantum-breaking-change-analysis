#!/usr/bin/env python3
"""Run client code inside a container, and keep a record of every command.

    sandbox.py up      --state-dir S [--name main] --workspace DIR (--spec SANDBOX.json | --image IMAGE)
    sandbox.py exec    --state-dir S [--name main] [--timeout 1800] [--label L] -- <command>
    sandbox.py version --state-dir S [--name main] --dist scikit-learn [--module sklearn]
    sandbox.py status  --state-dir S
    sandbox.py down    --state-dir S [--name main | --all]

Two reasons this exists instead of the agent calling `docker` itself.

Client code never runs on the host: it is other people's code, and installing
or testing it can install packages, write files and open network connections.
`exec` only ever runs inside the container.

And BDUpdater's completion check trusts the report: `repair_report.json` says
which validation commands passed and the validator believes it. Here every
`exec` appends {command, exit code, output hash} to `exec_log.<name>.jsonl`, and
repair_report.py checks the report against that log. A command recorded as
passed that never ran, or whose last run failed, fails validation.

The workspace is mounted at /w. A sandbox spec (--spec, schema in
references/schemas/sandbox.schema.json) describes the rest:

    {"image": "python:3.11-slim",
     "environment": {"PYTHONPATH": "/w"},
     "mounts": [{"source": "/abs/constraints", "target": "/constraints"},
                {"volume": "pip-cache", "target": "/cache"}],
     "memory": "3g"}

A `source` is a host path, mounted read-only unless "read_only": false; a
relative one is read from the spec file's directory, so a spec travels with the
files it mounts. A `volume` is a named docker volume, mounted writable (a
package cache). Without
--spec, --image alone names the container. Files root creates in /w are handed
back to the invoking user after every command so the agent can keep editing
them.

Containers carry `pybdupdater=1` and are never removed by anything that
cannot prove it owns them.
"""
import argparse
import hashlib
import json
import os
import shlex
import subprocess
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pybd_common import sha256, write_json_atomic  # noqa: E402

LABEL = "pybdupdater"
DEFAULT_MEMORY = "3g"      # a cap, so a runaway test cannot take the whole host
TAIL = 8000
WORKSPACE = "/w"
BASE_ENV = {"MPLBACKEND": "Agg", "PIP_DISABLE_PIP_VERSION_CHECK": "1",
            # /w is the client's git tree: no __pycache__ left in it by validation runs
            "PYTHONDONTWRITEBYTECODE": "1"}


def load_spec(path: Path) -> dict:
    """A sandbox spec, checked: an image, string variables, mounts that exist.

    Relative mount sources are resolved against the spec's directory; the
    returned spec carries absolute paths."""
    spec = json.loads(Path(path).read_text())
    if not isinstance(spec, dict) or not isinstance(spec.get("image"), str) or not spec["image"]:
        raise SystemExit(f"{path}: a sandbox spec needs an \"image\"")
    extra = set(spec) - {"image", "environment", "mounts", "memory"}
    if extra:
        raise SystemExit(f"{path}: unknown fields {sorted(extra)}")
    env = spec.get("environment", {})
    if not isinstance(env, dict) or not all(isinstance(k, str) and isinstance(v, str)
                                            for k, v in env.items()):
        raise SystemExit(f"{path}: \"environment\" must map names to strings")
    targets = {WORKSPACE}
    for m in spec.get("mounts", []):
        if not isinstance(m, dict) or ("source" in m) == ("volume" in m) \
                or not str(m.get("target", "")).startswith("/") \
                or set(m) - {"source", "volume", "target", "read_only"}:
            raise SystemExit(f"{path}: a mount is {{source|volume, target, read_only?}}: {m}")
        if m["target"] in targets:
            raise SystemExit(f"{path}: {m['target']} is mounted twice (/w is the workspace)")
        targets.add(m["target"])
        if "source" in m:
            src = Path(m["source"]).expanduser()
            src = src if src.is_absolute() else (Path(path).resolve().parent / src)
            if not src.exists():
                raise SystemExit(f"{path}: mount source does not exist: {m['source']}")
            m["source"] = str(src.resolve())
    return spec


def mounted_hashes(spec: dict) -> dict:
    """{target/relative path: sha256} of every file under the read-only host mounts.

    What a preflight signs and repair_report.py re-checks: an install command that
    reads a constraints file or a wheelhouse must read the same one at the end.
    """
    out = {}
    for m in spec.get("mounts", []):
        if "source" not in m or m.get("read_only") is False:
            continue
        src = Path(m["source"])
        files = [src] if src.is_file() else sorted(p for p in src.rglob("*") if p.is_file())
        for p in files:
            rel = p.relative_to(src).as_posix() if src.is_dir() else ""
            out[(m["target"].rstrip("/") + "/" + rel).rstrip("/")] = sha256(p)
    return out


def docker(args, timeout=120, check=True, **kw):
    proc = subprocess.run(["docker"] + args, capture_output=True, text=True,
                          timeout=timeout, **kw)
    if check and proc.returncode != 0:
        raise SystemExit(f"docker {' '.join(args[:2])} failed: {proc.stderr.strip()[:500]}")
    return proc


def state_file(state_dir: Path, name: str) -> Path:
    return state_dir / "sandboxes" / f"{name}.json"


def log_file(state_dir: Path, name: str) -> Path:
    return state_dir / f"exec_log.{name}.jsonl"


def load_state(state_dir: Path, name: str) -> dict:
    path = state_file(state_dir, name)
    if not path.is_file():
        raise SystemExit(f"no sandbox {name!r} under {state_dir}; run `sandbox.py up` first")
    return json.loads(path.read_text())


def running(cid: str) -> bool:
    proc = docker(["inspect", "-f", "{{.State.Running}}", cid], check=False)
    return proc.returncode == 0 and proc.stdout.strip() == "true"


def next_seq(log: Path) -> int:
    if not log.is_file():
        return 1
    n = 0
    with log.open() as fh:
        for line in fh:
            if line.strip():
                n = max(n, json.loads(line).get("seq", 0))
    return n + 1


def read_log(log: Path):
    if not log.is_file():
        return []
    with log.open() as fh:
        return [json.loads(line) for line in fh if line.strip()]


def up(args) -> None:
    state_dir = Path(args.state_dir).resolve()
    workspace = Path(args.workspace).resolve()
    if not workspace.is_dir():
        raise SystemExit(f"workspace not found: {workspace}")
    spec_path = Path(args.spec).resolve() if args.spec else None
    spec = load_spec(spec_path) if spec_path else {"image": args.image}
    image = spec["image"]
    memory = args.memory or spec.get("memory") or DEFAULT_MEMORY
    path = state_file(state_dir, args.name)
    if path.is_file():
        st = json.loads(path.read_text())
        if running(st["container_id"]):
            print(f"sandbox {args.name!r} already up: {st['container_name']}")
            return
        docker(["rm", "-f", st["container_id"]], check=False)
    if docker(["image", "inspect", image], check=False).returncode != 0:
        raise SystemExit(f"image not found: {image}")
    environment = dict(BASE_ENV, **spec.get("environment", {}))
    mounts = ["-v", f"{workspace}:{WORKSPACE}"]
    for m in spec.get("mounts", []):
        if "volume" in m:
            mounts += ["-v", f"{m['volume']}:{m['target']}" + (":ro" if m.get("read_only") else "")]
        else:
            mounts += ["-v", f"{Path(m['source']).resolve()}:{m['target']}"
                       + ("" if m.get("read_only") is False else ":ro")]
    cname = f"pybd-{args.name}-{uuid.uuid4().hex[:8]}"
    cmd = ["create", "--name", cname,
           "--label", f"{LABEL}=1", "--label", f"{LABEL}.sandbox={args.name}",
           "--label", f"{LABEL}.state={hashlib.sha1(str(state_dir).encode()).hexdigest()[:12]}",
           *mounts, "-w", WORKSPACE, "--memory", memory, "--memory-swap", memory]
    for k, v in environment.items():
        cmd += ["-e", f"{k}={v}"]
    cid = docker(cmd + [image, "sleep", "infinity"]).stdout.strip()
    docker(["start", cid])
    image_id = docker(["image", "inspect", "-f", "{{.Id}}", image]).stdout.strip()
    write_json_atomic(path, {
        "name": args.name, "container_id": cid, "container_name": cname,
        "workspace": str(workspace), "image": image, "image_id": image_id,
        "spec": str(spec_path) if spec_path else None,
        "spec_sha256": sha256(spec_path) if spec_path else None,
        "environment": environment, "mounts": spec.get("mounts", []), "memory": memory,
        "uid": os.getuid(), "gid": os.getgid(), "created": time.time(),
    })
    print(f"sandbox {args.name!r} up: {cname} ({image}), /w = {workspace}")


def run_logged(state_dir: Path, name: str, command: str, timeout: int, label: str,
               env=None, quiet=False, log_as=None) -> dict:
    """Run one command in sandbox `name`; append it to exec_log.<log_as or name>.jsonl.

    `log_as` keeps a tool's own runs (a probe, an extension's checks) out of
    the log repair_report.py reads, so they can never stand in for -- or
    shadow -- a validation run.
    """
    st = load_state(state_dir, name)
    if not running(st["container_id"]):
        raise SystemExit(f"sandbox {name!r} is not running; `sandbox.py up` again")
    inner = f"timeout -k 10 {int(timeout)} bash -c {shlex.quote(command)}"
    cmd = ["exec", "-w", "/w"]
    for k, v in (env or {}).items():
        cmd += ["-e", f"{k}={v}"]
    cmd += [st["container_id"], "bash", "-c", inner + " 2>&1"]
    started = time.time()
    try:
        proc = subprocess.run(["docker"] + cmd, capture_output=True, text=True,
                              timeout=timeout + 60, errors="replace")
        code, output = proc.returncode, proc.stdout + proc.stderr
    except subprocess.TimeoutExpired as exc:
        code, output = 124, (exc.stdout or "") if isinstance(exc.stdout, str) else ""
        output += "\n[sandbox] host-side timeout"
    # hand files root created in the workspace back to the user who edits them
    docker(["exec", st["container_id"], "chown", "-R", f"{st['uid']}:{st['gid']}", "/w"],
           check=False, timeout=600)
    log = log_file(state_dir, log_as or name)
    seq = next_seq(log)
    out_dir = state_dir / "exec_outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{log_as or name}-{seq:04d}.txt"
    out_path.write_text(output, encoding="utf-8")
    entry = {
        "seq": seq, "time": started, "duration": round(time.time() - started, 2),
        "sandbox": name, "image": st["image"], "label": label, "command": command,
        "exit_code": code, "output_file": str(out_path),
        "output_sha256": hashlib.sha256(output.encode("utf-8", "replace")).hexdigest(),
        "output_tail": output[-TAIL:],
    }
    with log.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    if not quiet:
        sys.stdout.write(output if len(output) <= 4 * TAIL else
                         output[:TAIL] + f"\n[... {len(output) - 2 * TAIL} chars, full output in {out_path} ...]\n"
                         + output[-TAIL:])
        print(f"\n[sandbox] seq={seq} exit={code} ({entry['duration']}s)")
    return entry


def exec_(args) -> None:
    command = " ".join(args.command) if len(args.command) > 1 else (args.command[0] if args.command else "")
    if not command.strip():
        raise SystemExit("no command given (use: sandbox.py exec ... -- <command>)")
    entry = run_logged(Path(args.state_dir).resolve(), args.name, command, args.timeout, args.label)
    sys.exit(entry["exit_code"])


PROBE = r"""
import importlib, json, os, re, sys
out = {"dist": DIST, "python": sys.version.split()[0]}
def _norm(n):
    return re.sub(r"[-_.]+", "-", n).lower()
def _version(dist):
    try:
        import importlib.metadata as md            # 3.8+
    except ImportError:
        md = None
    if md is not None:
        try:
            return md.version(dist)
        except md.PackageNotFoundError:
            return None
    # 3.7: read the installed metadata directly; the venv need not have setuptools
    for base in sys.path:
        if not os.path.isdir(base):
            continue
        for entry in os.listdir(base):
            stem, ext = os.path.splitext(entry)
            if ext not in (".dist-info", ".egg-info") or "-" not in stem:
                continue
            name, ver = stem.rsplit("-", 1) if ext == ".dist-info" else stem.split("-")[:2]
            if _norm(name) == _norm(dist):
                return ver
    return None
out["version"] = _version(DIST)
try:
    m = importlib.import_module(MODULE)
    out["module_file"] = getattr(m, "__file__", None)
    out["module_version"] = getattr(m, "__version__", None)
except Exception as exc:
    out["import_error"] = "%s: %s" % (type(exc).__name__, exc)
print("PYBD_VERSION_PROBE " + json.dumps(out))
"""


def version(args) -> None:
    module = args.module or args.dist.replace("-", "_")
    code = f"DIST={args.dist!r}\nMODULE={module!r}\n" + PROBE
    entry = run_logged(Path(args.state_dir).resolve(), args.name,
                       f"python -c {shlex.quote(code)}", 300, "version-probe", quiet=True)
    probe = None
    for line in entry["output_tail"].splitlines():
        if line.startswith("PYBD_VERSION_PROBE "):
            probe = json.loads(line[len("PYBD_VERSION_PROBE "):])
    if probe is None:
        print(entry["output_tail"])
        raise SystemExit("version probe printed nothing")
    # record the parsed result beside the raw entry, for repair_report.py
    log = log_file(Path(args.state_dir).resolve(), args.name)
    with log.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"seq": next_seq(log), "time": time.time(), "sandbox": args.name,
                             "label": "version-result", "of_seq": entry["seq"],
                             "probe": probe}) + "\n")
    print(json.dumps(probe, indent=2))


def live_states(state_dir: Path):
    """State files of sandboxes not yet taken down (a removed one is <name>.removed.json)."""
    return sorted(p for p in (state_dir / "sandboxes").glob("*.json")
                  if not p.name.endswith(".removed.json"))


def status(args) -> None:
    state_dir = Path(args.state_dir).resolve()
    for path in live_states(state_dir):
        st = json.loads(path.read_text())
        print(f"{st['name']}: {st['container_name']} {st['image']} "
              f"{'running' if running(st['container_id']) else 'stopped'}  /w={st['workspace']}")


def down(args) -> None:
    state_dir = Path(args.state_dir).resolve()
    names = [p.stem for p in live_states(state_dir)] if args.all else [args.name]
    for name in names:
        path = state_file(state_dir, name)
        if not path.is_file():
            continue
        st = json.loads(path.read_text())
        docker(["rm", "-f", st["container_id"]], check=False)
        st["removed"] = time.time()
        path.with_suffix(".removed.json").write_text(json.dumps(st, indent=2))
        path.unlink()
        print(f"sandbox {name!r} removed")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("up", "exec", "version", "status", "down"):
        p = sub.add_parser(name)
        p.add_argument("--state-dir", required=True, help="the Stage-2 output directory")
        if name != "status":
            p.add_argument("--name", default="main")
    p = sub.choices["up"]
    p.add_argument("--workspace", required=True)
    how = p.add_mutually_exclusive_group(required=True)
    how.add_argument("--spec", help="a sandbox spec: image, environment, mounts, memory")
    how.add_argument("--image", help="an image alone, with no extra environment or mounts")
    p.add_argument("--memory", help=f"default: the spec's, else {DEFAULT_MEMORY}")
    p = sub.choices["exec"]
    p.add_argument("--timeout", type=int, default=1800)
    p.add_argument("--label", default="")
    p.add_argument("command", nargs=argparse.REMAINDER)
    p = sub.choices["version"]
    p.add_argument("--dist", required=True)
    p.add_argument("--module")
    sub.choices["down"].add_argument("--all", action="store_true")
    args = ap.parse_args()
    if getattr(args, "command", None) and args.command and args.command[0] == "--":
        args.command = args.command[1:]
    {"up": up, "exec": exec_, "version": version, "status": status, "down": down}[args.cmd](args)


if __name__ == "__main__":
    main()
