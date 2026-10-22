import json,sys
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def members(fqns,names,unc=False):
    return [T(f,m,unc) for f in fqns for m in names]
def add(desc,ref,bct,typ,targets,adapt,flt=None,req="",moduleName=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if flt: co["argFilters"]=flt
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bct,"Changed_object":co,
                "Adaptation_method":adapt,"RequireInfo":req,"RequireInfoFlag":bool(req)})
N="releasenotes/notes/"
DAG=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]

add("Qiskit Terra 0.21.0: DAGNode no longer accepts the `type`, `op`, `name`, `qargs`, `cargs` and `wire` constructor arguments (0.18.3: `DAGNode.__init__(self, type=None, op=None, name=None, qargs=None, cargs=None, wire=None, nid=-1)`; 0.21.0: `__init__(self, nid=-1)`). The kwargs and attributes were deprecated in 0.19.0; `op`/`qargs`/`cargs` now live only on DAGOpNode and `wire` only on DAGInNode/DAGOutNode.",
 [N+"0.19/dag_node_to_op_in_out_node-af2cf9c3e7686285.yaml",N+"0.21/remove-dagnode-deprecations-30703a2156d52b8a.yaml","PR #7902 (d692bb74a)","source: qiskit/dagcircuit/dagnode.py at 0.18.3 and 0.21.0"],
 "optional_param_removal","call",
 [T("qiskit.dagcircuit.DAGNode","__init__"),T("qiskit.dagcircuit.dagnode.DAGNode","__init__")],
 "Before: DAGNode(type='op', op=op, qargs=qargs, cargs=cargs)  After: DAGOpNode(op, qargs, cargs); for wires use DAGInNode(wire) / DAGOutNode(wire) (signatures at 0.21.0: DAGOpNode(op, qargs=(), cargs=()), DAGInNode(wire), DAGOutNode(wire)).")

add("Qiskit Terra 0.21.0: DAGCircuit.apply_operation_back and apply_operation_front lost the `condition` argument (deprecated in 0.15.0). 0.18.3: `apply_operation_back(self, op, qargs=None, cargs=None, condition=None)`, `apply_operation_front(self, op, qargs, cargs, condition=None)`; 0.21.0: `(self, op, qargs=(), cargs=())`.",
 [N+"0.19/dag_node_to_op_in_out_node-af2cf9c3e7686285.yaml","source: qiskit/dagcircuit/dagcircuit.py at both tags"],
 "optional_param_removal","call",members(DAG,["apply_operation_back","apply_operation_front"]),
 "Before: dag.apply_operation_back(op, qargs, cargs, condition=(creg, 1))  After: op.c_if(creg, 1); dag.apply_operation_back(op, qargs, cargs) (Instruction.c_if, per the 0.19 upgrade note).")

add("Qiskit Terra 0.20/0.21: DAGCircuit.compose lost the `edge_map` parameter (deprecated in 0.14.0). 0.18.3: `compose(self, other, edge_map=None, qubits=None, clbits=None, front=False, inplace=True)`; 0.21.0: `compose(self, other, qubits=None, clbits=None, front=False, inplace=True)`. Because `edge_map` was the 2nd positional parameter, positional callers passing qubits as the 3rd argument also shift.",
 [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml","source: qiskit/dagcircuit/dagcircuit.py at both tags"],
 "optional_param_removal","call",members(DAG,["compose"]),
 "Before: dag.compose(other, edge_map={q_old: q_new})  After: dag.compose(other, qubits=[...], clbits=[...]) where the lists give the bits of `dag` that `other`'s bits map onto, in order.")

add("Qiskit Terra 0.19.0 removed DAGCircuit.extend_back, compose_back, twoQ_gates and threeQ_or_more_gates (deprecated in 0.13.0). All four exist at 0.18.3 and are absent at 0.21.0.",
 [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml","source: qiskit/dagcircuit/dagcircuit.py at both tags"],
 "method_removal","reference",members(DAG,["extend_back","compose_back","twoQ_gates","threeQ_or_more_gates"]),
 "extend_back / compose_back -> dag.compose(other); twoQ_gates() -> dag.two_qubit_ops(); threeQ_or_more_gates() -> dag.multi_qubit_ops() (per the 0.19 upgrade note).")

add("Qiskit Terra 0.19.0: the `u` keyword (deprecated in 0.14.0 in favour of `unitary_matrix`) was removed from SingleQubitUnitary.__init__ and from QuantumCircuit.squ. 0.18.3: `SingleQubitUnitary.__init__(self, unitary_matrix, mode='ZYZ', up_to_diagonal=False, u=None)` and `squ(self, unitary_matrix, qubit, mode, up_to_diagonal, *, u=None)`; both absent at 0.21.0.",
 [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml","source: qiskit/extensions/quantum_initializer/squ.py at both tags"],
 "optional_param_removal","call",
 [T("qiskit.extensions.SingleQubitUnitary","__init__"),T("qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary","__init__"),T("qiskit.circuit.QuantumCircuit","squ")],
 "Before: qc.squ(u=matrix, qubit=0)  After: qc.squ(unitary_matrix=matrix, qubit=0) (or pass the matrix positionally); same for SingleQubitUnitary(unitary_matrix=matrix).")

add("Qiskit Terra 0.19.0: `QuantumCircuit.assign_parameters(..., param_dict=...)` and `QuantumCircuit.bind_parameters(..., value_dict=...)` keywords (deprecated in 0.17.0) were removed. At 0.18.3 the signatures were `assign_parameters(self, parameters, inplace=False, param_dict=None)` and `bind_parameters(self, values, value_dict=None)`; at 0.21.0 neither extra parameter exists.",
 [N+"0.19/remove-deprecated-assign-parameters-args-9712d7d01e82c390.yaml","source: qiskit/circuit/quantumcircuit.py at both tags"],
 "optional_param_removal","call",
 members(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"],["assign_parameters","bind_parameters"]),
 "Before: qc.assign_parameters(param_dict={p: 1.0})  After: qc.assign_parameters({p: 1.0}) or parameters={p: 1.0}; Before: qc.bind_parameters(value_dict={p: 1.0})  After: qc.bind_parameters({p: 1.0}) or values={p: 1.0}.",
 req="")

qn="qiskit.qasm.node."
add("Qiskit Terra 0.19.0: unused arguments were removed from the qasm()/latex()/real() methods of the QASM node classes (the note names `proc` and `nested_scope`; the source shows the removed names are `prec` and `nested_scope`). Verified for BinaryOp.qasm(prec,nested_scope)->qasm(), BinaryOp.latex/real, External.qasm/latex, Id.qasm/latex, Int.qasm/latex, Prefix.qasm/latex/real. The note's list is not exhaustive for every node class, so only the classes confirmed in source are targeted.",
 [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml","source: qiskit/qasm/node/*.py at both tags"],
 "optional_param_removal","call",
 [T(qn+"binaryop.BinaryOp",m) for m in ("qasm","latex","real")]+[T(qn+"external.External",m) for m in ("qasm","latex")]+[T(qn+"id.Id",m) for m in ("qasm","latex")]+[T(qn+"intnode.Int",m) for m in ("qasm","latex")]+[T(qn+"prefix.Prefix",m) for m in ("qasm","latex","real")],
 "Drop the `prec` / `nested_scope` arguments: node.qasm(prec=15) -> node.qasm(); node.latex(prec, nested_scope) -> node.latex() (Id.latex keeps `nested_scope`).",
 req="Other node classes' qasm(prec=...) also lost `prec` in source but were not enumerated; their targets are not listed.")

PI=["qiskit.pulse.instructions.Instruction","qiskit.pulse.instructions.instruction.Instruction"]
add("Qiskit Terra 0.19.0 removed the deprecated parameter-assignment and flatten methods from pulse classes: Instruction.assign_parameters (and assign), Channel.assign, ParametricPulse.assign / assign_parameters (Gaussian, GaussianSquare, Drag, Constant), Pulse/Waveform.assign_parameters, Instruction.flatten and Schedule.flatten. Present at 0.18.3, absent at 0.21.0 (flatten now `qiskit.pulse.transforms.canonicalization.flatten(program)`).",
 [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml","source: qiskit/pulse/{instructions/instruction,channels,library/parametric_pulses,library/pulse,library/waveform,schedule}.py at both tags"],
 "method_removal","reference",
 members(PI,["assign","assign_parameters","flatten"])+members(["qiskit.pulse.channels.Channel"],["assign"])
 +members(["qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses.ParametricPulse","qiskit.pulse.library.Gaussian","qiskit.pulse.library.GaussianSquare","qiskit.pulse.library.Drag","qiskit.pulse.library.Constant"],["assign","assign_parameters"])
 +members(["qiskit.pulse.library.Waveform","qiskit.pulse.library.waveform.Waveform","qiskit.pulse.library.pulse.Pulse"],["assign_parameters"])
 +members(["qiskit.pulse.Schedule","qiskit.pulse.schedule.Schedule"],["flatten"]),
 "Assign parameters on the program: schedule.assign_parameters({param: value}) (Schedule/ScheduleBlock); Before: schedule.flatten()  After: from qiskit.pulse.transforms import flatten; flatten(schedule).")

SB=["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"]
add("Qiskit Terra 0.19.0 removed the timeslot-related members from ScheduleBlock (timeslots, start_time, stop_time, ch_start_time, ch_stop_time, shift, insert); all exist on ScheduleBlock at 0.18.3 and not at 0.21.0. Convert to a Schedule first (qiskit.pulse.transforms.target_qobj_transform) to get timing information.",
 [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml","source: qiskit/pulse/schedule.py at both tags"],
 "method_removal","reference",members(SB,["timeslots","start_time","stop_time","ch_start_time","ch_stop_time","shift","insert"]),
 "Timing data is only available after conversion to a Schedule: sched = qiskit.pulse.transforms.target_qobj_transform(block); sched.start_time etc.",
 req="Release note gives no Before/After code for the conversion; the target_qobj_transform suggestion comes from the note's wording ('available after it is transformed to a Schedule') and was not confirmed against a PR.")

add("Qiskit Terra 0.19.0 removed the modules qiskit.pulse.reschedule and qiskit.pulse.interfaces (and thereby ScheduleComponent). Both files exist at 0.18.3 and are gone at 0.21.0.",
 [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml","git ls-tree 0.21.0 qiskit/pulse"],
 "class_removal","reference",[T("qiskit.pulse.reschedule"),T("qiskit.pulse.interfaces"),T("qiskit.pulse.interfaces.ScheduleComponent")],
 "Before: from qiskit.pulse.reschedule import ...  After: from qiskit.pulse.transforms import ...; no replacement is provided for ScheduleComponent.")

add("Qiskit Terra 0.19.0 removed the alignment transform functions qiskit.pulse.transforms.align_equispaced/align_func/align_left/align_right/align_sequential and the builder functions qiskit.pulse.builder.call_schedule / call_circuit (present in 0.18.3, absent in 0.21.0; note that qiskit.pulse.builder.align_* context managers remain).",
 [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml","source: qiskit/pulse/transforms/alignments.py, qiskit/pulse/builder.py at both tags"],
 "method_removal","reference",
 [T("qiskit.pulse.transforms."+n) for n in ("align_equispaced","align_func","align_left","align_right","align_sequential")]+[T("qiskit.pulse.transforms.alignments."+n) for n in ("align_equispaced","align_func","align_left","align_right","align_sequential")]+[T("qiskit.pulse.builder.call_schedule"),T("qiskit.pulse.builder.call_circuit")],
 "Before: pulse.builder.call_schedule(sched) / call_circuit(circ)  After: pulse.builder.call(sched) / call(circ). Alignment transforms are replaced by the AlignmentKind contexts of ScheduleBlock (e.g. `with pulse.align_left():`).")

OPT=["ADAM","AQGD","BOBYQA","CG","COBYLA","GSLS","GradientDescent","IMFIL","L_BFGS_B","NELDER_MEAD","NFT","P_BFGS","POWELL","SLSQP","SciPyOptimizer","SNOBFIT","TNC","CRS","DIRECT_L","DIRECT_L_RAND","ESCH","ISRES","Optimizer"]
add("Qiskit Terra 0.21.0 removed `optimize` from the Optimizer base class and every optimizer in qiskit.algorithms.optimizers except SPSA (and QNSPSA, which inherits it). `minimize` is the replacement; its return is an OptimizerResult/scipy result, not the (x, fun, nfev) tuple.",
 [N+"0.19/optimizer-minimize-5a5a1e9d67db441a.yaml",N+"0.21/remove-deprecated-optimizer-methods-d580a07112ccaa2d.yaml","PR #8123 (cbb64ed26)","source: qiskit/algorithms/optimizers/*.py at both tags"],
 "method_removal","reference",members(["qiskit.algorithms.optimizers."+o for o in OPT],["optimize"]),
 "Before: xopt, fopt, nfev = optimizer.optimize(num_vars, objective_function, gradient_function, variable_bounds, initial_point)  After: result = optimizer.minimize(fun=objective_function, x0=initial_point, jac=gradient_function, bounds=variable_bounds); xopt, fopt, nfev = result.x, result.fun, result.nfev.")

add("Qiskit Terra 0.21.0 removed the legacy providers BaseBackend, BaseJob and BaseProvider (deprecated in 0.18.0): the modules qiskit/providers/{basebackend,basejob,baseprovider}.py exist at 0.18.3 and are gone at 0.21.0, and qiskit.providers no longer exports the names.",
 [N+"0.21/remove-basebackend-7beac0abd17144fe.yaml","PR #7886 (ad4283eef)","source: qiskit/providers/__init__.py at both tags"],
 "class_removal","reference",
 [T("qiskit.providers."+n) for n in ("BaseBackend","BaseJob","BaseProvider","basebackend","basejob","baseprovider")],
 "Subclass/use the versioned interfaces instead: BaseBackend -> BackendV1/BackendV2, BaseJob -> JobV1, BaseProvider -> ProviderV1 (per the 0.21 upgrade note); the semantics differ (e.g. run() takes circuits rather than a Qobj), so the port depends on the client.",
 req="Note names the replacement classes but gives no per-method migration; BackendV1/V2 differ in interface.")

RZX=["qiskit.transpiler.passes.RZXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.calibration.RZXCalibrationBuilder","qiskit.transpiler.passes.calibration.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.calibration.builders.RZXCalibrationBuilder","qiskit.transpiler.passes.calibration.builders.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilder","qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilderNoEcho"]
add("Qiskit Terra 0.21.0: the RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho constructors no longer take `backend` (0.18.3: `__init__(self, backend)`; 0.21.0: `__init__(self, instruction_schedule_map=None, qubit_channel_mapping=None)`, raising QiskitError if either is None). Old import paths still resolve through DeprecationWarning shims (calibration_creators.py), so only the call breaks.",
 [N+"0.19/deprecate-backend-rzx-cal-build-8eda1526725d7e7d.yaml",N+"0.21/remove-basebackend-7beac0abd17144fe.yaml","source: qiskit/transpiler/passes/{scheduling/calibration_creators,calibration/builders}.py"],
 "required_param_removal","call",[T(r,"__init__") for r in RZX],
 "Before: RZXCalibrationBuilder(backend)  After: inst_map = backend.defaults().instruction_schedule_map; channel_map = backend.configuration().qubit_channel_mapping; RZXCalibrationBuilder(instruction_schedule_map=inst_map, qubit_channel_mapping=channel_map). For BackendV2: inst_map = backend.instruction_schedule_map; channel_map = {bit: backend.drive_channel(bit) for bit in range(backend.num_qubits)}.")

P=["qiskit.quantum_info.Pauli","qiskit.quantum_info.operators.Pauli","qiskit.quantum_info.operators.symplectic.Pauli","qiskit.quantum_info.operators.symplectic.pauli.Pauli"]
add("Qiskit Terra 0.21.0 removed deprecated Pauli methods sgn_prod, to_spmatrix, kron, update_z, update_x, insert_paulis, append_paulis, delete_qubits, pauli_single and random, and the function pauli_group (all deprecated in 0.17). All exist in qiskit/quantum_info/operators/symplectic/pauli.py at 0.18.3 and not at 0.21.0; pauli_group is exported by qiskit.quantum_info at 0.18.3 only.",
 [N+"0.21/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml","PR #8070 (8455c9f45)","source: pauli.py and quantum_info/__init__.py at both tags"],
 "method_removal","reference",
 members(P,["sgn_prod","to_spmatrix","kron","update_z","update_x","insert_paulis","append_paulis","delete_qubits","pauli_single","random"])+[T("qiskit.quantum_info.pauli_group"),T("qiskit.quantum_info.operators.pauli_group")],
 "sgn_prod -> Pauli.compose/dot; to_spmatrix() -> to_matrix(sparse=True); kron -> expand (returns a new object); update_z/update_x -> set .z/.x directly; insert_paulis -> insert; append_paulis -> expand; delete_qubits -> delete; pauli_single -> Pauli('I'*index + label + 'I'*(n-index-len(label))); random -> qiskit.quantum_info.random_pauli.")

VQE=["qiskit.algorithms.VQE","qiskit.algorithms.minimum_eigen_solvers.VQE","qiskit.algorithms.minimum_eigen_solvers.vqe.VQE"]
add("Qiskit Terra 0.19/0.20 removed deprecated VQE members: the `sort_parameters_by_name` constructor argument (0.19; no alternative), and methods get_optimal_cost, get_optimal_circuit, get_optimal_vector, optimal_params (0.20), plus HamiltonianPhaseEstimationResult.most_likely_phase. All were present at 0.18.3 and are absent at 0.21.0. (PhaseEstimationResult.most_likely_phase is NOT removed in source, although the 0.20 note lists it.)",
 [N+"0.19/add-getters-and-setters-for-vqe-edc753591b368980.yaml",N+"0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml","source: qiskit/algorithms/minimum_eigen_solvers/vqe.py and phase_estimators at both tags"],
 "method_removal","reference",
 members(VQE,["get_optimal_cost","get_optimal_circuit","get_optimal_vector","optimal_params"])+[T("qiskit.algorithms.HamiltonianPhaseEstimationResult","most_likely_phase"),T("qiskit.algorithms.phase_estimators.hamiltonian_phase_estimation_result.HamiltonianPhaseEstimationResult","most_likely_phase")],
 "Use the result object returned by VQE.compute_minimum_eigenvalue (eigenvalue, optimal_parameters, optimal_point, optimal_value) in place of get_optimal_*/optimal_params; HamiltonianPhaseEstimationResult.most_likely_phase -> .phase.",
 req="The Before/After for the VQE getters is taken from the deprecation messages; not re-read from the PR.")

add("Qiskit Terra 0.19.0 removed the `sort_parameters_by_name` keyword from the VQE constructor (0.18.3 signature had `sort_parameters_by_name: Optional[bool] = None`; removed at 0.21.0, no alternative).",
 [N+"0.19/add-getters-and-setters-for-vqe-edc753591b368980.yaml","source: vqe.py at both tags"],
 "optional_param_removal","call",[T(v,"__init__") for v in VQE],
 "Delete the argument; parameter ordering now follows the natural (sorted) order.",
 flt={"keywords":["sort_parameters_by_name"]})

add("Qiskit Terra 0.20.0 removed the `pass_manager` keyword of `transpile` (deprecated in 0.13.0). 0.18.3 signature has `pass_manager: Optional[PassManager] = None`; absent at 0.21.0.",
 [N+"0.20/remove-deprecated-pass-manager-dc1dddbd7dcd866f.yaml","PR #7679 (0fc885b47)","source: qiskit/compiler/transpiler.py at both tags"],
 "optional_param_removal","call",
 [T("qiskit.transpile"),T("qiskit.compiler.transpile"),T("qiskit.compiler.transpiler.transpile")],
 "Before: transpile(circuit, pass_manager=pm)  After: pm.run(circuit).",
 flt={"keywords":["pass_manager"]})

add("Qiskit Terra 0.20.0 removed the module qiskit.circuit.library.probability_distributions and the classes UniformDistribution, NormalDistribution and LogNormalDistribution (deprecated since 0.17). They exist at 0.18.3 (exported by qiskit.circuit.library) and the directory is gone at 0.21.0; the classes now live in qiskit-finance.",
 [N+"0.20/remove_probability_distributions-d30bd77f0f2b9570.yaml","PR #7562 (9c89b074f)","git ls-tree 0.21.0 qiskit/circuit/library"],
 "class_removal","reference",
 [T("qiskit.circuit.library."+n) for n in ("UniformDistribution","NormalDistribution","LogNormalDistribution","probability_distributions")]+[T("qiskit.circuit.library.probability_distributions."+n) for n in ("UniformDistribution","NormalDistribution","LogNormalDistribution")],
 "Before: from qiskit.circuit.library import NormalDistribution  After: from qiskit_finance.circuit.library import NormalDistribution (requires installing qiskit-finance; same for UniformDistribution, LogNormalDistribution).")

add("Qiskit Terra 0.20.0 removed the standard_gates version of MSGate (qiskit/circuit/library/standard_gates/ms.py) which is not exported by qiskit.circuit.library.standard_gates at 0.21.0. NOTE: a deprecated MSGate still exists in generalized_gates/gms.py and is still exported from qiskit.circuit.library at 0.21.0, contrary to the release note, so only the standard_gates paths are targeted.",
 [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml","source: standard_gates/__init__.py and generalized_gates/gms.py at both tags"],
 "alias_removal","reference",[T("qiskit.circuit.library.standard_gates.MSGate"),T("qiskit.circuit.library.standard_gates.ms")],
 "Before: from qiskit.circuit.library.standard_gates import MSGate  After: from qiskit.circuit.library import GMS (GMS(num_qubits, theta) builds the equivalent global MS gate; or import MSGate from qiskit.circuit.library).")

add("Qiskit Terra 0.20.0 removed Instruction.mirror (use reverse_ops) and the num_ancilla_qubits method of PiecewiseLinearPauliRotations and WeightedAdder (use num_ancillas), deprecated in 0.15/0.16. All present at 0.18.3, absent at 0.21.0 (other classes keep their own num_ancilla_qubits).",
 [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml","source: instruction.py, piecewise_linear_pauli_rotations.py, weighted_adder.py at both tags"],
 "method_removal","reference",
 [T("qiskit.circuit.Instruction","mirror"),T("qiskit.circuit.instruction.Instruction","mirror")]+members(["qiskit.circuit.library.PiecewiseLinearPauliRotations","qiskit.circuit.library.WeightedAdder"],["num_ancilla_qubits"]),
 "Before: inst.mirror()  After: inst.reverse_ops(); Before: adder.num_ancilla_qubits  After: adder.num_ancillas.")

add("Qiskit Terra 0.20.0 removed the `reverse` constructor argument of PolynomialPauliRotations (0.18.3: `reverse: bool = False`; absent at 0.21.0) and the `angle` argument of the C3XGate/C3SXGate constructors (0.18.3: `C3XGate.__init__(label, ctrl_state, *, angle)` / `__new__(cls, angle=None, label=None, ctrl_state=None)`; 0.21.0: `(label=None, ctrl_state=None)`). C3XGate previously took `angle` as its first positional parameter.",
 [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml","source: polynomial_pauli_rotations.py, standard_gates/x.py at both tags"],
 "optional_param_removal","call",
 [T("qiskit.circuit.library.PolynomialPauliRotations","__init__"),T("qiskit.circuit.library.C3XGate","__init__"),T("qiskit.circuit.library.C3SXGate","__init__"),T("qiskit.circuit.library.standard_gates.C3XGate","__init__"),T("qiskit.circuit.library.standard_gates.C3SXGate","__init__")],
 "Before: PolynomialPauliRotations(n, coeffs, reverse=True)  After: circ = PolynomialPauliRotations(n, coeffs); circ.reverse_bits(); Before: C3XGate(angle=a)  After: C3XGate().power(a).")

add("Qiskit Terra 0.19.0 removed qiskit.schemas and qiskit.validation (deprecated in 0.17.0) and qiskit.qobj.validate_qobj_against_schema / qiskit.qobj.common.validator, and the `validate` keyword of QasmQobj.to_dict and PulseQobj.to_dict. At 0.18.3 these exist; at 0.21.0 the directories and `qiskit/qobj/__init__` export are gone. jsonschema/fastjsonschema are no longer requirements.",
 [N+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml","PR #6558 (0c2f3446e)","git ls-tree 0.21.0 qiskit/schemas qiskit/validation"],
 "alias_removal","reference",
 [T("qiskit.schemas"),T("qiskit.validation"),T("qiskit.qobj.validate_qobj_against_schema"),T("qiskit.qobj.utils.validate_qobj_against_schema"),T("qiskit.qobj.common.validator")],
 "Build validators yourself from the schema files in https://github.com/Qiskit/ibm-quantum-schemas (per the release note).")

add("Qiskit Terra 0.19.0: the `validate` keyword of QasmQobj.to_dict and PulseQobj.to_dict was removed (0.18.3: `to_dict(self, validate=False)`; 0.21.0: `to_dict(self)`).",
 [N+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml","source: qiskit/qobj/qasm_qobj.py, pulse_qobj.py at both tags"],
 "optional_param_removal","call",
 [T("qiskit.qobj.QasmQobj","to_dict"),T("qiskit.qobj.PulseQobj","to_dict")],
 "Drop validate=True and validate the dict against the schemas from the ibm-quantum-schemas repository if validation is still needed.",
 flt={"keywords":["validate"]})

add("Qiskit Terra 0.20.0 made AmplitudeEstimator and (0.20) VariationalAlgorithm abstract base classes (0.18.3: plain classes; 0.21.0: `AmplitudeEstimator(ABC)` with abstract `estimate`, `VariationalAlgorithm(ABC)` with abstract `initial_point` getter and setter). Subclasses missing those members now fail on instantiation.",
 [N+"0.20/fix-algorithms-7f1b969e5b2447f9.yaml",N+"0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml","source: amplitude_estimator.py, variational_algorithm.py at both tags"],
 None,"subclass",[T("qiskit.algorithms.AmplitudeEstimator"),T("qiskit.algorithms.amplitude_estimators.AmplitudeEstimator"),T("qiskit.algorithms.amplitude_estimators.amplitude_estimator.AmplitudeEstimator"),T("qiskit.algorithms.VariationalAlgorithm"),T("qiskit.algorithms.variational_algorithm.VariationalAlgorithm")],
 "Implement `estimate` in AmplitudeEstimator subclasses; implement both the `initial_point` property getter and setter in VariationalAlgorithm subclasses.")

add("Qiskit Terra 0.19.0 changed the default objective of BIPMapping from 'depth' to 'balanced' (0.18.3: `__init__(self, coupling_map, objective='depth', ...)`; 0.21.0: `objective='balanced'`). Callers relying on the default now get different layouts.",
 [N+"0.19/add-gate-error-objective-00a96f75055d1526.yaml","source: qiskit/transpiler/passes/routing/bip_mapping.py at both tags"],
 "default_value_change","call",
 [T("qiskit.transpiler.passes.BIPMapping","__init__"),T("qiskit.transpiler.passes.routing.BIPMapping","__init__"),T("qiskit.transpiler.passes.routing.bip_mapping.BIPMapping","__init__")],
 "Before: BIPMapping(coupling_map)  After (to keep old behaviour): BIPMapping(coupling_map, objective='depth').",
 flt={"omits":[{"name":"objective","position":1}]})

add("Qiskit Terra 0.20.0: qiskit.result.marginal_counts now also marginalizes the `memory` field of a Result (new parameter `marginalize_memory: Optional[bool] = True`, absent at 0.18.3). Callers relying on memory staying untouched must pass marginalize_memory=None.",
 [N+"0.20/marginal_counts_act_on_memory-0a9b58d0b95046dd.yaml","source: qiskit/result/utils.py at both tags"],
 "default_value_change","call",
 [T("qiskit.result.marginal_counts"),T("qiskit.result.utils.marginal_counts")],
 "To keep the old behaviour: marginal_counts(result, indices, marginalize_memory=None).",
 flt={"omits":[{"name":"marginalize_memory","position":4}]})

add("Qiskit Terra 0.19.0: `execute` with a BackendV1 backend now takes the defaults for shots, max_credits, meas_level, meas_return and memory_slot_size from the backend's options instead of the legacy fixed values (e.g. 1024 shots). The signature (all default None) is unchanged at both tags, so this is a behaviour change only.",
 [N+"0.19/execute-fix-108e835dc4f4593d.yaml","source: qiskit/execute_function.py at both tags"],
 None,"call",[T("qiskit.execute"),T("qiskit.execute_function.execute")],
 "If the old defaults are needed, pass them explicitly: execute(qc, backend, shots=1024, ...) or backend.set_options(shots=1024).")

add("Qiskit Terra 0.19.0: the `name` attribute of SingleQubitUnitary changed from 'unitary' to 'squ' (squ.py: super().__init__('unitary', 1, ...) at 0.18.3, ('squ', 1, ...) at 0.21.0); code comparing the name, or looking it up in a basis/instruction set, breaks.",
 [N+"0.19/squ-gate-name-785b7896300a92ef.yaml"],
 None,"read",[T("qiskit.extensions.SingleQubitUnitary","name"),T("qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary","name")],
 "Compare against 'squ' instead of 'unitary' (for QuantumCircuit.squ-produced gates).",
 )

add("Environment: Qiskit Terra 0.20.0 dropped Python 3.6 (setup.py python_requires '>=3.6' at 0.18.3, '>=3.7' at 0.21.0).",
 [N+"0.20/drop-python3.6-support-45ecc9e1832934cd.yaml","setup.py at both tags"],None,"environment",None,"Run on Python >= 3.7.")
add("Environment: python-constraint is no longer an install requirement at 0.21.0 (it moved to the `csp-layout-pass` extra); CSPLayout needs it installed explicitly. jsonschema and fastjsonschema also left the requirement list (requirements.txt diff).",
 [N+"0.21/constraint-optional-b6a2b2ee21211ccd.yaml","requirements.txt/setup.py diff 0.18.3..0.21.0"],None,"environment",None,
 "Add `qiskit-terra[csp-layout-pass]` or install python-constraint when using CSPLayout; install jsonschema yourself if client code imported it expecting qiskit to provide it.")
add("Environment: minimum Matplotlib raised from 2.1 to 3.3 (setup.py visualization extra), retworkx >= 0.11.0, symengine >= 0.9, scipy >= 1.5, new core dependency stevedore >= 3.0.0.",
 [N+"0.19/mpl-bump-33a1240266e66508.yaml",N+"0.20/bump-retworkx-0.11.0-97db170ae39cacf8.yaml",N+"0.20/bump-symengine-8ca362f5b9fef199.yaml","requirements.txt diff"],None,"environment",None,
 "Ensure the environment satisfies the new minimum versions.")

json.dump({"breaking_changes":bcs},open(sys.argv[1],"w"),indent=2)
print(len(bcs))
