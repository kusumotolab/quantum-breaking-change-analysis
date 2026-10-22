"""Author bc_candidate_list.json for qiskit 1.2.4 -> 2.1.2 (Stage 1 mining).

Every entry was checked against the library clone: removals by absence at 2.1.2
(package __init__ export diff and offered_before), signature changes by ast
signatures at both tags, behaviour changes by the source line they name, and
release-note text by the note file cited in Reference. Scratch helper; written
to work_dir; run with -I.
"""
import json
import sys

OUT = sys.argv[1]

NOTES = "releasenotes/notes/"
SHA_OLD = "2ce1b09cc91002c5a6f3efb32e38640e63d9e00a"
SHA_NEW = "e87909212fd7bdfdbc3127d6d96edb331f0d97dd"


def ref(name):
    return name


def R(fqn):
    """Non-member target (class, function or module)."""
    return {"fqn": fqn, "member": None}


def M(fqn, member, uncertain=False):
    """Member target; uncertain says whether untraced receivers also count."""
    return {"fqn": fqn, "member": member, "uncertain": uncertain}


BCS = []


def add(bc_type, ctype, targets, desc, refs, adapt, flag, info="", filters=None):
    co = {"type": ctype}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    BCS.append({
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info,
    })


# ---- Providers / BackendV1 model (2.0) ------------------------------------
add("class_removal", "reference",
    [R("qiskit.providers.BackendV1"), R("qiskit.providers.backend.BackendV1"),
     R("qiskit.providers.models"), R("qiskit.providers.backend_compat"),
     R("qiskit.providers.provider")],
    "BackendV1, the qiskit.providers.models data classes (BackendConfiguration, "
    "BackendProperties, PulseDefaults, ...), backend_compat and provider.py were removed "
    "at 2.1.2 (removed in 2.0 after deprecation in 1.2). BackendV1 is superseded by BackendV2. "
    "Source: qiskit/providers/__init__.py no longer binds BackendV1; qiskit/providers/backend.py "
    "has no class BackendV1 at 2.1.2.",
    [NOTES + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)",
     NOTES + "1.2/deprecate-primitives-v1.yaml", "SHA " + SHA_NEW],
    "Before: class MyBackend(BackendV1) / from qiskit.providers.models import BackendConfiguration. "
    "After: class MyBackend(BackendV2) and read configuration from backend.target. No per-class "
    "migration is written in the sources.",
    True,
    "No Before->After mapping for a V1 backend class beyond 'use BackendV2'; the rewrite depends "
    "on how the client built its backend. BackendConfiguration/BackendProperties data is read from "
    "backend.target in the 2.0 notes, not mapped one-to-one.")

add("class_removal", "reference",
    [R("qiskit.providers.Provider"), R("qiskit.providers.ProviderV1")],
    "The abstract base classes Provider and ProviderV1 were removed (deprecated since 1.1). "
    "Source: qiskit/providers/__init__.py at 2.1.2 does not bind them; qiskit/providers/provider.py "
    "is deleted.",
    [NOTES + "2.0/remove_provider_abc-87b611c223311a40.yaml (2.0.0)"],
    "Before: class P(ProviderV1): ... / After: class P: (remove the base) and keep name, backends "
    "and get_backend(self, name=None, **kwargs) as the note's example shows.",
    False)

add("class_removal", "reference",
    [R("qiskit.providers.BackendV2Converter"), R("qiskit.providers.BackendConfigurationError"),
     R("qiskit.providers.BackendPropertyError")],
    "BackendV2Converter and the exceptions BackendConfigurationError and BackendPropertyError "
    "(tied to the removed V1 model) are gone at 2.1.2. Source: not bound in qiskit/providers/__init__.py.",
    [NOTES + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)"],
    "Before: BackendV2Converter(backend_v1) and except BackendConfigurationError / "
    "except BackendPropertyError. After: build a BackendV2 directly and remove those except clauses.",
    True,
    "The sources name no replacement for the converter; catching the removed exceptions has no "
    "equivalent in 2.1.2.")

add("method_removal", "reference",
    [R("qiskit.providers.convert_to_target"),
     R("qiskit.transpiler.target.target_to_backend_properties")],
    "convert_to_target (V1 to Target) and target_to_backend_properties (Target to V1 "
    "BackendProperties) were removed. Source: no binding at 2.1.2; target.py defines no "
    "target_to_backend_properties at 2.1.2.",
    [NOTES + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)"],
    "Before: convert_to_target(conf, props, defaults) / target_to_backend_properties(target). "
    "After: build Target with Target.from_configuration(...) from the BackendV2 data.",
    True,
    "The 2.0 note does not give a Before->After for these two functions; the Target.from_configuration "
    "argument list was not compared to convert_to_target's.")

# ---- Primitives V1 (2.0) ---------------------------------------------------
add("class_removal", "reference",
    [R("qiskit.primitives.Estimator"), R("qiskit.primitives.Sampler"),
     R("qiskit.primitives.BackendEstimator"), R("qiskit.primitives.BackendSampler"),
     R("qiskit.primitives.estimator"), R("qiskit.primitives.sampler"),
     R("qiskit.primitives.backend_estimator"), R("qiskit.primitives.backend_sampler")],
    "Primitive V1 implementations Estimator, Sampler, BackendEstimator, BackendSampler and their "
    "modules were removed (deprecated in 1.2). Source: qiskit/primitives/__init__.py no longer binds "
    "them; the four modules are deleted at 2.1.2. V2 replacements StatevectorEstimator, "
    "StatevectorSampler, BackendEstimatorV2 and BackendSamplerV2 are bound at 2.1.2.",
    [NOTES + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)",
     NOTES + "1.2/deprecate-primitives-v1.yaml"],
    "Before: Estimator().run(circuits, observables, parameter_values) / After: "
    "StatevectorEstimator().run(pubs) or BackendEstimatorV2 (replacement named in the note). The V2 "
    "call shape (pubs and PrimitiveResult) differs; the sources give no literal before/after.",
    True,
    "The V1->V2 call and result shape differ; no official before/after is in the sources, so the "
    "rewrite depends on how the client uses the result object.")

add("alias_removal", "reference",
    [R("qiskit.primitives.BaseEstimator"), R("qiskit.primitives.BaseSampler"),
     R("qiskit.primitives.base.BaseEstimator"), R("qiskit.primitives.base.BaseSampler")],
    "The non-versioned aliases BaseEstimator and BaseSampler (aliases of the V1 base classes) "
    "are no longer bound by qiskit.primitives or qiskit.primitives.base at 2.1.2. "
    "BaseEstimatorV1, BaseSamplerV1, BaseEstimatorV2 and BaseSamplerV2 remain.",
    [NOTES + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)",
     NOTES + "1.2/deprecate-primitives-v1.yaml"],
    "Before: from qiskit.primitives import BaseEstimator / After: from qiskit.primitives import "
    "BaseEstimatorV1 (or BaseEstimatorV2 if the client targets the V2 interface).",
    False)

add("method_removal", "reference",
    [R("qiskit.primitives.utils.init_circuit"), R("qiskit.primitives.utils.init_observable")],
    "init_circuit (Statevector -> circuit) and init_observable (str or operator -> SparsePauliOp) "
    "were removed from qiskit.primitives.utils with the V1 primitives. Source: defined at 1.2.4, absent "
    "at 2.1.2.",
    [NOTES + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)"],
    "Before: qc = init_circuit(state) / After: qc = QuantumCircuit(state.num_qubits); "
    "qc.initialize(state). Before: obs = init_observable(s) / After: obs = SparsePauliOp(s).",
    False)

add("method_removal", "reference",
    [R("qiskit.primitives.utils.final_measurement_mapping")],
    "final_measurement_mapping was removed from qiskit.primitives.utils at 2.1.2 (V1 utility). "
    "Source: defined at 1.2.4 (qiskit/primitives/utils.py:87), absent at 2.1.2.",
    [NOTES + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)"],
    "Before: mapping = final_measurement_mapping(qc) / After: use qc.layout with "
    "SparsePauliOp.apply_layout(layout) (both exist at 2.1.2), or mthree.utils.final_measurement_mapping.",
    True,
    "The old return value (dict[int, int]) is not the same object as the layout API; the mapping from "
    "the old dict to the new layout is not given in the sources.")

# ---- Fake V1 backends (2.0) ------------------------------------------------
add("class_removal", "reference",
    [R("qiskit.providers.fake_provider.FakeBackend"),
     R("qiskit.providers.fake_provider.FakePulseBackend"),
     R("qiskit.providers.fake_provider.FakeQasmBackend"),
     R("qiskit.providers.fake_provider.Fake1Q"),
     R("qiskit.providers.fake_provider.FakeOpenPulse2Q"),
     R("qiskit.providers.fake_provider.FakeOpenPulse3Q"),
     R("qiskit.providers.fake_provider.Fake5QV1"),
     R("qiskit.providers.fake_provider.Fake20QV1"),
     R("qiskit.providers.fake_provider.Fake7QPulseV1"),
     R("qiskit.providers.fake_provider.Fake27QPulseV1"),
     R("qiskit.providers.fake_provider.Fake127QPulseV1"),
     R("qiskit.providers.fake_provider.backends_v1"),
     R("qiskit.providers.fake_provider.fake_backend"),
     R("qiskit.providers.fake_provider.fake_pulse_backend"),
     R("qiskit.providers.fake_provider.fake_qasm_backend"),
     R("qiskit.providers.fake_provider.fake_1q"),
     R("qiskit.providers.fake_provider.fake_openpulse_2q"),
     R("qiskit.providers.fake_provider.fake_openpulse_3q")],
    "All BackendV1-based fake backends were removed: the base classes FakeBackend, FakePulseBackend, "
    "FakeQasmBackend; Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q; and the legacy fakes Fake5QV1, Fake20QV1, "
    "Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 with their backends_v1 modules. Source: none is bound "
    "by qiskit/providers/fake_provider/__init__.py at 2.1.2; the modules are deleted. Other fake backends "
    "(V2 fakes and GenericBackendV2) remain.",
    [NOTES + "2.0/remove-fake-v1-backends-b66bc47886702904.yaml (2.0.0)"],
    "Before: from qiskit.providers.fake_provider import Fake5QV1; backend = Fake5QV1() / After: "
    "from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5).",
    True,
    "GenericBackendV2 is the note's replacement for tests, but it does not reproduce a particular fake "
    "device's coupling, basis or noise; the client's dependence on those specifics is not known from the sources.")

# ---- Removed top-level entry points (2.0) ---------------------------------
add("method_removal", "reference",
    [R("qiskit.assemble"), R("qiskit.schedule"), R("qiskit.sequence"),
     R("qiskit.compiler.assemble"), R("qiskit.compiler.schedule"), R("qiskit.compiler.sequence")],
    "assemble (Qobj generation), schedule and sequence (circuit-to-pulse) were removed. Source: qiskit/__init__.py "
    "and qiskit/compiler/__init__.py no longer bind them at 2.1.2.",
    [NOTES + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml (2.0.0)",
     NOTES + "2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (2.0.0)"],
    "assemble: drop the Qobj step; transpile and submit circuits directly (per the note). schedule / sequence: "
    "no replacement in the sources.",
    True,
    "No code-level replacement for schedule/sequence; for assemble the note says the pipeline no longer needs "
    "Qobj but gives no literal before/after for the backend submission.")

add(None, "import",
    [R("qiskit.assembler"), R("qiskit.qobj"), R("qiskit.compiler.assembler"),
     R("qiskit.compiler.scheduler"), R("qiskit.compiler.sequencer"), R("qiskit.scheduler")],
    "The modules qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig), "
    "qiskit.qobj (the Qobj model), qiskit.compiler.assembler/scheduler/sequencer and qiskit.scheduler were "
    "removed. Source: the packages are absent at 2.1.2.",
    [NOTES + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml (2.0.0)",
     NOTES + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)",
     NOTES + "2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (2.0.0)"],
    "Before: from qiskit.qobj import QasmQobj / from qiskit.assembler import RunConfig. After: no Qobj; remove the import.",
    True,
    "No replacement module for the Qobj workflow; the note points to transpile and primitives instead.")

add(None, "import",
    [R("qiskit.pulse"), R("qiskit.visualization.pulse_v2")],
    "Qiskit Pulse was removed in 2.0 (deprecated in 1.3): qiskit.pulse and qiskit.visualization.pulse_v2 are "
    "deleted at 2.1.2, together with the pulse-based parts of QuantumCircuit, Target, DAG and QPY (see the "
    "related records below).",
    [NOTES + "2.0/remove-pulse-eb43f66499092489.yaml (2.0.0)",
     NOTES + "1.3/deprecate-pulse-package-07a621be1db7fa30.yaml"],
    "Before: from qiskit.pulse import Schedule / After: none in the library; the note says Pulse users stay on "
    "1.x or move to Qiskit Dynamics (on hold).",
    True,
    "No in-library replacement; the Stage 2 decision is per client (stay on a version that has Pulse, or remove the pulse code).")

add("method_removal", "reference",
    [R("qiskit.visualization.pulse_drawer")],
    "pulse_drawer was removed from qiskit.visualization along with the pulse package (deprecated in 1.3). "
    "Source: qiskit/visualization/__init__.py no longer binds it at 2.1.2.",
    [NOTES + "2.0/remove-pulse-eb43f66499092489.yaml (2.0.0)",
     NOTES + "1.3/deprecate-pulse-package-07a621be1db7fa30.yaml"],
    "Before: pulse_drawer(schedule) / After: none in the library.",
    True,
    "No replacement in the sources.")

add("method_removal", "reference",
    [M("qiskit.circuit.Instruction", "assemble", False),
     M("qiskit.circuit.instruction.Instruction", "assemble", False)],
    "Instruction.assemble was removed with the Qobj/assembler workflow at 2.1.2. Source: no 'def assemble' in "
    "qiskit/circuit at 2.1.2.",
    [NOTES + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml (2.0.0)"],
    "Before: instruction.assemble(...) / After: remove the call; no replacement in the note.",
    True,
    "No replacement in the sources.")

# ---- Instruction condition / duration / unit (2.0, deprecated 1.3) --------
add("field_removal", "reference",
    [M("qiskit.circuit.Instruction", "duration", False), M("qiskit.circuit.Instruction", "unit", False),
     M("qiskit.circuit.Instruction", "condition", False),
     M("qiskit.circuit.instruction.Instruction", "duration", False),
     M("qiskit.circuit.instruction.Instruction", "unit", False),
     M("qiskit.circuit.instruction.Instruction", "condition", False),
     M("qiskit.circuit.Gate", "duration", False), M("qiskit.circuit.Gate", "unit", False),
     M("qiskit.circuit.Gate", "condition", False)],
    "The deprecated Instruction and Gate attributes duration, unit and condition were removed (deprecated in 1.3). "
    "Source: qiskit/circuit/instruction.py at 1.2.4 defines them as properties backed by _duration/_unit; "
    "the 2.1.2 file has no such properties. QuantumCircuit.duration and unit stay (they are deprecated until 3.0).",
    [NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)",
     NOTES + "1.3/deprecate-unit-duration-48b76c957bac5691.yaml"],
    "Before: gate.duration = 100 / After: set the duration on the backend Target (InstructionProperties.duration, "
    "seconds), as the note describes. Before: gate.condition / After: use IfElseOp (see the c_if record).",
    True,
    "Duration is a per-backend property; the note gives the Target route but a call-site rewrite depends on the client's use.")

add("method_removal", "reference",
    [M("qiskit.circuit.Instruction", "c_if", True), M("qiskit.circuit.Instruction", "condition_bits", True),
     M("qiskit.circuit.Gate", "c_if", True), M("qiskit.circuit.InstructionSet", "c_if", True)],
    "Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed (deprecated in 1.3). "
    "Source: qiskit/circuit/instructionset.py at 2.1.2 has no c_if (confirmed by ast); Instruction has no c_if or "
    "condition_bits at 2.1.2 (instruction.py).",
    [NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)",
     NOTES + "1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml"],
    "Before: qc.x(0).c_if(0, 1) / After: with qc.if_test((qc.clbits[0], True)): qc.x(0). "
    "Before: qc.z(1).c_if(1, 0) / After: with qc.if_test((qc.clbits[1], False)): qc.z(1). "
    "(Note example, with the variable named qc here.)",
    False)

# ---- QuantumCircuit / DAG calibrations and helper methods (2.0) ------------
add("field_removal", "reference",
    [M("qiskit.circuit.QuantumCircuit", "calibrations", True), M("qiskit.dagcircuit.DAGCircuit", "calibrations", True),
     M("qiskit.dagcircuit.DAGDependency", "calibrations", True)],
    "The calibrations property was removed from QuantumCircuit, DAGCircuit and DAGDependency with Pulse "
    "(2.0). Source: the property is defined at 1.2.4 (quantumcircuit.py:1324, dagcircuit.py:190, "
    "dagdependency.py:149) and absent at 2.1.2.",
    [NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)"],
    "Before: qc.calibrations[...] / After: none in the library (pulse calibrations are gone).",
    True,
    "No replacement; depends on whether the client used calibrations for hardware pulses.")

add("method_removal", "reference",
    [M("qiskit.circuit.QuantumCircuit", "add_calibration", True),
     M("qiskit.circuit.QuantumCircuit", "has_calibration_for", True),
     M("qiskit.dagcircuit.DAGCircuit", "add_calibration", True),
     M("qiskit.dagcircuit.DAGCircuit", "has_calibration_for", True)],
    "QuantumCircuit.add_calibration, QuantumCircuit.has_calibration_for, DAGCircuit.add_calibration and "
    "DAGCircuit.has_calibration_for were removed with Pulse (2.0). Source: absent from quantumcircuit.py and "
    "dagcircuit.py at 2.1.2.",
    [NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)"],
    "Before: qc.add_calibration(gate, qubits, schedule) / After: none in the library.",
    True,
    "No replacement in the sources.")

add("method_removal", "reference",
    [M("qiskit.circuit.QuantumCircuit", "cast", False), M("qiskit.circuit.QuantumCircuit", "cbit_argument_conversion", False),
     M("qiskit.circuit.QuantumCircuit", "cls_instances", False), M("qiskit.circuit.QuantumCircuit", "cls_prefix", False),
     M("qiskit.circuit.QuantumCircuit", "qbit_argument_conversion", False)],
    "Five QuantumCircuit helper methods (cast, cbit_argument_conversion, cls_instances, cls_prefix, "
    "qbit_argument_conversion) were removed after deprecation in 1.2. Source: defined at 1.2.4 "
    "(quantumcircuit.py:1431, 1449, 2321, 2342, 2377) and absent at 2.1.2.",
    [NOTES + "2.0/remove-circuit-cruft-30740668cf2f04e0.yaml (2.0.0)"],
    "No replacement; the note says these were internal and never public API.",
    True,
    "The note says no replacement is provided; a client that called them needs its own helper.")

add("field_removal", "reference",
    [M("qiskit.dagcircuit.DAGNode", "sort_key", False), M("qiskit.dagcircuit.DAGOpNode", "sort_key", False),
     M("qiskit.dagcircuit.DAGInNode", "sort_key", False), M("qiskit.dagcircuit.DAGOutNode", "sort_key", False)],
    "The DAGNode.sort_key attribute was removed (deprecated in 1.4). Source: crates/circuit/src/dag_node.rs at "
    "1.2.4 has the sort_key argument path; at 2.1.2 the sort key is no longer a node attribute.",
    [NOTES + "2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml (2.0.0)"],
    "Before: node.sort_key / After: reproduce it from the node's wires, as in the note's get_sort_key example.",
    False)

add("optional_param_removal", "call",
    [M("qiskit.dagcircuit.DAGNode", "__init__", False), M("qiskit.dagcircuit.DAGOpNode", "__init__", False),
     M("qiskit.dagcircuit.DAGInNode", "__init__", False), M("qiskit.dagcircuit.DAGOutNode", "__init__", False)],
    "The deprecated keyword argument dag of DAGNode and its subclasses was removed. Source: 1.2.4 "
    "dag_node.rs signature (op, qargs=None, cargs=None, *, dag=None) (keyword-only); 2.1.2 is "
    "(op, qargs=None, cargs=None).",
    [NOTES + "2.0/removal_13022-13f237b337e3d5fb.yaml (2.0.0)", "crates/circuit/src/dag_node.rs @1.2.4 vs @2.1.2"],
    "Before: DAGOpNode(op, qargs, cargs, dag=dag) / After: DAGOpNode(op, qargs, cargs) (dag was ignored since 1.3).",
    False,
    "",
    filters={"keywords": ["dag"]})

add(None, "write",
    [M("qiskit.dagcircuit.DAGOpNode", "op", True)],
    "Assigning DAGOpNode.op no longer changes the DAG: DAG nodes are returned as new Python objects, and the "
    "2.1.2 node has no 'op' setter (crates/circuit/src/dag_node.rs at 2.1.2 defines only the _node_id setter; "
    "1.2.4 had set_op).",
    [NOTES + "1.3/dag-oxide-60b3d7219cb21703.yaml (1.3.0)"],
    "Before: for node in dag.op_nodes(): node.op = new_op / After: for node in dag.op_nodes(): "
    "dag.substitute_node(node, new_op).",
    False)

add(None, "call",
    [M("qiskit.dagcircuit.DAGCircuit", "control_flow_op_nodes", True)],
    "DAGCircuit.control_flow_op_nodes now always returns a list (an empty list when there are none). "
    "Previously it returned None when empty. Source: the Rust method returns Vec at 2.1.2 "
    "(crates/circuit/src/dag_circuit.rs:3242).",
    [NOTES + "2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml (2.0.0)"],
    "Before: nodes = dag.control_flow_op_nodes(); if nodes is None: ... / After: if not nodes: ...",
    False)

add(None, "read",
    [M("qiskit.circuit.CircuitInstruction", "params", True)],
    "Note says CircuitInstruction.params no longer contains the matrix for a UnitaryGate operation, with the "
    "matrix kept on UnitaryGate.params. The 2.1.2 source has UnitaryGate handling in circuit_instruction.rs but "
    "the params accessor was not located to confirm the claim.",
    [NOTES + "2.0/unitary-gate-rs-e51f0928d053accd.yaml (2.0.0)"],
    "Before: inst.params[0] for a unitary instruction / After: inst.operation.params (or inst.matrix) as the note says.",
    True,
    "The change is stated in the 2.0 note; the 2.1.2 accessor was not confirmed in source, so the locator pattern is kept for review.")

# ---- Bit / Register / module paths (2.0) ----------------------------------
add(None, "environment", None,
    "Release note says Bit and Register (and subclasses) can no longer be subclassed, and the base Bit and "
    "Register cannot be instantiated; identity (is) is not guaranteed. Source conflicts: crates/circuit/src/bit.rs "
    "at 2.1.2 declares #[pyclass(subclass, name = \"Bit\", ...)] (line 157) and the register classes also carry "
    "subclass. Only the docstring 'cannot be instantiated directly' was seen.",
    [NOTES + "2.0/add-bit-register-rust-979dd113aefb3563.yaml (2.0.0)", "crates/circuit/src/bit.rs @2.1.2:157,386,643"],
    "Unconfirmed; no adaptation until checked at runtime (subclassing a Bit or Register should fail if the note is right).",
    True,
    "Note and source disagree on subclassing; a runtime check is needed before any locator pattern is written. Not locatable as recorded.")

add(None, "import",
    [R("qiskit.circuit.bit"), R("qiskit.circuit.register"), R("qiskit.circuit.classicalregister"),
     R("qiskit.circuit.quantumregister")],
    "The modules qiskit.circuit.bit, register, classicalregister and quantumregister are gone at 2.1.2 "
    "(the classes moved to the Rust core). Source: qiskit/circuit/__init__.py at 1.2.4 imported Bit/Register/"
    "ClassicalRegister/QuantumRegister from these files; at 2.1.2 the names are still exported from qiskit.circuit.",
    [NOTES + "2.0/add-bit-register-rust-979dd113aefb3563.yaml (2.0.0)",
     "qiskit/circuit/__init__.py @1.2.4:1227-1248"],
    "Before: from qiskit.circuit.classicalregister import ClassicalRegister / After: from qiskit.circuit import ClassicalRegister "
    "(the same names are exported there).",
    False)

add("method_removal", "reference",
    [R("qiskit.circuit.add_control"), R("qiskit.circuit.add_control.add_control")],
    "The internal qiskit.circuit.add_control.add_control was removed; the module is now private "
    "(qiskit/circuit/_add_control.py) and gone under the old name at 2.1.2.",
    [NOTES + "2.0/private-add_control-2367872c0f7136c4.yaml (2.0.0)"],
    "Before: add_control(SomeGate(...), ...) / After: SomeGate(...).control(...) (Gate.control), as the note says.",
    False)

add("method_removal", "reference",
    [R("qiskit.circuit.random_circuit"), R("qiskit.circuit.random_clifford_circuit")],
    "random_circuit and random_clifford_circuit are no longer exported from qiskit.circuit at 2.1.2 (they live in "
    "qiskit.circuit.random). Source: offered by qiskit.circuit.random at 1.2.4 and 2.1.2; dropped from qiskit.circuit.",
    [NOTES + "1.3/extended-random-circuits-049b67cce39003f4.yaml (1.3.0)",
     NOTES + "1.3/add-random-clifford-util-5358041208729988.yaml (1.3.0)"],
    "Before: from qiskit.circuit import random_circuit / After: from qiskit.circuit.random import random_circuit.",
    False)

add("method_removal", "reference",
    [R("qiskit.circuit.library.mcrx"), R("qiskit.circuit.library.mcry"), R("qiskit.circuit.library.mcrz"),
     R("qiskit.circuit.library.standard_gates.mcrx"), R("qiskit.circuit.library.standard_gates.mcry"),
     R("qiskit.circuit.library.standard_gates.mcrz")],
    "The module-level mcrx, mcry and mcrz functions were removed from qiskit.circuit.library (the 1.2.4 functions took "
    "the circuit as self and were used as functions). Source: multi_control_rotation_gates.py is deleted; "
    "QuantumCircuit.mcrx/mcry/mcrz exist at 2.1.2 with the same parameters.",
    [NOTES + "2.0/fix-multi-controlled-rotation-gates-with-parameter-12a04701d0cd095b.yaml (2.0.0)",
     "qiskit/circuit/library/standard_gates/multi_control_rotation_gates.py @1.2.4"],
    "Before: from qiskit.circuit.library import mcrx; mcrx(qc, theta, controls, target) / After: "
    "qc.mcrx(theta, controls, target) (same parameters at 2.1.2).",
    False)

add("class_removal", "reference",
    [R("qiskit.circuit.classicalfunction.BooleanExpression"), R("qiskit.circuit.classicalfunction.ClassicalFunction"),
     R("qiskit.circuit.classicalfunction.classical_function"), R("qiskit.circuit.classicalfunction")],
    "The classical_function module (ClassicalFunction, BooleanExpression, classical_function) was removed "
    "(tweedledum dependency). Source: qiskit/circuit/classicalfunction/ is deleted at 2.1.2.",
    [NOTES + "2.0/remove_classical_function-7d9057bc5c77d268.yaml (2.0.0)",
     NOTES + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml (2.0.0)"],
    "Before: BooleanExpression(expr) / After: BitFlipOracleGate or PhaseOracleGate (qiskit.circuit.library) per the note.",
    True,
    "The note gives the replacement gates but no mapping from BooleanExpression/ClassicalFunction/classical_function to them.")

add("optional_param_removal", "call",
    [M("qiskit.circuit.library.PhaseOracle", "__init__", False)],
    "PhaseOracle no longer accepts the synthesizer argument, and expression must be a string. Source: "
    "PhaseOracle(self, expression, synthesizer=None, var_order=None) at 1.2.4 and PhaseOracle(self, expression, "
    "var_order=None) at 2.1.2.",
    [NOTES + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml (2.0.0)"],
    "Before: PhaseOracle(expr, synthesizer=s) / After: PhaseOracle(expr).",
    False)

# ---- Transpiler arguments (2.0) -------------------------------------------
add("optional_param_removal", "call",
    [R("qiskit.compiler.transpile"), R("qiskit.transpiler.generate_preset_pass_manager"),
     R("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "transpile and generate_preset_pass_manager no longer accept instruction_durations and timing_constraints "
    "(deprecated in 1.3). Source: both are in the 1.2.4 signatures and absent from the 2.1.2 signatures.",
    [NOTES + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)",
     NOTES + "1.3/fixes_13306-f9883a733491a72f.yaml (1.3.0)"],
    "Before: transpile(qc, backend, instruction_durations=d) / After: build Target.from_configuration(..., "
    "instruction_durations=d) and pass target=target (the note shows this; Target.from_configuration keeps both args at 2.1.2).",
    False)

add("optional_param_removal", "call",
    [R("qiskit.compiler.transpile"), R("qiskit.transpiler.generate_preset_pass_manager"),
     R("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
     M("qiskit.transpiler.PassManagerConfig", "__init__", False),
     M("qiskit.transpiler.Target", "from_configuration", False)],
    "backend_properties was removed from transpile, generate_preset_pass_manager, PassManagerConfig and "
    "Target.from_configuration (BackendProperties is a V1 model). Source: present in the 1.2.4 signatures "
    "(transpile, generate_preset_pass_manager, PassManagerConfig, Target.from_configuration), absent at 2.1.2.",
    [NOTES + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)"],
    "Before: transpile(qc, backend_properties=props) / After: transpile(qc, target=backend.target) (the backend's "
    "Target carries the gate errors and durations, per the note).",
    False)

add("optional_param_removal", "call",
    [R("qiskit.compiler.transpile"), R("qiskit.transpiler.generate_preset_pass_manager"),
     R("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
     M("qiskit.transpiler.PassManagerConfig", "__init__", False),
     M("qiskit.transpiler.Target", "from_configuration", False)],
    "inst_map (an InstructionScheduleMap, pulse-based) was removed from transpile, generate_preset_pass_manager, "
    "PassManagerConfig and Target.from_configuration with Pulse. Source: present at 1.2.4 signatures, absent at 2.1.2.",
    [NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)",
     NOTES + "1.3/deprecate-pulse-package-07a621be1db7fa30.yaml (1.3.0)"],
    "Before: transpile(qc, inst_map=m) / After: none in the library; drop the argument (the pulse calibrations it carries are gone).",
    True,
    "The sources give no replacement for InstructionScheduleMap-based custom calibrations.")

add("optional_param_removal", "call",
    [M("qiskit.transpiler.passes.DenseLayout", "__init__", False),
     M("qiskit.transpiler.passes.VF2Layout", "__init__", False),
     M("qiskit.transpiler.passes.VF2PostLayout", "__init__", False),
     M("qiskit.transpiler.passes.UnitarySynthesis", "__init__", False),
     R("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"),
     R("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    "The BackendProperties arguments of several passes and helpers were removed in favour of target: "
    "DenseLayout.backend_prop, VF2Layout.properties, VF2PostLayout.properties and coupling_map, "
    "UnitarySynthesis.backend_props, generate_translation_passmanager.backend_props, "
    "generate_routing_passmanager.backend_properties. Source: each is in 1.2.4's signature and absent at 2.1.2.",
    [NOTES + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)"],
    "Before: VF2Layout(coupling_map=cm, properties=props) / After: VF2Layout(target=target) (the note says the pass takes "
    "only target now).",
    False)

add("param_reordering", "call",
    [R("qiskit.compiler.transpile"), R("qiskit.transpiler.generate_preset_pass_manager")],
    "Because inst_map, backend_properties, instruction_durations and timing_constraints were removed, the positional "
    "order of later transpile / generate_preset_pass_manager arguments changed (for example coupling_map moves from "
    "position 4 to 3 in transpile). Source: 1.2.4 and 2.1.2 signatures compared with ast.",
    [NOTES + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)",
     "qiskit/compiler/transpiler.py @1.2.4 vs @2.1.2"],
    "Before: transpile(qc, backend, None, None, cmap) / After: pass arguments by keyword: transpile(qc, backend, coupling_map=cmap).",
    False)

add("optional_param_addition", "call",
    [R("qiskit.compiler.transpile"), R("qiskit.transpiler.generate_preset_pass_manager")],
    "transpile and generate_preset_pass_manager gained qubits_initially_zero=True: the transpiler now assumes the "
    "circuit's qubits start in |0> unless this is False (behaviour change behind a new default). Source: the 2.1.2 "
    "signatures include qubits_initially_zero: bool = True.",
    [NOTES + "1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml (1.3.0)"],
    "Before: transpile(qc, ...) on a circuit that does not start in |0> / After: transpile(qc, ..., "
    "qubits_initially_zero=False).",
    False,
    "",
    filters={"omits": [{"name": "qubits_initially_zero", "position": None}]})

add("default_value_change", "call",
    [R("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
     R("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
    "The default of generate_routing_passmanager's seed_transpiler changed from None to -1 (randomisation in "
    "VF2PostLayout is disabled by default). Source: seed_transpiler=None at 1.2.4 (common.py:279) and seed_transpiler=-1 "
    "at 2.1.2 (common.py:284).",
    [NOTES + "2.0/vf2-order-3ef2b4ca5ebd0588.yaml (2.0.0)"],
    "Before: generate_routing_passmanager(...) relying on seed None / After: pass seed_transpiler=None explicitly to keep the old default.",
    False,
    "",
    filters={"omits": [{"name": "seed_transpiler", "position": None}]})

add("default_value_change", "call",
    [M("qiskit.transpiler.passes.SolovayKitaev", "__init__", False),
     M("qiskit.transpiler.passes.synthesis.SolovayKitaev", "__init__", False)],
    "SolovayKitaev's default recursion_degree changed from 3 to 5 (and a new depth=12 argument, with basis_gates "
    "added). The release note calls the defaults reps=5 and depth=12; the 2.1.2 signature uses recursion_degree=5 "
    "(source is authoritative). Source: solovay_kitaev_synthesis.py at 1.2.4 vs 2.1.2.",
    [NOTES + "2.1/sk-rust-cfd5b85115e7e858.yaml (2.1.0)"],
    "Before: SolovayKitaev() / After: SolovayKitaev(recursion_degree=3) to keep the old depth, or leave the new default.",
    False,
    "",
    filters={"omits": [{"name": "recursion_degree", "position": None}]})

add("default_value_change", "call",
    [R("qiskit.qpy.dump"), R("qiskit.qpy.interface.dump")],
    "qpy.dump's use_symengine default changed from True to False (QPY no longer needs symengine/sympy for "
    "ParameterExpression unless asked). Source: qiskit/qpy/interface.py dump(..., use_symengine=True, ...) at 1.2.4 and "
    "use_symengine=False at 2.1.2.",
    [NOTES + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (2.0.0)"],
    "Before: qpy.dump(circuits, f) / After: qpy.dump(circuits, f, use_symengine=True) when the old encoding is needed "
    "(this requires symengine to be installed).",
    False,
    "",
    filters={"omits": [{"name": "use_symengine", "position": 3}]})

add("default_value_change", "call",
    [R("qiskit.qpy.dump"), R("qiskit.qpy.interface.dump")],
    "qpy.dump's default format version changed from QPY_VERSION 12 (1.2.4) to 15 (2.1.2). Source: "
    "qiskit/qpy/common.py QPY_VERSION = 12 at 1.2.4 and 15 at 2.1.2; dump's version default is common.QPY_VERSION.",
    [NOTES + "1.3/add-qpy-v13-3b22ae33045af6c1.yaml (1.3.0)",
     NOTES + "2.1/annotation-frameworkd-d9f86b90720359b5.yaml (2.1.0)"],
    "Before: qpy.dump(circuits, f) / After: qpy.dump(circuits, f, version=13) (or 14/15) when the reader is older.",
    True,
    "The version the consumers of the payload can read is not known from the client code; the choice of version needs the consumer's Qiskit version.",
    filters={"omits": [{"name": "version", "position": 4}]})

add(None, "call",
    [R("qiskit.qpy.dump"), R("qiskit.qpy.interface.dump")],
    "qpy.dump raises for format versions below QPY_COMPATIBILITY_VERSION 13 (raised from 10). Source: "
    "QPY_COMPATIBILITY_VERSION = 10 at 1.2.4 and 13 at 2.1.2 (qiskit/qpy/common.py).",
    [NOTES + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (2.0.0)"],
    "Before: qpy.dump(circuits, f, version=10) / After: version=13 (or newer); payloads then need Qiskit >= 1.3 to read.",
    False)

add("default_value_change", "call",
    [M("qiskit.circuit.QuantumCircuit", "draw", True), R("qiskit.visualization.circuit_drawer")],
    "The default for idle_wires in every circuit drawer changed: before, it resolved to True (show all wires); now it "
    "is 'auto' (hide idle wires if the circuit has a layout). The config key circuit_idle_wires defaults to 'auto' too. "
    "Source: circuit_visualization.py resolves default_idle_wires = config.get('circuit_idle_wires', True) at 1.2.4 and "
    "config.get('circuit_idle_wires', 'auto') at 2.1.2.",
    [NOTES + "2.0/closes_12361-d3ea2c442a4a74a7.yaml (2.0.0)"],
    "Before: qc.draw() on a laid-out circuit showing all wires / After: qc.draw(idle_wires=True).",
    False,
    "",
    filters={"omits": [{"name": "idle_wires", "position": None}]})

add(None, "call",
    [M("qiskit.circuit.QuantumCircuit", "measure_active", True)],
    "measure_active creates its classical register named 'meas' instead of 'measure' (the old name clashed with an "
    "OpenQASM reserved word). Source: quantumcircuit.py at 2.1.2 uses _create_creg(..., 'meas'); at 1.2.4 it used "
    "'measure' (line 3927).",
    [NOTES + "2.0/closes_12345-2356fd2d919e3f4a.yaml (2.0.0)"],
    "Before: a lookup of the register by name 'measure' / After: use the name 'meas'.",
    False)

add("required_param_removal", "call",
    [M("qiskit.result.Result", "__init__", False)],
    "Result's qobj_id argument (a required positional parameter at 1.2.4) is no longer a named parameter; it is accepted "
    "only through **kwargs and stored in metadata. Source: Result(self, backend_name, backend_version, qobj_id, job_id, "
    "success, results, ...) at 1.2.4 and Result(self, backend_name=None, backend_version=None, job_id=None, success=None, "
    "results=None, ...) at 2.1.2. The note says positional arguments are now disabled, but the 2.1.2 signature still "
    "accepts them and does not enforce keyword-only, so a positional call silently binds the wrong values.",
    [NOTES + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "qiskit/result/result.py @1.2.4 vs @2.1.2"],
    "Before: Result(name, ver, qobj_id, job_id, success, results) / After: Result(backend_name=name, backend_version=ver, "
    "job_id=job_id, success=success, results=results, qobj_id=qobj_id) (qobj_id now lands in metadata).",
    False)

add(None, "call",
    [M("qiskit.synthesis.evolution.ProductFormula", "__init__", False),
     M("qiskit.synthesis.evolution.LieTrotter", "__init__", False),
     M("qiskit.synthesis.evolution.SuzukiTrotter", "__init__", False),
     M("qiskit.synthesis.evolution.QDrift", "__init__", False)],
    "The atomic_evolution callable passed to ProductFormula and its subclasses changed signature: it now takes the "
    "circuit to append to, then the operator and time (atomic_evolution(circuit, operator, time=1)), instead of returning "
    "a circuit from (operator, time). Source: product_formula.py at 2.1.2 calls self.atomic_evolution(circuit, operator, "
    "time=1).",
    [NOTES + "2.0/fixes_13858-2dacfc0431c1a6ea.yaml (2.0.0)"],
    "Before: def my_evo(op, time): return circuit / After: def my_evo(circuit, op, time): circuit.append(...) (the note's "
    "new signature).",
    False)

add(None, "call",
    [R("qiskit.circuit.library.excitation_preserving"), M("qiskit.circuit.library.ExcitationPreserving", "__init__", False)],
    "excitation_preserving and ExcitationPreserving now build the circuit from one XXPlusYYGate instead of an RXXGate followed "
    "by an RYYGate (equivalent unitary, different gate list). Source: the note says so; the change is in the circuit "
    "construction, which the gate-name check here did not compare.",
    [NOTES + "2.1/excitation-preserving-xx-plus-yy-7c72028cd09f9d04.yaml (2.1.0)"],
    "No code change is needed for the unitary. A client that inspects gate names (rxx/ryy) must match xx_plus_yy instead.",
    True,
    "The unitary is equivalent per the note; whether the client inspects gate names is a per-client question.")

add(None, "read",
    [M("qiskit.circuit.library.HalfAdderGate", "definition", False)],
    "HalfAdderGate.definition now uses adder_ripple_r25 (no ancillas) instead of the QFT adder. Source: the note says so; "
    "not compared here beyond the release note.",
    [NOTES + "2.1/add-new-half-adder-6532be58252b2a86.yaml (2.1.0)"],
    "Before: HalfAdderGate().definition / After: adder_qft_d00(...) gives the old definition (per the note).",
    True,
    "The argument list of adder_qft_d00 was not checked against source; the rewrite needs that check.")

add(None, "call",
    [M("qiskit.transpiler.passes.RemoveIdentityEquivalent", "__init__", False)],
    "RemoveIdentityEquivalent's threshold for treating a gate as identity rose from machine epsilon to 1e-12 (and the "
    "commutation checker uses 1 - 1e-12). Near-identity gates are now removed where they were kept before. Source: "
    "the threshold is in the pass body (not compared line by line here).",
    [NOTES + "2.0/cc-gate-fidelity-bde7a01dc8c56e29.yaml (2.0.0)"],
    "No code change; the pass now removes more near-identity gates.",
    True,
    "Whether the client's output depends on this threshold is per-client.")

add(None, "call",
    [R("qiskit.circuit.library.QuantumVolume")],
    "QuantumVolume generates different unitaries and permutations for a given seed than in earlier releases (new internal "
    "RNG). Source: the note says so; no line-level comparison here.",
    [NOTES + "1.3/add-qv-function-a8990e248d5e7e1a.yaml (1.3.0)"],
    "No code-level migration. The note suggests generating with flatten=True in the old release, exporting with qpy, and "
    "loading in the new one.",
    True,
    "Fixed-seed circuits differ across the versions; the client's reliance on exact circuits is unknown.")

add(None, "call",
    [R("qiskit.synthesis.generate_basic_approximations"),
     R("qiskit.synthesis.discrete_basis.generate_basic_approximations")],
    "Solovay-Kitaev basic approximations are now written in a Rust serde/bincode format instead of .npy (legacy .npy "
    "is still loaded). Source: generate_basis_approximations.py at 2.1.2 and the note.",
    [NOTES + "2.1/sk-rust-cfd5b85115e7e858.yaml (2.1.0)"],
    "Before: generate_basic_approximations(...) then np.load the .npy file / After: load the file through Qiskit only, or "
    "pin Qiskit to <2.2 to keep writing .npy (the note's advice).",
    True,
    "Whether anything outside Qiskit reads the generated file is not known from the client code.")

# ---- Pass removals (2.0) ---------------------------------------------------
add("class_removal", "reference",
    [R("qiskit.transpiler.passes.ASAPSchedule"), R("qiskit.transpiler.passes.ALAPSchedule"),
     R("qiskit.transpiler.passes.DynamicalDecoupling"), R("qiskit.transpiler.passes.AlignMeasures"),
     R("qiskit.transpiler.passes.scheduling.ASAPSchedule"), R("qiskit.transpiler.passes.scheduling.ALAPSchedule"),
     R("qiskit.transpiler.passes.scheduling.DynamicalDecoupling"),
     R("qiskit.transpiler.passes.scheduling.alignments.AlignMeasures")],
    "The deprecated scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures were removed "
    "(deprecated in 1.3). Source: absent from qiskit/transpiler/passes/__init__.py and scheduling/__init__.py at 2.1.2.",
    [NOTES + "2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml (2.0.0)"],
    "Before: ASAPSchedule(durations) / After: ASAPScheduleAnalysis, ALAPScheduleAnalysis, PadDynamicalDecoupling, "
    "ConstrainedReschedule (the note's mapping; all four bound at 2.1.2).",
    True,
    "The replacements are analysis passes that need a pass-manager pipeline; the note gives the mapping but not the rewrite.")

add("class_removal", "reference",
    [R("qiskit.transpiler.passes.CXCancellation"), R("qiskit.transpiler.passes.optimization.CXCancellation"),
     R("qiskit.transpiler.passes.optimization.cx_cancellation")],
    "The CXCancellation pass was removed; it was an alias of InverseCancellation([CXGate()]). Source: absent from "
    "qiskit/transpiler/passes/optimization/__init__.py at 2.1.2.",
    [NOTES + "2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml (2.0.0)"],
    "Before: CXCancellation() / After: InverseCancellation([CXGate()]) (the note states they are semantically equivalent).",
    False)

add("class_removal", "reference",
    [R("qiskit.transpiler.passes.ConvertConditionsToIfOps"), R("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"),
     R("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops")],
    "ConvertConditionsToIfOps was removed (deprecated in 1.3), since Instruction.condition no longer exists. Source: "
    "absent from the passes __init__ at 2.1.2; convert_conditions_to_if_ops.py deleted.",
    [NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)",
     NOTES + "1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml (1.3.0)"],
    "Before: qc = ConvertConditionsToIfOps()(qc) / After: write the classical conditions directly with qc.if_test(...) "
    "(IfElseOp), as the note says.",
    True,
    "The pass converted whole circuits; the note gives the replacement construct but not a mechanical rewrite.")

add("class_removal", "reference",
    [R("qiskit.transpiler.passes.StochasticSwap"), R("qiskit.transpiler.passes.routing.StochasticSwap"),
     R("qiskit.transpiler.passes.routing.stochastic_swap")],
    "The StochasticSwap pass was removed (deprecated in 1.3) with its routing plugin 'stochastic'. Source: "
    "routing/stochastic_swap.py is deleted at 2.1.2; 1.2.4 builtin_plugins.py has StochasticSwapPassManager, 2.1.2 has none.",
    [NOTES + "2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml (2.0.0)",
     NOTES + "1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml (1.3.0)"],
    "Before: StochasticSwap(coupling_map, ...) / After: SabreSwap(coupling_map, ...) (the note's replacement); argument "
    "compatibility was not checked.",
    True,
    "SabreSwap's arguments were not compared with StochasticSwap's, so a pass-level rewrite needs checking.")

add(None, "call",
    [R("qiskit.compiler.transpile"), R("qiskit.transpiler.generate_preset_pass_manager")],
    "routing_method='stochastic' is no longer available: the value is not a registered routing plugin at 2.1.2. Source: "
    "builtin_plugins.py at 2.1.2 registers no stochastic routing plugin (1.2.4 had StochasticSwapPassManager). "
    "(preset_passmanagers/common.py still lists 'stochastic' in a control-flow table and the plugin.py docstring is stale.)",
    [NOTES + "2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml (2.0.0)"],
    "Before: transpile(qc, routing_method='stochastic', ...) / After: routing_method='sabre' (the note's example).",
    False)

add("class_removal", "reference",
    [R("qiskit.transpiler.passes.PulseGates"), R("qiskit.transpiler.passes.RXCalibrationBuilder"),
     R("qiskit.transpiler.passes.RZXCalibrationBuilder"), R("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"),
     R("qiskit.transpiler.passes.ValidatePulseGates"), R("qiskit.transpiler.passes.EchoRZXWeylDecomposition"),
     R("qiskit.transpiler.passes.NormalizeRXAngle"), R("qiskit.transpiler.passes.calibration"),
     R("qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation")],
    "Pulse-calibration transpiler passes were removed with Pulse: PulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, "
    "RZXCalibrationBuilderNoEcho, ValidatePulseGates, EchoRZXWeylDecomposition, NormalizeRXAngle and the calibration "
    "package. Source: absent from the passes __init__ at 2.1.2.",
    [NOTES + "2.0/remove-pulse-eb43f66499092489.yaml (2.0.0)"],
    "No in-library replacement; these passes produced pulse-level calibrations.",
    True,
    "The sources name no replacement.")

add("method_removal", "reference",
    [R("qiskit.utils.deprecate_function"), R("qiskit.utils.deprecate_arguments")],
    "The deprecate_function and deprecate_arguments decorators (deprecated since 0.24) were removed. Source: "
    "offered by qiskit.utils at 1.2.4 and not by qiskit.utils at 2.1.2.",
    [NOTES + "2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml (2.0.0)"],
    "Before: @deprecate_function(...) / After: @deprecate_func(...); @deprecate_arguments(...) / After: @deprecate_arg(...), "
    "per the note.",
    True,
    "deprecate_func and deprecate_arg exist at 2.1.2 but their argument lists were not compared with the removed decorators.")

add("class_removal", "reference",
    [R("qiskit.result.LocalReadoutMitigator"), R("qiskit.result.CorrelatedReadoutMitigator"),
     R("qiskit.result.BaseReadoutMitigator"), R("qiskit.result.mitigation")],
    "The readout mitigation module (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator) was removed "
    "from qiskit.result (deprecated in 1.3). Source: qiskit/result/mitigation/ is deleted at 2.1.2.",
    [NOTES + "2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml (2.0.0)",
     NOTES + "1.3/deprecate-mitigation-f5f6ef3233b3d726.yaml (1.3.0)"],
    "No in-library replacement; the note points to the external mthree package (qiskit-addon-mthree).",
    True,
    "The mthree API is external to this library; no before/after is in the sources.")

add("method_removal", "reference",
    [M("qiskit.providers.basic_provider.BasicSimulator", "configuration", False),
     M("qiskit.providers.basic_provider.BasicSimulator", "run_experiment", False)],
    "BasicSimulator.configuration (BackendV1 BackendConfiguration) and run_experiment (QasmQobjExperiment) were removed. "
    "Source: both are defined at 1.2.4 (basic_simulator.py:215, :586) and absent at 2.1.2.",
    [NOTES + "2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml (2.0.0)",
     NOTES + "1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml (1.3.0)"],
    "Before: backend.configuration().n_qubits / After: backend.target and its Target attributes, as the note says. run_experiment has no replacement.",
    True,
    "run_experiment has no replacement in the sources; configuration is covered by the note's backend.target route.")

add(None, "call",
    [M("qiskit.providers.basic_provider.BasicSimulator", "run", False)],
    "BasicSimulator no longer simulates classical control flow (its data model no longer carries c_if conditions). "
    "Source: the note; the run path not compared line by line.",
    [NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)"],
    "No in-library replacement; circuits with if-tests need another simulator.",
    True,
    "The sources do not say what BasicSimulator does with a control-flow circuit now.")

add(None, "subclass",
    [R("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
    "Translation-stage plugins must now respect gate directionality in the Target themselves; the preset pass managers no "
    "longer add the fix-up pass. Source: the note; the translation stage in builtin_plugins.py no longer adds GateDirection "
    "for plugins (not compared line by line).",
    [NOTES + "2.0/translation-direction-40059e267f77e178.yaml (2.0.0)"],
    "Before: a translation plugin returns a pass manager with no direction fix-up / After: append GateDirection(coupling_map, "
    "target) to your pass manager, as the note's example shows.",
    False)

add(None, "call",
    [M("qiskit.transpiler.PassManager", "run", True)],
    "BasePassManager.run reserves the keyword property_set; it is no longer forwarded to a subclass's front-end conversion. "
    "Source: the note; the reservation is in the run signature, not compared line by line.",
    [NOTES + "2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml (2.0.0)"],
    "Before: pm.run(circuit, property_set=...) passed to a custom subclass / After: rename that keyword.",
    False,
    "",
    filters={"keywords": ["property_set"]})

add(None, "call",
    [M("qiskit.circuit.BlueprintCircuit", "copy_empty_like", True)],
    "BlueprintCircuit.copy_empty_like now returns an empty QuantumCircuit (same qubits, clbits and metadata) instead of a "
    "BlueprintCircuit. Source: blueprintcircuit.py at 2.1.2 declares the return type QuantumCircuit.",
    [NOTES + "2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml (2.0.0)"],
    "Before: empty = blueprint.copy_empty_like(); empty.is_some_blueprint_method() / After: use the QuantumCircuit; call copy() if a BlueprintCircuit is needed.",
    False)

add(None, "call",
    [R("qiskit.compiler.transpile"), R("qiskit.transpiler.generate_preset_pass_manager")],
    "Custom (non-standard) gate names in basis_gates now raise ValueError (the custom gates must go in a Target). Source: "
    "generate_preset_pass_manager.py at 2.1.2 raises for custom gate definitions with the custom_name_mapping hint.",
    [NOTES + "1.3/deprecate-custom-basis-gates-transpile-e4b5893377f23acb.yaml (1.3.0)",
     NOTES + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)"],
    "Before: transpile(qc, basis_gates=['my_x', 'cx']) / After: Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, "
    "custom_name_mapping={'my_x': XGate()}) and pass target=target (the note's example).",
    False)

add(None, "call",
    [R("qiskit.compiler.transpile"), R("qiskit.transpiler.generate_preset_pass_manager")],
    "transpile and generate_preset_pass_manager now warn (UserWarning) when coupling_map and/or basis_gates are passed with "
    "a backend, and raise ValueError when a gate with 3+ qubits is combined with a custom coupling_map. Source: the message "
    "text in generate_preset_pass_manager.py at 2.1.2 (not every branch traced).",
    [NOTES + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)"],
    "Before: transpile(qc, backend=b, coupling_map=cm) / After: build one Target that combines the constraints and pass target=.",
    True,
    "The combined-target construction depends on the client's constraints; the sources only recommend it.")

add("optional_param_removal", "call",
    [M("qiskit.providers.fake_provider.GenericBackendV2", "__init__", False)],
    "GenericBackendV2 lost calibrate_instructions and pulse_channels (pulse support removed); a new dt argument was added "
    "between dtm and seed (a positional-order change). Source: GenericBackendV2 signature at 1.2.4 and 2.1.2 "
    "(generic_backend_v2.py).",
    [NOTES + "2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml (2.0.0)"],
    "Before: GenericBackendV2(n, calibrate_instructions=c, pulse_channels=True) / After: GenericBackendV2(n) (drop the pulse arguments).",
    False)

# ---- Environment / optional dependency records (not locatable) -------------
add(None, "environment", None,
    "sympy is no longer a required dependency (2.1). Functions that need it now raise MissingOptionalLibraryError when it is "
    "not installed: array_to_latex, Operator.draw, ParameterExpression.sympify, TemplateOptimization, and "
    "SparsePauliOp.simplify with parameterized coefficients.",
    [NOTES + "2.1/no-sympy-19687d5ca814042c.yaml (2.1.0)"],
    "Install sympy in the environment if these functions are used.",
    False)

add(None, "environment", None,
    "python-dateutil is no longer a dependency of Qiskit (2.1); code that relied on Qiskit to install it must add it.",
    [NOTES + "2.1/no-dateutil-ca2ca5f5a75fbb22.yaml (2.1.0)"],
    "Add python-dateutil to the client's dependencies if the client imports it.",
    False)

add(None, "environment", None,
    "Qiskit 2.0 no longer supports 32-bit platforms (Linux i686, 32-bit Windows); no pre-compiled wheels and no source-build guarantee.",
    [NOTES + "2.0/64-bit-only-4132f330ec7804b3.yaml (2.0.0)"],
    "Run the client on a 64-bit platform.",
    False)

add(None, "environment", None,
    "Minimum supported Python is 3.9 at 2.1.2 (pyproject requires-python >=3.9; 1.2.4 said >=3.8). Python 3.9 support is "
    "deprecated and will be removed in 2.3.",
    [NOTES + "1.3/py3.9-min-now-c9781484a0eb288e.yaml (1.3.0)", NOTES + "2.1/deprecate-3.9-b0c1d363a38cafbd.yaml (2.1.0)",
     "pyproject.toml @1.2.4 (>=3.8) and @2.1.2 (>=3.9)"],
    "Run the client on Python 3.9 or newer (3.9 is deprecated for future removal).",
    False)

add(None, "environment", None,
    "Building Qiskit from source needs Rust 1.79 or newer (raised from 1.70 in 2.0).",
    [NOTES + "2.0/bump-msrv-f655886d03b493f2.yaml (2.0.0)"],
    "Install Rust 1.79+ if Qiskit is built from source.",
    False)

add(None, "environment", None,
    "Loading QPY payloads: versions 10-12 need symengine (0.11.0 or 0.13.0) when they use symengine expressions; sympy is "
    "needed for ParameterExpression encoding of QPY < 13. Missing libraries raise MissingOptionalLibrary.",
    [NOTES + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (2.0.0)"],
    "Install symengine (and sympy) only if the client loads old QPY payloads.",
    False)


# ---- write -----------------------------------------------------------------
doc = {"breaking_changes": []}
for i, bc in enumerate(BCS):
    entry = {"Id": i}
    entry.update(bc)
    doc["breaking_changes"].append(entry)

with open(OUT, "w") as fh:
    json.dump(doc, fh, indent=2)
    fh.write("\n")
print(f"wrote {len(BCS)} candidate BCs to {OUT}")
