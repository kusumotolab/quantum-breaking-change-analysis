import json, re, sys
bc = json.load(open(sys.argv[1]))
real = [l.strip() for l in open(sys.argv[2])]
bad = {}
for item in bc["breaking_changes"]:
    for ref in item["Reference"]:
        for m in re.finditer(r"releasenotes/notes/[^\s()]+?\.yaml", ref):
            p = m.group(0)
            if p in real:
                continue
            stem = p.split("/")[-1][:-5]
            base = re.sub(r"-[0-9a-f]{16}$", "", stem)
            cands = [r for r in real if r.split("/")[-1].startswith(base + "-") or r.split("/")[-1] == stem + ".yaml"]
            bad.setdefault(p, cands)
for p, c in sorted(bad.items()):
    print(p, "->", c if c else "NO MATCH")
print("checked; mismatches:", len(bad))
