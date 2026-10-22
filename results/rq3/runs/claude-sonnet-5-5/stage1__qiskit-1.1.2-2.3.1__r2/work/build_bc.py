import json
N="releasenotes/notes/"
bcs=[]
SPECIFIC={"c_if","condition_bits","calibrations","has_calibration_for","add_calibration","has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map","cbit_argument_conversion","qbit_argument_conversion","cls_instances","cls_prefix","drive_channel","measure_channel","acquire_channel","control_channel","run_experiment","sort_key","slice_bits","slice_shots","measure_active","copy_empty_like","control_flow_op_nodes"}
def T(fqn,member=None,unc=None):
    d={"fqn":fqn,"member":member}
    if member is not None:
        d["uncertain"]=(member in SPECIFIC) if unc is None else unc
    return d
def add(desc,bc_type,typ,targets,adapt,refs,req="",flt=None,mod=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if flt: co["argFilters"]=flt
    if mod: co["moduleName"]=mod
    bcs.append({"Id":len(bcs),"Reference":refs,"BC_description":desc,"bc_type":bc_type,
        "Changed_object":co,"Adaptation_method":adapt,"RequireInfo":req,"RequireInfoFlag":bool(req)})
def mods(*names): return [T(n) for n in names]
def both(*pairs):
    out=[]
    for fqns,member in pairs:
        for f in fqns: out.append(T(f,member))
    return out
QC=["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
DC=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
INS=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.Gate","qiskit.circuit.gate.Gate"]
TGT=["qiskit.transpiler.Target","qiskit.transpiler.target.Target"]

# 0 pulse
add("Qiskit 2.0 removed Qiskit Pulse completely: the whole qiskit.pulse package, pulse visualization (qiskit.visualization.pulse_drawer / pulse_v2) and ScheduleBlock support. All files qiskit/pulse/** and qiskit/visualization/pulse_v2/** are deleted between 1.1.2 and 2.3.1; qiskit.visualization no longer binds pulse_drawer / pulse_drawer_v2. Anything that imports or uses qiskit.pulse fails at import.",
 None,"reference",mods("qiskit.pulse","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_drawer_v2"),
 "No replacement in Qiskit 2.x; pulse-level work must stay on Qiskit <2.0 (release note: 'Users wanting to use Qiskit Pulse ... can still use it via Qiskit versions prior to 2.0'). Remove pulse schedules, pulse drawing and pulse-gate calibrations from the client.",
 [N+"2.0/remove-pulse-eb43f66499092489.yaml","releasenotes/notes/1.3 pulse deprecation notes (files not re-located)","git ls-tree 2.3.1 qiskit/pulse (absent)"])
# 1 qobj / assembler
add("The Qobj model and the assembler were removed in 2.0 (deprecated 1.2): modules qiskit.qobj and qiskit.assembler, functions qiskit.compiler.assemble / qiskit.assemble, qiskit.compiler.assembler module and Instruction.assemble. qiskit.qobj.utils.MeasLevel/MeasReturnType moved to qiskit.result.",
 None,"reference",mods("qiskit.qobj","qiskit.assembler","qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler")+both((INS,"assemble")),
 "Remove assemble()/Qobj usage; run circuits directly through transpile + primitives/BackendV2.run. Replace `from qiskit.qobj.utils import MeasLevel, MeasReturnType` with `from qiskit.result import MeasLevel, MeasReturnType` (release note). assemble's parameter binding is covered by QuantumCircuit.assign_parameters.",
 [N+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml",N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",N+"1.2/deprecate_assemble-67486b4d0a8d4f96.yaml","git diff --name-status 1.1.2 2.3.1 -- qiskit/qobj qiskit/assembler qiskit/compiler/assembler.py"])
# 2 BackendV1
add("BackendV1 and its supporting model were removed in 2.0 (deprecated 1.2): BackendV1, qiskit.providers.models.* (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, ...), BackendV2Converter and convert_to_target (qiskit.providers.backend_compat), BackendConfigurationError / BackendPropertyError, and the BackendV1-based fake_provider helpers. BackendSamplerV2/BackendEstimatorV2, transpile, generate_preset_pass_manager and plot_gate_map/plot_error_map/plot_circuit_layout no longer accept BackendV1 inputs.",
 "class_removal","reference",mods("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.models","qiskit.providers.BackendV2Converter","qiskit.providers.backend_compat","qiskit.providers.convert_to_target","qiskit.providers.BackendConfigurationError","qiskit.providers.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.fake_provider.utils"),
 "Port the backend to BackendV2 (migration guide https://qisk.it/backendV1-to-V2): expose hardware information via a Target (backend.target) instead of configuration()/properties(); use primitives for execution. backend.configuration().n_qubits -> backend.num_qubits, .coupling_map -> backend.target.build_coupling_map(), .basis_gates -> backend.target.operation_names (release note 1.3 BasicSimulator.configuration table).",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",N+"1.2/backendv1-d0d0642ed38fed3c.yaml","git diff --name-status 1.1.2 2.3.1 -- qiskit/providers/models qiskit/providers/backend_compat.py"])
add("Provider and ProviderV1 abstract base classes were removed in 2.0 (deprecated since 1.1.0); qiskit.providers.provider module is deleted and qiskit.providers no longer binds Provider/ProviderV1.",
 "class_removal","reference",mods("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Remove ProviderV1/Provider as the parent class of your provider and keep (or add) a get_backend(name=None, **kwargs) method that calls self.backends(name, **kwargs) and raises QiskitBackendNotFoundError when zero or several match (example in the release note).",
 [N+"2.0/remove_provider_abc-87b611c223311a40.yaml"])
add("V1 fake backends were removed from qiskit.providers.fake_provider in 2.0 (deprecated 1.2): FakeBackend, FakeQasmBackend, FakePulseBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and the backends_v1 package; source files deleted and names no longer bound in fake_provider/__init__.py.",
 "class_removal","reference",[T("qiskit.providers.fake_provider."+n) for n in ["FakeBackend","FakeQasmBackend","FakePulseBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1"]]+mods("qiskit.providers.fake_provider.backends_v1","qiskit.providers.fake_provider.fake_backend","qiskit.providers.fake_provider.fake_qasm_backend","qiskit.providers.fake_provider.fake_pulse_backend","qiskit.providers.fake_provider.fake_openpulse_2q","qiskit.providers.fake_provider.fake_openpulse_3q","qiskit.providers.fake_provider.fake_1q"),
 "Use GenericBackendV2 (qiskit.providers.fake_provider.GenericBackendV2(num_qubits=..., coupling_map=...)), as the release note states the tests were migrated to it.",
 [N+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml"])
# 5 primitives V1
add("Primitive V1 implementations and V1-only aliases were removed in 2.0 (deprecated 1.2): qiskit.primitives.Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator (alias of BaseEstimatorV1), BaseSampler. They are neither defined nor re-exported in 2.3.1 (modules estimator.py, sampler.py, backend_estimator.py, backend_sampler.py are deleted). BaseEstimatorV1/BaseSamplerV1 remain.",
 "class_removal","reference",[T("qiskit.primitives."+n) for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler"]]+[T("qiskit.primitives.base."+n) for n in ["BaseEstimator","BaseSampler"]]+[T("qiskit.primitives.base.base_estimator.BaseEstimator"),T("qiskit.primitives.base.base_sampler.BaseSampler")]+mods("qiskit.primitives.estimator","qiskit.primitives.sampler","qiskit.primitives.backend_estimator","qiskit.primitives.backend_sampler"),
 "Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2, BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (or BaseEstimatorV1/BaseSamplerV1 if V1 semantics are needed). V2 primitives take PUBs (circuit, observables, parameter values) and return PrimitiveResult, not V1 EstimatorResult/SamplerResult, so call sites must be rewritten.",
 [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml","git show 2.3.1:qiskit/primitives/__init__.py"])
add("Helper functions init_circuit, init_observable and final_measurement_mapping were removed from qiskit.primitives.utils in 2.0 (deprecated 1.2).",
 "method_removal","reference",mods("qiskit.primitives.utils.init_circuit","qiskit.primitives.utils.init_observable","qiskit.primitives.utils.final_measurement_mapping"),
 "init_circuit(state) -> QuantumCircuit.initialize(state); init_observable(obs) -> SparsePauliOp(obs); final_measurement_mapping -> use QuantumCircuit.layout and SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping (release note 1.2 deprecations_primitives).",
 ["releasenotes/notes/1.2 deprecations_primitives note (file not re-located)","git show 2.3.1:qiskit/primitives/utils.py (names absent)"])
add("Modules in qiskit.primitives.base were renamed with a _v1 suffix in 2.0: base_primitive -> base_primitive_v1, base_result -> base_result_v1, estimator_result -> estimator_result_v1, sampler_result -> sampler_result_v1, validation -> validation_v1. Imports through the old module paths fail (EstimatorResult/SamplerResult remain importable from qiskit.primitives and qiskit.primitives.base).",
 None,"reference",mods("qiskit.primitives.base.base_primitive","qiskit.primitives.base.base_result","qiskit.primitives.base.estimator_result","qiskit.primitives.base.sampler_result","qiskit.primitives.base.validation"),
 "Import from the public package instead: `from qiskit.primitives import EstimatorResult, SamplerResult` (or the new *_v1 modules).",
 ["git diff --name-status -M 1.1.2 2.3.1 -- qiskit/primitives/base (R091/R094/R089/R085 renames)"])
# 8 Instruction condition
add("Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed in 2.0 (deprecated 1.3), also on Gate and all subclasses; the ConvertConditionsToIfOps pass and classical-condition support in BasicSimulator went with them.",
 "method_removal","reference",both((INS,"c_if"),(INS,"condition_bits"),(["qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"],"c_if")),
 "Replace `qc.x(0).c_if(clbit, 1)` by `with qc.if_test((clbit, True)): qc.x(0)` (QuantumCircuit.if_test / IfElseOp), per the release note.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
 "Which call sites receive an untraced Instruction/InstructionSet receiver depends on the client; the Before->After rewrite needs the client's clbit/value.")
add("The Instruction.condition attribute was removed in 2.0 (deprecated 1.3), including on Gate and subclasses; the ResetAfterMeasureSimplification pass now emits IfElseOp and BasicSimulator cannot simulate classical control flow expressed via condition.",
 "field_removal","reference",both((INS,"condition")),
 "Use IfElseOp / QuantumCircuit.if_test to condition operations instead of reading or setting `.condition`.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
 "`condition` is a very generic attribute name; untraced receivers are reported only at low confidence and need manual review.")
add("Instruction.duration and Instruction.unit (and the duration/unit constructor arguments of Instruction, Gate and subclasses) were removed in 2.0 (deprecated 1.3). Source: Instruction.__init__(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None) in 1.1.2 becomes (..., params, label=None) in 2.3.1. QuantumCircuit.duration/unit and DAGCircuit.duration remain (deprecation extended to 3.0).",
 "field_removal","reference",both((INS,"duration"),(INS,"unit")),
 "Gate durations are defined by the backend Target: mutate Target[<op>][qargs].duration (InstructionProperties.duration, seconds) instead of per-instruction duration; use QuantumCircuit.estimate_duration(target) for circuit durations.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",N+"2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml"],
 "Constructor keyword uses on subclasses (e.g. HGate(duration=...)) cannot be enumerated and are not covered by member targets.")
# 11 calibrations
add("Calibration (pulse) support was removed from circuits and DAGs in 2.0: QuantumCircuit.calibrations, has_calibration_for, add_calibration; DAGCircuit.calibrations, has_calibration_for; DAGDependency.calibrations. Verified: no def/property by these names in 2.3.1 quantumcircuit.py, dagcircuit/ or crates.",
 "field_removal","reference",both((QC,"calibrations"),(QC,"has_calibration_for"),(QC,"add_calibration"),(DC,"calibrations"),(DC,"has_calibration_for"),(["qiskit.dagcircuit.DAGDependency","qiskit.dagcircuit.dagdependency.DAGDependency"],"calibrations")),
 "No replacement (pulse removed); delete custom pulse calibrations from circuits. Custom gate timing belongs in the Target.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
add("Pulse/calibration members of Target and InstructionProperties were removed in 2.0: Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, Target.target_to_backend_properties / transpiler.preset_passmanagers.target_to_backend_properties, and the `calibration` argument/property of InstructionProperties (InstructionProperties(duration, error, calibration) -> (duration, error)). BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel were removed too.",
 "method_removal","reference",both((TGT,"has_calibration"),(TGT,"get_calibration"),(TGT,"instruction_schedule_map"),(TGT,"update_from_instruction_schedule_map"),(TGT,"calibration"),(["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],"calibration"),(["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"],"instruction_schedule_map"),(["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"],"drive_channel"),(["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"],"measure_channel"),(["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"],"acquire_channel"),(["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"],"control_channel"))+mods("qiskit.transpiler.target.target_to_backend_properties","qiskit.transpiler.preset_passmanagers.target_to_backend_properties"),
 "No pulse replacement. For BackendProperties-style data add per-instruction error/duration via Target.add_instruction(..., properties) / InstructionProperties(duration=, error=).",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",N+"2.0/remove-pulse-eb43f66499092489.yaml",N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"])
add("GenericBackendV2 lost pulse support in 2.0: calibrate_instructions was removed from GenericBackendV2.__init__ (1.1.2 signature: num_qubits, basis_gates, coupling_map, control_flow, calibrate_instructions, dtm, seed; 2.3.1: num_qubits, basis_gates, coupling_map, control_flow, dtm, dt, seed, noise_info). Positional arguments after control_flow therefore shift.",
 "optional_param_removal","call",both((["qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],"__init__")),
 "Drop calibrate_instructions=...; pass dtm/dt/seed by keyword.",
 [N+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml","git show 1.1.2/2.3.1:qiskit/providers/fake_provider/generic_backend_v2.py"])
# 14 circuit cruft
add("QuantumCircuit.cast, cbit_argument_conversion, cls_instances, cls_prefix and qbit_argument_conversion were removed in 2.0 (deprecated 1.2); they were internal helpers accidentally documented.",
 "method_removal","reference",both((QC,"cast"),(QC,"cbit_argument_conversion"),(QC,"cls_instances"),(QC,"cls_prefix"),(QC,"qbit_argument_conversion")),
 "No replacement is provided (release note).",[N+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"])
# transpile args
add("transpile() lost the inst_map, backend_properties, instruction_durations and timing_constraints arguments in 2.0 (1.1.2 signature: circuits, backend, basis_gates, inst_map, coupling_map, backend_properties, initial_layout, ..., instruction_durations, dt, ..., timing_constraints, ...; 2.3.1: circuits, backend, basis_gates, coupling_map, initial_layout, ..., dt, ...). Positional arguments after basis_gates therefore also shift. Custom (non-standard) gate names in basis_gates now raise ValueError.",
 "optional_param_removal","call",mods("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"),
 "Move the information into a Target: Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=..., timing_constraints=..., custom_name_mapping={...}) and pass target=...; pass backend/target by keyword. BackendProperties data -> Target.add_instruction with InstructionProperties (release notes 2.0).",
 [N+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],
 "argFilters not written: the break needs any one of four keywords (filters are AND-only) or positional use.")
add("generate_preset_pass_manager() lost inst_map, backend_properties, instruction_durations and timing_constraints in 2.0 (1.1.2 order: optimization_level, backend, target, basis_gates, inst_map, coupling_map, instruction_durations, backend_properties, timing_constraints, initial_layout, ...; 2.3.1: optimization_level=2, backend, target, basis_gates, coupling_map, initial_layout, ..., dt, qubits_initially_zero). Also no longer accepts BackendV1 and rejects custom basis_gates (ValueError).",
 "optional_param_removal","call",mods("qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),
 "Same as transpile(): build a Target (Target.from_configuration(..., instruction_durations=..., timing_constraints=..., custom_name_mapping=...)) and pass target=; use keywords after optimization_level.",
 [N+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"])
add("PassManagerConfig.__init__ and Target.from_configuration lost inst_map and backend_properties in 2.0 (PassManagerConfig(initial_layout, basis_gates, inst_map, coupling_map, ...) -> (initial_layout, basis_gates, coupling_map, ...); Target.from_configuration(basis_gates, num_qubits, coupling_map, inst_map, backend_properties, instruction_durations, ...) -> (basis_gates, num_qubits, coupling_map, instruction_durations, ...)). Positional arguments after basis_gates/coupling_map shift. PassManagerConfig.from_backend no longer accepts BackendV1.",
 "optional_param_removal","call",both((["qiskit.transpiler.PassManagerConfig","qiskit.transpiler.passmanager_config.PassManagerConfig"],"__init__"),(TGT,"from_configuration")),
 "Remove inst_map/backend_properties; add per-instruction error/duration via Target.add_instruction/InstructionProperties; pass remaining arguments by keyword.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml","git show 1.1.2/2.3.1:qiskit/transpiler/passmanager_config.py, qiskit/transpiler/target.py"])
add("Preset-pass-manager builders in qiskit.transpiler.preset_passmanagers.common dropped legacy arguments: generate_routing_passmanager(backend_properties removed), generate_translation_passmanager(backend_props removed), generate_scheduling(inst_map removed). generate_pre_op_passmanager was deprecated in 2.1 (translation plugins must now respect gate directionality).",
 "optional_param_removal","call",mods("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_scheduling","qiskit.transpiler.preset_passmanagers.common.generate_pre_op_passmanager"),
 "Drop the removed argument and pass a Target. For custom translation stage plugins append GateDirection yourself (release note translation-direction).",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",N+"2.0/translation-direction-40059e267f77e178.yaml"])
add("generate_routing_passmanager default seed_transpiler changed from None to -1 (1.1.2 positional order: routing_pass, target, coupling_map, vf2_call_limit, backend_properties, seed_transpiler,...; 2.3.1: routing_pass, target, coupling_map, vf2_call_limit, seed_transpiler=-1, ...). The seed is only used to configure VF2PostLayout where randomisation is not desired.",
 "default_value_change","call",mods("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
 "To keep the old behaviour pass seed_transpiler=None explicitly.",
 [N+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml","git show 1.1.2/2.3.1:qiskit/transpiler/preset_passmanagers/common.py"],flt={"omits":[{"name":"seed_transpiler","position":5}]})
bcs[-1]["Changed_object"]["argFilters"]={"omits":[{"name":"seed_transpiler","position":5}]}
# layout passes
add("Layout/synthesis passes dropped legacy BackendProperties arguments in 2.0 and only accept a Target: DenseLayout(coupling_map, backend_prop, target) -> (coupling_map, target); VF2Layout(..., call_limit, time_limit, properties, max_trials, target) -> properties removed; VF2PostLayout(target, coupling_map, properties, seed, ...) -> (target, seed, ...) (coupling_map and properties removed); UnitarySynthesis(..., coupling_map, backend_props, pulse_optimize, ...) -> backend_props removed. Positional arguments after the removed ones shift silently.",
 "optional_param_removal","call",both((["qiskit.transpiler.passes.DenseLayout","qiskit.transpiler.passes.layout.DenseLayout","qiskit.transpiler.passes.layout.dense_layout.DenseLayout"],"__init__"),(["qiskit.transpiler.passes.VF2Layout","qiskit.transpiler.passes.layout.VF2Layout","qiskit.transpiler.passes.layout.vf2_layout.VF2Layout"],"__init__"),(["qiskit.transpiler.passes.VF2PostLayout","qiskit.transpiler.passes.layout.VF2PostLayout","qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout"],"__init__"),(["qiskit.transpiler.passes.UnitarySynthesis","qiskit.transpiler.passes.synthesis.UnitarySynthesis","qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis"],"__init__")),
 "Pass a Target (target=backend.target) instead of backend_prop/properties/backend_props; coupling_map for VF2PostLayout is taken from the target.",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml","git show 1.1.2/2.3.1 sigs of the four classes"])
# transpile default
add("The default optimization_level of transpile() changed from 1 to 2 (source: compiler/transpiler.py reads config.get('transpile_optimization_level', 1) in 1.1.2 and 2.0+ default 2). Calls that rely on the default now optimise more and no longer produce an implicit trivial layout.",
 "default_value_change","call",mods("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"),
 "Pass optimization_level=1 explicitly to keep the old behaviour; for the implicit trivial layout use optimization_level=1, layout_method='trivial' or an explicit initial_layout (release note).",
 [N+"1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml","git show 1.1.2:qiskit/compiler/transpiler.py:318","git show 2.3.1:qiskit/compiler/transpiler.py:254"],
 flt={"omits":[{"name":"optimization_level","position":15}]})
# StochasticSwap
add("StochasticSwap and the built-in routing plugin 'stochastic' were removed in 2.0 (deprecated 1.3): qiskit/transpiler/passes/routing/stochastic_swap.py deleted; the name is no longer exported. The string routing_method='stochastic' is no longer accepted by transpile()/generate_preset_pass_manager (string uses are not locatable).",
 "class_removal","reference",mods("qiskit.transpiler.passes.StochasticSwap","qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap"),
 "transpile(..., routing_method='stochastic', layout_method='dense') -> routing_method='sabre', layout_method='sabre'; PassManager(StochasticSwap(coupling, 20, 13)) -> PassManager(SabreSwap(backend.target, 'basic')) (release note).",
 [N+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",N+"1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml"])
add("Legacy scheduling passes were removed in 2.0: ASAPSchedule, ALAPSchedule, DynamicalDecoupling (deprecated earlier) and AlignMeasures, plus BaseScheduler and ValidatePulseGates in scheduling/alignments; modules scheduling/alap.py, asap.py, base_scheduler.py, dynamical_decoupling.py, alignments/align_measures.py are deleted.",
 "class_removal","reference",[T(f"qiskit.transpiler.passes.{p}{n}") for p in ["","scheduling."] for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures"]]+mods("qiskit.transpiler.passes.scheduling.alap","qiskit.transpiler.passes.scheduling.asap","qiskit.transpiler.passes.scheduling.base_scheduler","qiskit.transpiler.passes.scheduling.dynamical_decoupling","qiskit.transpiler.passes.scheduling.alignments.align_measures","qiskit.transpiler.passes.scheduling.alignments.AlignMeasures"),
 "ASAPSchedule -> ASAPScheduleAnalysis (+ PadDelay), ALAPSchedule -> ALAPScheduleAnalysis (+ PadDelay), DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule (release notes 2.0 drop-legacy-scheduling-passes and remove-deadweight).",
 [N+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
 "Rename mapping AlignMeasures/BaseScheduler/ValidatePulseGates beyond the note text was taken from the source export diff.")
add("Passes ConvertConditionsToIfOps and CXCancellation were removed in 2.0 (module files deleted, names no longer exported).",
 "class_removal","reference",mods("qiskit.transpiler.passes.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.convert_conditions_to_if_ops","qiskit.transpiler.passes.CXCancellation","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.optimization.cx_cancellation"),
 "CXCancellation() -> InverseCancellation([CXGate()]) (release note, semantically equivalent). ConvertConditionsToIfOps: use IfElseOp directly; Instruction.condition no longer exists.",
 [N+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"])
add("Pulse-related transpiler passes and helpers were removed in 2.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and rzx_templates (package transpiler/passes/calibration deleted).",
 "class_removal","reference",[T("qiskit.transpiler.passes."+n) for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates"]]+mods("qiskit.transpiler.passes.calibration","qiskit.transpiler.passes.scheduling.ValidatePulseGates","qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates","qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation","qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition","qiskit.transpiler.passes.optimization.NormalizeRXAngle","qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition","qiskit.transpiler.passes.optimization.normalize_rx_angle"),
 "No replacement (pulse removed).",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
add("PadDelay now requires either target or durations (new optional argument durations; 1.1.2 signature (fill_very_end, target), 2.3.1 (fill_very_end, target, durations)). Without them the pass cannot determine instruction durations (it previously read Instruction.duration, which was removed). Source: BasePadding.get_duration returns None when neither is set.",
 None,"call",both((["qiskit.transpiler.passes.PadDelay","qiskit.transpiler.passes.scheduling.PadDelay","qiskit.transpiler.passes.scheduling.padding.PadDelay"],"__init__")),
 "PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)).",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/transpiler/passes/scheduling/padding/base_padding.py:80"],
 flt={"omits":[{"name":"target","position":1},{"name":"durations","position":2}]})
add("PadDynamicalDecoupling now requires either target or durations; constructor keeps the same signature but, without either, durations of instructions can no longer be determined (Instruction.duration removed).",
 None,"call",both((["qiskit.transpiler.passes.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling"],"__init__")),
 "PadDynamicalDecoupling(target=backend.target, dd_sequence=...) or PadDynamicalDecoupling(durations=InstructionDurations(...), dd_sequence=...).",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
 flt={"omits":[{"name":"durations","position":0},{"name":"target","position":7}]})
add("The timeline drawer requires the target argument in 2.0 (interface.draw raises VisualizationError 'No target is specified' when target is None; target is argument index 12 of draw()).",
 None,"call",mods("qiskit.visualization.timeline_drawer","qiskit.visualization.timeline.draw","qiskit.visualization.timeline.interface.draw"),
 "timeline_drawer(circuit, target=backend.target).",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/visualization/timeline/interface.py:379"],
 flt={"omits":[{"name":"target","position":12}]})
# compiler schedule/sequence
add("qiskit.compiler.schedule and sequence, the qiskit.scheduler package (schedule_circuit, ScheduleConfig, methods) and compiler/scheduler.py, sequencer.py were removed in 2.0 (deprecated 1.3). qiskit no longer re-exports schedule/sequence/assemble at top level.",
 "method_removal","reference",mods("qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.scheduler"),
 "No replacement (they relied on pulse scheduling).",
 [N+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"])
# mitigation
add("qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utils) was removed in 2.0 (deprecated 1.3); qiskit.result no longer exports them.",
 "class_removal","reference",mods("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
 "Use the mthree package (https://github.com/Qiskit/qiskit-addon-mthree); there is no in-Qiskit alternative.",
 [N+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"])
# classical function
add("qiskit.circuit.classicalfunction (classical_function decorator, ClassicalFunction, BooleanExpression, ClassicalElement) was removed in 2.0 because it depended on tweedledum. BooleanExpression now lives in qiskit.synthesis.boolean.boolean_expression.",
 "class_removal","reference",mods("qiskit.circuit.classicalfunction"),
 "Use PhaseOracleGate / BitFlipOracleGate to build circuits from boolean expressions (release note); BooleanExpression is available from qiskit.synthesis.boolean.boolean_expression in 2.3.1.",
 [N+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],
 "The behaviour of the replacement oracle classes differs from classical_function (string expressions only); no per-API migration given in sources.")
add("PhaseOracle no longer relies on tweedledum: __init__(expression, synthesizer=None, var_order=None) became __init__(expression, var_order=None); synthesizer is removed and expression must be a string (ClassicalElement deprecated). PhaseOracleGate is the future replacement (PhaseOracle deprecated 2.2, removal in 3.0).",
 "optional_param_removal","call",both((["qiskit.circuit.library.PhaseOracle","qiskit.circuit.library.phase_oracle.PhaseOracle"],"__init__")),
 "Call PhaseOracle(expression_string) without synthesizer; pass var_order by keyword.",
 [N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml","git show 1.1.2/2.3.1:qiskit/circuit/library/phase_oracle.py"])
add("qiskit.utils.deprecate_function and deprecate_arguments decorators were removed in 2.0 (deprecated since 0.24).",
 "method_removal","reference",mods("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (release note).",
 [N+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"])
add("The internal module qiskit.circuit.add_control (function add_control) was removed from the public path in 2.0; it exists only as the private qiskit/circuit/_add_control.py.",
 "method_removal","reference",mods("qiskit.circuit.add_control"),
 "add_control(SomeGate(...), ...) -> SomeGate(...).control(...) (Gate.control) per the release note.",
 [N+"2.0/private-add_control-2367872c0f7136c4.yaml","git diff -M 1.1.2 2.3.1 (R052 add_control.py -> _add_control.py)"])
add("Several modules were deleted/renamed without a compatibility shim in 2.x, so deep imports fail: qiskit.circuit.bit, qiskit.circuit.register, qiskit.circuit.quantumregister, qiskit.circuit.classicalregister (Bit/Register moved to Rust; import from qiskit.circuit), qiskit.utils.multiprocessing (names re-exported by qiskit.utils), qiskit.circuit.library.standard_gates.multi_control_rotation_gates and the mcrx/mcry/mcrz functions in standard_gates, qiskit.circuit.library.data_preparation.z_feature_map and zz_feature_map (now private _z_feature_map/_zz_feature_map), qiskit.synthesis.two_qubit.weyl, qiskit.synthesis.discrete_basis.commutator_decompose and gate_sequence, qiskit.transpiler.passes.utils.block_to_matrix, qiskit.circuit.parametertable.ParameterTable/ParameterReferences, and qiskit.primitives.containers.Shaped (no longer re-exported). Verified by git ls-tree and the static export diff of __init__ modules.",
 "alias_removal","reference",mods("qiskit.circuit.bit","qiskit.circuit.register","qiskit.circuit.quantumregister","qiskit.circuit.classicalregister","qiskit.utils.multiprocessing","qiskit.circuit.library.standard_gates.multi_control_rotation_gates","qiskit.circuit.library.standard_gates.mcrx","qiskit.circuit.library.standard_gates.mcry","qiskit.circuit.library.standard_gates.mcrz","qiskit.circuit.library.data_preparation.z_feature_map","qiskit.circuit.library.data_preparation.zz_feature_map","qiskit.synthesis.two_qubit.weyl","qiskit.synthesis.discrete_basis.commutator_decompose","qiskit.synthesis.discrete_basis.gate_sequence","qiskit.transpiler.passes.utils.block_to_matrix","qiskit.circuit.parametertable.ParameterTable","qiskit.circuit.parametertable.ParameterReferences","qiskit.primitives.containers.Shaped"),
 "Import from the package-level public names: `from qiskit.circuit import Bit, Qubit, Clbit, QuantumRegister, ClassicalRegister, Register`, `from qiskit.utils import local_hardware_info, is_main_process`, `from qiskit.circuit.library import ZFeatureMap, ZZFeatureMap`; mcrx/mcry/mcrz -> QuantumCircuit.mcrx/mcry/mcrz methods (exist at 2.3.1).",
 ["git diff --name-status -M 1.1.2 2.3.1 -- qiskit","static export diff of __init__ modules (work/exports.py)"],
 "No upstream document states these removals/moves; evidence is source only. GateSequence/commutator_decompose/weyl_coordinates now live in Rust or elsewhere with no stated Python migration; ParameterTable/Shaped have no documented replacement.")
# DAG
add("DAGNode/DAGOpNode/DAGInNode/DAGOutNode no longer accept the ignored dag argument (removed 2.0, deprecated 1.4): 1.1.2 DAGOpNode(op, qargs=(), cargs=(), dag=None) -> 2.3.1 Rust signature (op, qargs=None, cargs=None); DAGNode.sort_key was removed as well (deprecated 1.4). DAGNode objects are now created on demand and are not shared references.",
 "optional_param_removal","reference",both((["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode"],None))+[T("qiskit.dagcircuit.DAGNode","sort_key"),T("qiskit.dagcircuit.DAGOpNode","sort_key"),T("qiskit.dagcircuit.DAGInNode","sort_key"),T("qiskit.dagcircuit.DAGOutNode","sort_key")],
 "Drop dag=... when constructing nodes. If sort_key was used, rebuild: `str(node.wire)` for DAGInNode/DAGOutNode else `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))` (release note). Do not mutate node.op in place; use DAGCircuit.substitute_node.",
 [N+"2.0/removal_13022-13f237b337e3d5fb.yaml",N+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml","releasenotes/notes/1.3 upgrade_transpiler DAGNode notes (file not re-located)","crates/circuit/src/dag_node.rs signature(op, qargs=None, cargs=None)"],
 "`reference` is used so both construction and sort_key reads are located; sort_key is still defined on the unrelated DAGDepNode.")
add("DAGCircuit.control_flow_op_nodes now always returns a list (empty list instead of None) in 2.0.",
 None,"call",both((DC,"control_flow_op_nodes")),
 "Replace `if nodes is None:` with `if not nodes:` (works on 1.x and 2.x), per the release note.",
 [N+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml","crates/circuit/src/dag_circuit.rs:3739"])
# basic simulator
add("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed in 2.0 (deprecated 1.3); BasicSimulator can no longer simulate classical control flow expressed with c_if/condition.",
 "method_removal","reference",both((["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],"configuration"),(["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],"run_experiment")),
 "backend.configuration().n_qubits -> backend.num_qubits; .basis_gates -> backend.target.operation_names; .coupling_map -> backend.target.build_coupling_map(); .backend_name -> backend.name (table in release note).",
 [N+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml","releasenotes/notes/1.3 deprecations_providers BasicSimulator.configuration note (file not re-located)"])
# Result
add("Result.__init__ now keyword-only and qobj_id removed: 1.1.2 Result(backend_name, backend_version, qobj_id, job_id, success, results, ...) -> 2.3.1 Result(*, backend_name=None, backend_version=None, job_id=None, success=None, results=None, ...). qobj_id may only be passed as a generic kwarg (stored in metadata).",
 "required_param_removal","call",both((["qiskit.result.Result","qiskit.result.result.Result"],"__init__")),
 "Result(backend_name='name', backend_version='1', job_id=..., success=True, results=[...]) with keywords; drop qobj_id.",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","qiskit/result/result.py"])
# Bit/Register
add("Bit and Register (and Qubit, Clbit, QuantumRegister, ClassicalRegister, AncillaQubit subclasses) can no longer be subclassed and the base Bit/Register classes can no longer be instantiated (2.0); identity checks with `is` are no longer guaranteed.",
 "base_class_removal","subclass",mods("qiskit.circuit.Bit","qiskit.circuit.Register","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister","qiskit.circuit.AncillaRegister"),
 "Use composition instead of subclassing; use ==/hash instead of `is` to compare bits and registers; instantiate Qubit/Clbit/QuantumRegister/ClassicalRegister, not the base classes.",
 [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml","crates/circuit/src/bit.rs"],
 "Base-class instantiation (Bit(), Register()) is not covered by a subclass pattern.")
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit (same qubits/clbits/metadata) instead of a BlueprintCircuit; BlueprintCircuit.copy still returns a BlueprintCircuit.",
 None,"call",both((["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"],"copy_empty_like")),
 "Do not rely on the copy being a BlueprintCircuit (e.g. its lazy rebuild); use .copy() if a BlueprintCircuit is needed.",
 [N+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"])
add("QuantumCircuit.measure_active now names the classical register 'meas' instead of 'measure' (2.0).",
 None,"call",both((QC,"measure_active")),
 "Update code or counts keys that depend on the register name 'measure' to 'meas'.",
 [N+"2.0/closes_12345-2356fd2d919e3f4a.yaml"],
 "")
# qpy
add("qpy.dump default use_symengine changed from True to False (1.1.2 dump(programs, file_obj, metadata_serializer=None, use_symengine=True, version=QPY_VERSION); 2.3.1 use_symengine=False). QPY dump also emits a newer format by default (QPY_VERSION 13 in 1.3 and 17 in 2.3), so older Qiskit/loaders cannot read default output, and ScheduleBlock programs can no longer be serialised.",
 "default_value_change","call",mods("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
 "Pass version=<older QPY version> to target older consumers (release note); pass use_symengine=True explicitly if symengine-encoded output is required.",
 [N+"1.3/add-qpy-v13-3b22ae33045af6c1.yaml",N+"2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml","git show 1.1.2/2.3.1:qiskit/qpy/interface.py"],
 flt={"omits":[{"name":"use_symengine","position":3}]})
# visualization
add("circuit_drawer/QuantumCircuit.draw idle_wires default changed from True to None, which resolves to 'auto' in 2.x: idle wires are hidden for circuits that carry a layout (transpiled circuits).",
 "default_value_change","call",both((QC,"draw"))+mods("qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),
 "Pass idle_wires=True to keep showing idle wires of laid-out circuits.",
 [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml","qiskit/visualization/circuit/circuit_visualization.py:226-249"],
 flt={"omits":[{"name":"idle_wires","position":None}]})
# control annotated
add("Gate.control and QuantumCircuit.control annotated default changed from False to None (1.1.2 annotated=False; 2.3.1 annotated=None): Qiskit now chooses between a concrete controlled gate and an AnnotatedOperation; since 2.2 annotated=True no longer yields AnnotatedOperation for gates with a native controlled class.",
 "default_value_change","call",both((INS,"control"),(QC,"control")),
 "Pass annotated=False to always request the concrete (non-annotated) controlled gate as before.",
 ["releasenotes/notes/1.2 or 1.3 Gate.control annotated=None note (file not re-located)",N+"2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml","git show 1.1.2/2.3.1:qiskit/circuit/gate.py"],
 flt={"omits":[{"name":"annotated","position":3}]})
# product formula
add("ProductFormula atomic_evolution callbacks have a new signature in 2.0/2.1: instead of f(pauli, time) -> QuantumCircuit it is f(circuit, pauli, time) which appends the evolution; LieTrotter and SuzukiTrotter no longer wrap each term in a gate (new wrap=False argument).",
 None,"call",both((["qiskit.synthesis.ProductFormula","qiskit.synthesis.evolution.ProductFormula","qiskit.synthesis.evolution.product_formula.ProductFormula"],"__init__"),(["qiskit.synthesis.LieTrotter","qiskit.synthesis.evolution.LieTrotter","qiskit.synthesis.evolution.lie_trotter.LieTrotter"],"__init__"),(["qiskit.synthesis.SuzukiTrotter","qiskit.synthesis.evolution.SuzukiTrotter","qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter"],"__init__"),(["qiskit.synthesis.QDrift","qiskit.synthesis.evolution.QDrift","qiskit.synthesis.evolution.qdrift.QDrift"],"__init__")),
 "Rewrite custom atomic_evolution as `def evolve(circuit, pauli, time): circuit.append(<evolution gate>, ...)`; remove one decompose() level or pass wrap=True to keep wrapped terms (release note).",
 [N+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml","qiskit/synthesis/evolution/product_formula.py"],
 "Only calls passing atomic_evolution are affected for the signature change, but the wrap change affects all LieTrotter/SuzukiTrotter users; no filter is written.")
add("qs_decomposition defaults opt_a1 and opt_a2 changed from True to None (choose automatically based on whether the unitary is controlled), 2.2.",
 "default_value_change","call",mods("qiskit.synthesis.qs_decomposition","qiskit.synthesis.unitary.qs_decomposition","qiskit.synthesis.unitary.qsd.qs_decomposition"),
 "Pass opt_a1=True, opt_a2=True to keep the previous behaviour.",
 [N+"2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml","git show 1.1.2/2.3.1:qiskit/synthesis/unitary/qsd.py"])
add("SolovayKitaev default recursion_degree changed from 3 to 5 and a default depth=12 was added (basic approximations are now generated by Rust code); the on-disk format of basic approximations changed from .npy to a binary serde format.",
 "default_value_change","call",both((["qiskit.transpiler.passes.SolovayKitaev","qiskit.transpiler.passes.synthesis.SolovayKitaev","qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev"],"__init__")),
 "Pass recursion_degree=3 to keep the old precision; legacy .npy files can still be loaded but new files are written in the new format (release note sk-rust).",
 [N+"2.1/sk-rust-cfd5b85115e7e858.yaml","git show 1.1.2/2.3.1:qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],
 flt={"omits":[{"name":"recursion_degree","position":0}]})
add("BitArray.slice_bits, slice_shots and __getitem__ now raise IndexError instead of ValueError for out-of-range indices (1.3/2.0).",
 None,"call",both((["qiskit.primitives.BitArray","qiskit.primitives.containers.BitArray","qiskit.primitives.containers.bit_array.BitArray"],"slice_bits"),(["qiskit.primitives.BitArray","qiskit.primitives.containers.BitArray","qiskit.primitives.containers.bit_array.BitArray"],"slice_shots")),
 "Catch IndexError instead of ValueError.",
 [N+"1.2/fix-bitarray-slice-bits-shots-c9cb7e5d907722f5.yaml"],
 "BitArray.__getitem__ (subscript) is not locatable with call patterns; exception handling sites must be checked manually.")
add("QuantumVolume generates different circuits for the same seed since 1.3 (new internal RNG; Rust implementation). Callers relying on reproducibility with a fixed seed get different circuits; QuantumVolume itself is deprecated in 2.2 (use quantum_volume()).",
 None,"call",both((["qiskit.circuit.library.QuantumVolume","qiskit.circuit.library.quantum_volume.QuantumVolume"],"__init__")),
 "Regenerate with the old release and export via qpy.dump if the exact circuit is required (release note); long-term use quantum_volume() function.",
 [N+"1.3/add-qv-function-a8990e248d5e7e1a.yaml",N+"2.2/deprecate-circuit-libraries-d39877bc0e962f05.yaml"],
 "Whether a call is seeded is not decided by a filter; the actual diff of the generation code was not re-verified beyond the release note.")
add("Environment requirements changed: minimum Python is 3.10 (1.1.2 allowed 3.8), 32-bit platforms (Linux i686, 32-bit Windows) are unsupported, and sympy, symengine and python-dateutil are no longer installed as dependencies of qiskit (sympy now needed for ParameterExpression.sympify, array_to_latex, Operator.draw, TemplateOptimization; symengine only to load QPY v10-12). pyproject.toml at 2.3.1: requires-python >=3.10.",
 None,"environment",None,
 "Run on Python >=3.10 64-bit; add sympy/symengine/python-dateutil to the client's own requirements if it imports them directly.",
 [N+"2.3/drop-python3.9-6aedf82b4aa9ad54.yaml",N+"2.1/no-sympy-19687d5ca814042c.yaml",N+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml","pyproject.toml@2.3.1:13"])
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
