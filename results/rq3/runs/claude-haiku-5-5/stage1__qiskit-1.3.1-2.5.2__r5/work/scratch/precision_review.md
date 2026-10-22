# Precision pass (locator -> locatorN)

Every `?` (uncertain=true) member pattern was reviewed. None was removed.

Rule applied: drop `?` only for generic member names (run, data, result, name, get, size, append)
or when the receiver is always reached through a direct import. Every member name flagged `?`
here is specific to Qiskit (c_if, condition_bits, control_flow_op_nodes, measure_active,
calibrations, has_calibration_for, add_calibration, instruction_schedule_map, drive_channel,
measure_channel, acquire_channel, control_channel, has_calibration, get_calibration,
update_from_instruction_schedule_map, target_to_backend_properties, run_experiment,
cbit_argument_conversion, qbit_argument_conversion, cls_instances, cls_prefix), and the receivers
(DAG and circuit parameters of pass `run` methods, backend parameters, circuits passed into helpers)
are often untraced by the per-file resolver. Keeping `?` is the recall-safe choice.

Generic member names are already `uncertain: false` in bc_final_list.json, so they match only on
receivers traced to the class: Instruction/Gate duration and unit and condition, Gate.control,
QuantumCircuit.cast, CircuitInstruction.params, BlueprintCircuit.copy_empty_like,
SparsePauliOp.assign_parameters, BasicSimulator.configuration.

Filters (omits / kw) were reviewed against the source at both tags; see the BC descriptions.
Omits filters appear only where a single name or an AND of names selects exactly the affected calls.
