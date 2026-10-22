#!/usr/bin/env python
"""Run one task through PyBDUpdater, Stage 1 to the rerun of its validations, in one command.

For the model in pybd_eval/settings.py (or $PYBD_MODEL), repetition <rep> of a task
goes through:

  1. Stage 1 of its library pair, repetition <rep> (stage1__<pair>__r<rep>): prepared,
     launched and audited, then frozen (pybd_eval/prepare.py, pybd_eval/launch.py; freezing
     refuses an audit violation or a handoff that does not validate)
  2. Stage 2 (<task>__r<rep>) on that Stage 1: prepared, launched and audited
  -> then rerun its validations (run_migrated.py: did it succeed?); a run that succeeded
     is labelled by the task's oracle (run_oracle.py).

A step already done is skipped;
a failed step stops here. Run again after an infrastructure failure (an API or credit
limit, an outage, the machine sleeping): the failed attempt is set aside under .failed/
(runs.infra_failure, runs.set_aside) and the run is prepared and launched anew; an
agent's own outcome (its turn or budget cap, the timeout) is a result and stays. The whole
process repeats, Stage 1 included (decided 2026-10-15: Stage 1 is an agent too, and
varies); within one repetition, tasks on the same library pair (12 and 17) share its
Stage 1. Stage 1 and Stage 2 are separate agent runs, so their tokens and time are
recorded separately (outputs/usage.json).

Before the first run:

  - the venv: requirements.txt and requirements-rq3.txt (claude-agent-sdk)
  - Docker, and the images the tasks name (data/rq3/tasks/<task>.json "python": 3.7 to 3.12),
    built from the benchmark's Dockerfile, one per Python version:
        docker build --build-arg PY=3.12 -t pybd-py:3.12 migration_benchmark/tools
  - the API key: $ANTHROPIC_API_KEY, or the file ~/.config/experiment-pybdupdater/anthropic_api_key
    (mode 600), handed to the agent's process only; without either the SDK falls back to the
    logged-in Claude account
  - the network: GitHub (the library's clone, which the first Stage 1 of a library makes under
    repos/; the agent reads release notes) and PyPI (the benchmark's locks, the tools' venv)

The runs are made under ~/experiment-pybdupdater/runs/<model>/, created on first use, and every
record is copied into results/rq3/runs/<model>/. $PYBD_RUNS_ROOT moves the runs elsewhere, but
never into this repository (the agent would reach the answers) nor under /tmp (each agent gets
its own /tmp, which hides everything else there). $PYBD_MODEL runs another model.

Usage:
    python scripts/rq3/run_task.py 04                  # task 04, from Stage 1 to the rerun
    python scripts/rq3/run_task.py 04 --dry-run        # only say what would be run
    python scripts/rq3/run_task.py 04 --rep 2
    python scripts/rq3/run_task.py 14 --stage1-only    # mine the pair's breaking changes only
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import MODEL, RESULTS, RUNS_ROOT, TASKS  # noqa: E402
from pybd_eval.launch import launch  # noqa: E402
from pybd_eval.prepare import freeze_stage1, prepare_run, prepare_stage1  # noqa: E402
from pybd_eval.runs import (frozen_stage1, infra_failure, run_name, set_aside, stage1_key,  # noqa: E402
                            stage1_name)
from pybd_common import load_json  # noqa: E402

HERE = Path(__file__).resolve().parent
STOPPED = ("Look at the output above; after an infrastructure failure (an API or credit limit, "
           "an outage), run this again once it is resolved: the failed attempt is set aside and redone.")


def step(dry: bool, what: str, fn, *args) -> None:
    print(f"\n> {what}", flush=True)
    if dry:
        return
    code = fn(*args)           # launch returns its exit code; the others return what they made
    if isinstance(code, int) and code:
        raise SystemExit(f"\nstopped: {what} ended with {code}. {STOPPED}")


def script(dry: bool, name: str, *args) -> None:
    print(f"\n$ python scripts/rq3/{name} {' '.join(map(str, args))}", flush=True)
    if dry:
        return
    code = subprocess.run([sys.executable, str(HERE / name), *map(str, args)]).returncode
    if code:
        raise SystemExit(f"\nstopped: {name} exited {code}. {STOPPED}")


def redo_if_failed(dry: bool, run: Path) -> None:
    """A run that ended on the infrastructure (an API or credit limit, an outage, the machine
    sleeping) is set aside under .failed/ and prepared again; the agent's own outcomes stay."""
    why = infra_failure(run) if (run / "agent").is_dir() else None
    if why:
        print(f"\n{run.name} ended on the infrastructure ({why}); setting it aside and redoing it",
              flush=True)
        if not dry:
            print(f"  kept at {set_aside(run, why)}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task", help="task number, e.g. 04")
    ap.add_argument("--rep", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stage1-only", action="store_true", help="stop once Stage 1 is frozen")
    args = ap.parse_args()
    dry = args.dry_run
    if not (TASKS / f"{args.task}.json").is_file() and (TASKS / "dropped" / f"{args.task}.json").is_file():
        # a task dropped from the benchmark while a run_all.sh loop that lists it is running
        print(f"task {args.task} was dropped from the benchmark (data/rq3/tasks/dropped/); skipped")
        return
    task = load_json(TASKS / f"{args.task}.json")
    key = stage1_key(task)
    print(f"task {args.task}: {task['package_name']} {task['old_version']} -> "
          f"{task['new_version']}, model {MODEL}")

    s1 = RUNS_ROOT / stage1_name(key, args.rep)
    if not (frozen_stage1(key, args.rep) / "handoff.json").is_file():
        redo_if_failed(dry, s1)
        if not (s1 / "run.json").is_file():
            step(dry, f"prepare Stage 1 {s1.name}", prepare_stage1, args.task, args.rep)
        if not (s1 / "agent").is_dir():
            step(dry, f"launch the agent on {s1.name}", launch, s1)
        step(dry, f"freeze {s1.name}", freeze_stage1, s1)
    if args.stage1_only:
        print(f"\ndone: Stage 1 is frozen in {frozen_stage1(key, args.rep)}")
        return

    run = RUNS_ROOT / run_name(args.task, "A", args.rep)
    legacy = RUNS_ROOT / f"{args.task}__A__r{args.rep}"   # how runs were named before 2026-10-14
    if not run.exists() and legacy.exists():
        run = legacy
    redo_if_failed(dry, run)
    if not (run / "run.json").is_file():
        step(dry, f"prepare Stage 2 {run.name}", prepare_run, args.task, args.rep)
    if not (run / "agent").is_dir():
        step(dry, f"launch the agent on {run.name}", launch, run)
    script(dry, "run_migrated.py", run.name)
    rerun = RESULTS / "runs" / MODEL / run.name / "rerun.json"
    print(f"\ndone: the rerun is {rerun}"
          f"\n  the changed code: {run / 'workspace'} (git diff shows the change)")


if __name__ == "__main__":
    main()
