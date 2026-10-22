import json
bcs=[]
N="releasenotes/notes/"
def bc(desc, ref, bt, typ, targets=None, adapt="", req=False, reqinfo="", filt=None, **kw):
    o={"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bt,
       "Changed_object":{"type":typ},"Adaptation_method":adapt,"RequireInfoFlag":req,"RequireInfo":reqinfo}
    if targets is not None: o["Changed_object"]["targets"]=targets
    if filt: o["Changed_object"]["argFilters"]=filt
    o["Changed_object"].update(kw)
    bcs.append(o)
def T(fqn,member=None,u=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(u)
    return d
def members(fqns,names,u=False): return [T(f,m,u) for f in fqns for m in names]

DAG=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
bc("Terra 0.19: DAGCircuit.extend_back, compose_back, twoQ_gates and threeQ_or_more_gates were removed (deprecated since 0.13). Verified: defined in dagcircuit.py at 0.18.3, absent at 0.21.0.",
   [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml (upgrade)"],"method_removal","reference",
   members(DAG,["extend_back","compose_back","twoQ_gates","threeQ_or_more_gates"],True),
   "Before: dag.extend_back(other) / dag.compose_back(other) -> After: dag.compose(other). Before: dag.twoQ_gates() -> After: dag.two_qubit_ops(). Before: dag.threeQ_or_more_gates() -> After: dag.multi_qubit_ops().")
bc("Terra 0.19: the edge_map parameter of DAGCircuit.compose was removed; it was the second positional parameter, so positional callers also break (compose(self, other, edge_map=None, qubits=None, clbits=None, front=False, inplace=True) at 0.18.3 vs compose(self, other, qubits=None, clbits=None, front=False, inplace=True) at 0.21.0). Use qubits/clbits lists giving positional order.",
   [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml (upgrade)"],"optional_param_removal","call",
   members(DAG,["compose"]),
   "Before: dag.compose(other, edge_map={q_other: q_self}) -> After: dag.compose(other, qubits=[q_self...], clbits=[c_self...]) (lists in the positional order of other's bits). No official mechanical translation of the dict; depends on client mapping.")
bc("Terra 0.19: the condition parameter was removed from DAGCircuit.apply_operation_back (old: (op, qargs=None, cargs=None, condition=None); new: (op, qargs=(), cargs=())) and apply_operation_front (old: (op, qargs, cargs, condition=None); new: (op, qargs=(), cargs=())). Positional callers passing a 4th argument also break.",
   [N+"0.19/dag_node_to_op_in_out_node-af2cf9c3e7686285.yaml (upgrade)"],"optional_param_removal","call",
   members(DAG,["apply_operation_back","apply_operation_front"]),
   "Before: dag.apply_operation_back(op, qargs, cargs, condition=cond) -> After: op.condition = cond (or op.c_if(creg, val)); dag.apply_operation_back(op, qargs, cargs).")
bc("Terra 0.19: the param_dict argument of QuantumCircuit.assign_parameters and the value_dict argument of QuantumCircuit.bind_parameters were removed (deprecated 0.17). Verified: assign_parameters(self, parameters, inplace=False, param_dict=None) with @deprecate_arguments at 0.18.3; no param_dict parameter at 0.21.0.",
   [N+"0.19/remove-deprecated-assign-parameters-args-9712d7d01e82c390.yaml (upgrade)"],"optional_param_removal","call",
   members(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"],["assign_parameters","bind_parameters"]),
   "Before: qc.assign_parameters(param_dict=d) -> After: qc.assign_parameters(parameters=d). Before: qc.bind_parameters(value_dict=d) -> After: qc.bind_parameters(values=d).",
   filt={"keywords":["param_dict"]} if False else None)
SQU=["qiskit.extensions.SingleQubitUnitary","qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary"]
bc("Terra 0.19: the deprecated keyword u of the SingleQubitUnitary constructor and of QuantumCircuit.squ was removed (squ.py: __init__(self, unitary_matrix, mode='ZYZ', up_to_diagonal=False, u=None) at 0.18.3, no u at 0.21.0). Use unitary_matrix.",
   [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml (upgrade)"],"optional_param_removal","call",
   [T(SQU[0],"__init__"),T(SQU[1],"__init__"),T("qiskit.circuit.QuantumCircuit","squ"),T("qiskit.circuit.quantumcircuit.QuantumCircuit","squ")],
   "Before: SingleQubitUnitary(u=m) / qc.squ(u=m, qubit) -> After: SingleQubitUnitary(unitary_matrix=m) or positional; qc.squ(m, qubit).",
   filt={"keywords":["u"]})
bc("Terra 0.19: SingleQubitUnitary.name changed from 'unitary' to 'squ' (squ.py super().__init__('unitary', ...) at 0.18.3, 'squ' at 0.21.0). Code that compares gate names or looks up 'unitary' in basis gates/counts for this gate changes.",
   [N+"0.19/squ-gate-name-785b7896300a92ef.yaml (upgrade)"],None,"read",
   [T(SQU[0],"name"),T(SQU[1],"name")],
   "Before: gate.name == 'unitary' -> After: gate.name == 'squ' for SingleQubitUnitary gates (UnitaryGate keeps 'unitary').")
bc("Terra 0.20: Instruction.mirror() was removed (deprecated 0.15). Verified absent in instruction.py at 0.21.0.",
   [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (upgrade)"],"method_removal","reference",
   members(["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"],["mirror"],True),
   "Before: inst.mirror() -> After: inst.reverse_ops().")
bc("Terra 0.20: num_ancilla_qubits() was removed from PiecewiseLinearPauliRotations and WeightedAdder (still present on other classes such as PolynomialPauliRotations at 0.21.0). Verified: defined in piecewise_linear_pauli_rotations.py and weighted_adder.py at 0.18.3, not at 0.21.0.",
   [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (upgrade)"],"method_removal","reference",
   members(["qiskit.circuit.library.PiecewiseLinearPauliRotations","qiskit.circuit.library.arithmetic.PiecewiseLinearPauliRotations","qiskit.circuit.library.arithmetic.piecewise_linear_pauli_rotations.PiecewiseLinearPauliRotations","qiskit.circuit.library.WeightedAdder","qiskit.circuit.library.arithmetic.WeightedAdder","qiskit.circuit.library.arithmetic.weighted_adder.WeightedAdder"],["num_ancilla_qubits"],True),
   "Before: obj.num_ancilla_qubits -> After: obj.num_ancillas.")
bc("Terra 0.20: the reverse argument of the PolynomialPauliRotations constructor was removed (reverse: bool = False at 0.18.3 polynomial_pauli_rotations.py; absent at 0.21.0).",
   [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (upgrade)"],"optional_param_removal","call",
   [T("qiskit.circuit.library.PolynomialPauliRotations","__init__"),T("qiskit.circuit.library.arithmetic.PolynomialPauliRotations","__init__"),T("qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations","__init__")],
   "Before: PolynomialPauliRotations(n, coeffs, basis, reverse=True) -> After: PolynomialPauliRotations(n, coeffs, basis).reverse_bits() (note reverse_bits returns a new circuit).")
bc("Terra 0.20: the angle argument of the C3XGate and C3SXGate constructors was removed (C3XGate.__init__(label, ctrl_state, *, angle=None) and C3SXGate.__init__(angle=None, label=None, ctrl_state=None) at 0.18.3; no angle at 0.21.0). For C3SXGate angle was the first positional parameter, so positional label callers shift.",
   [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml (upgrade)"],"optional_param_removal","call",
   [T(f,"__init__") for f in ["qiskit.circuit.library.C3XGate","qiskit.circuit.library.standard_gates.C3XGate","qiskit.circuit.library.standard_gates.x.C3XGate","qiskit.circuit.library.C3SXGate","qiskit.circuit.library.standard_gates.C3SXGate","qiskit.circuit.library.standard_gates.x.C3SXGate"]],
   "Before: C3XGate(angle=a) -> After: C3XGate().power(a/pi) per release note (use C3XGate.power for fractional gates); confirm the exact scaling from the gate's power() implementation.",
   req=True,reqinfo="Release note says to use C3XGate.power but gives no exact angle-to-exponent conversion; the translation was not verified against source.")
TP=["qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile","qiskit.transpile"]
bc("Terra 0.19: the pass_manager keyword of transpile() was removed (deprecated 0.13). Verified: pass_manager: Optional[PassManager] = None in the signature at 0.18.3, absent at 0.21.0.",
   [N+"0.19/remove-deprecated-pass-manager-dc1dddbd7dcd866f.yaml (upgrade)"],"optional_param_removal","call",
   [T(f) for f in TP],
   "Before: transpile(circ, pass_manager=pm) -> After: pm.run(circ).",
   filt={"keywords":["pass_manager"]})
bc("Terra 0.20/0.21: transpile() gained a new parameter inst_map as the 4th parameter, ahead of coupling_map (signature at 0.18.3: circuits, backend, basis_gates, coupling_map, ...; at 0.21.0: circuits, backend, basis_gates, inst_map, coupling_map, ...). Callers passing coupling_map or later parameters positionally silently bind to the wrong parameter. Only calls with 4 or more arguments can be affected (no argFilter written: the transformer requires a maxArgs with minArgs and no upper bound is evidence-backed).",
   ["git diff 0.18.3 0.21.0 -- qiskit/compiler/transpiler.py"],"param_reordering","call",
   [T(f) for f in TP],
   "Before: transpile(circ, backend, basis, cmap) -> After: transpile(circ, backend, basis, coupling_map=cmap); pass later parameters by keyword.",
   )
bc("Terra 0.19-0.21: default transpile / preset pass manager behaviour changed: optimization_level 3 now defaults to SabreSwap/SabreLayout (instead of StochasticSwap/DenseLayout); levels 1-3 run VF2Layout first and levels 2-3 no longer use TrivialLayout/CSPLayout by default; TimeUnitConversion is no longer run unconditionally; StochasticSwap results differ for a fixed seed. Output circuits (layout, swaps, depth) can silently change. Not checked at function-body level beyond the release notes.",
   [N+"0.19/sabre-opt-lvl3-default-550924470d683112.yaml",N+"0.20/vf2layout-preset-passmanager-db46513a24e79aa9.yaml",N+"0.19/add-contains_instruction-pass-dcad5f1978ee1e24.yaml",N+"0.20/multithreaded-stochastic-swap-6c2f13d7bd566284.yaml"],None,"call",
   [T(f) for f in TP]+[T("qiskit.execute"),T("qiskit.execute_function.execute"),T("qiskit.transpiler.preset_passmanagers.level_0_pass_manager"),T("qiskit.transpiler.preset_passmanagers.level_1_pass_manager"),T("qiskit.transpiler.preset_passmanagers.level_2_pass_manager"),T("qiskit.transpiler.preset_passmanagers.level_3_pass_manager")],
   "Pin the old behaviour where needed: transpile(..., optimization_level=3, routing_method='stochastic', layout_method='dense'); layout_method='trivial' to request a trivial layout.")
bc("Terra 0.19: execute() with a BackendV1 backend now takes defaults for shots, max_credits, meas_level, meas_return and memory_slot_size from the backend's options instead of the legacy fixed defaults (e.g. 1024 shots). Calls relying on the defaults can behave differently.",
   [N+"0.19/execute-fix-108e835dc4f4593d.yaml (upgrade)"],"default_value_change","call",
   [T("qiskit.execute"),T("qiskit.execute_function.execute")],
   "Pass shots/meas_level/etc. explicitly to keep a fixed value, or set backend options.",
   filt=None)
for n,fq in []: pass
bc("Terra 0.20: the ABC-less BaseBackend, BaseJob and BaseProvider classes (qiskit.providers.basebackend / basejob / baseprovider, also importable from qiskit.providers and the qiskit root) were removed (deprecated 0.18). Verified: modules exist at 0.18.3, absent at 0.21.0.",
   [N+"0.20/remove-basebackend-7beac0abd17144fe.yaml (upgrade)"],"class_removal","reference",
   [T(x) for x in ["qiskit.providers.basebackend","qiskit.providers.basejob","qiskit.providers.baseprovider","qiskit.providers.BaseBackend","qiskit.providers.BaseJob","qiskit.providers.BaseProvider","qiskit.BaseBackend","qiskit.BaseJob","qiskit.BaseProvider"]],
   "Before: class MyBackend(BaseBackend) -> After: subclass qiskit.providers.BackendV1 or BackendV2; BaseJob -> JobV1; BaseProvider -> ProviderV1. The new interfaces have different abstract methods, so the port is not mechanical.",
   req=True,reqinfo="The release note names the versioned replacement classes but the abstract-method differences were not mapped; the fix depends on the client's provider/backend implementation.")
RZX=["qiskit.transpiler.passes.RZXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.calibration.RZXCalibrationBuilder","qiskit.transpiler.passes.calibration.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.calibration.builders.RZXCalibrationBuilder","qiskit.transpiler.passes.calibration.builders.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilder","qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilderNoEcho"]
bc("Terra 0.20: the backend argument of the RZXCalibrationBuilder constructor was removed; it takes instruction_schedule_map and qubit_channel_mapping instead (calibration_creators.py __init__(self, backend) at 0.18.3; calibration/builders.py __init__(self, instruction_schedule_map=None, qubit_channel_mapping=None) at 0.21.0). The old import path calibration_creators still exists as a deprecated shim.",
   [N+"0.20/remove-basebackend-7beac0abd17144fe.yaml (upgrade)",N+"0.19/deprecate-backend-rzx-cal-build-8eda1526725d7e7d.yaml"],"required_param_removal","call",
   [T(x,"__init__") if False else T(x) for x in RZX],
   "Before: RZXCalibrationBuilder(backend) -> After: RZXCalibrationBuilder(instruction_schedule_map=backend.defaults().instruction_schedule_map, qubit_channel_mapping=backend.configuration().qubit_channel_mapping).")
PA=["qiskit.quantum_info.Pauli","qiskit.quantum_info.operators.Pauli","qiskit.quantum_info.operators.symplectic.Pauli","qiskit.quantum_info.operators.symplectic.pauli.Pauli"]
bc("Terra 0.20: deprecated Pauli methods sgn_prod, to_spmatrix, kron, update_z, update_x, insert_paulis, append_paulis, delete_qubits, pauli_single and random were removed. Verified: defined in symplectic/pauli.py at 0.18.3, absent at 0.21.0.",
   [N+"0.20/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml (upgrade)"],"method_removal","reference",
   members(PA,["sgn_prod","to_spmatrix","update_z","update_x","insert_paulis","append_paulis","delete_qubits","pauli_single"],True)+members(PA,["kron","random"]),
   "sgn_prod -> Pauli.compose/dot; to_spmatrix -> to_matrix(sparse=True); kron -> expand (returns a new object); update_z/update_x -> set .z/.x directly; insert_paulis -> insert; append_paulis -> expand; delete_qubits -> delete; pauli_single -> Pauli('I'*index + label + 'I'*(n-index-len(label))); random -> qiskit.quantum_info.random_pauli.")
bc("Terra 0.20: the function pauli_group was removed from qiskit.quantum_info (defined in quantum_info/operators/pauli.py at 0.18.3; absent at 0.21.0).",
   [N+"0.20/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml (upgrade)"],"method_removal","reference",
   [T("qiskit.quantum_info.pauli_group"),T("qiskit.quantum_info.operators.pauli_group"),T("qiskit.quantum_info.operators.pauli.pauli_group")],
   "No replacement named in the release note.",req=True,reqinfo="The release note gives no replacement for pauli_group.")
OPT=["ADAM","AQGD","BOBYQA","CG","COBYLA","CRS","DIRECT_L","DIRECT_L_RAND","ESCH","GSLS","GradientDescent","IMFIL","ISRES","L_BFGS_B","NELDER_MEAD","NFT","NLoptOptimizer","Optimizer","P_BFGS","POWELL","SLSQP","SNOBFIT","SciPyOptimizer","TNC"]
bc("Terra 0.20: Optimizer.optimize was removed from the Optimizer base class and all its subclasses except SPSA (and QNSPSA), replaced by minimize (optimizer.py: def optimize at 0.18.3, only minimize at 0.21.0). minimize returns an OptimizerResult instead of a (x, fun, nfev) tuple and takes (fun, x0, jac, bounds).",
   [N+"0.20/remove-deprecated-optimizer-methods-d580a07112ccaa2d.yaml (upgrade)",N+"0.19/optimizer-minimize-5a5a1e9d67db441a.yaml"],"method_removal","reference",
   [T("qiskit.algorithms.optimizers."+c,"optimize",c in ("Optimizer",)) for c in OPT]+[T("qiskit.algorithms.optimizers.optimizer.Optimizer","optimize",True)],
   "Before: xopt, fopt, nfev = opt.optimize(num_vars, objective_function, gradient_function, variable_bounds, initial_point) -> After: result = opt.minimize(fun=objective_function, x0=initial_point, jac=gradient_function, bounds=variable_bounds); xopt, fopt, nfev = result.x, result.fun, result.nfev.")
VQ=["qiskit.algorithms.VQE","qiskit.algorithms.minimum_eigen_solvers.VQE","qiskit.algorithms.minimum_eigen_solvers.vqe.VQE"]
bc("Terra 0.19/0.20: VQE removed get_optimal_cost, get_optimal_circuit, get_optimal_vector and optimal_params (deprecated 0.18) and the sort_parameters_by_name constructor argument. Verified in vqe.py at both tags.",
   [N+"0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml",N+"0.19/add-getters-and-setters-for-vqe-edc753591b368980.yaml"],"method_removal","reference",
   members(VQ,["get_optimal_cost","get_optimal_circuit","get_optimal_vector","optimal_params"],True)+[T(f,"__init__") for f in VQ],
   "Use the VQEResult returned by compute_minimum_eigenvalue (result.optimal_value, result.optimal_point, result.optimal_parameters); there is no replacement for sort_parameters_by_name.",
   req=True,reqinfo="The notes do not give exact Before->After per removed method; the VQEResult attribute mapping was not verified. The __init__ target also matches ordinary VQE constructions (no argFilters because sort_parameters_by_name evidence is unverified positionally).")
PE=["qiskit.algorithms.HamiltonianPhaseEstimationResult","qiskit.algorithms.phase_estimators.HamiltonianPhaseEstimationResult","qiskit.algorithms.phase_estimators.hamiltonian_phase_estimation_result.HamiltonianPhaseEstimationResult"]
bc("Terra 0.20: most_likely_phase was removed from HamiltonianPhaseEstimationResult (defined in hamiltonian_phase_estimation_result.py at 0.18.3, absent at 0.21.0). The release note also lists PhaseEstimationResult.most_likely_phase, but source at 0.21.0 still defines it (phase_estimation_result.py:76), so that part is NOT a confirmed removal and is not targeted.",
   [N+"0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml"],"method_removal","reference",
   members(PE,["most_likely_phase"],True),
   "Use the phase property of the result.",req=True,reqinfo="Release note names PhaseEstimationResult.most_likely_phase too but source at 0.21.0 still has it; only the Hamiltonian class is targeted. Replacement 'phase' is taken from the removed method's docstring only, not otherwise verified.")
bc("Terra 0.19: the deprecated qiskit.schemas and qiskit.validation modules were removed; qiskit.qobj.validate_qobj_against_schema and qiskit.qobj.common.validator were removed; the validate kwarg of QasmQobj/PulseQobj/Qobj.to_dict was removed. Verified: qiskit/schemas and validation files exist at 0.18.3 and are gone at 0.21.0; qobj/utils.py validate_qobj_against_schema is gone.",
   [N+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml (upgrade)"],"alias_removal","reference",
   [T("qiskit.schemas"),T("qiskit.validation"),T("qiskit.qobj.validate_qobj_against_schema"),T("qiskit.qobj.utils.validate_qobj_against_schema"),T("qiskit.qobj.common.validator")],
   "Build jsonschema validators from the Qiskit/ibm-quantum-schemas repository files; drop validate= arguments.")
bc("Terra 0.19: the validate keyword of QasmQobj.to_dict, PulseQobj.to_dict and Qobj.to_dict was removed (to_dict(self, validate=False) at 0.18.3 pulse_qobj.py; no validate at 0.21.0).",
   [N+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml (upgrade)"],"optional_param_removal","call",
   [T(f,"to_dict") for f in ["qiskit.qobj.QasmQobj","qiskit.qobj.PulseQobj","qiskit.qobj.Qobj"]],
   "Before: qobj.to_dict(validate=True) -> After: qobj.to_dict().")
bc("Terra 0.19: assemble() now raises QiskitError instead of SchemaValidationError for invalid PulseQobj parameters.",
   [N+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml (upgrade)"],None,"call",
   [T("qiskit.assemble"),T("qiskit.compiler.assemble")],
   "Before: except SchemaValidationError -> After: except QiskitError.")
bc("Terra 0.19: removal of deprecated pulse APIs: qiskit.pulse.reschedule module, qiskit.pulse.interfaces.ScheduleComponent, pulse builder call_schedule/call_circuit, and the qiskit.pulse.transforms align_left/right/sequential/equispaced/func functions. Verified: present at 0.18.3, absent at 0.21.0 (the pulse.builder align_* context managers remain).",
   [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (upgrade)"],"alias_removal","reference",
   [T(x) for x in ["qiskit.pulse.reschedule","qiskit.pulse.interfaces","qiskit.pulse.interfaces.ScheduleComponent","qiskit.pulse.builder.call_schedule","qiskit.pulse.builder.call_circuit","qiskit.pulse.transforms.align_left","qiskit.pulse.transforms.align_right","qiskit.pulse.transforms.align_sequential","qiskit.pulse.transforms.align_equispaced","qiskit.pulse.transforms.align_func","qiskit.pulse.transforms.alignments.align_left","qiskit.pulse.transforms.alignments.align_right","qiskit.pulse.transforms.alignments.align_sequential","qiskit.pulse.transforms.alignments.align_equispaced","qiskit.pulse.transforms.alignments.align_func"]],
   "reschedule -> qiskit.pulse.transforms; call_schedule/call_circuit -> pulse.builder.call; align_* transforms -> use alignment contexts (pulse.align_left() etc. in a ScheduleBlock). ScheduleComponent: no replacement.")
bc("Terra 0.19: pulse methods removed: Instruction.flatten/assign, Channel.assign, ParametricPulse.assign/assign_parameters, Schedule.flatten, Schedule._children (now the public .children attribute). Verified: defined at 0.18.3, absent at 0.21.0 (Schedule.flatten and pulse.transforms.flatten function: transforms.canonicalization.flatten exists).",
   [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml (upgrade)"],"method_removal","reference",
   members(["qiskit.pulse.Schedule","qiskit.pulse.schedule.Schedule"],["flatten","_children"],True)
   +members(["qiskit.pulse.instructions.Instruction","qiskit.pulse.Instruction","qiskit.pulse.instructions.instruction.Instruction"],["flatten","assign"],True)
   +members(["qiskit.pulse.channels.Channel"],["assign"])
   +members(["qiskit.pulse.Gaussian","qiskit.pulse.GaussianSquare","qiskit.pulse.Drag","qiskit.pulse.Constant","qiskit.pulse.library.Gaussian","qiskit.pulse.library.GaussianSquare","qiskit.pulse.library.Drag","qiskit.pulse.library.Constant","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses.ParametricPulse"],["assign","assign_parameters"]),
   "flatten -> qiskit.pulse.transforms.canonicalization.flatten(program); assign on operands -> assign parameters on the Schedule/ScheduleBlock; Schedule._children -> Schedule.children.",
   req=True,reqinfo="Schedule.assign_parameters remains valid; ParametricPulse.assign_parameters member targets may false-match unrelated receivers. Legacy pulse drawer kwargs and ScheduleBlock timeslot attributes (timeslots, start_time, stop_time, ch_start_time, ch_stop_time, shift, insert) are not enumerated: they share names with surviving Schedule members and the ScheduleBlock removal was not confirmed from source.")
bc("Terra 0.19: the probability_distributions module of qiskit.circuit.library (UniformDistribution, NormalDistribution, LogNormalDistribution) was removed and moved to qiskit-finance. Verified: files exist at 0.18.3, gone at 0.21.0.",
   [N+"0.19/remove_probability_distributions-d30bd77f0f2b9570.yaml (upgrade)"],"class_removal","reference",
   [T(x) for x in ["qiskit.circuit.library.probability_distributions","qiskit.circuit.library.UniformDistribution","qiskit.circuit.library.NormalDistribution","qiskit.circuit.library.LogNormalDistribution"]],
   "Before: from qiskit.circuit.library import NormalDistribution -> After: from qiskit_finance.circuit.library.probability_distributions import NormalDistribution (requires qiskit-finance).")
bc("Terra 0.20: MSGate module qiskit.circuit.library.standard_gates.ms was removed. The release note says MSGate was removed, but source at 0.21.0 still defines MSGate in generalized_gates/gms.py and exports it from qiskit.circuit.library, so only the standard_gates.ms path is confirmed gone.",
   [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml","git ls-tree 0.21.0"],"alias_removal","reference",
   [T("qiskit.circuit.library.standard_gates.ms"),T("qiskit.circuit.library.standard_gates.MSGate")],
   "Before: from qiskit.circuit.library.standard_gates import MSGate -> After: from qiskit.circuit.library import GMS (GMS(num_qubits, theta)).")
DN=["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.dagnode.DAGNode"]
bc("Terra 0.20: DAGNode no longer accepts the type, op, name, qargs, cargs and wire kwargs and no longer has those attributes (DAGNode.__init__(self, type=None, op=None, name=None, qargs=None, cargs=None, wire=None, nid=-1) at 0.18.3; __init__(self, nid=-1) at 0.21.0). They live on DAGOpNode (op, qargs, cargs) and DAGInNode/DAGOutNode (wire).",
   [N+"0.20/remove-dagnode-deprecations-30703a2156d52b8a.yaml (upgrade)"],"optional_param_removal","call",
   [T(x) for x in DN],
   "Before: DAGNode(type='op', op=op, qargs=q, cargs=c) -> After: DAGOpNode(op, qargs=q, cargs=c); DAGNode(type='in', wire=w) -> DAGInNode(w); 'out' -> DAGOutNode(w).")
bc("Terra 0.20: attributes type, op, qargs, cargs and wire were removed from the generic DAGNode (see DAGOpNode/DAGInNode/DAGOutNode).",
   [N+"0.20/remove-dagnode-deprecations-30703a2156d52b8a.yaml (upgrade)"],"field_removal","read",
   members(DN,["type","op","qargs","cargs","wire"]),
   "Access op/qargs/cargs only on DAGOpNode and wire only on DAGInNode/DAGOutNode.")
bc("Terra 0.20: the elements of QuantumCircuit.data changed from plain (Instruction, [Qubit], [Clbit]) 3-tuples to CircuitInstruction objects whose qubits/clbits are tuples, not lists. Indexing and unpacking still work; list-specific operations on the qubits/clbits element, or tuple identity/equality checks, can break. Verified: class CircuitInstruction absent at 0.18.3, present in quantumcircuitdata.py at 0.21.0.",
   [N+"0.21/change-instruction-data-scalar-81f2066ca2435933.yaml (upgrade)"],"attribute_type_change","read",
   members(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"],["data"]),
   "Before: inst, qargs, cargs = qc.data[0] (still works) -> After (preferred): ci = qc.data[0]; ci.operation, ci.qubits, ci.clbits.")
bc("Terra 0.21: the definition (matrix convention) of XXPlusYYGate changed, so circuits using it produce different unitaries. Details are only in PR #7949, not read.",
   [N+"0.21/xxplusyy-convention-e181e74271a9e9e1.yaml (upgrade)","https://github.com/Qiskit/qiskit-terra/pull/7949"],None,"reference",
   [T("qiskit.circuit.library.XXPlusYYGate"),T("qiskit.circuit.library.standard_gates.XXPlusYYGate"),T("qiskit.circuit.library.standard_gates.xx_plus_yy.XXPlusYYGate")],
   "Re-derive the angle/beta parameters for the new convention; exact mapping is in the upstream PR.",
   req=True,reqinfo="Exact old-to-new convention mapping lives in PR #7949 (not fetched); no migration verified.")
bc("Terra 0.21: PauliEvolutionGate.name is now always 'PauliEvolution' (pauli_evolution.py super().__init__(name='PauliEvolution', ...) at 0.21.0); the operator description moved to .label.",
   [N+"0.21/paulievo-classname-c0f002d519c45e42.yaml (upgrade)"],None,"read",
   [T("qiskit.circuit.library.PauliEvolutionGate","name"),T("qiskit.circuit.library.PauliEvolutionGate","label"),T("qiskit.circuit.library.evolution.PauliEvolutionGate","name"),T("qiskit.circuit.library.pauli_evolution.PauliEvolutionGate","name")],
   "Before: gate.name (contained operators) -> After: gate.label.")
bc("Terra 0.20: AmplitudeEstimator and VariationalAlgorithm now inherit from ABC. Subclasses must implement estimate (AmplitudeEstimator) and the initial_point getter and setter (VariationalAlgorithm), otherwise instantiation raises TypeError. Verified: class AmplitudeEstimator(ABC) / VariationalAlgorithm(ABC) at 0.21.0.",
   [N+"0.20/fix-algorithms-7f1b969e5b2447f9.yaml",N+"0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml"],"base_class_removal" if False else None,"subclass",
   [T(x) for x in ["qiskit.algorithms.AmplitudeEstimator","qiskit.algorithms.amplitude_estimators.AmplitudeEstimator","qiskit.algorithms.amplitude_estimators.amplitude_estimator.AmplitudeEstimator","qiskit.algorithms.VariationalAlgorithm","qiskit.algorithms.variational_algorithm.VariationalAlgorithm"]],
   "Implement the abstract methods (estimate; initial_point property getter and setter) in each subclass.")
bc("Terra 0.20: marginal_counts() on a Result now also marginalizes the memory field by default (new parameter marginalize_memory=True at 0.21.0 result/utils.py; absent at 0.18.3). Pass marginalize_memory=None for the old behaviour.",
   [N+"0.20/marginal_counts_act_on_memory-0a9b58d0b95046dd.yaml (upgrade)"],"default_value_change","call",
   [T("qiskit.result.marginal_counts"),T("qiskit.result.utils.marginal_counts")],
   "Before: marginal_counts(result, indices) -> After (old behaviour): marginal_counts(result, indices, marginalize_memory=None).",
   filt={"omits":[{"name":"marginalize_memory","position":4}]})
bc("Terra 0.20: HoareOptimizer now raises MissingOptionalLibraryError (an ImportError and QiskitError) instead of TranspilerError when z3 is unavailable (hoare_opt.py at both tags).",
   [N+"0.20/lazy-dependency-checkers-d1f3ce7a14383484.yaml (upgrade)"],None,"call",
   [T("qiskit.transpiler.passes.HoareOptimizer"),T("qiskit.transpiler.passes.optimization.HoareOptimizer"),T("qiskit.transpiler.passes.optimization.hoare_opt.HoareOptimizer")],
   "Before: except TranspilerError -> After: except MissingOptionalLibraryError.")
bc("Terra 0.19/0.20: BIPMapping default objective changed from 'depth' to 'balanced' (bip_mapping.py: objective='depth' at 0.18.3, 'balanced' at 0.21.0). The coupling_map is the first parameter and objective the second.",
   [N+"0.19/add-gate-error-objective-00a96f75055d1526.yaml (upgrade)"],"default_value_change","call",
   [T(x) for x in ["qiskit.transpiler.passes.BIPMapping","qiskit.transpiler.passes.routing.BIPMapping","qiskit.transpiler.passes.routing.bip_mapping.BIPMapping"]],
   "Before: BIPMapping(coupling_map) -> After (old behaviour): BIPMapping(coupling_map, objective='depth').",
   filt={"omits":[{"name":"objective","position":1}]})
bc("Terra 0.19: circuit_drawer / QuantumCircuit.draw with the latex option now save to the format of the file extension (previously always PNG) and raise ValueError for unknown extensions; Statevector.draw('latex') now uses the ket convention for qubit-only states; random_circuit output changes for a fixed seed. Behaviour-only changes, call-site conditions not confirmed from the function bodies.",
   [N+"0.19/added-multiformat-support-b5d3c7c7c1536951.yaml",N+"0.19/draw-statevector-in-ket-notation-0726959d1f6ea3ce.yaml",N+"0.19/random-shift-38532a7321cd8313.yaml"],None,"call",
   [T("qiskit.visualization.circuit_drawer"),T("qiskit.circuit.random.random_circuit"),T("qiskit.circuit.random.utils.random_circuit"),T("qiskit.quantum_info.Statevector","draw"),T("qiskit.quantum_info.states.Statevector","draw")],
   "For stable random circuits save them with qiskit.qpy_serialization.dump/load; pass an explicit file extension to drawers; use output='latex' variants explicitly for statevector drawing.",
   req=True,reqinfo="Changes are behavioural only; function bodies not diffed here, release-note evidence only.")
bc("Terra 0.20: the QPY format version emitted by qpy.dump is now 5 (QPY_VERSION=5 at 0.21.0, absent from common.py at 0.18.3) and is not readable by older loaders. Also the ParametricPulse library classes became SymbolicPulse subclasses.",
   [N+"0.20/fix-qpy-controlled-gates-e653cbeee067f90b.yaml",N+"0.21/add-serializable-parametric-pulse-31490c4d2cc49ec6.yaml"],None,"environment",
   None,"Load QPY files with a Terra new enough to read version 5, or regenerate them.")
bc("Environment: Python 3.6 support dropped (>=3.7); Matplotlib minimum raised from 2.1.0 to 3.3.0; retworkx >=0.11.0, symengine >=0.9.0, stevedore added as dependency; shared-memory38 required on Python 3.7; python-constraint (CSPLayout) and jsonschema/fastjsonschema removed from requirements; QISKIT_PARALLEL now defaults to TRUE on Python 3.9 Linux; Rust compiler needed to build from source.",
   [N+"0.19/drop-python3.6-support-45ecc9e1832934cd.yaml",N+"0.19/mpl-bump-33a1240266e66508.yaml",N+"0.20/bump-symengine-8ca362f5b9fef199.yaml",N+"0.20/bump-retworkx-0.11.0-97db170ae39cacf8.yaml",N+"0.19/unitary-synthesis-plugin-a5ec21a1906149fa.yaml",N+"0.20/constraint-optional-b6a2b2ee21211ccd.yaml",N+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml"],None,"environment",
   None,"Run on Python >=3.7 with matplotlib>=3.3.0; install python-constraint (qiskit-terra[csp-layout]) if CSPLayout is used; declare jsonschema directly if code imported it relying on Terra.")
bc("Terra 0.19: `from qiskit import *` no longer imports submodules; it binds only the names in qiskit.__all__ (no __all__ at 0.18.3; list of 14 names at 0.21.0). Code relying on star-imported submodules (e.g. `circuit`, `quantum_info`) raises NameError. Not locatable by a name pattern.",
   [N+"0.19/7274-6f57628a7995a461.yaml (upgrade)","qiskit/__init__.py"],None,"environment",
   None,"Replace `from qiskit import *` by explicit imports (from qiskit import <name>).")
bc("Not-locatable removals recorded without patterns: deprecated kwargs (proc, nested_scope, prec) of qasm()/latex()/real() on qiskit.qasm.node classes (confirmed removed in binaryop.py/id.py but the full class set was not enumerated); Qubit/Clbit/AncillaQubit now define __slots__ (no arbitrary attributes); Gate.params no longer accepts np.ndarray; legacy pulse drawer args on Waveform/Schedule/ScheduleBlock.draw.",
   [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml",N+"0.20/bit-slots-17d6649872da0440.yaml",N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml",N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"],None,"environment",
   None,"Not determined.",req=True,reqinfo="Set of affected classes/arguments not enumerated into targets; no pattern emitted.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
