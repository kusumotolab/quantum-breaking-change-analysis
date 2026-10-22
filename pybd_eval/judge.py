"""The independent final judge for RQ3. No repair agent can see or call this.

`reproduce` re-establishes, in this harness's own sandbox, the three facts the
benchmark records for a subject:

    (1) before/ @ old version   runs
    (2) before/ @ new version   breaks (a silent subject: runs, and prints
                                something else)
    (3) after/  @ new version   runs -- the developer's own fix

Every side is built the benchmark's way (benchmark.py reads RUN.md): a fresh
venv, the side's lock with --no-deps, the project as the benchmark installed
it, the same PYTHONPATH, the same commands. A task whose facts do not reproduce
here cannot be scored here, whatever the benchmark says; this is the harness
check the RQ3 guide asks for before any agent is run.

`run_side` also reruns a finished run's validation commands on its migrated code in the
same kind of sandbox (scripts/rq3/run_migrated.py), which decides whether the run succeeded
(as BDUpdater decided it, Xia et al., FSE 2026, §5.2). The old per-run scorer (dropped on 2026-10-14) is in
the git history.
"""
import json
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import BENCH, JUDGE_WORK as WORK, REFERENCE, ROOT, RUNS_BASE, TASKS, TOOL, benchmark, inputs
from . import client_tests as ct
from .archive import ARCHIVE
from pybd_common import load_json, write_json_atomic
from sandbox import run_logged

SANDBOX = TOOL / "scripts" / "sandbox.py"
INPUT = ROOT / "data" / "rq3" / "input"
SIDES = ("before_old", "before_new", "after_new")
PYTEST_SUMMARY = re.compile(r"=+ (.*?(?:passed|failed|error|skipped|xfailed|xpassed).*?) in [\d.]+s")
PYTEST_TAIL = re.compile(r"^(\d+ (?:passed|failed|errors?|skipped|xfailed|xpassed).*?) in [\d.]+s", re.M)
PYTEST_COUNT = re.compile(r"(\d+) (passed|failed|errors?|skipped|xfailed|xpassed)")


def copy_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, symlinks=True, ignore=shutil.ignore_patterns(".git"))


def sandbox_up(state: Path, name: str, workspace: Path, spec: Path) -> None:
    proc = subprocess.run([sys.executable, str(SANDBOX), "up", "--state-dir", str(state), "--name", name,
                           "--workspace", str(workspace), "--spec", str(spec)],
                          capture_output=True, text=True)
    if proc.returncode:
        raise SystemExit(f"sandbox up failed: {proc.stdout}{proc.stderr}")


def sandbox_down(state: Path, name: str) -> None:
    subprocess.run([sys.executable, str(SANDBOX), "down", "--state-dir", str(state), "--name", name],
                   capture_output=True, text=True)


def version_probe(state: Path, name: str, dist: str, module: str) -> dict:
    proc = subprocess.run([sys.executable, str(SANDBOX), "version", "--state-dir", str(state),
                           "--name", name, "--dist", dist, "--module", module],
                          capture_output=True, text=True)
    try:
        return json.loads(proc.stdout[proc.stdout.index("{"):])
    except ValueError:
        return {"error": proc.stdout[-500:] + proc.stderr[-500:]}


def pytest_summary(text: str):
    # `pytest -q` ends with a bare "3 passed in 0.1s"; without -q it is framed in ='s
    found = PYTEST_SUMMARY.findall(text) or PYTEST_TAIL.findall(text)
    if not found:
        return None
    counts = {}
    for n, what in PYTEST_COUNT.findall(found[-1]):
        counts[what.rstrip("s") if what.startswith("error") else what] = int(n)
    return counts


def plan(task: dict, side: str, client_tests: bool = True) -> dict:
    """One judge side, as the benchmark ships it: tree, lock, installs, commands; then the
    commands the task adds (the client's selected tests or its program, client_tests.py),
    as the agent gets them."""
    d = BENCH / "subjects" / task["task_id"]
    s = benchmark.side(d, side)
    installs, commands = benchmark.install_commands(s, "new"), list(s["commands"])
    added = task.get("client_tests") if client_tests else None
    if added:
        installs += ct.installs(s, task["task_id"])
        commands += added["commands"]
    return {"side": side, "tree": d / ("after" if side == "after_new" else "before"),
            # each judge sandbox holds one environment, mounted as the new one
            "sandbox": {"lock": s["lock"], "python": s["python"], "environment": s["environment"]},
            "installs": installs, "commands": commands, "benchmark_commands": len(s["commands"]),
            "probe_dist": task["package_name"] if side == "before_old" else task["probe_dist"]}


def check_fresh(task: dict) -> None:
    """The task file an agent was given must still be the benchmark's procedure."""
    p = plan(task, "before_new")
    if (p["installs"] != task["install_commands"] or p["commands"] != task["validation_commands"]
            or task.get("client_tests") != ct.task_field(task["task_id"])):
        raise SystemExit(f"tasks/{task['task_id']}.json differs from the benchmark's RUN.md or from "
                         "data/rq3/client_tests/; the subject or the test selection changed after the "
                         "task was made (rerun scripts/rq3/make_tasks.py, and do not score runs made from the old task)")


def run_side(task: dict, label: str, p: dict, source: Path = None, extra=(), timeout: int = 3600) -> dict:
    """Fresh copy, fresh sandbox, the side's environment, the commands."""
    work = WORK / task["task_id"] / label
    ws = work / "workspace"
    copy_tree(source or p["tree"], ws)
    spec = inputs.write_sandbox(work / "env", p["sandbox"])
    state = work / "state"
    if state.exists():
        shutil.rmtree(state)
    name = "judge"
    sandbox_up(state, name, ws, spec)
    out = {"label": label, "side": p["side"], "started": time.time(), "installs": [], "runs": []}
    try:
        for command in list(p["installs"]) + list(extra):
            e = run_logged(state, name, command, timeout, "judge-install", quiet=True)
            out["installs"].append({"command": command, "exit_code": e["exit_code"],
                                    "tail": e["output_tail"][-1500:]})
            if e["exit_code"] != 0:
                out["status"] = "install_failed"
                return out
        out["version"] = version_probe(state, name, p["probe_dist"], task["import_roots"][0])
        for command in p["commands"]:
            e = run_logged(state, name, command, timeout, "judge-validate", quiet=True)
            text = Path(e["output_file"]).read_text(errors="replace")
            out["runs"].append({"command": command, "exit_code": e["exit_code"],
                                "pytest": pytest_summary(text), "output_file": e["output_file"],
                                "tail": text[-3000:]})
        out["status"] = "ran" if all(r["exit_code"] == 0 for r in out["runs"]) else "failed"
        return out
    finally:
        out["seconds"] = round(time.time() - out["started"])
        sandbox_down(state, name)


def run_code(task_id: str, model: str, run: str) -> Path:
    """The run's migrated code: its workspace, or the input with its patch.diff applied."""
    record = load_json(ARCHIVE / model / run / "run.json")
    ws = RUNS_BASE / model / run / record["workspace"]
    if ws.is_dir():
        return ws
    rebuilt = WORK / task_id / "rebuilt" / model / run
    if rebuilt.exists():
        shutil.rmtree(rebuilt)
    shutil.copytree(INPUT / task_id / "client", rebuilt)
    patch = ARCHIVE / model / run / "outputs" / "patch.diff"
    # its own repository, or git apply works from this one's root and skips every path;
    # --ignore-whitespace: some inputs have CRLF lines (15's setup.py) that the patch gives as LF
    subprocess.run(["git", "init", "-q"], cwd=rebuilt, check=True)
    subprocess.run(["git", "apply", "--binary", "--ignore-whitespace", "--whitespace=nowarn", str(patch)], cwd=rebuilt, check=True)
    return rebuilt


def probe(task: dict, side: str, commands, label: str) -> dict:
    """Commands of the judge's own (not the task's) on one side of a task, in a fresh container:

        orig            the client before the migration (subjects/<task>/before) in the old environment
        broken          the same code in the new one
        dev             the developer's migration (subjects/<task>/after) in the new one
        <model>/<run>   that run's migrated code in the new one, with the installs the agent declared
    """
    extra = []
    if side == "orig":
        p, src = plan(task, "before_old"), BENCH / "subjects" / task["task_id"] / "before"
    elif side == "broken":
        p, src = plan(task, "before_new"), BENCH / "subjects" / task["task_id"] / "before"
    elif side == "dev":
        p, src = plan(task, "after_new"), BENCH / "subjects" / task["task_id"] / "after"
    else:
        model, run = side.split("/")
        p, src = plan(task, "before_new"), run_code(task["task_id"], model, run)
        record = load_json(ARCHIVE / model / run / "run.json")
        report = ARCHIVE / model / run / record["stage2_dir"] / "repair_report.json"
        if report.is_file():
            extra = load_json(report).get("extra_install_commands") or []
    p["commands"] = list(commands)
    return run_side(task, f"{label}-{side.replace('/', '-')}", p, source=src, extra=extra)


def output(run: dict) -> str:
    try:
        return Path(run["output_file"]).read_text(errors="replace")
    except OSError:
        return run.get("tail", "")


NUM = re.compile(r"(?<![A-Za-z_0-9.])[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?(?![A-Za-z_0-9])")
# Lines whose numbers are about the run, not the answer.
NOISE = re.compile(r"(?i)\b(time|elapsed|duration|runtime|seconds?|secs?|ms|took|"
                   r"memory|mem|pid|port|version|warning|deprecat|0x[0-9a-f]+|"
                   r"passed in|platform|python \d|rootdir|cachedir|plugins)\b")
VERSIONISH = re.compile(r"\b\d+\.\d+\.\d+\b")


def stdout_fields(text: str) -> dict:
    """-> {field key: [values]} for one run's output.

    A line becomes a template with every number replaced by '#'; each number is
    a field keyed by (template, occurrence of that template, position). Two runs
    of one program produce the same templates and different numbers, so this
    handles labelled scalars, tables and printed arrays with no per-client regex.
    """
    seen, out = {}, {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or NOISE.search(line) or VERSIONISH.search(line):
            continue
        nums = NUM.findall(line)
        if not nums or len(nums) > 64:
            continue
        template = NUM.sub("#", line)[:160]
        if not re.search(r"[A-Za-z\[\]{}()=:]", template) and len(nums) == 1:
            template = "#"            # a bare number on its own line
        occ = seen.get(template, 0)
        seen[template] = occ + 1
        for pos, n in enumerate(nums):
            try:
                out[f"{template} @{occ}.{pos}"] = [float(n)]
            except ValueError:
                continue
    return out


def numbers_differ(a: dict, b: dict):
    """-> the first printed number that differs between two runs of one command, or None."""
    fa, fb = stdout_fields(output(a)), stdout_fields(output(b))
    for key in sorted(set(fa) | set(fb)):
        if fa.get(key) != fb.get(key):
            return {"field": key, "a": fa.get(key), "b": fb.get(key)}
    return None


def reproduce_one(task_id: str) -> dict:
    task = load_json(TASKS / f"{task_id}.json")
    check_fresh(task)
    subject = load_json(BENCH / "subjects" / task_id / "subject.json")
    sides = {s: run_side(task, s, plan(task, s)) for s in SIDES}
    silent = subject.get("verdict") == "task_silent"
    old, new = sides["before_old"], sides["before_new"]
    # (2) is the benchmark's fact, read from its own commands; the client's tests come after them
    n = len(subject.get("entries") or [])
    if silent:
        diffs = [numbers_differ(a, b) for a, b in zip(old["runs"][:n], new["runs"][:n])]
        fact2 = all(r["exit_code"] == 0 for r in new["runs"][:n]) and any(diffs)
    else:
        diffs = None
        fact2 = bool(new["runs"][:n]) and all(r["exit_code"] != 0 for r in new["runs"][:n])
    facts = {"1_before_runs_on_old": old["status"] == "ran",
             "2_before_breaks_on_new": fact2,
             "3_after_runs_on_new": sides["after_new"]["status"] == "ran"}
    # does each break look like the one the benchmark recorded?
    recorded = []
    for e, r in zip(subject.get("entries", []), new["runs"]):
        want = e.get("before_new", "")
        # the error message, without the note in brackets that follows it (a path in brackets stays)
        msg = re.split(r" \((?!/)", want[len("fails: "):], maxsplit=1)[0].strip() if want.startswith("fails: ") else None
        recorded.append({"entry": e.get("path") or e.get("mode"), "benchmark": want[:300],
                         "same_error": (msg[:80] in output(r)) if msg else None})
    record = {"task_id": task_id, "name": task["name"], "kind": subject.get("kind"),
              "verdict": subject.get("verdict"), "benchmark_break": subject.get("break"),
              "facts": facts, "reproduced": all(facts.values()), "silent_diffs": diffs,
              "breaks_as_recorded": recorded, "sides": sides,
              # the commands added after the benchmark's (client_tests.py): exit code, pytest counts
              "added_commands": {k: [(r["exit_code"], r["pytest"]) for r in v["runs"][n:]]
                                 for k, v in sides.items() if len(v["runs"]) > n} or None,
              "judged": time.strftime("%Y-%m-%dT%H:%M:%S")}
    write_json_atomic(REFERENCE / f"{task_id}.json", record)
    return record


def reproduce(ids=None, jobs: int = 1) -> None:
    ids = ids or sorted(p.stem for p in TASKS.glob("[0-9]*.json"))
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for rec in pool.map(reproduce_one, ids):
            f = rec["facts"]
            same = [b["same_error"] for b in rec["breaks_as_recorded"] if b["same_error"] is not None]
            print(f"{'OK' if rec['reproduced'] else 'NG'} {rec['task_id']} {rec['name'][:40]:40s} "
                  f"(1) {f['1_before_runs_on_old']} (2) {f['2_before_breaks_on_new']} "
                  f"(3) {f['3_after_runs_on_new']}  "
                  + " | ".join(f"{k}={v['status']}" for k, v in rec["sides"].items())
                  + (f"  same error {sum(same)}/{len(same)}" if same else ""), flush=True)
