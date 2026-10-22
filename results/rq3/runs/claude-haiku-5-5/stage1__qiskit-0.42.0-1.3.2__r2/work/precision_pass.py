import json, sys
# Precision decisions for untraced-receiver ("?") patterns, keyed by (changelogId, member).
# Generic member names are unlinked: they would match unrelated objects in any client.
DROP = {(10, "diagonal"), (10, "iso"), (10, "uc"), (11, "i"), (13, "header"),
        (14, "qasm"), (20, "table"), (30, "subgraph"), (41, "draw")}
src, dst = sys.argv[1], sys.argv[2]
pats = json.load(open(src))
changed = []
for p in pats:
    pat = p["pattern"]
    if pat.endswith("?"):
        member = pat.split("#", 1)[1][:-1]
        if (p["changelogId"], member) in DROP:
            p["pattern"] = pat[:-1]
            changed.append(p["pattern"])
json.dump(pats, open(dst, "w"), indent=2)
open(dst, "a").write("\n")
print(len(pats), "patterns;", len(changed), "? removed;", sum(p["pattern"].endswith("?") for p in pats), "? kept")
