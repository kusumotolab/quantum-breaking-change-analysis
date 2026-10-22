"""Precision pass: drop the '?' (untraced-receiver) suffix only for generic member names.
Only the 'pattern' strings change; the array and every other key stay identical."""
import json
import sys

SRC, DST = sys.argv[1], sys.argv[2]
# member names that are generic across libraries: a '?' would match unrelated objects everywhere
GENERIC = {
    "to_json": {4},          # json-named methods exist on many libraries' objects (e.g. DataFrame)
    "from_json": {4},
    "sample": {10},          # every sampler/library has .sample(); '?' would hit any untraced receiver
    "normalize": {16},       # common method name on arbitrary objects
    "linear": {17},          # generic attribute name
    "quadratic": {17},
    "adj": {17},             # generic attribute name
}
rows = json.load(open(SRC))
changed = []
for row in rows:
    pat = row["pattern"]
    if not pat.endswith("?"):
        continue
    head, _, member_part = pat.partition("#")
    member = member_part.split(" ")[0].rstrip("?")
    if member in GENERIC and row["changelogId"] in GENERIC[member]:
        row["pattern"] = pat[:-1] if " " not in pat else pat.replace(f"#{member}?", f"#{member}", 1)
        changed.append((row["changelogId"], row["pattern"]))
json.dump(rows, open(DST, "w"), indent=2)
open(DST, "a").write("\n")
print("removed '?' from", len(changed), "patterns")
for c in changed:
    print("  ", c[0], c[1])
