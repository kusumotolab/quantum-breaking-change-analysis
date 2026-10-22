import json, sys
f = sys.argv[1]
nb = json.load(open(f))
for ci, c in enumerate(nb["cells"]):
    if c["cell_type"] == "code":
        s = "".join(c["source"])
        if any(k in s for k in ("qml.", "Unitary", "draw", "grouping", "matrix")):
            print(f"[cell {ci}]")
            print(s[:1200])
            print()
