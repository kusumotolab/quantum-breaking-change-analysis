import json
bcs=[]
RN='releasenotes/notes/'
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def M(classes,member,unc=False): return [T(c,member,unc) for c in classes]
def F(*f): return [T(x) for x in f]
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
INST=["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.Gate","qiskit.circuit.gate.Gate"]
DAGC=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
TGT=["qiskit.transpiler.Target","qiskit.transpiler.target.Target"]
BV2=["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"]
TRANSPILE=["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"]
GPM=["qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]
def add(desc,ref,bt,typ,targets=None,adapt="",req=False,reqinfo="",filters=None,module=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if module: co["moduleName"]=module
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bt,"Changed_object":co,"Adaptation_method":adapt,"RequireInfo":reqinfo,"RequireInfoFlag":req})

# 0 pulse
add("Qiskit 2.0 removed Qiskit Pulse completely (deprecated in 1.3): the whole qiskit.pulse package and pulse drawing (qiskit.visualization.pulse_drawer, pulse_drawer_v2; qiskit.visualization.pulse_v2). Confirmed: qiskit/pulse and qiskit/visualization/pulse_v2 exist at 1.1.2 and are absent at 2.3.1; `pulse_drawer` is no longer bound in qiskit/visualization/__init__.py.",
 [RN+"2.0/remove-pulse-eb43f66499092489.yaml",RN+"1.3/deprecate-pulse-package-07a621be1db7fa30.yaml"],None,"reference",
 F("qiskit.pulse","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_drawer_v2"),
 "No replacement exists in Qiskit; the release note says Pulse users must stay on Qiskit < 2.0 (the planned move to Qiskit Dynamics is on hold).",True,"No official migration: the fix depends on how the client used pulse (stay on qiskit<2.0 or drop the pulse code).")
# 1 assemble/qobj
add("Qiskit 2.0 removed assemble() and the assembler/qobj machinery (deprecated in 1.2): qiskit.assemble, qiskit.compiler.assemble, the qiskit.assembler package (assemble_circuits, assemble_schedules, disassemble, RunConfig), the qiskit.qobj package (Qobj and related classes) and Instruction.assemble. Confirmed: qiskit/assembler, qiskit/qobj, qiskit/compiler/assembler.py exist at 1.1.2 and are absent at 2.3.1; qiskit/__init__.py and qiskit/compiler/__init__.py no longer bind `assemble`.",
 [RN+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml",RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",RN+"1.2/deprecate_assemble-67486b4d0a8d4f96.yaml"],None,"reference",
 F("qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler","qiskit.qobj")+M(INST,"assemble"),
 "Pass circuits directly to transpile()/primitives or backend.run(); use QPY or OpenQASM for remote interaction; bind parameters with QuantumCircuit.assign_parameters (from the 1.2 deprecation note).",True,"No Before->After code in the sources; the fix depends on the client's use of Qobj.")
# 2 schedule/sequence/scheduler
add("Qiskit 2.0 removed the pulse scheduling entry points: qiskit.schedule, qiskit.sequence, qiskit.compiler.schedule/sequence (modules scheduler.py, sequencer.py) and the qiskit.scheduler package (ScheduleConfig, schedule_circuit, as_soon_as_possible, as_late_as_possible). Confirmed absent at 2.3.1 and `schedule`/`sequence` no longer bound in qiskit/__init__.py.",
 [RN+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml",RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],None,"reference",
 F("qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.scheduler"),
 "No replacement is proposed upstream.",True,"Upstream states there is no proposed alternative.")
# 3 BackendV1
add("Qiskit 2.0 removed the BackendV1 model (deprecated 1.2): qiskit.providers.BackendV1, all of qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, Qobj-related models, ...), BackendV2Converter, convert_to_target, qiskit.providers.backend_compat, and the exceptions BackendPropertyError/BackendConfigurationError. Consequently transpile/generate_preset_pass_manager/BackendSamplerV2/BackendEstimatorV2/plot_gate_map/plot_error_map/plot_circuit_layout no longer accept BackendV1 backends. Confirmed: names bound at 1.1.2 in qiskit/providers/__init__.py are gone at 2.3.1; qiskit/providers/models and backend_compat.py are removed.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",RN+"1.2/backendv1-d0d0642ed38fed3c.yaml",RN+"1.4 (prepare-1.4.0 note, git tag 1.4.0)"],"class_removal","reference",
 F("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.models","qiskit.providers.BackendV2Converter","qiskit.providers.backend_compat","qiskit.providers.convert_to_target","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError"),
 "Port the backend to BackendV2 (migration guide https://quantum.cloud.ibm.com/docs/migration-guides/qiskit-backendv1-to-v2) or build a Target directly; for BasicSimulator-style config access use backend.name, backend.num_qubits, backend.target.operation_names, backend.target.build_coupling_map().",True,"The sources give a guide link and an attribute mapping but no mechanical Before->After for subclasses of BackendV1; the fix depends on the client's backend.")
# 4 Provider
add("Qiskit 2.0 removed the abstract base classes Provider and ProviderV1 (deprecated 1.1.0). Confirmed: qiskit/providers/provider.py exists at 1.1.2, is absent at 2.3.1, and qiskit.providers no longer binds the names.",
 [RN+"2.0/remove_provider_abc-87b611c223311a40.yaml"],"class_removal","reference",
 F("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Remove ProviderV1/Provider from the class bases and implement get_backend yourself: `def get_backend(self, name=None, **kwargs): backends = self.backends(name, **kwargs); if len(backends) > 1: raise QiskitBackendNotFoundError(...); if not backends: raise QiskitBackendNotFoundError(...); return backends[0]` (from the release note).")
# 5 fake v1
add("Qiskit 2.0 removed all BackendV1-based fake backends from qiskit.providers.fake_provider: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (and the backends_v1 package). Confirmed: names are bound in qiskit/providers/fake_provider/__init__.py at 1.1.2 and not at 2.3.1.",
 [RN+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml"],"class_removal","reference",
 [T("qiskit.providers.fake_provider."+n) for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1"]]+F("qiskit.providers.fake_provider.backends_v1","qiskit.providers.fake_provider.fake_backend","qiskit.providers.fake_provider.fake_pulse_backend","qiskit.providers.fake_provider.fake_qasm_backend","qiskit.providers.fake_provider.fake_1q","qiskit.providers.fake_provider.fake_openpulse_2q","qiskit.providers.fake_provider.fake_openpulse_3q"),
 "Use GenericBackendV2 (qiskit.providers.fake_provider.GenericBackendV2, exists at 2.3.1), e.g. GenericBackendV2(num_qubits=5); it builds a custom simulated BackendV2, not the exact device data of the removed fakes.",True,"The note names GenericBackendV2 as the replacement for tests but it is not a drop-in (generated, not real device properties).")
# 6 primitives V1
add("Qiskit 2.0 removed the primitives V1 implementations and unversioned aliases (deprecated 1.2): Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator (alias of BaseEstimatorV1), BaseSampler (alias of BaseSamplerV1). BaseEstimatorV1/BaseSamplerV1 are kept. Confirmed: modules estimator.py, sampler.py, backend_estimator.py, backend_sampler.py are gone at 2.3.1 and qiskit.primitives no longer binds the names. Result shape differs: V2 primitives take PUBs and return PrimitiveResult/DataBin objects.",
 [RN+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml",RN+"1.2/deprecate-primitives-v1.yaml"],"class_removal","reference",
 F("qiskit.primitives.Estimator","qiskit.primitives.Sampler","qiskit.primitives.BackendEstimator","qiskit.primitives.BackendSampler","qiskit.primitives.BaseEstimator","qiskit.primitives.BaseSampler","qiskit.primitives.estimator","qiskit.primitives.sampler","qiskit.primitives.backend_estimator","qiskit.primitives.backend_sampler","qiskit.primitives.base.BaseEstimator","qiskit.primitives.base.BaseSampler","qiskit.primitives.base.base_estimator.BaseEstimator","qiskit.primitives.base.base_sampler.BaseSampler"),
 "Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2 (all exist at 2.3.1); BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 only if the client implements V2; the call interface changes to run([(circuit, observables, params)]) / run([(circuit, params)]).",True,"Replacement classes are named by the note, but the call/result API is different; the note gives no call-site Before->After.")
# 7 primitive utils
add("Qiskit 2.0 removed the primitives V1 utility functions init_circuit, init_observable and final_measurement_mapping from qiskit.primitives.utils. Confirmed: defined at 1.1.2 in qiskit/primitives/utils.py, not defined at 2.3.1.",
 [RN+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],"method_removal","reference",
 F("qiskit.primitives.utils.init_circuit","qiskit.primitives.utils.init_observable","qiskit.primitives.utils.final_measurement_mapping"),
 "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping (from the note).")
# 8 Shaped
add("qiskit.primitives.Shaped and qiskit.primitives.containers.Shaped are no longer re-exported. Found by diffing the package __init__ bindings between the tags (no release note); the Protocol still exists at 2.3.1 in qiskit/primitives/containers/shape.py.",
 ["git diff 1.1.2 2.3.1 -- qiskit/primitives/__init__.py qiskit/primitives/containers/__init__.py","qiskit/primitives/containers/shape.py @ 2.3.1"],"alias_removal","import",
 F("qiskit.primitives.Shaped","qiskit.primitives.containers.Shaped"),
 "Before: `from qiskit.primitives import Shaped` -> After: `from qiskit.primitives.containers.shape import Shaped`.")
# 9 c_if
add("Qiskit 2.0 removed Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if (deprecated 1.3). Confirmed: Instruction.c_if (qiskit/circuit/instruction.py) and InstructionSet.c_if (qiskit/circuit/instructionset.py) exist at 1.1.2 and are gone at 2.3.1. The BasicSimulator can no longer simulate classical control flow expressed with c_if/condition.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",RN+"1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml"],"method_removal","call",
 M(INST,"c_if",True)+M(INST,"condition_bits")+M(["qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"],"c_if",True),
 "Before: `qc.x(0).c_if(0, 1)` -> After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)` (IfElseOp via QuantumCircuit.if_test).")
# 10 condition attr
add("Qiskit 2.0 removed the Instruction.condition attribute (and the `condition` data model, deprecated 1.3). Confirmed: `def condition` property exists in qiskit/circuit/instruction.py at 1.1.2 and not at 2.3.1.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"field_removal","reference",
 M(INST,"condition",True),
 "Use IfElseOp (QuantumCircuit.if_test) to express a classical condition instead of reading/writing Instruction.condition.")
# 11 duration/unit
add("Qiskit 2.0 removed Instruction.duration and Instruction.unit, including the `duration`/`unit` constructor arguments of Instruction and subclasses (deprecated 1.3). Confirmed: properties exist at 1.1.2 in qiskit/circuit/instruction.py, absent at 2.3.1. QuantumCircuit.duration/unit still exist at 2.3.1 (deprecated, scheduled for 3.0) and are not part of this BC.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",RN+"1.3/deprecate-unit-duration-48b76c957bac5691.yaml",RN+"2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml"],"field_removal","reference",
 M(INST,"duration",True)+M(INST,"unit",True),
 "Mutate InstructionProperties.duration in the Target (seconds) instead of attaching durations to instructions.",True,"Constructor-argument uses (Instruction(..., duration=, unit=)) are not located by a member pattern.")
# 12 ConvertConditionsToIfOps
add("Qiskit 2.0 removed the transpiler pass ConvertConditionsToIfOps (deprecated 1.3) because Instruction.condition no longer exists. Confirmed absent at 2.3.1.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"class_removal","reference",
 F("qiskit.transpiler.passes.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.convert_conditions_to_if_ops"),
 "Use IfElseOp directly to condition operations.")
# 13 QC internal helpers
add("Qiskit 2.0 removed the undocumented-public QuantumCircuit helpers cast, cls_instances, cls_prefix, cbit_argument_conversion and qbit_argument_conversion (deprecated 1.2). Confirmed: defined at 1.1.2, not defined at 2.3.1 (the unrelated qiskit.circuit.classical.expr.cast function remains).",
 [RN+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml",RN+"1.2/deprecate-circuit-internal-helpers-ee65fbac455de47c.yaml"],"method_removal","reference",
 M(QC,"cls_instances")+M(QC,"cls_prefix")+M(QC,"cbit_argument_conversion")+M(QC,"qbit_argument_conversion")+M(QC,"cast"),
 "No replacement is provided upstream.",True,"Upstream says no replacement; fix depends on client use.")
# 14 calibrations
add("Qiskit 2.0 removed circuit calibrations (part of Pulse removal): QuantumCircuit.calibrations, QuantumCircuit.add_calibration, QuantumCircuit.has_calibration_for, DAGCircuit.calibrations/has_calibration_for and DAGDependency.calibrations. Confirmed: defined at 1.1.2, absent at 2.3.1.",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"1.3/deprecate-pulse-package-07a621be1db7fa30.yaml"],None,"reference",
 M(QC,"calibrations")+M(QC,"add_calibration")+M(QC,"has_calibration_for")+M(DAGC,"calibrations")+M(DAGC,"has_calibration_for")+M(["qiskit.dagcircuit.DAGDependency","qiskit.dagcircuit.dagdependency.DAGDependency"],"calibrations"),
 "No replacement; pulse-gate calibrations are no longer supported.",True,"No official migration.")
# 15 Target pulse
add("Qiskit 2.0 removed Target calibration support: Target.calibration, has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map and the `calibration` argument/attribute of InstructionProperties. Confirmed against qiskit/transpiler/target.py at both tags (InstructionProperties.__init__(duration, error, calibration) -> (duration, error)).",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],None,"reference",
 M(TGT,"has_calibration")+M(TGT,"get_calibration")+M(TGT,"instruction_schedule_map")+M(TGT,"update_from_instruction_schedule_map")+M(TGT,"calibration")+M(["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],"calibration"),
 "No replacement; drop the calibration data.",True,"No official migration. Passing calibration= to the InstructionProperties constructor is covered by BC on InstructionProperties.")
# 16 InstructionProperties ctor
add("InstructionProperties.__init__ lost the `calibration` parameter (Pulse removal, Qiskit 2.0). Signature at 1.1.2: (duration=None, error=None, calibration=None); at 2.3.1: (duration=None, error=None).",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml","qiskit/transpiler/target.py"],"optional_param_removal","call",
 M(["qiskit.transpiler.InstructionProperties","qiskit.transpiler.target.InstructionProperties"],"__init__"),
 "Drop the `calibration=` argument.")
# 17 BackendV2 pulse
add("Qiskit 2.0 removed pulse methods of BackendV2: instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel (also removed from GenericBackendV2) and the GenericBackendV2 `calibrate_instructions` argument. Confirmed in source: GenericBackendV2.__init__ at 1.1.2 has calibrate_instructions, at 2.3.1 it does not.",
 [RN+"2.0/remove-pulse-eb43f66499092489.yaml",RN+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],"method_removal","reference",
 M(BV2,"instruction_schedule_map")+M(BV2,"drive_channel")+M(BV2,"measure_channel")+M(BV2,"acquire_channel")+M(BV2,"control_channel")+M(["qiskit.providers.fake_provider.GenericBackendV2","qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],"__init__"),
 "No replacement (Pulse removed).",True,"No official migration.")
# 18 transpile removed args
add("transpile() and generate_preset_pass_manager() lost the arguments inst_map, backend_properties, instruction_durations and timing_constraints (removed in Qiskit 2.0 after deprecation in 1.3/pulse removal). Confirmed from signatures: transpile at 1.1.2 has inst_map, backend_properties, instruction_durations, timing_constraints; at 2.3.1 it does not; generate_preset_pass_manager likewise. Custom gates via basis_gates now raise ValueError. A UserWarning is raised when coupling_map/basis_gates are given together with a backend.",
 [RN+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"1.3/fixes_13306-f9883a733491a72f.yaml",RN+"1.3/deprecate-custom-basis-gates-transpile-e4b5893377f23acb.yaml"],"optional_param_removal","call",
 F(*(TRANSPILE+GPM)),
 "Before: transpile(qc, instruction_durations=d, timing_constraints=t) -> After: target = Target.from_configuration(basis_gates=..., num_qubits=..., instruction_durations=d, timing_constraints=t); transpile(qc, target=target). Custom basis gates: Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, custom_name_mapping={'my_x': XGate()}). inst_map/backend_properties: no replacement; add properties to a Target via Target.add_instruction.")
# 19 transpile default opt level
add("The default optimization_level of transpile() changed from 1 to 2 (Qiskit 1.2), and implicit trivial layout is no longer produced. Confirmed: qiskit/compiler/transpiler.py reads `config.get('transpile_optimization_level', 1)` at 1.1.2 and `..., 2)` at 2.3.1. optimization_level is the 17th parameter (index 16) in the 1.1.2 signature.",
 [RN+"1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml","qiskit/compiler/transpiler.py"],"default_value_change","call",
 F(*TRANSPILE),
 "Pass optimization_level=1 explicitly to keep the old behaviour; for trivial layouts use layout_method='trivial' or initial_layout.",
 filters={"omits":[{"name":"optimization_level","position":16}]})
# 20 transpile routing
add("The built-in routing plugin 'stochastic' (StochasticSwap) was removed in Qiskit 2.0 and the default routing for optimization_level=0 changed from StochasticSwap to SabreSwap (1.2); the default routing_method is now 'default' (alias of 'sabre'). A transpile()/generate_preset_pass_manager() call passing routing_method='stochastic' fails. Confirmed: stochastic_swap.py is absent at 2.3.1.",
 [RN+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",RN+"1.2/sabre_level0-1524f01965257f3f.yaml",RN+"2.0/default-routing-e63e1bf5a1a78891.yaml"],None,"call",
 F(*(TRANSPILE+GPM)),
 "Before: routing_method='stochastic' -> After: routing_method='sabre'.",
 filters={"keywords":["routing_method"]})
# 21 Target.from_configuration / PassManagerConfig
add("Target.from_configuration lost inst_map and backend_properties, and PassManagerConfig.__init__ lost inst_map and backend_properties (Qiskit 2.0). Confirmed from signatures at both tags.",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 M(TGT,"from_configuration")+M(["qiskit.transpiler.PassManagerConfig","qiskit.transpiler.passmanager_config.PassManagerConfig"],"__init__"),
 "Drop inst_map/backend_properties; communicate per-instruction durations/errors through a Target (Target.add_instruction) and pass it via `target`.")
# 22 common helpers
add("generate_routing_passmanager lost backend_properties; generate_translation_passmanager lost backend_properties; generate_scheduling lost its inst_map parameter (Qiskit 2.0). Confirmed from signatures (generate_routing_passmanager and generate_scheduling checked at both tags).",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal","call",
 F("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_scheduling"),
 "Remove the backend_properties/inst_map argument; a target is already a required argument.")
# 23 routing seed default
add("The default of generate_routing_passmanager's seed_transpiler changed from None to -1 (Qiskit 2.0). Confirmed from signatures. seed_transpiler is index 5 in the 1.1.2 signature.",
 [RN+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml"],"default_value_change","call",
 F("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
 "Pass seed_transpiler=None to keep the previous behaviour.",
 filters={"omits":[{"name":"seed_transpiler","position":5}]})
# 24 pass args
add("Transpiler passes dropped BackendProperties-based arguments (Qiskit 2.0, deprecated 1.4): DenseLayout.backend_prop, VF2Layout.properties, VF2PostLayout.properties and coupling_map, UnitarySynthesis.backend_props. Confirmed from signatures at both tags; note that VF2PostLayout's positional order changed (target, seed, ...) as coupling_map/properties were removed.",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml","git tag 1.4.0: releasenotes/notes/1.4/prepare-1.4.0-aee22d10333374c8.yaml"],"optional_param_removal","call",
 M(["qiskit.transpiler.passes.DenseLayout","qiskit.transpiler.passes.layout.DenseLayout","qiskit.transpiler.passes.layout.dense_layout.DenseLayout"],"__init__")+M(["qiskit.transpiler.passes.VF2Layout","qiskit.transpiler.passes.layout.VF2Layout","qiskit.transpiler.passes.layout.vf2_layout.VF2Layout"],"__init__")+M(["qiskit.transpiler.passes.VF2PostLayout","qiskit.transpiler.passes.layout.VF2PostLayout","qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout"],"__init__")+M(["qiskit.transpiler.passes.UnitarySynthesis","qiskit.transpiler.passes.synthesis.UnitarySynthesis","qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis"],"__init__"),
 "Supply the hardware data through `target=` (a Target built with Target.add_instruction) instead of backend_prop/properties/backend_props/coupling_map.")
# 25 target_to_backend_properties
add("target_to_backend_properties was removed (Qiskit 2.0): qiskit.transpiler.target.target_to_backend_properties and its re-export in qiskit.transpiler.preset_passmanagers. Confirmed: defined at 1.1.2 in qiskit/transpiler/target.py, no definition at 2.3.1 (the release note calls it a Target method).",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"method_removal","reference",
 F("qiskit.transpiler.target.target_to_backend_properties","qiskit.transpiler.preset_passmanagers.target_to_backend_properties")+M(TGT,"target_to_backend_properties"),
 "No replacement (BackendProperties was removed); read durations/errors from the Target directly.",True,"No official migration.")
# 26 scheduling passes
add("Qiskit 2.0 removed the legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures. Confirmed absent at 2.3.1 and not re-exported from qiskit.transpiler.passes. The replacements ALAPScheduleAnalysis, ASAPScheduleAnalysis, PadDynamicalDecoupling, ConstrainedReschedule exist at 2.3.1.",
 [RN+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"class_removal","reference",
 F(*[p+n for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures"] for p in ["qiskit.transpiler.passes.","qiskit.transpiler.passes.scheduling."]])+F("qiskit.transpiler.passes.scheduling.asap","qiskit.transpiler.passes.scheduling.alap","qiskit.transpiler.passes.scheduling.dynamical_decoupling","qiskit.transpiler.passes.scheduling.alignments.align_measures"),
 "ASAPSchedule -> ASAPScheduleAnalysis, ALAPSchedule -> ALAPScheduleAnalysis, DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule (mapping from the release note).",True,"The note gives a name mapping only; the analysis passes are not shown as drop-ins (padding is a separate pass) and no Before->After was verified.")
# 27 Pad passes need target
add("PadDelay and PadDynamicalDecoupling (BasePadding) now need a `target` or `durations` argument, because Instruction.duration was removed (Qiskit 2.0). Source: BasePadding.__init__ gained `durations` and at 2.3.1 durations come only from target/durations (base_padding.py). Without them no duration can be determined.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/transpiler/passes/scheduling/padding/base_padding.py @ 2.3.1"],None,"call",
 M(["qiskit.transpiler.passes.PadDelay","qiskit.transpiler.passes.scheduling.PadDelay","qiskit.transpiler.passes.scheduling.padding.PadDelay"],"__init__")+M(["qiskit.transpiler.passes.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling"],"__init__"),
 "Before: PadDelay() -> After: PadDelay(target=backend.target) (or durations=InstructionDurations(...)).")
# 28 timeline drawer
add("The timeline drawer now requires `target`: draw() in qiskit/visualization/timeline/interface.py raises VisualizationError when target is None (new parameter at 2.3.1, absent at 1.1.2).",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/visualization/timeline/interface.py @ 2.3.1"],"required_param_addition","call",
 F("qiskit.visualization.timeline_drawer","qiskit.visualization.timeline.draw","qiskit.visualization.timeline.interface.draw"),
 "Before: timeline_drawer(circ) -> After: timeline_drawer(circ, target=backend.target).")
# 29 StochasticSwap
add("StochasticSwap was removed (deprecated 1.3). Confirmed: stochastic_swap.py exists at 1.1.2 and is absent at 2.3.1.",
 [RN+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",RN+"1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml"],"class_removal","reference",
 F("qiskit.transpiler.passes.StochasticSwap","qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap"),
 "Before: PassManager(StochasticSwap(coupling, 20, 13)) -> After: PassManager(SabreSwap(backend.target, 'basic')).")
# 30 pulse passes
add("Qiskit 2.0 removed the pulse/calibration transpiler passes PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and the rzx_templates function. Confirmed absent at 2.3.1.",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml","git tag 1.4.0: releasenotes/notes/1.4/prepare-1.4.0-aee22d10333374c8.yaml"],"class_removal","reference",
 F(*["qiskit.transpiler.passes."+n for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates"]])+F("qiskit.transpiler.passes.calibration","qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition","qiskit.transpiler.passes.optimization.NormalizeRXAngle","qiskit.transpiler.passes.scheduling.ValidatePulseGates"),
 "No replacement (Pulse removed).",True,"No official migration.")
# 31 CXCancellation
add("The CXCancellation pass was removed (Qiskit 2.0). Confirmed absent at 2.3.1; InverseCancellation exists.",
 [RN+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"],"class_removal","reference",
 F("qiskit.transpiler.passes.CXCancellation","qiskit.transpiler.CXCancellation","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.optimization.cx_cancellation"),
 "Before: CXCancellation() -> After: InverseCancellation([CXGate()]).")
# 32 mitigation
add("qiskit.result.mitigation was removed (deprecated 1.3): LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utils. Confirmed: package absent at 2.3.1 and names unbound in qiskit/result/__init__.py.",
 [RN+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"],None,"reference",
 F("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
 "No alternative in Qiskit; upstream points to the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).",True,"No in-Qiskit alternative.")
# 33 classical function
add("qiskit.circuit.classicalfunction (ClassicalFunction, classical_function, BooleanExpression there) was removed (deprecated 1.4). Confirmed: package absent at 2.3.1. BooleanExpression now lives at qiskit.synthesis.boolean.boolean_expression and BitFlipOracleGate/PhaseOracleGate exist.",
 [RN+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],None,"reference",
 F("qiskit.circuit.classicalfunction"),
 "Use PhaseOracleGate / BitFlipOracleGate to build circuits from boolean expressions (from the release note).",True,"The note gives class names only, no Before->After; semantics (not drop-in) differ.")
# 34 PhaseOracle
add("PhaseOracle.__init__ lost the `synthesizer` argument and `expression` must now be a string (Qiskit 2.0). Signature (expression, synthesizer=None, var_order=None) -> (expression, var_order=None). PhaseOracle was further deprecated in 2.2 in favour of PhaseOracleGate.",
 [RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml",RN+"2.2/deprecate-circuit-libraries-d39877bc0e962f05.yaml"],"optional_param_removal","call",
 M(["qiskit.circuit.library.PhaseOracle","qiskit.circuit.library.phase_oracle.PhaseOracle"],"__init__"),
 "Drop `synthesizer`; pass the expression as a string, e.g. PhaseOracle('(x0 & x1 | ~x2) & x4').")
# 35 add_control
add("The internal module qiskit.circuit.add_control (function add_control) was removed in Qiskit 2.0; at 2.3.1 only a private qiskit/circuit/_add_control.py remains.",
 [RN+"2.0/private-add_control-2367872c0f7136c4.yaml"],"method_removal","reference",
 F("qiskit.circuit.add_control"),
 "Before: add_control(SomeGate(...), ...) -> After: SomeGate(...).control(...) (Gate.control).")
# 36 deprecate_function/arguments
add("qiskit.utils.deprecate_function and deprecate_arguments (deprecated since 0.24) were removed in Qiskit 2.0. Confirmed: no longer bound in qiskit/utils/__init__.py.",
 [RN+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],"method_removal","reference",
 F("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "deprecate_function -> deprecate_func; deprecate_arguments -> deprecate_arg (both exist in qiskit/utils/deprecation.py at 2.3.1).")
# 37 DAGNode sort_key
add("The DAGNode.sort_key attribute of DAGOpNode/DAGInNode/DAGOutNode was removed in Qiskit 2.0 (deprecated 1.4). Confirmed: attribute set in qiskit/dagcircuit/dagnode.py at 1.1.2; at 2.3.1 DAG nodes are Rust objects with no sort_key. Unrelated DAGDepNode.sort_key remains.",
 [RN+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml"],"field_removal","reference",
 M(["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode"],"sort_key",True),
 "Rebuild the key: `str(node.wire)` for in/out nodes, else `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))`.")
# 38 DAGNode dag arg
add("The unused `dag` argument of the DAGNode subclass constructors (DAGOpNode) was removed in Qiskit 2.0 (deprecated 1.4). Source evidence: DAGOpNode.__init__ in qiskit/dagcircuit/dagnode.py at 1.1.2 accepts `dag`; the 2.3.1 classes come from Rust and the release note states removal. Rust signature not re-read here.",
 [RN+"2.0/removal_13022-13f237b337e3d5fb.yaml"],"optional_param_removal","call",
 M(["qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode","qiskit.dagcircuit.DAGNode"],"__init__"),
 "Drop the `dag=` argument.",True,"Rust constructor signature at 2.3.1 was not independently confirmed beyond the release note.")
# 39 Result
add("Result.__init__ (qiskit.result.Result) now takes only keyword arguments and the required `qobj_id` parameter was removed (Qiskit 2.0). Signature at 1.1.2: (backend_name, backend_version, qobj_id, job_id, success, results, ...); at 2.3.1: (*, backend_name=None, backend_version=None, job_id=None, success=None, results=None, ...).",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","qiskit/result/result.py"],"required_param_removal","call",
 M(["qiskit.result.Result","qiskit.result.result.Result"],"__init__"),
 "Before: Result('name', 'v1', 'qid', 'job', True, results) -> After: Result(backend_name='name', backend_version='v1', job_id='job', success=True, results=results); qobj_id may still be passed as a generic kwarg (lands in metadata).")
# 40 MeasLevel
add("MeasLevel and MeasReturnType moved from qiskit.qobj.utils (module removed) to qiskit.result (Qiskit 2.0). Confirmed: qiskit/result/__init__.py imports them from .models at 2.3.1.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"alias_removal","reference",
 F("qiskit.qobj.utils.MeasLevel","qiskit.qobj.utils.MeasReturnType"),
 "Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> After: `from qiskit.result import MeasLevel, MeasReturnType`.")
# 41 BasicSimulator
add("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed (Qiskit 2.0, deprecated 1.3/1.4). Confirmed: defined at 1.1.2, absent at 2.3.1.",
 [RN+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",RN+"1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml"],"method_removal","reference",
 M(["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],"configuration")+M(["qiskit.providers.basic_provider.BasicSimulator","qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],"run_experiment"),
 "backend.configuration().n_qubits -> backend.num_qubits; .backend_name -> backend.name; .basis_gates -> backend.target.operation_names; .coupling_map -> backend.target.build_coupling_map(). run_experiment -> BasicSimulator.run(circuit).")
# 42 idle_wires QC.draw
add("The circuit drawers' idle_wires default changed from True to 'auto' (None in the signature), which hides idle wires when the circuit has a layout (Qiskit 2.0). Confirmed: QuantumCircuit.draw idle_wires=True at 1.1.2, None at 2.3.1. idle_wires is index 9 of QuantumCircuit.draw in the 1.1.2 signature.",
 [RN+"2.0/closes_12361-d3ea2c442a4a74a7.yaml","qiskit/circuit/quantumcircuit.py"],"default_value_change","call",
 M(QC,"draw"),
 "Pass idle_wires=True explicitly to keep showing all wires of a laid-out circuit.",
 filters={"omits":[{"name":"idle_wires","position":9}]})
add("The idle_wires default of circuit_drawer changed from True to 'auto' (None in the signature) (Qiskit 2.0). Confirmed from qiskit/visualization/circuit/circuit_visualization.py at both tags. idle_wires is index 10 in the 1.1.2 signature.",
 [RN+"2.0/closes_12361-d3ea2c442a4a74a7.yaml","qiskit/visualization/circuit/circuit_visualization.py"],"default_value_change","call",
 F("qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),
 "Pass idle_wires=True explicitly to keep showing all wires of a laid-out circuit.",
 filters={"omits":[{"name":"idle_wires","position":10}]})
# 44 measure_active
add("QuantumCircuit.measure_active now names its classical register 'meas' instead of 'measure' (Qiskit 2.0). Confirmed: `_create_creg(..., \"measure\")` at 1.1.2 vs `\"meas\"` at 2.3.1.",
 [RN+"2.0/closes_12345-2356fd2d919e3f4a.yaml","qiskit/circuit/quantumcircuit.py"],None,"call",
 M(QC,"measure_active",True),
 "Code reading counts/registers by the name 'measure' must use 'meas'.")
# 45 qs_decomposition
add("qs_decomposition's defaults opt_a1/opt_a2 changed from True to None (auto-select) in Qiskit 2.2. Confirmed from the signature at both tags.",
 [RN+"2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml","qiskit/synthesis/unitary/qsd.py"],"default_value_change","call",
 F("qiskit.synthesis.qs_decomposition","qiskit.synthesis.unitary.qsd.qs_decomposition"),
 "Pass opt_a1=True, opt_a2=True explicitly to keep the previous behaviour.")
# 46 control annotated
add("Gate.control / QuantumCircuit.control: the default of `annotated` changed from False to None (signature at 1.1.2: annotated=False; at 2.3.1: annotated=None), and Gate.control (and MCX-family and many standard-gate overrides) no longer return an AnnotatedOperation when annotated=True and a native controlled-gate class exists (Qiskit 2.2/2.3). Return types of control(..., annotated=True) can differ.",
 [RN+"1.2/annotated-params-116288d5628f7ee8.yaml",RN+"2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml",RN+"2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml",RN+"2.3/deprecate-control-annotated-none-223bda4f23ce74e9.yaml"],"default_value_change","call",
 M(INST,"control")+M(QC,"control"),
 "Pass annotated=False explicitly to keep an explicit controlled gate; code relying on AnnotatedOperation being returned with annotated=True must be adjusted.",True,"Per-gate return types were not enumerated; the exact set of gates affected is in the 2.3 note.")
# 47 SolovayKitaev
add("SolovayKitaev defaults changed (Qiskit 2.1): recursion_degree 3 -> 5 and new depth=12 (note: 'depth=12 and reps=5'); basic approximations are now serialised in a Rust/bincode format instead of .npy (legacy loading kept, deprecated 2.3). Confirmed from the signature of SolovayKitaev.__init__ at both tags.",
 [RN+"2.1/sk-rust-cfd5b85115e7e858.yaml",RN+"2.3/deprecate-sk-legacy-format-7e2770aa302ce6d3.yaml","qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],"default_value_change","call",
 M(["qiskit.transpiler.passes.SolovayKitaev","qiskit.transpiler.passes.synthesis.SolovayKitaev","qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev"],"__init__"),
 "Pass recursion_degree=3 explicitly to keep the old setting (the depth default is new).",
 filters={"omits":[{"name":"recursion_degree","position":0}]})
# 48 atomic_evolution
add("The `atomic_evolution` callable of ProductFormula (and LieTrotter, SuzukiTrotter, QDrift) has a new signature: it now takes (circuit, pauli, time) and appends in place, instead of (pauli, time) -> QuantumCircuit (new in 1.2/1.3, old form deprecated 1.4, removed 2.0). Also LieTrotter/SuzukiTrotter no longer wrap individual Pauli evolutions in gates (wrap=False default). Confirmed: ProductFormula.__init__ gained wrap, preserve_order at 2.3.1.",
 [RN+"1.3/product-formula-improvements-1bc40650151cf107.yaml",RN+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml","git tag 1.4.0: releasenotes/notes/1.4/prepare-1.4.0-aee22d10333374c8.yaml"],None,"call",
 M(["qiskit.synthesis.ProductFormula","qiskit.synthesis.evolution.ProductFormula","qiskit.synthesis.evolution.product_formula.ProductFormula"],"__init__")+M(["qiskit.synthesis.LieTrotter","qiskit.synthesis.evolution.LieTrotter","qiskit.synthesis.evolution.lie_trotter.LieTrotter"],"__init__")+M(["qiskit.synthesis.SuzukiTrotter","qiskit.synthesis.evolution.SuzukiTrotter","qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter"],"__init__")+M(["qiskit.synthesis.QDrift","qiskit.synthesis.evolution.QDrift","qiskit.synthesis.evolution.qdrift.QDrift"],"__init__"),
 "Migrate the callable from Callable[[Pauli | SparsePauliOp, float], QuantumCircuit] to Callable[[QuantumCircuit, Pauli | SparsePauliOp, float], None]; add wrap=True to keep the gate-wrapped decomposition level.")
# 49 transpile qubits_initially_zero
add("transpile()/generate_preset_pass_manager now assume qubits start in |0> (new parameter qubits_initially_zero=True, Qiskit 1.3). Confirmed from signatures: parameter absent at 1.1.2, present at 2.3.1.",
 [RN+"1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml"],"optional_param_addition","call",
 F(*(TRANSPILE+GPM)),
 "Pass qubits_initially_zero=False to avoid the assumption.",
 filters={"omits":[{"name":"qubits_initially_zero","position":None}]})
# 50 mcrx
add("The standalone functions mcrx, mcry, mcrz in qiskit.circuit.library.standard_gates (module multi_control_rotation_gates) were removed; only the QuantumCircuit methods remain. Undocumented in release notes; found by diffing package bindings (qiskit/circuit/library/standard_gates/__init__.py) and confirmed that the module is absent at 2.3.1. QuantumCircuit.mcrx(theta, q_controls, q_target, use_basis_gates=False) exists at 2.3.1 with the same parameters.",
 ["git diff 1.1.2 2.3.1 -- qiskit/circuit/library/standard_gates/__init__.py","commit 1cfdf2eb9 (#13507)"],"alias_removal","reference",
 F("qiskit.circuit.library.standard_gates.mcrx","qiskit.circuit.library.standard_gates.mcry","qiskit.circuit.library.standard_gates.mcrz","qiskit.circuit.library.standard_gates.multi_control_rotation_gates"),
 "Use the method: `qc.mcrx(theta, controls, target)` (also mcry, mcrz) instead of importing the function.")
# 51 BitArray
add("BitArray.slice_bits, slice_shots and __getitem__ raise IndexError instead of ValueError for out-of-range / wrong-dimension indices (Qiskit 1.2). Confirmed IndexError raised in qiskit/primitives/containers/bit_array.py at 2.3.1.",
 [RN+"1.2/fix-bitarray-slice-bits-shots-c9cb7e5d907722f5.yaml"],None,"call",
 M(["qiskit.primitives.BitArray","qiskit.primitives.containers.BitArray","qiskit.primitives.containers.bit_array.BitArray"],"slice_bits",True)+M(["qiskit.primitives.BitArray","qiskit.primitives.containers.BitArray","qiskit.primitives.containers.bit_array.BitArray"],"slice_shots",True),
 "Catch IndexError (instead of, or in addition to, ValueError).")
# 52 qpy dump
add("qpy.dump: the default format version is now 17 (QPY_VERSION; 13 in 1.3) and QPY_COMPATIBILITY_VERSION was raised from 10 to 13, so dump(version=10..12) raises ValueError (Qiskit 2.0/2.3). Confirmed: qiskit/qpy/interface.py raises ValueError when version < QPY_COMPATIBILITY_VERSION (13). Also loading QPY v10-12 / <13 payloads may raise MissingOptionalLibrary without symengine/sympy.",
 [RN+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",RN+"1.3/add-qpy-v13-3b22ae33045af6c1.yaml",RN+"2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml","qiskit/qpy/common.py"],None,"call",
 F("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
 "Use version >= 13 when calling qpy.dump; payloads at v13+ remain loadable by Qiskit 1.3/1.4.")
# 53 BlueprintCircuit
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit (not a BlueprintCircuit) (Qiskit 2.0). Confirmed: 1.1.2 uses super().copy_empty_like and keeps the class; 2.3.1 builds QuantumCircuit(...) directly.",
 [RN+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml","qiskit/circuit/library/blueprintcircuit.py"],None,"call",
 M(["qiskit.circuit.library.BlueprintCircuit","qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"],"copy_empty_like"),
 "Use BlueprintCircuit.copy() if a BlueprintCircuit instance is needed.")
# 54 translation plugin direction
add("Translation-stage plugins of the preset pass managers must now respect gate directionality themselves; the preset pass managers no longer append fix-up passes (Qiskit 2.0). The `pre_optimization` stage is no longer populated.",
 [RN+"2.0/translation-direction-40059e267f77e178.yaml"],None,"subclass",
 F("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin","qiskit.transpiler.passes.GateDirection"),
 "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the plugin's PassManager (from the release note).",True,"Only translation-stage plugins are affected; the pattern matches every PassManagerStagePlugin subclass (and GateDirection uses) and needs human triage.")
# environment BCs
add("Qiskit 2.3 requires Python >= 3.10 (raised from 3.9 in 1.3 and 3.8 earlier; Python 3.9 support dropped in 2.3.0).",
 [RN+"2.3/drop-python3.9-6aedf82b4aa9ad54.yaml",RN+"1.3/py3.9-min-now-c9781484a0eb288e.yaml"],None,"environment",None,
 "Run on Python >= 3.10.")
add("Qiskit 2.0+ is 64-bit only (Linux i686 and 32-bit Windows dropped).",
 [RN+"2.0/64-bit-only-4132f330ec7804b3.yaml"],None,"environment",None,
 "Use a 64-bit platform/interpreter.")
add("sympy, symengine and python-dateutil are no longer installed with Qiskit (2.0 made sympy/symengine optional for QPY, 2.1 removed the hard dependencies). ParameterExpression.sympify, array_to_latex, Operator.draw (latex), SparsePauliOp.simplify with parameterised coefficients, TemplateOptimization and loading QPY v<13 payloads may raise MissingOptionalLibrary; code relying on Qiskit to install dateutil breaks.",
 [RN+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",RN+"2.1/no-sympy-19687d5ca814042c.yaml",RN+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",RN+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml"],None,"environment",None,
 "Install sympy / symengine (0.11.0 or 0.13.0 for QPY v10-12) / python-dateutil explicitly in the client's own requirements when used.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1,ensure_ascii=False)
print(len(bcs))
