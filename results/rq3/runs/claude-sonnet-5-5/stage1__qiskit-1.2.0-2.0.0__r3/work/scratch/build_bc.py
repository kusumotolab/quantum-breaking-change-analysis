import json
R20 = "releasenotes/notes/2.0/"
bcs = []
def T(fqn, member=None, unc=False):
    d = {"fqn": fqn, "member": member}
    if member is not None: d["uncertain"] = bool(unc)
    return d
def bc(desc, typ, targets, adapt, refs, bc_type=None, filt=None, req=False, reqinfo="", cfg=None):
    co = {"type": typ}
    if targets: co["targets"] = targets
    if filt: co["argFilters"] = filt
    if cfg: co["moduleName"] = cfg
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": refs, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfoFlag": req, "RequireInfo": reqinfo if req else ""})

# 0 assemble
bc("Removed in 2.0.0 (deprecated 1.2): the assembler package and qiskit.compiler.assemble. Removed: qiskit.assemble, qiskit.compiler.assemble (module qiskit/compiler/assembler.py deleted), qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig; whole package deleted) and Instruction.assemble. qiskit/__init__.py no longer exports assemble.",
   "reference", [T("qiskit.assemble"), T("qiskit.compiler.assemble"), T("qiskit.compiler.assembler"), T("qiskit.assembler"), T("qiskit.circuit.Instruction","assemble"), T("qiskit.circuit.instruction.Instruction","assemble")],
   "No Qobj in 2.0. Before: qobj = assemble(circuits, backend); backend.run(qobj). After: run circuits directly with a BackendV2 / primitives: backend.run(circuits) or SamplerV2(backend).run([circuit]). For parameter binding (assemble(..., parameter_binds=...)) use QuantumCircuit.assign_parameters (stated in the 1.2 deprecation note).",
   ["releasenotes/notes/2.0/remove-assemble-2d5d9cea4ca504f5.yaml (upgrade_providers, 'assemble function and related capabilities ... removed')", "releasenotes 1.2 deprecations: assemble deprecated", "git diff 1.2.0 2.0.0: qiskit/assembler/*, qiskit/compiler/assembler.py deleted; qiskit/__init__.py"], "method_removal")
# 1 qobj
bc("Removed in 2.0.0 (deprecated 1.2): the qiskit.qobj package (QasmQobj, PulseQobj, QobjHeader, QobjExperimentHeader, QasmQobjInstruction, QasmQobjExperiment, QasmQobjConfig, QasmQobjExperimentConfig, QasmExperimentCalibrations, GateCalibration, PulseQobjInstruction, PulseQobjExperiment, PulseQobjConfig, PulseQobjExperimentConfig, QobjMeasurementOption, PulseLibraryItem, qiskit.qobj.utils). All files under qiskit/qobj deleted. MeasLevel and MeasReturnType (formerly qiskit.qobj.utils) are now in qiskit.result.",
   "reference", [T("qiskit.qobj")],
   "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType. After: from qiskit.result import MeasLevel, MeasReturnType (stated in the removal note; qiskit/result/models.py defines MeasLevel at 2.0.0). Other Qobj classes have no replacement; use QPY / OpenQASM and BackendV2.run with circuits.",
   ["releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers)", "git diff --name-status 1.2.0 2.0.0: qiskit/qobj/* deleted"], "class_removal")
# 2 BackendV1
bc("Removed in 2.0.0 (deprecated 1.2): the BackendV1 model: qiskit.providers.BackendV1, qiskit.providers.backend.BackendV1, BackendV2Converter and convert_to_target (module qiskit/providers/backend_compat.py deleted), qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, UchannelLO, GateConfig, PulseDefaults, PulseQobjDef, Command, GateProperties, Nduv, models.JobStatus), exceptions BackendPropertyError and BackendConfigurationError (qiskit.providers.exceptions), Target.target_to_backend_properties. As a consequence BackendSamplerV2/BackendEstimatorV2, generate_preset_pass_manager, transpile, plot_gate_map, plot_error_map and plot_circuit_layout no longer accept BackendV1 backends.",
   "reference", [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1"), T("qiskit.providers.BackendV2Converter"), T("qiskit.providers.backend_compat"), T("qiskit.providers.convert_to_target"), T("qiskit.providers.models"), T("qiskit.providers.exceptions.BackendPropertyError"), T("qiskit.providers.exceptions.BackendConfigurationError"), T("qiskit.transpiler.Target","target_to_backend_properties"), T("qiskit.transpiler.target.Target","target_to_backend_properties")],
   "Port the backend to BackendV2 (migration guide https://qisk.it/backendV1-to-V2, referenced by the 1.2 deprecation note) or expose a Target directly or use primitives. Example mapping from the 1.3 BasicSimulator note: backend.configuration().n_qubits -> backend.num_qubits; .basis_gates -> backend.target.operation_names; .coupling_map -> backend.target.build_coupling_map(); .backend_name -> backend.name. JobStatus: use qiskit.providers.JobStatus.",
   ["releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers)", "releasenotes/notes/1.2/backendv1-d0d0642ed38fed3c.yaml (1.2)", "git diff 1.2.0 2.0.0: qiskit/providers/models/*, backend_compat.py deleted; providers/__init__.py"], "class_removal")
# 3 fake V1
bc("Removed in 2.0.0 (deprecated 1.2): all BackendV1-based fake backends in qiskit.providers.fake_provider: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1; also the utils modules backend_converter and json_decoder. fake_provider/__init__.py at 2.0.0 only imports GenericBackendV2.",
   "reference", [T(f"qiskit.providers.fake_provider.{n}") for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","backends_v1","fake_backend","fake_qasm_backend","fake_pulse_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q"]] + [T("qiskit.providers.fake_provider.utils.backend_converter"), T("qiskit.providers.fake_provider.utils.json_decoder")],
   "Use GenericBackendV2: from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5) (replacement named in the removal note). Not a drop-in: device properties of the former snapshot fakes are not reproduced.",
   ["releasenotes/notes/2.0/remove-fake-v1-backends-b66bc47886702904.yaml (upgrade_providers)", "git diff --name-status 1.2.0 2.0.0: qiskit/providers/fake_provider/backends_v1/*, fake_backend.py ... deleted"], "class_removal")
# 4 Provider
bc("Removed in 2.0.0 (deprecated 1.1): abstract base classes Provider and ProviderV1 (qiskit/providers/provider.py deleted; no longer exported from qiskit.providers).",
   "reference", [T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1"), T("qiskit.providers.provider")],
   "Remove ProviderV1 as parent class of the provider implementation; optionally add get_backend(self, name=None, **kwargs) that calls self.backends(name, **kwargs) and raises QiskitBackendNotFoundError when zero or more than one match (example in the note).",
   ["releasenotes/notes/2.0/remove_provider_abc-87b611c223311a40.yaml (upgrade_providers)", "git diff: qiskit/providers/provider.py deleted"], "class_removal")
# 5 primitives V1
bc("Removed in 2.0.0 (deprecated 1.2): Primitive V1 implementations and unversioned aliases: qiskit.primitives.Estimator, Sampler, BackendEstimator, BackendSampler (modules estimator.py, sampler.py, backend_estimator.py, backend_sampler.py deleted), BaseEstimator and BaseSampler (aliases/subclasses of BaseEstimatorV1/BaseSamplerV1; no longer exported from qiskit.primitives or qiskit.primitives.base). Versioned BaseEstimatorV1/BaseSamplerV1, EstimatorResult, SamplerResult remain.",
   "reference", [T(f"qiskit.primitives.{n}") for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler"]] + [T("qiskit.primitives.base.BaseEstimator"), T("qiskit.primitives.base.BaseSampler"), T("qiskit.primitives.base.base_estimator.BaseEstimator"), T("qiskit.primitives.base.base_sampler.BaseSampler")],
   "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2; BaseEstimator -> BaseEstimatorV1 (or BaseEstimatorV2), BaseSampler -> BaseSamplerV1 (or V2). The V2 primitives use a different run() interface (PUBs, results via .data), so call sites must also be rewritten.",
   ["releasenotes/notes/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (upgrade_primitives)", "git diff: qiskit/primitives/__init__.py, base/__init__.py"], "class_removal")
bc("Removed in 2.0.0 (deprecated 1.2): helper functions in qiskit.primitives.utils used only by V1 primitives: init_circuit, init_observable, final_measurement_mapping.",
   "reference", [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"), T("qiskit.primitives.utils.final_measurement_mapping")],
   "init_circuit(state) -> QuantumCircuit.initialize(state); init_observable(obs) -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping (all per the note).",
   ["releasenotes/notes/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml", "git grep 1.2.0 qiskit/primitives/utils.py"], "method_removal")
bc("In 2.0.0 internal primitive modules were renamed with a _v1 suffix: qiskit.primitives.base.base_primitive -> base_primitive_v1, base_result -> base_result_v1, estimator_result -> estimator_result_v1, sampler_result -> sampler_result_v1, validation -> validation_v1 (git rename detection). Importing the old module paths fails. The classes EstimatorResult/SamplerResult remain exported from qiskit.primitives.",
   "reference", [T(f"qiskit.primitives.base.{m}") for m in ["base_primitive","base_result","estimator_result","sampler_result","validation"]],
   "Import from the renamed modules (e.g. qiskit.primitives.base.estimator_result_v1) or, preferably, from qiskit.primitives (EstimatorResult, SamplerResult). No release note documents the rename; derived from git rename detection only.",
   ["git diff -M --name-status 1.2.0 2.0.0 -- qiskit/primitives"], "alias_removal")
# 6 Pulse
bc("Removed in 2.0.0 (deprecated 1.3): the Qiskit Pulse package qiskit.pulse in full (all modules deleted), the qiskit.scheduler package (ScheduleConfig, schedule_circuit, sequence, methods.as_soon_as_possible/as_late_as_possible, lowering), qiskit.compiler.schedule and qiskit.compiler.sequence (modules scheduler.py, sequencer.py deleted; also removed from the top-level qiskit namespace: qiskit.schedule, qiskit.sequence), qiskit.visualization.pulse_drawer / pulse_v2, and qiskit.transpiler.passes.calibration.",
   "reference", [T("qiskit.pulse"), T("qiskit.scheduler"), T("qiskit.schedule"), T("qiskit.sequence"), T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence"), T("qiskit.compiler.scheduler"), T("qiskit.compiler.sequencer"), T("qiskit.visualization.pulse_drawer"), T("qiskit.visualization.pulse_v2"), T("qiskit.transpiler.passes.calibration")],
   "No replacement inside Qiskit 2.0; the notes state that migration to Qiskit Dynamics is on hold and that pulse users must stay on a Qiskit release before 2.0.0. Scheduling-of-circuits functions (schedule, sequence) were removed 'with no proposed alternative'.",
   ["releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml; releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml; releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml; releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml; releasenotes/notes/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (upgrade_providers, upgrade_transpiler, upgrade_misc)", "git diff --name-status 1.2.0 2.0.0: qiskit/pulse/*, qiskit/scheduler/*, qiskit/visualization/pulse_v2/* deleted"], "class_removal")
bc("Removed in 2.0.0 (pulse removal): calibration support in the data model: QuantumCircuit.calibrations, has_calibration_for, add_calibration; DAGCircuit.calibrations, has_calibration_for; DAGDependency.calibrations; Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map; InstructionProperties 'calibration' constructor argument and property.",
   "reference",
   [T("qiskit.circuit.QuantumCircuit",m,True) for m in ["calibrations","has_calibration_for","add_calibration"]] + [T("qiskit.dagcircuit.DAGCircuit",m,True) for m in ["calibrations","has_calibration_for"]] + [T("qiskit.dagcircuit.DAGDependency","calibrations",True)] + [T("qiskit.transpiler.Target",m,True) for m in ["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"]] + [T("qiskit.transpiler.InstructionProperties","calibration"), T("qiskit.transpiler.target.InstructionProperties","calibration")],
   "No replacement; custom calibrations (pulse gates) are not supported in 2.0. Remove uses of add_calibration/calibrations and of the 'calibration' argument of InstructionProperties.",
   ["releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml; releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml; releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml; releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml; releasenotes/notes/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (upgrade_circuits / upgrade_transpiler)", "git grep 2.0.0 'def has_calibration_for' returns nothing in qiskit/"], "method_removal")
bc("Removed in 2.0.0 (pulse removal): transpiler passes PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and the function rzx_templates (all source files deleted).",
   "reference", [T(f"qiskit.transpiler.passes.{n}") for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates","calibration"]],
   "No replacement; drop the passes from the pass manager.",
   ["releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml; releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml; releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml; releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml; releasenotes/notes/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (upgrade_transpiler)", "git diff --name-status: qiskit/transpiler/passes/calibration/*, optimization/echo_rzx_weyl_decomposition.py, normalize_rx_angle.py deleted"], "class_removal")
bc("Removed in 2.0.0 (pulse removal): pulse methods of BackendV2: instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel (also on GenericBackendV2 and BackendV2Converter); GenericBackendV2.__init__ arguments calibrate_instructions and pulse_channels.",
   "reference", [T("qiskit.providers.BackendV2",m,True) for m in ["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"]] + [T("qiskit.providers.fake_provider.GenericBackendV2",m,True) for m in ["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"]],
   "No replacement. Remove calls; for GenericBackendV2(...) stop passing calibrate_instructions/pulse_channels (see next BC).",
   ["releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml; releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml; releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml; releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml; releasenotes/notes/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (upgrade_providers)", "git show 1.2.0:qiskit/providers/fake_provider/generic_backend_v2.py lines 528-531"], "method_removal")
bc("Removed in 2.0.0: GenericBackendV2.__init__ arguments calibrate_instructions and pulse_channels (present in the 1.2.0 signature at generic_backend_v2.py:528-531, gone at 2.0.0).",
   "call", [T("qiskit.providers.fake_provider.GenericBackendV2","__init__"), T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2","__init__")],
   "Before: GenericBackendV2(num_qubits=5, calibrate_instructions=True, pulse_channels=True). After: GenericBackendV2(num_qubits=5).",
   ["releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml; releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml; releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml; releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml; releasenotes/notes/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (upgrade_providers)"], "optional_param_removal")
bc("Removed in 2.0.0: qiskit.qpy.dump can no longer serialize ScheduleBlock; qpy.load of pulse-gate payloads treats them as opaque custom instructions and ScheduleBlock payloads raise QpyError.",
   "call", [T("qiskit.qpy.dump"), T("qiskit.qpy.load"), T("qiskit.qpy.interface.dump"), T("qiskit.qpy.interface.load")],
   "Stop passing pulse ScheduleBlock objects to qpy.dump; no replacement.",
   ["releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml; releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml; releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml; releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml; releasenotes/notes/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (upgrade_qpy)"], None)
# 7 mitigation
bc("Removed in 2.0.0 (deprecated 1.3): module qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator, base_readout_mitigator, utils). The qiskit.result package no longer exports LocalReadoutMitigator / CorrelatedReadoutMitigator.",
   "reference", [T("qiskit.result.mitigation"), T("qiskit.result.LocalReadoutMitigator"), T("qiskit.result.CorrelatedReadoutMitigator")],
   "No alternative in Qiskit; functionality is in the mthree add-on (https://github.com/Qiskit/qiskit-addon-mthree).",
   ["releasenotes/notes/2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml (upgrade_misc)", "git diff: qiskit/result/mitigation/* deleted"], "class_removal")
# 8 classical function
bc("Removed in 2.0.0 (deprecated 1.4): module qiskit.circuit.classicalfunction (ClassicalFunction, classical_function, BooleanExpression); the tweedledum dependency is gone.",
   "reference", [T("qiskit.circuit.classicalfunction")],
   "Use PhaseOracleGate / BitFlipOracleGate (qiskit.circuit.library) to build circuits from boolean expression strings; BooleanExpression is superseded by BitFlipOracleGate.",
   ["releasenotes/notes/2.0/remove_classical_function-7d9057bc5c77d268.yaml; releasenotes/notes/2.0/boolean_expression_update-39c19edbbe71ba0d.yaml (upgrade_circuits)"], "class_removal")
bc("PhaseOracle.__init__ changed in 2.0.0: the synthesizer parameter was removed and expression can only be a str (ClassicalElement/ClassicalFunction no longer accepted). 1.2.0: (expression, synthesizer=None, var_order=None); 2.0.0: (expression, var_order=None).",
   "call", [T("qiskit.circuit.library.PhaseOracle","__init__"), T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
   "Before: PhaseOracle(expr, synthesizer=f). After: PhaseOracle(\"x0 & ~x1\") with a string expression; var_order stays available. Positional var_order (3rd positional before) is now 2nd.",
   ["releasenotes/notes/2.0/remove_classical_function-7d9057bc5c77d268.yaml; releasenotes/notes/2.0/boolean_expression_update-39c19edbbe71ba0d.yaml (upgrade_circuits)", "git show {1.2.0,2.0.0}:qiskit/circuit/library/phase_oracle.py"], "optional_param_removal")
# 9 transpiler passes
bc("Removed in 2.0.0: StochasticSwap transpiler pass (deprecated 1.3) and routing plugin name 'stochastic' (routing_method='stochastic'); CXCancellation pass (use InverseCancellation).",
   "reference", [T("qiskit.transpiler.passes.StochasticSwap"), T("qiskit.transpiler.passes.routing.stochastic_swap"), T("qiskit.transpiler.passes.CXCancellation"), T("qiskit.transpiler.passes.optimization.cx_cancellation")],
   "StochasticSwap(coupling, 20, 13) -> SabreSwap(backend.target, 'basic'); transpile(routing_method='stochastic') -> routing_method='sabre'. CXCancellation() -> InverseCancellation([CXGate()]).",
   ["releasenotes/notes/2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml", "releasenotes/notes/2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml", "git diff: stochastic_swap.py, cx_cancellation.py deleted"], "class_removal")
bc("Removed in 2.0.0 (deprecated 1.1): legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures (and base_scheduler module); ConvertConditionsToIfOps pass (deprecated 1.3).",
   "reference", [T(f"qiskit.transpiler.passes.{n}") for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures","ConvertConditionsToIfOps"]] + [T("qiskit.transpiler.passes.scheduling.base_scheduler"), T("qiskit.transpiler.passes.scheduling.asap"), T("qiskit.transpiler.passes.scheduling.alap"), T("qiskit.transpiler.passes.scheduling.dynamical_decoupling"), T("qiskit.transpiler.passes.scheduling.alignments.align_measures"), T("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops")],
   "ASAPSchedule -> ASAPScheduleAnalysis (+ PadDelay); ALAPSchedule -> ALAPScheduleAnalysis (+ PadDelay); DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule; ConvertConditionsToIfOps -> use IfElseOp directly. The new passes are analysis+padding pairs, not 1:1 drop-ins.",
   ["releasenotes/notes/2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", "git diff: scheduling/asap.py, alap.py, dynamical_decoupling.py, align_measures.py, convert_conditions_to_if_ops.py deleted"], "class_removal")
# 10 condition / c_if
bc("Removed in 2.0.0 (deprecated 1.3): Instruction.condition (and the Gate attribute), Instruction.c_if, Instruction.condition_bits, InstructionSet.c_if. qiskit.circuit.Instruction at 2.0.0 has no c_if. BasicSimulator can no longer simulate classical control flow based on c_if.",
   "reference", [T("qiskit.circuit.Instruction",m,True) for m in ["c_if","condition","condition_bits"]] + [T("qiskit.circuit.Gate",m,True) for m in ["c_if","condition","condition_bits"]] + [T("qiskit.circuit.InstructionSet","c_if",True)],
   "Before: qc.x(0).c_if(0, 1). After: with qc.if_test((qc.clbits[0], True)): qc.x(0)  (IfElseOp, per the removal note).",
   ["releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_circuits)", "git grep 2.0.0 'def c_if' in qiskit/circuit/instruction.py: absent"], "method_removal")
# 11 duration/unit
bc("Removed in 2.0.0 (deprecated 1.3): Instruction.duration and Instruction.unit and the duration/unit constructor arguments of Instruction and subclasses. 1.2.0: Instruction.__init__(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None); 2.0.0: (name, num_qubits, num_clbits, params, label=None). QuantumCircuit.duration/unit and DAGCircuit.duration were NOT removed (kept until 3.0).",
   "reference", [T("qiskit.circuit.Instruction","duration",True), T("qiskit.circuit.Instruction","unit",True), T("qiskit.circuit.Instruction","__init__"), T("qiskit.circuit.instruction.Instruction","__init__"), T("qiskit.circuit.Gate","__init__")],
   "Durations come from the backend Target: mutate InstructionProperties.duration of the Target (seconds); for a circuit use QuantumCircuit.estimate_duration(target) (exists at 2.0.0, per the keep-note).",
   ["releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_circuits)", "git show {1.2.0,2.0.0}:qiskit/circuit/instruction.py"], "optional_param_removal")
bc("Changed in 2.0.0: PadDelay and PadDynamicalDecoupling now require either target or durations at construction (previously durations came from the removed Instruction.duration). 2.0.0 PadDelay signature: (fill_very_end=True, target=None, durations=None).",
   "call", [T("qiskit.transpiler.passes.PadDelay","__init__"), T("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__")],
   "Before: PadDelay(). After: PadDelay(target=backend.target) (or durations=InstructionDurations(...)); PadDynamicalDecoupling(target=backend.target, dd_sequence=...).",
   ["releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_circuits)"], "required_param_addition")
bc("Changed in 2.0.0: the timeline drawer needs the target argument, because instructions no longer carry durations (Instruction.duration removed). Signature at 2.0.0 (qiskit/visualization/timeline/interface.py): draw(program, style, time_range, disable_bits, show_clbits, idle_wires, plot_barriers, show_delays, show_labels, plotter, axis, filename, target=None, *, ...); the docstring says target 'needs to be specified in Qiskit 2.0 in order to get the instruction durations' (parameter added in 1.3, still defaults to None, so omission does not raise at the signature level).",
   "call", [T("qiskit.visualization.timeline_drawer"), T("qiskit.visualization.timeline.draw"), T("qiskit.visualization.timeline.interface.draw")],
   "Before: timeline_drawer(circ). After: timeline_drawer(circ, target=backend.target).",
   ["releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_circuits)", "git show 2.0.0:qiskit/visualization/timeline/interface.py:34-60"], "optional_param_addition",
   filt={"omits": [{"name": "target", "position": 12}]})
# 12 QuantumCircuit internals
bc("Removed in 2.0.0 (deprecated 1.2): QuantumCircuit.cast, cls_instances, cls_prefix, cbit_argument_conversion, qbit_argument_conversion (internal helpers accidentally documented).",
   "reference", [T("qiskit.circuit.QuantumCircuit",m,True) for m in ["cast","cls_instances","cls_prefix","cbit_argument_conversion","qbit_argument_conversion"]],
   "No replacement provided.",
   ["releasenotes/notes/2.0/remove-circuit-cruft-30740668cf2f04e0.yaml; releasenotes/notes/1.2/deprecate-circuit-internal-helpers-ee65fbac455de47c.yaml (upgrade_circuits)"], "method_removal")
bc("Changed in 2.0.0: QuantumCircuit.measure_active names the created classical register 'meas' instead of 'measure' (OpenQASM reserved word).",
   "call", [T("qiskit.circuit.QuantumCircuit","measure_active",True)],
   "Code that looks up the register by name 'measure' must use 'meas'.",
   ["releasenotes/notes/2.0/closes_12345-2356fd2d919e3f4a.yaml (upgrade_circuits)"], None)
# 13 transpile args
bc("Removed in 2.0.0: arguments of transpile() and generate_preset_pass_manager(): backend_properties (deprecated 1.2), inst_map, instruction_durations and timing_constraints (deprecated 1.3). Custom (non-standard) gates via basis_gates now raise ValueError. transpile 1.2.0 signature had inst_map, backend_properties, instruction_durations, timing_constraints; 2.0.0 does not. Also new UserWarning when coupling_map/basis_gates are combined with backend, ValueError for 3+ qubit gate with custom coupling_map.",
   "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"), T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager")],
   "Build a Target: Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=..., timing_constraints=..., custom_name_mapping={'my_x': XGate()}) and pass target=...; error/duration data via Target.add_instruction / InstructionProperties.",
   ["releasenotes/notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml; releasenotes/notes/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (upgrade_transpiler)", "git show {1.2.0,2.0.0}:qiskit/compiler/transpiler.py"], "optional_param_removal")
bc("Removed in 2.0.0: backend_properties and inst_map arguments: Target.from_configuration (1.2.0: basis_gates, num_qubits, coupling_map, inst_map, backend_properties, instruction_durations, ...; 2.0.0 drops inst_map and backend_properties), PassManagerConfig.__init__ (inst_map, backend_properties), generate_routing_passmanager and generate_translation_passmanager (backend_properties), generate_scheduling (inst_map).",
   "call", [T("qiskit.transpiler.Target","from_configuration"), T("qiskit.transpiler.target.Target","from_configuration"), T("qiskit.transpiler.PassManagerConfig","__init__"), T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__"), T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"), T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"), T("qiskit.transpiler.preset_passmanagers.common.generate_scheduling")],
   "Provide gate errors/durations via Target.add_instruction and pass the target. PassManagerConfig still accepts instruction_durations and timing_constraints at 2.0.0.",
   ["releasenotes/notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml (upgrade_transpiler)", "git show {1.2.0,2.0.0}: qiskit/transpiler/target.py, passmanager_config.py, preset_passmanagers/common.py"], "optional_param_removal")
bc("Removed in 2.0.0: properties/backend-properties arguments of layout and synthesis passes: DenseLayout (backend_prop removed), VF2Layout (properties removed), VF2PostLayout (properties and coupling_map removed; 2.0.0 signature (target, seed, call_limit, time_limit, strict_direction, max_trials)), UnitarySynthesis (backend_props removed).",
   "call", [T("qiskit.transpiler.passes.DenseLayout","__init__"), T("qiskit.transpiler.passes.VF2Layout","__init__"), T("qiskit.transpiler.passes.VF2PostLayout","__init__"), T("qiskit.transpiler.passes.UnitarySynthesis","__init__")],
   "Pass target=backend.target only. Note VF2PostLayout positional order changed (coupling_map/properties removed): use keywords.",
   ["releasenotes/notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml (upgrade_transpiler)", "git show {1.2.0,2.0.0} for each pass __init__"], "optional_param_removal")
bc("Changed default in 2.0.0: transpile() with optimization_level=None now uses level 2 (config key transpile_optimization_level default 2; was 1). generate_preset_pass_manager optimization_level now defaults to 2 (was a required positional). Differences: implicit trivial layout is no longer produced; discrete basis sets may fail at level 2.",
   "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile")],
   "Set optimization_level=1 explicitly to retain previous behaviour; or set layout_method='trivial' / initial_layout if a trivial layout was relied on.",
   ["releasenotes/notes/1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml (upgrade_transpiler)", "git show 1.2.0:qiskit/compiler/transpiler.py:314 (config.get(..., 1)); 2.0.0:qiskit/compiler/transpiler.py:254 (..., 2)"], "default_value_change",
   filt={"omits": [{"name": "optimization_level", "position": 16}]})
bc("Changed default in 2.0.0: generate_routing_passmanager seed_transpiler default changed from None to -1.",
   "call", [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
   "Pass seed_transpiler=None explicitly to restore the old behaviour.",
   ["releasenotes/notes/2.0/vf2-order-3ef2b4ca5ebd0588.yaml", "git show {1.2.0,2.0.0}: preset_passmanagers/common.py"], "default_value_change",
   filt={"omits": [{"name": "seed_transpiler", "position": 4}]})
bc("Changed in 2.0.0: translation-stage plugins must respect Target gate directionality (the implicit fix-up passes are no longer added); the preset pass managers no longer populate pre_optimization; generate_pre_op_passmanager is deprecated (still exists).",
   "subclass", [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"), T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePluginManager")],
   "Add GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to a custom translation plugin's pass manager unless the stage already guarantees directionality (example in the note). Only translation-stage plugins are affected.",
   ["releasenotes/notes/2.0/translation-direction-40059e267f77e178.yaml (upgrade_transpiler)"], None)
bc("Changed in 2.0.0: BasePassManager.run reserves keyword property_set (1.2.0 forwarded all **kwargs; 2.0.0 signature has keyword-only property_set).",
   "call", [T("qiskit.passmanager.BasePassManager","run"), T("qiskit.transpiler.PassManager","run"), T("qiskit.transpiler.StagedPassManager","run")],
   "Do not use a kwarg named property_set to forward to a custom conversion.",
   ["releasenotes/notes/2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml", "git show {1.2.0,2.0.0}:qiskit/passmanager/passmanager.py:172"], "optional_param_addition",
   filt={"keywords": ["property_set"]})
bc("Changed in 2.0.0: DAGCircuit.control_flow_op_nodes always returns a list (empty list instead of None).",
   "call", [T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes",True)],
   "Replace `if nodes is None:` with `if not nodes:`.",
   ["releasenotes/notes/2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml (upgrade_circuits)"], None)
bc("Removed in 2.0.0 (deprecated 1.4): the keyword-only 'dag' argument of DAGNode/DAGOpNode/DAGInNode/DAGOutNode constructors (1.2.0: DAGOpNode(op, qargs=None, cargs=None, *, dag=None) in crates/circuit/src/dag_node.rs).",
   "call", [T("qiskit.dagcircuit.DAGOpNode","__init__"), T("qiskit.dagcircuit.DAGInNode","__init__"), T("qiskit.dagcircuit.DAGOutNode","__init__"), T("qiskit.dagcircuit.DAGNode","__init__")],
   "Drop the dag=... keyword (it was unused and ignored since 1.3).",
   ["releasenotes/notes/2.0/removal_13022-13f237b337e3d5fb.yaml (upgrade_transpiler/upgrade_circuits)", "git show 1.2.0:crates/circuit/src/dag_node.rs:78"], "optional_param_removal",
   filt={"keywords": ["dag"]})
bc("Removed in 2.0.0 (deprecated 1.4): DAGNode.sort_key attribute.",
   "read", [T("qiskit.dagcircuit.DAGNode","sort_key"), T("qiskit.dagcircuit.DAGOpNode","sort_key"), T("qiskit.dagcircuit.DAGInNode","sort_key"), T("qiskit.dagcircuit.DAGOutNode","sort_key")],
   "Reproduce the key: str(node.wire) for DAGInNode/DAGOutNode, else ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)).",
   ["releasenotes/notes/2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml", "git grep sort_key 1.2.0 crates/circuit/src/dag_node.rs:72"], "field_removal")
bc("Behaviour change in 2.0.0: DAGNode/DAGOpNode objects returned by DAGCircuit methods are new instances on every call (not shared references), and DAGOpNode.op / CircuitInstruction.operation return copies for standard gates, so in-place mutation (node.op = new_op, node.op.params[0] = x, qc.data[0].operation.params[0] = x) no longer modifies the circuit/DAG and `is` identity checks fail.",
   "write", [T("qiskit.dagcircuit.DAGOpNode","op")],
   "Use dag.substitute_node(node, new_op) / substitute_node_with_dag / contract_node; for circuits: qc.data[i] = qc.data[i].replace(operation=op).",
   ["releasenotes/notes/1.3/dag-oxide-60b3d7219cb21703.yaml", "releasenotes/notes/1.2/circuit-gates-rust-5c6ab6c58f7fd2c9.yaml", "releasenotes/notes/2.0/unitary-gate-rs-e51f0928d053accd.yaml"], None)
bc("Behaviour change in 2.0.0: Bit and Register (and subclasses) are no longer guaranteed to be comparable with `is`; Bit and Register can no longer be subclassed and base Bit/Register can no longer be instantiated.",
   "subclass", [T(f"qiskit.circuit.{n}") for n in ["Bit","Register","Qubit","Clbit","AncillaQubit","QuantumRegister","ClassicalRegister","AncillaRegister"]],
   "Compose rather than subclass; use Qubit/Clbit/QuantumRegister/ClassicalRegister directly; compare with == instead of `is`.",
   ["releasenotes/notes/2.0/add-bit-register-rust-979dd113aefb3563.yaml (upgrade_circuits)"], "base_class_removal")
bc("Removed in 2.0.0: instantiating the base classes Bit() and Register() directly.",
   "call", [T("qiskit.circuit.Bit","__init__"), T("qiskit.circuit.Register","__init__")],
   "Use Qubit/Clbit or QuantumRegister/ClassicalRegister.",
   ["releasenotes/notes/2.0/add-bit-register-rust-979dd113aefb3563.yaml (upgrade_circuits)"], None)
bc("Removed in 2.0.0: modules qiskit.circuit.bit, qiskit.circuit.register, qiskit.circuit.quantumregister, qiskit.circuit.classicalregister (files deleted; classes now come from qiskit._accelerate.circuit re-exported by qiskit.circuit). Imports such as `from qiskit.circuit.quantumregister import QuantumRegister` fail.",
   "import", [T("qiskit.circuit.bit"), T("qiskit.circuit.register"), T("qiskit.circuit.quantumregister"), T("qiskit.circuit.classicalregister")],
   "Before: from qiskit.circuit.quantumregister import QuantumRegister, Qubit. After: from qiskit.circuit import QuantumRegister, Qubit (same for Bit, Register, ClassicalRegister, Clbit, AncillaRegister, AncillaQubit).",
   ["git diff --name-status 1.2.0 2.0.0: qiskit/circuit/{bit,register,quantumregister,classicalregister}.py deleted; qiskit/circuit/__init__.py"], "alias_removal")
bc("Removed in 2.0.0: random_circuit and random_clifford_circuit are no longer bound in the qiskit.circuit namespace (`from .random import ...` removed from qiskit/circuit/__init__.py); they remain in qiskit.circuit.random.",
   "reference", [T("qiskit.circuit.random_circuit"), T("qiskit.circuit.random_clifford_circuit")],
   "Before: from qiskit.circuit import random_circuit. After: from qiskit.circuit.random import random_circuit.",
   ["git diff 1.2.0 2.0.0 -- qiskit/circuit/__init__.py (line `from .random import random_circuit, random_clifford_circuit` removed)"], "alias_removal")
bc("Removed in 2.0.0: qiskit.utils.deprecate_function and deprecate_arguments (deprecated 0.24) and the module qiskit.utils.multiprocessing (refactored into qiskit.utils.parallel; local_hardware_info and is_main_process remain exported from qiskit.utils).",
   "reference", [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments"), T("qiskit.utils.deprecation.deprecate_function"), T("qiskit.utils.deprecation.deprecate_arguments"), T("qiskit.utils.multiprocessing")],
   "deprecate_function -> deprecate_func; deprecate_arguments -> deprecate_arg (per the note). qiskit.utils.multiprocessing.X -> qiskit.utils.X.",
   ["releasenotes/notes/2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml (upgrade_misc)", "git show 2.0.0:qiskit/utils/__init__.py"], "method_removal")
bc("Removed in 2.0.0: internal function qiskit.circuit.add_control.add_control; module renamed to qiskit.circuit._add_control.",
   "reference", [T("qiskit.circuit.add_control")],
   "Before: add_control(SomeGate(...), n). After: SomeGate(...).control(n).",
   ["releasenotes/notes/2.0/private-add_control-2367872c0f7136c4.yaml (upgrade_circuits)", "git diff -M: add_control.py -> _add_control.py"], "method_removal")
bc("Removed in 2.0.0: modules qiskit.circuit.library.data_preparation.zz_feature_map (deleted; name zz_feature_map is now the new function in data_preparation) and z_feature_map (renamed _z_feature_map); and qiskit.circuit.library.standard_gates.multi_control_rotation_gates (mcrx, mcry, mcrz; file deleted, a module of the same name now lives in qiskit.synthesis.multi_controlled). Classes ZFeatureMap/ZZFeatureMap remain exported from qiskit.circuit.library.",
   "import", [T("qiskit.circuit.library.data_preparation.zz_feature_map"), T("qiskit.circuit.library.data_preparation.z_feature_map"), T("qiskit.circuit.library.standard_gates.multi_control_rotation_gates")],
   "Import ZFeatureMap / ZZFeatureMap from qiskit.circuit.library. For mcrx/mcry/mcrz the new location qiskit.synthesis.multi_controlled.multi_control_rotation_gates exists but its signatures were not compared.",
   ["git diff --name-status -M 1.2.0 2.0.0 -- qiskit/circuit/library; data_preparation/__init__.py"], "alias_removal",
   req=True, reqinfo="No release note covers these module removals; mcrx/mcry/mcrz replacement signatures in qiskit.synthesis.multi_controlled were not compared between tags.")
bc("Removed in 2.0.0: module qiskit.synthesis.two_qubit.weyl (transform_to_magic_basis, weyl_coordinates; used by xx_decompose); the file is deleted and no Python definitions of these names remain in qiskit/ at 2.0.0.",
   "reference", [T("qiskit.synthesis.two_qubit.weyl")],
   "No documented replacement.",
   ["git diff --name-status 1.2.0 2.0.0: qiskit/synthesis/two_qubit/weyl.py deleted"], "method_removal",
   req=True, reqinfo="No release note and no replacement found; names may have moved to Rust (not checked).")
# 14 QPY & deps
bc("Changed in 2.0.0: qpy.dump defaults changed: QPY_VERSION 12 -> 14, QPY_COMPATIBILITY_VERSION 10 -> 13 (dump can only emit v13 and v14), and use_symengine default True -> False. Payloads written by default are not readable by Qiskit < 1.3 (v13+). qpy.load can raise MissingOptionalLibrary for symengine/sympy-based payloads (v10-12) when those libraries are not installed.",
   "call", [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
   "Pass version=13 for readers on Qiskit 1.3/1.4; versions below 13 can no longer be emitted. Install symengine (0.11-0.13) / sympy when loading old payloads.",
   ["releasenotes/notes/1.3/add-qpy-v13-3b22ae33045af6c1.yaml", "releasenotes/notes/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", "git show {1.2.0,2.0.0}:qiskit/qpy/interface.py:76, qpy/common.py"], "default_value_change")
bc("Release note (2.0.0): ParameterExpression.sympify, array_to_latex and Operator.draw can raise MissingOptionalLibrary when sympy is not installed, because sympy/symengine are described as no longer hard requirements.",
   "call", [T("qiskit.circuit.ParameterExpression","sympify"), T("qiskit.visualization.array_to_latex"), T("qiskit.quantum_info.Operator","draw")],
   "Ensure sympy is installed in environments using these APIs.",
   ["releasenotes/notes/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", "git diff 1.2.0 2.0.0 -- requirements.txt"], None,
   req=True, reqinfo="requirements.txt at 2.0.0 still lists sympy>=1.3 and symengine; the note's claim that they are optional could not be matched to a changed requirement in the diff reviewed.")
bc("Environment changes in 2.0.0: a 64-bit platform is required (no binaries for Linux i686 / 32-bit Windows); minimum Python raised to 3.9 in 1.3 (requires-python >=3.8 -> >=3.9); minimum Rust 1.79 for source builds; symengine capped <0.14.",
   "environment", None, "Use a 64-bit Python >= 3.9 environment; Qiskit 1.4 keeps 32-bit support until EOL.",
   ["releasenotes/notes/2.0/64-bit-only-4132f330ec7804b3.yaml", "releasenotes/notes/1.3/py3.9-min-now-c9781484a0eb288e.yaml", "releasenotes/notes/2.0/bump-msrv-f655886d03b493f2.yaml", "git show {1.2.0,2.0.0}:pyproject.toml requires-python"], None)
# 15 behaviour
bc("Behaviour change in 2.0.0: QuantumVolume generates different circuits for a given seed (new internal RNG).",
   "call", [T("qiskit.circuit.library.QuantumVolume","__init__"), T("qiskit.circuit.library.quantum_volume.QuantumVolume","__init__"), T("qiskit.circuit.library.quantum_volume")],
   "To reproduce old circuits, generate with Qiskit 1.x, qpy.dump and load with 2.0.",
   ["releasenotes/notes/1.3/add-qv-function-a8990e248d5e7e1a.yaml"], None)
bc("Behaviour change in 2.0.0: Result.__init__ is keyword-only (1.2.0: (backend_name, backend_version, qobj_id, job_id, success, results, ...); 2.0.0: (*, backend_name=None, backend_version=None, job_id=None, success=None, results=None, ...)); qobj_id is no longer a parameter (it falls into **kwargs/metadata).",
   "call", [T("qiskit.result.Result","__init__"), T("qiskit.result.result.Result","__init__")],
   "Before: Result('name', '1', 'qid', 'jid', True, results). After: Result(backend_name='name', backend_version='1', job_id='jid', success=True, results=results).",
   ["releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers, Result positional arguments)", "git show {1.2.0,2.0.0}:qiskit/result/result.py:44"], "param_reordering")
bc("Behaviour change in 2.0.0: BackendSamplerV2 no longer clears circuit metadata before calling the wrapped backend's run().",
   "call", [T("qiskit.primitives.BackendSamplerV2","__init__"), T("qiskit.primitives.backend_sampler_v2.BackendSamplerV2","__init__")],
   "Strip metadata (circuit.metadata = {}) before submitting if the backend cannot take it.",
   ["releasenotes/notes/1.3/backend-sampler-v2-level1-dc13af460cd38454.yaml"], None)
bc("Behaviour change in 2.0.0: BitArray.slice_bits, BitArray.slice_shots and BitArray.__getitem__ raise IndexError instead of ValueError for out-of-bounds indices.",
   "call", [T("qiskit.primitives.containers.BitArray","slice_bits"), T("qiskit.primitives.BitArray","slice_bits"), T("qiskit.primitives.containers.BitArray","slice_shots"), T("qiskit.primitives.BitArray","slice_shots")],
   "Catch IndexError instead of ValueError.",
   ["releasenotes/notes/1.2/fix-bitarray-slice-bits-shots-c9cb7e5d907722f5.yaml", "git show 2.0.0:qiskit/primitives/containers/bit_array.py:135-139 (IndexError)"], None)
bc("Behaviour change in 2.0.0: PauliEvolutionGate, EvolvedOperatorAnsatz and PauliFeatureMap diagonalize Pauli-Y with SXGate instead of H·S / RX(-pi/2), producing different circuits.",
   "call", [T("qiskit.circuit.library.PauliEvolutionGate","__init__"), T("qiskit.circuit.library.EvolvedOperatorAnsatz","__init__"), T("qiskit.circuit.library.PauliFeatureMap","__init__")],
   "Update tests/comparisons that assert exact circuit structure.",
   ["releasenotes/notes/1.3/pauli-evo-plugins-612850146c3f7d49.yaml"], None)
bc("Behaviour change in 2.0.0: RemoveIdentityEquivalent identity threshold raised to 1e-12 and CommutationChecker uses average gate fidelity above 1-1e-12 as commutation criterion.",
   "call", [T("qiskit.transpiler.passes.RemoveIdentityEquivalent","__init__"), T("qiskit.circuit.CommutationChecker","__init__")],
   "No code change; transpiled output may differ.",
   ["releasenotes/notes/2.0/cc-gate-fidelity-bde7a01dc8c56e29.yaml"], None)
bc("Changed in 2.0.0: BlueprintCircuit.copy_empty_like returns an empty QuantumCircuit (not a BlueprintCircuit); affects subclasses such as NLocal, TwoLocal, RealAmplitudes, EfficientSU2, ZZFeatureMap, PauliFeatureMap.",
   "call", [T("qiskit.circuit.library.blueprintcircuit.BlueprintCircuit","copy_empty_like",True), T("qiskit.circuit.library.NLocal","copy_empty_like"), T("qiskit.circuit.library.TwoLocal","copy_empty_like"), T("qiskit.circuit.library.RealAmplitudes","copy_empty_like"), T("qiskit.circuit.library.EfficientSU2","copy_empty_like"), T("qiskit.circuit.library.ZZFeatureMap","copy_empty_like"), T("qiskit.circuit.library.PauliFeatureMap","copy_empty_like")],
   "Do not rely on the copy being a BlueprintCircuit; use .copy() if the blueprint type is needed.",
   ["releasenotes/notes/2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml", "issue Qiskit/qiskit#13535"], None)
bc("Changed in 2.0.0: the atomic_evolution callable of ProductFormula (and QDrift, LieTrotter, SuzukiTrotter) has a new signature: 1.2.0 (pauli_op, time) -> QuantumCircuit; 2.0.0 (evol_circuit, pauli_op, time) modifies the circuit in place.",
   "call", [T(f"qiskit.synthesis.{n}","__init__") for n in ["ProductFormula","QDrift","LieTrotter","SuzukiTrotter"]],
   "Before: def atomic_evolution(pauli_op, time): ... return circuit. After: def atomic_evolution(evol_circuit, pauli_op, time): <append to evol_circuit>.",
   ["releasenotes/notes/2.0/fixes_13858-2dacfc0431c1a6ea.yaml"], None,
   req=True, reqinfo="Which constructor argument position holds atomic_evolution and whether non-callable uses exist was not verified; locator matches any construction.")
bc("Changed in 2.0.0: the idle_wires parameter of circuit drawers accepts 'auto' and 'auto' is the default (idle wires are hidden when the circuit has a layout; before they were shown). Signature at 2.0.0: idle_wires: bool | str | None = None. Applies to circuit_drawer and QuantumCircuit.draw.",
   "call", [T("qiskit.visualization.circuit_drawer"), T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer"), T("qiskit.circuit.QuantumCircuit","draw")],
   "Pass idle_wires=True to keep showing idle wires on laid-out circuits.",
   ["releasenotes/notes/2.0/closes_12361-d3ea2c442a4a74a7.yaml (upgrade_visualization)", "git show 2.0.0:qiskit/visualization/circuit/circuit_visualization.py:67,145-147"], "default_value_change",
   filt={"omits": [{"name": "idle_wires", "position": None}]})
bc("Removed in 2.0.0: BasicSimulator.configuration() (deprecated 1.3) and BasicSimulator.run_experiment().",
   "reference", [T("qiskit.providers.basic_provider.BasicSimulator","configuration"), T("qiskit.providers.basic_provider.BasicSimulator","run_experiment"), T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","configuration"), T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","run_experiment")],
   "Use backend.name, backend.num_qubits, backend.target.operation_names, backend.target.build_coupling_map().",
   ["releasenotes/notes/2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml (upgrade_providers)", "git grep 1.2.0 basic_simulator.py:215,586"], "method_removal")
bc("Changed in 2.0.0: for DAGCircuit.substitute_node / substitute_node_with_dag: propagate_condition argument no longer has any effect (kept in the signature, deprecated, removed in 3.0).",
   "call", [T("qiskit.dagcircuit.DAGCircuit","substitute_node",True), T("qiskit.dagcircuit.DAGCircuit","substitute_node_with_dag",True)],
   "Drop propagate_condition=...",
   ["releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"], None)
json.dump({"breaking_changes": bcs}, open("../bc_final_list.json", "w"), indent=2)
print(len(bcs))
