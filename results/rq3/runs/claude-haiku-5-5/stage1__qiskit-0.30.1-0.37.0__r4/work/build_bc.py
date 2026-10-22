# Builds bc_final_list.json for qiskit 0.30.1 -> 0.37.0 (terra tags 0.18.3 -> 0.21.0).
# Every BC cites the release note and/or source lines it was confirmed against.
import json, sys

OLD, NEW = "0.18.3", "0.21.0"

def T(fqn, member=None, uncertain=False):
    if member is None:
        return {"fqn": fqn, "member": None}
    return {"fqn": fqn, "member": member, "uncertain": uncertain}

def BC(id_, refs, desc, bc_type, kind, targets=None, adapt="", flag=False, info="", filters=None):
    co = {"type": kind}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    return {
        "Id": id_,
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info,
    }

N019 = "releasenotes/notes/0.19/"
N020 = "releasenotes/notes/0.20/"
N021 = "releasenotes/notes/0.21/"
bcs = []

bcs.append(BC(0,
    [N019 + "deprecation-cleanup-3d3e203e2d6e6f31.yaml",
     f"source {OLD}:qiskit/dagcircuit/dagcircuit.py:633,653,1251,1265",
     f"source {NEW}:qiskit/dagcircuit/dagcircuit.py (no definitions)"],
    "Removed from DAGCircuit in 0.19 (deprecated since 0.13): extend_back(), compose_back(), "
    "twoQ_gates() and threeQ_or_more_gates(). Each is absent at 0.21.0.",
    "method_removal", "reference",
    [T("qiskit.dagcircuit.DAGCircuit", m) for m in
     ("extend_back", "compose_back", "twoQ_gates", "threeQ_or_more_gates")],
    "dag.extend_back(other) / dag.compose_back(other) -> dag.compose(other); "
    "dag.twoQ_gates() -> dag.two_qubit_ops(); dag.threeQ_or_more_gates() -> dag.multi_qubit_ops(). "
    "The 0.19 note names compose() as the replacement; two_qubit_ops and multi_qubit_ops exist at 0.21.0 "
    f"(dagcircuit.py:1408, 1416)."))

bcs.append(BC(1,
    [N019 + "deprecation-cleanup-3d3e203e2d6e6f31.yaml",
     f"source {OLD}:qiskit/dagcircuit/dagcircuit.py:662",
     f"source {NEW}:qiskit/dagcircuit/dagcircuit.py:744"],
    "DAGCircuit.compose() lost its edge_map argument (deprecated 0.14, removed 0.19). It now takes "
    "qubits= and clbits= lists instead. Because qubits and clbits move up one position, a positional call "
    "that passed qubits as its third argument now passes it as the second, and edge_map=None is no longer a "
    "positional slot.",
    "optional_param_removal", "call",
    [T("qiskit.dagcircuit.DAGCircuit", "compose", False)],
    "dag.compose(other, edge_map={a: b}) -> dag.compose(other, qubits=[...], clbits=[...]), where qubits/clbits "
    "list the bits of self that the bits of other map onto, in order (new docstring: 'qubits of self to compose "
    "onto'). Pass qubits and clbits by keyword."))

bcs.append(BC(2,
    [N019 + "deprecation-cleanup-3d3e203e2d6e6f31.yaml",
     f"source {OLD}:qiskit/dagcircuit/dagcircuit.py:412,456",
     f"source {NEW}:qiskit/dagcircuit/dagcircuit.py:540,576"],
    "The deprecated condition= keyword was removed from DAGCircuit.apply_operation_back() and "
    "apply_operation_front() (0.19). Both now take only (op, qargs, cargs).",
    "optional_param_removal", "call",
    [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", False),
     T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", False)],
    "Set the condition on the instruction before adding it: op.c_if(creg_or_clbit, value), then "
    "dag.apply_operation_back(op, qargs, cargs). Taken from the 0.19 note (Instruction.c_if)."))

bcs.append(BC(3,
    [N019 + "dag_node_to_op_in_out_node-af2cf9c3e7686285.yaml",
     N021 + "remove-dagnode-deprecations-30703a2156d52b8a.yaml",
     f"source {OLD}:qiskit/dagcircuit/dagnode.py:31-33",
     f"source {NEW}:qiskit/dagcircuit/dagnode.py:25,99-104,130,148",
     "commit d692bb74a 'Remove DAGNode deprecations (#7902)'"],
    "DAGNode lost the type, op, qargs, cargs and wire attributes and the matching constructor keywords "
    "(deprecated 0.19, removed 0.21). DAGNode.__init__ now takes only nid. op/qargs/cargs live on DAGOpNode, "
    "and wire on DAGInNode/DAGOutNode. The 0.18 constructor also accepted name=, which 0.21 does not.",
    "field_removal", "reference",
    [T("qiskit.dagcircuit.DAGNode", m) for m in ("type", "op", "wire", "qargs", "cargs")]
    + [T("qiskit.dagcircuit.DAGNode", "__init__", False)],
    "Construct DAGOpNode(op, qargs, cargs) for operation nodes and DAGInNode/DAGOutNode(wire=...) for wire "
    "nodes. The 0.21 source has no 'type' attribute: test isinstance(node, DAGOpNode) instead.",
    True,
    "The replacement for DAGNode.type is inferred from the class hierarchy, not stated in the release note. "
    "Confirm per call site."))

pauli_removed = ["sgn_prod", "to_spmatrix", "kron", "update_z", "update_x", "insert_paulis",
                 "append_paulis", "delete_qubits", "pauli_single", "random"]
bcs.append(BC(4,
    [N021 + "remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml",
     f"source {OLD}:qiskit/quantum_info/operators/symplectic/pauli.py:749,773,792,817,854,891,946,964,989,1014",
     f"source {NEW}:qiskit/quantum_info/operators/symplectic/pauli.py (absent)",
     "commit 8455c9f45 'Remove deprecated classes and methods in quantum_info (#8070)'"],
    "Ten deprecated Pauli methods (deprecated 0.17) were removed in 0.21: sgn_prod, to_spmatrix, kron, "
    "update_z, update_x, insert_paulis, append_paulis, delete_qubits, pauli_single and random.",
    "method_removal", "reference",
    [T("qiskit.quantum_info.Pauli", m) for m in pauli_removed],
    "sgn_prod -> Pauli.compose() or Pauli.dot(); to_spmatrix -> to_matrix(sparse=True); kron -> expand() "
    "(returns a new object, does not mutate); update_z/update_x -> set the z/x attribute directly; "
    "insert_paulis -> insert(); append_paulis -> expand(); delete_qubits -> delete(); pauli_single -> build "
    "the label and pass it to Pauli(label); random -> qiskit.quantum_info.random_pauli (exported at 0.21.0). "
    "Replacements are from the 0.21 release note; random_pauli is exported at quantum_info/__init__.py:147."))

bcs.append(BC(5,
    [N021 + "remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml",
     f"source {OLD}:qiskit/quantum_info/operators/pauli.py:24 (deprecated text: 'Use pauli_basis')",
     f"source {OLD}:qiskit/quantum_info/__init__.py:125, qiskit/quantum_info/operators/__init__.py:21",
     f"source {NEW}:qiskit/quantum_info (absent)"],
    "pauli_group() (deprecated 0.17) was removed in 0.21 and is no longer exported from qiskit.quantum_info.",
    "method_removal", "reference",
    [T("qiskit.quantum_info.pauli_group"), T("qiskit.quantum_info.operators.pauli_group")],
    "The 0.18.3 deprecation text names qiskit.quantum_info.pauli_basis for 'equivalent functionality'. "
    "pauli_group's phases are dropped in pauli_basis. pauli_basis returns a PauliTable unless "
    "pauli_list=True (0.19 note).",
    True,
    "pauli_basis is a stated replacement but not a drop-in: the return type differs and phases are not "
    "carried over. Check each call site. The 0.21 source does not confirm the pauli_list default."))

bcs.append(BC(6,
    [N020 + "remove_probability_distributions-d30bd77f0f2b9570.yaml",
     f"source {OLD}:qiskit/circuit/library/__init__.py:405 (exports UniformDistribution, NormalDistribution, LogNormalDistribution)",
     f"source {OLD}:qiskit/circuit/library/probability_distributions/ (deleted at {NEW})",
     "commit 9c89b074f 'Remove probability_distributions module (#7562)'"],
    "The probability_distributions module and its classes UniformDistribution, NormalDistribution and "
    "LogNormalDistribution were removed from qiskit.circuit.library in 0.20 (deprecated 0.17).",
    "class_removal", "reference",
    [T("qiskit.circuit.library.UniformDistribution"), T("qiskit.circuit.library.NormalDistribution"),
     T("qiskit.circuit.library.LogNormalDistribution"),
     T("qiskit.circuit.library.probability_distributions")],
    "Use qiskit_finance.circuit.library.probability_distributions (the 0.20 note names qiskit-finance as the "
    "new home)."))

bcs.append(BC(7,
    [N020 + "cleanup-deprecated-circuitmeth-89edb244f572b754.yaml",
     f"source {OLD}:qiskit/circuit/library/standard_gates/ms.py:33-42 (deprecation text)",
     f"source {OLD}:qiskit/circuit/library/standard_gates/__init__.py:75",
     f"source {NEW}:qiskit/circuit/library/generalized_gates/__init__.py:18 (exports MSGate)",
     f"source {NEW}: qiskit/circuit/library/standard_gates/ms.py (deleted)"],
    "The deprecated module qiskit.circuit.library.standard_gates.ms was removed, along with the MSGate name it "
    "exported from standard_gates. The top-level qiskit.circuit.library.MSGate name still exists at 0.21 but "
    "binds the generalized_gates class.",
    "alias_removal", "reference",
    [T("qiskit.circuit.library.standard_gates.ms"),
     T("qiskit.circuit.library.standard_gates.MSGate")],
    "from qiskit.circuit.library.standard_gates import MSGate -> from qiskit.circuit.library.generalized_gates "
    "import MSGate (the 0.18.3 deprecation text names this import). Both classes take (num_qubits, theta, label=None).",
    False, ""))

bcs.append(BC(8,
    [N021 + "remove-basebackend-7beac0abd17144fe.yaml",
     f"source {OLD}:qiskit/providers/__init__.py:555-557",
     f"source {OLD}:qiskit/providers/basebackend.py:26, basejob.py:29, baseprovider.py:21",
     f"source {NEW}: those three modules deleted",
     "commit ad4283eef 'Remove legacy providers interface (#7886)'"],
    "The legacy provider interface was removed in 0.21 (deprecated 0.18): BaseBackend, BaseJob and BaseProvider, "
    "and the modules qiskit.providers.basebackend, basejob and baseprovider, are gone.",
    "class_removal", "reference",
    [T("qiskit.providers.BaseBackend"), T("qiskit.providers.BaseJob"), T("qiskit.providers.BaseProvider"),
     T("qiskit.providers.basebackend"), T("qiskit.providers.basejob"), T("qiskit.providers.baseprovider")],
    "Use the versioned interfaces named in the 0.21 note: BaseJob -> JobV1; BaseProvider -> ProviderV1; "
    "BaseBackend -> BackendV1 (legacy) or BackendV2 (latest).",
    True,
    "The note names BackendV2 as the latest interface but does not say which of BackendV1 or BackendV2 replaces "
    "BaseBackend, so the choice depends on how the client uses the backend. JobV1 and ProviderV1 are "
    "named explicitly."))

bcs.append(BC(9,
    [N021 + "remove-basebackend-7beac0abd17144fe.yaml",
     f"source {OLD}:qiskit/transpiler/passes/scheduling/calibration_creators.py:72,85 (backend required)",
     f"source {NEW}:qiskit/transpiler/passes/calibration/builders.py:92,105"],
    "RZXCalibrationBuilder (and RZXCalibrationBuilderNoEcho) lost the required backend argument (removed 0.21, "
    "deprecated 0.19). Its constructor now takes instruction_schedule_map= and qubit_channel_mapping=, both with "
    "defaults. A positional backend argument is now silently bound to instruction_schedule_map.",
    "required_param_removal", "call",
    [T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__", False),
     T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho", "__init__", False)],
    "cal_pass = RZXCalibrationBuilder(backend) -> inst_map = backend.defaults().instruction_schedule_map; "
    "channel_map = backend.configuration().qubit_channel_mapping; "
    "cal_pass = RZXCalibrationBuilder(instruction_schedule_map=inst_map, qubit_channel_mapping=channel_map). "
    "The 0.21 note gives this example for BackendV1 and BackendV2."))

bcs.append(BC(10,
    [N020 + "remove-deprecated-pass-manager-dc1dddbd7dcd866f.yaml",
     f"source {OLD}:qiskit/compiler/transpiler.py:64",
     f"source {NEW}:qiskit/compiler/transpiler.py:60-83 (no pass_manager parameter)",
     "commit 0fc885b47 'Remove deprecated pass_manager arg to transpile() (#7679)'"],
    "transpile() lost the pass_manager= argument (deprecated 0.13, removed 0.20).",
    "optional_param_removal", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile")],
    "transpile(qc, backend, pass_manager=pm) -> pm.run(qc). The 0.20 note gives PassManager.run as the "
    "preferred route. Filter omitted: a positional pass_manager is not expressible as a keyword filter."))

bcs.append(BC(11,
    [f"source {OLD}:qiskit/compiler/transpiler.py:47-67",
     f"source {NEW}:qiskit/compiler/transpiler.py:60-64 (inst_map inserted after basis_gates)",
     "commit 40deaf108 'Add pulse gate pass (#6759)' (first adds inst_map to transpile)"],
    "transpile() gained an inst_map parameter placed between basis_gates and coupling_map. Every later parameter "
    "that existed at 0.18.3 moved one position. A positional call that passed coupling_map or later "
    "arguments now binds them to the wrong parameter, with no error. This is a silent break for positional "
    "callers. The release notes do not mention it; it was found in the source.",
    "param_reordering", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile")],
    "Pass every argument after basis_gates by keyword (coupling_map=, initial_layout=, optimization_level=, ...)."))

bcs.append(BC(12,
    [N020 + "cleanup-deprecated-circuitmeth-89edb244f572b754.yaml",
     f"source {OLD}:qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py:162-186 (reverse, deprecated)",
     f"source {NEW}:qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py:161-167 (no reverse)"],
    "PolynomialPauliRotations lost its reverse= argument (deprecated in 0.18.3, removed 0.20). name moved "
    "from positional index 4 to 3.",
    "optional_param_removal", "call",
    [T("qiskit.circuit.library.PolynomialPauliRotations", "__init__", False)],
    "PolynomialPauliRotations(..., reverse=True) -> build the circuit normally and apply "
    "circuit.reverse_bits() (0.20 note).",
    False, ""))

bcs.append(BC(13,
    [N020 + "cleanup-deprecated-circuitmeth-89edb244f572b754.yaml",
     f"source {OLD}:qiskit/circuit/instruction.py:314",
     f"source {NEW}:qiskit/circuit/instruction.py (absent)"],
    "Instruction.mirror() (deprecated 0.15) was removed in 0.20.",
    "method_removal", "reference",
    [T("qiskit.circuit.Instruction", "mirror", True)],
    "instruction.mirror() -> instruction.reverse_ops() (0.20 note)."))

bcs.append(BC(14,
    [N020 + "cleanup-deprecated-circuitmeth-89edb244f572b754.yaml",
     f"source {OLD}:qiskit/circuit/library/arithmetic/piecewise_linear_pauli_rotations.py:78",
     f"source {OLD}:qiskit/circuit/library/arithmetic/weighted_adder.py:207",
     f"source {NEW}: num_ancilla_qubits absent from both files"],
    "The num_ancilla_qubits property of PiecewiseLinearPauliRotations and WeightedAdder (deprecated 0.16) was "
    "removed in 0.20.",
    "method_removal", "reference",
    [T("qiskit.circuit.library.PiecewiseLinearPauliRotations", "num_ancilla_qubits", False),
     T("qiskit.circuit.library.WeightedAdder", "num_ancilla_qubits", False)],
    "The 0.20 note names the num_ancillas member as the replacement. No num_ancillas definition was found in "
    "these two files at 0.21.0.",
    True,
    "The 0.20 note names num_ancillas as the replacement, but no such definition was found in weighted_adder.py "
    "or piecewise_linear_pauli_rotations.py at 0.21.0. Do not adapt until the replacement is confirmed."))

bcs.append(BC(15,
    [N019 + "add-gate-error-objective-00a96f75055d1526.yaml",
     f"source {OLD}:qiskit/transpiler/passes/routing/bip_mapping.py:71-79 (objective='depth' at index 1)",
     f"source {NEW}:qiskit/transpiler/passes/routing/bip_mapping.py:65-69 (objective='balanced'; qubit_subset inserted at index 1)"],
    "BIPMapping's default objective changed from 'depth' to 'balanced' (0.19). Calls that do not pass objective "
    "are affected. In 0.21 a new qubit_subset parameter sits at position 1, so a positional objective argument "
    "moved too.",
    "default_value_change", "call",
    [T("qiskit.transpiler.passes.BIPMapping", "__init__", False)],
    "Pass objective='depth' to keep the 0.18 routing behaviour, or accept 'balanced'. Pass objective by keyword.",
    False, "",
    {"omits": [{"name": "objective", "position": 1}]}))

bcs.append(BC(16,
    [N019 + "add-getters-and-setters-for-vqe-edc753591b368980.yaml",
     f"source {OLD}:qiskit/algorithms/minimum_eigen_solvers/vqe.py:89-101 (sort_parameters_by_name at 100)",
     f"source {NEW}:qiskit/algorithms/minimum_eigen_solvers/vqe.py:123-134 (absent)"],
    "VQE.__init__ lost sort_parameters_by_name (deprecated 0.18, removed 0.19). Its parameters are no longer sorted "
    "by name.",
    "optional_param_removal", "call",
    [T("qiskit.algorithms.VQE", "__init__", False),
     T("qiskit.algorithms.minimum_eigen_solvers.VQE", "__init__", False)],
    "Remove the sort_parameters_by_name= argument. The 0.19 note says no replacement is provided."))

bcs.append(BC(17,
    [N020 + "remove-deprecated-algo-methods-eb101adf17a2b920.yaml",
     f"source {OLD}:qiskit/algorithms/minimum_eigen_solvers/vqe.py:596 get_optimal_cost, 611 get_optimal_circuit, "
     "627 get_optimal_vector, 655 optimal_params (deprecated 0.18.0)",
     f"source {NEW}:qiskit/algorithms/minimum_eigen_solvers/vqe.py (absent)"],
    "VQE.get_optimal_cost(), get_optimal_circuit(), get_optimal_vector() and the optimal_params property "
    "(deprecated 0.18.0) were removed in 0.20.",
    "method_removal", "reference",
    [T("qiskit.algorithms.VQE", m) for m in
     ("get_optimal_cost", "get_optimal_circuit", "get_optimal_vector", "optimal_params")],
    "The 0.18.3 bodies read from the result object: get_optimal_cost -> result.optimal_value; "
    "get_optimal_circuit -> ansatz.assign_parameters(result.optimal_parameters); optimal_params -> "
    "result.optimal_point. Use the VQEResult returned by compute_minimum_eigenvalue().",
    True,
    "get_optimal_vector called _get_eigenstate(optimal_parameters) at 0.18.3. The 0.21 equivalent is not confirmed "
    "(VQEResult.eigenstate was not traced), so no Before -> After is given for it."))

bcs.append(BC(18,
    [N020 + "remove-deprecated-algo-methods-eb101adf17a2b920.yaml",
     f"source {OLD}:qiskit/algorithms/phase_estimators/hamiltonian_phase_estimation_result.py:94 (most_likely_phase, deprecated 0.18.0)",
     f"source {NEW}:qiskit/algorithms/phase_estimators/hamiltonian_phase_estimation_result.py:87 (phase property)"],
    "HamiltonianPhaseEstimationResult.most_likely_phase() was removed in 0.20 (deprecated 0.18.0 and renamed to "
    "the phase property). The same-named method on PhaseEstimationResult is still present (deprecated) at 0.21.0 "
    "and is not included here.",
    "method_removal", "reference",
    [T("qiskit.algorithms.HamiltonianPhaseEstimationResult", "most_likely_phase", False)],
    "result.most_likely_phase -> result.phase (the 0.18.3 deprecation text names the phase attribute)."))

bcs.append(BC(19,
    [N020 + "remove-deprecated-algo-methods-eb101adf17a2b920.yaml",
     f"source {OLD}:qiskit/algorithms/variational_algorithm.py:47 (plain class)",
     f"source {NEW}:qiskit/algorithms/variational_algorithm.py:36-47 (ABC; abstract initial_point getter and setter)"],
    "VariationalAlgorithm is now an ABC. Any subclass must define both the initial_point getter and setter, or it "
    "cannot be instantiated (0.20).",
    None, "subclass",
    [T("qiskit.algorithms.VariationalAlgorithm")],
    "In each subclass define `@property def initial_point(self)` and `@initial_point.setter` (the abstract "
    "methods are at variational_algorithm.py:40-47)."))

va_removed = ["quantum_instance", "ansatz", "optimizer", "find_minimum", "get_prob_vector_for_params",
              "get_probabilities_for_counts", "cleanup_parameterized_circuits", "get_optimal_cost",
              "get_optimal_circuit", "get_optimal_vector", "optimal_params"]
bcs.append(BC(20,
    [N020 + "remove-deprecated-algo-methods-eb101adf17a2b920.yaml",
     f"source {OLD}:qiskit/algorithms/variational_algorithm.py:112-388 (deprecated 0.18.0: 'VariationalAlgorithm is reduced to an interface')",
     f"source {NEW}:qiskit/algorithms/variational_algorithm.py (only initial_point remains)"],
    "The base VariationalAlgorithm was reduced to an interface and the members deprecated in 0.18.0 were removed "
    "(0.20): quantum_instance, ansatz, optimizer, find_minimum, get_prob_vector_for_params, "
    "get_probabilities_for_counts, cleanup_parameterized_circuits and the get_optimal_* methods and optimal_params. "
    "VQE defines its own quantum_instance, ansatz and optimizer properties at 0.21.0 and is not affected by those.",
    "method_removal", "reference",
    [T("qiskit.algorithms.VariationalAlgorithm", m) for m in va_removed],
    "Use the concrete algorithm's own members (VQE.ansatz, VQE.optimizer, VQE.quantum_instance, "
    "compute_minimum_eigenvalue). No upstream migration is given for find_minimum or the cleanup/probability helpers.",
    True,
    "The sources give no replacement for find_minimum, get_prob_vector_for_params, get_probabilities_for_counts "
    "or cleanup_parameterized_circuits. Each subclass's fix depends on how it used them."))

opt_classes = ["Optimizer", "ADAM", "AQGD", "BOBYQA", "GradientDescent", "GSLS", "IMFIL", "P_BFGS",
               "SciPyOptimizer", "SNOBFIT", "CG", "COBYLA", "L_BFGS_B", "NELDER_MEAD", "NFT", "POWELL",
               "SLSQP", "TNC"]
bcs.append(BC(21,
    [N019 + "optimizer-minimize-5a5a1e9d67db441a.yaml (0.19 deprecation and replacement example)",
     N021 + "remove-deprecated-optimizer-methods-d580a07112ccaa2d.yaml",
     f"source {OLD}:qiskit/algorithms/optimizers/optimizer.py:170 (optimize), and subclasses listed below",
     f"source {NEW}:qiskit/algorithms/optimizers/optimizer.py:286 (minimize); spsa.py:656 keeps optimize",
     "commit cbb64ed26 'Remove deprecated optimize from Optimizer (#8123)'"],
    "Optimizer.optimize() was removed from the base class and from every optimizer in 0.21, replaced by "
    "minimize(). SPSA keeps optimize() (deprecated) and is not affected. Targets cover the base class and every "
    "concrete class defining or inheriting optimize() at 0.18.3 and exported at 0.21.0.",
    "method_removal", "reference",
    [T("qiskit.algorithms.optimizers." + c, "optimize", False) for c in opt_classes],
    "xopt, fopt, nfev = optimizer.optimize(num_vars, fun, grad, bounds, x0) -> "
    "result = optimizer.minimize(fun=fun, x0=x0, jac=grad, bounds=bounds); "
    "xopt, fopt, nfev = result.x, result.fun, result.nfev (0.19 deprecation notice; "
    "minimize signature confirmed at optimizer.py:286)."))

bcs.append(BC(22,
    [N020 + "fix-algorithms-7f1b969e5b2447f9.yaml",
     f"source {OLD}:qiskit/algorithms/amplitude_estimators/amplitude_estimator.py:23 (plain class)",
     f"source {NEW}:qiskit/algorithms/amplitude_estimators/amplitude_estimator.py:23-27 (ABC, abstract estimate)"],
    "AmplitudeEstimator inherits from ABC and declares estimate() abstract (0.20). A subclass that does not "
    "implement estimate() can no longer be instantiated.",
    None, "subclass",
    [T("qiskit.algorithms.AmplitudeEstimator")],
    "Implement estimate(self, estimation_problem) returning an AmplitudeEstimatorResult in every subclass."))

bcs.append(BC(23,
    [N019 + "remove-deprecated-pulse-code-57ec531224e45b5f.yaml",
     f"source {OLD}:qiskit/pulse/instructions/instruction.py:174 (Instruction.flatten)",
     f"source {OLD}:qiskit/pulse/schedule.py:453 (Schedule.flatten)",
     f"source {NEW}:qiskit/pulse/transforms/canonicalization.py:115 (standalone flatten)"],
    "The flatten() methods of pulse Instruction and Schedule were removed (0.19, deprecated 0.17). The function "
    "qiskit.pulse.transforms.canonicalization.flatten remains.",
    "method_removal", "reference",
    [T("qiskit.pulse.Schedule", "flatten", True), T("qiskit.pulse.Instruction", "flatten", True)],
    "sched.flatten() -> qiskit.pulse.transforms.canonicalization.flatten(sched) (0.19 note)."))

bcs.append(BC(24,
    [N019 + "remove-deprecated-pulse-code-57ec531224e45b5f.yaml",
     f"source {OLD}:qiskit/pulse/builder.py:1648 (call_schedule), :1680 (call_circuit)",
     f"source {NEW}:qiskit/pulse/builder.py:1894 (call)"],
    "pulse.builder.call_schedule() and call_circuit() were removed in 0.19 (deprecated 0.17); both are merged into "
    "pulse.builder.call().",
    "method_removal", "reference",
    [T("qiskit.pulse.builder.call_schedule"), T("qiskit.pulse.builder.call_circuit")],
    "call_schedule(s) / call_circuit(c) -> pulse.builder.call(s) / pulse.builder.call(c) (0.19 note)."))

align = ["align_left", "align_right", "align_sequential", "align_equispaced", "align_func"]
bcs.append(BC(25,
    [N019 + "remove-deprecated-pulse-code-57ec531224e45b5f.yaml",
     f"source {OLD}:qiskit/pulse/transforms/alignments.py:370,385,400,415,434",
     f"source {NEW}:qiskit/pulse/transforms/alignments.py:95-338 (AlignLeft, AlignRight, AlignSequential, AlignEquispaced, AlignFunc)",
     f"source {NEW}:qiskit/pulse/schedule.py:887 (ScheduleBlock alignment_context)"],
    "The Schedule-to-Schedule transforms qiskit.pulse.transforms.align_left/right/sequential/equispaced/func were "
    "removed in 0.19 (deprecated 0.17). They are replaced by AlignmentKind contexts on ScheduleBlock. The "
    "pulse.builder.align_* context managers are a different API and still exist.",
    "method_removal", "reference",
    [T("qiskit.pulse.transforms." + a) for a in align],
    "transform(schedule) -> build a ScheduleBlock with alignment_context=AlignLeft() (or AlignRight, "
    "AlignSequential, AlignEquispaced(duration), AlignFunc(duration, func)) and add the instructions to it.",
    True,
    "The transforms map a Schedule to a Schedule, while AlignmentKind applies to a ScheduleBlock. The conversion "
    "depends on the client code, so no single Before -> After is given."))

bcs.append(BC(26,
    [N019 + "remove-deprecated-pulse-code-57ec531224e45b5f.yaml",
     f"source {OLD}:qiskit/pulse/reschedule.py",
     f"source {NEW}: qiskit/pulse/reschedule.py (deleted)"],
    "The module qiskit.pulse.reschedule was removed in 0.19 (deprecated 0.14).",
    "alias_removal", "reference",
    [T("qiskit.pulse.reschedule")],
    "from qiskit.pulse.reschedule import ... -> from qiskit.pulse.transforms import ... (0.19 note)."))

bcs.append(BC(27,
    [N019 + "remove-deprecated-pulse-code-57ec531224e45b5f.yaml",
     f"source {OLD}:qiskit/pulse/interfaces.py:24 (ScheduleComponent)",
     f"source {NEW}: qiskit/pulse/interfaces.py (deleted)"],
    "qiskit.pulse.interfaces and its ScheduleComponent class were removed in 0.19 (deprecated 0.15). The 0.19 "
    "note says no alternative class is provided.",
    "class_removal", "reference",
    [T("qiskit.pulse.interfaces"), T("qiskit.pulse.interfaces.ScheduleComponent")],
    "No replacement class is provided upstream. Code that subclassed or isinstance-checked ScheduleComponent needs "
    "a different base (Schedule, ScheduleBlock or Instruction)."))

bcs.append(BC(28,
    [N019 + "remove-schemas-ca9f3f2e0f08bca8.yaml",
     f"source {OLD}:qiskit/validation/jsonschema/exceptions.py:18 (SchemaValidationError)",
     f"source {OLD}:qiskit/qobj/utils.py:45 (validate_qobj_against_schema)",
     f"source {OLD}:qiskit/qobj/__init__.py (export)",
     f"source {NEW}: qiskit/schemas and qiskit/validation (deleted); validate_qobj_against_schema absent",
     "commit 0c2f3446e 'Remove deprecated schemas and validation modules (#6558)'"],
    "The qiskit.schemas and qiskit.validation modules were removed in 0.19, along with validate_qobj_against_schema "
    "and the SchemaValidationError exception. assemble() now raises QiskitError (not SchemaValidationError) for "
    "invalid PulseQobj parameters.",
    "alias_removal", "reference",
    [T("qiskit.schemas"), T("qiskit.validation"), T("qiskit.qobj.validate_qobj_against_schema")],
    "Build jsonschema validators yourself from the schema files in https://github.com/Qiskit/ibm-quantum-schemas "
    "(0.19 note). Catch QiskitError where SchemaValidationError was caught."))

bcs.append(BC(29,
    [N019 + "deprecation-cleanup-3d3e203e2d6e6f31.yaml",
     f"source {OLD}:qiskit/extensions/quantum_initializer/squ.py:46 (deprecate_arguments u on SingleQubitUnitary), :168 (u on squ)",
     f"source {NEW}:qiskit/extensions/quantum_initializer/squ.py:161 (squ(self, unitary_matrix, qubit, mode, up_to_diagonal); no u)"],
    "The deprecated keyword u= was removed from SingleQubitUnitary.__init__ and from QuantumCircuit.squ() (0.19). "
    "The first argument is now unitary_matrix.",
    None, "call",
    [T("qiskit.extensions.quantum_initializer.SingleQubitUnitary", "__init__", False),
     T("qiskit.circuit.QuantumCircuit", "squ", False)],
    "Pass the matrix as unitary_matrix= (or positionally) instead of u=.",
    False, "",
    {"keywords": ["u"]}))

bcs.append(BC(30,
    [N019 + "squ-gate-name-785b7896300a92ef.yaml",
     f"source {OLD}:qiskit/extensions/quantum_initializer/squ.py:62 (super().__init__('unitary', ...))",
     f"source {NEW}:qiskit/extensions/quantum_initializer/squ.py:59 (super().__init__('squ', ...))"],
    "SingleQubitUnitary.name changed from 'unitary' to 'squ' (0.19), so code that compares or looks up the gate by "
    "name, or reads the name into circuit labels, sees a different value.",
    None, "read",
    [T("qiskit.extensions.quantum_initializer.SingleQubitUnitary", "name", False)],
    "Compare with 'squ' instead of 'unitary'."))

bcs.append(BC(31,
    [N019 + "sabre-opt-lvl3-default-550924470d683112.yaml",
     N020 + "vf2layout-preset-passmanager-db46513a24e79aa9.yaml",
     N020 + "multithreaded-stochastic-swap-6c2f13d7bd566284.yaml"],
    "transpile() output changed without any signature change. At optimization_level=3 the default routing and "
    "layout passes became SabreSwap and SabreLayout (0.19). From 0.20, levels 1-3 run VF2Layout before the layout "
    "pass, which changes the layout when the trivial layout is perfect. StochasticSwap was rewritten, so the same "
    "seed can produce a different swap mapping. Compiled circuits can therefore differ for the same inputs.",
    None, "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile")],
    "Keep the old behaviour by passing the methods explicitly: optimization_level=3 with routing_method='stochastic' "
    "and layout_method='dense' (0.19 note); layout_method='trivial' for VF2 (0.20 note).",
    True,
    "The sources do not state which calls are affected, since the change depends on optimization_level and "
    "seed_transpiler, which a name-based pattern cannot decide. Review the compiled output of each call site."))

bcs.append(BC(32,
    [N019 + "random-shift-38532a7321cd8313.yaml"],
    "random_circuit() changed its random-number use (0.19). The same seed now produces a different circuit than before, "
    "so anything that depended on exact output (fixed-seed tests, saved expected results) can change.",
    None, "call",
    [T("qiskit.circuit.random.random_circuit")],
    "To keep a specific circuit, serialize it with qiskit.qpy.dump at the old version and load it with qiskit.qpy.load "
    "(0.19 note)."))

bcs.append(BC(33,
    [N020 + "marginal_counts_act_on_memory-0a9b58d0b95046dd.yaml",
     f"source {OLD}:qiskit/result/utils.py:23 (marginal_counts(result, indices, inplace, format_marginal))",
     f"source {NEW}:qiskit/result/utils.py:35-41 (adds marginalize_memory=True)"],
    "marginal_counts() gained a marginalize_memory parameter defaulting to True (0.20). A Result input that carries "
    "memory data is now marginalized too, so its memory no longer matches the unmarginalized counts.",
    "optional_param_addition", "call",
    [T("qiskit.result.marginal_counts")],
    "Pass marginalize_memory=None to keep the old behaviour (memory left unmarginalized), per the 0.20 note.",
    False, ""))

bcs.append(BC(34,
    [N021 + "add-serializable-parametric-pulse-31490c4d2cc49ec6.yaml",
     f"source {OLD}:qiskit/pulse/library/parametric_pulses.py:129,196,344,478 (Gaussian(ParametricPulse), etc.)",
     f"source {NEW}:qiskit/pulse/library/__init__.py:114 (exports symbolic_pulses.Gaussian/GaussianSquare/Drag/Constant)",
     f"source {NEW}:qiskit/pulse/library/symbolic_pulses.py:582,637,750 (class X(SymbolicPulse))"],
    "qiskit.pulse.library.Gaussian, GaussianSquare, Drag and Constant are now SymbolicPulse subclasses. They are no "
    "longer ParametricPulse subclasses, so isinstance(p, ParametricPulse) and subclasses of ParametricPulse "
    "relied on by client code break (0.21).",
    "base_class_removal", "subclass",
    [T("qiskit.pulse.library.Gaussian"), T("qiskit.pulse.library.GaussianSquare"),
     T("qiskit.pulse.library.Drag"), T("qiskit.pulse.library.Constant")],
    "Check for SymbolicPulse where the code checks ParametricPulse. The 0.21 note says SymbolicPulse keeps full "
    "backward compatibility. SymbolicPulse is exported from qiskit.pulse.library."))

env = [
    ("Python 3.6 is no longer supported; the minimum is Python 3.7 (0.20).",
     [N020 + "drop-python3.6-support-45ecc9e1832934cd.yaml",
      f"source {OLD}:setup.py:126 (python_requires >=3.6)",
      f"source {NEW}:setup.py:81 (python_requires >=3.7)"]),
    ("python-constraint is no longer a requirement; CSPLayout needs the csp-layout extra (0.21).",
     [N021 + "constraint-optional-b6a2b2ee21211ccd.yaml",
      f"source {OLD}:requirements.txt:11 (python-constraint>=1.4)",
      f"source {NEW}:requirements.txt (absent)"]),
    ("The minimum retworkx is 0.11.0 (0.9.0 at 0.18.3; raised in 0.19 and 0.20).",
     [N019 + "bump-retworkx-0.10.1-1fcf4fc746bd754a.yaml", N020 + "bump-retworkx-0.11.0-97db170ae39cacf8.yaml",
      f"source {OLD}:requirements.txt:3 (retworkx>=0.9.0)",
      f"source {NEW}:requirements.txt (retworkx>=0.11.0)"]),
    ("The minimum matplotlib for the mpl drawers is 3.3 (2.1 at 0.18.3; raised in 0.19).",
     [N019 + "mpl-bump-33a1240266e66508.yaml",
      f"source {OLD}:setup.py:82 (matplotlib>=2.1)",
      f"source {NEW}:setup.py:37 (matplotlib>=3.3)"]),
    ("Building Qiskit from source needs Rust 1.56.1 or newer (0.21 MSRV).",
     [N021 + "msrv-0b626e1cfb415abf.yaml"]),
]
for i, (text, refs) in enumerate(env, start=35):
    bcs.append({
        "Id": i,
        "Reference": refs,
        "BC_description": text,
        "bc_type": None,
        "Changed_object": {"type": "environment"},
        "Adaptation_method": "Install/declare the minimum versions above in the client's environment, and confirm "
                             "the client's own pins are compatible.",
        "RequireInfoFlag": False,
        "RequireInfo": "",
    })

out = {"breaking_changes": bcs}
path = sys.argv[1]
with open(path, "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(f"wrote {len(bcs)} BCs to {path}")
