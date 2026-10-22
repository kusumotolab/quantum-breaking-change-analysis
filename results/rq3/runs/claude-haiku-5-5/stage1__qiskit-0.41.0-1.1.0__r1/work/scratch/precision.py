"""Precision pass over the transformer's output.

The transformer puts `?` on every member pattern (uncertain: true). This pass keeps `?` only where the
member name is specific to the library, so an untraced receiver is worth matching. Generic names
(append, control, condition, diagonal, ...) lose the `?`, because untraced receivers of those names
are mostly unrelated objects. Only `?` is ever removed, which is what handoff.py validate enforces.
"""
import json
import sys

SRC, DST = sys.argv[1], sys.argv[2]
SPECIFIC = {
    "bind_parameters", "cnot", "toffoli", "fredkin", "mct",
    "snapshot", "squ", "hamiltonian", "isometry", "ucrx", "ucry", "ucrz",
    "aquire_alignment", "name_format", "num_ancilla_qubits", "scoped_parameters", "search_parameters",
    "apply_operation_back", "apply_operation_front", "qasm",
}
KEEP_BY_KIND = {("write", "qiskit.circuit.QuantumCircuit#metadata")}
out, decisions = [], []
for entry in json.load(open(SRC)):
    pat = entry["pattern"]
    kind, rest = pat.split(" ", 1)
    target = rest.split(" ", 1)[0]          # e.g. qiskit.circuit.QuantumCircuit#bind_parameters?
    bare = target.rstrip("?")
    member = bare.split("#", 1)[1] if "#" in bare else None
    if member is None:
        out.append(entry)
        continue
    keep = member in SPECIFIC or (kind, bare) in KEEP_BY_KIND
    if target.endswith("?") and not keep:
        pat = pat.replace(target, bare, 1)
    decisions.append((entry["changelogId"], kind, bare, "keep ?" if keep else "drop ?"))
    out.append({"pattern": pat, "changelogId": entry["changelogId"]})
json.dump(out, open(DST, "w"), indent=2)
open(DST + ".decisions.txt", "w").write("\n".join("\t".join(map(str, d)) for d in decisions) + "\n")
print("patterns:", len(out), "| member patterns:", len(decisions),
      "| keep ?:", sum(1 for d in decisions if d[3] == "keep ?"), "| drop ?:", sum(1 for d in decisions if d[3] == "drop ?"))
