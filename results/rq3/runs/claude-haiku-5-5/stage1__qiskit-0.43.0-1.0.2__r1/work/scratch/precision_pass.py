import json, sys
from pathlib import Path

# Precision pass: drop '?' only where the member name is generic enough to hit
# unrelated untraced receivers. Every other '?' is kept.
DROP = {"qiskit.circuit.QuantumCircuit#iso", "qiskit.circuit.QuantumCircuit#hamiltonian",
        "qiskit.circuit.QuantumCircuit#snapshot"}

src = json.loads(Path(sys.argv[1]).read_text())
out, dropped = [], []
for p in src:
    pat = p["pattern"]
    if pat.endswith("?") and pat.split(" ", 1)[1][:-1] in DROP:
        pat = pat[:-1]
        dropped.append(pat)
    out.append({"pattern": pat, "changelogId": p["changelogId"]})
Path(sys.argv[2]).write_text(json.dumps(out, indent=2) + "\n")
print("entries:", len(out))
print("'?' removed from:", dropped)
