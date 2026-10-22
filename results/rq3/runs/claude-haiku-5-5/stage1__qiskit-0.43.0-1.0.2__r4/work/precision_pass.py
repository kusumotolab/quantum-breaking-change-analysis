"""Precision pass: drop the untraced-receiver '?' where the member name is generic.

Kept '?' (specific library names): bind_parameters, cnot, toffoli, fredkin, mct, extension_lib,
aquire_alignment, scoped_parameters, search_parameters.
Dropped '?' (generic names that would match unrelated objects): PassManager.passes,
Instruction.qasm, QuantumCircuit.qasm, QuantumCircuit.header.
"""
import json
import sys
from pathlib import Path

WORK = Path(sys.argv[1])
GENERIC = (
    "read qiskit.transpiler.PassManager#passes?",
    "ref qiskit.circuit.Instruction#qasm?",
    "ref qiskit.circuit.QuantumCircuit#qasm?",
    "read qiskit.circuit.QuantumCircuit#header?",
)
src = json.loads((WORK / "locator.json").read_text())
out = []
for entry in src:
    p = entry["pattern"]
    if p in GENERIC:
        entry = dict(entry, pattern=p[:-1])
    out.append(entry)
assert len(out) == len(src)
assert all(a["changelogId"] == b["changelogId"] for a, b in zip(src, out))
(WORK / "locator2.json").write_text(json.dumps(out, indent=2) + "\n")
print("dropped:", sum(a["pattern"] != b["pattern"] for a, b in zip(src, out)),
      "still uncertain:", sum("?" in e["pattern"] for e in out))
