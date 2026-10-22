import json
CL = "doc/releases/changelog-0.31.0.md"


def T(fqn, member=None, **kw):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = False
    d.update(kw)
    return d


bcs = [
    dict(desc="qml.collections (QNodeCollection, qml.map, qml.apply, qml.dot, qml.sum from pennylane.collections) was removed in 0.31.0. The package pennylane/collections exists at v0.30.0 and is absent at v0.31.0; pennylane/__init__.py no longer runs `from .collections import QNodeCollection, map`.",
         ref=[CL + " [Breaking changes]", "PR #4071"], bt="class_removal",
         co={"type": "reference", "targets": [T("pennylane.collections"), T("pennylane.QNodeCollection"), T("pennylane.map")]},
         ad="Before: `qml.map(f, obs, dev)` / `qml.QNodeCollection(...)` -> After: no replacement is named in the release notes; build the QNodes explicitly (e.g. a list/loop of `qml.QNode(...)`). Upstream gives no official migration.",
         ri=True, rit="The changelog names no replacement for qml.collections; the fix depends on how the client used QNodeCollection/map. Not inferred."),
    dict(desc="qml.op_sum was removed in 0.31.0. At v0.30.0 it was defined in pennylane/ops/op_math/sum.py (emitting a deprecation warning pointing to `sum`) and re-exported from pennylane.ops.op_math, pennylane.ops and pennylane; none of these bind it at v0.31.0. The v0.30.0 deprecation message names `qml.sum` as the replacement.",
         ref=[CL + " [Breaking changes]", "PR #4071", "pennylane/ops/op_math/sum.py@v0.30.0"], bt="method_removal",
         co={"type": "reference", "targets": [T("pennylane.op_sum"), T("pennylane.ops.op_sum"), T("pennylane.ops.op_math.op_sum"), T("pennylane.ops.op_math.sum.op_sum")]},
         ad="Before: `qml.op_sum(a, b)` -> After: `qml.sum(a, b)` (replacement named in the v0.30.0 deprecation warning).",
         ri=False, rit=""),
    dict(desc="qml.utils.sparse_hamiltonian was removed in 0.31.0 (defined in pennylane/utils.py at v0.30.0, where its docstring said to use Hamiltonian.sparse_matrix; absent at v0.31.0).",
         ref=[CL + " [Breaking changes]", "PR #4071", "pennylane/utils.py@v0.30.0"], bt="method_removal",
         co={"type": "reference", "targets": [T("pennylane.utils.sparse_hamiltonian")]},
         ad="Before: `qml.utils.sparse_hamiltonian(H, wires=None)` -> After: `H.sparse_matrix(...)` (replacement named in the v0.30.0 docstring and warning; the wire argument mapping was not verified).",
         ri=True, rit="Replacement method named by the v0.30.0 docstring, but the Hamiltonian.sparse_matrix signature/wire argument mapping was not verified in this pass."),
    dict(desc="The qml.grouping module was removed in 0.31.0. At v0.30.0 pennylane/grouping/ existed and was reachable through a module-level __getattr__ in pennylane/__init__.py that warned and pointed to qml.pauli; at v0.31.0 both are gone. Its functionality was reorganized into qml.pauli (changelog; no function-by-function mapping given in the notes).",
         ref=[CL + " [Deprecations: 'The qml.grouping module has been removed']", "pennylane/__init__.py@v0.30.0 (__getattr__)"], bt="class_removal",
         co={"type": "reference", "targets": [T("pennylane.grouping")]},
         ad="Before: `qml.grouping.<func>(...)` -> After: use the corresponding function in `qml.pauli`; the per-function mapping was not verified in this pass.",
         ri=True, rit="Changelog only says functionality moved to qml.pauli; per-function mapping (names/signatures) not confirmed against source."),
    dict(desc="The default of `show_matrices` changed from False to True in qml.draw and qml.drawer.tape_text (parameter index 5). Calls that do not pass show_matrices now print matrix-valued parameters below the circuit, changing output text.",
         ref=[CL + " [Breaking changes]", "PR #3920", "pennylane/drawer/draw.py", "pennylane/drawer/tape_text.py"], bt="default_value_change",
         co={"type": "call", "targets": [T("pennylane.draw"), T("pennylane.drawer.draw"), T("pennylane.drawer.draw.draw"), T("pennylane.drawer.tape_text"), T("pennylane.drawer.tape_text.tape_text")], "argFilters": {"omits": [{"name": "show_matrices", "position": 5}]}},
         ad="Before: `qml.draw(qnode)(*args)` -> After: pass `show_matrices=False` to keep the old output: `qml.draw(qnode, show_matrices=False)(*args)`.",
         ri=False, rit=""),
    dict(desc="The default of `show_matrices` changed from False to True in QuantumScript.draw (and QuantumTape.draw), parameter index 4 (self excluded).",
         ref=[CL + " [Breaking changes]", "PR #3920", "pennylane/tape/qscript.py@v0.30.0 vs v0.31.0"], bt="default_value_change",
         co={"type": "call", "targets": [T("pennylane.tape.QuantumScript", "draw"), T("pennylane.tape.QuantumTape", "draw")], "argFilters": {"omits": [{"name": "show_matrices", "position": 4}]}},
         ad="Before: `tape.draw()` -> After: `tape.draw(show_matrices=False)` to keep the old output.",
         ri=False, rit=""),
    dict(desc="DiagonalQubitUnitary now decomposes into RZ, IsingZZ and MultiRZ gates (depending on wire count) rather than a single QubitUnitary (v0.31.0, PR #4035). Code relying on the decomposition result changes behaviour silently.",
         ref=[CL + " [Breaking changes]", "PR #4035", "pennylane/ops/qubit/matrix_ops.py"], bt=None,
         co={"type": "call", "targets": [T("pennylane.DiagonalQubitUnitary", "decomposition"), T("pennylane.DiagonalQubitUnitary", "compute_decomposition"), T("pennylane.ops.qubit.matrix_ops.DiagonalQubitUnitary", "decomposition"), T("pennylane.ops.qubit.matrix_ops.DiagonalQubitUnitary", "compute_decomposition")]},
         ad="Before: decomposition == [QubitUnitary] -> After: list of RZ / IsingZZ / MultiRZ ops. Clients that assert on or consume the decomposition must handle the new gate set; no code change is prescribed upstream.",
         ri=True, rit="No upstream before->after migration; the fix depends on how the decomposition is used. Gate set confirmed from the v0.31.0 docstring only."),
    dict(desc="qml.devices.experimental.Device.preprocess must now return a third element, an ExecutionConfig: `Tuple[QuantumTapeBatch, PostprocessingFn, ExecutionConfig]`. Subclasses of the experimental Device API implementing preprocess break.",
         ref=[CL + " [Breaking changes]", "PR #4007", "PR #4102", "pennylane/devices/experimental/device_api.py"], bt=None,
         co={"type": "subclass", "targets": [T("pennylane.devices.experimental.Device"), T("pennylane.devices.experimental.device_api.Device")]},
         ad="Before: `return (batch, postprocessing_fn)` from preprocess -> After: `return (batch, postprocessing_fn, execution_config)`.",
         ri=False, rit=""),
    dict(desc="Passing `argnum` to a gradient transform / metric_tensor on the Jax interface now raises QuantumFunctionError ('argnum does not work with the Jax interface'); at v0.30.0 it only warned and was converted to argnums. Applies to finite_diff, param_shift, param_shift_cv, spsa_grad (gradient_transform wrapper) and metric_tensor.",
         ref=[CL + " [Breaking changes]", "PR #4076", "pennylane/gradients/gradient_transform.py", "pennylane/transforms/metric_tensor.py"], bt=None,
         co={"type": "call", "targets": [T("pennylane.gradients.finite_diff"), T("pennylane.gradients.param_shift"), T("pennylane.gradients.param_shift_cv"), T("pennylane.gradients.spsa_grad"), T("pennylane.gradients.finite_difference.finite_diff"), T("pennylane.gradients.parameter_shift.param_shift"), T("pennylane.gradients.parameter_shift_cv.param_shift_cv"), T("pennylane.gradients.spsa_gradient.spsa_grad"), T("pennylane.metric_tensor"), T("pennylane.transforms.metric_tensor")], "argFilters": {"keywords": ["argnum"]}},
         ad="Before: `qml.gradients.param_shift(qnode, argnum=[0])` with jax -> After: `qml.gradients.param_shift(qnode, argnums=[0])`.",
         ri=False, rit=""),
    dict(desc="Operator.data now returns a tuple instead of a list (Operator.__init__ stores a tuple; Tensor.data returns a tuple). In-place list mutation (`op.data[0] = x`, `.append`, list concatenation) breaks.",
         ref=[CL + " [Breaking changes]", "PR #4222", "pennylane/operation.py"], bt="attribute_type_change",
         co={"type": "read", "targets": [T("pennylane.operation.Operator", "data", uncertain=True), T("pennylane.Operator", "data", uncertain=True)]},
         ad="Before: `op.data[0] = x` / `op.data + [y]` -> After: assign a new tuple: `op.data = (x,) + op.data[1:]`; use `list(op.data)` where a list is required.",
         ri=False, rit=""),
    dict(desc="The pulse differentiation transforms pulse_generator and stoch_pulse_grad now raise NotImplementedError when applied to a QNode directly (raise_pulse_diff_on_qnode, called from each transform's custom_qnode_wrapper; absent at v0.30.0).",
         ref=[CL + " [Breaking changes]", "PR #4241", "pennylane/gradients/pulse_gradient.py"], bt=None,
         co={"type": "reference", "targets": [T("pennylane.gradients.pulse_generator"), T("pennylane.gradients.stoch_pulse_grad"), T("pennylane.gradients.pulse_generator_gradient.pulse_generator"), T("pennylane.gradients.pulse_gradient.stoch_pulse_grad")]},
         ad="Before: `qml.gradients.stoch_pulse_grad(qnode)(params)` -> After: differentiate via a JAX entry point such as `jax.grad` (per the new error message).",
         ri=False, rit=""),
    dict(desc="The qcut module (pennylane.transforms.qcut) now uses `(op, id(op))` tuples as graph nodes in its directed multigraphs instead of `op`. Clients that build or inspect qcut graphs/fragments by node break.",
         ref=[CL + " [Breaking changes]", "PR #4227", "pennylane/transforms/qcut"], bt=None,
         co={"type": "reference", "targets": [T("pennylane.transforms.qcut")]},
         ad="Before: graph nodes were operators -> After: nodes are `(op, id(op))` tuples; unpack with `op, _ = node`.",
         ri=False, rit=""),
    dict(desc="JAX trainable parameters are now `Tracer` instead of `JVPTracer` (PR #4075). Runtime change in the JAX interface; sources describe no Python API to locate.",
         ref=[CL + " [Breaking changes]", "PR #4075"], bt=None,
         co={"type": "environment"},
         ad="No migration given upstream. Code testing `isinstance(x, jax.interpreters.ad.JVPTracer)` should be reviewed.",
         ri=True, rit="Upstream gives no adaptation; locate by hand where JVPTracer is used with PennyLane parameters."),
]
out = []
for i, b in enumerate(bcs):
    out.append({"Id": i, "BC_description": b["desc"], "Reference": b["ref"], "bc_type": b["bt"],
                "Changed_object": b["co"], "Adaptation_method": b["ad"],
                "RequireInfoFlag": b["ri"], "RequireInfo": b["rit"]})
json.dump({"breaking_changes": out}, open("bc_final_list.json", "w"), indent=2)
