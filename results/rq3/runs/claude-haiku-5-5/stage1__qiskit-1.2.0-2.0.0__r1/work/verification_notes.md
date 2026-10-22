# Stage 1 verification notes (qiskit 1.2.0 -> 2.0.0)

Every target in bc_final_list.json was checked with work/api_probe.py at both tags (AST, no import).
Result: 0 mismatches; 11 targets were checked by reading Rust or grepping source instead (listed below).

## Candidates examined and NOT carried into bc_final_list.json

- **Bit / Register can no longer be subclassed or instantiated**: release note 2.0 add-bit-register-rust; source contradicts: crates/circuit/src/bit.rs:149 and Register #[pyclass(subclass)] still allow subclassing at 2.0.0
- **DAGCircuit.control_flow_op_nodes returns [] (no 1.2 source)**: method not present at 1.2.0 (no definition in qiskit/ or crates/ at tag 1.2.0), so not applicable to 1.2 clients
- **QuantumCircuit.duration / QuantumCircuit.unit removal**: release note extend-deprecation-duration says not removed; source 2.0.0 keeps QuantumCircuit.duration/unit
- **DAGCircuit.duration removal**: not removed in 2.0.0 (dag_circuit.rs keeps duration/unit); see extend-deprecation-duration note
- **generate_pre_op_passmanager removal**: deprecated only; still exported from preset_passmanagers at 2.0.0
- **MCMT removal (deprecated 2.0 note)**: still present at 2.0.0 (circuit/library/generalized_gates/mcmt.py); deprecation only
- **default routing / translation stage name 'default' alias**: alias for the previous default; no call-level break (2.0 notes default-routing, default-translation-stage)
- **cc-gate-fidelity thresholds (RemoveIdentityEquivalent, CommutationChecker)**: behaviour inside function bodies not compared; not located as a client call
- **PauliEvolution sqrt(X) basis, LieTrotter wrapped gates (1.3)**: decomposition-level changes inside library bodies; not confirmed from the 1.2->2.0 bodies
- **BackendSamplerV2 metadata no longer cleared (1.3)**: behaviour not confirmed from source
- **ResetAfterMeasureSimplification uses IfElseOp**: internal rewrite, no client-visible signature change
- **PassManager.run property_set keyword reserved (2.0 pass-call-as-passmanager)**: only reachable through custom PassManager subclasses; left for Stage 2
- **HighLevelSynthesis layers / SolovayKitaev no longer raises**: behaviour inside bodies; SolovayKitaev change is a relaxation (raising -> no-op), not located
- **Result positional arguments**: kept as entry 'Result constructor arguments are keyword-only'
- **NoramlizeRXAngle (note typo)**: not a real name; NormalizeRXAngle used
- **Target.calibration / Target.target_to_backend_properties (as worded in the note)**: calibration is InstructionProperties.calibration; target_to_backend_properties is a module function

## Manual checks (the probe cannot read Rust-backed classes or re-exported bases)

- Target.has_calibration / get_calibration / instruction_schedule_map / update_from_instruction_schedule_map and InstructionProperties.calibration: absent from qiskit/transpiler/target.py at 2.0.0 (grep), no calibration members in crates/ (grep); the bases BaseTarget and BaseInstructionProperties carry none.
- DAGOpNode.__init__ and DAGOpNode.from_instruction `dag` keyword: 1.2.0 crates/circuit/src/dag_node.rs:78 and :131 are keyword-only dag=None; 2.0.0 dag_node.rs:122 and :222 have no dag.
- sort_key: 1.2.0 dag_node.rs:72 (DAGOpNode), :425 (DAGInNode), :465 (DAGOutNode); none at 2.0.0 (grep). The base DAGNode has none at either tag, so it is not a target.
- DAGCircuit.calibrations / has_calibration_for / add_calibration: absent from crates/circuit/src/dag_circuit.rs at 2.0.0 (grep).
- DAGOpNode.op setter: present at both tags (dag_node.rs set_op). The no-longer-shared-reference behaviour is taken from the 1.3 note and is flagged RequireInfo.

## Notes that are wrong or incomplete as written

- Note 'remove-pulse-calibrations' spells it 'NoramlizeRXAngle'; the real name is NormalizeRXAngle.
- Note 'remove-backend-v1': 'Target.target_to_backend_properties method' is a module-level function.
- Note 'remove-pulse-calibrations': 'Target.calibration' is InstructionProperties.calibration.
- Note 'deprecate-condition_c_if' example uses 'expected.if_test' and 'qc.z(1.c_if(1, 0)'; corrected in the adaptation.
- Note 'remove-stochastic-swap' example keeps layout_method='dense'; the 1.3 note switches it to 'sabre'.
- Note 'vf2-order' describes generate_routing_passmanager, which exists in 1.2.0 (common.py) but is not re-exported; kept with the common.py path.
- Release notes do not mention qiskit.circuit.random_circuit, random_clifford_circuit or the module-level mcrx/mcry/mcrz; these were found by export and source diffs.
