"""Precision pass: drops the `?` (untraced receiver) only where the member name is
generic enough to match unrelated objects. Everything else is written unchanged."""
import json
import sys
from pathlib import Path

GENERIC = {
    "qiskit.circuit.Bit#index", "qiskit.circuit.Bit#register",
    "qiskit.circuit.Clbit#index", "qiskit.circuit.Clbit#register",
    "qiskit.circuit.Qubit#index", "qiskit.circuit.Qubit#register",
    "qiskit.circuit.Instruction#condition", "qiskit.circuit.Instruction#duration",
    "qiskit.circuit.Instruction#label", "qiskit.circuit.Instruction#unit",
    "qiskit.circuit.QuantumCircuit#i", "qiskit.circuit.QuantumCircuit#diagonal",
    "qiskit.circuit.QuantumCircuit#draw",
}
work = Path(sys.argv[1])
pats = json.loads((work / "locator.json").read_text())
out, dropped = [], []
for p in pats:
    text = p["pattern"]
    parts = text.split(" ")
    target = parts[1]
    if target.endswith("?") and target[:-1] in GENERIC:
        parts[1] = target[:-1]
        dropped.append(target[:-1])
        text = " ".join(parts)
    out.append({"pattern": text, "changelogId": p["changelogId"]})
(work / "locator2.json").write_text(json.dumps(out, indent=2) + "\n")
print("patterns:", len(out), "| ? removed from", len(dropped), "patterns")
print("still uncertain:", sum(1 for p in out if "?" in p["pattern"]))
