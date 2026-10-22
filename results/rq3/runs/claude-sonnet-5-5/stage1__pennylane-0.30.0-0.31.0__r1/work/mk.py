import json
CL="doc/releases/changelog-0.31.0.md (Breaking changes)"
DEP="doc/development/deprecations.rst (Completed deprecation cycles)"
def t(fqn,member=None,**k):
    d={"fqn":fqn,"member":member}; d.update(k)
    d["uncertain"]=False; return d
bcs=[]
def add(desc,ref,bt,typ,targets,ad,req="",flag=False,af=None):
    co={"type":typ}
    if targets: co["targets"]=targets
    if af: co["argFilters"]=af
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bt,"Changed_object":co,"Adaptation_method":ad,"RequireInfo":req,"RequireInfoFlag":bool(req)})

add("v0.31.0 removes the `pennylane.collections` package (QNodeCollection, map, dot, sum, apply). Present at v0.30.0 (pennylane/collections/*.py; `from .collections import QNodeCollection, map` in pennylane/__init__.py), absent at v0.31.0 with no shim or __getattr__.",
 [CL,DEP,"PR #4071"],"alias_removal","reference",
 [t("pennylane.collections"),t("pennylane.QNodeCollection"),t("pennylane.map")],
 "Before: `qml.map(f, obs, dev)` / `qml.QNodeCollection(...)` -> After: loop over the observables and build individual QNodes (e.g. `[qml.QNode(f, dev) ...]`) ; no official one-to-one replacement is given in the release notes.",
 "No upstream replacement snippet in sources; the adaptation depends on client usage.",True)
add("v0.31.0 removes `qml.op_sum` (deprecated in v0.29). Defined in pennylane/ops/op_math/sum.py and re-exported from pennylane.ops.op_math, pennylane.ops and pennylane at v0.30.0; no longer present anywhere under pennylane/ at v0.31.0.",
 [CL,DEP,"PR #4071"],"method_removal","reference",
 [t("pennylane.op_sum"),t("pennylane.ops.op_sum"),t("pennylane.ops.op_math.op_sum"),t("pennylane.ops.op_math.sum.op_sum")],
 "Before: `qml.op_sum(A, B)` -> After: `qml.sum(A, B)` (stated in deprecations.rst; `sum` exists in pennylane/ops/op_math/sum.py at v0.31.0).")
add("v0.31.0 removes `qml.utils.sparse_hamiltonian` (deprecated in v0.29). pennylane/utils.py at v0.31.0 has no such function.",
 [CL,DEP,"PR #4071"],"method_removal","reference",
 [t("pennylane.utils.sparse_hamiltonian")],
 "Before: `qml.utils.sparse_hamiltonian(H, wires)` -> After: `H.sparse_matrix(wires)` (`Hamiltonian.sparse_matrix`, per deprecations.rst).")
add("v0.31.0 removes the `qml.grouping` module (deprecated since v0.27; pennylane/grouping/ exists at v0.30.0, absent at v0.31.0, and the module-level __getattr__ shim in pennylane/__init__.py is gone). Functionality lives in `qml.pauli`.",
 [CL,DEP,"v0.30.0 pennylane/__init__.py __getattr__ shim"],"alias_removal","reference",
 [t("pennylane.grouping")],
 "Before: `qml.grouping.group_observables(...)` -> After: `qml.pauli.group_observables(...)`. Per deprecations.rst functions of grouping/pauli.py, transformations.py and utils.py moved to `qml.pauli` (pauli/utils.py), the rest to pauli/grouping/; per-function mapping must be checked by name.",
 "deprecations.rst gives only module-level mapping; the exact destination of each grouping function was not verified.",True)
add("v0.31.0 changes the default of `show_matrices` from False to True in qml.draw, qml.drawer.tape_text and (via them) circuit drawing, so diagrams now print matrix-valued parameters below the circuit unless show_matrices=False is passed. Confirmed in pennylane/drawer/draw.py and tape_text.py (signature default `show_matrices=True`). In both functions the parameter is positional index 5 (qnode/tape counted).",
 [CL,"PR #3920"],"default_value_change","call",
 [t("pennylane.draw"),t("pennylane.drawer.draw"),t("pennylane.drawer.draw.draw"),t("pennylane.drawer.tape_text"),t("pennylane.drawer.tape_text.tape_text")],
 "Before: `qml.draw(qnode)(*args)` -> After: `qml.draw(qnode, show_matrices=False)(*args)` to keep the old output.",
 af={"omits":[{"name":"show_matrices","position":5}]})
add("v0.31.0 changes the default of `show_matrices` of `QuantumScript.draw` (and inherited `QuantumTape.draw`) from False to True (pennylane/tape/qscript.py). Parameter is positional index 4 (self not counted).",
 [CL,"PR #3920"],"default_value_change","call",
 [t("pennylane.tape.QuantumScript","draw"),t("pennylane.tape.QuantumTape","draw")],
 "Before: `tape.draw()` -> After: `tape.draw(show_matrices=False)` to keep the old output.",
 af={"omits":[{"name":"show_matrices","position":4}]})
add("v0.31.0: gradient transforms applied to Jax-interface inputs no longer accept the `argnum` keyword; it now raises `qml.QuantumFunctionError` (v0.30.0 only warned in pennylane/gradients/gradient_transform.py and converted it). Confirmed at v0.31.0 gradient_transform.py `if interface == 'jax' and tkwargs.get('argnum')`. Enumerated transforms are those decorated with @gradient_transform for which the source was read; `hadamard_grad`, `param_shift_hessian` and pulse gradients were not confirmed to share this path.",
 [CL,DEP,"PR #4076"],None,"call",
 [t("pennylane.gradients.param_shift"),t("pennylane.gradients.parameter_shift.param_shift"),t("pennylane.gradients.finite_diff"),t("pennylane.gradients.finite_difference.finite_diff"),t("pennylane.gradients.param_shift_cv"),t("pennylane.gradients.parameter_shift_cv.param_shift_cv"),t("pennylane.gradients.spsa_grad"),t("pennylane.gradients.spsa_gradient.spsa_grad")],
 "Before: `qml.gradients.param_shift(tape, argnum=0)` with Jax -> After: `qml.gradients.param_shift(tape, argnums=0)`.",
 "Whether hadamard_grad / other gradient transforms are affected was not confirmed.",False,
 af={"keywords":["argnum"]})
add("v0.31.0: `Tensor.data` (pennylane.operation.Tensor, the observable tensor product) returns a `tuple` instead of a `list` (v0.30.0: `sum((o.data for o in self.obs), [])`; v0.31.0: `tuple(...)`). The changelog words this as `Operator.data`; only the Tensor.data change was confirmed in the diff of operation.py.",
 [CL,"PR #4222"],"attribute_type_change","read",
 [t("pennylane.operation.Tensor","data")],
 "Before: `tensor.data + [x]` or `tensor.data.append(x)` -> After: `list(tensor.data) + [x]`; treat the result as an immutable tuple.",
 "The changelog says Operator.data; the generic Operator.data change was not confirmed in source (only Tensor.data).",False)
add("v0.31.0: the experimental device interface `Device.preprocess` must now return a 3-tuple `(circuits, postprocessing_fn, execution_config)` (v0.30.0 annotation: `Tuple[QuantumTapeBatch, Callable]`; v0.31.0: `Tuple[QuantumTapeBatch, PostprocessingFn, ExecutionConfig]`).",
 [CL,"PR #4007","PR #4102"],None,"subclass",
 [t("pennylane.devices.experimental.Device"),t("pennylane.devices.experimental.device_api.Device")],
 "Before: `return transform_program, config`-style 2-value return, i.e. `return circuits, fn` -> After: `return circuits, fn, execution_config` (return the possibly updated ExecutionConfig).",
 "Exact upstream migration snippet was not read; the 3-tuple return is confirmed from the signature annotation.",False)
add("v0.31.0: applying the pulse differentiation transforms `stoch_pulse_grad` and `pulse_generator` directly to a QNode now raises an error (custom_qnode_wrapper calls raise_pulse_diff_on_qnode); use a JAX entry point such as jax.grad instead.",
 [CL,"PR #4241"],None,"call",
 [t("pennylane.gradients.pulse_generator"),t("pennylane.gradients.pulse_generator_gradient.pulse_generator"),t("pennylane.gradients.stoch_pulse_grad"),t("pennylane.gradients.pulse_gradient.stoch_pulse_grad")],
 "Before: `qml.gradients.pulse_generator(qnode)(*args)` -> After: set `diff_method=qml.gradients.pulse_generator` on the QNode and differentiate with `jax.grad(qnode)(*args)`.")
add("v0.31.0: `DiagonalQubitUnitary.compute_decomposition` now yields RZ, IsingZZ, MultiRZ gates (plus a global-phase QubitUnitary) rather than a single QubitUnitary (pennylane/ops/qubit/matrix_ops.py). Clients that inspect the decomposition or compiled gate counts see different operations.",
 [CL,"PR #4035"],None,"reference",
 [t("pennylane.DiagonalQubitUnitary"),t("pennylane.ops.qubit.DiagonalQubitUnitary"),t("pennylane.ops.qubit.matrix_ops.DiagonalQubitUnitary")],
 "No code migration; update any code or test that expects `[QubitUnitary]` from the decomposition to the new RZ/IsingZZ/MultiRZ sequence.",
 "",False)
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
