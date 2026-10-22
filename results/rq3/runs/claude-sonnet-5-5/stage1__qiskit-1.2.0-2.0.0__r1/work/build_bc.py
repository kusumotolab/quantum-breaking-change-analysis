import json
N = "releasenotes/notes/2.0/"
bcs = []

def T(fqn, member=None, unc=False):
    d = {"fqn": fqn}
    if member is not None:
        d["member"] = member
        d["uncertain"] = unc
    return d

def mods(*names):
    return [T(n) for n in names]

def add(desc, typ, targets, adapt, refs, bc_type=None, filters=None, flag=False, info=""):
    co = {"type": typ}
    if targets:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    bcs.append({
        "Id": len(bcs), "Reference": refs, "BC_description": desc, "bc_type": bc_type,
        "Changed_object": co, "Adaptation_method": adapt,
        "RequireInfo": info, "RequireInfoFlag": flag})

V = "Verified in the library clone: "

# 0 pulse
add(V + "qiskit/pulse/ exists at 1.2.0 and is absent at 2.0.0 (also qiskit/visualization/pulse_v2/, qiskit/transpiler/passes/calibration/). Qiskit Pulse was removed in 2.0.0 (deprecated 1.3). qiskit.visualization.pulse_drawer (bound at 1.2.0 qiskit/visualization/__init__.py:276 as pulse_v2.draw) is gone as well.",
    "reference", mods("qiskit.pulse", "qiskit.visualization.pulse_v2", "qiskit.visualization.pulse_drawer", "qiskit.visualization.pulse_drawer_v2"),
    "No in-Qiskit replacement; the release notes say pulse users must stay on Qiskit < 2.0 (the planned migration to Qiskit Dynamics is on hold). Remove pulse use or pin qiskit<2.",
    [N + "remove-pulse-eb43f66499092489.yaml", "releasenotes/notes/1.3/deprecate-pulse-package-07a621be1db7fa30.yaml"], "class_removal")

# 1 qobj / assembler / compiler.assemble
add(V + "qiskit/qobj/, qiskit/assembler/ and qiskit/compiler/assembler.py exist at 1.2.0 and are gone at 2.0.0. Removed: qiskit.compiler.assemble, qiskit.assembler.{assemble_circuits,assemble_schedules,disassemble,RunConfig}, all Qobj classes. MeasLevel/MeasReturnType (qiskit.qobj.utils) now live in qiskit.result (qiskit/result/__init__.py:56 at 2.0.0).",
    "reference",
    mods("qiskit.qobj", "qiskit.assembler", "qiskit.compiler.assembler", "qiskit.compiler.assemble", "qiskit.assemble"),
    "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType -> After: from qiskit.result import MeasLevel, MeasReturnType. For assemble()/Qobj there is no replacement: pass circuits directly to BackendV2.run or the primitives (the notes state Qobj is obsolete).",
    [N + "remove-assemble-2d5d9cea4ca504f5.yaml", N + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"], "class_removal")

# 2 Instruction.assemble
add(V + "Instruction.assemble is defined at 1.2.0 qiskit/circuit/instruction.py:371 and absent at 2.0.0.",
    "reference", [T("qiskit.circuit.Instruction", "assemble", True), T("qiskit.circuit.instruction.Instruction", "assemble", True)],
    "No replacement; it only produced a Qobj instruction, and Qobj was removed.",
    [N + "remove-assemble-2d5d9cea4ca504f5.yaml"], "method_removal")

# 3 scheduler / compiler.schedule / sequence
add(V + "qiskit/scheduler/, qiskit/compiler/scheduler.py and qiskit/compiler/sequencer.py are gone at 2.0.0: qiskit.compiler.schedule, qiskit.compiler.sequence (also the top-level qiskit.assemble/schedule/sequence imported at 1.2.0 qiskit/__init__.py:104, not at 2.0.0), qiskit.scheduler.* (schedule_circuit, sequence, ScheduleConfig, methods).",
    "reference", mods("qiskit.scheduler", "qiskit.compiler.scheduler", "qiskit.compiler.sequencer", "qiskit.compiler.schedule", "qiskit.compiler.sequence", "qiskit.schedule", "qiskit.sequence"),
    "No proposed alternative (pulse-related); the release notes say they were removed without replacement.",
    [N + "remove-schedule-sequence-a6249577da8d1c86.yaml", N + "remove-pulse-calibrations-4486dc101b76ec51.yaml"], "method_removal")

# 4 BackendV1 etc.
add(V + "BackendV1, BackendV2Converter, convert_to_target (qiskit/providers/backend_compat.py deleted), qiskit/providers/models/* (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, ...) and the providers exceptions BackendPropertyError/BackendConfigurationError are gone at 2.0.0. BackendSamplerV2/BackendEstimatorV2 now only accept BackendV2 (signature 'BackendV1 | BackendV2' -> 'BackendV2'); transpile/generate_preset_pass_manager, plot_gate_map, plot_error_map and plot_circuit_layout no longer accept BackendV1.",
    "reference",
    mods("qiskit.providers.BackendV1", "qiskit.providers.backend.BackendV1", "qiskit.providers.BackendV2Converter", "qiskit.providers.convert_to_target",
         "qiskit.providers.backend_compat", "qiskit.providers.models", "qiskit.providers.exceptions.BackendPropertyError", "qiskit.providers.exceptions.BackendConfigurationError",
         "qiskit.providers.BackendPropertyError", "qiskit.providers.BackendConfigurationError"),
    "Migrate to BackendV2. Attribute map from the 1.3 BasicSimulator note: backend.configuration().n_qubits -> backend.num_qubits; basis_gates -> backend.target.operation_names; coupling_map -> backend.target.build_coupling_map(); backend_name -> backend.name. Instruction properties go in a Target via Target.add_instruction. There is no automatic converter (BackendV2Converter is removed).",
    [N + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", "releasenotes/notes/1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml"], "class_removal")

# 5 Provider / ProviderV1
add(V + "qiskit/providers/provider.py (Provider, ProviderV1) deleted at 2.0.0; qiskit/providers/__init__.py no longer imports them.",
    "reference", mods("qiskit.providers.Provider", "qiskit.providers.ProviderV1", "qiskit.providers.provider"),
    "Drop ProviderV1 as a base class; implement get_backend yourself if needed, as in the release note: backends = self.backends(name, **kwargs); raise QiskitBackendNotFoundError if len != 1; return backends[0].",
    [N + "remove_provider_abc-87b611c223311a40.yaml"], "class_removal")

# 6 fake V1 backends
add(V + "qiskit/providers/fake_provider/__init__.py at 1.2.0 imported FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q and backends_v1 (Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1); at 2.0.0 only GenericBackendV2 remains.",
    "reference",
    mods("qiskit.providers.fake_provider.FakeBackend", "qiskit.providers.fake_provider.FakeQasmBackend", "qiskit.providers.fake_provider.FakePulseBackend",
         "qiskit.providers.fake_provider.Fake1Q", "qiskit.providers.fake_provider.FakeOpenPulse2Q", "qiskit.providers.fake_provider.FakeOpenPulse3Q",
         "qiskit.providers.fake_provider.Fake5QV1", "qiskit.providers.fake_provider.Fake20QV1", "qiskit.providers.fake_provider.Fake7QPulseV1",
         "qiskit.providers.fake_provider.Fake27QPulseV1", "qiskit.providers.fake_provider.Fake127QPulseV1",
         "qiskit.providers.fake_provider.backends_v1", "qiskit.providers.fake_provider.fake_backend", "qiskit.providers.fake_provider.fake_qasm_backend",
         "qiskit.providers.fake_provider.fake_pulse_backend", "qiskit.providers.fake_provider.fake_openpulse_2q",
         "qiskit.providers.fake_provider.fake_openpulse_3q", "qiskit.providers.fake_provider.fake_1q"),
    "Use GenericBackendV2 (e.g. GenericBackendV2(num_qubits=5)) as the release note states; it simulates a BackendV2 and is not a one-to-one clone of the old fake devices' properties.",
    [N + "remove-fake-v1-backends-b66bc47886702904.yaml"], "class_removal")

# 7 primitives V1
add(V + "qiskit/primitives/{estimator,sampler,backend_estimator,backend_sampler}.py deleted; BaseEstimator/BaseSampler aliases removed from qiskit.primitives and qiskit.primitives.base (2.0.0 qiskit/primitives/__init__.py imports only the V1/V2 versioned bases). BaseEstimatorV1/BaseSamplerV1 are kept.",
    "reference",
    mods("qiskit.primitives.Estimator", "qiskit.primitives.Sampler", "qiskit.primitives.BackendEstimator", "qiskit.primitives.BackendSampler",
         "qiskit.primitives.BaseEstimator", "qiskit.primitives.BaseSampler", "qiskit.primitives.base.BaseEstimator", "qiskit.primitives.base.BaseSampler",
         "qiskit.primitives.base.base_estimator.BaseEstimator", "qiskit.primitives.base.base_sampler.BaseSampler",
         "qiskit.primitives.estimator", "qiskit.primitives.sampler", "qiskit.primitives.backend_estimator", "qiskit.primitives.backend_sampler"),
    "Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2, BaseEstimator -> BaseEstimatorV1, BaseSampler -> BaseSamplerV1 (names from the release note). The V2 primitives take PUBs and return PrimitiveResult, so call sites (run(circuits, observables, ...) / result.values) must be rewritten; the notes give no automatic mapping.",
    [N + "remove-v1-primitive-impl-65ef9518013a1778.yaml"], "class_removal",
    flag=True, info="Release note names the V2 replacements but gives no Before/After for call-site conversion (V1 run() signature and result shape differ from V2); the fix depends on how the client used the V1 primitive.")

# 8 primitives utils
add(V + "qiskit/primitives/utils.py still exists at 2.0.0 but init_circuit, init_observable and final_measurement_mapping are no longer defined (grep of 'def <name>' returns nothing at 2.0.0).",
    "reference", mods("qiskit.primitives.utils.init_circuit", "qiskit.primitives.utils.init_observable", "qiskit.primitives.utils.final_measurement_mapping"),
    "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping (from the release note).",
    [N + "remove-v1-primitive-impl-65ef9518013a1778.yaml"], "method_removal")

# 9 primitives base modules renamed
add(V + "git diff -M shows qiskit/primitives/base/{base_primitive,base_result,estimator_result,sampler_result}.py renamed to *_v1.py and validation.py to validation_v1.py; no shim files remain at the old paths at 2.0.0. These renames are not in the release notes (found from the source diff).",
    "import", mods("qiskit.primitives.base.base_primitive", "qiskit.primitives.base.base_result", "qiskit.primitives.base.estimator_result",
                   "qiskit.primitives.base.sampler_result", "qiskit.primitives.base.validation"),
    "Import EstimatorResult / SamplerResult from qiskit.primitives (still exported); for the other modules use the *_v1 module at the new path (qiskit.primitives.base.base_primitive_v1, base_result_v1, estimator_result_v1, sampler_result_v1, validation_v1).",
    ["git diff -M 1.2.0 2.0.0 --name-status -- qiskit/primitives/base", "qiskit/primitives/__init__.py@2.0.0:472-473"], "alias_removal")

# 10 result mitigation
add(V + "qiskit/result/mitigation/ (LocalReadoutMitigator, CorrelatedReadoutMitigator, utils) exists at 1.2.0, gone at 2.0.0.",
    "reference", mods("qiskit.result.mitigation", "qiskit.result.LocalReadoutMitigator", "qiskit.result.CorrelatedReadoutMitigator"),
    "No alternative inside Qiskit; the notes point to the mthree addon (https://github.com/Qiskit/qiskit-addon-mthree).",
    [N + "remove-result-mitigators-e9b97fb2f9349b1c.yaml", "releasenotes/notes/1.3/deprecate-mitigation-f5f6ef3233b3d726.yaml"], "class_removal")

# 11 classicalfunction
add(V + "qiskit/circuit/classicalfunction/ (ClassicalFunction, classical_function, BooleanExpression) is gone at 2.0.0. (qiskit.synthesis.boolean.BooleanExpression is a different, still existing class.)",
    "reference", mods("qiskit.circuit.classicalfunction"),
    "Use PhaseOracleGate or BitFlipOracleGate (qiskit.circuit.library.phase_oracle / bit_flip_oracle) built from a string expression, e.g. PhaseOracleGate('(x0 & x1 | ~x2) & x4').",
    [N + "remove_classical_function-7d9057bc5c77d268.yaml", N + "boolean_expression_update-39c19edbbe71ba0d.yaml"], "class_removal")

# 12 PhaseOracle
add(V + "PhaseOracle.__init__ is (expression: Union[str, ClassicalElement], synthesizer=None, var_order=None) at 1.2.0 and (expression: str, var_order=None) at 2.0.0.",
    "call", [T("qiskit.circuit.library.PhaseOracle", "__init__", False), T("qiskit.circuit.library.phase_oracle.PhaseOracle", "__init__", False)],
    "Pass only a string expression and drop synthesizer=...; a ClassicalFunction argument is no longer accepted. PhaseOracle('(x0 & x1 | ~x2) & x4') is unchanged.",
    [N + "boolean_expression_update-39c19edbbe71ba0d.yaml"], "optional_param_removal")

# 13 deprecate decorators
add(V + "qiskit/utils/__init__.py at 1.2.0 exported deprecate_function and deprecate_arguments (from utils/deprecation.py); both are absent at 2.0.0.",
    "reference", mods("qiskit.utils.deprecate_function", "qiskit.utils.deprecate_arguments", "qiskit.utils.deprecation.deprecate_function", "qiskit.utils.deprecation.deprecate_arguments"),
    "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (from qiskit.utils), per the release note.",
    [N + "deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"], "method_removal")

# 14 add_control
add(V + "qiskit/circuit/add_control.py is deleted; 2.0.0 only has the private qiskit/circuit/_add_control.py. Not exported from qiskit.circuit at 1.2.0, but importable as qiskit.circuit.add_control.",
    "reference", mods("qiskit.circuit.add_control"),
    "add_control(SomeGate(...), ...) -> SomeGate(...).control(...) (Gate.control), per the release note.",
    [N + "private-add_control-2367872c0f7136c4.yaml"], "method_removal")

# 15 circuit bit/register modules (undocumented)
add(V + "UNDOCUMENTED: qiskit/circuit/{bit,register,quantumregister,classicalregister}.py exist at 1.2.0 and are deleted at 2.0.0 (Bit/Register moved to Rust); qiskit/__init__.py and qiskit/circuit/__init__.py install no sys.modules aliases for them, so 'from qiskit.circuit.quantumregister import QuantumRegister' fails. qiskit.circuit still exports Bit, Qubit, AncillaQubit, Clbit, QuantumRegister, AncillaRegister, ClassicalRegister, Register (qiskit/circuit/__init__.py:1292-1299). Also, per the release note, Bit/Register can no longer be instantiated directly or subclassed (not confirmed from source, see report).",
    "import", mods("qiskit.circuit.bit", "qiskit.circuit.register", "qiskit.circuit.quantumregister", "qiskit.circuit.classicalregister"),
    "Before: from qiskit.circuit.quantumregister import QuantumRegister, Qubit -> After: from qiskit.circuit import QuantumRegister, Qubit (likewise Bit, Register, Clbit, ClassicalRegister, AncillaQubit, AncillaRegister).",
    ["git diff --name-status 1.2.0 2.0.0 -- qiskit/circuit", N + "add-bit-register-rust-979dd113aefb3563.yaml"], "alias_removal")

# 16 feature map modules (undocumented)
add(V + "UNDOCUMENTED: qiskit/circuit/library/data_preparation/{z_feature_map,zz_feature_map}.py deleted; 2.0.0 has _z_feature_map.py and _zz_feature_map.py. ZFeatureMap and ZZFeatureMap are still exported from qiskit.circuit.library.",
    "import", mods("qiskit.circuit.library.data_preparation.z_feature_map", "qiskit.circuit.library.data_preparation.zz_feature_map"),
    "Import the classes from qiskit.circuit.library (from qiskit.circuit.library import ZFeatureMap, ZZFeatureMap).",
    ["git diff -M 1.2.0 2.0.0 --name-status -- qiskit/circuit/library/data_preparation"], "alias_removal")

# 17 multi_control_rotation_gates + utils.multiprocessing + weyl (undocumented)
add(V + "UNDOCUMENTED: qiskit/circuit/library/standard_gates/multi_control_rotation_gates.py (mcrx, mcry, mcrz functions, re-exported from qiskit.circuit.library.standard_gates at 1.2.0) is deleted at 2.0.0; QuantumCircuit.mcrx/mcry/mcrz methods remain.",
    "reference", mods("qiskit.circuit.library.standard_gates.mcrx", "qiskit.circuit.library.standard_gates.mcry", "qiskit.circuit.library.standard_gates.mcrz",
                      "qiskit.circuit.library.standard_gates.multi_control_rotation_gates"),
    "Use the QuantumCircuit methods qc.mcrx(...), qc.mcry(...), qc.mcrz(...) (they exist at 2.0.0 quantumcircuit.py:4736/4798...). Argument conventions of the removed functions were not compared.",
    ["git diff --name-status 1.2.0 2.0.0 -- qiskit/circuit/library/standard_gates"], "method_removal",
    flag=True, info="No upstream note or PR read explaining the removal; replacement chosen from the existence of QuantumCircuit.mcrx/mcry/mcrz at 2.0.0 only, signatures not compared.")

add(V + "UNDOCUMENTED: qiskit/utils/multiprocessing.py (local_hardware_info, is_main_process) is deleted at 2.0.0. qiskit.utils still exports local_hardware_info (qiskit/utils/__init__.py:72 at 2.0.0, defined in qiskit/utils/parallel.py:133). is_main_process was not located at 2.0.0.",
    "import", mods("qiskit.utils.multiprocessing"),
    "from qiskit.utils.multiprocessing import local_hardware_info -> from qiskit.utils import local_hardware_info. No replacement found for is_main_process.",
    ["git diff --name-status 1.2.0 2.0.0 -- qiskit/utils"], "alias_removal",
    flag=True, info="is_main_process replacement not found in the source; only local_hardware_info is confirmed to be re-exported from qiskit.utils.")

add(V + "UNDOCUMENTED: qiskit/synthesis/two_qubit/weyl.py (weyl_coordinates, transform_to_magic_basis) is deleted at 2.0.0 and neither name is defined anywhere under qiskit/ at 2.0.0.",
    "reference", mods("qiskit.synthesis.two_qubit.weyl"),
    "No migration found.", ["git diff --name-status 1.2.0 2.0.0 -- qiskit/synthesis/two_qubit"], "alias_removal",
    flag=True, info="No upstream note, PR or replacement located; the fix depends on how the client used weyl_coordinates/transform_to_magic_basis (possibly TwoQubitWeylDecomposition).")

# 18 StochasticSwap
add(V + "qiskit/transpiler/passes/routing/stochastic_swap.py deleted; StochasticSwap no longer exported from qiskit.transpiler.passes or .routing; the 'stochastic' routing plugin is removed too (string routing_method='stochastic' is not locatable).",
    "reference", mods("qiskit.transpiler.passes.StochasticSwap", "qiskit.transpiler.passes.routing.StochasticSwap", "qiskit.transpiler.passes.routing.stochastic_swap"),
    "StochasticSwap(coupling, 20, 13) -> SabreSwap(backend.target, 'basic'); transpile(..., routing_method='stochastic') -> routing_method='sabre' (release note).",
    [N + "remove-stochastic-swap-88e2d6be4c0d5713.yaml"], "class_removal")

# 19 CXCancellation
add(V + "qiskit/transpiler/passes/optimization/cx_cancellation.py deleted; CXCancellation removed from qiskit.transpiler.passes and .optimization.",
    "reference", mods("qiskit.transpiler.passes.CXCancellation", "qiskit.transpiler.passes.optimization.CXCancellation", "qiskit.transpiler.passes.optimization.cx_cancellation"),
    "CXCancellation() -> InverseCancellation([CXGate()]) (fully equivalent per the release note).",
    [N + "remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"], "class_removal")

# 20 legacy scheduling passes
add(V + "qiskit/transpiler/passes/scheduling/{asap,alap,dynamical_decoupling,base_scheduler}.py and alignments/align_measures.py deleted; ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures removed from qiskit.transpiler.passes and .scheduling.",
    "reference", mods("qiskit.transpiler.passes.ASAPSchedule", "qiskit.transpiler.passes.ALAPSchedule", "qiskit.transpiler.passes.DynamicalDecoupling", "qiskit.transpiler.passes.AlignMeasures",
                      "qiskit.transpiler.passes.scheduling.ASAPSchedule", "qiskit.transpiler.passes.scheduling.ALAPSchedule", "qiskit.transpiler.passes.scheduling.DynamicalDecoupling",
                      "qiskit.transpiler.passes.scheduling.AlignMeasures", "qiskit.transpiler.passes.scheduling.asap", "qiskit.transpiler.passes.scheduling.alap",
                      "qiskit.transpiler.passes.scheduling.dynamical_decoupling", "qiskit.transpiler.passes.scheduling.base_scheduler",
                      "qiskit.transpiler.passes.scheduling.alignments.align_measures"),
    "ASAPSchedule -> ASAPScheduleAnalysis, ALAPSchedule -> ALAPScheduleAnalysis, DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule. The *Analysis passes only analyse; pair them with PadDelay / PadDynamicalDecoupling (which now need target= or durations=, see the PadDelay BC).",
    [N + "drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", N + "remove-deadweight-5d68e3fa42fc19bd.yaml"], "class_removal")

# 21 ConvertConditionsToIfOps
add(V + "qiskit/transpiler/passes/utils/convert_conditions_to_if_ops.py deleted; removed from qiskit.transpiler.passes and .utils.",
    "reference", mods("qiskit.transpiler.passes.ConvertConditionsToIfOps", "qiskit.transpiler.passes.utils.ConvertConditionsToIfOps", "qiskit.transpiler.passes.utils.convert_conditions_to_if_ops"),
    "Use IfElseOp (QuantumCircuit.if_test) directly to condition operations.",
    [N + "remove-deadweight-5d68e3fa42fc19bd.yaml"], "class_removal")

# 22 pulse transpiler passes
add(V + "Deleted at 2.0.0: qiskit/transpiler/passes/calibration/ (PulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, rzx_templates), optimization/echo_rzx_weyl_decomposition.py, optimization/normalize_rx_angle.py, scheduling/alignments/pulse_gate_validation.py (ValidatePulseGates). Note the release note misspells NormalizeRXAngle as 'NoramlizeRXAngle'.",
    "reference", mods("qiskit.transpiler.passes.PulseGates", "qiskit.transpiler.passes.ValidatePulseGates", "qiskit.transpiler.passes.RXCalibrationBuilder",
                      "qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho", "qiskit.transpiler.passes.EchoRZXWeylDecomposition",
                      "qiskit.transpiler.passes.NormalizeRXAngle", "qiskit.transpiler.passes.rzx_templates", "qiskit.transpiler.passes.calibration",
                      "qiskit.transpiler.passes.scheduling.ValidatePulseGates", "qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition",
                      "qiskit.transpiler.passes.optimization.NormalizeRXAngle", "qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition",
                      "qiskit.transpiler.passes.optimization.normalize_rx_angle", "qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation",
                      "qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates"),
    "No replacement; these are pulse/calibration passes removed with Qiskit Pulse. Remove them from pass pipelines.",
    [N + "remove-pulse-calibrations-4486dc101b76ec51.yaml"], "class_removal")

# 23 Instruction.c_if / condition / condition_bits
add(V + "Instruction.c_if (1.2.0 instruction.py:502), Instruction.condition property, Instruction.condition_bits and InstructionSet.c_if (instructionset.py:108) exist at 1.2.0 and are gone at 2.0.0 (IfElseOp.condition/WhileLoopOp.condition are unrelated and remain).",
    "reference",
    [T("qiskit.circuit.Instruction", "c_if", True), T("qiskit.circuit.instruction.Instruction", "c_if", True),
     T("qiskit.circuit.Gate", "c_if", True), T("qiskit.circuit.instructionset.InstructionSet", "c_if", True), T("qiskit.circuit.InstructionSet", "c_if", True),
     T("qiskit.circuit.Instruction", "condition_bits", True), T("qiskit.circuit.instruction.Instruction", "condition_bits", True),
     T("qiskit.circuit.Instruction", "condition", True), T("qiskit.circuit.instruction.Instruction", "condition", True), T("qiskit.circuit.Gate", "condition", True)],
    "Before: qc.x(0).c_if(0, 1) -> After: with qc.if_test((qc.clbits[0], True)): qc.x(0)   (release note; use the clbit/register and value from the old c_if).",
    [N + "remove-deadweight-5d68e3fa42fc19bd.yaml", "releasenotes/notes/1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml"], "method_removal")

# 24 Instruction duration / unit
add(V + "Instruction.__init__ is (name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None) at 1.2.0 and (name, num_qubits, num_clbits, params, label=None) at 2.0.0; the Instruction.duration/unit properties are removed (QuantumCircuit.duration/unit and Delay.duration/unit remain).",
    "reference",
    [T("qiskit.circuit.Instruction", "__init__", False), T("qiskit.circuit.instruction.Instruction", "__init__", False),
     T("qiskit.circuit.Instruction", "duration", True), T("qiskit.circuit.instruction.Instruction", "duration", True),
     T("qiskit.circuit.Instruction", "unit", True), T("qiskit.circuit.instruction.Instruction", "unit", True),
     T("qiskit.circuit.Gate", "duration", True), T("qiskit.circuit.Gate", "unit", True)],
    "Remove duration=/unit= arguments and attribute reads/writes. Durations come from the backend Target: mutate Target[...][qubits].duration (InstructionProperties.duration, seconds) instead.",
    [N + "remove-deadweight-5d68e3fa42fc19bd.yaml"], "optional_param_removal")

# 25 PadDelay / PadDynamicalDecoupling
add(V + "PadDelay.__init__ gains 'durations: InstructionDurations=None' and, with Instruction.duration gone, one of target/durations is now needed to know instruction durations (1.2.0: (fill_very_end, target); 2.0.0: (fill_very_end, target, durations)). PadDynamicalDecoupling signature is unchanged but behaves the same way (needs target or durations).",
    "call", [T("qiskit.transpiler.passes.PadDelay", "__init__", False), T("qiskit.transpiler.passes.scheduling.PadDelay", "__init__", False),
             T("qiskit.transpiler.passes.scheduling.padding.PadDelay", "__init__", False),
             T("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__", False), T("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling", "__init__", False),
             T("qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling", "__init__", False)],
    "PadDelay() -> PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)); PadDynamicalDecoupling(durations, seq) -> also pass target= or durations= (release note). No argFilters: the break depends on the old durations coming from the instructions, not on a visible argument.",
    [N + "remove-deadweight-5d68e3fa42fc19bd.yaml"], "optional_param_addition")

# 26 QuantumCircuit cruft
qc_ent = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
add(V + "QuantumCircuit.cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion are defined at 1.2.0 and absent at 2.0.0.",
    "reference", [T(e, m, m != "cast") for m in ("cast", "cbit_argument_conversion", "cls_instances", "cls_prefix", "qbit_argument_conversion") for e in qc_ent],
    "No replacement provided (internal helpers).", [N + "remove-circuit-cruft-30740668cf2f04e0.yaml"], "method_removal")

# 27 calibrations on circuits/dags
dag = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
dagdep = ["qiskit.dagcircuit.DAGDependency", "qiskit.dagcircuit.dagdependency.DAGDependency"]
add(V + "calibrations, has_calibration_for, add_calibration removed from QuantumCircuit; DAGCircuit.calibrations/add_calibration/has_calibration_for (1.2.0 dagcircuit.py:190-248) and DAGDependency.calibrations are gone at 2.0.0 (the notes list add_calibration only for QuantumCircuit, but the DAGCircuit one is also gone in source).",
    "reference",
    [T(e, m, True) for e in qc_ent for m in ("calibrations", "has_calibration_for", "add_calibration")] +
    [T(e, m, True) for e in dag for m in ("calibrations", "has_calibration_for", "add_calibration")] +
    [T(e, "calibrations", True) for e in dagdep],
    "No replacement (pulse calibrations were removed with Qiskit Pulse).", [N + "remove-pulse-calibrations-4486dc101b76ec51.yaml"], "method_removal")

# 28 Target calibration
tg = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
ip = ["qiskit.transpiler.InstructionProperties", "qiskit.transpiler.target.InstructionProperties"]
add(V + "Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, Target.target_to_backend_properties and InstructionProperties.calibration (property and constructor parameter: __init__(duration, error, calibration) -> __init__(duration, error)) are gone at 2.0.0.",
    "reference",
    [T(e, m, True) for e in tg for m in ("has_calibration", "get_calibration", "instruction_schedule_map", "update_from_instruction_schedule_map", "target_to_backend_properties")] +
    [T(e, "calibration", True) for e in ip] + [T(e, "__init__", False) for e in ip],
    "No replacement for calibrations. target_to_backend_properties: build instruction properties directly in the Target via Target.add_instruction. Drop calibration= from InstructionProperties(...).",
    [N + "remove-pulse-calibrations-4486dc101b76ec51.yaml", N + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"], "method_removal")

# 29 BackendV2 pulse methods and GenericBackendV2
bk = ["qiskit.providers.BackendV2", "qiskit.providers.backend.BackendV2"]
gb = ["qiskit.providers.fake_provider.GenericBackendV2", "qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"]
add(V + "BackendV2.instruction_schedule_map/drive_channel/measure_channel/acquire_channel/control_channel are gone; GenericBackendV2.__init__ lost calibrate_instructions and pulse_channels (and gained dt).",
    "reference",
    [T(e, m, True) for e in bk + gb for m in ("instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel")] +
    [T(e, "__init__", False) for e in gb],
    "Remove pulse channel / instruction-schedule-map use and the calibrate_instructions=/pulse_channels= arguments of GenericBackendV2; no replacement.",
    [N + "remove-pulse-eb43f66499092489.yaml", N + "remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"], "method_removal")

# 30 transpile / generate_preset_pass_manager removed args
tp = ["qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"]
gp = ["qiskit.generate_preset_pass_manager", "qiskit.transpiler.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]
add(V + "transpile() lost inst_map, backend_properties, instruction_durations, timing_constraints; generate_preset_pass_manager() lost inst_map, instruction_durations, backend_properties, timing_constraints (signatures compared at both tags). Custom (non-standard) gates passed via basis_gates now raise ValueError; passing coupling_map/basis_gates alongside backend emits a UserWarning; a >=3-qubit gate with a custom coupling_map raises ValueError.",
    "call", [T(e) for e in tp + gp],
    "Build a Target instead: Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=..., timing_constraints=..., custom_name_mapping={'my_x': XGate()}) and pass target=... (release note). No argFilters: removed keywords can also be passed positionally.",
    [N + "remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", N + "remove-backend-props-transpiler-64aa771784084313.yaml", N + "remove-pulse-calibrations-4486dc101b76ec51.yaml"], "optional_param_removal")

# 31 transpile default optimization level
add(V + "transpile(): at 1.2.0 'optimization_level = config.get(\"transpile_optimization_level\", 1)' (compiler/transpiler.py:312-315); at 2.0.0 the same line defaults to 2 (transpiler.py:251-254). generate_preset_pass_manager's optimization_level became optional (default 2). Calls that omit optimization_level now run level 2 (trivial layout is no longer implicit).",
    "call", [T(e) for e in tp],
    "To keep the 1.x behaviour pass optimization_level=1 explicitly (or set transpile_optimization_level=1 in the user config); if relying on an implicit trivial layout also pass initial_layout= or layout_method='trivial'.",
    ["releasenotes/notes/1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml"], "default_value_change",
    filters={"omits": [{"name": "optimization_level", "position": 16}]})

# 32 PassManagerConfig
add(V + "PassManagerConfig.__init__ lost inst_map and backend_properties (and gained qubits_initially_zero).",
    "call", [T("qiskit.transpiler.PassManagerConfig", "__init__", False), T("qiskit.transpiler.passmanager_config.PassManagerConfig", "__init__", False)],
    "Provide a Target through target= instead of inst_map/backend_properties.",
    [N + "remove-pulse-calibrations-4486dc101b76ec51.yaml", N + "remove-backend-props-transpiler-64aa771784084313.yaml"], "optional_param_removal")

# 33 Target.from_configuration
add(V + "Target.from_configuration lost inst_map and backend_properties (positional order of the remaining parameters also shifts: coupling_map is followed directly by instruction_durations).",
    "call", [T("qiskit.transpiler.Target", "from_configuration", False), T("qiskit.transpiler.target.Target", "from_configuration", False)],
    "Drop inst_map/backend_properties; add instruction errors/durations with Target.add_instruction or pass instruction_durations=.",
    [N + "remove-backend-props-transpiler-64aa771784084313.yaml", N + "remove-pulse-calibrations-4486dc101b76ec51.yaml"], "param_reordering")

# 34 preset passmanager helper functions
add(V + "common.generate_routing_passmanager lost backend_properties and its seed_transpiler default changed None -> -1 (old signature position of seed_transpiler: 5); generate_translation_passmanager lost backend_props; generate_scheduling lost inst_map.",
    "call", [T(f"qiskit.transpiler.preset_passmanagers.{n}") for n in ("generate_routing_passmanager", "generate_translation_passmanager", "generate_scheduling")] +
            [T(f"qiskit.transpiler.preset_passmanagers.common.{n}") for n in ("generate_routing_passmanager", "generate_translation_passmanager", "generate_scheduling")],
    "Remove backend_properties/backend_props/inst_map arguments and pass target= instead. To keep the old routing seed behaviour pass seed_transpiler=None explicitly (release note vf2-order).",
    [N + "remove-backend-props-transpiler-64aa771784084313.yaml", N + "vf2-order-3ef2b4ca5ebd0588.yaml", N + "remove-pulse-calibrations-4486dc101b76ec51.yaml"], "optional_param_removal")

# 35 layout / synthesis passes
passes = []
for cls, mod in (("DenseLayout", "layout"), ("VF2Layout", "layout"), ("VF2PostLayout", "layout"), ("UnitarySynthesis", "synthesis")):
    for ent in (f"qiskit.transpiler.passes.{cls}", f"qiskit.transpiler.passes.{mod}.{cls}"):
        passes.append(T(ent, "__init__", False))
add(V + "DenseLayout lost backend_prop, VF2Layout lost properties, VF2PostLayout lost properties and coupling_map (positional order changes: (target, coupling_map, properties, seed, ...) -> (target, seed, ...)), UnitarySynthesis lost backend_props (constructor signatures compared at both tags).",
    "call", passes,
    "Pass only target= (a Target carrying the error/duration data) to these passes (release note).",
    [N + "remove-backend-props-transpiler-64aa771784084313.yaml"], "optional_param_removal")

# 36 DAGNode dag kw
add(V + "DAGOpNode.__init__ signature at 1.2.0 is (op, qargs=None, cargs=None, *, dag=None) (crates/circuit/src/dag_node.rs:78); at 2.0.0 (op, qargs=None, cargs=None). The same keyword is dropped for DAGInNode/DAGOutNode per the note.",
    "call", [T(f"qiskit.dagcircuit.{c}", "__init__", False) for c in ("DAGOpNode", "DAGInNode", "DAGOutNode", "DAGNode")] +
            [T(f"qiskit.dagcircuit.dagnode.{c}", "__init__", False) for c in ("DAGOpNode", "DAGInNode", "DAGOutNode", "DAGNode")],
    "Delete the dag= keyword argument (it was ignored since 1.3).",
    [N + "removal_13022-13f237b337e3d5fb.yaml"], "optional_param_removal", filters={"keywords": ["dag"]})

# 37 DAGNode.sort_key
add(V + "DAGNode.sort_key is a field in crates/circuit/src/dag_node.rs at 1.2.0 (line 72) and is absent from the Rust DAGNode classes at 2.0.0.",
    "reference", [T(f"qiskit.dagcircuit.{c}", "sort_key", True) for c in ("DAGNode", "DAGOpNode", "DAGInNode", "DAGOutNode")],
    "Recompute: str(node.wire) for DAGInNode/DAGOutNode, else ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)) (release note).",
    [N + "remove-deprecated-sort-key-8921c52db826c8ba.yaml"], "field_removal")

# 38 control_flow_op_nodes
add(V + "DAGCircuit.control_flow_op_nodes returned None when empty in 1.x (per the release note; not re-read in the 1.2.0 source) and returns a list at 2.0.0 (crates/circuit/src/dag_circuit.rs:3642 returns Vec).",
    "call", [T(e, "control_flow_op_nodes", True) for e in dag],
    "Use 'if not nodes:' (works in both 1.x and 2.x) instead of 'if nodes is None:'.",
    [N + "control-flow-op-nodes-ceece8c398bd30ee.yaml"])

# 39 BasicSimulator
bs = ["qiskit.providers.basic_provider.BasicSimulator", "qiskit.providers.basic_provider.basic_simulator.BasicSimulator"]
add(V + "BasicSimulator.configuration (basic_simulator.py:215) and run_experiment (:586) exist at 1.2.0 and are removed at 2.0.0; BasicSimulator can no longer simulate classical control flow expressed with c_if/condition.",
    "reference", [T(e, m, False) for e in bs for m in ("configuration", "run_experiment")],
    "backend.configuration().n_qubits -> backend.num_qubits; basis_gates -> backend.target.operation_names; coupling_map -> backend.target.build_coupling_map(); name -> backend.name. run_experiment has no replacement (Qobj removed).",
    [N + "remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"], "method_removal")

# 40 Result
add(V + "Result.__init__(backend_name, backend_version, qobj_id, job_id, success, results, ...) at 1.2.0 becomes keyword-only (*, backend_name=None, backend_version=None, job_id=None, success=None, results=None, ...) at 2.0.0; qobj_id is no longer a named parameter (it lands in metadata via **kwargs).",
    "call", [T("qiskit.result.Result", "__init__", False), T("qiskit.result.result.Result", "__init__", False)],
    "Result(backend_name='name', backend_version=..., job_id=..., success=True, results=[...]) - pass every argument by keyword.",
    [N + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"], "required_param_removal")

# 41 measure_active
add(V + "QuantumCircuit.measure_active names the classical register 'measure' at 1.2.0 (quantumcircuit.py:3902) and 'meas' at 2.0.0 (quantumcircuit.py:4062/4099).",
    "call", [T(e, "measure_active", True) for e in qc_ent],
    "Look up counts / registers by the name 'meas' instead of 'measure' (qc.cregs[0].name, bit-string keys of per-register results).",
    [N + "closes_12345-2356fd2d919e3f4a.yaml"])

# 42 qpy
add(V + "qpy.dump: QPY_VERSION 12 -> 14 and QPY_COMPATIBILITY_VERSION 10 -> 13 (qiskit/qpy/common.py), so dump(version=<13) is no longer possible and the current format version is 14 (loadable by Qiskit >= 1.3 only for v13); ScheduleBlock dumping removed; qpy.load of v10-12 payloads needs symengine (MissingOptionalLibrary otherwise).",
    "call", [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump"), T("qiskit.qpy.load"), T("qiskit.qpy.interface.load"), T("qiskit.qpy.common.QPY_COMPATIBILITY_VERSION")],
    "To produce payloads readable by Qiskit 1.x call qpy.dump(..., version=13) (v13 is the minimum emitted). Install symengine 0.11.0/0.13.0 to load v10-12 payloads. Do not dump ScheduleBlock.",
    [N + "qpy-missing-symengine-ee8265348c992ef3.yaml", N + "remove-pulse-qpy-07a96673c8f10e38.yaml", "releasenotes/notes/1.3/add-qpy-v13-3b22ae33045af6c1.yaml"])

# 43 ProductFormula atomic_evolution
pf = [f"qiskit.synthesis.{c}" for c in ("ProductFormula", "LieTrotter", "SuzukiTrotter", "QDrift")] + \
     [f"qiskit.synthesis.evolution.{c}" for c in ("ProductFormula", "LieTrotter", "SuzukiTrotter", "QDrift")]
add(V + "ProductFormula.__init__ atomic_evolution annotation at 1.2.0: Callable[[Pauli|SparsePauliOp, float], QuantumCircuit]; at 2.0.0: Callable[[QuantumCircuit, Pauli|SparsePauliOp, float], None] (the old two-argument form is gone).",
    "call", [T(e, "__init__", False) for e in pf],
    "Before: def f(pauli_op, time) -> QuantumCircuit  After: def f(evol_circuit, pauli_op, time): append the evolution to evol_circuit in place (release note).",
    [N + "fixes_13858-2dacfc0431c1a6ea.yaml"])

# 44 timeline_drawer target
add(V + "timeline.draw (exported as qiskit.visualization.timeline_drawer) gained 'target' (qiskit/visualization/timeline/interface.py); with Instruction.duration removed, the drawer needs target= to know durations.",
    "call", [T("qiskit.visualization.timeline_drawer"), T("qiskit.visualization.timeline.draw"), T("qiskit.visualization.timeline.interface.draw")],
    "timeline_drawer(circuit, ...) -> timeline_drawer(circuit, target=backend.target, ...).",
    [N + "remove-deadweight-5d68e3fa42fc19bd.yaml"], "optional_param_addition")

# 45 idle_wires default
add(V + "circuit_drawer / QuantumCircuit.draw: config default 'circuit_idle_wires' True (1.2.0 circuit_visualization.py:206) -> 'auto' (2.0.0 :210); 'auto' hides idle wires for circuits that have a layout.",
    "call", [T("qiskit.visualization.circuit_drawer"), T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "Pass idle_wires=True to keep showing idle wires of laid-out (transpiled) circuits.",
    [N + "closes_12361-d3ea2c442a4a74a7.yaml"], "default_value_change", filters={"omits": [{"name": "idle_wires", "position": 10}]})
add(V + "Same default change for QuantumCircuit.draw (idle_wires index 9, self not counted).",
    "call", [T(e, "draw", True) for e in qc_ent],
    "Pass idle_wires=True to keep showing idle wires of laid-out (transpiled) circuits.",
    [N + "closes_12361-d3ea2c442a4a74a7.yaml"], "default_value_change", filters={"omits": [{"name": "idle_wires", "position": 9}]})

# 46 translation plugin directionality
add(V + "Translation-stage plugins must now respect Target gate directionality; the preset pass managers no longer add fix-up passes.",
    "subclass", [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
    "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the plugin's PassManager if the translation stage does not guarantee directionality (release note).",
    [N + "translation-direction-40059e267f77e178.yaml"])

# 47 QuantumVolume
add(V + "QuantumVolume now calls the Rust quantum_volume (qiskit/circuit/library/quantum_volume.py:22,104 at 2.0.0; not present at 1.2.0) and generates different circuits for a given seed (introduced in 1.3).",
    "call", [T("qiskit.circuit.library.QuantumVolume", "__init__", False), T("qiskit.circuit.library.quantum_volume.QuantumVolume", "__init__", False)],
    "No code change possible; to reproduce old seeded circuits generate them with the old release (flatten=True), qpy.dump, and load them.",
    ["releasenotes/notes/1.3/add-qv-function-a8990e248d5e7e1a.yaml"])

# 48 environment BCs
add("Qiskit 2.0.0 requires a 64-bit platform (no i686 Linux / 32-bit Windows wheels); the minimum Python is 3.9 since 1.3 (3.8 dropped); building from source needs Rust >= 1.79.",
    "environment", None, "Run on a 64-bit platform with Python >= 3.9.",
    [N + "64-bit-only-4132f330ec7804b3.yaml", "releasenotes/notes/1.3/py3.9-min-now-c9781484a0eb288e.yaml", N + "bump-msrv-f655886d03b493f2.yaml"])
add("sympy and symengine are no longer guaranteed installed. qpy.load of v10-12 payloads needs symengine 0.11.0/0.13.0 (or sympy for older QPY); ParameterExpression.sympify, array_to_latex and Operator.draw can raise MissingOptionalLibrary without sympy. Also symengine was capped < 0.14 in 1.2.x.",
    "environment", None, "Add sympy (and symengine where loading old QPY) to the client's own dependencies if those APIs are used.",
    [N + "qpy-missing-symengine-ee8265348c992ef3.yaml"])

json.dump({"breaking_changes": bcs}, open("/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.2.0-2.0.0__r1/work/bc_final_list.json", "w"), indent=1)
print(len(bcs))
