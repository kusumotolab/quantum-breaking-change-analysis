import json
bcs = []


def add(desc, typ, targets=None, bc_type=None, adapt="", ref=None, req=False, reqinfo="", filt=None):
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if filt:
        co["argFilters"] = filt
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref or [], "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt, "RequireInfo": reqinfo,
                "RequireInfoFlag": req})


def T(fqn, member=None, **k):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = False
    d.update(k)
    return d


def mem(fqns, members):
    return [T(f, m) for f in fqns for m in members]


N = "releasenotes/notes/"
SRC = "Verified: present at 0.18.3, absent at 0.21.0 in the qiskit-terra clone."
VQE = ["qiskit.algorithms.VQE", "qiskit.algorithms.minimum_eigen_solvers.VQE",
       "qiskit.algorithms.minimum_eigen_solvers.vqe.VQE"]

add("Removed in Terra 0.19/0.20 (deprecated 0.18): the `sort_parameters_by_name` keyword of the VQE constructor. " + SRC,
    "call", [T(f, "__init__") for f in VQE], "optional_param_removal",
    "Before: VQE(ansatz, sort_parameters_by_name=True)  After: VQE(ansatz)  (no alternative; the new parameter ordering is the natural sort order, per the note).",
    [N + "0.20 (upgrade: sort_parameters_by_name removed)", "qiskit/algorithms/minimum_eigen_solvers/vqe.py @0.18.3 vs @0.21.0"],
    filt={"keywords": ["sort_parameters_by_name"]})

add("Removed in Terra 0.20: VQE methods/properties get_optimal_cost, get_optimal_circuit, get_optimal_vector, optimal_params (deprecated 0.18). " + SRC,
    "reference", mem(VQE, ["get_optimal_cost", "get_optimal_circuit", "get_optimal_vector", "optimal_params"]),
    "method_removal",
    "The release note gives no one-to-one mapping. The replacement is presumably the corresponding field of the VQEResult returned by compute_minimum_eigenvalue; this mapping is not stated in the note.",
    [N + "0.20 (upgrade: VQE.get_optimal_* removed)", "qiskit/algorithms/minimum_eigen_solvers/vqe.py"],
    True, "Release note states removal but no replacement; the VQEResult field mapping was not confirmed from a migration guide or PR.")

add("Removed in Terra 0.20: HamiltonianPhaseEstimationResult.most_likely_phase. Source check: PhaseEstimationResult.most_likely_phase STILL exists at 0.21.0 (the note claims both were removed), so only the Hamiltonian result class is targeted.",
    "reference",
    mem(["qiskit.algorithms.HamiltonianPhaseEstimationResult",
         "qiskit.algorithms.phase_estimators.HamiltonianPhaseEstimationResult",
         "qiskit.algorithms.phase_estimators.hamiltonian_phase_estimation_result.HamiltonianPhaseEstimationResult"],
        ["most_likely_phase"]),
    "method_removal", "Release note names no replacement for HamiltonianPhaseEstimationResult.most_likely_phase.",
    [N + "0.20 (upgrade)", "qiskit/algorithms/phase_estimators/hamiltonian_phase_estimation_result.py @0.18.3 vs @0.21.0"],
    True, "Release note gives no migration for HamiltonianPhaseEstimationResult.most_likely_phase.")

D = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
add("Removed in Terra 0.19: the `condition` keyword of DAGCircuit.apply_operation_back and apply_operation_front (new signature apply_operation_back(self, op, qargs=(), cargs=()); qargs/cargs defaults also changed from None to ()).",
    "call", mem(D, ["apply_operation_back", "apply_operation_front"]), "optional_param_removal",
    "Before: dag.apply_operation_back(op, qargs, cargs, condition=cond)  After: op.condition = cond (or op = op.c_if(creg, val)); dag.apply_operation_back(op, qargs, cargs)",
    [N + "0.19 (upgrade: condition kwarg removed)", "qiskit/dagcircuit/dagcircuit.py @0.18.3:412,456 vs @0.21.0:540,576"],
    filt={"keywords": ["condition"]})

add("Removed in Terra 0.19: DAGCircuit.extend_back, compose_back, twoQ_gates, threeQ_or_more_gates. " + SRC,
    "reference", mem(D, ["extend_back", "compose_back", "twoQ_gates", "threeQ_or_more_gates"]), "method_removal",
    "Before: dag.extend_back(other) / dag.compose_back(other)  After: dag.compose(other). Before: dag.twoQ_gates()  After: dag.two_qubit_ops(). Before: dag.threeQ_or_more_gates()  After: dag.multi_qubit_ops().",
    [N + "0.19 (upgrade)", "qiskit/dagcircuit/dagcircuit.py"])

add("Removed in Terra 0.19: the `edge_map` parameter of DAGCircuit.compose (old compose(other, edge_map=None, qubits=None, clbits=None, front=False, inplace=True); new compose(other, qubits=None, clbits=None, front=False, inplace=True)). A positional second argument now binds to `qubits`, so positional use silently changes meaning; no filter is written for that reason.",
    "call", mem(D, ["compose"]), "optional_param_removal",
    "Before: dag.compose(other, edge_map={...})  After: dag.compose(other, qubits=[...], clbits=[...]) (lists of bits instead of a dict mapping).",
    [N + "0.19 (upgrade: edge_map removed)", "qiskit/dagcircuit/dagcircuit.py @0.18.3:662 vs @0.21.0:744"])

add("Removed in Terra 0.19: the named argument `u` of SingleQubitUnitary.__init__ and QuantumCircuit.squ (use `unitary_matrix`, already the first positional parameter). Verified in qiskit/extensions/quantum_initializer/squ.py @0.18.3:47,169 vs @0.21.0.",
    "call",
    [T("qiskit.extensions.SingleQubitUnitary", "__init__"),
     T("qiskit.extensions.quantum_initializer.SingleQubitUnitary", "__init__"),
     T("qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary", "__init__"),
     T("qiskit.circuit.QuantumCircuit", "squ")],
    "optional_param_removal",
    "Before: qc.squ(u=mat, qubit=q)  After: qc.squ(mat, q) or qc.squ(unitary_matrix=mat, qubit=q)",
    [N + "0.19 (upgrade)", "qiskit/extensions/quantum_initializer/squ.py"], filt={"keywords": ["u"]})

add("The gate name of SingleQubitUnitary changed from 'unitary' to 'squ' in Terra 0.19 (confirmed: super().__init__(\"unitary\", ...) at 0.18.3, \"squ\" at 0.21.0). Code that compares or looks up `.name == 'unitary'` changes behaviour.",
    "read",
    [T("qiskit.extensions.SingleQubitUnitary", "name"),
     T("qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary", "name")], None,
    "Before: gate.name == 'unitary'  After: gate.name == 'squ'",
    [N + "0.19 (upgrade)", "qiskit/extensions/quantum_initializer/squ.py"])

Q = ["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
add("Removed in Terra 0.19: the `param_dict` keyword of QuantumCircuit.assign_parameters (deprecated 0.17). Signature at 0.18.3: assign_parameters(parameters, inplace=False, param_dict=None).",
    "call", mem(Q, ["assign_parameters"]), "optional_param_removal",
    "Before: qc.assign_parameters(param_dict={p: 1})  After: qc.assign_parameters(parameters={p: 1}) (or positionally)",
    [N + "0.19 (upgrade)", "qiskit/circuit/quantumcircuit.py @0.18.3:2089 vs @0.21.0:2487"],
    filt={"keywords": ["param_dict"]})

add("Removed in Terra 0.19: the `value_dict` keyword of QuantumCircuit.bind_parameters (deprecated 0.17). Signature at 0.18.3: bind_parameters(values, value_dict=None).",
    "call", mem(Q, ["bind_parameters"]), "optional_param_removal",
    "Before: qc.bind_parameters(value_dict={p: 1})  After: qc.bind_parameters({p: 1}) / values={p: 1}",
    [N + "0.19 (upgrade)", "qiskit/circuit/quantumcircuit.py @0.18.3:2199"], filt={"keywords": ["value_dict"]})

P = ["qiskit.pulse.", "qiskit.pulse.channels."]
ch = ["Channel", "DriveChannel", "ControlChannel", "MeasureChannel", "AcquireChannel", "SnapshotChannel",
      "MemorySlot", "RegisterSlot"]
add("Removed in Terra 0.19 (deprecated 0.17): Channel.assign (base of the pulse channels, MemorySlot, RegisterSlot, ...). Verified: `def assign` at qiskit/pulse/channels.py:116 @0.18.3, absent @0.21.0.",
    "reference", mem([p + c for p in P for c in ch], ["assign"]), "method_removal",
    "Assign parameters from the program: schedule.assign_parameters({param: value}) on a Schedule/ScheduleBlock instead of channel.assign(param, value).",
    [N + "0.19 (upgrade: pulse assign methods removed)", "qiskit/pulse/channels.py"])

PL = ["qiskit.pulse.library.", "qiskit.pulse.library.parametric_pulses."]
add("Removed in Terra 0.19 (deprecated 0.17): assign() and assign_parameters() of ParametricPulse and Gaussian/GaussianSquare/Drag/Constant. Verified: defined at qiskit/pulse/library/parametric_pulses.py:90,99 @0.18.3; no `def assign` / `def assign_parameters` in qiskit/pulse/library @0.21.0.",
    "reference",
    mem([p + c for p in PL for c in ["ParametricPulse", "Gaussian", "GaussianSquare", "Drag", "Constant"]],
        ["assign", "assign_parameters"]),
    "method_removal", "Assign parameters from the enclosing program: schedule.assign_parameters({param: value}).",
    [N + "0.19 (upgrade)", "qiskit/pulse/library/parametric_pulses.py"],
    True, "Note says parameters should be assigned from Schedule/ScheduleBlock but gives no Before/After example.")

add("Removed in Terra 0.19: Instruction.flatten and Schedule.flatten (qiskit/pulse/instructions/instruction.py:174, qiskit/pulse/schedule.py:453 @0.18.3; absent @0.21.0). The standalone qiskit.pulse.transforms.canonicalization.flatten still exists. Also removed: protected Schedule._children() (replaced by public attribute Schedule.children).",
    "reference",
    mem(["qiskit.pulse.Schedule", "qiskit.pulse.schedule.Schedule", "qiskit.pulse.Instruction",
         "qiskit.pulse.instructions.Instruction"], ["flatten"])
    + mem(["qiskit.pulse.Schedule", "qiskit.pulse.schedule.Schedule"], ["_children"]),
    "method_removal",
    "Before: sched.flatten()  After: from qiskit.pulse.transforms import flatten; flatten(sched). Before: sched._children()  After: sched.children",
    [N + "0.19 (upgrade)", "qiskit/pulse/schedule.py"])

add("Removed in Terra 0.19: modules qiskit.pulse.interfaces (class ScheduleComponent) and qiskit.pulse.reschedule. Verified: files exist @0.18.3, absent @0.21.0.",
    "reference", [T("qiskit.pulse.interfaces"), T("qiskit.pulse.reschedule")], "alias_removal",
    "Before: from qiskit.pulse.reschedule import X  After: from qiskit.pulse.transforms import X. ScheduleComponent: no alternative class is provided.",
    [N + "0.19 (upgrade)", "git ls-tree 0.18.3 / 0.21.0"])

add("Removed in Terra 0.19: the transform functions qiskit.pulse.transforms.align_equispaced, align_func, align_left, align_right, align_sequential (removed from transforms/__init__.py and alignments.py). The same-named builder context managers exported by qiskit.pulse remain and are NOT affected.",
    "reference",
    [T(p + n) for p in ["qiskit.pulse.transforms.", "qiskit.pulse.transforms.alignments."]
     for n in ["align_equispaced", "align_func", "align_left", "align_right", "align_sequential"]],
    "method_removal",
    "Use the AlignmentKind contexts of ScheduleBlock (pulse.build() with pulse.align_left(), ...) instead of the schedule transforms.",
    [N + "0.19 (upgrade)", "qiskit/pulse/transforms/__init__.py"],
    True, "Note says the transforms are integrated into the AlignmentKind context without a Before/After example.")

add("Removed in Terra 0.19: pulse builder functions call_schedule and call_circuit (folded into qiskit.pulse.builder.call). Verified in qiskit/pulse/builder.py @0.18.3:1648,1680 (deprecated), absent @0.21.0.",
    "reference", [T("qiskit.pulse.builder.call_schedule"), T("qiskit.pulse.builder.call_circuit")], "method_removal",
    "Before: pulse.builder.call_schedule(sched) / call_circuit(qc)  After: pulse.call(sched) / pulse.call(qc)",
    [N + "0.19 (upgrade)", "qiskit/pulse/builder.py"])

add("Removed in Terra 0.19: the qiskit.validation module (incl. SchemaValidationError). Verified: qiskit/validation/__init__.py exists @0.18.3, absent @0.21.0. The note also names `qiskit.schemas`, but at 0.18.3 qiskit/schemas only holds JSON files without an __init__.py, so it is not targeted. assemble() now raises QiskitError instead of SchemaValidationError for invalid PulseQobj input.",
    "reference", [T("qiskit.validation")], "alias_removal",
    "Use the schemas from https://github.com/Qiskit/ibm-quantum-schemas and build jsonschema validators directly.",
    [N + "0.19 (upgrade: remove-schemas)", "qiskit/validation/"])

add("Removed in Terra 0.19: qiskit.qobj.validate_qobj_against_schema (qiskit/qobj/utils.py) and qiskit.qobj.common.validator. Verified: defined @0.18.3, absent @0.21.0.",
    "reference",
    [T("qiskit.qobj.validate_qobj_against_schema"), T("qiskit.qobj.utils.validate_qobj_against_schema"),
     T("qiskit.qobj.common.validator")], "method_removal",
    "Build jsonschema validation manually from the ibm-quantum-schemas repository.",
    [N + "0.19 (upgrade)", "qiskit/qobj/utils.py, qiskit/qobj/common.py"])

add("Removed in Terra 0.19: the `validate` keyword of QasmQobj.to_dict, PulseQobj.to_dict and Qobj.to_dict (old to_dict(self, validate=False); new to_dict(self)).",
    "call",
    mem(["qiskit.qobj.QasmQobj", "qiskit.qobj.PulseQobj", "qiskit.qobj.Qobj", "qiskit.qobj.qasm_qobj.QasmQobj",
         "qiskit.qobj.pulse_qobj.PulseQobj"], ["to_dict"]),
    "optional_param_removal", "Before: qobj.to_dict(validate=True)  After: qobj.to_dict()",
    [N + "0.19 (upgrade)", "qiskit/qobj/qasm_qobj.py, qiskit/qobj/pulse_qobj.py"], filt={"keywords": ["validate"]})

add("Terra 0.19/0.20: the module qiskit/circuit/library/standard_gates/ms.py exists @0.18.3 and is gone @0.21.0, and `from .ms import MSGate` was dropped from standard_gates/__init__.py. Source contradicts the note's 'MSGate removed': MSGate is still defined (deprecated) in qiskit/circuit/library/generalized_gates/gms.py and still exported from qiskit.circuit.library at 0.21.0, so only the standard_gates paths are targeted.",
    "reference",
    [T("qiskit.circuit.library.standard_gates.ms"), T("qiskit.circuit.library.standard_gates.MSGate")],
    "alias_removal",
    "Before: from qiskit.circuit.library.standard_gates import MSGate  After: from qiskit.circuit.library import GMS (MSGate from qiskit.circuit.library still exists but is deprecated).",
    [N + "0.20 (upgrade: MSGate)", "qiskit/circuit/library/standard_gates/__init__.py"])

add("Removed in Terra 0.20: Instruction.mirror() (deprecated 0.15). Verified: qiskit/circuit/instruction.py:314 @0.18.3, absent @0.21.0.",
    "reference",
    [T("qiskit.circuit.Instruction", "mirror", uncertain=True),
     T("qiskit.circuit.instruction.Instruction", "mirror", uncertain=True)], "method_removal",
    "Before: inst.mirror()  After: inst.reverse_ops()", [N + "0.20 (upgrade)", "qiskit/circuit/instruction.py"])

add("Removed in Terra 0.20: WeightedAdder.num_ancilla_qubits (deprecated 0.16). Verified in qiskit/circuit/library/arithmetic/weighted_adder.py:207 @0.18.3, absent @0.21.0. PiecewiseLinearPauliRotations.num_ancilla_qubits is named in the note but is still inherited from FunctionalPauliRotations at 0.21.0, so it is not targeted.",
    "reference",
    mem(["qiskit.circuit.library.WeightedAdder", "qiskit.circuit.library.arithmetic.WeightedAdder",
         "qiskit.circuit.library.arithmetic.weighted_adder.WeightedAdder"], ["num_ancilla_qubits"]),
    "field_removal", "Before: adder.num_ancilla_qubits  After: adder.num_ancillas",
    [N + "0.20 (upgrade)", "qiskit/circuit/library/arithmetic/weighted_adder.py"])

add("Removed in Terra 0.20: the `reverse` constructor argument of PolynomialPauliRotations (old signature has reverse: bool = False; absent @0.21.0).",
    "call",
    [T(f, "__init__") for f in ["qiskit.circuit.library.PolynomialPauliRotations",
                                "qiskit.circuit.library.arithmetic.PolynomialPauliRotations",
                                "qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations"]],
    "optional_param_removal",
    "Before: PolynomialPauliRotations(n, coeffs, reverse=True)  After: PolynomialPauliRotations(n, coeffs).reverse_bits()",
    [N + "0.20 (upgrade)", "qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py"],
    filt={"keywords": ["reverse"]})

add("Removed in Terra 0.20: the `angle` argument of the C3SXGate and C3XGate constructors. Old: C3SXGate(label=None, ctrl_state=None, *, angle=None), C3XGate(angle=None, label=None, ctrl_state=None); new: (label=None, ctrl_state=None). C3XGate's first positional parameter was `angle`, so a positional first argument now binds to `label`; no filter is written.",
    "call",
    [T(f + g, "__init__") for f in ["qiskit.circuit.library.", "qiskit.circuit.library.standard_gates.",
                                    "qiskit.circuit.library.standard_gates.x."]
     for g in ["C3SXGate", "C3XGate"]],
    "optional_param_removal",
    "Per the note, fractional 3-controlled X gates are obtained with C3XGate.power: Before: C3XGate(angle=theta)  After: C3XGate().power(exponent).",
    [N + "0.20 (upgrade)", "qiskit/circuit/library/standard_gates/x.py @0.18.3:435,548 vs @0.21.0:482,565"],
    True, "Note points to C3XGate.power but the exponent corresponding to a given angle was not confirmed.")

add("Removed in Terra 0.20: the `pass_manager` keyword of transpile() (old signature pass_manager: Optional[PassManager] = None; absent from the @0.21.0 transpile signature).",
    "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile")],
    "optional_param_removal", "Before: transpile(circ, pass_manager=pm)  After: pm.run(circ)",
    [N + "0.20 (upgrade)", "qiskit/compiler/transpiler.py"], filt={"keywords": ["pass_manager"]})

add("Removed in Terra 0.21 (deprecated 0.18): BaseBackend, BaseJob, BaseProvider and the modules qiskit.providers.basebackend/basejob/baseprovider. Verified: files exist @0.18.3, absent @0.21.0. execute() no longer has a BaseBackend branch.",
    "reference",
    [T("qiskit.providers.BaseBackend"), T("qiskit.providers.BaseJob"), T("qiskit.providers.BaseProvider"),
     T("qiskit.providers.basebackend"), T("qiskit.providers.basejob"), T("qiskit.providers.baseprovider")],
    "class_removal",
    "Use BackendV1/BackendV2, JobV1, ProviderV1 from qiskit.providers; porting a custom backend needs the versioned interface (options, run() returning a JobV1), not a rename.",
    [N + "0.21 (upgrade)", "qiskit/providers/__init__.py"],
    True, "The versioned interfaces differ in semantics from the legacy base classes; the note gives no per-method migration.")

add("Removed in Terra 0.21: the `backend` argument (first positional or keyword) of RZXCalibrationBuilder.__init__ (deprecated 0.19); instruction_schedule_map and qubit_channel_mapping are passed directly. The class moved in 0.19 from qiskit.transpiler.passes.scheduling.calibration_creators to qiskit.transpiler.passes.calibration.builders.",
    "call",
    [T(f, "__init__") for f in ["qiskit.transpiler.passes.RZXCalibrationBuilder",
                                "qiskit.transpiler.passes.calibration.RZXCalibrationBuilder",
                                "qiskit.transpiler.passes.calibration.builders.RZXCalibrationBuilder",
                                "qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilder"]],
    "required_param_removal",
    "Before: RZXCalibrationBuilder(backend)  After: RZXCalibrationBuilder(instruction_schedule_map=backend.defaults().instruction_schedule_map, qubit_channel_mapping=backend.configuration().qubit_channel_mapping)",
    [N + "0.21 (upgrade)", "qiskit/transpiler/passes/calibration/builders.py"])

add("Removed in Terra 0.21: the `type`, `op`, `name`, `qargs`, `cargs`, `wire` kwargs of the DAGNode constructor (old DAGNode.__init__(type=None, op=None, name=None, qargs=None, cargs=None, wire=None, nid=-1); new DAGNode.__init__(nid=-1)). Op data lives on DAGOpNode(op, qargs, cargs); wire on DAGInNode/DAGOutNode.",
    "call", [T("qiskit.dagcircuit.DAGNode", "__init__"), T("qiskit.dagcircuit.dagnode.DAGNode", "__init__")],
    "required_param_removal",
    "Before: DAGNode(type='op', op=inst, qargs=q, cargs=c)  After: DAGOpNode(op=inst, qargs=q, cargs=c); DAGInNode(wire=w) / DAGOutNode(wire=w).",
    [N + "0.19 (deprecations) / 0.21 (upgrade)", "qiskit/dagcircuit/dagnode.py @0.18.3:31 vs @0.21.0:25"])

oc = ["ADAM", "AQGD", "BOBYQA", "CG", "COBYLA", "CRS", "DIRECT_L", "DIRECT_L_RAND", "ESCH", "GSLS",
      "GradientDescent", "IMFIL", "ISRES", "L_BFGS_B", "NELDER_MEAD", "NFT", "NLoptOptimizer", "Optimizer",
      "POWELL", "P_BFGS", "SciPyOptimizer", "SLSQP", "SNOBFIT", "TNC"]
add("Removed in Terra 0.21: Optimizer.optimize for all optimizers except SPSA (and QNSPSA, which inherits SPSA.optimize). Verified: `def optimize(` is defined in 12 files under qiskit/algorithms/optimizers @0.18.3; only spsa.py (and a nested helper in p_bfgs.py) @0.21.0.",
    "reference", mem(["qiskit.algorithms.optimizers." + c for c in oc], ["optimize"]), "method_removal",
    "Before: xopt, fopt, nfev = opt.optimize(num_vars, objective_function, gradient_function, variable_bounds, initial_point)  After: result = opt.minimize(fun=objective_function, x0=initial_point, jac=gradient_function, bounds=variable_bounds); xopt, fopt, nfev = result.x, result.fun, result.nfev",
    [N + "0.21 (upgrade: remove Optimizer.optimize)", "qiskit/algorithms/optimizers/"])

Pa = ["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli",
      "qiskit.quantum_info.operators.symplectic.Pauli", "qiskit.quantum_info.operators.symplectic.pauli.Pauli"]
add("Removed in Terra 0.21 (deprecated 0.17): Pauli.sgn_prod, to_spmatrix, kron, update_z, update_x, insert_paulis, append_paulis, delete_qubits, pauli_single, random. Verified in qiskit/quantum_info/operators/symplectic/pauli.py @0.18.3:749-1014, absent @0.21.0.",
    "reference",
    mem(Pa, ["sgn_prod", "to_spmatrix", "kron", "update_z", "update_x", "insert_paulis", "append_paulis",
             "delete_qubits", "pauli_single", "random"]),
    "method_removal",
    "sgn_prod -> Pauli.compose/dot; to_spmatrix -> to_matrix(sparse=True); kron -> expand (returns a new object); update_z/update_x -> set .z/.x directly; insert_paulis -> insert; append_paulis -> expand; delete_qubits -> delete; pauli_single -> Pauli('I'*index + label + 'I'*(n-index-len(label))); random -> qiskit.quantum_info.random_pauli.",
    [N + "0.21 (upgrade: Pauli methods)", "qiskit/quantum_info/operators/symplectic/pauli.py"])

add("Removed in Terra 0.21: the function pauli_group (qiskit/quantum_info/operators/pauli.py). Verified: exported from qiskit.quantum_info @0.18.3, absent @0.21.0.",
    "reference",
    [T("qiskit.quantum_info.pauli_group"), T("qiskit.quantum_info.operators.pauli_group"),
     T("qiskit.quantum_info.operators.pauli.pauli_group")], "method_removal",
    "No replacement is named in the release note.", [N + "0.21 (upgrade)", "qiskit/quantum_info/__init__.py"],
    True, "The release note names no replacement for pauli_group.")

add("Terra 0.19-0.21: execute() defaults for BackendV1 backends now come from backend.options instead of the hard-coded legacy values (shots=1024, max_credits=10, meas_level=CLASSIFIED, meas_return=AVERAGE, memory_slot_size=100), and the `memory` default changed False -> None. Confirmed by the removal of the BaseBackend branch in qiskit/execute_function.py (git diff 0.18.3 0.21.0). qobj_id, qobj_header and max_credits are also deprecated (warnings only).",
    "call", [T("qiskit.execute"), T("qiskit.execute_function.execute")], None,
    "Pass the values explicitly to keep previous behaviour, e.g. execute(qc, backend, shots=1024).",
    [N + "0.19/0.21 (upgrade: execute defaults)", "qiskit/execute_function.py"])

add("Terra 0.20: marginal_counts(result, ...) given a Result now also marginalizes the `memory` field by default (new parameter marginalize_memory=True; verified in qiskit/result/utils.py @0.21.0).",
    "call", [T("qiskit.result.marginal_counts"), T("qiskit.result.utils.marginal_counts")],
    "optional_param_addition",
    "To keep the previous behaviour: marginal_counts(result, indices, marginalize_memory=None)",
    [N + "0.20 (upgrade)", "qiskit/result/utils.py"])

add("Terra 0.21: elements of QuantumCircuit.data are now CircuitInstruction objects (operation, qubits, clbits) instead of plain 3-tuples; qubits/clbits are tuples, not lists. Indexing and unpacking still work, but isinstance(x, tuple) checks, list concatenation or in-place mutation of the bit lists break. Evidence: release note only; the CircuitInstruction class was not re-verified in the clone.",
    "read", [T("qiskit.circuit.QuantumCircuit", "data"), T("qiskit.circuit.quantumcircuit.QuantumCircuit", "data")],
    None,
    "Before: inst, qargs, cargs = qc.data[0]  After: ci = qc.data[0]; ci.operation, ci.qubits, ci.clbits (unpacking still works)",
    [N + "0.21 (upgrade: CircuitInstruction)"], True, "Only the release note was consulted for the CircuitInstruction change; source not verified.")

add("Terra 0.19/0.20: AmplitudeEstimator now inherits ABC with abstract `estimate`, and VariationalAlgorithm is an ABC with abstract initial_point getter/setter; subclasses that do not implement them can no longer be instantiated. Verified: class AmplitudeEstimator(ABC) with @abstractmethod @0.21.0 vs a plain class @0.18.3; VariationalAlgorithm(ABC) likewise.",
    "subclass",
    [T("qiskit.algorithms.AmplitudeEstimator"), T("qiskit.algorithms.amplitude_estimators.AmplitudeEstimator"),
     T("qiskit.algorithms.VariationalAlgorithm"), T("qiskit.algorithms.variational_algorithm.VariationalAlgorithm")],
    None,
    "Implement AmplitudeEstimator.estimate and VariationalAlgorithm.initial_point (getter and setter) in subclasses.",
    [N + "0.19/0.20 (upgrade)", "qiskit/algorithms/amplitude_estimators/amplitude_estimator.py, qiskit/algorithms/variational_algorithm.py"])

add("Terra 0.19: Statevector.draw(output='latex') now uses the 'ket' convention for qubit-only states, so the output changes silently.",
    "call", [T("qiskit.quantum_info.Statevector", "draw")], None,
    "The note names no switch back to the old rendering, so none is claimed.", [N + "0.19 (upgrade)"],
    True, "No way to obtain the previous latex rendering is documented; source not inspected.")

add("Terra 0.21 note: Operator/BaseOperator `*` (dot) and `@` (compose) were removed (deprecated 0.17). Operator overloads cannot be located by a name pattern.",
    "environment", None, None,
    "Before: a @ b  After: a.compose(b) or a & b. Before: a * b (dot)  After: a.dot(b)", [N + "0.21 (upgrade)"],
    True, "Not locatable: operator-overload usage has no importable name; needs type inference at repair time.")

add("Terra 0.19: `from qiskit import *` no longer imports submodules, only a selected list of names (qiskit/__init__.py sets __all__).",
    "environment", None, None, "Replace star imports with explicit imports, e.g. from qiskit import <name>.",
    [N + "0.19 (upgrade)"], True, "Not expressible as a name pattern (star import).")

add("Terra 0.19-0.21 raise minimum runtime/dependency versions: Python 3.6 dropped (>=3.7); Matplotlib >=3.3.0; retworkx 0.11.0; symengine 0.9.0; new dependencies stevedore and (py3.7) shared-memory38; jsonschema/fastjsonschema and python-constraint (CSPLayout, now extra `csp-layout`) no longer required; a Rust compiler is needed to build from source.",
    "environment", None, None,
    "Upgrade Python/Matplotlib/symengine; install qiskit-terra[csp-layout] if CSPLayout is used.",
    [N + "0.19/0.20/0.21 (upgrade)"], False, "")

add("Terra 0.20: QISKIT_PARALLEL defaults to TRUE on Linux with Python 3.9; StochasticSwap results differ for the same seed (Rust rewrite); preset pass-manager defaults changed (VF2Layout at levels 1-3, Sabre at level 3, conditional TimeUnitConversion). Behavioural, not locatable.",
    "environment", None, None,
    "Set QISKIT_PARALLEL=FALSE to restore single-process behaviour; pass layout_method/routing_method explicitly to pin transpiler behaviour.",
    [N + "0.19/0.20 (upgrade)"], False, "")

json.dump({"breaking_changes": bcs}, open("bc_final_list.json", "w"), indent=2)
print(len(bcs))
