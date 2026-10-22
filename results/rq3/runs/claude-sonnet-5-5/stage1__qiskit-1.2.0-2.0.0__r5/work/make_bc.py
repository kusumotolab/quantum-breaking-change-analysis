import json
RN="releasenotes/notes/2.0/"
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def bc(desc,ref,typ,targets,adapt,bct=None,flag=False,info="",filt=None,mods=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filt: co["argFilters"]=filt
    if mods: co["moduleName"]=mods
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bct,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":info})
def mem(classes,members,unc=True):
    return [T(c,m,unc) for c in classes for m in members]
QC=["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
INS=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.Gate","qiskit.circuit.gate.Gate"]
DAGC=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
TGT=["qiskit.transpiler.Target","qiskit.transpiler.target.Target"]
GPM=["qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]
TR=["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"]

bc("Qiskit 2.0.0 removes the whole qiskit.pulse package (deprecated in 1.3), together with pulse drawing (qiskit.visualization.pulse_drawer, qiskit.visualization.pulse_v2). Verified: qiskit/pulse/ and qiskit/visualization/pulse_v2/ exist at 1.2.0 and are absent at 2.0.0; pulse_drawer is no longer bound in qiskit.visualization.",
 [RN+"remove-pulse-eb43f66499092489.yaml","releasenotes/notes/1.3/deprecate-pulse-package-07a621be1db7fa30.yaml","commit: Remove pulse module files, pulse visualization and final cleanup (#13872)"],
 "reference",[T("qiskit.pulse"),T("qiskit.visualization.pulse_drawer"),T("qiskit.visualization.pulse_drawer_v2"),T("qiskit.visualization.pulse_v2")],
 "No replacement exists in Qiskit 2.0: the migration to Qiskit Dynamics was put on hold. Code that needs pulse must stay on Qiskit < 2.0; otherwise remove the pulse usage.",
 None,True,"Upstream gives no alternative API; the fix depends on how the client used pulse.")
bc("The assembler and Qobj workflow is removed in 2.0.0 (deprecated in 1.2): qiskit.compiler.assemble, the qiskit.assembler package (assemble_circuits, assemble_schedules, disassemble, RunConfig), the qiskit.qobj package (QasmQobj, PulseQobj and related classes) and Instruction.assemble. Verified: packages absent at 2.0.0, qiskit.compiler no longer imports assemble.",
 [RN+"remove-assemble-2d5d9cea4ca504f5.yaml",RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","commit: Remove `assemble` and `assembler` module (#13748)"],
 "reference",[T("qiskit.assembler"),T("qiskit.compiler.assemble"),T("qiskit.compiler.assembler"),T("qiskit.qobj")],
 "Remove the assemble()/Qobj step: pass circuits directly to BackendV2.run() or to the primitives, e.g. Before: backend.run(assemble(qc)) After: backend.run(qc).",
 "method_removal")
bc("Instruction.assemble was removed in 2.0.0 along with the assembler.",
 [RN+"remove-assemble-2d5d9cea4ca504f5.yaml"],"reference",mem(INS,["assemble"],True),
 "Remove the call; Qobj assembly no longer exists (pass the circuit to BackendV2.run).","method_removal")
bc("qiskit.compiler.schedule / sequence and the qiskit.scheduler package (ScheduleConfig, schedule_circuit, sequence, methods.as_soon_as_possible / as_late_as_possible) are removed in 2.0.0 because they translate circuits to pulse schedules. Verified: qiskit/scheduler/, qiskit/compiler/scheduler.py and sequencer.py deleted.",
 [RN+"remove-schedule-sequence-a6249577da8d1c86.yaml",RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],
 "reference",[T("qiskit.scheduler"),T("qiskit.compiler.schedule"),T("qiskit.compiler.sequence"),T("qiskit.compiler.scheduler"),T("qiskit.compiler.sequencer")],
 "No alternative is proposed upstream; remove the usage.","method_removal",True,"Upstream states 'no proposed alternative'.")
bc("The BackendV1 model is removed in 2.0.0 (deprecated in 1.2): BackendV1, BackendV2Converter, convert_to_target (qiskit.providers.backend_compat), the qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, models.JobStatus ...) and the exceptions BackendPropertyError / BackendConfigurationError. Verified: names absent from qiskit.providers at 2.0.0, modules deleted.",
 [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","commit: Remove deprecated `BackendV1` elements ... (#13793)"],
 "reference",[T("qiskit.providers.BackendV1"),T("qiskit.providers.backend.BackendV1"),T("qiskit.providers.BackendV2Converter"),T("qiskit.providers.convert_to_target"),T("qiskit.providers.backend_compat"),T("qiskit.providers.models"),T("qiskit.providers.BackendPropertyError"),T("qiskit.providers.BackendConfigurationError"),T("qiskit.providers.exceptions.BackendPropertyError"),T("qiskit.providers.exceptions.BackendConfigurationError")],
 "Implement/consume BackendV2 instead; read constraints from backend.target (e.g. backend.configuration().n_qubits -> backend.num_qubits; basis_gates -> backend.target.operation_names; coupling_map -> backend.target.build_coupling_map()). models.JobStatus -> qiskit.providers.JobStatus.",
 "class_removal")
bc("The abstract base classes Provider and ProviderV1 are removed in 2.0.0 (deprecated in 1.1). Verified: qiskit/providers/provider.py deleted, not exported from qiskit.providers.",
 [RN+"remove_provider_abc-87b611c223311a40.yaml","commit: Remove Provider ABC (deprecated in 1.1) (#13435)"],
 "reference",[T("qiskit.providers.Provider"),T("qiskit.providers.ProviderV1"),T("qiskit.providers.provider")],
 "Remove ProviderV1 from the parent classes of your provider and implement get_backend yourself if needed (example in the release note).","class_removal")
bc("Fake backends based on BackendV1 are removed from qiskit.providers.fake_provider in 2.0.0: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (and the modules fake_backend, fake_pulse_backend, fake_qasm_backend, fake_1q, fake_openpulse_2q/3q, backends_v1, utils.backend_converter, utils.json_decoder). Verified absent at 2.0.0.",
 [RN+"remove-fake-v1-backends-b66bc47886702904.yaml","commit: Remove fake backends based on BackendV1 (#13805)"],
 "reference",[T("qiskit.providers.fake_provider."+n) for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","fake_backend","fake_pulse_backend","fake_qasm_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q","backends_v1","utils.backend_converter","utils.json_decoder"]],
 "Use GenericBackendV2, e.g. Before: Fake5QV1() After: GenericBackendV2(num_qubits=5).","class_removal")
bc("V1 primitive implementations and unversioned V1 aliases are removed in 2.0.0: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler (qiskit.primitives and qiskit.primitives.base) and the modules estimator, sampler, backend_estimator, backend_sampler. BaseEstimatorV1/BaseSamplerV1 and result classes stay. Verified in qiskit/primitives/__init__.py at both tags (the Estimator/Sampler defs are gone; remaining mentions are docstring imports).",
 [RN+"remove-v1-primitive-impl-65ef9518013a1778.yaml","commit: Remove v1 primitive implementations (#13877)"],
 "reference",[T("qiskit.primitives."+n) for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler"]]+[T("qiskit.primitives.base.BaseEstimator"),T("qiskit.primitives.base.BaseSampler"),T("qiskit.primitives.base.base_estimator.BaseEstimator"),T("qiskit.primitives.base.base_sampler.BaseSampler")],
 "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2; BaseEstimator/BaseSampler -> BaseEstimatorV1/BaseSamplerV1 (these are V1 interfaces; V2 call signatures differ: run takes PUBs).",
 "class_removal")
bc("Utility functions only used by the V1 primitives are removed from qiskit.primitives.utils in 2.0.0: init_circuit, init_observable, final_measurement_mapping.",
 [RN+"remove-v1-primitive-impl-65ef9518013a1778.yaml"],"reference",
 [T("qiskit.primitives.utils.init_circuit"),T("qiskit.primitives.utils.init_observable"),T("qiskit.primitives.utils.final_measurement_mapping")],
 "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping.","method_removal")
bc("Modules of qiskit.primitives.base were renamed with a _v1 suffix in 2.0.0: base_primitive, base_result, estimator_result, sampler_result, validation (git renames R097/R098/R093/R093/R085). The old module paths no longer exist; EstimatorResult/SamplerResult remain importable from qiskit.primitives.",
 ["git diff -M 1.2.0 2.0.0 (renames in qiskit/primitives/base)","qiskit/primitives/__init__.py at 2.0.0"],
 "reference",[T("qiskit.primitives.base."+n) for n in ["base_primitive","base_result","estimator_result","sampler_result","validation"]],
 "Before: from qiskit.primitives.base.estimator_result import EstimatorResult After: from qiskit.primitives import EstimatorResult (or ...base.estimator_result_v1). Same pattern for the other modules (…_v1).","alias_removal")
bc("qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utils) is removed in 2.0.0 (deprecated in 1.3). Verified: the module files are deleted and the names are no longer exported from qiskit.result.",
 [RN+"remove-result-mitigators-e9b97fb2f9349b1c.yaml","releasenotes/notes/1.3/deprecate-mitigation-f5f6ef3233b3d726.yaml"],
 "reference",[T("qiskit.result.mitigation"),T("qiskit.result.LocalReadoutMitigator"),T("qiskit.result.CorrelatedReadoutMitigator"),T("qiskit.result.BaseReadoutMitigator")],
 "Use the external mthree package (qiskit-addon-mthree) as named in the release note.","class_removal",True,"The note names mthree as superseding package but gives no API-level mapping.")
bc("qiskit.circuit.classicalfunction (ClassicalFunction, classical_function, BooleanExpression, exceptions, utils) is removed in 2.0.0 (tweedledum dependency dropped). Verified: package deleted.",
 [RN+"remove_classical_function-7d9057bc5c77d268.yaml",RN+"boolean_expression_update-39c19edbbe71ba0d.yaml"],
 "reference",[T("qiskit.circuit.classicalfunction")],
 "Use PhaseOracleGate / BitFlipOracleGate (qiskit.circuit.library), which build circuits from boolean expression strings. BooleanExpression -> BitFlipOracleGate.","class_removal")
bc("PhaseOracle no longer depends on tweedledum: the synthesizer parameter was removed and expression can only be a str (ClassicalFunction no longer accepted). Verified signature at both tags: old (expression, synthesizer=None, var_order=None); new (expression: str, var_order=None). Passing var_order positionally at index 1 would now bind differently.",
 [RN+"boolean_expression_update-39c19edbbe71ba0d.yaml","qiskit/circuit/library/phase_oracle.py"],
 "call",[T("qiskit.circuit.library.PhaseOracle"),T("qiskit.circuit.library.phase_oracle.PhaseOracle")],
 "Remove the synthesizer argument and pass the expression as a string: PhaseOracle('(x0 & x1 | ~x2) & x4'), keeping var_order as a keyword.","optional_param_removal")
bc("The internal module qiskit.circuit.add_control (function add_control) is removed in 2.0.0.",
 [RN+"private-add_control-2367872c0f7136c4.yaml","commit: remove internal `add_control` (#13177)"],
 "reference",[T("qiskit.circuit.add_control")],
 "Before: add_control(SomeGate(...), ...) After: SomeGate(...).control(...) using Gate.control.","method_removal")
bc("Instruction.condition, Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if are removed in 2.0.0 (deprecated in 1.3); condition is gone from the data model. Verified: members absent from qiskit/circuit/instruction.py and instructionset.py at 2.0.0.",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","commit: Remove condition/c_if, duration, and unit from instructions (#13506)"],
 "reference",mem(INS,["c_if","condition","condition_bits"])+[T("qiskit.circuit.InstructionSet","c_if",True),T("qiskit.circuit.instructionset.InstructionSet","c_if",True)],
 "Use control flow: Before: qc.x(0).c_if(0, 1) After: with qc.if_test((qc.clbits[0], True)): qc.x(0). IfElseOp is the replacement for classical conditions.","method_removal")
bc("Instruction.duration and Instruction.unit, and the duration/unit constructor arguments of Instruction and subclasses, are removed in 2.0.0 (deprecated in 1.3). Verified: Instruction.__init__ is (name, num_qubits, num_clbits, params, label=None) at 2.0.0 versus (…, params, duration=None, unit='dt', label=None) at 1.2.0.",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml"],
 "reference",mem(INS,["duration","unit"]),
 "Durations live in the backend Target: mutate InstructionProperties.duration in a Target (unit is always seconds). Remove duration=/unit= arguments.","field_removal")
bc("Instruction.__init__ lost its duration and unit parameters in 2.0.0 (positions 4 and 5 shift: label moved from index 6 to 4).",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/circuit/instruction.py"],
 "call",[T("qiskit.circuit.Instruction"),T("qiskit.circuit.instruction.Instruction")],
 "Drop duration=/unit= arguments; pass label by keyword.","optional_param_removal")
bc("Internal QuantumCircuit helper methods are removed in 2.0.0 (deprecated in 1.2): cast, cbit_argument_conversion, qbit_argument_conversion, cls_instances, cls_prefix. Verified absent in quantumcircuit.py at 2.0.0.",
 [RN+"remove-circuit-cruft-30740668cf2f04e0.yaml","commit: Remove accidentally-public methods from `QuantumCircuit` (#13893)"],
 "reference",mem(QC,["cast","cbit_argument_conversion","qbit_argument_conversion","cls_instances","cls_prefix"]),
 "No replacement is provided upstream.","method_removal",True,"Upstream says no replacement; fix depends on the use.")
bc("Calibration (pulse) support is removed from circuits in 2.0.0: QuantumCircuit.calibrations / has_calibration_for / add_calibration, DAGCircuit.calibrations / has_calibration_for / add_calibration, DAGDependency.calibrations. Verified absent at 2.0.0.",
 [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml","commit: Remove calibrations APIs and related functionality (#13861)"],
 "reference",mem(QC,["calibrations","has_calibration_for","add_calibration"])+mem(DAGC,["calibrations","has_calibration_for","add_calibration"])+mem(["qiskit.dagcircuit.DAGDependency","qiskit.dagcircuit.dagdependency.DAGDependency"],["calibrations"]),
 "No replacement; pulse-level calibrations no longer exist.","field_removal",True,"No upstream replacement; fix depends on the use.")
bc("QuantumCircuit.measure_active now names the classical register it creates 'meas' instead of 'measure'. Verified: _create_creg(..., 'measure') at 1.2.0, 'meas' at 2.0.0.",
 [RN+"closes_12345-2356fd2d919e3f4a.yaml","qiskit/circuit/quantumcircuit.py"],
 "call",mem(QC,["measure_active"]),
 "Where code looks the register up by name use 'meas' instead of 'measure' (counts keys, creg lookups).")
bcs[-1]["Changed_object"]["targets"]=mem(QC,["measure_active"],True)
bc("transpile() and generate_preset_pass_manager() lost the inst_map, backend_properties, instruction_durations and timing_constraints arguments in 2.0.0 (the latter two deprecated in 1.3); custom basis_gates now raise ValueError; passing coupling_map/basis_gates together with a backend emits a UserWarning. Verified signatures at both tags; positional parameters shift in transpile().",
 [RN+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",RN+"remove-backend-props-transpiler-64aa771784084313.yaml",RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],
 "call",[T(x) for x in TR+GPM],
 "Build a Target and pass it via target=: Target.from_configuration(basis_gates=..., num_qubits=..., instruction_durations=..., timing_constraints=..., custom_name_mapping={...}); then transpile(qc, target=target).","optional_param_removal")
bc("The default optimization_level of transpile() changed from 1 to 2 in 2.0.0 (and the transpile_optimization_level user-config default). Verified: config.get('transpile_optimization_level', 1) at 1.2.0, 2 at 2.0.0 in qiskit/compiler/transpiler.py. Only calls that omit optimization_level (index 16 in the 1.2.0 signature) are affected. Implicit trivial layout is no longer produced.",
 [ "releasenotes/notes/1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml (added to the tree after 1.2.0, code change in 2.0.0)","qiskit/compiler/transpiler.py"],
 "call",[T(x) for x in TR],
 "To keep the old behaviour pass optimization_level=1 (and layout_method='trivial' or initial_layout if a trivial layout was relied on).","default_value_change",False,"",
 {"omits":[{"name":"optimization_level","position":16}]})
bc("Other transpiler API parameters tied to BackendProperties / pulse inst_map were removed in 2.0.0: Target.from_configuration (inst_map, backend_properties), PassManagerConfig.__init__ (inst_map, backend_properties, instruction_durations kept), generate_routing_passmanager (backend_properties), generate_translation_passmanager (backend_props), generate_scheduling (inst_map), DenseLayout (backend_prop), VF2Layout (properties), VF2PostLayout (properties, coupling_map), UnitarySynthesis (backend_props). Verified signatures at both tags; positional parameters shift.",
 [RN+"remove-backend-props-transpiler-64aa771784084313.yaml",RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml","commit: Remove use of `BackendProperties` (BackendV1) in transpiler pipeline (#13722)"],
 "call",[T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.target.Target","from_configuration"),
  T("qiskit.transpiler.PassManagerConfig"),T("qiskit.transpiler.passmanager_config.PassManagerConfig"),
  T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager"),
  T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"),T("qiskit.transpiler.preset_passmanagers.generate_translation_passmanager"),
  T("qiskit.transpiler.preset_passmanagers.common.generate_scheduling"),T("qiskit.transpiler.preset_passmanagers.generate_scheduling"),
  T("qiskit.transpiler.passes.DenseLayout"),T("qiskit.transpiler.passes.layout.dense_layout.DenseLayout"),
  T("qiskit.transpiler.passes.VF2Layout"),T("qiskit.transpiler.passes.layout.vf2_layout.VF2Layout"),
  T("qiskit.transpiler.passes.VF2PostLayout"),T("qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout"),
  T("qiskit.transpiler.passes.UnitarySynthesis"),T("qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis")],
 "Pass a Target instead: put gate errors/durations into a Target via Target.add_instruction / InstructionProperties and give it with target=...; drop the removed arguments.","optional_param_removal")
bc("generate_routing_passmanager's seed_transpiler default changed from None to -1 in 2.0.0; only calls that omit it are affected. Old signature: (routing_pass, target, coupling_map=None, vf2_call_limit=None, backend_properties=None, seed_transpiler=None, ...) so seed_transpiler was index 5.",
 [RN+"vf2-order-3ef2b4ca5ebd0588.yaml","qiskit/transpiler/preset_passmanagers/common.py"],
 "call",[T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
 "To keep old behaviour pass seed_transpiler=None explicitly.","default_value_change",False,"",
 {"omits":[{"name":"seed_transpiler","position":5}]})
bc("StochasticSwap and the 'stochastic' routing plugin are removed in 2.0.0 (deprecated in 1.3). Verified: qiskit/transpiler/passes/routing/stochastic_swap.py deleted. A transpile(routing_method='stochastic') string use is not locatable by name.",
 [RN+"remove-stochastic-swap-88e2d6be4c0d5713.yaml","commit: Remove deprecated stochastic swap transpiler pass (#13791)"],
 "reference",[T("qiskit.transpiler.passes.StochasticSwap"),T("qiskit.transpiler.passes.routing.StochasticSwap"),T("qiskit.transpiler.passes.routing.stochastic_swap")],
 "Use SabreSwap: transpile(..., routing_method='sabre'); for a PassManager: PassManager(SabreSwap(backend.target, 'basic')) instead of PassManager(StochasticSwap(coupling, 20, 13)).","class_removal")
bc("CXCancellation is removed in 2.0.0 (deprecated in 1.1).",
 [RN+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml","commit: Remove `CXCancellation` (#13426)"],
 "reference",[T("qiskit.transpiler.passes.CXCancellation"),T("qiskit.transpiler.passes.optimization.CXCancellation"),T("qiskit.transpiler.passes.optimization.cx_cancellation")],
 "Before: CXCancellation() After: InverseCancellation([CXGate()]) (documented as fully equivalent).","class_removal")
bc("The legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures (and base BaseSchedulerTransform) are removed in 2.0.0 (deprecated in 1.1). Verified files deleted.",
 [RN+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","commit: Remove deprecated legacy scheduling passes (#13876)"],
 "reference",[T(p+n) for p in ["qiskit.transpiler.passes.","qiskit.transpiler.passes.scheduling."] for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures"]]+[T("qiskit.transpiler.passes.scheduling.BaseSchedulerTransform"),T("qiskit.transpiler.passes.scheduling.base_scheduler"),T("qiskit.transpiler.passes.scheduling.alap"),T("qiskit.transpiler.passes.scheduling.asap"),T("qiskit.transpiler.passes.scheduling.dynamical_decoupling"),T("qiskit.transpiler.passes.scheduling.alignments.align_measures")],
 "ASAPSchedule -> ASAPScheduleAnalysis, ALAPSchedule -> ALAPScheduleAnalysis, DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule. The *Analysis passes only compute node_start_time; follow them with PadDelay (which needs target or durations).","class_removal")
bc("ConvertConditionsToIfOps is removed in 2.0.0 (deprecated in 1.3) because Instruction.condition no longer exists.",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml"],"reference",[T("qiskit.transpiler.passes.ConvertConditionsToIfOps"),T("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"),T("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops")],
 "Use IfElseOp directly to condition operations.","class_removal")
bc("PadDelay and PadDynamicalDecoupling now need a target or a durations argument at construction (they previously read the removed Instruction.duration); without them the pass errors at run time. Verified: BasePadding.__init__ gained durations in 2.0.0.",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/transpiler/passes/scheduling/padding/"],
 "call",[T("qiskit.transpiler.passes.PadDelay"),T("qiskit.transpiler.passes.scheduling.PadDelay"),T("qiskit.transpiler.passes.scheduling.padding.PadDelay"),T("qiskit.transpiler.passes.PadDynamicalDecoupling"),T("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling"),T("qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling")],
 "Pass target=backend.target (a Target) or durations=InstructionDurations(...): PadDelay(target=target).","optional_param_addition")
bc("Pulse-related transpiler passes are removed in 2.0.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates and the qiskit.transpiler.passes.calibration package. Verified absent at 2.0.0 (release note misspells NormalizeRXAngle).",
 [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml","commit: Remove pulse-related passes (#13798)"],
 "reference",[T("qiskit.transpiler.passes."+n) for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates","calibration"]]+[T("qiskit.transpiler.passes.scheduling.ValidatePulseGates"),T("qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation"),T("qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition"),T("qiskit.transpiler.passes.optimization.NormalizeRXAngle"),T("qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition"),T("qiskit.transpiler.passes.optimization.normalize_rx_angle")],
 "No replacement; pulse support is removed.","class_removal",True,"No upstream replacement; fix depends on the use.")
bc("Target pulse/calibration members are removed in 2.0.0: Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, calibration, and Target.target_to_backend_properties. Verified absent in target.py at 2.0.0.",
 [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],
 "reference",mem(TGT,["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map","calibration","target_to_backend_properties"]),
 "No replacement for calibrations; BackendProperties conversion is gone (put errors/durations in the Target).","method_removal",True,"No upstream replacement; fix depends on the use.")
bc("InstructionProperties.calibration is removed in 2.0.0: the attribute is gone and the calibration constructor argument is now silently ignored (new __new__ takes and discards extra args). Verified in target.py.",
 [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],
 "reference",mem(["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],["calibration"]),
 "Remove the calibration argument/attribute use.","field_removal",True,"No upstream replacement.")
bc("BackendV2 pulse methods removed in 2.0.0: instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel (also on GenericBackendV2).",
 [RN+"remove-pulse-eb43f66499092489.yaml"],
 "reference",mem(["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2","qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"]),
 "No replacement.","method_removal",True,"No upstream replacement.")
bc("GenericBackendV2.__init__ lost the calibrate_instructions and pulse_channels arguments in 2.0.0 (dtm kept, dt added). Verified old signature (…, control_flow, calibrate_instructions, dtm, seed, pulse_channels, noise_info) vs new (…, control_flow, dtm, dt, seed, noise_info); all after the * so keyword-only.",
 [RN+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],
 "call",[T("qiskit.providers.fake_provider.GenericBackendV2"),T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2")],
 "Drop calibrate_instructions= and pulse_channels=.","optional_param_removal")
bc("BasicSimulator.configuration() and BasicSimulator.run_experiment() are removed in 2.0.0; BasicSimulator also cannot simulate c_if control flow any more.",
 [RN+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"],
 "reference",mem(["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],["configuration","run_experiment"]),
 "Read from the backend / backend.target: configuration().n_qubits -> backend.num_qubits, basis_gates -> backend.target.operation_names, coupling_map -> backend.target.build_coupling_map(), backend_name -> backend.name.","method_removal")
bc("The deprecated decorators deprecate_function and deprecate_arguments are removed from qiskit.utils in 2.0.0.",
 [RN+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml","commit: Remove `deprecate_function` and `deprecate_arguments` decorators (#13448)"],
 "reference",[T("qiskit.utils.deprecate_function"),T("qiskit.utils.deprecate_arguments"),T("qiskit.utils.deprecation.deprecate_function"),T("qiskit.utils.deprecation.deprecate_arguments")],
 "deprecate_function -> deprecate_func; deprecate_arguments -> deprecate_arg (same module).","method_removal")
bc("The dag argument of DAGOpNode (constructor and from_instruction) is removed in 2.0.0. Verified in crates/circuit/src/dag_node.rs: (op, qargs=None, cargs=None, *, dag=None) at 1.2.0 vs (op, qargs=None, cargs=None) at 2.0.0; DAGInNode/DAGOutNode never had it in this range.",
 [RN+"removal_13022-13f237b337e3d5fb.yaml","commit: The unused parameter dag in DAGNode constructor is removed (#13863)"],
 "call",[T("qiskit.dagcircuit.DAGOpNode"),T("qiskit.dagcircuit.dagnode.DAGOpNode"),T("qiskit.dagcircuit.DAGOpNode","from_instruction"),T("qiskit.dagcircuit.dagnode.DAGOpNode","from_instruction")],
 "Remove the dag= argument.","optional_param_removal",False,"",{"keywords":["dag"]})
bc("DAGNode.sort_key is removed in 2.0.0. Verified: not defined in dagnode.py or dag_node.rs at 2.0.0.",
 [RN+"remove-deprecated-sort-key-8921c52db826c8ba.yaml","commit: Remove sort_key attribute from DAGNode (#13736)"],
 "reference",mem(["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode"],["sort_key"]),
 "Compute the key yourself: str(node.wire) for DAGInNode/DAGOutNode, else ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)).","field_removal")
bc("Result.__init__ is keyword-only and the qobj_id parameter is removed in 2.0.0. Verified: old (backend_name, backend_version, qobj_id, job_id, success, results, ...) vs new (*, backend_name=None, backend_version=None, job_id=None, success=None, results=None, ...). qobj_id can still arrive as a generic kwarg stored in metadata.",
 [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","qiskit/result/result.py"],
 "call",[T("qiskit.result.Result"),T("qiskit.result.result.Result")],
 "Use keywords only: Result(backend_name='name', backend_version=..., job_id=..., success=True, results=[...]) and drop qobj_id.","required_param_removal")
bc("MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result.models (exported from qiskit.result) in 2.0.0.",
 [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],
 "reference",[T("qiskit.qobj.utils.MeasLevel"),T("qiskit.qobj.utils.MeasReturnType"),T("qiskit.qobj.MeasLevel"),T("qiskit.qobj.MeasReturnType")],
 "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType After: from qiskit.result import MeasLevel, MeasReturnType.","alias_removal")
bc("Modules qiskit.circuit.bit, register, quantumregister and classicalregister are removed in 2.0.0 (Bit/Register moved to Rust); the classes remain exported from qiskit.circuit. Verified files deleted.",
 [RN+"add-bit-register-rust-979dd113aefb3563.yaml","git diff --name-status 1.2.0 2.0.0"],
 "reference",[T("qiskit.circuit.bit"),T("qiskit.circuit.register"),T("qiskit.circuit.quantumregister"),T("qiskit.circuit.classicalregister")],
 "Import from qiskit.circuit: from qiskit.circuit import Qubit, Clbit, QuantumRegister, ClassicalRegister, AncillaRegister, AncillaQubit, Bit, Register.","alias_removal")
bc("The base classes Bit and Register can no longer be instantiated in 2.0.0 (no #[new] in crates/circuit/src/bit.rs).",
 [RN+"add-bit-register-rust-979dd113aefb3563.yaml","crates/circuit/src/bit.rs"],
 "call",[T("qiskit.circuit.Bit"),T("qiskit.circuit.Register")],
 "Instantiate Qubit/Clbit/QuantumRegister/ClassicalRegister instead.")
bc("Release note: Bit and Register (and subclasses) can no longer be subclassed in 2.0.0, and bits are not guaranteed comparable with 'is'. Source check inconclusive: the Rust pyclasses are declared with the pyo3 'subclass' flag in bit.rs, and no test of the claim was found; recorded as non-locatable.",
 [RN+"add-bit-register-rust-979dd113aefb3563.yaml","crates/circuit/src/bit.rs"],
 "environment",None,"Not applicable until confirmed.",None,True,"Not confirmed from source (pyclass(subclass) present); needs a runtime test against 2.0.0 before locating subclasses of Bit/Register.")
bc("Mid-level change: the atomic_evolution callable of ProductFormula/LieTrotter/SuzukiTrotter/QDrift must now have the signature (evol_circuit, pauli_op, time) -> None. Verified: the 1.2.0 type accepted both forms, 2.0.0 only the new one.",
 [RN+"fixes_13858-2dacfc0431c1a6ea.yaml","qiskit/synthesis/evolution/product_formula.py"],
 "call",[T("qiskit.synthesis."+n) for n in ["ProductFormula","LieTrotter","SuzukiTrotter","QDrift"]]+[T("qiskit.synthesis.evolution."+n) for n in ["ProductFormula","LieTrotter","SuzukiTrotter","QDrift"]],
 "Before: def atomic_evolution(pauli_op, time): ...return circuit After: def atomic_evolution(evol_circuit, pauli_op, time): ...append to evol_circuit in place.")
bc("The default of idle_wires in circuit drawers changed from True to 'auto' in 2.0.0 (config circuit_idle_wires default True -> 'auto'): with auto, idle wires are hidden for circuits that have a layout. Verified in circuit_visualization.py. Calls that omit idle_wires are affected.",
 [RN+"closes_12361-d3ea2c442a4a74a7.yaml","qiskit/visualization/circuit/circuit_visualization.py"],
 "call",[T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")]+mem(QC,["draw"],True),
 "To keep the old output pass idle_wires=True explicitly.","default_value_change",False,"",{"omits":[{"name":"idle_wires","position":None}]})
bc("timeline_drawer now requires the target argument (raises when it is None) in 2.0.0, since instructions no longer carry durations. Verified: 'No target is specified' error in timeline/interface.py.",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/visualization/timeline/interface.py"],
 "call",[T("qiskit.visualization.timeline_drawer"),T("qiskit.visualization.timeline.draw")],
 "Pass target=backend.target.",None,False,"",{"omits":[{"name":"target","position":None}]})
bc("Translation-stage plugins must now respect Target gate directionality themselves, and preset pass managers no longer populate the pre_optimization stage. generate_pre_op_passmanager is deprecated.",
 [RN+"translation-direction-40059e267f77e178.yaml"],
 "subclass",[T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"),T("qiskit.transpiler.passes.synthesis.plugin.PassManagerStagePlugin")] if False else [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
 "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to your translation plugin's pass manager.")
bc("BasePassManager.run reserves the keyword property_set; it can no longer be forwarded as a kwarg to the subclass' conversion. Verified: explicit property_set parameter in 2.0.0 passmanager.py.",
 [RN+"pass-call-as-passmanager-7f874917b9b303f0.yaml","qiskit/passmanager/passmanager.py"],
 "call",[T("qiskit.passmanager.BasePassManager","run"),T("qiskit.passmanager.passmanager.BasePassManager","run")],
 "Rename your own conversion kwarg named property_set.",None,False,"",{"keywords":["property_set"]})
bc("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit instead of a BlueprintCircuit (affects NLocal, TwoLocal, RealAmplitudes, EfficientSU2, PauliFeatureMap, ZZFeatureMap ...). Both defs exist at both tags; behaviour change per note and unchanged signature.",
 [RN+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml","issue #13535"],
 "call",mem(["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit","qiskit.circuit.library.NLocal","qiskit.circuit.library.TwoLocal","qiskit.circuit.library.PauliFeatureMap","qiskit.circuit.library.ZZFeatureMap"],["copy_empty_like"],True),
 "Do not rely on the result being a BlueprintCircuit; use .copy() if a BlueprintCircuit is needed.")
bc("QPY: qpy.dump's default output version moves from QPY_VERSION 12 (1.2.0) to 14 (2.0.0; 13 became default in 1.3), so payloads written by default can only be read by newer Qiskit; and QPY_COMPATIBILITY_VERSION is raised from 10 to 13, so dump(version=N) with N<13 raises QpyError. Pulse ScheduleBlock serialisation is removed (load treats pulse gates as opaque instructions or raises QpyError). Verified in qiskit/qpy/common.py and interface.py at both tags.",
 [RN+"qpy-missing-symengine-ee8265348c992ef3.yaml",RN+"remove-pulse-qpy-07a96673c8f10e38.yaml","releasenotes/notes/1.3/add-qpy-v13-3b22ae33045af6c1.yaml","qiskit/qpy/common.py","qiskit/qpy/interface.py"],
 "call",[T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
 "Do not request version < 13; payloads of QPY 13 load in Qiskit 1.3.x/1.4.x; for older readers use an older Qiskit to write.")
bc("qpy.dump's use_symengine default changed from True to False between 1.2.0 and 2.0.0 (interface.py: 'use_symengine: bool = True' at 1.2.0, '= False' at 2.0.0), so symbolic expressions are serialised with sympy encoding unless the argument is passed. Only calls that omit it (index 3 in both signatures) are affected. Found by signature diff; no dedicated release note in range was located.",
 ["qiskit/qpy/interface.py (git diff 1.2.0 2.0.0)"],
 "call",[T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
 "Pass use_symengine=True explicitly to keep the old encoding.",
 "default_value_change",True,"No release note or PR explaining the intended migration was found in range; whether use_symengine=True is still honoured for QPY 13/14 was not verified.",{"omits":[{"name":"use_symengine","position":3}]})
bc("QuantumVolume circuit generation moved to Rust in 1.3, so a given seed now yields different unitaries/permutations than 1.2. Verified: quantum_volume.py now calls qiskit._accelerate.circuit_library.quantum_volume.",
 ["releasenotes/notes/1.3/add-qv-function-a8990e248d5e7e1a.yaml","qiskit/circuit/library/quantum_volume.py"],
 "call",[T("qiskit.circuit.library.QuantumVolume"),T("qiskit.circuit.library.quantum_volume.QuantumVolume")],
 "Regenerate reference circuits with 2.0; for the old circuit generate with Qiskit 1.2 (flatten=True) and exchange via qpy.")
bc("Modules removed in 2.0.0 that were importable at 1.2.0: qiskit.utils.multiprocessing (local_hardware_info, is_main_process), qiskit.synthesis.two_qubit.weyl (transform_to_magic_basis, weyl_coordinates), qiskit.circuit.library.standard_gates.multi_control_rotation_gates (mcrx/mcry/mcrz functions, also bound in standard_gates), and data_preparation.z_feature_map / zz_feature_map (renamed to private _z_feature_map/_zz_feature_map; ZFeatureMap/ZZFeatureMap still exported). No release note; found by diffing the tree.",
 ["git diff --name-status 1.2.0 2.0.0 -- qiskit","qiskit/circuit/library/data_preparation/__init__.py","qiskit/utils/parallel.py"],
 "reference",[T("qiskit.utils.multiprocessing"),T("qiskit.synthesis.two_qubit.weyl"),T("qiskit.circuit.library.standard_gates.multi_control_rotation_gates"),T("qiskit.circuit.library.standard_gates.mcrx"),T("qiskit.circuit.library.standard_gates.mcry"),T("qiskit.circuit.library.standard_gates.mcrz"),T("qiskit.circuit.library.data_preparation.z_feature_map"),T("qiskit.circuit.library.data_preparation.zz_feature_map")],
 "local_hardware_info/is_main_process -> qiskit.utils (local_hardware_info) / qiskit.utils.parallel (is_main_process); ZFeatureMap/ZZFeatureMap -> from qiskit.circuit.library import ...; mcrx/mcry/mcrz -> QuantumCircuit.mcrx/mcry/mcrz methods (exist at 2.0.0); the weyl helpers have no public Python replacement.",
 "alias_removal",True,"weyl helpers moved into Rust (qiskit._accelerate.two_qubit_decompose) with no documented public replacement; the mcr* function-to-method mapping is from source (QuantumCircuit.mcrx exists) not from a guide.")
bc("Environment: Python 3.8 support is dropped (requires-python '>=3.8' at 1.2.0, '>=3.9' at 2.0.0); a 64-bit platform is required (no 32-bit wheels). The release note also says sympy and symengine become optional (QPY load, ParameterExpression.sympify, array_to_latex, Operator.draw may raise MissingOptionalLibrary), but requirements.txt at 2.0.0 still lists sympy>=1.3 and symengine>=0.11,<0.14, so that claim is not confirmed from the source tree.",
 ["releasenotes/notes/1.3/py3.9-min-now-c9781484a0eb288e.yaml",RN+"64-bit-only-4132f330ec7804b3.yaml",RN+"qpy-missing-symengine-ee8265348c992ef3.yaml","pyproject.toml","requirements.txt"],
 "environment",None,"Run on Python >= 3.9 on a 64-bit platform; keep symengine<0.14 if QPY payloads from <v13 must be loaded.",None,True,"Optional status of sympy/symengine unconfirmed from requirements.txt at 2.0.0.")
bc("BackendSamplerV2 no longer clears circuit metadata before passing circuits to the wrapped backend.run() (1.3).",
 ["releasenotes/notes/1.3/backend-sampler-v2-level1-dc13af460cd38454.yaml"],
 "call",[T("qiskit.primitives.BackendSamplerV2"),T("qiskit.primitives.backend_sampler_v2.BackendSamplerV2")],
 "Backends that cannot handle circuit.metadata must strip it themselves.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
print(len(bcs))
