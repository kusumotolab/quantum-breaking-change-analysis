import json, resolve as r
N='releasenotes/notes/2.0/'
def old(*names, mods=()):
    out=[]
    for n in names:
        out+= [{"fqn":f"{m}.{n}" if m else n,"member":None} for m in r.entry(n)]  # placeholder replaced below
    return out
def fq(mod,n): return mod if n is None else f"{mod}.{n}"
def OLD(*names, mods=()):
    t=[]
    for n in names:
        es=r.entry(n)
        assert es, n
        for m in es:
            t.append({"fqn":f"{m}.{n}" ,"member":None})
    for m in mods: t.append({"fqn":m,"member":None})
    return dedup(t)
def dedup(t):
    seen=set();o=[]
    for x in t:
        k=(x["fqn"],x.get("member"))
        if k not in seen: seen.add(k);o.append(x)
    return o
EXCL={'qiskit.qasm2','qiskit.qasm3','qiskit.qasm2.export'}
def newent(n):
    es=[m for m,(i,d,b) in r.new.items() if ((n in d) or (i and n in b)) and m not in EXCL]
    assert es,n
    return sorted(es)
def CLS(cls, members=None, unc=False, init=False):
    """targets for class (existing in new). members: list of member names."""
    t=[]
    for m in newent(cls):
        if members:
            for mem in members: 
                x={"fqn":f"{m}.{cls}","member":mem,"uncertain":bool(unc)}
                t.append(x)
        elif init: t.append({"fqn":f"{m}.{cls}","member":"__init__","uncertain":False})
        else: t.append({"fqn":f"{m}.{cls}","member":None})
    return dedup(t)
def FN(*names):
    t=[]
    for n in names:
        for m in newent(n): t.append({"fqn":f"{m}.{n}","member":None})
    return dedup(t)
def CTOR(*cls): 
    t=[]
    for c in cls: t+=CLS(c,init=True)
    return dedup(t)
bcs=[]
def bc(desc, ref, typ, otype, targets=None, adapt="", flag=False, info="", filt=None, modnames=None):
    co={"type":otype}
    if targets is not None: co["targets"]=targets
    if filt: co["argFilters"]=filt
    if modnames: co["moduleName"]=modnames
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":typ,"Changed_object":co,"Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":info})

# 0 BackendV1 model
bc("Qiskit 2.0.0 removed the BackendV1 model (deprecated since 1.2): the BackendV1 class, BackendV2Converter, convert_to_target, BackendPropertyError, BackendConfigurationError and every module under qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, UchannelLO, GateConfig, PulseDefaults, PulseQobjDef, Command, GateProperties, Nduv, providers.models.JobStatus). Verified: all absent at 2.2.0, present at 1.4.4 (qiskit/providers/backend.py, backend_compat.py, providers/models/). Also removed Target.target_to_backend_properties/target_to_backend_properties; BackendSamplerV2, BackendEstimatorV2, transpile, generate_preset_pass_manager, plot_gate_map, plot_error_map and plot_circuit_layout no longer accept BackendV1 inputs.",
   [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_providers, upgrade_primitives, upgrade_transpiler, upgrade_visualization]","git show 1.4.4:qiskit/providers/backend.py"],"class_removal","reference",
   OLD("BackendV1","BackendV2Converter","convert_to_target","BackendPropertyError","BackendConfigurationError","BackendProperties","BackendConfiguration","BackendStatus","QasmBackendConfiguration","PulseBackendConfiguration","target_to_backend_properties",mods=["qiskit.providers.models"]),
   "Migrate to BackendV2: subclass qiskit.providers.BackendV2 and expose a Target (backend.target) holding instruction properties (Target.add_instruction); read configuration values from the backend or backend.target instead of BackendConfiguration/BackendProperties; BackendV2Converter/convert_to_target have no replacement, build a Target directly. Source: release note remove-backend-v1-et-al (no code example given upstream).")
# 1 Provider
bc("Qiskit 2.0.0 removed the abstract base classes Provider and ProviderV1 (deprecated since 1.1.0). qiskit/providers/provider.py is gone at 2.2.0; BasicProvider no longer inherits ProviderV1.",
   [N+"remove_provider_abc-87b611c223311a40.yaml [upgrade_providers]"],"class_removal","reference",
   OLD("Provider","ProviderV1",mods=["qiskit.providers.provider"]),
   "Before: class MyProvider(ProviderV1): ... After: class MyProvider: (remove the parent) and implement get_backend yourself, e.g. def get_backend(self, name=None, **kwargs): backends = self.backends(name, **kwargs); raise QiskitBackendNotFoundError if len(backends) != 1; return backends[0] (from the release note).")
# 2 fake V1 backends
bc("Qiskit 2.0.0 removed all BackendV1-based fake backends from qiskit.providers.fake_provider: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (and the fake_provider.backends_v1 package). Verified missing from fake_provider/__init__.py at 2.2.0.",
   [N+"remove-fake-v1-backends-b66bc47886702904.yaml [upgrade_providers]"],"class_removal","reference",
   OLD("FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1",mods=["qiskit.providers.fake_provider.backends_v1"]),
   "Use qiskit.providers.fake_provider.GenericBackendV2 (e.g. GenericBackendV2(num_qubits=5)) as the replacement named in the release note. It is a different backend (generic noise model, not the recorded device snapshot).")
# 3 qobj/assembler
bc("Qiskit 2.0.0 removed Qobj and the assembler: qiskit.qobj (QasmQobj, PulseQobj, QobjHeader, QobjExperimentHeader, QasmQobjInstruction, ... PulseLibraryItem), qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig), qiskit.compiler.assemble / qiskit.assemble, and Instruction.assemble. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result.",
   [N+"remove-assemble-2d5d9cea4ca504f5.yaml [upgrade_misc]",N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],"class_removal","reference",
   OLD("assemble","MeasLevel","MeasReturnType","QasmQobj","PulseQobj","QobjHeader","QobjExperimentHeader",mods=["qiskit.qobj","qiskit.assembler","qiskit.compiler.assembler"])+CLS("Instruction",["assemble"],unc=True),
   "Remove assemble()/Qobj usage; run circuits directly through transpile and the primitives (BackendV2.run / SamplerV2). Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType After: from qiskit.result import MeasLevel, MeasReturnType (release note).")
# 4 pulse
bc("Qiskit 2.0.0 completely removed Qiskit Pulse: the qiskit.pulse package, pulse drawers (qiskit.visualization.pulse_drawer, pulse_drawer_v2, qiskit.visualization.pulse_v2), ScheduleBlock QPY write support (qpy.binary_io.write_schedule_block), and the transpiler calibration passes PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and function rzx_templates. Verified: qiskit/pulse, visualization/pulse_v2 and transpiler/passes/calibration are absent at 2.2.0.",
   [N+"remove-pulse-eb43f66499092489.yaml [upgrade, upgrade_visualization]",N+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]",N+"remove-pulse-qpy-07a96673c8f10e38.yaml [upgrade_qpy]"],"class_removal","reference",
   OLD("pulse_drawer","pulse_drawer_v2","write_schedule_block","PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates","CalibrationBuilder",mods=["qiskit.pulse","qiskit.visualization.pulse_v2","qiskit.transpiler.passes.calibration"]),
   "No replacement in Qiskit. Pulse users must stay on Qiskit < 2.0 (release note: Pulse migration to Qiskit Dynamics is on hold). Remove pulse code, pulse gates and calibration-builder passes.",True,"The release notes give no replacement for pulse programs; the fix depends on how the client used pulse.")
# 5 schedule/sequence, scheduler
bc("Qiskit 2.0.0 removed qiskit.compiler.schedule and qiskit.compiler.sequence (also exported as qiskit.schedule / qiskit.sequence) and the qiskit.scheduler package (sequence, schedule_circuit, ScheduleConfig). Verified: compiler/scheduler.py, compiler/sequencer.py and qiskit/scheduler are absent at 2.2.0 and removed from qiskit/__init__.py and compiler/__init__.py.",
   [N+"remove-schedule-sequence-a6249577da8d1c86.yaml [upgrade]",N+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_misc]"],"method_removal","reference",
   OLD("schedule","sequence","schedule_circuit","ScheduleConfig",mods=["qiskit.scheduler","qiskit.compiler.scheduler","qiskit.compiler.sequencer"]),
   "Removed with no proposed alternative (release note); it relied on translating circuits to pulse schedules.",True,"No official migration; fix depends on client use.")
# 6 calibration members
cal=[("qiskit.circuit.QuantumCircuit",["calibrations","has_calibration_for","add_calibration"])]
t=CLS("QuantumCircuit",["calibrations","has_calibration_for","add_calibration"],unc=True)+CLS("DAGCircuit",["calibrations","has_calibration_for"],unc=True)+CLS("DAGDependency",["calibrations"],unc=True)+CLS("Target",["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"],unc=True)+CLS("InstructionProperties",["calibration"],unc=True)+CLS("BackendV2",["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"],unc=True)
bc("As part of Pulse removal (2.0.0): QuantumCircuit.calibrations / has_calibration_for / add_calibration, DAGCircuit.calibrations / has_calibration_for, DAGDependency.calibrations, Target.has_calibration / get_calibration / instruction_schedule_map / update_from_instruction_schedule_map, InstructionProperties.calibration (property and constructor argument) and BackendV2.instruction_schedule_map / drive_channel / measure_channel / acquire_channel / control_channel were removed. Verified QuantumCircuit.calibrations, has_calibration_for, add_calibration and Target.target_to_backend_properties exist at 1.4.4 and not at 2.2.0.",
   [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml",N+"remove-pulse-eb43f66499092489.yaml [upgrade_providers]"],"method_removal","reference",t,
   "No replacement; delete calibration handling. Durations/instruction properties live in the Target (InstructionProperties.duration, error).",True,"No migration is documented for calibration code; fix depends on client use.")
# 7/8 GenericBackendV2 kws
for kw in ("calibrate_instructions","pulse_channels"):
    bc(f"GenericBackendV2 no longer accepts the keyword-only argument `{kw}` (pulse support removed in 2.0.0). Verified: present in the 1.4.4 signature, absent at 2.2.0 (the argument is keyword-only, so only keyword passing can occur).",
       [N+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml [upgrade_providers]"],"optional_param_removal","call",CTOR("GenericBackendV2"),
       f"Before: GenericBackendV2(num_qubits=5, {kw}=...) After: GenericBackendV2(num_qubits=5) (drop the argument).",filt={"keywords":[kw]})
# 9 mitigation
bc("Qiskit 2.0.0 removed qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utils), deprecated in 1.3.",
   [N+"remove-result-mitigators-e9b97fb2f9349b1c.yaml [upgrade_misc]"],"class_removal","reference",
   OLD("LocalReadoutMitigator","CorrelatedReadoutMitigator","BaseReadoutMitigator",mods=["qiskit.result.mitigation"]),
   "No alternative in Qiskit; the release note points to the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).")
# 10 primitives V1
bc("Qiskit 2.0.0 removed the V1 primitive implementations and unversioned aliases: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator (alias of BaseEstimatorV1), BaseSampler (alias of BaseSamplerV1), and utilities init_circuit, init_observable, final_measurement_mapping (qiskit.primitives.utils). BaseEstimatorV1/BaseSamplerV1 and the V1 result/job classes are kept. Verified in primitives/__init__.py at 2.2.0.",
   [N+"remove-v1-primitive-impl-65ef9518013a1778.yaml [upgrade_primitives]"],"class_removal","reference",
   OLD("Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","init_circuit","init_observable","final_measurement_mapping",mods=["qiskit.primitives.estimator","qiskit.primitives.sampler","qiskit.primitives.backend_estimator","qiskit.primitives.backend_sampler"]),
   "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2 (all V2: run(pubs) with PUBs, results via PrimitiveResult). init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout or mthree.utils.final_measurement_mapping. BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (or the explicit V1 names). The V2 API differs in call shape and result type.")
# 11 passes
bc("Qiskit 2.0.0 removed the legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures (and base_scheduler / alignments modules). Verified absent from qiskit.transpiler.passes at 2.2.0.",
   [N+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml [upgrade_transpiler]",N+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"class_removal","reference",
   OLD("ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures",mods=["qiskit.transpiler.passes.scheduling.base_scheduler"]),
   "ASAPSchedule -> ASAPScheduleAnalysis, ALAPSchedule -> ALAPScheduleAnalysis, DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule (names from the release note; analysis passes are normally followed by a padding pass such as PadDelay).")
bc("Qiskit 2.0.0 removed the transpiler pass CXCancellation (deprecated in favour of InverseCancellation).",
   [N+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml [upgrade_transpiler]"],"class_removal","reference",
   OLD("CXCancellation"),"Before: CXCancellation() After: InverseCancellation([CXGate()]) (release note: fully equivalent).")
bc("Qiskit 2.0.0 removed the StochasticSwap transpiler pass and the built-in routing plugin \"stochastic\" (routing_method=\"stochastic\").",
   [N+"remove-stochastic-swap-88e2d6be4c0d5713.yaml [upgrade_transpiler]"],"class_removal","reference",
   OLD("StochasticSwap"),"Before: transpile(qc, routing_method=\"stochastic\", ...) After: transpile(qc, routing_method=\"sabre\", ...); StochasticSwap -> SabreSwap (release note). The string value \"stochastic\" is not locatable by the patterns.",True,"routing_method=\"stochastic\" string usages are not covered by any pattern; search for the string by hand.")
bc("Qiskit 2.0.0 removed the ConvertConditionsToIfOps transpiler pass because Instruction.condition no longer exists.",
   [N+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"class_removal","reference",
   OLD("ConvertConditionsToIfOps"),"Use IfElseOp directly to classically condition operations (see the c_if BC).")
# 12 classical function
bc("Qiskit 2.0.0 removed the qiskit.circuit.classicalfunction module (ClassicalFunction, classical_function, BooleanExpression, ClassicalElement), which depended on tweedledum. Verified the package is absent at 2.2.0.",
   [N+"remove_classical_function-7d9057bc5c77d268.yaml [upgrade_circuits]",N+"boolean_expression_update-39c19edbbe71ba0d.yaml"],"class_removal","reference",
   OLD("ClassicalFunction","classical_function","BooleanExpression","ClassicalElement",mods=["qiskit.circuit.classicalfunction"]),
   "Use PhaseOracleGate or BitFlipOracleGate to build circuits from boolean expressions (names from release note; both exist at 2.2.0).",True,"The release note gives no Before/After code; the two gates take a boolean expression string rather than a ClassicalFunction, so the fix depends on the usage.")
# 13 add_control
bc("Qiskit 2.0.0 removed the internal function qiskit.circuit.add_control.add_control (now private qiskit/circuit/_add_control.py).",
   [N+"private-add_control-2367872c0f7136c4.yaml [upgrade_circuits]"],"method_removal","reference",
   OLD("add_control",mods=["qiskit.circuit.add_control"]),"Before: add_control(SomeGate(...), ...) After: SomeGate(...).control(...) using Gate.control (release note).")
# 14 deprecate decorators
bc("Qiskit 2.0.0 removed the decorators deprecate_function and deprecate_arguments from qiskit.utils (deprecated since 0.24).",
   [N+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml [upgrade_misc]"],"method_removal","reference",
   OLD("deprecate_function","deprecate_arguments"),"@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (qiskit.utils).")
# 15 bit/register modules
bc("Qiskit 2.0.0 moved Bit and Register to Rust (#13860) and deleted the submodules qiskit.circuit.bit, qiskit.circuit.register, qiskit.circuit.quantumregister and qiskit.circuit.classicalregister. Verified: files gone at 2.2.0, no shim or sys.modules alias found in qiskit/ or crates/. Classes remain importable from qiskit.circuit. Not in release notes (found by diffing the tree; commit 2fe67f058).",
   ["git commit 2fe67f058 (#13860)","git ls-tree 2.2.0 qiskit/circuit"],"alias_removal","reference",
   [{"fqn":f"qiskit.circuit.{m}","member":None} for m in ("bit","register","quantumregister","classicalregister")],
   "Before: from qiskit.circuit.quantumregister import QuantumRegister After: from qiskit.circuit import QuantumRegister (same for Qubit/Clbit/Bit/Register/ClassicalRegister/AncillaRegister).")
bc("Qiskit 2.0.0: the base classes Bit and Register can no longer be instantiated directly (they only exist as generic base types); source docstring in crates/circuit/src/bit.rs at 2.2.0 states they cannot be instantiated directly.",
   [N+"add-bit-register-rust-979dd113aefb3563.yaml [upgrade_circuits]","crates/circuit/src/bit.rs @2.2.0 lines 154-167"],None,"call",
   CLS("Bit",init=True)+CLS("Register",init=True),"Instantiate Qubit/Clbit or QuantumRegister/ClassicalRegister instead.")
# 16 misc modules
bc("The module qiskit.utils.multiprocessing was removed (commit cd2bd5244, parallelism utilities refactor); local_hardware_info and is_main_process stay available from qiskit.utils and live in qiskit.utils.parallel. Not in release notes in range.",
   ["git commit cd2bd5244 (#12412)"],"alias_removal","reference",[{"fqn":"qiskit.utils.multiprocessing","member":None}],
   "Before: from qiskit.utils.multiprocessing import local_hardware_info After: from qiskit.utils import local_hardware_info.")
bc("Solovay-Kitaev moved to Rust (commit 892b369ea, 2.1/2.2): the modules qiskit.synthesis.discrete_basis.gate_sequence and qiskit.synthesis.discrete_basis.commutator_decompose were removed; GateSequence now lives in qiskit._accelerate.synthesis.discrete_basis (private). Undocumented in release notes of upgrade sections.",
   ["git commit 892b369ea (#14203)"],"alias_removal","reference",
   OLD("GateSequence","commutator_decompose",mods=["qiskit.synthesis.discrete_basis.gate_sequence","qiskit.synthesis.discrete_basis.commutator_decompose"]),
   "No public replacement was found at 2.2.0; GateSequence is only reachable via private qiskit._accelerate.",True,"No official migration for importing GateSequence/commutator_decompose.")
bc("The V1 primitive support modules in qiskit.primitives.base were renamed: base_primitive -> base_primitive_v1, base_result -> base_result_v1, sampler_result -> sampler_result_v1, estimator_result -> estimator_result_v1, validation -> validation_v1 (commit af52fd978). Classes such as SamplerResult/EstimatorResult remain exported from qiskit.primitives.",
   ["git commit af52fd978 (#13877)",N+"remove-v1-primitive-impl-65ef9518013a1778.yaml"],"alias_removal","reference",
   OLD("BasePrimitive","SamplerResult","EstimatorResult",mods=["qiskit.primitives.base.base_primitive","qiskit.primitives.base.base_result","qiskit.primitives.base.sampler_result","qiskit.primitives.base.estimator_result","qiskit.primitives.base.validation"]),
   "Import the public names from qiskit.primitives (SamplerResult, EstimatorResult), or use the *_v1 module paths. BasePrimitive has no public export at 2.2.0 (base_primitive_v1.BasePrimitiveV1 is the renamed module).")
bc("The module-level functions mcrx, mcry and mcrz in qiskit.circuit.library.standard_gates (module multi_control_rotation_gates.py) were removed in commit 1cfdf2eb9 (#13507); the equivalent QuantumCircuit.mcrx/mcry/mcrz methods remain at 2.2.0.",
   ["git commit 1cfdf2eb9 (#13507)"],"method_removal","reference",
   OLD("mcrx","mcry","mcrz",mods=["qiskit.circuit.library.standard_gates.multi_control_rotation_gates"]),
   "Before: from qiskit.circuit.library.standard_gates import mcrx; mcrx(circuit, theta, controls, target) After: circuit.mcrx(theta, controls, target) (QuantumCircuit.mcrx exists at 2.2.0; signature inferred from source, check use_basis_gates).",True,"Exact argument mapping not confirmed from a migration doc.")
# 20.. Instruction members
bc("Instruction and Gate lost the deprecated attributes duration and unit (and the duration/unit constructor arguments) in 2.0.0. Verified: Instruction.__init__ at 1.4.4 had (name,num_qubits,num_clbits,params,duration=None,unit='dt',label=None) and at 2.2.0 (name,num_qubits,num_clbits,params,label=None); Gate likewise.",
   [N+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"],"optional_param_removal","reference",
   CLS("Instruction",["duration","unit"])+CLS("Gate",["duration","unit"])+CTOR("Instruction","Gate"),
   "Durations come from the backend Target: mutate InstructionProperties.duration in a Target (unit always seconds). No per-instruction duration.",True,"Release note gives guidance only for custom-duration experiments via Target.")
bc("Instruction.condition, Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed in 2.0.0 (deprecated 1.3.0). Verified in instruction.py/instructionset.py at 1.4.4, absent at 2.2.0.",
   [N+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"],"method_removal","reference",
   CLS("Instruction",["c_if","condition_bits"],unc=True)+CLS("Instruction",["condition"])+CLS("Gate",["c_if","condition_bits"],unc=True)+CLS("Gate",["condition"])+CLS("InstructionSet",["c_if"],unc=True),
   "Before: qc.x(0).c_if(0, 1) After: with qc.if_test((qc.clbits[0], True)): qc.x(0) (IfElseOp; release note example).")
bc("QuantumCircuit methods cast, cbit_argument_conversion, cls_instances, cls_prefix and qbit_argument_conversion were removed in 2.0.0 (deprecated 1.2). Verified present in 1.4.4 quantumcircuit.py, absent at 2.2.0.",
   [N+"remove-circuit-cruft-30740668cf2f04e0.yaml [upgrade_circuits]"],"method_removal","reference",
   CLS("QuantumCircuit",["cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion"],unc=True),
   "No replacement is provided (internal helpers).",True,"No replacement exists upstream.")
bc("The keyword argument `dag` of DAGOpNode (DAGNode subclasses) was removed in 2.0.0. Verified in crates/circuit/src/dag_node.rs: 1.4.4 signature (op, qargs=None, cargs=None, *, dag=None), 2.2.0 (op, qargs=None, cargs=None). It is keyword-only so only keyword passing can break.",
   [N+"removal_13022-13f237b337e3d5fb.yaml [upgrade_circuits]"],"optional_param_removal","call",
   CLS("DAGOpNode",init=True),"Drop the dag= argument (it was ignored since 1.3).",filt={"keywords":["dag"]})
bc("DAGNode.sort_key was removed in 2.0.0 (deprecated 1.4). Verified: sort_key field exists in dag_node.rs at 1.4.4 and not at 2.2.0.",
   [N+"remove-deprecated-sort-key-8921c52db826c8ba.yaml [upgrade_transpiler]"],"field_removal","read",
   CLS("DAGNode",["sort_key"])+CLS("DAGOpNode",["sort_key"])+CLS("DAGInNode",["sort_key"])+CLS("DAGOutNode",["sort_key"]),
   "Reproduce it: def get_sort_key(node): return str(node.wire) if isinstance(node,(DAGInNode,DAGOutNode)) else ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs,node.cargs)) (release note).")
# transpile removals
tp=FN("transpile")+FN("generate_preset_pass_manager")
bc("transpile() and generate_preset_pass_manager() lost the arguments inst_map, backend_properties, instruction_durations and timing_constraints in 2.0.0 (deprecated 1.3). Verified against the 1.4.4/2.2.0 signatures: removed positions shift the later positional parameters, so no argFilter is written (a call passing these positionally also breaks). Additionally custom basis gates through `basis_gates` entries not in the target now raise ValueError, and passing coupling_map/basis_gates along with a backend now warns.",
   [N+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml [upgrade_transpiler]",N+"remove-backend-props-transpiler-64aa771784084313.yaml",N+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal","call",tp,
   "Build a Target and pass target=: Target.from_configuration(basis_gates, num_qubits, coupling_map, instruction_durations=..., timing_constraints=..., custom_name_mapping={...}) then transpile(qc, target=target).")
bc("PassManagerConfig.__init__ lost inst_map and backend_properties in 2.0.0. Verified against signatures (instruction_durations and timing_constraints are retained). Positions shift so no argFilter.",
   [N+"remove-backend-props-transpiler-64aa771784084313.yaml",N+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal","call",
   CTOR("PassManagerConfig"),"Pass target= carrying instruction properties instead of inst_map/backend_properties.")
bc("Target.from_configuration lost inst_map and backend_properties in 2.0.0 (signature at 2.2.0: basis_gates, num_qubits, coupling_map, instruction_durations, concurrent_measurements, dt, timing_constraints, custom_name_mapping).",
   [N+"remove-backend-props-transpiler-64aa771784084313.yaml",N+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal","call",
   CLS("Target",["from_configuration"]),"Drop inst_map/backend_properties; supply instruction_durations/timing_constraints instead.")
bc("generate_routing_passmanager lost backend_properties and its seed_transpiler default changed from None to -1; generate_translation_passmanager lost backend_props (2.0.0). Verified in preset_passmanagers/common.py. Because the removed parameter shifts positions, no omits filter is used.",
   [N+"vf2-order-3ef2b4ca5ebd0588.yaml [upgrade_transpiler]",N+"remove-backend-props-transpiler-64aa771784084313.yaml"],"default_value_change","call",
   FN("generate_routing_passmanager")+FN("generate_translation_passmanager"),
   "Remove backend_properties/backend_props; to keep the old seed behaviour pass seed_transpiler=None explicitly to generate_routing_passmanager.")
bc("Layout/synthesis passes dropped BackendProperties arguments in 2.0.0: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props). Verified in the 1.4.4/2.2.0 constructors.",
   [N+"remove-backend-props-transpiler-64aa771784084313.yaml [upgrade_transpiler]"],"optional_param_removal","call",
   CTOR("DenseLayout","VF2Layout","VF2PostLayout","UnitarySynthesis"),"Pass target= (a Target) instead of backend properties / coupling_map.")
bc("Result no longer accepts positional constructor arguments (keyword only) and qobj_id is no longer used (it lands in metadata as a generic kwarg). Verified: Result.__init__ at 2.2.0 is (*, backend_name, backend_version, job_id, success, results, date, status, header, **kwargs).",
   [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],"param_reordering","call",
   CTOR("Result"),"Before: Result('name', 'v', 'qobj', 'job', True, []) After: Result(backend_name='name', backend_version='v', job_id='job', success=True, results=[]).")
bc("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed in 2.0.0; BasicSimulator can no longer simulate classical control flow (c_if).",
   [N+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml [upgrade_providers]",N+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_providers]"],"method_removal","reference",
   CLS("BasicSimulator",["configuration","run_experiment"]),"Read configuration items from the backend (backend.num_qubits, ...) or backend.target; run_experiment has no replacement.")
bc("PhaseOracle no longer accepts `synthesizer`, and `expression` must be a str (ClassicalElement/BooleanExpression removed). Verified: __init__(expression, synthesizer=None, var_order=None) at 1.4.4 -> (expression, var_order) at 2.2.0 (var_order moves to position 1). PhaseOracle is also deprecated in 2.2 in favour of PhaseOracleGate.",
   [N+"boolean_expression_update-39c19edbbe71ba0d.yaml [upgrade_circuits]","releasenotes/notes/2.2/deprecate-circuit-libraries-d39877bc0e962f05.yaml"],"optional_param_removal","call",
   CTOR("PhaseOracle"),"Drop synthesizer; pass var_order by keyword; expression as a string.")
bc("PadDelay and PadDynamicalDecoupling previously inferred durations from the (removed) Instruction.duration; at 2.0.0 either `target` or `durations` must be passed or the pass errors. PadDelay at 2.2.0: (fill_very_end=True, target=None, durations=None); PadDynamicalDecoupling: (durations, dd_sequence, qubits, spacing, skip_reset_qubits, pulse_alignment, extra_slack_distribution, target). Filter: neither durations nor target passed.",
   [N+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"default_value_removal","call",
   CTOR("PadDelay")+CTOR("PadDynamicalDecoupling"),
   "Before: PadDelay() After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)); same for PadDynamicalDecoupling.",
   filt=None,flag=True,info="omits filters cannot be conjunctive with differing positions per class (PadDelay: target@1, durations@2; PadDynamicalDecoupling: durations@0, target@7); no filter written, review matches by hand.")
bc("timeline drawer (qiskit.visualization.timeline_drawer / timeline.draw) now raises VisualizationError when `target` is not supplied; at 1.4.4 it only warned. Verified in timeline/interface.py. `target` is the 13th positional parameter (index 12).",
   [N+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_visualization]"],"default_value_removal","call",
   [{"fqn":"qiskit.visualization.timeline_drawer","member":None},{"fqn":"qiskit.visualization.timeline.draw","member":None},{"fqn":"qiskit.visualization.timeline.interface.draw","member":None}],
   "Before: timeline_drawer(circuit) After: timeline_drawer(circuit, target=backend.target).",filt={"omits":[{"name":"target","position":12}]})
bc("Default of `idle_wires` in circuit drawers changed from True/None to \"auto\" in 2.0.0: idle wires are now hidden when the circuit has a layout. Verified: circuit_visualization.py default_idle_wires = config.get('circuit_idle_wires','auto') at 2.2.0. Applies to circuit_drawer (idle_wires at position 10) and QuantumCircuit.draw (position 9).",
   [N+"closes_12361-d3ea2c442a4a74a7.yaml [upgrade_visualization]"],"default_value_change","call",
   FN("circuit_drawer"),"To keep old output on laid-out circuits: idle_wires=True.",filt={"omits":[{"name":"idle_wires","position":10}]})
bc("Same `idle_wires` default change (\"auto\") for QuantumCircuit.draw (idle_wires at index 9).",
   [N+"closes_12361-d3ea2c442a4a74a7.yaml [upgrade_visualization]"],"default_value_change","call",
   CLS("QuantumCircuit",["draw"],unc=True),"To keep old output on laid-out circuits: qc.draw(idle_wires=True).",filt={"omits":[{"name":"idle_wires","position":9}]})
bc("SolovayKitaev transpiler pass: recursion_degree default changed from 3 to 5 (2.1.0/2.2.0, Rust implementation) and new keyword args basis_gates/depth (default depth=12). Verified in solovay_kitaev_synthesis.py (old recursion_degree=3, new 5).",
   ["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml [upgrade_synthesis]"],"default_value_change","call",
   CTOR("SolovayKitaev"),"Pass recursion_degree=3 explicitly to keep old depth.",filt={"omits":[{"name":"recursion_degree","position":0}]})
bc("qs_decomposition: defaults of opt_a1 and opt_a2 changed from True to None (auto-choose by controlled-ness of the unitary) in 2.2.0. Verified in synthesis/unitary/qsd.py. Position: opt_a1 index 1, opt_a2 index 2.",
   ["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml [upgrade_synthesis]"],"default_value_change","call",
   FN("qs_decomposition"),"To keep the old behaviour: qs_decomposition(mat, opt_a1=True, opt_a2=True).")
bc("ProductFormula (and LieTrotter, SuzukiTrotter, QDrift): atomic_evolution must now have signature f(circuit, pauli, time) -> None; the old form f(pauli, time) -> QuantumCircuit is no longer accepted (type union at 1.4.4 -> single form at 2.2.0).",
   [N+"fixes_13858-2dacfc0431c1a6ea.yaml [upgrade_synthesis]"],None,"call",
   CTOR("ProductFormula","LieTrotter","SuzukiTrotter","QDrift"),"Rewrite the callback to append to the supplied circuit: def atomic_evolution(circuit, pauli, time): circuit.append(PauliEvolutionGate(pauli, time), range(circuit.num_qubits)) -- adapt to the client callback.",True,"Release note describes new signature but no full example; fix depends on the client callback body. Calls not passing atomic_evolution are unaffected.")
bc("qpy.dump default use_symengine changed from True to False (2.0/2.1) and the default format version QPY_VERSION from 13 to 16 (2.2.0); QPY_COMPATIBILITY_VERSION was raised from 10 to 13, so dump can only emit versions 13+. Verified in qpy/interface.py and qpy/common.py. Positions: use_symengine index 3, version index 4.",
   [N+"qpy-missing-symengine-ee8265348c992ef3.yaml [upgrade_qpy]","releasenotes/notes/2.2/qpy-circuit-start-table-ac5d23c239bc4c68.yaml [upgrade_qpy]"],"default_value_change","call",
   [{"fqn":"qiskit.qpy.dump","member":None},{"fqn":"qiskit.qpy.interface.dump","member":None}],
   "Pass version=13 explicitly to emit a QPY readable by Qiskit 1.3/1.4 (the minimum possible): qpy.dump(circuits, fptr, version=13).",filt={"omits":[{"name":"version","position":4}]})
bc("qpy.load can raise MissingOptionalLibrary when loading QPY v10-12 payloads (needs symengine) or any payload < 13 (needs sympy); ParameterExpression.sympify, array_to_latex and Operator.draw raise MissingOptionalLibrary if sympy is not installed (sympy/symengine/python-dateutil are no longer installed with Qiskit, 2.0-2.1).",
   [N+"qpy-missing-symengine-ee8265348c992ef3.yaml","releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml","releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"],None,"call",
   CLS("ParameterExpression",["sympify"])+FN("array_to_latex")+CLS("Operator",["draw"],unc=True)+[{"fqn":"qiskit.qpy.load","member":None},{"fqn":"qiskit.qpy.interface.load","member":None}],
   "Install sympy (and symengine 0.11.0/0.13.0 for QPY<13) explicitly in the environment.")
bc("DAGCircuit.control_flow_op_nodes now always returns a list (previously None when empty). Verified in crates/circuit/src/dag_circuit.rs (Option<Vec> -> Vec).",
   [N+"control-flow-op-nodes-ceece8c398bd30ee.yaml [upgrade_circuits]"],None,"call",
   CLS("DAGCircuit",["control_flow_op_nodes"],unc=True),"Before: if nodes is None: ... After: if not nodes: ... (release note).")
bc("QuantumCircuit.measure_active now names the created classical register `meas` instead of `measure`.",
   [N+"closes_12345-2356fd2d919e3f4a.yaml [upgrade_circuits]"],None,"call",
   CLS("QuantumCircuit",["measure_active"],unc=True),"Update code that looks up the register by the name 'measure' to 'meas'.")
bc("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit, not a BlueprintCircuit (copy() still returns BlueprintCircuit).",
   [N+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml [upgrade]"],None,"call",
   CLS("BlueprintCircuit",["copy_empty_like"]),"Do not rely on the returned object being a BlueprintCircuit.")
bc("Custom translation-stage plugins (PassManagerStagePlugin subclasses) must now respect gate directionality of the Target; Qiskit no longer appends fix-up passes. Also the stage-plugin name `default` is reserved for routing/translation.",
   [N+"translation-direction-40059e267f77e178.yaml [upgrade_transpiler]",N+"default-routing-e63e1bf5a1a78891.yaml",N+"default-translation-stage-9d0335e354751af0.yaml"],None,"subclass",
   CLS("PassManagerStagePlugin"),"Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the plugin's PassManager (release note example).",True,"Only relevant for translation-stage plugins; cannot be told from the subclass itself.")
# environment
bc("Qiskit 2.0.0 requires a 64-bit platform (no Linux i686 / 32-bit Windows). Qiskit 2.1 no longer installs python-dateutil, sympy or symengine; 2.0 dropped tweedledum (PhaseOracle). Build-from-source Rust MSRV raised to 1.79 (2.0) and 1.85 (2.2).",
   [N+"64-bit-only-4132f330ec7804b3.yaml","releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml","releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml","releasenotes/notes/2.2/bump-msrv-185-42b9306217cb816a.yaml"],None,"environment",None,
   "Use a 64-bit interpreter; declare python-dateutil / sympy / symengine as direct dependencies if used.")
json.dump({"breaking_changes":bcs},open('bc_final_list.json','w'),indent=1)
print(len(bcs))
