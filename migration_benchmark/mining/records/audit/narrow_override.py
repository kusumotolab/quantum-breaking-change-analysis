"""Narrow windows (after = bump commit) with the lower-bound rule; qdao with the
hand-chosen old qiskit that qiskit-aer==0.13.0 accepts."""
import csv, sys
sys.path.insert(0, "/home/usr/workspace/quantum-breaking-change-analysis/rq3")
import harness, run_all, trees
rows = {run_all.wid(w): w for w in csv.DictReader((run_all.WORK / "windows.csv").open())}
override = {"Zhaoyilunnn__qdao__Qiskit__0.39.0__1.0": "==0.44.0"}
for i in sys.argv[1:]:
    w = rows[i]
    rec = run_all.window_record(w)
    date = trees.git(trees.bare(w["repo"]), "log", "-1", "--format=%cI", w["bump_sha"]).stdout.strip()
    rec.update(after_sha=w["bump_sha"], after_date=date)
    if i in override:
        rec["old_spec_override"] = override[i]
    s = harness.run_window(rec, run_all.WORK / "narrow" / i)
    print(i, s.get("old_version"), "->", s.get("new_version"), s.get("verdict"), s.get("declared", {}).get("before"), flush=True)
    for p in s.get("per_entry", []):
        if p["verdict"] in ("breaks", "silent"):
            print("   ", p.get("path"), p["verdict"], p.get("where"), "after", p.get("after"), flush=True)
