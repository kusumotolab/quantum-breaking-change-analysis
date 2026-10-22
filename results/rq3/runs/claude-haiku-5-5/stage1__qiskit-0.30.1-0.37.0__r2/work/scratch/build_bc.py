"""Build bc_candidate_list.json and bc_final_list.json for qiskit 0.18.3 -> 0.21.0 (terra tags).

Scratch helper for Stage 1. Every entry was checked against the library clone at the
two tags; the evidence is cited per entry (tag:path:line or the reno note file).
"""
import json
import sys
from pathlib import Path

WORK = Path(sys.argv[1])

OLD = "0.18.3"
NEW = "0.21.0"


def T(fqn, member=None, uncertain=False):
    target = {"fqn": fqn, "member": member}
    if member is not None:
        # member targets must state uncertain explicitly (transform_targets.py)
        target["uncertain"] = bool(uncertain)
    return target


def BC(desc, refs, bc_type, ctype, targets=None, arg=None, adapt="", req=False, req_info=""):
    changed = {"type": ctype}
    if targets is not None:
        changed["targets"] = targets
    if arg is not None:
        changed["argFilters"] = arg
    return {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": changed,
        "Adaptation_method": adapt,
        "RequireInfoFlag": req,
        "RequireInfo": req_info,
    }


VQE = ["qiskit.algorithms.VQE", "qiskit.algorithms.minimum_eigen_solvers.VQE"]
VA = "qiskit.algorithms.VariationalAlgorithm"
TRANSPILE = [
    "qiskit.transpile",
    "qiskit.compiler.transpile",
    "qiskit.compiler.transpiler.transpile",
]
PM_LEVELS = [
    "qiskit.transpiler.preset_passmanagers.level_1_pass_manager",
    "qiskit.transpiler.preset_passmanagers.level_2_pass_manager",
    "qiskit.transpiler.preset_passmanagers.level_3_pass_manager",
]
PASS_ENTRY = ["qiskit.transpiler.passes.BIPMapping", "qiskit.transpiler.passes.routing.BIPMapping"]

OPT_CLASSES = [
    "Optimizer", "ADAM", "AQGD", "BOBYQA", "CG", "COBYLA", "GSLS", "GradientDescent", "IMFIL",
    "L_BFGS_B", "NELDER_MEAD", "NFT", "CRS", "DIRECT_L", "DIRECT_L_RAND", "ESCH", "ISRES",
    "P_BFGS", "POWELL", "SciPyOptimizer", "SLSQP", "SNOBFIT", "TNC",
]

PAULI_REMOVED = [
    "sgn_prod", "to_spmatrix", "kron", "update_z", "update_x", "insert_paulis",
    "append_paulis", "delete_qubits", "pauli_single", "random",
]
PAULI_ENTRY = [
    "qiskit.quantum_info.Pauli",
    "qiskit.quantum_info.operators.Pauli",
    "qiskit.quantum_info.operators.symplectic.Pauli",
]

PULSE_ALIGN = ["align_left", "align_right", "align_sequential", "align_equispaced", "align_func"]
PULSE_ASSIGN_CLASSES = [
    "qiskit.pulse.channels.Channel", "qiskit.pulse.channels.DriveChannel",
    "qiskit.pulse.channels.MeasureChannel", "qiskit.pulse.channels.ControlChannel",
    "qiskit.pulse.channels.AcquireChannel", "qiskit.pulse.channels.SnapshotChannel",
    "qiskit.pulse.channels.MemorySlot", "qiskit.pulse.channels.RegisterSlot",
    "qiskit.pulse.library.parametric_pulses.ParametricPulse",
    "qiskit.pulse.library.Gaussian", "qiskit.pulse.library.GaussianSquare",
    "qiskit.pulse.library.Drag", "qiskit.pulse.library.Constant",
]

QC_TRANSPILE_ENTRIES = TRANSPILE

MS_NOTE = (
    "Top-level qiskit.circuit.library.MSGate still resolves at new_version, but to the class in "
    "generalized_gates/gms.py (signature (num_qubits, theta, label=None)); only the standard_gates "
    "path is removed."
)

candidates = []

# ---------------------------------------------------------------- algorithms
candidates.append(BC(
    "VQE.__init__ no longer accepts the keyword/argument sort_parameters_by_name. It was deprecated "
    "in 0.18 (0.18.3 vqe.py:100 and the warning at 144-146) and is absent from VQE.__init__ at "
    "0.21.0 (vqe.py:123 onward). Removal is recorded in the 0.19 reno note.",
    ["releasenotes/notes/0.19/add-getters-and-setters-for-vqe-edc753591b368980.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/algorithms/minimum_eigen_solvers/vqe.py:89-146",
     "git show 0.21.0:qiskit/algorithms/minimum_eigen_solvers/vqe.py:123"],
    "optional_param_removal", "call", [T(f, "__init__") for f in VQE],
    adapt=("Before: VQE(ansatz, optimizer, sort_parameters_by_name=True)\n"
           "After:  VQE(ansatz, optimizer)\n"
           "The note states no replacement is provided; the parameter order is now the natural sort order."),
))

candidates.append(BC(
    "VQE.get_optimal_cost, get_optimal_circuit and get_optimal_vector are removed. They were "
    "deprecated in 0.18.0 and are absent at 0.21.0 from VQE and from VariationalAlgorithm, where "
    "they were defined at 0.18.3 (vqe.py:596-627, variational_algorithm.py:362-372).",
    ["releasenotes/notes/0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/algorithms/minimum_eigen_solvers/vqe.py:596-627",
     "git show 0.18.3:qiskit/algorithms/variational_algorithm.py:362-372"],
    "method_removal", "call",
    [T(c, m) for c in VQE + [VA] for m in ("get_optimal_cost", "get_optimal_circuit", "get_optimal_vector")],
    adapt=("Before: vqe.get_optimal_cost(); vqe.get_optimal_circuit(); vqe.get_optimal_vector()\n"
           "After:  result = vqe.compute_minimum_eigenvalue(op); result.optimal_value (cost); "
           "ansatz.bind_parameters(result.optimal_point) (circuit)\n"
           "No verified replacement for get_optimal_vector: the vector came from the old state; see RequireInfo."),
    req=True,
    req_info=("get_optimal_vector has no mapping in the notes or in 0.21.0 source. VQEResult exposes "
              "optimal_value, optimal_point and eigenvalue (variational_algorithm.py:84-99), not a vector "
              "accessor. The client must decide what it used the vector for."),
))

candidates.append(BC(
    "VQE.optimal_params (a property) is removed. Deprecated in 0.18.0 and absent from VQE and "
    "VariationalAlgorithm at 0.21.0 (defined at 0.18.3 vqe.py:655, variational_algorithm.py:378).",
    ["releasenotes/notes/0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/algorithms/minimum_eigen_solvers/vqe.py:655",
     "git show 0.18.3:qiskit/algorithms/variational_algorithm.py:378"],
    "field_removal", "read", [T(c, "optimal_params") for c in VQE + [VA]],
    adapt="Before: vqe.optimal_params\nAfter:  result.optimal_point (from the VQEResult returned by compute_minimum_eigenvalue)",
))

candidates.append(BC(
    "HamiltonianPhaseEstimationResult.most_likely_phase (deprecated property, 0.18.0) is removed. "
    "It is defined at 0.18.3 (hamiltonian_phase_estimation_result.py:93-94) and absent at 0.21.0. "
    "NOT claimed for PhaseEstimationResult.most_likely_phase, which still exists at 0.21.0 "
    "(phase_estimation_result.py:76) even though the 0.20 note lists it.",
    ["releasenotes/notes/0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/algorithms/phase_estimators/hamiltonian_phase_estimation_result.py:93-94",
     "git show 0.21.0:qiskit/algorithms/phase_estimators/hamiltonian_phase_estimation_result.py:87 (phase)"],
    "field_removal", "read",
    [T("qiskit.algorithms.HamiltonianPhaseEstimationResult", "most_likely_phase"),
     T("qiskit.algorithms.phase_estimators.hamiltonian_phase_estimation_result.HamiltonianPhaseEstimationResult",
       "most_likely_phase")],
    adapt="Before: result.most_likely_phase\nAfter:  result.phase (the deprecation message names 'phase'; present at 0.21.0 line 87)",
))

candidates.append(BC(
    "Optimizer.optimize is removed from the Optimizer base class and from every derived optimizer "
    "except SPSA. Deprecated in 0.19, removed in 0.21 (commit cbb64ed26). QNSPSA inherits "
    "SPSA.optimize at 0.21.0 and is therefore not affected. At 0.18.3 each class in this list "
    "defines or inherits optimize (optimizer.py:170 and the subclass overrides); at 0.21.0 only "
    "minimize remains (optimizer.py:286).",
    ["releasenotes/notes/0.21/remove-deprecated-optimizer-methods-d580a07112ccaa2d.yaml (tag 0.21.0)",
     "releasenotes/notes/0.19/optimizer-minimize-5a5a1e9d67db441a.yaml",
     "git show 0.18.3:qiskit/algorithms/optimizers/optimizer.py:170",
     "git show 0.21.0:qiskit/algorithms/optimizers/optimizer.py:286",
     "git show 0.21.0:qiskit/algorithms/optimizers/spsa.py:656"],
    "method_removal", "call",
    [T(f"qiskit.algorithms.optimizers.{c}", "optimize") for c in OPT_CLASSES],
    adapt=("Before: xopt, fopt, nfev = optimizer.optimize(num_vars, objective_function, gradient_function, "
           "variable_bounds, initial_point)\n"
           "After:  result = optimizer.minimize(fun=objective_function, x0=initial_point, "
           "jac=gradient_function, bounds=variable_bounds); xopt, fopt, nfev = result.x, result.fun, result.nfev"),
    req=False,
))

# ---------------------------------------------------------------- quantum_info
candidates.append(BC(
    "Ten Pauli methods are removed from Pauli: sgn_prod, to_spmatrix, kron, update_z, update_x, "
    "insert_paulis, append_paulis, delete_qubits, pauli_single and the classmethod random. They were "
    "deprecated in 0.17 and are defined at 0.18.3 (symplectic/pauli.py:749-1014) but absent from "
    "symplectic/pauli.py at 0.21.0. Pauli is exported from qiskit.quantum_info at both tags.",
    ["releasenotes/notes/0.21/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/quantum_info/operators/symplectic/pauli.py",
     "git show 0.21.0:qiskit/quantum_info/operators/symplectic/pauli.py"],
    "method_removal", "call",
    [T(e, m) for e in PAULI_ENTRY for m in PAULI_REMOVED],
    adapt=("sgn_prod -> Pauli.compose or Pauli.dot\n"
           "to_spmatrix -> Pauli.to_matrix(sparse=True) (pauli.py:425 signature to_matrix(self, sparse=False))\n"
           "kron -> Pauli.expand (note: returns a new object, does not mutate)\n"
           "update_z / update_x -> set the z / x attributes directly\n"
           "insert_paulis -> Pauli.insert(qubits, value) (pauli.py:364)\n"
           "append_paulis -> Pauli.expand\n"
           "delete_qubits -> Pauli.delete(qubits) (pauli.py:338)\n"
           "pauli_single -> build the label string and pass it to Pauli(label)\n"
           "random -> qiskit.quantum_info.random_pauli (exported at 0.21.0, quantum_info/__init__.py:94)"),
))

candidates.append(BC(
    "The function pauli_group is removed from qiskit.quantum_info and from qiskit.quantum_info.operators. "
    "Deprecated in 0.17 (reno 0.21 note) and present at 0.18.3 (quantum_info/operators/pauli.py:24); "
    "the module has no pauli_group at 0.21.0 and quantum_info/__init__.py no longer exports it.",
    ["releasenotes/notes/0.21/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/quantum_info/operators/pauli.py:24",
     "git grep pauli_group 0.21.0 -- qiskit/quantum_info (no hits)"],
    "method_removal", "call",
    [T("qiskit.quantum_info.pauli_group"), T("qiskit.quantum_info.operators.pauli_group"),
     T("qiskit.quantum_info.operators.pauli.pauli_group")],
    adapt="No replacement is named in the release note.",
    req=True,
    req_info="The notes name no replacement for pauli_group. Stage 2 must decide from the client's use.",
))

# ---------------------------------------------------------------- providers
candidates.append(BC(
    "The legacy provider interface classes BaseBackend, BaseJob and BaseProvider are removed (their "
    "modules providers/basebackend.py, basejob.py, baseprovider.py are gone at 0.21.0). They are "
    "exported from qiskit.providers at 0.18.3 (providers/__init__.py:519-557).",
    ["releasenotes/notes/0.21/remove-basebackend-7beac0abd17144fe.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/providers/__init__.py:555-557",
     "git ls-tree 0.21.0 qiskit/providers (no basebackend.py / basejob.py / baseprovider.py)"],
    "class_removal", "reference",
    [T("qiskit.providers.BaseBackend"), T("qiskit.providers.basebackend.BaseBackend"),
     T("qiskit.providers.BaseJob"), T("qiskit.providers.basejob.BaseJob"),
     T("qiskit.providers.BaseProvider"), T("qiskit.providers.baseprovider.BaseProvider")],
    adapt=("Before: class MyBackend(BaseBackend) / class MyJob(BaseJob) / class MyProvider(BaseProvider)\n"
           "After:  subclass BackendV1 / JobV1 / ProviderV1 (exported from qiskit.providers at 0.21.0) "
           "and port the overridden methods to the V1 interface."),
    req=True,
    req_info=("Porting a client's own BaseBackend subclass needs the V1 interface's method set, which "
              "is not spelled out in the notes. The mapping is not mechanical."),
))

# ---------------------------------------------------------------- dagcircuit
candidates.append(BC(
    "DAGCircuit.extend_back, compose_back, twoQ_gates and threeQ_or_more_gates are removed "
    "(deprecated in 0.13). Defined at 0.18.3 (dagcircuit/dagcircuit.py:633, 653, 1251, 1265), "
    "absent at 0.21.0.",
    ["releasenotes/notes/0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/dagcircuit/dagcircuit.py:633-1265",
     "git grep 'def (extend_back|compose_back|twoQ_gates|threeQ_or_more_gates)' 0.21.0 (no hits)"],
    "method_removal", "call",
    [T(e, m) for e in ("qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit")
     for m in ("extend_back", "compose_back", "twoQ_gates", "threeQ_or_more_gates")],
    adapt=("extend_back / compose_back -> DAGCircuit.compose(other, qubits=..., clbits=...)\n"
           "twoQ_gates() -> DAGCircuit.two_qubit_ops() (dagcircuit.py:1408 at 0.21.0)\n"
           "threeQ_or_more_gates() -> DAGCircuit.multi_qubit_ops() (dagcircuit.py:1416 at 0.21.0)"),
))

candidates.append(BC(
    "DAGCircuit.compose no longer accepts edge_map. Its second positional parameter changed from "
    "edge_map to qubits, so positional callers also break. Signature at 0.18.3: compose(other, "
    "edge_map=None, qubits=None, clbits=None, front=False, inplace=True) (dagcircuit.py:662); at "
    "0.21.0: compose(other, qubits=None, clbits=None, front=False, inplace=True) (dagcircuit.py:744).",
    ["releasenotes/notes/0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/dagcircuit/dagcircuit.py:662",
     "git show 0.21.0:qiskit/dagcircuit/dagcircuit.py:744"],
    "optional_param_removal", "call",
    [T("qiskit.dagcircuit.DAGCircuit", "compose"), T("qiskit.dagcircuit.dagcircuit.DAGCircuit", "compose")],
    adapt="Before: dag.compose(other, edge_map={...})\nAfter:  dag.compose(other, qubits=[...], clbits=[...])",
))

candidates.append(BC(
    "DAGCircuit.apply_operation_back and apply_operation_front no longer accept condition. The "
    "keyword was deprecated in 0.15 and is removed; 0.18.3 signatures had condition=None "
    "(dagcircuit.py:412, 456) and 0.21.0 signatures are (op, qargs=(), cargs=()) (dagcircuit.py:540, 576).",
    ["releasenotes/notes/0.19/dag_node_to_op_in_out_node-af2cf9c3e7686285.yaml (tag 0.21.0; condition kwarg removal)",
     "git show 0.18.3:qiskit/dagcircuit/dagcircuit.py:412,456",
     "git show 0.21.0:qiskit/dagcircuit/dagcircuit.py:540,576"],
    "optional_param_removal", "call",
    [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back"),
     T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front"),
     T("qiskit.dagcircuit.dagcircuit.DAGCircuit", "apply_operation_back"),
     T("qiskit.dagcircuit.dagcircuit.DAGCircuit", "apply_operation_front")],
    adapt=("Before: dag.apply_operation_back(op, qargs, cargs, condition=(creg, 1))\n"
           "After:  op.c_if(creg, 1); dag.apply_operation_back(op, qargs, cargs)  (Instruction.c_if at 0.21.0 instruction.py:391)"),
))

candidates.append(BC(
    "DAGNode.__init__ loses the keyword parameters type, op, name, qargs, cargs and wire, and the "
    "nid parameter moves from the last position to the first. Signature at 0.18.3: __init__(self, "
    "type=None, op=None, name=None, qargs=None, cargs=None, wire=None, nid=-1) (dagnode.py:31); at "
    "0.21.0: __init__(self, nid=-1) (dagnode.py:25). Note: the 0.21 release note lists type, op, qargs, "
    "cargs and wire; name is also gone in the source.",
    ["releasenotes/notes/0.21/remove-dagnode-deprecations-30703a2156d52b8a.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/dagcircuit/dagnode.py:31",
     "git show 0.21.0:qiskit/dagcircuit/dagnode.py:25"],
    "optional_param_removal", "call",
    [T("qiskit.dagcircuit.DAGNode", "__init__"), T("qiskit.dagcircuit.dagnode.DAGNode", "__init__")],
    adapt=("Before: DAGNode(type=DAGNode.op_node, op=op, qargs=q, cargs=c)\n"
           "After:  DAGOpNode(op, qargs=q, cargs=c); DAGInNode(wire) / DAGOutNode(wire) for wire nodes "
           "(dagnode.py:94, 99, 122, 127, 140 at 0.21.0)"),
))

candidates.append(BC(
    "The op, qargs, cargs and wire attributes are removed from the DAGNode base class. They now exist "
    "only on the subclasses DAGOpNode (op, qargs, cargs) and DAGInNode/DAGOutNode (wire). The base "
    "DAGNode class body at 0.21.0 (dagnode.py:20-90) defines none of them.",
    ["releasenotes/notes/0.21/remove-dagnode-deprecations-30703a2156d52b8a.yaml (tag 0.21.0)",
     "git show 0.21.0:qiskit/dagcircuit/dagnode.py:20-94"],
    "field_removal", "read",
    [T(e, a) for e in ("qiskit.dagcircuit.DAGNode", "qiskit.dagcircuit.dagnode.DAGNode")
     for a in ("op", "qargs", "cargs", "wire")],
    adapt="Before: node.op / node.qargs / node.cargs (node is a DAGNode) and node.wire\nAfter:  use DAGOpNode for op/qargs/cargs and DAGInNode/DAGOutNode for wire",
))

# ---------------------------------------------------------------- pulse
candidates.append(BC(
    "The module qiskit.pulse.reschedule is removed (deprecated in 0.14). It exists at 0.18.3 "
    "(pulse/reschedule.py) and not at 0.21.0.",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (tag 0.21.0)",
     "git ls-tree 0.18.3 qiskit/pulse/reschedule.py", "git ls-tree 0.21.0 qiskit/pulse (no reschedule.py)"],
    None, "import", [T("qiskit.pulse.reschedule")],
    adapt="Before: from qiskit.pulse.reschedule import ...\nAfter:  from qiskit.pulse import transforms (qiskit/pulse/transforms exists at 0.21.0)",
))

candidates.append(BC(
    "The ScheduleComponent class is removed. It lives in qiskit/pulse/interfaces.py at 0.18.3 "
    "(deprecated, 24-62) and that module is absent at 0.21.0. It is not exported from qiskit.pulse.",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/pulse/interfaces.py:24"],
    "class_removal", "reference", [T("qiskit.pulse.interfaces.ScheduleComponent")],
    adapt="The note says no alternative class is provided; accept a Schedule or ScheduleBlock where ScheduleComponent was accepted.",
    req=True,
    req_info="No replacement class; the client's use decides the target type.",
))

candidates.append(BC(
    "pulse.builder.call_schedule and pulse.builder.call_circuit are removed; both are defined at "
    "0.18.3 (builder.py:1648, 1680) and absent at 0.21.0. The note says they are integrated into "
    "pulse.builder.call.",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/pulse/builder.py:1648,1680",
     "git show 0.21.0:qiskit/pulse/builder.py:1894 (call)"],
    "method_removal", "call",
    [T("qiskit.pulse.builder.call_schedule"), T("qiskit.pulse.builder.call_circuit")],
    adapt="Before: builder.call_schedule(sched) / builder.call_circuit(circ)\nAfter:  builder.call(sched) / builder.call(circ)",
))

candidates.append(BC(
    "The alignment transforms align_left, align_right, align_sequential, align_equispaced and "
    "align_func are removed from qiskit.pulse.transforms (and alignments.py). They exist at 0.18.3 "
    "(transforms/alignments.py:370-434) and have no definition in the transforms package at 0.21.0. "
    "The builder functions with the same names still exist at 0.21.0 (builder.py:1124-1289) but "
    "they are context managers, not schedule transforms.",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/pulse/transforms/alignments.py:370-434",
     "git grep 'def align_' 0.21.0 -- qiskit/pulse/transforms (no hits)"],
    "method_removal", "call",
    [T(f"qiskit.pulse.transforms.{n}") for n in PULSE_ALIGN]
    + [T(f"qiskit.pulse.transforms.alignments.{n}") for n in PULSE_ALIGN],
    adapt=("Before: align_left(schedule)\n"
           "After:  build the block with the alignment context: with pulse.builder.align_left(): ... "
           "(builder.py:1124 at 0.21.0)"),
    req=True,
    req_info=("The context form is not a one-to-one replacement for a schedule transform; confirm per "
              "client that the result is identical."),
))

candidates.append(BC(
    "Instruction.flatten and Schedule.flatten are removed (deprecated in 0.17). Defined at 0.18.3 "
    "(pulse/instructions/instruction.py:174, pulse/schedule.py:453); the pulse package has no flatten "
    "method at 0.21.0 (only the free function in transforms/canonicalization.py:115).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/pulse/instructions/instruction.py:174",
     "git show 0.18.3:qiskit/pulse/schedule.py:453",
     "git show 0.21.0:qiskit/pulse/transforms/canonicalization.py:115"],
    "method_removal", "call",
    [T("qiskit.pulse.Schedule", "flatten"), T("qiskit.pulse.schedule.Schedule", "flatten"),
     T("qiskit.pulse.instructions.instruction.Instruction", "flatten")],
    adapt="Before: schedule.flatten()\nAfter:  qiskit.pulse.transforms.canonicalization.flatten(schedule)",
))

candidates.append(BC(
    "The deprecated assign and assign_parameters methods of pulse parameter holders are removed. "
    "Channel.assign is defined at 0.18.3 (pulse/channels.py:116); ParametricPulse.assign and "
    "assign_parameters at 0.18.3 (library/parametric_pulses.py:90, 99). They are absent at 0.21.0 "
    "(no def assign in qiskit/pulse at 0.21.0). The release note also lists Instruction.assign; that "
    "method is not in the 0.18.3 tree, so it is not claimed here.",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/pulse/channels.py:116",
     "git show 0.18.3:qiskit/pulse/library/parametric_pulses.py:90-99"],
    "method_removal", "call",
    [T(c, "assign") for c in PULSE_ASSIGN_CLASSES] + [T(c, "assign_parameters") for c in PULSE_ASSIGN_CLASSES[8:]],
    adapt="Assign parameters on the enclosing Schedule or ScheduleBlock (the note's stated route), not on the operand.",
    req=True,
    req_info=("The note gives no per-operand replacement. The client's assignment must move to the "
              "program level; check each call site."),
))

candidates.append(BC(
    "ScheduleBlock timing properties timeslots, start_time and stop_time are removed. They exist on "
    "ScheduleBlock at 0.18.3 (pulse/schedule.py:1034, 1047, 1054) and not at 0.21.0, where the "
    "timing properties exist only on Schedule (schedule.py:218-233).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/pulse/schedule.py:1034-1054",
     "git show 0.21.0:qiskit/pulse/schedule.py:218-233"],
    "field_removal", "read",
    [T(c, a) for c in ("qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock")
     for a in ("timeslots", "start_time", "stop_time")],
    adapt="Before: block.start_time\nAfter:  qiskit.pulse.transforms.canonicalization.block_to_schedule(block).start_time (block_to_schedule at canonicalization.py:28)",
))

candidates.append(BC(
    "ScheduleBlock methods ch_start_time, ch_stop_time, shift and insert are removed from ScheduleBlock "
    "(defined at 0.18.3 schedule.py:1094, 1104, 1113, 1136; not defined at 0.21.0 on ScheduleBlock).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/pulse/schedule.py:1094-1136",
     "git show 0.21.0:qiskit/pulse/schedule.py (class ScheduleBlock has none of these)"],
    "method_removal", "call",
    [T(c, m) for c in ("qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock")
     for m in ("ch_start_time", "ch_stop_time", "shift", "insert")],
    adapt="Before: block.shift(t)\nAfter:  block_to_schedule(block).shift(t) (Schedule keeps these methods at 0.21.0)",
))

candidates.append(BC(
    "Pulse library classes Gaussian, GaussianSquare, Drag and Constant no longer inherit ParametricPulse "
    "at 0.21.0; they subclass SymbolicPulse (symbolic_pulses.py:582 etc., exported from pulse/library/__init__.py:114). "
    "At 0.18.3 they subclassed ParametricPulse (parametric_pulses.py:129, 196, 344, 478).",
    ["releasenotes/notes/0.21/add-serializable-parametric-pulse-31490c4d2cc49ec6.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/pulse/library/parametric_pulses.py:129",
     "git show 0.21.0:qiskit/pulse/library/symbolic_pulses.py:582"],
    "base_class_removal", "subclass",
    [T(c) for c in ("qiskit.pulse.library.Gaussian", "qiskit.pulse.library.GaussianSquare",
                    "qiskit.pulse.library.Drag", "qiskit.pulse.library.Constant")],
    adapt="Subclasses of Gaussian etc. that relied on ParametricPulse must target SymbolicPulse (note: full backward compatibility claimed).",
))

candidates.append(BC(
    "isinstance checks against ParametricPulse no longer hold for Gaussian, GaussianSquare, Drag and "
    "Constant: the base class they inherit changed to SymbolicPulse (see the subclass entry). "
    "ParametricPulse itself is still defined at 0.21.0 (parametric_pulses.py:54).",
    ["releasenotes/notes/0.21/add-serializable-parametric-pulse-31490c4d2cc49ec6.yaml (tag 0.21.0)",
     "git show 0.21.0:qiskit/pulse/library/parametric_pulses.py:54"],
    "base_class_removal", "reference", [T("qiskit.pulse.library.ParametricPulse")],
    adapt="Before: isinstance(pulse, ParametricPulse)\nAfter:  isinstance(pulse, (ParametricPulse, SymbolicPulse))",
))

# ---------------------------------------------------------------- circuit library
candidates.append(BC(
    "qiskit.circuit.library.probability_distributions is removed, with UniformDistribution, "
    "NormalDistribution and LogNormalDistribution. They are exported from circuit/library/__init__.py "
    "at 0.18.3 (lines 223-225, 405) and absent at 0.21.0. The reno note says they moved to qiskit-finance.",
    ["releasenotes/notes/0.20/remove_probability_distributions-d30bd77f0f2b9570.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/library/__init__.py:223-225,405",
     "git ls-tree 0.18.3 qiskit/circuit/library/probability_distributions"],
    "class_removal", "reference",
    [T(f"qiskit.circuit.library.{c}") for c in ("UniformDistribution", "NormalDistribution", "LogNormalDistribution")]
    + [T(f"qiskit.circuit.library.probability_distributions.{c}")
       for c in ("UniformDistribution", "NormalDistribution", "LogNormalDistribution")],
    adapt="Before: from qiskit.circuit.library import NormalDistribution\nAfter:  the class is in the qiskit-finance package (qiskit_finance.circuit.library.probability_distributions), outside this clone.",
    req=True,
    req_info="The replacement lives in qiskit-finance, which is not in this clone; its API was not checked.",
))

candidates.append(BC(
    "The standard_gates MSGate is removed, along with the module standard_gates/ms.py (deprecated "
    "class; the docstring points to GMS). It is defined at 0.18.3 (standard_gates/ms.py:20, exported "
    "from standard_gates/__init__.py:75) and absent at 0.21.0. " + MS_NOTE,
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/library/standard_gates/ms.py:20-33",
     "git show 0.21.0:qiskit/circuit/library/generalized_gates/gms.py:97-110"],
    "class_removal", "reference",
    [T("qiskit.circuit.library.standard_gates.MSGate"), T("qiskit.circuit.library.standard_gates.ms.MSGate")],
    adapt=("Before: from qiskit.circuit.library.standard_gates import MSGate; MSGate(n, theta)\n"
           "After:  from qiskit.circuit.library import MSGate (generalized class, same constructor "
           "arguments) or GMS from qiskit.circuit.library.generalized_gates"),
    req=True,
    req_info=("Whether the generalized MSGate and the old standard MSGate are numerically equivalent for "
              "two qubits was not checked; the GMS replacement is named in the 0.18.3 deprecation text."),
))

candidates.append(BC(
    "C3SXGate.__init__ no longer accepts the keyword-only argument angle (deprecated in 0.17). At 0.18.3 "
    "the signature is __init__(self, label=None, ctrl_state=None, *, angle=None) (standard_gates/x.py:435); "
    "at 0.21.0 it is __init__(self, label=None, ctrl_state=None) (x.py:318).",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/library/standard_gates/x.py:435",
     "git show 0.21.0:qiskit/circuit/library/standard_gates/x.py:318"],
    "optional_param_removal", "call",
    [T("qiskit.circuit.library.C3SXGate", "__init__"), T("qiskit.circuit.library.standard_gates.x.C3SXGate", "__init__")],
    arg={"keywords": ["angle"]},
    adapt="Before: C3SXGate(angle=...)\nAfter:  no angle parameter; the note directs fractional controlled-X gates to C3XGate.power (unverified for C3SX).",
    req=True,
    req_info="No verified mapping for the C3SX angle; the note's power() route covers C3X only.",
))

candidates.append(BC(
    "C3XGate.__init__ loses its first positional parameter angle (deprecated in 0.17). At 0.18.3 the "
    "signature is __init__(self, angle=None, label=None, ctrl_state=None) and __new__ takes the same "
    "(standard_gates/x.py:533-548); at 0.21.0 it is __init__(self, label=None, ctrl_state=None) "
    "(x.py:559, 0.21). Positional callers shift: a label passed positionally now binds where angle used to.",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/library/standard_gates/x.py:533-548",
     "git show 0.21.0:qiskit/circuit/library/standard_gates/x.py:559"],
    "optional_param_removal", "call",
    [T("qiskit.circuit.library.C3XGate", "__init__"), T("qiskit.circuit.library.standard_gates.x.C3XGate", "__init__")],
    adapt="Before: C3XGate(angle)\nAfter:  C3XGate().power(angle) per the note (fractional C3X); semantics not checked here.",
    req=True,
    req_info="Power-based replacement is the note's statement; equivalence for the client's angle was not checked.",
))

candidates.append(BC(
    "PolynomialPauliRotations.__init__ loses the reverse parameter (deprecated in 0.15; 0.18.3 "
    "signature at polynomial_pauli_rotations.py:162-167 with a deprecation warning at 183-187). "
    "Absent from the 0.21.0 signature (polynomial_pauli_rotations.py:161).",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py:162-187",
     "git show 0.21.0:qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py:161"],
    "optional_param_removal", "call",
    [T("qiskit.circuit.library.PolynomialPauliRotations", "__init__"),
     T("qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations", "__init__")],
    adapt="Before: PolynomialPauliRotations(n, coeffs, reverse=True)\nAfter:  build the circuit, then circuit.reverse_bits() (the 0.18.3 warning message names this)",
))

candidates.append(BC(
    "PiecewiseLinearPauliRotations.num_ancilla_qubits: the deprecated override (a @property returning "
    "num_ancillas at 0.18.3, piecewise_linear_pauli_rotations.py:77-87) is removed. The attribute still "
    "resolves at 0.21.0 but to the base-class property on FunctionalPauliRotations, which returns 0 "
    "(functional_pauli_rotations.py:108-118). Silent value change.",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/library/arithmetic/piecewise_linear_pauli_rotations.py:77-87",
     "git show 0.21.0:qiskit/circuit/library/arithmetic/functional_pauli_rotations.py:108-118"],
    None, "read",
    [T("qiskit.circuit.library.PiecewiseLinearPauliRotations", "num_ancilla_qubits"),
     T("qiskit.circuit.library.arithmetic.piecewise_linear_pauli_rotations.PiecewiseLinearPauliRotations",
       "num_ancilla_qubits")],
    adapt="Before: pl.num_ancilla_qubits\nAfter:  pl.num_ancillas (QuantumCircuit.num_ancillas, quantumcircuit.py:2025 at 0.21.0)",
))

candidates.append(BC(
    "WeightedAdder.num_ancilla_qubits (a deprecated property) is removed. Defined at 0.18.3 "
    "(weighted_adder.py:207-217); the class has no such attribute at 0.21.0.",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/library/arithmetic/weighted_adder.py:207",
     "git grep num_ancilla_qubits 0.21.0 -- weighted_adder.py blueprintcircuit.py (no definition)"],
    "field_removal", "read",
    [T("qiskit.circuit.library.WeightedAdder", "num_ancilla_qubits"),
     T("qiskit.circuit.library.arithmetic.weighted_adder.WeightedAdder", "num_ancilla_qubits")],
    adapt="Before: adder.num_ancilla_qubits\nAfter:  adder.num_ancillas",
))

candidates.append(BC(
    "Instruction.mirror is removed (deprecated in 0.15). Defined at 0.18.3 (circuit/instruction.py:314) "
    "and absent at 0.21.0, where Instruction.reverse_ops exists (instruction.py:328).",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/instruction.py:314",
     "git show 0.21.0:qiskit/circuit/instruction.py:328"],
    "method_removal", "call",
    [T("qiskit.circuit.Instruction", "mirror", uncertain=True),
     T("qiskit.circuit.instruction.Instruction", "mirror", uncertain=True)],
    adapt="Before: inst.mirror()\nAfter:  inst.reverse_ops()",
    req=True,
    req_info="Semantics of mirror (copy versus in-place) vs reverse_ops were not compared line by line.",
))

candidates.append(BC(
    "The data type of QuantumCircuit.data elements changes. Elements are CircuitInstruction objects "
    "(quantumcircuitdata.py:25) instead of 3-tuples. The qubits and clbits fields are tuples, not lists, "
    "and attribute access is the preferred form. Tuple unpacking still works.",
    ["releasenotes/notes/0.21/change-instruction-data-scalar-81f2066ca2435933.yaml (tag 0.21.0)",
     "git show 0.21.0:qiskit/circuit/quantumcircuitdata.py:25",
     "git show 0.21.0:qiskit/circuit/quantumcircuit.py:288 (data returns QuantumCircuitData)"],
    None, "read",
    [T("qiskit.circuit.QuantumCircuit", "data"), T("qiskit.circuit.quantumcircuit.QuantumCircuit", "data")],
    adapt="Before: for inst, qargs, cargs in qc.data: ... (list mutation of qargs)\nAfter:  for ci in qc.data: ci.operation, ci.qubits, ci.clbits (tuples)",
    req=False,
))

# ---------------------------------------------------------------- circuit core / extensions
candidates.append(BC(
    "Instruction.__init__ now raises TypeError when label is not a str or None (0.21.0 instruction.py:90). "
    "The 0.18.3 constructor has no such check.",
    ["releasenotes/notes/0.21/type-check-instruction-labels-on-creation-8399dd8b5d72f272.yaml (tag 0.21.0)",
     "git show 0.21.0:qiskit/circuit/instruction.py:72,90",
     "git show 0.18.3:qiskit/circuit/instruction.py (no label isinstance check)"],
    None, "call",
    [T("qiskit.circuit.Instruction", "__init__"), T("qiskit.circuit.instruction.Instruction", "__init__")],
    adapt="Before: Instruction(name, n, m, params, label=1)\nAfter:  pass a str label (or None)",
))

candidates.append(BC(
    "SingleQubitUnitary and QuantumCircuit.squ no longer accept the u keyword. In 0.18.3 u was a "
    "deprecated alias (squ.py:47 __init__ has u=None; squ.py:169 has keyword-only u=None with "
    "deprecate_arguments). At 0.21.0 neither signature has u (squ.py:44; squ.py:161).",
    ["releasenotes/notes/0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/extensions/quantum_initializer/squ.py:47,168-169",
     "git show 0.21.0:qiskit/extensions/quantum_initializer/squ.py:44,161"],
    "optional_param_removal", "call",
    [T("qiskit.extensions.SingleQubitUnitary", "__init__"),
     T("qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary", "__init__"),
     T("qiskit.circuit.QuantumCircuit", "squ"), T("qiskit.circuit.quantumcircuit.QuantumCircuit", "squ")],
    adapt="Before: SingleQubitUnitary(u=matrix) / qc.squ(u=matrix, qubit)\nAfter:  pass the matrix as unitary_matrix (positional or keyword)",
))

candidates.append(BC(
    "SingleQubitUnitary.name changes from 'unitary' to 'squ' (0.18.3 squ.py:62 passes \"unitary\"; 0.21.0 "
    "squ.py:59 passes \"squ\"). Code that compares gate names silently changes result.",
    ["releasenotes/notes/0.19/squ-gate-name-785b7896300a92ef.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/extensions/quantum_initializer/squ.py:62",
     "git show 0.21.0:qiskit/extensions/quantum_initializer/squ.py:59"],
    None, "read",
    [T("qiskit.extensions.SingleQubitUnitary", "name"),
     T("qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary", "name")],
    adapt="Before: gate.name == 'unitary'\nAfter:  gate.name == 'squ'",
))

# ---------------------------------------------------------------- algorithms ABCs
candidates.append(BC(
    "AmplitudeEstimator inherits from ABC and declares estimate as abstract. Subclasses that do not "
    "implement estimate fail to instantiate. At 0.18.3 the class is a plain class (amplitude_estimator.py:23); "
    "at 0.21.0 it is class AmplitudeEstimator(ABC) with @abstractmethod estimate (line 23-27).",
    ["releasenotes/notes/0.20/fix-algorithms-7f1b969e5b2447f9.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/algorithms/amplitude_estimators/amplitude_estimator.py:23",
     "git show 0.21.0:qiskit/algorithms/amplitude_estimators/amplitude_estimator.py:23-27"],
    None, "subclass",
    [T("qiskit.algorithms.AmplitudeEstimator"), T("qiskit.algorithms.amplitude_estimators.AmplitudeEstimator")],
    adapt="Before: class MyAE(AmplitudeEstimator): (no estimate)\nAfter:  implement estimate(self, estimation_problem)",
))

candidates.append(BC(
    "VariationalAlgorithm inherits from ABC and declares initial_point abstract (both getter and setter). "
    "At 0.18.3 it is a plain class (variational_algorithm.py:47); at 0.21.0 it is class VariationalAlgorithm(ABC) "
    "with abstract initial_point at lines 36-47.",
    ["releasenotes/notes/0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/algorithms/variational_algorithm.py:47",
     "git show 0.21.0:qiskit/algorithms/variational_algorithm.py:36-47"],
    None, "subclass",
    [T(VA), T("qiskit.algorithms.variational_algorithm.VariationalAlgorithm")],
    adapt="Before: class MyVA(VariationalAlgorithm) (no initial_point)\nAfter:  implement initial_point getter and setter",
))

# ---------------------------------------------------------------- transpiler: passes
candidates.append(BC(
    "HoareOptimizer constructor: the error raised when z3 is unavailable changes from TranspilerError "
    "(0.18.3 hoare_opt.py:43 docstring) to MissingOptionalLibraryError (0.21.0 hoare_opt.py:38 docstring); "
    "z3 is imported lazily at 0.21.0. Clients that catch TranspilerError no longer catch it.",
    ["releasenotes/notes/0.20/lazy-dependency-checkers-d1f3ce7a14383484.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/transpiler/passes/optimization/hoare_opt.py:32-43",
     "git show 0.21.0:qiskit/transpiler/passes/optimization/hoare_opt.py:25-38"],
    None, "call",
    [T("qiskit.transpiler.passes.HoareOptimizer", "__init__"),
     T("qiskit.transpiler.passes.optimization.hoare_opt.HoareOptimizer", "__init__")],
    adapt="Before: except TranspilerError: ...\nAfter:  except MissingOptionalLibraryError: ...",
    req=True,
    req_info=("Shown from docstrings and imports only; the raise itself and the exception hierarchy "
              "stated in the note were not executed."),
))

candidates.append(BC(
    "The default of BIPMapping.objective changes from 'depth' to 'balanced'. At 0.18.3 the default is "
    "\"depth\" (routing/bip_mapping.py:74); at 0.21.0 it is \"balanced\" (bip_mapping.py:69).",
    ["releasenotes/notes/0.19/add-gate-error-objective-00a96f75055d1526.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/transpiler/passes/routing/bip_mapping.py:71-74",
     "git show 0.21.0:qiskit/transpiler/passes/routing/bip_mapping.py:65-69"],
    "default_value_change", "call",
    [T(e, "__init__") for e in PASS_ENTRY],
    arg={"omits": [{"name": "objective", "position": 1}]},
    adapt="Before: BIPMapping(coupling_map)\nAfter:  BIPMapping(coupling_map, objective='depth') to keep the old objective",
))

candidates.append(BC(
    "BIPMapping gains qubit_subset as its second parameter, so objective moves from position 1 to 2. "
    "Positional calls such as BIPMapping(coupling_map, 'depth') now bind 'depth' to qubit_subset. "
    "Signatures: 0.18.3 (coupling_map, objective, backend_prop, ...) at bip_mapping.py:71-74; "
    "0.21.0 (coupling_map, qubit_subset, objective, backend_prop, ...) at bip_mapping.py:65-69.",
    ["releasenotes/notes/0.19/add-gate-error-objective-00a96f75055d1526.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/transpiler/passes/routing/bip_mapping.py:71-76",
     "git show 0.21.0:qiskit/transpiler/passes/routing/bip_mapping.py:65-71"],
    None, "call",
    [T(e, "__init__") for e in PASS_ENTRY],
    adapt="Before: BIPMapping(cmap, 'depth')\nAfter:  BIPMapping(cmap, objective='depth')",
))

# transpile default changes
candidates.append(BC(
    "transpile with optimization_level=3 changes its default layout and routing methods. At 0.18.3 the "
    "level-3 defaults are layout 'dense' and routing 'stochastic' (preset_passmanagers/level3.py:96-97); "
    "at 0.21.0 they are 'sabre' and 'sabre' (level3.py:81-82). Output changes for calls that do not pass "
    "these arguments.",
    ["releasenotes/notes/0.19/sabre-opt-lvl3-default-550924470d683112.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/transpiler/preset_passmanagers/level3.py:96-97",
     "git show 0.21.0:qiskit/transpiler/preset_passmanagers/level3.py:81-82"],
    None, "call", [T(e) for e in TRANSPILE + PM_LEVELS[2:]],
    adapt="Before: transpile(qc, optimization_level=3)\nAfter:  transpile(qc, optimization_level=3, layout_method='dense', routing_method='stochastic') to keep the old defaults",
))

candidates.append(BC(
    "The preset pass managers for optimization levels 1, 2 and 3 run VF2Layout before the layout pass. "
    "VF2Layout is absent from preset_passmanagers at 0.18.3 and present in common.py/level1-3.py at "
    "0.21.0. Level 1 keeps a trivial layout attempt first; levels 2 and 3 drop the default trivial path.",
    ["releasenotes/notes/0.20/vf2layout-preset-passmanager-db46513a24e79aa9.yaml (tag 0.21.0)",
     "git grep VF2Layout 0.18.3 -- qiskit/transpiler/preset_passmanagers (no hits)",
     "git grep -l VF2Layout 0.21.0 -- qiskit/transpiler/preset_passmanagers"],
    None, "call", [T(e) for e in TRANSPILE + PM_LEVELS],
    adapt="To keep the trivial layout for levels 2/3: transpile(..., layout_method='trivial') (note).",
))

candidates.append(BC(
    "TimeUnitConversion is no longer always run by the preset pass managers. At 0.18.3 levels 0-2 always "
    "insert it (level0.py:167, level1.py:203, level2.py:240); at 0.21.0 it is in common.generate_scheduling "
    "and runs only when scheduling_method is set or the circuit has Delay and instruction_durations are "
    "given (common.py:334-353).",
    ["releasenotes/notes/0.19/add-contains_instruction-pass-dcad5f1978ee1e24.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/transpiler/preset_passmanagers/level0.py:167",
     "git show 0.21.0:qiskit/transpiler/preset_passmanagers/common.py:334-353"],
    None, "call", [T(e) for e in TRANSPILE + PM_LEVELS],
    adapt="Before: any transpile run includes TimeUnitConversion\nAfter:  pass scheduling_method=... when timing is required; otherwise the pass is skipped.",
))

candidates.append(BC(
    "marginal_counts acts on a Result's memory field by default at 0.21.0. The new parameter "
    "marginalize_memory (default True) is added after format_marginal. At 0.18.3 the memory field is not "
    "marginalised (result/utils.py:23).",
    ["releasenotes/notes/0.20/marginal_counts_act_on_memory-0a9b58d0b95046dd.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/result/utils.py:23",
     "git show 0.21.0:qiskit/result/utils.py:35-41"],
    None, "call",
    [T("qiskit.result.marginal_counts"), T("qiskit.result.utils.marginal_counts")],
    arg={"omits": [{"name": "marginalize_memory", "position": 4}]},
    adapt="To keep the old behaviour: marginal_counts(result, ..., marginalize_memory=None) (note).",
))

candidates.append(BC(
    "Passing a numpy.ndarray as a Gate parameter is no longer accepted. The 0.18.3 Gate parameter check "
    "accepts np.ndarray (circuit/gate.py:230); 0.21.0 has no such branch. Non-locatable by name.",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/gate.py:230", "git show 0.21.0:qiskit/circuit/gate.py"],
    None, "environment", None, req=True,
    req_info=("Not locatable: the failure is at construction of an arbitrary Gate subclass with an array "
              "parameter. Stage 2 must review gate constructions by hand."),
))

candidates.append(BC(
    "Removed keyword and positional arguments in transpile: the pass_manager keyword is removed. It was "
    "deprecated in 0.13 and is absent from the 0.21.0 transpile signature (compiler/transpiler.py:47 at 0.18.3 "
    "vs :60 at 0.21.0).",
    ["releasenotes/notes/0.20/remove-deprecated-pass-manager-dc1dddbd7dcd866f.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/compiler/transpiler.py:47-70", "git show 0.21.0:qiskit/compiler/transpiler.py:60-80"],
    "optional_param_removal", "call", [T(e) for e in TRANSPILE],
    adapt="Before: transpile(qc, pass_manager=pm)\nAfter:  pm.run(qc) (PassManager.run, passmanager.py:180 at 0.21.0)",
))

# ---------------------------------------------------------------- circuit methods
candidates.append(BC(
    "QuantumCircuit.assign_parameters no longer accepts param_dict (deprecated in 0.17, removed in 0.19). "
    "The 0.18.3 signature is assign_parameters(self, parameters, inplace=False, param_dict=None) "
    "(quantumcircuit.py:2088-2090); 0.21.0 is assign_parameters(self, parameters, inplace=False) (2487).",
    ["releasenotes/notes/0.19/remove-deprecated-assign-parameters-args-9712d7d01e82c390.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/quantumcircuit.py:2088-2090",
     "git show 0.21.0:qiskit/circuit/quantumcircuit.py:2487"],
    "optional_param_removal", "call",
    [T("qiskit.circuit.QuantumCircuit", "assign_parameters"), T("qiskit.circuit.quantumcircuit.QuantumCircuit", "assign_parameters")],
    adapt="Before: qc.assign_parameters(param_dict=d)\nAfter:  qc.assign_parameters(d) (or parameters=d)",
))

candidates.append(BC(
    "QuantumCircuit.bind_parameters no longer accepts value_dict (deprecated in 0.17, removed in 0.19). "
    "0.18.3: bind_parameters(self, values, value_dict=None) (quantumcircuit.py:2199); "
    "0.21.0: bind_parameters(self, values) (quantumcircuit.py:2599).",
    ["releasenotes/notes/0.19/remove-deprecated-assign-parameters-args-9712d7d01e82c390.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/quantumcircuit.py:2199",
     "git show 0.21.0:qiskit/circuit/quantumcircuit.py:2599"],
    "optional_param_removal", "call",
    [T("qiskit.circuit.QuantumCircuit", "bind_parameters"), T("qiskit.circuit.quantumcircuit.QuantumCircuit", "bind_parameters")],
    adapt="Before: qc.bind_parameters(values=..., value_dict=...)\nAfter:  qc.bind_parameters(values)",
))

candidates.append(BC(
    "RZXCalibrationBuilder loses its required backend parameter. At 0.18.3 __init__(self, backend) "
    "(scheduling/calibration_creators.py:85) is required. At 0.21.0 the class lives in "
    "transpiler/passes/calibration/builders.py and takes instruction_schedule_map and qubit_channel_mapping "
    "(builders.py:105-108). The 0.19 note deprecates passing a backend; 0.21 removes it.",
    ["releasenotes/notes/0.21/remove-basebackend-7beac0abd17144fe.yaml (tag 0.21.0)",
     "releasenotes/notes/0.19/deprecate-backend-rzx-cal-build-8eda1526725d7e7d.yaml",
     "git show 0.18.3:qiskit/transpiler/passes/scheduling/calibration_creators.py:72-85",
     "git show 0.21.0:qiskit/transpiler/passes/calibration/builders.py:92-108"],
    "required_param_removal", "call",
    [T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"),
     T("qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilder", "__init__"),
     T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho", "__init__")],
    adapt=("Before: RZXCalibrationBuilder(backend)\n"
           "After:  RZXCalibrationBuilder(instruction_schedule_map=backend.defaults().instruction_schedule_map, "
           "qubit_channel_mapping=backend.configuration().qubit_channel_mapping)"),
    req=False,
))

# ---------------------------------------------------------------- qobj / schemas
candidates.append(BC(
    "The modules qiskit.schemas and qiskit.validation are removed (deprecated in 0.17). They exist at 0.18.3 "
    "(qiskit/schemas, qiskit/validation, including validation/jsonschema/exceptions.py:18 "
    "SchemaValidationError) and are absent at 0.21.0. The 0.19 note also removes the jsonschema and "
    "fastjsonschema requirements.",
    ["releasenotes/notes/0.19/remove-schemas-ca9f3f2e0f08bca8.yaml (tag 0.21.0)",
     "git ls-tree 0.18.3 qiskit (schemas, validation dirs)", "git ls-tree 0.21.0 qiskit (no schemas, validation)"],
    None, "import", [T("qiskit.schemas"), T("qiskit.validation")],
    adapt="Schema validation moved to the external ibm-quantum-schemas repository (link in the note).",
    req=True,
    req_info="The external schema repository is outside this clone and was not checked.",
))

candidates.append(BC(
    "The functions qiskit.qobj.validate_qobj_against_schema (qobj/utils.py:45 at 0.18.3, exported "
    "from qobj/__init__.py:80) are removed. Absent at 0.21.0.",
    ["releasenotes/notes/0.19/remove-schemas-ca9f3f2e0f08bca8.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/qobj/utils.py:45", "git grep validate_qobj_against_schema 0.21.0 (no hits)"],
    "method_removal", "call",
    [T("qiskit.qobj.validate_qobj_against_schema"), T("qiskit.qobj.utils.validate_qobj_against_schema")],
    adapt="No in-library replacement; build a jsonschema validator from the ibm-quantum-schemas files.",
    req=True,
    req_info="External schema repository is not in this clone.",
))

candidates.append(BC(
    "qiskit.qobj.common.validator (a fastjsonschema-compiled validator, common.py:26 at 0.18.3) is removed.",
    ["releasenotes/notes/0.19/remove-schemas-ca9f3f2e0f08bca8.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/qobj/common.py:26", "git show 0.21.0:qiskit/qobj/common.py (no validator)"],
    None, "read", [T("qiskit.qobj.common.validator")],
    adapt="No in-library replacement; see the validate_qobj_against_schema entry.",
    req=True,
    req_info="External schema repository is not in this clone.",
))

candidates.append(BC(
    "The validate argument of to_dict is removed from QasmQobj and PulseQobj. At 0.18.3 they are "
    "to_dict(self, validate=False) (qasm_qobj.py:616, pulse_qobj.py:598); at 0.21.0 they are to_dict(self) "
    "(qasm_qobj.py:604, pulse_qobj.py:589).",
    ["releasenotes/notes/0.19/remove-schemas-ca9f3f2e0f08bca8.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/qobj/qasm_qobj.py:616", "git show 0.18.3:qiskit/qobj/pulse_qobj.py:598",
     "git show 0.21.0:qiskit/qobj/qasm_qobj.py:604"],
    "optional_param_removal", "call",
    [T("qiskit.qobj.QasmQobj", "to_dict"), T("qiskit.qobj.qasm_qobj.QasmQobj", "to_dict"),
     T("qiskit.qobj.PulseQobj", "to_dict"), T("qiskit.qobj.pulse_qobj.PulseQobj", "to_dict")],
    adapt="Before: qobj.to_dict(validate=True)\nAfter:  qobj.to_dict(); validate with an external jsonschema validator",
    req=True,
    req_info="Validation now depends on the external schema repository.",
))

# ---------------------------------------------------------------- execution / random / visualization
candidates.append(BC(
    "execute() takes the default for shots (and other run options) from the backend's options on the "
    "BackendV1 path. Before 0.19 the legacy defaults were used (1024). A backend whose options set "
    "shots runs a different count when the call omits shots. Source: execute_function.py:361 at 0.21.0 "
    "(hasattr(backend.options, key)).",
    ["releasenotes/notes/0.19/execute-fix-108e835dc4f4593d.yaml (tag 0.21.0)",
     "git log --oneline 0.18.3..0.21.0 -- (commit f1b217de1 'Respect backend defaults for BackendV1 path in execute()')",
     "git show 0.21.0:qiskit/execute_function.py:361"],
    None, "call",
    [T("qiskit.execute"), T("qiskit.execute_function.execute")],
    arg={"omits": [{"name": "shots", "position": None}]},
    adapt="Before: execute(qc, backend)\nAfter:  execute(qc, backend, shots=1024) or set backend options explicitly (backend.set_options(shots=...)).",
))

candidates.append(BC(
    "random_circuit produces different circuits for a fixed seed. The internal RNG use changed (0.21.0 "
    "circuit/random/utils.py differs from 0.18.3 by 2 insertions and 3 deletions; random_circuit is "
    "exported from circuit/random/__init__.py:15). Output-level change with no signature change.",
    ["releasenotes/notes/0.19/random-shift-38532a7321cd8313.yaml (tag 0.21.0)",
     "git diff 0.18.3 0.21.0 -- qiskit/circuit/random/"],
    None, "call",
    [T("qiskit.circuit.random.random_circuit"), T("qiskit.circuit.random.utils.random_circuit")],
    adapt="Save circuits generated with the old version via qiskit.qpy.dump and load them with qiskit.qpy.load (qpy/interface.py:76, 171).",
))

candidates.append(BC(
    "Statevector.draw(output='latex') now renders ket notation by default. The latex renderer "
    "state_to_latex takes convention with default 'ket' (visualization/state_visualization.py:1097-1098 "
    "at 0.21.0; the 0.18.3 renderer had no such parameter). state_drawer forwards **drawer_args to it "
    "(state_visualization.py:1305), and Statevector.draw forwards them too (statevector.py:129, 185 at 0.21.0).",
    ["releasenotes/notes/0.19/draw-statevector-in-ket-notation-0726959d1f6ea3ce.yaml (tag 0.21.0)",
     "git diff 0.18.3 0.21.0 -- qiskit/visualization/state_visualization.py",
     "git show 0.21.0:qiskit/quantum_info/states/statevector.py:129-185"],
    None, "call",
    [T("qiskit.quantum_info.Statevector", "draw"), T("qiskit.quantum_info.states.statevector.Statevector", "draw")],
    arg={"omits": [{"name": "convention", "position": None}]},
    adapt="Before: sv.draw('latex')\nAfter:  sv.draw('latex', convention='vector') to keep the vector form (accepted by state_drawer at 0.21.0)",
))

# ---------------------------------------------------------------- import-level changes
candidates.append(BC(
    "AlignMeasures and ValidatePulseGates are no longer importable from the module path "
    "qiskit.transpiler.passes.scheduling.instruction_alignment (0.18.3 instruction_alignment.py). The "
    "classes moved to scheduling/alignments/ at 0.21.0. They are still exported from qiskit.transpiler.passes.",
    ["commit 3476ef065 'Replace AlignMeasures with ConstrainedReschedule for pulse alignment (#7762)' (no reno note for the move)",
     "git show 0.18.3:qiskit/transpiler/passes/scheduling/__init__.py:25",
     "git ls-tree 0.21.0 qiskit/transpiler/passes/scheduling/ (no instruction_alignment.py)"],
    None, "import", [T("qiskit.transpiler.passes.scheduling.instruction_alignment")],
    adapt="Before: from qiskit.transpiler.passes.scheduling.instruction_alignment import AlignMeasures\nAfter:  from qiskit.transpiler.passes import AlignMeasures",
))

candidates.append(BC(
    "Module-level star imports: from qiskit import * no longer imports submodules, only the names listed "
    "in qiskit.__all__ (qiskit/__init__.py:161 at 0.21.0). Code that uses submodule names after a star "
    "import raises NameError.",
    ["releasenotes/notes/0.19/7274-6f57628a7995a461.yaml (tag 0.21.0)",
     "git show 0.21.0:qiskit/__init__.py:161"],
    None, "environment", None, req=True,
    req_info="Not locatable by name: the locator flags star-import files for the supplemental scan; the names used must be checked by hand.",
))

# ---------------------------------------------------------------- environment
candidates.append(BC(
    "Python and dependency floors are raised. python_requires goes from >=3.6 to >=3.7 (setup.py:126 at 0.18.3; "
    "setup.py:81 at 0.21.0). retworkx goes from >=0.9.0 to >=0.11.0, symengine from >0.7 to >=0.9 "
    "(requirements.txt at both tags). The matplotlib extra goes from >=2.1 to >=3.3 (setup.py extras at 0.18.3 "
    "and 0.21.0). Python 3.6 is dropped.",
    ["releasenotes/notes/0.20/drop-python3.6-support-45ecc9e1832934cd.yaml",
     "releasenotes/notes/0.19/mpl-bump-33a1240266e66508.yaml",
     "releasenotes/notes/0.19/bump-retworkx-0.10.1-1fcf4fc746bd754a.yaml",
     "releasenotes/notes/0.20/bump-retworkx-0.11.0-97db170ae39cacf8.yaml",
     "releasenotes/notes/0.20/bump-symengine-8ca362f5b9fef199.yaml",
     "git show 0.18.3:setup.py / requirements.txt; git show 0.21.0:setup.py / requirements.txt"],
    None, "environment", None, req=False,
))

candidates.append(BC(
    "python-constraint is no longer a requirement. It is needed only by CSPLayout, which now imports it "
    "lazily. At 0.18.3 csp_layout.py:20 imports constraint at module load and requirements.txt lists "
    "python-constraint>=1.4; at 0.21.0 it is installed through the csp-layout extra (note) and the "
    "requirements no longer list it.",
    ["releasenotes/notes/0.21/constraint-optional-b6a2b2ee21211ccd.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/transpiler/passes/layout/csp_layout.py:20",
     "git show 0.18.3:requirements.txt (python-constraint)"],
    None, "environment", None, req=False,
))

candidates.append(BC(
    "Qubit and Clbit get __slots__ = () (quantumregister.py:26 at 0.21.0; Bit already has slots at 0.18.3). "
    "Arbitrary attributes can no longer be set on qubits or clbits. Non-locatable by name.",
    ["releasenotes/notes/0.20/bit-slots-17d6649872da0440.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/circuit/quantumregister.py:23", "git show 0.21.0:qiskit/circuit/quantumregister.py:26"],
    None, "environment", None, req=False,
))

candidates.append(BC(
    "BaseOperator operator overloads changed meaning. At 0.18.3 __mul__ is dot (deprecated) and __matmul__ "
    "is compose (deprecated) (quantum_info/operators/mixins/group.py:61-74). At 0.21.0 group.py:58 maps "
    "__matmul__ to dot, and multiply.py:38 defines __mul__ as scalar multiplication. A @ B therefore keeps "
    "working but computes the opposite composition order: a silent change. Non-locatable by name.",
    ["releasenotes/notes/0.19/remove-deprecated-ops-2fbd27abaee98c68.yaml (tag 0.21.0)",
     "git show 0.18.3:qiskit/quantum_info/operators/mixins/group.py:43-74",
     "git show 0.21.0:qiskit/quantum_info/operators/mixins/group.py:37-58"],
    None, "environment", None, req=True,
    req_info=("The note says @ and * are no longer supported for compose/dot; the 0.21.0 source maps @ to dot. "
              "The operator syntax is not visible to the AST locator. Stage 2 must grep for @ and * on "
              "library operator objects and check the order of composition."),
))

# ---------------------------------------------------------------- transpile: stochastic swap (not confirmed)
candidates.append(BC(
    "StochasticSwap may return different swap mappings for the same seed_transpiler after the 0.20 "
    "internal rewrite. Only the upgrade note states this; no source comparison was made in this pass.",
    ["releasenotes/notes/0.20/multithreaded-stochastic-swap-6c2f13d7bd566284.yaml (tag 0.21.0)"],
    None, "call",
    [T("qiskit.transpiler.passes.StochasticSwap", "__init__")] + [T(e) for e in TRANSPILE],
    adapt="None verified. Compare output for a fixed seed before and after the upgrade.",
    req=True,
    req_info="Evidence is the reno note only; the output difference was not reproduced.",
))

# ---------------------------------------------------------------- write
cand_path = WORK / "bc_candidate_list.json"
cand = []
for i, bc in enumerate(candidates):
    entry = {"Id": i}
    entry.update(bc)
    cand.append(entry)

DROP_TEXT = "StochasticSwap may return"
final = []
for bc in candidates:
    if bc["BC_description"].startswith(DROP_TEXT):
        continue
    final.append(bc)
for i, bc in enumerate(final):
    bc["Id"] = i

with open(cand_path, "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": cand}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")

final_path = WORK / "bc_final_list.json"
ordered = []
for bc in final:
    ordered.append({k: bc[k] for k in ("Id", "Reference", "BC_description", "bc_type", "Changed_object",
                                       "Adaptation_method", "RequireInfo", "RequireInfoFlag")})
with open(final_path, "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": ordered}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")

print("candidates:", len(cand), "final:", len(ordered))
