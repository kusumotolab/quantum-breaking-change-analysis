import json
CL="doc/releases/changelog-0.31.0.md (v0.31.0)"
def T(fqn, member=None, **kw):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=False
    d.update(kw); return d
def both(names, prefixes):
    return [T(p+"."+n) for n in names for p in prefixes]
bcs=[]
def add(desc, ref, bt, ctype, targets, adapt, flag=False, info="", argf=None):
    co={"type":ctype}
    if targets is not None: co["targets"]=targets
    if argf: co["argFilters"]=argf
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bt,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":info})

add("0.31.0: the default of `show_matrices` changed from False to True in qml.draw and tape_text (pennylane/drawer/draw.py and tape_text.py: `show_matrices=False` at v0.30.0, `True` at v0.31.0), so printed diagrams now append matrix-valued parameters. Calls that rely on the default print different text. Position 5 counts qnode/tape as index 0.",
 [CL+" Breaking changes","PR #3920"],"default_value_change","call",
 [T("pennylane.draw"),T("pennylane.drawer.draw"),T("pennylane.drawer.draw.draw"),T("pennylane.drawer.tape_text"),T("pennylane.drawer.tape_text.tape_text")],
 "Before: qml.draw(qnode)(*args)  After (keep old output): qml.draw(qnode, show_matrices=False)(*args). Same for tape_text(tape, show_matrices=False).",
 argf={"omits":[{"name":"show_matrices","position":5}]})
add("0.31.0: the default of `show_matrices` in QuantumScript.draw (and QuantumTape.draw) changed from False to True (pennylane/tape/qscript.py). Calls relying on the default print matrices below the diagram.",
 [CL+" Breaking changes","PR #3920"],"default_value_change","call",
 [T("pennylane.tape.QuantumScript","draw"),T("pennylane.tape.QuantumTape","draw")],
 "Before: tape.draw()  After (keep old output): tape.draw(show_matrices=False).",
 argf={"omits":[{"name":"show_matrices","position":4}]})
add("0.31.0: DiagonalQubitUnitary now decomposes into RZ, IsingZZ and MultiRZ (and QubitUnitary only in some cases) instead of a single QubitUnitary (pennylane/ops/qubit/matrix_ops.py). Code inspecting or depending on the decomposition's gate types or counts changes silently.",
 [CL+" Breaking changes","PR #4035","git diff v0.30.0 v0.31.0 -- pennylane/ops/qubit/matrix_ops.py"],None,"call",
 [T("pennylane.DiagonalQubitUnitary","decomposition"),T("pennylane.DiagonalQubitUnitary","compute_decomposition"),
  T("pennylane.ops.qubit.DiagonalQubitUnitary","decomposition"),T("pennylane.ops.qubit.DiagonalQubitUnitary","compute_decomposition"),
  T("pennylane.ops.qubit.matrix_ops.DiagonalQubitUnitary","decomposition"),T("pennylane.ops.qubit.matrix_ops.DiagonalQubitUnitary","compute_decomposition")],
 "No API change: code that expects `[QubitUnitary]` from DiagonalQubitUnitary.decomposition() must handle RZ/IsingZZ/MultiRZ gates; the result is equivalent up to the operator's matrix.",
 True,"Only the decomposition behaviour changed; implicit uses through qml.transforms.unitary_to_rot / expand / device decomposition are not locatable.")
add("0.31.0: JAX trainable parameters are now `Tracer` instead of `JVPTracer`. Client code testing `isinstance(p, JVPTracer)` on trainable parameters changes behaviour. Not verified against source (only the release note was read) and not locatable.",
 [CL+" Breaking changes","PR #4075"],None,"environment",None,
 "No migration given upstream; replace JVPTracer checks with `jax.core.Tracer` only if client code relied on the class.",
 True,"No source verification performed; no concrete API to pattern-match; no migration in the sources.")
add("0.31.0: the experimental device interface `qml.devices.experimental.Device.preprocess` must now return a 3-tuple `(circuits, postprocessing_fn, ExecutionConfig)` (device_api.py annotation `Tuple[QuantumTapeBatch, PostprocessingFn, ExecutionConfig]` at v0.31.0). Subclasses overriding `preprocess` returning two values break.",
 [CL+" Breaking changes","PR #4007","PR #4102","git show v0.31.0:pennylane/devices/experimental/device_api.py"],None,"subclass",
 [T("pennylane.devices.experimental.Device"),T("pennylane.devices.experimental.device_api.Device")],
 "Before: `return circuits, postprocessing_fn`  After: `return circuits, postprocessing_fn, execution_config` (the possibly-updated ExecutionConfig argument).",
 True,"Adaptation derived from the release note and return annotation; PRs #4007/#4102 were not opened.")
add("0.31.0: gradient transforms no longer support the `argnum` keyword with the JAX interface; passing it raises (pennylane/gradients/gradient_transform.py: 'argnum does not work with the Jax interface. You should use argnums instead.'). Condition `interface == \"jax\"` cannot be checked from the call, so only the keyword is filtered.",
 [CL+" Breaking changes","PR #4076","git show v0.31.0:pennylane/gradients/gradient_transform.py"],"optional_param_removal","call",
 both(["param_shift","finite_diff","param_shift_cv","param_shift_hessian","spsa_grad","hadamard_grad","stoch_pulse_grad","pulse_generator"],["pennylane.gradients"])
 +[T("pennylane.gradients.parameter_shift.param_shift"),T("pennylane.gradients.finite_difference.finite_diff"),T("pennylane.gradients.spsa_gradient.spsa_grad"),T("pennylane.gradients.hadamard_gradient.hadamard_grad")],
 "Before: qml.gradients.param_shift(qnode, argnum=[0])(x)  After (JAX interface): qml.gradients.param_shift(qnode, argnums=[0])(x).",
 argf={"keywords":["argnum"]})
add("0.31.0: `qml.collections` module removed (QNodeCollection, collections.map/apply/dot/sum) together with top-level `qml.map` and `qml.QNodeCollection`. At v0.30.0 pennylane/collections/ existed and pennylane/__init__.py imported `QNodeCollection, map` from it; at v0.31.0 the package directory and imports are gone.",
 [CL+" Breaking changes","PR #4071","commit b1a3c655a"],None,"reference",
 [T("pennylane.collections"),T("pennylane.map"),T("pennylane.QNodeCollection")],
 "No replacement is documented upstream; replace QNodeCollection/qml.map with an explicit list or loop of QNodes (e.g. `[qml.QNode(f, d) for d in devices]`).",
 True,"The release note names no replacement; the suggested loop is the agent's own and not backed by upstream docs.")
add("0.31.0: `qml.op_sum` removed (pennylane/ops/op_math/sum.py `op_sum` at v0.30.0, absent at v0.31.0; also dropped from pennylane/__init__.py and ops.op_math).",
 [CL+" Breaking changes","PR #4071","commit b1a3c655a"],"method_removal","reference",
 [T("pennylane.op_sum"),T("pennylane.ops.op_sum"),T("pennylane.ops.op_math.op_sum"),T("pennylane.ops.op_math.sum.op_sum")],
 "Before: qml.op_sum(A, B)  After: qml.sum(A, B) (qml.sum still exists in pennylane/__init__.py at v0.31.0; the old op_sum was a wrapper around Sum).",
 True,"qml.sum existing is verified; the equivalence with op_sum's `lazy` / `do_queue` / `id` arguments was not compared in the PR.")
add("0.31.0: `qml.utils.sparse_hamiltonian` removed (pennylane/utils.py:31 at v0.30.0, absent at v0.31.0).",
 [CL+" Breaking changes","PR #4071","commit b1a3c655a"],"method_removal","reference",
 [T("pennylane.utils.sparse_hamiltonian")],
 "No replacement named in the sources; use `H.sparse_matrix(wire_order=...)` only after confirming it fits the client's use.",
 True,"Release note gives no replacement; `sparse_matrix` suggestion is not backed by the sources.")
add("0.31.0: the `qml.grouping` module was removed (pennylane/grouping/ present at v0.30.0 with a DeprecationWarning shim in pennylane/__init__.py `__getattr__`; both gone at v0.31.0). Functionality now lives in `qml.pauli`.",
 [CL+" Deprecations (statement that the module has been removed)","PR #3783","commit b896b5b34"],None,"reference",
 [T("pennylane.grouping")],
 "Before: qml.grouping.group_observables(...) / from pennylane.grouping import X  After: qml.pauli.group_observables(...) / from pennylane.pauli import X (pennylane.pauli exports group_observables, optimize_measurements, qwc_rotation, diagonalize_pauli_word, diagonalize_qwc_pauli_words, pauli_group, partition_pauli_group, graph_colouring at v0.31.0).",
 False,"")
add("0.31.0: `Operator.data` now returns a tuple instead of a list (pennylane/operation.py: `self.data = tuple(...)` at v0.31.0, a list at v0.30.0). Client code that mutates, concatenates with a list, or compares to a list breaks or changes.",
 [CL+" Breaking changes","PR #4222"],"attribute_type_change","read",
 [T("pennylane.operation.Operator","data"),T("pennylane.operation.Operation","data"),T("pennylane.operation.Observable","data")],
 "Before: op.data + [x] / op.data.append(x) / op.data == [..]  After: tuple(op.data) + (x,) / list(op.data) first / op.data == (..).",
 False,"")
add("0.31.0: pulse differentiation methods `pulse_generator` and `stoch_pulse_grad` now raise NotImplementedError when applied to a QNode directly (raise_pulse_diff_on_qnode in pennylane/gradients/pulse_gradient.py).",
 [CL+" Breaking changes","PR #4241"],None,"call",
 [T("pennylane.gradients.pulse_generator"),T("pennylane.gradients.stoch_pulse_grad"),T("pennylane.gradients.pulse_generator_gradient.pulse_generator"),T("pennylane.gradients.pulse_gradient.stoch_pulse_grad")],
 "Before: qml.gradients.pulse_generator(qnode)(params)  After: differentiate through a JAX entry point, e.g. jax.grad(qnode)(params) with diff_method=qml.gradients.pulse_generator.",
 False,"")
qc=["tape_to_graph","graph_to_tape","replace_wire_cut_nodes","replace_wire_cut_node","fragment_graph","find_and_place_cuts","place_wire_cuts","expand_fragment_tape","expand_fragment_tapes_mc","contract_tensors"]
add("0.31.0: pennylane.transforms.qcut graphs now use `(op, id(op))` as nodes instead of `op` (diff of pennylane/transforms/qcut/ at v0.31.0). Client code that builds or indexes the graphs from tape_to_graph, fragment_graph, etc. by operator breaks.",
 [CL+" Breaking changes","PR #4227"],None,"reference",
 both(qc,["pennylane.transforms.qcut"])+[T("pennylane.cut_circuit"),T("pennylane.cut_circuit_mc"),T("pennylane.transforms.cut_circuit"),T("pennylane.transforms.cut_circuit_mc")],
 "Before: graph.nodes[op] / MeasureNode lookup by op  After: node = (op, id(op)); graph.nodes[(op, id(op))].",
 True,"cut_circuit/cut_circuit_mc use the graphs only internally; they were included for recall and may not break clients. Node-level access examples are in upstream docstrings only.")
add("0.31.0: `has_unitary_generator` in qml.ops.qubit.attributes no longer contains operators whose generators are non-unitary (bug fix listed in changelog, commit 54fa0a0be). Membership tests on this attribute change result.",
 [CL+" Bug Fixes","PR #4183","commit 54fa0a0be"],None,"read",
 [T("pennylane.ops.qubit.attributes.has_unitary_generator")],
 "Before: op in has_unitary_generator  After: same call, but expect False for operators with non-unitary generators; no code change except removing dependence on the old membership.",
 True,"Which operators were removed was not enumerated.")
add("0.31.0: `LieAlgebraOptimizer` renamed to `RiemannianGradientOptimizer`; the old class still exists as a subclass that issues a UserWarning on construction (pennylane/optimize/lie_algebra.py) with the same constructor arguments.",
 [CL+" Deprecations","PR #4153"],None,"reference",
 [T("pennylane.LieAlgebraOptimizer"),T("pennylane.optimize.LieAlgebraOptimizer"),T("pennylane.optimize.lie_algebra.LieAlgebraOptimizer")],
 "Before: qml.LieAlgebraOptimizer(circuit, stepsize=0.01)  After: qml.RiemannianGradientOptimizer(circuit, stepsize=0.01).",
 False,"")
add("0.31.0: `Operation.base_name` deprecated; the property now emits a UserWarning (pennylane/operation.py) and returns the class name.",
 [CL+" Deprecations"],None,"read",
 [T("pennylane.operation.Operation","base_name",uncertain=True)],
 "Before: op.base_name  After: op.name or type(op).__name__.",
 False,"")
add("0.31.0: `name` keyword argument and property of QuantumScript (also QuantumTape, OperationRecorder) deprecated; both warn (pennylane/tape/qscript.py `_warn_name`).",
 [CL+" Deprecations","PR #4141"],None,"read",
 [T("pennylane.tape.QuantumScript","name"),T("pennylane.tape.QuantumTape","name")],
 "Before: QuantumTape(name='x'); tape.name  After: drop the name argument and property use.",
 False,"")
add("0.31.0: `qml.math.reduced_dm` deprecated in favour of `qml.math.reduce_dm` (density matrix input) or `qml.math.reduce_statevector` (state vector input); both new functions exist in pennylane/math/quantum.py at v0.31.0.",
 [CL+" Deprecations","PR #4173"],None,"reference",
 [T("pennylane.math.reduced_dm"),T("pennylane.math.quantum.reduced_dm")],
 "Before: qml.math.reduced_dm(state, indices)  After: qml.math.reduce_statevector(state, indices) for state vectors, qml.math.reduce_dm(rho, indices) for density matrices.",
 False,"")
add("0.31.0: `qml.math.purity`, `vn_entropy`, `mutual_info`, `fidelity`, `relative_entropy`, `max_entropy` deprecate state-vector input (a warning is issued by _state_param_deprecation_warning in pennylane/math/quantum.py; a 2D array is now interpreted as a density matrix). The changelog says 'no longer support'; the source at v0.31.0 still dispatches state vectors with a warning.",
 [CL+" Deprecations","PR #4186","git diff v0.30.0 v0.31.0 -- pennylane/math/quantum.py"],None,"call",
 both(["purity","vn_entropy","mutual_info","fidelity","relative_entropy","max_entropy"],["pennylane.math","pennylane.math.quantum"]),
 "Before: qml.math.purity(state_vector, [0])  After: qml.math.purity(qml.math.dm_from_state_vector(state_vector), [0]).",
 False,"")
add("0.31.0: the `do_queue` keyword of `qml.operation.Operator` deprecated; passing it warns (pennylane/operation.py:1029).",
 [CL+" Deprecations","PR #4148"],None,"call",
 [T("pennylane.operation.Operator","__init__")],
 "Before: MyOp(..., do_queue=False)  After: with qml.QueuingManager.stop_recording(): MyOp(...).",
 False,"",argf=None)
add("0.31.0: `zyz_decomposition` and `xyx_decomposition` deprecated in favour of `one_qubit_decomposition` (warning in single_qubit_unitary.py; `one_qubit_decomposition(U, wire, rotations=\"ZYZ\", return_global_phase=False)` exists at v0.31.0).",
 [CL+" Deprecations","PR #4230"],None,"reference",
 both(["zyz_decomposition","xyx_decomposition"],["pennylane.transforms","pennylane.transforms.decompositions","pennylane.transforms.decompositions.single_qubit_unitary"]),
 "Before: qml.transforms.zyz_decomposition(U, wire)  After: qml.transforms.one_qubit_decomposition(U, wire, rotations='ZYZ'); for xyx use rotations='XYX'.",
 False,"")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
print(len(bcs))
