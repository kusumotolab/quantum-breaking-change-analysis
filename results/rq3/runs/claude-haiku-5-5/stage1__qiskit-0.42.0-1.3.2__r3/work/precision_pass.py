import json
import pathlib
import sys

WORK = pathlib.Path(sys.argv[1])
locator = json.loads((WORK / "locator.json").read_text())

# '?' stays for names that are specific to the library (snapshot, squ, iso, qasm, ...).
# It is removed for generic member names where an untraced receiver would match unrelated objects:
# diagonal, i, header, register/index (Bit), condition (DAGDepNode).
GENERIC = {
    "ref qiskit.circuit.QuantumCircuit#diagonal?": "ref qiskit.circuit.QuantumCircuit#diagonal",
    "ref qiskit.circuit.QuantumCircuit#i?": "ref qiskit.circuit.QuantumCircuit#i",
    "read qiskit.circuit.QuantumCircuit#header?": "read qiskit.circuit.QuantumCircuit#header",
    "read qiskit.circuit.Bit#register?": "read qiskit.circuit.Bit#register",
    "read qiskit.circuit.Bit#index?": "read qiskit.circuit.Bit#index",
    "read qiskit.dagcircuit.DAGDepNode#condition?": "read qiskit.dagcircuit.DAGDepNode#condition",
}
edited = []
out = []
for entry in locator:
    new = dict(entry)
    if entry["pattern"] in GENERIC:
        new["pattern"] = GENERIC[entry["pattern"]]
        edited.append((entry["changelogId"], entry["pattern"], new["pattern"]))
    out.append(new)

assert len(out) == len(locator)
assert all(a["changelogId"] == b["changelogId"] for a, b in zip(out, locator))
(WORK / "locatorN.json").write_text(json.dumps(out, indent=2) + "\n")
for e in edited:
    print("BC", e[0], ":", e[1], "->", e[2])
print(f"{len(edited)} patterns de-uncertained; {sum('?' in p['pattern'] for p in out)} still carry '?'")
