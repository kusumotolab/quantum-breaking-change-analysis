"""Run a window with its after side ended at the bump commit, the commit that moved
the declared version, when the window's later commits carry unrelated work
(amazon-braket-examples #306: the bump commit itself is the one-line fix).

usage: python migration_benchmark/mining/narrow.py ID [ID ...]   -> rq3_work/narrow/<ID>/
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness  # noqa: E402
import run_all  # noqa: E402
import trees  # noqa: E402

OUT = run_all.WORK / "narrow"


def main():
    rows = {run_all.wid(w): w for w in csv.DictReader((run_all.WORK / "windows.csv").open())}
    for i in sys.argv[1:]:
        w = rows[i]
        rec = run_all.window_record(w)
        date = trees.git(trees.bare(w["repo"]), "log", "-1", "--format=%cI", w["bump_sha"]).stdout.strip()
        rec.update(after_sha=w["bump_sha"], after_date=date)
        s = harness.run_window(rec, OUT / i)
        print(i, "bump", w["bump_sha"][:8], date, "->", s.get("verdict"), flush=True)
        for p in s.get("per_entry", []):
            if p["verdict"] in ("breaks", "silent"):
                print("   ", p.get("path"), p["verdict"], p.get("where"), "after", p.get("after"), flush=True)


if __name__ == "__main__":
    main()
