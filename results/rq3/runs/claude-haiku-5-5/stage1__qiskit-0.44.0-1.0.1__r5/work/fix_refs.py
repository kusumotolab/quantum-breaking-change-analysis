import json, re, sys
path, listing = sys.argv[1], sys.argv[2]
real = [l.strip() for l in open(listing)]
fix = {
  "releasenotes/notes/0.45/deprecate-algorithms-7149dee2da586549.yaml": "releasenotes/notes/0.25/deprecate-algorithms-7149dee2da586549.yaml",
  "releasenotes/notes/0.45/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml": "releasenotes/notes/0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml",
}
text = open(path).read()
for p in re.findall(r"releasenotes/notes/[^\s()\"]+?\.yaml", text):
    if p in real or p in fix:
        continue
    stem = p.split("/")[-1][:-5]
    base = re.sub(r"-[0-9a-f]{16}$", "", stem)
    cands = [r for r in real if r.split("/")[-1].startswith(base + "-") or r.split("/")[-1] == stem + ".yaml"]
    if len(cands) == 1:
        fix[p] = cands[0]
for old, new in fix.items():
    text = text.replace(old, new)
open(path, "w").write(text)
json.loads(text)
print("rewrote", len(fix), "paths; JSON still parses")
