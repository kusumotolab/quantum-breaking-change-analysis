import json
bcs=[]
N="releasenotes/notes/"
def add(desc,ref,bt,typ,targets=None,adapt="",req=False,reqinfo="",**extra):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    co.update(extra)
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bt,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfo":reqinfo,"RequireInfoFlag":req})
def T(fqns,member=None,unc=False):
    out=[]
    for f in fqns:
        t={"fqn":f,"member":member}
        if member: t["uncertain"]=bool(unc)
        out.append(t)
    return out
def TM(fqns,members,unc=False):
    return [x for m in members for x in T(fqns,m,unc)]
VQE=["qiskit.algorithms.VQE","qiskit.algorithms.minimum_eigen_solvers.VQE","qiskit.algorithms.minimum_eigen_solvers.vqe.VQE"]
DAG=["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]
QC=["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
SQU=["qiskit.extensions.SingleQubitUnitary","qiskit.extensions.quantum_initializer.SingleQubitUnitary","qiskit.extensions.quantum_initializer.squ.SingleQubitUnitary"]
INST=["qiskit.pulse.Instruction","qiskit.pulse.instructions.Instruction","qiskit.pulse.instructions.instruction.Instruction"]

add("Terra 0.19: the `sort_parameters_by_name` constructor argument of VQE (deprecated in 0.18) is removed; source: absent from VQE.__init__ at 0.21.0, present at 0.18.3.",
 [N+"0.19/add-getters-and-setters-for-vqe-edc753591b368980.yaml"],"optional_param_removal","call",T(VQE,"__init__"),
 "Before: VQE(ansatz, sort_parameters_by_name=True) -> After: VQE(ansatz). The note states no alternative; parameter ordering is now the natural sort order.")
add("Terra 0.19: the deprecated `condition` argument of DAGCircuit.apply_operation_back/apply_operation_front is removed (0.21.0 signature is (op, qargs=(), cargs=())). Set the condition on the instruction with Instruction.c_if instead.",
 [N+"0.19/dag_node_to_op_in_out_node-af2cf9c3e7686285.yaml"],"optional_param_removal","call",TM(DAG,["apply_operation_back","apply_operation_front"],True),
 "Before: dag.apply_operation_back(op, qargs, cargs, condition=cond) -> After: op.c_if(*cond); dag.apply_operation_back(op, qargs, cargs). Note: qargs/cargs also became optional with () defaults.")
add("Terra 0.19: DAGCircuit.extend_back, compose_back, twoQ_gates and threeQ_or_more_gates are removed (all absent at 0.21.0).",
 [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml"],"method_removal","reference",TM(DAG,["extend_back","compose_back","twoQ_gates","threeQ_or_more_gates"],True),
 "extend_back / compose_back -> DAGCircuit.compose; twoQ_gates() -> two_qubit_ops(); threeQ_or_more_gates() -> multi_qubit_ops() (per the release note).")
add("Terra 0.19: the `edge_map` argument of DAGCircuit.compose is removed; it was the second positional parameter, so positional callers of qubits/clbits shift too (0.21.0: compose(other, qubits=None, clbits=None, front=False, inplace=True)).",
 [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml"],"optional_param_removal","call",T(DAG,"compose"),
 "Before: dag.compose(other, edge_map={...}) -> After: dag.compose(other, qubits=[...], clbits=[...]) giving the positional order of bits to compose onto.")
add("Terra 0.19: the `u` keyword (deprecated alias) of SingleQubitUnitary's constructor is removed (0.21.0: __init__(unitary_matrix, mode, up_to_diagonal)).",
 [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml"],"optional_param_removal","call",T(SQU,"__init__"),
 "Before: SingleQubitUnitary(u=mat) -> After: SingleQubitUnitary(mat) or SingleQubitUnitary(unitary_matrix=mat).")
add("Terra 0.19: the `u` keyword of QuantumCircuit.squ is removed (0.21.0 signature squ(self, unitary_matrix, qubit, mode, up_to_diagonal)).",
 [N+"0.19/deprecation-cleanup-3d3e203e2d6e6f31.yaml"],"optional_param_removal","call",T(QC,"squ"),
 "Before: qc.squ(u=mat, qubit=0) -> After: qc.squ(mat, 0) or qc.squ(unitary_matrix=mat, qubit=0).")
add("Terra 0.19: SingleQubitUnitary gate `name` changed from 'unitary' to 'squ' (0.21.0 squ.py: super().__init__('squ', ...)); code matching on the name 'unitary' (counts, basis gates, filters) silently changes.",
 [N+"0.19/squ-gate-name-785b7896300a92ef.yaml"],None,"read",T(SQU,"name"),
 "Before: gate.name == 'unitary' -> After: gate.name == 'squ'.")
add("Terra 0.19: the deprecated `param_dict` argument of QuantumCircuit.assign_parameters and `value_dict` of QuantumCircuit.bind_parameters are removed (absent at 0.21.0).",
 [N+"0.19/remove-deprecated-assign-parameters-args-9712d7d01e82c390.yaml"],"optional_param_removal","call",TM(QC,["assign_parameters","bind_parameters"]),
 "Before: qc.assign_parameters(param_dict=d) / qc.bind_parameters(value_dict=d) -> After: qc.assign_parameters(parameters=d) / qc.bind_parameters(values=d).")
add("Terra 0.19: removed pulse APIs: Instruction.assign, Channel.assign, ParametricPulse.assign/assign_parameters, Instruction.flatten, Schedule.flatten, Schedule._children, ScheduleBlock timeslots/start_time/stop_time/ch_start_time/ch_stop_time/shift/insert. Source: Instruction.flatten and Schedule.flatten/_children absent at 0.21.0; ScheduleBlock keeps no timeslots (Schedule.timeslots remains).",
 [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"],"method_removal","reference",
 TM(INST,["assign","flatten"],True)+TM(["qiskit.pulse.Schedule","qiskit.pulse.schedule.Schedule"],["flatten","_children"],True)
 +TM(["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"],["timeslots","start_time","stop_time","ch_start_time","ch_stop_time","shift","insert"])
 +TM(["qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses.ParametricPulse"],["assign","assign_parameters"],True),
 "Assign parameters on the program (Schedule/ScheduleBlock.assign_parameters), not on instructions/channels/pulses; flatten via qiskit.pulse.transforms.canonicalization.flatten(schedule); Schedule._children -> Schedule.children.",
 True,"Channel.assign (qiskit.pulse.channels.Channel subclasses) and the removal of ScheduleBlock timeslot members were taken from the note; Channel base class has no public entry point, so not targeted. The ScheduleBlock members start_time/shift/insert etc. are generic names and may also match Schedule-typed code only if the receiver is traced.")
add("Terra 0.19: qiskit.pulse.interfaces (ScheduleComponent) and qiskit.pulse.reschedule modules are removed (files absent at 0.21.0).",
 [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"],"alias_removal","reference",
 [{"fqn":"qiskit.pulse.interfaces","member":None},{"fqn":"qiskit.pulse.reschedule","member":None}],
 "qiskit.pulse.reschedule -> qiskit.pulse.transforms. ScheduleComponent has no replacement class.")
add("Terra 0.19: pulse alignment transforms align_equispaced, align_func, align_left, align_right, align_sequential are removed from qiskit.pulse.transforms (absent in alignments.py at 0.21.0; the pulse.builder context managers of the same names remain).",
 [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"],"method_removal","reference",
 [{"fqn":f"qiskit.pulse.transforms.{n}","member":None} for n in ["align_equispaced","align_func","align_left","align_right","align_sequential"]]
 +[{"fqn":f"qiskit.pulse.transforms.alignments.{n}","member":None} for n in ["align_equispaced","align_func","align_left","align_right","align_sequential"]],
 "Use the AlignmentKind context of ScheduleBlock / the qiskit.pulse.builder context managers (builder.align_left() etc.).")
add("Terra 0.19: pulse builder commands call_schedule and call_circuit are removed (absent at 0.21.0); use pulse.builder.call.",
 [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"],"method_removal","reference",
 [{"fqn":"qiskit.pulse.builder.call_schedule","member":None},{"fqn":"qiskit.pulse.builder.call_circuit","member":None},{"fqn":"qiskit.pulse.call_schedule","member":None},{"fqn":"qiskit.pulse.call_circuit","member":None}],
 "Before: pulse.call_schedule(sched) / pulse.call_circuit(circ) -> After: pulse.call(sched) / pulse.call(circ).")
add("Terra 0.19: legacy (V1) pulse drawer arguments (dt, filename, interp_method, scale, channel_scales, plot_all, plot_range, interactive, table, label, framechange, channels, show_framechange_channels, draw_title ...) are removed from Waveform.draw, Schedule.draw and ScheduleBlock.draw; only V2 arguments remain.",
 [N+"0.19/remove-deprecated-pulse-code-57ec531224e45b5f.yaml"],"optional_param_removal","call",
 TM(["qiskit.pulse.Waveform","qiskit.pulse.library.Waveform","qiskit.pulse.library.waveform.Waveform","qiskit.pulse.Schedule","qiskit.pulse.schedule.Schedule","qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"],["draw"]),
 "Not verified: no per-argument Before->After mapping is given in the sources read; consult the 0.21 draw() docstrings (style, backend, time_range, ...).",
 True,"The note does not enumerate removed arguments or give an old->new mapping; I did not read the 0.21 draw implementation in detail, so no argFilters are written.")
add("Terra 0.19: the deprecated qiskit.schemas and qiskit.validation modules are removed (schemas/*.json and validation/ absent at 0.21.0); qiskit.qobj.validate_qobj_against_schema and qiskit.qobj.common.validator are removed; the `validate` kwarg of QasmQobj/PulseQobj/Qobj.to_dict is removed (0.21.0 to_dict takes no args).",
 [N+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml"],"alias_removal","reference",
 [{"fqn":"qiskit.schemas","member":None},{"fqn":"qiskit.validation","member":None},
  {"fqn":"qiskit.qobj.validate_qobj_against_schema","member":None},{"fqn":"qiskit.qobj.utils.validate_qobj_against_schema","member":None},
  {"fqn":"qiskit.qobj.common.validator","member":None}],
 "Build jsonschema validators yourself from https://github.com/Qiskit/ibm-quantum-schemas.")
add("Terra 0.19: the `validate` keyword of Qobj.to_dict / QasmQobj.to_dict / PulseQobj.to_dict is removed (0.21.0 qasm_qobj.py and pulse_qobj.py to_dict have no parameters).",
 [N+"0.19/remove-schemas-ca9f3f2e0f08bca8.yaml"],"optional_param_removal","call",
 TM(["qiskit.qobj.Qobj","qiskit.qobj.QasmQobj","qiskit.qobj.PulseQobj"],["to_dict"]),
 "Before: qobj.to_dict(validate=True) -> After: qobj.to_dict() and validate externally with the ibm-quantum-schemas JSON schemas.")
add("Terra 0.20: MSGate in qiskit.circuit.library.standard_gates (module ms.py) is removed (standard_gates/__init__ and ms.py absent at 0.21.0). NOTE: qiskit.circuit.library.MSGate and generalized_gates.MSGate still exist at 0.21.0 (so the release note 'MSGate removed from qiskit.circuit.library' is only true for the standard_gates path).",
 [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],"alias_removal","reference",
 [{"fqn":"qiskit.circuit.library.standard_gates.MSGate","member":None},{"fqn":"qiskit.circuit.library.standard_gates.ms","member":None}],
 "Before: from qiskit.circuit.library.standard_gates import MSGate -> After: from qiskit.circuit.library import GMS (or MSGate from qiskit.circuit.library.generalized_gates).")
add("Terra 0.20: Instruction.mirror() is removed (absent at 0.21.0).",
 [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],"method_removal","reference",
 T(["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"],"mirror",True),
 "Before: inst.mirror() -> After: inst.reverse_ops().")
add("Terra 0.20: PiecewiseLinearPauliRotations.num_ancilla_qubits and WeightedAdder.num_ancilla_qubits are removed (absent at 0.21.0; num_ancillas remains).",
 [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],"method_removal","reference",
 TM(["qiskit.circuit.library.PiecewiseLinearPauliRotations","qiskit.circuit.library.arithmetic.PiecewiseLinearPauliRotations","qiskit.circuit.library.WeightedAdder","qiskit.circuit.library.arithmetic.WeightedAdder"],["num_ancilla_qubits"]),
 "Before: obj.num_ancilla_qubits() -> After: obj.num_ancillas.")
add("Terra 0.20: the `reverse` argument of PolynomialPauliRotations.__init__ and the `angle` argument of C3SXGate/C3XGate constructors are removed (absent at 0.21.0).",
 [N+"0.20/cleanup-deprecated-circuitmeth-89edb244f572b754.yaml"],"optional_param_removal","call",
 T(["qiskit.circuit.library.PolynomialPauliRotations","qiskit.circuit.library.arithmetic.PolynomialPauliRotations"],"__init__")
 +T(["qiskit.circuit.library.C3XGate","qiskit.circuit.library.C3SXGate","qiskit.circuit.library.standard_gates.C3XGate","qiskit.circuit.library.standard_gates.C3SXGate"],"__init__"),
 "PolynomialPauliRotations(..., reverse=True) -> circuit.reverse_bits(); C3XGate(angle=a) -> C3XGate().power(a/pi) style via C3XGate.power (per the release note; exact scaling not given there).",
 True,"Release note gives only 'use C3XGate.power'; exact Before->After for fractional angle is not documented. C3XGate(angle) was a keyword-only arg in C3XGate and the first positional arg of C3SXGate (source: x.py 0.18.3 lines 435 and 548); no argFilters written.")
add("Terra 0.20: the removed deprecated algorithm APIs: VQE.get_optimal_cost, get_optimal_circuit, get_optimal_vector, optimal_params and HamiltonianPhaseEstimationResult.most_likely_phase (absent at 0.21.0). NOTE: PhaseEstimationResult.most_likely_phase still exists (deprecated) at 0.21.0 despite the note.",
 [N+"0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml"],"method_removal","reference",
 TM(VQE,["get_optimal_cost","get_optimal_circuit","get_optimal_vector","optimal_params"])
 +T(["qiskit.algorithms.HamiltonianPhaseEstimationResult","qiskit.algorithms.phase_estimators.HamiltonianPhaseEstimationResult"],"most_likely_phase"),
 "Use VQEResult fields (optimal_value, optimal_circuit/optimal_point/optimal_parameters) from the result of compute_minimum_eigenvalue; HamiltonianPhaseEstimationResult.phase.",
 True,"Replacement mapping for the VQE getters is not stated in the note; verify against VQEResult in the source before editing.")
add("Terra 0.20: qiskit.algorithms.VariationalAlgorithm and AmplitudeEstimator became ABCs: subclasses must define the initial_point getter and setter (VariationalAlgorithm) and estimate (AmplitudeEstimator) or instantiation raises TypeError (class definitions: 0.21.0 `class AmplitudeEstimator(ABC)`, `class VariationalAlgorithm(ABC)`).",
 [N+"0.20/remove-deprecated-algo-methods-eb101adf17a2b920.yaml",N+"0.20/fix-algorithms-7f1b969e5b2447f9.yaml"],"base_class_removal" if False else None,"subclass",
 [{"fqn":"qiskit.algorithms.VariationalAlgorithm","member":None},{"fqn":"qiskit.algorithms.variational_algorithm.VariationalAlgorithm","member":None},
  {"fqn":"qiskit.algorithms.AmplitudeEstimator","member":None},{"fqn":"qiskit.algorithms.amplitude_estimators.AmplitudeEstimator","member":None},{"fqn":"qiskit.algorithms.amplitude_estimators.amplitude_estimator.AmplitudeEstimator","member":None}],
 "Implement the abstract members: `estimate` on AmplitudeEstimator subclasses; `initial_point` property and setter on VariationalAlgorithm subclasses.")
add("Terra 0.20: the `pass_manager` argument of qiskit.compiler.transpile / qiskit.transpile is removed (not in the 0.21.0 transpile signature).",
 [N+"0.20/remove-deprecated-pass-manager-dc1dddbd7dcd866f.yaml"],"optional_param_removal","call",
 [{"fqn":"qiskit.transpile","member":None},{"fqn":"qiskit.compiler.transpile","member":None},{"fqn":"qiskit.compiler.transpiler.transpile","member":None}],
 "Before: transpile(circ, pass_manager=pm) -> After: pm.run(circ).",argFilters={"keywords":["pass_manager"]})
add("Terra 0.20: ParameterizedSchedule (qiskit.pulse.schedule) is removed (absent at 0.21.0); parametrize Schedule/ScheduleBlock directly with Parameter objects.",
 [N+"0.20/remove-parametrized-schedule-fc4b31a8180db9d9.yaml"],"class_removal","reference",
 [{"fqn":"qiskit.pulse.schedule.ParameterizedSchedule","member":None}],
 "Use Schedule/ScheduleBlock with qiskit.circuit.Parameter in pulse arguments, then assign_parameters.")
add("Terra 0.20: module qiskit.circuit.library.probability_distributions (UniformDistribution, NormalDistribution, LogNormalDistribution) is removed (absent at 0.21.0); moved to qiskit-finance.",
 [N+"0.20/remove_probability_distributions-d30bd77f0f2b9570.yaml"],"class_removal","reference",
 [{"fqn":"qiskit.circuit.library.probability_distributions","member":None},
  {"fqn":"qiskit.circuit.library.UniformDistribution","member":None},{"fqn":"qiskit.circuit.library.NormalDistribution","member":None},{"fqn":"qiskit.circuit.library.LogNormalDistribution","member":None}],
 "Before: from qiskit.circuit.library import NormalDistribution -> After: from qiskit_finance.circuit.library.probability_distributions import NormalDistribution (requires qiskit-finance).")
add("Terra 0.21: BaseBackend, BaseJob and BaseProvider are removed (qiskit/providers/basebackend.py, basejob.py, baseprovider.py and the qiskit.providers exports absent at 0.21.0).",
 [N+"0.21/remove-basebackend-7beac0abd17144fe.yaml"],"class_removal","reference",
 [{"fqn":f"qiskit.providers.{n}","member":None} for n in ["BaseBackend","BaseJob","BaseProvider"]]
 +[{"fqn":"qiskit.providers.basebackend","member":None},{"fqn":"qiskit.providers.basejob","member":None},{"fqn":"qiskit.providers.baseprovider","member":None}],
 "Subclass/use the versioned interface: BackendV1/BackendV2, JobV1, ProviderV1 (qiskit.providers).")
add("Terra 0.21: RZXCalibrationBuilder's `backend` constructor argument is removed; it now takes instruction_schedule_map and qubit_channel_mapping (0.21.0 builders.py). The class also moved from qiskit.transpiler.passes.scheduling.calibration_creators (file absent at 0.21.0) to qiskit.transpiler.passes.calibration.builders; top-level qiskit.transpiler.passes export is unchanged.",
 [N+"0.21/remove-basebackend-7beac0abd17144fe.yaml"],"required_param_removal","call",
 T(["qiskit.transpiler.passes.RZXCalibrationBuilder","qiskit.transpiler.passes.calibration.RZXCalibrationBuilder","qiskit.transpiler.passes.scheduling.RZXCalibrationBuilder"],"__init__")
 +[{"fqn":"qiskit.transpiler.passes.scheduling.calibration_creators","member":None}],
 "Before: RZXCalibrationBuilder(backend) -> After: RZXCalibrationBuilder(instruction_schedule_map=backend.defaults().instruction_schedule_map, qubit_channel_mapping=backend.configuration().qubit_channel_mapping) (BackendV1; see note for BackendV2).")
add("Terra 0.21: DAGNode's `type`, `op`, `qargs`, `cargs` and `wire` kwargs and attributes are removed from the base class (0.21.0 dagnode.py: op/qargs/cargs live on DAGOpNode, wire on DAGInNode/DAGOutNode). Code reading node.type or node.op on a generic DAGNode breaks.",
 [N+"0.21/remove-dagnode-deprecations-30703a2156d52b8a.yaml"],"field_removal","read",
 TM(["qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.dagnode.DAGNode"],["type","wire"]),
 "Before: node.type == 'op' -> After: isinstance(node, DAGOpNode); op/qargs/cargs only on DAGOpNode; wire only on DAGInNode/DAGOutNode.",
 True,"op/qargs/cargs/wire are generic attribute names and are valid on the subclasses; only `type` and `wire` read on the DAGNode base are targeted. Constructor kwargs (DAGNode(type=...)) are covered by no pattern.")
add("Terra 0.21: qiskit.quantum_info.pauli_group is removed (absent at 0.21.0).",
 [N+"0.21/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml"],"method_removal","reference",
 [{"fqn":"qiskit.quantum_info.pauli_group","member":None},{"fqn":"qiskit.quantum_info.operators.pauli_group","member":None},{"fqn":"qiskit.quantum_info.operators.pauli.pauli_group","member":None}],
 "Per the note no direct replacement is named; use qiskit.quantum_info.pauli_basis or build Pauli labels.",
 True,"The release note names no replacement for pauli_group.")
add("Terra 0.21: Pauli methods sgn_prod, to_spmatrix, kron, update_z, update_x, insert_paulis, append_paulis, delete_qubits, pauli_single and random are removed (absent from symplectic/pauli.py at 0.21.0).",
 [N+"0.21/remove-deprecate-calsses-methods-7bd69606cc4ad61f.yaml"],"method_removal","reference",
 TM(["qiskit.quantum_info.Pauli","qiskit.quantum_info.operators.Pauli","qiskit.quantum_info.operators.symplectic.Pauli","qiskit.quantum_info.operators.symplectic.pauli.Pauli"],
    ["sgn_prod","to_spmatrix","kron","update_z","update_x","insert_paulis","append_paulis","delete_qubits","pauli_single","random"]),
 "sgn_prod -> Pauli.compose/dot; to_spmatrix() -> to_matrix(sparse=True); kron -> expand (returns new object); update_z/update_x -> set .z/.x; insert_paulis -> insert; append_paulis -> expand; delete_qubits -> delete; pauli_single -> Pauli('I'*index + label + 'I'*(n-index-len(label))); random -> qiskit.quantum_info.random_pauli.")
add("Terra 0.21: Optimizer.optimize is removed from the Optimizer subclasses (kept only on SPSA); use minimize(fun, x0, jac, bounds), which returns an OptimizerResult instead of a (x, fun, nfev) tuple (0.21.0 optimizer.py has minimize and no optimize; spsa.py keeps optimize).",
 [N+"0.21/remove-deprecated-optimizer-methods-d580a07112ccaa2d.yaml"],"method_removal","reference",
 T(["qiskit.algorithms.optimizers.Optimizer","qiskit.algorithms.optimizers.optimizer.Optimizer"],"optimize")
 +T(["qiskit.algorithms.optimizers.COBYLA","qiskit.algorithms.optimizers.SLSQP","qiskit.algorithms.optimizers.L_BFGS_B","qiskit.algorithms.optimizers.NELDER_MEAD","qiskit.algorithms.optimizers.ADAM","qiskit.algorithms.optimizers.AQGD","qiskit.algorithms.optimizers.GradientDescent","qiskit.algorithms.optimizers.P_BFGS","qiskit.algorithms.optimizers.TNC","qiskit.algorithms.optimizers.CG","qiskit.algorithms.optimizers.POWELL","qiskit.algorithms.optimizers.BOBYQA","qiskit.algorithms.optimizers.IMFIL","qiskit.algorithms.optimizers.GSLS"],"optimize"),
 "Before: x, fun, nfev = opt.optimize(n, fun, initial_point=x0) -> After: res = opt.minimize(fun, x0); x, fun, nfev = res.x, res.fun, res.nfev.",
 True,"Argument order differs (optimize takes num_vars first); the return type changes to OptimizerResult. The migration shown is inferred from the note and the minimize name; verify the signature in optimizer.py before editing.")
add("Terra 0.19: BIPMapping default `objective` changed from 'depth' to 'balanced' (bip_mapping.py: objective='depth' at 0.18.3, objective='balanced' at 0.21.0). Calls relying on the default get different routing.",
 [N+"0.19/add-gate-error-objective-00a96f75055d1526.yaml"],"default_value_change","call",
 T(["qiskit.transpiler.passes.BIPMapping","qiskit.transpiler.passes.routing.BIPMapping","qiskit.transpiler.passes.routing.bip_mapping.BIPMapping"],"__init__"),
 "To keep the old behaviour pass objective='depth' explicitly.",
 argFilters={"omits":[{"name":"objective","position":1}]})
add("Terra 0.20: marginal_counts now marginalizes the `memory` field of a Result by default (new marginalize_memory=True parameter; absent at 0.18.3).",
 [N+"0.20/marginal_counts_act_on_memory-0a9b58d0b95046dd.yaml"],"optional_param_addition","call",
 [{"fqn":"qiskit.result.marginal_counts","member":None},{"fqn":"qiskit.result.utils.marginal_counts","member":None}],
 "To keep the previous behaviour: marginal_counts(result, indices, marginalize_memory=None).")
add("Terra 0.19: the default for execute()'s shots, max_credits, meas_level, meas_return and memory_slot_size with a BackendV1 now come from backend.options (previously legacy defaults, e.g. 1024 shots).",
 [N+"0.19/execute-fix-108e835dc4f4593d.yaml"],None,"call",
 [{"fqn":"qiskit.execute","member":None},{"fqn":"qiskit.execute_function.execute","member":None}],
 "Pass shots/max_credits/meas_level/meas_return/memory_slot_size explicitly to keep prior values.")
add("Terra 0.19/0.20: transpile() presets changed defaults: level 3 uses SabreSwap+SabreLayout (0.19); levels 2/3 run VF2Layout and level 1 runs VF2Layout after a trivial-layout attempt (0.20); TimeUnitConversion no longer always runs (0.19); StochasticSwap results differ for a fixed seed (0.20). Results of transpile/level_N_pass_manager silently change.",
 [N+"0.19/sabre-opt-lvl3-default-550924470d683112.yaml",N+"0.20/vf2layout-preset-passmanager-db46513a24e79aa9.yaml",N+"0.19/add-contains_instruction-pass-dcad5f1978ee1e24.yaml",N+"0.20/multithreaded-stochastic-swap-6c2f13d7bd566284.yaml"],None,"call",
 [{"fqn":"qiskit.transpile","member":None},{"fqn":"qiskit.compiler.transpile","member":None},
  {"fqn":"qiskit.transpiler.preset_passmanagers.level_0_pass_manager","member":None},{"fqn":"qiskit.transpiler.preset_passmanagers.level_1_pass_manager","member":None},
  {"fqn":"qiskit.transpiler.preset_passmanagers.level_2_pass_manager","member":None},{"fqn":"qiskit.transpiler.preset_passmanagers.level_3_pass_manager","member":None}],
 "Opt out explicitly: routing_method='stochastic', layout_method='dense' (level 3) or layout_method='trivial' (levels 1-3 trivial layout).")
add("Terra 0.19: random_circuit output changed for a given seed (different RNG use).",
 [N+"0.19/random-shift-38532a7321cd8313.yaml"],None,"call",
 [{"fqn":"qiskit.circuit.random.random_circuit","member":None},{"fqn":"qiskit.circuit.random.utils.random_circuit","member":None}],
 "Save circuits generated with the old version via qiskit.qpy_serialization.dump and reload them with load.")
add("Terra 0.21: QuantumCircuit.data elements are now CircuitInstruction objects (not 3-tuples); they still unpack/index like the tuple, but qubits/clbits are tuples rather than lists (e.g. mutation or `isinstance(x, tuple)` checks, list concatenation).",
 [N+"0.21/change-instruction-data-scalar-81f2066ca2435933.yaml"],"attribute_type_change","read",
 T(QC,"data"),
 "Prefer attribute access: item.operation, item.qubits, item.clbits; convert with list(item.qubits) where a list is required.",
 True,"Backward compatibility is stated for unpacking and indexing; exactly which client usages break depends on how .data entries are consumed (e.g. in-place list mutation, tuple-only operations).")
add("Terra 0.19: `from qiskit import *` no longer imports submodules; only the names in qiskit.__all__ (Aer, AncillaRegister, BasicAer, ClassicalRegister, IBMQ, MissingOptionalLibraryError, QiskitError, QuantumCircuit, QuantumRegister, assemble, execute, schedule, sequence, transpile). Not locatable by the pattern language.",
 [N+"0.19/7274-6f57628a7995a461.yaml"],None,"environment",None,
 "Replace star imports with explicit `from qiskit import <name>`.",True,"Star imports are not expressible as patterns; found in Stage 2 by the supplemental star-import report.")
add("Terra 0.19: the operators `*` (dot) and `@` (compose) on quantum_info operators are removed; at 0.21.0 `A @ B` is dot (mixins/group.py __matmul__ -> dot) and `A * B` is scalar multiplication, so silent behaviour changes occur. Operator expressions are not locatable by name.",
 [N+"0.19/remove-deprecated-ops-2fbd27abaee98c68.yaml"],None,"environment",None,
 "Before: a @ b -> After: a.compose(b) or a & b. Before: a * b -> After: a.dot(b).",True,"Binary operator use cannot be located by the AST name patterns.")
add("Terra 0.20/0.19/0.21 environment requirements: Python 3.6 dropped (>=3.7), matplotlib >= 3.3.0, retworkx >= 0.11.0, symengine >= 0.9.0, new dependency stevedore, jsonschema/fastjsonschema/python-constraint no longer required (python-constraint needed for CSPLayout via `qiskit-terra[csp-layout]`), shared-memory38 on Python 3.7, QISKIT_PARALLEL defaults to TRUE on Linux/Python 3.9, QPY format version 5 emitted by qpy.dump.",
 [N+"0.20/drop-python3.6-support-45ecc9e1832934cd.yaml",N+"0.19/mpl-bump-33a1240266e66508.yaml",N+"0.20/bump-retworkx-0.11.0-97db170ae39cacf8.yaml",N+"0.20/bump-symengine-8ca362f5b9fef199.yaml",N+"0.19/unitary-synthesis-plugin-a5ec21a1906149fa.yaml",N+"0.21/constraint-optional-b6a2b2ee21211ccd.yaml",N+"0.21/shared-memory-dependency-1e32e1c55902216f.yaml",N+"0.21/fix-qpy-controlled-gates-e653cbeee067f90b.yaml"],None,"environment",None,
 "Use Python >= 3.7 and install the listed minimum dependency versions.",False,"")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
print(len(bcs))
