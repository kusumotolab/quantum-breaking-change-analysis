import json,sys
out=sys.argv[1]
N="releasenotes/notes/2.0/"
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if unc: d["uncertain"]=True
    return d
def bc(desc,typ,bctype,targets,adapt,refs,req="",argf=None):
    co={"type":typ}
    if targets: co["targets"]=targets
    if argf: co["argFilters"]=argf
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":refs,"bc_type":bctype,
      "Changed_object":co,"Adaptation_method":adapt,"RequireInfoFlag":bool(req),"RequireInfo":req})
def mods(*names): return [T(n) for n in names]

# ---- module / class removals
bc("Qiskit 2.0.0 removed Qiskit Pulse entirely: the qiskit.pulse package (37 files at 1.3.1, none at 2.5.2), pulse visualization (qiskit.visualization.pulse_v2 and the pulse_drawer / pulse_drawer_v2 names in qiskit.visualization), ScheduleBlock QPY support and pulse fake backends. Verified: qiskit/pulse and qiskit/visualization/pulse_v2 are absent at 2.5.2 and qiskit/visualization/__init__.py no longer binds pulse_drawer.",
   "reference",None,mods("qiskit.pulse","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_drawer_v2"),
   "No replacement in Qiskit 2.x. The release note states Pulse migration to Qiskit Dynamics is on hold; code that needs pulse must stay on Qiskit < 2.0 (e.g. pin qiskit<2). Client code that builds schedules, calibrations or pulse drawings has to be removed or reworked by hand.",
   [N+"remove-pulse-eb43f66499092489.yaml (upgrade, upgrade_visualization)"])
bc("Qiskit 2.0.0 removed the Qobj data model (module qiskit.qobj and all its classes: QasmQobj, PulseQobj, QobjHeader, QobjExperimentHeader, QasmQobjInstruction, QasmQobjExperiment, QasmQobjConfig, QasmQobjExperimentConfig, QasmExperimentCalibrations, GateCalibration, PulseQobjInstruction, PulseQobjExperiment, PulseQobjConfig, PulseQobjExperimentConfig, QobjMeasurementOption, PulseLibraryItem). Verified: qiskit/qobj has no files at 2.5.2. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result.",
   "reference",None,mods("qiskit.qobj"),
   "Before: from qiskit.qobj import QasmQobj / from qiskit.qobj.utils import MeasLevel, MeasReturnType -> After: no Qobj replacement (use QPY or OpenQASM for serialization, BackendV2 + primitives for execution); from qiskit.result import MeasLevel, MeasReturnType.",
   [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)"])
bc("Qiskit 2.0.0 removed the assembler: qiskit.compiler.assemble, qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig) and Instruction.assemble. Verified: qiskit/assembler and qiskit/compiler/assembler.py are absent and qiskit/compiler/__init__.py exports only transpile at 2.5.2.",
   "reference",None,mods("qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler")+[T("qiskit.circuit.Instruction","assemble",True)],
   "Before: qobj = assemble(circuits, backend, shots=...) -> After: no Qobj; run circuits through a BackendV2.run(circuit, ...) or a primitive (SamplerV2/EstimatorV2). Parameter binding that assemble offered is covered by QuantumCircuit.assign_parameters.",
   [N+"remove-assemble-2d5d9cea4ca504f5.yaml (upgrade_misc)"])
bc("Qiskit 2.0.0 removed the BackendV1 model: BackendV1, BackendV2Converter, convert_to_target, BackendPropertyError, BackendConfigurationError and all of qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, UchannelLO, GateConfig, PulseDefaults, PulseQobjDef, Command, GateProperties, Nduv, models.JobStatus). Verified: absent at 2.5.2, qiskit/providers/__init__.py and qiskit/providers/backend_compat.py no longer exist/export them.",
   "reference",None,mods("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.BackendV2Converter","qiskit.providers.backend_compat","qiskit.providers.convert_to_target","qiskit.providers.models"),
   "Before: class MyBackend(BackendV1) / BackendV2Converter(backend_v1) -> After: subclass BackendV2 and expose a Target (see https://qisk.it/backendV1-to-V2); for models.JobStatus use qiskit.providers.JobStatus. The mapping from BackendProperties/BackendConfiguration to Target depends on how the client used them.",
   [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers)","releasenotes/notes/1.2/backendv1-d0d0642ed38fed3c.yaml (migration paths)"],
   "")
bc("Qiskit 2.0.0 removed the abstract base classes Provider and ProviderV1 (qiskit.providers.Provider/ProviderV1, qiskit.providers.provider). Verified: qiskit/providers/provider.py is absent at 2.5.2 and not exported by qiskit.providers.",
   "reference",None,mods("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
   "Before: class MyProvider(ProviderV1) -> After: drop the base class and keep a plain class with backends() and (optionally) a get_backend(name=None, **kwargs) method that raises QiskitBackendNotFoundError, as shown in the note.",
   [N+"remove_provider_abc-87b611c223311a40.yaml"])
bc("Qiskit 2.0.0 removed the BackendV1-based fake backends and bases from qiskit.providers.fake_provider (FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1). Verified: the defining files are absent at 2.5.2.",
   "reference",None,[T("qiskit.providers.fake_provider."+n) for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1"]]+mods("qiskit.providers.fake_provider.backends_v1","qiskit.providers.fake_provider.fake_backend"),
   "Before: backend = Fake5QV1() -> After: backend = GenericBackendV2(num_qubits=5, ...) (the note names GenericBackendV2 as the replacement; qubit count, basis gates and coupling map must be chosen by the client).",
   [N+"remove-fake-v1-backends-b66bc47886702904.yaml"])
bc("Qiskit 2.0.0 removed the V1 primitive implementations and aliases: qiskit.primitives Estimator, Sampler, BackendEstimator, BackendSampler, and the aliases BaseEstimator/BaseSampler (use the explicit BaseEstimatorV1/V2, BaseSamplerV1/V2). BaseEstimatorV1/BaseSamplerV1 remain. Verified: estimator.py, sampler.py, backend_estimator.py and backend_sampler.py are absent at 2.5.2.",
   "reference",None,[T("qiskit.primitives."+n) for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator.Estimator","sampler.Sampler","backend_estimator","backend_sampler"]]+[T("qiskit.primitives.base."+n) for n in ["BaseEstimator","BaseSampler"]],
   "Before: from qiskit.primitives import Estimator, Sampler, BackendEstimator, BackendSampler -> After: StatevectorEstimator, StatevectorSampler, BackendEstimatorV2, BackendSamplerV2. The V2 interfaces use PUB inputs (run([(circuit, observable, params)])) and return PrimitiveResult, so call sites must be rewritten, not just renamed.",
   [N+"remove-v1-primitive-impl-65ef9518013a1778.yaml"])
bc("Qiskit 2.0.0 removed qiskit.primitives.utils helpers init_circuit, init_observable and final_measurement_mapping (only used by V1 primitives). Verified: absent at 2.5.2.",
   "reference","method_removal" if False else None,[T("qiskit.primitives.utils.init_circuit"),T("qiskit.primitives.utils.init_observable"),T("qiskit.primitives.utils.final_measurement_mapping")],
   "Before: init_circuit(state) -> After: QuantumCircuit.initialize / qc.initialize(state); init_observable(obs) -> SparsePauliOp(obs); final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping.",
   [N+"remove-v1-primitive-impl-65ef9518013a1778.yaml"])
bc("Qiskit 2.0.0 removed qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utils). Verified: qiskit/result/mitigation/ files are absent at 2.5.2.",
   "reference",None,mods("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
   "No alternative in Qiskit; the note says the functionality is superseded by the mthree package (Qiskit/qiskit-addon-mthree).",
   [N+"remove-result-mitigators-e9b97fb2f9349b1c.yaml"])
bc("Qiskit 2.0.0 removed qiskit.scheduler (sequence, schedule_circuit, ScheduleConfig, lowering) and qiskit.compiler.schedule / qiskit.compiler.sequence. Verified: qiskit/scheduler is absent and qiskit.compiler exports only transpile at 2.5.2.",
   "reference",None,mods("qiskit.scheduler","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer"),
   "No replacement; the note says they relied on translating circuits to pulse, which no longer exists.",
   [N+"remove-schedule-sequence-a6249577da8d1c86.yaml","releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_misc)"])
bc("Qiskit 2.0.0 removed the qiskit.circuit.classicalfunction module (ClassicalFunction, BooleanExpression, classical_function, ClassicalElement, ...) which depended on tweedledum. Verified: the package is absent at 2.5.2 (a different qiskit.synthesis.boolean.BooleanExpression exists, but it is a new class).",
   "reference",None,mods("qiskit.circuit.classicalfunction","qiskit.circuit.classicalfunction.classical_function","qiskit.circuit.classicalfunction.BooleanExpression"),
   "Before: from qiskit.circuit.classicalfunction import classical_function -> After: build circuits from boolean expression strings with PhaseOracleGate / BitFlipOracleGate (both exist at 2.5.2, qiskit.circuit.library).",
   [N+"remove_classical_function-7d9057bc5c77d268.yaml","releasenotes/notes/2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"])
bc("Qiskit 2.0.0 removed the legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures (AlignMeasures removal also listed in the deadweight note). Verified: asap.py, alap.py, base_scheduler.py, dynamical_decoupling.py and align_measures.py are absent at 2.5.2.",
   "reference",None,[T("qiskit.transpiler.passes."+n) for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures","scheduling.ASAPSchedule","scheduling.ALAPSchedule","scheduling.DynamicalDecoupling","scheduling.AlignMeasures","scheduling.asap","scheduling.alap","scheduling.base_scheduler","scheduling.dynamical_decoupling","scheduling.alignments.align_measures"]],
   "Before: ASAPSchedule(durations) -> After: ASAPScheduleAnalysis (then PadDelay); ALAPSchedule -> ALAPScheduleAnalysis + PadDelay; DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule (names from the note). The new passes need target= or durations= (see padding BC).",
   [N+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml","releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"])
bc("Qiskit 2.0.0 removed the StochasticSwap pass and the 'stochastic' routing plugin. Verified: stochastic_swap.py absent at 2.5.2.",
   "reference",None,mods("qiskit.transpiler.passes.StochasticSwap","qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap"),
   "Before: StochasticSwap(coupling_map) / routing_method='stochastic' -> After: SabreSwap / routing_method='sabre' (example in the note).",
   [N+"remove-stochastic-swap-88e2d6be4c0d5713.yaml"])
bc("The routing_method='stochastic' string accepted by transpile and generate_preset_pass_manager is no longer a valid built-in routing plugin name at 2.5.2 (plugin removed together with StochasticSwap).",
   "call",None,[T("qiskit.compiler.transpile"),T("qiskit.transpile"),T("qiskit.transpiler.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
   "Before: transpile(qc, routing_method='stochastic') -> After: transpile(qc, routing_method='sabre') (note example). Only calls passing the string 'stochastic' are affected; argFilters cannot test the value so it is left for repair-time review.",
   [N+"remove-stochastic-swap-88e2d6be4c0d5713.yaml"])
bc("Qiskit 2.0.0 removed CXCancellation. Verified: cx_cancellation.py absent at 2.5.2.",
   "reference",None,mods("qiskit.transpiler.passes.CXCancellation","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.optimization.cx_cancellation"),
   "Before: CXCancellation() -> After: InverseCancellation([CXGate()]) (note says semantically equivalent).",
   [N+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"])
bc("Qiskit 2.0.0 removed the ConvertConditionsToIfOps pass (Instruction.condition no longer exists). Verified: convert_conditions_to_if_ops.py absent at 2.5.2.",
   "reference",None,mods("qiskit.transpiler.passes.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.convert_conditions_to_if_ops"),
   "Use IfElseOp directly (QuantumCircuit.if_test) to condition operations.",
   [N+"remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_transpiler)"])
bc("As part of Pulse removal in 2.0 the transpiler pulse/calibration passes and helper were removed: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and rzx_templates(); qiskit.transpiler.passes.calibration is gone. Verified: files absent at 2.5.2.",
   "reference",None,mods("qiskit.transpiler.passes.calibration")+[T("qiskit.transpiler.passes."+n) for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates","scheduling.ValidatePulseGates","optimization.EchoRZXWeylDecomposition","optimization.NormalizeRXAngle","optimization.echo_rzx_weyl_decomposition","optimization.normalize_rx_angle","scheduling.alignments.pulse_gate_validation"]],
   "No replacement; pulse calibration support no longer exists in Qiskit 2.x. Remove these passes from client pass managers.",
   [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)"])
bc("Qiskit 2.0.0 removed the decorators qiskit.utils.deprecate_function and deprecate_arguments (also qiskit.utils.deprecate_pulse). Verified: not exported by qiskit/utils/__init__.py at 2.5.2.",
   "reference",None,mods("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
   "Before: @deprecate_function(msg) / @deprecate_arguments({...}) -> After: @deprecate_func(...) / @deprecate_arg(...) from qiskit.utils (signatures differ; check qiskit.utils.deprecation).",
   [N+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"])
bc("Qiskit 2.0.0 removed module qiskit.utils.multiprocessing; local_hardware_info and is_main_process are now defined in qiskit.utils.parallel and still exported from qiskit.utils. Verified: file absent at 2.5.2 and qiskit/utils/__init__.py imports from .parallel. Only direct imports from the module path break.",
   "import",None,mods("qiskit.utils.multiprocessing"),
   "Before: from qiskit.utils.multiprocessing import local_hardware_info -> After: from qiskit.utils import local_hardware_info.",
   ["git diff 1.3.1 2.5.2 -- qiskit/utils/__init__.py (no release note found)"])
bc("The submodules qiskit.circuit.bit, qiskit.circuit.register, qiskit.circuit.quantumregister and qiskit.circuit.classicalregister no longer exist at 2.5.2 (Bit/Register/Qubit/Clbit/QuantumRegister/ClassicalRegister/AncillaQubit/AncillaRegister now come from Rust and are exported only by qiskit.circuit). No compatibility shim was found (searched qiskit/ and crates/ for sys.modules aliases). Imports from the old module paths fail. No release note names this explicitly; the module deletion is confirmed from source.",
   "import",None,mods("qiskit.circuit.bit","qiskit.circuit.register","qiskit.circuit.quantumregister","qiskit.circuit.classicalregister"),
   "Before: from qiskit.circuit.quantumregister import QuantumRegister, Qubit -> After: from qiskit.circuit import QuantumRegister, Qubit (same for Bit, Register, Clbit, ClassicalRegister, AncillaRegister).",
   [N+"add-bit-register-rust-979dd113aefb3563.yaml","git diff --name-status 1.3.1 2.5.2 (qiskit/circuit/{bit,register,quantumregister,classicalregister}.py deleted)"])
bc("Qiskit 2.0.0 made Bit and Register Rust-backed: they can no longer be subclassed, the base Bit and Register classes cannot be instantiated, and identity (`is`) comparison between instances is no longer guaranteed.",
   "subclass",None,[T("qiskit.circuit.Bit"),T("qiskit.circuit.Register"),T("qiskit.circuit.Qubit"),T("qiskit.circuit.Clbit"),T("qiskit.circuit.QuantumRegister"),T("qiskit.circuit.ClassicalRegister"),T("qiskit.circuit.AncillaQubit"),T("qiskit.circuit.AncillaRegister")],
   "Do not subclass these classes; use composition or the concrete classes Qubit/Clbit/QuantumRegister/ClassicalRegister. Replace `a is b` checks by `==`. The note gives no replacement code for subclasses.",
   [N+"add-bit-register-rust-979dd113aefb3563.yaml"],
   "No upstream migration example for clients that subclassed Bit/Register; fix depends on the client's use.")
bc("Qiskit 2.0.0 made qiskit.circuit.add_control (internal function add_control) private: module renamed to qiskit.circuit._add_control. Verified by rename R066 and by the module path being absent at 2.5.2.",
   "reference",None,mods("qiskit.circuit.add_control"),
   "Before: add_control(SomeGate(...), num_ctrl_qubits, label, ctrl_state) -> After: SomeGate(...).control(num_ctrl_qubits, label, ctrl_state) (Gate.control).",
   [N+"private-add_control-2367872c0f7136c4.yaml"])
bc("Qiskit 2.0.0 removed QuantumCircuit.cast, cbit_argument_conversion, cls_instances, cls_prefix and qbit_argument_conversion (deprecated in 1.2). Verified: absent from quantumcircuit.py at 2.5.2.",
   "reference","method_removal",[T("qiskit.circuit.QuantumCircuit",m,m!="cast") for m in ["cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion"]],
   "No replacement is provided; these were internal helpers.",
   [N+"remove-circuit-cruft-30740668cf2f04e0.yaml"])
bc("Qiskit 2.0.0 removed Instruction/Gate 'duration' and 'unit' (constructor arguments and attributes), 'condition', 'c_if' and 'condition_bits', and InstructionSet.c_if (all deprecated in 1.3). Verified: Instruction.__init__ is (name, num_qubits, num_clbits, params, label=None) at 2.5.2 and Gate.__init__ lost duration/unit; def c_if / condition_bits are gone from the Python source. Note: Delay.duration/Delay.unit and the IfElseOp/WhileLoopOp .condition properties still exist, so name-only matching of `.duration`, `.unit`, `.condition` is ambiguous.",
   "reference",None,[T("qiskit.circuit.Instruction","c_if",True),T("qiskit.circuit.Instruction","condition_bits",True),T("qiskit.circuit.Instruction","condition"),T("qiskit.circuit.Instruction","duration"),T("qiskit.circuit.Instruction","unit"),T("qiskit.circuit.Gate","c_if",True),T("qiskit.circuit.Gate","condition"),T("qiskit.circuit.Gate","duration"),T("qiskit.circuit.Gate","unit"),T("qiskit.circuit.InstructionSet","c_if",True)],
   "Before: qc.x(0).c_if(0, 1) -> After: with qc.if_test((qc.clbits[0], True)): qc.x(0) (IfElseOp; example in the note). Gate durations belong to Target / InstructionProperties.duration; drop duration=/unit= arguments.",
   [N+"remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_circuits)"])
bc("Qiskit 2.0.0 removed the constructor arguments duration= and unit= of Instruction, Gate and subclasses (verified in Instruction.__init__ and Gate.__init__ at 2.5.2: they are not accepted any more, so passing them raises TypeError). Constructor calls with these keywords break.",
   "call","optional_param_removal",[T("qiskit.circuit.Instruction","__init__"),T("qiskit.circuit.Gate","__init__")],
   "Before: Instruction('name', 1, 0, [], duration=10, unit='dt') -> After: Instruction('name', 1, 0, []) and store durations in the backend Target.",
   [N+"remove-deadweight-5d68e3fa42fc19bd.yaml"],
   "Subclass __init__ signatures that forward duration/unit to super() are only detectable through the subclass BC; the filter keywords=duration|unit cannot be a single OR filter and so is omitted.")
bc("Qiskit 2.0.0 removed calibration support from circuits: QuantumCircuit.calibrations, add_calibration, has_calibration_for, DAGCircuit.calibrations / has_calibration_for, DAGDependency.calibrations and DAGDependencyV2 equivalents. Verified: absent at 2.5.2.",
   "reference","method_removal",[T("qiskit.circuit.QuantumCircuit",m,True) for m in ["calibrations","add_calibration","has_calibration_for"]]+[T("qiskit.dagcircuit.DAGCircuit","calibrations",True),T("qiskit.dagcircuit.DAGCircuit","has_calibration_for",True),T("qiskit.dagcircuit.DAGDependency","calibrations",True)],
   "No replacement; pulse calibrations no longer exist.",
   [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_circuits)"])
bc("Qiskit 2.0.0 removed pulse/calibration members from Target and InstructionProperties: Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map and the 'calibration' argument/property of InstructionProperties. Verified: absent at 2.5.2 (InstructionProperties.__init__(duration=None, error=None)).",
   "reference","method_removal",[T("qiskit.transpiler.Target",m,True) for m in ["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"]]+[T("qiskit.transpiler.InstructionProperties","calibration"),T("qiskit.transpiler.InstructionProperties","__init__")],
   "No replacement. Construct InstructionProperties(duration=..., error=...) only.",
   [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)"])
bc("Qiskit 2.0.0 removed BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel and control_channel. Verified: absent from qiskit/providers/backend.py at 2.5.2.",
   "reference","method_removal",[T("qiskit.providers.BackendV2",m,True) for m in ["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"]],
   "No replacement; part of Pulse removal.",
   [N+"remove-pulse-eb43f66499092489.yaml (upgrade_providers)"])
bc("Qiskit 2.0.0 removed pulse support from GenericBackendV2: the calibrate_instructions and pulse_channels constructor arguments. Verified: GenericBackendV2.__init__ at 2.5.2 has neither (it gained dt).",
   "call","optional_param_removal",[T("qiskit.providers.fake_provider.GenericBackendV2","__init__"),T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2","__init__")],
   "Remove calibrate_instructions=... and pulse_channels=... from the constructor call; no replacement.",
   [N+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],
   "")
bc("Qiskit 2.0.0 removed BasicSimulator.configuration() and BasicSimulator.run_experiment() (deprecated in 1.3 and 1.2). BasicSimulator also no longer supports classical control flow via c_if/condition. Verified: both methods are absent from basic_simulator.py at 2.5.2.",
   "reference","method_removal",[T("qiskit.providers.basic_provider.BasicSimulator","configuration",True),T("qiskit.providers.basic_provider.BasicSimulator","run_experiment",True),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","configuration",True),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","run_experiment",True)],
   "Before: backend.configuration().n_qubits -> After: backend.num_qubits / backend.target (Target); other configuration elements are available directly from the backend or backend.target.",
   [N+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml","releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_providers)"])
bc("Qiskit 2.0.0 removed the inst_map and backend_properties arguments from transpile(), plus instruction_durations and timing_constraints from transpile() and generate_preset_pass_manager(); custom basis gates beyond the target now raise ValueError. Verified from signatures at both tags: transpile() at 2.5.2 has none of inst_map, backend_properties, instruction_durations, timing_constraints; generate_preset_pass_manager() lost inst_map, instruction_durations, backend_properties, timing_constraints. Removal shifts positional order, so positional calls are also affected.",
   "call","optional_param_removal",[T("qiskit.compiler.transpile"),T("qiskit.transpile"),T("qiskit.compiler.transpiler.transpile")],
   "Before: transpile(qc, backend, instruction_durations=d, timing_constraints=t, inst_map=m, backend_properties=p) -> After: pass a Target: Target.from_configuration(..., instruction_durations=d, timing_constraints=t) and transpile(qc, target=target) (note example). No argFilters are written because the break is on each removed keyword, and the filter language can only AND keywords.",
   [N+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml","releasenotes/notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml","releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
bc("generate_preset_pass_manager() at 2.5.2 no longer accepts inst_map, instruction_durations, backend_properties and timing_constraints (verified from the signature at 1.3.1 and 2.5.2); backend= no longer accepts BackendV1.",
   "call","optional_param_removal",[T("qiskit.transpiler.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager")],
   "Before: generate_preset_pass_manager(1, backend, instruction_durations=d, timing_constraints=t) -> After: build a Target with Target.from_configuration(..., instruction_durations=d, timing_constraints=t) and pass target=.",
   [N+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml","releasenotes/notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml"])
bc("PassManagerConfig.__init__ no longer takes inst_map and backend_properties (verified at both tags); generate_routing_passmanager() lost backend_properties and generate_translation_passmanager() lost backend_properties; Target.from_configuration() lost inst_map and backend_properties; Target.target_to_backend_properties() was removed.",
   "call","optional_param_removal",[T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__"),T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"),T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.target.target_to_backend_properties")],
   "Remove inst_map / backend_properties arguments; put durations and errors into a Target via Target.add_instruction(...) / InstructionProperties and pass target=.",
   [N+"remove-backend-props-transpiler-64aa771784084313.yaml","releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
bc("Qiskit 2.0.0 removed backend-properties arguments from several passes: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, and coupling_map positional slot), UnitarySynthesis(backend_props). Verified from __init__ signatures at both tags. VF2PostLayout.__init__ is now (target, seed, call_limit, ...) so positional calls shift.",
   "call","optional_param_removal",[T("qiskit.transpiler.passes.DenseLayout","__init__"),T("qiskit.transpiler.passes.VF2Layout","__init__"),T("qiskit.transpiler.passes.VF2PostLayout","__init__"),T("qiskit.transpiler.passes.UnitarySynthesis","__init__")],
   "Pass target=Target (carrying errors/durations) instead of backend_prop/properties/backend_props; for VF2PostLayout drop coupling_map and properties (use target=).",
   [N+"remove-backend-props-transpiler-64aa771784084313.yaml"])
bc("Qiskit 2.0.0 removed BackendV1 acceptance from BackendSamplerV2/BackendEstimatorV2 (backend: BackendV2 only), transpile/generate_preset_pass_manager (backend), plot_gate_map, plot_error_map, plot_circuit_layout. Verified: BackendEstimatorV2.__init__ annotation is BackendV2 only at 2.5.2. This is a behavioural/type restriction; only clients still holding BackendV1 objects fail (see BackendV1 removal BC).",
   "call",None,[T("qiskit.primitives.BackendSamplerV2","__init__"),T("qiskit.primitives.BackendEstimatorV2","__init__"),T("qiskit.visualization.plot_gate_map"),T("qiskit.visualization.plot_error_map"),T("qiskit.visualization.plot_circuit_layout")],
   "Pass a BackendV2 backend (convert BackendV1 providers per https://qisk.it/backendV1-to-V2).",
   [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_primitives, upgrade_visualization)"])
bc("The padding passes now need explicit timing information. PadDelay and PadDynamicalDecoupling (BasePadding) require target= or durations=; at 1.3.1 they could read instruction.duration (removed). Verified: BasePadding.__init__(target=None, durations=None) at 2.5.2, PadDelay gained durations. Constructing without either fails at run time.",
   "call",None,[T("qiskit.transpiler.passes.PadDelay","__init__"),T("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__")],
   "Before: PadDelay() -> After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)); likewise PadDynamicalDecoupling(target=...) / durations=.",
   [N+"remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_transpiler)"])
bc("Qiskit 2.0.0 removed DAGNode.sort_key and the dag= argument of DAGNode/DAGOpNode/DAGInNode/DAGOutNode constructors. Verified: no sort_key in crates/circuit/src/dag_node.rs at 2.5.2 (20 occurrences at 1.3.1) and the DAGOpNode signature is (op, qargs=None, cargs=None) without dag. Also, DAGCircuit.control_flow_op_nodes() now returns an empty list instead of None (verified in dag_circuit.rs).",
   "reference",None,[T("qiskit.dagcircuit.DAGNode","sort_key",True),T("qiskit.dagcircuit.DAGOpNode","sort_key",True),T("qiskit.dagcircuit.DAGInNode","sort_key",True),T("qiskit.dagcircuit.DAGOutNode","sort_key",True),T("qiskit.dagcircuit.DAGOpNode","__init__"),T("qiskit.dagcircuit.DAGInNode","__init__"),T("qiskit.dagcircuit.DAGOutNode","__init__"),T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes",True)],
   "Drop dag= when constructing nodes; reproduce the sort key with the helper in the note if needed; for control_flow_op_nodes use `if not nodes:` instead of `is None` checks.",
   [N+"removal_13022-13f237b337e3d5fb.yaml","releasenotes/notes/2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml","releasenotes/notes/2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"])
bc("Qiskit 2.0.0 changed Result.__init__ to keyword-only (backend_name, backend_version, job_id, success, results, ... all `*,` keyword-only with None defaults) and removed qobj_id as a named argument. Verified from signatures: 1.3.1 had positional (backend_name, backend_version, qobj_id, job_id, success, results, ...).",
   "call","param_reordering",[T("qiskit.result.Result","__init__")],
   "Before: Result('name', 'v', 'qobj-id', 'job', True, results) -> After: Result(backend_name='name', backend_version='v', job_id='job', success=True, results=results); qobj_id can still be passed as a generic kwarg (stored in metadata).",
   [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)"])
bc("QuantumCircuit.measure_active now names the created classical register 'meas' instead of 'measure' (verified: _create_creg(..., 'meas') at 2.5.2, 'measure' at 1.3.1). Code that looks the register up by name or compares output text changes.",
   "call",None,[T("qiskit.circuit.QuantumCircuit","measure_active",True)],
   "Before: qc.cregs named 'measure' -> After: 'meas'; update any lookups by register name.",
   [N+"closes_12345-2356fd2d919e3f4a.yaml"])
bc("Circuit drawers: the default of idle_wires changed to 'auto' (signature type bool|str|None at 2.5.2): when the circuit has a layout, idle wires are hidden unless idle_wires=True is passed. Verified type change in circuit_visualization.py; the 'auto' resolution is documented in the note. Behaviour change behind an unchanged signature default of None.",
   "call",None,[T("qiskit.visualization.circuit_drawer"),T("qiskit.circuit.QuantumCircuit","draw",True)],
   "Before: transpiled_circuit.draw() showed all wires -> After: pass idle_wires=True to keep showing idle wires of a laid-out circuit.",
   [N+"closes_12361-d3ea2c442a4a74a7.yaml"],
   "No argFilters: omits:idle_wires would be right in principle, but its positional index differs between circuit_drawer and QuantumCircuit.draw and was not confirmed.")
bc("QuantumCircuit.control(annotated=...) default changed from False to None (verified: annotated: bool=False at 1.3.1, bool|None=None at 2.5.2), and Gate.control no longer returns an AnnotatedOperation when annotated=True for gates with a native controlled class (2.2/2.3 notes). Resulting circuits can differ (class of returned operation).",
   "call","default_value_change",[T("qiskit.circuit.QuantumCircuit","control",True),T("qiskit.circuit.Gate","control",True)],
   "Pass annotated=False explicitly to keep previous behaviour; code that checks isinstance(result, AnnotatedOperation) after .control(annotated=True) must handle native controlled gates (e.g. MCXGate).",
   ["releasenotes/notes/2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml","releasenotes/notes/2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml"],
   "")
bc("generate_routing_passmanager(seed_transpiler=...) default changed from None to -1 (verified at both tags).",
   "call","default_value_change",[T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
   "Pass seed_transpiler=None explicitly to restore the old behaviour.",
   [N+"vf2-order-3ef2b4ca5ebd0588.yaml"],
   "")
bc("qs_decomposition defaults opt_a1 and opt_a2 changed from True to None (auto-select) in 2.2 (verified in signatures); passing them at all is deprecated in 2.5.",
   "call","default_value_change",[T("qiskit.synthesis.qs_decomposition"),T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
   "Pass opt_a1=True, opt_a2=True to keep the old results.",
   ["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml","releasenotes/notes/2.5/deprecation_15004-27fdb0281d08d502.yaml"])
bc("SolovayKitaev recursion_degree default changed from 3 to 5 (verified: __init__(recursion_degree=3,...) at 1.3.1 vs recursion_degree=5, basis_gates=None, depth=12 at 2.5.2) and the basic-approximation file format changed (legacy .npy still loadable; the 2.4 format is incompatible with 2.3 files for save/load_basic_approximations). The 2.1 note states the new default precision depth=12/reps=5.",
   "call","default_value_change",[T("qiskit.transpiler.passes.SolovayKitaev","__init__"),T("qiskit.synthesis.SolovayKitaevDecomposition","__init__")],
   "Pass recursion_degree=3 explicitly to keep old behaviour (SolovayKitaev); regenerate approximation files saved with Qiskit <= 2.3 using SolovayKitaevDecomposition.save_basic_approximations on 2.4+.",
   ["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml","releasenotes/notes/2.4/upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml"])
bc("ProductFormula (LieTrotter, SuzukiTrotter, QDrift) atomic_evolution callbacks must now have signature (circuit, pauli, time) and append in place; the (pauli, time) -> circuit form is no longer accepted (type annotation at 2.5.2 only lists the 3-argument form). LieTrotter/SuzukiTrotter also no longer wrap evolved terms into gates (1.3 note).",
   "call",None,[T("qiskit.synthesis.ProductFormula","__init__"),T("qiskit.synthesis.LieTrotter","__init__"),T("qiskit.synthesis.SuzukiTrotter","__init__"),T("qiskit.synthesis.QDrift","__init__")],
   "Before: atomic_evolution=lambda pauli, time: circuit -> After: def evo(circuit, pauli, time): circuit.append(...) (appends to the given circuit); pass wrap=True to restore wrapped gate definitions.",
   [N+"fixes_13858-2dacfc0431c1a6ea.yaml","releasenotes/notes/1.3/product-formula-improvements-1bc40650151cf107.yaml"],
   "No complete Before/After code in the notes for client-written atomic_evolution functions; mapping depends on the client's callback.")
bc("PhaseOracle simplified in 2.0: the synthesizer parameter was removed and expression must be a string (ClassicalElement/BooleanExpression no longer accepted). Verified: PhaseOracle.__init__(expression, var_order=None) at 2.5.2 vs (expression, synthesizer=None, var_order=None) at 1.3.1. PhaseOracle itself is deprecated in 2.2 in favour of PhaseOracleGate.",
   "call","optional_param_removal",[T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
   "Remove synthesizer=...; pass a string expression, or use PhaseOracleGate / BitFlipOracleGate (qiskit.circuit.library).",
   [N+"boolean_expression_update-39c19edbbe71ba0d.yaml","releasenotes/notes/2.2/deprecate-circuit-libraries-d39877bc0e962f05.yaml"])
bc("BlueprintCircuit.copy_empty_like() now returns a plain QuantumCircuit (verified: cpy = QuantumCircuit(...) in blueprintcircuit.py at 2.5.2) instead of a BlueprintCircuit; copy() still returns a BlueprintCircuit.",
   "call",None,[T("qiskit.circuit.library.BlueprintCircuit","copy_empty_like",True)],
   "Do not rely on the result being a BlueprintCircuit (no re-build, no blueprint-specific attributes).",
   [N+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"])
bc("QPY: QPY_COMPATIBILITY_VERSION raised from 10 to 13, so qpy.dump can only emit v13+ (up to v17 in 2.3); qpy.load of ScheduleBlock payloads raises QpyError, and loading pre-v13 payloads may raise MissingOptionalLibrary when symengine/sympy are not installed (they are no longer hard dependencies since 2.0/2.1). Pulse gates in payloads load as opaque instructions. Not verified line-by-line in source beyond the release notes; recorded as environment/behaviour change.",
   "environment",None,None,
   "Install symengine (0.11.0 or 0.13.0) / sympy if loading old QPY files; use qpy.dump(..., version=13..) only within the supported range.",
   [N+"qpy-missing-symengine-ee8265348c992ef3.yaml","releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml","releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"])
bc("Environment/dependency changes: Python >= 3.10 required from 2.3 (3.9 dropped); 64-bit platforms only from 2.0 (no i686 / 32-bit Windows wheels); NumPy >= 2.0 from 2.5; sympy, symengine and python-dateutil are no longer installed as dependencies (2.0/2.1), so ParameterExpression.sympify, array_to_latex, Operator.draw latex, TemplateOptimization, SparsePauliOp.simplify with parameters raise MissingOptionalLibrary unless sympy is installed; manylinux_2_28 (glibc >= 2.28) from 2.4.",
   "environment",None,None,
   "Upgrade Python/NumPy as needed and add sympy / dateutil / symengine to the client's own requirements when used directly.",
   ["releasenotes/notes/2.3/drop-python3.9-6aedf82b4aa9ad54.yaml","releasenotes/notes/2.5/bump-numpy-1d0810023b17c90c.yaml","releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml","releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml","releasenotes/notes/2.0/64-bit-only-4132f330ec7804b3.yaml","releasenotes/notes/2.4/bump-manylinux-1e139c60ca73b7b4.yaml"])
bc("Qiskit 2.0.0 stopped Standard-gate/UnitaryGate/ControlFlowOp objects from sharing identity with the object stored in a circuit/DAG: CircuitInstruction.operation, DAGOpNode.op return copies for standard gates (1.2), UnitaryGate (2.0) and ControlFlowOps (2.3), so in-place mutation (e.g. qc.data[0].operation.params[0] = x) no longer modifies the circuit; CircuitInstruction.params for a UnitaryGate no longer contains the matrix. Behavioural change, not locatable by a single name (recorded as read of CircuitInstruction.operation / DAGOpNode.op).",
   "read",None,[T("qiskit.circuit.CircuitInstruction","operation"),T("qiskit.dagcircuit.DAGOpNode","op")],
   "Re-assign after mutating: op = qc.data[0].operation; op.params[0] = 3.14; qc.data[0] = qc.data[0].replace(operation=op); for DAGs use dag.substitute_node(node, op) (examples in the notes).",
   [N+"unitary-gate-rs-e51f0928d053accd.yaml","releasenotes/notes/2.3/control-flow-rs-639506776f571c86.yaml","releasenotes/notes/1.2/circuit-gates-rust-5c6ab6c58f7fd2c9.yaml"],
   "The `read` pattern flags every use of .operation / .op, most of which are read-only and unaffected; only mutating uses matter and the locator cannot tell them apart.")
bc("Qiskit 2.0.0 made BackendV1-era result/qobj type MeasLevel and MeasReturnType importable only from qiskit.result (qiskit.qobj.utils is gone). Verified: classes exist at 2.5.2 (outside qobj).",
   "import",None,mods("qiskit.qobj.utils"),
   "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType -> After: from qiskit.result import MeasLevel, MeasReturnType.",
   [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)"])
bc("The removal of the qiskit.synthesis internal helper modules at 2.5.2: qiskit.synthesis.linear.linear_matrix_utils, qiskit.synthesis.permutation.permutation_utils, qiskit.synthesis.discrete_basis.commutator_decompose and qiskit.synthesis.discrete_basis.gate_sequence no longer exist (verified deleted; the linear utilities calc_inverse_matrix, random_invertible_binary_matrix, check_invertible_binary_matrix, binary_matmul are still exported from qiskit.synthesis.linear but the GateSequence class and commutator_decompose function have no Python definition at 2.5.2). No release note found; imports of the old module paths break.",
   "import",None,mods("qiskit.synthesis.linear.linear_matrix_utils","qiskit.synthesis.permutation.permutation_utils","qiskit.synthesis.discrete_basis.commutator_decompose","qiskit.synthesis.discrete_basis.gate_sequence"),
   "Before: from qiskit.synthesis.linear.linear_matrix_utils import calc_inverse_matrix -> After: from qiskit.synthesis.linear import calc_inverse_matrix. For GateSequence / commutator_decompose no new public location was found in the Python source.",
   ["git diff --name-status 1.3.1 2.5.2 -- qiskit/synthesis"],
   "Where GateSequence and commutator_decompose moved (if anywhere public) was not established from the sources read; they may live only in Rust (crates/synthesis).")
bc("TranspilerStage plugin contract change in 2.0: translation-stage plugins must now respect gate directionality and the 'default' routing/translation plugin names are reserved; generate_pre_op_passmanager is deprecated; preset pass managers no longer populate the pre_optimization stage. Custom translation plugins that relied on Qiskit adding GateDirection fix-ups break silently.",
   "subclass",None,[T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
   "Add GateDirection(coupling_map, target) to your translation plugin's PassManager (full example in the note).",
   [N+"translation-direction-40059e267f77e178.yaml","releasenotes/notes/2.0/default-routing-e63e1bf5a1a78891.yaml","releasenotes/notes/2.0/default-translation-stage-9d0335e354751af0.yaml"])
bc("Plugin interface: LinearFunction synthesis plugins' run now returns None for non-LinearFunction input instead of raising; BasePassManager.run reserves the keyword property_set; HighLevelSynthesis/UnitarySynthesis/ResetAfterMeasureSimplification outputs changed (behavioural). Recorded for completeness; low locatability.",
   "environment",None,None,"No code migration is specified in the notes.",
   [N+"fix-mcmt-to-gate-ec84e1c625312444.yaml","releasenotes/notes/2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml"],
   "")
json.dump({"breaking_changes":bcs},open(out,"w"),indent=2)
print(len(bcs))
