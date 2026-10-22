"""Precision pass: write locatorN.json from locator.json, editing only `pattern` strings.

Decisions (see mining_notes.md, section 'Precision pass'):
- keep `?` on members whose receivers are often unannotated (Gate, QuantumCircuit, Instruction, BackendV2 channel
  accessors): those objects are passed around without provenance.
- drop `?` on concrete gate classes (XGate ... MCXGate): clients construct these, so the resolver traces them.
- drop `?` on Backend.configuration: a generic name that many unrelated classes define.
"""
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
DROP = {
    ("53", "qiskit.circuit.library.XGate#control?"),
    ("53", "qiskit.circuit.library.CXGate#control?"),
    ("53", "qiskit.circuit.library.CCXGate#control?"),
    ("53", "qiskit.circuit.library.C3XGate#control?"),
    ("53", "qiskit.circuit.library.C4XGate#control?"),
    ("53", "qiskit.circuit.library.MCXGate#control?"),
    ("27", "qiskit.providers.Backend#configuration?"),
}
with open(src, encoding="utf-8") as fh:
    locator = json.load(fh)
seen = set()
for entry in locator:
    key = (str(entry["changelogId"]), entry["pattern"].split(" ", 1)[0] + " " + entry["pattern"].split(" ", 1)[1].split(" ")[0])
    old = entry["pattern"]
    for bc_id, text in DROP:
        if str(entry["changelogId"]) == bc_id:
            kind_target = old.split(" ", 1)[1].split(" ")[0]
            if kind_target == text.split(" ", 1)[0] or kind_target == text:
                pass
    cid = str(entry["changelogId"])
    target = old.split(" ", 1)[1].split(" ")[0]
    if (cid, target) in DROP:
        entry["pattern"] = old.replace(target, target[:-1], 1)
        seen.add((cid, target))
missing = {d for d in DROP} - seen
if missing:
    sys.exit(f"unmatched precision edits: {sorted(missing)}")
with open(dst, "w", encoding="utf-8") as fh:
    json.dump(locator, fh, indent=2)
    fh.write("\n")
print(f"wrote {dst}: {len(locator)} patterns, {len(seen)} edits")
