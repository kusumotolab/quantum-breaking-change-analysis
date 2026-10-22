"""Precision pass: write locatorN.json from locator.json by deciding each `?` (untraced receiver).

Only pattern strings change; the array keeps its length and order. Decisions:
- Keep `?` on member names that exist only on the removed classes (the receivers are often
  passed in unannotated: optimizers, Pauli, DAGCircuit, VQE results, Pauli-only helpers).
- Drop `?` on member names that a surviving class in qiskit 0.21 also defines and that clients
  call often; otherwise every call on an untraced receiver of that surviving class is flagged.
  The removed-class uses stay covered by the traced (high-confidence) patterns.
"""
import json
import os
import sys

WORK = os.path.dirname(os.path.abspath(__file__))
DROP_QMARK = {
    "timeslots": "Schedule.timeslots survives at 0.21 (schedule.py L218)",
    "ch_start_time": "Schedule.ch_start_time survives at 0.21 (schedule.py L281)",
    "ch_stop_time": "Schedule.ch_stop_time survives at 0.21 (schedule.py L294)",
    "_children": "Instruction._children survives at 0.21 (instruction.py L100)",
    "most_likely_phase": "PhaseEstimationResult.most_likely_phase survives at 0.21 (phase_estimation_result.py L76)",
    "to_spmatrix": "opflow to_spmatrix() methods survive at 0.21 (opflow/*.py)",
}


def main():
    src = os.path.join(WORK, "locator.json")
    dst = os.path.join(WORK, "locatorN.json")
    with open(src, encoding="utf-8") as fh:
        patterns = json.load(fh)
    changed = 0
    out = []
    for entry in patterns:
        pat = entry["pattern"]
        if pat.endswith("?") and "#" in pat:
            member = pat.rsplit("#", 1)[1][:-1]
            if member in DROP_QMARK:
                pat = pat[:-1]
                changed += 1
        out.append({"pattern": pat, "changelogId": entry["changelogId"]})
    if len(out) != len(patterns):
        sys.exit("length changed")
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")
    print(f"wrote {dst}: {len(out)} patterns, {changed} `?` removed")


if __name__ == "__main__":
    main()
