"""Precision pass: write locatorN.json from locator.json.

Only the `?` on untraced-receiver member patterns changes, and only for member
names too generic to match safely on untraced receivers (the locator-language
rule). Every other pattern is copied unchanged.

Usage: precision_pass.py LOCATOR_IN LOCATOR_OUT
"""
import json
import sys

GENERIC = {"append", "replace", "passes", "run", "draw", "metadata", "header",
           "extension_lib", "register", "index", "submit"}

src, dst = sys.argv[1], sys.argv[2]
patterns = json.load(open(src, encoding="utf-8"))
dropped = {}
kept = 0
for p in patterns:
    head, _, rest = p["pattern"].partition(" ")
    target, sep, filters = rest.partition(" ")
    if target.endswith("?") and "#" in target:
        member = target[:-1].rsplit("#", 1)[1]
        if member in GENERIC:
            p["pattern"] = f"{head} {target[:-1]}" + (f" {filters}" if sep else "")
            dropped[member] = dropped.get(member, 0) + 1
            continue
    if target.endswith("?"):
        kept += 1
with open(dst, "w", encoding="utf-8") as fh:
    json.dump(patterns, fh, indent=2)
    fh.write("\n")
print("removed ? for:", dict(sorted(dropped.items())))
print("patterns:", len(patterns), "kept ? on:", kept)
