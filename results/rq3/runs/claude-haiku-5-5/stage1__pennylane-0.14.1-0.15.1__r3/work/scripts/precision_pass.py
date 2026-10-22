"""Precision pass: remove `?` only where the member name is generic. Everything else is copied unchanged."""
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
GENERIC_MEMBERS = {"hessian"}  # generic method name on untraced receivers
patterns = json.load(open(src, encoding="utf-8"))
changed = []
for p in patterns:
    text = p["pattern"]
    if text.endswith("?") and text.split("#")[-1].rstrip("?") in GENERIC_MEMBERS:
        p["pattern"] = text[:-1]
        changed.append((p["changelogId"], text, p["pattern"]))
json.dump(patterns, open(dst, "w", encoding="utf-8"), indent=2)
open(dst, "a", encoding="utf-8").write("\n")
for c in changed:
    print(c)
print("total", len(patterns), "changed", len(changed))
