#!/usr/bin/env python
"""Choose, for each task, the client tests its validation adds (pybd_eval/client_tests.py).

Runs the client's whole pytest suite five times in the judge's sandboxes, each side
built the benchmark's way: before/ at the old version twice, before/ at the new version
once (to record which selected tests the break reaches), after/ at the new version
twice. The tests that passed in all four old and after runs are selected, and one pytest
command is written for them. No agent and no API: containers only.

Skipped without running: a task whose benchmark commands already run its whole suite
(07, 08, 17), and a suite read and judged not to be tests (client_tests.NOT_TESTS).

Input:  data/rq3/tasks/<id>.json, migration_benchmark/subjects/<id>/
Output: data/rq3/client_tests/<id>.json   every run's outcome per test id, the selection,
                                          the command; then rerun make_tasks.py,
                                          reproduce_tasks.py and make_inputs.py
        judge_work/<id>/tests_*/          the sandboxes' trees and logs

Usage:
    python scripts/rq3/select_tests.py                     # every task
    python scripts/rq3/select_tests.py --task 13 --jobs 4
    python scripts/rq3/select_tests.py --from-record       # again from the recorded runs, no containers
"""
import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import BENCH, TASKS, benchmark, client_tests as ct, judge  # noqa: E402
from pybd_common import load_json, write_json_atomic  # noqa: E402

TIMEOUT = 1800


def probe(job):
    task, side, k = job
    s = benchmark.side(BENCH / "subjects" / task["task_id"], side)
    p = dict(judge.plan(task, side, client_tests=False), commands=[ct.PROBE])
    r = judge.run_side(task, f"tests_{side}_{k}", p, extra=ct.probe_installs(s, task["task_id"]), timeout=TIMEOUT)
    out = {"status": r.get("status"), "seconds": r.get("seconds")}
    if r.get("status") == "install_failed":
        out["install"] = r["installs"][-1]
    if r.get("runs"):
        run = r["runs"][0]
        out.update(exit=run["exit_code"], pytest=run["pytest"],
                   outcomes=ct.outcomes(judge.output(run)))
    print(f"{task['task_id']} {side}#{k}: {out['status']} exit={out.get('exit')} {out.get('pytest')} "
          f"{out['seconds']}s", flush=True)
    return task["task_id"], f"{side}#{k}", out


def finish(tid: str, rec: dict) -> None:
    """The selection and the command, from the runs a record holds."""
    runs = {label: r.get("outcomes", {}) for label, r in rec["runs"].items()}
    selected = ct.select(runs, tid)
    seen = {t for o in runs.values() for t in o}
    rec["selected"] = selected
    rec["unstable_excluded"] = ct.UNSTABLE.get(tid, [])
    rec["breaks_on_new"] = [t for t in selected if runs.get("before_new#1", {}).get(t) != "PASSED"]
    rec["command"] = ct.command(selected, seen, ct.UNSTABLE.get(tid, ())) if selected else None
    rec.pop("skipped", None)
    if not selected:
        rec["skipped"] = "no test passed in all four runs on the old version and on after/"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", action="append")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--from-record", action="store_true",
                    help="choose again from the runs already recorded (after UNSTABLE changes)")
    args = ap.parse_args()
    ids = args.task or sorted(p.stem for p in TASKS.glob("[0-9]*.json"))
    if args.from_record:
        for tid in ids:
            rec = load_json(ct.DIR / f"{tid}.json")
            if "runs" in rec:
                finish(tid, rec)
                write_json_atomic(ct.DIR / f"{tid}.json", rec)
                print(f"{tid}: {len(rec['selected'])} selected, {len(rec['breaks_on_new'])} fail before repair")
        return
    records, jobs = {}, []
    for tid in ids:
        task = load_json(TASKS / f"{tid}.json")
        new = benchmark.side(BENCH / "subjects" / tid, "before_new")
        rec = {"task_id": tid, "probe_command": ct.PROBE, "probed": time.strftime("%Y-%m-%dT%H:%M:%S")}
        if tid in ct.NOT_TESTS:
            rec["skipped"] = ct.NOT_TESTS[tid]
        elif ct.benchmark_runs_pytest(new):
            rec["skipped"] = "the benchmark's own commands already run the whole test suite"
        else:
            rec["runs"] = {}
            jobs += [(task, side, k) for side, k in ct.RUNS]
        records[tid] = rec
    with ThreadPoolExecutor(args.jobs) as pool:
        for tid, label, out in pool.map(probe, jobs):
            records[tid]["runs"][label] = out
    for tid, rec in records.items():
        if "runs" in rec:
            finish(tid, rec)
        write_json_atomic(ct.DIR / f"{tid}.json", rec)
        print(f"{tid}: " + (f"{len(rec['selected'])} selected, {len(rec['breaks_on_new'])} of them fail "
                            f"on before/ at the new version" if rec.get("command") else
                            f"none ({rec['skipped']})"))


if __name__ == "__main__":
    main()
