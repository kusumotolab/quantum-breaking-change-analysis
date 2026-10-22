"""Write bc_candidate_list.json (mined draft) from the hand-authored BC table below.

Every entry was checked against the library clone at 1.1.2 and 2.3.1 (see mining_notes.md).
Run with: python -I build_bc.py
"""
import json
import os

WORK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REL = "releasenotes/notes"


def T(fqn):
    return {"fqn": fqn, "member": None}


def M(fqn, member, uncertain=False):
    # transform_targets requires `uncertain` to be stated on every member target
    return {"fqn": fqn, "member": member, "uncertain": bool(uncertain)}


def bc(desc, refs, bc_type, otype, targets=None, adapt="", req=False, req_info="", arg=None):
    obj = {"type": otype}
    if targets is not None:
        obj["targets"] = targets
    if arg is not None:
        obj["argFilters"] = arg
    return {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": obj,
        "Adaptation_method": adapt,
        "RequireInfoFlag": req,
        "RequireInfo": req_info,
    }


N = "1.1.2 -> 2.3.1"
B = []

# ---- 2.0 removals: providers / BackendV1 workflow -----------------------------------
B.append(bc(
    "BackendV1 base class, BackendV2Converter and the qiskit.providers.backend_compat module are removed in 2.0 "
    "(deprecated in 1.2). generate_preset_pass_manager, transpile, BackendSamplerV2/BackendEstimatorV2 and the "
    "plot_gate_map/plot_error_map/plot_circuit_layout helpers no longer accept BackendV1 inputs. Confirmed: "
    "BackendV1 at 1.1.2 qiskit/providers/backend.py:40; absent at 2.3.1.",
    [f"{REL}/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml@2.3.1", "commit 9c00a936d (#13793)",
     "qiskit/providers/__init__.py@1.1.2 'Migrating from BackendV1 to BackendV2' table"],
    "class_removal", "reference",
    [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1"),
     T("qiskit.providers.backend_compat.BackendV2Converter"), T("qiskit.providers.backend_compat")],
    "Before: `class MyBackend(BackendV1)` with configuration()/properties()/defaults(). "
    "After: subclass `BackendV2` and expose `target`, `max_circuits` and `run`, following the "
    "BackendV1->BackendV2 table in qiskit/providers/__init__.py (1.1.2 docs).",
    True, "Each backend's BackendV2 port is per-client; the table maps access patterns, not code."))

B.append(bc(
    "The qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, "
    "PulseDefaults, GateConfig, JobStatus, ...) is removed in 2.0. Confirmed: qiskit/providers/models/ has 6 files "
    "at 1.1.2 and none at 2.3.1.",
    [f"{REL}/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml@2.3.1", "commit 9c00a936d (#13793)"],
    None, "import", [T("qiskit.providers.models")],
    "Before: `from qiskit.providers.models import BackendConfiguration`. After: read the same data from the "
    "BackendV2 object or its `target` (note: 'individual configuration elements can be retrieved directly from "
    "the backend or from backend.target').",
    True, "The note gives no per-class mapping; the replacement attribute for each removed model class must be "
    "read from the BackendV2 source per client."))

B.append(bc(
    "The qiskit.qobj package (Qobj, QasmQobj, PulseQobj and related classes) is removed in 2.0, deprecated in 1.2. "
    "MeasLevel and MeasReturnType move from qiskit.qobj.utils to qiskit.result. Confirmed: qiskit/qobj/ has 8 files "
    "at 1.1.2 and none at 2.3.1.",
    [f"{REL}/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml@2.3.1", f"{REL}/2.0/remove-assemble-2d5d9cea4ca504f5.yaml@2.3.1"],
    None, "import", [T("qiskit.qobj")],
    "Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType`. After: `from qiskit.result import MeasLevel, MeasReturnType`.",
    True, "Only the MeasLevel/MeasReturnType move has an explicit new path; other Qobj classes have no replacement."))

B.append(bc(
    "The assemble function and the qiskit.assembler package are removed in 2.0, deprecated in 1.2: "
    "qiskit.assemble, qiskit.compiler.assemble, qiskit.assembler.* and Instruction.assemble. "
    "Confirmed: qiskit/assembler/ and qiskit/compiler/assembler.py exist at 1.1.2 and not at 2.3.1.",
    [f"{REL}/2.0/remove-assemble-2d5d9cea4ca504f5.yaml@2.3.1", "commit 69bb4391b (#13748)"],
    "method_removal", "reference",
    [T("qiskit.assemble"), T("qiskit.compiler.assemble"), T("qiskit.assembler"), T("qiskit.compiler.assembler"),
     M("qiskit.circuit.Instruction", "assemble", uncertain=True)],
    "Before: `qobj = assemble(qc, backend=b); b.run(qobj)`. After: `tqc = transpile(qc, backend=b); b.run(tqc)` "
    "(the note: transpilation and the primitives pipeline take circuits directly)."))

B.append(bc(
    "The schedule, sequence and schedule_circuit functions are removed in 2.0 (qiskit.schedule, qiskit.sequence, "
    "qiskit.compiler.schedule, qiskit.compiler.sequence and the qiskit.scheduler package), following the 1.3 "
    "deprecation. Confirmed at 1.1.2 (qiskit/__init__.py:102 exports them) and absent at 2.3.1.",
    [f"{REL}/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml@2.3.1", "commit 9ae0a808b (#13809)"],
    "method_removal", "reference",
    [T("qiskit.schedule"), T("qiskit.sequence"), T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence"),
     T("qiskit.scheduler")],
    "No alternative is proposed in the note ('removed with no proposed alternative').",
    True, "No replacement exists in Qiskit 2.3.1; the client's fix depends on what it used the pulse schedule for."))

B.append(bc(
    "Qiskit Pulse is removed in 2.0 (deprecated 1.3): the qiskit.pulse package, qiskit.visualization.pulse_v2, "
    "pulse-gate QPY serialization (ScheduleBlock dump raises QpyError), and the pulse-based fake backends. "
    "Confirmed: qiskit/pulse/ has 37 files at 1.1.2 and none at 2.3.1.",
    [f"{REL}/2.0/remove-pulse-eb43f66499092489.yaml@2.3.1", f"{REL}/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml@2.3.1",
     "commit fdd5e96d6 (#13872)"],
    None, "import", [T("qiskit.pulse"), T("qiskit.visualization.pulse_v2")],
    "No replacement inside Qiskit 2.x; the note says pulse users can stay on Qiskit < 2.0.",
    True, "Pulse migration to Qiskit Dynamics is on hold per the note; the fix depends on the client's use of pulse."))

B.append(bc(
    "QuantumCircuit.calibrations (pulse calibrations property) is removed in 2.0 (1.1.2 quantumcircuit.py:1296).",
    [f"{REL}/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.3.1", "commit 5184ca43d (#13861)"],
    "field_removal", "reference", [M("qiskit.circuit.QuantumCircuit", "calibrations")],
    "No replacement; pulse calibrations are not representable in 2.x.",
    True, "No replacement exists; the client must drop or move the calibration use."))

B.append(bc(
    "QuantumCircuit.add_calibration and QuantumCircuit.has_calibration_for are removed in 2.0 "
    "(1.1.2 quantumcircuit.py:6424 and :1314).",
    [f"{REL}/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.3.1"],
    "method_removal", "reference",
    [M("qiskit.circuit.QuantumCircuit", "add_calibration"), M("qiskit.circuit.QuantumCircuit", "has_calibration_for")],
    "No replacement; pulse calibrations are removed.",
    True, "No replacement exists; the client must drop or move the calibration use."))

B.append(bc(
    "Instruction.condition, Instruction.duration and Instruction.unit are removed in 2.0 (deprecated 1.3). "
    "Confirmed: properties at 1.1.2 qiskit/circuit/instruction.py:161, :340, :350; absent at 2.3.1. "
    "Instruction.__init__ and Gate.__init__ lose their duration and unit arguments (see the optional_param_removal BC).",
    [f"{REL}/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.3.1", "commit 6c7ee8fbc (#13506)"],
    "field_removal", "reference",
    [M("qiskit.circuit.Instruction", "condition"), M("qiskit.circuit.Instruction", "duration"),
     M("qiskit.circuit.Instruction", "unit"), M("qiskit.circuit.Gate", "duration"), M("qiskit.circuit.Gate", "unit")],
    "condition: Before `qc.x(0).c_if(0, 1)` -> After `with qc.if_test((qc.clbits[0], True)): qc.x(0)`. "
    "duration/unit: Before `Instruction(..., duration=d, unit='ns')` -> After set `InstructionProperties.duration` "
    "on the backend `Target` (seconds).",
    False, ""))

B.append(bc(
    "Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if are removed in 2.0 (deprecated 1.3). "
    "Confirmed: c_if at 1.1.2 instruction.py:484 and instructionset.py:108; absent at 2.3.1.",
    [f"{REL}/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.3.1"],
    "method_removal", "reference",
    [M("qiskit.circuit.Instruction", "c_if", uncertain=True), M("qiskit.circuit.Instruction", "condition_bits", uncertain=True),
     M("qiskit.circuit.InstructionSet", "c_if", uncertain=True)],
    "Before: `qc.x(0).c_if(0, 1)`. After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)` "
    "(note example, including the False-valued variant).",
    False, ""))

B.append(bc(
    "Instruction.__init__ and Gate.__init__ lose their duration and unit arguments in 2.0 (deprecated 1.3). Confirmed: "
    "1.1.2 instruction.py:62 `(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None)` and gate.py:28 "
    "`(name, num_qubits, params, label=None, duration=None, unit='dt')`; 2.3.1 instruction.py:60 and gate.py:29 have neither.",
    [f"{REL}/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.3.1"],
    "optional_param_removal", "call",
    [M("qiskit.circuit.Instruction", "__init__"), M("qiskit.circuit.Gate", "__init__")],
    "Before: `Gate.__init__(..., duration=d, unit='ns')` in a subclass. After: remove the arguments; set durations on the backend Target.",
    True, "Subclass constructors that forward duration/unit through super().__init__ are not traced by the locator; check them by hand."))

B.append(bc(
    "DAGNode.sort_key is removed in 2.0 (deprecated 1.4). Confirmed: staticmethod at 1.1.2 qiskit/dagcircuit/dagnode.py:66; "
    "absent at 2.3.1.",
    [f"{REL}/2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml@2.3.1", "commit 75436a485 (#13736)"],
    "method_removal", "reference", [M("qiskit.dagcircuit.DAGNode", "sort_key")],
    "The note gives a replacement function that rebuilds the sort key from the node's wire or qargs indices.",
    False, ""))

B.append(bc(
    "The deprecated dag argument of DAGOpNode (also DAGInNode/DAGOutNode) is removed in 2.0. "
    "Confirmed: DAGOpNode.__init__(op, qargs=(), cargs=(), dag=None) at 1.1.2 dagnode.py:263; the 2.3.1 Rust constructor "
    "is py_new(op, qargs=None, cargs=None) (crates/circuit/src/dag_node.rs:121).",
    [f"{REL}/2.0/removal_13022-13f237b337e3d5fb.yaml@2.3.1"],
    "optional_param_removal", "call", [M("qiskit.dagcircuit.DAGOpNode", "__init__")],
    "Before: `DAGOpNode(op, qargs, cargs, dag=dag)`. After: `DAGOpNode(op, qargs, cargs)`.",
    False, ""))

B.append(bc(
    "Five internal QuantumCircuit helpers are removed in 2.0 (deprecated 1.2): cast, cbit_argument_conversion, "
    "cls_instances, cls_prefix and qbit_argument_conversion. The note says they were never public API. "
    "Confirmed present at 1.1.2 (quantumcircuit.py:1398 and neighbours) and gone at 2.3.1 (only the unrelated "
    "classical expr cast remains).",
    [f"{REL}/2.0/remove-circuit-cruft-30740668cf2f04e0.yaml@2.3.1", "commit 589b33892 (#13893)"],
    "method_removal", "reference",
    [M("qiskit.circuit.QuantumCircuit", "cast"), M("qiskit.circuit.QuantumCircuit", "cbit_argument_conversion"),
     M("qiskit.circuit.QuantumCircuit", "cls_instances"), M("qiskit.circuit.QuantumCircuit", "cls_prefix"),
     M("qiskit.circuit.QuantumCircuit", "qbit_argument_conversion")],
    "No replacement is provided; delete the call sites.",
    False, ""))

B.append(bc(
    "The internal qiskit.circuit.add_control module and add_control function are removed in 2.0 (2.3.1 has only the private "
    "_add_control). Confirmed: qiskit/circuit/add_control.py at 1.1.2, absent at 2.3.1.",
    [f"{REL}/2.0/private-add_control-2367872c0f7136c4.yaml@2.3.1", "commit 63445e923 (#13177)"],
    "method_removal", "reference",
    [T("qiskit.circuit.add_control.add_control"), T("qiskit.circuit.add_control")],
    "Before: `add_control(SomeGate(...), n)`. After: `SomeGate(...).control(n)` (Gate.control).",
    False, ""))

B.append(bc(
    "The qiskit.circuit.classicalfunction module is removed in 2.0 (ClassicalFunction, classical_function, and the "
    "tweedledum-based BooleanExpression/ClassicalElement). Confirmed: the package had 8 files at 1.1.2 and none at 2.3.1. "
    "Name collision to avoid: 2.3.1 has a different class also called BooleanExpression in qiskit.synthesis.boolean, "
    "which is not a drop-in for the removed one.",
    [f"{REL}/2.0/remove_classical_function-7d9057bc5c77d268.yaml@2.3.1", "commit b83298bdf (#13815)",
     "commit d59e0c22c (#13769)"],
    None, "import", [T("qiskit.circuit.classicalfunction")],
    "The note: use PhaseOracleGate or BitFlipOracleGate to build circuits from boolean expressions.",
    True, "The note does not give a one-to-one mapping of the ClassicalFunction decorator; the replacement depends on the client."))

B.append(bc(
    "ConvertConditionsToIfOps is removed in 2.0 (deprecated 1.3): nothing remains to convert once Instruction.condition "
    "is gone. Confirmed at 1.1.2 (transpiler/passes/utils/convert_conditions_to_if_ops.py), absent at 2.3.1.",
    [f"{REL}/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.3.1", "commit 6c7ee8fbc (#13506)"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ConvertConditionsToIfOps"), T("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"),
     T("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops")],
    "Remove the pass from the pipeline; write classical conditions with IfElseOp / qc.if_test.",
    False, ""))

B.append(bc(
    "ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures transpiler passes are removed in 2.0 "
    "(deprecated 1.1 to 1.3). Confirmed at 1.1.2 in transpiler/passes/scheduling/ and absent at 2.3.1.",
    [f"{REL}/2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml@2.3.1", f"{REL}/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml@2.3.1",
     "commit bd3069333 (#13876)"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ASAPSchedule"), T("qiskit.transpiler.passes.ALAPSchedule"),
     T("qiskit.transpiler.passes.DynamicalDecoupling"), T("qiskit.transpiler.passes.AlignMeasures"),
     T("qiskit.transpiler.passes.scheduling.ASAPSchedule"), T("qiskit.transpiler.passes.scheduling.ALAPSchedule"),
     T("qiskit.transpiler.passes.scheduling.DynamicalDecoupling"), T("qiskit.transpiler.passes.scheduling.AlignMeasures"),
     T("qiskit.transpiler.passes.scheduling.asap.ASAPSchedule"), T("qiskit.transpiler.passes.scheduling.alap.ALAPSchedule"),
     T("qiskit.transpiler.passes.scheduling.dynamical_decoupling.DynamicalDecoupling"),
     T("qiskit.transpiler.passes.scheduling.alignments.align_measures.AlignMeasures")],
    "Before: ASAPSchedule -> ASAPScheduleAnalysis; ALAPSchedule -> ALAPScheduleAnalysis; DynamicalDecoupling -> "
    "PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule (all named in the note).",
    True, "The note calls these replacements 'can be used instead', but the analysis passes take a different "
    "input/output contract (property set and durations) from the removed transformation passes; not a drop-in."))

B.append(bc(
    "CXCancellation is removed in 2.0 (deprecated 1.1). The note states it is fully equivalent to "
    "InverseCancellation([CXGate()]). Confirmed at 1.1.2 (transpiler/passes/optimization/cx_cancellation.py), "
    "absent at 2.3.1; InverseCancellation exists at 2.3.1.",
    [f"{REL}/2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml@2.3.1", "commit 76e68ffd1 (#13426)"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.CXCancellation"), T("qiskit.transpiler.passes.optimization.CXCancellation"),
     T("qiskit.transpiler.passes.optimization.cx_cancellation.CXCancellation")],
    "Before: `CXCancellation()`. After: `InverseCancellation([CXGate()])`.",
    False, ""))

B.append(bc(
    "StochasticSwap is removed in 2.0 (deprecated 1.3), together with the 'stochastic' routing plugin "
    "(routing_method='stochastic' raises ValueError). Confirmed at 1.1.2 (transpiler/passes/routing/stochastic_swap.py), "
    "absent at 2.3.1.",
    [f"{REL}/2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml@2.3.1", "commit 682e2d311 (#13791)"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.StochasticSwap"), T("qiskit.transpiler.passes.routing.StochasticSwap"),
     T("qiskit.transpiler.passes.routing.stochastic_swap.StochasticSwap")],
    "Before: `transpile(..., routing_method='stochastic')`. After: `routing_method='sabre'` "
    "(the note's example, with layout_method='dense' and seed_transpiler unchanged).",
    False, ""))

B.append(bc(
    "The Primitive V1 classes Estimator, Sampler, BackendEstimator and BackendSampler are removed in 2.0 (deprecated 1.2). "
    "Confirmed at 1.1.2 (primitives/estimator.py, sampler.py, backend_estimator.py, backend_sampler.py; exported from "
    "qiskit.primitives) and absent at 2.3.1, where qiskit.primitives.Estimator is not bound.",
    [f"{REL}/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml@2.3.1", "commit af52fd978 (#13877)"],
    "class_removal", "reference",
    [T("qiskit.primitives.Estimator"), T("qiskit.primitives.Sampler"), T("qiskit.primitives.BackendEstimator"),
     T("qiskit.primitives.BackendSampler"), T("qiskit.primitives.estimator.Estimator"),
     T("qiskit.primitives.sampler.Sampler"), T("qiskit.primitives.backend_estimator.BackendEstimator"),
     T("qiskit.primitives.backend_sampler.BackendSampler")],
    "Before: `Estimator()`/`Sampler()` (V1). After: StatevectorEstimator/StatevectorSampler for statevector runs; "
    "BackendEstimatorV2/BackendSamplerV2 for backends (the note's mapping).",
    True, "The V2 classes take PUBs and return a different result type; the note does not give the call-site rewrite."))

B.append(bc(
    "The non-versioned aliases BaseEstimator and BaseSampler are removed in 2.0. Confirmed: at 1.1.2 "
    "primitives/base/base_estimator.py:190 `BaseEstimator = BaseEstimatorV1` and base_sampler.py:153 "
    "`BaseSampler = BaseSamplerV1`; absent at 2.3.1.",
    [f"{REL}/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml@2.3.1"],
    "class_removal", "reference",
    [T("qiskit.primitives.BaseEstimator"), T("qiskit.primitives.BaseSampler")],
    "Before: `from qiskit.primitives import BaseEstimator`. After: `from qiskit.primitives import BaseEstimatorV1` (same object).",
    False, ""))

B.append(bc(
    "The V1 helpers init_circuit, init_observable and final_measurement_mapping are removed from the public "
    "qiskit.primitives.utils in 2.0 (2.3.1 keeps only private _init_observable/_final_measurement_mapping elsewhere). "
    "Confirmed: public defs at 1.1.2 primitives/utils.py:30, :48, :71.",
    [f"{REL}/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml@2.3.1"],
    "method_removal", "reference",
    [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"),
     T("qiskit.primitives.utils.final_measurement_mapping")],
    "init_circuit: Before `init_circuit(sv)` -> After `QuantumCircuit.initialize`. init_observable: Before "
    "`init_observable(s)` -> After `SparsePauliOp(s)`. final_measurement_mapping: Before -> After "
    "`QuantumCircuit.layout` with `SparsePauliOp.apply_layout`, or mthree's utility (note).",
    True, "The final_measurement_mapping replacement is not a drop-in (different output); the note gives options, not a mapping."))

B.append(bc(
    "BitArray.slice_bits and BitArray.slice_shots raise IndexError instead of ValueError for out-of-bounds indices "
    "(changed in 1.2). Confirmed: 1.1.2 slice_bits (bit_array.py:411) raises ValueError; 2.3.1 raises IndexError.",
    [f"{REL}/1.2/fix-bitarray-slice-bits-shots-c9cb7e5d907722f5.yaml@2.3.1"],
    None, "call",
    [M("qiskit.primitives.containers.bit_array.BitArray", "slice_bits"), M("qiskit.primitives.containers.bit_array.BitArray", "slice_shots")],
    "Before: `except ValueError:` around slice_bits/slice_shots. After: `except IndexError:`.",
    False, ""))

B.append(bc(
    "The deprecated BackendV1-based fake backends are removed in 2.0: FakeBackend, FakePulseBackend, FakeQasmBackend, "
    "Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and the "
    "backends_v1 package. Confirmed: classes present at 1.1.2 (fake_provider/__init__.py exports) and absent at 2.3.1.",
    [f"{REL}/2.0/remove-fake-v1-backends-b66bc47886702904.yaml@2.3.1", "commit fcb5d29c6 (#13805)"],
    "class_removal", "reference",
    [T("qiskit.providers.fake_provider.FakeBackend"), T("qiskit.providers.fake_provider.FakePulseBackend"),
     T("qiskit.providers.fake_provider.FakeQasmBackend"), T("qiskit.providers.fake_provider.Fake1Q"),
     T("qiskit.providers.fake_provider.FakeOpenPulse2Q"), T("qiskit.providers.fake_provider.FakeOpenPulse3Q"),
     T("qiskit.providers.fake_provider.Fake5QV1"), T("qiskit.providers.fake_provider.Fake20QV1"),
     T("qiskit.providers.fake_provider.Fake7QPulseV1"), T("qiskit.providers.fake_provider.Fake27QPulseV1"),
     T("qiskit.providers.fake_provider.Fake127QPulseV1"), T("qiskit.providers.fake_provider.backends_v1")],
    "The note: use GenericBackendV2 (a BackendV2 with a simulated run) for tests, instead of the fake classes.",
    True, "GenericBackendV2 has different topology and properties from each fake; the mapping is per client."))

B.append(bc(
    "The abstract base classes Provider and ProviderV1 are removed in 2.0 (deprecated 1.1). Confirmed: "
    "qiskit/providers/provider.py and the names at 1.1.2 qiskit/providers/__init__.py:784-785; absent at 2.3.1. "
    "Subclasses that name them as bases break at import.",
    [f"{REL}/2.0/remove_provider_abc-87b611c223311a40.yaml@2.3.1", "commit b89dd7ff7 (#13435)"],
    "class_removal", "reference",
    [T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1"), T("qiskit.providers.provider")],
    "Before: `class P(ProviderV1)`. After: drop the base class and add a `get_backend(name=None, **kwargs)` method "
    "(the note's example).",
    False, ""))

B.append(bc(
    "BackendV2 pulse accessors are removed in 2.0: instruction_schedule_map, drive_channel, measure_channel, "
    "acquire_channel and control_channel. Confirmed: defined on BackendV2 at 1.1.2 providers/backend.py:479-518; absent at 2.3.1.",
    [f"{REL}/2.0/remove-pulse-eb43f66499092489.yaml@2.3.1"],
    "method_removal", "reference",
    [M("qiskit.providers.BackendV2", "instruction_schedule_map", uncertain=True),
     M("qiskit.providers.BackendV2", "drive_channel", uncertain=True),
     M("qiskit.providers.BackendV2", "measure_channel", uncertain=True),
     M("qiskit.providers.BackendV2", "acquire_channel", uncertain=True),
     M("qiskit.providers.BackendV2", "control_channel", uncertain=True)],
    "No replacement; these are pulse accessors.",
    True, "No replacement exists in 2.3.1; the client must not rely on pulse channel information."))

B.append(bc(
    "Backend.configuration() is removed (1.1.2 providers/backend.py:135, BasicSimulator.configuration at "
    "basic_provider/basic_simulator.py:215; absent at 2.3.1). Deprecated in 1.3, removed in 2.0. "
    "The note's second claim, that BasicSimulator.run_experiment was removed, is NOT confirmed: no definition exists at 1.1.2.",
    [f"{REL}/2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml@2.3.1", "commit e07becb72 (#13367)"],
    "method_removal", "reference",
    [M("qiskit.providers.Backend", "configuration", uncertain=True),
     M("qiskit.providers.basic_provider.BasicSimulator", "configuration")],
    "Before: `backend.configuration().n_qubits`. After: read from the backend or from `backend.target` (note).",
    True, "The note gives no per-field mapping from BackendConfiguration to BackendV2/Target attributes."))

B.append(bc(
    "Target calibration methods are removed in 2.0: has_calibration, get_calibration, instruction_schedule_map and "
    "update_from_instruction_schedule_map on Target, and the module-level target_to_backend_properties function. "
    "Confirmed at 1.1.2 (transpiler/target.py:457, :622, :874, :895, :1440); absent at 2.3.1.",
    [f"{REL}/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.3.1", "commit d9b8a186e (#13722)"],
    "method_removal", "reference",
    [M("qiskit.transpiler.Target", "has_calibration"), M("qiskit.transpiler.Target", "get_calibration"),
     M("qiskit.transpiler.Target", "instruction_schedule_map"),
     M("qiskit.transpiler.Target", "update_from_instruction_schedule_map"),
     T("qiskit.transpiler.target.target_to_backend_properties")],
    "No replacement; calibrations are removed. Note: the note calls target_to_backend_properties a Target method; at "
    "1.1.2 it is a module-level function.",
    True, "No replacement exists for calibration data in 2.3.1."))

B.append(bc(
    "Target.from_configuration loses the backend_properties and inst_map arguments in 2.0 (instruction_durations and "
    "timing_constraints are kept). Confirmed: 1.1.2 target.py:1204 signature vs 2.3.1 target.py:792.",
    [f"{REL}/2.0/remove-backend-props-transpiler-64aa771784084313.yaml@2.3.1", f"{REL}/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.3.1"],
    "optional_param_removal", "call", [M("qiskit.transpiler.Target", "from_configuration")],
    "Before: `Target.from_configuration(..., backend_properties=p)`. After: delete the argument; durations are "
    "carried by instruction_durations, and the Target is built from the backend's own target.",
    True, "inst_map carried calibrations, which have no replacement; the removal of inst_map is not mapped by the notes."))

B.append(bc(
    "transpile loses the inst_map, backend_properties, instruction_durations and timing_constraints arguments in 2.0 "
    "(deprecated 1.3). Passing a custom basis through `basis` now raises ValueError. Confirmed: 1.1.2 transpile "
    "signature at compiler/transpiler.py:44 vs 2.3.1 at :36.",
    [f"{REL}/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml@2.3.1", f"{REL}/2.0/remove-backend-props-transpiler-64aa771784084313.yaml@2.3.1",
     f"{REL}/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.3.1"],
    "optional_param_removal", "call",
    [T("qiskit.compiler.transpile"), T("qiskit.transpile")],
    "instruction_durations/timing_constraints: Before `transpile(qc, instruction_durations=d)` -> After "
    "`transpile(qc, target=Target.from_configuration(..., instruction_durations=d))` (note). backend_properties: use the "
    "backend's target. inst_map: no replacement.",
    True, "inst_map (calibrations) has no replacement; the note maps only durations and timing constraints."))

B.append(bc(
    "The default optimization_level of transpile changes from 1 to 2 (1.2). In 1.1.2 the fallback is 1 "
    "(compiler/transpiler.py:315); in 2.3.1 it is 2 (:251). The parameter itself is unchanged.",
    [f"{REL}/1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml@2.3.1",
     "qiskit/compiler/transpiler.py@1.1.2:315 (fallback 1) and @2.3.1:251 (fallback 2)"],
    "default_value_change", "call", [T("qiskit.compiler.transpile"), T("qiskit.transpile")],
    "Before: `transpile(qc, backend)` relying on level 1. After: `transpile(qc, backend, optimization_level=1)`. "
    "Trivial layout also changes: pass layout_method='trivial' or initial_layout if the old mapping mattered.",
    False, "",
    {"omits": [{"name": "optimization_level", "position": 16}]}))

B.append(bc(
    "transpile gains the qubits_initially_zero argument (default True) in 1.3, and the 2.x default of "
    "qubits_initially_zero=True lets the HighLevelSynthesis pass assume ancillas start in |0>. Confirmed: 2.3.1 "
    "transpile and generate_preset_pass_manager signatures.",
    [f"{REL}/1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml@2.3.1"],
    "optional_param_addition", "call",
    [T("qiskit.compiler.transpile"), T("qiskit.transpile"),
     T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Before: a circuit whose qubits are not |0> is transpiled as is. After: pass `qubits_initially_zero=False`.",
    False, ""))

B.append(bc(
    "generate_preset_pass_manager: optimization_level changes from a required argument (1.1.2 signature) to an optional "
    "argument with default 2 (2.3.1 signature, qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py:40). "
    "Confirmed by AST signatures at both tags.",
    [f"{REL}/1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml@2.3.1"],
    "default_value_addition", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Before: `generate_preset_pass_manager(1, backend)` (level required). After: pass optimization_level explicitly; "
    "the default is 2.",
    False, ""))

B.append(bc(
    "generate_preset_pass_manager loses the inst_map, instruction_durations, backend_properties and timing_constraints "
    "arguments in 2.0. Confirmed: 1.1.2 preset_passmanagers/__init__.py:72 vs 2.3.1 generate_preset_pass_manager.py:40.",
    [f"{REL}/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml@2.3.1", f"{REL}/2.0/remove-backend-props-transpiler-64aa771784084313.yaml@2.3.1"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Same as transpile: durations/timing via Target.from_configuration; backend_properties via target; inst_map has no replacement.",
    True, "inst_map (calibrations) has no replacement."))

B.append(bc(
    "generate_routing_passmanager loses the backend_properties argument in 2.0. Confirmed: 1.1.2 common.py:273 "
    "vs 2.3.1 common.py:285.",
    [f"{REL}/2.0/remove-backend-props-transpiler-64aa771784084313.yaml@2.3.1"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    "Before: `generate_routing_passmanager(..., backend_properties=p)`. After: pass `target=` instead.",
    False, ""))

B.append(bc(
    "generate_routing_passmanager: seed_transpiler default changes from None to -1 (2.0). Only VF2PostLayout uses it. "
    "Confirmed: 1.1.2 common.py:273 default None vs 2.3.1 common.py:285 default -1.",
    [f"{REL}/2.0/vf2-order-3ef2b4ca5ebd0588.yaml@2.3.1"],
    "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    "Before: relying on the None default. After: `seed_transpiler=None` restores the previous behaviour.",
    False, "",
    {"omits": [{"name": "seed_transpiler", "position": 5}]}))

B.append(bc(
    "generate_translation_passmanager loses the backend_props argument in 2.0 and gains qubits_initially_zero in 1.3. "
    "Confirmed: 1.1.2 common.py:410 vs 2.3.1 common.py:425.",
    [f"{REL}/2.0/remove-backend-props-transpiler-64aa771784084313.yaml@2.3.1"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")],
    "Before: `backend_props=p`. After: `target=` instead.",
    False, ""))

B.append(bc(
    "The backend-properties arguments of layout and synthesis passes are removed in 2.0: DenseLayout.backend_prop, "
    "VF2Layout.properties, VF2PostLayout.properties and VF2PostLayout.coupling_map, and UnitarySynthesis.backend_props; each "
    "now takes only a target. Confirmed by AST signatures at both tags.",
    [f"{REL}/2.0/remove-backend-props-transpiler-64aa771784084313.yaml@2.3.1", "commit d9b8a186e (#13722)",
     "commit f2234fcfa (#13706)"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.DenseLayout"), T("qiskit.transpiler.passes.layout.DenseLayout"),
     T("qiskit.transpiler.passes.VF2Layout"), T("qiskit.transpiler.passes.layout.VF2Layout"),
     T("qiskit.transpiler.passes.VF2PostLayout"), T("qiskit.transpiler.passes.layout.VF2PostLayout"),
     T("qiskit.transpiler.passes.UnitarySynthesis"), T("qiskit.transpiler.passes.synthesis.UnitarySynthesis")],
    "Before: `VF2Layout(properties=p)` -> After: `VF2Layout(target=t)`. Same for DenseLayout(backend_prop=...), "
    "VF2PostLayout(properties=..., coupling_map=...) -> VF2PostLayout(target=...), UnitarySynthesis(backend_props=...) -> target=.",
    False, ""))

B.append(bc(
    "GenericBackendV2 loses the calibrate_instructions argument in 2.0 (pulse removal). Confirmed: 1.1.2 "
    "generic_backend_v2.py:105 has calibrate_instructions; 2.3.1 :86 does not.",
    [f"{REL}/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml@2.3.1"],
    "optional_param_removal", "call",
    [M("qiskit.providers.fake_provider.GenericBackendV2", "__init__"),
     M("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", "__init__")],
    "Before: `GenericBackendV2(n, calibrate_instructions=c)`. After: drop the argument.",
    False, ""))

B.append(bc(
    "PhaseOracle loses the synthesizer argument in 2.0 (1.1.2 signature PhaseOracle(expression, synthesizer=None, var_order=None); "
    "2.3.1 PhaseOracle(expression, var_order=None)). The note says the expression is string-only, but the 2.3.1 "
    "signature types it as str | BooleanExpression, where BooleanExpression is the new synthesis class.",
    [f"{REL}/2.0/boolean_expression_update-39c19edbbe71ba0d.yaml@2.3.1",
     "qiskit/circuit/library/phase_oracle.py@1.1.2:51 and @2.3.1:58"],
    "optional_param_removal", "call",
    [M("qiskit.circuit.library.PhaseOracle", "__init__"), M("qiskit.circuit.library.phase_oracle.PhaseOracle", "__init__")],
    "Before: `PhaseOracle(expr, synthesizer=s)`. After: `PhaseOracle(expr)`.",
    True, "The 'string only' claim conflicts with the 2.3.1 signature; the accepted expression types must be checked per call."))

B.append(bc(
    "PadDelay gains a durations argument (default None) in 2.x. The 2.0 note says PadDelay and PadDynamicalDecoupling "
    "now need either target or durations. At 2.3.1 base_padding.py:80 returns None (no padding) when neither is given; "
    "the note's 'will error' is not confirmed.",
    [f"{REL}/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.3.1", "qiskit/transpiler/passes/scheduling/padding/base_padding.py@2.3.1:80"],
    "optional_param_addition", "call",
    [M("qiskit.transpiler.passes.PadDelay", "__init__"), M("qiskit.transpiler.passes.scheduling.padding.pad_delay.PadDelay", "__init__")],
    "Before: `PadDelay(target=t)`. After: keep `target=` or pass `durations=` explicitly.",
    True, "Whether a missing target and durations raises or no-ops is unresolved by source: the 2.3.1 code returns None, "
    "and the 1.1.2 counterpart was not compared."))

B.append(bc(
    "PadDynamicalDecoupling: the 2.0 note says it now requires target or durations. The constructor signature is the same "
    "at 1.1.2 (scheduling/padding/dynamical_decoupling.py:106) and 2.3.1 (:116).",
    [f"{REL}/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml@2.3.1"],
    None, "call", [M("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__")],
    "Check that each call supplies target or durations.",
    True, "The runtime behaviour without target or durations was not compared against 1.1.2; the signature is unchanged."))

B.append(bc(
    "SolovayKitaev default recursion_degree changes from 3 to 5 in 2.1 (2.3.1 signature: recursion_degree=5, depth=12 "
    "keyword-only). Confirmed: 1.1.2 solovay_kitaev_synthesis.py:134 (recursion_degree=3) vs 2.3.1 :154. The note names "
    "the defaults 'depth=12 and reps=5'; the source has recursion_degree=5 and depth=12.",
    [f"{REL}/2.1/sk-rust-cfd5b85115e7e858.yaml@2.3.1"],
    "default_value_change", "call",
    [M("qiskit.transpiler.passes.SolovayKitaev", "__init__"),
     M("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev", "__init__")],
    "Before: relying on recursion_degree=3. After: `SolovayKitaev(recursion_degree=3, ...)`.",
    False, "",
    {"omits": [{"name": "recursion_degree", "position": 0}]}))

B.append(bc(
    "qs_decomposition: defaults of opt_a1 and opt_a2 change from True to None in 2.2. Confirmed: 1.1.2 qsd.py:35 vs 2.3.1 :37. "
    "Both defaults change together, so a single omits filter cannot express 'either omitted'; no filter is written.",
    [f"{REL}/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml@2.3.1"],
    "default_value_change", "call",
    [T("qiskit.synthesis.qs_decomposition"), T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
    "Before: `qs_decomposition(U)` (True defaults). After: `qs_decomposition(U, opt_a1=True, opt_a2=True)` to keep the old CX counts.",
    False, ""))

B.append(bc(
    "qpy.dump default format version changes: 1.1.2 uses QPY_VERSION=12 (qpy/common.py:23); 1.3 raises the emitted default to 13; "
    "2.3.1 uses QPY_VERSION=17 (qpy/common.py:26). Payloads written by default then need a matching reader. "
    "Confirmed: qpy.dump at interface.py:76 and :89 keep `version=common.QPY_VERSION`, so the default value changed.",
    [f"{REL}/1.3/add-qpy-v13-3b22ae33045af6c1.yaml@2.3.1", f"{REL}/2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml@2.3.1"],
    "default_value_change", "call", [T("qiskit.qpy.dump")],
    "Before: `qpy.dump(circuit, f)` read by older Qiskit. After: `qpy.dump(circuit, f, version=13)` for readers of Qiskit 1.3+.",
    False, "",
    {"omits": [{"name": "version", "position": 4}]}))

B.append(bc(
    "qpy.dump default use_symengine changes from True (1.1.2 interface.py:76) to False (2.3.1 interface.py:89). "
    "The notes do not state this default change; only the source shows it.",
    ["qiskit/qpy/interface.py@1.1.2 and @2.3.1 signatures"],
    "default_value_change", "call", [T("qiskit.qpy.dump")],
    "Before: default use_symengine=True. After: pass `use_symengine=True` explicitly where symengine-encoded payloads are needed.",
    True, "The effect of this default on QPY 10-12 output and on loading by older Qiskit is not verified; no release note covers it."))

B.append(bc(
    "qpy.dump refuses format versions below QPY_COMPATIBILITY_VERSION, raised from 10 to 13 in 2.0. Confirmed: "
    "qpy/common.py:24 (10) vs :27 (13), and the version check in qpy/interface.py:191.",
    [f"{REL}/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml@2.3.1"],
    None, "call", [T("qiskit.qpy.dump")],
    "Before: `qpy.dump(circuit, f, version=10)` (or 12). After: use version=13 or later; older readers must be on Qiskit 1.3+.",
    False, ""))

B.append(bc(
    "Result.__init__ loses its required qobj_id parameter in 2.0, and all arguments become keyword-only. Confirmed: 1.1.2 "
    "result/result.py:45 (positional backend_name, backend_version, qobj_id, job_id, success, results) vs 2.3.1 :44 "
    "(keyword-only, no qobj_id).",
    [f"{REL}/2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml@2.3.1", f"{REL}/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml@2.3.1"],
    "required_param_removal", "call", [M("qiskit.result.Result", "__init__")],
    "Before: `Result(name, ver, qid, job, True, results)`. After: `Result(backend_name=..., backend_version=..., job_id=..., "
    "success=..., results=...)`; a qobj_id kwarg lands in metadata.",
    False, ""))

B.append(bc(
    "Bit and Register base classes can no longer be instantiated directly (2.0). Confirmed: 1.1.2 circuit/bit.py:21 and "
    "register.py:26 are plain classes; the 2.3.1 Rust PyBit and Register (crates/circuit/src/bit.rs:163) have no #[new] "
    "constructor. The note's claim that subclassing is also removed is contradicted: the 2.3.1 pyclass is declared subclass.",
    [f"{REL}/2.0/add-bit-register-rust-979dd113aefb3563.yaml@2.3.1"],
    None, "call", [M("qiskit.circuit.Bit", "__init__"), M("qiskit.circuit.Register", "__init__")],
    "Before: `Bit()` / `Register(...)` directly. After: Qubit/Clbit or QuantumRegister/ClassicalRegister.",
    False, ""))

B.append(bc(
    "Gate.control default for annotated changes from False to None (1.2 note; 1.1.2 gate.py:102 has False, 2.3.1 :120 has None). "
    "With None, a gate without a native controlled class comes back as an AnnotatedOperation.",
    [f"{REL}/1.2/annotated-params-116288d5628f7ee8.yaml@2.3.1", "commit 95bca34e0 (#15356)"],
    "default_value_change", "call", [M("qiskit.circuit.Gate", "control", uncertain=True)],
    "Before: `g.control(1)` with the False default. After: `g.control(1, annotated=False)` to keep the concrete gate.",
    False, "",
    {"omits": [{"name": "annotated", "position": 3}]}))

B.append(bc(
    "QuantumCircuit.control default for annotated changes from False to None (2.3). Confirmed: quantumcircuit.py:1674 "
    "(False) vs :1993 (None). The 2.3 note says circuits are unchanged.",
    [f"{REL}/2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml@2.3.1"],
    "default_value_change", "call", [M("qiskit.circuit.QuantumCircuit", "control", uncertain=True)],
    "Before: `qc.control(1)`. After: `qc.control(1, annotated=False)` to keep the old form.",
    False, "",
    {"omits": [{"name": "annotated", "position": 3}]}))

B.append(bc(
    "Gate.control(annotated=True) no longer returns an AnnotatedOperation for the single-controlled H, S, Sdg, U3, Y, Z, SX, "
    "RX, RY, RZ, Swap and CZ gates, the double-controlled Z, and Phase/CPhase/MCPhase/U1/CU1/MCU1/MCMT (2.3). It returns the "
    "native class instead.",
    [f"{REL}/2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml@2.3.1"],
    None, "call", [M("qiskit.circuit.Gate", "control", uncertain=True)],
    "The note gives no rewrite for code that depended on the AnnotatedOperation wrapper.",
    True, "The client's reliance on the wrapper type is per call site."))

B.append(bc(
    "The MCX-family control(annotated=True) methods return the explicit MCXGate instead of an AnnotatedOperation "
    "(2.2): XGate, CXGate, CCXGate, C3XGate, C4XGate and MCXGate. The control overloads exist at 2.3.1 (standard_gates/x.py:99, :237, :396); the annotated-return path was not read.",
    [f"{REL}/2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml@2.3.1"],
    None, "call",
    [M("qiskit.circuit.library.XGate", "control", uncertain=True), M("qiskit.circuit.library.CXGate", "control", uncertain=True),
     M("qiskit.circuit.library.CCXGate", "control", uncertain=True), M("qiskit.circuit.library.C3XGate", "control", uncertain=True),
     M("qiskit.circuit.library.C4XGate", "control", uncertain=True), M("qiskit.circuit.library.MCXGate", "control", uncertain=True)],
    "The note gives no rewrite; code that inspects the returned type must accept MCXGate.",
    True, "Per-call-site impact is unknown from the note."))

B.append(bc(
    "QuantumCircuit.measure_active names its classical register 'meas' instead of 'measure' (2.0), because 'measure' is "
    "an OpenQASM reserved word. Confirmed: 1.1.2 quantumcircuit.py:3831 creates the register as 'measure'; 2.3.1 measure_active creates 'meas'.",
    [f"{REL}/2.0/closes_12345-2356fd2d919e3f4a.yaml@2.3.1"],
    None, "call", [M("qiskit.circuit.QuantumCircuit", "measure_active")],
    "Before: `qc.cregs` lookup by name 'measure'. After: use 'meas' (same as measure_all).",
    False, ""))

B.append(bc(
    "BlueprintCircuit.copy_empty_like returns an empty QuantumCircuit instead of a BlueprintCircuit (2.0). "
    "Confirmed: 2.3.1 blueprintcircuit.py:281 builds `cpy = QuantumCircuit(...)` and returns it; 1.1.2 counterpart at :203 returns a BlueprintCircuit.",
    [f"{REL}/2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml@2.3.1", "issue #13535"],
    None, "call", [M("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like")],
    "Before: code expects a BlueprintCircuit from copy_empty_like. After: use `.copy()`, which still returns a BlueprintCircuit.",
    False, ""))

B.append(bc(
    "circuit_drawer default idle_wires changes from True to None (2.0), which resolves to 'auto' via the "
    "circuit_idle_wires config (hides idle wires on laid-out circuits). Confirmed: 1.1.2 circuit_visualization.py:55 "
    "(idle_wires=True) vs 2.3.1 :56 (idle_wires=None).",
    [f"{REL}/2.0/closes_12361-d3ea2c442a4a74a7.yaml@2.3.1"],
    "default_value_change", "call", [T("qiskit.visualization.circuit_drawer")],
    "Before: `circuit_drawer(qc)` showing all wires. After: `circuit_drawer(qc, idle_wires=True)`.",
    False, "",
    {"omits": [{"name": "idle_wires", "position": 10}]}))

B.append(bc(
    "QuantumCircuit.draw default idle_wires changes from True to None (2.0), with the same 'auto' behaviour as "
    "circuit_drawer. Confirmed: 1.1.2 quantumcircuit.py:3118 (True) vs 2.3.1 :3876 (None).",
    [f"{REL}/2.0/closes_12361-d3ea2c442a4a74a7.yaml@2.3.1"],
    "default_value_change", "call", [M("qiskit.circuit.QuantumCircuit", "draw")],
    "Before: `qc.draw()` showing all wires. After: `qc.draw(idle_wires=True)`.",
    False, "",
    {"omits": [{"name": "idle_wires", "position": 9}]}))

B.append(bc(
    "ExcitationPreserving (and excitation_preserving) now use one XXPlusYYGate where they used RXXGate followed by RYYGate (2.1). "
    "Confirmed: 2.3.1 n_local/excitation_preserving.py uses XXPlusYYGate; the 1.1.2 docstring circuit diagrams show RXX then RYY.",
    [f"{REL}/2.1/excitation-preserving-xx-plus-yy-7c72028cd09f9d04.yaml@2.3.1"],
    None, "call",
    [M("qiskit.circuit.library.ExcitationPreserving", "__init__"), T("qiskit.circuit.library.excitation_preserving")],
    "No client-side API change; circuit structure differs, so tests that compare gate lists change.",
    True, "Whether the circuit structure matters to the client is per client."))

B.append(bc(
    "QuantumVolume generates different unitaries and permutations for the same seed in 1.3 (new internal RNG). "
    "Confirmed as a behaviour change only; the signature is unchanged (quantum_volume.py:26 at 2.3.1).",
    [f"{REL}/1.3/add-qv-function-a8990e248d5e7e1a.yaml@2.3.1"],
    None, "call", [M("qiskit.circuit.library.QuantumVolume", "__init__")],
    "Seeded expectations recorded on 1.1.2 change; regenerate them or pin the circuit with qpy.",
    True, "The note offers the old circuit only via the previous release."))

B.append(bc(
    "LieTrotter and SuzukiTrotter no longer wrap each evolved Pauli term into a gate definition (1.3). A "
    "decompose() level is removed, or the new wrap=True argument restores the wrapping.",
    [f"{REL}/1.3/product-formula-improvements-1bc40650151cf107.yaml@2.3.1"],
    None, "call",
    [M("qiskit.synthesis.LieTrotter", "__init__"), M("qiskit.synthesis.SuzukiTrotter", "__init__")],
    "Before: `circuit.decompose()` once to reach the Pauli evolutions. After: decompose one level less, or pass `wrap=True`.",
    True, "2.3.1 has wrap=False in the signature (product_formula.py:45); the 1.1.2 always-wrapped behaviour comes from the note and was not compared in source."))

B.append(bc(
    "ProductFormula.atomic_evolution changes its callable contract in 1.3 and 2.0: a function taking (pauli, time) and "
    "returning a circuit is replaced by one taking (circuit, pauli, time) that appends to the given circuit. "
    "Confirmed at 2.3.1 product_formula.py:51-76; 1.1.2 product_formula.py:37 has Callable[[Pauli, float], QuantumCircuit].",
    [f"{REL}/1.3/product-formula-improvements-1bc40650151cf107.yaml@2.3.1", f"{REL}/2.0/fixes_13858-2dacfc0431c1a6ea.yaml@2.3.1"],
    None, "call",
    [M("qiskit.synthesis.evolution.ProductFormula", "__init__"), M("qiskit.synthesis.LieTrotter", "__init__"),
     M("qiskit.synthesis.SuzukiTrotter", "__init__"), M("qiskit.synthesis.QDrift", "__init__")],
    "Before: `def evo(pauli, time): return circuit`. After: `def evo(circuit, pauli, time): circuit.compose(...)` (append to "
    "`circuit`; the function returns None).",
    False, ""))

B.append(bc(
    "The default routing for optimization_level 0 changes from StochasticSwap to SabreSwap (1.2). It changes the output of "
    "transpile and generate_preset_pass_manager at level 0 only, and no signature changes.",
    [f"{REL}/1.2/sabre_level0-1524f01965257f3f.yaml@2.3.1"],
    None, "call",
    [T("qiskit.compiler.transpile"), T("qiskit.transpile"),
     T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Before: level 0 with stochastic routing. After: `routing_method='stochastic'` restores it (the 2.0 removal of StochasticSwap means this is not available in 2.x).",
    True, "The 'stochastic' value is removed in 2.0; the note's fallback is therefore unavailable in 2.3.1."))

B.append(bc(
    "VF2Layout and VF2PostLayout: max_trials now counts only improvements in error rate, not complete layouts (2.3). "
    "max_trials=1 is unchanged; the deterministic runtime limit is call_limit.",
    [f"{REL}/2.3/vf2-updates-51c215bb041f2c0f.yaml@2.3.1"],
    None, "call",
    [M("qiskit.transpiler.passes.VF2Layout", "__init__"), M("qiskit.transpiler.passes.VF2PostLayout", "__init__")],
    "Before: `VF2Layout(max_trials=n)` as a runtime limiter. After: `VF2Layout(call_limit=n)`.",
    True, "The 2.3.1 docstring (vf2_layout.py:103) still says max_trials counts complete layouts; the note's counting change is not confirmed in source."))

B.append(bc(
    "Translation plugins must now respect gate directionality in their output (2.0). The preset pass managers no longer "
    "add the fix-up passes, so custom PassManagerStagePlugin subclasses must add GateDirection themselves.",
    [f"{REL}/2.0/translation-direction-40059e267f77e178.yaml@2.3.1"],
    None, "subclass", [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
    "Before: a translation plugin returns a PassManager without directionality. After: append `GateDirection(coupling_map, target)`.",
    True, "2.3.1 common.py:409 still appends CheckGateDirection to pre_opt, so the claim that the preset pass managers no longer fix direction is not confirmed."))

B.append(bc(
    "BasicSimulator no longer simulates classical control flow (2.0), per the note. Not confirmed in source: no control-flow rejection was found under basic_provider/ at 2.3.1.",
    [f"{REL}/2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml@2.3.1"],
    None, "call", [M("qiskit.providers.basic_provider.BasicSimulator", "run")],
    "The note gives no replacement simulator.",
    True, "The client needs a different simulator for control flow; the note does not name one."))

B.append(bc(
    "The deprecated utils decorators deprecate_function and deprecate_arguments are removed in 2.0 (deprecated 0.24). "
    "Confirmed: defs at 1.1.2 utils/deprecation.py:279 and :207; 2.3.1 keeps deprecate_func and deprecate_arg only.",
    [f"{REL}/2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml@2.3.1", "commit 1ae287bd9 (#13448)"],
    "method_removal", "reference",
    [T("qiskit.utils.deprecation.deprecate_function"), T("qiskit.utils.deprecation.deprecate_arguments")],
    "Before: `@deprecate_function(...)` -> After: `@deprecate_func(...)`; `@deprecate_arguments(...)` -> `@deprecate_arg(...)`.",
    False, ""))

B.append(bc(
    "The pulse-based transpiler passes are removed in 2.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, "
    "RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition and NormalizeRXAngle. Confirmed: each class "
    "at 1.1.2 and absent at 2.3.1.",
    [f"{REL}/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.3.1"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.PulseGates"), T("qiskit.transpiler.passes.ValidatePulseGates"),
     T("qiskit.transpiler.passes.RXCalibrationBuilder"), T("qiskit.transpiler.passes.RZXCalibrationBuilder"),
     T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"), T("qiskit.transpiler.passes.EchoRZXWeylDecomposition"),
     T("qiskit.transpiler.passes.NormalizeRXAngle")],
    "No replacement; the pulse-based calibration path is removed.",
    True, "No replacement exists; the client's use must be dropped or moved to a non-pulse path."))

# ---- environment (recorded, not locatable) ------------------------------------------
B.append(bc(
    "Minimum Python rises from 3.8 to 3.9 in 1.3 and to 3.10 in 2.3 (3.9 deprecated in 2.1). Confirmed: pyproject.toml "
    "requires-python >=3.8 at 1.1.2 and >=3.10 at 2.3.1.",
    [f"{REL}/1.3/py3.9-min-now-c9781484a0eb288e.yaml@2.3.1", f"{REL}/2.3/drop-python3.9-6aedf82b4aa9ad54.yaml@2.3.1",
     f"{REL}/2.1/deprecate-3.9-b0c1d363a38cafbd.yaml@2.3.1", "pyproject.toml@1.1.2:8 and @2.3.1:13"],
    None, "environment", None, "", False, ""))

B.append(bc(
    "sympy, symengine and python-dateutil are no longer install requirements (2.1). sympy and symengine are optional: "
    "sympy is needed for ParameterExpression.sympify, array_to_latex, Operator.draw, TemplateOptimization and "
    "SparsePauliOp.simplify with parameters (MissingOptionalLibrary otherwise). Confirmed: requirements.txt and "
    "pyproject.toml at 1.1.2 list all three; 2.3.1 requirements.txt lists none of them.",
    [f"{REL}/2.1/no-sympy-19687d5ca814042c.yaml@2.3.1", f"{REL}/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml@2.3.1",
     f"{REL}/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml@2.3.1", f"{REL}/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml@2.3.1"],
    None, "environment", None,
    "Declare sympy/symengine/python-dateutil in the client's own requirements if it imports them.",
    False, ""))

B.append(bc(
    "Dependency floors rise: rustworkx 0.14.0 -> 0.15.0 (1.2) and numpy >=1.17 -> >=1.21 (2.3.1). Confirmed: 1.1.2 "
    "requirements.txt vs 2.3.1 requirements.txt.",
    [f"{REL}/1.2/update-rustworkx-min-version-4f07aacfebccae80.yaml@2.3.1", "requirements.txt@1.1.2 and @2.3.1"],
    None, "environment", None,
    "Raise the client's floors to match if it pins these.",
    False, ""))

B.append(bc(
    "32-bit platforms (Linux i686, 32-bit Windows) are no longer supported in 2.0; no pre-compiled wheels and no source-build "
    "guarantee. Source check not done: the policy lives in release tooling and CI, not in requirements.",
    [f"{REL}/2.0/64-bit-only-4132f330ec7804b3.yaml@2.3.1"],
    None, "environment", None, "", True,
    "Platform policy is taken from the release note only; the 2.3.1 build configuration was not inspected."))

B.append(bc(
    "macOS x86-64 (Intel) is downgraded from tier 1 to tier 2 in 2.3: wheels are still published, but tests run only at release.",
    [f"{REL}/2.3/macos-x86_64-tier-2-023a00d34984665f.yaml@2.3.1"],
    None, "environment", None, "", True,
    "Release-note only; not a code change, recorded for completeness."))

B.append(bc(
    "QPY versions 10 to 12 require symengine when loaded (2.0): qpy.load raises MissingOptionalLibrary for those payloads "
    "unless symengine 0.11.0 or 0.13.0 is installed. Symengine is capped at <0.14 in 1.2 (fix-qpy-symengine note).",
    [f"{REL}/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml@2.3.1", f"{REL}/1.2/fix-qpy-symengine-compat-858970a9a1d6bc14.yaml@2.3.1"],
    None, "environment", None,
    "Install symengine (0.11.0 or 0.13.0) if the client loads QPY 10-12 payloads.",
    True, "The version pins in the note were not checked against the 2.3.1 QPY loader."))

# ---- finish --------------------------------------------------------------------------
for i, b in enumerate(B):
    b["Id"] = i
    # schema: RequireInfo empty only when RequireInfoFlag is false
    assert (not b["RequireInfoFlag"]) or b["RequireInfo"], f"BC {i} needs RequireInfo"

candidate = {"breaking_changes": B}
out = os.path.join(WORK, "bc_candidate_list.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(candidate, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print("wrote", out, len(B), "entries")
