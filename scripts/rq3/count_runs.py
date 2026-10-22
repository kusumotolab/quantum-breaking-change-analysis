#!/usr/bin/env python
"""Count each model's successful runs, and per task pass@5 and pass^5 (the paper's tab:rq3_pass).

A Stage-2 run succeeded if its validation commands passed when rerun on the migrated code
(scripts/rq3/run_migrated.py, rerun.json beside its records). Passing them is not a correct
migration; which successful runs are correct is the task's oracle's call (run_oracle.py).

Per task, pass@k counts the tasks one of whose k runs succeeded, and pass^k those all of
whose runs did; a run not rerun yet counts as failed.

Input:  results/rq3/runs/<model>/<task>__r<rep>/rerun.json
Output: stdout

Usage:
    python scripts/rq3/count_runs.py                 # every model
    python scripts/rq3/count_runs.py sonnet          # Sonnet only
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval.archive import ARCHIVE  # noqa: E402
from pybd_eval.compare import MODEL_NAMES, outcomes  # noqa: E402
from pybd_eval.runs import model_named  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("models", nargs="*", help="sonnet, haiku, or a whole model id (every model if left out)")
    args = ap.parse_args()
    order = list(MODEL_NAMES)                 # Sonnet, then Haiku
    models = [model_named(m) for m in args.models] or sorted(
        (d.name for d in ARCHIVE.iterdir() if d.is_dir()),
        key=lambda m: (order.index(m) if m in order else len(order), m))
    if None in models:
        raise SystemExit(f"no model's records are named {args.models[models.index(None)]!r} (results/rq3/runs/)")
    for model in models:
        o = outcomes(model)
        print(f"{model}: {len(o['succeeded'])} of {o['runs']} Stage-2 runs succeeded on the rerun, "
              f"{len(o['failed'])} failed, {len(o['not_rerun'])} not rerun yet")
        per_task = {}
        for name in o["succeeded"] + o["failed"] + o["not_rerun"]:
            per_task.setdefault(name.split("__")[0], []).append(name in o["succeeded"])
        k = {len(v) for v in per_task.values()}
        k = str(k.pop()) if len(k) == 1 else "k"
        print(f"  tasks: {sum(any(v) for v in per_task.values())} of {len(per_task)} with a successful run "
              f"(pass@{k}), {sum(all(v) for v in per_task.values())} with all runs successful (pass^{k})"
              + ("" if k != "k" else "; the tasks do not have the same number of runs yet"))
        if o["failed"]:
            print("  failed:", " ".join(o["failed"]))
        if o["not_rerun"]:
            shown = o["not_rerun"][:10]
            print("  not rerun (scripts/rq3/run_migrated.py):", " ".join(shown),
                  f"... and {len(o['not_rerun']) - len(shown)} more" if len(o["not_rerun"]) > 10 else "")


if __name__ == "__main__":
    main()
