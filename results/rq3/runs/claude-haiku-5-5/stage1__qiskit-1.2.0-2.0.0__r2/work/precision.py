"""Precision pass: locator.json -> locatorN.json.

Only the `pattern` strings are edited; the array, changelogIds and order are kept.
Each `?` (untraced receiver) is kept or removed by the rule in
references/locator-language.md:
  - remove it when the member name is generic (it would match unrelated objects);
  - keep it when the member name is specific to the library.
"""
import json
import sys

# (changelogId, pattern with '?') -> reason it is removed
REMOVE_QUESTION_MARK = {
    (1, "ref qiskit.circuit.QuantumCircuit#calibrations?"): "generic member name 'calibrations'",
    (1, "ref qiskit.dagcircuit.DAGCircuit#calibrations?"): "generic member name 'calibrations'",
    (17, "ref qiskit.providers.basic_provider.BasicSimulator#configuration?"): "generic member name 'configuration'",
    (28, "ref qiskit.circuit.Instruction#condition?"): "generic member name 'condition' (IfElseOp also has it)",
    (28, "ref qiskit.circuit.instruction.Instruction#condition?"): "generic member name 'condition'",
    (29, "ref qiskit.circuit.Instruction#duration?"): "generic member name 'duration'",
    (29, "ref qiskit.circuit.Instruction#unit?"): "generic member name 'unit'",
    (29, "ref qiskit.circuit.instruction.Instruction#duration?"): "generic member name 'duration'",
    (29, "ref qiskit.circuit.instruction.Instruction#unit?"): "generic member name 'unit'",
    (33, "ref qiskit.circuit.QuantumCircuit#cast?"): "generic member name 'cast'",
    (40, "call qiskit.circuit.QuantumCircuit#draw? omits:idle_wires@9"): "generic member name 'draw'",
}

src, dst = sys.argv[1], sys.argv[2]
with open(src, encoding="utf-8") as f:
    patterns = json.load(f)

seen = set()
for entry in patterns:
    key = (entry["changelogId"], entry["pattern"])
    if key in REMOVE_QUESTION_MARK:
        entry["pattern"] = entry["pattern"].replace("?", "", 1) if "#" in entry["pattern"] else entry["pattern"]
        seen.add(key)

missing = set(REMOVE_QUESTION_MARK) - seen
if missing:
    raise SystemExit(f"rule keys not found in {src}: {sorted(missing)}")

with open(dst, "w", encoding="utf-8") as f:
    json.dump(patterns, f, indent=2, ensure_ascii=False)
    f.write("\n")

kept_q = sum(1 for p in patterns if "?" in p["pattern"])
print(f"removed {len(seen)} '?' marks; {kept_q} patterns keep '?'; {len(patterns)} total")
