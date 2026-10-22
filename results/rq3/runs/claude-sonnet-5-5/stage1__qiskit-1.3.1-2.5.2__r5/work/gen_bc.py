import json
RN = "releasenotes/notes/2.0/"
bcs = []
def T(fqn, member=None, unc=False):
    d = {"fqn": fqn, "member": member}
    if member is not None: d["uncertain"] = bool(unc)
    return d
def add(desc, typ, ctype, targets, adapt, refs, bc_type=None, filt=None, req="", cfg=None):
    co = {"type": ctype}
    if targets: co["targets"] = targets
    if filt: co["argFilters"] = filt
    if cfg: co["moduleName"] = cfg
    bcs.append({"Id": len(bcs), "Reference": refs, "BC_description": desc, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfo": req, "RequireInfoFlag": bool(req)})
def mods(*names): return [T(n) for n in names]

# 0 pulse
add("Qiskit 2.0 removed Qiskit Pulse entirely: the `qiskit.pulse` package, `qiskit.visualization.pulse_drawer`/`pulse_drawer_v2`/`pulse_v2`, and pulse-gate QPY support. Modules are absent at 2.5.2 and present at 1.3.1.",
    "reference", "reference",
    mods("qiskit.pulse","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_drawer_v2"),
    "No in-Qiskit replacement (release note: users needing Pulse must stay on Qiskit < 2.0). Before: `from qiskit import pulse; with pulse.build(): ...` -> After: no equivalent; remove or pin Qiskit 1.x for that code path.",
    [RN+"remove-pulse-eb43f66499092489.yaml [upgrade, upgrade_visualization]"], "class_removal")
# 1 calibrations on circuits/dags
add("As part of Pulse removal (2.0) `calibrations` was removed from QuantumCircuit, DAGCircuit and DAGDependency; `has_calibration_for` was removed from QuantumCircuit and DAGCircuit and `add_calibration` from QuantumCircuit. Confirmed: QuantumCircuit has no such defs at 2.5.2 (only `duration`, `measure_active`, ... remain) and DAGDependency.calibrations is gone.",
    "reference", "reference",
    [T("qiskit.circuit.QuantumCircuit","calibrations"),T("qiskit.circuit.QuantumCircuit","add_calibration",True),T("qiskit.circuit.QuantumCircuit","has_calibration_for",True),
     T("qiskit.dagcircuit.DAGCircuit","calibrations"),T("qiskit.dagcircuit.DAGCircuit","has_calibration_for",True),T("qiskit.dagcircuit.DAGDependency","calibrations")],
    "No replacement: custom gate calibrations are unsupported. Before: `qc.add_calibration('x',[0],sched)` -> After: remove; per-instruction durations live in `Target` (`InstructionProperties.duration`).",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_circuits]"], "field_removal")
# 2 transpiler pulse passes
add("Pulse/calibration transpiler passes were removed: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle (release note spells it NoramlizeRXAngle), the `rzx_templates` function and the `qiskit.transpiler.passes.calibration` package. Verified modules gone at 2.5.2.",
    "reference", "reference",
    mods("qiskit.transpiler.passes.calibration","qiskit.transpiler.passes.PulseGates","qiskit.transpiler.passes.ValidatePulseGates","qiskit.transpiler.passes.RXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.EchoRZXWeylDecomposition","qiskit.transpiler.passes.NormalizeRXAngle","qiskit.transpiler.passes.rzx_templates","qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition","qiskit.transpiler.passes.optimization.normalize_rx_angle","qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation"),
    "No replacement (pulse removed). Drop these passes from pass managers.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"], "class_removal")
# 3 Target calibration API
add("Target pulse/calibration methods were removed: `has_calibration`, `get_calibration`, `instruction_schedule_map`, `update_from_instruction_schedule_map`, and `target_to_backend_properties` (BackendV1 removal). `InstructionProperties` lost its `calibration` property.",
    "reference", "reference",
    [T("qiskit.transpiler.Target","has_calibration",True),T("qiskit.transpiler.Target","get_calibration",True),T("qiskit.transpiler.Target","instruction_schedule_map",True),T("qiskit.transpiler.Target","update_from_instruction_schedule_map",True),T("qiskit.transpiler.Target","target_to_backend_properties",True),
     T("qiskit.transpiler.target.Target","has_calibration",True),T("qiskit.transpiler.target.Target","get_calibration",True),T("qiskit.transpiler.target.Target","instruction_schedule_map",True),T("qiskit.transpiler.target.Target","update_from_instruction_schedule_map",True),T("qiskit.transpiler.target.Target","target_to_backend_properties",True),
     T("qiskit.transpiler.InstructionProperties","calibration"),T("qiskit.transpiler.target.InstructionProperties","calibration")],
    "No replacement for calibrations. Instruction durations/errors: `target.add_instruction(gate, {(0,): InstructionProperties(duration=..., error=...)})`.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml", RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler]"], "method_removal")
# 4 InstructionProperties(calibration=...)
add("`calibration` was removed from the constructor of `InstructionProperties`. Filtered on the keyword (a client passing calibration positionally, 3rd argument, is not covered).",
    "call", "call",
    [T("qiskit.transpiler.InstructionProperties","__init__"),T("qiskit.transpiler.target.InstructionProperties","__init__")],
    "Before: `InstructionProperties(duration=d, error=e, calibration=sched)` -> After: `InstructionProperties(duration=d, error=e)`.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"], "optional_param_removal",
    filt={"keywords":["calibration"]})
# 5 BackendV2 pulse methods
add("BackendV2 pulse methods `instruction_schedule_map`, `drive_channel`, `measure_channel`, `acquire_channel`, `control_channel` were removed (verified absent in providers/backend.py at 2.5.2).",
    "reference", "reference",
    [T("qiskit.providers.BackendV2",m,True) for m in ("instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel")]+
    [T("qiskit.providers.backend.BackendV2",m,True) for m in ("instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel")],
    "No replacement (pulse removed).",
    [RN+"remove-pulse-eb43f66499092489.yaml [upgrade_providers]"], "method_removal")
# 6 transpile removed args
add("Arguments removed from the transpile pipeline in 2.0: `instruction_durations`, `timing_constraints`, `inst_map`, `backend_properties` from `transpile` and `generate_preset_pass_manager` (verified in both signatures at 2.5.2); `backend_properties`/`inst_map` also from `generate_routing_passmanager`, `generate_translation_passmanager`, `Target.from_configuration` and `PassManagerConfig`. Custom `basis_gates` with a backend now warn/raise. Not filtered: the arguments may be passed positionally.",
    "call", "call",
    [T("qiskit.transpile"),T("qiskit.compiler.transpile"),T("qiskit.compiler.transpiler.transpile"),
     T("qiskit.transpiler.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),
     T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"),
     T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.target.Target","from_configuration"),
     T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__")],
    "Put the information in a `Target`: `Target.from_configuration(basis_gates=[...], num_qubits=n, coupling_map=cm, instruction_durations=durs, timing_constraints=tc)` and pass `target=` instead of `instruction_durations=`/`timing_constraints=`/`inst_map=`/`backend_properties=`; for custom basis gates use `custom_name_mapping={'my_x': XGate()}`.",
    [RN+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", RN+"remove-backend-props-transpiler-64aa771784084313.yaml", RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"], "optional_param_removal")
# 7 layout / synthesis passes backend props
add("`backend_prop`/`properties`/`backend_props` arguments were removed from DenseLayout (`backend_prop`), VF2Layout (`properties`), VF2PostLayout (`properties` and `coupling_map`) and UnitarySynthesis (`backend_props`); passes now take only `target`. Positional arguments after the removed ones shift (e.g. DenseLayout(cmap, backend_prop, target) -> DenseLayout(cmap, target)). Verified in 1.3.1 vs 2.5.2 signatures.",
    "call", "call",
    [T(f"qiskit.transpiler.passes.{c}","__init__") for c in ("DenseLayout","VF2Layout","VF2PostLayout","UnitarySynthesis")]+
    [T("qiskit.transpiler.passes.layout.dense_layout.DenseLayout","__init__"),T("qiskit.transpiler.passes.layout.vf2_layout.VF2Layout","__init__"),T("qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout","__init__"),T("qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis","__init__")],
    "Before: `VF2PostLayout(target=t, coupling_map=cm, properties=p)` -> After: `VF2PostLayout(target=t)`. Before: `DenseLayout(cm, props)` -> After: `DenseLayout(cm, target=t)`. Build the Target with errors/durations via `Target.add_instruction`.",
    [RN+"remove-backend-props-transpiler-64aa771784084313.yaml"], "optional_param_removal")
# 8 BackendV1 and models
add("The BackendV1 model was removed: `BackendV1`, `BackendV2Converter`, `convert_to_target`, everything in `qiskit.providers.models` (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, JobStatus model, ...), `qiskit.providers.backend_compat`, and the exceptions BackendPropertyError/BackendConfigurationError. `transpile`, `generate_preset_pass_manager`, `BackendSamplerV2`, `BackendEstimatorV2`, `plot_gate_map`, `plot_error_map`, `plot_circuit_layout` no longer accept BackendV1 inputs.",
    "reference", "reference",
    mods("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.backend.BackendStatus","qiskit.providers.BackendV2Converter","qiskit.providers.backend_compat","qiskit.providers.convert_to_target","qiskit.providers.models","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError"),
    "Migrate to BackendV2 (Target-based): `class MyBackend(BackendV2)`; replace `BackendProperties`/`BackendConfiguration` with `backend.target`. `providers.models.JobStatus` -> `qiskit.providers.JobStatus`.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"], "class_removal")
# 9 Provider
add("Abstract base classes `Provider` and `ProviderV1` (deprecated 1.1) were removed along with `qiskit.providers.provider`.",
    "reference", "reference",
    mods("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
    "Remove the base class: `class MyProvider(ProviderV1)` -> `class MyProvider:` and implement `get_backend(self, name=None, **kwargs)` (example in the release note).",
    [RN+"remove_provider_abc-87b611c223311a40.yaml"], "class_removal")
# 10 fake v1
add("All BackendV1-based fake backends and their base classes were removed from `qiskit.providers.fake_provider`: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and the backend modules (fake_backend, fake_1q, fake_openpulse_2q/3q, fake_pulse_backend, fake_qasm_backend, backends_v1, utils).",
    "reference", "reference",
    [T("qiskit.providers.fake_provider."+n) for n in ("FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","backends_v1","fake_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q","fake_pulse_backend","fake_qasm_backend","utils")],
    "Use `GenericBackendV2`: `from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5)`.",
    [RN+"remove-fake-v1-backends-b66bc47886702904.yaml"], "class_removal")
# 11 qobj / assemble
add("The `qiskit.qobj` and `qiskit.assembler` packages and the functions `assemble`, `qiskit.compiler.assemble`, `assemble_circuits`, `assemble_schedules`, `disassemble`, `RunConfig` and the `Instruction.assemble` method were removed (Qobj classes QasmQobj, PulseQobj, ... gone). `MeasLevel`/`MeasReturnType` moved from `qiskit.qobj.utils` to `qiskit.result`.",
    "reference", "reference",
    mods("qiskit.qobj","qiskit.assembler","qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler")+[T("qiskit.circuit.Instruction","assemble",True)],
    "Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> After: `from qiskit.result import MeasLevel, MeasReturnType`. Binding parameters: `qc.assign_parameters(...)`. Running: use primitives or `backend.run(circuit)` with BackendV2; no Qobj.",
    [RN+"remove-assemble-2d5d9cea4ca504f5.yaml", RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"], "class_removal")
# 12 schedule/sequence
add("`qiskit.schedule`/`qiskit.sequence` (also `qiskit.compiler.schedule`, `sequence`, `qiskit.scheduler` incl. `schedule_circuit`, `ScheduleConfig`) were removed with no proposed alternative.",
    "reference", "reference",
    mods("qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.scheduler"),
    "No alternative (circuit-to-pulse translation no longer exists).",
    [RN+"remove-schedule-sequence-a6249577da8d1c86.yaml", RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_misc]"], "method_removal")
# 13 Result
add("`Result.__init__` no longer accepts positional arguments (all keyword-only) and the `qobj_id` argument was removed (it can still be passed as a generic kwarg and lands in metadata). Verified: 1.3.1 signature `(backend_name, backend_version, qobj_id, job_id, success, results, ...)` vs 2.5.2 `(*, backend_name=None, backend_version=None, job_id=None, ...)`.",
    "call", "call",
    [T("qiskit.result.Result","__init__"),T("qiskit.result.result.Result","__init__")],
    "Before: `Result('name','v1','qid','job',True,results)` -> After: `Result(backend_name='name', backend_version='v1', job_id='job', success=True, results=results)`.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"], "required_param_removal")
# 14 Primitives V1
add("Primitive V1 implementations and unversioned aliases were removed: `Estimator`, `Sampler`, `BackendEstimator`, `BackendSampler`, `BaseEstimator`, `BaseSampler`, and utilities `init_circuit`, `init_observable`, `final_measurement_mapping` (modules estimator, sampler, backend_estimator, backend_sampler gone). `BaseEstimatorV1`/`BaseSamplerV1`, `EstimatorResult`, `SamplerResult` remain.",
    "reference", "reference",
    [T("qiskit.primitives."+n) for n in ("Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler")]+
    [T("qiskit.primitives.base.BaseEstimator"),T("qiskit.primitives.base.BaseSampler"),T("qiskit.primitives.base.base_estimator.BaseEstimator"),T("qiskit.primitives.base.base_sampler.BaseSampler"),
     T("qiskit.primitives.utils.init_circuit"),T("qiskit.primitives.utils.init_observable"),T("qiskit.primitives.utils.final_measurement_mapping")],
    "Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2, BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (or ...V1 to keep V1 interface). V2 run() takes PUBs `(circuit, observables, params)`, returns PrimitiveResult, not EstimatorResult/SamplerResult. `init_circuit(sv)` -> `QuantumCircuit.initialize`; `init_observable(op)` -> `SparsePauliOp(op)`.",
    [RN+"remove-v1-primitive-impl-65ef9518013a1778.yaml"], "class_removal")
# 15 primitives module renames
add("Internal primitives base modules were renamed (old paths absent at 2.5.2): `qiskit.primitives.base.estimator_result` -> `estimator_result_v1`, `sampler_result` -> `sampler_result_v1`, `base_result` -> `base_result_v1`, `base_primitive` -> `base_primitive_v1`, `validation` -> `validation_v1`. Not in release notes; derived from source tree diff.",
    "reference", "reference",
    mods("qiskit.primitives.base.estimator_result","qiskit.primitives.base.sampler_result","qiskit.primitives.base.base_result","qiskit.primitives.base.base_primitive","qiskit.primitives.base.validation"),
    "Import from the `*_v1` module or, better, from `qiskit.primitives` (`EstimatorResult`, `SamplerResult` are still exported there).",
    ["library diff: git ls-tree 1.3.1 vs 2.5.2 qiskit/primitives/base"], "alias_removal")
# 16 circuit cruft
add("QuantumCircuit helpers `cast`, `cbit_argument_conversion`, `cls_instances`, `cls_prefix`, `qbit_argument_conversion` were removed (deprecated 1.2); no replacement.",
    "reference", "reference",
    [T("qiskit.circuit.QuantumCircuit",m,True) for m in ("cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion")]+[T("qiskit.circuit.QuantumCircuit","cast")],
    "No replacement (internal helpers).",
    [RN+"remove-circuit-cruft-30740668cf2f04e0.yaml"], "method_removal")
# 17 Instruction duration/unit/condition
add("`Instruction.duration`, `Instruction.unit` and `Instruction.condition` (and the `duration`/`unit` constructor arguments, also for Gate) were removed (deprecated 1.3). Verified: 1.3.1 `Instruction.__init__(name,num_qubits,num_clbits,params,duration=None,unit='dt',label=None)` has them, 2.5.2 has no such defs.",
    "reference", "reference",
    [T("qiskit.circuit.Instruction",m) for m in ("duration","unit","condition")]+[T("qiskit.circuit.Gate",m) for m in ("duration","unit","condition")],
    "Durations: set in `Target` (`InstructionProperties.duration`, seconds). Conditions: use `IfElseOp` / `with qc.if_test((clbit, True)):`. `Instruction('n',1,0,[],duration=5)` -> `Instruction('n',1,0,[])`.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"], "field_removal")
# 18 c_if
add("`Instruction.c_if`, `Instruction.condition_bits` and `InstructionSet.c_if` were removed (deprecated 1.3); classical conditions use control-flow ops.",
    "reference", "reference",
    [T("qiskit.circuit.Instruction","c_if",True),T("qiskit.circuit.Instruction","condition_bits",True),T("qiskit.circuit.Gate","c_if",True),T("qiskit.circuit.Gate","condition_bits",True),T("qiskit.circuit.InstructionSet","c_if",True),T("qiskit.circuit.instructionset.InstructionSet","c_if",True)],
    "Before: `qc.x(0).c_if(0, 1)` -> After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)`.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml"], "method_removal")
# 19 ConvertConditionsToIfOps
add("The `ConvertConditionsToIfOps` transpiler pass was removed (the `condition` attribute it converted no longer exists). ResetAfterMeasureSimplification now emits IfElseOp; BasicSimulator can no longer simulate classical control flow.",
    "reference", "reference",
    mods("qiskit.transpiler.passes.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.convert_conditions_to_if_ops"),
    "Remove the pass; use `IfElseOp` directly.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"], "class_removal")
# 20 Pad passes need target/durations
add("`PadDelay` and `PadDynamicalDecoupling` now need `target` or `durations` (instruction durations no longer exist on Instruction); without either the pass cannot compute durations (base_padding returns None) and errors. Affects calls omitting both.",
    "call", "call",
    [T("qiskit.transpiler.passes.PadDelay","__init__"),T("qiskit.transpiler.passes.scheduling.PadDelay","__init__"),T("qiskit.transpiler.passes.scheduling.padding.PadDelay","__init__")],
    "Before: `PadDelay()` -> After: `PadDelay(target=backend.target)` or `PadDelay(durations=InstructionDurations(...))`.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]", "library: qiskit/transpiler/passes/scheduling/padding/pad_delay.py, base_padding.py"], "default_value_change",
    filt={"omits":[{"name":"target","position":1},{"name":"durations","position":2}]})
add("`PadDynamicalDecoupling` (same change as PadDelay): calls omitting both `durations` (position 0) and `target` (last argument, position 7) can no longer determine durations.",
    "call", "call",
    [T("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__"),T("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","__init__"),T("qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling","__init__")],
    "Before: `PadDynamicalDecoupling(dd_sequence=seq)` -> After: `PadDynamicalDecoupling(target=backend.target, dd_sequence=seq)`.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"], "default_value_change",
    filt={"omits":[{"name":"durations","position":0},{"name":"target","position":7}]})
# 22 legacy scheduling passes
add("Deprecated legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures were removed.",
    "reference", "reference",
    mods("qiskit.transpiler.passes.ASAPSchedule","qiskit.transpiler.passes.ALAPSchedule","qiskit.transpiler.passes.DynamicalDecoupling","qiskit.transpiler.passes.AlignMeasures",
         "qiskit.transpiler.passes.scheduling.ASAPSchedule","qiskit.transpiler.passes.scheduling.ALAPSchedule","qiskit.transpiler.passes.scheduling.DynamicalDecoupling","qiskit.transpiler.passes.scheduling.AlignMeasures",
         "qiskit.transpiler.passes.scheduling.alap","qiskit.transpiler.passes.scheduling.asap","qiskit.transpiler.passes.scheduling.dynamical_decoupling","qiskit.transpiler.passes.scheduling.base_scheduler","qiskit.transpiler.passes.scheduling.alignments.align_measures","qiskit.transpiler.passes.scheduling.alignments.AlignMeasures"),
    "ASAPSchedule -> ASAPScheduleAnalysis (+ PadDelay/PadDynamicalDecoupling), ALAPSchedule -> ALAPScheduleAnalysis, DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule. Analysis passes need a following padding pass.",
    [RN+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", RN+"remove-deadweight-5d68e3fa42fc19bd.yaml"], "class_removal")
# 23 StochasticSwap
add("`StochasticSwap` and the preset routing plugin `\"stochastic\"` were removed (deprecated 1.3). `routing_method=\"stochastic\"` now fails (string value not locatable).",
    "reference", "reference",
    mods("qiskit.transpiler.passes.StochasticSwap","qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap"),
    "Before: `transpile(qc, routing_method='stochastic')` -> After: `routing_method='sabre'`; `StochasticSwap(cm)` -> `SabreSwap(cm)`.",
    [RN+"remove-stochastic-swap-88e2d6be4c0d5713.yaml"], "class_removal")
# 24 CXCancellation
add("`CXCancellation` pass was removed.",
    "reference", "reference",
    mods("qiskit.transpiler.passes.CXCancellation","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.optimization.cx_cancellation"),
    "Before: `CXCancellation()` -> After: `InverseCancellation([CXGate()])` (`from qiskit.transpiler.passes import InverseCancellation; from qiskit.circuit.library import CXGate`).",
    [RN+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"], "class_removal")
# 25 mitigation
add("`qiskit.result.mitigation` (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utils) was removed.",
    "reference", "reference",
    mods("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
    "No Qiskit alternative; use the mthree package (qiskit-addon-mthree).",
    [RN+"remove-result-mitigators-e9b97fb2f9349b1c.yaml"], "class_removal")
# 26 classical function
add("`qiskit.circuit.classicalfunction` (`classical_function`, `ClassicalFunction`, `BooleanExpression`, `ClassicalElement`) was removed (tweedledum dependency).",
    "reference", "reference",
    mods("qiskit.circuit.classicalfunction","qiskit.circuit.classical_function"),
    "Use `PhaseOracleGate` / `BitFlipOracleGate`. Before: `PhaseOracle(expr)` stays valid; `BooleanExpression(expr)` -> `BitFlipOracleGate(expr)`.",
    [RN+"remove_classical_function-7d9057bc5c77d268.yaml", RN+"boolean_expression_update-39c19edbbe71ba0d.yaml"], "class_removal",
    req="Release notes name BooleanExpression as removed in 2.0 and BitFlipOracleGate as alternative, but the `BooleanExpression` mapping is from release-note wording only; the removed module path qiskit.circuit.classicalfunction is confirmed absent. `qiskit.synthesis.boolean.boolean_expression` exists at 2.5.2 (a different BooleanExpression)—exact import migration not verified.")
# 27 PhaseOracle
add("`PhaseOracle.__init__` dropped the `synthesizer` parameter and `expression` can only be a string; old positional order `(expression, synthesizer, var_order)` became `(expression, var_order)`. Verified in signatures.",
    "call", "call",
    [T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
    "Before: `PhaseOracle(expr, synthesizer=f, var_order=o)` -> After: `PhaseOracle(expr, var_order=o)`.",
    [RN+"boolean_expression_update-39c19edbbe71ba0d.yaml"], "optional_param_removal")
# 28 add_control
add("Internal `qiskit.circuit.add_control` module (function `add_control`) was removed (a private `_add_control` remains).",
    "reference", "reference", mods("qiskit.circuit.add_control"),
    "Before: `add_control(SomeGate(...), n)` -> After: `SomeGate(...).control(n)`.",
    [RN+"private-add_control-2367872c0f7136c4.yaml"], "method_removal")
# 29 deprecate_function
add("Decorators `deprecate_function` and `deprecate_arguments` were removed from `qiskit.utils`.",
    "reference", "reference",
    mods("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
    "`@deprecate_function(...)` -> `@deprecate_func(...)`; `@deprecate_arguments(...)` -> `@deprecate_arg(...)` (both in qiskit.utils).",
    [RN+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"], "method_removal")
# 30 utils.multiprocessing
add("Module `qiskit.utils.multiprocessing` was removed (functions live in `qiskit.utils.parallel`; `qiskit.utils.local_hardware_info` and `is_main_process` remain exported). Not in the release notes; from source diff (commit cd2bd5244).",
    "reference", "reference", mods("qiskit.utils.multiprocessing"),
    "Before: `from qiskit.utils.multiprocessing import local_hardware_info` -> After: `from qiskit.utils import local_hardware_info`.",
    ["git commit cd2bd5244 Refactor parallelism utilities for public API (#12412)"], "alias_removal")
# 31 sort_key
add("`DAGNode.sort_key` was removed (also from DAGOpNode/DAGInNode/DAGOutNode).",
    "reference", "reference",
    [T("qiskit.dagcircuit.DAGNode","sort_key",True),T("qiskit.dagcircuit.DAGOpNode","sort_key",True),T("qiskit.dagcircuit.DAGInNode","sort_key",True),T("qiskit.dagcircuit.DAGOutNode","sort_key",True)],
    "Recompute: `str(node.wire)` for in/out nodes, otherwise `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))`.",
    [RN+"remove-deprecated-sort-key-8921c52db826c8ba.yaml"], "field_removal")
# 32 DAGOpNode dag kw
add("The unused `dag` keyword-only argument of `DAGOpNode.__init__` was removed (1.3.1 Rust signature `(op, qargs=None, cargs=None, *, dag=None)`, 2.5.2 without `dag`). 1.3.1 source shows it only on DAGOpNode.",
    "call", "call",
    [T("qiskit.dagcircuit.DAGOpNode","__init__"),T("qiskit.dagcircuit.dagnode.DAGOpNode","__init__")],
    "Before: `DAGOpNode(op, qargs, cargs, dag=dag)` -> After: `DAGOpNode(op, qargs, cargs)`.",
    [RN+"removal_13022-13f237b337e3d5fb.yaml"], "optional_param_removal", filt={"keywords":["dag"]})
# 33 control_flow_op_nodes
add("`DAGCircuit.control_flow_op_nodes()` now always returns a list; previously `None` when there were none. Clients testing `is None` break.",
    "call", "call", [T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes",True)],
    "Before: `if dag.control_flow_op_nodes() is None:` -> After: `if not dag.control_flow_op_nodes():`.",
    [RN+"control-flow-op-nodes-ceece8c398bd30ee.yaml"], None)
# 34 measure_active
add("`QuantumCircuit.measure_active` now names its new classical register `meas` instead of `measure`.",
    "call", "call", [T("qiskit.circuit.QuantumCircuit","measure_active",True)],
    "Before: `qc.cregs[0].name == 'measure'` -> After: `'meas'` (code relying on the name must be updated).",
    [RN+"closes_12345-2356fd2d919e3f4a.yaml"], None)
# 35 module removal register etc
add("The modules `qiskit.circuit.bit`, `qiskit.circuit.register`, `qiskit.circuit.quantumregister` and `qiskit.circuit.classicalregister` no longer exist at 2.5.2 (Bit/Register moved to Rust, commit 2fe67f058, #13860); no shim module remains. The names stay importable from `qiskit.circuit`. Module removal is not stated in the release notes; confirmed from the source tree.",
    "reference", "reference",
    mods("qiskit.circuit.bit","qiskit.circuit.register","qiskit.circuit.quantumregister","qiskit.circuit.classicalregister"),
    "Before: `from qiskit.circuit.quantumregister import QuantumRegister, Qubit` -> After: `from qiskit.circuit import QuantumRegister, Qubit`.",
    ["git commit 2fe67f058 Move Bit and Register to live in Rust space (#13860)", RN+"add-bit-register-rust-979dd113aefb3563.yaml"], "alias_removal")
# 36 subclass bit/register
add("`Bit` and `Register` and all their subclasses (Qubit, Clbit, QuantumRegister, ClassicalRegister, AncillaRegister, AncillaQubit) can no longer be subclassed, and `Bit`/`Register` can no longer be instantiated directly.",
    "subclass", "subclass",
    [T("qiskit.circuit."+n) for n in ("Bit","Register","Qubit","Clbit","QuantumRegister","ClassicalRegister","AncillaRegister","AncillaQubit")],
    "No migration: compose rather than inherit (hold a register/bit as an attribute).",
    [RN+"add-bit-register-rust-979dd113aefb3563.yaml"], "base_class_removal")
add("Directly instantiating base `Bit()`/`Register()` is no longer possible; also `is` comparison of bits/registers is no longer guaranteed.",
    "call", "call", [T("qiskit.circuit.Bit","__init__"),T("qiskit.circuit.Register","__init__")],
    "Use `Qubit()`/`Clbit()` or `QuantumRegister`/`ClassicalRegister`; compare with `==` not `is`.",
    [RN+"add-bit-register-rust-979dd113aefb3563.yaml"], None)
# 38 routing seed
add("Default of `seed_transpiler` in `generate_routing_passmanager` changed from `None` to `-1` (verified in common.py: 1.3.1 `seed_transpiler=None`, 2.5.2 `seed_transpiler=-1`). Old positional order (routing_pass, target, coupling_map, vf2_call_limit, backend_properties, seed_transpiler) puts it at index 5.",
    "call", "call", [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    "To keep old behaviour pass `seed_transpiler=None` explicitly.",
    [RN+"vf2-order-3ef2b4ca5ebd0588.yaml"], "default_value_change",
    filt={"omits":[{"name":"seed_transpiler","position":5}]})
# 39 BasicSimulator
add("`BasicSimulator.configuration()` and `BasicSimulator.run_experiment()` were removed (BackendV1 workflow); BasicSimulator can no longer simulate classical control flow (c_if/condition removed).",
    "reference", "reference",
    [T("qiskit.providers.basic_provider.BasicSimulator",m,True) for m in ("configuration","run_experiment")]+[T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator",m,True) for m in ("configuration","run_experiment")],
    "Read configuration from the backend or `backend.target` (e.g. `backend.num_qubits`, `backend.target`).",
    [RN+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"], "method_removal")
# 40 GenericBackendV2
add("`GenericBackendV2.__init__` lost the keyword-only arguments `calibrate_instructions` and `pulse_channels` (verified: present in 1.3.1 signature after `*`, absent in 2.5.2).",
    "call", "call", [T("qiskit.providers.fake_provider.GenericBackendV2","__init__"),T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2","__init__")],
    "Remove `calibrate_instructions=`/`pulse_channels=` arguments.",
    [RN+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"], "optional_param_removal",
    filt={"keywords":["calibrate_instructions"]},
    req="Release note names only calibrate_instructions and 'pulse channels information'; `pulse_channels` removal verified from the signature only. The filter covers only calls passing calibrate_instructions; calls passing only pulse_channels are not located.")
# 41 qpy
add("`qiskit.qpy.dump(version=...)` now accepts only QPY versions between `QPY_COMPATIBILITY_VERSION` (raised from 10 to 13) and `QPY_VERSION` (interface.py raises ValueError otherwise); ScheduleBlock serialization was removed; `qpy.load` may raise MissingOptionalLibraryError for QPY<13 payloads when symengine/sympy are not installed. Not filtered on `version` since it is positional-capable.",
    "call", "call", [T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
    "Before: `qpy.dump(circ, f, version=11)` -> After: `version` >= 13 (or omit). Install symengine/sympy to load old payloads.",
    [RN+"qpy-missing-symengine-ee8265348c992ef3.yaml", RN+"remove-pulse-qpy-07a96673c8f10e38.yaml", "library: qiskit/qpy/interface.py"], "default_value_change")
# 42 idle wires
add("The default of `idle_wires` in circuit drawers changed to `\"auto\"` (hides idle wires when the circuit has a layout; previously always shown). Verified in circuit_visualization.py (`config.get('circuit_idle_wires', 'auto')`). Position of idle_wires: circuit_drawer index 10, QuantumCircuit.draw index 9.",
    "call", "call", [T("qiskit.visualization.circuit_drawer")],
    "To keep old output pass `idle_wires=True`.",
    [RN+"closes_12361-d3ea2c442a4a74a7.yaml"], "default_value_change", filt={"omits":[{"name":"idle_wires","position":10}]})
add("Same `idle_wires=\"auto\"` default change for the `QuantumCircuit.draw` method.",
    "call", "call", [T("qiskit.circuit.QuantumCircuit","draw")],
    "To keep old output pass `idle_wires=True`.",
    [RN+"closes_12361-d3ea2c442a4a74a7.yaml"], "default_value_change", filt={"omits":[{"name":"idle_wires","position":9}]})
# 44 timeline
add("The timeline drawer (`qiskit.visualization.timeline_drawer`) requires `target` (interface.py raises when `target is None`) because instructions no longer carry durations.",
    "call", "call", [T("qiskit.visualization.timeline_drawer"),T("qiskit.visualization.timeline.draw")],
    "Before: `timeline_drawer(sched_circ)` -> After: `timeline_drawer(sched_circ, target=backend.target)`.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_visualization]", "library: qiskit/visualization/timeline/interface.py:379"], "required_param_addition",
    filt={"omits":[{"name":"target","position":12}]})
# 45 qs_decomposition
add("`qs_decomposition` default `opt_a1` changed from True to None (auto-select; result CX count/structure may differ).",
    "call", "call", [T("qiskit.synthesis.qs_decomposition"),T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
    "To keep the old behaviour pass `opt_a1=True`.",
    [RN.replace("2.0","2.2")+"improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml"], "default_value_change", filt={"omits":[{"name":"opt_a1","position":1}]})
add("`qs_decomposition` default `opt_a2` changed from True to None.",
    "call", "call", [T("qiskit.synthesis.qs_decomposition"),T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
    "To keep the old behaviour pass `opt_a2=True`.",
    [RN.replace("2.0","2.2")+"improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml"], "default_value_change", filt={"omits":[{"name":"opt_a2","position":2}]})
# 47 SolovayKitaev
add("`SolovayKitaev` default `recursion_degree` changed from 3 to 5 (verified in solovay_kitaev_synthesis.py); a new keyword-only `depth=12` was added.",
    "call", "call", [T("qiskit.transpiler.passes.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev","__init__")],
    "To keep the old behaviour pass `recursion_degree=3`.",
    [RN.replace("2.0","2.1")+"sk-rust-cfd5b85115e7e858.yaml"], "default_value_change", filt={"omits":[{"name":"recursion_degree","position":0}]})
add("Solovay-Kitaev basic-approximation serialization changed (.npy -> binary serde format in 2.1; format upgraded again in 2.4, files saved with 2.3 or earlier are incompatible); `generate_basic_approximations` and `load_basic_approximations` legacy format is deprecated.",
    "call", "call",
    [T("qiskit.synthesis.generate_basic_approximations"),T("qiskit.synthesis.SolovayKitaevDecomposition","load_basic_approximations"),T("qiskit.synthesis.SolovayKitaevDecomposition","save_basic_approximations")],
    "Regenerate approximation files with Qiskit >= 2.4 via `SolovayKitaevDecomposition.save_basic_approximations`.",
    [RN.replace("2.0","2.1")+"sk-rust-cfd5b85115e7e858.yaml", RN.replace("2.0","2.4")+"upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml"], None)
# 49 atomic_evolution
add("`atomic_evolution` argument of `ProductFormula`, `LieTrotter`, `SuzukiTrotter`, `QDrift` has a new signature: instead of `(operator, time) -> QuantumCircuit` it is `(circuit, operator, time) -> None`, appending to the circuit. Not filtered; position/keyword may vary.",
    "call", "call", [T(f"qiskit.synthesis.{c}","__init__") for c in ("ProductFormula","LieTrotter","SuzukiTrotter","QDrift")],
    "Before: `def evo(op, t): qc=QuantumCircuit(n); ...; return qc` -> After: `def evo(qc, op, t): qc.<append evolution>`.",
    [RN+"fixes_13858-2dacfc0431c1a6ea.yaml", "releasenotes/notes/1.3/product-formula-improvements-1bc40650151cf107.yaml"], None)
# 50 BlueprintCircuit.copy_empty_like
add("`BlueprintCircuit.copy_empty_like` now returns a plain `QuantumCircuit` (not a BlueprintCircuit); `copy()` still returns a BlueprintCircuit.",
    "call", "call", [T("qiskit.circuit.library.BlueprintCircuit","copy_empty_like"),T("qiskit.circuit.library.QFT","copy_empty_like"),T("qiskit.circuit.library.NLocal","copy_empty_like"),T("qiskit.circuit.library.TwoLocal","copy_empty_like")],
    "Code relying on the BlueprintCircuit type of the result should call `.copy()` instead.",
    [RN+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"], None)
# 51 control annotated
ctl = ["XGate","CXGate","CCXGate","C3XGate","C4XGate","MCXGate","HGate","SGate","SdgGate","U3Gate","YGate","ZGate","SXGate","RXGate","RYGate","RZGate","SwapGate","CZGate","PhaseGate","CPhaseGate","MCPhaseGate","U1Gate","CU1Gate","MCU1Gate","MCMTGate"]
add("`control(annotated=True)` on many standard gates (XGate/CXGate/CCXGate/C3XGate/C4XGate/MCXGate in 2.2; H, S, Sdg, U3, Y, Z, SX, RX, RY, RZ, Swap, CZ, Phase, CPhase, MCPhase, U1, CU1, MCU1, MCMT in 2.3) no longer returns an AnnotatedOperation when a native controlled-gate class exists; `QuantumCircuit.control` default `annotated` changed from False to None (verified in quantumcircuit.py). Not filtered on `annotated`.",
    "call", "call", [T("qiskit.circuit.Gate","control"),T("qiskit.circuit.QuantumCircuit","control")]+[T("qiskit.circuit.library."+c,"control") for c in ctl],
    "Code expecting `AnnotatedOperation` from `gate.control(..., annotated=True)` should check types; to force the explicit class pass `annotated=False`.",
    [RN.replace("2.0","2.2")+"fix-controlled-mcx-gates-6972270a555fe418.yaml", RN.replace("2.0","2.3")+"update-gate-control-methods-3d6ea2619fab86fe.yaml"], "default_value_change")
# 52 vf2 / csp ? skip. Layout-less. Environment
add("Environment requirements changed: Qiskit 2.0+ needs a 64-bit platform (no Linux i686/32-bit Windows wheels); Python >= 3.10 from 2.3 (Python 3.9 dropped); NumPy >= 2.0 from 2.5; manylinux_2_28 (glibc >= 2.28) from 2.4.",
    "environment", "environment", None,
    "Run on a 64-bit Python >= 3.10 with NumPy >= 2.0 and glibc >= 2.28.",
    [RN+"64-bit-only-4132f330ec7804b3.yaml","releasenotes/notes/2.3/drop-python3.9-6aedf82b4aa9ad54.yaml","releasenotes/notes/2.5/bump-numpy-1d0810023b17c90c.yaml","releasenotes/notes/2.4/bump-manylinux-1e139c60ca73b7b4.yaml"], None)
add("Optional dependencies: symengine (removed in 2.1, only needed to load QPY v10-12), sympy (optional from 2.1; needed by ParameterExpression.sympify, array_to_latex/Operator.draw latex, TemplateOptimization, SparsePauliOp.simplify with parameters) and python-dateutil are no longer installed with Qiskit; these calls raise MissingOptionalLibraryError without them.",
    "environment", "environment", None,
    "Install `sympy`, `symengine` (0.11/0.13 for old QPY) and `python-dateutil` explicitly if used.",
    ["releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml","releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml","releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",RN+"qpy-missing-symengine-ee8265348c992ef3.yaml"], None)
# internal helper modules
add("Internal helper modules were removed with no documented migration: `qiskit.synthesis.linear.linear_matrix_utils`, `qiskit.synthesis.permutation.permutation_utils`, `qiskit.circuit.library.standard_gates.multi_control_rotation_gates` (functions mcrx/mcry/mcrz no longer exported from `qiskit.circuit.library.standard_gates`), `qiskit.synthesis.discrete_basis.commutator_decompose`, `qiskit.synthesis.discrete_basis.gate_sequence`. Confirmed absent in the 2.5.2 tree; not in release notes.",
    "reference", "reference",
    mods("qiskit.synthesis.linear.linear_matrix_utils","qiskit.synthesis.permutation.permutation_utils","qiskit.circuit.library.standard_gates.multi_control_rotation_gates","qiskit.circuit.library.standard_gates.mcrx","qiskit.circuit.library.standard_gates.mcry","qiskit.circuit.library.standard_gates.mcrz","qiskit.synthesis.discrete_basis.commutator_decompose","qiskit.synthesis.discrete_basis.gate_sequence"),
    "Unknown: no upstream migration found (QuantumCircuit.mcrx/mcry/mcrz methods remain).",
    ["library diff of qiskit/ trees at 1.3.1 and 2.5.2"], "alias_removal",
    req="No release note or PR mapped these modules to replacements; where the code moved (Rust or other module) was not established. Fix depends on how the client used them.")
json.dump({"breaking_changes": bcs}, open("bc_final_list.json","w"), indent=2)
print(len(bcs))
