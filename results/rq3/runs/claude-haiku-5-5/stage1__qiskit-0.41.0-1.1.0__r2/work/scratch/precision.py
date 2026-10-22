"""Precision pass: decide, per member pattern, whether the '?' (untraced receiver) stays.

Removed where the member name is generic (matches unrelated objects) or is a constructor
(__init__ on an untraced receiver would catch super().__init__). Kept where the name is
specific to the library. Only pattern strings are edited; the array is unchanged.
"""
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
GENERIC = {
    "run", "get", "append", "label", "duration", "unit", "condition", "metadata",
    "header", "index", "register", "draw", "control", "qasm", "i", "diagonal",
    "snapshot", "iso", "uc", "subgraph", "submit",
}
out, removed, kept, log = [], 0, 0, {}
for e in json.load(open(src)):
    parts = e["pattern"].split(" ")
    target = parts[1]
    if target.endswith("?") and "#" in target:
        cls, member = target[:-1].split("#", 1)
        if member == "__init__" or member in GENERIC:
            parts[1] = target[:-1]
            removed += 1
            log.setdefault(member, 0)
            log[member] += 1
        else:
            kept += 1
    out.append({"pattern": " ".join(parts), "changelogId": e["changelogId"]})
json.dump(out, open(dst, "w"), indent=2)
open(dst, "a").write("\n")
print(f"entries={len(out)} '?' removed={removed} kept={kept}")
print("removed by member:", sorted(log.items()))
