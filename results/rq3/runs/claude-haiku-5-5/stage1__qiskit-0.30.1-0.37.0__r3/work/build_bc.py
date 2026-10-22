"""Build bc_candidate_list.json and bc_final_list.json for qiskit-terra 0.18.3 -> 0.21.0 (Stage 1).

Every entry was checked against the library clone with git grep / git show at both tags;
the evidence is written into Reference and BC_description. Scratch script: lives in work_dir.
"""
import json
import os

WORK = os.path.dirname(os.path.abspath(__file__))
OLD, NEW = "0.18.3", "0.21.0"

DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
PAULI = ["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli",
         "qiskit.quantum_info.operators.symplectic.Pauli"]
TRANSPILE = ["qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"]
VQE = ["qiskit.algorithms.VQE", "qiskit.algorithms.minimum_eigen_solvers.VQE",
       "qiskit.algorithms.minimum_eigen_solvers.vqe.VQE"]
QAOA = ["qiskit.algorithms.minimum_eigen_solvers.QAOA", "qiskit.algorithms.minimum_eigen_solvers.qaoa.QAOA"]
VARALG = ["qiskit.algorithms.VariationalAlgorithm", "qiskit.algorithms.variational_algorithm.VariationalAlgorithm"]
BIPMAP = ["qiskit.transpiler.passes.BIPMapping", "qiskit.transpiler.passes.routing.BIPMapping",
          "qiskit.transpiler.passes.routing.bip_mapping.BIPMapping"]
SCHEDBLOCK = ["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"]
SCHED = ["qiskit.pulse.Schedule", "qiskit.pulse.schedule.Schedule"]
PARAM_PULSES = ["qiskit.pulse.library.Gaussian", "qiskit.pulse.library.GaussianSquare",
                "qiskit.pulse.library.Drag", "qiskit.pulse.library.Constant"]
CHANNELS = ["AcquireChannel", "SnapshotChannel", "MemorySlot", "RegisterSlot"]
SQU = ["qiskit.extensions.quantum_initializer.SingleQubitUnitary",
       "qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary"]

# Optimizer.optimize existed at 0.18.3 on Optimizer and on these classes (SPSA keeps it).
# (class name, module under qiskit/algorithms/optimizers/)
OPTIMIZERS = [
    ("Optimizer", "optimizer"), ("ADAM", "adam_amsgrad"), ("AQGD", "aqgd"), ("BOBYQA", "bobyqa"),
    ("GradientDescent", "gradient_descent"), ("GSLS", "gsls"), ("IMFIL", "imfil"),
    ("NLoptOptimizer", "nlopts.nloptimizer"), ("SciPyOptimizer", "scipy_optimizer"),
    ("SNOBFIT", "snobfit"), ("CG", "cg"), ("COBYLA", "cobyla"), ("L_BFGS_B", "l_bfgs_b"),
    ("NELDER_MEAD", "nelder_mead"), ("NFT", "nft"), ("P_BFGS", "p_bfgs"), ("POWELL", "powell"),
    ("SLSQP", "slsqp"), ("TNC", "tnc"), ("CRS", "nlopts.crs"), ("DIRECT_L", "nlopts.direct_l"),
    ("DIRECT_L_RAND", "nlopts.direct_l_rand"), ("ESCH", "nlopts.esch"), ("ISRES", "nlopts.isres"),
]


def members(fqns, names, uncertain=()):
    """One target per (class, member). Members in `uncertain` also match untraced receivers."""
    out = []
    for m in names:
        for f in fqns:
            out.append({"fqn": f, "member": m, "uncertain": m in uncertain})
    return out


def whole(fqns):
    """Module, class or function targets (no member)."""
    return [{"fqn": f, "member": None} for f in fqns]


def bc(description, refs, bc_type, usage, targets, adaptation, flag=False, require="", filters=None):
    obj = {"type": usage}
    if targets is not None:
        obj["targets"] = targets
    if filters:
        obj["argFilters"] = filters
    return {
        "BC_description": description,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": obj,
        "Adaptation_method": adaptation,
        "RequireInfoFlag": flag,
        "RequireInfo": require if flag else "",
    }


BCS = []

# ---- DAG (circuit/dagcircuit) ----
BCS.append(bc(
    "Removed by 0.19/0.21: DAGCircuit.extend_back(), compose_back(), twoQ_gates(), threeQ_or_more_gates(). "
    f"Defined at {OLD} (qiskit/dagcircuit/dagcircuit.py L633, L653, L1251); none of the four at {NEW}.",
    ["releasenotes/notes/0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml", "commit 6d88dd055"],
    "method_removal", "reference",
    members(DAG, ["extend_back", "compose_back", "twoQ_gates", "threeQ_or_more_gates"],
            uncertain=("extend_back", "compose_back", "twoQ_gates", "threeQ_or_more_gates")),
    "dag.extend_back(other) / dag.compose_back(other) -> dag.compose(other, ...) (the note: compose is the general replacement). "
    "dag.twoQ_gates() -> dag.two_qubit_ops(); dag.threeQ_or_more_gates() -> dag.multi_qubit_ops() (both defined at 0.21).",
))
BCS.append(bc(
    f"DAGCircuit.compose() lost the edge_map keyword. {OLD}: compose(other, edge_map=None, qubits=None, clbits=None, front=False, inplace=True) "
    f"(dagcircuit.py L662); {NEW}: compose(other, qubits=None, clbits=None, front=False, inplace=True) (L744). "
    "Positional callers shift: the old second argument is now qubits.",
    ["releasenotes/notes/0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml", "commit 6d88dd055"],
    "optional_param_removal", "call", members(DAG, ["compose"]),
    "dag.compose(other, edge_map={a: b}) -> dag.compose(other, qubits=[...], clbits=[...]) "
    "(the note: qubits and clbits give the positional order of bits instead of a dictionary mapping).",
))
BCS.append(bc(
    f"DAGCircuit.apply_operation_back() and apply_operation_front() lost the condition keyword. {OLD}: dagcircuit.py L412, L456 "
    f"(condition=None); {NEW}: L540, L576 take (op, qargs=(), cargs=()) only.",
    ["releasenotes/notes/0.19/dag_node_to_op_in_out_node-af2cf9c3e7686285.yaml"],
    "optional_param_removal", "call", members(DAG, ["apply_operation_back", "apply_operation_front"]),
    "dag.apply_operation_back(op, qargs, cargs, condition=(creg, 1)) -> op.c_if(creg, 1); dag.apply_operation_back(op, qargs, cargs) "
    "(the note: set the condition on the Instruction with Instruction.c_if).",
))
BCS.append(bc(
    f"DAGNode.__init__ lost type, op, qargs, cargs, wire ({OLD}: dagnode.py L31; {NEW}: only __init__(self, nid=-1), dagnode.py L25). "
    "DAGOpNode(op, qargs, cargs), DAGInNode(wire) and DAGOutNode(wire) keep their arguments. "
    "Attribute reads on base-class receivers are not covered by this BC.",
    ["releasenotes/notes/0.19/dag_node_to_op_in_out_node-af2cf9c3e7686285.yaml",
     "releasenotes/notes/0.21/remove-dagnode-deprecations-30703a2156d52b8a.yaml", "commit d692bb74a"],
    "optional_param_removal", "call", members(["qiskit.dagcircuit.DAGNode", "qiskit.dagcircuit.dagnode.DAGNode"], ["__init__"]),
    "DAGNode(type=..., op=..., qargs=..., cargs=..., wire=...) -> DAGOpNode(op, qargs=..., cargs=...) for operations, "
    "DAGInNode(wire) / DAGOutNode(wire) for wires (classes at dagnode.py L99, L127, L145 at 0.21).",
))

# ---- Circuit ----
BCS.append(bc(
    f"QuantumCircuit.assign_parameters() lost the deprecated param_dict argument ({OLD}: circuit/quantumcircuit.py L2088-2090, "
    f"@deprecate_arguments; {NEW}: signature (parameters, inplace=False)).",
    ["releasenotes/notes/0.19/remove-deprecated-assign-parameters-args-9712d7d01e82c390.yaml"],
    "optional_param_removal", "call",
    members(["qiskit.circuit.QuantumCircuit", "qiskit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"],
            ["assign_parameters"]),
    "qc.assign_parameters(param_dict=d) -> qc.assign_parameters(parameters=d) (the 0.19 note).",
))
BCS.append(bc(
    f"QuantumCircuit.bind_parameters() lost the deprecated value_dict argument ({OLD}: quantumcircuit.py L2198-2199 "
    f"`bind_parameters(self, values, value_dict=None)`; {NEW}: `bind_parameters(self, values)`).",
    ["releasenotes/notes/0.19/remove-deprecated-assign-parameters-args-9712d7d01e82c390.yaml"],
    "optional_param_removal", "call",
    members(["qiskit.circuit.QuantumCircuit", "qiskit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"],
            ["bind_parameters"]),
    "qc.bind_parameters(value_dict=d) -> qc.bind_parameters(values=d) (the 0.19 note).",
))
BCS.append(bc(
    f"Instruction.mirror() removed ({OLD}: circuit/instruction.py L314; not at {NEW}). Gate inherits it at {OLD}, so Gate is a target too.",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],
    "method_removal", "reference",
    members(["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.Gate"], ["mirror"]),
    "op.mirror() -> op.reverse_ops() (the 0.20 note; reverse_ops is defined in qiskit/circuit at 0.21).",
))
BCS.append(bc(
    f"WeightedAdder.num_ancilla_qubits removed. It was a deprecated property at {OLD} (circuit/library/arithmetic/weighted_adder.py L207, "
    f"'Deprecated. Use num_ancillas instead.') and is not defined at {NEW}. PiecewiseLinearPauliRotations is NOT covered: at {NEW} it inherits "
    "num_ancilla_qubits from FunctionalPauliRotations (functional_pauli_rotations.py L108).",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],
    "method_removal", "reference",
    members(["qiskit.circuit.library.WeightedAdder", "qiskit.circuit.library.arithmetic.WeightedAdder",
             "qiskit.circuit.library.arithmetic.weighted_adder.WeightedAdder"], ["num_ancilla_qubits"]),
    "Before: wa.num_ancilla_qubits -> After: wa.num_ancillas (the 0.20 note). num_ancillas was not located on WeightedAdder in the 0.21 source (see RequireInfo).",
    flag=True,
    require="The 0.20 note names num_ancillas as the replacement, but no num_ancillas member was found on WeightedAdder or BlueprintCircuit at 0.21. Confirm before applying.",
))
BCS.append(bc(
    f"PolynomialPauliRotations lost the reverse keyword ({OLD}: arithmetic/polynomial_pauli_rotations.py L167 `reverse: bool = False`; "
    f"{NEW}: __init__(num_state_qubits, coeffs, basis, name), L161).",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],
    "optional_param_removal", "call",
    members(["qiskit.circuit.library.PolynomialPauliRotations", "qiskit.circuit.library.arithmetic.PolynomialPauliRotations",
             "qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations"], ["__init__"]),
    "PolynomialPauliRotations(n, coeffs, reverse=True) -> PolynomialPauliRotations(n, coeffs) then circuit.reverse_bits() "
    "(the 0.20 note; reverse_bits at quantumcircuit.py L495 at 0.21).",
))
BCS.append(bc(
    f"C3XGate lost its angle argument, the first positional parameter ({OLD}: circuit/library/standard_gates/x.py L533+ "
    f"`__init__(self, angle=None, label=None, ctrl_state=None)`; {NEW}: `__init__(self, label=None, ctrl_state=None)`). "
    "A positional C3XGate(a) now binds a to label.",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],
    "optional_param_removal", "call",
    members(["qiskit.circuit.library.C3XGate", "qiskit.circuit.library.standard_gates.C3XGate",
             "qiskit.circuit.library.standard_gates.x.C3XGate"], ["__init__"]),
    "C3XGate(angle=a) -> C3XGate().power(a) (the 0.20 note names C3XGate.power for fractional gates).",
    flag=True,
    require="At 0.18.3, C3XGate.__new__ returned a C3SXGate when angle was given (x.py: 'return C3SXGate(label, ctrl_state, angle=angle)'). "
            "The note's power() replacement is not verified to produce the same gate.",
))
BCS.append(bc(
    f"C3SXGate lost its angle keyword ({OLD}: class at x.py L426, `__init__(self, label=None, ctrl_state=None, *, angle=None)`; {NEW}: no angle).",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],
    "optional_param_removal", "call",
    members(["qiskit.circuit.library.C3SXGate", "qiskit.circuit.library.standard_gates.C3SXGate",
             "qiskit.circuit.library.standard_gates.x.C3SXGate"], ["__init__"]),
    "No replacement is documented for C3SXGate(angle=...); the 0.20 note gives power() only for C3XGate.",
    flag=True,
    require="No documented replacement for C3SXGate's angle argument. Decide per call site.",
))
BCS.append(bc(
    f"The standard_gates MSGate is removed: module qiskit.circuit.library.standard_gates.ms and the name standard_gates.MSGate are gone at {NEW} "
    f"({OLD}: standard_gates/ms.py; standard_gates/__init__.py L75). qiskit.circuit.library.MSGate still exists at {NEW} "
    "(generalized_gates/gms.py L97, deprecated, same constructor signature).",
    ["releasenotes/notes/0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],
    "alias_removal", "reference",
    whole(["qiskit.circuit.library.standard_gates.ms", "qiskit.circuit.library.standard_gates.MSGate"]),
    "from qiskit.circuit.library.standard_gates.ms import MSGate -> from qiskit.circuit.library import MSGate "
    "(same (num_qubits, theta, label=None) signature at both tags), or GMS (the 0.20 note).",
    flag=True,
    require="The 0.20 note says MSGate was removed from qiskit.circuit.library, but the name is still exported at 0.21 (deprecated GMS-based class). "
            "Choosing between MSGate and GMS needs review.",
))
BCS.append(bc(
    f"qiskit.circuit.library.probability_distributions module and the classes UniformDistribution, NormalDistribution, LogNormalDistribution "
    f"removed (exported at {OLD} from circuit/library/__init__.py L405; absent at {NEW}). They moved to qiskit-finance.",
    ["releasenotes/notes/0.20/remove_probability_distributions-d30bd77f0f2b9570.yaml", "commit 9c89b074f"],
    "alias_removal", "reference",
    whole(["qiskit.circuit.library.probability_distributions", "qiskit.circuit.library.UniformDistribution",
           "qiskit.circuit.library.NormalDistribution", "qiskit.circuit.library.LogNormalDistribution"]),
    "from qiskit.circuit.library.probability_distributions import UniformDistribution -> "
    "from qiskit_finance.circuit.library.probability_distributions import UniformDistribution (the 0.20 note; needs qiskit-finance installed).",
))
# ---- Serialisation validation (0.19 removal) ----
BCS.append(bc(
    f"qiskit.schemas and qiskit.validation packages removed (present at {OLD} with schema JSON and validators; absent at {NEW}). "
    "SchemaValidationError is gone with qiskit.validation; assemble() raises QiskitError instead (0.19 note).",
    ["releasenotes/notes/0.19/remove-schemas-ca9f3f2e0f08bca8.yaml", "commit 0c2f3446e"],
    "alias_removal", "reference", whole(["qiskit.schemas", "qiskit.validation"]),
    "No in-tree replacement. The 0.19 note points to the ibm-quantum-schemas repository and says validators must be built from its files.",
    flag=True,
    require="No code replacement is documented; a client that validated payloads must rebuild its validators from the external schema repository.",
))
BCS.append(bc(
    f"qiskit.qobj.validate_qobj_against_schema removed (defined at {OLD} in qobj/utils.py L45, exported from qiskit.qobj L80; absent at {NEW}).",
    ["releasenotes/notes/0.19/remove-schemas-ca9f3f2e0f08bca8.yaml", "commit 0c2f3446e"],
    "method_removal", "reference",
    whole(["qiskit.qobj.validate_qobj_against_schema", "qiskit.qobj.utils.validate_qobj_against_schema"]),
    "No in-tree replacement (0.19 note: build validators from the ibm-quantum-schemas repository).",
    flag=True,
    require="No code replacement is documented.",
))
BCS.append(bc(
    f"validate keyword of QasmQobj.to_dict() and PulseQobj.to_dict() removed ({OLD}: qobj/qasm_qobj.py L616 and qobj/pulse_qobj.py L598 `to_dict(self, validate=False)`; {NEW}: to_dict(self)).",
    ["releasenotes/notes/0.19/remove-schemas-ca9f3f2e0f08bca8.yaml", "commit 0c2f3446e"],
    "optional_param_removal", "call",
    members(["qiskit.qobj.QasmQobj", "qiskit.qobj.qasm_qobj.QasmQobj", "qiskit.qobj.PulseQobj", "qiskit.qobj.pulse_qobj.PulseQobj"], ["to_dict"]),
    "obj.to_dict(validate=True) -> obj.to_dict(); validation must be done with an external schema validator.",
    flag=True,
    require="No in-tree validation replacement (0.19 note).",
))
BCS.append(bc(
    f"Pulse library classes Gaussian, GaussianSquare, Drag, Constant derive from SymbolicPulse at {NEW} (pulse/library/__init__.py L114 imports them from "
    "symbolic_pulses.py L582, L637, L750, L835), not from ParametricPulse. isinstance(p, ParametricPulse) is False for these classes at 0.21.",
    ["releasenotes/notes/0.21/add-serializable-parametric-pulse-31490c4d2cc49ec6.yaml"],
    None, "reference",
    whole(["qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses.ParametricPulse"]),
    "isinstance(p, ParametricPulse) -> isinstance(p, SymbolicPulse) for the library pulse classes (the 0.21 note: the classes keep their names and behaviour).",
))

# ---- Algorithms ----
BCS.append(bc(
    f"VQE.__init__ lost the deprecated sort_parameters_by_name keyword ({OLD}: algorithms/minimum_eigen_solvers/vqe.py L100; absent at {NEW}). "
    "The 0.19 note says it was removed after its 0.18 deprecation, with no alternative.",
    ["releasenotes/notes/0.19/add-getters-and-setters-for-vqe-edc753591b368980.yaml"],
    "optional_param_removal", "call", members(VQE, ["__init__"]),
    "VQE(..., sort_parameters_by_name=...) -> no replacement documented; the fix depends on how the client relied on the sorted parameter order.",
    flag=True,
    require="The release note states 'There is no alternative provided'. Whether the client needs the removed sorting must be decided per call site.",
))
BCS.append(bc(
    f"VQE/VariationalAlgorithm getters removed: get_optimal_cost, get_optimal_circuit, get_optimal_vector, optimal_params. Defined at {OLD} "
    "(algorithms/minimum_eigen_solvers/vqe.py L596-661; algorithms/variational_algorithm.py L362-378); none at 0.21. QAOA(VQE) inherits them at both tags.",
    ["releasenotes/notes/0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml", "commit bee5e7f62"],
    "method_removal", "reference",
    members(VQE + QAOA + VARALG, ["get_optimal_cost", "get_optimal_circuit", "get_optimal_vector", "optimal_params"],
            uncertain=("get_optimal_cost", "get_optimal_circuit", "get_optimal_vector", "optimal_params")),
    "result = vqe.compute_minimum_eigenvalue(op); get_optimal_cost() -> result.optimal_value; get_optimal_circuit() -> "
    "vqe.ansatz.assign_parameters(result.optimal_parameters); get_optimal_vector() -> result.eigenstate; optimal_params() -> result.optimal_point. "
    f"Mappings follow the {OLD} bodies (vqe.py L596-661) and the {NEW} result fields (vqe.py L537-543).",
))
BCS.append(bc(
    f"HamiltonianPhaseEstimationResult.most_likely_phase removed ({OLD}: algorithms/phase_estimators/hamiltonian_phase_estimation_result.py L94, "
    f"which returns self.phase; absent at {NEW}). PhaseEstimationResult.most_likely_phase is NOT removed (still at {NEW}) and is not in this BC.",
    ["releasenotes/notes/0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml", "commit bee5e7f62"],
    "method_removal", "reference",
    members(["qiskit.algorithms.HamiltonianPhaseEstimationResult",
             "qiskit.algorithms.phase_estimators.HamiltonianPhaseEstimationResult",
             "qiskit.algorithms.phase_estimators.hamiltonian_phase_estimation_result.HamiltonianPhaseEstimationResult"],
            ["most_likely_phase"], uncertain=("most_likely_phase",)),
    "result.most_likely_phase -> result.phase (the 0.18.3 body returns self.phase; the phase property exists at 0.21, hamiltonian_phase_estimation_result.py L87).",
))
BCS.append(bc(
    f"Optimizer.optimize() removed from the optimizer classes at {NEW} (deprecated in 0.19; defined at {OLD} on Optimizer and on each listed class). "
    "SPSA keeps optimize as a deprecated method and is not a target. Targets cover the package path and the module path.",
    ["releasenotes/notes/0.19/optimizer-minimize-5a5a1e9d67db441a.yaml",
     "releasenotes/notes/0.21/remove-deprecated-optimizer-methods-d580a07112ccaa2d.yaml", "commit cbb64ed26"],
    "method_removal", "reference",
    [t for name, mod in OPTIMIZERS for t in (
        {"fqn": f"qiskit.algorithms.optimizers.{name}", "member": "optimize", "uncertain": True},
        {"fqn": f"qiskit.algorithms.optimizers.{mod}.{name}", "member": "optimize", "uncertain": True})],  # uncertain: objects passed in unannotated
    "xopt, fopt, nfev = optimizer.optimize(num_vars, objective_function, gradient_function, variable_bounds, initial_point) -> "
    "result = optimizer.minimize(fun=objective_function, x0=initial_point, jac=gradient_function, bounds=variable_bounds); "
    "xopt, fopt, nfev = result.x, result.fun, result.nfev (the 0.19 note's example).",
))
# ---- Quantum info ----
BCS.append(bc(
    f"Pauli methods removed: sgn_prod, to_spmatrix, kron, update_z, update_x, insert_paulis, append_paulis, delete_qubits, pauli_single, random. "
    f"All defined in quantum_info/operators/symplectic/pauli.py at {OLD}; none at {NEW}.",
    ["releasenotes/notes/0.21/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml", "commit 8455c9f45"],
    "method_removal", "reference",
    members(PAULI, ["sgn_prod", "to_spmatrix", "kron", "update_z", "update_x", "insert_paulis", "append_paulis",
                    "delete_qubits", "pauli_single", "random"],
            uncertain=("sgn_prod", "to_spmatrix", "kron", "update_z", "update_x", "insert_paulis", "append_paulis",
                       "delete_qubits", "pauli_single")),
    "pauli.sgn_prod(p1, p2) -> p1.compose(p2) or p1.dot(p2); pauli.to_spmatrix() -> pauli.to_matrix(sparse=True); pauli.kron(o) -> pauli.expand(o) "
    "(returns a new object); update_z/update_x -> set .z / .x directly; insert_paulis -> pauli.insert; append_paulis -> pauli.expand; "
    "delete_qubits -> pauli.delete; pauli_single -> build the label and pass it to Pauli(); random -> qiskit.quantum_info.random_pauli.",
))
BCS.append(bc(
    f"pauli_group() function removed (defined at {OLD} in quantum_info/operators/pauli.py L24 and exported from qiskit.quantum_info; none at {NEW}).",
    ["releasenotes/notes/0.21/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml", "commit 8455c9f45"],
    "method_removal", "reference",
    whole(["qiskit.quantum_info.pauli_group", "qiskit.quantum_info.operators.pauli_group",
           "qiskit.quantum_info.operators.pauli.pauli_group"]),
    "No replacement is named in the 0.21 note.",
    flag=True,
    require="The 0.21 note says 'The deprecated function pauli_group has been removed' with no replacement. Enumerating Paulis depends on the client.",
))
BCS.append(bc(
    "Operator semantics changed without an error at 0.21: @ on quantum_info operators is dot (mixins/group.py L58) and * is scalar "
    f"multiplication (mixins/multiply.py L38, reached through LinearMixin -> LinearOp -> Operator). At {OLD}, @ was compose and * was dot (both deprecated).",
    ["releasenotes/notes/0.19/remove-deprecated-ops-2fbd27abaee98c68.yaml", "commit b74089e26"],
    None, "environment", None,
    "Not locatable by name (operator syntax). Review every @ and * applied to quantum_info operators.",
    flag=True,
    require="NOT LOCATABLE (operator syntax). The 0.19 note says these operators 'are no longer supported', but the 0.21 source keeps @ as dot and * as scalar "
            "multiplication, so the old code does not fail; it changes meaning. Stage 2 must review @ and * on Operator/Pauli/Clifford by hand.",
))

# ---- Pulse ----
BCS.append(bc(
    f"qiskit.pulse.reschedule module removed (pulse/reschedule.py at {OLD}; absent at {NEW}).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "alias_removal", "reference", whole(["qiskit.pulse.reschedule"]),
    "from qiskit.pulse.reschedule import ... -> from qiskit.pulse.transforms import ... (the 0.19 note: use qiskit.pulse.transforms).",
))
BCS.append(bc(
    f"qiskit.pulse.interfaces module and the ScheduleComponent class removed (pulse/interfaces.py at {OLD}; absent at {NEW}).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "class_removal", "reference", whole(["qiskit.pulse.interfaces", "qiskit.pulse.interfaces.ScheduleComponent"]),
    "No replacement class (the 0.19 note: 'No alternative class will be provided').",
    flag=True,
    require="The 0.19 note says no alternative class will be provided. Code that typed against ScheduleComponent must be adapted per use.",
))
BCS.append(bc(
    f"Schedule._children (a deprecated protected property at {OLD}, pulse/schedule.py L235-236) is gone at {NEW}; the public Schedule.children "
    f"property replaces it (pulse/schedule.py L243 at {NEW}).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "field_removal", "read", members(SCHED, ["_children"], uncertain=("_children",)),
    "sched._children -> sched.children (the 0.19 note: public attribute Schedule.children).",
))
BCS.append(bc(
    f"Schedule.flatten() and Instruction.flatten() removed (defined at {OLD}: pulse/schedule.py L453, pulse/instructions/instruction.py L174; absent at {NEW}). "
    f"The standalone function qiskit.pulse.transforms.canonicalization.flatten remains at {NEW} (canonicalization.py L115).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "method_removal", "reference",
    members(SCHED + ["qiskit.pulse.instructions.Instruction", "qiskit.pulse.instructions.instruction.Instruction"], ["flatten"]),
    "sched.flatten() -> flatten(sched) with `from qiskit.pulse.transforms.canonicalization import flatten` (the 0.19 note).",
))
BCS.append(bc(
    f"ScheduleBlock properties timeslots, start_time, stop_time removed. At {OLD} they are defined on ScheduleBlock (pulse/schedule.py L1034, L1047, L1054; "
    f"class at L843). At {NEW} they exist only on Schedule (L218, L228, L233).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "field_removal", "read",
    members(SCHEDBLOCK, ["timeslots", "start_time", "stop_time"], uncertain=("timeslots",)),
    "block.start_time -> block_to_schedule(block).start_time, with `from qiskit.pulse.transforms.canonicalization import block_to_schedule` "
    "(defined at canonicalization.py L28 at 0.21; the 0.19 note: the attributes are available once the block is a Schedule).",
))
BCS.append(bc(
    f"ScheduleBlock methods ch_start_time, ch_stop_time, shift, insert removed. At {OLD} defined on ScheduleBlock (pulse/schedule.py L1094, L1104, L1113, L1136); "
    f"at {NEW} only on Schedule (L281, L294, L321, L369).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "method_removal", "reference",
    members(SCHEDBLOCK, ["ch_start_time", "ch_stop_time", "shift", "insert"], uncertain=("ch_start_time", "ch_stop_time")),
    "block.shift(t) / block.insert(...) -> block_to_schedule(block) and call the same method on the returned Schedule (the 0.19 note).",
))
BCS.append(bc(
    f"Alignment transforms removed from qiskit.pulse.transforms: align_equispaced, align_func, align_left, align_right, align_sequential "
    f"(defined at {OLD} in pulse/transforms/alignments.py and exported from pulse/transforms/__init__.py; only align_measures is left at {NEW}).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "method_removal", "reference",
    members(["qiskit.pulse.transforms", "qiskit.pulse.transforms.alignments"],
            ["align_equispaced", "align_func", "align_left", "align_right", "align_sequential"]),
    "The 0.19 note: these transforms are integrated into the AlignmentKind context of the schedule block (pulse/transforms/alignments.py L25 at 0.21). "
    "The one-to-one mapping for each align_* call was not verified in the source.",
    flag=True,
    require="The note gives only the general pointer to AlignmentKind. The one-to-one mapping for each align_* call was not verified in the source.",
))
BCS.append(bc(
    f"pulse.builder.call_schedule() and call_circuit() removed (defined at {OLD} in pulse/builder.py L1648, L1680; absent at {NEW}).",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "method_removal", "reference", whole(["qiskit.pulse.builder.call_schedule", "qiskit.pulse.builder.call_circuit"]),
    "builder.call_schedule(s) / builder.call_circuit(c) -> builder.call(s) / builder.call(c) (the 0.19 note; builder.call exists at 0.21).",
))
BCS.append(bc(
    f"assign() removed from Channel and its subclasses, and from ParametricPulse ({OLD}: pulse/channels.py L116 and parametric_pulses.py L90; none at {NEW}). "
    "Subclasses: AcquireChannel, SnapshotChannel, MemorySlot, RegisterSlot (channels.py L192-214); Gaussian, GaussianSquare, Drag, Constant.",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "method_removal", "reference",
    members(["qiskit.pulse.channels.Channel"] + [f"qiskit.pulse.channels.{c}" for c in CHANNELS]
            + ["qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses.ParametricPulse"]
            + PARAM_PULSES, ["assign"]),
    "Assign at the program level: sched.assign_parameters(value_dict={param: value}) (Schedule.assign_parameters(value_dict, inplace=True), "
    "pulse/schedule.py L712 at 0.21), rather than on the operand (the 0.19 note).",
    flag=True,
    require="The 0.19 note states the program-level pattern; which schedule to assign on is client-specific, and no per-call mapping was verified.",
))
BCS.append(bc(
    f"assign_parameters() removed from pulse library objects: Pulse base (pulse/library/pulse.py L71 at {OLD}), ParametricPulse (parametric_pulses.py L99), "
    f"Waveform (waveform.py L119); none under pulse/library at {NEW}. The 0.19 note lists ParametricPulse.assign_parameters; "
    "Pulse and Waveform are the same change found in source.",
    ["releasenotes/notes/0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809"],
    "method_removal", "reference",
    members(["qiskit.pulse.library.Pulse", "qiskit.pulse.library.pulse.Pulse", "qiskit.pulse.library.Waveform",
             "qiskit.pulse.library.waveform.Waveform", "qiskit.pulse.library.ParametricPulse",
             "qiskit.pulse.library.parametric_pulses.ParametricPulse"] + PARAM_PULSES, ["assign_parameters"]),
    "pulse.assign_parameters(value_dict) -> schedule.assign_parameters(value_dict=...) at the program level (Schedule.assign_parameters, pulse/schedule.py L712 at 0.21).",
    flag=True,
    require="The migration target is the program-level Schedule.assign_parameters; the per-object mapping depends on how the client used the pulse.",
))

# ---- Algorithms: ABC subclass requirements ----
BCS.append(bc(
    f"VariationalAlgorithm became an ABC at {NEW}: the initial_point getter and setter are abstract (algorithms/variational_algorithm.py L40-47). "
    f"At {OLD} it was a plain class.",
    ["releasenotes/notes/0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml", "commit bee5e7f62"],
    None, "subclass", whole(VARALG),
    "Subclasses must define an initial_point property with getter and setter (the 0.20 note).",
))
BCS.append(bc(
    f"AmplitudeEstimator became an ABC at {NEW} with abstract estimate() (algorithms/amplitude_estimators/amplitude_estimator.py L23-27). "
    f"At {OLD} it was a plain class with @abstractmethod that was not enforced.",
    ["releasenotes/notes/0.20/fix-algorithms-7f1b969e5b2447f9.yaml"],
    None, "subclass",
    whole(["qiskit.algorithms.AmplitudeEstimator", "qiskit.algorithms.amplitude_estimators.AmplitudeEstimator",
           "qiskit.algorithms.amplitude_estimators.amplitude_estimator.AmplitudeEstimator"]),
    "Subclasses must implement estimate(estimation_problem) (the 0.20 note).",
))

# ---- Providers ----
BCS.append(bc(
    f"qiskit.providers.BaseBackend, BaseJob and BaseProvider removed (exported from qiskit.providers at {OLD}; absent at {NEW}; the legacy providers interface).",
    ["releasenotes/notes/0.21/remove-basebackend-7beac0abd17144fe.yaml", "commit ad4283eef"],
    "class_removal", "reference",
    whole(["qiskit.providers.BaseBackend", "qiskit.providers.basebackend.BaseBackend", "qiskit.providers.BaseJob",
           "qiskit.providers.basejob.BaseJob", "qiskit.providers.BaseProvider", "qiskit.providers.baseprovider.BaseProvider"]),
    "class MyBackend(BaseBackend) -> class MyBackend(BackendV1) (the 0.21 note: versioned interface; BackendV1, JobV1 and ProviderV1 exist at 0.21).",
    flag=True,
    require="The 0.21 note names BackendV1/JobV1/ProviderV1; their method sets differ from BaseBackend/BaseJob/BaseProvider and were not compared here.",
))

# ---- Extensions ----
BCS.append(bc(
    f"SingleQubitUnitary and squ() lost the deprecated u keyword ({OLD}: quantum_initializer/squ.py L47 `__init__(..., u=None)` and L169 `squ(..., *, u=None)`; "
    f"{NEW}: squ.py L44 and L161 have no u).",
    ["releasenotes/notes/0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml", "releasenotes/notes/0.19/squ-gate-name-785b7896300a92ef.yaml"],
    "optional_param_removal", "call",
    members(SQU, ["__init__"]) + members(["qiskit.circuit.QuantumCircuit"], ["squ"]),
    "SingleQubitUnitary(u=m) / qc.squ(u=m, ...) -> pass the matrix as unitary_matrix (positional or keyword), per the 0.19 note.",
))
BCS.append(bc(
    f"SingleQubitUnitary.name changed from 'unitary' to 'squ' ({OLD}: squ.py L62 super().__init__(\"unitary\", ...); {NEW}: squ.py L59 \"squ\").",
    ["releasenotes/notes/0.19/squ-gate-name-785b7896300a92ef.yaml"],
    None, "read", members(SQU, ["name"]),
    "gate.name == \"unitary\" (for a SingleQubitUnitary) -> gate.name == \"squ\" (the 0.19 note; UnitaryGate keeps \"unitary\").",
))

# ---- Transpiler ----
BCS.append(bc(
    f"transpile() lost the pass_manager keyword ({OLD}: compiler/transpiler.py transpile() signature, `pass_manager: Optional[PassManager] = None`; {NEW}: not in the signature). "
    "Removed by commit 0fc885b47.",
    ["releasenotes/notes/0.20/remove-deprecated-pass-manager-dc1dddbd7dcd866f.yaml", "commit 0fc885b47"],
    "optional_param_removal", "call", whole(TRANSPILE),
    "transpile(circuit, pass_manager=pm) -> pm.run(circuit) (the 0.20 note: use PassManager.run).",
))
BCS.append(bc(
    f"RZXCalibrationBuilder(backend) removed. The constructor took a required backend at {OLD} "
    f"(transpiler/passes/scheduling/calibration_creators.py L85) and takes instruction_schedule_map and qubit_channel_mapping at {NEW} "
    "(transpiler/passes/calibration/builders.py L92+). RZXCalibrationBuilderNoEcho inherits the constructor.",
    ["releasenotes/notes/0.21/remove-basebackend-7beac0abd17144fe.yaml",
     "releasenotes/notes/0.19/deprecate-backend-rzx-cal-build-8eda1526725d7e7d.yaml"],
    "required_param_removal", "call",
    members(["qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.scheduling.RZXCalibrationBuilder",
             "qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilder",
             "qiskit.transpiler.passes.calibration.RZXCalibrationBuilder",
             "qiskit.transpiler.passes.calibration.builders.RZXCalibrationBuilder",
             "qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho",
             "qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilderNoEcho",
             "qiskit.transpiler.passes.calibration.builders.RZXCalibrationBuilderNoEcho"], ["__init__"]),
    "RZXCalibrationBuilder(backend) -> RZXCalibrationBuilder(instruction_schedule_map=backend.defaults().instruction_schedule_map, "
    "qubit_channel_mapping=backend.configuration().qubit_channel_mapping) for a BackendV1 (the 0.21 note's example).",
))
BCS.append(bc(
    f"BIPMapping default objective changed from 'depth' to 'balanced' ({OLD}: transpiler/passes/routing/bip_mapping.py L74 objective=\"depth\"; "
    f"{NEW}: L69 objective=\"balanced\").",
    ["releasenotes/notes/0.19/add-gate-error-objective-00a96f75055d1526.yaml"],
    "default_value_change", "call", members(BIPMAP, ["__init__"]),
    "BIPMapping(cmap) -> BIPMapping(cmap, objective=\"depth\") to keep the old objective.",
    filters={"omits": [{"name": "objective", "position": 1}]},
))
BCS.append(bc(
    f"BIPMapping.__init__ gained qubit_subset ahead of objective. At {NEW}: (coupling_map, qubit_subset=None, objective=\"balanced\", backend_prop=None, ...); "
    f"at {OLD}: (coupling_map, objective=\"depth\", backend_prop=None, ...). Positional callers shift.",
    ["releasenotes/notes/0.19/add-qubit-subset-to-bip-mapper-e1c6234d04484d58.yaml"],
    "param_reordering", "call", members(BIPMAP, ["__init__"]),
    "Pass objective and backend_prop by keyword: BIPMapping(cmap, 'depth', bp) -> BIPMapping(cmap, objective='depth', backend_prop=bp).",
))
BCS.append(bc(
    "transpile(optimization_level=3) uses SabreSwap (routing) and SabreLayout (layout) instead of StochasticSwap and DenseLayout (0.19). "
    "The output for the same inputs changes.",
    ["releasenotes/notes/0.19/sabre-opt-lvl3-default-550924470d683112.yaml"],
    None, "call", whole(TRANSPILE),
    "transpile(qc, optimization_level=3, routing_method=\"stochastic\", layout_method=\"dense\") keeps the old passes (the 0.19 note).",
))
BCS.append(bc(
    "Preset pass managers no longer run TimeUnitConversion unconditionally (0.19): it runs only with scheduling_method set, or with a Delay and instruction_durations.",
    ["releasenotes/notes/0.19/add-contains_instruction-pass-dcad5f1978ee1e24.yaml"],
    None, "call", whole(TRANSPILE),
    "No code migration is documented. Pass scheduling_method (or instruction_durations) where the unit conversion is needed.",
    flag=True,
    require="The note gives no migration. Whether the client depends on TimeUnitConversion output for circuits without Delay instructions needs review.",
))
BCS.append(bc(
    "Preset pass managers for optimization levels 1-3 run VF2Layout before the layout pass (0.20). At levels 2 and 3 the trivial layout is no longer the default first try.",
    ["releasenotes/notes/0.20/vf2layout-preset-passmanager-db46513a24e79aa9.yaml"],
    None, "call", whole(TRANSPILE),
    "transpile(qc, optimization_level=2 or 3, layout_method=\"trivial\") keeps the trivial layout (the 0.20 note).",
))
BCS.append(bc(
    "StochasticSwap was rewritten (0.20): with the same seed_transpiler the swap mapping may differ from 0.19 at levels 0-2.",
    ["releasenotes/notes/0.20/multithreaded-stochastic-swap-6c2f13d7bd566284.yaml"],
    None, "call", whole(TRANSPILE),
    "No migration is documented; tests that compare swap mappings for a fixed seed must be re-baselined.",
    flag=True,
    require="The note states the output may differ but gives no way to restore the old mapping.",
))

# ---- Execution, results, random ----
BCS.append(bc(
    "execute() on a BackendV1 takes the default shots, max_credits, meas_level, meas_return and memory_slot_size from the backend options, not the old fixed "
    "defaults (0.19). Example from the note: set_options(shots=4096) runs 4096 shots, not 1024.",
    ["releasenotes/notes/0.19/execute-fix-108e835dc4f4593d.yaml"],
    None, "call", whole(["qiskit.execute", "qiskit.execute_function.execute"]),
    "Pass shots (and the other options) explicitly, or set them on the backend with backend.set_options(...) (the 0.19 note's example).",
))
BCS.append(bc(
    f"marginal_counts() on a Result now marginalises the memory field by default (0.20; result/utils.py L40 marginalize_memory=True at {NEW}).",
    ["releasenotes/notes/0.20/marginal_counts_act_on_memory-0a9b58d0b95046dd.yaml"],
    None, "call", whole(["qiskit.result.marginal_counts", "qiskit.result.utils.marginal_counts"]),
    "marginal_counts(result, indices) -> marginal_counts(result, indices, marginalize_memory=None) to keep the old behaviour (the 0.20 note).",
))
BCS.append(bc(
    "random_circuit() output for a fixed seed changed (0.19: the RNG use was adjusted for runtime scaling).",
    ["releasenotes/notes/0.19/random-shift-38532a7321cd8313.yaml"],
    None, "call", whole(["qiskit.circuit.random.random_circuit", "qiskit.circuit.random.utils.random_circuit"]),
    "Store the circuit with qpy dump at the old version and load it with load, instead of regenerating it (the 0.19 note).",
))

# ---- Environment / packaging (recorded, not locatable) ----
BCS.append(bc(
    "QPY output format version is now 5 (0.21). Readers that predate 0.21 cannot load it. This is not a code change in the client.",
    ["releasenotes/notes/0.21/fix-qpy-controlled-gates-e653cbeee067f90b.yaml",
     "releasenotes/notes/0.21/upgrade-qpy-schedule-f28f6a48a3abb4de.yaml"],
    None, "environment", None, "Not locatable. Keep QPY files readable by the consumers in use.",
    flag=True,
    require="NOT LOCATABLE. Readers older than 0.21 cannot load QPY version 5 output; the client must check the consumers of its QPY files.",
))
BCS.append(bc(
    "QISKIT_PARALLEL default: when the variable is unset, the default comes from get_platform_parallel_default() (tools/parallel.py L61-80 at 0.21): "
    "True on Linux, False on Windows and on macOS for Python >= 3.8. The 0.20 note says the Linux default became True; the 0.18.3 default was not read.",
    ["releasenotes/notes/0.20/bump-symengine-8ca362f5b9fef199.yaml", "qiskit/tools/parallel.py @0.21.0"],
    None, "environment", None,
    "Not locatable (environment default). Set QISKIT_PARALLEL=FALSE, or set parallel=False in the user config, to restore the old default (the 0.20 note).",
))
BCS.append(bc(
    "Python 3.6 is no longer supported; the minimum is Python 3.7 (setup.py python_requires >=3.7 at 0.21; >=3.6 at 0.18.3).",
    ["releasenotes/notes/0.20/drop-python3.6-support-45ecc9e1832934cd.yaml", "setup.py @0.21.0 L81, @0.18.3 L126"],
    None, "environment", None, "Run the client on Python 3.7 or later.",
))
BCS.append(bc(
    "Core dependency floors and set changed in requirements.txt (0.18.3 -> 0.21): retworkx>=0.9.0 -> >=0.11.0; symengine>0.7 -> >=0.9; "
    "stevedore>=3.0.0 added; shared-memory38 added for python<3.8; jsonschema, fastjsonschema and python-constraint removed from the core requirements.",
    ["releasenotes/notes/0.19/bump-retworkx-0.10.1-1fcf4fc746bd754a.yaml",
     "releasenotes/notes/0.20/bump-retworkx-0.11.0-97db170ae39cacf8.yaml",
     "releasenotes/notes/0.19/symengine-bump-20dedd5204870e7a.yaml",
     "releasenotes/notes/0.20/bump-symengine-8ca362f5b9fef199.yaml",
     "releasenotes/notes/0.19/unitary-synthesis-plugin-a5ec21a1906149fa.yaml",
     "releasenotes/notes/0.21/shared-memory-dependency-1e32e1c55902216f.yaml",
     "requirements.txt @0.18.3 and @0.21.0"],
    None, "environment", None,
    "Install the new floors. Clients that relied on qiskit to install jsonschema or fastjsonschema must declare them themselves.",
))
BCS.append(bc(
    "Minimum Matplotlib raised from 2.1 to 3.3 (0.19). setup.py at 0.21: matplotlib>=3.3; at 0.18.3: matplotlib>=2.1.",
    ["releasenotes/notes/0.19/mpl-bump-33a1240266e66508.yaml", "setup.py @0.18.3 L82, @0.21.0 L37"],
    None, "environment", None,
    "Install matplotlib>=3.3 when using the 'mpl' drawers or plot_bloch_vector.",
))
BCS.append(bc(
    "The csp-layout extra: python-constraint moved out of the core requirements (0.21). setup.py at 0.21 names the extra 'csp-layout-pass', not 'csp-layout' as the 0.21 note says.",
    ["releasenotes/notes/0.21/constraint-optional-b6a2b2ee21211ccd.yaml",
     "releasenotes/notes/0.20/csp-layout-extra-b62a5e53f136534a.yaml", "setup.py @0.21.0 L49, L86"],
    None, "environment", None,
    "Clients that use CSPLayout must install python-constraint, or install qiskit-terra with the csp extra.",
    flag=True,
    require="The 0.21 note says pip install \"qiskit-terra[csp-layout]\", but setup.py at 0.21 defines 'csp-layout-pass'. Confirm the extra name before writing install instructions.",
))
BCS.append(bc(
    "Rust toolchain for source builds: MSRV 1.56.1 (0.21 note; CONTRIBUTING.md and azure-pipelines.yml at 0.21). Cython is no longer a build dependency (0.20).",
    ["releasenotes/notes/0.21/msrv-0b626e1cfb415abf.yaml", "releasenotes/notes/0.20/rust-pauli-expval-f2aa06c5bab85768.yaml",
     "CONTRIBUTING.md @0.21.0 L245"],
    None, "environment", None,
    "Build from source only with rustc >= 1.56.1. Installing from wheels is unaffected.",
))

for i, b in enumerate(BCS):
    b["Id"] = i
ordered = [{k: b[k] for k in ["Id", "Reference", "BC_description", "bc_type", "Changed_object",
                              "Adaptation_method", "RequireInfoFlag", "RequireInfo"]} for b in BCS]
for b in ordered:
    kind = b["Changed_object"]["type"]
    if kind in ("reference", "call", "read", "import", "write", "subclass") and not b["Changed_object"].get("targets"):
        raise SystemExit(f"BC {b['Id']}: {kind} without targets")
    if b["RequireInfoFlag"] and not b["RequireInfo"]:
        raise SystemExit(f"BC {b['Id']}: flagged without RequireInfo")

doc = {"breaking_changes": ordered}
for name in ("bc_candidate_list.json", "bc_final_list.json"):
    with open(os.path.join(WORK, name), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
print(f"wrote {len(ordered)} breaking changes; flagged for RequireInfo: {sum(b['RequireInfoFlag'] for b in ordered)}")
