#!/usr/bin/env python3
"""Initialize or validate the per-BC Stage-2 repair ledger (Python port).

    repair_report.py init --handoff handoff.json --preflight preflight.json \
        --locate-run locate-run.json [--supplemental-run supplemental-run.json] \
        --state-dir STAGE2_DIR --out repair_report.json
    repair_report.py validate repair_report.json [--allow-unverified]

Kept from BDUpdater: every BC gets a final disposition, the ledger is
hash-bound to the handoff, preflight and locator runs it was built from, and
`manual` / `blocked` / `pending` mean the stage is not finished.

`validate` re-checks how the report's inputs fit together, as BDUpdater's
does -- the preflight passed for this handoff, the locate run is the passed,
complete-or-supplemented run of this pattern file over this target, the
supplemental run covered every file the locate run could not read -- because the
report is a file the agent can edit.

Added, because a self-report is not a measurement:

  * every validation command recorded as passed must be in the sandbox's
    exec log with exit 0, must be the latest run of that command, and must
    have run after the last install -- declared or not (any pip/uv/conda/poetry
    install the log shows);
  * the log is the sandbox's the preflight checked: the same image, spec and
    workspace;
  * the installed distribution, probed in the sandbox after the last install,
    must be the handoff's new version;
  * the sandbox spec, and every file under its read-only mounts, must be the
    ones the preflight signed;
  * no client source file may have changed after validation started;
  * files a BC claims to have changed must actually differ from the original
    commit.

The validator does not re-run anything. It checks that what the report says
happened is what the log says happened.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from handoff import validate_handoff  # noqa: E402
from manifests import admits, declarations, manifest_files, same_version  # noqa: E402
from pybd_common import load_json, resolve_artifact, sha256, write_json_atomic  # noqa: E402
from sandbox import load_spec, log_file, mounted_hashes, read_log  # noqa: E402

FINAL = {"repaired", "unaffected", "not_found", "environment_checked"}
INCOMPLETE = {"manual", "blocked"}
SLACK = 1.0      # seconds of mtime granularity
REPORT_FIELDS = ("schema_version", "handoff", "handoff_sha256", "bc_list_sha256",
                 "pattern_file_sha256", "preflight", "preflight_sha256", "locate_run",
                 "locate_run_sha256", "supplemental_run", "supplemental_run_sha256",
                 "locations_sha256", "target_client_dir", "package_name", "new_version",
                 "state_dir", "entries", "extra_install_commands", "validation")
# a command that changes the environment, declared or not
INSTALL_RE = re.compile(r"\b(pip|pip3|uv|conda|mamba|micromamba|poetry|pipenv|pdm)\b.*"
                        r"\b(install|uninstall|add|remove|sync|lock|update|upgrade)\b")


def norm(command) -> str:
    """Commands are compared exactly, as written (BDUpdater does): under shlex,
    `'*.py'` and `*.py` would compare equal and run differently."""
    return command.strip() if isinstance(command, str) else repr(command)


def git_changed(target: Path, original: str, baseline_untracked=()):
    def run(*a):
        return subprocess.run(["git", "-C", str(target), *a], capture_output=True,
                              text=True).stdout.splitlines()
    changed = set(run("diff", "--name-only", original))
    changed |= set(run("ls-files", "--others", "--exclude-standard")) - set(baseline_untracked)
    return {c for c in changed if c}


def check_inputs(summary, handoff_path: Path, preflight_path: Path, preflight: dict,
                 locate_path: Path, locate: dict, sup_path, sup) -> None:
    """How the report's inputs fit together; init and validate both run it.
    Raises SystemExit naming the first problem."""
    def no(msg):
        raise SystemExit(f"inputs do not fit together: {msg}")
    if preflight.get("status") != "passed" or preflight.get("handoff_sha256") != sha256(handoff_path):
        no("preflight is not passed for this handoff")
    if locate.get("status") != "passed" or locate.get("backend") != "pylocate":
        no("the pylocate baseline run is not passed")
    if locate.get("pattern_file_sha256") != summary["pattern_file_sha256"]:
        no("locate run used a different pattern file than the handoff")
    if sorted(locate.get("import_roots") or []) != sorted(summary["import_roots"]):
        no(f"locate run searched for {locate.get('import_roots')}, the handoff names "
           f"{summary['import_roots']}")
    target = Path(preflight["target_client_dir"]).resolve()
    if Path(locate["target_dir"]).resolve() != target:
        no("locate run target differs from the preflight target")
    locations = Path(locate["locations_file"])
    if not locations.is_file() or sha256(locations) != locate.get("locations_file_sha256"):
        no("locations file changed after the locate run")
    required = locate.get("supplemental_required") or locate.get("complete") is False
    if required and sup is None:
        no("the locate run could not read every file; a supplemental grep_locate.py run is "
           "required (--supplemental-run)")
    if sup is None:
        return
    if sup.get("status") != "passed" or sup.get("backend") != "grep":
        no("supplemental run is not passed")
    if sup.get("locate_run_sha256") != sha256(locate_path):
        no("supplemental run supplements a different locate run")
    if Path(sup.get("target_dir", "")).resolve() != target:
        no("supplemental run target differs from the preflight target")
    if sup.get("pattern_file_sha256") != summary["pattern_file_sha256"]:
        no("supplemental run used a different pattern file than the handoff")
    sup_locations = Path(sup.get("locations_file", ""))
    if not sup_locations.is_file() or sha256(sup_locations) != sup.get("locations_file_sha256"):
        no("supplemental locations changed after the supplemental run")
    if required:
        needed = {u["file"] for u in locate.get("unparsed_files", [])}
        needed |= set(locate.get("star_import_files", [])) | set(locate.get("unsupported_sources", []))
        missing = sorted(needed - set(sup.get("files_scanned") or []))
        if missing or sup.get("skipped_patterns"):
            no(f"the supplemental run did not cover what the locate run could not read "
               f"(unscanned: {missing[:5]}, skipped patterns: {len(sup.get('skipped_patterns') or [])}); "
               "run grep_locate.py with --scope incomplete")


def initialize(args) -> None:
    handoff_path = Path(args.handoff).resolve()
    preflight_path = Path(args.preflight).resolve()
    locate_path = Path(args.locate_run).resolve()
    try:
        summary = validate_handoff(handoff_path)
    except ValueError as exc:
        raise SystemExit(f"handoff validation failed: {exc}") from exc
    preflight, locate = load_json(preflight_path), load_json(locate_path)
    supplemental_path = Path(args.supplemental_run).resolve() if args.supplemental_run else None
    sup = load_json(supplemental_path) if supplemental_path else None
    check_inputs(summary, handoff_path, preflight_path, preflight, locate_path, locate,
                 supplemental_path, sup)
    locations_path = Path(locate["locations_file"])
    hit_counts = {}
    for loc in load_json(locations_path):
        hit_counts[loc["pattern_id"]] = hit_counts.get(loc["pattern_id"], 0) + 1
    if sup is not None:
        for loc in load_json(Path(sup["locations_file"])):
            hit_counts[loc["pattern_id"]] = hit_counts.get(loc["pattern_id"], 0) + 1

    bc_list = load_json(Path(summary["bc_list"]))
    report = {
        "schema_version": "py-1",
        "handoff": str(handoff_path), "handoff_sha256": sha256(handoff_path),
        "bc_list_sha256": summary["bc_list_sha256"],
        "pattern_file_sha256": summary["pattern_file_sha256"],
        "preflight": str(preflight_path), "preflight_sha256": sha256(preflight_path),
        "locate_run": str(locate_path), "locate_run_sha256": sha256(locate_path),
        "supplemental_run": str(supplemental_path) if supplemental_path else None,
        "supplemental_run_sha256": sha256(supplemental_path) if supplemental_path else None,
        "locations_sha256": locate["locations_file_sha256"],
        "target_client_dir": preflight["target_client_dir"],
        "package_name": summary["package_name"],
        "new_version": summary["new_version"],
        "state_dir": str(Path(args.state_dir).resolve()),
        "entries": [{"bc_id": bc["Id"], "status": "pending",
                     "hit_count": hit_counts.get(bc["Id"], 0), "changed_files": [],
                     "evidence": [], "notes": ""} for bc in bc_list["breaking_changes"]],
        "extra_install_commands": [],
        "validation": {"overall": "pending", "commands": []},
    }
    write_json_atomic(Path(args.out), report)
    print(f"Wrote repair report template to {args.out} ({len(report['entries'])} BCs)")


def fail(msg):
    raise SystemExit(f"repair report invalid: {msg}")


def validate(args) -> None:
    report = load_json(Path(args.report))
    if not isinstance(report, dict) or report.get("schema_version") != "py-1":
        fail("schema_version must be py-1")
    missing = [f for f in REPORT_FIELDS if f not in report]
    if missing:
        fail(f"missing fields: {missing}")
    for path_field, hash_field in (("handoff", "handoff_sha256"), ("preflight", "preflight_sha256"),
                                   ("locate_run", "locate_run_sha256")):
        p = Path(report.get(path_field, ""))
        if not p.is_file() or sha256(p) != report.get(hash_field):
            fail(f"{path_field} artifact missing or changed: {p}")
    if report.get("supplemental_run"):
        p = Path(report["supplemental_run"])
        if not p.is_file() or sha256(p) != report.get("supplemental_run_sha256"):
            fail("supplemental run artifact missing or changed")
    try:
        summary = validate_handoff(Path(report["handoff"]))
    except ValueError as exc:
        fail(f"handoff: {exc}")
    if (report["bc_list_sha256"], report["pattern_file_sha256"]) != (
            summary["bc_list_sha256"], summary["pattern_file_sha256"]):
        fail("BC list / pattern file hash differs from the handoff")
    preflight = load_json(Path(report["preflight"]))
    locate = load_json(Path(report["locate_run"]))
    sup_path = Path(report["supplemental_run"]) if report.get("supplemental_run") else None
    check_inputs(summary, Path(report["handoff"]), Path(report["preflight"]), preflight,
                 Path(report["locate_run"]), locate, sup_path,
                 load_json(sup_path) if sup_path else None)
    if report.get("locations_sha256") != locate.get("locations_file_sha256"):
        fail("locations hash differs from the locate run's")
    for field in ("target_client_dir", "package_name", "new_version"):
        if preflight.get(field) != report.get(field):
            fail(f"{field} differs from the preflight")
    target = Path(report["target_client_dir"])
    if preflight.get("sandbox_spec"):
        spec_path = Path(preflight["sandbox_spec"])
        if not spec_path.is_file() or sha256(spec_path) != preflight.get("sandbox_spec_sha256"):
            fail("the sandbox spec changed after the preflight")
        if mounted_hashes(load_spec(spec_path)) != preflight.get("mounted_sha256"):
            fail("a file under the sandbox's read-only mounts changed after the preflight")

    # -- dispositions -----------------------------------------------------
    expected = {bc["Id"] for bc in load_json(Path(summary["bc_list"]))["breaking_changes"]}
    changed = git_changed(target, preflight["original_commit"], preflight.get("untracked_at_baseline", ()))
    if not isinstance(report["entries"], list) or not report["entries"]:
        fail("entries must be a non-empty list")
    seen, pending, incomplete = set(), [], []
    claimed = set()
    for e in report.get("entries", []):
        if not isinstance(e, dict):
            fail("every entry must be an object")
        bc_id, status = e.get("bc_id"), e.get("status")
        if isinstance(bc_id, bool) or not isinstance(bc_id, int):
            fail(f"bc_id must be an integer: {bc_id!r}")
        if not isinstance(e.get("notes", ""), str):
            fail(f"notes of BC {bc_id} must be a string")
        if bc_id in seen:
            fail(f"duplicate bc_id {bc_id}")
        seen.add(bc_id)
        if status == "pending":
            pending.append(bc_id)
        elif status in INCOMPLETE:
            incomplete.append(bc_id)
        elif status not in FINAL:
            fail(f"invalid status {status!r} for BC {bc_id}")
        for f in ("changed_files", "evidence"):
            if not isinstance(e.get(f), list) or not all(isinstance(x, str) for x in e[f]):
                fail(f"{f} of BC {bc_id} must be a list of strings")
        if status == "repaired" and not e["changed_files"]:
            fail(f"BC {bc_id} is 'repaired' but lists no changed file")
        for f in e["changed_files"]:
            if f not in changed:
                fail(f"BC {bc_id} claims {f} changed, but it does not differ from the original commit")
            claimed.add(f)
    if seen != expected:
        fail(f"BC ids differ from the handoff: expected {sorted(expected)}, got {sorted(seen)}")
    if pending:
        fail(f"BCs still pending: {pending}")
    if incomplete:
        fail(f"BCs left manual/blocked: {incomplete}")

    # -- validation against the sandbox log ---------------------------------
    state_dir = Path(report["state_dir"])
    log = read_log(log_file(state_dir, "main"))
    runs = [x for x in log if "command" in x]
    # the log is the sandbox the preflight checked
    states = [state_dir / "sandboxes" / n for n in ("main.json", "main.removed.json")]
    state = next((json.loads(p.read_text()) for p in states if p.is_file()), None)
    if state is None:
        fail(f"no sandbox state for `main` under {state_dir}")
    if Path(state.get("workspace", "")).resolve() != target.resolve():
        fail("the sandbox ran a different workspace than the preflight's target")
    if state.get("image") != preflight.get("image"):
        fail(f"the sandbox ran {state.get('image')}, the preflight checked {preflight.get('image')}")
    if preflight.get("sandbox_spec_sha256") and state.get("spec_sha256") != preflight["sandbox_spec_sha256"]:
        fail("the sandbox was started from a different spec than the preflight signed")
    if any(x.get("image") != preflight.get("image") for x in runs):
        fail("the exec log holds runs in another image")

    def latest(command):
        mine = [x for x in runs if norm(x["command"]) == norm(command)]
        return mine[-1] if mine else None

    installs = preflight["install_commands"] + list(report.get("extra_install_commands") or [])
    last_install = 0
    for command in installs:
        entry = latest(command)
        if entry is None:
            fail(f"install command never ran in the sandbox: {command}")
        if entry["exit_code"] != 0:
            fail(f"latest run of install command failed (seq {entry['seq']}): {command}")
        last_install = max(last_install, entry["seq"])
    # an install nobody declared still changes what validation ran against
    for x in runs:
        if INSTALL_RE.search(x["command"]) and x.get("label") != "version-probe":
            last_install = max(last_install, x["seq"])

    validation = report.get("validation") or {}
    overall = validation.get("overall")
    if overall not in ("passed", "unverified", "failed"):
        fail("validation.overall must be passed, unverified or failed")
    if overall == "failed":
        fail("validation failed; do not report completion")
    if overall == "unverified" and not args.allow_unverified:
        fail("validation is unverified; rerun with --allow-unverified only when it is "
             "genuinely impossible, and say so")
    commands = validation.get("commands") or []
    if not isinstance(commands, list):
        fail("validation.commands must be a list")
    for c in commands:
        if (not isinstance(c, dict) or not isinstance(c.get("command"), str)
                or c.get("status") not in ("passed", "failed", "unverified")):
            fail(f"malformed validation record: {c!r}"[:200])
        if c.get("exec_seq") is not None and (isinstance(c["exec_seq"], bool) or not isinstance(c["exec_seq"], int)):
            fail(f"exec_seq must be an integer: {c!r}"[:200])
        if c["status"] == "failed":
            fail(f"{c['command']!r} is recorded as failed; do not report completion")
    first_validation_time = None
    if overall == "passed":
        if [norm(c.get("command", "")) for c in commands] != [norm(c) for c in preflight["validation_commands"]]:
            fail("validation commands differ from the preflight declaration")
        for c in commands:
            entry = next((x for x in runs if x["seq"] == c.get("exec_seq")), None)
            if entry is None or norm(entry["command"]) != norm(c["command"]):
                fail(f"exec_seq {c.get('exec_seq')} is not a run of {c['command']!r}")
            if c.get("status") != "passed" or entry["exit_code"] != 0:
                fail(f"{c['command']!r} did not pass (seq {entry['seq']}, exit {entry['exit_code']})")
            if latest(c["command"])["seq"] != entry["seq"]:
                fail(f"{c['command']!r} ran again after seq {entry['seq']}; record the latest run")
            if entry["seq"] < last_install:
                fail(f"{c['command']!r} (seq {entry['seq']}) ran before the last install (seq {last_install})")
            first_validation_time = min(first_validation_time or entry["time"], entry["time"])

    probe_dist = preflight.get("probe_dist") or report["package_name"]
    probes = [x for x in log if x.get("label") == "version-result"
              and x.get("probe", {}).get("dist") == probe_dist]
    if not probes:
        fail(f"no `sandbox.py version --dist {probe_dist}` in the log")
    probe = probes[-1]
    if probe["of_seq"] < last_install:
        fail("the version probe ran before the last install; probe again")
    if not same_version(probe["probe"].get("version"), report["new_version"]):
        fail(f"sandbox has {probe_dist} {probe['probe'].get('version')}, "
             f"not {report['new_version']}")
    if probe["probe"].get("import_error"):
        fail(f"the library does not import in the sandbox: {probe['probe']['import_error']}")

    if first_validation_time is not None:
        for rel in sorted(changed):
            p = target / rel
            if p.suffix in (".py", ".ipynb") or rel in preflight["manifest_sha256"] or rel in claimed:
                if p.is_file() and p.stat().st_mtime > first_validation_time + SLACK:
                    fail(f"{rel} was modified after validation started; validate again")

    # -- dependency policy ----------------------------------------------------
    policy = preflight["dependency_policy"]
    if policy == "update":
        decls = declarations(target, report["package_name"])
        if not decls:
            fail(f"policy update: no manifest declares {report['package_name']} any more")
        for d in decls:
            ok = admits(d["spec"], report["new_version"])
            if ok is not True:
                fail(f"policy update: {d['file']}:{d['line']} ({d['text']}) does not admit "
                     f"{report['new_version']}")
    elif policy == "preserve":
        now = {p.relative_to(target).as_posix(): sha256(p) for p in manifest_files(target)}
        if now != preflight["manifest_sha256"]:
            fail("policy preserve: a manifest changed")
    elif policy == "none" and declarations(target, report["package_name"]):
        fail(f"policy none: a manifest now declares {report['package_name']}")

    # setup.py is a dependency manifest as much as source: its edit is the policy's, not a BC's
    unattributed = sorted(r for r in changed - claimed - set(preflight["manifest_sha256"])
                          if r.endswith((".py", ".ipynb")))
    if unattributed:
        print("note: changed source files no BC claims: " + ", ".join(unattributed))
    print(f"Repair report valid: {len(seen)} BC dispositions, validation={overall}, "
          f"{report['package_name']}=={probe['probe'].get('version')} in the sandbox")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("--handoff", required=True)
    i.add_argument("--preflight", required=True)
    i.add_argument("--locate-run", required=True)
    i.add_argument("--supplemental-run")
    i.add_argument("--state-dir", required=True, help="the Stage-2 directory sandbox.py logs into")
    i.add_argument("--out", required=True)
    v = sub.add_parser("validate")
    v.add_argument("report")
    v.add_argument("--allow-unverified", action="store_true")
    args = ap.parse_args()
    (initialize if args.cmd == "init" else validate)(args)


if __name__ == "__main__":
    main()
