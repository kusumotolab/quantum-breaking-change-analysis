#!/usr/bin/env python
"""Re-establish each task's three facts in this harness's own sandbox.

    (1) before/ @ old version runs   (2) before/ @ new version breaks
    (3) after/ @ new version runs

with the benchmark's own environments (pybd_eval/judge.py). A task that does
not reproduce here is not scored; run this before any agent run, and again
after scripts/rq3/make_tasks.py whenever the benchmark changes.

Input:  data/rq3/tasks/<id>.json, migration_benchmark/subjects/<id>/
        images pybd-py:<python> (docker build --build-arg PY=<python>
        -t pybd-py:<python> migration_benchmark/tools)
Output: results/rq3/reference/<id>.json   the facts, each side's installs, runs and versions
        judge_work/<id>/                  the sandboxes' trees and logs (holds after/)

Usage:
    python scripts/rq3/reproduce_tasks.py                 # every task
    python scripts/rq3/reproduce_tasks.py --task 01 --task 14 --jobs 2
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import judge  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", action="append")
    ap.add_argument("--jobs", type=int, default=1)
    args = ap.parse_args()
    judge.reproduce(args.task, args.jobs)


if __name__ == "__main__":
    main()
