import json
N="releasenotes/notes/"
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def mem(fqns,members,unc=False):
    return [T(f,m,unc) for f in fqns for m in members]
def add(desc,refs,bct,typ,targets,adapt,flag=False,req="",filters=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":refs,"bc_type":bct,"Changed_object":co,
                "Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":req})
def mods(*names): return [T(n) for n in names]

QC=["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.QuantumCircuit"]
DAG=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
INS=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.Gate","qiskit.circuit.gate.Gate"]
TGT=["qiskit.transpiler.Target","qiskit.transpiler.target.Target"]
IP=["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"]
BV2=["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"]
TR=["qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile","qiskit.transpile"]
GPM=["qiskit.generate_preset_pass_manager","qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]

# 0 pulse
add("Qiskit Pulse was removed in 2.0.0 (deprecated in 1.3). The whole qiskit.pulse package, pulse visualization (qiskit.visualization.pulse_drawer / pulse_drawer_v2 / pulse_v2) and the qiskit.scheduler package (ScheduleConfig, schedule_circuit, as_soon_as_possible, ...) are gone at 2.1.2. qiskit/pulse, qiskit/scheduler and qiskit/visualization/pulse_v2 exist at 1.2.4 and not at 2.1.2; pulse_drawer and pulse_drawer_v2 are no longer bound in qiskit.visualization.",
 [N+"2.0/remove-pulse-eb43f66499092489.yaml (upgrade)",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_misc)",N+"1.3/deprecate-pulse-package-07a621be1db7fa30.yaml"],
 None,"reference",mods("qiskit.pulse","qiskit.scheduler","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_drawer_v2"),
 "No replacement exists in Qiskit 2.x. Remove pulse-level code, or keep the project on Qiskit <2.0 (release note: 'Users wanting to use Qiskit Pulse ... can still use it via Qiskit versions prior to 2.0').")
# 1 calibrations
add("Pulse calibration APIs on circuit data structures were removed in 2.0.0: QuantumCircuit.calibrations, QuantumCircuit.add_calibration, QuantumCircuit.has_calibration_for, DAGCircuit.calibrations, DAGCircuit.has_calibration_for and DAGDependency.calibrations. Confirmed absent at 2.1.2 (git grep of 'def add_calibration', 'def has_calibration_for' in quantumcircuit.py; calibrations accessors absent from dagcircuit/converters/crates). DAGCircuit.add_calibration was deprecated in 1.3 and is not listed as removed in the release note; its absence at 2.1.2 was not separately verified.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_circuits)",N+"1.3/deprecate-pulse-package-07a621be1db7fa30.yaml (deprecations_circuits)"],
 "field_removal","reference",
 mem(QC,["calibrations","add_calibration","has_calibration_for"],True)+mem(DAG,["calibrations","has_calibration_for"],True)+mem(["qiskit.dagcircuit.DAGDependency","qiskit.dagcircuit.dagdependency.DAGDependency"],["calibrations"],True),
 "No replacement; custom pulse-gate calibrations are not supported in 2.x. Delete uses of qc.calibrations / qc.add_calibration(...) / has_calibration_for(...).")
# 2 c_if
add("Instruction.c_if, Instruction.condition_bits, Instruction.condition and InstructionSet.c_if were removed in 2.0.0 (deprecated in 1.3.0). Confirmed: no 'def c_if', 'def condition_bits' or condition property in qiskit/circuit at 2.1.2. Classical conditions on instructions must be expressed with control-flow ops.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",N+"1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml"],
 "method_removal","reference",
 mem(INS,["c_if","condition_bits","condition"],True)+mem(["qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"],["c_if"],True),
 "Before: qc.x(0).c_if(0, 1)\nAfter: with qc.if_test((qc.clbits[0], True)):\n    qc.x(0)\n(upgrade note example; IfElseOp / QuantumCircuit.if_test).")
# 3 duration/unit on Instruction
add("Instruction.duration / Instruction.unit and the duration= and unit= constructor arguments of Instruction and Gate were removed in 2.0.0 (deprecated 1.3). Confirmed: Instruction.__init__ at 1.2.4 is (name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None); at 2.1.2 (name, num_qubits, num_clbits, params, label=None). Gate.__init__ likewise lost duration and unit. QuantumCircuit.duration / unit still exist at 2.1.2 (deprecated, removal planned for 3.0) and are not part of this BC.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",N+"1.3/deprecate-unit-duration-48b76c957bac5691.yaml","git: crates/circuit/src and qiskit/circuit/instruction.py, gate.py at 1.2.4 vs 2.1.2"],
 "optional_param_removal","reference",mem(INS,["duration","unit"]),
 "Per the note: durations belong to the Target. Mutate Target[name][qargs].duration (InstructionProperties.duration, unit seconds) instead of setting Instruction.duration/unit. Calls that pass duration= or unit= to Instruction/Gate constructors (including subclasses) must drop them; these constructor calls are not located by this pattern, only attribute use is.",
 True,"Constructor calls of Instruction/Gate subclasses passing duration=/unit= are not enumerable as targets; Stage 2 must scan for them by hand.")
# 4 DAGNode sort_key
add("DAGNode.sort_key was removed in 2.0.0 (deprecated 1.4.0). Confirmed: DAGOpNode/DAGInNode/DAGOutNode in crates/circuit/src/dag_node.rs at 1.2.4 store a sort_key field; at 2.1.2 the field and the dag= constructor keyword are gone.",
 [N+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml","crates/circuit/src/dag_node.rs"],
 "field_removal","reference",mem(["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode","qiskit.dagcircuit.dagnode.DAGNode","qiskit.dagcircuit.dagnode.DAGOpNode","qiskit.dagcircuit.dagnode.DAGInNode","qiskit.dagcircuit.dagnode.DAGOutNode"],["sort_key"],True),
 "Reproduce if needed: str(node.wire) for DAGInNode/DAGOutNode, else ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)) (from the release note).")
# 5 DAGNode dag arg
add("The dag= keyword of DAGOpNode (constructor and DAGOpNode.from_instruction) was removed in 2.0.0 (unused since 1.3, deprecated 1.4). Confirmed at 1.2.4: DAGOpNode.new(op, qargs=None, cargs=None, *, dag=None) and from_instruction(instruction, /, *, dag=None, deepcopy=False); at 2.1.2 the dag keyword is absent. The release note also names DAGInNode/DAGOutNode; their 1.2.4 signatures were not separately confirmed.",
 [N+"2.0/removal_13022-13f237b337e3d5fb.yaml","crates/circuit/src/dag_node.rs"],
 "optional_param_removal","call",[T("qiskit.dagcircuit.DAGOpNode","__init__"),T("qiskit.dagcircuit.dagnode.DAGOpNode","__init__"),T("qiskit.dagcircuit.DAGOpNode","from_instruction"),T("qiskit.dagcircuit.dagnode.DAGOpNode","from_instruction")],
 "Drop the dag= argument: DAGOpNode(op, qargs, cargs, dag=dag) -> DAGOpNode(op, qargs, cargs).",filters={"keywords":["dag"]})
# 6 control_flow_op_nodes
add("DAGCircuit.control_flow_op_nodes now always returns a list; previously it returned None when no control-flow nodes existed. Behaviour change behind an unchanged signature, taken from the 2.0 release note.",
 [N+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"],None,"call",mem(DAG,["control_flow_op_nodes"],True),
 "Before: nodes = dag.control_flow_op_nodes(); if nodes is None: ...\nAfter: if not nodes: ...  (works in 1.x and 2.x per the note).")
# 7 propagate_condition
add("The propagate_condition argument of DAGCircuit.substitute_node and substitute_node_with_dag no longer has any effect in 2.0.0 (kept in the signature, scheduled for removal in 3.0). Confirmed: substitute_node_with_dag signature at 2.1.2 still has propagate_condition=None, documented as DEPRECATED.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_transpiler, deprecations_transpiler)","crates/circuit/src/dag_circuit.rs"],
 None,"call",mem(DAG,["substitute_node","substitute_node_with_dag"]),
 "Remove the propagate_condition argument; conditions no longer exist in the data model.")
# 8 Bit / Register -- not confirmed
add("The 2.0 release note says Bit and Register (and subclasses) can no longer be subclassed and the base Bit/Register can no longer be instantiated. NOT CONFIRMED in source: at 2.1.2 crates/circuit/src/bit.rs declares #[pyclass(subclass, name=\"Bit\", ...)] and the Qubit/Clbit pyclasses with the subclass flag, which suggests subclassing is still possible. Recorded as non-locatable.",
 [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml","crates/circuit/src/bit.rs"],None,"environment",None,
 "Do not subclass or directly instantiate Bit/Register; use Qubit, Clbit, QuantumRegister, ClassicalRegister. Do not compare bits with 'is'.",
 True,"Release note and source disagree on subclassing; no locatable pattern emitted. Identity comparison (is) of bits/registers is not locatable.")
# 9 BackendV1 etc
add("The BackendV1 model was removed in 2.0.0 (deprecated 1.2): BackendV1, BackendV2Converter, convert_to_target, BackendPropertyError, BackendConfigurationError and the entire qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, Nduv, models.JobStatus, ...) are gone at 2.1.2 (qiskit/providers/backend_compat.py and qiskit/providers/models absent; names no longer bound in qiskit.providers). BackendSamplerV2/BackendEstimatorV2, transpile, generate_preset_pass_manager, plot_gate_map, plot_error_map and plot_circuit_layout no longer accept BackendV1 backends. Target.target_to_backend_properties was removed.",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","qiskit/providers/__init__.py at 1.2.4 vs 2.1.2"],
 "class_removal","reference",
 mods("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.BackendV2Converter","qiskit.providers.backend_compat","qiskit.providers.convert_to_target","qiskit.providers.models","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError")+[T(f,"target_to_backend_properties") for f in TGT],
 "Migrate to BackendV2: backend.configuration().n_qubits -> backend.num_qubits; .basis_gates -> backend.target.operation_names; .coupling_map -> backend.target.build_coupling_map(); .backend_name -> backend.name (table from the 1.3 BasicSimulator.configuration deprecation note; see https://quantum.cloud.ibm.com/docs/migration-guides/qiskit-backendv1-to-v2). Gate errors/durations go into Target.add_instruction.")
# 10 Provider
add("The abstract classes Provider and ProviderV1 were removed in 2.0.0 (deprecated 1.1). Confirmed: qiskit/providers/provider.py absent at 2.1.2 and names unbound in qiskit.providers.",
 [N+"2.0/remove_provider_abc-87b611c223311a40.yaml"],"class_removal","reference",
 mods("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Remove ProviderV1 from the base classes of the custom provider and implement get_backend yourself, e.g. def get_backend(self, name=None, **kwargs): backends = self.backends(name, **kwargs); raise QiskitBackendNotFoundError if len(backends) != 1; return backends[0] (from the release note).")
# 11 fake V1
add("All BackendV1-based fake backends and their base classes were removed from qiskit.providers.fake_provider in 2.0.0: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (and the backends_v1 subpackage). Confirmed absent at 2.1.2.",
 [N+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml"],"class_removal","reference",
 mods(*["qiskit.providers.fake_provider."+n for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","backends_v1","fake_backend"]]),
 "Use qiskit.providers.fake_provider.GenericBackendV2(num_qubits, ...) which implements BackendV2.run (per the release note).")
# 12 qobj / assembler
add("assemble, Qobj and the assembler were removed in 2.0.0 (deprecated 1.2): qiskit.assemble, qiskit.compiler.assemble, qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig), the qiskit.qobj package (QasmQobj, PulseQobj, QobjHeader, ...) and Instruction.assemble. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result. Confirmed absent at 2.1.2 and qiskit.compiler/__init__ no longer binds assemble.",
 [N+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml",N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)"],"method_removal","reference",
 mods("qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler","qiskit.qobj")+mem(INS,["assemble"]),
 "Pass circuits directly to BackendV2.run or the primitives; Qobj is no longer needed. Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType; After: from qiskit.result import MeasLevel, MeasReturnType (release note).")
# 13 Result positional
add("Result.__init__ no longer accepts positional arguments and qobj_id is no longer a parameter. Confirmed: 1.2.4 signature (self, backend_name, backend_version, qobj_id, job_id, success, results, date=None, status=None, header=None, **kwargs); 2.1.2 signature (self, *, backend_name=None, backend_version=None, job_id=None, success=None, results=None, date=None, status=None, header=None, **kwargs). qobj_id may still be passed as a generic kwarg into metadata.",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)","qiskit/result/result.py"],None,"call",
 [T("qiskit.result.Result","__init__"),T("qiskit.result.result.Result","__init__")],
 "Before: Result('name', 'v1', 'qobj-id', 'job', True, results)\nAfter: Result(backend_name='name', backend_version='v1', job_id='job', success=True, results=results)")
# 14 mitigation
add("The qiskit.result.mitigation module (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator, utils) was removed in 2.0.0 (deprecated 1.3). Confirmed: qiskit/result/mitigation absent at 2.1.2 and names unbound in qiskit.result.",
 [N+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml",N+"1.3/deprecate-mitigation-f5f6ef3233b3d726.yaml"],"class_removal","reference",
 mods("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
 "No alternative in Qiskit; the release note points to the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).")
# 15 primitives V1
add("Primitive V1 implementations and unversioned aliases were removed in 2.0.0 (deprecated 1.2): Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator (alias of BaseEstimatorV1), BaseSampler (alias of BaseSamplerV1). BaseEstimatorV1/BaseSamplerV1 are kept. Confirmed: names no longer bound in qiskit.primitives or qiskit.primitives.base at 2.1.2. Note the V2 classes have a different interface (run(pubs), PrimitiveResult), so the replacement is not a drop-in.",
 [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],"class_removal","reference",
 mods(*["qiskit.primitives."+n for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler"]]+["qiskit.primitives.base.BaseEstimator","qiskit.primitives.base.BaseSampler","qiskit.primitives.estimator.Estimator","qiskit.primitives.sampler.Sampler","qiskit.primitives.backend_estimator.BackendEstimator","qiskit.primitives.backend_sampler.BackendSampler"]),
 "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2 (release note). Call sites must also move to the V2 run(pubs) interface and PrimitiveResult output.",
 True,"The note names the replacement classes but not the V2 call-site changes (pub tuples, result shape); these are not covered by an official before/after.")
# 16 primitive utils
add("qiskit.primitives.utils.init_circuit, init_observable and final_measurement_mapping were removed in 2.0.0. Confirmed: no definitions in qiskit/primitives at 2.1.2.",
 [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],"method_removal","reference",
 mods("qiskit.primitives.utils.init_circuit","qiskit.primitives.utils.init_observable","qiskit.primitives.utils.final_measurement_mapping"),
 "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping (release note).")
# 17 StochasticSwap
add("StochasticSwap and the built-in routing plugin 'stochastic' were removed in 2.0.0 (deprecated 1.3). Confirmed: stochastic_swap.py absent at 2.1.2 and StochasticSwap unbound in transpiler.passes and transpiler.passes.routing. The string routing_method='stochastic' is not locatable.",
 [N+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",N+"1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml"],"class_removal","reference",
 mods("qiskit.transpiler.passes.StochasticSwap","qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap"),
 "transpile(..., routing_method='stochastic') -> routing_method='sabre'; PassManager(StochasticSwap(coupling, 20, 13)) -> PassManager(SabreSwap(backend.target, 'basic')) (1.3 deprecation note). SabreSwap exists at 2.1.2.")
# 18 scheduling passes
add("The legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures were removed in 2.0.0 (AlignMeasures deprecated 1.1). Confirmed absent at 2.1.2 and unbound in qiskit.transpiler.passes[.scheduling[.alignments]]. Replacements exist: ALAPScheduleAnalysis, ASAPScheduleAnalysis, PadDynamicalDecoupling, ConstrainedReschedule.",
 [N+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"class_removal","reference",
 mods(*[p+n for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures"] for p in ["qiskit.transpiler.passes.","qiskit.transpiler.passes.scheduling."]]+["qiskit.transpiler.passes.scheduling.alignments.AlignMeasures"]),
 "AlignMeasures -> ConstrainedReschedule (same function, per the note). ASAPSchedule/ALAPSchedule/DynamicalDecoupling are named as replaced by the *ScheduleAnalysis / PadDynamicalDecoupling passes, which are analysis+padding pairs, not drop-in.",
 True,"No before/after example for ASAPSchedule/ALAPSchedule/DynamicalDecoupling migration in the sources read; the fix depends on how the client used the old pass.")
# 19 CXCancellation, ConvertConditions
add("CXCancellation and ConvertConditionsToIfOps were removed in 2.0.0. CXCancellation(...) is equivalent to InverseCancellation([CXGate()]). ConvertConditionsToIfOps had nothing to convert once Instruction.condition was removed. Confirmed absent at 2.1.2 and unbound in transpiler.passes[.optimization/.utils].",
 [N+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"class_removal","reference",
 mods("qiskit.transpiler.passes.CXCancellation","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.optimization.cx_cancellation","qiskit.transpiler.passes.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"),
 "CXCancellation() -> InverseCancellation([CXGate()]). ConvertConditionsToIfOps: use IfElseOp directly (qc.if_test) to condition operations.")
# 20 pulse passes
add("Pulse/calibration transpiler passes were removed in 2.0.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and rzx_templates (module qiskit.transpiler.passes.calibration is gone). Confirmed absent at 2.1.2. The note spells NormalizeRXAngle as 'NoramlizeRXAngle'; the source name is NormalizeRXAngle.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)"],"class_removal","reference",
 mods("qiskit.transpiler.passes.calibration")+mods(*["qiskit.transpiler.passes."+n for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates"]]+["qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition","qiskit.transpiler.passes.optimization.NormalizeRXAngle","qiskit.transpiler.passes.scheduling.ValidatePulseGates","qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates"]),
 "No replacement (part of the Pulse removal). Remove the passes from pass managers.")
# 21 transpile args
add("Arguments removed in 2.0.0: transpile() and generate_preset_pass_manager() lost inst_map, backend_properties, instruction_durations and timing_constraints; custom (non-Target) basis_gates now raise ValueError. Confirmed at 1.2.4 vs 2.1.2: transpile signature no longer contains these four parameters (removal also shifts positional arguments, e.g. coupling_map moved from index 4 to 3). The pre-2.0 equivalents live on Target.from_configuration(instruction_durations=..., timing_constraints=...). A UserWarning is now raised when coupling_map/basis_gates are given together with a backend, and ValueError for 3+ qubit gates with a custom coupling map.",
 [N+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml","qiskit/compiler/transpiler.py"],
 "optional_param_removal","call",[T(f) for f in TR+GPM],
 "Before: transpile(qc, backend, instruction_durations=d, timing_constraints=t)\nAfter: target = Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=d, timing_constraints=t); transpile(qc, target=target). Custom basis gates: Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, custom_name_mapping={'my_x': XGate()}) (release note). inst_map and backend_properties have no equivalent: add durations/errors with Target.add_instruction.")
# 22 PassManagerConfig / Target.from_configuration
add("inst_map and backend_properties were removed from PassManagerConfig.__init__ and Target.from_configuration in 2.0.0. Confirmed signatures: PassManagerConfig 1.2.4 (initial_layout, basis_gates, inst_map, coupling_map, ..., backend_properties, ...) vs 2.1.2 without them; Target.from_configuration 1.2.4 (basis_gates, num_qubits, coupling_map, inst_map, backend_properties, instruction_durations, ...) vs 2.1.2 without them (positional shift). PassManagerConfig.from_backend with BackendV1 inputs is gone with BackendV1.",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml","qiskit/transpiler/passmanager_config.py","qiskit/transpiler/target.py"],
 "optional_param_removal","call",[T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__"),T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.target.Target","from_configuration")],
 "Delete the inst_map= / backend_properties= arguments; supply per-instruction duration and error through Target.add_instruction and pass the Target.")
# 23 backend_props args in passes
add("Passes and pass-manager builders lost their BackendProperties arguments in 2.0.0: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props), generate_routing_passmanager(backend_properties) and generate_translation_passmanager(backend_props). Confirmed from 1.2.4 vs 2.1.2 signatures (positional shifts included).",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml","qiskit/transpiler/passes/layout/*.py","qiskit/transpiler/preset_passmanagers/common.py"],
 "optional_param_removal","call",
 [T("qiskit.transpiler.passes.DenseLayout","__init__"),T("qiskit.transpiler.passes.VF2Layout","__init__"),T("qiskit.transpiler.passes.VF2PostLayout","__init__"),T("qiskit.transpiler.passes.UnitarySynthesis","__init__"),
  T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")],
 "Pass target=Target(...) carrying the instruction properties instead of backend_prop(s)/properties; for VF2PostLayout call VF2PostLayout(target=target, seed=..., ...) (coupling_map no longer accepted).")
# 24 generate_routing_passmanager seed default
add("The default of generate_routing_passmanager's seed_transpiler changed from None to -1 in 2.0.0. Confirmed from the signature at both tags (1.2.4: backend_properties=None, seed_transpiler=None; 2.1.2: seed_transpiler=-1).",
 [N+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml","qiskit/transpiler/preset_passmanagers/common.py"],
 "default_value_change","call",[T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
 "To keep the old behaviour pass seed_transpiler=None explicitly.",filters={"omits":[{"name":"seed_transpiler","position":5}]})
# 25 pad passes
add("PadDelay and PadDynamicalDecoupling now require either target or durations in 2.0.0, since Instruction.duration no longer exists; without them the pass errors. Signatures are unchanged for PadDynamicalDecoupling (durations=None..., target=None) and PadDelay gained durations=None, so this is a behavioural change. Confirmed from the signatures at both tags; the error behaviour is taken from the release note.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_transpiler)","qiskit/transpiler/passes/scheduling/padding/*.py"],
 None,"call",[T("qiskit.transpiler.passes.PadDelay","__init__"),T("qiskit.transpiler.passes.scheduling.PadDelay","__init__"),T("qiskit.transpiler.passes.scheduling.padding.PadDelay","__init__")],
 "Before: PadDelay(); After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)).",
 filters={"omits":[{"name":"target","position":1},{"name":"durations","position":2}]})
add("PadDynamicalDecoupling now requires either target or durations in 2.0.0 (same note as PadDelay). Signature (durations=None, dd_sequence, qubits, spacing, skip_reset_qubits, pulse_alignment, extra_slack_distribution, target=None) is unchanged between tags.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_transpiler)"],
 None,"call",[T("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__"),T("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","__init__"),T("qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling","__init__")],
 "Pass target=backend.target or durations=InstructionDurations(...).",
 filters={"omits":[{"name":"durations","position":0},{"name":"target","position":7}]})
# 27 timeline drawer
add("qiskit.visualization.timeline_drawer now requires the target argument in 2.0.0 because instructions no longer carry durations. Confirmed: timeline/interface.py draw() at 2.1.2 has target=None and the code path 'if target is None:' follows; docs state target must be specified in Qiskit 2.0.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_visualization)","qiskit/visualization/timeline/interface.py"],
 None,"call",[T("qiskit.visualization.timeline_drawer"),T("qiskit.visualization.timeline.draw"),T("qiskit.visualization.timeline.interface.draw")],
 "Before: timeline_drawer(circuit); After: timeline_drawer(circuit, target=backend.target).",
 filters={"omits":[{"name":"target","position":12}]})
# 28 pulse methods on Target/BackendV2/InstructionProperties
add("Pulse-related members were removed in 2.0.0: Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, calibration; InstructionProperties.calibration (and the calibration constructor argument); BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel. Confirmed: InstructionProperties.__init__ is (duration, error, calibration) at 1.2.4 and (duration, error) at 2.1.2; the Target and BackendV2 methods have no definition at 2.1.2. The release note also lists Target.calibration as a removed attribute; it was not separately verified.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",N+"2.0/remove-pulse-eb43f66499092489.yaml"],
 "method_removal","reference",
 mem(TGT,["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map","calibration"],True)+mem(IP,["calibration"])+mem(BV2,["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"],True)+[T(f,"__init__") for f in IP],
 "No replacement (Pulse removed). Drop calibration= from InstructionProperties(...) calls and remove channel/instruction_schedule_map lookups.")
# 29 GenericBackendV2
add("GenericBackendV2 lost pulse support in 2.0.0: the calibrate_instructions and pulse_channels keyword arguments were removed and its channel methods are gone; a dt keyword was added. Confirmed: 1.2.4 keywords (coupling_map, control_flow, calibrate_instructions, dtm, seed, pulse_channels, noise_info) vs 2.1.2 (coupling_map, control_flow, dtm, dt, seed, noise_info).",
 [N+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml","qiskit/providers/fake_provider/generic_backend_v2.py"],
 "optional_param_removal","call",[T("qiskit.providers.fake_provider.GenericBackendV2","__init__"),T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2","__init__")],
 "Remove calibrate_instructions= and pulse_channels= arguments.")
# 30 BasicSimulator
add("BasicSimulator.configuration and BasicSimulator.run_experiment were removed in 2.0.0, and BasicSimulator can no longer simulate classical control flow driven by c_if/condition. Confirmed: no 'def configuration' or 'def run_experiment' in qiskit/providers/basic_provider at 2.1.2.",
 [N+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",N+"1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml"],
 "method_removal","reference",
 mem(["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],["configuration","run_experiment"]),
 "backend.configuration().n_qubits -> backend.num_qubits; .basis_gates -> backend.target.operation_names; .coupling_map -> backend.target.build_coupling_map(); .backend_name -> backend.name; run_experiment has no replacement (1.3 deprecation note table).")
# 31 QuantumCircuit internals
add("Internal QuantumCircuit helpers were removed in 2.0.0 (deprecated 1.2): cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion. Confirmed: no definitions in quantumcircuit.py at 2.1.2.",
 [N+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"],"method_removal","reference",mem(QC,["cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion"]),
 "No replacement is provided (release note).")
# 32 add_control
add("The internal function qiskit.circuit.add_control.add_control was removed in 2.0.0. Confirmed: qiskit/circuit/add_control.py is absent at 2.1.2 (a private qiskit/circuit/_add_control.py exists).",
 [N+"2.0/private-add_control-2367872c0f7136c4.yaml"],"method_removal","reference",mods("qiskit.circuit.add_control"),
 "Before: add_control(SomeGate(...), ...)\nAfter: SomeGate(...).control(...) using Gate.control.")
# 33 classical function
add("The qiskit.circuit.classicalfunction package (classical_function decorator, ClassicalFunction, BooleanExpression) was removed in 2.0.0; it depended on tweedledum. Confirmed: qiskit/circuit/classicalfunction absent at 2.1.2. BooleanExpression now lives at qiskit/synthesis/boolean/boolean_expression.py (not a public entry point).",
 [N+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],"class_removal","reference",
 mods("qiskit.circuit.classicalfunction"),
 "Use PhaseOracleGate or BitFlipOracleGate to generate circuits from boolean expressions (both exist at 2.1.2: circuit/library/phase_oracle.py, bit_flip_oracle.py). Whether a given ClassicalFunction use maps one-to-one is not documented.",
 True,"Release note gives the replacement classes but no before/after for ClassicalFunction / @classical_function users.")
add("PhaseOracle no longer accepts a synthesizer argument and its expression can only be a str (ClassicalElement no longer supported); it no longer depends on tweedledum. Confirmed: PhaseOracle.__init__ is (expression, synthesizer=None, var_order=None) at 1.2.4 and (expression, var_order=None) at 2.1.2.",
 [N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml","qiskit/circuit/library/phase_oracle.py"],"optional_param_removal","call",
 [T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
 "PhaseOracle('(x0 & x1 | ~x2) & x4') is used exactly as before; drop synthesizer= and pass a string expression.")
# 35 deprecate_function
add("The decorators qiskit.utils.deprecate_function and deprecate_arguments were removed in 2.0.0 (deprecated 0.24). Confirmed absent in qiskit/utils at 2.1.2.",
 [N+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],"method_removal","reference",
 mods("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (release note).")
# 36 qpy
add("qpy.dump defaults and limits changed. In range the default format version rose from 12 (1.2.4) to 15 (2.1.2) so payloads are no longer readable by older Qiskit; use_symengine default changed True -> False; QPY_COMPATIBILITY_VERSION rose from 10 to 13, so dump(version=10..12) can no longer be emitted; dump no longer serializes ScheduleBlock programs; qpy.load raises MissingOptionalLibrary for symengine/sympy-based payloads (QPY <= 12) when the library is not installed, and loading ScheduleBlock payloads raises QpyError. Confirmed from qiskit/qpy/common.py and interface.py at both tags.",
 [N+"1.3/add-qpy-v13-3b22ae33045af6c1.yaml",N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",N+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml",N+"2.1/annotation-frameworkd-d9f86b90720359b5.yaml","qiskit/qpy/interface.py"],
 "default_value_change","call",[T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump"),T("qiskit.qpy.load"),T("qiskit.qpy.interface.load")],
 "To stay readable by older Qiskit pass version=13 (minimum emitted by 2.x; 13 is loadable by 1.3/1.4) explicitly; install symengine (0.11.0 or 0.13.0) to load QPY v10-12 payloads that use it.")
# 37 sympify
add("sympy and symengine are no longer required dependencies: ParameterExpression.sympify now returns a sympy expression (previously symengine) and raises MissingOptionalLibrary when sympy is missing; qiskit.visualization.array_to_latex, TemplateOptimization and SparsePauliOp.simplify with parameterized coefficients also need sympy. Taken from the 2.0 and 2.1 release notes.",
 [N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",N+"2.1/no-sympy-19687d5ca814042c.yaml",N+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"],
 None,"call",[T("qiskit.circuit.ParameterExpression","sympify",True),T("qiskit.circuit.parameterexpression.ParameterExpression","sympify",True),T("qiskit.visualization.array_to_latex")],
 "Install sympy explicitly. To get a symengine object use symengine.sympify(expr.sympify()) (release note).")
# 38 environment
add("Environment requirements changed: Python >=3.9 required from 1.3 (3.8 dropped); 64-bit only from 2.0 (Linux i686 and 32-bit Windows unsupported); Rust >=1.79 to build from source; python-dateutil no longer installed as a dependency (2.1); sympy and symengine no longer installed by default (2.0/2.1); tweedledum no longer used (2.0). Python 3.9 is deprecated in 2.1 (removal planned in 2.3).",
 [N+"1.3/py3.9-min-now-c9781484a0eb288e.yaml",N+"2.0/64-bit-only-4132f330ec7804b3.yaml",N+"2.0/bump-msrv-f655886d03b493f2.yaml",N+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",N+"2.1/no-sympy-19687d5ca814042c.yaml",N+"2.1/deprecate-3.9-b0c1d363a38cafbd.yaml"],
 None,"environment",None,
 "Use a 64-bit Python >=3.9; install python-dateutil, sympy or symengine yourself if the client imports them directly.")
# 39 stage plugins
add("Translation stage plugins must now respect gate directionality of the Target (previously transpile added fix-up passes), the preset pass managers no longer populate the pre_optimization stage, and the plugin stage names 'default' for routing and translation are reserved (default routing/translation method is now 'default', an alias of 'sabre'/'translator'). generate_pre_op_passmanager is deprecated (still present at 2.1.2). Taken from the release notes.",
 [N+"2.0/translation-direction-40059e267f77e178.yaml",N+"2.0/default-routing-e63e1bf5a1a78891.yaml",N+"2.0/default-translation-stage-9d0335e354751af0.yaml"],
 None,"subclass",[T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"),T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePluginManager")],
 "Append pm.append(GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)) to translation plugin pass managers that do not already guarantee directionality (release note example). Pin routing_method='sabre' / translation_method='translator' to keep the old defaults.")
# 40 ProductFormula
add("The atomic_evolution argument of ProductFormula and subclasses (LieTrotter, SuzukiTrotter, QDrift) has a new signature in 1.3/2.0: it now receives an existing circuit and appends the evolution of a Pauli and time to it, instead of taking a Pauli and time and returning a circuit. LieTrotter and SuzukiTrotter no longer wrap each evolved term into a gate, so decompose levels shift (wrap=True restores wrapping). Confirmed: ProductFormula.__init__ keeps atomic_evolution=None, wrap=False at both tags; the callable contract change is from the notes.",
 [N+"1.3/product-formula-improvements-1bc40650151cf107.yaml",N+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml"],
 None,"call",[T(p+n,"__init__") for p in ["qiskit.synthesis.","qiskit.synthesis.evolution."] for n in ["ProductFormula","LieTrotter","SuzukiTrotter","QDrift"]],
 "Rewrite atomic_evolution callables to def atomic_evolution(circuit, pauli, time): circuit.append(<evolution of pauli over time>, ...). Remove one .decompose() level or pass wrap=True if the circuit relied on wrapped gates (release note). The new callable signature (arguments for the sparse-observable variant) is only partly documented.",
 True,"The note does not give a before/after for the atomic_evolution callable; how to port depends on the client's callable.")
# 41 SolovayKitaev
add("SolovayKitaev default recursion_degree changed from 3 to 5 in 2.1 (and defaults of depth=12 / reps=5 in related classes); the basic-approximation serialization format moved from .npy to a Rust (bincode) format, legacy files can still be loaded. Confirmed from SolovayKitaev.__init__: 1.2.4 (recursion_degree=3, basic_approximations=None) vs 2.1.2 (recursion_degree=5, basic_approximations=None, *, basis_gates=None, depth=12).",
 [N+"2.1/sk-rust-cfd5b85115e7e858.yaml","qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],
 "default_value_change","call",[T("qiskit.transpiler.passes.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev","__init__")],
 "Pass recursion_degree=3 explicitly to keep the old default.",filters={"omits":[{"name":"recursion_degree","position":0}]})
# 42 circuit drawers
add("The default of idle_wires in circuit_drawer changed from True to 'auto' in 2.0.0: wires without instructions are now hidden when the circuit has a layout. Confirmed: circuit_visualization.py at 2.1.2 resolves default_idle_wires = config.get('circuit_idle_wires', 'auto') and branches on idle_wires == 'auto'; the signature default stays None.",
 [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml","qiskit/visualization/circuit/circuit_visualization.py"],
 "default_value_change","call",[T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
 "Pass idle_wires=True to display all wires as before.",filters={"omits":[{"name":"idle_wires","position":10}]})
add("The default of idle_wires in QuantumCircuit.draw changed from True to 'auto' in 2.0.0 (same change as circuit_drawer).",
 [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],"default_value_change","call",mem(QC,["draw"]),
 "Pass idle_wires=True to display all wires as before.",filters={"omits":[{"name":"idle_wires","position":9}]})
# 44 misc behaviours
add("QuantumCircuit.measure_active now names the classical register it creates 'meas' instead of 'measure'. Behaviour change from the 2.0 release note.",
 [N+"2.0/closes_12345-2356fd2d919e3f4a.yaml"],None,"call",mem(QC,["measure_active"],True),
 "Update code that looks up the 'measure' register by name to 'meas'.")
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit, not a BlueprintCircuit (2.0.0). Behaviour change from the release note (#13535).",
 [N+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"],None,"call",mem(["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"],["copy_empty_like"]),
 "Use BlueprintCircuit.copy() if a BlueprintCircuit is needed.")
add("QuantumVolume generates different circuits for a given seed since 1.3 (new internal random number generator). Behaviour change from the 1.3 release note.",
 [N+"1.3/add-qv-function-a8990e248d5e7e1a.yaml"],None,"call",[T("qiskit.circuit.library.QuantumVolume","__init__"),T("qiskit.circuit.library.quantum_volume.QuantumVolume","__init__")],
 "For exact reproduction generate with the previous release and export via qpy.dump (release note).")
add("transpile, generate_preset_pass_manager and PassManagerConfig gained qubits_initially_zero (default True): transpile now assumes qubits start in |0>, which HighLevelSynthesis may exploit (1.3). Confirmed: parameter added at the end of transpile(), PassManagerConfig.__init__ and generate_translation_passmanager signatures at 2.1.2.",
 [N+"1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml","qiskit/compiler/transpiler.py"],
 "optional_param_addition","call",[T(f) for f in TR+GPM],
 "Pass qubits_initially_zero=False to avoid the assumption.",filters={"omits":[{"name":"qubits_initially_zero","position":None}]})
# 48 BackendV2 implementers/ DAG mutation
add("DAGNode objects are no longer shared references (1.3): DAGCircuit returns freshly created nodes, so identity checks (is) fail and in-place mutation such as node.op = new_op no longer updates the DAG. Behaviour change; not statically locatable by a pattern without matching every DAG node access.",
 [N+"1.3/dag-oxide-60b3d7219cb21703.yaml",N+"2.0/unitary-gate-rs-e51f0928d053accd.yaml"],None,"environment",None,
 "for node in dag.op_nodes(): node.op = new_op -> dag.substitute_node(node, new_op); also dag.substitute_node_with_dag, dag.contract_node (release note).",
 True,"Recorded without a pattern: node.op assignment is a generic attribute write and would match unrelated code.")
json.dump({"breaking_changes":bcs},open("work/bc_final_list.json","w"),indent=2,ensure_ascii=False)
print(len(bcs))
