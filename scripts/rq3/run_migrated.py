#!/usr/bin/env python
"""Rerun a finished run's validation commands on its migrated code in a fresh sandbox.

This decides whether a run succeeded, as BDUpdater decided it (Xia et al., FSE 2026, §5.2:
"the previously failing scripts complete without error"): every validation command of the
task exits 0, here, not in the agent's sandbox, whatever the agent reported. Success is not
a correct migration: the task's oracle then compares each successful run with the
developer's migration (scripts/rq3/run_oracle.py).

It copies the run's workspace (the migrated code) into judge_work/<task>/<model>/<run>/,
starts a fresh container with the task's new environment (the lock the break was
reproduced in), installs it as the benchmark does, adds the installs the agent declared,
and runs the task's validation commands -- the ones the agent was given (inputs.json),
or it refuses. The outcome is written beside the run's records:

    results/rq3/runs/<model>/<run>/rerun.json     success, each command's exit code and
                                                  pytest counts, the installs, the version
    results/rq3/runs/<model>/<run>/rerun/<k>.txt  the k-th validation command's whole output

Given a model (sonnet, haiku, or its whole id), it reruns every Stage-2 run of that model,
one after another, and ends with the count of those that succeeded. Each run is rerun once:
if the batch stops (the machine sleeps, docker goes down), the same command again goes on
from where it stopped, skipping the runs already recorded (--again reruns them anyway).
--command and --developer only show something else running, and write nothing.

--tries N reruns a run that failed until it passes once or has been rerun N times in all
(decided 2026-10-17: a run succeeds if its validations pass on any of up to 30 reruns;
some of the clients' tests are nondeterministic on the new versions). Every attempt is kept:
rerun.json lists them ("attempts") and its own fields are the deciding attempt's (the one
that passed, or the last); the outputs of the earlier attempts move to rerun/try<j>/.

Usage:
    python scripts/rq3/run_migrated.py sonnet                  # all 110 Stage-2 runs of Sonnet
    python scripts/rq3/run_migrated.py sonnet 04__r1 04__r2    # two of them
    python scripts/rq3/run_migrated.py 04__r1                  # a run of this model ($PYBD_MODEL)
    python scripts/rq3/run_migrated.py 04__r1 --command 'cd /w && python main.py'
    python scripts/rq3/run_migrated.py 04__r1 --developer
    python scripts/rq3/run_migrated.py haiku 03__r1 03__r2 --tries 30  # failed runs: up to 30 reruns in all
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import BENCH, MODEL, ROOT, RUNS_BASE, TASKS, judge  # noqa: E402
from pybd_eval.archive import ARCHIVE  # noqa: E402
from pybd_eval.compare import RERUN, outcomes, reruns  # noqa: E402
from pybd_eval.runs import find_run, model_named  # noqa: E402
from pybd_common import load_json, write_json_atomic  # noqa: E402


def git(ws: Path, *args) -> str:
    return subprocess.run(["git", "-C", str(ws), *args], capture_output=True, text=True).stdout.strip()


def extra_installs(run_dir: Path, run: dict) -> list:
    report = run_dir / run["stage2_dir"] / "repair_report.json"
    if report.is_file():
        return json.loads(report.read_text(encoding="utf-8")).get("extra_install_commands") or []
    return []


def show(run_dir: Path, run: dict, task: dict, args) -> None:
    """--command / --developer: run something and print it; nothing is recorded."""
    extra = []
    if args.developer:
        p = judge.plan(task, "after_new")
        source, label = BENCH / "subjects" / task["task_id"] / "after", "developer_after"
    else:
        p = judge.plan(task, "before_new")
        model = load_json(run_dir / "outputs" / "usage.json").get("model") or MODEL
        source, label = run_dir / run["workspace"], f"{model}/{run_dir.name}.show"
        extra = extra_installs(run_dir, run)
    if args.command:
        p["commands"] = args.command
    print(f"{'developer after/' if args.developer else run_dir.name}: task {task['task_id']} "
          f"in {p['sandbox']['python']} with {Path(p['sandbox']['lock']).name}, "
          f"{len(extra)} extra install(s)", flush=True)
    out = judge.run_side(task, label, p, source=source, extra=extra)
    for i in out["installs"]:
        if i["exit_code"]:
            print(f"\ninstall failed ({i['exit_code']}): {i['command']}\n{i['tail']}")
    print(f"\n{(out.get('version') or {}).get('dist')}=={(out.get('version') or {}).get('version')}")
    for r in out["runs"]:
        print(f"\n$ {r['command']}\nexit {r['exit_code']}  (full output: {r['output_file']})")
        print("\n".join(r["tail"].rstrip().splitlines()[-args.lines:]))
    print(f"\n{out.get('status')} in {out.get('seconds')} s")


def rerun(run_dir: Path, run: dict, task: dict, args) -> None:
    """Rerun the validation commands the agent was given, and record the outcome."""
    usage = load_json(run_dir / "outputs" / "usage.json")
    model = usage.get("model") or MODEL
    dest = ARCHIVE / model / run_dir.name
    if not dest.is_dir():
        raise SystemExit(f"{dest} is missing: the run's records were never archived")
    attempts = []
    if (dest / RERUN).is_file() and not args.again:
        prev = load_json(dest / RERUN)
        attempts = prev.get("attempts") or [attempt_of(prev, 1)]
        if prev["success"] or len(attempts) >= args.tries:
            print(f"{run_dir.name}: already rerun ({dest / RERUN}, {len(attempts)} attempt(s), "
                  f"{'success' if prev['success'] else prev['status']}); --again to rerun it")
            return
    while True:
        record = attempt(run_dir, run, task, args, model, dest, attempts)
        if record["success"] or len(record["attempts"]) >= args.tries:
            return
        attempts = record["attempts"]


def attempt_of(record: dict, j: int, outputs: str = "rerun/") -> dict:
    """What the j-th attempt was, kept in the record's "attempts" (outputs: where its files are)."""
    return {"try": j, "success": record["success"], "status": record["status"],
            "rerun_at": record["rerun_at"], "seconds": record["seconds"],
            "commands": [{"exit_code": c["exit_code"], "pytest": c["pytest"]} for c in record["commands"]],
            "outputs": outputs}


def attempt(run_dir: Path, run: dict, task: dict, args, model: str, dest: Path, attempts: list) -> dict:
    """One rerun; the earlier attempts' outputs move to rerun/try<j>/."""
    p = judge.plan(task, "before_new")
    given = load_json(run_dir / "inputs.json")
    if p["commands"] != given["validation_commands"] or p["installs"] != given["install_commands"]:
        raise SystemExit(f"{run_dir.name}: the task's commands are not the ones the agent was given "
                         "(inputs.json); the subject or the test selection changed after the run")
    ws = run_dir / run["workspace"]
    agent_commit = (run_dir / "outputs" / "agent_commit.txt").read_text().strip()
    head, dirty = git(ws, "rev-parse", "HEAD"), git(ws, "status", "--porcelain")
    if head != agent_commit or dirty:
        print(f"  warning: the workspace is not the agent's result commit as it was committed "
              f"(HEAD {head[:12]}, result {agent_commit[:12]}, {'dirty' if dirty else 'clean'})")
    extra = extra_installs(run_dir, run)
    out = judge.run_side(task, f"{model}/{run_dir.name}", p, source=ws, extra=extra)
    outputs = dest / "rerun"
    if attempts:                                  # the last attempt's outputs go to rerun/try<j>/
        keep = outputs / f"try{len(attempts)}"
        keep.mkdir(parents=True, exist_ok=True)
        for f in outputs.glob("*.txt"):
            f.rename(keep / f.name)
        attempts[-1]["outputs"] = f"rerun/try{len(attempts)}/"
    else:
        if outputs.exists():
            shutil.rmtree(outputs)
        outputs.mkdir()
    commands = []
    for k, r in enumerate(out["runs"], 1):
        shutil.copyfile(r["output_file"], outputs / f"{k}.txt")
        commands.append({"command": r["command"], "exit_code": r["exit_code"], "pytest": r["pytest"],
                         "output": f"rerun/{k}.txt"})
    patch = (run_dir / "outputs" / "patch.diff").read_bytes()
    record = {
        "run": run_dir.name, "model": model, "task_id": task["task_id"],
        "success": out.get("status") == "ran", "status": out.get("status"),
        "rerun_at": time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(out["started"])),
        "seconds": out["seconds"],
        "workspace": {"head": head, "agent_commit": agent_commit, "clean": not dirty,
                      "patch_sha256": hashlib.sha256(patch).hexdigest()},
        "environment": {"python": p["sandbox"]["python"],
                        "lock": str(Path(p["sandbox"]["lock"]).resolve().relative_to(ROOT))},
        "version": out.get("version"),
        "installs": out["installs"], "extra_installs": extra,
        "commands": commands,
    }
    record["attempts"] = attempts + [attempt_of(record, len(attempts) + 1, "rerun/")]
    write_json_atomic(dest / RERUN, record)
    print(f"{run_dir.name}: attempt {len(record['attempts'])}: {'success' if record['success'] else out.get('status')} in "
          f"{out['seconds']} s, "
          + "; ".join(f"exit {c['exit_code']}" + (f" {c['pytest']}" if c["pytest"] else "")
                      for c in commands)
          + f"\n  recorded {dest / RERUN}", flush=True)
    for c, r in zip(commands, out["runs"]):
        if c["exit_code"]:
            print("\n".join("  | " + line for line in r["tail"].rstrip().splitlines()[-args.lines:]))
    for i in out["installs"]:
        if i["exit_code"]:
            print(f"  install failed ({i['exit_code']}): {i['command']}\n{i['tail']}")
    return record


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", help="a model (sonnet, haiku): all its Stage-2 runs, or the "
                    "runs named after it; or Stage-2 runs of this model: a name (04__r1) or a directory")
    ap.add_argument("--again", action="store_true", help="rerun a run already rerun")
    ap.add_argument("--tries", type=int, default=1,
                    help="rerun a run that failed until it passes once or has been rerun this many times in all")
    ap.add_argument("--command", action="append", help="run this instead of the task's commands")
    ap.add_argument("--developer", action="store_true", help="run the developer's after/ instead")
    ap.add_argument("--lines", type=int, default=10, help="output lines to show per command")
    args = ap.parse_args()
    model = model_named(args.runs[0])
    if model:
        names = args.runs[1:] or list(reruns(model))
        run_dirs = [RUNS_BASE / model / n for n in names]
    else:
        run_dirs = [find_run(n) for n in args.runs]
    if (args.command or args.developer) and len(run_dirs) > 1:
        raise SystemExit("--command and --developer take one run")
    missing = [d.name for d in run_dirs if not (d / "run.json").is_file()]
    if missing:
        raise SystemExit(f"no such run: {' '.join(missing)} (not under {run_dirs[0].parent})")
    for k, run_dir in enumerate(run_dirs, 1):
        run = load_json(run_dir / "run.json")
        if run.get("stage") != 2:
            raise SystemExit(f"{run_dir.name} is not a Stage-2 run")
        task = load_json(TASKS / f"{run['task_id']}.json")
        if len(run_dirs) > 1:
            print(f"[{k}/{len(run_dirs)}] ", end="", flush=True)
        (show if args.command or args.developer else rerun)(run_dir, run, task, args)
    if model and not (args.command or args.developer):
        out = outcomes(model)
        print(f"\n{model}: {len(out['succeeded'])} of {out['runs']} Stage-2 runs succeeded on the rerun, "
              f"{len(out['failed'])} failed, {len(out['not_rerun'])} not rerun yet")


if __name__ == "__main__":
    main()
