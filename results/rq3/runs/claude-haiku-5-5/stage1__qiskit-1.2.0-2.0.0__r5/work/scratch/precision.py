import json
import sys

src, dst = sys.argv[1], sys.argv[2]
with open(src, encoding="utf-8") as f:
    data = json.load(f)
# Decisions (see handoff notes): drop '?' only where the member name is generic.
DROP_QUESTION = {"ref qiskit.circuit.Instruction#assemble?"}
changed = []
for entry in data:
    if entry["pattern"] in DROP_QUESTION:
        changed.append((entry["changelogId"], entry["pattern"]))
        entry["pattern"] = entry["pattern"].rstrip("?")
with open(dst, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write("\n")
print("changed:", changed, "total:", len(data))
