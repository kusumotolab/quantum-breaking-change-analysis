"""Replay a window from its recorded locks, as the benchmark would ship it.

Each side (A before@old, B before@new, C after@new) is rebuilt in a fresh
container from that side's freeze.txt, exactly (`uv pip install --no-deps`),
with nothing resolved anew and no undeclared import added, and the candidate
entries are run once more. The window reproduces when

  1  A runs, with the output A had
  2  B fails with the exception B had (breaks), or prints what B printed (silent)
  3  C runs (when the harness had C running)

usage: python migration_benchmark/mining/replay.py [--tools DIR] ID [ID ...]
       -> rq3_work/replay/<last part of ID>/
       (an ID is a window under runs/, or a directory under rq3_work such as pilot_v7/<subject>)
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare  # noqa: E402
import harness  # noqa: E402
import trees  # noqa: E402

WORK = Path(__file__).resolve().parents[3] / "rq3_work"
SIDES = (("A", "A_before_old", "before_sha"), ("B", "B_before_new", "before_sha"), ("C", "C_after_new", "after_sha"))


def lock_of(side_dir):
    lines = (side_dir / "freeze.txt").read_text().splitlines()
    return [l for l in lines if l.strip() and not l.startswith("#") and "file:///w" not in l]


def outcome(run, ti):
    if run["rc"] == 0:
        return "ok", run["stdout"]
    return "fails", compare.locate(run["stderr"], ti, run["stdout"])[1]


def replay(wid, outroot):
    d = WORK / "runs" / wid
    if not d.exists():
        d = WORK / wid                  # a pilot subject: pilot_v7/<subject>
    wid = d.name
    s = json.loads((d / "window.json").read_text())
    w = s["window"]
    ti = sorted({m.split(".")[0] for m in harness.MODULES[w["project"]]})
    cand = {p["id"]: p["verdict"] for p in s.get("per_entry", []) if p["verdict"] in ("breaks", "silent")
            and (p["verdict"] == "silent" or p.get("where", "").split(":")[0] in ("client", "target"))}
    report = {"id": wid, "dir": str(d.relative_to(WORK)), "entries": {}}
    for k, name, sha in SIDES:
        if not (d / name / "result.json").exists():
            continue
        orig = json.loads((d / name / "result.json").read_text())
        job = dict(orig["job"], lock=lock_of(d / name), repeat=1, want_ok=None, module_to_dist={},
                   entries=[e for e in orig["job"]["entries"] if e["id"] in cand])
        if not job["entries"]:
            continue
        py = ".".join(orig["env"]["python"].split(".")[:2])
        res = harness.run_side(name, outroot / wid, trees.materialise(w["repo"], w[sha]), job, harness.IMAGES[py])
        if "error" in res.get("env", {}):
            report[k] = "env: " + res["env"]["error"][:300]
            continue
        before = {e["id"]: e for e in orig.get("entries", [])}
        for e in res.get("entries", []):
            if not e["runs"] or e["id"] not in before or not before[e["id"]]["runs"]:
                continue
            was, now = outcome(before[e["id"]]["runs"][0], ti), outcome(e["runs"][0], ti)
            same = was[0] == now[0] and (compare.compare(was[1], now[1])[0] if was[0] == "ok" else was[1] == now[1])
            report["entries"].setdefault(e["id"], {"path": e.get("path")})[k] = {
                "was": was[0], "now": now[0], "same": same, "now_detail": (now[1] if now[0] == "fails" else "")[:200]}
    ok = []
    for eid, r in report["entries"].items():
        a, b, c = r.get("A"), r.get("B"), r.get("C")
        # a break needs A to run, not to print the same thing again (a sampled
        # notebook does not); a silent change needs both outputs to come back
        a_ok = a and a["now"] == "ok" and (a["same"] or cand.get(eid) == "breaks")
        r["verdict"] = cand.get(eid)
        r["reproduced"] = bool(a_ok and b and b["same"] and (not c or c["was"] != "ok" or c["now"] == "ok"))
        ok.append(r["reproduced"])
    report["reproduced"] = any(ok)
    (outroot / wid).mkdir(parents=True, exist_ok=True)
    (outroot / wid / "replay.json").write_text(json.dumps(report, indent=1))
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools", type=Path, help="in-container tools with lock mode (default: incontainer/ beside this file)")
    ap.add_argument("ids", nargs="+")
    a = ap.parse_args()
    if a.tools:
        harness.TOOLS = a.tools
    out = WORK / "replay"
    for wid in a.ids:
        r = replay(wid, out)
        wid = r["id"]
        detail = "; ".join(f"{v['path']}: " + " ".join(f"{k}={v[k]['now']}{'' if v[k]['same'] else '(changed)'}"
                                                        for k in "ABC" if k in v)
                           for v in r["entries"].values())
        env = " ".join(f"{k}: {r[k]}" for k in "ABC" if k in r)
        print(f"{'REPRODUCED' if r['reproduced'] else 'NOT REPRODUCED'} {wid} :: {detail} {env}", flush=True)


if __name__ == "__main__":
    main()
