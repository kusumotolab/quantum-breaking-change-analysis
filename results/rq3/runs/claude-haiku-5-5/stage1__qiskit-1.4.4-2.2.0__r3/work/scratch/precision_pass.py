"""Precision pass: drop `?` only where the member name is generic (see locator-language.md)."""
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
# (changelogId, pattern) pairs whose untraced-receiver match is not worth keeping
DROP = {
    (1, "ref qiskit.circuit.QuantumCircuit#calibrations?"),
    (1, "ref qiskit.QuantumCircuit#calibrations?"),
    (13, "read qiskit.circuit.Instruction#duration?"),
    (13, "read qiskit.circuit.Instruction#unit?"),
    (13, "read qiskit.circuit.Instruction#condition?"),
    (14, "ref qiskit.circuit.Instruction#assemble?"),
    (14, "ref qiskit.circuit.Gate#assemble?"),
    (32, "ref qiskit.providers.basic_provider.BasicSimulator#configuration?"),
    (32, "ref qiskit.providers.basic_provider.basic_simulator.BasicSimulator#configuration?"),
    (56, "call qiskit.quantum_info.SparsePauliOp#assign_parameters?"),
    (56, "read qiskit.quantum_info.SparsePauliOp#assign_parameters?"),
}
patterns = json.load(open(src))
out, dropped = [], 0
for p in patterns:
    key = (p["changelogId"], p["pattern"])
    if key in DROP:
        p = {"pattern": p["pattern"][:-1], "changelogId": p["changelogId"]}
        dropped += 1
    out.append(p)
missing = DROP - {(p["changelogId"], p["pattern"]) for p in patterns}
assert not missing, f"no such pattern: {missing}"
json.dump(out, open(dst, "w"), indent=2)
open(dst, "a").write("\n")
print(f"dropped ? on {dropped} patterns; wrote {len(out)} to {dst}")
