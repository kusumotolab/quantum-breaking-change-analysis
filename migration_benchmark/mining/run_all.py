"""Run every determinate window through the harness, and collect the verdicts.

Determinate means the before side declares the library with `==` or `~=` (the
first pipeline's 522). A window already holding a window.json is skipped, so an
interrupted run resumes where it stopped.

usage: python migration_benchmark/mining/run_all.py [--jobs N] [--limit N] [--kinds ==,~=]
                                                    [--windows FILE] [--first FILE] [--summarise]

--first FILE: window ids, one per line, run before the others in that order
(the candidates of earlier runs, so the benchmark's floor is known first).
"""
import argparse
import csv
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT.parent / "rq3_work"
RUNS = WORK / "runs"


def wid(w):
    return f"{w['repo'].replace('/', '__')}__{w['project']}__{w['from_version']}__{w['to_version']}"


def window_record(w):
    return {"project": w["project"], "repo": w["repo"], "dist": w["dist"], "to_dist": w.get("to_dist") or w["dist"],
            "spec_path": w["spec_path"],
            "before_sha": w["before_sha"], "after_sha": w["after_sha"], "before_date": w["before_date"],
            "after_date": w["after_date"], "old_spec": w["from_spec"], "new_spec": w["to_spec"]}


def summarise(rows, out=WORK / "verdicts.csv"):
    fields = ["id", "project", "repo", "from_kind", "from_spec", "to_spec", "old_version", "new_version",
              "python", "verdict", "where", "after", "entry", "mode", "exception", "first_diff",
              "undeclared_added", "partial_env", "n_entries_ok", "secs"]
    with out.open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=fields)
        wr.writeheader()
        for w in rows:
            f = RUNS / wid(w) / "window.json"
            if not f.exists():
                continue
            s = json.loads(f.read_text())
            per = s.get("per_entry", [])
            best = next((p for p in per if (p["verdict"] + (":" + p.get("where", "").split(":")[0]
                                                            if p["verdict"] == "breaks" else "")) == s.get("verdict")),
                        per[0] if per else {})
            added = sorted({a["dist"] for side in "ABC" for a in (s.get(side) or {}).get("undeclared_added", [])})
            partial = sorted({p["line"] for side in "ABC" for p in (s.get(side) or {}).get("env", {}).get("partial", [])})
            wr.writerow({"id": wid(w), "project": w["project"], "repo": w["repo"], "from_kind": w["from_kind"],
                         "from_spec": w["from_spec"], "to_spec": w["to_spec"],
                         "old_version": s.get("old_version"), "new_version": s.get("new_version"),
                         "python": s.get("python"), "verdict": s.get("verdict"),
                         "where": best.get("where", ""), "after": best.get("after", ""),
                         "entry": best.get("path", ""), "mode": best.get("mode", ""),
                         "exception": (best.get("exception") or "")[:200],
                         "first_diff": (best.get("first_diff") or "")[:200],
                         "undeclared_added": " ".join(added), "partial_env": " | ".join(partial)[:300],
                         "n_entries_ok": sum(1 for p in per if p["verdict"] != "old_fails"),
                         "secs": sum((s.get(k) or {}).get("secs") or 0 for k in "ABC")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--kinds", default="==,~=")
    ap.add_argument("--windows", type=Path, default=WORK / "windows.csv")
    ap.add_argument("--summarise", action="store_true")
    ap.add_argument("--first", type=Path)
    a = ap.parse_args()
    kinds = set(a.kinds.split(","))
    rows = [w for w in csv.DictReader(a.windows.open()) if w["from_kind"] in kinds]
    if a.limit:
        rows = rows[:a.limit]
    if a.summarise:
        print(summarise(rows))
        return
    todo = [w for w in rows if not (RUNS / wid(w) / "window.json").exists()]
    if a.first:
        order = {i: k for k, i in enumerate(a.first.read_text().split())}
        todo.sort(key=lambda w: order.get(wid(w), len(order)))     # stable: the rest keep their order
    print(f"{len(rows)} windows, {len(todo)} to run", flush=True)

    def one(w):
        t0 = time.time()
        try:
            s = harness.run_window(window_record(w), RUNS / wid(w))
            print(f"[{round(time.time() - t0)}s] {wid(w)}: {s.get('verdict')}", flush=True)
        except Exception as e:
            (RUNS / wid(w)).mkdir(parents=True, exist_ok=True)
            (RUNS / wid(w) / "error.txt").write_text(f"{type(e).__name__}: {e}")
            print(f"[{round(time.time() - t0)}s] {wid(w)}: ERROR {type(e).__name__}: {str(e)[:200]}", flush=True)

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, todo))
    print(summarise(rows))


if __name__ == "__main__":
    main()
