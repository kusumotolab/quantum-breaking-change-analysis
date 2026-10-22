"""Precision pass: drop '?' only where the member name is generic or the receiver is
usually traced. Everything else is left byte-identical to locator.json."""
import json, re, sys
src, dst = sys.argv[1], sys.argv[2]
GENERIC = {
    # member names too common to match on untraced receivers
    "i", "iso", "uc", "header", "index", "append", "replace", "passes", "submit", "subgraph", "draw",
}
pats = json.load(open(src))
out, dropped = [], []
for p in pats:
    s = p["pattern"]
    m = re.search(r"#([A-Za-z_]\w*)\?", s)
    if m and m.group(1) in GENERIC:
        s = s.replace(m.group(0), f"#{m.group(1)}")
        dropped.append((p["changelogId"], s))
    out.append({**p, "pattern": s})
json.dump(out, open(dst, "w"), indent=2)
print(f"{len(dropped)} '?' removed; {sum('?' in p['pattern'] for p in out)} '?' kept")
for cid, s in dropped:
    print(f"  BC{cid}: {s}")
