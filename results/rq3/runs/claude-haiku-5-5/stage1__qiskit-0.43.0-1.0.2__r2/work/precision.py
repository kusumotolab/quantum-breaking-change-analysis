"""Precision pass: decide each `?` (untraced receiver) in locator.json, write locatorN.json.

Keep `?` for library-specific member names that clients may reach through
untraced receivers (qasm, bind_parameters, cnot, convert_*, aquire_alignment, ...).
Drop `?` for generic member names that would match unrelated objects in a client
(control, snapshot). Only `pattern` strings change; the array and order are kept.
Run with python -I.
"""
import json
import os
import re

WORK = os.path.dirname(os.path.abspath(__file__))
GENERIC = {"control", "snapshot"}

with open(os.path.join(WORK, "locator.json"), encoding="utf-8") as fh:
    patterns = json.load(fh)

changed = []
for entry in patterns:
    pat = entry["pattern"]
    m = re.search(r"#([A-Za-z_][A-Za-z0-9_]*)\?", pat)
    if m and m.group(1) in GENERIC:
        new = pat.replace(f"#{m.group(1)}?", f"#{m.group(1)}")
        changed.append((entry["changelogId"], pat, new))
        entry["pattern"] = new

with open(os.path.join(WORK, "locatorN.json"), "w", encoding="utf-8") as fh:
    json.dump(patterns, fh, indent=2)
    fh.write("\n")

print(f"{len(patterns)} patterns; {len(changed)} `?` removed:")
for cid, old, new in changed:
    print(f"  BC {cid}: {old} -> {new}")
print("remaining `?`:", sum("?" in p["pattern"] for p in patterns))
