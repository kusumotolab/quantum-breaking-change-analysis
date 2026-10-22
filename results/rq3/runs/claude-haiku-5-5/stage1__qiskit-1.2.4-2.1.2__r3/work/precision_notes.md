# Precision pass (locator1.json from locator.json)

Rule: keep `?` (untraced receiver) on library-specific member names, because
their receivers often arrive without provenance (function parameters,
`backend.target`, chained calls). Remove `?` only for generic member names.

Kept `?`: BackendV2 pulse accessors (BC 16), Target calibration/schedule methods
(BC 17), QuantumCircuit/DAGCircuit has_calibration_for/add_calibration (BC 18),
Instruction/Gate/InstructionSet c_if and condition_bits (BC 33), DAGNode.sort_key
(BC 37), qbit/cbit_argument_conversion (BC 40), BasicSimulator.run_experiment
(BC 45), control_flow_op_nodes (BC 47), BlueprintCircuit.copy_empty_like (BC 48).

Removed `?` (4 patterns): `Instruction#condition` and `Gate#condition` (BC 32),
`Instruction#assemble` (BC 35). `condition` and `assemble` are generic names
that many APIs use, so an untraced match would be mostly noise.
