"""Refine the candidate BC list into the final list, then derive locator and precision-reviewed patterns (scratch)."""
import json
import os

WORK = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(WORK, "bc_candidate_list.json"), encoding="utf-8") as fh:
    bcs = json.load(fh)["breaking_changes"]

# Refinement 1: exact DAGCircuit line references (checked with git grep at both tags).
FIX = {
    "library: qiskit/dagcircuit/dagcircuit.py at 0.45.2 (line 660) and 1.0.2 (line 653: qargs = tuple(qargs))":
        "library: qiskit/dagcircuit/dagcircuit.py at 0.45.2 (line 660: if qargs is None) and 1.0.2 (line 659: qargs = tuple(qargs))",
}
changed = 0
for bc in bcs:
    refs = bc["Reference"]
    for i, r in enumerate(refs):
        if r in FIX:
            refs[i] = FIX[r]
            changed += 1
print("reference fixes:", changed)

with open(os.path.join(WORK, "bc_final_list.json"), "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": bcs}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
