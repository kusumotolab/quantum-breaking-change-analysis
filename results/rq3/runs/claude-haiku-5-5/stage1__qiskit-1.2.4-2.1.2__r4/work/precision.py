import json, re, sys
src, dst = sys.argv[1], sys.argv[2]
# member names too generic to keep the untraced-receiver match (matches unrelated objects)
GENERIC = {"condition", "duration", "unit", "draw", "cast", "definition"}
pats = json.load(open(src))
changed = []
for entry in pats:
    m = re.match(r"^(\S+) (\S+?)#([A-Za-z_]\w*)\?(.*)$", entry["pattern"])
    if m and m.group(3) in GENERIC:
        new = f"{m.group(1)} {m.group(2)}#{m.group(3)}{m.group(4)}"
        changed.append((entry["changelogId"], entry["pattern"], new))
        entry["pattern"] = new
json.dump(pats, open(dst, "w"), indent=2)
open(dst, "a").write("\n")
print(f"{len(changed)} patterns lost '?'")
for cid, old, new in changed:
    print(cid, old, "->", new)
