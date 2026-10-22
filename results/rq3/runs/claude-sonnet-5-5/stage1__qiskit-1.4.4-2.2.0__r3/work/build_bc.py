import json
N="releasenotes/notes/"
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def mods(*f): return [T(x) for x in f]
def mem(cls_paths,members,unc=False):
    return [T(c,m,unc) for c in cls_paths for m in members]
def add(desc,ref,bct,typ,targets=None,adapt="",flag=False,req="",filters=None,**kw):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    co.update(kw)
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bct,"Changed_object":co,
                "Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":req})

# 0 assembler
add("Qiskit 2.0.0 removed the legacy assembler: qiskit.compiler.assemble, qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig) and Instruction.assemble. Confirmed: qiskit/assembler/ and qiskit/compiler/assembler.py exist at 1.4.4 and are deleted at 2.2.0; qiskit.compiler and the top-level qiskit package no longer export assemble.",
 [N+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml [upgrade_misc]"],"method_removal","reference",
 mods("qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler")+[T("qiskit.circuit.Instruction","assemble"),T("qiskit.circuit.instruction.Instruction","assemble")],
 "Before: qobj = assemble(circuits, backend); backend.run(qobj) -> After: pass circuits directly to a BackendV2 (backend.run(circuits)) or to the primitives (SamplerV2/EstimatorV2). The release note states that the transpilation and primitives pipeline handles circuits directly and Qobj is obsolete; no one-to-one replacement function exists.")
# 1 qobj
add("Qiskit 2.0.0 removed the qiskit.qobj package (QasmQobj, PulseQobj, QobjHeader, QobjExperimentHeader, QasmQobjInstruction, GateCalibration, PulseLibraryItem, etc.). MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result. Confirmed: qiskit/qobj/ present at 1.4.4, absent at 2.2.0; qiskit.result exports MeasLevel/MeasReturnType (qiskit/result/models.py).",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],"class_removal","reference",
 mods("qiskit.qobj"),
 "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType -> After: from qiskit.result import MeasLevel, MeasReturnType. For Qobj classes there is no replacement: BackendV2 backends take QuantumCircuit objects directly.")
# 2 schedule/sequence/scheduler
add("Qiskit 2.0.0 removed qiskit.compiler.schedule and qiskit.compiler.sequence (circuit-to-pulse lowering) and the qiskit.scheduler package (sequence, schedule_circuit, ScheduleConfig, lowering, methods). Confirmed: qiskit/compiler/scheduler.py, sequencer.py and qiskit/scheduler/ deleted between the tags; qiskit.compiler.__init__ no longer exports them.",
 [N+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml [upgrade]",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_misc]"],"method_removal","reference",
 mods("qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.scheduler"),
 "No replacement is proposed upstream: circuits can no longer be translated to pulse schedules. Remove the calls or pin Qiskit < 2.0.")
# 3 pulse
add("Qiskit Pulse was completely removed in 2.0.0: the qiskit.pulse package, qiskit.visualization.pulse_v2 and the pulse_drawer / pulse_drawer_v2 functions, and qiskit.utils.deprecate_pulse. Confirmed: qiskit/pulse/__init__.py exists at 1.4.4 and is absent at 2.2.0; qiskit.visualization no longer imports pulse_v2.",
 [N+"2.0/remove-pulse-eb43f66499092489.yaml [upgrade, upgrade_visualization]"],"class_removal","reference",
 mods("qiskit.pulse","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_drawer_v2","qiskit.utils.deprecate_pulse"),
 "No replacement in Qiskit 2.x; upstream says users who need Pulse must stay on Qiskit < 2.0 (migration to Qiskit Dynamics is on hold). Remove pulse code paths.")
# 4 calibration members
QC=["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
DAG=["qiskit.dagcircuit.DAGCircuit"]
TG=["qiskit.transpiler.Target","qiskit.transpiler.target.Target"]
V2=["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"]
GV2=["qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"]
add("As part of Pulse removal (2.0.0) calibration members were removed: QuantumCircuit.calibrations/has_calibration_for/add_calibration, DAGCircuit.calibrations/has_calibration_for, DAGDependency.calibrations, Target.has_calibration/get_calibration/instruction_schedule_map/update_from_instruction_schedule_map, InstructionProperties.calibration, and BackendV2.instruction_schedule_map/drive_channel/measure_channel/acquire_channel/control_channel (GenericBackendV2 channel methods too). Confirmed by AST comparison of public members of the classes at both tags (all present at 1.4.4, absent at 2.2.0).",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_circuits, upgrade_transpiler]",N+"2.0/remove-pulse-eb43f66499092489.yaml [upgrade_providers]"],"method_removal","reference",
 mem(QC,["calibrations","has_calibration_for","add_calibration"])+mem(DAG,["calibrations","has_calibration_for"])+mem(["qiskit.dagcircuit.DAGDependency"],["calibrations"])
 +mem(TG,["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"])
 +mem(["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],["calibration"])
 +mem(V2+GV2,["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"]),
 "No replacement: custom gate calibrations are not supported anymore. Per-instruction durations/errors go in Target (Target.add_instruction with InstructionProperties(duration=..., error=...)).")
# 5 transpiler calibration passes
add("Pulse/calibration transpiler passes were removed in 2.0.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and rzx_templates (the qiskit.transpiler.passes.calibration package). Confirmed: files deleted between the tags, names absent from qiskit/transpiler/passes/__init__.py at 2.2.0.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"],"class_removal","reference",
 mods(*["qiskit.transpiler.passes."+n for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates","calibration"]]
   +["qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition","qiskit.transpiler.passes.optimization.normalize_rx_angle","qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation"]),
 "No replacement; remove the passes from custom pass managers.")
# 6 GenericBackendV2
add("GenericBackendV2 lost pulse support in 2.0.0: the calibrate_instructions and pulse_channels constructor arguments were removed. Old signature (num_qubits, basis_gates, coupling_map, control_flow, calibrate_instructions, dtm, seed, pulse_channels, noise_info) vs 2.2.0 (num_qubits, basis_gates, coupling_map, control_flow, dtm, dt, seed, noise_info); positional use of later arguments shifts. No argFilter written because the arguments can be passed positionally.",
 [N+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml [upgrade_providers]"],"optional_param_removal","call",
 [T(c,"__init__") for c in GV2],
 "Before: GenericBackendV2(5, calibrate_instructions=True, pulse_channels=True) -> After: GenericBackendV2(5) (drop both keywords; pass later arguments by keyword).")
# 7 BackendV1 etc
add("The BackendV1 model was removed in 2.0.0: BackendV1, BackendV2Converter, convert_to_target, qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, ...), BackendPropertyError, BackendConfigurationError, qiskit.providers.backend_compat. Consequently BackendSamplerV2/BackendEstimatorV2, transpile, generate_preset_pass_manager, plot_gate_map/plot_error_map/plot_circuit_layout no longer accept BackendV1 backends. Confirmed: qiskit/providers/models/ and backend_compat.py deleted; BackendV1 absent from qiskit/providers/backend.py and qiskit/providers/__init__.py at 2.2.0. (Targets listed are import locations; behaviour of the accepting functions is covered by the removal.)",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_providers, upgrade_primitives, upgrade_transpiler, upgrade_visualization]"],"class_removal","reference",
 mods("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.BackendV2Converter","qiskit.providers.convert_to_target","qiskit.providers.backend_compat","qiskit.providers.models","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError","qiskit.providers.fake_provider.utils.backend_converter","qiskit.providers.fake_provider.utils.json_decoder"),
 "Before: class MyBackend(BackendV1) -> After: class MyBackend(BackendV2) implementing target, max_circuits, _default_options and run(); wrap legacy config in Target. Before: BackendV2Converter(v1_backend) -> After: use a native BackendV2. Configuration/properties are read from backend.target.")
# 8 Provider ABC
add("The abstract Provider and ProviderV1 base classes were removed in 2.0.0 (deprecated since 1.1.0). Confirmed: qiskit/providers/provider.py deleted and the imports are gone from qiskit/providers/__init__.py.",
 [N+"2.0/remove_provider_abc-87b611c223311a40.yaml [upgrade_providers]"],"class_removal","reference",
 mods("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Before: class MyProvider(ProviderV1) -> After: class MyProvider: (no base class); keep a backends() method and add a get_backend(name=None, **kwargs) that calls self.backends(name, **kwargs) and raises QiskitBackendNotFoundError unless exactly one backend matches (example in the release note).")
# 9 fake V1
FP="qiskit.providers.fake_provider."
add("All BackendV1-based fake backends were removed from qiskit.providers.fake_provider in 2.0.0: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. Confirmed: module files deleted; qiskit/providers/fake_provider/__init__.py at 2.2.0 only imports GenericBackendV2 (and the V2 fakes).",
 [N+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml [upgrade_providers]"],"class_removal","reference",
 mods(*[FP+n for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","backends_v1","fake_backend","fake_qasm_backend","fake_pulse_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q"]]),
 "Before: backend = Fake5QV1() -> After: backend = GenericBackendV2(num_qubits=5) (qiskit.providers.fake_provider.GenericBackendV2), or a FakeXxxV2 backend from qiskit-ibm-runtime. Upstream states GenericBackendV2 replaced their use in tests.")
# 10 BasicSimulator
BS=["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"]
add("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed in 2.0.0, and BasicSimulator can no longer simulate classical control flow expressed with c_if/condition. Confirmed with AST member comparison of BasicSimulator at both tags.",
 [N+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml [upgrade_providers]",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_providers]"],"method_removal","reference",
 mem(BS,["configuration","run_experiment"],unc=True),
 "Before: backend.configuration().n_qubits -> After: backend.num_qubits / backend.target (individual items are read from the backend or backend.target). run_experiment has no replacement; use backend.run(circuit).")
# 11 primitives V1
PR="qiskit.primitives."
add("The V1 primitive implementations and unversioned aliases were removed in 2.0.0: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator (alias of BaseEstimatorV1), BaseSampler, plus the helpers init_circuit, init_observable and final_measurement_mapping in qiskit.primitives.utils. BaseEstimatorV1/BaseSamplerV1 and the result classes remain. Confirmed: the four implementation files are deleted and qiskit/primitives/__init__.py at 2.2.0 does not export the names.",
 [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml [upgrade_primitives]"],"class_removal","reference",
 mods(*[PR+n for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler","base.BaseEstimator","base.BaseSampler","base.base_estimator.BaseEstimator","base.base_sampler.BaseSampler","utils.init_circuit","utils.init_observable","utils.final_measurement_mapping"]]),
 "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2 (V2 interfaces take PUBs: estimator.run([(circuit, observable, params)]) and return PrimitiveResult, a different call/return shape from V1). BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (or BaseEstimatorV1/BaseSamplerV1 if V1 must be kept). init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout (or mthree.utils.final_measurement_mapping).")
# 12 result.mitigation
add("The qiskit.result.mitigation module was removed in 2.0.0, including LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utilities. Confirmed: qiskit/result/mitigation/ deleted; qiskit/result/__init__.py at 2.2.0 no longer imports them.",
 [N+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml [upgrade_misc]"],"class_removal","reference",
 mods("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
 "No replacement in Qiskit; upstream points to the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).")
# 13 classicalfunction
add("The qiskit.circuit.classicalfunction module (classical_function, BooleanExpression, ClassicalFunction, ...) was removed in 2.0.0 because it depended on tweedledum. Confirmed: qiskit/circuit/classicalfunction/ deleted.",
 [N+"2.0/remove_classical_function-7d9057bc5c77d268.yaml [upgrade_circuits]",N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml [upgrade_circuits]"],"class_removal","reference",
 mods("qiskit.circuit.classicalfunction","qiskit.circuit.classicalfunction.BooleanExpression","qiskit.circuit.classicalfunction.classical_function"),
 "Replace BooleanExpression synthesis with BitFlipOracleGate and phase oracles with PhaseOracleGate / PhaseOracle taking a string expression (names per the release note).",
 True,"The release note names BitFlipOracleGate/PhaseOracleGate as alternatives but gives no Before->After code for the @classical_function decorator; the fix depends on how the client used it. Replacement signatures not verified here.")
# 14 PhaseOracle
PO=["qiskit.circuit.library.PhaseOracle","qiskit.circuit.library.phase_oracle.PhaseOracle"]
add("PhaseOracle no longer relies on tweedledum: constructor changed from (expression, synthesizer=None, var_order=None) to (expression, var_order=None); expression can only be a string. Confirmed by signatures at both tags (synthesizer removed, so a third positional/second positional argument shifts).",
 [N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml [upgrade_circuits]"],"optional_param_removal","call",
 [T(c,"__init__") for c in PO],
 "Before: PhaseOracle(expr, synthesizer=s) -> After: PhaseOracle(expr) (drop synthesizer); expression must be a str, ClassicalElement is no longer accepted.")
# 15 removed passes
TP="qiskit.transpiler.passes."
add("Deprecated transpiler passes were removed in 2.0.0: StochasticSwap (and the 'stochastic' routing plugin / routing_method='stochastic'), CXCancellation, ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures and ConvertConditionsToIfOps. Confirmed: modules deleted and names gone from qiskit/transpiler/passes/__init__.py (StochasticSwapPassManager plugin class also gone).",
 [N+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",N+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",N+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"class_removal","reference",
 mods(*[TP+n for n in ["StochasticSwap","CXCancellation","ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures","ConvertConditionsToIfOps","routing.StochasticSwap","routing.stochastic_swap","optimization.CXCancellation","optimization.cx_cancellation","scheduling.ASAPSchedule","scheduling.ALAPSchedule","scheduling.DynamicalDecoupling","scheduling.AlignMeasures","scheduling.alap","scheduling.asap","scheduling.dynamical_decoupling","scheduling.base_scheduler","scheduling.alignments.align_measures","utils.ConvertConditionsToIfOps","utils.convert_conditions_to_if_ops"]]),
 "StochasticSwap -> SabreSwap (transpile(..., routing_method='stochastic') -> routing_method='sabre'); CXCancellation() -> InverseCancellation([CXGate()]); ASAPSchedule/ALAPSchedule -> ASAPScheduleAnalysis/ALAPScheduleAnalysis + PadDelay; DynamicalDecoupling -> PadDynamicalDecoupling (after a scheduling analysis pass); AlignMeasures -> ConstrainedReschedule; ConvertConditionsToIfOps -> use IfElseOp directly.")
# 16 c_if / condition
INS=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"]
GT=["qiskit.circuit.Gate","qiskit.circuit.gate.Gate"]
ISET=["qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"]
add("Classical conditions on instructions were removed in 2.0.0: Instruction.c_if, Instruction.condition, Instruction.condition_bits and InstructionSet.c_if (also c_if overrides on Barrier, Delay, Store and control-flow ops). Confirmed: AST member diff shows them present at 1.4.4 and absent at 2.2.0. c_if uses uncertain receivers because it is almost always chained on gate-call results (qc.x(0).c_if(...)).",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"],"method_removal","reference",
 mem(INS+GT+ISET,["c_if"],unc=True)+mem(INS+GT,["condition","condition_bits"]),
 "Before: qc.x(0).c_if(0, 1) -> After: with qc.if_test((qc.clbits[0], True)): qc.x(0)  (IfElseOp via QuantumCircuit.if_test; for a register use (creg, value)).")
# 17 duration/unit attrs
add("Instruction.duration and Instruction.unit (and on Gate) were removed in 2.0.0 (deprecated 1.3.0). Confirmed removed from instruction.py at 2.2.0.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"],"field_removal","reference",
 mem(INS+GT,["duration","unit"]),
 "Before: gate.duration = 100 -> After: set the duration on the Target: target['gate_name'][(qubits,)].duration = seconds (InstructionProperties.duration, always in seconds). Passes that need durations must now be given target= or durations=.")
# 18 ctor
add("The duration and unit constructor arguments of Instruction and Gate were removed in 2.0.0: Instruction.__init__(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None) became (name, num_qubits, num_clbits, params, label=None); Gate.__init__(name, num_qubits, params, label=None, duration=None, unit='dt') became (name, num_qubits, params, label=None). Positional label for Instruction therefore moves. Confirmed from signatures. Subclasses that forward duration/unit through super().__init__ are affected.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"],"optional_param_removal","call",
 [T(c,"__init__") for c in INS+GT],
 "Before: Instruction('name', 1, 0, [], duration=10, unit='dt') -> After: Instruction('name', 1, 0, []); pass label by keyword.")
# 19 QC internals
add("Internal helper methods on QuantumCircuit were removed in 2.0.0: cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion (deprecated 1.2). Confirmed from AST member diff. cast is a generic name so only receivers traced to QuantumCircuit are matched for it.",
 [N+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml [upgrade_circuits]"],"method_removal","reference",
 mem(QC,["cast"])+mem(QC,["cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion"],unc=True),
 "No replacement is provided (internal helpers). Inline the logic, e.g. use QuantumCircuit.qubits / find_bit / indexing instead of qbit_argument_conversion.")
# 20 add_control
add("The internal function qiskit.circuit.add_control.add_control was removed in 2.0.0. Confirmed: qiskit/circuit/add_control.py exists at 1.4.4 and not at 2.2.0.",
 [N+"2.0/private-add_control-2367872c0f7136c4.yaml [upgrade_circuits]"],"method_removal","reference",
 mods("qiskit.circuit.add_control"),
 "Before: add_control(SomeGate(...), n) -> After: SomeGate(...).control(n)  (Gate.control).")
# 21 transpile / gpm removed args
TR=["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"]
GPM=["qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]
add("transpile() and generate_preset_pass_manager() lost arguments in 2.0.0: inst_map, backend_properties, instruction_durations, timing_constraints (transpile also keeps dt; custom basis gates via basis_gates raise ValueError; BackendV1 backends no longer accepted). Signatures: transpile 1.4.4 (circuits, backend, basis_gates, inst_map, coupling_map, backend_properties, initial_layout, ..., scheduling_method, instruction_durations, dt, approximation_degree, timing_constraints, seed_transpiler, ...) vs 2.2.0 without those four; generate_preset_pass_manager likewise. Removal shifts positional arguments (coupling_map moves from index 4 to 3), so no argFilter is written. A UserWarning is also raised when coupling_map/basis_gates are given together with a backend.",
 [N+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"],"optional_param_removal","call",
 mods(*(TR+GPM)),
 "Before: transpile(qc, backend, instruction_durations=d, timing_constraints=t) -> After: build target = Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=d, timing_constraints=t) and call transpile(qc, target=target). Remove inst_map and backend_properties; add instructions/errors via Target.add_instruction. Custom basis gates: Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, custom_name_mapping={'my_x': XGate()}).")
# 22 PassManagerConfig
add("PassManagerConfig.__init__ lost inst_map and backend_properties in 2.0.0 (signature at 1.4.4 had inst_map after basis_gates and backend_properties after instruction_durations; both gone at 2.2.0), shifting positional arguments.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__")],
 "Remove inst_map= and backend_properties=; pass target= (a Target) instead and use keywords for remaining arguments.")
# 23 Target.from_configuration
add("Target.from_configuration lost inst_map and backend_properties in 2.0.0 (1.4.4: basis_gates, num_qubits, coupling_map, inst_map, backend_properties, instruction_durations, ...; 2.2.0: basis_gates, num_qubits, coupling_map, instruction_durations, ...). Positional arguments after coupling_map shift. Also Target.target_to_backend_properties (module function qiskit.transpiler.target.target_to_backend_properties) was removed.",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler]",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"],"optional_param_removal","call",
 [T(c,"from_configuration") for c in TG],
 "Remove inst_map= and backend_properties=; add instruction errors/durations with Target.add_instruction(..., properties={qargs: InstructionProperties(duration=..., error=...)}).")
add("qiskit.transpiler.target.target_to_backend_properties was removed in 2.0.0 together with BackendProperties. Confirmed: defined at 1.4.4 (target.py), absent at 2.2.0.",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler]"],"method_removal","reference",
 mods("qiskit.transpiler.target.target_to_backend_properties")+mem(TG,["target_to_backend_properties"]),
 "No replacement: BackendProperties no longer exists; read errors/durations from the Target.")
# 25 pass ctor args
add("Pass constructors lost BackendProperties-related arguments in 2.0.0: DenseLayout(coupling_map, backend_prop, target) -> (coupling_map, target); VF2Layout(..., time_limit, properties, max_trials, target) -> (..., time_limit, max_trials, target); VF2PostLayout(target, coupling_map, properties, seed, ...) -> (target, seed, ...); UnitarySynthesis(basis_gates, approximation_degree, coupling_map, backend_props, pulse_optimize, ...) -> without backend_props. Confirmed from signatures at both tags; positional arguments after the removed one shift.",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [T(p+n,"__init__") for p in [TP] for n in ["DenseLayout","VF2Layout","VF2PostLayout","UnitarySynthesis"]]
 +[T(TP+"layout."+m+"."+c,"__init__") for m,c in [("dense_layout","DenseLayout"),("vf2_layout","VF2Layout"),("vf2_post_layout","VF2PostLayout")]]+[T(TP+"synthesis.unitary_synthesis.UnitarySynthesis","__init__")],
 "Before: VF2Layout(cmap, properties=props) -> After: VF2Layout(target=target); VF2PostLayout(target=t, coupling_map=c, properties=p) -> VF2PostLayout(target=t); DenseLayout(cmap, backend_prop=p) -> DenseLayout(target=target); UnitarySynthesis(basis_gates, backend_props=p) -> UnitarySynthesis(target=target).")
# 26 routing/translation pm
PP="qiskit.transpiler.preset_passmanagers."
add("generate_routing_passmanager lost backend_properties and generate_translation_passmanager lost backend_props in 2.0.0 (1.4.4: generate_routing_passmanager(routing_pass, target, coupling_map, vf2_call_limit, backend_properties, seed_transpiler, ...); 2.2.0 without backend_properties). Positional arguments after the removed one shift.",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 mods(*[PP+n for n in ["generate_routing_passmanager","generate_translation_passmanager","common.generate_routing_passmanager","common.generate_translation_passmanager"]]),
 "Remove backend_properties= / backend_props=; supply a Target as the target argument carrying that information.")
# 27 seed default
add("The default of seed_transpiler in generate_routing_passmanager changed from None to -1 in 2.0.0 (confirmed in common.py at both tags). The pass VF2PostLayout is configured with it; restore the old behaviour by passing seed_transpiler=None. Old signature position of seed_transpiler: index 5 (routing_pass, target, coupling_map, vf2_call_limit, backend_properties, seed_transpiler), hence omits position 5.",
 [N+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml [upgrade_transpiler]"],"default_value_change","call",
 mods(*[PP+n for n in ["generate_routing_passmanager","common.generate_routing_passmanager"]]),
 "Before: generate_routing_passmanager(rp, target) -> After (same behaviour): generate_routing_passmanager(rp, target, seed_transpiler=None).",
 filters={"omits":[{"name":"seed_transpiler","position":5}]})
# 28 Pad passes
add("PadDelay and PadDynamicalDecoupling now require a target or a durations (InstructionDurations) argument; without either, the pass raises TranspilerError because instructions no longer carry duration. Confirmed in BasePadding (2.2.0: __init__(target=None, durations=None), error when neither is set). PadDelay signature gained durations (fill_very_end, target, durations).",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"optional_param_addition","call",
 [T(TP+"PadDelay","__init__"),T(TP+"PadDynamicalDecoupling","__init__"),T(TP+"scheduling.padding.pad_delay.PadDelay","__init__"),T(TP+"scheduling.padding.dynamical_decoupling.PadDynamicalDecoupling","__init__")],
 "Before: PadDelay() -> After: PadDelay(target=backend.target) (or durations=InstructionDurations(...)); likewise PadDynamicalDecoupling(target=..., dd_sequence=...).",
 )
# 29 DAGOpNode dag kw
add("The deprecated keyword-only argument dag of DAGOpNode.__init__ (unused since 1.3) was removed in 2.0.0. Confirmed in crates/circuit/src/dag_node.rs: signature (op, qargs=None, cargs=None, *, dag=None) at 1.4.4 and (op, qargs=None, cargs=None) at 2.2.0. The release note also names DAGInNode/DAGOutNode, but only the DAGOpNode signature change was confirmed in source.",
 [N+"2.0/removal_13022-13f237b337e3d5fb.yaml [upgrade_circuits]"],"optional_param_removal","call",
 [T("qiskit.dagcircuit.DAGOpNode","__init__"),T("qiskit.dagcircuit.dagnode.DAGOpNode","__init__")],
 "Before: DAGOpNode(op, qargs, cargs, dag=dag) -> After: DAGOpNode(op, qargs, cargs).",
 filters={"keywords":["dag"]})
# 30 sort_key
DN=["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode"]
add("DAGNode.sort_key was removed in 2.0.0 (deprecated 1.4.0). Confirmed: pub sort_key field/getter present in crates/circuit/src/dag_node.rs at 1.4.4, absent at 2.2.0.",
 [N+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml [upgrade_transpiler]"],"field_removal","reference",
 mem(DN,["sort_key"],unc=True),
 "Reproduce it: def get_sort_key(node): return str(node.wire) if isinstance(node,(DAGInNode,DAGOutNode)) else ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)).")
# 31 control_flow_op_nodes
add("DAGCircuit.control_flow_op_nodes() now always returns a list (previously None when there were no control-flow nodes). Confirmed in crates/circuit/src/dag_circuit.rs (return type Vec at 2.2.0). Code testing 'is None' breaks silently.",
 [N+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml [upgrade_circuits]"],None,"call",
 mem(DAG,["control_flow_op_nodes"],unc=True),
 "Before: if dag.control_flow_op_nodes() is None: ... -> After: nodes = dag.control_flow_op_nodes(); if not nodes: ...")
# 32 BlueprintCircuit.copy_empty_like
BP=["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"]
add("BlueprintCircuit.copy_empty_like now returns a plain empty QuantumCircuit (same qubits/clbits and metadata) rather than a BlueprintCircuit; BlueprintCircuit.copy still returns a BlueprintCircuit. From the 2.0.0 release note (#13535); behaviour not re-derived from tests here.",
 [N+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml [upgrade]"],None,"call",
 mem(BP,["copy_empty_like"]),
 "Code relying on the result being a BlueprintCircuit (e.g. calling blueprint-specific attributes) should use copy() instead.")
# 33 measure_active
add("QuantumCircuit.measure_active now names the classical register it creates 'meas' instead of 'measure' (2.0.0). Confirmed: _create_creg(..., 'meas') at 2.2.0 (quantumcircuit.py).",
 [N+"2.0/closes_12345-2356fd2d919e3f4a.yaml [upgrade_circuits]"],None,"call",
 mem(QC,["measure_active"]),
 "Before: qc.measure_active(); counts keyed on register 'measure' -> After: register is named 'meas'; update lookups such as result.data.measure -> result.data.meas.")
# 34 Result
RS=["qiskit.result.Result","qiskit.result.result.Result"]
add("Result.__init__ is keyword-only in 2.0.0: 1.4.4 signature (*args, date, status, header, **kwargs) vs 2.2.0 (*, backend_name, backend_version, job_id, success, results, date, status, header, **kwargs). qobj_id is no longer treated specially (it ends up in metadata as a generic kwarg).",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],"param_reordering","call",
 [T(c,"__init__") for c in RS],
 "Before: Result('name', '1', ...) -> After: Result(backend_name='name', backend_version='1', ...). qobj_id=... lands in result._metadata.")
# 35 Bit / Register
add("Bit and Register base classes can no longer be instantiated directly (2.0.0; Rust-backed, no Python constructor on the base types — bit.rs documents that they cannot be instantiated and exist only for type checks), and Bit/Register are no longer guaranteed identity-comparable with 'is' since instances may be re-allocated on each Python access. Only direct instantiation of the base classes was confirmed from source; the release note's claim that subclassing is impossible is not supported by the pyclass flags (subclass=true) and is not asserted here.",
 [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml [upgrade_circuits]"],None,"call",
 [T("qiskit.circuit.Bit","__init__"),T("qiskit.circuit.Register","__init__")],
 "Before: Bit() / Register(3) -> After: use Qubit()/Clbit() and QuantumRegister/ClassicalRegister; compare bits with == instead of 'is'.",
 True,"Subclassing restrictions and is-identity behaviour not verified beyond the release note.")
add("Custom subclasses of Bit and Register are no longer supported in 2.0.0 per the release note ('can no longer be subclassed'). Source check: crates/circuit/src/bit.rs still declares the Bit/Register pyclasses with subclass=true, so the exact failure for third-party subclasses was not reproduced.",
 [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml [upgrade_circuits]"],"base_class_removal","subclass",
 [T("qiskit.circuit.Bit"),T("qiskit.circuit.Register"),T("qiskit.circuit.Qubit"),T("qiskit.circuit.Clbit"),T("qiskit.circuit.QuantumRegister"),T("qiskit.circuit.ClassicalRegister")],
 "Use composition (wrap a Qubit/Clbit) instead of inheriting; no upstream Before->After code given.",
 True,"Release note states subclassing is impossible, but crates/circuit/src/bit.rs still marks Bit/Register as pyclass(subclass). Exact failure mode for subclasses of Qubit/Clbit/registers not confirmed.")
# 37 idle_wires
add("The default of idle_wires in the circuit drawers changed to 'auto' in 2.0.0: idle wires are hidden when the circuit has a layout (transpiled circuits) and shown otherwise. Confirmed in circuit_visualization.py (default_idle_wires = config.get('circuit_idle_wires', 'auto'); 'auto' -> circuit._layout is None). Previously idle wires were always shown by default.",
 [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml [upgrade_visualization]"],"default_value_change","call",
 [T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")]+mem(QC,["draw"]),
 "To keep the old output pass idle_wires=True: qc.draw(idle_wires=True).",
 )
# 38 timeline
add("timeline_drawer (qiskit.visualization.timeline.draw) now requires the target argument in 2.0.0 because instructions no longer carry durations; with target=None it raises. Confirmed in timeline/interface.py (raises when target is None at 2.2.0).",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_visualization]"],"default_value_change","call",
 mods("qiskit.visualization.timeline_drawer","qiskit.visualization.timeline.draw","qiskit.visualization.timeline.interface.draw"),
 "Before: timeline_drawer(scheduled_circuit) -> After: timeline_drawer(scheduled_circuit, target=backend.target).",
 filters={"omits":[{"name":"target","position":None}]})
# 39 qpy
add("QPY changed in 2.0.0-2.2.0: qpy.dump now emits version 16 by default (QPY_VERSION 13 -> 16 across 1.4.4 -> 2.2.0); QPY_COMPATIBILITY_VERSION was raised from 10 to 13, so dump(version=<13) raises QpyError; ScheduleBlock serialization was removed (loading pulse payloads yields opaque instructions or QpyError); load can raise MissingOptionalLibrary for v10-12 payloads needing symengine/sympy. Confirmed in qiskit/qpy/common.py and interface.py. Files written by 2.2 with the default version are not readable by Qiskit < 2.2.",
 [N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",N+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml",N+"2.2/qpy-circuit-start-table-ac5d23c239bc4c68.yaml"],None,"call",
 mods("qiskit.qpy.dump","qiskit.qpy.load","qiskit.qpy.interface.dump","qiskit.qpy.interface.load"),
 "If an older consumer must read the file: qpy.dump(circuits, f, version=13) (13 is the lowest supported). Install symengine (0.11.0 or 0.13.0) to load v10-12 payloads using it.")
# 40 environment: optional deps
add("Environment: Qiskit 2.x no longer requires sympy (2.0/2.1), symengine (2.1) or python-dateutil (2.1) as install dependencies, drops 32-bit platforms (Linux i686, 32-bit Windows) in 2.0.0, and raises the minimum Rust to 1.79 (2.0) then 1.85 (2.2) for source builds. Clients that relied on Qiskit pulling these in must declare them directly.",
 [N+"2.0/64-bit-only-4132f330ec7804b3.yaml",N+"2.1/no-sympy-19687d5ca814042c.yaml",N+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",N+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",N+"2.2/bump-msrv-185-42b9306217cb816a.yaml"],None,"environment",
 None,
 "Add sympy / symengine / python-dateutil to the client's own requirements if used directly.")
# 41 sympy-needing APIs
add("These APIs raise MissingOptionalLibrary when sympy is not installed (2.0/2.1): ParameterExpression.sympify, array_to_latex, Operator.draw, and SparsePauliOp.simplify with parameterized coefficients. Source not re-read for each method; taken from release notes.",
 [N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml [upgrade_circuits, upgrade_visualization]",N+"2.1/no-sympy-19687d5ca814042c.yaml"],None,"call",
 mem(["qiskit.circuit.ParameterExpression","qiskit.circuit.parameterexpression.ParameterExpression"],["sympify"])+mods("qiskit.visualization.array_to_latex")+mem(["qiskit.quantum_info.SparsePauliOp"],["simplify"]),
 "Add sympy to the client's dependencies (pip install sympy) when these are used.",
 True,"Only release-note evidence; the failure depends on the environment (sympy absent). Operator.draw omitted from targets because 'draw' is generic.")
# 42 SK defaults
SK=["qiskit.transpiler.passes.SolovayKitaev","qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev"]
add("SolovayKitaev default recursion_degree changed from 3 to 5 (signature at 1.4.4: (recursion_degree=3, basic_approximations=None); 2.2.0: (recursion_degree=5, basic_approximations=None, basis_gates=None, depth=12)); the Rust implementation also uses new default depth=12 and a new binary file format for basic approximations (legacy .npy files can still be loaded; files saved by 2.2 cannot be read by older versions). Outputs of the pass change for callers relying on the defaults.",
 [N+"2.1/sk-rust-cfd5b85115e7e858.yaml [upgrade_synthesis]"],"default_value_change","call",
 [T(c,"__init__") for c in SK],
 "To keep the previous behaviour pass SolovayKitaev(recursion_degree=3) explicitly (precision then also depends on basic_approximations depth).",
 filters={"omits":[{"name":"recursion_degree","position":0}]})
# 43 qsd
add("qs_decomposition defaults for opt_a1 and opt_a2 changed from True to None (2.2.0), which selects the optimization based on whether the unitary is controlled. Confirmed from signatures at both tags. Restore with opt_a1=True, opt_a2=True.",
 [N+"2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml [upgrade_synthesis]"],"default_value_change","call",
 mods("qiskit.synthesis.qs_decomposition","qiskit.synthesis.unitary.qsd.qs_decomposition"),
 "Before: qs_decomposition(mat) -> After (same behaviour): qs_decomposition(mat, opt_a1=True, opt_a2=True).")
# 44 ProductFormula
add("The atomic_evolution argument of ProductFormula, LieTrotter, SuzukiTrotter and QDrift now must have the signature (circuit, pauli_operator, time) appended into the existing circuit (2.0.0; the old (operator, time) -> circuit form was accepted with a deprecation at 1.4.4 in QDrift and is not any more). The 2.2.0 constructors also gained atomic_evolution_sparse_observable. Positional index of atomic_evolution differs per class, so no filter is written.",
 [N+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml [upgrade_synthesis]",N+"1.3/product-formula-improvements-1bc40650151cf107.yaml (1.3 origin)"],None,"call",
 [T(c,"__init__") for c in ["qiskit.synthesis.ProductFormula","qiskit.synthesis.LieTrotter","qiskit.synthesis.SuzukiTrotter","qiskit.synthesis.QDrift","qiskit.synthesis.evolution.ProductFormula","qiskit.synthesis.evolution.LieTrotter","qiskit.synthesis.evolution.SuzukiTrotter","qiskit.synthesis.evolution.QDrift"]],
 "Before: def atomic(op, time): qc = QuantumCircuit(n); ...; return qc -> After: def atomic(circuit, op, time): circuit.<append evolution of op for time>; (no return value).",
 True,"Release note gives the new function shape but no worked Before->After; replacement body depends on the client's custom evolution.")
# 45 translation plugin
add("Translation-stage plugins must now respect gate directionality of the Target themselves: the preset pass managers no longer add GateDirection fix-up passes (2.0.0). The preset pass managers also no longer populate the implicit pre_optimization stage, and 'default' is a reserved plugin name for routing and translation stages. Subclass targets are all PassManagerStagePlugin subclasses (also layout/routing); only translation plugins are affected.",
 [N+"2.0/translation-direction-40059e267f77e178.yaml [upgrade_transpiler]",N+"2.0/default-routing-e63e1bf5a1a78891.yaml",N+"2.0/default-translation-stage-9d0335e354751af0.yaml"],None,"subclass",
 [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
 "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the pass manager returned by a custom translation plugin (example in the release note).")
# 46 library definitions
add("Definitions of circuit-library objects changed (2.1/2.2), altering gate counts/decomposition: HalfAdderGate now uses adder_ripple_r25 (was adder_qft_d00; confirmed in adder.py), ModularAdderGate uses adder_modular_v17, excitation_preserving/ExcitationPreserving use XXPlusYYGate instead of RXX+RYY. Results are equivalent but circuits differ.",
 [N+"2.1/add-new-half-adder-6532be58252b2a86.yaml",N+"2.2/VanRentergem_modular_adder-957957b56b8e57fb.yaml",N+"2.1/excitation-preserving-xx-plus-yy-7c72028cd09f9d04.yaml"],None,"reference",
 mods("qiskit.circuit.library.HalfAdderGate","qiskit.circuit.library.ModularAdderGate","qiskit.circuit.library.excitation_preserving","qiskit.circuit.library.ExcitationPreserving"),
 "To obtain the old HalfAdderGate/ModularAdderGate circuit use qiskit.synthesis.adder_qft_d00 (kind='half' for the half adder).")
# 47 MCX control annotated
add("XGate/CXGate/CCXGate/C3XGate/C4XGate/MCXGate .control(annotated=True) no longer return an AnnotatedOperation; they return the explicit MCXGate (2.2.0). Confirmed: XGate.control at 2.2.0 ignores annotated and returns MCXGate; at 1.4.4 it branched on annotated.",
 [N+"2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml [upgrade_circuits]"],None,"call",
 mem(["qiskit.circuit.library.XGate","qiskit.circuit.library.CXGate","qiskit.circuit.library.CCXGate","qiskit.circuit.library.C3XGate","qiskit.circuit.library.C4XGate","qiskit.circuit.library.MCXGate"],["control"]),
 "Code that checks isinstance(result, AnnotatedOperation) after .control(..., annotated=True) must handle an MCXGate instead.")
# 48 deprecate decorators
add("The deprecated decorators qiskit.utils.deprecate_function and qiskit.utils.deprecate_arguments were removed in 2.0.0. Confirmed: absent from qiskit/utils/__init__.py and deprecation.py at 2.2.0.",
 [N+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml [upgrade_misc]"],"method_removal","reference",
 mods("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (qiskit.utils).")
# 49 thresholds
add("RemoveIdentityEquivalent's minimum tolerance was raised from machine epsilon to 1e-12 (confirmed: MINIMUM_TOL = 1e-12 in crates/transpiler/src/passes/remove_identity_equiv.rs at 2.2.0; f64::EPSILON at 1.4.4) and CommutationChecker now uses average gate fidelity above 1 - 1e-12 to decide commutation (release note only). Output circuits may change slightly.",
 [N+"2.0/cc-gate-fidelity-bde7a01dc8c56e29.yaml [upgrade]"],None,"reference",
 mods(TP+"RemoveIdentityEquivalent","qiskit.circuit.commutation_checker.CommutationChecker"),
 "No code change required; to restore previous strictness there is no documented option.",
 True,"No documented API to restore the old thresholds; CommutationChecker threshold change not verified in source.")
# 50 gate-count/other: SparsePauliOp
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
print(len(bcs))
