import json, sys
from pathlib import Path

work = Path(sys.argv[1])
cand = json.loads((work / "bc_candidate_list.json").read_text())
final = []
dropped = []
for bc in cand["breaking_changes"]:
    if bc["Id"] == 67:
        dropped.append(bc["Id"])
        continue
    for t in bc["Changed_object"].get("targets", []):
        if t.get("member") is not None:
            t.setdefault("uncertain", False)
    final.append(bc)
for i, bc in enumerate(final):
    bc["Id"] = i
(work / "bc_final_list.json").write_text(json.dumps({"breaking_changes": final}, indent=2) + "\n")
print("final BCs:", len(final), "dropped:", dropped)
