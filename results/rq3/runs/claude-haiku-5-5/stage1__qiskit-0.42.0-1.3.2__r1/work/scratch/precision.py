import json, sys
# Precision pass: keep '?' only on distinctive member names; drop it on generic/short ones.
DROP_UNCERTAIN = {"#iso?", "#uc?", "#qasm?"}
src, dst = sys.argv[1], sys.argv[2]
p = json.load(open(src))
out = []
for e in p:
    e2 = dict(e)
    if e2["pattern"].endswith(tuple(DROP_UNCERTAIN)):
        e2["pattern"] = e2["pattern"][:-1]
    out.append(e2)
assert len(out) == len(p) and all(a["changelogId"] == b["changelogId"] for a, b in zip(p, out))
json.dump(out, open(dst, "w"), indent=2)
print("kept ? on:", sorted({e["pattern"] for e in out if e["pattern"].endswith("?")}))
