import json
BCS=[]
RN="releasenotes/notes/"
def T(fqn,member=None,unc=None):
    d={"fqn":fqn}
    if member is not None:
        d["member"]=member; d["uncertain"]=bool(unc)
    return d
def mods(*f): return [T(x) for x in f]
def mem(fqns,members,unc=False): return [T(f,m,unc) for f in fqns for m in members]
def add(desc,bt,ctype,targets,adapt,refs,flag=False,info="",filters=None,**kw):
    co={"type":ctype}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    co.update(kw)
    BCS.append({"Id":len(BCS),"Reference":refs,"BC_description":desc,"bc_type":bt,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":info if flag else ""})

# 0 assemble
add("Qiskit 2.0.0 removed `assemble` and the `assembler` module (deprecated in 1.2): qiskit.assemble, qiskit.compiler.assemble, the qiskit.compiler.assembler module and the qiskit.assembler package (assemble_circuits, assemble_schedules, disassemble, RunConfig) are gone (verified: qiskit/assembler and qiskit/compiler/assembler.py exist at 1.1.2, absent at 2.3.1; qiskit/__init__.py and qiskit/compiler/__init__.py no longer import assemble).",
 "method_removal","reference",mods("qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler"),
 "Before: `qobj = assemble(transpiled_circuits, shots=1024); backend.run(qobj)` -> After: no Qobj; pass the transpiled QuantumCircuit(s) directly: `backend.run(transpiled_circuits, shots=1024)` or use primitives (per release note remove-assemble: 'transpilation and primitives pipeline handles quantum circuits directly').",
 [RN+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml","commit 69bb4391b (#13748)"])
# 1 qobj
add("Qiskit 2.0.0 removed the `qiskit.qobj` package and all Qobj classes (QasmQobj, PulseQobj, QobjHeader, QobjExperimentHeader, QasmQobjInstruction, PulseLibraryItem, GateCalibration, ... and qiskit.qobj.utils). MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result (verified: qiskit/qobj absent at 2.3.1; `class MeasLevel` now in qiskit/result/models.py and exported by qiskit/result/__init__.py).",
 "class_removal","reference",mods("qiskit.qobj"),
 "Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> After: `from qiskit.result import MeasLevel, MeasReturnType`. Other Qobj classes: no replacement; BackendV2.run takes circuits directly.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","commit 9c00a936d (#13793)"])
# 2 Instruction.assemble
add("`Instruction.assemble` was removed in 2.0.0 together with the assembler (verified: no `def assemble` in qiskit/circuit/instruction.py at 2.3.1).",
 "method_removal","reference",mem(["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"],["assemble"],True),
 "No replacement: Qobj instruction conversion is gone; drop the call.",
 [RN+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml"])
# 3 schedule / sequence
add("Qiskit 2.0.0 removed `qiskit.schedule`, `qiskit.sequence`, `qiskit.compiler.schedule`, `qiskit.compiler.sequence` (and the scheduler/sequencer modules) plus the `qiskit.scheduler` package (`schedule_circuit`, `sequence`, `ScheduleConfig`), which translated circuits to pulse schedules (verified: qiskit/scheduler and qiskit/compiler/scheduler.py absent at 2.3.1; `from qiskit.compiler import transpile` is the only compiler import left in qiskit/__init__.py).",
 "method_removal","reference",mods("qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.scheduler"),
 "No replacement exists upstream ('removed with no proposed alternative'); circuit-to-pulse scheduling is no longer available.",
 [RN+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml",RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],
 True,"Release note gives no alternative; the fix depends on what the client did with the pulse schedule.")
# 4 pulse
add("Qiskit Pulse was completely removed in 2.0.0: the qiskit.pulse package and qiskit.visualization.pulse_v2 are gone (verified: absent at 2.3.1). ScheduleBlock QPY serialization and pulse-gate/calibration APIs are removed with it.",
 "class_removal","reference",mods("qiskit.pulse","qiskit.visualization.pulse_v2"),
 "No replacement in Qiskit; upstream says pulse users must stay on Qiskit < 2.0 (migration to Qiskit Dynamics was put on hold).",
 [RN+"2.0/remove-pulse-eb43f66499092489.yaml","commit fdd5e96d6 (#13872)"],
 True,"Upstream provides no migration path for pulse code.")
# 5 BackendV1 etc
add("Qiskit 2.0.0 removed the BackendV1 model: BackendV1, BackendV2Converter, convert_to_target, BackendPropertyError, BackendConfigurationError and the whole qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, GateConfig, PulseDefaults, ..., providers.models.JobStatus) and qiskit.providers.backend_compat (verified: absent at 2.3.1; qiskit/providers/__init__.py no longer imports them). BackendSamplerV2/BackendEstimatorV2, transpile, generate_preset_pass_manager and plot_gate_map/plot_error_map/plot_circuit_layout no longer accept BackendV1.",
 "class_removal","reference",mods("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.BackendV2Converter","qiskit.providers.backend_compat","qiskit.providers.convert_to_target","qiskit.providers.models","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError"),
 "Subclass/use `qiskit.providers.BackendV2` instead of BackendV1; build a `Target` (e.g. `Target.add_instruction`) instead of BackendConfiguration/BackendProperties; for job status use `qiskit.providers.JobStatus` (release note remove-backend-v1-et-al).",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","commit 9c00a936d (#13793)"],
 True,"Release note names BackendV2/Target as the superseding model but gives no per-class Before->After code; porting a BackendV1 implementation to BackendV2 depends on the client.")
# 6 Provider
add("The abstract base classes `Provider` and `ProviderV1` (deprecated since 1.1.0) were removed in 2.0.0 (verified: qiskit/providers/provider.py absent at 2.3.1, imports gone from qiskit/providers/__init__.py).",
 "class_removal","reference",mods("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Remove `ProviderV1`/`Provider` as base class of the provider implementation; optionally keep a `get_backend(self, name=None, **kwargs)` method that calls `self.backends(name, **kwargs)` and raises QiskitBackendNotFoundError unless exactly one backend matches (example in release note).",
 [RN+"2.0/remove_provider_abc-87b611c223311a40.yaml","commit b89dd7ff7 (#13435)"])
# 7 fake V1
add("All BackendV1-based fake backend classes were removed from qiskit.providers.fake_provider in 2.0.0: FakeBackend, FakeQasmBackend, FakePulseBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (verified: the imports were deleted from fake_provider/__init__.py and files fake_backend.py, fake_qasm_backend.py, fake_pulse_backend.py, fake_1q.py, fake_openpulse_*.py are absent at 2.3.1).",
 "class_removal","reference",mods(*["qiskit.providers.fake_provider."+n for n in ["FakeBackend","FakeQasmBackend","FakePulseBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","fake_backend","fake_qasm_backend","fake_pulse_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q","backends_v1"]]),
 "Use `GenericBackendV2` (e.g. `from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5)`), per the release note.",
 [RN+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml","commit fcb5d29c6 (#13805)"])
# 8 primitives V1
add("The V1 primitive implementations and non-versioned aliases were removed in 2.0.0: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator (alias of BaseEstimatorV1), BaseSampler (verified: estimator.py, sampler.py, backend_estimator.py, backend_sampler.py absent at 2.3.1 and the `BaseEstimator = BaseEstimatorV1` aliases are gone). BaseEstimatorV1/BaseSamplerV1 remain.",
 "class_removal","reference",mods(*["qiskit.primitives."+n for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler"]]+["qiskit.primitives.base.BaseEstimator","qiskit.primitives.base.BaseSampler","qiskit.primitives.base.base_estimator.BaseEstimator","qiskit.primitives.base.base_sampler.BaseSampler"]),
 "Class mapping from the release note: Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2, BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (or the explicit BaseEstimatorV1/BaseSamplerV1 if V1 semantics are needed).",
 [RN+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml","commit af52fd978 (#13877)"],
 True,"The note names the V2 classes but not the call-site changes: V2 run() takes PUB tuples and returns PrimitiveResult/DataBin, which differs from V1 result shapes; no Before->After code in the sources read.")
# 9 primitives utils
add("`init_circuit`, `init_observable` and `final_measurement_mapping` were removed from qiskit.primitives.utils in 2.0.0 (verified: not defined in qiskit/primitives/utils.py at 2.3.1).",
 "method_removal","reference",mods("qiskit.primitives.utils.init_circuit","qiskit.primitives.utils.init_observable","qiskit.primitives.utils.final_measurement_mapping"),
 "init_circuit -> `QuantumCircuit.initialize`; init_observable -> `SparsePauliOp(...)` constructor; final_measurement_mapping -> `QuantumCircuit.layout` with `SparsePauliOp.apply_layout`, otherwise `mthree.utils.final_measurement_mapping` (release note).",
 [RN+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"])
# 10 primitives base module renames
add("In qiskit.primitives.base the V1 modules were renamed in 2.0 (verified by `git ls-tree`: estimator_result.py, sampler_result.py, base_result.py, base_primitive.py, validation.py at 1.1.2 -> estimator_result_v1.py, sampler_result_v1.py, base_result_v1.py, base_primitive_v1.py, validation_v1.py at 2.3.1). The old module paths no longer import; `qiskit.primitives.EstimatorResult`/`SamplerResult` remain exported. Not mentioned in the release notes (found from source).",
 None,"import",mods(*["qiskit.primitives.base."+n for n in ["estimator_result","sampler_result","base_result","base_primitive","validation"]]),
 "Before: `from qiskit.primitives.base.estimator_result import EstimatorResult` -> After: `from qiskit.primitives import EstimatorResult` (or `from qiskit.primitives.base.estimator_result_v1 import EstimatorResult`).",
 ["git ls-tree 1.1.2/2.3.1 qiskit/primitives/base","qiskit/primitives/__init__.py diff"])
# 11 mitigation
add("The `qiskit.result.mitigation` module (LocalReadoutMitigator, CorrelatedReadoutMitigator and utils) was removed in 2.0.0 (verified: qiskit/result/mitigation absent at 2.3.1).",
 "class_removal","reference",mods("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator"),
 "No alternative in Qiskit; upstream points to the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).",
 [RN+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"],
 True,"No mapping from the old classes to mthree calls is given by upstream.")
# 12 classicalfunction
add("The `qiskit.circuit.classicalfunction` module (ClassicalFunction, BooleanExpression, ClassicalElement, tweedledum-based code) was removed in 2.0.0 (verified: absent at 2.3.1; a different `BooleanExpression` now lives in qiskit.synthesis.boolean).",
 "class_removal","reference",mods("qiskit.circuit.classicalfunction"),
 "Use `PhaseOracleGate` / `BitFlipOracleGate` (both exist at 2.3.1) to build circuits from boolean expressions, per the release note.",
 [RN+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml","commit b83298bdf (#13815)"],
 True,"Release note names the replacement classes but does not map ClassicalFunction/@classical_function usages to them.")
# 13 PhaseOracle
add("PhaseOracle.__init__ lost the `synthesizer` parameter and `expression` can only be a str (ClassicalElement/BooleanExpression no longer accepted), 2.0.0 (verified: signature `(expression, synthesizer=None, var_order=None)` at 1.1.2 -> `(expression, var_order=None)` at 2.3.1; var_order moved from position 2 to 1).",
 "optional_param_removal","call",mem(["qiskit.circuit.library.PhaseOracle","qiskit.circuit.library.phase_oracle.PhaseOracle"],["__init__"],False),
 "Before: `PhaseOracle(expr, synthesizer=s)` -> After: `PhaseOracle(expr)` with `expr` a string; var_order must be passed by keyword.",
 [RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"])
# 14 add_control
add("The internal module `qiskit.circuit.add_control` (function add_control) was removed in 2.0.0 (verified: file absent at 2.3.1).",
 "method_removal","reference",mods("qiskit.circuit.add_control"),
 "Before: `add_control(SomeGate(...), n)` -> After: `SomeGate(...).control(n)` (Gate.control).",
 [RN+"2.0/private-add_control-2367872c0f7136c4.yaml","commit 63445e923 (#13177)"])
# 15 deprecate_function
add("The decorators `deprecate_function` and `deprecate_arguments` were removed from qiskit.utils in 2.0.0 (verified: not defined in qiskit/utils/deprecation.py at 2.3.1).",
 "method_removal","reference",mods("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "`@deprecate_function` -> `@deprecate_func`; `@deprecate_arguments` -> `@deprecate_arg` (from qiskit.utils.deprecation).",
 [RN+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml","commit 1ae287bd9 (#13448)"],
 True,"Argument-level differences between the old and new decorators (e.g. deprecate_arg's required `since`) not read from the note; check source before editing.")
# 16 QuantumCircuit internal helpers
QC=["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
add("Five accidentally-public QuantumCircuit methods were removed in 2.0.0: cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion (verified: no `def` for them in quantumcircuit.py at 2.3.1).",
 "method_removal","reference",mem(QC,["cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion"],False),
 "No replacement (internal helpers).",
 [RN+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml","commit 589b33892 (#13893)"])
# 17 calibrations
add("Calibration APIs were removed in 2.0.0: `calibrations` property on QuantumCircuit, DAGCircuit and DAGDependency; `has_calibration_for` on QuantumCircuit and DAGCircuit; `add_calibration` on QuantumCircuit (verified for QuantumCircuit at both tags; DAGCircuit/DAGDependency per release note).",
 "field_removal","reference",mem(QC+["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.DAGDependency"],["calibrations"],True)+mem(QC+["qiskit.dagcircuit.DAGCircuit"],["has_calibration_for"],True)+mem(QC,["add_calibration"],True),
 "No replacement; pulse calibrations no longer exist (see Pulse removal).",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml","commit 5184ca43d (#13861)"])
# 18 c_if etc
INS=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.Gate","qiskit.circuit.gate.Gate"]
add("`Instruction.c_if`, `Instruction.condition_bits` and `InstructionSet.c_if` (deprecated 1.3) were removed in 2.0.0 (verified: not defined in instruction.py/instructionset.py at 2.3.1). Instruction.condition, duration and unit attributes were removed too (next BC).",
 "method_removal","reference",mem(INS,["c_if","condition_bits"],True)+mem(["qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"],["c_if"],True),
 "Before: `qc.x(0).c_if(clbit_or_creg, 1)` -> After: `with qc.if_test((clbit_or_creg, 1)): qc.x(0)` (IfElseOp via QuantumCircuit.if_test), per release note.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","commit 6c7ee8fbc (#13506)"])
add("The attributes `condition`, `duration` and `unit` of Instruction/Gate were removed in 2.0.0 (deprecated 1.3). Verified: no such properties in instruction.py at 2.3.1. Setting `duration`/`unit` or `condition` now has no supported meaning.",
 "field_removal","reference",mem(INS,["condition","duration","unit"],False),
 "Conditions: use `IfElseOp`/`QuantumCircuit.if_test`. Durations: set `InstructionProperties.duration` in the backend `Target` (seconds); pass `target=` / `durations=` to scheduling passes.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"])
add("The `duration` and `unit` constructor arguments of Instruction and Gate were removed in 2.0.0 (verified: Instruction `(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None)` -> `(..., params, label=None)`; Gate `(name, num_qubits, params, label=None, duration=None, unit='dt')` -> `(..., label=None)`). `label` shifted from position 6 to 5 for Instruction.",
 "optional_param_removal","call",mem(["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.Gate","qiskit.circuit.gate.Gate"],["__init__"],False),
 "Drop `duration=`/`unit=`; pass `label` by keyword; set gate durations in the Target.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"])
# 21 DAGNode sort_key, dag arg
DN=["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode"]
add("`DAGNode.sort_key` (and subclasses) was removed in 2.0.0 (deprecated 1.4); verified no sort_key in dagnode.py/dagcircuit.py at 2.3.1.",
 "field_removal","reference",mem(DN,["sort_key"],True),
 "Reproduce on demand: `str(node.wire)` for DAGInNode/DAGOutNode, else `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))` (release note).",
 [RN+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml","commit 75436a485 (#13736)"])
add("The `dag` argument of DAGNode constructors (DAGOpNode, DAGInNode, DAGOutNode) was removed in 2.0.0 (unused since 1.3; deprecated 1.4). Verified: DAGOpNode signature is `(op, qargs=None, cargs=None)` in crates/circuit/src/dag_node.rs at 2.3.1 (old: `(op, qargs=(), cargs=(), dag=None)`).",
 "optional_param_removal","call",mem(DN,["__init__"],False),
 "Drop the `dag` argument.",
 [RN+"2.0/removal_13022-13f237b337e3d5fb.yaml","commit cc64dd72d (#13863)"],
 True,"The new Rust signature of DAGInNode/DAGOutNode was not read; only DAGOpNode confirmed from source.")
# propagate_condition record
add("The release notes (2.0 remove-deadweight) say `propagate_condition` of DAGCircuit.substitute_node / substitute_node_with_dag was removed, but the 2.3.1 source still accepts it (crates/circuit/src/dag_circuit.rs: `signature = (node, input_dag, wires=None, propagate_condition=None)`, emitting a DeprecationWarning 'has no effect anymore and will be removed in Qiskit 3.0.0'). Source and notes disagree, so no locatable pattern is emitted.",
 None,"environment",None,
 "Passing propagate_condition still works at 2.3.1 with a DeprecationWarning and has no effect; drop the argument.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","crates/circuit/src/dag_circuit.rs @2.3.1"],
 True,"Release note and source contradict; recorded as non-locatable.")
# control_flow_op_nodes
add("DAGCircuit.control_flow_op_nodes now always returns a list (empty list when there are none) instead of None, 2.0.0 (verified in crates/circuit/src/dag_circuit.rs at 2.3.1: returns `vec![]` when no control flow).",
 None,"call",mem(["qiskit.dagcircuit.DAGCircuit"],["control_flow_op_nodes"],True),
 "Before: `if dag.control_flow_op_nodes() is None:` -> After: `if not dag.control_flow_op_nodes():`.",
 [RN+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"])
# transpile args
TR=["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile","qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]
add("Removed in 2.0.0: transpile() lost `inst_map`, `backend_properties`, `instruction_durations` and `timing_constraints`; generate_preset_pass_manager lost the same arguments; custom `basis_gates` not in the backend now raise ValueError; coupling_map/basis_gates together with a backend emit UserWarning. Verified: transpile signature at 1.1.2 `(circuits, backend, basis_gates, inst_map, coupling_map, backend_properties, initial_layout, ..., instruction_durations, dt, approximation_degree, timing_constraints, seed_transpiler, optimization_level, ...)` vs 2.3.1 without them, so positional arguments after `basis_gates` shift.",
 "optional_param_removal","call",mods(*TR),
 "Put durations/timing constraints in a Target: `Target.from_configuration(basis_gates=..., num_qubits=..., instruction_durations=..., timing_constraints=...)` and pass `target=`; custom basis gates via `Target.from_configuration(..., custom_name_mapping={'my_x': XGate()})`.",
 [RN+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],
 False,"",None)
# transpile default opt level
add("The implicit default `optimization_level` of transpile() changed from 1 to 2 in 1.2.0 (verified in qiskit/compiler/transpiler.py: `config.get('transpile_optimization_level', 1)` at 1.1.2 vs `..., 2)` at 2.3.1). Calls relying on the default may get a different layout (no implicit trivial layout) and can fail on discrete bases.",
 "default_value_change","call",mods("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"),
 "Before: `transpile(qc, backend)` -> After (to keep behaviour): `transpile(qc, backend, optimization_level=1)`; or set `layout_method='trivial'`/`initial_layout`.",
 [RN+"1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml"],
 filters={"omits":[{"name":"optimization_level","position":16}]})
# qubits_initially_zero
add("transpile() and generate_preset_pass_manager now assume qubits start in |0> (new optional argument `qubits_initially_zero=True`, 1.3.0; verified in 2.3.1 signatures), which lets HighLevelSynthesis use ancilla-free-state shortcuts.",
 "optional_param_addition","call",mods("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile","qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
 "To avoid the assumption: `transpile(qc, ..., qubits_initially_zero=False)`.",
 [RN+"1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml"],
 filters={"omits":[{"name":"qubits_initially_zero","position":None}]})
# PassManagerConfig
add("PassManagerConfig.__init__ lost `inst_map` (position 2) and `backend_properties` in 2.0.0 (verified signatures: `(initial_layout, basis_gates, inst_map, coupling_map, ..., instruction_durations, backend_properties, approximation_degree, ...)` -> without them), so positional args shift.",
 "optional_param_removal","call",mem(["qiskit.transpiler.PassManagerConfig","qiskit.transpiler.passmanager_config.PassManagerConfig"],["__init__"],False),
 "Remove inst_map/backend_properties; supply a `target` (Target) instead; pass remaining arguments by keyword.",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
# routing/translation passmanager
add("`backend_properties`/`backend_props` was removed from generate_routing_passmanager and generate_translation_passmanager in 2.0.0, and generate_routing_passmanager's `seed_transpiler` default changed from None to -1 (verified: signatures at both tags; old position of seed_transpiler is 5, new is 4).",
 "optional_param_removal","call",mods("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager","qiskit.transpiler.preset_passmanagers.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.generate_translation_passmanager"),
 "Drop backend_properties/backend_props (use `target`). To keep the old routing seed behaviour pass `seed_transpiler=None` explicitly.",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",RN+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml"])
# Target.from_configuration
add("Target.from_configuration lost `inst_map` and `backend_properties` in 2.0.0 (verified signature at both tags).",
 "optional_param_removal","call",mem(["qiskit.transpiler.Target","qiskit.transpiler.target.Target"],["from_configuration"],False),
 "Drop the arguments; add per-instruction durations/errors through `Target.add_instruction` or `instruction_durations=`.",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
# Target methods
add("Target methods `has_calibration`, `get_calibration`, `instruction_schedule_map`, `update_from_instruction_schedule_map` and `target_to_backend_properties` were removed in 2.0.0 (verified: no such defs in target.py at 2.3.1). `InstructionProperties` lost `calibration` (ctor arg and attribute): `(duration=None, error=None, calibration=None)` -> `(duration=None, error=None)`.",
 "method_removal","reference",mem(["qiskit.transpiler.Target","qiskit.transpiler.target.Target"],["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map","target_to_backend_properties"],False)+mem(["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],["calibration"],False),
 "No replacement; calibrations/pulse schedules and BackendProperties conversion no longer exist.",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"])
# BackendV2 pulse methods
add("BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel and control_channel were removed in 2.0.0 (verified: no defs in providers/backend.py at 2.3.1).",
 "method_removal","reference",mem(["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"],["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"],False),
 "No replacement (Pulse removed).",
 [RN+"2.0/remove-pulse-eb43f66499092489.yaml"])
# pass ctor args
add("Pass constructors dropped BackendV1-era arguments in 2.0.0: DenseLayout `backend_prop`, VF2Layout `properties`, VF2PostLayout `properties` and `coupling_map`, UnitarySynthesis `backend_props` (verified signatures; VF2PostLayout is now `(target=None, seed=None, call_limit=None, ...)` so positional arguments shift).",
 "optional_param_removal","call",mem(["qiskit.transpiler.passes.DenseLayout","qiskit.transpiler.passes.VF2Layout","qiskit.transpiler.passes.VF2PostLayout","qiskit.transpiler.passes.UnitarySynthesis"],["__init__"],False),
 "Pass a `Target` through the `target` argument instead (error rates/durations live in the Target).",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"])
# removed passes
P="qiskit.transpiler.passes."
add("The legacy scheduling passes ASAPSchedule, ALAPSchedule and DynamicalDecoupling were removed in 2.0.0 (verified: asap.py, alap.py, dynamical_decoupling.py absent from qiskit/transpiler/passes/scheduling at 2.3.1).",
 "class_removal","reference",mods(*[P+n for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","scheduling.ASAPSchedule","scheduling.ALAPSchedule","scheduling.DynamicalDecoupling","scheduling.asap","scheduling.alap","scheduling.dynamical_decoupling"]]),
 "Replacements named by the note: ALAPScheduleAnalysis, ASAPScheduleAnalysis, PadDynamicalDecoupling (analysis passes must be followed by padding passes such as PadDelay; those require `target=` or `durations=`).",
 [RN+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml","commit bd3069333 (#13876)"],
 True,"The note's 'respectively' ordering lists ALAP/ASAP in a different order than the removed names and does not show Before->After pass-manager code.")
add("The AlignMeasures pass was removed in 2.0.0 (verified: align_measures.py absent at 2.3.1).",
 "class_removal","reference",mods(P+"AlignMeasures",P+"scheduling.AlignMeasures",P+"scheduling.alignments.align_measures"),
 "Use `ConstrainedReschedule` (same function, plus extra timing constraints).",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",RN+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml"])
add("The CXCancellation pass was removed in 2.0.0 (verified: cx_cancellation.py absent at 2.3.1).",
 "class_removal","reference",mods(P+"CXCancellation",P+"optimization.CXCancellation",P+"optimization.cx_cancellation"),
 "Before: `CXCancellation()` -> After: `InverseCancellation([CXGate()])` (fully equivalent per release note).",
 [RN+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml","commit 76e68ffd1 (#13426)"])
add("The StochasticSwap pass and the built-in routing plugin \"stochastic\" were removed in 2.0.0 (verified: stochastic_swap.py absent at 2.3.1). The string `routing_method=\"stochastic\"` is a config value that the locator cannot match.",
 "class_removal","reference",mods(P+"StochasticSwap",P+"routing.StochasticSwap",P+"routing.stochastic_swap"),
 "Before: `StochasticSwap(cm)` / `routing_method='stochastic'` -> After: `SabreSwap(cm)` / `routing_method='sabre'`.",
 [RN+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml","commit 682e2d311 (#13791)"])
add("ConvertConditionsToIfOps was removed in 2.0.0 together with Instruction.condition (verified: convert_conditions_to_if_ops.py absent at 2.3.1).",
 "class_removal","reference",mods(P+"ConvertConditionsToIfOps",P+"utils.ConvertConditionsToIfOps",P+"utils.convert_conditions_to_if_ops"),
 "Use `IfElseOp` (QuantumCircuit.if_test) directly to condition operations.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"])
add("Pulse/calibration transpiler passes were removed in 2.0.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and the function rzx_templates (verified: classes/function absent at 2.3.1).",
 "class_removal","reference",mods(*[P+n for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates","calibration"]]),
 "No replacement (Pulse removed).",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml","commit 4ae023a32 (#13798)"])
# PadDelay needs target/durations
add("PadDelay and PadDynamicalDecoupling now require either `target` or `durations` (2.0.0): they previously read durations from the removed Instruction.duration. Verified: base_padding.py at 2.3.1 raises when neither is set (`if not self.target and not self.durations`); PadDelay old signature `(fill_very_end=True, target=None)` -> `(fill_very_end=True, target=None, durations=None)`.",
 None,"call",mem([P+"PadDelay",P+"PadDynamicalDecoupling",P+"scheduling.PadDelay",P+"scheduling.PadDynamicalDecoupling"],["__init__"],False),
 "Before: `PadDelay()` -> After: `PadDelay(target=backend.target)` or `PadDelay(durations=InstructionDurations(...))`.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/transpiler/passes/scheduling/padding/base_padding.py @2.3.1"],
 filters={"omits":[{"name":"target","position":None},{"name":"durations","position":None}]})
# timeline drawer
add("The timeline drawer now requires `target` (2.0.0): `draw()` in qiskit/visualization/timeline/interface.py raises when target is None ('No target is specified, this is required to get the duration of instructions').",
 "optional_param_addition","call",mods("qiskit.visualization.timeline_drawer","qiskit.visualization.timeline.draw","qiskit.visualization.timeline.interface.draw"),
 "Before: `timeline_drawer(scheduled_circuit)` -> After: `timeline_drawer(scheduled_circuit, target=backend.target)` (docstring examples).",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
 filters={"omits":[{"name":"target","position":None}]})
# idle_wires
add("The default of `idle_wires` in circuit drawers changed from True to \"auto\" (None) in 2.0.0: circuits with a layout now hide idle wires unless idle_wires=True. Verified: signature defaults of circuit_drawer and QuantumCircuit.draw `idle_wires=True` at 1.1.2 vs `None` at 2.3.1.",
 "default_value_change","call",mods("qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer")+mem(QC,["draw"],False),
 "To keep showing all wires: pass `idle_wires=True`.",
 [RN+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],
 filters={"omits":[{"name":"idle_wires","position":None}]})
# Result
add("Result.__init__ became keyword-only in 2.0.0 and the `qobj_id` argument was removed (verified: `(backend_name, backend_version, qobj_id, job_id, success, results, ...)` -> `(*, backend_name=None, backend_version=None, job_id=None, success=None, results=None, ...)`; qobj_id now lands in metadata kwargs).",
 "required_param_removal","call",mem(["qiskit.result.Result","qiskit.result.result.Result"],["__init__"],False),
 "Before: `Result('name', 'v1', 'qobj-id', 'job', True, results)` -> After: `Result(backend_name='name', backend_version='v1', job_id='job', success=True, results=results)`.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"])
# bit/register module paths
add("The modules qiskit.circuit.bit, qiskit.circuit.register, qiskit.circuit.quantumregister and qiskit.circuit.classicalregister no longer exist at 2.3.1 (Bit/Register/QuantumRegister/ClassicalRegister moved to Rust, 2.0.0); the classes remain importable from `qiskit.circuit`. The release note does not mention the module paths (found from source: files present at 1.1.2, absent at 2.3.1, no sys.modules shim in qiskit/__init__.py or circuit/__init__.py).",
 "alias_removal","import",mods("qiskit.circuit.bit","qiskit.circuit.register","qiskit.circuit.quantumregister","qiskit.circuit.classicalregister"),
 "Before: `from qiskit.circuit.quantumregister import QuantumRegister, Qubit` -> After: `from qiskit.circuit import QuantumRegister, Qubit` (names are exported by qiskit.circuit).",
 [RN+"2.0/add-bit-register-rust-979dd113aefb3563.yaml","git ls-tree 1.1.2/2.3.1 qiskit/circuit"])
add("Release note add-bit-register-rust (2.0.0) says Bit and Register (and subclasses) can no longer be subclassed and the base classes can no longer be instantiated, and identity (`is`) checks on bits are no longer guaranteed. The source read (crates/circuit/src/bit.rs: `#[pyclass(subclass, name = \"Bit\", ...)]`) marks the Rust class as subclassable, so this could not be confirmed; no pattern emitted.",
 None,"environment",None,
 "Compare bits/registers with `==` instead of `is`; avoid subclassing Bit/Register.",
 [RN+"2.0/add-bit-register-rust-979dd113aefb3563.yaml","crates/circuit/src/bit.rs @2.3.1"],
 True,"Subclassing/instantiation restriction not confirmed in source; recorded only.")
# measure_active
add("QuantumCircuit.measure_active now creates the classical register named `meas` instead of `measure` (2.0.0; verified `_create_creg(len(...), \"measure\")` at 1.1.2 vs `\"meas\"` at 2.3.1).",
 None,"call",mem(QC,["measure_active"],False),
 "Code that looks the register up by name must use `meas`, e.g. `result.get_counts()` keyed by register name.",
 [RN+"2.0/closes_12345-2356fd2d919e3f4a.yaml"])
# BlueprintCircuit.copy_empty_like
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit (same qubits/clbits/metadata) rather than a BlueprintCircuit (2.0.0); `copy` still returns a BlueprintCircuit. The method is defined in qiskit/circuit/library/blueprintcircuit.py at both tags; the return-type change is from the release note (body not diffed).",
 None,"call",mem(["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"],["copy_empty_like"],True),
 "If a BlueprintCircuit is needed use `.copy()`; do not rely on blueprint attributes of the empty copy.",
 [RN+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"])
# qs_decomposition
add("qs_decomposition defaults for `opt_a1` and `opt_a2` changed from True to None (auto-select by controlled-unitary structure) in 2.2 (verified signature: `(mat, opt_a1=True, opt_a2=True, ...)` -> `(mat, opt_a1=None, opt_a2=None, ...)`).",
 "default_value_change","call",mods("qiskit.synthesis.qs_decomposition","qiskit.synthesis.unitary.qsd.qs_decomposition"),
 "To keep old behaviour pass `opt_a1=True, opt_a2=True`.",
 [RN+"2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml"])
# SolovayKitaev
add("SolovayKitaev default `recursion_degree` increased 3 -> 5 and a new `depth=12` default was added when the implementation moved to Rust (2.1/2.2); the basic-approximation serialization format changed from .npy to a serde/bincode binary (legacy still loadable). Verified: SolovayKitaev signature `(recursion_degree=3, basic_approximations=None)` -> `(recursion_degree=5, basic_approximations=None, *, basis_gates=None, depth=12)`.",
 "default_value_change","call",mem(["qiskit.transpiler.passes.SolovayKitaev","qiskit.transpiler.passes.synthesis.SolovayKitaev","qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev"],["__init__"],False),
 "To keep the old precision pass `recursion_degree=3` explicitly (and `depth=...` for the new depth parameter).",
 [RN+"2.1/sk-rust-cfd5b85115e7e858.yaml"],
 filters={"omits":[{"name":"recursion_degree","position":0}]})
# BasePassManager.run property_set
add("`property_set` is now a reserved keyword-only argument of BasePassManager.run (2.0.0); it can no longer be forwarded as a kwarg to a subclass's input conversion (verified: `run(self, in_programs, callback=None, num_processes=None, **kwargs)` -> `(..., *, property_set=None, **kwargs)`).",
 "optional_param_addition","call",mem(["qiskit.passmanager.BasePassManager","qiskit.passmanager.passmanager.BasePassManager"],["run"],True),
 "Rename a custom `property_set` conversion kwarg to something else.",
 [RN+"2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml"],
 filters={"keywords":["property_set"]})
# translation plugin direction
add("Custom translation-stage plugins must now respect gate directionality in the Target themselves (2.0.0); preset pass managers no longer append GateDirection fix-ups, and the implicit `pre_optimization` stage is no longer populated.",
 None,"subclass",mods("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"),
 "In a translation plugin's `pass_manager`, append `GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)` to the returned PassManager (example in release note).",
 [RN+"2.0/translation-direction-40059e267f77e178.yaml"],
 True,"Applies only to plugins implementing the translation stage; the locator will also flag other stage plugins, review each.")
# qpy
add("QPY changes: QPY_COMPATIBILITY_VERSION raised 10 -> 13 so qpy.dump(version<13) raises (verified: common.py `QPY_COMPATIBILITY_VERSION = 13` and the check `COMPATIBILITY > version or version > QPY_VERSION` in interface.py); dump's `use_symengine` default changed True -> False; loading QPY v<13 payloads needs optional symengine/sympy; default dump version is now 17 in 2.3.",
 "default_value_change","call",mods("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
 "Do not request `version` < 13; for readers of the payload note that default output is newer (use `version=13` for Qiskit 1.3/1.4 compatibility).",
 [RN+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",RN+"2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml"])
# GenericBackendV2
add("GenericBackendV2 lost the `calibrate_instructions` keyword (pulse support removed, 2.0.0; verified: keyword-only parameter present at 1.1.2, absent at 2.3.1).",
 "optional_param_removal","call",mem(["qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],["__init__"],False),
 "Drop `calibrate_instructions=`.",
 [RN+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],
 filters={"keywords":["calibrate_instructions"]})
# BasicSimulator
add("BasicSimulator.configuration and run_experiment were removed in 2.0.0 (verified: not defined in basic_simulator.py at 2.3.1).",
 "method_removal","reference",mem(["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],["configuration","run_experiment"],False),
 "Read configuration elements directly from the backend or from `backend.target`.",
 [RN+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"])
# ParameterExpression sympify / array_to_latex
add("sympy and symengine stopped being hard dependencies (symengine removed in 2.1, sympy in 2.1; dateutil too). `ParameterExpression.sympify` and `array_to_latex` now raise MissingOptionalLibrary when sympy is missing; qpy.load of v<13 payloads needs symengine/sympy (verified: requirements.txt at 1.1.2 lists sympy, symengine, python-dateutil, 2.3.1 does not).",
 None,"call",mem(["qiskit.circuit.ParameterExpression","qiskit.circuit.parameterexpression.ParameterExpression"],["sympify"],False)+mods("qiskit.visualization.array_to_latex"),
 "Install sympy (`pip install sympy`) in environments using these functions.",
 [RN+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",RN+"2.1/no-sympy-19687d5ca814042c.yaml",RN+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml","requirements.txt diff"])
# env
add("Environment requirements changed: Python >= 3.10 (2.3.0, was 3.9 in 1.3-2.2 and 3.8 before), 64-bit platforms only (2.0.0), rustworkx >= 0.15.0, numpy range 1.21..<3, and sympy, symengine, python-dateutil, psutil are no longer installed as dependencies (verified: requires-python '>=3.10' in pyproject.toml and requirements.txt at 2.3.1).",
 None,"environment",None,
 "Run on Python >= 3.10, 64-bit; declare sympy/symengine/python-dateutil yourself if the client imports them directly.",
 [RN+"2.3/drop-python3.9-6aedf82b4aa9ad54.yaml",RN+"2.0/64-bit-only-4132f330ec7804b3.yaml",RN+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",RN+"1.2/update-rustworkx-min-version-4f07aacfebccae80.yaml","pyproject.toml/requirements.txt @2.3.1"])
# DAGOpNode.op write
add("DAGOpNode objects (and their `op`) returned by DAGCircuit are copies since 1.2/1.3: assigning `node.op = new_op` or mutating `node.op.params` in place no longer updates the DAG (also CircuitInstruction.operation, 1.2; control-flow ops 2.3). Source for the setter semantics was not read; taken from the release notes only.",
 None,"write",mem(["qiskit.dagcircuit.DAGOpNode"],["op"],False),
 "Before: `for node in dag.op_nodes(): node.op = new_op` -> After: `dag.substitute_node(node, new_op)` (release note dag-oxide).",
 [RN+"1.3/dag-oxide-60b3d7219cb21703.yaml",RN+"1.2/circuit-gates-rust-5c6ab6c58f7fd2c9.yaml",RN+"2.3/control-flow-rs-639506776f571c86.yaml"],
 True,"Behaviour (silent non-update) taken from notes; the Rust setter was not inspected. In-place mutation via `node.op.params[...] = x` cannot be located by a write pattern.")
# Gate.control annotated
add("Gate.control / QuantumCircuit.control `annotated` default changed False -> None (1.2.0 for Gate.control, 2.3.0 for QuantumCircuit.control; verified signatures); with annotated=True many native controlled-gate classes are now returned instead of AnnotatedOperation (2.2/2.3).",
 "default_value_change","call",mem(["qiskit.circuit.Gate","qiskit.circuit.gate.Gate","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"],["control"],False),
 "Code expecting an AnnotatedOperation must not assume it; pass `annotated=False` for the concrete implementation.",
 [RN+"1.2/annotated-params-116288d5628f7ee8.yaml",RN+"2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml",RN+"2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml"],
 filters=None)
# draw output of mcx etc skipped

json.dump({"breaking_changes":BCS},open("/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.1.2-2.3.1__r4/work/bc_final_list.json","w"),indent=2)
print(len(BCS))
