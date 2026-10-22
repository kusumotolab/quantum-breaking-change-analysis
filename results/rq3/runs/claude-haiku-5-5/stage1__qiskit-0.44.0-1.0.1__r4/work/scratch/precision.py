"""Precision pass: write locatorN.json from locator.json (only pattern strings change).

A '?' stays where the member name is specific to the library and receivers are
often untraced (the resolver is per-file). It is removed where the name is
generic and would match unrelated objects everywhere (numpy .diagonal, networkx
.subgraph, dict-like .get, .i/.uc/.iso short names, .header, .snapshot).
usage: precision.py <locator.json> <locatorN.json>
"""
import json
import re
import sys

GENERIC = {"snapshot", "diagonal", "iso", "uc", "i", "header", "subgraph", "get"}
src, dst = sys.argv[1], sys.argv[2]
rows = json.load(open(src))
out, removed, kept = [], set(), set()
for r in rows:
    pat = r["pattern"]
    if pat.endswith("?"):
        member = re.search(r"#(\w+)\?$", pat).group(1)
        if member in GENERIC:
            pat = pat[:-1]
            removed.add(member)
        else:
            kept.add(member)
    out.append({"pattern": pat, "changelogId": r["changelogId"]})
json.dump(out, open(dst, "w"), indent=2)
open(dst, "a").write("\n")
print(f"stripped ? from members {sorted(removed)}; kept ? on {sorted(kept)}")
print(f"{len(out)} patterns; {sum(1 for r in out if r['pattern'].endswith('?'))} still carry ?")
