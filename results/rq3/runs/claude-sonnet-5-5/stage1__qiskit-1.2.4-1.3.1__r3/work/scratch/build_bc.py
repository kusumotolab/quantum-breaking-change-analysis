import json
N13 = "releasenotes/notes/1.3/"
def T(fqns, members=(None,), unc=()):
    out = []
    for f in fqns:
        for m in members:
            t = {"fqn": f, "member": m}
            if m is not None:
                t["uncertain"] = m in unc
            out.append(t)
    return out
QC = ["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit", "qiskit.QuantumCircuit"]
INS = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"]
DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
DEP = ["qiskit.dagcircuit.DAGDependency", "qiskit.dagcircuit.dagdependency.DAGDependency"]
TGT = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
BV2 = ["qiskit.providers.BackendV2", "qiskit.providers.backend.BackendV2"]
bcs = []
def add(desc, ref, obj, adapt, bct=None, req=False, reqinfo=""):
    bcs.append({"Id": len(bcs), "Reference": ref, "BC_description": desc, "bc_type": bct,
                "Changed_object": obj, "Adaptation_method": adapt,
                "RequireInfo": reqinfo, "RequireInfoFlag": req})

# 0 condition / c_if
add("Qiskit 1.3.0 deprecates Instruction.condition, Instruction.condition_bits and Instruction.c_if (and InstructionSet.c_if), to be removed in 2.0. Confirmed: @deprecate_func(since='1.3.0', removal_timeline='in 2.0.0') on these members in qiskit/circuit/instruction.py and instructionset.py at tag 1.3.1, absent at 1.2.4. Existing code keeps working but emits DeprecationWarning (an error where warnings are errors).",
    [N13+"deprecate-condition_c_if-9548e5522814fe9c.yaml", "commit c6efb76c2 (#13223)"],
    {"type": "reference", "targets": T(INS, ("c_if", "condition", "condition_bits"), unc=("c_if",)) + T(["qiskit.circuit.InstructionSet", "qiskit.circuit.instructionset.InstructionSet"], ("c_if",), unc=("c_if",))},
    "Before: qc.x(0).c_if(0, 1)  After: with qc.if_test((qc.clbits[0], True)):\n    qc.x(0)  (from the release note). ConvertConditionsToIfOps can convert existing circuits.",
    "method_removal")
# 1 ConvertConditionsToIfOps
add("Qiskit 1.3.0 deprecates the transpiler pass ConvertConditionsToIfOps (removal in 2.0) because Instruction.condition is deprecated. Confirmed @deprecate_func(since='1.3.0') in qiskit/transpiler/passes/utils/convert_conditions_to_if_ops.py at 1.3.1.",
    [N13+"deprecate-condition_c_if-9548e5522814fe9c.yaml"],
    {"type": "reference", "targets": T(["qiskit.transpiler.passes.ConvertConditionsToIfOps", "qiskit.transpiler.passes.utils.ConvertConditionsToIfOps", "qiskit.transpiler.passes.utils.convert_conditions_to_if_ops.ConvertConditionsToIfOps"])},
    "No replacement pass is documented; the release note recommends rewriting c_if usage with IfElseOp / QuantumCircuit.if_test (see BC 0). Use the pass only as a transitional converter.",
    "class_removal", True, "Release note names no replacement for the pass itself, only for the c_if data model; the pass is still present at 1.3.1.")
# 2 unit/duration
add("Qiskit 1.3.0 deprecates QuantumCircuit.unit/duration, DAGCircuit.unit/duration, and Instruction.unit/duration (removal in 2.0). Confirmed: @deprecate_func(..., is_property=True) on QuantumCircuit.duration/unit (quantumcircuit.py:1159-1171) and Instruction.duration/unit (instruction.py:361-373) at 1.3.1; DAGCircuit emits the warning from crates/circuit/src/dag_circuit.rs. Delay.unit is separately deprecated.",
    [N13+"deprecate-unit-duration-48b76c957bac5691.yaml", "commits e3f5c25b2 (#13224), ec3f80155 (#13247)"],
    {"type": "reference", "targets": T(QC + DAG + INS + ["qiskit.circuit.Delay", "qiskit.circuit.delay.Delay"], ("unit", "duration"))},
    "Before: inst.duration = 100  After: set the duration in the Target: target['x'][(0,)].duration = seconds (InstructionProperties.duration, unit is always seconds), per the release note.",
    "field_removal", True,
    "The deprecated 'unit'/'duration' constructor arguments of Instruction and subclasses are not captured as call patterns: matching every Instruction()/gate constructor call would be unselective, and the release note gives no argument filter.")
# 3 pulse module
add("Qiskit 1.3.0 deprecates the whole qiskit.pulse package (removal in 2.0; it moves to Qiskit Dynamics). Confirmed: every public pulse function/class is wrapped by deprecate_pulse_func / deprecate_pulse_dependency (qiskit/utils/deprecate_pulse.py, qiskit/pulse/builder.py, channels.py, ...) at 1.3.1. Qiskit 1.x keeps supporting it until end of life.",
    [N13+"deprecate-pulse-package-07a621be1db7fa30.yaml", "commit 056f2865c (#13164)"],
    {"type": "reference", "targets": T(["qiskit.pulse"])},
    "No in-Qiskit replacement; the release note says the package moves to https://github.com/qiskit-community/qiskit-dynamics. Pin Qiskit 1.x or migrate to Qiskit Dynamics.",
    None)
# 4 calibrations
add("Qiskit 1.3.0 deprecates the pulse-calibration API of circuits: QuantumCircuit.calibrations, has_calibration_for, add_calibration; DAGCircuit.calibrations/has_calibration_for/add_calibration; DAGDependency.calibrations. Confirmed via deprecate_pulse_dependency on quantumcircuit.py (1346-1378, 6509), dagdependency.py (150-160) and pulse deprecation warnings in crates/circuit/src/dag_circuit.rs at 1.3.1.",
    [N13+"deprecate-pulse-package-07a621be1db7fa30.yaml (deprecations_circuits)"],
    {"type": "reference", "targets": T(QC + DAG, ("calibrations", "has_calibration_for", "add_calibration")) + T(DEP, ("calibrations",))},
    "No replacement in Qiskit; calibrations move with the pulse package to Qiskit Dynamics.", None)
# 5 Target pulse + passes
add("Qiskit 1.3.0 deprecates Target.update_from_instruction_schedule_map, has_calibration, get_calibration, instruction_schedule_map, and the passes PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, EchoRZXWeylDecomposition. Confirmed the Target methods exist at 1.3.1 (target.py:466,624,655,684) with pulse deprecation decorators.",
    [N13+"deprecate-pulse-package-07a621be1db7fa30.yaml (deprecations_transpiler)", "commit 5e39fc10b (#13366)"],
    {"type": "reference", "targets": T(TGT, ("update_from_instruction_schedule_map", "has_calibration", "get_calibration", "instruction_schedule_map")) + T([
        "qiskit.transpiler.passes.PulseGates", "qiskit.transpiler.passes.ValidatePulseGates", "qiskit.transpiler.passes.RXCalibrationBuilder",
        "qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.EchoRZXWeylDecomposition",
        "qiskit.transpiler.passes.calibration", "qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition"])},
    "No replacement in Qiskit; the pulse-related functionality moves to Qiskit Dynamics.", None)
# 6 BackendV2 channel methods
add("Qiskit 1.3.0 deprecates the pulse-related methods of BackendV2 (instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel), the corresponding channel methods of BackendV2Converter and GenericBackendV2, and the pulse_channels / calibrate_instructions arguments of the BackendV2 initializer. Confirmed in backend.py:489-583, backend_compat.py:455-467, generic_backend_v2.py:1005-1029 at 1.3.1.",
    [N13+"deprecate-pulse-package-07a621be1db7fa30.yaml (deprecations_providers)"],
    {"type": "reference", "targets": T(BV2 + ["qiskit.providers.BackendV2Converter", "qiskit.providers.backend_compat.BackendV2Converter", "qiskit.providers.fake_provider.GenericBackendV2", "qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"], ("instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"))},
    "No replacement in Qiskit.", None, True,
    "The deprecated pulse_channels / calibrate_instructions initializer arguments, and the defaults argument of convert_to_target, are not located: the notes give no argument-condition filter evidence beyond argument presence, and subclass constructors vary.")
# 7 inst_map args
add("Qiskit 1.3.0 deprecates the inst_map argument of transpile, generate_preset_pass_manager, Target.from_configuration, the PassManagerConfig initializer and preset_passmanagers.common.generate_scheduling, and the calibration argument of InstructionProperties. Confirmed for transpile and generate_preset_pass_manager via @deprecate_pulse_arg('inst_map', predicate=inst_map is not None).",
    [N13+"deprecate-pulse-package-07a621be1db7fa30.yaml (deprecations_transpiler)"],
    {"type": "call", "targets": T(["qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.common.generate_scheduling"]) +
        T(TGT, ("from_configuration",)) + T(["qiskit.transpiler.PassManagerConfig", "qiskit.transpiler.passmanager_config.PassManagerConfig", "qiskit.transpiler.target.InstructionProperties", "qiskit.transpiler.InstructionProperties"], ("__init__",))},
    "Drop the inst_map / calibration argument; no replacement in Qiskit.", "optional_param_removal", True,
    "Only a subset of these callables were source-checked (transpile, generate_preset_pass_manager); no argFilter written because inst_map may be passed positionally. Call sites are located unfiltered; the client must check whether inst_map/calibration is actually passed.")
# 8 compiler/scheduler
add("Qiskit 1.3.0 deprecates pulse scheduling entry points: qiskit.compiler.schedule, qiskit.compiler.sequence, qiskit.assembler.assemble_schedules, qiskit.scheduler.methods.as_soon_as_possible / as_late_as_possible, qiskit.scheduler.schedule_circuit.schedule_circuit and qiskit.scheduler.ScheduleConfig. Confirmed deprecate_pulse_dependency on compiler/scheduler.py:39, sequencer.py:27, assemble_schedules.py:28, scheduler/config.py:25, scheduler/methods/basic.py at 1.3.1.",
    [N13+"deprecate-pulse-package-07a621be1db7fa30.yaml (deprecations_misc)"],
    {"type": "reference", "targets": T(["qiskit.compiler.schedule", "qiskit.compiler.sequence", "qiskit.assembler.assemble_schedules", "qiskit.scheduler.methods.as_soon_as_possible", "qiskit.scheduler.methods.as_late_as_possible", "qiskit.scheduler.schedule_circuit.schedule_circuit", "qiskit.scheduler.ScheduleConfig"])},
    "No replacement in Qiskit; moves to Qiskit Dynamics.", None)
# 9 deprecated transpile args
add("Qiskit 1.3.0 deprecates the instruction_durations, timing_constraints and backend_properties arguments of transpile and generate_preset_pass_manager in favour of a Target (removal in 2.0). Confirmed: @deprecate_arg for each name on both functions at 1.3.1 (compiler/transpiler.py, generate_preset_pass_manager.py).",
    [N13+"fixes_13306-f9883a733491a72f.yaml", "commit 2d0e28f31 (#13338)"],
    {"type": "call", "targets": T(["qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"])},
    "Before: transpile(qc, instruction_durations=d, timing_constraints=t, backend_properties=p)  After: target = Target.from_configuration(..., instruction_durations=d, timing_constraints=t, backend_properties=p); transpile(qc, target=target)",
    "optional_param_removal", False, "")
# 10 custom basis gates
add("Qiskit 1.3.0 deprecates passing custom (non-standard) gates through basis_gates in transpile and generate_preset_pass_manager (removal in 2.0). Confirmed a DeprecationWarning in generate_preset_pass_manager.py:~507 at 1.3.1. Only calls whose basis_gates contain custom gates are affected, which is a value condition and cannot be expressed as an argFilter.",
    [N13+"deprecate-custom-basis-gates-transpile-e4b5893377f23acb.yaml", "commits 3be806dc0 (#13394), 3b8f523c7"],
    {"type": "call", "targets": T(["qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"])},
    "Before: transpile(qc, basis_gates=['my_x','cx'])  After: target = Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, custom_name_mapping={'my_x': XGate()}); transpile(qc, target=target)",
    None, False, "")
# 11 StochasticSwap
add("Qiskit 1.3.0 deprecates the StochasticSwap routing pass (removal in 2.0), superseded by SabreSwap, and routing_method='stochastic'. Confirmed @deprecate_func(since='1.3') on StochasticSwap.__init__ at 1.3.1.",
    [N13+"deprecate-StochasticSwap-451f46b273602b7b.yaml", "commit d430e586f (#12983)"],
    {"type": "reference", "targets": T(["qiskit.transpiler.passes.StochasticSwap", "qiskit.transpiler.passes.routing.StochasticSwap", "qiskit.transpiler.passes.routing.stochastic_swap.StochasticSwap"])},
    "Before: PassManager(StochasticSwap(coupling, 20, 13))  After: PassManager(SabreSwap(backend.target, 'basic')); in transpile use routing_method='sabre', layout_method='sabre' (from the release note). SabreSwap results differ.",
    "class_removal", False, "")
# 12 BasicSimulator.configuration
add("Qiskit 1.3.0 deprecates BasicSimulator.configuration() (removal in 2.0); it returned a legacy BackendConfiguration. Confirmed @deprecate_func at basic_simulator.py:~218 at 1.3.1.",
    [N13+"deprecate-basic-simulator-configuration-9d782925196993e9.yaml", "commit e07becb72 (#13367)"],
    {"type": "reference", "targets": T(["qiskit.providers.basic_provider.BasicSimulator", "qiskit.providers.basic_provider.basic_simulator.BasicSimulator"], ("configuration",))},
    "Use BackendV2 attributes: backend.configuration().n_qubits -> backend.num_qubits; .basis_gates -> backend.target.operation_names; .coupling_map -> backend.target.build_coupling_map(); .backend_name -> backend.name (table in the release note).",
    "method_removal", False, "")
# 13 mitigation
add("Qiskit 1.3.0 deprecates the qiskit.result.mitigation module (LocalReadoutMitigator, CorrelatedReadoutMitigator and utilities; removal in 2.0). Confirmed @deprecate_func on both classes and eight utils in qiskit/result/mitigation/ at 1.3.1.",
    [N13+"deprecate-mitigation-f5f6ef3233b3d726.yaml", "commit 33ed1821b (#13351)"],
    {"type": "reference", "targets": T(["qiskit.result.mitigation", "qiskit.result.LocalReadoutMitigator", "qiskit.result.CorrelatedReadoutMitigator"])},
    "Replaced by the mthree package (https://github.com/Qiskit/qiskit-addon-mthree); the release note gives no API mapping.",
    "class_removal", True, "Release note states mthree supersedes it but gives no concrete Before->After mapping.")
# 14 optimization level default
add("transpile() now defaults to optimization level 2 instead of 1 when optimization_level is not passed (and the user-config default 'transpile_optimization_level' falls back to 2). Confirmed in source: qiskit/compiler/transpiler.py at 1.2.4 `config.get('transpile_optimization_level', 1)`, at 1.3.1 `..., 2)`. generate_preset_pass_manager also gains a default optimization_level=2 (previously required). No release note found for the transpile() default change in notes/1.3; evidence is the source diff only. Outputs of transpile(...) without optimization_level change.",
    ["qiskit/compiler/transpiler.py (diff 1.2.4..1.3.1)", "qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py", "commit c8c53cc6f (#12150)"],
    {"type": "call", "targets": T(["qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"]),
     "argFilters": {"omits": [{"name": "optimization_level", "position": 16}]}},
    "Before: transpile(qc, backend)  (level 1)  After: transpile(qc, backend, optimization_level=1) to keep the old behaviour.",
    "default_value_change", False, "")
# 15 qubits_initially_zero
add("transpile() and generate_preset_pass_manager() now assume qubits start in |0> (new parameter qubits_initially_zero=True), enabling optimisations that assume zero-initialised qubits. Confirmed: parameter added with default True at 1.3.1, absent at 1.2.4.",
    [N13+"hls-with-ancillas-d6792b41dfcf4aac.yaml"],
    {"type": "call", "targets": T(["qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]),
     "argFilters": {"omits": [{"name": "qubits_initially_zero", "position": None}]}},
    "To keep the old assumption pass qubits_initially_zero=False.",
    "optional_param_addition", False, "")
# 16 qpy.dump version
add("qiskit.qpy.dump emits QPY format version 13 by default (was 12), so default payloads cannot be loaded by Qiskit < 1.3.0. Confirmed: QPY_VERSION = 12 at 1.2.4, 13 at 1.3.1 in qiskit/qpy/common.py; dump(version=common.QPY_VERSION).",
    [N13+"add-qpy-v13-3b22ae33045af6c1.yaml"],
    {"type": "call", "targets": T(["qiskit.qpy.dump", "qiskit.qpy.interface.dump"]),
     "argFilters": {"omits": [{"name": "version", "position": 4}]}},
    "Before: qpy.dump(circ, f)  After: qpy.dump(circ, f, version=12) when readers use an older Qiskit.",
    "default_value_change", False, "")
# 17 DAGNode no longer shared
add("With DAGCircuit moved to Rust in 1.3, DAGNode / DAGOpNode objects returned from DAGCircuit methods are fresh Python objects: they compare equal with == but not identical, and mutating them (e.g. node.op = new_op) no longer updates the DAG. Use DAGCircuit.substitute_node / substitute_node_with_dag. Confirmed dag_circuit.rs is the implementation at 1.3.1.",
    [N13+"dag-oxide-60b3d7219cb21703.yaml"],
    {"type": "write", "targets": T(["qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.dagnode.DAGOpNode"], ("op",))},
    "Before: for node in dag.op_nodes():\n    node.op = new_op  After: for node in dag.op_nodes():\n    dag.substitute_node(node, new_op)",
    None, True, "Identity (`is`) comparisons or caches keyed on node identity are also affected but cannot be located by pattern; other attribute writes (cargs, qargs) are also lost.")
# 18 SX basis change
add("PauliEvolutionGate, EvolvedOperatorAnsatz and PauliFeatureMap now diagonalise Pauli-Y with SXGate instead of H S / RX(-pi/2), so synthesised circuits differ. Recorded from the release note; class existence at 1.3.1 confirmed.",
    [N13+"pauli-evo-plugins-612850146c3f7d49.yaml"],
    {"type": "reference", "targets": T(["qiskit.circuit.library.PauliEvolutionGate", "qiskit.circuit.library.EvolvedOperatorAnsatz", "qiskit.circuit.library.PauliFeatureMap"])},
    "To keep the old gates, build with Qiskit 1.2 and export via qpy.dump, or write a custom TransformationPass for the basis change (release note).",
    None, True, "No concrete Before->After code in the notes; fix depends on the client.")
# 19 QuantumVolume
add("QuantumVolume generates different unitaries and permutations for a given seed than 1.2 (new internal RNG). Recorded from the release note.",
    [N13+"add-qv-function-a8990e248d5e7e1a.yaml"],
    {"type": "reference", "targets": T(["qiskit.circuit.library.QuantumVolume", "qiskit.circuit.library.quantum_volume.QuantumVolume"])},
    "For an identical circuit, generate it with the previous release (flatten=True), export with qpy.dump and load it here.",
    None, False, "")
# 20 BackendSamplerV2
add("BackendSamplerV2 no longer clears circuit metadata before calling the wrapped backend's run(). Confirmed: `clear_metadata=False` added in qiskit/primitives/backend_sampler_v2.py at 1.3.1.",
    [N13+"backend-sampler-v2-level1-dc13af460cd38454.yaml"],
    {"type": "reference", "targets": T(["qiskit.primitives.BackendSamplerV2", "qiskit.primitives.backend_sampler_v2.BackendSamplerV2"])},
    "Call circuit.metadata.clear() before BackendSamplerV2.run if the old behaviour is needed.",
    None, False, "")
# 21 replace_block_with_op
add("DAGCircuit.replace_block_with_op now raises DAGCircuitError when an n-qubit operation is placed on a block of m != n qubits (previously it silently produced an invalid DAG). Confirmed in crates/circuit/src/dag_circuit.rs at 1.3.1 (DAGCircuitError on size mismatch); the 1.2.4 Python version had no such check.",
    [N13+"raise-on-illegal-replace-block-50cef8da757a580a.yaml"],
    {"type": "call", "targets": T(DAG, ("replace_block_with_op",), unc=("replace_block_with_op",))},
    "Ensure op.num_qubits equals the number of qubits in the node block before calling.",
    None, False, "")
# 22 PassManagerConfig.from_backend
add("PassManagerConfig.from_backend emits a DeprecationWarning for BackendV1 inputs (support to be dropped no earlier than 2.0). Confirmed the warning in qiskit/transpiler/passmanager_config.py at 1.3.1.",
    [N13+"followup_12629-8bfcf1a3d4e6cabf.yaml", "commit 2fa6dd65d (#12931)"],
    {"type": "call", "targets": T(["qiskit.transpiler.PassManagerConfig", "qiskit.transpiler.passmanager_config.PassManagerConfig"], ("from_backend",))},
    "Pass a BackendV2 instance instead of a BackendV1.",
    None, False, "")
# 23 py3.9
add("Minimum supported Python raised from 3.8 to 3.9 in Qiskit 1.3.0.",
    [N13+"py3.9-min-now-c9781484a0eb288e.yaml"],
    {"type": "environment"}, "Run on Python >= 3.9.", None, False, "")
# 24 NLocal circular entanglement
add("Fixed 'circular' and 'sca' entanglement for NLocal and derivatives when the entanglement block has more than 2 qubits: a missing connection is added, so such circuits gain one entangling block per layer. Recorded from the release note; whether a client is affected depends on the entanglement value and block size, which cannot be expressed as a filter.",
    [N13+"fix-circular-entanglement-5aadd5adf75c0c13.yaml"],
    {"type": "reference", "targets": T(["qiskit.circuit.library.NLocal", "qiskit.circuit.library.n_local.NLocal"])},
    "No migration needed; circuits using circular/sca entanglement with blocks of >2 qubits change.",
    None, True, "Derived classes (TwoLocal, RealAmplitudes, EfficientSU2, ...) are not listed because the note says 'derivatives' without enumeration; subclasses of NLocal would not be matched by a class reference.")
json.dump({"breaking_changes": bcs}, open("bc_final_list.json", "w"), indent=2)
print(len(bcs))
