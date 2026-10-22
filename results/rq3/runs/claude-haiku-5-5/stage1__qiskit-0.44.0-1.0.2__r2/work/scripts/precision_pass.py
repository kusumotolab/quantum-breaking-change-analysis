"""Precision pass (Stage 1): keep `?` only on library-specific member names.

Generic names are common on objects of unrelated classes (append, draw, submit...), so an
untraced `.name` on them would match unrelated code. Those `?` are removed. Everything else keeps `?`.
"""
import json
import sys

GENERIC = {
    "__init__",   # constructor calls are matched by class, `?` has no meaning there
    "append", "replace", "passes", "draw", "control", "subgraph", "submit", "to_dict",
    "snapshot", "header", "iso", "diagonal", "uc", "i", "label", "duration", "unit", "index", "register",
}

src, dst = sys.argv[1], sys.argv[2]
patterns = json.load(open(src, encoding="utf-8"))
kept, removed = [], []
for p in patterns:
    text = p["pattern"]
    head, _, target = text.partition(" ")
    member = target.split("#", 1)[1].split(" ")[0] if "#" in target else None
    if member and member.endswith("?"):
        name = member[:-1]
        if name in GENERIC:
            p["pattern"] = text.replace(member, name, 1)
            removed.append(name)
        else:
            kept.append(name)
json.dump(patterns, open(dst, "w", encoding="utf-8"), indent=2)
open(dst, "a", encoding="utf-8").write("\n")
print(f"`?` kept on {len(kept)} patterns, removed on {len(removed)}")
print("kept:", sorted(set(kept)))
print("removed:", sorted(set(removed)))
