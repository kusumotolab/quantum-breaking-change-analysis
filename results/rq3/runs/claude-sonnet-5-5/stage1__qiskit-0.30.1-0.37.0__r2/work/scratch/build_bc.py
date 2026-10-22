import json
RN = "releasenotes/notes/"
bcs = []
def T(fqn, member=None, u=False):
    d = {"fqn": fqn, "member": member}
    if member is not None: d["uncertain"] = bool(u)
    return d
def M(fqns, members, u=False):
    return [T(f, m, u) for f in fqns for m in members]
def add(desc, ref, bct, typ, targets, adapt, req=False, reqinfo="", argf=None, **kw):
    co = {"type": typ}
    if targets is not None: co["targets"] = targets
    if argf: co["argFilters"] = argf
    co.update(kw)
    bcs.append({"Id": len(bcs), "Reference": ref, "BC_description": desc, "bc_type": bct,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfo": reqinfo, "RequireInfoFlag": req})

DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
add("Terra 0.19.0 removed DAGCircuit.extend_back(), DAGCircuit.compose_back(), DAGCircuit.twoQ_gates() and DAGCircuit.threeQ_or_more_gates() (deprecated in 0.13). Verified: defined in qiskit/dagcircuit/dagcircuit.py at 0.18.3, absent at 0.21.0.",
    [RN+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml", "commit 6d88dd055 (#7208)"], "method_removal", "reference",
    M(DAG, ["extend_back", "compose_back", "twoQ_gates", "threeQ_or_more_gates"], True),
    "Before: dag.extend_back(other) / dag.compose_back(circ) -> After: dag.compose(other). Before: dag.twoQ_gates() -> After: dag.two_qubit_ops(). Before: dag.threeQ_or_more_gates() -> After: dag.multi_qubit_ops().")
add("Terra 0.19.0 removed the edge_map parameter of DAGCircuit.compose (signature compose(other, edge_map=None, qubits=None, clbits=None, front=False, inplace=True) at 0.18.3 became compose(other, qubits=None, clbits=None, front=False, inplace=True) at 0.21.0). Positional callers also shift.",
    [RN+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml"], "optional_param_removal", "call",
    M(DAG, ["compose"]),
    "Before: dag.compose(other, edge_map={...}) -> After: dag.compose(other, qubits=[...], clbits=[...]) giving the positional order of bits to compose onto.")
add("Terra 0.19.0 removed the condition parameter of DAGCircuit.apply_operation_back and apply_operation_front (0.18.3: (op, qargs=None, cargs=None, condition=None); 0.21.0: (op, qargs=(), cargs=())).",
    [RN+"0.19/dag_node_to_op_in_out_node-af2cf9c3e7686285.yaml"], "optional_param_removal", "call",
    M(DAG, ["apply_operation_back", "apply_operation_front"]),
    "Before: dag.apply_operation_back(op, qargs, cargs, condition=cond) -> After: set the condition on the instruction first: op.c_if(creg, val); dag.apply_operation_back(op, qargs, cargs).")
add("Terra 0.19.0 removed the deprecated 'u' named access to the first argument of SingleQubitUnitary.__init__ (0.18.3 signature had u=None with @deprecate_arguments({'u': 'unitary_matrix'}); absent at 0.21.0) and of QuantumCircuit.squ (keyword-only u=None at 0.18.3).",
    [RN+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml"], "optional_param_removal", "call",
    [T(f, "__init__") for f in ["qiskit.extensions.SingleQubitUnitary", "qiskit.extensions.quantum_initializer.SingleQubitUnitary", "qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary"]] +
    [T("qiskit.circuit.QuantumCircuit", "squ"), T("qiskit.extensions.quantum_initializer.squ.squ")],
    "Before: SingleQubitUnitary(u=mat) / qc.squ(u=mat, qubit=0) -> After: SingleQubitUnitary(unitary_matrix=mat) / qc.squ(unitary_matrix=mat, qubit=0) (or pass positionally).")
add("Terra 0.19.0 changed SingleQubitUnitary.name from 'unitary' to 'squ' (squ.py: super().__init__('unitary', ...) at 0.18.3, 'squ' at 0.21.0). Code that matches the gate by name (count_ops, gate-name filters, basis_gates) behaves differently.",
    [RN+"0.19/squ-gate-name-785b7896300a92ef.yaml"], None, "reference",
    [T(f) for f in ["qiskit.extensions.SingleQubitUnitary", "qiskit.extensions.quantum_initializer.SingleQubitUnitary", "qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary"]],
    "Before: name == 'unitary' for SingleQubitUnitary gates -> After: compare against 'squ'.")
QN = ["Id", "IntNode", "Real", "BinaryOp", "Prefix", "External"]
QMOD = {"Id": "id", "IntNode": "intnode", "Real": "real", "BinaryOp": "binaryop", "Prefix": "prefix", "External": "external"}
qt = []
for c in QN:
    for f in ["qiskit.qasm.node.%s" % c, "qiskit.qasm.node.%s.%s" % (QMOD[c], c)]:
        qt += [T(f, "qasm"), T(f, "latex")]
add("Terra 0.19.0 removed the unused 'prec'/'nested_scope' keyword arguments of qasm() and latex() (and nested_scope of some real()) on QASM node classes in qiskit.qasm.node. Verified at 0.21.0: Id.qasm(self), Id.latex(self, nested_scope=None), IntNode.latex(self), Real.latex(self), External.qasm(self)/latex(self). The release note names 'proc' and 'nested_scope'; source shows 'prec' and 'nested_scope' were dropped; only the six classes checked are listed.",
    [RN+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml", "git diff 0.18.3 0.21.0 -- qiskit/qasm/node/"], "optional_param_removal", "call", qt,
    "Before: node.qasm(prec=15) / node.latex(prec, nested_scope) -> After: node.qasm() / node.latex() (Id keeps latex(nested_scope=None)).",
    True, "Other node classes (Barrier, Cnot, Creg, ...) also lost qasm(prec=None) at 0.21.0 per the 0.18.3 signatures, but they were not individually diffed here.")
add("Terra 0.19.0 removed the deprecated param_dict argument of QuantumCircuit.assign_parameters and value_dict argument of QuantumCircuit.bind_parameters (0.18.3: assign_parameters(parameters, inplace=False, param_dict=None) with @deprecate_arguments; bind_parameters(values, value_dict=None)).",
    [RN+"0.19/remove-deprecated-assign-parameters-args-9712d7d01e82c390.yaml"], "optional_param_removal", "call",
    M(["qiskit.circuit.QuantumCircuit"], ["assign_parameters", "bind_parameters"]),
    "Before: qc.assign_parameters(param_dict=d) / qc.bind_parameters(value_dict=d) -> After: qc.assign_parameters(parameters=d) / qc.bind_parameters(values=d).")
CH = ["qiskit.pulse.channels.Channel", "qiskit.pulse.channels.AcquireChannel", "qiskit.pulse.channels.DriveChannel", "qiskit.pulse.channels.ControlChannel", "qiskit.pulse.channels.MeasureChannel", "qiskit.pulse.channels.MemorySlot", "qiskit.pulse.channels.RegisterSlot", "qiskit.pulse.channels.SnapshotChannel"]
PP = ["qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses.ParametricPulse", "qiskit.pulse.library.Gaussian", "qiskit.pulse.library.GaussianSquare", "qiskit.pulse.library.Drag", "qiskit.pulse.library.Constant"]
add("Terra 0.19.0 removed pulse-operand parameter assignment methods deprecated in 0.17: Channel.assign (channels.py:116 at 0.18.3, absent at 0.21.0) and ParametricPulse.assign / ParametricPulse.assign_parameters (parametric_pulses.py:90,99 at 0.18.3; absent at 0.21.0). Pulse.assign for Instruction named in the note was not found as a def at 0.18.3 so is not targeted.",
    [RN+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml", "commit 0a1000809 (#7267)"], "method_removal", "reference",
    M(CH, ["assign"]) + M(PP, ["assign", "assign_parameters"]),
    "Assign parameters from the program: schedule.assign_parameters({param: value}) on pulse.Schedule / pulse.ScheduleBlock instead of on the channel, instruction or pulse.",
    True, "The note also lists Instruction.assign(); no 'def assign' exists on Instruction at 0.18.3 (only assign_parameters, which is still present at 0.21.0), so that part is unconfirmed and not targeted.")
add("Terra 0.19.0 removed Instruction.flatten and Schedule.flatten (instruction.py:174 and schedule.py:453 at 0.18.3; absent at 0.21.0) and the ScheduleComponent module qiskit.pulse.interfaces (interfaces.py exists at 0.18.3, gone at 0.21.0). The replacement function qiskit.pulse.transforms.canonicalization.flatten(program) exists at 0.21.0 (takes a Schedule).",
    [RN+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"], "method_removal", "reference",
    [T("qiskit.pulse.Schedule", "flatten"), T("qiskit.pulse.schedule.Schedule", "flatten"), T("qiskit.pulse.instructions.Instruction", "flatten"), T("qiskit.pulse.Instruction", "flatten"), T("qiskit.pulse.instructions.instruction.Instruction", "flatten"),
     T("qiskit.pulse.interfaces")],
    "Before: sched.flatten() -> After: from qiskit.pulse.transforms import flatten; flatten(sched). ScheduleComponent has no replacement (note: 'No alternative class will be provided').")
add("Terra 0.19.0 removed the module qiskit.pulse.reschedule (reschedule.py exists at 0.18.3, gone at 0.21.0).",
    [RN+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"], "alias_removal", "reference",
    [T("qiskit.pulse.reschedule")],
    "Before: from qiskit.pulse.reschedule import X -> After: from qiskit.pulse.transforms import X.")
SB = ["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"]
add("Terra 0.19.0 removed timeslot related members of ScheduleBlock: timeslots, start_time, stop_time, ch_start_time, ch_stop_time, shift, insert (present on ScheduleBlock at 0.18.3 schedule.py:192-294; absent at 0.21.0). Schedule keeps them.",
    [RN+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"], "method_removal", "reference",
    M(SB, ["timeslots", "start_time", "stop_time", "ch_start_time", "ch_stop_time", "shift", "insert"]),
    "Convert first: from qiskit.pulse.transforms import block_to_schedule; block_to_schedule(block).timeslots (and the other members) per the release note.")
AL = ["align_equispaced", "align_func", "align_left", "align_right", "align_sequential"]
add("Terra 0.19.0 removed the schedule transform functions align_equispaced, align_func, align_left, align_right, align_sequential from qiskit.pulse.transforms (alignments.py:370-434 at 0.18.3; absent at 0.21.0). The same-named context managers in qiskit.pulse.builder remain.",
    [RN+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"], "method_removal", "reference",
    [T("qiskit.pulse.transforms." + a) for a in AL] + [T("qiskit.pulse.transforms.alignments." + a) for a in AL],
    "Use the AlignmentKind contexts of ScheduleBlock / pulse.builder (e.g. with pulse.align_left():) instead of schedule transform functions.",
    True, "Release note gives no exact Before -> After code for the alignment transforms; only that the AlignmentKind context replaces them.")
add("Terra 0.19.0 removed pulse.builder.call_schedule and pulse.builder.call_circuit (builder.py:1648,1680 at 0.18.3; absent at 0.21.0); merged into pulse.builder.call.",
    [RN+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"], "method_removal", "reference",
    [T("qiskit.pulse.builder.call_schedule"), T("qiskit.pulse.builder.call_circuit")],
    "Before: pulse.call_schedule(sched) / pulse.call_circuit(circ) -> After: pulse.call(sched) / pulse.call(circ).")
add("Terra 0.19.0 removed the deprecated qiskit.schemas and qiskit.validation packages, qiskit.qobj.validate_qobj_against_schema and qiskit.qobj.common.validator (all existed at 0.18.3, gone at 0.21.0).",
    [RN+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml", "commit 0c2f3446e (#6558)"], "alias_removal", "reference",
    [T("qiskit.schemas"), T("qiskit.validation"), T("qiskit.qobj.validate_qobj_against_schema"), T("qiskit.qobj.utils.validate_qobj_against_schema"), T("qiskit.qobj.common.validator")],
    "Build jsonschema validators yourself from the schema files in https://github.com/Qiskit/ibm-quantum-schemas.")
add("Terra 0.19.0 removed the validate argument of QasmQobj.to_dict and PulseQobj.to_dict (0.18.3: to_dict(self, validate=False); 0.21.0: to_dict(self)).",
    [RN+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml"], "optional_param_removal", "call",
    [T("qiskit.qobj.QasmQobj", "to_dict"), T("qiskit.qobj.PulseQobj", "to_dict"), T("qiskit.qobj.Qobj", "to_dict")],
    "Before: qobj.to_dict(validate=True) -> After: qobj.to_dict() and validate separately with schemas from ibm-quantum-schemas.",
    True, "Qobj base-class to_dict(validate) named in the note was not independently located in the diff; QasmQobj and PulseQobj confirmed.")
add("Terra 0.19/0.20 removed the VQE constructor keyword sort_parameters_by_name (vqe.py at 0.18.3 had sort_parameters_by_name: Optional[bool] = None; absent at 0.21.0) and VQE.get_optimal_cost, get_optimal_circuit, get_optimal_vector, optimal_params and HamiltonianPhaseEstimationResult.most_likely_phase.",
    [RN+"0.19/add-getters-and-setters-for-vqe-edc753591b368980.yaml", RN+"0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml", "commit bee5e7f62 (#7257)"], "method_removal", "reference",
    M(["qiskit.algorithms.VQE", "qiskit.algorithms.minimum_eigen_solvers.VQE", "qiskit.algorithms.minimum_eigen_solvers.vqe.VQE"], ["get_optimal_cost", "get_optimal_circuit", "get_optimal_vector", "optimal_params"]) +
    M(["qiskit.algorithms.HamiltonianPhaseEstimationResult", "qiskit.algorithms.phase_estimators.HamiltonianPhaseEstimationResult"], ["most_likely_phase"]) +
    [T(f, "__init__") for f in ["qiskit.algorithms.VQE", "qiskit.algorithms.minimum_eigen_solvers.VQE", "qiskit.algorithms.minimum_eigen_solvers.vqe.VQE"]],
    "Use the result object of compute_minimum_eigenvalue (VQEResult: optimal_value, optimal_point, optimal_parameters, eigenstate) instead of getters; drop sort_parameters_by_name (no alternative provided). Use HamiltonianPhaseEstimationResult.phase / filter_phases for most_likely_phase.",
    True, "Replacement for the VQE getters is not spelled out in the notes (not verified from tests). Note also lists PhaseEstimationResult.most_likely_phase as removed, but it is still defined at 0.21.0 (phase_estimation_result.py:76), so it is not targeted. The VQE __init__ pattern is unfiltered: it will hit every VQE construction.")
add("Terra 0.20.0 removed deprecated gate/circuit-library API: qiskit.circuit.library.standard_gates.ms.MSGate (the standard_gates copy; ms.py exists at 0.18.3, gone at 0.21.0; qiskit.circuit.library.MSGate now resolves to generalized_gates.gms.MSGate, which still exists), Instruction.mirror (instruction.py:314 at 0.18.3, absent at 0.21.0), num_ancilla_qubits on PiecewiseLinearPauliRotations and WeightedAdder, the reverse argument of PolynomialPauliRotations.__init__, and the angle argument of C3SXGate.__init__ (keyword-only) and C3XGate.__init__ (first positional parameter).",
    [RN+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"], "method_removal", "reference",
    [T("qiskit.circuit.library.standard_gates.MSGate"), T("qiskit.circuit.library.standard_gates.ms")] +
    M(["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"], ["mirror"]) +
    M(["qiskit.circuit.library.PiecewiseLinearPauliRotations", "qiskit.circuit.library.WeightedAdder"], ["num_ancilla_qubits"]) +
    [T("qiskit.circuit.library.PolynomialPauliRotations", "__init__"), T("qiskit.circuit.library.C3SXGate", "__init__"), T("qiskit.circuit.library.C3XGate", "__init__"),
     T("qiskit.circuit.library.standard_gates.C3SXGate", "__init__"), T("qiskit.circuit.library.standard_gates.C3XGate", "__init__")],
    "Before: from qiskit.circuit.library.standard_gates import MSGate -> After: from qiskit.circuit.library import GMS (GMS(num_qubits, theta)). Before: inst.mirror() -> After: inst.reverse_ops(). Before: x.num_ancilla_qubits() -> After: x.num_ancillas. Before: PolynomialPauliRotations(..., reverse=True) -> After: PolynomialPauliRotations(...).reverse_bits(). Before: C3XGate(angle=a) -> After: C3XGate().power(a/pi) per the note (power method).",
    True, "The C3XGate().power(...) fractional-angle mapping is the note's wording ('use C3XGate.power'); exact scaling was not verified. num_ancilla_qubits removal on PiecewiseLinearPauliRotations/WeightedAdder confirmed in source (absent at 0.21.0), but the remaining base-class attribute num_ancilla_qubits (functional_pauli_rotations.py) still exists, so receivers may match false positives. PolynomialPauliRotations/C3SX/C3X __init__ patterns are unfiltered; only the removed argument breaks.")
add("Terra 0.20.0 removed the pass_manager keyword of qiskit.compiler.transpile (0.18.3: pass_manager: Optional[PassManager] = None, deprecated, and branch at transpiler.py:232; absent from the 0.21.0 signature).",
    [RN+"0.20/remove-deprecated-pass-manager-dc1dddbd7dcd866f.yaml", "commit 0fc885b47 (#7679)"], "optional_param_removal", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile")],
    "Before: transpile(circ, pass_manager=pm) -> After: pm.run(circ).",
    argf={"keywords": ["pass_manager"]})
PD = ["UniformDistribution", "NormalDistribution", "LogNormalDistribution"]
add("Terra 0.20.0 removed qiskit.circuit.library.probability_distributions and the classes UniformDistribution, NormalDistribution, LogNormalDistribution (exported from qiskit.circuit.library at 0.18.3; gone at 0.21.0).",
    [RN+"0.20/remove_probability_distributions-d30bd77f0f2b9570.yaml", "commit 9c89b074f (#7562)"], "class_removal", "reference",
    [T("qiskit.circuit.library.probability_distributions")] + [T("qiskit.circuit.library." + p) for p in PD],
    "Before: from qiskit.circuit.library import NormalDistribution -> After: from qiskit_finance.circuit.library import NormalDistribution (same class names under qiskit_finance.circuit.library.probability_distributions; requires qiskit-finance).")
add("Terra 0.21.0 removed the legacy providers interface: qiskit.providers.BaseBackend, BaseJob, BaseProvider and modules basebackend, basejob, baseprovider (all present at 0.18.3, gone at 0.21.0).",
    [RN+"0.21/remove-basebackend-7beac0abd17144fe.yaml", "commit ad4283eef (#7886)"], "class_removal", "reference",
    [T("qiskit.providers.BaseBackend"), T("qiskit.providers.BaseJob"), T("qiskit.providers.BaseProvider"),
     T("qiskit.providers.basebackend"), T("qiskit.providers.basejob"), T("qiskit.providers.baseprovider")],
    "Use the versioned interface classes: BackendV1/BackendV2, JobV1, ProviderV1 (e.g. class MyBackend(BackendV2)). Subclasses must be ported to the new run()/options/target API; no mechanical rename.",
    True, "Release note only names the target classes; porting a BaseBackend subclass to BackendV1/V2 depends on the client, no official Before -> After code exists.")
RZX = ["qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.calibration.RZXCalibrationBuilder", "qiskit.transpiler.passes.calibration.builders.RZXCalibrationBuilder", "qiskit.transpiler.passes.scheduling.RZXCalibrationBuilder", "qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilder"]
add("Terra 0.21.0 removed the backend argument of RZXCalibrationBuilder.__init__ (0.18.3: __init__(self, backend); 0.21.0: __init__(self, instruction_schedule_map=None, qubit_channel_mapping=None), builders.py:105).",
    [RN+"0.21/remove-basebackend-7beac0abd17144fe.yaml", RN+"0.19/deprecate-backend-rzx-cal-build-8eda1526725d7e7d.yaml"], "required_param_removal", "call",
    [T(f, "__init__") for f in RZX],
    "Before: RZXCalibrationBuilder(backend) -> After: RZXCalibrationBuilder(instruction_schedule_map=backend.defaults().instruction_schedule_map, qubit_channel_mapping=backend.configuration().qubit_channel_mapping) (BackendV1); for BackendV2 pass backend.instruction_schedule_map and {bit: backend.drive_channel(bit) for bit in range(backend.num_qubits)}.")
add("Terra 0.21.0 removed the deprecated DAGNode type, op, qargs, cargs and wire kwargs and attributes (dagnode.py at 0.18.3 stores self.type; DAGNode.__init__(self, nid=-1) at 0.21.0). op/qargs/cargs exist only on DAGOpNode and wire only on DAGInNode/DAGOutNode.",
    [RN+"0.21/remove-dagnode-deprecations-30703a2156d52b8a.yaml", "commit d692bb74a (#7902)"], "field_removal", "reference",
    [T("qiskit.dagcircuit.DAGNode", m) for m in ["type", "op", "qargs", "cargs", "wire"]] + [T("qiskit.dagcircuit.DAGNode", "__init__"), T("qiskit.dagcircuit.dagnode.DAGNode", "__init__")],
    "Before: node.type == 'op' -> After: isinstance(node, DAGOpNode); op/qargs/cargs only on DAGOpNode; wire only on DAGInNode/DAGOutNode; build nodes with DAGOpNode(op, qargs, cargs) / DAGInNode(wire) / DAGOutNode(wire).")
PA = ["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli", "qiskit.quantum_info.operators.symplectic.Pauli", "qiskit.quantum_info.operators.symplectic.pauli.Pauli"]
add("Terra 0.21.0 removed pauli_group and several deprecated Pauli methods: sgn_prod, to_spmatrix, kron, update_z, update_x, insert_paulis, append_paulis, delete_qubits, pauli_single, random (all in symplectic/pauli.py at 0.18.3, absent at 0.21.0; pauli_group in operators/pauli.py at 0.18.3 and exported from qiskit.quantum_info, absent at 0.21.0).",
    [RN+"0.21/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml", "commit 8455c9f45 (#8070)"], "method_removal", "reference",
    [T("qiskit.quantum_info.pauli_group"), T("qiskit.quantum_info.operators.pauli_group"), T("qiskit.quantum_info.operators.pauli.pauli_group")] +
    M(PA, ["sgn_prod", "to_spmatrix", "kron", "update_z", "update_x", "insert_paulis", "append_paulis", "delete_qubits", "pauli_single", "random"]),
    "sgn_prod -> Pauli.compose/dot; to_spmatrix() -> to_matrix(sparse=True); kron -> Pauli.expand (returns a new object); update_z/update_x -> set .z/.x attributes; insert_paulis -> Pauli.insert; append_paulis -> Pauli.expand; delete_qubits -> Pauli.delete; pauli_single -> Pauli('I'*index + label + 'I'*(n-index-len(label))); random -> qiskit.quantum_info.random_pauli.",
    True, "pauli_group has no replacement named in the note.")
OPT = ["Optimizer", "ADAM", "AQGD", "BOBYQA", "GradientDescent", "GSLS", "IMFIL", "P_BFGS", "SciPyOptimizer", "SNOBFIT", "CG", "COBYLA", "L_BFGS_B", "NELDER_MEAD", "POWELL", "SLSQP", "TNC", "NFT", "CRS", "DIRECT_L", "DIRECT_L_RAND", "ESCH", "ISRES"]
add("Terra 0.21.0 removed Optimizer.optimize from the optimizers (def optimize in adam_amsgrad, aqgd, bobyqa, gradient_descent, gsls, imfil, nloptimizer, optimizer, p_bfgs, scipy_optimizer, snobfit at 0.18.3; only spsa.py keeps optimize at 0.21.0, deprecated). Optimizer.minimize replaces it and returns an OptimizerResult instead of a tuple.",
    [RN+"0.21/remove-deprecated-optimizer-methods-d580a07112ccaa2d.yaml", RN+"0.19/optimizer-minimize-5a5a1e9d67db441a.yaml", "commit cbb64ed26 (#8123)"], "method_removal", "reference",
    M(["qiskit.algorithms.optimizers." + o for o in OPT], ["optimize"], False),
    "Before: xopt, fopt, nfev = opt.optimize(num_vars, objective_function, gradient_function, variable_bounds, initial_point) -> After: result = opt.minimize(fun=objective_function, x0=initial_point, jac=gradient_function, bounds=variable_bounds); xopt, fopt, nfev = result.x, result.fun, result.nfev.")
add("Terra 0.21.0 changed the QuantumCircuit.data layout: elements of QuantumCircuit.data are now CircuitInstruction objects (qiskit/circuit/quantumcircuitdata.py) rather than plain (instruction, qargs, cargs) tuples; qubits and clbits are tuples not lists. Tuple-style indexing/unpacking still works, but isinstance(x, tuple), in-place list mutation of qargs/cargs and equality with tuples/lists can differ.",
    [RN+"0.21/change-instruction-data-scalar-81f2066ca2435933.yaml"], "attribute_type_change", "read",
    [T("qiskit.circuit.QuantumCircuit", "data")],
    "Before: inst, qargs, cargs = qc.data[i] -> After (preferred): ci = qc.data[i]; ci.operation, ci.qubits, ci.clbits. Unpacking still works; qubits/clbits are tuples.")
add("Terra 0.19-0.20 changed transpiler preset pass manager behaviour for transpile()/execute() (same signature): level 3 now uses SabreSwap/SabreLayout instead of StochasticSwap/DenseLayout (0.19); levels 1-3 run VF2Layout by default and optimization levels 2/3 no longer try TrivialLayout first (0.20); TimeUnitConversion only runs if scheduling_method or delays with durations are present (0.19); StochasticSwap results change for the same seed (0.20). Results of the same call can differ.",
    [RN+"0.19/sabre-opt-lvl3-default-550924470d683112.yaml", RN+"0.20/vf2layout-preset-passmanager-db46513a24e79aa9.yaml", RN+"0.19/add-contains_instruction-pass-dcad5f1978ee1e24.yaml", RN+"0.20/multithreaded-stochastic-swap-6c2f13d7bd566284.yaml"], None, "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"), T("qiskit.execute"), T("qiskit.execute_function.execute"),
     T("qiskit.transpiler.preset_passmanagers.level_1_pass_manager"), T("qiskit.transpiler.preset_passmanagers.level_2_pass_manager"), T("qiskit.transpiler.preset_passmanagers.level_3_pass_manager")],
    "To keep old behaviour for level 3: transpile(circ, optimization_level=3, routing_method='stochastic', layout_method='dense'); to keep trivial layout: layout_method='trivial'.",
    True, "Behavioural change only; whether a client is affected depends on whether it relies on specific layout/routing output. No argFilter is possible (optimization_level may be a variable).")
add("Terra 0.19.0 execute(): for BackendV1 backends the defaults of shots, max_credits, meas_level, meas_return and memory_slot_size now come from backend.options rather than the legacy BaseBackend defaults (e.g. shots 1024 -> backend option). Verified execute_function.py keeps these parameters as None in both tags.",
    [RN+"0.19/execute-fix-108e835dc4f4593d.yaml"], "default_value_change", "call",
    [T("qiskit.execute"), T("qiskit.execute_function.execute")],
    "Pass shots=... (and other options) explicitly or call backend.set_options(shots=...) to pin the value.",
    True, "Break depends on which of the five parameters the call omits; omits filters are ANDed, so none is written.")
add("Terra 0.19.0 BIPMapping default objective changed from 'depth' to 'balanced' (bip_mapping.py __init__: objective='depth' at 0.18.3, objective='balanced' at 0.21.0; objective is the 2nd parameter after coupling_map).",
    [RN+"0.19/add-gate-error-objective-00a96f75055d1526.yaml"], "default_value_change", "call",
    [T(f, "__init__") for f in ["qiskit.transpiler.passes.BIPMapping", "qiskit.transpiler.passes.routing.BIPMapping", "qiskit.transpiler.passes.routing.bip_mapping.BIPMapping"]],
    "Pass objective='depth' to retain the old behaviour: BIPMapping(coupling_map, objective='depth').",
    argf={"omits": [{"name": "objective", "position": 1}]})
add("Terra 0.20.0 marginal_counts() now marginalizes the memory field of a Result by default (new parameter marginalize_memory: Optional[bool] = True in result/utils.py; absent at 0.18.3).",
    [RN+"0.20/marginal_counts_act_on_memory-0a9b58d0b95046dd.yaml"], "default_value_change", "call",
    [T("qiskit.result.marginal_counts"), T("qiskit.result.utils.marginal_counts")],
    "Pass marginalize_memory=None to keep the previous behaviour (memory not marginalized).",
    argf={"omits": [{"name": "marginalize_memory", "position": 4}]})
add("Terra 0.19.0 circuit_drawer / QuantumCircuit.draw with output='latex' and a filename now saves in the format given by the file extension (0.18.3: image.save(filename, 'PNG') always; 0.21.0: image.save(filename)); unknown formats raise ValueError.",
    [RN+"0.19/added-multiformat-support-b5d3c7c7c1536951.yaml", "git diff 0.18.3 0.21.0 -- qiskit/visualization/circuit_visualization.py"], None, "call",
    [T("qiskit.visualization.circuit_drawer"), T("qiskit.circuit.QuantumCircuit", "draw")],
    "Give the filename an extension that matches the desired format (e.g. 'circuit.png'), or avoid a filename with an unknown extension.",
    True, "Only latex output with a filename is affected; no argFilter written because the output/filename may be passed positionally or via variables.")
add("Terra 0.19.0 Statevector.draw(output='latex') now uses the 'ket' convention for pure qubit states; output text differs. Verified draw() exists in both tags; change is in output rendering.",
    [RN+"0.19/draw-statevector-in-ket-notation-0726959d1f6ea3ce.yaml"], None, "call",
    [T("qiskit.quantum_info.Statevector", "draw"), T("qiskit.quantum_info.states.Statevector", "draw")],
    "Pass output='latex_source' / an explicit convention if the old rendering is needed; no explicit Before -> After in the note.",
    True, "The note does not say how to restore the old latex rendering.")
add("Terra 0.19.0 random_circuit() consumes the RNG differently, so the same seed yields different circuits than 0.18.",
    [RN+"0.19/random-shift-38532a7321cd8313.yaml"], None, "call",
    [T("qiskit.circuit.random.random_circuit"), T("qiskit.circuit.random.utils.random_circuit")],
    "Save a circuit generated by the old release with qiskit.qpy_serialization.dump and reload it with load() instead of regenerating.")
add("Terra 0.20.0 AmplitudeEstimator now inherits abc.ABC with an abstract estimate() (amplitude_estimator.py: class AmplitudeEstimator(ABC), @abstractmethod estimate at 0.21.0; plain class at 0.18.3); subclasses lacking estimate() fail on instantiation. Terra 0.20.0 also made VariationalAlgorithm an ABC with abstract initial_point getter and setter.",
    [RN+"0.20/fix-algorithms-7f1b969e5b2447f9.yaml", RN+"0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml"], "base_class_removal", "subclass",
    [T("qiskit.algorithms.AmplitudeEstimator"), T("qiskit.algorithms.amplitude_estimators.AmplitudeEstimator"), T("qiskit.algorithms.amplitude_estimators.amplitude_estimator.AmplitudeEstimator"),
     T("qiskit.algorithms.VariationalAlgorithm"), T("qiskit.algorithms.variational_algorithm.VariationalAlgorithm")],
    "Implement estimate(self, estimation_problem) in AmplitudeEstimator subclasses; implement the initial_point property getter and setter in VariationalAlgorithm subclasses.")
add("Terra 0.20.0 HoareOptimizer raises MissingOptionalLibraryError instead of TranspilerError when z3 is missing (hoare_opt.py: raise TranspilerError at 0.18.3; MissingOptionalLibraryError at 0.21.0).",
    [RN+"0.20/lazy-dependency-checkers-d1f3ce7a14383484.yaml"], None, "reference",
    [T("qiskit.transpiler.passes.HoareOptimizer"), T("qiskit.transpiler.passes.optimization.HoareOptimizer"), T("qiskit.transpiler.passes.optimization.hoare_opt.HoareOptimizer")],
    "Catch MissingOptionalLibraryError (a QiskitError and an ImportError) instead of TranspilerError.")
add("Terra 0.21.0 Instruction labels are type-checked at creation: a non-str, non-None label raises TypeError (instruction.py:90 at 0.21.0).",
    [RN+"0.21/type-check-instruction-labels-on-creation-8399dd8b5d72f272.yaml"], None, "call",
    [T("qiskit.circuit.Instruction", "__init__"), T("qiskit.circuit.Gate", "__init__")],
    "Pass label as a str or None.", argf={"keywords": ["label"]})
add("The qiskit metapackage (pip 'qiskit') no longer depends on qiskit-ignis and qiskit-aqua at 0.37.0: setup.py at tag 0.30.1 pins qiskit-ignis==0.6.0 and qiskit-aqua==0.9.5; at 0.37.0 only qiskit-terra==0.21.0, qiskit-aer==0.10.4 and qiskit-ibmq-provider==0.19.2 are pinned. qiskit.ignis / qiskit.aqua are not part of the terra clone at either tag. Imports of qiskit.aqua and qiskit.ignis fail after upgrading unless those packages are installed separately. Terra 0.19 also deprecated QuantumInstance mitigation classes from qiskit.ignis in favour of qiskit.utils.mitigation.",
    ["https://github.com/Qiskit/qiskit-metapackage setup.py at 0.30.1 and 0.37.0 (via gh api)", RN+"0.19/ignis-mitigators-70492690cbcf99ca.yaml"], "alias_removal", "reference",
    [T("qiskit.aqua"), T("qiskit.ignis")],
    "Before: from qiskit.aqua... -> After: use qiskit.algorithms / qiskit.opflow / qiskit.utils.QuantumInstance from terra, or install qiskit-aqua separately (no longer shipped). Before: from qiskit.ignis.mitigation import CompleteMeasFitter -> After: from qiskit.utils.mitigation import CompleteMeasFitter (for QuantumInstance use only).",
    True, "aqua-to-terra mapping per API is not established from the terra source; only the dependency drop (metapackage setup.py) and the mitigation-fitter move are evidenced.")
add("Environment changes crossed between the pinned releases: Terra dropped Python 3.6 (0.20.0, requires >=3.7); retworkx >=0.11.0, symengine >=0.9.0, matplotlib >=3.3.0 minimums; stevedore added; python-constraint is optional (extra csp-layout) from 0.21; jsonschema/fastjsonschema no longer required; QISKIT_PARALLEL defaults to TRUE on Linux with Python 3.9; shared-memory38 required on Python 3.7; Rust compiler needed to build from source. Bundled qiskit-aer 0.9.0 -> 0.10.4 and qiskit-ibmq-provider 0.16.0 -> 0.19.2 are not in the clone, so their own breaking changes were not mined.",
    [RN+"0.20/drop-python3.6-support-45ecc9e1832934cd.yaml", RN+"0.20/bump-retworkx-0.11.0-97db170ae39cacf8.yaml", RN+"0.20/bump-symengine-8ca362f5b9fef199.yaml", RN+"0.19/mpl-bump-33a1240266e66508.yaml", RN+"0.21/constraint-optional-b6a2b2ee21211ccd.yaml", RN+"0.21/shared-memory-dependency-1e32e1c55902216f.yaml"], None, "environment", None,
    "Run on Python >= 3.7 with the dependency minimums above; install qiskit-terra[csp-layout] if CSPLayout is used.",
    True, "Aer and IBMQ provider release notes are outside the provided library clone; breaking changes of qiskit.providers.aer / qiskit.providers.ibmq between those versions are not recorded.")
add("'from qiskit import *' no longer imports submodules, only a selected list (qiskit/__init__.py __all__), from Terra 0.19.0. Star imports cannot be matched by a locator pattern.",
    [RN+"0.19/7274-6f57628a7995a461.yaml"], None, "environment", None,
    "Replace the failing name by an explicit import: from qiskit import <something>.",
    True, "Not locatable by name; client files using 'from qiskit import *' must be reviewed manually.")
json.dump({"breaking_changes": bcs}, open("bc_final_list.json", "w"), indent=2)
print(len(bcs))
