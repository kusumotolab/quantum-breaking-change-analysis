import json,sys
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def add(desc,typ,targets,adapt,refs,bc_type=None,filt=None,ri=None):
    co={"type":typ,"targets":targets}
    if filt: co["argFilters"]=filt
    bcs.append({"Id":len(bcs),"Reference":refs,"BC_description":desc,"bc_type":bc_type,
      "Changed_object":co,"Adaptation_method":adapt,
      "RequireInfoFlag":bool(ri),"RequireInfo":ri or ""})
N="releasenotes/notes/"
R2=lambda *f:[N+x for x in f]
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
INS=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"]
GATE=["qiskit.circuit.Gate","qiskit.circuit.gate.Gate"]
TR=["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"]
GPM=["qiskit.generate_preset_pass_manager","qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]
TGT=["qiskit.transpiler.Target","qiskit.transpiler.target.Target"]
BV2=["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"]
DAGC=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
def mem(fqns,m,unc=False): return [T(f,m,unc) for f in fqns]
def ref(*fq): return [T(f) for f in fq]

add("Qiskit 2.0.0 removed the BackendV1 class (deprecated in 1.2). Verified: class defined in qiskit/providers/backend.py at 1.2.4, absent at 2.1.2. BackendSamplerV2/BackendEstimatorV2, transpile and generate_preset_pass_manager no longer accept BackendV1 backends.",
 "reference",ref("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1"),
 "Before: `class MyBackend(BackendV1)` -> After: `class MyBackend(BackendV2)`; see the BackendV2 migration guide linked from the release note.",
 R2("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","1.2/backendv1-d0d0642ed38fed3c.yaml"),"class_removal",
 ri="Notes give no line-by-line BackendV1->BackendV2 port; the fix depends on the backend implementation.")
add("BackendV2Converter removed in 2.0.0 together with module qiskit.providers.backend_compat (file present at 1.2.4, absent at 2.1.2).",
 "reference",ref("qiskit.providers.BackendV2Converter","qiskit.providers.backend_compat"),
 "Before: `BackendV2Converter(v1_backend)` -> After: use a native BackendV2 / Target.",
 R2("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"),"class_removal")
add("convert_to_target removed in 2.0.0 (absent at 2.1.2; exported from qiskit.providers at 1.2.4).",
 "reference",ref("qiskit.providers.convert_to_target","qiskit.providers.backend_compat.convert_to_target"),
 "Before: `convert_to_target(configuration, properties, defaults)` -> After: build a Target (`Target.add_instruction`) or `Target.from_configuration(...)`.",
 R2("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"),"method_removal")
add("qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, ...) and exceptions BackendPropertyError/BackendConfigurationError removed in 2.0.0. Verified absent at 2.1.2.",
 "reference",ref("qiskit.providers.models","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError"),
 "Before: `backend.configuration().n_qubits` -> After: `backend.num_qubits`; `.basis_gates` -> `backend.target.operation_names`; `.coupling_map` -> `backend.target.build_coupling_map()`; `.backend_name` -> `backend.name`.",
 R2("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml"),"class_removal")
add("Provider and ProviderV1 abstract classes removed in 2.0.0 (deprecated 1.1). Verified absent at 2.1.2.",
 "reference",ref("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Drop the base class; keep `backends()` and add `get_backend(name=None, **kwargs)` that raises QiskitBackendNotFoundError unless exactly one backend matches (example in note).",
 R2("2.0/remove_provider_abc-87b611c223311a40.yaml"),"class_removal")
add("qiskit.qobj package and all Qobj classes removed in 2.0.0; MeasLevel/MeasReturnType moved to qiskit.result (qiskit/result/models.py at 2.1.2). Directory absent at 2.1.2.",
 "reference",ref("qiskit.qobj"),
 "Before: `from qiskit.qobj.utils import MeasLevel` -> After: `from qiskit.result import MeasLevel, MeasReturnType`. Other Qobj classes: no replacement.",
 R2("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","1.2/deprecate_assemble-67486b4d0a8d4f96.yaml"),"class_removal")
add("assemble and assembler module removed in 2.0.0: qiskit.assemble, qiskit.compiler.assemble/assembler, qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig). Absent at 2.1.2.",
 "reference",ref("qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler"),
 "Before: `backend.run(assemble(circuits))` -> After: `backend.run(circuits)` on a BackendV2, or primitives.",
 R2("2.0/remove-assemble-2d5d9cea4ca504f5.yaml"),"method_removal",
 ri="Note gives no explicit before/after; replacement is inferred from the removal rationale.")
add("Instruction.assemble removed in 2.0.0 (instruction.py:371 at 1.2.4, absent at 2.1.2).",
 "reference",mem(INS+GATE,"assemble"),
 "No replacement; Qobj no longer exists.",R2("2.0/remove-assemble-2d5d9cea4ca504f5.yaml"),"method_removal")
add("Qiskit Pulse removed in 2.0.0: qiskit.pulse package and qiskit.visualization.pulse_v2 (pulse_drawer, pulse_drawer_v2). Absent at 2.1.2.",
 "reference",ref("qiskit.pulse","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_drawer_v2"),
 "No replacement in 2.x; use Qiskit < 2.0 for pulse or remove the code.",
 R2("2.0/remove-pulse-eb43f66499092489.yaml","2.0/remove-pulse-qpy-07a96673c8f10e38.yaml"),"class_removal")
add("Pulse scheduling removed in 2.0.0: qiskit.schedule/sequence, qiskit.compiler.schedule/sequence/scheduler/sequencer, qiskit.scheduler package. Absent at 2.1.2.",
 "reference",ref("qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.scheduler"),
 "No proposed alternative.",R2("2.0/remove-schedule-sequence-a6249577da8d1c86.yaml","2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"),"method_removal")
add("Pulse/calibration transpiler passes removed in 2.0.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates. Modules absent at 2.1.2.",
 "reference",ref(*["qiskit.transpiler.passes."+n for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates","calibration"]]+["qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation","qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition","qiskit.transpiler.passes.optimization.normalize_rx_angle","qiskit.transpiler.passes.scheduling.ValidatePulseGates","qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates","qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition","qiskit.transpiler.passes.optimization.NormalizeRXAngle"]),
 "Remove the pass; no replacement.",R2("2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"),"class_removal",
 ri="No replacement is documented for these passes.")
add("Calibration/pulse members removed in 2.0.0: Target.has_calibration/get_calibration/instruction_schedule_map/update_from_instruction_schedule_map/target_to_backend_properties, InstructionProperties.calibration, BackendV2 instruction_schedule_map/drive_channel/measure_channel/acquire_channel/control_channel, QuantumCircuit.calibrations/has_calibration_for/add_calibration, DAGCircuit.calibrations/has_calibration_for, DAGDependency.calibrations. Present at 1.2.4, absent at 2.1.2.",
 "reference",
 mem(TGT,"has_calibration")+mem(TGT,"get_calibration")+mem(TGT,"instruction_schedule_map")+mem(TGT,"update_from_instruction_schedule_map")+mem(TGT,"target_to_backend_properties")
 +mem(["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],"calibration")
 +mem(BV2,"instruction_schedule_map")+mem(BV2,"drive_channel")+mem(BV2,"measure_channel")+mem(BV2,"acquire_channel")+mem(BV2,"control_channel")
 +mem(QC,"calibrations")+mem(QC,"has_calibration_for")+mem(QC,"add_calibration")
 +mem(DAGC,"calibrations")+mem(DAGC,"has_calibration_for")
 +mem(["qiskit.dagcircuit.DAGDependency","qiskit.dagcircuit.dagdependency.DAGDependency"],"calibrations"),
 "No replacement; put durations/errors in a Target via `Target.add_instruction` / InstructionProperties.",
 R2("2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml","2.0/remove-pulse-eb43f66499092489.yaml","2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"),"method_removal",
 ri="InstructionProperties(calibration=...) constructor use is not covered by this member pattern.")
add("GenericBackendV2 lost keyword-only `calibrate_instructions` in 2.0.0 (1.2.4 signature has it, 2.1.2 does not).",
 "call",mem(["qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],"__init__"),
 "Before: `GenericBackendV2(5, calibrate_instructions=True)` -> After: `GenericBackendV2(5)`.",
 R2("2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"),"optional_param_removal",filt={"keywords":["calibrate_instructions"]})
add("GenericBackendV2 lost keyword-only `pulse_channels` in 2.0.0.",
 "call",mem(["qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],"__init__"),
 "Before: `GenericBackendV2(5, pulse_channels=False)` -> After: `GenericBackendV2(5)`.",
 R2("2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"),"optional_param_removal",filt={"keywords":["pulse_channels"]})
add("transpile() and generate_preset_pass_manager() lost `inst_map`, `backend_properties`, `instruction_durations`, `timing_constraints` in 2.0.0 (signatures diffed at both tags); custom basis_gates not in a Target now raise ValueError. Positional use shifts later arguments, so no filter.",
 "call",[T(f) for f in TR+GPM],
 "Before: `transpile(qc, backend, instruction_durations=d, timing_constraints=t)` -> After: `target = Target.from_configuration(basis_gates=[...], num_qubits=n, instruction_durations=d, timing_constraints=t); transpile(qc, target=target)`. Custom gates: `custom_name_mapping={'my_x': XGate()}`.",
 R2("2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml","2.0/remove-backend-props-transpiler-64aa771784084313.yaml","2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"),"optional_param_removal")
add("Target.from_configuration lost `inst_map` and `backend_properties` in 2.0.0 (instruction_durations and timing_constraints remain). Positional shift, so no filter.",
 "call",mem(TGT,"from_configuration"),
 "Drop those arguments; add per-instruction properties via `Target.add_instruction`.",
 R2("2.0/remove-backend-props-transpiler-64aa771784084313.yaml","2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"),"optional_param_removal")
add("PassManagerConfig.__init__ lost `inst_map` and `backend_properties` in 2.0.0 (qiskit/transpiler/passmanager_config.py at 2.1.2).",
 "call",mem(["qiskit.transpiler.PassManagerConfig","qiskit.transpiler.passmanager_config.PassManagerConfig"],"__init__"),
 "Provide the information through `target=`.",
 R2("2.0/remove-backend-props-transpiler-64aa771784084313.yaml","2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"),"optional_param_removal")
add("generate_routing_passmanager lost `backend_properties` and generate_translation_passmanager lost `backend_props` in 2.0.0 (qiskit/transpiler/preset_passmanagers/common.py). Positional shift, so no filter.",
 "call",ref("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"),
 "Drop the argument; errors/durations come from `target`.",
 R2("2.0/remove-backend-props-transpiler-64aa771784084313.yaml"),"optional_param_removal")
add("Passes dropped BackendProperties arguments in 2.0.0: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props). Verified at 2.1.2. Positional shift, so no filter.",
 "call",mem(["qiskit.transpiler.passes.DenseLayout","qiskit.transpiler.passes.layout.DenseLayout","qiskit.transpiler.passes.layout.dense_layout.DenseLayout"],"__init__")
 +mem(["qiskit.transpiler.passes.VF2Layout","qiskit.transpiler.passes.layout.VF2Layout","qiskit.transpiler.passes.layout.vf2_layout.VF2Layout"],"__init__")
 +mem(["qiskit.transpiler.passes.VF2PostLayout","qiskit.transpiler.passes.layout.VF2PostLayout","qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout"],"__init__")
 +mem(["qiskit.transpiler.passes.UnitarySynthesis","qiskit.transpiler.passes.synthesis.UnitarySynthesis","qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis"],"__init__"),
 "Before: `VF2PostLayout(coupling_map=cm, properties=p)` -> After: `VF2PostLayout(target=target)`; `DenseLayout(cm, bp)` -> `DenseLayout(cm, target=target)`; `UnitarySynthesis(basis, backend_props=p)` -> `UnitarySynthesis(basis, target=target)`.",
 R2("2.0/remove-backend-props-transpiler-64aa771784084313.yaml"),"optional_param_removal")
add("BackendV1-based fake backends removed from qiskit.providers.fake_provider in 2.0.0 (FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q/3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, backends_v1). Absent at 2.1.2.",
 "reference",ref(*["qiskit.providers.fake_provider."+n for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","backends_v1","fake_backend","fake_pulse_backend","fake_qasm_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q"]]),
 "Before: `Fake5QV1()` -> After: `GenericBackendV2(num_qubits=5, ...)` (named in the note).",
 R2("2.0/remove-fake-v1-backends-b66bc47886702904.yaml"),"class_removal")
add("qiskit.result.mitigation removed in 2.0.0 (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator). Absent at 2.1.2.",
 "reference",ref("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
 "No Qiskit replacement; use mthree (https://github.com/Qiskit/qiskit-addon-mthree).",
 R2("2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"),"class_removal")
add("Result.__init__ is keyword-only and has no `qobj_id` in 2.0.0 (1.2.4: positional `(backend_name, backend_version, qobj_id, job_id, ...)`; 2.1.2: `(*, backend_name, backend_version, job_id, ...)`).",
 "call",mem(["qiskit.result.Result","qiskit.result.result.Result"],"__init__"),
 "Before: `Result('n','v','qobj','job',True,res)` -> After: `Result(backend_name='n', backend_version='v', job_id='job', success=True, results=res)`.",
 R2("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"),"required_param_removal")
add("V1 primitive implementations and aliases removed in 2.0.0: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler (BaseEstimatorV1/BaseSamplerV1 remain). Modules absent at 2.1.2.",
 "reference",ref(*["qiskit.primitives."+n for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler"]]+["qiskit.primitives.base.BaseEstimator","qiskit.primitives.base.BaseSampler","qiskit.primitives.base.base_estimator.BaseEstimator","qiskit.primitives.base.base_sampler.BaseSampler"]),
 "Estimator->StatevectorEstimator; Sampler->StatevectorSampler; BackendEstimator->BackendEstimatorV2; BackendSampler->BackendSamplerV2; BaseEstimator/BaseSampler->BaseEstimatorV2/BaseSamplerV2 (or explicit V1 names). V2 `run` takes PUBs and returns PrimitiveResult: not a drop-in.",
 R2("2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"),"class_removal")
add("init_circuit, init_observable, final_measurement_mapping removed from qiskit.primitives.utils in 2.0.0.",
 "reference",ref("qiskit.primitives.utils.init_circuit","qiskit.primitives.utils.init_observable","qiskit.primitives.utils.final_measurement_mapping"),
 "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout (or mthree.utils).",
 R2("2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"),"method_removal")
add("StochasticSwap and the 'stochastic' routing plugin removed in 2.0.0 (stochastic_swap.py absent at 2.1.2). `routing_method=\"stochastic\"` strings are reached via the transpile patterns.",
 "reference",ref("qiskit.transpiler.passes.StochasticSwap","qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap"),
 "`routing_method='stochastic'` -> `'sabre'`; `StochasticSwap(coupling, 20, 13)` -> `SabreSwap(backend.target, 'basic')`.",
 R2("2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml","1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml"),"class_removal")
add("CXCancellation removed in 2.0.0 (module absent at 2.1.2).",
 "reference",ref("qiskit.transpiler.passes.CXCancellation","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.optimization.cx_cancellation","qiskit.transpiler.CXCancellation"),
 "Before: `CXCancellation()` -> After: `InverseCancellation([CXGate()])`.",
 R2("2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"),"class_removal")
add("ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures removed in 2.0.0 (modules absent at 2.1.2).",
 "reference",ref(*["qiskit.transpiler.passes."+n for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures"]]+["qiskit.transpiler.passes.scheduling."+n for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures","asap","alap","dynamical_decoupling"]]+["qiskit.transpiler.passes.scheduling.alignments.AlignMeasures","qiskit.transpiler.passes.scheduling.alignments.align_measures"]),
 "ASAPSchedule/ALAPSchedule -> ASAPScheduleAnalysis/ALAPScheduleAnalysis (+PadDelay); DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule.",
 R2("2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml"),"class_removal")
add("ConvertConditionsToIfOps removed in 2.0.0 with Instruction.condition (module absent at 2.1.2).",
 "reference",ref("qiskit.transpiler.passes.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.convert_conditions_to_if_ops"),
 "Use IfElseOp directly: `with qc.if_test((qc.clbits[0], True)): qc.x(0)`.",R2("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"),"class_removal")
add("Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if removed in 2.0.0. `qc.x(0).c_if(...)` returns an InstructionSet so the receiver is usually untraced.",
 "reference",mem(INS+GATE+["qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"],"c_if",True)+mem(INS+GATE,"condition_bits"),
 "Before: `qc.x(0).c_if(qc.clbits[0], 1)` -> After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)`.",
 R2("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml"),"method_removal")
add("Instruction/Gate attributes `condition`, `duration`, `unit` removed in 2.0.0 (properties in instruction.py at 1.2.4, absent at 2.1.2). QuantumCircuit.duration/unit are NOT removed (kept to 3.0).",
 "reference",mem(INS+GATE,"condition")+mem(INS+GATE,"duration")+mem(INS+GATE,"unit"),
 "condition: use IfElseOp. duration/unit: set durations on a Target (`InstructionProperties.duration`, seconds); `QuantumCircuit.estimate_duration(target)`.",
 R2("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml"),"field_removal")
add("Instruction.__init__ lost `duration` and `unit` in 2.0.0 (1.2.4 `(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None)` -> 2.1.2 `(..., params, label=None)`). `label` position shifts, so no filter.",
 "call",mem(INS,"__init__"),
 "Drop duration/unit; put durations in a Target.",R2("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"),"optional_param_removal")
add("PadDelay now needs `target` or `durations` (Instruction.duration is gone; base_padding.py:80 returns no duration when neither is set). Filter: calls passing neither (old signature `(fill_very_end, target)`).",
 "call",mem(["qiskit.transpiler.passes.PadDelay","qiskit.transpiler.passes.scheduling.PadDelay","qiskit.transpiler.passes.scheduling.padding.PadDelay","qiskit.transpiler.passes.scheduling.padding.pad_delay.PadDelay"],"__init__"),
 "Before: `PadDelay()` -> After: `PadDelay(target=backend.target)` or `PadDelay(durations=InstructionDurations(...))`.",
 R2("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"),"optional_param_addition",filt={"omits":[{"name":"target","position":1},{"name":"durations","position":2}]})
add("PadDynamicalDecoupling without `durations` or `target` cannot determine durations in 2.x. Filter uses the unchanged signature positions (durations 0, target 7).",
 "call",mem(["qiskit.transpiler.passes.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.padding.dynamical_decoupling.PadDynamicalDecoupling"],"__init__"),
 "Before: `PadDynamicalDecoupling(dd_sequence=seq)` -> After: `PadDynamicalDecoupling(target=backend.target, dd_sequence=seq)`.",
 R2("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"),"optional_param_addition",filt={"omits":[{"name":"durations","position":0},{"name":"target","position":7}]})
add("timeline_drawer requires `target` in 2.0.0 (parameter added at index 12; interface.py checks `if target is None`). Old clients cannot pass it.",
 "call",ref("qiskit.visualization.timeline_drawer","qiskit.visualization.timeline.draw","qiskit.visualization.timeline.interface.draw"),
 "Before: `timeline_drawer(scheduled_qc)` -> After: `timeline_drawer(scheduled_qc, target=backend.target)`.",
 R2("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"),"optional_param_addition",filt={"omits":[{"name":"target","position":12}]},
 ri="Behaviour on target=None was inferred from the guard at interface.py:379; the exact exception was not read.")
add("DAGOpNode (and DAGOpNode.from_instruction) lost keyword-only `dag` in 2.0.0 (dag_node.rs signature at 1.2.4 vs 2.1.2).",
 "call",mem(["qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.dagnode.DAGOpNode"],"__init__")+mem(["qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.dagnode.DAGOpNode"],"from_instruction"),
 "Before: `DAGOpNode(op, qargs, cargs, dag=dag)` -> After: `DAGOpNode(op, qargs, cargs)`.",
 R2("2.0/removal_13022-13f237b337e3d5fb.yaml"),"optional_param_removal",filt={"keywords":["dag"]})
add("DAGNode.sort_key removed in 2.0.0 (DAGDepNode.sort_key remains).",
 "read",mem(["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode","qiskit.dagcircuit.dagnode.DAGNode"],"sort_key",True),
 "Reproduce: `str(node.wire)` for DAGInNode/DAGOutNode, else `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))`.",
 R2("2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml"),"field_removal")
add("QuantumCircuit.cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion removed in 2.0.0.",
 "reference",mem(QC,"cbit_argument_conversion")+mem(QC,"qbit_argument_conversion")+mem(QC,"cls_instances",True)+mem(QC,"cls_prefix",True)+mem(QC,"cast"),
 "No replacement; internal helpers.",R2("2.0/remove-circuit-cruft-30740668cf2f04e0.yaml","1.2/deprecate-circuit-internal-helpers-ee65fbac455de47c.yaml"),"method_removal")
add("DAGCircuit.control_flow_op_nodes always returns a list in 2.0.0 (2.1.2 returns `vec![]` in dag_circuit.rs:3242).",
 "call",mem(DAGC,"control_flow_op_nodes"),
 "Test `if not nodes:` instead of `if nodes is None:`.",R2("2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"),None,
 ri="1.2.4 implementation not located; old None-on-empty comes from the release note only.")
add("Module qiskit.circuit.add_control removed in 2.0.0 (now private _add_control.py).",
 "reference",ref("qiskit.circuit.add_control"),
 "Before: `add_control(SomeGate(...), n)` -> After: `SomeGate(...).control(n)`.",R2("2.0/private-add_control-2367872c0f7136c4.yaml"),"method_removal")
add("qiskit.circuit.classicalfunction removed in 2.0.0 (tweedledum-based; absent at 2.1.2). BooleanExpression now lives in qiskit.synthesis.boolean.",
 "reference",ref("qiskit.circuit.classicalfunction"),
 "Use PhaseOracleGate / BitFlipOracleGate to build circuits from boolean expressions.",
 R2("2.0/remove_classical_function-7d9057bc5c77d268.yaml","2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"),"class_removal",
 ri="No code mapping from @classical_function clients to the new gates is given.")
add("PhaseOracle.__init__ lost `synthesizer`, `expression` must be str (1.2.4 `(expression, synthesizer=None, var_order=None)` -> 2.1.2 `(expression, var_order=None)`). Positional shift, so no filter.",
 "call",mem(["qiskit.circuit.library.PhaseOracle","qiskit.circuit.library.phase_oracle.PhaseOracle"],"__init__"),
 "Before: `PhaseOracle(expr, synthesizer=f, var_order=o)` -> After: `PhaseOracle(expr, var_order=o)`.",
 R2("2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"),"optional_param_removal")
add("qiskit.utils.deprecate_function and deprecate_arguments removed in 2.0.0.",
 "reference",ref("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "`@deprecate_function` -> `@deprecate_func`; `@deprecate_arguments` -> `@deprecate_arg`.",
 R2("2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"),"method_removal")
add("BasicSimulator.configuration and run_experiment removed in 2.0.0 (basic_simulator.py lines 215/586 at 1.2.4).",
 "reference",mem(["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],"configuration")+mem(["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],"run_experiment",True),
 "`backend.configuration().n_qubits` -> `backend.num_qubits` / `backend.target`; run_experiment has no replacement.",
 R2("2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"),"method_removal")
add("transpile() default optimization level changed 1 -> 2 (`config.get('transpile_optimization_level', 1)` at 1.2.4 transpiler.py:315, 2 at 2.1.2). optimization_level is index 16 in the old signature.",
 "call",[T(f) for f in TR],
 "Keep old behaviour: `optimization_level=1`; for trivial layout also `layout_method='trivial'` or `initial_layout`.",
 R2("1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml"),"default_value_change",filt={"omits":[{"name":"optimization_level","position":16}]})
add("transpile()/generate_preset_pass_manager() gained `qubits_initially_zero=True` (1.3): transpile assumes qubits start in |0>, which can change synthesis.",
 "call",[T(f) for f in TR+GPM],
 "Previous behaviour: pass `qubits_initially_zero=False`.",R2("1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml"),"optional_param_addition")
add("generate_routing_passmanager `seed_transpiler` default None -> -1 (signature diff). Index 5 in old signature.",
 "call",ref("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
 "Restore: pass `seed_transpiler=None`.",R2("2.0/vf2-order-3ef2b4ca5ebd0588.yaml"),"default_value_change",filt={"omits":[{"name":"seed_transpiler","position":5}]})
add("qpy.dump defaults changed: `use_symengine` True -> False, default `version` 12 -> 15 (QPY_VERSION 15, QPY_COMPATIBILITY_VERSION 13 at 2.1.2). Versions < 13 cannot be emitted. Two defaults changed, so no filter.",
 "call",ref("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
 "For Qiskit 1.x compatibility use `qpy.dump(circuits, f, version=13)`.",
 R2("1.3/add-qpy-v13-3b22ae33045af6c1.yaml","2.0/qpy-missing-symengine-ee8265348c992ef3.yaml","2.1/annotation-frameworkd-d9f86b90720359b5.yaml"),"default_value_change")
add("circuit_drawer `idle_wires` default is now \"auto\" (hidden when the circuit has a layout). Index 10 in old signature.",
 "call",ref("qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),
 "Old output: `circuit_drawer(qc, idle_wires=True)`.",R2("2.0/closes_12361-d3ea2c442a4a74a7.yaml"),"default_value_change",filt={"omits":[{"name":"idle_wires","position":10}]})
add("QuantumCircuit.draw `idle_wires` default is now \"auto\". Index 9 in old signature (self not counted).",
 "call",mem(QC,"draw"),
 "Old output: `qc.draw(idle_wires=True)`.",R2("2.0/closes_12361-d3ea2c442a4a74a7.yaml"),"default_value_change",filt={"omits":[{"name":"idle_wires","position":9}]})
add("QuantumCircuit.measure_active names its register 'meas' instead of 'measure' (quantumcircuit.py `_create_creg(..., \"measure\")` at 1.2.4 -> \"meas\" at 2.1.2).",
 "call",mem(QC,"measure_active",True),
 "Update references to register `measure` to `meas`.",R2("2.0/closes_12345-2356fd2d919e3f4a.yaml"),None)
add("BlueprintCircuit.copy_empty_like returns a plain QuantumCircuit instead of a BlueprintCircuit.",
 "call",mem(["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"],"copy_empty_like"),
 "Use `.copy()` if the blueprint type is needed.",R2("2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"),None,
 ri="Subclass receivers (QFT, TwoLocal, ...) are found only if traced to BlueprintCircuit.")
add("Bit and Register base classes cannot be instantiated directly (bit.rs docs at 2.1.2). The note also claims Bit/Register subclasses can no longer be subclassed, but bit.rs still has `pyclass(subclass, ...)` on Qubit/Clbit/registers, so that part is unconfirmed and no subclass pattern is emitted.",
 "call",mem(["qiskit.circuit.Bit"],"__init__")+mem(["qiskit.circuit.Register"],"__init__"),
 "Use Qubit/Clbit or QuantumRegister/ClassicalRegister.",R2("2.0/add-bit-register-rust-979dd113aefb3563.yaml"),None,
 ri="Subclassing claim contradicted by pyclass(subclass) in bit.rs; not verified at runtime.")
add("ParameterExpression.sympify: raises MissingOptionalLibraryError without sympy (2.0) and returns a sympy (not symengine) expression (2.1). sympy/symengine are no longer installed with Qiskit.",
 "call",mem(["qiskit.circuit.ParameterExpression","qiskit.circuit.parameterexpression.ParameterExpression"],"sympify",True),
 "Install sympy; for symengine use `symengine.sympify(expr.sympify())`.",
 R2("2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml","2.0/qpy-missing-symengine-ee8265348c992ef3.yaml","2.1/no-sympy-19687d5ca814042c.yaml"),None)
add("ProductFormula/LieTrotter/SuzukiTrotter/QDrift: `atomic_evolution` must be `(circuit, pauli, time) -> None`; 1.2.4 LieTrotter also accepted `(pauli, time) -> QuantumCircuit`, 2.1.2 only the append form (signatures read). Keyword filter; a positional atomic_evolution is not located.",
 "call",mem(["qiskit.synthesis.ProductFormula","qiskit.synthesis.evolution.ProductFormula","qiskit.synthesis.evolution.product_formula.ProductFormula"],"__init__")
 +mem(["qiskit.synthesis.LieTrotter","qiskit.synthesis.evolution.LieTrotter","qiskit.synthesis.evolution.lie_trotter.LieTrotter"],"__init__")
 +mem(["qiskit.synthesis.SuzukiTrotter","qiskit.synthesis.evolution.SuzukiTrotter","qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter"],"__init__")
 +mem(["qiskit.synthesis.QDrift","qiskit.synthesis.evolution.QDrift","qiskit.synthesis.evolution.qdrift.QDrift"],"__init__"),
 "Before: `def evo(pauli, time): qc = QuantumCircuit(n); ...; return qc` -> After: `def evo(qc, pauli, time): ...` (append to qc).",
 R2("1.3/product-formula-improvements-1bc40650151cf107.yaml","2.0/fixes_13858-2dacfc0431c1a6ea.yaml"),None,filt={"keywords":["atomic_evolution"]})
add("QuantumVolume yields different circuits for the same seed since 1.3 (Rust generator imported from qiskit._accelerate.circuit_library at 2.1.2). Only calls passing a seed.",
 "call",mem(["qiskit.circuit.library.QuantumVolume","qiskit.circuit.library.quantum_volume.QuantumVolume"],"__init__"),
 "Seeded circuits are not reproducible; generate with Qiskit 1.2 `flatten=True`, `qpy.dump`, then load.",R2("1.3/add-qv-function-a8990e248d5e7e1a.yaml"),None,filt={"keywords":["seed"]})
add("Translation-stage plugins must now respect gate directionality; preset pass managers no longer add fix-up passes or populate the `pre_optimization` stage.",
 "subclass",ref("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"),
 "Append `GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)` to the plugin's PassManager (example in note).",
 R2("2.0/translation-direction-40059e267f77e178.yaml"),None,
 ri="Only translation-stage plugins are affected; the agent must check the stage.")
add("Environment changes: Python >= 3.9 (1.3); 64-bit platforms only (2.0); sympy and symengine no longer installed (symengine needed only to load QPY v10-12; sympy for sympify, Operator.draw/array_to_latex, SparsePauliOp.simplify with parameters, TemplateOptimization); python-dateutil no longer a dependency (2.1); tweedledum no longer used (2.0).",
 "environment",[],"Install sympy/symengine/python-dateutil explicitly if used directly; use 64-bit Python >= 3.9.",
 R2("1.3/py3.9-min-now-c9781484a0eb288e.yaml","2.0/64-bit-only-4132f330ec7804b3.yaml","2.1/no-sympy-19687d5ca814042c.yaml","2.1/no-dateutil-ca2ca5f5a75fbb22.yaml","2.0/qpy-missing-symengine-ee8265348c992ef3.yaml"),None)
for b in bcs:
    if b["Changed_object"]["type"]=="environment": b["Changed_object"].pop("targets")
json.dump({"breaking_changes":bcs},open(sys.argv[1],"w"),indent=1)
print(len(bcs))
