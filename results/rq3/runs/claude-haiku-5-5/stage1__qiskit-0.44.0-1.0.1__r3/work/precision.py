"""Precision pass: remove the untraced-receiver `?` where the member name is generic.

Generic names match unrelated objects everywhere (see locator-language.md). Names that are
specific to the library (cnot, bind_parameters, qasm, name_format, aquire_alignment, ...) keep `?`.
Only the `pattern` strings change; the array, order and changelogIds stay identical.
"""
import json
import os
import sys

GENERIC = {"snapshot", "diagonal", "hamiltonian", "i", "uc", "iso", "header", "register",
           "index", "passes", "metadata", "get", "draw", "control", "append", "to_dict", "submit"}

src = sys.argv[1]
dst = sys.argv[2]
with open(src) as fh:
    rows = json.load(fh)
removed = []
for row in rows:
    pat = row["pattern"]
    if pat.endswith("?") and "#" in pat:
        member = pat.rsplit("#", 1)[1].rstrip("?").split()[0]
        if member in GENERIC:
            row["pattern"] = pat[:-1]
            removed.append((row["changelogId"], pat, row["pattern"]))
with open(dst, "w") as fh:
    json.dump(rows, fh, indent=2)
    fh.write("\n")
print("rows:", len(rows), "question marks removed:", len(removed))
for r in removed:
    print("  ", r[0], r[1], "->", r[2])
