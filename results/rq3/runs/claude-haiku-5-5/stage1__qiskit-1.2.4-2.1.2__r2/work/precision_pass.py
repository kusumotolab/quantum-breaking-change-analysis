"""Precision pass: write locatorN.json from locator.json (same array, pattern strings only).

A `?` (untraced receiver) is removed where the member name is generic and would match
unrelated objects; it is kept where the name is specific to the library. Each decision is
printed so it can be audited. Scratch helper; run with -I.
Usage: precision_pass.py LOCATOR OUT
"""
import json
import sys

SRC, OUT = sys.argv[1:3]

# Member names that are generic (run, draw, op): drop the untraced-receiver `?`.
GENERIC_MEMBERS = {"op", "draw", "run"}

patterns = json.load(open(SRC))
for entry in patterns:
    text = entry["pattern"]
    head, _, rest = text.partition(" ")
    target = rest.split(" ", 1)[0]
    member = target.split("#", 1)[1].rstrip("?") if "#" in target else None
    if "?" in target and member in GENERIC_MEMBERS:
        entry["pattern"] = text.replace(target, target.replace("?", "", 1), 1)
        print(f"Id {entry['changelogId']}: removed ? from {text!r} -> {entry['pattern']!r} (generic member {member})")

with open(OUT, "w") as fh:
    json.dump(patterns, fh, indent=2)
    fh.write("\n")
kept = sum(1 for p in patterns if "?" in p["pattern"])
print(f"wrote {len(patterns)} patterns to {OUT}; {kept} keep the untraced-receiver ?")
