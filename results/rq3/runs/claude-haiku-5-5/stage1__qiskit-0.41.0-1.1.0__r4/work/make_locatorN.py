"""Precision pass: take `?` off member patterns whose member name is generic.
Only `?` is removed; everything else is the transformer's output (handoff.py checks this)."""
import json
import re

GENERIC = {"i", "diagonal", "iso", "uc", "header", "metadata", "index", "register",
           "submit", "run", "label", "duration", "unit"}
d = json.load(open("locator.json"))
out = []
for x in d:
    p = x["pattern"]
    m = re.search(r"#(\w+)\?", p)
    if m and m.group(1) in GENERIC:
        p = p.replace(m.group(0), "#" + m.group(1), 1)
    out.append({"pattern": p, "changelogId": x["changelogId"]})
with open("locatorN.json", "w") as fh:
    json.dump(out, fh, indent=2)
    fh.write("\n")
print("locatorN patterns", len(out), "with ?", sum("?" in x["pattern"] for x in out))
