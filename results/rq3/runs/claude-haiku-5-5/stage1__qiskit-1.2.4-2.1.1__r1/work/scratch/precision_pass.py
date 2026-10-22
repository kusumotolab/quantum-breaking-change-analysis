# Precision pass: drops the `?` (untraced receiver) mark only where the member name is generic.
import json, sys
src, dst = sys.argv[1], sys.argv[2]
generic_members = {"configuration", "condition", "duration", "unit"}
with open(src, encoding="utf-8") as fh:
    patterns = json.load(fh)
removed = []
for entry in patterns:
    pat = entry["pattern"]
    if pat.endswith("?") and "#" in pat:
        member = pat.split("#", 1)[1].rstrip("?")
        if member in generic_members:
            entry["pattern"] = pat[:-1]
            removed.append((entry["changelogId"], pat, entry["pattern"]))
with open(dst, "w", encoding="utf-8") as fh:
    json.dump(patterns, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
for cid, old, new in removed:
    print(f"BC {cid}: {old} -> {new}")
print("removed ? on", len(removed), "of", sum(1 for p in patterns if '?' in p['pattern']) + len(removed), "marked patterns")
