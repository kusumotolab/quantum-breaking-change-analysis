import json, sys
bcs = []
RN = "releasenotes/notes/"
def T(*f): return [{"fqn": x, "member": None} for x in f]
def M(cls, *members, unc=False):
    out=[]
    for c in ([cls] if isinstance(cls,str) else cls):
        for m in members:
            d={"fqn": c, "member": m, "uncertain": bool(unc)}
            out.append(d)
    return out
def bc(desc, ref, typ, targets, adapt, bt=None, flt=None, req=None, cfg=None):
    co={"type": typ}
    if targets is not None: co["targets"]=targets
    if flt: co["argFilters"]=flt
    if cfg: co["moduleName"]=cfg
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref, "bc_type": bt,
        "Changed_object": co, "Adaptation_method": adapt,
        "RequireInfoFlag": bool(req), "RequireInfo": req or ""})

P="qiskit.providers"
bc("Qiskit 2.0 removed Qiskit Pulse entirely: the qiskit.pulse package, the pulse visualization (qiskit.visualization.pulse_v2, pulse_drawer), the qiskit.scheduler package (schedule_circuit, sequence, ScheduleConfig) and the qiskit.compiler schedule/sequence functions (also exported as qiskit.schedule / qiskit.sequence). Paths are absent at 2.1.2 and present at 1.2.4.",
 [RN+"2.0/remove-pulse-eb43f66499092489.yaml (upgrade)", RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", RN+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml", "git: qiskit/pulse, qiskit/scheduler, qiskit/visualization/pulse_v2, qiskit/compiler/scheduler.py, qiskit/compiler/sequencer.py absent at 2.1.2"],
 "reference", T("qiskit.pulse","qiskit.scheduler","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.schedule","qiskit.sequence"),
 "No replacement in Qiskit 2.x; Pulse was dropped (release note: use a Qiskit version prior to 2.0 for Pulse). Before: `from qiskit import pulse, schedule`. After: remove the pulse-based code path or stay on qiskit<2.0.", "class_removal")
bc("Pulse removal: calibration APIs removed from circuits and the DAG: QuantumCircuit.calibrations, QuantumCircuit.add_calibration, QuantumCircuit.has_calibration_for, DAGCircuit.calibrations / has_calibration_for, DAGDependency.calibrations. Confirmed has_calibration_for and add_calibration absent from quantumcircuit.py and dagcircuit at 2.1.2.",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_circuits)"],
 "reference", M(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit","qiskit.dagcircuit.DAGDependency"],"calibrations","add_calibration","has_calibration_for", unc=True),
 "No replacement; custom pulse calibrations are unsupported. Remove `qc.add_calibration(...)`, `qc.calibrations`, `dag.has_calibration_for(...)`.", "method_removal")
bc("Pulse removal: Target / InstructionProperties / BackendV2 / PassManagerConfig calibration & schedule-map API removed: InstructionProperties(calibration=...) argument and .calibration property; Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map; BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel. Confirmed absent at 2.1.2 (instruction_schedule_map / drive_channel no longer defined in backend.py or target.py).",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", RN+"2.0/remove-pulse-eb43f66499092489.yaml (upgrade_providers)"],
 "reference", M(["qiskit.transpiler.Target","qiskit.transpiler.target.Target","qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2","qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],"has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel", unc=True),
 "No replacement. Remove usage; InstructionProperties(duration=..., error=...) remains without `calibration`.", "method_removal")
bc("Qiskit 2.0 removed the Qobj model and assembler: qiskit.qobj (QasmQobj, PulseQobj, Qobj*, ...), qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig), qiskit.compiler.assemble / qiskit.assemble and Instruction.assemble. MeasLevel / MeasReturnType moved from qiskit.qobj.utils to qiskit.result.",
 [RN+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml", RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)", "git: qiskit/qobj, qiskit/assembler, qiskit/compiler/assembler.py absent at 2.1.2; MeasLevel defined in qiskit/result/models.py and exported from qiskit.result at 2.1.2"],
 "reference", T("qiskit.qobj","qiskit.assembler","qiskit.compiler.assemble","qiskit.assemble")+M(["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"],"assemble", unc=False),
 "Before: `qobj = assemble(circuits)`; backend.run(qobj). After: pass circuits directly (`backend.run(circuits)` / primitives). MeasLevel: `from qiskit.result import MeasLevel, MeasReturnType` instead of `qiskit.qobj.utils`.", "class_removal")
bc("The BackendV1 model was removed in 2.0: BackendV1, BackendV2Converter, convert_to_target, BackendPropertyError, BackendConfigurationError and everything under qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, ...; providers.models.JobStatus is superseded by qiskit.providers.JobStatus). BackendSamplerV2, BackendEstimatorV2, transpile, generate_preset_pass_manager and plot_gate_map/plot_error_map/plot_circuit_layout no longer accept BackendV1. Target.target_to_backend_properties removed.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", "git: qiskit/providers/models, qiskit/providers/backend_compat.py absent at 2.1.2; BackendV1 class absent from backend.py"],
 "reference", T(P+".BackendV1",P+".backend.BackendV1",P+".BackendV2Converter",P+".backend_compat",P+".convert_to_target",P+".BackendPropertyError",P+".BackendConfigurationError",P+".exceptions.BackendPropertyError",P+".exceptions.BackendConfigurationError",P+".models")+M(["qiskit.transpiler.Target","qiskit.transpiler.target.Target"],"target_to_backend_properties", unc=True),
 "Before: `class MyBackend(BackendV1)`. After: implement BackendV2 (qiskit.providers.BackendV2) with a Target; BackendV2Converter/convert_to_target have no replacement - build a `Target` directly (Target.add_instruction). Properties/config: read from `backend.target`.", "class_removal")
bc("All BackendV1-based fake backends were removed from qiskit.providers.fake_provider: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (and the backends_v1 package; Fake5QV1 also exposed via qiskit.transpiler). Confirmed absent at 2.1.2.",
 [RN+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml"],
 "reference", T(*[f"qiskit.providers.fake_provider.{n}" for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1"]]+["qiskit.providers.fake_provider.backends_v1","qiskit.providers.fake_provider.fake_backend","qiskit.providers.fake_provider.fake_1q","qiskit.providers.fake_provider.fake_openpulse_2q","qiskit.transpiler.Fake5QV1"]),
 "Replace with `GenericBackendV2(num_qubits=..., coupling_map=...)` from qiskit.providers.fake_provider (named in the release note). GenericBackendV2 is a different, configurable simulated backend, not an exact copy of the fakes.", "class_removal")
bc("Abstract base classes Provider and ProviderV1 were removed (deprecated since 1.1). Confirmed qiskit/providers/provider.py absent at 2.1.2.",
 [RN+"2.0/remove_provider_abc-87b611c223311a40.yaml"],
 "reference", T(P+".Provider",P+".ProviderV1",P+".provider","qiskit.providers.fake_provider.Provider"),
 "Remove ProviderV1 from the base classes of a provider implementation and implement `get_backend` yourself (example in the release note).", "class_removal")
bc("Primitives V1 implementations and unversioned aliases were removed: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler (aliases of BaseEstimatorV1/BaseSamplerV1); helper functions init_circuit, init_observable, final_measurement_mapping from qiskit.primitives.utils. BaseEstimatorV1/BaseSamplerV1 remain. Confirmed absent at 2.1.2.",
 [RN+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],
 "reference", T(*[f"qiskit.primitives.{n}" for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","utils.init_circuit","utils.init_observable","utils.final_measurement_mapping"]]+["qiskit.primitives.base.BaseEstimator","qiskit.primitives.base.BaseSampler","qiskit.primitives.estimator","qiskit.primitives.sampler","qiskit.primitives.backend_estimator","qiskit.primitives.backend_sampler","qiskit.providers.Estimator","qiskit.providers.Sampler"]),
 "Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2 (V2 interface: run takes PUBs, results differ). init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 or BaseEstimatorV1/BaseSamplerV1.", "class_removal",
 req="Release note's replacements are V2 classes with a different run()/result API; per-call migration depends on client usage (PUB format, result.data access).")
tp="qiskit.transpiler.passes"
bc("Transpiler passes removed in 2.0: ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures, ConvertConditionsToIfOps, StochasticSwap (and routing plugin 'stochastic'), CXCancellation, PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and the function rzx_templates. Confirmed absent at 2.1.2.",
 [RN+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", RN+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml", RN+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml", RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],
 "reference", T(*[f"{tp}.{n}" for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures","ConvertConditionsToIfOps","StochasticSwap","CXCancellation","PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates"]]+[f"{tp}.{s}.{n}" for s,n in [("scheduling","ASAPSchedule"),("scheduling","ALAPSchedule"),("scheduling","DynamicalDecoupling"),("scheduling","AlignMeasures"),("scheduling","ValidatePulseGates"),("routing","StochasticSwap"),("optimization","CXCancellation"),("utils","ConvertConditionsToIfOps"),("optimization","EchoRZXWeylDecomposition"),("optimization","NormalizeRXAngle")]]+["qiskit.transpiler.passes.calibration","qiskit.transpiler.CXCancellation"]),
 "ASAPSchedule -> ASAPScheduleAnalysis (+PadDelay), ALAPSchedule -> ALAPScheduleAnalysis (+PadDelay), DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule, StochasticSwap -> SabreSwap (routing_method='sabre'), CXCancellation -> InverseCancellation([CXGate()]), ConvertConditionsToIfOps -> use IfElseOp directly. Pulse/calibration passes: no replacement.", "class_removal")
bc("qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator and utils) removed in 2.0; no Qiskit alternative.",
 [RN+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml", "git: qiskit/result/mitigation absent at 2.1.2"],
 "reference", T("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator"),
 "Use the mthree package (qiskit-addon-mthree), as stated in the release note.", "class_removal")
bc("qiskit.circuit.classicalfunction (ClassicalFunction, BooleanExpression, classical_function) removed in 2.0 (tweedledum dependency); confirmed path absent at 2.1.2.",
 [RN+"2.0/remove_classical_function-7d9057bc5c77d268.yaml", RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],
 "reference", T("qiskit.circuit.classicalfunction","qiskit.circuit.classicalfunction.ClassicalFunction","qiskit.circuit.classicalfunction.BooleanExpression"),
 "Use PhaseOracleGate / BitFlipOracleGate (both exist at 2.1.2: qiskit/circuit/library/phase_oracle.py, bit_flip_oracle.py) to synthesize circuits from boolean expressions.", "class_removal")
bc("PhaseOracle interface simplified in 2.0: the `synthesizer` parameter was removed and `expression` must be a str (ClassicalElement no longer accepted). Source: __init__(expression, synthesizer=None, var_order=None) at 1.2.4 -> __init__(expression: str, var_order=None) at 2.1.2.",
 [RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml", "git: qiskit/circuit/library/phase_oracle.py diff 1.2.4..2.1.2"],
 "call", T("qiskit.circuit.library.PhaseOracle#__init__".split("#")[0]) and [{"fqn":"qiskit.circuit.library.PhaseOracle","member":"__init__","uncertain":False},{"fqn":"qiskit.circuit.library.phase_oracle.PhaseOracle","member":"__init__","uncertain":False}],
 "Before: PhaseOracle(expr, synthesizer=f) / PhaseOracle(ClassicalElement). After: PhaseOracle(\"x0 & x1\") with a string; for a custom synthesis use PhaseOracleGate / BitFlipOracleGate.", "optional_param_removal")
bc("qiskit.circuit.add_control.add_control (internal helper) removed in 2.0. Confirmed file absent at 2.1.2.",
 [RN+"2.0/private-add_control-2367872c0f7136c4.yaml"],
 "reference", T("qiskit.circuit.add_control"),
 "Before: `add_control(SomeGate(...), ...)`. After: `SomeGate(...).control(...)` (Gate.control).", "method_removal")
bc("Decorators deprecate_function and deprecate_arguments removed from qiskit.utils (qiskit/utils/deprecation.py) in 2.0.",
 [RN+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],
 "reference", T("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "Before: @deprecate_function(...) / @deprecate_arguments(...). After: @deprecate_func(...) / @deprecate_arg(...) from qiskit.utils.", "method_removal")
bc("QuantumCircuit helper methods removed in 2.0 (deprecated 1.2): cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion. Confirmed absent in quantumcircuit.py at 2.1.2.",
 [RN+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"],
 "reference", M(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"],"cbit_argument_conversion","qbit_argument_conversion","cls_instances","cls_prefix", unc=True)+M(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"],"cast"),
 "No replacement (internal helpers).", "method_removal")
bc("Instruction/Gate classical-condition and duration API removed in 2.0: Instruction.c_if, .condition, .condition_bits, .duration, .unit, InstructionSet.c_if; the `duration` and `unit` constructor arguments of Instruction/Gate. Source: Instruction.__init__(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None) at 1.2.4 -> (..., params, label=None) at 2.1.2; Gate.__init__ loses duration/unit; property defs for condition/duration/unit/c_if/condition_bits absent in instruction.py at 2.1.2. BasicSimulator can no longer simulate control flow via c_if.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", "git: qiskit/circuit/instruction.py, gate.py diff"],
 "reference", M(["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.Gate","qiskit.circuit.gate.Gate","qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"],"c_if","condition","condition_bits", unc=True)+M(["qiskit.circuit.Instruction","qiskit.circuit.Gate"],"duration","unit")+[{"fqn":"qiskit.circuit.Instruction","member":"__init__","uncertain":False},{"fqn":"qiskit.circuit.Gate","member":"__init__","uncertain":False}],
 "Before: qc.x(0).c_if(clbit, 1). After: `with qc.if_test((clbit, True)): qc.x(0)` (IfElseOp). Durations: set them on the Target (InstructionProperties.duration), not on instructions.", "method_removal")
bc("DAGNode API changes in 2.0: the `dag` keyword argument of DAGNode/DAGOpNode/DAGInNode/DAGOutNode constructors and the DAGNode.sort_key attribute were removed. Confirmed: dag_node.rs at 1.2.4 has `dag=None` and sort_key, absent at 2.1.2.",
 [RN+"2.0/removal_13022-13f237b337e3d5fb.yaml", RN+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml"],
 "reference", [{"fqn":"qiskit.dagcircuit.DAGNode","member":"sort_key","uncertain":True},{"fqn":"qiskit.dagcircuit.DAGOpNode","member":"sort_key","uncertain":True},{"fqn":"qiskit.dagcircuit.DAGInNode","member":"sort_key","uncertain":True},{"fqn":"qiskit.dagcircuit.DAGOutNode","member":"sort_key","uncertain":True}],
 "sort_key: compute it as shown in the release note (str(node.wire) for In/Out nodes, else ','.join(f'{dag.find_bit(q).index:04d}' for q in chain(node.qargs, node.cargs))). `dag=` argument: drop it (it was ignored since 1.3).", "field_removal")
bc("transpile() lost parameters in 2.0: inst_map, backend_properties, instruction_durations, timing_constraints (verified in transpiler.py signatures: absent at 2.1.2, present at 1.2.4). Positional arguments after basis_gates shift (inst_map was 3rd, backend_properties 5th). A custom (non-backend) basis via basis_gates raises ValueError, and passing coupling_map/basis_gates together with backend warns. transpile also gained qubits_initially_zero=True (1.3).",
 [RN+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml", RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", RN+"1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml", "git: qiskit/compiler/transpiler.py"],
 "call", T("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"),
 "Pass the information through target: `Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=..., timing_constraints=..., custom_name_mapping=...)` then `transpile(qc, target=target)`; remove inst_map/backend_properties.", "optional_param_removal",
 req="Which of the removed parameters a call passes (keyword or positional) cannot be filtered reliably; the locator reports every transpile call and the repairer must inspect the arguments.")
bc("generate_preset_pass_manager() lost parameters inst_map, instruction_durations, backend_properties, timing_constraints (signature at 1.2.4 vs 2.1.2); optimization_level became optional (default 2); same coupling_map/basis_gates-with-backend warning/ValueError as transpile.",
 [RN+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml", "git: qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py"],
 "call", T("qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),
 "Build a Target (Target.from_configuration(..., instruction_durations=..., timing_constraints=...)) and pass `target=`.", "optional_param_removal",
 req="Removed arguments may be passed positionally; no argument filter is evidence-safe.")
bc("Target.from_configuration() lost inst_map and backend_properties; PassManagerConfig.__init__ lost inst_map and backend_properties (instruction_durations/timing_constraints stay); generate_routing_passmanager lost backend_properties and the default of seed_transpiler changed None -> -1 (also generate_translation_passmanager backend_properties removed in release note).",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml", RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", RN+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml", "git: target.py, passmanager_config.py, preset_passmanagers/common.py"],
 "call", [{"fqn":"qiskit.transpiler.Target","member":"from_configuration","uncertain":False},{"fqn":"qiskit.transpiler.target.Target","member":"from_configuration","uncertain":False},{"fqn":"qiskit.transpiler.PassManagerConfig","member":"__init__","uncertain":False},{"fqn":"qiskit.transpiler.passmanager_config.PassManagerConfig","member":"__init__","uncertain":False}]+T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager","qiskit.transpiler.preset_passmanagers.generate_translation_passmanager"),
 "Drop inst_map/backend_properties; carry that data in a Target. For generate_routing_passmanager set seed_transpiler=None explicitly to keep the old default.", "optional_param_removal",
 req="Positional use of removed parameters not filterable; generate_translation_passmanager signature not independently diffed (only stated in release note).")
bc("Transpiler pass constructors lost BackendProperties arguments in 2.0: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props). Verified in __init__ signatures at both tags.",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],
 "call", T("qiskit.transpiler.passes.DenseLayout","qiskit.transpiler.passes.VF2Layout","qiskit.transpiler.passes.VF2PostLayout","qiskit.transpiler.passes.UnitarySynthesis","qiskit.transpiler.passes.layout.dense_layout.DenseLayout","qiskit.transpiler.passes.layout.vf2_layout.VF2Layout","qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout","qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis"),
 "Pass `target=` (a Target holding gate errors/durations) instead of backend_prop/properties/backend_props; for VF2PostLayout use VF2PostLayout(target=target).", "optional_param_removal")
bc("PadDelay and PadDynamicalDecoupling now need `target` or `durations` (instruction duration attributes are gone). PadDelay.__init__(target=None) at 1.2.4 -> (target=None, durations=None) at 2.1.2.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_transpiler)", "git: qiskit/transpiler/passes/scheduling/padding/base_padding.py, pad_delay.py"],
 "call", T("qiskit.transpiler.passes.PadDelay","qiskit.transpiler.passes.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.PadDelay","qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.padding.PadDelay","qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling"),
 "Before: PadDelay(). After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)).", None)
bc("Result.__init__ no longer accepts positional arguments and no longer takes `qobj_id`: at 1.2.4 (backend_name, backend_version, qobj_id, job_id, success, results, ...), at 2.1.2 (*, backend_name=None, backend_version=None, job_id=None, ...). qobj_id now lands in generic kwargs/metadata.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)", "git: qiskit/result/result.py"],
 "call", [{"fqn":"qiskit.result.Result","member":"__init__","uncertain":False},{"fqn":"qiskit.result.result.Result","member":"__init__","uncertain":False}],
 "Before: Result('name','1.0',qobj_id,job_id,True,results). After: Result(backend_name='name', backend_version='1.0', job_id=job_id, success=True, results=results).", "required_param_removal")
bc("GenericBackendV2 lost pulse support: the `calibrate_instructions` and `pulse_channels` keyword arguments were removed (verified in __init__ at 2.1.2: keyword-only list lacks both; `dt` added).",
 [RN+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml", "git: qiskit/providers/fake_provider/generic_backend_v2.py"],
 "call", T("qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"),
 "Remove calibrate_instructions=... and pulse_channels=... from the constructor call.", "optional_param_removal")
bc("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed in 2.0.",
 [RN+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml", "git: qiskit/providers/basic_provider/basic_simulator.py (defs present at 1.2.4)"],
 "reference", M(["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],"configuration","run_experiment"),
 "Read configuration items from the backend (`backend.num_qubits`, `backend.target`) instead of `backend.configuration()`; run_experiment has no replacement (use backend.run(circuit)).", "method_removal")
bc("timeline_drawer (qiskit.visualization.timeline.draw) now requires the `target` argument because instructions no longer carry durations (signature gained `target=None` before the keyword-only args).",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_visualization)", "git: qiskit/visualization/timeline/interface.py"],
 "call", T("qiskit.visualization.timeline_drawer","qiskit.visualization.timeline.draw","qiskit.visualization.timeline.interface.draw"),
 "Before: timeline_drawer(scheduled_circuit). After: timeline_drawer(scheduled_circuit, target=backend.target).", None)
bc("QPY changes: QPY_VERSION 12 -> 15 at 2.1.2 and QPY_COMPATIBILITY_VERSION 10 -> 13, so dump() can no longer emit versions 10-12 (version= must be >=13); qpy.dump default `use_symengine` changed True -> False; pulse ScheduleBlock serialization removed; loading symengine-based payloads (v10-12) needs symengine installed. Default emitted version is now 15 (loadable only by Qiskit >=2.1).",
 [RN+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", RN+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml", RN+"1.3/add-qpy-v13-3b22ae33045af6c1.yaml", RN+"2.1/annotation-frameworkd-d9f86b90720359b5.yaml", "git: qiskit/qpy/common.py, interface.py"],
 "call", T("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
 "Pass `version=13` (or the Qiskit-1.x-compatible version you need) to dump() when older readers must load the file; install symengine to load v10-12 payloads.", "default_value_change")
bc("QuantumCircuit.measure_active now names the created classical register `meas` instead of `measure`. Confirmed at both tags (`_create_creg(..., \"measure\")` -> \"meas\").",
 [RN+"2.0/closes_12345-2356fd2d919e3f4a.yaml", "git: qiskit/circuit/quantumcircuit.py"],
 "call", M(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"],"measure_active", unc=True),
 "Code that reads counts keyed by register name 'measure' (e.g. result.data.measure) must use 'meas'.", None)
bc("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit rather than a BlueprintCircuit (docstring and behaviour changed; copy() still returns a BlueprintCircuit).",
 [RN+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml", "git: qiskit/circuit/library/blueprintcircuit.py"],
 "call", M(["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"],"copy_empty_like"),
 "Do not rely on the result being a BlueprintCircuit; use .copy() if the blueprint behaviour is required.", None)
bc("Circuit drawers: `idle_wires` default is now \"auto\" (hide idle wires when the circuit has a layout) instead of True. Applies to circuit_drawer / QuantumCircuit.draw.",
 [RN+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],
 "call", T("qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer")+M(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"],"draw"),
 "Pass idle_wires=True explicitly to keep showing idle wires of a transpiled (laid-out) circuit.", "default_value_change",
 req="Release note gives behaviour; the default's old/new value in the draw signatures was not diffed against source.")
bc("SolovayKitaev defaults raised: SolovayKitaev.__init__ recursion_degree default 3 -> 5 (source), basic-approximation depth default 12 and the serialized approximation format changed (note), implementation now in Rust.",
 [RN+"2.1/sk-rust-cfd5b85115e7e858.yaml", "git: qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],
 "call", T("qiskit.transpiler.passes.SolovayKitaev","qiskit.transpiler.passes.synthesis.SolovayKitaev","qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev"),
 "Pass recursion_degree=3 to keep the previous default.", "default_value_change", flt={"omits":[{"name":"recursion_degree","position":0}]})
bc("ProductFormula (and LieTrotter, SuzukiTrotter, QDrift) `atomic_evolution` callables must use the new signature (take an existing circuit and append the Pauli evolution to it); LieTrotter/SuzukiTrotter no longer wrap terms in gate definitions (wrap=False default). Introduced 1.3 (deprecated path) and enforced in 2.0.",
 [RN+"1.3/product-formula-improvements-1bc40650151cf107.yaml", RN+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml", "git: qiskit/synthesis/evolution/product_formula.py"],
 "call", T("qiskit.synthesis.ProductFormula","qiskit.synthesis.LieTrotter","qiskit.synthesis.SuzukiTrotter","qiskit.synthesis.QDrift","qiskit.synthesis.evolution.ProductFormula","qiskit.synthesis.evolution.LieTrotter","qiskit.synthesis.evolution.SuzukiTrotter","qiskit.synthesis.evolution.QDrift"),
 "Before: atomic_evolution=lambda pauli, time: circuit. After: atomic_evolution=lambda circuit, pauli, time: circuit.compose(...) / circuit.append(...) - the function receives and extends the circuit. For one decomposition level fewer, drop one decompose() or pass wrap=True.", None,
 req="Old->new callable mapping comes from release-note text only; not verified against a versioned test.")
bc("ParameterExpression.sympify() now returns a sympy expression (not symengine) and raises MissingOptionalLibraryError without sympy; sympy and symengine are no longer installed with Qiskit; array_to_latex / Operator.draw('latex') need sympy; SparsePauliOp.simplify with parameterized coefficients and TemplateOptimization need sympy.",
 [RN+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", RN+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml", RN+"2.1/no-sympy-19687d5ca814042c.yaml"],
 "call", M(["qiskit.circuit.ParameterExpression","qiskit.circuit.parameterexpression.ParameterExpression","qiskit.circuit.Parameter"],"sympify")+T("qiskit.visualization.array_to_latex","qiskit.transpiler.passes.TemplateOptimization")+M(["qiskit.quantum_info.SparsePauliOp"],"simplify")+M(["qiskit.quantum_info.Operator"],"draw"),
 "Install sympy (and symengine to load QPY v10-12) explicitly; for a symengine object use symengine.sympify(expr.sympify()).", None)
bc("Python 3.9 became the minimum Python (1.3) and 64-bit platforms are required (2.0: no Linux i686 / 32-bit Windows wheels). python-dateutil, sympy and symengine are no longer installed as dependencies (2.0/2.1); clients that import them must declare them.",
 [RN+"1.3/py3.9-min-now-c9781484a0eb288e.yaml", RN+"2.0/64-bit-only-4132f330ec7804b3.yaml", RN+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml", RN+"2.1/no-sympy-19687d5ca814042c.yaml", RN+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"],
 "environment", None,
 "Run on Python >=3.9 on a 64-bit platform; add python-dateutil / sympy / symengine to the client's own dependencies if imported directly.", None)
bc("Release note 2.0 states Bit, Register (and subclasses) can no longer be subclassed and the base Bit/Register can no longer be instantiated; source check could NOT confirm: bit.rs at 2.1.2 declares #[pyclass(subclass, name=\"Bit\")] and the generated Qubit/Clbit/QuantumRegister classes also carry `subclass`, so subclassing may still work. Recorded as non-locatable.",
 [RN+"2.0/add-bit-register-rust-979dd113aefb3563.yaml", "git: crates/circuit/src/bit.rs @2.1.2 lines 157, 386, 643"],
 "environment", None,
 "None established; the release note gives no Before/After.", None,
 req="Contradiction between release note and the pyclass(subclass) declarations in 2.1.2 source; no test inspected. Also unconfirmed and therefore not emitted: DAGCircuit.control_flow_op_nodes None->[] (method does not exist at 1.2.4, introduced 1.3), DAGCircuit.substitute_node(_with_dag) propagate_condition 'removal' (parameter still present, deprecated, at 2.1.2).")
json.dump({"breaking_changes": bcs}, open(sys.argv[1], "w"), indent=2)
print(len(bcs))
