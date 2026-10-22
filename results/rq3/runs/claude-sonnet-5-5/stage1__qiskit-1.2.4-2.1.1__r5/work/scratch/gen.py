import json
N="releasenotes/notes/"
bcs=[]
def T(fqn,member=None,unc=None):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def names(*pairs):
    out=[]
    for mods,ns in pairs:
        for m in mods:
            for n in ns: out.append(T(f"{m}.{n}"))
    return out
def add(desc,ref,typ,otype,targets=None,adapt="",req=False,reqinfo="",filters=None,modnames=None):
    co={"type":otype}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if modnames: co["moduleName"]=modnames
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":typ,"Changed_object":co,
                "Adaptation_method":adapt,"RequireInfoFlag":req,"RequireInfo":reqinfo})

# 0 pulse package
add("Qiskit 2.0.0 removed the whole Qiskit Pulse package (deprecated in 1.3): qiskit.pulse, pulse visualization (qiskit.visualization.pulse_v2, pulse_drawer), the qiskit.scheduler package and compiler.schedule/sequence. Verified: qiskit/pulse, qiskit/scheduler, qiskit/visualization/pulse_v2 exist at 1.2.4 and are absent at 2.1.1.",
 [N+"2.0/remove-pulse-eb43f66499092489.yaml [upgrade]",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",N+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml",N+"1.3/deprecate-pulse-package-07a621be1db7fa30.yaml"],
 "alias_removal","reference",
 [T("qiskit.pulse"),T("qiskit.scheduler"),T("qiskit.visualization.pulse_v2"),T("qiskit.visualization.pulse_drawer"),
  T("qiskit.compiler.schedule"),T("qiskit.compiler.sequence"),T("qiskit.compiler.scheduler"),T("qiskit.compiler.sequencer"),T("qiskit.schedule"),T("qiskit.sequence"),
  T("qiskit.scheduler.schedule_circuit.schedule_circuit"),T("qiskit.scheduler.ScheduleConfig"),T("qiskit.scheduler.methods.as_soon_as_possible"),T("qiskit.scheduler.methods.as_late_as_possible")],
 "No replacement in Qiskit 2.x. Notes: pulse migration to Qiskit Dynamics is on hold; pin qiskit<2.0 to keep Pulse. Before: `from qiskit import pulse; with pulse.build(): ...`. After: remove pulse usage (no upstream equivalent).")
# 1 calibrations on circuits
add("Pulse removal (2.0.0): QuantumCircuit.calibrations, has_calibration_for, add_calibration; DAGCircuit.calibrations, has_calibration_for; DAGDependency.calibrations were removed. Verified absent in 2.1.1 python and present at 1.2.4.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_circuits]"],"field_removal","reference",
 [T("qiskit.circuit.QuantumCircuit","calibrations",True),T("qiskit.circuit.QuantumCircuit","has_calibration_for",True),T("qiskit.circuit.QuantumCircuit","add_calibration",True),
  T("qiskit.circuit.quantumcircuit.QuantumCircuit","calibrations",True),T("qiskit.circuit.quantumcircuit.QuantumCircuit","has_calibration_for",True),T("qiskit.circuit.quantumcircuit.QuantumCircuit","add_calibration",True),
  T("qiskit.dagcircuit.DAGCircuit","calibrations",True),T("qiskit.dagcircuit.DAGCircuit","has_calibration_for",True),T("qiskit.dagcircuit.DAGDependency","calibrations",True)],
 "No replacement; remove calibration usage (pulse-level calibrations are no longer in the data model).")
# 2 condition / c_if
add("Instruction.condition, Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed in 2.0.0 (deprecated 1.3). Gate inherits them. Verified absent in qiskit/circuit/instruction.py and instructionset.py at 2.1.1. ResetAfterMeasureSimplification etc. now use IfElseOp. BasicSimulator can no longer simulate classical control flow that relied on condition.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits, upgrade_providers]",N+"1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml"],
 "method_removal","reference",
 [T(p,m,u) for p in ["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.Gate","qiskit.circuit.gate.Gate","qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"] for m,u in [("c_if",True),("condition_bits",True),("condition",False)]],
 "Before: qc.x(0).c_if(0, 1)  After: with qc.if_test((qc.clbits[0], True)): qc.x(0)  (IfElseOp via QuantumCircuit.if_test; from release note 2.0/remove-deadweight).")
# 3 duration/unit
add("Instruction.duration and Instruction.unit (and the `duration`/`unit` constructor arguments of Instruction and subclasses, Gate included) were removed in 2.0.0 (deprecated 1.3). Verified absent in instruction.py at 2.1.1. QuantumCircuit.duration/unit remain (deprecated; QuantumCircuit.duration removal postponed to 3.0).",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",N+"2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml",N+"1.3/deprecate-unit-duration-48b76c957bac5691.yaml"],
 "field_removal","reference",
 [T(p,m,False) for p in ["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.Gate","qiskit.circuit.gate.Gate"] for m in ("duration","unit")],
 "Set durations on the Target instead: mutate InstructionProperties.duration in a Target (unit is always seconds). The constructor keyword arguments `duration=`/`unit=` must be dropped; the locator cannot match those without a filter, review Instruction/Gate subclasses' super().__init__ calls manually.",
 True,"Constructor keyword arguments duration/unit on Instruction subclasses are not located by member patterns; agent must review construction sites.")
# 4 QuantumCircuit helper removals
add("QuantumCircuit.cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion were removed in 2.0.0 (deprecated 1.2). Verified absent in 2.1.1 quantumcircuit.py.",
 [N+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"],"method_removal","reference",
 [T(p,m,m!="cast") for p in ["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"] for m in ("cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion")],
 "No replacement provided (internal helpers).")
# 5 add_control
add("Module qiskit.circuit.add_control (function add_control) was removed in 2.0.0 (an internal _add_control.py remains). Verified: qiskit/circuit/add_control.py exists at 1.2.4, absent at 2.1.1.",
 [N+"2.0/private-add_control-2367872c0f7136c4.yaml"],"alias_removal","reference",
 [T("qiskit.circuit.add_control")],"Before: add_control(SomeGate(...), n)  After: SomeGate(...).control(n)  (Gate.control).")
# 6 legacy scheduling passes + AlignMeasures
P="qiskit.transpiler.passes"
add("Transpiler passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures were removed in 2.0.0. Verified: classes defined at 1.2.4, absent at 2.1.1.",
 [N+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [AlignMeasures]"],"class_removal","reference",
 names(([P,P+".scheduling"],["ASAPSchedule","ALAPSchedule","DynamicalDecoupling"]),([P,P+".scheduling",P+".scheduling.alignments"],["AlignMeasures"]))+
 [T(P+".scheduling.asap.ASAPSchedule"),T(P+".scheduling.alap.ALAPSchedule"),T(P+".scheduling.dynamical_decoupling.DynamicalDecoupling"),T(P+".scheduling.alignments.align_measures.AlignMeasures")],
 "ASAPSchedule->ASAPScheduleAnalysis (+PadDelay), ALAPSchedule->ALAPScheduleAnalysis (+PadDelay), DynamicalDecoupling->PadDynamicalDecoupling (after a scheduling analysis pass), AlignMeasures->ConstrainedReschedule (per release notes 2.0).")
# 7 StochasticSwap
add("StochasticSwap pass and the built-in routing plugin \"stochastic\" were removed in 2.0.0 (deprecated 1.3). Verified class absent at 2.1.1.",
 [N+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml"],"class_removal","reference",
 names(([P,P+".routing"],["StochasticSwap"]))+[T(P+".routing.stochastic_swap.StochasticSwap"),T(P+".routing.stochastic_swap")],
 "Before: transpile(qc, routing_method=\"stochastic\", ...) / PassManager(StochasticSwap(coupling, 20, 13))  After: routing_method=\"sabre\" / PassManager(SabreSwap(backend.target, \"basic\")). The string routing_method=\"stochastic\" is not located by patterns.")
# 8 ConvertConditionsToIfOps, CXCancellation
add("Transpiler passes ConvertConditionsToIfOps and CXCancellation were removed in 2.0.0. Verified absent at 2.1.1.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",N+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"],"class_removal","reference",
 names(([P,P+".utils"],["ConvertConditionsToIfOps"]),([P,P+".optimization","qiskit.transpiler"],["CXCancellation"]))+
 [T(P+".utils.convert_conditions_to_if_ops.ConvertConditionsToIfOps"),T(P+".optimization.cx_cancellation.CXCancellation")],
 "ConvertConditionsToIfOps: use IfElseOp directly. CXCancellation() -> InverseCancellation([CXGate()]).")
# 9 pulse transpiler passes
add("Pulse-related transpiler passes PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and function rzx_templates were removed in 2.0.0. Verified absent at 2.1.1.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"],"class_removal","reference",
 names(([P,P+".calibration"],["PulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","rzx_templates"]),
       ([P,P+".scheduling",P+".scheduling.alignments"],["ValidatePulseGates"]),([P,P+".optimization"],["EchoRZXWeylDecomposition","NormalizeRXAngle"]))+
 [T(P+".calibration")],"No replacement (pulse removed).")
# 10 Target pulse members
add("Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, calibration property and Target.target_to_backend_properties were removed in 2.0.0; also BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel. Verified absent in 2.1.1.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",N+"2.0/remove-pulse-eb43f66499092489.yaml [upgrade_providers]",N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"method_removal","reference",
 [T(p,m,m in("has_calibration","get_calibration","update_from_instruction_schedule_map","target_to_backend_properties")) for p in ["qiskit.transpiler.Target","qiskit.transpiler.target.Target"] for m in ("has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map","target_to_backend_properties")]+
 [T(p,m,m in("drive_channel","measure_channel","acquire_channel","control_channel")) for p in ["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"] for m in ("instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel")]+
 [T("qiskit.transpiler.target.InstructionProperties","calibration",False),T("qiskit.transpiler.InstructionProperties","calibration",False)],
 "No replacement for pulse/calibration access. target_to_backend_properties: set instruction errors/durations via Target.add_instruction.")
# 11 BackendV1 model
fp="qiskit.providers.fake_provider"
add("The BackendV1 model was removed in 2.0.0: BackendV1, BackendV2Converter, convert_to_target, qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, ... JobStatus), Provider/ProviderV1, BackendPropertyError/BackendConfigurationError, and all V1 fake backends (FakeBackend, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, Fake1Q, FakeOpenPulse2Q/3Q, FakeQasmBackend, FakePulseBackend). BackendSamplerV2/BackendEstimatorV2, transpile, generate_preset_pass_manager, plot_gate_map/plot_error_map/plot_circuit_layout no longer accept BackendV1. Verified definitions present at 1.2.4, absent at 2.1.1.",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",N+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml",N+"2.0/remove_provider_abc-87b611c223311a40.yaml"],"class_removal","reference",
 names((["qiskit.providers","qiskit.providers.backend"],["BackendV1"]),(["qiskit.providers","qiskit.providers.backend_compat"],["BackendV2Converter","convert_to_target"]),
       (["qiskit.providers","qiskit.providers.provider"],["Provider","ProviderV1"]),(["qiskit.providers","qiskit.providers.exceptions"],["BackendPropertyError","BackendConfigurationError"]),
       ([fp],["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1"]))+
 [T("qiskit.providers.models"),T("qiskit.providers.backend_compat"),T("qiskit.providers.fake_provider.backends_v1"),T("qiskit.providers.fake_provider.utils.backend_converter.convert_to_target")],
 "Use BackendV2 / Target (backend.name, backend.num_qubits, backend.target.operation_names, backend.target.build_coupling_map()); GenericBackendV2 replaces fake V1 backends in tests; drop Provider/ProviderV1 base class and add get_backend() if needed (release notes 2.0).")
# 12 qobj/assembler
add("Qobj classes, the qiskit.qobj module, assemble()/disassemble() and the qiskit.assembler package (assemble_circuits, assemble_schedules, RunConfig), and Instruction.assemble were removed in 2.0.0 (deprecated 1.2). MeasLevel/MeasReturnType moved from qiskit.qobj.utils to qiskit.result. Verified qiskit/qobj, qiskit/assembler, compiler/assembler.py absent at 2.1.1.",
 [N+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml",N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],"alias_removal","reference",
 [T("qiskit.qobj"),T("qiskit.assembler"),T("qiskit.compiler.assemble"),T("qiskit.compiler.assembler"),T("qiskit.assemble"),
  T("qiskit.circuit.Instruction","assemble",False),T("qiskit.circuit.instruction.Instruction","assemble",False)],
 "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType  After: from qiskit.result import MeasLevel, MeasReturnType. assemble/Qobj: use transpile + primitives/BackendV2.run directly (no Qobj).")
# 13 BasicSimulator
bs="qiskit.providers.basic_provider"
add("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed in 2.0.0; BasicSimulator can no longer simulate control flow modelled by c_if/condition. Verified absent in basic_simulator.py at 2.1.1.",
 [N+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_providers]"],"method_removal","reference",
 [T(p,m,False) for p in [bs+".BasicSimulator",bs+".basic_simulator.BasicSimulator"] for m in ("configuration","run_experiment")],
 "Before: backend.configuration().n_qubits  After: backend.num_qubits; backend.configuration().basis_gates -> backend.target.operation_names; coupling_map -> backend.target.build_coupling_map() (1.3 deprecation note table).")
# 14 transpile args
add("Arguments removed in 2.0.0: transpile() and generate_preset_pass_manager() lose inst_map, backend_properties, instruction_durations, timing_constraints (generate_preset_pass_manager also gets optimization_level=2 default and shifts positions); PassManagerConfig() loses inst_map and backend_properties; Target.from_configuration loses inst_map and backend_properties; generate_routing_passmanager/generate_translation_passmanager lose backend_properties. Custom basis_gates now raise ValueError. Positional arguments after the removed ones shift. Verified from signatures at both tags.",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",N+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal","call",
 [T("qiskit.compiler.transpile"),T("qiskit.transpile"),T("qiskit.compiler.transpiler.transpile"),
  T("qiskit.transpiler.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),
  T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__"),
  T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.target.Target","from_configuration"),
  T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")],
 "Pass a Target instead: Target.from_configuration(basis_gates, num_qubits, coupling_map, instruction_durations=..., timing_constraints=..., custom_name_mapping={...}) and pass target=. Drop inst_map/backend_properties. For instruction_durations given as list in dt units supply dt.")
# 15 pass args
add("BackendProperties arguments removed from passes in 2.0.0: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props). Positional arguments after them shift (e.g. VF2PostLayout(target, seed, ...)). Verified at both tags.",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [T(P+".DenseLayout","__init__"),T(P+".layout.DenseLayout","__init__"),T(P+".layout.dense_layout.DenseLayout","__init__"),
  T(P+".VF2Layout","__init__"),T(P+".layout.VF2Layout","__init__"),T(P+".layout.vf2_layout.VF2Layout","__init__"),
  T(P+".VF2PostLayout","__init__"),T(P+".layout.VF2PostLayout","__init__"),T(P+".layout.vf2_post_layout.VF2PostLayout","__init__"),
  T(P+".UnitarySynthesis","__init__"),T(P+".synthesis.UnitarySynthesis","__init__"),T(P+".synthesis.unitary_synthesis.UnitarySynthesis","__init__")],
 "Provide a Target: DenseLayout(target=target), VF2Layout(target=target), VF2PostLayout(target=target), UnitarySynthesis(target=target); put error/duration data in the Target via Target.add_instruction.")
# 16 V1 primitives
pr="qiskit.primitives"
add("Primitives V1 implementations and unversioned aliases were removed in 2.0.0: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler (BaseEstimatorV1/BaseSamplerV1 remain), and utils init_circuit, init_observable, final_measurement_mapping. Verified absent at 2.1.1.",
 [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],"class_removal","reference",
 names(([pr,pr+".estimator"],["Estimator"]),([pr,pr+".sampler"],["Sampler"]),([pr,pr+".backend_estimator"],["BackendEstimator"]),([pr,pr+".backend_sampler"],["BackendSampler"]),
       ([pr,pr+".base",pr+".base.base_estimator"],["BaseEstimator"]),([pr,pr+".base",pr+".base.base_sampler"],["BaseSampler"]),([pr+".utils"],["init_circuit","init_observable","final_measurement_mapping"])),
 "Estimator->StatevectorEstimator, Sampler->StatevectorSampler, BackendEstimator->BackendEstimatorV2, BackendSampler->BackendSamplerV2, BaseEstimator/BaseSampler->BaseEstimatorV2/BaseSamplerV2 (V2 uses PUB inputs and different result types; not a drop-in). init_circuit->QuantumCircuit.initialize, init_observable->SparsePauliOp(...).",
 True,"The V1->V2 call-site migration (PUB tuples, run() -> job.result()[0].data) is not spelled out in the notes; BaseEstimator/BaseSampler replacement named only for the removed aliases implicitly.")
# 17 result mitigation
add("The qiskit.result.mitigation module (LocalReadoutMitigator, CorrelatedReadoutMitigator, utils) was removed in 2.0.0. Verified path absent at 2.1.1.",
 [N+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"],"alias_removal","reference",
 [T("qiskit.result.mitigation"),T("qiskit.result.LocalReadoutMitigator"),T("qiskit.result.CorrelatedReadoutMitigator")],
 "No Qiskit alternative; use the mthree package (qiskit-addon-mthree).")
# 18 classicalfunction / BooleanExpression / PhaseOracle
cf="qiskit.circuit.classicalfunction"
add("qiskit.circuit.classicalfunction (classical_function, ClassicalFunction, BooleanExpression, ClassicalElement) was removed in 2.0.0 (tweedledum dependency dropped). PhaseOracle no longer accepts a `synthesizer` argument and `expression` must be a str (signature (expression, var_order) at 2.1.1 vs (expression, synthesizer, var_order) at 1.2.4).",
 [N+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],"alias_removal","reference",
 [T(cf),T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
 "Use PhaseOracleGate / BitFlipOracleGate (qiskit.circuit.library) for boolean-expression circuits; PhaseOracle(expr_str, var_order=...) only.")
# 19 Result
add("Result.__init__ no longer accepts positional arguments (keyword-only) and the qobj_id parameter was removed (unknown kwargs land in metadata). Verified: result.py signature at both tags.",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],"required_param_removal","call",
 [T("qiskit.result.Result","__init__"),T("qiskit.result.result.Result","__init__")],
 "Before: Result(\"name\", \"1.0\", \"qobj\", \"job\", True, results)  After: Result(backend_name=\"name\", backend_version=\"1.0\", job_id=\"job\", success=True, results=results).")
# 20 utils deprecation decorators
add("qiskit.utils.deprecate_function and deprecate_arguments were removed in 2.0.0. Verified absent at 2.1.1.",
 [N+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],"method_removal","reference",
 names((["qiskit.utils","qiskit.utils.deprecation"],["deprecate_function","deprecate_arguments"])),
 "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (qiskit.utils).")
# 21 DAG
add("DAGNode/DAGOpNode/DAGInNode/DAGOutNode no longer accept the `dag` constructor argument (removed 2.0.0) and DAGNode.sort_key was removed.",
 [N+"2.0/removal_13022-13f237b337e3d5fb.yaml",N+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml"],"optional_param_removal","call",
 [T(p,"__init__") for p in ["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode","qiskit.dagcircuit.dagnode.DAGOpNode"]]+
 [T(p,"sort_key",False) for p in ["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode"]],
 "Drop the dag= argument. sort_key: reproduce with \",\".join(f\"{dag.find_bit(q).index:04d}\" for q in itertools.chain(node.qargs, node.cargs)) or str(node.wire) for in/out nodes (release note).")
# 22 control_flow_op_nodes
add("DAGCircuit.control_flow_op_nodes() now always returns a list; previously None when there were none (2.0.0). Callers testing `is None` change behaviour.",
 [N+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"],None,"call",
 [T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes",True)],"Before: `if nodes is None:`  After: `if not nodes:`.")
# 23 QPY
add("qpy.dump: default format version raised 12 -> 13 (1.3) -> 15 (2.1); QPY_COMPATIBILITY_VERSION raised 10 -> 13 in 2.0, so dump(version=<13) fails; dumping ScheduleBlock removed; qpy.load of v10-12 payloads needs symengine/sympy installed. Verified common.py constants at both tags.",
 [N+"1.3/add-qpy-v13-3b22ae33045af6c1.yaml",N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",N+"2.1/annotation-frameworkd-d9f86b90720359b5.yaml",N+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml"],None,"call",
 [T("qiskit.qpy.dump"),T("qiskit.qpy.load"),T("qiskit.qpy.interface.dump"),T("qiskit.qpy.interface.load"),T("qiskit.qpy.QPY_COMPATIBILITY_VERSION")],
 "Do not request version < 13; payloads default to v15 (readable by Qiskit >= 2.1 only; pass version=13 for 1.3/1.4 compatibility); install symengine to load v10-12 payloads.")
# 24 measure_active, BlueprintCircuit.copy_empty_like
add("QuantumCircuit.measure_active now names its classical register `meas` instead of `measure` (2.0.0).",
 [N+"2.0/closes_12345-2356fd2d919e3f4a.yaml"],None,"call",
 [T("qiskit.circuit.QuantumCircuit","measure_active",True),T("qiskit.circuit.quantumcircuit.QuantumCircuit","measure_active",True)],
 "Update any code looking up the register by name `measure` to `meas`.")
add("BlueprintCircuit.copy_empty_like() now returns a plain QuantumCircuit (same qubits/clbits/metadata) rather than a BlueprintCircuit (2.0.0); copy() still returns a BlueprintCircuit.",
 [N+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"],None,"call",
 [T("qiskit.circuit.library.BlueprintCircuit","copy_empty_like"),T("qiskit.circuit.library.blueprintcircuit.BlueprintCircuit","copy_empty_like")],
 "Do not rely on the result being a BlueprintCircuit; use copy() if the blueprint type is needed.")
# 25 drawers idle_wires, timeline
add("Circuit drawers: idle_wires default now behaves as \"auto\" (2.0.0): idle wires are hidden when the circuit has a layout, shown otherwise. Source: idle_wires typed bool | str | None in circuit_visualization.py at 2.1.1. Calls relying on the default for transpiled circuits draw fewer wires.",
 [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],None,"call",
 [T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),T("qiskit.circuit.QuantumCircuit","draw",True)],
 "Pass idle_wires=True explicitly to keep all wires.",
 False,"")
# 26 SolovayKitaev default
add("SolovayKitaev transpiler pass: default recursion_degree changed 3 -> 5 (verified in solovay_kitaev_synthesis.py at both tags; first __init__ parameter) and a new `depth` default of 12 drives basic approximations; outputs differ for calls relying on defaults.",
 [N+"2.1/sk-rust-cfd5b85115e7e858.yaml"],"default_value_change","call",
 [T(P+".SolovayKitaev","__init__"),T(P+".synthesis.SolovayKitaev","__init__"),T(P+".synthesis.solovay_kitaev_synthesis.SolovayKitaev","__init__")],
 "Pass recursion_degree=3 explicitly to keep old behaviour.",
 filters={"omits":[{"name":"recursion_degree","position":0}]})
# 27 generate_routing_passmanager seed default
add("generate_routing_passmanager default seed_transpiler changed None -> -1 (2.0.0). Verified in common.py at both tags.",
 [N+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml"],"default_value_change","call",
 [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
 "Pass seed_transpiler=None explicitly to restore previous behaviour.",
 filters={"omits":[{"name":"seed_transpiler","position":None}]})
# 28 PadDelay etc.
add("PadDelay and PadDynamicalDecoupling (and BasePadding) now need either target or durations; without them they error at run time (2.0.0), since Instruction.duration was removed. PadDelay gained a durations parameter. Verified base_padding.py raises when neither is given.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"optional_param_addition","call",
 [T(P+".PadDelay","__init__"),T(P+".scheduling.PadDelay","__init__"),T(P+".scheduling.padding.PadDelay","__init__"),
  T(P+".PadDynamicalDecoupling","__init__"),T(P+".scheduling.PadDynamicalDecoupling","__init__"),T(P+".scheduling.padding.PadDynamicalDecoupling","__init__")],
 "PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)).",
 False,"")
# 29 timeline drawer
add("timeline_drawer requires a target argument (2.0.0) because instructions no longer carry durations. Source signature not verified in this stage.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_visualization]"],None,"environment",None,
 "Pass target=backend.target to timeline_drawer.",True,"Not confirmed against source at both tags (timeline_drawer signature not located); recorded as non-locatable.")
# 30 ParameterExpression
add("ParameterExpression internals moved to a Rust symbolic engine (2.1.0); ParameterExpression.sympify() now returns a sympy expression (previously symengine) and raises MissingOptionalLibraryError without sympy; sympy and symengine no longer required dependencies.",
 [N+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",N+"2.1/no-sympy-19687d5ca814042c.yaml"],None,"call",
 [T("qiskit.circuit.ParameterExpression","sympify",False),T("qiskit.circuit.parameterexpression.ParameterExpression","sympify",False)],
 "Use symengine.sympify(expr.sympify()) to get a symengine expression; install sympy.")
# 31 ProductFormula
add("atomic_evolution argument of ProductFormula (LieTrotter, SuzukiTrotter, QDrift) has a new signature in 1.3: it receives an existing circuit and appends the Pauli evolution rather than returning a circuit; LieTrotter/SuzukiTrotter no longer wrap terms (wrap=True restores). Source confirmation of old/new signatures not done in this stage.",
 [N+"1.3/product-formula-improvements-1bc40650151cf107.yaml",N+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml"],None,"call",
 [T("qiskit.synthesis.ProductFormula","__init__"),T("qiskit.synthesis.LieTrotter","__init__"),T("qiskit.synthesis.SuzukiTrotter","__init__"),T("qiskit.synthesis.QDrift","__init__")],
 "Custom atomic_evolution(circuit, operator, time) must append to circuit instead of returning one (release note).",
 True,"Old vs new callable signature not verified against source; adaptation taken from release note only.")
# 32 environment
add("Environment requirements: minimum Python 3.9 (1.3), 64-bit platforms only (2.0; no i686/32-bit Windows), sympy/symengine/python-dateutil no longer installed as dependencies (2.0/2.1), Python 3.9 deprecated in 2.1 (removal in 2.3).",
 [N+"1.3/py3.9-min-now-c9781484a0eb288e.yaml",N+"2.0/64-bit-only-4132f330ec7804b3.yaml",N+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",N+"2.1/no-sympy-19687d5ca814042c.yaml",N+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"],None,"environment",None,
 "Declare sympy / symengine / python-dateutil explicitly if used directly.")
# 33 Bit/Register
add("Bit and Register (and subclasses) can no longer be subclassed or instantiated directly, and identity (`is`) comparisons are not guaranteed (2.0.0, Rust port). Release-note only: the Rust Bit pyclass at 2.1.1 is declared `subclass`, so the claim was not confirmed from source.",
 [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],None,"environment",None,
 "Do not subclass Bit/Register; compare with == not `is`.",True,"Not confirmed in source (crates/circuit/src/bit.rs pyclass is marked subclass); recorded as non-locatable.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
