import json
N = "releasenotes/notes/"
bcs = []


def T(fqn, member=None, unc=False):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(unc)
    return d


def add(desc, bt, typ, targets, adapt, refs, flag=False, req="", filters=None):
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    bcs.append({"Id": len(bcs), "Reference": refs, "BC_description": desc, "bc_type": bt, "Changed_object": co,
                "Adaptation_method": adapt, "RequireInfo": req if flag else "", "RequireInfoFlag": flag})


def mods(*names):
    return [T(n) for n in names]


CV = "Verified in library clone: present at tag 1.1.2, absent at tag 2.3.1 (git grep / ls-tree)."

# --- Providers / BackendV1
add("Qiskit 2.0 removed the BackendV1 model: class BackendV1, BackendV2Converter, convert_to_target (qiskit.providers.backend_compat), and exceptions BackendPropertyError/BackendConfigurationError. " + CV,
    "class_removal", "reference",
    mods("qiskit.providers.BackendV1", "qiskit.providers.backend.BackendV1", "qiskit.providers.BackendV2Converter",
         "qiskit.providers.backend_compat", "qiskit.providers.exceptions.BackendPropertyError",
         "qiskit.providers.exceptions.BackendConfigurationError"),
    "Before: class MyBackend(BackendV1) / BackendV2Converter(backend). After: implement qiskit.providers.BackendV2 (exposing a Target) per the migration guide linked in the release note (https://quantum.cloud.ibm.com/docs/migration-guides/qiskit-backendv1-to-v2). Concrete rewrite depends on the backend.",
    [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", "https://quantum.cloud.ibm.com/docs/migration-guides/qiskit-backendv1-to-v2"],
    True, "Release note gives only the target model (BackendV2/Target) and an external guide, not a per-call Before->After; fix depends on how the client used BackendV1.")
add("Qiskit 2.0 removed the qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, ...). " + CV + " (qiskit/providers/models has no files at 2.3.1).",
    None, "reference", mods("qiskit.providers.models"),
    "Before: from qiskit.providers.models import BackendProperties. After: read data from the BackendV2 / Target (e.g. backend.name, backend.num_qubits, backend.target.operation_names, backend.target.build_coupling_map()) per the table in the 1.3 BasicSimulator.configuration deprecation note.",
    [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", N + "1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml"])
add("Qiskit 2.0 removed the abstract base classes Provider and ProviderV1 (qiskit.providers.provider module). " + CV,
    "class_removal", "reference", mods("qiskit.providers.Provider", "qiskit.providers.ProviderV1", "qiskit.providers.provider"),
    "Before: class MyProvider(ProviderV1): ... After: drop ProviderV1 as the parent class and implement get_backend(self, name=None, **kwargs) yourself (example in the release note).",
    [N + "2.0/remove_provider_abc-87b611c223311a40.yaml"])
add("Qiskit 2.0 removed BasicSimulator.configuration() and BasicSimulator.run_experiment(). Verified: both defs in basic_simulator.py at 1.1.2, absent at 2.3.1.",
    "method_removal", "reference",
    [T("qiskit.providers.basic_provider.BasicSimulator", "configuration"), T("qiskit.providers.basic_provider.BasicSimulator", "run_experiment"),
     T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "configuration"), T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "run_experiment")],
    "Before: backend.configuration().n_qubits. After: backend.num_qubits; backend.configuration().basis_gates -> backend.target.operation_names; coupling_map -> backend.target.build_coupling_map() (table in the 1.3 deprecation note).",
    [N + "2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml", N + "1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml"])
add("Qiskit 2.0 removed Qobj and related classes (the qiskit.qobj package: QasmQobj, PulseQobj, QobjHeader, ...), the assembler package (qiskit.assembler: assemble_circuits, assemble_schedules, disassemble, RunConfig) and qiskit.compiler.assemble (compiler/assembler.py). " + CV,
    None, "reference", mods("qiskit.qobj", "qiskit.assembler", "qiskit.compiler.assemble", "qiskit.compiler.assembler"),
    "Qobj/assemble are obsolete; pass QuantumCircuits to transpile and backend.run / primitives directly; parameter binding via QuantumCircuit.assign_parameters. Before: assemble(circuits). After: backend.run(circuits) / primitives; qc.assign_parameters(...).",
    [N + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml", N + "1.2/deprecate_assemble-67486b4d0a8d4f96.yaml"])
add("Instruction.assemble was removed in 2.0 (def at instruction.py:359 in 1.1.2, absent at 2.3.1).",
    "method_removal", "reference", [T("qiskit.circuit.Instruction", "assemble", True)],
    "No replacement: Qobj is removed; remove the call.", [N + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml"])
add("MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result.models (exported from qiskit.result); the old import path no longer exists. " + CV,
    "alias_removal", "reference", mods("qiskit.qobj.utils.MeasLevel", "qiskit.qobj.utils.MeasReturnType", "qiskit.qobj.utils"),
    "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType. After: from qiskit.result import MeasLevel, MeasReturnType (class MeasLevel at qiskit/result/models.py:28 in 2.3.1).",
    [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"])
add("Result(...) constructor no longer accepts positional arguments (signature at 2.3.1 starts with '*'; qobj_id parameter removed, now an arbitrary kwarg stored in metadata). Old signature was (backend_name, backend_version, qobj_id, job_id, success, results, ...).",
    "param_reordering", "call", [T("qiskit.result.Result", "__init__"), T("qiskit.result.result.Result", "__init__")],
    "Before: Result('name', 'v1', 'qobj', 'job', True, results). After: Result(backend_name='name', backend_version='v1', job_id='job', success=True, results=results).",
    [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", "library: qiskit/result/result.py 1.1.2 vs 2.3.1"])
add("Qiskit 2.0 removed the fake V1 backends and base classes from qiskit.providers.fake_provider: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. " + CV,
    "class_removal", "reference",
    [T("qiskit.providers.fake_provider." + n) for n in ["FakeBackend", "FakePulseBackend", "FakeQasmBackend", "Fake1Q", "FakeOpenPulse2Q", "FakeOpenPulse3Q", "Fake5QV1", "Fake20QV1", "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1"]]
    + mods("qiskit.providers.fake_provider.backends_v1", "qiskit.providers.fake_provider.fake_backend", "qiskit.providers.fake_provider.fake_1q",
           "qiskit.providers.fake_provider.fake_qasm_backend", "qiskit.providers.fake_provider.fake_pulse_backend",
           "qiskit.providers.fake_provider.fake_openpulse_2q", "qiskit.providers.fake_provider.fake_openpulse_3q"),
    "Before: backend = Fake5QV1(). After: GenericBackendV2(num_qubits=5, ...) (qiskit.providers.fake_provider.GenericBackendV2), as stated in the release note.",
    [N + "2.0/remove-fake-v1-backends-b66bc47886702904.yaml"])
pm = ["instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"]
add("BackendV2 pulse methods instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel were removed (Pulse removal, 2.0). Defined in qiskit/providers/backend.py at 1.1.2, absent at 2.3.1.",
    "method_removal", "reference",
    [T("qiskit.providers.BackendV2", m, True) for m in pm] + [T("qiskit.providers.backend.BackendV2", m, True) for m in pm],
    "No replacement; pulse support is removed entirely.", [N + "2.0/remove-pulse-eb43f66499092489.yaml"])
add("GenericBackendV2 no longer accepts pulse arguments (calibrate_instructions and pulse channel info) after Pulse removal in 2.0.",
    "optional_param_removal", "call",
    [T("qiskit.providers.fake_provider.GenericBackendV2", "__init__"), T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", "__init__")],
    "Remove the calibrate_instructions / pulse channel arguments; no replacement.", [N + "2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],
    True, "Removed keyword names beyond 'calibrate_instructions' not individually checked against the 1.1.2 signature.")

# --- Pulse
add("Qiskit Pulse was completely removed in 2.0: qiskit.pulse, qiskit.scheduler (schedule_circuit, ScheduleConfig, as_soon_as_possible, as_late_as_possible), qiskit.compiler.schedule/sequence (modules compiler/scheduler.py and sequencer.py), qiskit.visualization pulse_drawer / pulse_v2, and qiskit.transpiler.passes.calibration. " + CV,
    None, "reference",
    mods("qiskit.pulse", "qiskit.scheduler", "qiskit.compiler.schedule", "qiskit.compiler.sequence", "qiskit.compiler.scheduler", "qiskit.compiler.sequencer",
         "qiskit.visualization.pulse_drawer", "qiskit.visualization.pulse_drawer_v2", "qiskit.visualization.pulse_v2", "qiskit.transpiler.passes.calibration"),
    "No replacement in Qiskit; users needing Pulse must stay on Qiskit < 2.0 (release note).",
    [N + "2.0/remove-pulse-eb43f66499092489.yaml", N + "2.0/remove-schedule-sequence-a6249577da8d1c86.yaml", N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
add("Pulse-related transpiler passes removed in 2.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates. " + CV,
    "class_removal", "reference",
    [T("qiskit.transpiler.passes." + n) for n in ["PulseGates", "ValidatePulseGates", "RXCalibrationBuilder", "RZXCalibrationBuilder", "RZXCalibrationBuilderNoEcho", "EchoRZXWeylDecomposition", "NormalizeRXAngle", "rzx_templates"]]
    + mods("qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition", "qiskit.transpiler.passes.optimization.normalize_rx_angle", "qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation"),
    "No replacement (Pulse removed).", [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
add("Calibration API removed in 2.0: QuantumCircuit.calibrations / has_calibration_for / add_calibration, DAGCircuit.calibrations / has_calibration_for / add_calibration, DAGDependency.calibrations; Target.has_calibration / get_calibration / instruction_schedule_map / update_from_instruction_schedule_map. Verified defined at 1.1.2, absent at 2.3.1 (python files; no 'calibration' in crates/circuit/src/dag_circuit.rs).",
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", m, True) for m in ["calibrations", "has_calibration_for", "add_calibration"]]
    + [T("qiskit.dagcircuit.DAGCircuit", m, True) for m in ["calibrations", "has_calibration_for", "add_calibration"]]
    + [T("qiskit.dagcircuit.DAGDependency", "calibrations", True)]
    + [T("qiskit.transpiler.Target", m, True) for m in ["has_calibration", "get_calibration", "instruction_schedule_map", "update_from_instruction_schedule_map"]],
    "No replacement (Pulse removed).", [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
add("InstructionProperties no longer takes/has 'calibration' (constructor is now (duration=None, error=None)); removed with Pulse in 2.0. At 1.1.2 signature was __init__(duration, error, calibration).",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.InstructionProperties", "__init__"), T("qiskit.transpiler.target.InstructionProperties", "__init__")],
    "Drop the calibration argument/attribute.", [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],
    True, "2.3.1 InstructionProperties derives from a Rust base class; the new constructor signature was not read directly, only the release note.")

# --- primitives
add("Qiskit 2.0 removed the V1 primitive implementations and aliases: Estimator, Sampler, BackendEstimator, BackendSampler (qiskit.primitives) and BaseEstimator / BaseSampler (aliases of BaseEstimatorV1/BaseSamplerV1). BaseEstimatorV1/BaseSamplerV1 are kept. " + CV,
    "class_removal", "reference",
    [T("qiskit.primitives." + n) for n in ["Estimator", "Sampler", "BackendEstimator", "BackendSampler", "BaseEstimator", "BaseSampler"]]
    + mods("qiskit.primitives.estimator", "qiskit.primitives.sampler", "qiskit.primitives.backend_estimator", "qiskit.primitives.backend_sampler"),
    "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2; BaseEstimator -> BaseEstimatorV2; BaseSampler -> BaseSamplerV2. V2 uses PUB inputs and different result types (not drop-in).",
    [N + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],
    True, "Release note names the V2 counterparts but the V2 run() signature/result shape differs (PUBs); a mechanical per-call Before->After is not provided.")
add("Primitive utility functions init_circuit, init_observable, final_measurement_mapping (qiskit.primitives.utils) were removed in 2.0. " + CV,
    "method_removal", "reference",
    [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"), T("qiskit.primitives.utils.final_measurement_mapping")],
    "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout (or mthree.utils.final_measurement_mapping).",
    [N + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"])
add("BackendSamplerV2 / BackendEstimatorV2 no longer accept BackendV1 backends (BackendV1 removed in 2.0).",
    None, "call", [T("qiskit.primitives.BackendSamplerV2", "__init__"), T("qiskit.primitives.BackendEstimatorV2", "__init__")],
    "Pass a BackendV2 as backend=.", [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"])
add("BitArray.slice_bits / slice_shots now raise IndexError instead of ValueError for out-of-range indices (1.2).",
    None, "call",
    [T("qiskit.primitives.BitArray", "slice_bits", True), T("qiskit.primitives.BitArray", "slice_shots", True),
     T("qiskit.primitives.containers.bit_array.BitArray", "slice_bits"), T("qiskit.primitives.containers.bit_array.BitArray", "slice_shots")],
    "Before: except ValueError. After: except IndexError.", [N + "1.2/fix-bitarray-slice-bits-shots-c9cb7e5d907722f5.yaml"],
    True, "BitArray.__getitem__ also changed but is not locatable by a member pattern; only slice_bits/slice_shots are patterned.")

# --- transpiler passes removed
add("StochasticSwap pass and the 'stochastic' routing plugin were removed in 2.0. " + CV,
    "class_removal", "reference",
    mods("qiskit.transpiler.passes.StochasticSwap", "qiskit.transpiler.passes.routing.StochasticSwap", "qiskit.transpiler.passes.routing.stochastic_swap"),
    "Before: PassManager(StochasticSwap(coupling, 20, 13)). After: PassManager(SabreSwap(backend.target, 'basic')); transpile(routing_method='stochastic') -> routing_method='sabre' (release-note examples). Not an identical algorithm.",
    [N + "2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml", N + "1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml"])
add("Legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures (and base_scheduler module) removed in 2.0. " + CV,
    "class_removal", "reference",
    [T("qiskit.transpiler.passes." + n) for n in ["ASAPSchedule", "ALAPSchedule", "DynamicalDecoupling", "AlignMeasures"]]
    + mods("qiskit.transpiler.passes.scheduling.asap", "qiskit.transpiler.passes.scheduling.alap", "qiskit.transpiler.passes.scheduling.dynamical_decoupling",
           "qiskit.transpiler.passes.scheduling.alignments.align_measures", "qiskit.transpiler.passes.scheduling.base_scheduler"),
    "ASAPSchedule->ASAPScheduleAnalysis, ALAPSchedule->ALAPScheduleAnalysis, DynamicalDecoupling->PadDynamicalDecoupling, AlignMeasures->ConstrainedReschedule (release notes). Analysis passes are used together with padding passes.",
    [N + "2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"])
add("CXCancellation pass removed in 2.0. " + CV,
    "class_removal", "reference",
    mods("qiskit.transpiler.passes.CXCancellation", "qiskit.transpiler.passes.optimization.CXCancellation", "qiskit.transpiler.passes.optimization.cx_cancellation"),
    "Before: CXCancellation(). After: InverseCancellation([CXGate()]).", [N + "2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"])
add("ConvertConditionsToIfOps pass removed in 2.0 together with Instruction.condition. " + CV,
    "class_removal", "reference",
    mods("qiskit.transpiler.passes.ConvertConditionsToIfOps", "qiskit.transpiler.passes.utils.ConvertConditionsToIfOps", "qiskit.transpiler.passes.utils.convert_conditions_to_if_ops"),
    "Use IfElseOp directly to classically condition operations.", [N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"])
add("PadDelay and PadDynamicalDecoupling now need either target or durations at construction (instruction.duration attributes are gone, 2.0). Verified BasePadding.__init__ gained durations (1.1.2: target only; 2.3.1: target, durations). Only passes constructed with neither break.",
    "optional_param_addition", "call",
    [T("qiskit.transpiler.passes.PadDelay", "__init__"), T("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__")],
    "Before: PadDelay(). After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)).",
    [N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", "library: qiskit/transpiler/passes/scheduling/padding/base_padding.py"],
    True, "The requirement of target/durations comes from the release note; PadDelay.__init__ itself was not diffed.")
add("Pass constructors dropped BackendProperties arguments in 2.0: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props). Signatures compared at 1.1.2 vs 2.3.1; positional uses shift (DenseLayout(coupling_map, backend_prop, target) -> (coupling_map, target); VF2PostLayout(target, coupling_map, properties, seed, ...) -> (target, seed, ...)).",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.DenseLayout", "__init__"), T("qiskit.transpiler.passes.VF2Layout", "__init__"),
     T("qiskit.transpiler.passes.VF2PostLayout", "__init__"), T("qiskit.transpiler.passes.UnitarySynthesis", "__init__")],
    "Pass target=Target(...) (instruction properties added with Target.add_instruction) instead of backend_prop/properties/backend_props; for VF2PostLayout also drop coupling_map (use target).",
    [N + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml"])
add("BasePassManager.run: keyword 'property_set' is now reserved and cannot be forwarded as a kwarg to the subclass conversion (2.0).",
    None, "call", [T("qiskit.passmanager.BasePassManager", "run", True)],
    "Rename any custom 'property_set' keyword used with run().", [N + "2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml"],
    True, "Only the reserved-keyword semantics are documented; the run() signature was not compared at both tags.")

# --- transpile & preset
add("transpile() default optimization_level changed from 1 to 2 (1.2; confirmed: 1.1.2 transpiler.py:318 config.get('transpile_optimization_level', 1) vs 2.3.1:254 ..., 2). Calls relying on the default now optimise more and no longer imply a trivial layout. In the 1.1.2 signature optimization_level is positional index 16 (circuits=0).",
    "default_value_change", "call",
    [T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"), T("qiskit.transpile")],
    "To keep old behaviour: transpile(qc, ..., optimization_level=1).",
    [N + "1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml"],
    filters={"omits": [{"name": "optimization_level", "position": 16}]})
add("Argument backend_properties was removed in 2.0 (BackendProperties removed) from transpile(), generate_preset_pass_manager(), PassManagerConfig(), generate_routing_passmanager() and Target.from_configuration() (signatures compared at both tags for transpile, PassManagerConfig, generate_routing_passmanager, Target.from_configuration).",
    "optional_param_removal", "call",
    [T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"), T("qiskit.transpile"),
     T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
     T("qiskit.transpiler.PassManagerConfig", "__init__"), T("qiskit.transpiler.passmanager_config.PassManagerConfig", "__init__"),
     T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
     T("qiskit.transpiler.Target", "from_configuration"), T("qiskit.transpiler.target.Target", "from_configuration")],
    "Remove backend_properties; put gate errors/durations into a Target via Target.add_instruction(...) and pass target=.",
    [N + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml"])
add("transpile() and generate_preset_pass_manager(): arguments instruction_durations and timing_constraints were removed in 2.0 (signature diff confirmed for transpile; generate_preset_pass_manager at 2.3.1 has neither). Passing custom basis_gates raises ValueError.",
    "optional_param_removal", "call",
    [T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"), T("qiskit.transpile"),
     T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Before: transpile(qc, instruction_durations=d, timing_constraints=t). After: target = Target.from_configuration(..., instruction_durations=d, timing_constraints=t); transpile(qc, target=target). Custom basis gates: Target.from_configuration(basis_gates=[...], num_qubits=2, custom_name_mapping={'my_x': XGate()}).",
    [N + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml"])
add("Argument inst_map was removed (Pulse removal, 2.0) from transpile(), generate_preset_pass_manager(), PassManagerConfig() and Target.from_configuration(). In transpile this shifts later positional arguments (coupling_map moved from index 4 to 3).",
    "param_reordering", "call",
    [T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"), T("qiskit.transpile"),
     T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.PassManagerConfig", "__init__"), T("qiskit.transpiler.Target", "from_configuration")],
    "Remove inst_map; pass remaining arguments by keyword.", [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
add("transpile() and generate_preset_pass_manager() no longer accept BackendV1 backends, and plot_gate_map / plot_error_map / plot_circuit_layout no longer accept BackendV1 (2.0).",
    None, "call",
    [T("qiskit.compiler.transpile"), T("qiskit.transpile"), T("qiskit.transpiler.generate_preset_pass_manager"),
     T("qiskit.visualization.plot_gate_map"), T("qiskit.visualization.plot_error_map"), T("qiskit.visualization.plot_circuit_layout")],
    "Pass a BackendV2 (or target=).", [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"])
add("transpile(): new argument qubits_initially_zero (default True, 1.3) makes transpile assume qubits start in |0> (affects HighLevelSynthesis). Verified in the transpile signature at 2.3.1 (absent at 1.1.2).",
    "optional_param_addition", "call", [T("qiskit.compiler.transpile"), T("qiskit.transpile")],
    "If qubits may start in an arbitrary state: transpile(qc, qubits_initially_zero=False).", [N + "1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml"])
add("Default routing plugin is now 'default' (alias of 'sabre' in 2.0) and default translation plugin is 'default' (alias of 'translator'); the name 'default' is reserved for the built-in plugins. Level-0 default routing changed StochasticSwap -> SabreSwap in 1.2.",
    None, "call",
    [T("qiskit.compiler.transpile"), T("qiskit.transpile"), T("qiskit.transpiler.generate_preset_pass_manager")],
    "Pin routing_method='sabre' / translation_method='translator' to keep behaviour; custom plugins must not be named 'default'.",
    [N + "2.0/default-routing-e63e1bf5a1a78891.yaml", N + "2.0/default-translation-stage-9d0335e354751af0.yaml", N + "1.2/sabre_level0-1524f01965257f3f.yaml"],
    True, "Semantic behaviour change taken from release notes only; pattern is deliberately broad (all transpile calls).")
add("generate_routing_passmanager: default seed_transpiler changed from None to -1 (2.0; verified in common.py). Old signature (routing_pass, target, coupling_map, vf2_call_limit, backend_properties, seed_transpiler, ...): seed_transpiler at index 5.",
    "default_value_change", "call", [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    "To keep old behaviour: generate_routing_passmanager(..., seed_transpiler=None).", [N + "2.0/vf2-order-3ef2b4ca5ebd0588.yaml"],
    filters={"omits": [{"name": "seed_transpiler", "position": 5}]})
add("Translation plugins must now respect gate directionality; preset pass managers no longer add a fix-up stage and no longer populate the 'pre_optimization' stage (2.0). Custom PassManagerStagePlugin translation plugins are affected.",
    None, "subclass", [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
    "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the plugin's pass manager (example in release note).",
    [N + "2.0/translation-direction-40059e267f77e178.yaml"],
    True, "Only translation-stage plugins are affected; pattern matches every PassManagerStagePlugin subclass.")
add("SolovayKitaev default recursion_degree changed 3 -> 5 (verified: solovay_kitaev_synthesis.py 1.1.2 line 136 vs 2.3.1 line ~157); default basic-approximation depth is 12; serialisation of basic approximations changed (legacy still readable).",
    "default_value_change", "call",
    [T("qiskit.transpiler.passes.SolovayKitaev", "__init__"), T("qiskit.transpiler.passes.synthesis.SolovayKitaev", "__init__")],
    "Pass recursion_degree=3 explicitly to keep old accuracy/runtime.",
    [N + "2.1/sk-rust-cfd5b85115e7e858.yaml", "library: qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],
    filters={"omits": [{"name": "recursion_degree", "position": 0}]})
add("qs_decomposition: defaults of opt_a1 and opt_a2 changed True -> None (2.2; None chooses by whether the matrix is controlled). Verified in qsd.py at both tags.",
    "default_value_change", "call",
    [T("qiskit.synthesis.qs_decomposition"), T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
    "To keep old behaviour: qs_decomposition(mat, opt_a1=True, opt_a2=True).", [N + "2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml"])

# --- circuit
add("Instruction.condition, Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed in 2.0 (defined in instruction.py/instructionset.py at 1.1.2, absent at 2.3.1). Control-flow ops (IfElseOp etc.) keep their own condition attribute.",
    "method_removal", "reference",
    [T("qiskit.circuit.Instruction", "c_if", True), T("qiskit.circuit.Instruction", "condition_bits", True),
     T("qiskit.circuit.InstructionSet", "c_if", True), T("qiskit.circuit.Instruction", "condition", True)],
    "Before: qc.x(0).c_if(0, 1). After: with qc.if_test((qc.clbits[0], True)): qc.x(0) (release-note example).", [N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"])
add("Instruction.duration and Instruction.unit were removed in 2.0 (instruction.py:340-355 at 1.1.2, absent at 2.3.1), including the duration/unit constructor arguments.",
    "field_removal", "reference",
    [T("qiskit.circuit.Instruction", "duration", True), T("qiskit.circuit.Instruction", "unit", True)],
    "Set durations in Target / InstructionProperties.duration (seconds); use QuantumCircuit.estimate_duration().", [N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
    True, "The removed constructor kwargs (Instruction(..., duration=, unit=)) are not separately patterned.")
add("QuantumCircuit.cast, cls_instances, cls_prefix, cbit_argument_conversion, qbit_argument_conversion were removed in 2.0 (defined in quantumcircuit.py at 1.1.2, absent at 2.3.1).",
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", m) for m in ["cast", "cls_instances", "cls_prefix", "cbit_argument_conversion", "qbit_argument_conversion"]],
    "No replacement provided.", [N + "2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"])
add("Module qiskit.circuit.add_control and its add_control function were removed (now private qiskit/circuit/_add_control.py; add_control.py deleted).",
    "method_removal", "reference", [T("qiskit.circuit.add_control"), T("qiskit.circuit.add_control.add_control")],
    "Before: add_control(SomeGate(...), n). After: SomeGate(...).control(n).", [N + "2.0/private-add_control-2367872c0f7136c4.yaml"])
add("The classical_function / classicalfunction package (qiskit.circuit.classicalfunction: ClassicalFunction, BooleanExpression, classical_function decorator) was removed in 2.0; BooleanExpression now lives in qiskit.synthesis.boolean. Verified qiskit/circuit/classicalfunction has no files at 2.3.1.",
    None, "reference", mods("qiskit.circuit.classicalfunction", "qiskit.circuit.classical_function"),
    "Use PhaseOracleGate / BitFlipOracleGate to build circuits from boolean expressions.",
    [N + "2.0/remove_classical_function-7d9057bc5c77d268.yaml", N + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"])
add("PhaseOracle no longer relies on tweedledum: the synthesizer parameter was removed and expression must be a str (2.0).",
    "optional_param_removal", "call",
    [T("qiskit.circuit.library.PhaseOracle", "__init__"), T("qiskit.circuit.library.phase_oracle.PhaseOracle", "__init__")],
    "Pass a string expression and drop synthesizer=. PhaseOracleGate is the future replacement (PhaseOracle deprecated in 2.2).",
    [N + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],
    True, "The synthesizer parameter removal was not diffed in phase_oracle.py.")
add("Bit and Register (and QuantumRegister/ClassicalRegister/Qubit/Clbit) became Rust-backed in 2.0: they can no longer be subclassed, the base Bit/Register cannot be instantiated, and 'is' identity is not guaranteed.",
    None, "subclass",
    [T("qiskit.circuit.Bit"), T("qiskit.circuit.Register"), T("qiskit.circuit.QuantumRegister"), T("qiskit.circuit.ClassicalRegister"),
     T("qiskit.circuit.Qubit"), T("qiskit.circuit.Clbit")],
    "Do not subclass; compare with == instead of is.", [N + "2.0/add-bit-register-rust-979dd113aefb3563.yaml"])
add("The circuit submodule paths qiskit.circuit.quantumregister, classicalregister, register and bit were deleted (python files absent at 2.3.1; no sys.modules shim found by git grep in qiskit/ and crates/). Import the names from qiskit.circuit instead.",
    "alias_removal", "import",
    mods("qiskit.circuit.quantumregister", "qiskit.circuit.classicalregister", "qiskit.circuit.register", "qiskit.circuit.bit"),
    "Before: from qiskit.circuit.quantumregister import QuantumRegister. After: from qiskit.circuit import QuantumRegister.",
    ["library: git diff --name-status 1.1.2 2.3.1 -- qiskit/circuit"],
    True, "Undocumented in release notes; not executed against a built 2.3.1, so a runtime shim cannot be fully excluded.")
add("qiskit.utils.multiprocessing module was deleted (undocumented); local_hardware_info and is_main_process remain exported from qiskit.utils (1.1.2 imported them from .multiprocessing, 2.3.1 from .parallel).",
    "alias_removal", "import", mods("qiskit.utils.multiprocessing"),
    "Before: from qiskit.utils.multiprocessing import local_hardware_info. After: from qiskit.utils import local_hardware_info.",
    ["library: qiskit/utils/__init__.py at 1.1.2 vs 2.3.1"])
add("The decorators deprecate_function and deprecate_arguments were removed from qiskit.utils.deprecation in 2.0 (verified).",
    "method_removal", "reference",
    [T("qiskit.utils.deprecation.deprecate_function"), T("qiskit.utils.deprecation.deprecate_arguments"),
     T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments")],
    "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg.", [N + "2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"])
add("The 'dag' constructor argument of DAGNode and subclasses and DAGNode.sort_key were removed in 2.0 (sort_key slot present in dagnode.py at 1.1.2; DAG node classes are now Rust-defined).",
    "optional_param_removal", "reference",
    [T("qiskit.dagcircuit.DAGNode"), T("qiskit.dagcircuit.DAGOpNode"), T("qiskit.dagcircuit.DAGInNode"), T("qiskit.dagcircuit.DAGOutNode"),
     T("qiskit.dagcircuit.DAGOpNode", "sort_key", True)],
    "Drop dag=; compute a sort key manually (release-note snippet) if needed.",
    [N + "2.0/removal_13022-13f237b337e3d5fb.yaml", N + "2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml"],
    True, "Pattern is a broad reference to the node classes; the 'dag' keyword is not filtered.")
add("DAGCircuit.control_flow_op_nodes now always returns a list (previously None when empty). Verified Rust signature returns Vec at 2.3.1.",
    None, "call", [T("qiskit.dagcircuit.DAGCircuit", "control_flow_op_nodes", True)],
    "Replace 'if nodes is None' with 'if not nodes'.", [N + "2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"])
add("propagate_condition argument of DAGCircuit.substitute_node / substitute_node_with_dag is deprecated and ignored (2.0; verified kept in the signature as propagate_condition=None, to be removed in 3.0).",
    None, "call",
    [T("qiskit.dagcircuit.DAGCircuit", "substitute_node", True), T("qiskit.dagcircuit.DAGCircuit", "substitute_node_with_dag", True)],
    "Remove propagate_condition=... .", [N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
    True, "Still accepted at 2.3.1 (warning only); recorded as behaviour-only change.")
add("QuantumCircuit.measure_active now creates a classical register named 'meas' instead of 'measure' (2.0).",
    None, "call", [T("qiskit.circuit.QuantumCircuit", "measure_active")],
    "Update code or tests referring to the register name 'measure' to 'meas'.", [N + "2.0/closes_12345-2356fd2d919e3f4a.yaml"])
add("Gate.control(annotated=) default is now None (1.2; verified gate.py) and in 2.3 native controlled-gate classes are returned even with annotated=True; QuantumCircuit.control default annotated is None (2.3).",
    "default_value_change", "call",
    [T("qiskit.circuit.Gate", "control", True), T("qiskit.circuit.QuantumCircuit", "control", True)],
    "Set annotated=False explicitly to pin the pre-1.2 behaviour.",
    [N + "1.2/annotated-params-116288d5628f7ee8.yaml", N + "2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml", N + "2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml"],
    True, "Result-type change (AnnotatedOperation vs controlled class) is not locatable from the call alone; patterns are for .control calls.")
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit instead of a BlueprintCircuit (2.0).",
    None, "call", [T("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like", True)],
    "Use BlueprintCircuit.copy() if a blueprint is needed.", [N + "2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"])
add("ProductFormula (and LieTrotter, SuzukiTrotter, QDrift) atomic_evolution callable has a new signature: it receives the circuit and appends the evolution of the Pauli/time instead of returning a circuit (1.3/2.0). LieTrotter/SuzukiTrotter no longer wrap terms (wrap=True restores).",
    None, "call",
    [T("qiskit.synthesis.ProductFormula", "__init__"), T("qiskit.synthesis.LieTrotter", "__init__"), T("qiskit.synthesis.SuzukiTrotter", "__init__"), T("qiskit.synthesis.QDrift", "__init__")],
    "Rewrite atomic_evolution as a function that appends to the given circuit; add wrap=True to keep one decomposition level.",
    [N + "2.0/fixes_13858-2dacfc0431c1a6ea.yaml", N + "1.3/product-formula-improvements-1bc40650151cf107.yaml"],
    True, "Exact new callback parameter order not read from source; only the release-note description.")

# --- visualization
add("Circuit drawers: idle_wires default changed from True to 'auto' (2.0); circuits with a layout now hide idle wires. circuit_drawer signature 1.1.2: idle_wires: bool = True; 2.3.1: bool|str|None = None (config default 'auto').",
    "default_value_change", "call",
    [T("qiskit.visualization.circuit_drawer"), T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "To keep old behaviour: circuit_drawer(qc, idle_wires=True).", [N + "2.0/closes_12361-d3ea2c442a4a74a7.yaml"],
    filters={"omits": [{"name": "idle_wires", "position": 10}]})
add("array_to_latex, Operator.draw and ParameterExpression.sympify can raise MissingOptionalLibrary when sympy is not installed (2.0; sympy optional since 2.1).",
    None, "call", [T("qiskit.visualization.array_to_latex"), T("qiskit.circuit.ParameterExpression", "sympify", True)],
    "pip install sympy.", [N + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", N + "2.1/no-sympy-19687d5ca814042c.yaml"])

# --- qpy
add("QPY: QPY_COMPATIBILITY_VERSION raised 10 -> 13 and QPY_VERSION 12 -> 17 (verified qiskit/qpy/common.py); qpy.dump emits a newer format by default (v13 needs Qiskit >= 1.3); qpy.load of v10-12 needs symengine and <v13 needs sympy; ScheduleBlock serialisation removed.",
    None, "call", [T("qiskit.qpy.dump"), T("qiskit.qpy.load")],
    "Pass version=<n> (>= 13) to qpy.dump to target older readers; install symengine/sympy to load old payloads.",
    [N + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", N + "1.3/add-qpy-v13-3b22ae33045af6c1.yaml", N + "2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml", N + "2.0/remove-pulse-qpy-07a96673c8f10e38.yaml"])

# --- misc removed
add("qiskit.result.mitigation was removed in 2.0 (LocalReadoutMitigator, CorrelatedReadoutMitigator and utils). " + CV,
    None, "reference",
    mods("qiskit.result.mitigation", "qiskit.result.LocalReadoutMitigator", "qiskit.result.CorrelatedReadoutMitigator"),
    "No Qiskit alternative; use the mthree package (qiskit-addon-mthree).", [N + "2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"])

# --- environment
add("Environment: minimum Python is 3.9 (1.3) and 3.10 (2.3); 32-bit platforms unsupported since 2.0; sympy, symengine and python-dateutil are no longer installed dependencies (2.0/2.1); rustworkx>=0.15 (1.2); numpy minimum bumped in 2.3.1.",
    None, "environment", None,
    "Run on Python >= 3.10, 64-bit; install sympy / symengine / python-dateutil explicitly when used.",
    [N + "2.3/drop-python3.9-6aedf82b4aa9ad54.yaml", N + "2.0/64-bit-only-4132f330ec7804b3.yaml", N + "2.1/no-sympy-19687d5ca814042c.yaml",
     N + "2.1/no-dateutil-ca2ca5f5a75fbb22.yaml", N + "1.2/update-rustworkx-min-version-4f07aacfebccae80.yaml"])

json.dump({"breaking_changes": bcs}, open("work/bc_final_list.json", "w"), indent=1)
print(len(bcs))
