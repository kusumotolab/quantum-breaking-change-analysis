import json
BCS=[]
RN="releasenotes/notes/2.0/"
def T(fqn, member=None, unc=None):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    elif unc is not None: d["uncertain"]=unc
    return d
def eps(fqns, member=None, unc=None):
    return [T(f,member,unc) for f in fqns]
def add(desc, refs, bct, typ, targets, adapt, flag=False, info="", filt=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filt: co["argFilters"]=filt
    BCS.append({"Id":len(BCS),"BC_description":desc,"Reference":refs,"bc_type":bct,"Changed_object":co,
                "Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":info})
def mods(*names): return [T(n) for n in names]

QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
DC=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
INS=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"]
GT=["qiskit.circuit.Gate","qiskit.circuit.gate.Gate"]
TGT=["qiskit.transpiler.Target","qiskit.transpiler.target.Target"]
TR=["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"]
GPM=["qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]
PMC=["qiskit.transpiler.PassManagerConfig","qiskit.transpiler.passmanager_config.PassManagerConfig"]
NOPULSE="Qiskit 2.0 removed Pulse with no replacement in Qiskit (the notes point to Qiskit versions < 2.0 for pulse use; the Qiskit Dynamics migration is on hold)."
NOMIG="Upstream gives no migration; the fix depends on how the client used the removed API."

add("Qiskit Pulse was completely removed in 2.0.0 (deprecated in 1.3): the whole qiskit.pulse package is gone at 2.2.0 (qiskit/pulse absent from the tree, no shim).",
    [RN+"remove-pulse-eb43f66499092489.yaml [upgrade]","git ls-tree 2.2.0 qiskit/ (no pulse dir)"],None,"reference",mods("qiskit.pulse"),
    "No in-Qiskit replacement. Remove pulse-based code or stay on Qiskit <2.0 for it. "+NOPULSE,True,NOMIG)
add("Pulse drawing (qiskit.visualization.pulse_drawer and the pulse_v2 package) was removed in 2.0.0.",
    [RN+"remove-pulse-eb43f66499092489.yaml [upgrade_visualization]","git diff 1.4.4 2.2.0 -- qiskit/visualization/__init__.py (pulse_drawer import dropped)"],"alias_removal","reference",
    mods("qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_v2"),"No replacement. Remove pulse drawer calls.",True,NOMIG)
add("qiskit.scheduler (schedule_circuit, sequence, ScheduleConfig, lowering) was removed in 2.0.0 together with Pulse.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_misc]","git ls-tree 2.2.0 qiskit/ (no scheduler dir)"],None,"reference",
    mods("qiskit.scheduler"),"No replacement. Remove usage.",True,NOMIG)
add("The functions schedule and sequence were removed from qiskit.compiler and from the top-level qiskit namespace in 2.0.0 (deprecated in 1.3); they translated circuits to pulse schedules.",
    [RN+"remove-schedule-sequence-a6249577da8d1c86.yaml","git diff 1.4.4 2.2.0 -- qiskit/__init__.py qiskit/compiler/__init__.py"],"method_removal","reference",
    mods("qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer"),
    "No replacement ('no proposed alternative' upstream). Remove the calls.",True,"Upstream proposes no alternative.")
add("assemble and the assembler module were removed in 2.0.0 (deprecated 1.2): qiskit.assemble, qiskit.compiler.assemble, qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig) and Instruction.assemble. Parameter binding via assemble is covered by QuantumCircuit.assign_parameters.",
    [RN+"remove-assemble-2d5d9cea4ca504f5.yaml","releasenotes/notes/1.2/deprecate_assemble-67486b4d0a8d4f96.yaml"],"method_removal","reference",
    mods("qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler")+eps(INS,"assemble",True),
    "Before: qobj = assemble(circuits, backend, shots=1024)  After: run circuits via primitives (BackendSamplerV2/StatevectorSampler) or backend.run(circuit); for parameter binding use qc.assign_parameters({...}).",False)
add("The qiskit.qobj package (Qobj, QasmQobj, PulseQobj and related classes) was removed in 2.0.0. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]","git ls-tree 2.2.0 qiskit/ (no qobj dir)"],None,"reference",mods("qiskit.qobj"),
    "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType  After: from qiskit.result import MeasLevel, MeasReturnType. Other Qobj classes have no replacement; use QPY or OpenQASM.",False)
add("qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, Nduv, GateProperties, ...) and the exceptions BackendPropertyError/BackendConfigurationError were removed in 2.0.0 with BackendV1.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_providers]"],None,"reference",
    mods("qiskit.providers.models","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError"),
    "Use BackendV2 and its Target: backend.target holds per-instruction errors/durations; individual configuration values are attributes of the backend. For JobStatus use qiskit.providers.JobStatus.",False)
add("BackendV1 was removed in 2.0.0 (deprecated 1.2). transpile/generate_preset_pass_manager, BackendSamplerV2/BackendEstimatorV2 and plot_gate_map/plot_error_map/plot_circuit_layout no longer accept BackendV1 objects.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","releasenotes/notes/1.2/backendv1-d0d0642ed38fed3c.yaml"],"class_removal","reference",
    mods("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1"),
    "Before: class MyBackend(BackendV1)  After: class MyBackend(BackendV2) providing a target property (see https://qisk.it/backendV1-to-V2), or build a Target directly.",False)
add("BackendV2Converter, convert_to_target and the module qiskit.providers.backend_compat were removed in 2.0.0.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","git diff 1.4.4 2.2.0 -- qiskit/providers/__init__.py"],"class_removal","reference",
    mods("qiskit.providers.BackendV2Converter","qiskit.providers.convert_to_target","qiskit.providers.backend_compat"),
    "No converter remains; construct a BackendV2/Target directly.",True,"The notes name no replacement for convert_to_target; fix depends on how the client built its Target.")
add("The abstract base classes Provider and ProviderV1 were removed in 2.0.0 (deprecated 1.1).",
    [RN+"remove_provider_abc-87b611c223311a40.yaml"],"class_removal","reference",
    mods("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
    "Before: class MyProvider(ProviderV1): ...  After: class MyProvider: ... (drop the base class) and add a get_backend(self, name=None, **kwargs) method that calls self.backends(name, **kwargs) and raises QiskitBackendNotFoundError for 0 or >1 matches.",False)
FP="qiskit.providers.fake_provider."
add("All BackendV1-based fake backends were removed from qiskit.providers.fake_provider in 2.0.0: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (and the modules backends_v1, fake_backend, fake_qasm_backend, fake_pulse_backend, utils.backend_converter, utils.json_decoder).",
    [RN+"remove-fake-v1-backends-b66bc47886702904.yaml","git diff 1.4.4 2.2.0 --name-status -- qiskit/providers/fake_provider"],"class_removal","reference",
    mods(*[FP+n for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","backends_v1","fake_backend","fake_qasm_backend","fake_pulse_backend","fake_openpulse_2q","fake_openpulse_3q","fake_1q","utils.backend_converter","utils.json_decoder"]]),
    "Use GenericBackendV2: Before: backend = Fake5QV1()  After: backend = GenericBackendV2(num_qubits=5).",False)
add("qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utils) was removed in 2.0.0 (deprecated 1.3).",
    [RN+"remove-result-mitigators-e9b97fb2f9349b1c.yaml"],"class_removal","reference",
    mods("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
    "No alternative in Qiskit; use the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).",False)
PR="qiskit.primitives."
add("The V1 primitive implementations and non-versioned aliases were removed in 2.0.0 (deprecated 1.2): Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler (and modules estimator, sampler, backend_estimator, backend_sampler). BaseEstimatorV1/BaseSamplerV1 are kept.",
    [RN+"remove-v1-primitive-impl-65ef9518013a1778.yaml","git diff 1.4.4 2.2.0 -- qiskit/primitives/__init__.py"],"class_removal","reference",
    mods(*[PR+n for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler","base.BaseEstimator","base.BaseSampler"]]),
    "Before: from qiskit.primitives import Estimator, Sampler, BackendEstimator, BackendSampler  After: StatevectorEstimator, StatevectorSampler, BackendEstimatorV2, BackendSamplerV2 (V2 call style: estimator.run([(circuit, observable)]) / sampler.run([circuit]); results are PubResult based, not V1 EstimatorResult). BaseEstimator->BaseEstimatorV1 (or BaseEstimatorV2), BaseSampler->BaseSamplerV1.",False)
add("Modules under qiskit.primitives.base were renamed with a _v1 suffix at 2.0: base_primitive->base_primitive_v1, base_result->base_result_v1, estimator_result->estimator_result_v1, sampler_result->sampler_result_v1, validation->validation_v1. Old import paths no longer resolve (EstimatorResult/SamplerResult remain exported from qiskit.primitives).",
    ["git diff -M 1.4.4 2.2.0 --name-status -- qiskit/primitives/base","git diff 1.4.4 2.2.0 -- qiskit/primitives/__init__.py"],None,"reference",
    mods(*[PR+"base."+n for n in ["base_primitive","base_result","estimator_result","sampler_result","validation"]]),
    "Before: from qiskit.primitives.base.estimator_result import EstimatorResult  After: from qiskit.primitives import EstimatorResult (or ...base.estimator_result_v1).",False)
add("The primitive V1 helper functions init_circuit, init_observable and final_measurement_mapping were removed from qiskit.primitives.utils in 2.0.0.",
    [RN+"remove-v1-primitive-impl-65ef9518013a1778.yaml","git grep 1.4.4 qiskit/primitives/utils.py"],"method_removal","reference",
    mods(PR+"utils.init_circuit",PR+"utils.init_observable",PR+"utils.final_measurement_mapping"),
    "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout (or mthree.utils.final_measurement_mapping).",False)
add("qiskit.circuit.classicalfunction (classical_function, ClassicalFunction, BooleanExpression, ClassicalElement) was removed in 2.0.0; it depended on tweedledum.",
    [RN+"remove_classical_function-7d9057bc5c77d268.yaml",RN+"boolean_expression_update-39c19edbbe71ba0d.yaml"],None,"reference",
    mods("qiskit.circuit.classicalfunction"),
    "Use PhaseOracleGate / BitFlipOracleGate (qiskit.circuit.library) to build circuits from boolean expressions.",False)
add("The module qiskit.circuit.add_control (function add_control) was made private (qiskit/circuit/_add_control.py) and removed from the public API in 2.0.0.",
    [RN+"private-add_control-2367872c0f7136c4.yaml","git diff -M 1.4.4 2.2.0 --name-status -- qiskit/circuit"],"method_removal","reference",
    mods("qiskit.circuit.add_control"),
    "Before: add_control(SomeGate(...), num_ctrl_qubits, ...)  After: SomeGate(...).control(num_ctrl_qubits, ...)",False)
add("QuantumCircuit.cast, cls_instances, cls_prefix, cbit_argument_conversion and qbit_argument_conversion were removed in 2.0.0 (deprecated 1.2). They were internal helpers.",
    [RN+"remove-circuit-cruft-30740668cf2f04e0.yaml"],"method_removal","call",
    [T(c,m,u) for c in QC for m,u in [("cast",False),("cls_instances",True),("cls_prefix",True),("cbit_argument_conversion",True),("qbit_argument_conversion",True)]],
    "No replacement is provided; remove usage.",False)
add("Instruction/Gate duration and unit attributes were removed in 2.0.0 (deprecated 1.3). Durations come from the Target.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"],"field_removal","reference",
    [T(c,m,False) for c in INS+GT for m in ("duration","unit")],
    "Take instruction durations from backend.target (InstructionProperties.duration, seconds); to experiment set Target durations instead of Instruction.duration.",False)
add("Instruction.__init__ no longer accepts duration= and unit= (removed 2.0.0; positional signature is now (name, num_qubits, num_clbits, params, label=None), so a 5th positional argument is now the label).",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","git show 1.4.4/2.2.0:qiskit/circuit/instruction.py"],"optional_param_removal","call",
    eps(INS,"__init__"),"Drop duration/unit arguments; pass label by keyword.",False)
add("Instruction.condition / Gate.condition attribute was removed in 2.0.0 (deprecated 1.3); use control-flow operations such as IfElseOp.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml"],"field_removal","reference",
    [T(c,"condition",False) for c in INS+GT],
    "Before: qc.x(0).c_if(0, 1)  After: with qc.if_test((qc.clbits[0], True)): qc.x(0)",False)
add("Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed in 2.0.0 (deprecated 1.3).",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml"],"method_removal","call",
    [T(c,m,True) for c in INS+GT+["qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"] for m in ("c_if","condition_bits")],
    "Before: qc.x(0).c_if(0, 1)  After: with qc.if_test((qc.clbits[0], True)): qc.x(0)",False)
add("The unused dag keyword of DAGNode constructors (DAGOpNode, DAGInNode, DAGOutNode) was removed in 2.0.0 (deprecated 1.4); the Rust signature at 2.2.0 is (op, qargs=None, cargs=None) with no dag.",
    [RN+"removal_13022-13f237b337e3d5fb.yaml","crates/circuit/src/dag_node.rs @1.4.4 vs @2.2.0"],"optional_param_removal","call",
    [T(f"qiskit.dagcircuit.{n}","__init__") for n in ("DAGOpNode","DAGInNode","DAGOutNode","DAGNode")]+[T(f"qiskit.dagcircuit.dagnode.{n}","__init__") for n in ("DAGOpNode","DAGInNode","DAGOutNode","DAGNode")],
    "Before: DAGOpNode(op, qargs, cargs, dag=dag)  After: DAGOpNode(op, qargs, cargs)",False,"",{"keywords":["dag"]})
add("DAGNode.sort_key was removed in 2.0.0 (deprecated 1.4); sort_key no longer exists in crates/circuit dag_node.rs at 2.2.0.",
    [RN+"remove-deprecated-sort-key-8921c52db826c8ba.yaml"],"field_removal","reference",
    [T(n,"sort_key",False) for n in ["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode"]],
    "Reproduce from a node: str(node.wire) for DAGInNode/DAGOutNode, else ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)).",False)
add("Pulse calibrations were removed from circuits and DAGs in 2.0.0: QuantumCircuit.calibrations, has_calibration_for, add_calibration; DAGCircuit.calibrations and has_calibration_for; DAGDependency.calibrations.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_circuits]"],"field_removal","reference",
    [T(c,m,True) for c in QC for m in ("calibrations","has_calibration_for","add_calibration")]+[T(c,m,True) for c in DC for m in ("calibrations","has_calibration_for")]+[T(c,"calibrations",True) for c in ["qiskit.dagcircuit.DAGDependency","qiskit.dagcircuit.dagdependency.DAGDependency"]],
    "No replacement (Pulse removed). Delete usages.",True,NOMIG)
TP="qiskit.transpiler.passes."
def passes(names, sub):
    out=[]
    for n,mod in names:
        out+= [TP+n, TP+sub+"."+n, TP+sub+"."+mod]
    return mods(*out)
add("Legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures and ConvertConditionsToIfOps were removed in 2.0.0.",
    [RN+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"class_removal","reference",
    passes([("ASAPSchedule","asap"),("ALAPSchedule","alap"),("DynamicalDecoupling","dynamical_decoupling")],"scheduling")+mods(TP+"AlignMeasures",TP+"scheduling.AlignMeasures",TP+"scheduling.alignments.align_measures",TP+"ConvertConditionsToIfOps",TP+"utils.ConvertConditionsToIfOps",TP+"utils.convert_conditions_to_if_ops"),
    "ASAPSchedule->ASAPScheduleAnalysis (+PadDelay), ALAPSchedule->ALAPScheduleAnalysis (+PadDelay), DynamicalDecoupling->PadDynamicalDecoupling, AlignMeasures->ConstrainedReschedule; ConvertConditionsToIfOps: use IfElseOp directly. The new Pad* passes need target= or durations=.",False)
add("StochasticSwap and the routing plugin 'stochastic' were removed in 2.0.0 (deprecated 1.3); routing_method='stochastic' now fails.",
    [RN+"remove-stochastic-swap-88e2d6be4c0d5713.yaml"],"class_removal","reference",
    mods(TP+"StochasticSwap",TP+"routing.StochasticSwap",TP+"routing.stochastic_swap"),
    "Before: transpile(qc, routing_method='stochastic', ...)  After: transpile(qc, routing_method='sabre', ...); SabreSwap instead of StochasticSwap.",False)
add("CXCancellation was removed in 2.0.0.",[RN+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"],"class_removal","reference",
    mods(TP+"CXCancellation",TP+"optimization.CXCancellation",TP+"optimization.cx_cancellation","qiskit.transpiler.CXCancellation"),
    "Before: CXCancellation()  After: InverseCancellation([CXGate()])",False)
add("Pulse/calibration transpiler passes were removed in 2.0.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates, and the package transpiler.passes.calibration.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"],"class_removal","reference",
    mods(*[TP+n for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","calibration","rzx_templates","scheduling.ValidatePulseGates","scheduling.alignments.pulse_gate_validation","optimization.EchoRZXWeylDecomposition","optimization.echo_rzx_weyl_decomposition","optimization.NormalizeRXAngle","optimization.normalize_rx_angle"]]),
    "No replacement (Pulse removed).",True,NOMIG)
add("The decorators deprecate_function and deprecate_arguments were removed from qiskit.utils in 2.0.0.",
    [RN+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml","git diff 1.4.4 2.2.0 -- qiskit/utils/__init__.py"],"method_removal","reference",
    mods("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
    "deprecate_function -> deprecate_func; deprecate_arguments -> deprecate_arg.",False)
add("Modules qiskit.utils.multiprocessing and qiskit.utils.deprecate_pulse were deleted (not mentioned in release notes). local_hardware_info and is_main_process are still exported from qiskit.utils.",
    ["git diff --name-status 1.4.4 2.2.0 -- qiskit/utils","git show 2.2.0:qiskit/utils/__init__.py"],None,"reference",
    mods("qiskit.utils.multiprocessing","qiskit.utils.deprecate_pulse"),
    "Before: from qiskit.utils.multiprocessing import local_hardware_info  After: from qiskit.utils import local_hardware_info",False)
add("The submodules qiskit.circuit.bit, qiskit.circuit.register, qiskit.circuit.quantumregister and qiskit.circuit.classicalregister were deleted in 2.0.0 when Bit/Register were moved to Rust; no shim exists at 2.2.0, so imports from those paths fail. Bit, Register, Qubit, Clbit, QuantumRegister, ClassicalRegister, AncillaRegister are importable from qiskit.circuit. Bit/Register identity (is) is no longer guaranteed.",
    [RN+"add-bit-register-rust-979dd113aefb3563.yaml","git diff --name-status 1.4.4 2.2.0 -- qiskit/circuit","git show 2.2.0:qiskit/circuit/__init__.py"],None,"import",
    mods("qiskit.circuit.bit","qiskit.circuit.register","qiskit.circuit.quantumregister","qiskit.circuit.classicalregister"),
    "Before: from qiskit.circuit.quantumregister import QuantumRegister, Qubit  After: from qiskit.circuit import QuantumRegister, Qubit. Replace 'a is b' comparisons of bits/registers with ==.",False)
add("The module qiskit.circuit.library.standard_gates.multi_control_rotation_gates (functions mcrx, mcry, mcrz) was deleted (not in release notes).",
    ["git diff --name-status 1.4.4 2.2.0 -- qiskit/circuit/library/standard_gates"],"method_removal","reference",
    mods("qiskit.circuit.library.standard_gates.multi_control_rotation_gates"),
    "Use the QuantumCircuit.mcrx/mcry/mcrz methods (present at 2.2.0).",True,"Replacement semantics not verified against the deleted module-level functions.")
add("Python modules qiskit.synthesis.discrete_basis.gate_sequence (GateSequence) and commutator_decompose were deleted (Solovay-Kitaev moved to Rust); not documented as a removal.",
    ["git diff --name-status 1.4.4 2.2.0 -- qiskit/synthesis/discrete_basis","commit 892b369ea Oxidize the Solovay Kitaev algorithm (#14203)"],None,"reference",
    mods("qiskit.synthesis.discrete_basis.gate_sequence","qiskit.synthesis.discrete_basis.commutator_decompose"),
    "No Python replacement identified.",True,"No migration found in notes or commit; GateSequence is now a Rust-internal struct.")
BV2=["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"]
add("BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel and control_channel were removed in 2.0.0 (Pulse removal).",
    [RN+"remove-pulse-eb43f66499092489.yaml [upgrade_providers]"],"method_removal","reference",
    [T(c,m,True) for c in BV2 for m in ("instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel")],
    "No replacement (Pulse removed).",True,NOMIG)
add("Target pulse/calibration API removed in 2.0.0: methods has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, and the function qiskit.transpiler.target.target_to_backend_properties.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler]"],"method_removal","reference",
    [T(c,m,True) for c in TGT for m in ("has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map")]+mods("qiskit.transpiler.target.target_to_backend_properties"),
    "No replacement (Pulse / BackendProperties removed).",True,NOMIG)
add("InstructionProperties no longer has a calibration constructor argument or attribute (removed 2.0.0).",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal","reference",
    [T("qiskit.transpiler.InstructionProperties","calibration",False),T("qiskit.transpiler.target.InstructionProperties","calibration",False)],
    "Drop calibration=; no replacement.",True,NOMIG)
add("GenericBackendV2 no longer accepts calibrate_instructions (removed 2.0.0 with Pulse; keyword-only parameter).",
    [RN+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml","git show 1.4.4/2.2.0:qiskit/providers/fake_provider/generic_backend_v2.py"],"optional_param_removal","call",
    eps(["qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],"__init__"),
    "Drop calibrate_instructions=.",False,"",{"keywords":["calibrate_instructions"]})
add("GenericBackendV2 no longer accepts pulse_channels (removed 2.0.0 with Pulse; keyword-only parameter).",
    [RN+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml","git show 1.4.4/2.2.0:qiskit/providers/fake_provider/generic_backend_v2.py"],"optional_param_removal","call",
    eps(["qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],"__init__"),
    "Drop pulse_channels=.",False,"",{"keywords":["pulse_channels"]})
add("BasicSimulator.configuration and BasicSimulator.run_experiment were removed in 2.0.0. BasicSimulator can no longer simulate classical control flow based on c_if/condition.",
    [RN+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_providers]"],"method_removal","call",
    [T(c,m,u) for c in ["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"] for m,u in (("configuration",False),("run_experiment",True))],
    "Before: backend.configuration().n_qubits  After: backend.target.num_qubits / attributes on the backend; run_experiment(QasmQobjExperiment) has no replacement (use backend.run(circuit)).",False)
for kw,desc,adapt in [("inst_map","Pulse inst_map","Drop inst_map."),
                      ("backend_properties","BackendProperties","Put per-gate errors/durations into a Target (Target.add_instruction) and pass target=."),
                      ("instruction_durations","instruction_durations (deprecated 1.3)","Build a Target via Target.from_configuration(..., instruction_durations=...) and pass target=."),
                      ("timing_constraints","timing_constraints (deprecated 1.3)","Build a Target via Target.from_configuration(..., timing_constraints=...) and pass target=.")]:
    add(f"transpile() and generate_preset_pass_manager() no longer accept {kw} ({desc}); removed in 2.0.0 and absent from both signatures at 2.2.0. Passing it now raises TypeError.",
        [RN+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",RN+"remove-backend-props-transpiler-64aa771784084313.yaml",RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml","git show 1.4.4/2.2.0:qiskit/compiler/transpiler.py"],"optional_param_removal","call",
        eps(TR+GPM),adapt,False,"",{"keywords":[kw]})
add("Custom basis gates via the basis_gates argument of transpile/generate_preset_pass_manager (gates not known to the backend/Target) now raise ValueError (2.0.0); plus a UserWarning when coupling_map/basis_gates is combined with a backend and a ValueError for gates on >=3 qubits with a custom coupling_map.",
    [RN+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml [upgrade_transpiler]"],None,"call",eps(TR+GPM),
    "Before: transpile(qc, basis_gates=['my_x','cx'])  After: target = Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, custom_name_mapping={'my_x': XGate()}); transpile(qc, target=target)",True,"Exact trigger condition (which gate names count as custom) not verified from source; locate broadly.")
add("PassManagerConfig no longer accepts inst_map (removed 2.0.0); inst_map was the 3rd positional parameter, so later positional arguments shift.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml","git show 1.4.4/2.2.0:qiskit/transpiler/passmanager_config.py"],"optional_param_removal","call",
    eps(PMC,"__init__"),"Drop inst_map; pass later arguments by keyword.",False,"",{"keywords":["inst_map"]})
add("PassManagerConfig no longer accepts backend_properties (removed 2.0.0).",
    [RN+"remove-backend-props-transpiler-64aa771784084313.yaml","git show 1.4.4/2.2.0:qiskit/transpiler/passmanager_config.py"],"optional_param_removal","call",
    eps(PMC,"__init__"),"Provide a Target via target= instead.",False,"",{"keywords":["backend_properties"]})
add("Target.from_configuration no longer accepts inst_map or backend_properties (removed 2.0.0); both were positional parameters before instruction_durations, so positional calls shift.",
    [RN+"remove-backend-props-transpiler-64aa771784084313.yaml","git show 1.4.4/2.2.0:qiskit/transpiler/target.py"],"optional_param_removal","call",
    eps(TGT,"from_configuration"),"Drop inst_map/backend_properties; add errors/durations with Target.add_instruction or instruction_durations=.",False)
add("generate_routing_passmanager lost its backend_properties parameter (2.0.0); generate_translation_passmanager lost backend_props. Positional callers shift.",
    [RN+"remove-backend-props-transpiler-64aa771784084313.yaml","git show 1.4.4/2.2.0:qiskit/transpiler/preset_passmanagers/common.py"],"optional_param_removal","call",
    eps(["qiskit.transpiler.preset_passmanagers.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.generate_translation_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"]),
    "Drop the argument; supply properties through target.",False)
add("Layout/synthesis passes dropped backend-properties arguments in 2.0.0: DenseLayout (backend_prop), VF2Layout (properties), VF2PostLayout (properties and coupling_map; target is now the only constraint source), UnitarySynthesis (backend_props). Positional callers shift.",
    [RN+"remove-backend-props-transpiler-64aa771784084313.yaml","git show 1.4.4/2.2.0 of the four pass files"],"optional_param_removal","call",
    eps([TP+n for n in ("DenseLayout","VF2Layout","VF2PostLayout","UnitarySynthesis")]+[TP+"layout."+n for n in ("DenseLayout","VF2Layout","VF2PostLayout")]+[TP+"synthesis.UnitarySynthesis"],"__init__"),
    "Before: VF2PostLayout(target, coupling_map, properties)  After: VF2PostLayout(target=target). Before: DenseLayout(cm, backend_prop)  After: DenseLayout(cm, target=target).",False)
add("Result no longer accepts positional constructor arguments (2.0.0, signature is now keyword-only: backend_name, backend_version, job_id, success, results, date, status, header, **kwargs); qobj_id is no longer interpreted.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]","git show 1.4.4/2.2.0:qiskit/result/result.py"],"param_reordering","call",
    eps(["qiskit.result.Result","qiskit.result.result.Result"],"__init__"),"Before: Result(name, ver, qobj_id, job_id, ...)  After: Result(backend_name='name', ...)",False)
add("PadDelay and PadDynamicalDecoupling now need either target or durations at construction (2.0.0); Instruction.duration is gone and source raises when neither is given (base_padding.py: 'if not self.target and not self.durations').",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]","git show 2.2.0:qiskit/transpiler/passes/scheduling/padding/base_padding.py"],None,"call",
    eps([TP+"PadDelay",TP+"scheduling.PadDelay",TP+"PadDynamicalDecoupling",TP+"scheduling.PadDynamicalDecoupling"],"__init__"),
    "Before: PadDelay()  After: PadDelay(target=backend.target) (or durations=InstructionDurations(...)).",False)
add("timeline_drawer / qiskit.visualization.timeline.draw now requires target= (2.0.0): without it the function raises because instructions no longer carry durations (interface.py: 'No target is specified').",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_visualization]","git show 2.2.0:qiskit/visualization/timeline/interface.py"],None,"call",
    mods("qiskit.visualization.timeline_drawer","qiskit.visualization.timeline.draw","qiskit.visualization.timeline.interface.draw"),
    "Before: timeline_drawer(circuit)  After: timeline_drawer(circuit, target=backend.target)",False,"",{"omits":[{"name":"target","position":None}]})
add("The default of idle_wires in circuit drawers changed from True to 'auto' (2.0.0): idle wires are hidden when the circuit has a layout (e.g. after transpile), still shown otherwise. Source: circuit_visualization.py default_idle_wires config default True->'auto'.",
    [RN+"closes_12361-d3ea2c442a4a74a7.yaml","git show 1.4.4/2.2.0:qiskit/visualization/circuit/circuit_visualization.py"],"default_value_change","call",
    eps(["qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer"])+eps(QC,"draw"),
    "Pass idle_wires=True explicitly to keep showing idle wires of laid-out circuits.",False,"",{"omits":[{"name":"idle_wires","position":None}]})
add("QuantumCircuit.measure_active names the created classical register 'meas' instead of 'measure' (2.0.0).",
    [RN+"closes_12345-2356fd2d919e3f4a.yaml","git show 1.4.4/2.2.0:qiskit/circuit/quantumcircuit.py (measure_active)"],None,"call",
    eps(QC,"measure_active",True),"Update code/results (counts keys, register lookups) that depend on the register name 'measure'.",False)
add("DAGCircuit.control_flow_op_nodes now always returns a list (previously None when empty), 2.0.0.",
    [RN+"control-flow-op-nodes-ceece8c398bd30ee.yaml","crates/circuit/src/dag_circuit.rs"],None,"call",
    eps(DC,"control_flow_op_nodes",True),"Before: if dag.control_flow_op_nodes() is None: ...  After: nodes = dag.control_flow_op_nodes(); if not nodes: ...",False)
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit instead of a BlueprintCircuit (2.0.0).",
    [RN+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml","git show 2.2.0:qiskit/circuit/library/blueprintcircuit.py"],None,"call",
    eps(["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"],"copy_empty_like"),
    "Do not rely on the result being a BlueprintCircuit; use .copy() to retain the type.",False)
add("PhaseOracle no longer accepts the synthesizer argument and expression must be a string (BooleanExpression removed from classicalfunction), 2.0.0. (PhaseOracle itself is deprecated in 2.2 in favour of PhaseOracleGate.)",
    [RN+"boolean_expression_update-39c19edbbe71ba0d.yaml","releasenotes/notes/2.2/deprecate-circuit-libraries-d39877bc0e962f05.yaml","git show 1.4.4/2.2.0:qiskit/circuit/library/phase_oracle.py"],"optional_param_removal","call",
    eps(["qiskit.circuit.library.PhaseOracle","qiskit.circuit.library.phase_oracle.PhaseOracle"],"__init__"),
    "Drop synthesizer=; pass the expression as a str (or use PhaseOracleGate).",False,"",{"keywords":["synthesizer"]})
add("The 'atomic_evolution' callable of ProductFormula (LieTrotter, SuzukiTrotter, QDrift) must use the new signature (circuit, operator, time) -> None; the old (operator, time) -> QuantumCircuit form accepted at 1.4.4 is no longer accepted at 2.2.0 (type hint and wrap_custom_atomic_evolution).",
    [RN+"fixes_13858-2dacfc0431c1a6ea.yaml","git show 1.4.4/2.2.0:qiskit/synthesis/evolution/product_formula.py"],None,"call",
    eps(["qiskit.synthesis."+n for n in ("ProductFormula","LieTrotter","SuzukiTrotter","QDrift")]+["qiskit.synthesis.evolution."+n for n in ("ProductFormula","LieTrotter","SuzukiTrotter","QDrift")],"__init__"),
    "Before: def evo(pauli, time): qc = QuantumCircuit(n); ...; return qc  After: def evo(output_circuit, pauli, time): output_circuit.<append evolution>; (returns None).",False,"",{"keywords":["atomic_evolution"]})
for nm,pos in (("opt_a1",1),("opt_a2",2)):
    add(f"qs_decomposition default of {nm} changed from True to None (chooses automatically based on whether the input is controlled), 2.2.0; source: signature True->None at 1.4.4 vs 2.2.0.",
        ["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml","git show 1.4.4/2.2.0:qiskit/synthesis/unitary/qsd.py"],"default_value_change","call",
        eps(["qiskit.synthesis.qs_decomposition","qiskit.synthesis.unitary.qsd.qs_decomposition"]),
        f"To keep old behaviour pass {nm}=True explicitly.",False,"",{"omits":[{"name":nm,"position":pos}]})
add("generate_routing_passmanager default seed_transpiler changed from None to -1 (2.0.0).",
    [RN+"vf2-order-3ef2b4ca5ebd0588.yaml","git show 1.4.4/2.2.0:qiskit/transpiler/preset_passmanagers/common.py"],"default_value_change","call",
    eps(["qiskit.transpiler.preset_passmanagers.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"]),
    "Pass seed_transpiler=None to restore the old behaviour.",False,"",{"omits":[{"name":"seed_transpiler","position":5}]})
add("SolovayKitaev pass default recursion_degree changed 3 -> 5 (2.2.0; underlying Rust implementation, new default depth=12).",
    ["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml","git show 1.4.4/2.2.0:qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],"default_value_change","call",
    eps([TP+"SolovayKitaev",TP+"synthesis.SolovayKitaev",TP+"synthesis.solovay_kitaev_synthesis.SolovayKitaev"],"__init__"),
    "Pass recursion_degree=3 explicitly to keep the old default.",False,"",{"omits":[{"name":"recursion_degree","position":0}]})
add("qpy.dump default version moved from QPY_VERSION 13 to 16 (2.2.0) and QPY_COMPATIBILITY_VERSION raised 10 -> 13 (2.0.0): dump can no longer emit versions 10-12, and the default output may not be readable by older Qiskit.",
    [RN+"qpy-missing-symengine-ee8265348c992ef3.yaml","releasenotes/notes/2.2/qpy-circuit-start-table-ac5d23c239bc4c68.yaml","git grep QPY_VERSION qiskit/qpy/common.py"],"default_value_change","call",
    eps(["qiskit.qpy.dump","qiskit.qpy.interface.dump"]),
    "Pass version=<N> (13 is loadable by Qiskit 1.3/1.4) to control the format.",False,"",{"omits":[{"name":"version","position":4}]})
add("Translation-stage plugins must now respect Target gate directionality themselves (2.0.0), and preset pass managers no longer populate pre_optimization. Custom PassManagerStagePlugin translation plugins relying on automatic fix-ups break silently.",
    [RN+"translation-direction-40059e267f77e178.yaml"],None,"subclass",
    mods("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"),
    "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the translation plugin's PassManager.",False)
add("Platform and dependency requirements changed: 64-bit platforms only (2.0.0); sympy, symengine and python-dateutil are no longer installed with Qiskit (2.0/2.1); ParameterExpression.sympify, array_to_latex, Operator.draw (latex) and SparsePauliOp.simplify with parameters raise MissingOptionalLibrary without sympy; qpy.load of QPY v10-12 needs symengine; the tweedledum dependency is gone.",
    [RN+"64-bit-only-4132f330ec7804b3.yaml",RN+"qpy-missing-symengine-ee8265348c992ef3.yaml","releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml","releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml","releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"],None,"environment",None,
    "Install sympy/symengine/python-dateutil explicitly if the client uses them.",False)
json.dump({"breaking_changes":BCS},open("bc_final_list.json","w"),indent=1)
print(len(BCS))
