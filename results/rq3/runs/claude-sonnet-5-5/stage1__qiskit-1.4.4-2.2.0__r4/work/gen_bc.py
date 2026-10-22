import json,sys
R="releasenotes/notes/2.0/"
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def mods(paths): return [T(p) for p in paths]
def add(desc,typ,targets,adapt,ref,bct=None,flt=None,req=False,reqinfo="",ctype=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if flt: co["argFilters"]=flt
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bct,"Changed_object":co,
        "Adaptation_method":adapt,"RequireInfo":reqinfo if req else "","RequireInfoFlag":req})

# 0 pulse
add("Qiskit 2.0.0 removed the whole qiskit.pulse package (confirmed: qiskit/pulse/* deleted between 1.4.4 and 2.2.0), plus pulse drawing (qiskit.visualization.pulse_v2 / pulse_drawer / pulse_drawer_v2). No replacement exists in Qiskit.",
 "reference",mods(["qiskit.pulse","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_drawer_v2"]),
 "No replacement. Before: `from qiskit import pulse` / `pulse.Schedule(...)`. After: stay on Qiskit < 2.0 for pulse use, or remove the pulse code (release note: Pulse migration to Qiskit Dynamics is on hold).",
 [R+"remove-pulse-eb43f66499092489.yaml"],"class_removal")
# 1 scheduler / sequence / schedule
add("qiskit.compiler.sequence and qiskit.compiler.schedule functions, the qiskit.scheduler package (schedule_circuit, ScheduleConfig, lowering, methods) were removed in 2.0.0 (files qiskit/compiler/scheduler.py, sequencer.py, qiskit/scheduler/* deleted). They relied on pulse lowering; no alternative proposed.",
 "reference",mods(["qiskit.compiler.sequence","qiskit.compiler.schedule","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.scheduler"]),
 "No replacement; remove the calls.",[R+"remove-schedule-sequence-a6249577da8d1c86.yaml",R+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],"method_removal")
# 2 assemble
add("assemble and the assembler package were removed in 2.0.0 (qiskit/compiler/assembler.py and qiskit/assembler/* deleted): qiskit.compiler.assemble, qiskit.assembler.{assemble_circuits,assemble_schedules,disassemble,RunConfig}. Qobj is gone, so transpiled circuits go straight to primitives.",
 "reference",mods(["qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler","qiskit.assemble"]),
 "Before: `qobj = assemble(circuits, backend)`. After: pass the transpiled circuits to a BackendV2.run() or primitive (e.g. BackendSamplerV2); no Qobj step exists.",
 [R+"remove-assemble-2d5d9cea4ca504f5.yaml"],"method_removal")
add("Instruction.assemble method was removed in 2.0.0 (present in qiskit/circuit/instruction.py at 1.4.4, absent at 2.2.0).",
 "reference",[T("qiskit.circuit.Instruction","assemble"),T("qiskit.circuit.Gate","assemble")],
 "No replacement (Qobj removed).",[R+"remove-assemble-2d5d9cea4ca504f5.yaml"],"method_removal")
# 4 BackendV1
add("The BackendV1 model was removed in 2.0.0: BackendV1, BackendV2Converter, convert_to_target (qiskit.providers.backend_compat deleted), everything in qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, GateConfig, ...) and the models.JobStatus. BackendSamplerV2/BackendEstimatorV2/transpile/generate_preset_pass_manager/plot_gate_map/plot_error_map/plot_circuit_layout no longer accept BackendV1 backends.",
 "reference",mods(["qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.BackendV2Converter","qiskit.providers.convert_to_target","qiskit.providers.backend_compat","qiskit.providers.models"]),
 "Before: `class MyBackend(BackendV1)`. After: subclass `qiskit.providers.BackendV2` and expose a `Target` (backend.target); read configuration values from the backend or its Target instead of BackendConfiguration/BackendProperties.",
 [R+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"class_removal")
add("The Qobj structure (qiskit.qobj package) was removed in 2.0.0: QasmQobj, PulseQobj, QobjHeader, QasmQobjExperiment, GateCalibration, PulseLibraryItem, etc. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result.",
 "reference",mods(["qiskit.qobj"]),
 "Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType`. After: `from qiskit.result import MeasLevel, MeasReturnType`. Other Qobj classes have no replacement.",
 [R+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"class_removal")
add("All BackendV1-based fake backends were removed from qiskit.providers.fake_provider in 2.0.0: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (modules fake_backend, fake_qasm_backend, fake_pulse_backend, fake_1q, fake_openpulse_2q/3q, backends_v1, utils.backend_converter/json_decoder deleted).",
 "reference",[T("qiskit.providers.fake_provider."+n) for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","backends_v1","fake_backend","fake_qasm_backend","fake_pulse_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q","utils"]],
 "Before: `backend = Fake5QV1()`. After: `from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5)` (per release note, the replacement used in Qiskit's own tests).",
 [R+"remove-fake-v1-backends-b66bc47886702904.yaml"],"class_removal")
add("The abstract classes Provider and ProviderV1 were removed in 2.0.0 (qiskit/providers/provider.py deleted; no longer exported from qiskit.providers).",
 "reference",mods(["qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"]),
 "Remove ProviderV1 as parent class; keep `backends()` and add a `get_backend(self, name=None, **kwargs)` that filters self.backends(...) and raises QiskitBackendNotFoundError (example in release note).",
 [R+"remove_provider_abc-87b611c223311a40.yaml"],"class_removal")
add("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed in 2.0.0 (BackendV1-era). Also BasicSimulator can no longer simulate classical control flow expressed via c_if/condition.",
 "reference",[T("qiskit.providers.basic_provider.BasicSimulator","configuration"),T("qiskit.providers.basic_provider.BasicSimulator","run_experiment"),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","configuration"),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","run_experiment")],
 "Before: `backend.configuration().n_qubits`. After: `backend.num_qubits` / `backend.target`.",
 [R+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"],"method_removal")
# backend_properties args
add("The backend_properties input argument was removed in 2.0.0 from transpile, PassManagerConfig, generate_preset_pass_manager, generate_routing_passmanager, generate_translation_passmanager and Target.from_configuration; Target.target_to_backend_properties was removed.",
 "call",[T("qiskit.compiler.transpile"),T("qiskit.compiler.transpiler.transpile"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"),T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__")],
 "Before: `transpile(qc, backend_properties=props)`. After: put gate errors/durations into a `Target` via `Target.add_instruction(...)` and pass `target=`.",
 [R+"remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal",
 req=True,reqinfo="No argFilters: positional use of backend_properties cannot be separated from other positional arguments without per-function position evidence. Filter left to repair time.")
add("Target.target_to_backend_properties was removed in 2.0.0 together with BackendProperties.",
 "reference",[T("qiskit.transpiler.Target","target_to_backend_properties",True)],
 "No replacement; BackendProperties no longer exists, read from the Target.",[R+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"method_removal")
add("Transpiler passes dropped BackendProperties arguments in 2.0.0: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props); they take only target (and where applicable) now.",
 "call",[T("qiskit.transpiler.passes.DenseLayout","__init__"),T("qiskit.transpiler.passes.VF2Layout","__init__"),T("qiskit.transpiler.passes.VF2PostLayout","__init__"),T("qiskit.transpiler.passes.UnitarySynthesis","__init__")],
 "Before: `VF2Layout(coupling_map, properties=props)`. After: `VF2Layout(target=target)`.",
 [R+"remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal",
 req=True,reqinfo="Old and new positional orders of these constructors were not diffed; no argFilters written.")
# primitives
add("V1 primitive implementations were removed in 2.0.0: qiskit.primitives.Estimator, Sampler, BackendEstimator, BackendSampler (modules estimator, sampler, backend_estimator, backend_sampler deleted) and the unversioned aliases BaseEstimator and BaseSampler (alias for V1). BaseEstimatorV1/BaseSamplerV1 remain. init_circuit, init_observable, final_measurement_mapping were removed from qiskit.primitives.utils.",
 "reference",[T("qiskit.primitives."+n) for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler"]]+[T("qiskit.primitives.utils."+n) for n in ["init_circuit","init_observable","final_measurement_mapping"]]+[T("qiskit.primitives.base.BaseEstimator"),T("qiskit.primitives.base.BaseSampler")],
 "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2; BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (V2 run() takes PUBs, a different call shape and result type). init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp(...).",
 [R+"remove-v1-primitive-impl-65ef9518013a1778.yaml"],"class_removal")
add("Private-support modules for the V1 primitives were renamed with a _v1 suffix in 2.0.0: qiskit.primitives.base.base_primitive -> base_primitive_v1, base_result -> base_result_v1, estimator_result -> estimator_result_v1, sampler_result -> sampler_result_v1, validation -> validation_v1 (git rename detection R085-R098). Top-level names (EstimatorResult, SamplerResult) remain.",
 "import",mods(["qiskit.primitives.base.base_primitive","qiskit.primitives.base.base_result","qiskit.primitives.base.estimator_result","qiskit.primitives.base.sampler_result","qiskit.primitives.base.validation"]),
 "Before: `from qiskit.primitives.base.estimator_result import EstimatorResult`. After: `from qiskit.primitives import EstimatorResult` (or ...estimator_result_v1).",
 ["git diff --name-status -M 1.4.4 2.2.0 -- qiskit/primitives/base"],"alias_removal")
# instruction attrs
add("Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed in 2.0.0 (deprecated in 1.3).",
 "reference",[T("qiskit.circuit.Instruction","c_if",True),T("qiskit.circuit.Gate","c_if",True),T("qiskit.circuit.InstructionSet","c_if",True),T("qiskit.circuit.Instruction","condition_bits",True),T("qiskit.circuit.Gate","condition_bits",True)],
 "Before: `qc.x(0).c_if(0, 1)`. After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)` (IfElseOp).",
 [R+"remove-deadweight-5d68e3fa42fc19bd.yaml"],"method_removal")
add("Instruction/Gate attributes condition, duration and unit were removed in 2.0.0 (deprecated 1.3). Instruction.__init__ no longer accepts duration/unit (signature at 1.4.4: (name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None); at 2.2.0: (name, num_qubits, num_clbits, params, label=None)).",
 "reference",[T("qiskit.circuit.Instruction",m) for m in ["condition","duration","unit"]]+[T("qiskit.circuit.Gate",m) for m in ["condition","duration","unit"]],
 "Conditions: use IfElseOp / QuantumCircuit.if_test. Durations: set InstructionProperties.duration in a Target (seconds). Constructor: drop duration= and unit=.",
 [R+"remove-deadweight-5d68e3fa42fc19bd.yaml"],"field_removal",
 req=True,reqinfo="duration/unit/condition are generic attribute names; receivers are matched only when traced to Instruction/Gate. QuantumCircuit.duration is NOT removed (deprecated until 3.0).")
add("Instruction.__init__ no longer accepts the duration and unit arguments (removed in 2.0.0).",
 "call",[T("qiskit.circuit.Instruction","__init__"),T("qiskit.circuit.Gate","__init__")],
 "Before: `Instruction('x',1,0,[],duration=1,unit='dt')`. After: drop `duration`/`unit`.",
 [R+"remove-deadweight-5d68e3fa42fc19bd.yaml"],"optional_param_removal",flt={"keywords":["duration"]})
add("Instruction.__init__ unit keyword removed (2.0.0).",
 "call",[T("qiskit.circuit.Instruction","__init__"),T("qiskit.circuit.Gate","__init__")],
 "Drop the `unit=` argument.",[R+"remove-deadweight-5d68e3fa42fc19bd.yaml"],"optional_param_removal",flt={"keywords":["unit"]})
add("The transpiler pass ConvertConditionsToIfOps was removed in 2.0.0 along with Instruction.condition.",
 "reference",mods(["qiskit.transpiler.passes.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.convert_conditions_to_if_ops"]),
 "Use IfElseOp directly.",[R+"remove-deadweight-5d68e3fa42fc19bd.yaml"],"class_removal")
# passes removed
add("Legacy scheduling passes removed in 2.0.0: ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures (and base_scheduler module, pulse_gate_validation / ValidatePulseGates).",
 "reference",mods(["qiskit.transpiler.passes.ASAPSchedule","qiskit.transpiler.passes.ALAPSchedule","qiskit.transpiler.passes.DynamicalDecoupling","qiskit.transpiler.passes.AlignMeasures","qiskit.transpiler.passes.scheduling.ASAPSchedule","qiskit.transpiler.passes.scheduling.ALAPSchedule","qiskit.transpiler.passes.scheduling.DynamicalDecoupling","qiskit.transpiler.passes.scheduling.AlignMeasures","qiskit.transpiler.passes.scheduling.asap","qiskit.transpiler.passes.scheduling.alap","qiskit.transpiler.passes.scheduling.dynamical_decoupling","qiskit.transpiler.passes.scheduling.base_scheduler","qiskit.transpiler.passes.scheduling.alignments.align_measures","qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation","qiskit.transpiler.passes.ValidatePulseGates","qiskit.transpiler.passes.scheduling.ValidatePulseGates","qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates"]),
 "ASAPSchedule -> ASAPScheduleAnalysis + PadDelay; ALAPSchedule -> ALAPScheduleAnalysis + PadDelay; DynamicalDecoupling -> ALAPScheduleAnalysis + PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule (release note drop-legacy-scheduling-passes).",
 [R+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",R+"remove-deadweight-5d68e3fa42fc19bd.yaml"],"class_removal")
add("StochasticSwap pass and the routing plugin name 'stochastic' were removed in 2.0.0; CXCancellation was removed too.",
 "reference",mods(["qiskit.transpiler.passes.StochasticSwap","qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap","qiskit.transpiler.passes.CXCancellation","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.optimization.cx_cancellation"]),
 "StochasticSwap -> SabreSwap (e.g. routing_method='sabre' instead of 'stochastic'). CXCancellation() -> InverseCancellation([CXGate()]).",
 [R+"remove-stochastic-swap-88e2d6be4c0d5713.yaml",R+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"],"class_removal",
 req=True,reqinfo="routing_method='stochastic' as a string argument is not locatable by reference patterns; it is also removed.")
add("Pulse/calibration transpiler passes removed in 2.0.0: PulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates, qiskit.transpiler.passes.calibration package.",
 "reference",mods(["qiskit.transpiler.passes.calibration","qiskit.transpiler.passes.PulseGates","qiskit.transpiler.passes.RXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.EchoRZXWeylDecomposition","qiskit.transpiler.passes.NormalizeRXAngle","qiskit.transpiler.passes.rzx_templates","qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition","qiskit.transpiler.passes.optimization.NormalizeRXAngle","qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition","qiskit.transpiler.passes.optimization.normalize_rx_angle"]),
 "No replacement (Pulse removed).",[R+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],"class_removal")
# transpile args
add("transpile() and generate_preset_pass_manager() no longer accept instruction_durations (removed 2.0.0; confirmed absent from 2.2.0 signatures).",
 "call",[T("qiskit.compiler.transpile"),T("qiskit.compiler.transpiler.transpile"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
 "Before: `transpile(qc, instruction_durations=d)`. After: `Target.from_configuration(..., instruction_durations=d)` (still accepted at 2.2.0) and pass `target=`.",
 [R+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml"],"optional_param_removal",flt={"keywords":["instruction_durations"]})
add("transpile() and generate_preset_pass_manager() no longer accept timing_constraints (removed 2.0.0).",
 "call",[T("qiskit.compiler.transpile"),T("qiskit.compiler.transpiler.transpile"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
 "Before: `transpile(qc, timing_constraints=tc)`. After: `Target.from_configuration(..., timing_constraints=tc)` and pass `target=`.",
 [R+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml"],"optional_param_removal",flt={"keywords":["timing_constraints"]})
add("transpile(), generate_preset_pass_manager(), Target.from_configuration and PassManagerConfig no longer accept inst_map (pulse removal, 2.0.0).",
 "call",[T("qiskit.compiler.transpile"),T("qiskit.compiler.transpiler.transpile"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.PassManagerConfig","__init__")],
 "Drop inst_map=.",[R+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal",flt={"keywords":["inst_map"]})
# circuit methods
add("QuantumCircuit methods cast, cbit_argument_conversion, qbit_argument_conversion, cls_instances, cls_prefix were removed in 2.0.0 (internal helpers; no replacement).",
 "reference",[T("qiskit.circuit.QuantumCircuit",m,True) for m in ["cast","cbit_argument_conversion","qbit_argument_conversion","cls_instances","cls_prefix"]],
 "No replacement.",[R+"remove-circuit-cruft-30740668cf2f04e0.yaml"],"method_removal")
add("Calibrations were removed in 2.0.0: QuantumCircuit.calibrations, has_calibration_for, add_calibration; DAGCircuit.calibrations/has_calibration_for; DAGDependency.calibrations; Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map; InstructionProperties calibration (constructor arg and property).",
 "reference",[T("qiskit.circuit.QuantumCircuit",m,True) for m in ["calibrations","has_calibration_for","add_calibration"]]+[T("qiskit.dagcircuit.DAGCircuit",m,True) for m in ["calibrations","has_calibration_for"]]+[T("qiskit.dagcircuit.DAGDependency","calibrations",True)]+[T("qiskit.transpiler.Target",m,True) for m in ["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"]]+[T("qiskit.transpiler.InstructionProperties","calibration",True)],
 "No replacement (Pulse removed).",[R+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],"field_removal")
add("InstructionProperties no longer accepts calibration in its constructor (2.0.0).",
 "call",[T("qiskit.transpiler.InstructionProperties","__init__")],"Drop calibration=.",[R+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal",flt={"keywords":["calibration"]})
add("BackendV2 methods instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel were removed in 2.0.0.",
 "reference",[T("qiskit.providers.BackendV2",m,True) for m in ["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"]],
 "No replacement (Pulse removed).",[R+"remove-pulse-eb43f66499092489.yaml"],"method_removal")
add("GenericBackendV2 no longer supports pulse: the calibrate_instructions argument was removed in 2.0.0.",
 "call",[T("qiskit.providers.fake_provider.GenericBackendV2","__init__")],"Drop calibrate_instructions=.",[R+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],"optional_param_removal",flt={"keywords":["calibrate_instructions"]})
# misc modules
add("qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator, utils) was removed in 2.0.0; also removed from qiskit.result exports.",
 "reference",mods(["qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"]),
 "No Qiskit alternative; use mthree (qiskit-addon-mthree) per release note.",[R+"remove-result-mitigators-e9b97fb2f9349b1c.yaml"],"class_removal")
add("qiskit.circuit.classicalfunction (ClassicalFunction, BooleanExpression of that package, classical_function decorator, ClassicalElement) was removed in 2.0.0 (tweedledum dependency dropped).",
 "reference",mods(["qiskit.circuit.classicalfunction","qiskit.circuit.classical_function"]),
 "Use PhaseOracleGate / BitFlipOracleGate to build circuits from boolean expressions.",[R+"remove_classical_function-7d9057bc5c77d268.yaml",R+"boolean_expression_update-39c19edbbe71ba0d.yaml"],"class_removal")
add("PhaseOracle no longer accepts the synthesizer parameter (2.0.0); the expression argument must be a string or BooleanExpression, ClassicalElement is gone. Signature old: (expression, synthesizer=None, var_order=None); new: (expression, var_order=None).",
 "call",[T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
 "Drop synthesizer=; for positional var_order note index shifts from 2 to 1.",[R+"boolean_expression_update-39c19edbbe71ba0d.yaml"],"param_reordering")
add("The decorators deprecate_function and deprecate_arguments were removed from qiskit.utils in 2.0.0.",
 "reference",mods(["qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"]),
 "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (from qiskit.utils).",[R+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],"method_removal")
add("Module qiskit.utils.multiprocessing was removed in 2.0.0 (file deleted); local_hardware_info remains importable from qiskit.utils (defined in qiskit/utils/parallel.py at 2.2.0).",
 "import",mods(["qiskit.utils.multiprocessing"]),
 "Before: `from qiskit.utils.multiprocessing import local_hardware_info`. After: `from qiskit.utils import local_hardware_info`.",["git diff --name-status 1.4.4 2.2.0 -- qiskit/utils"],"alias_removal",
 req=True,reqinfo="No release note; removal confirmed only from the file tree and qiskit/utils/__init__.py at 2.2.0.")
add("qiskit.circuit.add_control module was renamed to qiskit.circuit._add_control (private) in 2.0.0; add_control is no longer public.",
 "reference",mods(["qiskit.circuit.add_control"]),
 "Before: `add_control(SomeGate(...), n)`. After: `SomeGate(...).control(n)`.",[R+"private-add_control-2367872c0f7136c4.yaml"],"alias_removal")
add("The deprecated module-level functions mcrx, mcry, mcrz of qiskit.circuit.library.standard_gates (module multi_control_rotation_gates) no longer exist at 2.2.0; only QuantumCircuit.mcrx/mcry/mcrz methods remain.",
 "reference",mods(["qiskit.circuit.library.standard_gates.multi_control_rotation_gates","qiskit.circuit.library.standard_gates.mcrx","qiskit.circuit.library.standard_gates.mcry","qiskit.circuit.library.standard_gates.mcrz"]),
 "Use QuantumCircuit.mcrx/mcry/mcrz methods.",["git diff --name-status 1.4.4 2.2.0 -- qiskit/circuit/library/standard_gates"],"method_removal",
 req=True,reqinfo="No release note or commit found describing this removal or a migration; the old functions took (circuit, theta, q_controls, q_target, ...) and the replacement QuantumCircuit.mcrx method has a different call form. Verify the argument mapping from source.")
# Bit/Register
add("Bit and Register are now Rust-backed (2.0.0): they can no longer be subclassed or instantiated directly, and qiskit.circuit.bit, qiskit.circuit.register, qiskit.circuit.quantumregister and qiskit.circuit.classicalregister modules no longer exist (files deleted, no shim); import from qiskit.circuit.",
 "reference",mods(["qiskit.circuit.bit","qiskit.circuit.register","qiskit.circuit.quantumregister","qiskit.circuit.classicalregister"]),
 "Before: `from qiskit.circuit.quantumregister import QuantumRegister, Qubit`. After: `from qiskit.circuit import QuantumRegister, Qubit`.",[R+"add-bit-register-rust-979dd113aefb3563.yaml"],"alias_removal")
add("Subclassing Bit or Register (or their subclasses Qubit, Clbit, QuantumRegister, ...) is no longer possible in 2.0.0.",
 "subclass",[T("qiskit.circuit.Bit"),T("qiskit.circuit.Register"),T("qiskit.circuit.Qubit"),T("qiskit.circuit.Clbit"),T("qiskit.circuit.QuantumRegister"),T("qiskit.circuit.ClassicalRegister"),T("qiskit.circuit.AncillaRegister")],
 "Use composition instead of inheritance.",[R+"add-bit-register-rust-979dd113aefb3563.yaml"],"base_class_removal",
 req=True,reqinfo="Release note names Bit/Register 'and their subclasses'; whether every concrete subclass is final was not enumerated in source beyond Bit/Register.")
add("Directly instantiating the base Bit or Register class is no longer possible in 2.0.0.",
 "call",[T("qiskit.circuit.Bit","__init__"),T("qiskit.circuit.Register","__init__")],
 "Use Qubit()/Clbit() or QuantumRegister/ClassicalRegister.",[R+"add-bit-register-rust-979dd113aefb3563.yaml"],"null" and None)
# DAG
add("DAGNode.sort_key attribute was removed in 2.0.0 (deprecated 1.4.0). DAGDependency nodes keep their own sort_key.",
 "reference",[T("qiskit.dagcircuit.DAGNode","sort_key",True),T("qiskit.dagcircuit.DAGOpNode","sort_key",True),T("qiskit.dagcircuit.DAGInNode","sort_key",True),T("qiskit.dagcircuit.DAGOutNode","sort_key",True)],
 "Reproduce: `str(node.wire)` for in/out nodes, else `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))`.",[R+"remove-deprecated-sort-key-8921c52db826c8ba.yaml"],"field_removal")
add("DAGNode and subclasses no longer take the dag argument (removed in 2.0.0, deprecated in 1.4).",
 "call",[T("qiskit.dagcircuit.DAGOpNode","__init__"),T("qiskit.dagcircuit.DAGInNode","__init__"),T("qiskit.dagcircuit.DAGOutNode","__init__")],
 "Drop dag=.",[R+"removal_13022-13f237b337e3d5fb.yaml"],"optional_param_removal",flt={"keywords":["dag"]})
add("DAGCircuit.control_flow_op_nodes now always returns a list (empty list instead of None) – crates/circuit/src/dag_circuit.rs returns PyResult<Vec<..>> at 2.2.0 (commit 8e6200ada, #13892).",
 "call",[T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes",True)],
 "Test emptiness with `if not nodes:` instead of `if nodes is None:`.",[R+"control-flow-op-nodes-ceece8c398bd30ee.yaml","8e6200ada"],None)
# behaviours
add("QuantumCircuit.measure_active names its new classical register 'meas' instead of 'measure' (2.0.0; old source `_create_creg(..., 'measure')`).",
 "call",[T("qiskit.circuit.QuantumCircuit","measure_active",True)],"Look up the register as 'meas'.",[R+"closes_12345-2356fd2d919e3f4a.yaml"],None)
add("generate_routing_passmanager default seed_transpiler changed from None to -1 (2.0.0). Old signature: (routing_pass, target, coupling_map=None, vf2_call_limit=None, backend_properties=None, seed_transpiler=None, ...); new: (routing_pass, target, coupling_map=None, vf2_call_limit=None, seed_transpiler=-1, ...).",
 "call",[T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
 "To keep old behaviour pass seed_transpiler=None explicitly.",[R+"vf2-order-3ef2b4ca5ebd0588.yaml"],"default_value_change",flt={"omits":[{"name":"seed_transpiler","position":5}]})
add("The circuit_drawer default for idle_wires changed from True to 'auto' (hides idle wires when the circuit has a layout) in 2.0.0. Source: config default 'auto' at 2.2.0; idle_wires parameter is position 10 of circuit_drawer at 1.4.4.",
 "call",[T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
 "Pass idle_wires=True to keep the old output.",[R+"closes_12361-d3ea2c442a4a74a7.yaml"],"default_value_change",flt={"omits":[{"name":"idle_wires","position":10}]})
add("QuantumCircuit.draw default idle_wires changed from True to 'auto' in 2.0.0.",
 "call",[T("qiskit.circuit.QuantumCircuit","draw",True)],
 "Pass idle_wires=True to keep the old output.",[R+"closes_12361-d3ea2c442a4a74a7.yaml"],"default_value_change",flt={"omits":[{"name":"idle_wires"}]},
 req=True,reqinfo="Position of idle_wires in QuantumCircuit.draw at 1.4.4 not confirmed (position omitted); 'draw' is a generic name, '?' kept for precision review.")
add("The timeline drawer requires the target argument as of 2.0.0 (instructions have no duration attribute). Signature is unchanged (target=None) but the call fails without it.",
 "call",[T("qiskit.visualization.timeline_drawer"),T("qiskit.visualization.timeline.draw"),T("qiskit.visualization.timeline.interface.draw")],
 "Pass target=backend.target.",[R+"remove-deadweight-5d68e3fa42fc19bd.yaml"],None,flt={"omits":[{"name":"target"}]})
add("PadDelay now requires target or durations (2.0.0); without them the pass raises since it can no longer read Instruction.duration. Old PadDelay signature: (fill_very_end=True, target=None); new adds durations.",
 "call",[T("qiskit.transpiler.passes.PadDelay","__init__"),T("qiskit.transpiler.passes.scheduling.PadDelay","__init__"),T("qiskit.transpiler.passes.scheduling.padding.PadDelay","__init__")],
 "PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)).",[R+"remove-deadweight-5d68e3fa42fc19bd.yaml"],None,flt={"omits":[{"name":"target","position":1},{"name":"durations"}]})
add("PadDynamicalDecoupling now requires target or durations (2.0.0). Signature: durations is positional index 0, target index 7 at 2.2.0.",
 "call",[T("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__"),T("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","__init__"),T("qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling","__init__")],
 "Pass target=backend.target or durations=InstructionDurations(...).",[R+"remove-deadweight-5d68e3fa42fc19bd.yaml"],None,flt={"omits":[{"name":"durations","position":0},{"name":"target","position":7}]},
 req=True,reqinfo="Position 7 for target taken from the 2.2.0 signature; the 1.4.4 order was not diffed.")
add("BasePassManager.run reserves the keyword property_set (2.0.0); it can no longer be forwarded as a kwarg to the subclass conversion.",
 "call",[T("qiskit.passmanager.BasePassManager","run",True)],"Rename the forwarded kwarg.",[R+"pass-call-as-passmanager-7f874917b9b303f0.yaml"],None,flt={"keywords":["property_set"]})
add("Result.__init__ no longer accepts positional arguments (keyword-only in 2.0.0); qobj_id is no longer used (lands in metadata).",
 "call",[T("qiskit.result.Result","__init__")],"Before: `Result('name', ...)`. After: `Result(backend_name='name', ...)`.",[R+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"param_reordering",
 req=True,reqinfo="No argFilters: argument counts cannot separate keyword from positional use.")
add("ProductFormula (LieTrotter, SuzukiTrotter, QDrift) atomic_evolution callable changed signature in 2.0.0: it now receives an existing circuit and appends the evolution of (pauli, time) to it, instead of returning a new circuit.",
 "call",[T("qiskit.synthesis.ProductFormula","__init__"),T("qiskit.synthesis.LieTrotter","__init__"),T("qiskit.synthesis.SuzukiTrotter","__init__"),T("qiskit.synthesis.QDrift","__init__")],
 "Rewrite custom atomic_evolution as `def f(circuit, pauli, time): circuit.append(...)`.",[R+"fixes_13858-2dacfc0431c1a6ea.yaml"],None,flt={"keywords":["atomic_evolution"]},
 req=True,reqinfo="Exact new callable signature not read from source; the note says (existing circuit, Pauli, time). Verify argument order in qiskit/synthesis/evolution/product_formula.py.")
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit instead of a BlueprintCircuit (2.0.0).",
 "call",[T("qiskit.circuit.library.BlueprintCircuit","copy_empty_like",True)],"Use .copy() if a BlueprintCircuit is required.",[R+"fix-blueprint-copy-empty-5d68e3fa42fc19bd.yaml".replace("fix-blueprint-copy-empty-5d68e3fa42fc19bd","fix-blueprint-copy-empty-a35d6b01cf1edf62")],None)
add("SolovayKitaev default recursion_degree changed 3 -> 5 (1.4.4 `recursion_degree: int = 3`, 2.2.0 `= 5`).",
 "call",[T("qiskit.transpiler.passes.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.SolovayKitaev","__init__")],
 "Pass recursion_degree=3 to keep the old behaviour.",["releasenotes/notes/2.2/sk-rust-cfd5b85115e7e858.yaml"],"default_value_change",flt={"omits":[{"name":"recursion_degree","position":0}]})
add("qs_decomposition defaults opt_a1 and opt_a2 changed from True to None (auto-select) in 2.1/2.2 (1.4.4 `opt_a1: bool = True`, 2.2.0 `opt_a1: bool | None = None`).",
 "call",[T("qiskit.synthesis.qs_decomposition"),T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
 "Pass opt_a1=True, opt_a2=True for the previous behaviour.",["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml"],"default_value_change",
 req=True,reqinfo="Only opt_a1 default re-verified at both tags; opt_a2 taken from the release note. No filter because either omission is affected.")
add("qpy.dump default version changed: QPY_VERSION 13 -> 16 (default of `version`), and QPY_COMPATIBILITY_VERSION raised 10 -> 13 so versions < 13 can no longer be emitted (2.0.0). Pulse ScheduleBlock serialization removed.",
 "call",[T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
 "Pass version=13 for Qiskit 1.3/1.4 compatibility; versions 10-12 are no longer possible.",[R+"qpy-missing-symengine-ee8265348c992ef3.yaml","releasenotes/notes/2.2/qpy-circuit-start-table-ac5d23c239bc4c68.yaml"],"default_value_change",
 req=True,reqinfo="No argFilters: the break applies both to calls relying on the default and to calls passing version < 13.")
add("Custom translation-stage plugins must now respect gate directionality of the Target themselves (2.0.0); preset managers no longer add fix-up passes and no longer fill the pre_optimization stage.",
 "subclass",[T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
 "Append GateDirection(coupling_map, target) at the end of the translation plugin's PassManager.",[R+"translation-direction-40059e267f77e178.yaml"],None,
 req=True,reqinfo="Only translation-stage plugins are affected; the locator cannot tell the stage.")
add("ParameterExpression.sympify, array_to_latex and Operator.draw may raise MissingOptionalLibrary in 2.x because sympy/symengine are no longer hard dependencies; qpy.load needs symengine/sympy for QPY < v13 payloads.",
 "call",[T("qiskit.circuit.ParameterExpression","sympify",True),T("qiskit.visualization.array_to_latex")],
 "Install sympy (and symengine 0.11/0.13 for old QPY).",[R+"qpy-missing-symengine-ee8265348c992ef3.yaml"],None)
add("HalfAdderGate and ModularAdderGate definitions changed (2.1): HalfAdderGate uses adder_ripple_r25 and ModularAdderGate uses adder_modular_v17; old definition via adder_qft_d00. Silent result change.",
 "call",[T("qiskit.circuit.library.HalfAdderGate","__init__"),T("qiskit.circuit.library.ModularAdderGate","__init__")],
 "Use the adder_qft_d00 definition to obtain the old circuit.",["releasenotes/notes/2.1/add-new-half-adder-6532be58252b2a86.yaml","releasenotes/notes/2.1/VanRentergem_modular_adder-957957b56b8e57fb.yaml"],None)
add("Environment changes in 2.0.0: 64-bit platform required (no Linux i686 / 32-bit Windows wheels); minimum Rust 1.79 to build from source; Python 3.9 support deprecated in 2.1 (removed in 2.3); sympy/symengine now optional.",
 "environment",None,"Run on 64-bit platforms; ensure sympy installed if used.",[R+"64-bit-only-4132f330ec7804b3.yaml",R+"bump-msrv-f655886d03b493f2.yaml","releasenotes/notes/2.1/deprecate-3.9-b0c1d363a38cafbd.yaml"],None,
 req=True,reqinfo="Environment only; not locatable.")
json.dump({"breaking_changes":bcs},open(sys.argv[1],"w"),indent=1)
print(len(bcs))
