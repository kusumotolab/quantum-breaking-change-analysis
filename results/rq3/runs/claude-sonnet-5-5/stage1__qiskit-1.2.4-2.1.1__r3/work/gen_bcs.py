import json
d=json.load(open('api.json')); o,n=d['old'],d['new']
NOTE='releasenotes/notes/'
def T(fqn,member=None,unc=False):
    t={"fqn":fqn,"member":member}
    if member is not None: t["uncertain"]=bool(unc)
    return t
def offered(name):
    return sorted(f"{m}.{name}" for m in o if name in o[m] and name not in n.get(m,{}) and not any(s.startswith('_') for s in m.split('.')))
def refs(*names): return [T(x) for nm in names for x in offered(nm)]
def mods(*ms): return [T(m) for m in ms]
def cls_members(entries,members,unc_set=()):
    return [T(e,m,m in unc_set) for e in entries for m in members]
bcs=[]
def bc(desc,ref,typ,btype,targets,adapt,req=False,reqinfo="",filters=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":btype,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfoFlag":req,"RequireInfo":reqinfo})

# 0 assemble
bc("Qiskit 2.0.0 removed `assemble` and the whole `assembler` module (`qiskit.compiler.assemble`, `qiskit.assemble`, `qiskit.assembler.assemble_circuits`, `assemble_schedules`, `disassemble`, `RunConfig`, `qiskit.compiler.assembler`) and the `Instruction.assemble` method. Verified: modules/names exist at 1.2.4 and are absent at 2.1.1.",
 [NOTE+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml (upgrade_misc)",NOTE+"1.2/deprecate_assemble-67486b4d0a8d4f96.yaml"],"reference","method_removal",
 mods("qiskit.assembler","qiskit.compiler.assembler")+refs("assemble")+[T("qiskit.circuit.Instruction","assemble",True),T("qiskit.circuit.instruction.Instruction","assemble",True)],
 "Before: `job = backend.run(assemble(circuits, shots=1024))` -> After: pass circuits to `backend.run(circuits, shots=1024)` (BackendV2) or use the primitives (`BackendSamplerV2`). For parameter binding use `QuantumCircuit.assign_parameters`. No assembler replacement exists (note: 'transpilation and primitives pipeline handles quantum circuits directly').")
# 1 qobj
bc("Qiskit 2.0.0 removed the `qiskit.qobj` package (QasmQobj, PulseQobj and related classes). `MeasLevel`/`MeasReturnType` moved from `qiskit.qobj.utils` to `qiskit.result`. Verified: no `qiskit/qobj` files at 2.1.1.",
 [NOTE+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)"],"reference","class_removal",
 mods("qiskit.qobj"),
 "Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> After: `from qiskit.result import MeasLevel, MeasReturnType`. Other Qobj classes have no replacement; use BackendV2 + QPY/OpenQASM.")
# 2 BackendV1 etc
bc("Qiskit 2.0.0 removed the BackendV1 model: `BackendV1`, `qiskit.providers.models` (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, ...), `BackendV2Converter`, `convert_to_target`, `BackendPropertyError`, `BackendConfigurationError`, and `qiskit.providers.backend_compat`. BackendV1 inputs are also no longer accepted by `transpile`, `generate_preset_pass_manager`, `BackendSamplerV2`, `BackendEstimatorV2`, `plot_gate_map`, `plot_error_map`, `plot_circuit_layout`. Verified against source diff.",
 [NOTE+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",NOTE+"1.2/backendv1-d0d0642ed38fed3c.yaml"],"reference","class_removal",
 mods("qiskit.providers.models","qiskit.providers.backend_compat","qiskit.providers.fake_provider.utils.backend_converter")+refs("BackendV1","BackendV2Converter","convert_to_target","BackendPropertyError","BackendConfigurationError","BackendStatus"),
 "Before: `class MyBackend(BackendV1)` -> After: implement `BackendV2` (guide https://qisk.it/backendV1-to-V2) or build a `Target` directly; replace `backend.configuration()`/`properties()` use with `backend.target`, `backend.num_qubits`, `backend.name` (BackendV2).")
# 3 Provider
bc("Qiskit 2.0.0 removed the abstract base classes `Provider` and `ProviderV1` (module `qiskit.providers.provider`); `BasicProvider` no longer derives from `ProviderV1`. Verified in source: names absent from `qiskit.providers` at 2.1.1.",
 [NOTE+"2.0/remove_provider_abc-87b611c223311a40.yaml"],"reference","class_removal",
 mods("qiskit.providers.provider")+refs("Provider","ProviderV1"),
 "Before: `class MyProvider(ProviderV1): ...` -> After: drop the base class, and keep `backends()` and add a `get_backend(self, name=None, **kwargs)` method that filters `self.backends(name, **kwargs)` (example in the removal note).")
# 4 fake backends
bc("Qiskit 2.0.0 removed the BackendV1-based fake backends and bases from `qiskit.providers.fake_provider`: FakeBackend, FakeQasmBackend, FakePulseBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and the `backends_v1` / `fake_backend` / `fake_1q` / `fake_openpulse_*` modules.",
 [NOTE+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml"],"reference","class_removal",
 mods("qiskit.providers.fake_provider.backends_v1","qiskit.providers.fake_provider.fake_backend","qiskit.providers.fake_provider.fake_1q","qiskit.providers.fake_provider.fake_openpulse_2q","qiskit.providers.fake_provider.fake_openpulse_3q","qiskit.providers.fake_provider.fake_pulse_backend","qiskit.providers.fake_provider.fake_qasm_backend","qiskit.providers.fake_provider.utils.json_decoder")+refs("FakeBackend","FakeQasmBackend","FakePulseBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1"),
 "Before: `from qiskit.providers.fake_provider import Fake5QV1; backend = Fake5QV1()` -> After: `from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5)` (note says GenericBackendV2 replaced them in tests).")
# 5 pulse
bc("Qiskit 2.0.0 completely removed Qiskit Pulse: `qiskit.pulse`, pulse visualization (`qiskit.visualization.pulse_drawer`, `pulse_drawer_v2`, `qiskit.visualization.pulse_v2`), the `qiskit.scheduler` package, `qiskit.compiler.schedule`/`sequence`, `qiskit.schedule`/`qiskit.sequence`, and `ScheduleBlock` QPY serialization. Verified absent at 2.1.1.",
 [NOTE+"2.0/remove-pulse-eb43f66499092489.yaml",NOTE+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml",NOTE+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml",NOTE+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"reference","class_removal",
 mods("qiskit.pulse","qiskit.scheduler","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.visualization.pulse_v2")+refs("pulse_drawer","pulse_drawer_v2","schedule","sequence"),
 "No replacement in Qiskit 2.x: the release note states Pulse stays available only in Qiskit < 2.0 (migration to Qiskit Dynamics is on hold). Pin the pulse-using code to qiskit<2.0 or remove it.")
# 6 calibrations on circuit/dag
qc_e=["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.QuantumCircuit"]
dag_e=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
bc("Qiskit 2.0.0 removed `QuantumCircuit.calibrations`, `QuantumCircuit.add_calibration`, `QuantumCircuit.has_calibration_for`, `DAGCircuit.calibrations`, `DAGCircuit.has_calibration_for`, and `DAGDependency.calibrations` as part of Pulse removal.",
 [NOTE+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"reference","field_removal",
 cls_members(qc_e,["calibrations","add_calibration","has_calibration_for"],{"add_calibration","has_calibration_for"})+cls_members(dag_e,["calibrations","has_calibration_for","add_calibration"],{"has_calibration_for","add_calibration"})+cls_members(["qiskit.dagcircuit.DAGDependency","qiskit.dagcircuit.dagdependency.DAGDependency"],["calibrations"]),
 "No replacement; custom pulse calibrations are unsupported in 2.x. Remove the calls (circuits keep working without them).")
# 7 transpiler pulse passes
bc("Qiskit 2.0.0 removed pulse/calibration transpiler passes: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and the `rzx_templates()` function (modules `qiskit.transpiler.passes.calibration`, `optimization.echo_rzx_weyl_decomposition`, `optimization.normalize_rx_angle`, `scheduling.alignments.pulse_gate_validation`).",
 [NOTE+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)"],"reference","class_removal",
 mods("qiskit.transpiler.passes.calibration","qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition","qiskit.transpiler.passes.optimization.normalize_rx_angle","qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation")+refs("PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates"),
 "No replacement; remove the passes from pass managers.")
# 8 Target calibration API
tgt_e=["qiskit.transpiler.Target","qiskit.transpiler.target.Target"]
bc("Qiskit 2.0.0 removed calibration support from `Target`: methods `has_calibration`, `get_calibration`, `instruction_schedule_map`, `update_from_instruction_schedule_map`, and the `calibration` argument/property of `InstructionProperties`. Verified in `qiskit/transpiler/target.py` diff.",
 [NOTE+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)"],"reference","method_removal",
 cls_members(tgt_e,["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"],{"has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"})+cls_members(["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],["calibration"]),
 "Before: `InstructionProperties(duration=d, error=e, calibration=sched)` -> After: `InstructionProperties(duration=d, error=e)`; drop `target.instruction_schedule_map()` use.")
bc("Qiskit 2.0.0 removed the `calibration` constructor argument of `InstructionProperties`.",
 [NOTE+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"call","optional_param_removal",
 [T(e,"__init__") for e in ["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"]],
 "Before: `InstructionProperties(0.1, 0.01, sched)` / `calibration=sched` -> After: `InstructionProperties(duration=0.1, error=0.01)`.")
# 9 BackendV2 channels
bv2=["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2","qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"]
bc("Qiskit 2.0.0 removed `BackendV2.instruction_schedule_map`, `drive_channel`, `measure_channel`, `acquire_channel`, `control_channel` (and the matching GenericBackendV2 channel methods).",
 [NOTE+"2.0/remove-pulse-eb43f66499092489.yaml (upgrade_providers)",NOTE+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],"reference","method_removal",
 cls_members(bv2,["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"],{"instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"}),
 "No replacement (pulse removed). Delete channel/instruction_schedule_map access.")
bc("Qiskit 2.0.0 removed the `calibrate_instructions` and `pulse_channels` arguments of `GenericBackendV2.__init__` (and added `dt`). Old: (num_qubits, basis_gates, *, coupling_map, control_flow, calibrate_instructions, dtm, seed, pulse_channels, noise_info); new: (..., dtm, dt, seed, noise_info).",
 [NOTE+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],"call","optional_param_removal",
 [T(e,"__init__") for e in bv2[2:]],
 "Before: `GenericBackendV2(5, calibrate_instructions=True, pulse_channels=False)` -> After: `GenericBackendV2(5)`.")
# 10 inst_map
trans=["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"]
gpm=["qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]
fc=[T(e,"from_configuration") for e in tgt_e]
bc("Qiskit 2.0.0 removed the `inst_map` argument from `transpile`, `generate_preset_pass_manager`, `Target.from_configuration`, `PassManagerConfig.__init__` and `generate_scheduling`. Verified by signature diff at both tags.",
 [NOTE+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)"],"call","optional_param_removal",
 [T(x) for x in trans+gpm+["qiskit.transpiler.preset_passmanagers.common.generate_scheduling"]]+[T(e,"from_configuration") for e in tgt_e]+[T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__")],
 "Before: `transpile(qc, backend, inst_map=im)` -> After: `transpile(qc, backend)`; remove `inst_map` entirely (custom calibrations unsupported).")
# 11 backend_properties
bc("Qiskit 2.0.0 removed the `backend_properties` argument from `transpile`, `PassManagerConfig`, `generate_preset_pass_manager`, `generate_routing_passmanager`, `generate_translation_passmanager` and `Target.from_configuration`; and `backend_prop` from `DenseLayout`, `properties` from `VF2Layout`, `properties`/`coupling_map` from `VF2PostLayout`, `backend_props` from `UnitarySynthesis` (and `generate_translation_passmanager`'s `backend_props`). Verified by signature diff.",
 [NOTE+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"call","optional_param_removal",
 [T(x) for x in trans+gpm+["qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"]]+[T(e,"from_configuration") for e in tgt_e]
 +[T(x,"__init__") for x in ["qiskit.transpiler.PassManagerConfig","qiskit.transpiler.passmanager_config.PassManagerConfig","qiskit.transpiler.passes.DenseLayout","qiskit.transpiler.passes.layout.dense_layout.DenseLayout","qiskit.transpiler.passes.VF2Layout","qiskit.transpiler.passes.layout.vf2_layout.VF2Layout","qiskit.transpiler.passes.VF2PostLayout","qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout","qiskit.transpiler.passes.UnitarySynthesis","qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis"]],
 "Put gate errors/durations into a `Target` (`Target.add_instruction(...)`, or `Target.from_configuration(...)`) and pass `target=` instead. Before: `VF2Layout(cmap, properties=props)` -> After: `VF2Layout(coupling_map=cmap, target=target)`; `DenseLayout(cmap, backend_prop=bp)` -> `DenseLayout(cmap, target=target)`. Positional arguments shift for VF2PostLayout (`coupling_map`, `properties` removed).")
bc("Qiskit 2.0.0 removed `target_to_backend_properties` (function and `Target`-module export).",
 [NOTE+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_transpiler)"],"reference","method_removal",
 [T("qiskit.transpiler.target.target_to_backend_properties"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.target_to_backend_properties")],
 "No replacement; use the `Target` directly (`target[op][qargs].error/duration`).")
# 13 transpile args
bc("Qiskit 2.0.0 removed the `instruction_durations` and `timing_constraints` arguments of `transpile` and `generate_preset_pass_manager`; custom basis gates in `basis_gates` now raise ValueError. Verified in signatures.",
 [NOTE+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",NOTE+"1.3/deprecate-custom-basis-gates-transpile-e4b5893377f23acb.yaml"],"call","optional_param_removal",
 [T(x) for x in trans+gpm],
 "Before: `transpile(qc, basis_gates=bg, instruction_durations=idur, timing_constraints=tc)` -> After: `target = Target.from_configuration(basis_gates=bg, num_qubits=n, coupling_map=cm, instruction_durations=idur, timing_constraints=tc, custom_name_mapping={...}); transpile(qc, target=target)`.")
# 14 transpile default level
bc("The default `optimization_level` of `transpile` changed from 1 to 2 (config default 1 -> 2 in `qiskit/compiler/transpiler.py`), introduced in 1.3.0. Calls relying on the default get different results.",
 [NOTE+"1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml"],"call","default_value_change",
 [T(x) for x in trans],
 "To keep old behavior: `transpile(qc, ..., optimization_level=1)`.",
 filters={"omits":[{"name":"optimization_level","position":16}]})
# 15 qubits_initially_zero
bc("`transpile`/`generate_preset_pass_manager` now assume qubits start in |0> (new `qubits_initially_zero=True` argument), allowing optimizations that change circuit semantics for non-zero initial states (1.3.0).",
 [NOTE+"1.3/ (note: qubits_initially_zero, see 'transpile now assumes')"],"call","optional_param_addition",
 [T(x) for x in trans+gpm],
 "To avoid the assumption: `transpile(qc, ..., qubits_initially_zero=False)`.",
 req=True,reqinfo="Exact reno file for this note was not pinned down; presence of `qubits_initially_zero` confirmed in the new transpile/generate_preset_pass_manager signatures.")
# 16 primitives V1
bc("Qiskit 2.0.0 removed the V1 primitives and aliases: `Estimator`, `Sampler`, `BackendEstimator`, `BackendSampler`, `BaseEstimator`, `BaseSampler` (V1 aliases), result classes (`EstimatorResult`, `SamplerResult`) and `qiskit.primitives.utils` helpers `init_circuit`, `init_observable`, `final_measurement_mapping`; modules `primitives.estimator`, `sampler`, `backend_estimator`, `backend_sampler`, `base.base_primitive`, `base.estimator_result`, `base.sampler_result`, `base.validation`.",
 [NOTE+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml",NOTE+"1.2/deprecate-primitives-v1.yaml"],"reference","class_removal",
 mods("qiskit.primitives.estimator","qiskit.primitives.sampler","qiskit.primitives.backend_estimator","qiskit.primitives.backend_sampler","qiskit.primitives.base.base_primitive","qiskit.primitives.base.base_result","qiskit.primitives.base.estimator_result","qiskit.primitives.base.sampler_result","qiskit.primitives.base.validation")+refs("Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","EstimatorResult","SamplerResult","init_circuit","init_observable","final_measurement_mapping"),
 "Before: `Estimator()` -> After: `StatevectorEstimator()`; `Sampler()` -> `StatevectorSampler()`; `BackendEstimator(b)` -> `BackendEstimatorV2(backend=b)`; `BackendSampler(b)` -> `BackendSamplerV2(backend=b)`; `BaseEstimator` -> `BaseEstimatorV2`; `BaseSampler` -> `BaseSamplerV2`. V2 `run` takes PUBs and returns PrimitiveResult (different shape).",
 req=False)
# 17 mitigation
bc("Qiskit 2.0.0 removed the `qiskit.result.mitigation` module: `LocalReadoutMitigator`, `CorrelatedReadoutMitigator`, `BaseReadoutMitigator` and utilities.",
 [NOTE+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"],"reference","class_removal",
 mods("qiskit.result.mitigation")+refs("LocalReadoutMitigator","CorrelatedReadoutMitigator","BaseReadoutMitigator"),
 "No alternative in Qiskit; the note points to the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).")
# 18 Result
bc("`Result.__init__` no longer accepts positional arguments (all keyword-only and optional) and `qobj_id` is dropped from internals (stored only as generic kwarg metadata). Old: (backend_name, backend_version, qobj_id, job_id, success, results, ...); new: keyword-only.",
 [NOTE+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)"],"call","required_param_removal",
 [T(x,"__init__") for x in ["qiskit.result.Result","qiskit.result.result.Result"]],
 "Before: `Result('name','1.0','id',job_id,True,results)` -> After: `Result(backend_name='name', backend_version='1.0', job_id=job_id, success=True, results=results)`.")
# 19 basic simulator
bs=["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"]
bc("Qiskit 2.0.0 removed `BasicSimulator.configuration()` and `BasicSimulator.run_experiment()`; `BasicProvider.backends` no longer accepts `**kwargs`; BasicSimulator no longer simulates classical control flow (c_if).",
 [NOTE+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"],"reference","method_removal",
 cls_members(bs,["configuration","run_experiment"],{"run_experiment"}),
 "Before: `backend.configuration().n_qubits` -> After: `backend.num_qubits` (or `backend.target`); `backend_name` -> `backend.name`; see note's BackendV1->V2 attribute table.")
# 20 Instruction duration/unit ctor
ins_e=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"]
gate_e=["qiskit.circuit.Gate","qiskit.circuit.gate.Gate"]
cg_e=["qiskit.circuit.ControlledGate","qiskit.circuit.controlledgate.ControlledGate"]
bc("Qiskit 2.0.0 removed the `duration` and `unit` arguments of `Instruction.__init__`, `Gate.__init__` and `ControlledGate.__init__` (they are positional parameters: Instruction(name,num_qubits,num_clbits,params,duration,unit,label) -> (...,params,label)). Positional callers shift: `label` moves earlier.",
 [NOTE+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"call","optional_param_removal",
 [T(e,"__init__") for e in ins_e+gate_e+cg_e],
 "Before: `Gate('g',1,[],None,dur,'s')` -> After: `Gate('g',1,[], label=None)`; set durations in the `Target` (`InstructionProperties.duration`, seconds).")
# standard gates: duration kw-only
sg=sorted({(m,k.split('.')[0]) for m,names in o.items() if m.startswith('qiskit.circuit.library.standard_gates') for k,v in names.items() if k.endswith('.__init__') and 'kw:duration' in v})
sgt=[]
for m,c in sg:
    for e in {f"{m}.{c}",f"qiskit.circuit.library.{c}",f"qiskit.circuit.library.standard_gates.{c}"}: sgt.append(T(e,"__init__"))
for m,c in [("qiskit.circuit.measure","Measure"),("qiskit.circuit.reset","Reset")]:
    for e in [f"{m}.{c}",f"qiskit.circuit.{c}"]: sgt.append(T(e,"__init__"))
bc("Qiskit 2.0.0 removed the keyword-only `duration` argument of all standard-gate constructors (XGate, RZGate, CXGate, ... , Measure, Reset). Verified from signature diff: `kw:duration=None` present at 1.2.4, absent at 2.1.1.",
 [NOTE+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"call","optional_param_removal",sgt,
 "Before: `XGate(duration=100)` -> After: `XGate()`; define durations in a `Target`.",
 filters={"keywords":["duration"]})
bc("Qiskit 2.0.0 removed the keyword-only `unit` argument of all standard-gate constructors (XGate, RZGate, CXGate, ..., Measure, Reset). Verified from signature diff (`kw:unit='dt'` removed).",
 [NOTE+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"call","optional_param_removal",sgt,
 "Before: `XGate(duration=100, unit='dt')` -> After: `XGate()`.",
 filters={"keywords":["unit"]})
# 22 attributes
bc("Qiskit 2.0.0 removed the `duration` and `unit` attributes of `Instruction`/`Gate` (deprecated 1.3.0). (`QuantumCircuit.duration`/`unit` were NOT removed; their removal was postponed to 3.0.)",
 [NOTE+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",NOTE+"2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml"],"reference","field_removal",
 cls_members(ins_e+gate_e,["duration","unit"]),
 "Before: `gate.duration` -> After: `target['x'][(0,)].duration` (seconds) from the backend `Target`; `QuantumCircuit.estimate_duration(target)` for circuits.")
bc("Qiskit 2.0.0 removed `Instruction.condition`, `Instruction.condition_bits`, `Instruction.c_if`, `InstructionSet.c_if` and the `c_if` of `Delay`, `Barrier`, `Store`, `IfElseOp`, `SwitchCaseOp`, `WhileLoopOp` (deprecated 1.3.0); `BasicSimulator` loses classical control via c_if.",
 [NOTE+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",NOTE+"1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml"],"reference","method_removal",
 cls_members(ins_e+gate_e+["qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"],["c_if","condition_bits"],{"c_if","condition_bits"})+cls_members(ins_e+gate_e,["condition"]),
 "Before: `qc.x(0).c_if(creg, 1)` -> After: `with qc.if_test((creg, 1)): qc.x(0)` (IfElseOp).")
bc("Qiskit 2.0.0 removed the `ConvertConditionsToIfOps` transpiler pass and the `propagate_condition` argument of `DAGCircuit.substitute_node_with_dag` and `DAGCircuit.substitute_node`.",
 [NOTE+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"reference","method_removal",
 mods("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops")+refs("ConvertConditionsToIfOps")+cls_members(dag_e,["substitute_node_with_dag","substitute_node"]),
 "Remove the pass; use IfElseOp directly. Before: `dag.substitute_node(node, op, propagate_condition=False)` -> After: `dag.substitute_node(node, op)`.",
 req=True,reqinfo="The member targets also match calls to substitute_node(_with_dag) that do not pass propagate_condition; no argFilter used because the keyword may be passed positionally (position unverified).")
# 25 QC internals
bc("Qiskit 2.0.0 removed `QuantumCircuit.cast`, `cbit_argument_conversion`, `cls_instances`, `cls_prefix`, `qbit_argument_conversion` (internal helpers, deprecated 1.2).",
 [NOTE+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml",NOTE+"1.2/deprecate-circuit-internal-helpers-ee65fbac455de47c.yaml"],"reference","method_removal",
 cls_members(qc_e,["cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion"],{"cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion"}),
 "No replacement is provided by upstream.")
# 26 add_control
bc("Qiskit 2.0.0 removed the internal `qiskit.circuit.add_control` module / `add_control` function.",
 [NOTE+"2.0/private-add_control-2367872c0f7136c4.yaml"],"reference","method_removal",
 mods("qiskit.circuit.add_control"),
 "Before: `add_control(SomeGate(...), n)` -> After: `SomeGate(...).control(n)`.")
# 27 modules bit/register
bc("In Qiskit 2.0.0 the Python modules `qiskit.circuit.bit`, `qiskit.circuit.register`, `qiskit.circuit.classicalregister`, `qiskit.circuit.quantumregister` were removed (Bit/Register moved to Rust). Names remain importable from `qiskit.circuit`. Verified: these files absent at 2.1.1.",
 [NOTE+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],"import","alias_removal",
 mods("qiskit.circuit.bit","qiskit.circuit.register","qiskit.circuit.classicalregister","qiskit.circuit.quantumregister"),
 "Before: `from qiskit.circuit.quantumregister import QuantumRegister, Qubit` -> After: `from qiskit.circuit import QuantumRegister, Qubit` (also ClassicalRegister, Clbit, Bit, Register).",
 req=True,reqinfo="Names re-exported from `qiskit.circuit` were confirmed in docs (`qiskit/circuit/__init__.py` lists Bit, Register, QuantumRegister, ClassicalRegister); not individually imported-checked at runtime.")
bc("Qiskit 2.0.0: `Bit` and `Register` (and subclasses) can no longer be subclassed, and `Bit`/`Register` can no longer be instantiated directly; `is` comparisons are no longer guaranteed.",
 [NOTE+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],"subclass","base_class_removal",
 [T(x) for x in ["qiskit.circuit.Bit","qiskit.circuit.Register","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister","qiskit.circuit.AncillaRegister"]],
 "Replace subclassing with composition or use the built-in Qubit/Clbit/QuantumRegister; compare with `==` instead of `is`.",
 req=True,reqinfo="Upstream gives no concrete migration for subclassers; fix depends on what the client's subclass added.")
bc("Qiskit 2.0.0: direct instantiation of base `Bit` and `Register` is no longer possible.",
 [NOTE+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],"call","null" if False else None,
 [T(x,"__init__") for x in ["qiskit.circuit.Bit","qiskit.circuit.Register"]],
 "Use `Qubit()`/`Clbit()` or `QuantumRegister(n)`/`ClassicalRegister(n)` instead.")
# 29 DAGNode
dn=["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode","qiskit.dagcircuit.dagnode.DAGNode","qiskit.dagcircuit.dagnode.DAGOpNode","qiskit.dagcircuit.dagnode.DAGInNode","qiskit.dagcircuit.dagnode.DAGOutNode"]
bc("Qiskit 2.0.0 removed the unused `dag` argument of `DAGNode`, `DAGOpNode`, `DAGInNode`, `DAGOutNode` constructors (deprecated 1.4).",
 [NOTE+"2.0/removal_13022-13f237b337e3d5fb.yaml"],"call","optional_param_removal",
 [T(x,"__init__") for x in dn],
 "Before: `DAGOpNode(op, qargs, cargs, dag=dag)` -> After: `DAGOpNode(op, qargs, cargs)`.")
bc("Qiskit 2.0.0 removed `DAGNode.sort_key` (deprecated 1.4).",
 [NOTE+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml"],"reference","field_removal",
 [T(x,"sort_key",True) for x in dn],
 "Reproduce if needed: `str(node.wire)` for DAGInNode/DAGOutNode else `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))`.")
bc("`DAGCircuit.control_flow_op_nodes()` now always returns a list (empty list instead of None) in 2.0.0.",
 [NOTE+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"],"call",None,
 [T(x,"control_flow_op_nodes") for x in dag_e],
 "Before: `if nodes is None:` -> After: `if not nodes:` (works in 1.x and 2.x).")
# 32 passes removed
bc("Qiskit 2.0.0 removed the legacy scheduling passes `ASAPSchedule`, `ALAPSchedule`, `DynamicalDecoupling`, `AlignMeasures` and `CXCancellation` (modules `scheduling.asap`, `alap`, `dynamical_decoupling`, `base_scheduler`, `alignments.align_measures`, `optimization.cx_cancellation`).",
 [NOTE+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",NOTE+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",NOTE+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"reference","class_removal",
 mods("qiskit.transpiler.passes.scheduling.asap","qiskit.transpiler.passes.scheduling.alap","qiskit.transpiler.passes.scheduling.dynamical_decoupling","qiskit.transpiler.passes.scheduling.base_scheduler","qiskit.transpiler.passes.scheduling.alignments.align_measures","qiskit.transpiler.passes.optimization.cx_cancellation")+refs("ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures","CXCancellation"),
 "ASAPSchedule -> ASAPScheduleAnalysis (+ PadDelay), ALAPSchedule -> ALAPScheduleAnalysis (+ PadDelay), DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule, CXCancellation() -> InverseCancellation([CXGate()]).")
bc("Qiskit 2.0.0 removed `StochasticSwap` and the built-in routing plugin `\"stochastic\"` (`routing_method='stochastic'`, `StochasticSwapPassManager`).",
 [NOTE+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",NOTE+"1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml"],"reference","class_removal",
 mods("qiskit.transpiler.passes.routing.stochastic_swap")+refs("StochasticSwap","StochasticSwapPassManager"),
 "Before: `transpile(qc, routing_method='stochastic')` -> After: `routing_method='sabre'`; `StochasticSwap(cmap)` -> `SabreSwap(cmap)`. The string `'stochastic'` is a plugin name and is not found by this locator; scan `routing_method=` literals manually.",
 req=True,reqinfo="Locator cannot match the string literal routing_method='stochastic'; clients must be scanned for it separately.")
# 34 pad
bc("`PadDelay` and `PadDynamicalDecoupling` now need either `target` or `durations` at construction (instruction `duration` attribute was removed); `PadDelay`/`BasePadding` gained a `durations` argument.",
 [NOTE+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"call",None,
 [T(x,"__init__") for x in ["qiskit.transpiler.passes.PadDelay","qiskit.transpiler.passes.scheduling.PadDelay","qiskit.transpiler.passes.scheduling.padding.PadDelay","qiskit.transpiler.passes.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling"]],
 "Before: `PadDelay()` -> After: `PadDelay(target=backend.target)` or `PadDelay(durations=InstructionDurations(...))`.")
# 35 SolovayKitaev
sk=["qiskit.transpiler.passes.SolovayKitaev","qiskit.transpiler.passes.synthesis.SolovayKitaev","qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev"]
bc("The default `recursion_degree` of `SolovayKitaev` changed from 3 to 5 (and a `depth=12` / basis_gates keyword-only options were added) in 2.1.0. Calls relying on the default produce different decompositions.",
 [NOTE+"2.1/sk-rust-cfd5b85115e7e858.yaml"],"call","default_value_change",
 [T(x,"__init__") for x in sk],
 "To keep the old behaviour pass `SolovayKitaev(recursion_degree=3)`.",
 filters={"omits":[{"name":"recursion_degree","position":0}]})
# 36 classical function / PhaseOracle
bc("Qiskit 2.0.0 removed the `qiskit.circuit.classicalfunction` module (`classical_function`, `ClassicalFunction`, `BooleanExpression`, `ClassicalElement`), which depended on tweedledum.",
 [NOTE+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",NOTE+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],"reference","class_removal",
 mods("qiskit.circuit.classicalfunction"),
 "Use `PhaseOracleGate` or `BitFlipOracleGate` (exist at 2.1.1) to build circuits from boolean expressions.")
bc("`PhaseOracle.__init__` dropped the `synthesizer` parameter and `expression` must now be a string (2.0.0). Old: (expression, synthesizer=None, var_order=None); new: (expression, var_order=None).",
 [NOTE+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],"call","optional_param_removal",
 [T(x,"__init__") for x in ["qiskit.circuit.library.PhaseOracle","qiskit.circuit.library.phase_oracle.PhaseOracle"]],
 "Before: `PhaseOracle(expr, synthesizer=s)` -> After: `PhaseOracle(expr)`; positional second argument now binds to `var_order`.")
# 38 product formula
pf_e=[f"qiskit.synthesis.{c}" for c in ["ProductFormula","LieTrotter","SuzukiTrotter","QDrift"]]
bc("The `atomic_evolution` callable of `ProductFormula` and subclasses (LieTrotter, SuzukiTrotter, QDrift) has a new signature in 2.0.0: it now receives an existing circuit plus the Pauli and time and must append the evolution to it, instead of returning a circuit. LieTrotter/SuzukiTrotter no longer wrap each term in a gate definition (`wrap=True` to restore).",
 [NOTE+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml",NOTE+"1.3/product-formula-improvements-1bc40650151cf107.yaml"],"call",None,
 [T(x,"__init__") for x in pf_e],
 "Before: `def evo(pauli, time): ...; return circuit` -> After: `def evo(circuit, pauli, time): ...  # append in place`; add `wrap=True` or remove one `decompose()` if decomposition depth mattered.")
# 39 qpy
qd=["qiskit.qpy.dump","qiskit.qpy.interface.dump"]
bc("`qpy.dump` default `use_symengine` changed from True to False (2.1.0, since Qiskit no longer uses symengine). Old: (programs, file_obj, metadata_serializer=None, use_symengine=True, version=QPY_VERSION); new: use_symengine=False, plus new `annotation_factories`.",
 [NOTE+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"],"call","default_value_change",
 [T(x) for x in qd],
 "To keep old behaviour pass `use_symengine=True` (needs symengine installed).",
 filters={"omits":[{"name":"use_symengine","position":3}]},req=True,reqinfo="Exact semantics of the flag in 2.1 not read from the note text beyond the signature change.")
bc("`qpy.dump` default format `version` moved from QPY_VERSION 12 to 15 (`common.QPY_VERSION` 12 -> 15; compatibility 10 -> 13), so default payloads are unreadable by older Qiskit releases.",
 [NOTE+"1.3/add-qpy-v13-3b22ae33045af6c1.yaml","qiskit/qpy/common.py at both tags"],"call","default_value_change",
 [T(x) for x in qd],
 "To emit loadable-by-old payloads pass `version=<older>` to `qpy.dump` (see qpy_compatibility docs).",
 filters={"omits":[{"name":"version","position":4}]})
# 41 QuantumVolume
bc("`QuantumVolume` circuits are generated by a new Rust RNG (1.3.0): the same seed gives different unitaries and permutations than 1.2.x.",
 [NOTE+"1.3/add-qv-function-a8990e248d5e7e1a.yaml"],"call",None,
 [T(x,"__init__") for x in ["qiskit.circuit.library.QuantumVolume","qiskit.circuit.library.quantum_volume.QuantumVolume"]],
 "No in-API way to reproduce; to reproduce old circuits generate with Qiskit 1.2 (`flatten=True`), export with `qpy.dump` and load.")
bc("`QuantumCircuit.measure_active` now creates a classical register named `meas` instead of `measure` (2.0.0). Verified at both tags.",
 [NOTE+"2.0/closes_12345-2356fd2d919e3f4a.yaml"],"call",None,
 [T(x,"measure_active") for x in qc_e],
 "Update any code or expected output depending on the register name `measure` -> `meas`.")
bc("The `idle_wires` default of circuit drawers became `\"auto\"` (hides idle wires when the circuit has a layout) in 2.0.0 (config default `circuit_idle_wires` True -> \"auto\").",
 [NOTE+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],"call","default_value_change",
 [T(x) for x in ["qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer","qiskit.visualization.circuit_visualization.circuit_drawer"]],
 "To keep showing idle wires: `circuit_drawer(qc, idle_wires=True)`.",
 filters={"omits":[{"name":"idle_wires","position":10}]})
bc("Same `idle_wires=\"auto\"` default change for `QuantumCircuit.draw` (2.0.0).",
 [NOTE+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],"call","default_value_change",
 [T(x,"draw",True) for x in qc_e],
 "To keep showing idle wires: `qc.draw(idle_wires=True)`.",
 filters={"omits":[{"name":"idle_wires","position":9}]})
bc("`BlueprintCircuit.copy_empty_like` now returns a plain `QuantumCircuit` instead of a `BlueprintCircuit` (2.0.0); `copy` still returns a BlueprintCircuit.",
 [NOTE+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml","https://github.com/Qiskit/qiskit/issues/13535"],"call",None,
 [T(x,"copy_empty_like",True) for x in ["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"]],
 "If the result needs blueprint behaviour, use `.copy()` instead of `.copy_empty_like()`.")
# 46 pm run
pmr=["qiskit.transpiler.PassManager","qiskit.transpiler.StagedPassManager","qiskit.passmanager.BasePassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.passmanager.StagedPassManager"]
bc("The keyword argument `property_set` is now reserved in `BasePassManager.run`/`PassManager.run`/`StagedPassManager.run` and can no longer be forwarded as a conversion kwarg (2.0.0). New signature adds keyword-only `property_set=None`.",
 [NOTE+"2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml"],"call","optional_param_addition",
 [T(x,"run",True) for x in pmr],
 "Rename any custom `property_set=` kwarg passed through `run` to avoid the clash.",
 filters={"keywords":["property_set"]})
# 47 utils
bc("Qiskit 2.0.0 removed `qiskit.utils.deprecate_arguments`, `deprecate_function`, the module `qiskit.utils.multiprocessing`, and `qiskit.utils.parallel.get_platform_parallel_default` (psutil dependency dropped; `local_hardware_info` still exists in `qiskit.utils`).",
 [NOTE+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml",NOTE+"1.0/psutil-dependancy-removed-bf5366f516d92378.yaml (context)"],"reference","method_removal",
 mods("qiskit.utils.multiprocessing")+refs("deprecate_arguments","deprecate_function","get_platform_parallel_default"),
 "`@deprecate_function(msg)` -> `@deprecate_func(since=..., additional_msg=...)`; `@deprecate_arguments(...)` -> `@deprecate_arg(name, since=..., new_alias=...)`; `from qiskit.utils.multiprocessing import local_hardware_info` -> `from qiskit.utils import local_hardware_info`.")
bc("`parallel_map` default `num_processes` changed from `CPU_COUNT` to `None` (2.0.0, psutil removed), so the default process count may differ.",
 [NOTE+"1.0/psutil-dependancy-removed-bf5366f516d92378.yaml","qiskit/utils/parallel.py at both tags"],"call","default_value_change",
 [T(x) for x in ["qiskit.utils.parallel_map","qiskit.utils.parallel.parallel_map"]],
 "Set `num_processes=` explicitly to pin the process count.",
 filters={"omits":[{"name":"num_processes","position":4}]},req=True,reqinfo="Whether the effective default process count differs for a given client was not measured; the note's psutil-removal text is dated 1.0 and is read from the modified note file.")
# 49 feature map modules
bc("The modules `qiskit.circuit.library.data_preparation.z_feature_map` and `zz_feature_map` became private (`_z_feature_map`, `_zz_feature_map`); at 2.1.1 `z_feature_map`/`zz_feature_map` are functions exported by the package (not modules); classes remain importable from `qiskit.circuit.library`.",
 ["git ls-tree 2.1.1 qiskit/circuit/library/data_preparation (files `_z_feature_map.py`, `_zz_feature_map.py`)","commit-level evidence only; no reno note found"],"import","alias_removal",
 mods("qiskit.circuit.library.data_preparation.z_feature_map","qiskit.circuit.library.data_preparation.zz_feature_map"),
 "Before: `from qiskit.circuit.library.data_preparation.zz_feature_map import ZZFeatureMap` -> After: `from qiskit.circuit.library import ZZFeatureMap`.")
bc("`mcrx`, `mcry`, `mcrz` are no longer exported from `qiskit.circuit.library.standard_gates` (module `multi_control_rotation_gates` moved to `qiskit.synthesis.multi_controlled`, helpers there are private). `QuantumCircuit.mcrx/mcry/mcrz` methods remain.",
 ["git: qiskit/circuit/library/standard_gates/__init__.py at 1.2.4 vs 2.1.1","qiskit/synthesis/multi_controlled/multi_control_rotation_gates.py at 2.1.1"],"import","alias_removal",
 mods("qiskit.circuit.library.standard_gates.multi_control_rotation_gates")+refs("mcrx","mcry","mcrz"),
 "Use the circuit methods `qc.mcrx(theta, controls, target)` etc. (present at 2.1.1).",
 req=True,reqinfo="No release note found for the move; the old free functions' new public location (if any) was not confirmed.")
bc("Modules `qiskit.synthesis.two_qubit.weyl`, `qiskit.synthesis.discrete_basis.commutator_decompose` and `qiskit.synthesis.discrete_basis.gate_sequence` were removed (moved into the Rust `_accelerate` extension). `TwoQubitWeylDecomposition` stays exported from `qiskit.synthesis`; `GateSequence` has no documented public path.",
 ["git ls-tree 1.2.4/2.1.1 qiskit/synthesis","qiskit/synthesis/discrete_basis/solovay_kitaev.py at 2.1.1 imports GateSequence from qiskit._accelerate"],"import","alias_removal",
 mods("qiskit.synthesis.two_qubit.weyl","qiskit.synthesis.discrete_basis.commutator_decompose","qiskit.synthesis.discrete_basis.gate_sequence"),
 "`from qiskit.synthesis import TwoQubitWeylDecomposition`.",
 req=True,reqinfo="No official migration for GateSequence/commutator_decompose; no release note located.")
bc("`timeline_drawer`/`timeline.draw` now require the `target` argument for instruction durations (new `target=None` parameter after `filename`), because instructions no longer carry durations (2.0.0).",
 [NOTE+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_visualization)"],"call","optional_param_addition",
 [T(x) for x in ["qiskit.visualization.timeline_drawer","qiskit.visualization.timeline.draw","qiskit.visualization.timeline.interface.draw"]],
 "Before: `timeline_drawer(scheduled_circuit)` -> After: `timeline_drawer(scheduled_circuit, target=backend.target)`.",
 filters={"omits":[{"name":"target","position":None}]})
# environment
bc("Qiskit 2.0.0 requires Python >= 3.9 (1.2.4: >=3.8; verified in pyproject.toml) and a 64-bit platform (no i686/32-bit Windows). 2.1.0 deprecates Python 3.9 support (removal planned for 2.3).",
 [NOTE+"1.3/py3.9-min-now-c9781484a0eb288e.yaml",NOTE+"2.0/64-bit-only-4132f330ec7804b3.yaml",NOTE+"2.1/deprecate-3.9-b0c1d363a38cafbd.yaml","pyproject.toml requires-python at both tags"],"environment",None,None,
 "Upgrade the interpreter to >=3.9 on a 64-bit platform.")
bc("Dependency changes: `symengine`, `sympy` and `python-dateutil` are no longer hard requirements (2.0/2.1; verified: removed from requirements.txt); `sympy` is needed only for `ParameterExpression.sympify`, TemplateOptimization, some visualization and `SparsePauliOp.simplify` with parameters, and `qpy.load` of pre-v13 payloads may need symengine/sympy installed (MissingOptionalLibraryError). Clients relying on Qiskit to install dateutil/sympy/symengine must declare them.",
 [NOTE+"2.1/no-sympy-19687d5ca814042c.yaml",NOTE+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",NOTE+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",NOTE+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml","requirements.txt diff"],"environment",None,None,
 "Add `sympy`, `symengine` (<0.14) and/or `python-dateutil` to the client's own dependencies if used directly.")
json.dump({"breaking_changes":bcs},open('bc_final_list.json','w'),indent=1)
print(len(bcs))
