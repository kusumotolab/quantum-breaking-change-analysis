"""Precision pass: write locator2.json from locator.json (only `pattern` strings change).

A `?` (match on an untraced receiver) is kept for specific member names, where a hit
on an unrelated object is unlikely. It is removed for generic names, which would match
unrelated objects everywhere (the locator-language.md rule): either a common Python
method name or a common attribute name.
"""
import json
import re
import sys

GENERIC = {
    # common method / attribute names on unrelated objects
    "append", "replace", "passes", "run", "submit", "register", "index", "label",
    "duration", "unit", "condition", "header", "diagonal", "uc", "i",
}

src, dst = sys.argv[1], sys.argv[2]
entries = json.load(open(src, encoding="utf-8"))
removed, kept = {}, {}
out = []
for e in entries:
    pat = e["pattern"]
    m = re.search(r"#(\w+)\?", pat)
    if m:
        member = m.group(1)
        if member in GENERIC:
            pat = pat.replace(f"#{member}?", f"#{member}")
            removed[member] = removed.get(member, 0) + 1
        else:
            kept[member] = kept.get(member, 0) + 1
    out.append({"pattern": pat, "changelogId": e["changelogId"]})
json.dump(out, open(dst, "w", encoding="utf-8"), indent=2)
open(dst, "a", encoding="utf-8").write("\n")
print("removed ? :", sorted(removed.items()))
print("kept ?    :", sorted(kept.items()))
print(f"{len(out)} entries, same order and changelogIds as {src}")
