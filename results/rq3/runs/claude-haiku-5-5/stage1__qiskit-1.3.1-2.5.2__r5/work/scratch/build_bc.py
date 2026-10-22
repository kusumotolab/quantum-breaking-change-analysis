"""Builds bc_candidate_list.json (every candidate, kept or dropped) and bc_final_list.json.

Every entry was checked against the library clone (qiskit 1.3.1 -> 2.5.2) with git
show/grep and an AST signature helper before being written here. Entries marked
dropped=True were checked and not confirmed; they stay in the candidate list only.
"""
import json, sys

OUT = sys.argv[1]
RN = "releasenotes/notes/"

def T(fqn, member=None, uncertain=False):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = bool(uncertain)
    return t

def BC(desc, refs, bc_type, typ, targets=None, adapt="", req=False, reqinfo="", filt=None):
    if not req and reqinfo:
        # RequireInfo is only for missing evidence; a locator limit with the flag clear goes in the description
        desc = desc + " Locator limit: " + reqinfo
        reqinfo = ""
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if filt is not None:
        co["argFilters"] = filt
    return {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": req,
        "RequireInfo": reqinfo,
    }

ENV = []  # filled below
B = []

# ---------- Pulse removal (2.0) ----------
B.append(BC(
    "Qiskit Pulse was removed in 2.0 (deprecated in 1.3): the whole qiskit.pulse package is gone, "
    "with pulse visualisation, ScheduleBlock QPY support and pulse-based fake backends. Confirmed: "
    "qiskit/pulse has 37 files at 1.3.1 and 0 at 2.5.2. Affects imports of qiskit.pulse.",
    [RN + "2.0/remove-pulse-eb43f66499092489.yaml @2.5.2", RN + "2.0/remove-pulse-qpy-07a96673c8f10e38.yaml @2.5.2"],
    None, "import", [T("qiskit.pulse")],
    "Before: `from qiskit.pulse import Schedule` -> After: no replacement in Qiskit 2.x. The note says pulse "
    "code must stay on a Qiskit release before 2.0 (Pulse migration to Qiskit Dynamics is on hold).",
    False, ""))
B.append(BC(
    "Qiskit 2.0 removed the qiskit.scheduler package (sequence, schedule_circuit, ScheduleConfig) as part of "
    "the Pulse removal. Confirmed: qiskit/scheduler has 7 files at 1.3.1 and 0 at 2.5.2.",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml @2.5.2"],
    None, "import", [T("qiskit.scheduler")],
    "No replacement in Qiskit 2.x; remove the pulse-scheduling code path.", False, ""))
B.append(BC(
    "qiskit.compiler.schedule and qiskit.compiler.sequence (also re-exported as qiskit.schedule and "
    "qiskit.sequence) were removed in 2.0 after their 1.3 deprecation; they depended on pulse backend definitions. "
    "Confirmed: qiskit/compiler/__init__.py at 1.3.1 exported assemble, transpile, schedule, sequence; at 2.5.2 it "
    "exports only transpile.",
    [RN + "2.0/remove-schedule-sequence-a6249577da8d1c86.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.compiler.schedule"), T("qiskit.schedule"), T("qiskit.compiler.sequence"), T("qiskit.sequence")],
    "Before: `qiskit.schedule(qc, backend)` -> After: no replacement; the note says these have no alternative.",
    False, ""))
B.append(BC(
    "The assemble function and the qiskit.assembler module were removed in 2.0 (deprecated in 1.2) with "
    "Instruction.assemble. Their Qobj output only served the BackendV1 workflow. Confirmed: qiskit/assembler "
    "has 5 files at 1.3.1 and 0 at 2.5.2; qiskit.compiler exports only transpile at 2.5.2.",
    [RN + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.assemble"), T("qiskit.compiler.assemble"), T("qiskit.assembler"),
     T("qiskit.assembler.assemble_circuits"), T("qiskit.assembler.assemble_schedules"),
     T("qiskit.assembler.disassemble"), T("qiskit.assembler.RunConfig"),
     T("qiskit.circuit.Instruction", "assemble")],
    "Before: `qobj = assemble(circuits, backend)` -> After: pass circuits to `backend.run(circuits)` "
    "(BackendV2) or to a primitive; the Qobj step is gone.", False, ""))
B.append(BC(
    "The qiskit.qobj module (Qobj, QasmQobj, PulseQobj and related classes) was removed in 2.0 with the BackendV1 "
    "workflow. MeasLevel and MeasReturnType moved to qiskit.result. Confirmed: qiskit/qobj has 8 files at 1.3.1 "
    "and 0 at 2.5.2.",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml @2.5.2"],
    None, "import", [T("qiskit.qobj")],
    "Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> After: "
    "`from qiskit.result import MeasLevel, MeasReturnType` (the note's stated path).", False, ""))
B.append(BC(
    "Result's constructor no longer accepts positional arguments: backend_name, backend_version, qobj_id, job_id, "
    "success, results, date, status and header are keyword-only, and qobj_id is no longer used. Confirmed in "
    "qiskit/result/result.py: at 1.3.1 __init__ takes these as positional-or-keyword parameters (0-8); at 2.5.2 the "
    "only positional parameter is self.",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml @2.5.2"],
    None, "call", [T("qiskit.result.Result", "__init__")],
    "Before: `Result('name', '1.0', 0, 'job', True, [])` -> After: `Result(backend_name='name', backend_version='1.0', "
    "job_id='job', success=True, results=[])`.", False, ""))

# ---------- BackendV1 model removal (2.0) ----------
B.append(BC(
    "The BackendV1 model was removed in 2.0 (deprecated in 1.2): the BackendV1 class, BackendV2Converter and "
    "convert_to_target are gone. BackendSamplerV2, BackendEstimatorV2, generate_preset_pass_manager, transpile, "
    "plot_gate_map, plot_error_map and plot_circuit_layout no longer accept BackendV1 inputs. Confirmed: BackendV1 "
    "occurs in 44 files at 1.3.1 and not as a class definition at 2.5.2; qiskit/providers/backend_compat.py is absent.",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml @2.5.2"],
    "class_removal", "reference",
    [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1"),
     T("qiskit.providers.BackendV2Converter"), T("qiskit.providers.convert_to_target")],
    "Before: `class MyBackend(BackendV1)` with `configuration()`/`properties()` -> After: subclass BackendV2 and use "
    "`backend.num_qubits` in place of `backend.configuration().n_qubits`, `backend.coupling_map` in place of "
    "`backend.configuration().coupling_map` (table in qiskit/providers/__init__.py at 1.3.1, 'Migrate from BackendV1 "
    "to BackendV2'). Other BackendV1 accessors need the same table.",
    True, "The providers migration table covers only some access patterns. Each BackendV1 subclass must be "
    "rewritten by hand against BackendV2 (properties, options, run); no full mapping exists in the notes.", None))
B.append(BC(
    "The qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, GateConfig, "
    "PulseDefaults, JobStatus and related classes) was removed in 2.0 with BackendV1. Confirmed: qiskit/providers/models "
    "has 6 files at 1.3.1 and 0 at 2.5.2.",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml @2.5.2"],
    None, "import", [T("qiskit.providers.models")],
    "Before: `from qiskit.providers.models import BackendConfiguration` -> After: read the same data from "
    "`backend.target` or `BackendV2` attributes.", True,
    "The note names the removed classes but gives no per-class replacement; the mapping is left to the client."))
B.append(BC(
    "The abstract Provider and ProviderV1 base classes were removed in 2.0 (deprecated since 1.1). A provider is now "
    "any collection of backends. Confirmed: qiskit/providers/provider.py exists at 1.3.1 and is absent at 2.5.2, and "
    "qiskit/providers/__init__.py at 2.5.2 no longer imports Provider.",
    [RN + "2.0/remove_provider_abc-87b611c223311a40.yaml @2.5.2"],
    "class_removal", "subclass",
    [T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1")],
    "Before: `class MyProvider(ProviderV1)` -> After: `class MyProvider:` with a `get_backend(name=None, **kwargs)` "
    "method kept for compatibility, as in the note's example.", False, ""))
B.append(BC(
    "All fake backends built on BackendV1 were removed from qiskit.providers.fake_provider in 2.0: FakeBackend, "
    "FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, "
    "Fake27QPulseV1 and Fake127QPulseV1. At 2.5.2 fake_provider contains only GenericBackendV2. Confirmed against the "
    "1.3.1 __init__ exports.",
    [RN + "2.0/remove-fake-v1-backends-b66bc47886702904.yaml @2.5.2"],
    "class_removal", "reference",
    [T("qiskit.providers.fake_provider.FakeBackend"), T("qiskit.providers.fake_provider.FakePulseBackend"),
     T("qiskit.providers.fake_provider.FakeQasmBackend"), T("qiskit.providers.fake_provider.Fake1Q"),
     T("qiskit.providers.fake_provider.FakeOpenPulse2Q"), T("qiskit.providers.fake_provider.FakeOpenPulse3Q"),
     T("qiskit.providers.fake_provider.Fake5QV1"), T("qiskit.providers.fake_provider.Fake20QV1"),
     T("qiskit.providers.fake_provider.Fake7QPulseV1"), T("qiskit.providers.fake_provider.Fake27QPulseV1"),
     T("qiskit.providers.fake_provider.Fake127QPulseV1")],
    "Before: `from qiskit.providers.fake_provider import Fake5QV1; backend = Fake5QV1()` -> After: "
    "`from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5)`. The "
    "note says GenericBackendV2 replaces these in tests, but it is a generic simulated backend, not the same device "
    "(topology, basis and properties may differ).", True,
    "The fake devices' fixed properties are not reproduced by GenericBackendV2; the client must supply the coupling "
    "map, basis gates and any noise it relied on."))
B.append(BC(
    "BasicSimulator.configuration() (returned BackendConfiguration) and BasicSimulator.run_experiment() were removed in "
    "2.0 after deprecation in 1.3 and 1.2. BasicSimulator also no longer simulates classical control flow (c_if / "
    "condition), since those were removed from the data model. Confirmed: neither method is defined in "
    "qiskit/providers/basic_provider/basic_simulator.py at 2.5.2.",
    [RN + "2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.providers.basic_provider.BasicSimulator", "configuration"),
     T("qiskit.providers.basic_provider.BasicSimulator", "run_experiment", uncertain=True)],
    "Before: `backend.configuration().n_qubits` -> After: `backend.num_qubits` (providers migration table at 1.3.1). "
    "`run_experiment` has no replacement; use `backend.run(circuits)`.", False, ""))
B.append(BC(
    "The V1 primitive implementations were removed in 2.0 (deprecated in 1.2): Estimator, Sampler, BackendEstimator "
    "and BackendSampler, plus the non-versioned aliases BaseEstimator and BaseSampler (aliases of BaseEstimatorV1 and "
    "BaseSamplerV1). BaseEstimatorV1, BaseSamplerV1 and the result classes remain. Confirmed: all six names are "
    "defined at 1.3.1 (primitives/estimator.py, sampler.py, backend_estimator.py, backend_sampler.py, base/*.py) and "
    "absent as definitions at 2.5.2; primitives/base/__init__.py at 2.5.2 exports only the V1/V2 base classes.",
    [RN + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml @2.5.2"],
    "class_removal", "reference",
    [T("qiskit.primitives.Estimator"), T("qiskit.primitives.Sampler"), T("qiskit.primitives.BackendEstimator"),
     T("qiskit.primitives.BackendSampler"), T("qiskit.primitives.BaseEstimator"), T("qiskit.primitives.BaseSampler")],
    "Before: `Estimator()` -> After: `StatevectorEstimator()` (reference); `Sampler()` -> `StatevectorSampler()`; "
    "`BackendEstimator(backend=b)` -> `BackendEstimatorV2(backend=b)`; `BackendSampler(backend=b)` -> "
    "`BackendSamplerV2(backend=b)`; `BaseEstimator` -> `BaseEstimatorV1`; `BaseSampler` -> `BaseSamplerV1`. The V2 "
    "classes take PUBs in `run`, so the call shape changes as well as the class name.", True,
    "The notes give the class mapping but not the V1 -> V2 run() call translation (the V2 docs in "
    "qiskit/primitives/__init__.py at 2.5.2 describe a migration section). Not transcribed here."))
B.append(BC(
    "The helper functions used only by V1 primitives were removed in 2.0: init_circuit, init_observable and "
    "final_measurement_mapping in qiskit.primitives.utils. Confirmed: all three are defined at 1.3.1 in "
    "primitives/utils.py and have no definition at 2.5.2.",
    [RN + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"),
     T("qiskit.primitives.utils.final_measurement_mapping")],
    "init_circuit(sv) -> `qc = QuantumCircuit(n); qc.initialize(sv)`; init_observable(obs) -> `SparsePauliOp(obs)`; "
    "final_measurement_mapping(qc) -> `qc.layout` with `SparsePauliOp.apply_layout` (note); or mthree's "
    "mthree.utils.final_measurement_mapping.", False, ""))

# ---------- Circuit instruction data model (1.3 deprecation -> 2.0 removal) ----------
B.append(BC(
    "Instruction.condition (the classical-condition attribute) was removed in 2.0, deprecated in 1.3. Gate inherits "
    "it. Confirmed: qiskit/circuit/instruction.py at 1.3.1 defines `condition` as a deprecated property (line 178); at "
    "2.5.2 the Instruction class has no `condition` member.",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml @2.5.2", "qiskit/circuit/instruction.py @1.3.1 (condition property)"],
    "field_removal", "reference",
    [T("qiskit.circuit.Instruction", "condition"), T("qiskit.circuit.Gate", "condition")],
    "Before: `qc.x(0).c_if(0, 1)` -> After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)`. (The note's example "
    "writes `expected.if_test`; the method on the circuit is `qc.if_test`.)", False, ""))
B.append(BC(
    "The c_if and condition_bits methods were removed from Instruction and Gate in 2.0, and InstructionSet.c_if was "
    "removed too; all were deprecated in 1.3. Confirmed: defined at 1.3.1 (instruction.py c_if line 521, "
    "condition_bits line 651; instructionset.py c_if line 110), absent at 2.5.2.",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.circuit.Instruction", "c_if", uncertain=True), T("qiskit.circuit.Instruction", "condition_bits", uncertain=True),
     T("qiskit.circuit.Gate", "c_if", uncertain=True), T("qiskit.circuit.Gate", "condition_bits", uncertain=True),
     T("qiskit.circuit.instructionset.InstructionSet", "c_if", uncertain=True)],
    "Before: `qc.x(0).c_if(0, 1)` -> After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)` (note's example, with "
    "the circuit name corrected).", False,
    "Subclasses of Instruction/Gate that inherit c_if are matched only where the locator traces the receiver to the "
    "class; the subclass coverage is limited to what the resolver can see."))
B.append(BC(
    "Instruction.duration and Instruction.unit (attributes) were removed in 2.0, deprecated in 1.3. Durations now "
    "come only from the BackendV2 Target. Confirmed: defined at 1.3.1 (instruction.py lines 362 and 373, deprecated "
    "properties); absent at 2.5.2. Delay keeps its own duration and unit arguments (circuit/delay.py at 2.5.2), so "
    "Delay.duration is not affected.",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml @2.5.2"],
    "field_removal", "reference",
    [T("qiskit.circuit.Instruction", "duration"), T("qiskit.circuit.Instruction", "unit"),
     T("qiskit.circuit.Gate", "duration"), T("qiskit.circuit.Gate", "unit")],
    "Before: `gate.duration` -> After: `backend.target['x'][(q,)].duration` (Target.instruction properties). To "
    "experiment with a duration, mutate InstructionProperties.duration on a Target (note, in seconds).", False, ""))
B.append(BC(
    "The duration and unit constructor parameters were removed from Instruction and Gate in 2.0. Instruction's "
    "signature changed from (name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None) to "
    "(name, num_qubits, num_clbits, params, label=None), so a positional label moved from index 6 to index 4. Gate "
    "lost the same two keywords. Confirmed in source at both tags (instruction.py line 64 and 59; gate.py line 28 and "
    "29). Gate.__init__ at 1.3.1: label at position 3, then duration and unit.",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml @2.5.2", "qiskit/circuit/instruction.py @1.3.1", "qiskit/circuit/gate.py @1.3.1"],
    "optional_param_removal", "call",
    [T("qiskit.circuit.Instruction", "__init__"), T("qiskit.circuit.Gate", "__init__")],
    "Before: `Gate('g', 1, [], duration=100, unit='ns')` -> After: `Gate('g', 1, [])`; durations are set on the "
    "backend Target. Keywords `label=` remain valid.", False,
    "Subclasses that call super().__init__ with duration/unit are not located: the locator matches direct "
    "constructor calls on these two classes only."))

# ---------- Transpiler passes removed (2.0) ----------
B.append(BC(
    "The deprecated scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures were removed "
    "in 2.0. They are exported from qiskit.transpiler.passes and from the scheduling package at 1.3.1. Confirmed: "
    "their definitions exist at 1.3.1 (scheduling/asap.py, alap.py, dynamical_decoupling.py, alignments/align_measures.py) "
    "and not at 2.5.2 (ASAPSchedule has only a docstring hit).",
    [RN + "2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml @2.5.2"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ASAPSchedule"), T("qiskit.transpiler.passes.ALAPSchedule"),
     T("qiskit.transpiler.passes.DynamicalDecoupling"), T("qiskit.transpiler.passes.AlignMeasures"),
     T("qiskit.transpiler.passes.scheduling.ASAPSchedule"), T("qiskit.transpiler.passes.scheduling.ALAPSchedule"),
     T("qiskit.transpiler.passes.scheduling.DynamicalDecoupling"),
     T("qiskit.transpiler.passes.scheduling.alignments.AlignMeasures")],
    "Before: `ASAPSchedule(durations)` -> After: `ASAPScheduleAnalysis(durations)`; `ALAPSchedule` -> "
    "`ALAPScheduleAnalysis`; `DynamicalDecoupling` -> `PadDynamicalDecoupling`; `AlignMeasures` -> "
    "`ConstrainedReschedule` (the note's mapping).", False, ""))
B.append(BC(
    "The ConvertConditionsToIfOps pass was removed in 2.0; it converted Instruction.condition attributes that no longer "
    "exist. Confirmed: defined at 1.3.1 in transpiler/passes/utils/convert_conditions_to_if_ops.py; absent at 2.5.2.",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml @2.5.2"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ConvertConditionsToIfOps"), T("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps")],
    "Remove the pass from the pipeline and express conditions directly with IfElseOp (`qc.if_test`), as the note says.",
    True, "The note gives no code for converting a particular pipeline; the rewrite depends on the circuit."))
B.append(BC(
    "The StochasticSwap routing pass and its built-in routing stage name 'stochastic' were removed in 2.0 "
    "(deprecated in 1.3). Confirmed: defined at 1.3.1 (routing/stochastic_swap.py) and absent at 2.5.2.",
    [RN + "2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml @2.5.2"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.StochasticSwap"), T("qiskit.transpiler.passes.routing.StochasticSwap")],
    "Before: `transpile(qc, routing_method='stochastic', ...)` -> After: `transpile(qc, routing_method='sabre', ...)`; "
    "the note's example uses SabreSwap.", False, ""))
B.append(BC(
    "The CXCancellation pass was removed in 2.0 (deprecated in favour of InverseCancellation). Confirmed: defined at "
    "1.3.1 in optimization/cx_cancellation.py and absent at 2.5.2.",
    [RN + "2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml @2.5.2"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.CXCancellation"), T("qiskit.transpiler.passes.optimization.CXCancellation")],
    "Before: `CXCancellation()` -> After: `InverseCancellation([CXGate()])`, which the note calls fully equivalent.",
    False, ""))
B.append(BC(
    "The pulse and calibration transpiler passes were removed in 2.0: PulseGates, ValidatePulseGates, "
    "RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition and the "
    "rzx_templates function. Confirmed: defined at 1.3.1 (calibration/*.py, scheduling/alignments/pulse_gate_validation.py, "
    "optimization/echo_rzx_weyl_decomposition.py) and absent at 2.5.2. NoramlizeRXAngle (sic) is not defined at 1.3.1 "
    "and is not listed.",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml @2.5.2"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.PulseGates"), T("qiskit.transpiler.passes.ValidatePulseGates"),
     T("qiskit.transpiler.passes.RXCalibrationBuilder"), T("qiskit.transpiler.passes.RZXCalibrationBuilder"),
     T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"), T("qiskit.transpiler.passes.EchoRZXWeylDecomposition"),
     T("qiskit.transpiler.passes.rzx_templates"), T("qiskit.transpiler.passes.calibration.PulseGates"),
     T("qiskit.transpiler.passes.calibration.RXCalibrationBuilder"),
     T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilder"),
     T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilderNoEcho"),
     T("qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition")],
    "No replacement in the notes. Delete these passes from custom pipelines; calibration-based gate "
    "implementations must be dropped with the pulse support.", True,
    "The note lists the removals but gives no replacement; the client decides what to do with calibrated gates."))

# ---------- transpile / preset pass manager arguments (2.0) ----------
B.append(BC(
    "transpile, generate_preset_pass_manager, PassManagerConfig and Target.from_configuration lost pulse and timing "
    "arguments in 2.0: inst_map (in transpile, generate_preset_pass_manager, PassManagerConfig, "
    "Target.from_configuration), backend_properties (in transpile, PassManagerConfig, "
    "generate_preset_pass_manager, generate_routing_passmanager, generate_translation_passmanager, Target.from_configuration) "
    "and instruction_durations and timing_constraints (transpile, generate_preset_pass_manager, PassManagerConfig, "
    "Target.from_configuration). Confirmed in source: transpile at 1.3.1 has inst_map (pos 3), backend_properties (5), "
    "instruction_durations (11), timing_constraints (14); at 2.5.2 those four are absent. generate_preset_pass_manager "
    "and PassManagerConfig show the same removals. Keyword use breaks at once; positional use is not covered by any "
    "single filter (see argFilters rule).",
    [RN + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml @2.5.2", RN + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml @2.5.2",
     RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml @2.5.2", "qiskit/compiler/transpiler.py @1.3.1 and @2.5.2"],
    "optional_param_removal", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.generate_preset_pass_manager"),
     T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
     T("qiskit.transpiler.PassManagerConfig", "__init__"), T("qiskit.transpiler.Target", "from_configuration")],
    "Before: `transpile(qc, backend, instruction_durations=d)` -> After: `transpile(qc, target=Target.from_configuration(..., "
    "instruction_durations=d))` (the note's example). For backend_properties and inst_map, pass `backend=` or `target=` "
    "and drop the argument.", False,
    "No argFilters: the removed names are keyword-only in practice but can be passed positionally, and no single "
    "filter covers both. The locator reports every transpile call, so the repair pass must check arguments."))
B.append(BC(
    "generate_routing_passmanager lost its backend_properties parameter in 2.0 and its seed_transpiler default changed "
    "from None to -1 in the same release. The seed now only configures VF2PostLayout, which is randomised by default. "
    "Confirmed: at 1.3.1 seed_transpiler is positional index 5 with default None; at 2.5.2 it is index 4 with default -1, "
    "and backend_properties (index 4 at 1.3.1) is absent.",
    [RN + "2.0/vf2-order-3ef2b4ca5ebd0588.yaml @2.5.2", "qiskit/transpiler/preset_passmanagers/common.py @1.3.1 and @2.5.2"],
    "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager"),
     T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    "To keep the old behaviour pass `seed_transpiler=None` explicitly (the note's stated restore). Drop any "
    "backend_properties argument.", False, "",
    {"omits": [{"name": "seed_transpiler", "position": 5}]}))
B.append(BC(
    "PadDelay now needs either a target or durations, because the durations used to come from Instruction.duration "
    "(removed in 2.0). A pass built with neither now errors when it runs. Confirmed: PadDelay.__init__ at 2.5.2 has target and durations "
    "as optional parameters (defaults None), so the requirement is checked at runtime.",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml @2.5.2", "qiskit/transpiler/passes/scheduling/padding/pad_delay.py @2.5.2"],
    None, "call", [T("qiskit.transpiler.passes.PadDelay", "__init__"), T("qiskit.transpiler.passes.scheduling.PadDelay", "__init__")],
    "Before: `PadDelay()` -> After: `PadDelay(target=backend.target)` or `PadDelay(durations=InstructionDurations(...))`.",
    False, "", {"omits": [{"name": "target", "position": 2}, {"name": "durations", "position": 3}]}))
B.append(BC(
    "PadDynamicalDecoupling now needs either a target or durations (same reason as PadDelay). A pass built with "
    "neither now errors when it runs. Confirmed: PadDynamicalDecoupling.__init__ at 1.3.1 and 2.5.2 both take durations (index 1) and target "
    "(index 8) as optional parameters; the requirement is runtime.",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml @2.5.2", "qiskit/transpiler/passes/scheduling/padding/dynamical_decoupling.py @2.5.2"],
    None, "call", [T("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__"),
                   T("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling", "__init__")],
    "Before: `PadDynamicalDecoupling(dd_sequence=seq)` -> After: `PadDynamicalDecoupling(target=backend.target, "
    "dd_sequence=seq)`, or pass durations.", False, "",
    {"omits": [{"name": "durations", "position": 1}, {"name": "target", "position": 8}]}))
B.append(BC(
    "The default routing and translation plugin name 'default' is reserved for the built-in plugin. In 2.0 it is an "
    "alias for sabre (routing) and translator (translation), so the default pipeline's algorithms may change over the "
    "2.x series. Confirmed as a behaviour change: the notes state the defaults, and the source keeps routing_method and "
    "translation_method optional.",
    [RN + "2.0/default-routing-e63e1bf5a1a78891.yaml @2.5.2", RN + "2.0/default-translation-stage-9d0335e354751af0.yaml @2.5.2"],
    None, "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "To keep the 1.x behaviour: `transpile(qc, routing_method='sabre', translation_method='translator')` (the note's "
    "explicit setting).", False,
    "Behaviour, not a signature: any transpile call may change output. Locates all transpile calls."))
B.append(BC(
    "transpile and generate_preset_pass_manager now warn (UserWarning) when coupling_map and/or basis_gates are passed "
    "with a backend, and raise ValueError when a 3+-qubit gate is in backend/basis_gates with a custom coupling map. "
    "Custom basis gates through the old basis argument raise ValueError. Confirmed in the 2.0 note; the 2.5.2 transpile "
    "docstring describes the priority table.",
    [RN + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml @2.5.2"],
    None, "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.transpiler.generate_preset_pass_manager")],
    "Pass a single `target=` that combines the constraints, as the note recommends, instead of backend plus "
    "coupling_map/basis_gates.", False,
    "Behaviour: no argument filter can express 'backend plus coupling_map' without positional misses."))
B.append(BC(
    "The VF2Layout and VF2PostLayout max_trials argument now has little effect as a runtime limit (2.3): it only counts "
    "complete layouts that improve the error rate. call_limit is the deterministic limit. Confirmed in the 2.3 note.",
    [RN + "2.3/vf2-updates-51c215bb041f2c0f.yaml @2.5.2", RN + "2.3/reduce-vf2post-limits-6a6ff25491f8ac4f.yaml @2.5.2"],
    None, "call",
    [T("qiskit.transpiler.passes.VF2Layout", "__init__"), T("qiskit.transpiler.passes.VF2PostLayout", "__init__")],
    "Before: `VF2Layout(target, max_trials=100)` -> After: `VF2Layout(target, call_limit=...)`; the note names call_limit as "
    "the runtime limiter.", False, "Behaviour only; a limit that worked before may run longer or stop at other points."))
B.append(BC(
    "CSPLayout changed its use of the random number generator (2.4), so for a fixed seed it may return different "
    "layouts than 1.x. Seeds are not guaranteed across releases. Confirmed in the 2.4 note.",
    [RN + "2.4/csplayout-seed-change-907ae581a22ed14a.yaml @2.5.2"],
    None, "call", [T("qiskit.transpiler.passes.CSPLayout", "__init__"), T("qiskit.transpiler.passes.layout.CSPLayout", "__init__")],
    "No code change. To keep exact results, record the layout with qpy.dump from the old release and load it with the "
    "new one (note).", True,
    "A reproducibility change, not an API change. The note gives no equivalent-output guarantee."))
B.append(BC(
    "DAGCircuit.control_flow_op_nodes() now always returns a list, even when empty (2.0). Previously it returned None "
    "when there were none. Code that tests `is None` breaks. Confirmed in the 2.0 note; 2.5.2 call sites use `or []` "
    "to tolerate the old contract.",
    [RN + "2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml @2.5.2", "qiskit/transpiler/passes/optimization/contract_idle_wires_in_control_flow.py @2.5.2"],
    None, "call", [T("qiskit.dagcircuit.DAGCircuit", "control_flow_op_nodes", uncertain=True)],
    "Before: `if dag.control_flow_op_nodes() is None:` -> After: `if not dag.control_flow_op_nodes():` (note's example).",
    False, ""))
B.append(BC(
    "The SolovayKitaev pass default recursion_degree rose from 3 to 5 in 2.1 (the note's 'reps=5'; the parameter in source "
    "is recursion_degree), and depth=12 was added as a keyword-only parameter. Confirmed by AST signature: 1.3.1 "
    "recursion_degree=3 at index 1; 2.5.2 recursion_degree=5 at index 1 plus depth=12 kw-only. The basis approximation "
    "file format also changed (2.1 added a Rust format; 2.4 changed save/load compatibility).",
    [RN + "2.1/sk-rust-cfd5b85115e7e858.yaml @2.5.2", RN + "2.4/upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml @2.5.2"],
    "default_value_change", "call",
    [T("qiskit.transpiler.passes.SolovayKitaev", "__init__"), T("qiskit.transpiler.passes.synthesis.SolovayKitaev", "__init__")],
    "To keep the old depth, pass `recursion_degree=3` explicitly. Basis approximation files saved by Qiskit 2.3 or "
    "earlier are not readable in 2.4+ (note). Files from 2.0 remain loadable: the legacy .npy format is still accepted.",
    False, "", {"omits": [{"name": "recursion_degree", "position": 1}]}))
B.append(BC(
    "qs_decomposition's opt_a1 and opt_a2 defaults changed from True to None in 2.2; None now picks the optimal value by "
    "whether the input is controlled, which changes CX counts. Confirmed by AST signature: 1.3.1 opt_a1=True (index 1), "
    "opt_a2=True (index 2); 2.5.2 both None.",
    [RN + "2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml @2.5.2", "qiskit/synthesis/unitary/qsd.py @1.3.1 and @2.5.2"],
    "default_value_change", "call", [T("qiskit.synthesis.qs_decomposition")],
    "To keep the old behaviour pass `opt_a1=True, opt_a2=True` explicitly (note).", False,
    "Two parameters changed, so one omits filter is not sound (a call omitting only one of them is still affected)."))
B.append(BC(
    "ProductFormula's atomic_evolution callable changed signature in 2.0: it was atomic_evolution(operator, time) and "
    "returned a circuit; it is now atomic_evolution(circuit, operator, time) and must append to the given circuit. "
    "Confirmed: at 1.3.1 product_formula.py calls `atomic_evolution(operator, time)` and wraps the result; at 2.5.2 it "
    "calls `self.atomic_evolution(circuit, operator, time=1)`, and wrap_custom_atomic_evolution does not adapt the "
    "2-argument form. A new keyword atomic_evolution_sparse_observable was added (default False: PendingDeprecationWarning, "
    "SparseObservable converted to SparsePauliOp).",
    [RN + "2.0/fixes_13858-2dacfc0431c1a6ea.yaml @2.5.2", "qiskit/synthesis/evolution/product_formula.py @1.3.1 and @2.5.2"],
    None, "call",
    [T("qiskit.synthesis.evolution.ProductFormula", "__init__"), T("qiskit.synthesis.evolution.LieTrotter", "__init__"),
     T("qiskit.synthesis.evolution.SuzukiTrotter", "__init__"), T("qiskit.synthesis.evolution.QDrift", "__init__")],
    "Before: `def my_evo(operator, time): return circuit` -> After: `def my_evo(circuit, operator, time): circuit.compose(...)` "
    "or equivalent in-place append (the note: 'takes in an existing circuit and should append the evolution').", False,
    "The constructor match is on the class call, not on the callable's definition; the repair step must look for "
    "custom atomic_evolution callables."))
B.append(BC(
    "Gate.control(annotated=True) no longer returns an AnnotatedOperation for gates that have a native controlled class "
    "(2.3). Native controlled gates are returned instead (H, S, Sdg, U3, Y, Z, SX, RX, RY, RZ, Swap, CZ, double-Z, Phase, "
    "CPhase, MCPhase, U1, CU1, MCU1, MCMT). Code that tests isinstance(op, AnnotatedOperation) breaks. Confirmed in source "
    "(gate.py control at 2.5.2 with the deprecation of annotated=None).",
    [RN + "2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml @2.5.2", "qiskit/circuit/gate.py @2.5.2 (deprecate_arg annotated)"],
    None, "call", [T("qiskit.circuit.Gate", "control")],
    "Before: `op = gate.control(1, annotated=True)`, then test `isinstance(op, AnnotatedOperation)` -> After: test for the native "
    "class, or pass annotated=False where ControlledGate is wanted. The 2.5.2 source deprecates annotated=None (use "
    "explicit True or False).", True,
    "The note does not say which return type callers should expect; the client's check decides the fix."))
B.append(BC(
    "CircuitInstruction.params no longer contains the matrix for a UnitaryGate operation (2.0): the matrix is no longer "
    "treated as a parameter. Code that reads inst.params to get the unitary breaks.",
    [RN + "2.0/unitary-gate-rs-e51f0928d053accd.yaml @2.5.2"],
    None, "read", [T("qiskit.circuit.CircuitInstruction", "params")],
    "Before: `inst.params[0]` (the matrix) -> After: `inst.operation.params` for UnitaryGate, or `inst.matrix`, as the note says.",
    False, "The member name 'params' is generic. Matches are all reads on traced CircuitInstruction receivers."))
B.append(BC(
    "The circuit definitions of HalfAdderGate and ModularAdderGate changed in 2.1 and 2.2. HalfAdderGate now uses "
    "adder_ripple_r25 and ModularAdderGate uses adder_modular_v17; the notes give adder_qft_d00 as the way to get the old "
    "definition. Confirmed: all three adder functions exist at 2.5.2 (synthesis/arithmetic/adders).",
    [RN + "2.1/add-new-half-adder-6532be58252b2a86.yaml @2.5.2", RN + "2.2/VanRentergem_modular_adder-957957b56b8e57fb.yaml @2.5.2"],
    None, "reference", [T("qiskit.circuit.library.HalfAdderGate"), T("qiskit.circuit.library.ModularAdderGate")],
    "To reproduce the old circuit: use `qiskit.synthesis.arithmetic.adders.adder_qft_d00` for the definition (note).",
    False, "Silent circuit change (different gate counts); no API breaks."))
B.append(BC(
    "The excitation_preserving circuit and ExcitationPreserving class now use one XXPlusYYGate where they used RXXGate "
    "followed by RYYGate (2.1). The circuit structure and gate counts change. Confirmed in the 2.1 note.",
    [RN + "2.1/excitation-preserving-xx-plus-yy-7c72028cd09f9d04.yaml @2.5.2"],
    None, "reference", [T("qiskit.circuit.library.ExcitationPreserving"), T("qiskit.circuit.library.excitation_preserving")],
    "No migration given. Code that checks gate names (rxx/ryy) must accept xx_plus_yy.", True,
    "The note states the structural change only; no code migration is in the notes."))
B.append(BC(
    "QuantumCircuit.measure_active() names its classical register 'meas' (2.0) instead of 'measure', to avoid an OpenQASM "
    "reserved word. Code that looks the register up by name breaks. Confirmed: quantumcircuit.py at 2.5.2 uses 'meas' "
    "for this register (line 4607).",
    [RN + "2.0/closes_12345-2356fd2d919e3f4a.yaml @2.5.2"],
    None, "call", [T("qiskit.circuit.QuantumCircuit", "measure_active", uncertain=True), T("qiskit.QuantumCircuit", "measure_active", uncertain=True)],
    "Before: `qc.cregs[0].name == 'measure'` -> After: `== 'meas'`.", False, ""))
B.append(BC(
    "BlueprintCircuit.copy_empty_like() returns a plain QuantumCircuit (2.0), not a BlueprintCircuit, so the result is no "
    "longer a blueprint. BlueprintCircuit.copy() still returns a BlueprintCircuit. Confirmed in "
    "qiskit/circuit/library/blueprintcircuit.py at 2.5.2 (return annotation QuantumCircuit).",
    [RN + "2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml @2.5.2", "qiskit/circuit/library/blueprintcircuit.py @2.5.2"],
    None, "call", [T("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like")],
    "Before: `isinstance(bc.copy_empty_like(), BlueprintCircuit)` -> After: call `bc.copy()` where a BlueprintCircuit is "
    "needed (note).", False, ""))
B.append(BC(
    "SparsePauliOp.assign_parameters sets coeffs to complex dtype when all parameters are bound to numbers (2.2). Code "
    "that relied on a real dtype breaks. Confirmed in the 2.2 note.",
    [RN + "2.2/sparsepauliop-assign_parameters-dtype-c0fef1f957beb1b2.yaml @2.5.2"],
    None, "call", [T("qiskit.quantum_info.SparsePauliOp", "assign_parameters")],
    "No migration in the notes. Cast explicitly where a real dtype is needed.", True,
    "The note states the dtype change; the cast the client needs depends on its use."))
B.append(BC(
    "Qiskit's internal QuantumCircuit helpers cast, cbit_argument_conversion, qbit_argument_conversion, cls_instances and "
    "cls_prefix were removed in 2.0 after deprecation in 1.2. Confirmed: defined on QuantumCircuit at 1.3.1; no def at 2.5.2 "
    "(cast exists only as expr.cast in classical/expr).",
    [RN + "2.0/remove-circuit-cruft-30740668cf2f04e0.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "cast"), T("qiskit.circuit.QuantumCircuit", "cbit_argument_conversion", uncertain=True),
     T("qiskit.circuit.QuantumCircuit", "qbit_argument_conversion", uncertain=True),
     T("qiskit.circuit.QuantumCircuit", "cls_instances", uncertain=True), T("qiskit.circuit.QuantumCircuit", "cls_prefix", uncertain=True)],
    "No replacement; the note says these were internal and never public API.", True,
    "Removal confirmed from source; the note says no replacement exists. Whether a client calls them is the client's question."))
B.append(BC(
    "The qiskit.circuit.add_control module (add_control function) was removed in 2.0. The function is now private in "
    "_add_control.py. Confirmed: circuit/add_control.py at 1.3.1 and absent at 2.5.2 (_add_control.py exists).",
    [RN + "2.0/private-add_control-2367872c0f7136c4.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.circuit.add_control.add_control"), T("qiskit.circuit.add_control")],
    "Before: `add_control(SomeGate(...), ...)` -> After: `SomeGate(...).control(...)` (Gate.control), as the note says.",
    False, ""))
B.append(BC(
    "The classicalfunction module was removed in 2.0 with classical_function, BooleanExpression and ClassicalFunction "
    "(it depended on the tweedledum library). Confirmed: qiskit/circuit/classicalfunction defines 8 files at 1.3.1, "
    "none at 2.5.2.",
    [RN + "2.0/remove_classical_function-7d9057bc5c77d268.yaml @2.5.2", RN + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml @2.5.2"],
    None, "import", [T("qiskit.circuit.classicalfunction")],
    "Before: `@classical_function` / `BooleanExpression.from_string(...)` -> After: PhaseOracleGate or BitFlipOracleGate "
    "(qiskit.circuit.library), as the note says.", True,
    "The note names the replacement classes but not a line-by-line mapping from BooleanExpression methods."))
B.append(BC(
    "PhaseOracle's synthesizer parameter was removed in 2.0, and expression accepts only a string. var_order moved to "
    "index 2. Confirmed by AST signature: 1.3.1 (expression, synthesizer=None, var_order=None); 2.5.2 (expression, "
    "var_order=None).",
    [RN + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml @2.5.2", "qiskit/circuit/library/phase_oracle.py @1.3.1 and @2.5.2"],
    "optional_param_removal", "call", [T("qiskit.circuit.library.PhaseOracle", "__init__")],
    "Before: `PhaseOracle(expr, synthesizer=s)` -> After: `PhaseOracle(expr)`. The synthesis choice moves to "
    "BitFlipOracleGate (note).", False,
    "No argFilter: the synthesizer can also be passed positionally (index 2), which keyword filters would miss."))
B.append(BC(
    "The qiskit.result.mitigation package was removed in 2.0 after deprecation in 1.3: LocalReadoutMitigator, "
    "CorrelatedReadoutMitigator and utils. Confirmed: result/mitigation has 5 files at 1.3.1 and 0 at 2.5.2.",
    [RN + "2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml @2.5.2"],
    "class_removal", "reference",
    [T("qiskit.result.LocalReadoutMitigator"), T("qiskit.result.CorrelatedReadoutMitigator"), T("qiskit.result.BaseReadoutMitigator"),
     T("qiskit.result.mitigation")],
    "No replacement in Qiskit: the note points to the mthree package (qiskit-addon-mthree).", False,
    "BaseReadoutMitigator was exported at 1.3.1; the note does not name it, but its module is removed too."))
B.append(BC(
    "The deprecated decorators deprecate_function and deprecate_arguments were removed from qiskit.utils in 2.0 "
    "(deprecated since 0.24). Replacements: deprecate_func and deprecate_arg. Confirmed: both are exported from qiskit.utils "
    "at 1.3.1 and not at 2.5.2; deprecate_func is exported at 2.5.2.",
    [RN + "2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments")],
    "Before: `@deprecate_function(...)` -> After: `@deprecate_func(...)`; `@deprecate_arguments(...)` -> `@deprecate_arg(...)`.",
    False, ""))
ENV.append(BC(
    "Python 3.9 is no longer supported (2.3 raised the minimum to 3.10; 1.3.1 required >=3.9). Confirmed: pyproject.toml "
    "requires-python >=3.10 at 2.5.2; >=3.9 at 1.3.1.",
    [RN + "2.3/drop-python3.9-6aedf82b4aa9ad54.yaml @2.5.2", "pyproject.toml @1.3.1 and @2.5.2"],
    None, "environment", None, "Upgrade the client's runtime to Python 3.10 or newer.", False, ""))
ENV.append(BC(
    "Qiskit 2.0 requires a 64-bit platform: 32-bit Linux (i686) and 32-bit Windows are no longer supported, with no "
    "published wheels. Confirmed: pyproject.toml cibuildwheel skip list at 2.5.2 includes *-win32 and *_i686.",
    [RN + "2.0/64-bit-only-4132f330ec7804b3.yaml @2.5.2", "pyproject.toml @2.5.2"],
    None, "environment", None, "Run the client on a 64-bit platform.", False, ""))
ENV.append(BC(
    "NumPy must be >=2.0 and SciPy >=1.14 (2.5 policy, SPEC 0). 1.3.1 accepted numpy>=1.17,<3 and scipy>=1.5. "
    "Confirmed in requirements.txt at both tags.",
    [RN + "2.5/bump-numpy-1d0810023b17c90c.yaml @2.5.2", RN + "2.5/numpy-policy-97fd8af2da27715b.yaml @2.5.2", "requirements.txt @2.5.2"],
    None, "environment", None, "Raise the client's numpy and scipy pins to numpy>=2.0 and scipy>=1.14.", False, ""))
ENV.append(BC(
    "sympy is no longer a required dependency (2.1). Functions that need it raise MissingOptionalLibrary when sympy is "
    "absent: ParameterExpression.sympify, array_to_latex, Operator.draw, TemplateOptimization, and SparsePauliOp.simplify "
    "with parameterised coefficients. Confirmed: requirements.txt at 1.3.1 lists sympy>=1.3; absent at 2.5.2.",
    [RN + "2.1/no-sympy-19687d5ca814042c.yaml @2.5.2", RN + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml @2.5.2", "requirements.txt @1.3.1 and @2.5.2"],
    None, "environment", None, "Install sympy explicitly if the client uses any of those functions.", False, ""))
ENV.append(BC(
    "symengine is no longer a required dependency (2.1): the internal ParameterExpression engine is Rust-based. It is still "
    "needed to load QPY versions 10-12 (symengine 0.11 or 0.13), and QPY versions 1-12 need sympy for ParameterExpression "
    "encoding. Confirmed: requirements.txt at 1.3.1 lists symengine>=0.11,<0.14; absent at 2.5.2.",
    [RN + "2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml @2.5.2", RN + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml @2.5.2"],
    None, "environment", None, "Install symengine (0.11 or 0.13) only if the client loads QPY 10-12 payloads.", False, ""))
ENV.append(BC(
    "python-dateutil is no longer a dependency of Qiskit (2.1). Confirmed: listed in requirements.txt at 1.3.1, absent at 2.5.2.",
    [RN + "2.1/no-dateutil-ca2ca5f5a75fbb22.yaml @2.5.2", "requirements.txt @1.3.1 and @2.5.2"],
    None, "environment", None, "Install python-dateutil directly if the client imports it.", False, ""))
ENV.append(BC(
    "The Linux build moved to the manylinux_2_28 image (2.4): the glibc floor is 2.28 (was 2.17). Confirmed in "
    "pyproject.toml cibuildwheel at 2.5.2 (manylinux_2_28).",
    [RN + "2.4/bump-manylinux-1e139c60ca73b7b4.yaml @2.5.2", "pyproject.toml @2.5.2"],
    None, "environment", None, "Run Linux hosts with glibc 2.28 or newer.", False, ""))

# ---------- Pulse leftovers on BackendV2, circuits, Target, GenericBackendV2 ----------
B.append(BC(
    "BackendV2's pulse-channel methods were removed in 2.0 with Pulse: instruction_schedule_map, drive_channel, "
    "measure_channel, acquire_channel and control_channel. Confirmed: all five are defined on BackendV2 at 1.3.1 and "
    "have no definition at 2.5.2.",
    [RN + "2.0/remove-pulse-eb43f66499092489.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.providers.BackendV2", "instruction_schedule_map", uncertain=True),
     T("qiskit.providers.BackendV2", "drive_channel", uncertain=True),
     T("qiskit.providers.BackendV2", "measure_channel", uncertain=True),
     T("qiskit.providers.BackendV2", "acquire_channel", uncertain=True),
     T("qiskit.providers.BackendV2", "control_channel", uncertain=True)],
    "No replacement in the notes. Code that picks pulse channels for a qubit must be removed with the pulse code.",
    True, "The note removes the methods but gives no channel-free equivalent."))
B.append(BC(
    "QuantumCircuit.calibrations (the per-circuit pulse calibration table) was removed in 2.0 with Pulse. Confirmed: "
    "defined on QuantumCircuit at 1.3.1 (quantumcircuit.py) and not at 2.5.2.",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml @2.5.2"],
    "field_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "calibrations", uncertain=True), T("qiskit.QuantumCircuit", "calibrations", uncertain=True)],
    "No replacement; remove reads and writes of circuit.calibrations.", True,
    "The note removes the attribute with no replacement."))
B.append(BC(
    "QuantumCircuit.has_calibration_for and QuantumCircuit.add_calibration were removed in 2.0 with Pulse. Confirmed: "
    "both are defined on QuantumCircuit at 1.3.1 and not at 2.5.2.",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "has_calibration_for", uncertain=True), T("qiskit.circuit.QuantumCircuit", "add_calibration", uncertain=True),
     T("qiskit.QuantumCircuit", "has_calibration_for", uncertain=True), T("qiskit.QuantumCircuit", "add_calibration", uncertain=True)],
    "No replacement; delete the calibration calls and rely on the BackendV2 Target for durations and errors.", True,
    "The note removes the methods with no replacement."))
B.append(BC(
    "Target's calibration API was removed in 2.0 with Pulse: has_calibration, get_calibration, instruction_schedule_map, "
    "update_from_instruction_schedule_map, and target_to_backend_properties (the last is in the BackendV1 cleanup note). "
    "Confirmed: all five are defined at 1.3.1 in transpiler/target.py and absent at 2.5.2.",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml @2.5.2", RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml @2.5.2"],
    "method_removal", "reference",
    [T("qiskit.transpiler.Target", "has_calibration", uncertain=True), T("qiskit.transpiler.Target", "get_calibration", uncertain=True),
     T("qiskit.transpiler.Target", "instruction_schedule_map", uncertain=True),
     T("qiskit.transpiler.Target", "update_from_instruction_schedule_map", uncertain=True),
     T("qiskit.transpiler.Target", "target_to_backend_properties", uncertain=True)],
    "No replacement; remove calibration handling from the Target and use the Target's durations and errors.", True,
    "The notes remove the methods with no replacement."))
B.append(BC(
    "InstructionProperties no longer takes a calibration argument (2.0, Pulse removal). Its constructor was "
    "(duration, error, calibration) and is now (duration, error). Confirmed by AST signature at both tags.",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml @2.5.2", "qiskit/transpiler/target.py @1.3.1 and @2.5.2"],
    "optional_param_removal", "call", [T("qiskit.transpiler.InstructionProperties", "__init__")],
    "Before: `InstructionProperties(duration, error, calibration=s)` -> After: `InstructionProperties(duration, error)`.",
    False, ""))
B.append(BC(
    "GenericBackendV2 no longer accepts calibrate_instructions (keyword-only, 2.0 Pulse removal): it was used to attach "
    "custom pulse calibrations. Confirmed by AST signature: 1.3.1 keyword-only list includes calibrate_instructions; 2.5.2 does not.",
    [RN + "2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml @2.5.2", "qiskit/providers/fake_provider/generic_backend_v2.py @1.3.1 and @2.5.2"],
    "optional_param_removal", "call", [T("qiskit.providers.fake_provider.GenericBackendV2", "__init__")],
    "Before: `GenericBackendV2(n, calibrate_instructions=s)` -> After: `GenericBackendV2(n)`; no replacement for calibrations.",
    False, "", {"keywords": ["calibrate_instructions"]}))
B.append(BC(
    "GenericBackendV2 no longer accepts pulse_channels (keyword-only, 2.0 Pulse removal). A dt keyword was added in the same "
    "release. Confirmed by AST signature: 1.3.1 keyword-only list includes pulse_channels; 2.5.2 does not.",
    [RN + "2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml @2.5.2", "qiskit/providers/fake_provider/generic_backend_v2.py @1.3.1 and @2.5.2"],
    "optional_param_removal", "call", [T("qiskit.providers.fake_provider.GenericBackendV2", "__init__")],
    "Before: `GenericBackendV2(n, pulse_channels=False)` -> After: `GenericBackendV2(n)`.", False, "",
    {"keywords": ["pulse_channels"]}))

# ---------- Behaviour changes found in the release notes ----------
B.append(BC(
    "timeline_drawer (qiskit.visualization) now requires target: it raises VisualizationError when target is None, because "
    "instruction durations are no longer on the circuit (2.0). Confirmed: visualization/timeline/interface.py at 2.5.2 raises "
    "when target is None; the signature is unchanged (target at index 12 at both tags).",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml @2.5.2", "qiskit/visualization/timeline/interface.py @2.5.2"],
    None, "call", [T("qiskit.visualization.timeline_drawer")],
    "Before: `timeline_drawer(qc)` -> After: `timeline_drawer(qc, target=backend.target)` (the usage in the 2.5.2 docstrings).",
    False, "", {"omits": [{"name": "target", "position": 12}]}))
B.append(BC(
    "circuit drawers: idle_wires now defaults to 'auto' (2.0). When the circuit has a layout, idle wires are hidden; otherwise "
    "they are shown as before. Drawn output changes for laid-out circuits. Confirmed by AST signature: idle_wires is at index "
    "10 with default None at both tags; the note gives the 'auto' behaviour.",
    [RN + "2.0/closes_12361-d3ea2c442a4a74a7.yaml @2.5.2", "qiskit/visualization/circuit/circuit_visualization.py @1.3.1 and @2.5.2"],
    None, "call", [T("qiskit.visualization.circuit_drawer")],
    "To keep the old output, pass `idle_wires=True` explicitly (note).", False, "",
    {"omits": [{"name": "idle_wires", "position": 10}]}))
B.append(BC(
    "qpy.dump now emits only QPY version 13 or 14 (QPY_COMPATIBILITY_VERSION raised from 10 to 13 in 2.0); QPY version 17 "
    "with SPARSE_OBSERVABLE payloads was added in 2.3, so older Qiskit releases cannot load those payloads. Confirmed in "
    "qiskit/qpy/common.py: 1.3.1 (QPY_VERSION 13, compatibility 10); 2.5.2 (QPY_VERSION 17, compatibility 13).",
    [RN + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml @2.5.2", RN + "2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml @2.5.2",
     "qiskit/qpy/common.py @1.3.1 and @2.5.2"],
    None, "call", [T("qiskit.qpy.dump")],
    "To write payloads that an older Qiskit can read, dump with an explicit `version=` in the supported range, or keep those "
    "readers on a Qiskit release that can load QPY 13+ (note: QPY 13 is readable by Qiskit 1.3 and 1.4).", True,
    "The note does not give the exact older-reader matrix; the client must confirm which readers it supports."))
B.append(BC(
    "qasm3 export of a for-loop now includes an explicit type on the iterator variable (2.4), per the OpenQASM 3 spec. Text "
    "comparisons of exported OpenQASM 3 output change. Confirmed in the 2.4 note.",
    [RN + "2.4/fix_qasm3_export_for_loop-23429092276a53fa.yaml @2.5.2"],
    None, "call", [T("qiskit.qasm3.dumps")],
    "No code change needed for parsers; update any expected-output strings that compare exported text.", False, ""))
B.append(BC(
    "HighLevelSynthesis, with neither a target nor basis_gates given (2.0), synthesises annotated operations with fewer "
    "layers of wrapping than before. Circuit structure changes. Confirmed in the 2.0 note.",
    [RN + "2.0/improve-hls-pass-620389dde24e9707.yaml @2.5.2"],
    None, "call", [T("qiskit.transpiler.passes.HighLevelSynthesis", "__init__")],
    "No migration given; compare the output if the structure matters.", True,
    "The note states the structural change only; it gives no code migration."))
B.append(BC(
    "Plugins for the translation stage of the preset pass managers must now respect gate directionality in the Target (2.0). "
    "The preset managers no longer add the fix-up passes for a custom translation plugin, so a plugin that does not guarantee "
    "direction produces invalid output. Confirmed: PassManagerStagePlugin is defined at 2.5.2 in preset_passmanagers/plugin.py.",
    [RN + "2.0/translation-direction-40059e267f77e178.yaml @2.5.2", "qiskit/transpiler/preset_passmanagers/plugin.py @2.5.2"],
    None, "subclass", [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
    "Before: a translation plugin's pass_manager() returns the pipeline without direction fix-ups -> After: append "
    "`GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)` to the pipeline (note's example).",
    False, ""))

ALL = B + ENV
for i, bc in enumerate(ALL):
    bc["_id"] = i

# ---- write candidate list: every candidate with an Id, kept or dropped ----
def clean(bc, idx):
    out = {"Id": idx}
    for k in ["BC_description", "Reference", "bc_type", "Changed_object", "Adaptation_method", "RequireInfoFlag", "RequireInfo"]:
        out[k] = bc[k]
    return out

cands = [clean(bc, bc["_id"]) for bc in ALL]
json.dump({"breaking_changes": cands}, open(OUT, "w"), indent=2, ensure_ascii=False)
print("candidates:", len(cands), "entries with targets:", sum(1 for c in cands if c["Changed_object"].get("targets") is not None))
