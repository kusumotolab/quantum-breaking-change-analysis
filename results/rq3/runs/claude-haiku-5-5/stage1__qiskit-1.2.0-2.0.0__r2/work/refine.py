"""Refine bc_candidate_list.json into bc_final_list.json.

Drops the candidates that failed source verification (see their RequireInfo) and
renumbers the remaining breaking changes from 0, as the schema requires.
"""
import json
import sys

DROPPED_CANDIDATE_IDS = {53, 54, 55, 56, 57, 58, 59}

src, dst = sys.argv[1], sys.argv[2]
with open(src, encoding="utf-8") as f:
    bcs = json.load(f)["breaking_changes"]

kept = [bc for bc in bcs if bc["Id"] not in DROPPED_CANDIDATE_IDS]
for new_id, bc in enumerate(kept):
    bc["Id"] = new_id
    # Member targets must say whether they also match untraced receivers ("?").
    # Constructors and classmethods are called on the class itself, so they are
    # matched exactly. Other members start as uncertain; the precision pass
    # (locatorN.json) removes the "?" where it is not justified.
    for target in bc["Changed_object"].get("targets", []):
        if target.get("member") is None or "uncertain" in target:
            continue
        target["uncertain"] = target["member"] not in ("__init__", "from_configuration")

with open(dst, "w", encoding="utf-8") as f:
    json.dump({"breaking_changes": kept}, f, indent=2, ensure_ascii=False)
    f.write("\n")

print(f"candidates={len(bcs)} kept={len(kept)} dropped={len(bcs) - len(kept)}")
