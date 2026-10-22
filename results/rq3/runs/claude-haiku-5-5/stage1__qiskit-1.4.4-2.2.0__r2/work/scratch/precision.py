import json, sys
src, dst = sys.argv[1], sys.argv[2]
pats = json.load(open(src))
# Specific member names on objects that clients often receive untyped
# (backends, Targets, DAGs, Instructions, QuantumCircuits). Generic names
# (params, control, condition, duration, unit, sort_key, configuration,
# cast, copy_empty_like, assemble) stay strict.
add_q = {
    "qiskit.circuit.QuantumCircuit#add_calibration",
    "qiskit.circuit.QuantumCircuit#has_calibration_for",
    "qiskit.circuit.QuantumCircuit#measure_active",
    "qiskit.circuit.QuantumCircuit#cbit_argument_conversion",
    "qiskit.circuit.QuantumCircuit#qbit_argument_conversion",
    "qiskit.circuit.QuantumCircuit#cls_instances",
    "qiskit.circuit.QuantumCircuit#cls_prefix",
    "qiskit.providers.BackendV2#instruction_schedule_map",
    "qiskit.providers.BackendV2#drive_channel",
    "qiskit.providers.BackendV2#measure_channel",
    "qiskit.providers.BackendV2#acquire_channel",
    "qiskit.providers.BackendV2#control_channel",
    "qiskit.transpiler.Target#has_calibration",
    "qiskit.transpiler.Target#instruction_schedule_map",
    "qiskit.transpiler.Target#update_from_instruction_schedule_map",
    "qiskit.transpiler.Target#target_to_backend_properties",
    "qiskit.circuit.Instruction#condition_bits",
    "qiskit.dagcircuit.DAGCircuit#control_flow_op_nodes",
    "qiskit.providers.basic_provider.BasicSimulator#run_experiment",
}
changed = []
out = []
for e in pats:
    p = e["pattern"]
    head, target = p.split(" ", 1)
    base = target.split(" ")[0]
    if base in add_q and not base.endswith("?"):
        new = p.replace(base, base + "?", 1)
        changed.append((e["changelogId"], p, new))
        e = dict(e, pattern=new)
    out.append(e)
json.dump(out, open(dst, "w"), indent=2)
print("changed", len(changed), "of", len(pats))
for c in changed:
    print(c[0], c[2])
