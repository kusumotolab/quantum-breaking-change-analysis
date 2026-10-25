#!/usr/bin/env python
"""Run one probe on several sides of a task, each in a fresh container, and print the outputs.

This is how the checks in results/rq3/notes/checks/ were run (the causes of the runs without a
correct migration rest on them).
A side is one of

    orig            the client before the migration (subjects/<task>/before) in the old environment
    broken          the same code in the new one
    dev             the developer's migration (subjects/<task>/after) in the new one
    <model>/<run>   that run's migrated code in the new one, with the installs the agent declared

A run's code is its workspace under the runs root when it is there; otherwise (another
machine, the runs root gone) it is rebuilt from what the repository keeps: the task's input
(data/rq3/input/<task>/client) with the run's outputs/patch.diff applied, in
judge_work/<task>/rebuilt/<model>/<run>/. The probe is a Python file run from /w (the
client's tree), or, ending in .sh, a shell script. Each side's whole output is written to
judge_work/probes/<probe>/<side>.txt and its tail is printed.

Usage:
    python scripts/rq3/probe.py 03 results/rq3/notes/checks/03_dag.py orig dev claude-sonnet-5-5/03__r1
    python scripts/rq3/probe.py 13 results/rq3/notes/checks/13_swap_test_flaky.sh dev claude-haiku-5-5/13__r2
"""
import argparse
import base64
import concurrent.futures as cf
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import JUDGE_WORK, TASKS, judge  # noqa: E402
from pybd_common import load_json  # noqa: E402


def one(task: dict, side: str, cmd: str, out_dir: Path):
    out = judge.probe(task, side, [cmd], "notes")
    text = Path(out["runs"][0]["output_file"]).read_text(errors="replace") if out.get("runs") else \
        "\n".join(i["tail"] for i in out["installs"] if i["exit_code"])
    (out_dir / f"{side.replace('/', '-')}.txt").write_text(text)
    return side, out.get("status"), (out.get("version") or {}).get("version"), text


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task", help="the task id (03)")
    ap.add_argument("probe", type=Path, help="a .py run from /w, or a .sh")
    ap.add_argument("sides", nargs="+", help="orig, broken, dev, or <model>/<run>")
    ap.add_argument("--workers", type=int, default=4,
                    help="containers at once (each takes up to 3 GB of the WSL VM's memory)")
    args = ap.parse_args()
    task = load_json(TASKS / f"{args.task}.json")
    b64 = base64.b64encode(args.probe.read_bytes()).decode()
    if args.probe.suffix == ".sh":
        cmd = f"cd /w && echo {b64} | base64 -d > /tmp/probe.sh && bash /tmp/probe.sh"
    else:
        cmd = f"cd /w && echo {b64} | base64 -d > /tmp/probe.py && PYTHONPATH=/w python /tmp/probe.py"
    out_dir = JUDGE_WORK / "probes" / args.probe.stem
    out_dir.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(lambda s: one(task, s, cmd, out_dir), args.sides))
    for side, status, version, text in results:
        dist = task["package_name"] if side == "orig" else task["probe_dist"]
        print(f"===== {side}  [{status}, {dist} {version}]")
        print(text[-4000:])
    print(f"\nwhole outputs: {out_dir}")


if __name__ == "__main__":
    main()
