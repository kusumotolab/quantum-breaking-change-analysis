# Precision pass: drop the untraced-receiver marker '?' where the member name is generic.
import json
import sys

src = sys.argv[1]
dst = sys.argv[2]
with open(src, encoding="utf-8") as fh:
    patterns = json.load(fh)

# (changelogId, pattern-with-?) -> pattern-without-?, with the expected number of hits
drop_marker = {
    (18, "ref qiskit.circuit.QuantumCircuit#calibrations?"): 1,
    (18, "ref qiskit.circuit.quantumcircuit.QuantumCircuit#calibrations?"): 1,
    (19, "ref qiskit.circuit.QuantumCircuit#cast?"): 1,
    (21, "ref qiskit.circuit.Instruction#assemble?"): 1,
    (21, "ref qiskit.circuit.instruction.Instruction#assemble?"): 1,
    (21, "ref qiskit.circuit.Gate#assemble?"): 1,
    (21, "ref qiskit.circuit.gate.Gate#assemble?"): 1,
    (22, "ref qiskit.circuit.Instruction#condition?"): 1,
    (22, "ref qiskit.circuit.Instruction#duration?"): 1,
    (22, "ref qiskit.circuit.Instruction#unit?"): 1,
    (22, "ref qiskit.circuit.instruction.Instruction#condition?"): 1,
    (22, "ref qiskit.circuit.instruction.Instruction#duration?"): 1,
    (22, "ref qiskit.circuit.instruction.Instruction#unit?"): 1,
    (24, "ref qiskit.providers.basic_provider.basic_simulator.BasicSimulator#configuration?"): 1,
    (38, "read qiskit.circuit.library.UnitaryGate#params?"): 1,
}

hits = {key: 0 for key in drop_marker}
out = []
for entry in patterns:
    key = (entry["changelogId"], entry["pattern"])
    if key in hits:
        hits[key] += 1
        entry = dict(entry, pattern=entry["pattern"][:-1])
    out.append(entry)

bad = {k: (drop_marker[k], n) for k, n in hits.items() if n != drop_marker[k]}
if bad:
    raise SystemExit(f"unexpected hit counts: {bad}")
assert len(out) == len(patterns)
with open(dst, "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2)
    fh.write("\n")
kept = sum(1 for e in out if e["pattern"].endswith("?"))
print(f"wrote {dst}: {len(out)} patterns, {sum(hits.values())} markers dropped, {kept} '?' kept")
