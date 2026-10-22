import json
bcs=[]
N="releasenotes/notes/"
def add(desc,ref,bt,typ,targets,adapt,flag=False,info="",filters=None,mods=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if mods: co["moduleName"]=mods
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bt,"Changed_object":co,"Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":info})
def T(*f): return [{"fqn":x,"member":None} for x in f]
def M(fqns,members,unc=False):
    return [{"fqn":f,"member":m,**({"uncertain":True} if unc else {})} for f in fqns for m in members]
def MU(fqns,members_unc,members_cert=()):
    out=[]
    for f in fqns:
        for m in members_unc: out.append({"fqn":f,"member":m,"uncertain":True})
        for m in members_cert: out.append({"fqn":f,"member":m})
    return out
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
DAG=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
TGT=["qiskit.transpiler.Target","qiskit.transpiler.target.Target"]
BV2=["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"]
INS=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"]
P="qiskit.transpiler.passes."

# 0 pulse
add("Qiskit 2.0 removed the whole Qiskit Pulse package (deprecated in 1.3): `qiskit.pulse`, the `qiskit.scheduler` package, `qiskit.compiler.schedule`/`sequence` (re-exported as `qiskit.schedule`/`qiskit.sequence`, modules compiler/scheduler.py and compiler/sequencer.py deleted) and pulse drawing (`qiskit.visualization.pulse_drawer`, `pulse_drawer_v2`, package `qiskit.visualization.pulse_v2`). Verified: qiskit/pulse, qiskit/scheduler and qiskit/visualization/pulse_v2 have no files at 2.5.2; `schedule`, `sequence`, `pulse_drawer` no longer bound in qiskit/__init__.py, qiskit/compiler/__init__.py, qiskit/visualization/__init__.py.",
 [N+"2.0/remove-pulse-eb43f66499092489.yaml [upgrade]","2.0/remove-schedule-sequence-a6249577da8d1c86.yaml [upgrade]","2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_misc]","1.3/deprecate-pulse-package-07a621be1db7fa30.yaml"],
 None,"reference",T("qiskit.pulse","qiskit.scheduler","qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_drawer_v2","qiskit.visualization.pulse_v2"),
 "No in-library replacement; the release notes state there is no proposed alternative (Pulse migration to Qiskit Dynamics is on hold). Remove the code or pin Qiskit<2.0 for it. Before: `from qiskit import pulse, schedule`. After: no equivalent in qiskit>=2.0.")
# 1 calibrations on circuit/dag
add("Qiskit 2.0 removed pulse calibration support from circuits and DAGs: `QuantumCircuit.calibrations`, `QuantumCircuit.add_calibration`, `QuantumCircuit.has_calibration_for`, `DAGCircuit.calibrations`, `DAGCircuit.has_calibration_for`, `DAGCircuit.add_calibration` and `DAGDependency.calibrations`. Verified: defs present in 1.3.1 qiskit/circuit/quantumcircuit.py and absent at 2.5.2.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_circuits]"],None,"reference",
 MU(QC+DAG+["qiskit.dagcircuit.DAGDependency","qiskit.dagcircuit.dagdependency.DAGDependency"],["calibrations","add_calibration","has_calibration_for"]),
 "No replacement: custom pulse-level gate calibrations are not supported in Qiskit 2.x. Before: `qc.add_calibration('x',[0],sched)`. After: remove; describe gate timing via a Target.")
# 2 target calibration
add("Qiskit 2.0 removed calibration support from `Target` and `InstructionProperties`: `Target.has_calibration`, `Target.get_calibration`, `Target.instruction_schedule_map`, `Target.update_from_instruction_schedule_map`, and the `InstructionProperties.calibration` property and constructor argument. Verified: defs in 1.3.1 qiskit/transpiler/target.py (lines 112-684), absent at 2.5.2.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"],None,"reference",
 MU(TGT,["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"])+MU(["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],["calibration"]),
 "No replacement (pulse removed). Before: `target.get_calibration('x',(0,))`. After: remove. For `InstructionProperties(duration=..., error=..., calibration=...)` drop the `calibration` argument.")
# 3 BackendV2 pulse methods
add("Qiskit 2.0 removed the pulse methods of `BackendV2`: `instruction_schedule_map`, `drive_channel`, `measure_channel`, `acquire_channel`, `control_channel` (and the `pulse_channels`/`calibrate_instructions` arguments of `GenericBackendV2`, absent at 2.5.2 generic_backend_v2.py). Verified: no `def drive_channel` etc. in qiskit/providers at 2.5.2.",
 [N+"2.0/remove-pulse-eb43f66499092489.yaml [upgrade_providers]",N+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],None,"reference",
 MU(BV2+["qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"]),
 "No replacement. Remove pulse-channel queries. For GenericBackendV2 stop passing `calibrate_instructions=` and `pulse_channels=`.")
# 4 pulse passes
add("Qiskit 2.0 removed pulse/calibration transpiler passes: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and the `rzx_templates` function (package qiskit/transpiler/passes/calibration and files echo_rzx_weyl_decomposition.py, normalize_rx_angle.py, alignments/pulse_gate_validation.py deleted; names no longer exported from passes/__init__.py).",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"],"class_removal","reference",
 T(*[P+n for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates","calibration","optimization.EchoRZXWeylDecomposition","optimization.NormalizeRXAngle","optimization.echo_rzx_weyl_decomposition","optimization.normalize_rx_angle","scheduling.ValidatePulseGates","scheduling.alignments.ValidatePulseGates","scheduling.alignments.pulse_gate_validation"]]),
 "No replacement (pulse removed). Remove the passes from pass managers.")
# 5 transpile args
add("Qiskit 2.0 removed the deprecated arguments `inst_map`, `backend_properties`, `instruction_durations` and `timing_constraints` from `transpile()` and `generate_preset_pass_manager()`; custom (non-standard) gates passed through `basis_gates` now raise `ValueError`. Also `backend` no longer accepts BackendV1. Verified by diffing both signatures (1.3.1 has all four, 2.5.2 none). Passing a removed keyword now raises TypeError. Not filtered with argFilters because the locator's `kw:` filter is not a one-of match.",
 [N+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 T("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile","qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),
 "Before: `transpile(qc, backend, instruction_durations=d, timing_constraints=tc, inst_map=im, backend_properties=bp)`. After: build a Target, e.g. `target = Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=d, timing_constraints=tc)` and call `transpile(qc, target=target)`; custom basis gates: `Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, custom_name_mapping={'my_x': XGate()})`.")
# 6 PassManagerConfig/from_configuration/common
add("Qiskit 2.0 removed `inst_map` and `backend_properties` from `PassManagerConfig.__init__`, `inst_map` and `backend_properties` from `Target.from_configuration`, `backend_properties` from `common.generate_routing_passmanager` and `generate_translation_passmanager`, and `inst_map` from `common.generate_scheduling`. Verified by signature diffs at both tags (PassManagerConfig, Target.from_configuration, generate_routing_passmanager). Note the `generate_routing_passmanager` parameter `seed_transpiler` default also changed (see separate BC). Positional callers are shifted: in PassManagerConfig `inst_map` sat at index 2, in `from_configuration` `inst_map`/`backend_properties` sat at indices 3 and 4.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [{"fqn":"qiskit.transpiler.PassManagerConfig","member":"__init__"},{"fqn":"qiskit.transpiler.passmanager_config.PassManagerConfig","member":"__init__"},{"fqn":"qiskit.transpiler.Target","member":"from_configuration"},{"fqn":"qiskit.transpiler.target.Target","member":"from_configuration"}]+[{"fqn":"qiskit.transpiler.preset_passmanagers.common."+n,"member":None} for n in ["generate_routing_passmanager","generate_translation_passmanager","generate_scheduling"]],
 "Drop the removed arguments and pass a `target` (built with Target.add_instruction / Target.from_configuration) instead; use keyword arguments for the rest. Before: `Target.from_configuration(gates, 2, cmap, inst_map, props)`. After: `Target.from_configuration(gates, 2, cmap)`; per-instruction errors/durations go through `Target.add_instruction`.",True,
 "generate_translation_passmanager and generate_scheduling signature changes were taken from the release note only; not opened at both tags.")
# 7 layout passes
add("Qiskit 2.0 removed backend-properties arguments from transpiler passes: `DenseLayout(backend_prop=)`, `VF2Layout(properties=)`, `VF2PostLayout(properties=, coupling_map=)`, `UnitarySynthesis(backend_props=)`. Verified in both tags' `__init__` signatures; VF2PostLayout is now `(target, seed, call_limit, time_limit, strict_direction, max_trials)`, so positional callers shift. DenseLayout is `(coupling_map, target)`.",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [{"fqn":f,"member":"__init__"} for f in [P+"DenseLayout",P+"VF2Layout",P+"VF2PostLayout",P+"UnitarySynthesis",P+"layout.DenseLayout",P+"layout.VF2Layout",P+"layout.VF2PostLayout",P+"synthesis.UnitarySynthesis"]],
 "Pass a `target` instead of properties. Before: `VF2PostLayout(target, coupling_map, properties, seed)`. After: `VF2PostLayout(target=target, seed=seed)`. `DenseLayout(cmap, backend_prop=bp)` -> `DenseLayout(cmap, target=target)`.")
# 8 target_to_backend_properties
add("`qiskit.transpiler.target.target_to_backend_properties` (a module-level function, described as a `Target` method in the notes) was removed with BackendProperties. Verified: used and defined at 1.3.1, absent at 2.5.2.",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler]"],"method_removal","reference",
 T("qiskit.transpiler.target.target_to_backend_properties"),"No replacement; use the Target directly (Target.add_instruction, InstructionProperties.error/duration).")
# 9 BackendV1
add("Qiskit 2.0 removed the BackendV1 model: `BackendV1`, the package `qiskit.providers.models` (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, GateProperties, Nduv, ...), `BackendV2Converter`, `convert_to_target` (module providers/backend_compat.py deleted), and exceptions `BackendPropertyError`/`BackendConfigurationError`. Verified: classes defined at 1.3.1 and absent at 2.5.2; qiskit/providers/models has no files at 2.5.2.",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"class_removal","reference",
 T("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.models","qiskit.providers.BackendV2Converter","qiskit.providers.backend_compat","qiskit.providers.convert_to_target","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError"),
 "Migrate to BackendV2 (https://quantum.cloud.ibm.com/docs/migration-guides/qiskit-backendv1-to-v2): `backend.configuration().n_qubits` -> `backend.num_qubits`; `.basis_gates` -> `backend.target.operation_names`; `.coupling_map` -> `backend.target.build_coupling_map()`; `BackendV2Converter(v1)` has no replacement (implement BackendV2 or build a Target).")
# 10 Provider
add("The abstract base classes `Provider` and `ProviderV1` (deprecated 1.1) were removed; module qiskit/providers/provider.py deleted.",
 [N+"2.0/remove_provider_abc-87b611c223311a40.yaml"],"class_removal","reference",
 T("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Remove `ProviderV1` from the base classes; keep a `backends()` method and add a `get_backend(self, name=None, **kwargs)` returning the single matching backend or raising QiskitBackendNotFoundError (example in the release note).")
# 11 fake v1
add("All BackendV1-based fake backends were removed from `qiskit.providers.fake_provider`: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (files fake_1q.py, fake_backend.py, fake_openpulse_*.py, fake_pulse_backend.py, fake_qasm_backend.py, packages backends_v1 and utils deleted). Verified via git diff --diff-filter=D.",
 [N+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml"],"class_removal","reference",
 T(*["qiskit.providers.fake_provider."+n for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","fake_1q","fake_backend","fake_openpulse_2q","fake_openpulse_3q","fake_pulse_backend","fake_qasm_backend","backends_v1","utils"]]),
 "Use `GenericBackendV2(num_qubits=5, coupling_map=...)` from `qiskit.providers.fake_provider` (note: no pulse/calibration arguments).")
# 12 qobj/assemble
add("`assemble` and the Qobj toolchain were removed: `qiskit.assemble`, `qiskit.compiler.assemble`, package `qiskit.assembler` (assemble_circuits, assemble_schedules, disassemble, RunConfig), package `qiskit.qobj` (QasmQobj, PulseQobj, QobjHeader, ... ), and `Instruction.assemble`. `MeasLevel`/`MeasReturnType` moved from `qiskit.qobj.utils` to `qiskit.result`. Verified: packages have no files at 2.5.2; `def assemble` absent at 2.5.2.",
 [N+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml",N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],None,"reference",
 T("qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler","qiskit.qobj")+MU(INS,["assemble"]),
 "Qobj is no longer needed: run circuits with BackendV2 / primitives. Parameter binding: `qc.assign_parameters(...)`. `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> `from qiskit.result import MeasLevel, MeasReturnType`.")
# 13 Result ctor
add("`Result.__init__` became keyword-only (`*` first, all args default None) and `qobj_id` is no longer a named argument (it lands in metadata as a generic kwarg). Verified at result.py 1.3.1 (positional backend_name, backend_version, qobj_id,...) vs 2.5.2 (`*,` ...).",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],"param_reordering","call",
 [{"fqn":"qiskit.result.Result","member":"__init__"},{"fqn":"qiskit.result.result.Result","member":"__init__"}],
 "Before: `Result('name','1.0','id',...)`. After: `Result(backend_name='name', backend_version='1.0', ...)` (keyword only).")
# 14 primitives v1
add("Primitive V1 implementations and unversioned aliases were removed: `Estimator`, `Sampler`, `BackendEstimator`, `BackendSampler` (modules estimator.py, sampler.py, backend_estimator.py, backend_sampler.py deleted) and `BaseEstimator`, `BaseSampler` aliases, plus utils `init_circuit`, `init_observable`, `final_measurement_mapping`. BaseEstimatorV1/BaseSamplerV1 remain. Verified at both tags.",
 [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],"class_removal","reference",
 T(*["qiskit.primitives."+n for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler","base.BaseEstimator","base.BaseSampler","utils.init_circuit","utils.init_observable","utils.final_measurement_mapping"]]),
 "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2; BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (V2 uses PUBs: `estimator.run([(circuit, observable)])`; results are PrimitiveResult, not EstimatorResult). init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout or mthree.")
# 15 condition
add("`Instruction.condition`, `Instruction.c_if`, `Instruction.condition_bits` and `InstructionSet.c_if` were removed (deprecated 1.3); `Instruction.duration`/`Instruction.unit` were removed too. Verified: `def c_if`/`condition_bits` absent at 2.5.2 in instruction.py/instructionset.py. `qc.x(0).c_if(...)` receivers are call results the locator cannot trace, hence the `?`.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"method_removal","reference",
 MU(INS+["qiskit.circuit.Gate","qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"],["c_if","condition_bits","condition","duration","unit"]),
 "Before: `qc.x(0).c_if(cr, 1)`. After: `with qc.if_test((cr, 1)): qc.x(0)`. Durations/units live in the backend Target (`InstructionProperties.duration`, seconds).")
# 16 Instruction ctor
add("`Instruction.__init__` lost the `duration` and `unit` parameters: 1.3.1 `(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None)`, 2.5.2 `(name, num_qubits, num_clbits, params, label=None)`. A positional `label` at index 6 now raises, and `label` moves to index 4.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/circuit/instruction.py"],"optional_param_removal","call",
 [{"fqn":f,"member":"__init__"} for f in INS],
 "Before: `Instruction('name',1,0,[],duration=10,unit='dt')`. After: `Instruction('name',1,0,[])`; keep `label` as a keyword.",True,"Gate.__init__ and subclasses with duration/unit were not checked individually.")
# 17 removed passes
add("Removed transpiler passes: StochasticSwap (and routing_method='stochastic'), CXCancellation, ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures, ConvertConditionsToIfOps. Verified: class definitions at 1.3.1 and absent at 2.5.2; files stochastic_swap.py, cx_cancellation.py, alap.py, asap.py, base_scheduler.py, dynamical_decoupling.py, align_measures.py, convert_conditions_to_if_ops.py deleted.",
 [N+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",N+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",N+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"class_removal","reference",
 T(*[P+n for n in ["StochasticSwap","CXCancellation","ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures","ConvertConditionsToIfOps","routing.StochasticSwap","routing.stochastic_swap","optimization.CXCancellation","optimization.cx_cancellation","scheduling.ASAPSchedule","scheduling.ALAPSchedule","scheduling.DynamicalDecoupling","scheduling.alap","scheduling.asap","scheduling.base_scheduler","scheduling.dynamical_decoupling","scheduling.AlignMeasures","scheduling.alignments.AlignMeasures","scheduling.alignments.align_measures","utils.ConvertConditionsToIfOps","utils.convert_conditions_to_if_ops"]]),
 "StochasticSwap -> SabreSwap (`transpile(..., routing_method='sabre')`); CXCancellation -> InverseCancellation([CXGate()]); ASAPSchedule/ALAPSchedule -> ASAPScheduleAnalysis/ALAPScheduleAnalysis + PadDelay; DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule; ConvertConditionsToIfOps -> use IfElseOp directly.")
# 18 PadDelay / DD
add("`PadDelay` and `PadDynamicalDecoupling` gained a `durations` parameter (BasePadding `(target=None, durations=None)`); the release note says one of `target`/`durations` is now required because instruction `duration` was removed. The signature change is confirmed; a raised error for neither argument was NOT found in base_padding.py by grep.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"optional_param_addition","call",
 [{"fqn":f,"member":"__init__"} for f in [P+"PadDelay",P+"PadDynamicalDecoupling",P+"scheduling.PadDelay",P+"scheduling.PadDynamicalDecoupling"]],
 "Before: `PadDelay()`. After: `PadDelay(target=backend.target)` or `PadDelay(durations=InstructionDurations(...))`.",True,"Exact failure mode when neither target nor durations is given was not confirmed from source.")
# 19 deprecate decorators
add("`qiskit.utils.deprecate_function` and `deprecate_arguments` were removed (deprecated 0.24); `deprecate_func`/`deprecate_arg` remain. Verified in qiskit/utils/deprecation.py and utils/__init__.py.",
 [N+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],"method_removal","reference",
 T("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "`@deprecate_function(...)` -> `@deprecate_func(...)`; `@deprecate_arguments(...)` -> `@deprecate_arg(...)`.")
# 20 QuantumCircuit internals
add("`QuantumCircuit.cast`, `cls_instances`, `cls_prefix`, `cbit_argument_conversion` and `qbit_argument_conversion` were removed (deprecated 1.2). Verified absent at 2.5.2.",
 [N+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"],"method_removal","reference",
 MU(QC,["cast","cls_instances","cls_prefix","cbit_argument_conversion","qbit_argument_conversion"]),"No replacement; internal helpers.")
# 21 add_control
add("The internal module `qiskit.circuit.add_control` and function `add_control` were removed (file deleted).",
 [N+"2.0/private-add_control-2367872c0f7136c4.yaml"],"method_removal","reference",T("qiskit.circuit.add_control"),
 "Before: `add_control(SomeGate(...), n)`. After: `SomeGate(...).control(n)`.")
# 22 Bit/register modules
add("Modules `qiskit.circuit.bit`, `register`, `quantumregister`, `classicalregister` were deleted when Bit/Register moved to Rust (not announced in the notes' upgrade sections; found by git diff --diff-filter=D). `Bit, Qubit, Clbit, AncillaQubit, QuantumRegister, AncillaRegister, ClassicalRegister, Register` are now exported from `qiskit.circuit`. Importing from the old submodules fails.",
 ["git diff --diff-filter=D 1.3.1 2.5.2 -- qiskit/circuit","qiskit/circuit/__init__.py at 2.5.2 (imports from qiskit._accelerate.circuit)",N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],"alias_removal","reference",
 T("qiskit.circuit.bit","qiskit.circuit.register","qiskit.circuit.quantumregister","qiskit.circuit.classicalregister"),
 "Before: `from qiskit.circuit.quantumregister import QuantumRegister, Qubit`. After: `from qiskit.circuit import QuantumRegister, Qubit`.")
# 23 mcrx
add("The module-level functions `mcrx`, `mcry`, `mcrz` of `qiskit.circuit.library.standard_gates` (module multi_control_rotation_gates.py) were removed; not mentioned in release notes. Verified: import at 1.3.1 standard_gates/__init__.py line 46; file deleted at 2.5.2. The methods `QuantumCircuit.mcrx/mcry/mcrz` remain.",
 ["git diff --diff-filter=D 1.3.1 2.5.2 -- qiskit/circuit/library/standard_gates"],"method_removal","reference",
 T("qiskit.circuit.library.standard_gates.mcrx","qiskit.circuit.library.standard_gates.mcry","qiskit.circuit.library.standard_gates.mcrz","qiskit.circuit.library.standard_gates.multi_control_rotation_gates"),
 "Use the circuit methods: `qc.mcrx(theta, controls, target)`.",True,"No upstream note gives the migration; QuantumCircuit.mcrx exists at 2.5.2 (quantumcircuit.py:5323) but its signature was not compared with the removed function.")
# 24 classicalfunction
add("`qiskit.circuit.classicalfunction` (ClassicalFunction, BooleanExpression, `classical_function` decorator, ClassicalElement) was removed; it depended on tweedledum. `PhaseOracle` no longer accepts `synthesizer`, and `expression` must be a string. Verified: package gone at 2.5.2; `synthesizer` absent in 2.5.2 phase_oracle.py. (A different `qiskit.synthesis.boolean.BooleanExpression` exists at 2.5.2.)",
 [N+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],"class_removal","reference",
 T("qiskit.circuit.classicalfunction","qiskit.circuit.library.phase_oracle.PhaseOracle"),
 "Use `PhaseOracleGate` / `BitFlipOracleGate` (qiskit.circuit.library). `PhaseOracle(expr)` with a str keeps working; drop `synthesizer=`.",True,"Reference on PhaseOracle also matches the still-valid string form; Stage 2 must check for `synthesizer` use.")
# 25 mitigation
add("`qiskit.result.mitigation` (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator, utils) was removed (deprecated 1.3). Verified: files deleted; names not exported from qiskit/result/__init__.py.",
 [N+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"],"class_removal","reference",
 T("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
 "No Qiskit alternative; use the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).")
# 26 DAGNode dag arg, sort_key
add("DAG changes in 2.0: the `dag` keyword argument of DAGNode/DAGOpNode/DAGInNode/DAGOutNode constructors was removed (1.3.1 rust signature `(op, qargs=None, cargs=None, *, dag=None)`, 2.5.2 `(op, qargs=None, cargs=None)`), `DAGNode.sort_key` was removed, `DAGCircuit.control_flow_op_nodes()` now always returns a list (previously None when empty), and the `propagate_condition` argument of `DAGCircuit.substitute_node`/`substitute_node_with_dag` is deprecated and ignored (still accepted with a warning).",
 [N+"2.0/removal_13022-13f237b337e3d5fb.yaml".replace("13f237b337e3d5fb","13f237b337e3d5fb"),N+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml",N+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"],None,"reference",
 MU(DAG,["control_flow_op_nodes"])+MU(["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode","qiskit.dagcircuit.dagnode.DAGNode"],["sort_key"]),
 "`DAGOpNode(op, qargs, cargs, dag=dag)` -> drop `dag=`. `node.sort_key` -> `str(node.wire)` for in/out nodes, else `','.join(f'{dag.find_bit(q).index:04d}' for q in chain(node.qargs, node.cargs))`. `if dag.control_flow_op_nodes() is None` -> `if not dag.control_flow_op_nodes()`. Drop `propagate_condition=`.",True,"The DAGNode `dag=` constructor keyword and `propagate_condition` keyword are not covered by these member patterns (a keyword argument is not a member); Stage 2 must grep for them. Rust source (dag_node.rs, dag_circuit.rs) was read for both facts.")
# 27 QPY
add("QPY changes: `qpy.dump` default `use_symengine` changed from True to False (interface.py both tags), `QPY_VERSION` 13 -> 17 and `QPY_COMPATIBILITY_VERSION` 10 -> 13 (qpy/common.py), so `dump(..., version=N)` with N < 13 is rejected; ScheduleBlock serialization was removed; `load` can raise MissingOptionalLibrary for symengine-based v10-12 payloads.",
 [N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",N+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml","qiskit/qpy/interface.py","qiskit/qpy/common.py"],"default_value_change","call",
 T("qiskit.qpy.dump","qiskit.qpy.interface.dump","qiskit.qpy.load","qiskit.qpy.interface.load"),
 "Pass `version=13` (or higher) to dump; install `symengine` (0.11/0.13) to load v10-12 payloads; ScheduleBlock payloads are not loadable.",True,"Whether to narrow with omits:use_symengine was not decided; behaviour change for callers that relied on the old default is not reliably detectable.")
# 28 control
add("Default-value / behaviour changes in circuit construction and visualization, confirmed in source: `QuantumCircuit.measure_active` creates register `meas` instead of `measure` (quantumcircuit.py 1.3.1:3945 vs 2.5.2:4607); circuit drawers' `idle_wires` default became \"auto\" (hides idle wires when the circuit has a layout; circuit_visualization.py `config.get('circuit_idle_wires','auto')`).",
 [N+"2.0/closes_12345-2356fd2d919e3f4a.yaml",N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],"default_value_change","call",
 T("qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer")+[{"fqn":f,"member":"measure_active"} for f in QC]+[{"fqn":f,"member":"draw"} for f in QC],
 "Pass `idle_wires=True` to keep drawing unused wires; look the register up as `meas` instead of `measure`.",True,"`draw` and `measure_active` are matched on every call; argFilters `omits:idle_wires` was not written because `QuantumCircuit.draw` and drawer variants were not each verified.")
# 29 gate.control annotated
add("`Gate.control`/`QuantumCircuit.control` `annotated` default changed to None (QuantumCircuit.control from False; Gate.control to None since 1.2) and many controlled gates no longer return AnnotatedOperation when annotated=True (2.2/2.3 notes). Result type behaviour change, not a signature break.",
 [N+"2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml",N+"2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml"],None,"call",
 [{"fqn":f,"member":"control","uncertain":True} for f in ["qiskit.circuit.Gate","qiskit.circuit.QuantumCircuit"]],
 "If you need an `AnnotatedOperation`, construct it explicitly: `AnnotatedOperation(gate, ControlModifier(n))`. Otherwise no change is needed.",True,"The exact list of affected gates is from the notes only; adaptation to keep annotated behaviour was not confirmed from tests.")
# 30 transpiler defaults
add("`generate_routing_passmanager` default `seed_transpiler` changed from None to -1 (common.py both tags). Also the default routing/translation plugin names became 'default' (alias of sabre/translator) and the `default` plugin stage name is reserved; translation plugins must respect gate directionality and the `pre_optimization` stage is no longer populated.",
 [N+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml",N+"2.0/default-routing-e63e1bf5a1a78891.yaml",N+"2.0/translation-direction-40059e267f77e178.yaml"],"default_value_change","call",
 T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
 "Pass `seed_transpiler=None` explicitly to restore the old behaviour. Custom translation stage plugins must append `GateDirection(coupling_map, target)`.",False,"",
 filters={"omits":[{"name":"seed_transpiler","position":5}]})
# 31 qs_decomposition
add("`qs_decomposition` defaults `opt_a1`/`opt_a2` changed from True to None (auto) in 2.2 (qsd.py both tags); `SolovayKitaev` defaults changed to depth=12, reps=5 (2.1 note; solovay_kitaev_synthesis.py shows `depth: int = 12`).",
 [N+"2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml",N+"2.1/sk-rust-cfd5b85115e7e858.yaml"],"default_value_change","call",
 T("qiskit.synthesis.qs_decomposition","qiskit.synthesis.unitary.qsd.qs_decomposition"),
 "Pass `opt_a1=True, opt_a2=True` explicitly to reproduce earlier behaviour.",False,"",
 filters=None)
# 32 SK serialization
add("Solovay-Kitaev basic-approximation files switched from .npy to a Rust (serde/bincode) format in 2.2, and again changed in 2.4: files saved by 2.3 or earlier are not loadable by 2.4+; legacy format loading is deprecated (2.3). `generate_basic_approximations` default depth also changed.",
 [N+"2.1/sk-rust-cfd5b85115e7e858.yaml",N+"2.3/deprecate-sk-legacy-format-7e2770aa302ce6d3.yaml",N+"2.4/upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml"],None,"reference",
 [{"fqn":"qiskit.synthesis.SolovayKitaevDecomposition","member":"load_basic_approximations"},{"fqn":"qiskit.synthesis.SolovayKitaevDecomposition","member":"save_basic_approximations"}]+T("qiskit.synthesis.generate_basic_approximations"),
 "Regenerate saved approximation files with Qiskit >= 2.4 via `SolovayKitaevDecomposition.save_basic_approximations`.",True,"Only release-note evidence; the format change itself is in Rust and was not diffed.")
# 33 ProductFormula atomic_evolution
add("`atomic_evolution` argument of ProductFormula/LieTrotter/SuzukiTrotter/QDrift now takes `(circuit, pauli, time)` and appends to the circuit rather than returning a circuit (1.3.0 and restated in 2.0). 1.3.1 already contains it, so this is outside the (1.3.1, 2.5.2] window; recorded for completeness and NOT made locatable.",
 [N+"1.3/product-formula-improvements-1bc40650151cf107.yaml",N+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml"],None,"environment",None,
 "Not applicable for 1.3.1 -> 2.5.2 clients already on 1.3.1.",True,"Release note 2.0/fixes_13858 repeats a 1.3 change; whether 1.3.1 implemented it was not verified.")
# 34 utils.multiprocessing
add("Module `qiskit.utils.multiprocessing` was deleted; `local_hardware_info`/`is_main_process` are now in `qiskit.utils.parallel` and still exported from `qiskit.utils`. Not in release notes; found by git diff --diff-filter=D.",
 ["git diff --diff-filter=D 1.3.1 2.5.2 -- qiskit/utils","qiskit/utils/__init__.py at 2.5.2"],"alias_removal","reference",T("qiskit.utils.multiprocessing"),
 "Before: `from qiskit.utils.multiprocessing import local_hardware_info`. After: `from qiskit.utils import local_hardware_info`.")
# 35 env
add("Environment requirements: Python >= 3.10 (3.9 dropped in 2.3), NumPy >= 2.0 (2.5), 64-bit platforms only (2.0), `symengine` and `sympy` no longer hard dependencies (2.0/2.1: `ParameterExpression.sympify`, `array_to_latex`, `Operator.draw` raise MissingOptionalLibrary without sympy), rustworkx minimum raised, `python-dateutil` no longer installed, glibc >= 2.28 for Linux wheels (2.4).",
 [N+"2.3/drop-python3.9-6aedf82b4aa9ad54.yaml",N+"2.5/bump-numpy-1d0810023b17c90c.yaml",N+"2.0/64-bit-only-4132f330ec7804b3.yaml",N+"2.1/no-sympy-19687d5ca814042c.yaml",N+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",N+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",N+"2.4/bump-manylinux-1e139c60ca73b7b4.yaml"],None,"environment",None,
 "Use Python >= 3.10 and NumPy >= 2.0; add `sympy`, `symengine` (for QPY v10-12) or `python-dateutil` to the client's own dependencies if used directly.")
# 36 behaviour dag/circuit refs (rust)
add("Rust-backed data model: DAGCircuit/QuantumCircuit now return copies of operations, nodes, UnitaryGate and ControlFlowOp objects; in-place mutation such as `dag_node.op.params[0] = x`, `qc.data[0].operation.params[0]=x`, `node.op = new_op` or `box_node.op.annotations.append(...)` is silently lost, and `Bit`/`Register` identity (`is`) comparisons are not reliable; `CircuitInstruction.params` of a UnitaryGate no longer contains the matrix; `ControlFlowOp` blocks no longer track `name`/`metadata`. Not statically locatable.",
 [N+"1.2/circuit-gates-rust-5c6ab6c58f7fd2c9.yaml",N+"1.3/dag-oxide-60b3d7219cb21703.yaml",N+"2.0/unitary-gate-rs-e51f0928d053accd.yaml",N+"2.3/control-flow-rs-639506776f571c86.yaml",N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],None,"environment",None,
 "Write mutations back: `qc.data[i] = qc.data[i].replace(operation=op)` or `dag.substitute_node(node, op)`; compare bits with `==`.",True,"Also: the note says Bit/Register cannot be subclassed, but bit.rs at 2.5.2 marks Bit, Register, Qubit, Clbit, QuantumRegister and ClassicalRegister as `#[pyclass(subclass)]`, so the subclassing claim could not be confirmed and no subclass pattern was written. Instantiating base `Bit`/`Register` is documented as unsupported (bit.rs doc comments).")
for b in bcs:
    for t in b["Changed_object"].get("targets",[]) or []:
        if t.get("member") is not None and "uncertain" not in t: t["uncertain"]=False
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
print(len(bcs))
