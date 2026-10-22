#!/usr/bin/env python
"""Write what the agent is handed for each task, and the developer's diff for scoring.

    data/rq3/input/<task>/    client/, env/, inputs.json, README.md   (handed over as is)
    data/rq3/answer/<task>/   answer.patch                            (ground_truth.json is by hand)

See pybd_eval/bundles.py. pybd_eval/prepare.py (prepare_run) copies input/<task>/ into a run.
client/ is written only when it is missing: in four tasks it holds changes applied
by hand (another library's migration, bundles.py), which --fresh-client would undo.

Input:  migration_benchmark/subjects/<task>/{before,after}/, data/rq3/tasks/<task>.json
Output: data/rq3/input/<task>/, data/rq3/answer/<task>/answer.patch

Usage:
    python scripts/rq3/make_inputs.py [--task 01 ...] [--fresh-client]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import TASKS, bundles  # noqa: E402
from pybd_common import load_json  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", nargs="+")
    ap.add_argument("--fresh-client", action="store_true",
                    help="recopy client/ from the benchmark's before/, dropping changes made by hand")
    args = ap.parse_args()
    ids = args.task or sorted(p.stem for p in TASKS.glob("*.json"))
    for task_id in ids:
        out = bundles.make(load_json(TASKS / f"{task_id}.json"), args.fresh_client)
        print(f"{task_id}: {out}")


if __name__ == "__main__":
    main()
