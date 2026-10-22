import json, sys
src, dst = sys.argv[1], sys.argv[2]
# Generic member names: a bare '?' would match .duration/.unit/.condition/... on any untraced object.
GENERIC = {"duration", "unit", "condition", "configuration", "cast"}
CLASSMETHOD = {"from_configuration"}  # called on the class itself, so the receiver is traced
data = json.load(open(src, encoding="utf-8"))
changed = []
for e in data:
    p = e["pattern"]
    if p.endswith("?") and "#" in p:
        member = p.split("#", 1)[1].split()[0].rstrip("?")
        if member in GENERIC or member in CLASSMETHOD:
            e["pattern"] = p[:-1]
            changed.append((e["changelogId"], p, e["pattern"]))
json.dump(data, open(dst, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
open(dst, "a", encoding="utf-8").write("\n")
for c in changed:
    print(c[0], c[1], "->", c[2])
print("changed", len(changed), "of", len(data))
