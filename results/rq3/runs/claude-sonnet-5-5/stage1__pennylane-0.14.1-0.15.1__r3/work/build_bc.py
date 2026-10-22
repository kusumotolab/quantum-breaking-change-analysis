import json, sys
CL = ".github/CHANGELOG.md (0.15.0 'Breaking changes')"
def T(fqn, member=None, uncertain=None):
    d = {"fqn": fqn, "member": member}
    if member is not None and uncertain is None: uncertain = False
    if uncertain is not None:
        d["uncertain"] = uncertain
    return d
bcs = []
def add(desc, ref, bc_type, typ, targets, adapt, flag=False, info="", filters=None):
    co = {"type": typ, "targets": targets}
    if filters: co["argFilters"] = filters
    bcs.append({"Id": len(bcs), "Reference": ref, "BC_description": desc, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt, "RequireInfo": info, "RequireInfoFlag": flag})

dev_ctors = [
 T("pennylane._qubit_device.QubitDevice","__init__"), T("pennylane.QubitDevice","__init__"),
 T("pennylane.devices.default_qubit.DefaultQubit","__init__"), T("pennylane.devices.DefaultQubit","__init__"),
 T("pennylane.devices.default_mixed.DefaultMixed","__init__"), T("pennylane.devices.DefaultMixed","__init__"),
 T("pennylane.devices.default_gaussian.DefaultGaussian","__init__"), T("pennylane.devices.DefaultGaussian","__init__"),
 T("pennylane.devices.default_qubit_autograd.DefaultQubitAutograd","__init__"),
 T("pennylane.devices.default_qubit_tf.DefaultQubitTF","__init__"),
 T("pennylane.devices.default_qubit_jax.DefaultQubitJax","__init__"),
 T("pennylane.beta.devices.default_tensor.DefaultTensor","__init__"), T("pennylane.beta.devices.DefaultTensor","__init__"),
 T("pennylane.beta.devices.default_tensor_tf.DefaultTensorTF","__init__"), T("pennylane.beta.devices.DefaultTensorTF","__init__"),
 T("pennylane.device")]

add("Release 0.15.0 (#1079, #1196): devices no longer have an `analytic` argument; `shots` is the source of truth and `shots=None` means analytic. Verified in source: the defaults of the device constructors changed from `shots=1000, analytic=True` (v0.14.1) to `shots=None, analytic=None` (v0.15.1) for QubitDevice, DefaultQubit, DefaultMixed, DefaultGaussian, DefaultQubitAutograd/TF/Jax, and from `shots=1000` to `shots=None` for beta DefaultTensor/DefaultTensorTF. Silent behaviour change: in 0.14.1 `qml.device('default.qubit', wires=2, shots=100)` was still analytic (analytic defaulted to True and shots was ignored); in 0.15.x it samples 100 shots, so results become stochastic. `dev.shots` now reads None instead of 1000 for a default-constructed device. Calls that omit shots get analytic results as before (but `dev.shots` is None).",
    [CL+" (#1079, #1196)", "git diff v0.14.1 v0.15.1 -- pennylane/_qubit_device.py pennylane/devices/default_qubit.py pennylane/devices/default_mixed.py pennylane/devices/default_gaussian.py"],
    "default_value_change", "call", dev_ctors,
    "Before: dev = qml.device('default.qubit', wires=2, shots=100)  # analytic in 0.14.1 -> After: dev = qml.device('default.qubit', wires=2, shots=None)  # if exact results are wanted; keep shots=100 only if sampling is intended. Code that read dev.shots expecting 1000 must now handle None.")

add("Release 0.15.0 (#1079, #1196): passing the `analytic` keyword to a device now raises DeviceError ('The analytic argument has been replaced by shots=None'). Verified: `Device.__init__(self, wires=1, shots=1000, *, analytic=None)` raises DeviceError when analytic is not None (pennylane/_device.py:121-127 at v0.15.1); in v0.14.1 QubitDevice/DefaultQubit etc. accepted analytic=True/False. Applies to qml.device(..., analytic=...) and to every built-in device constructor.",
    [CL+" (#1079, #1196)", "git show v0.15.1:pennylane/_device.py"],
    None, "call", dev_ctors,
    "Before: qml.device('default.qubit', wires=2, analytic=True) -> After: qml.device('default.qubit', wires=2, shots=None). Before: qml.device('default.qubit', wires=2, shots=1000, analytic=False) -> After: qml.device('default.qubit', wires=2, shots=1000).",
    filters={"keywords": ["analytic"]})

add("Release 0.15.0: QubitDevice.__init__ parameters reordered from `(wires=1, shots=1000, analytic=True, cache=0)` (v0.14.1) to `(wires=1, shots=None, cache=0, analytic=None)` (v0.15.1). A positional third argument that used to be `analytic` is now `cache`. Affects direct QubitDevice construction and `super().__init__(wires, shots, analytic)` in plugin subclasses (the latter may not be traced by the locator, which finds calls through the class name).",
    ["git diff v0.14.1 v0.15.1 -- pennylane/_qubit_device.py (line ~115)"],
    "param_reordering", "call",
    [T("pennylane._qubit_device.QubitDevice","__init__"), T("pennylane.QubitDevice","__init__")],
    "Before: super().__init__(wires, shots, analytic, cache) -> After: super().__init__(wires, shots, cache=cache)  # drop analytic; use shots=None for analytic mode.")

add("Release 0.15.0 (#1079): the `analytic` attribute of devices is no longer a plain attribute; Device.analytic is a read-only property (`shots is None`, 'kept for backwards compatibility') with no setter. v0.14.1 QubitDevice/DefaultGaussian assigned `self.analytic = analytic`. Client or plugin code that assigns `dev.analytic = ...` / `self.analytic = ...` now raises AttributeError. Reads still work.",
    ["git show v0.15.1:pennylane/_device.py (analytic property ~line 210)", "git diff v0.14.1 v0.15.1 -- pennylane/_qubit_device.py pennylane/devices/default_gaussian.py"],
    None, "write",
    [T("pennylane.Device","analytic",True), T("pennylane._device.Device","analytic",True),
     T("pennylane.QubitDevice","analytic",True), T("pennylane._qubit_device.QubitDevice","analytic",True),
     T("pennylane.devices.default_qubit.DefaultQubit","analytic",True), T("pennylane.devices.default_mixed.DefaultMixed","analytic",True),
     T("pennylane.devices.default_gaussian.DefaultGaussian","analytic",True)],
    "Before: dev.analytic = False -> After: dev.shots = 1000. Before: dev.analytic = True -> After: dev.shots = None.")

add("Release 0.15.0 (#1100): all tape-mode switching functions were removed (tape mode is the only core): qml.enable_tape, qml.disable_tape, qml.tape_mode_active, and qml.tape.enable_tape/disable_tape/tape_mode_active. Verified: `from .tape import enable_tape, disable_tape, tape_mode_active` and the trailing `enable_tape()` are gone from pennylane/__init__.py at v0.15.1, and pennylane/tape/__init__.py no longer defines them.",
    [CL+" (#1100)", "git show v0.14.1:pennylane/__init__.py", "git show v0.15.1:pennylane/tape/__init__.py"],
    "method_removal", "reference",
    [T("pennylane.enable_tape"), T("pennylane.disable_tape"), T("pennylane.tape_mode_active"),
     T("pennylane.tape.enable_tape"), T("pennylane.tape.disable_tape"), T("pennylane.tape.tape_mode_active")],
    "Before: qml.enable_tape() -> After: (delete the call; tape mode is always active). Before: if qml.tape_mode_active(): ... -> After: treat as always True. qml.disable_tape() has no replacement (old core is gone).")

add("Release 0.15.0 (#1100): the old PennyLane core was removed, including the `pennylane.qnodes` package (BaseQNode, JacobianQNode, QubitQNode, CVQNode, PassthruQNode, ReversibleQNode, qnode, QNode, QuantumFunctionError). Verified: pennylane/qnodes/* deleted between the tags. Replacements that exist at v0.15.1: qml.QNode and qml.qnode (pennylane/qnode.py), qml.QuantumFunctionError (pennylane/__init__.py:64). The old per-device QNode classes have no direct replacement.",
    [CL+" (#1100)", "git diff --name-status v0.14.1 v0.15.1 -- pennylane/qnodes"],
    "class_removal", "reference", [T("pennylane.qnodes")],
    "Before: from pennylane.qnodes import QNode, qnode, QuantumFunctionError -> After: import pennylane as qml; qml.QNode, qml.qnode, qml.QuantumFunctionError (or from pennylane.qnode import QNode, qnode). For BaseQNode/JacobianQNode/QubitQNode/CVQNode/PassthruQNode/ReversibleQNode and `interface=`/`diff_method=` use cases, rewrite against qml.QNode(func, device, interface=..., diff_method=...).",
    flag=True, info="Release notes only say the old core was removed; no per-class migration for BaseQNode/JacobianQNode/QubitQNode/CVQNode/PassthruQNode/ReversibleQNode exists, so the fix depends on how the client used them.")

add("Release 0.15.0 (#1100): `pennylane.variable` (class Variable) was removed with the old core. Verified: pennylane/variable.py deleted between the tags and no Variable class exists at v0.15.1.",
    [CL+" (#1100)", "git diff --name-status v0.14.1 v0.15.1 -- pennylane/variable.py"],
    "class_removal", "reference", [T("pennylane.variable")],
    "No replacement is documented. Variable was an old-core placeholder for QNode arguments; tape mode records plain parameters (qml.numpy tensors with requires_grad).",
    flag=True, info="No upstream migration for pennylane.variable.Variable; the fix depends on how the client used it.")

add("Release 0.15.0 (#1100): `pennylane.tape.interfaces` moved to `pennylane.interfaces`. Verified: pennylane/tape/interfaces/{__init__,autograd,tf,torch}.py deleted and pennylane/interfaces/* now holds the tape interfaces (e.g. AutogradInterface at pennylane/interfaces/autograd.py:27; the old pennylane/interfaces/autograd.py defined to_autograd instead). The release note says import locations are unaffected, but the module path is.",
    [CL+" (#1100)", "git diff --name-status v0.14.1 v0.15.1 -- pennylane/tape/interfaces pennylane/interfaces"],
    "alias_removal", "reference", [T("pennylane.tape.interfaces")],
    "Before: from pennylane.tape.interfaces.autograd import AutogradInterface -> After: from pennylane.interfaces.autograd import AutogradInterface (same for tf, torch).")

add("Release 0.15.0 (#1100): the `pennylane.tape.tapes` subpackage was flattened into `pennylane.tape`. Verified renames: tape/tapes/{tape,jacobian_tape,qubit_param_shift,reversible,cv_param_shift}.py -> tape/{...}.py; tape/tapes/__init__.py deleted. The classes QuantumTape, JacobianTape, QubitParamShiftTape, CVParamShiftTape, ReversibleTape are still exported from pennylane.tape.",
    [CL+" (#1100)", "git diff --name-status v0.14.1 v0.15.1 -- pennylane/tape"],
    "alias_removal", "reference", [T("pennylane.tape.tapes")],
    "Before: from pennylane.tape.tapes import QuantumTape / from pennylane.tape.tapes.tape import QuantumTape -> After: from pennylane.tape import QuantumTape / from pennylane.tape.tape import QuantumTape.")

add("Release 0.15.0 (#1100): `pennylane.tape.qnode` merged into `pennylane.qnode`, and `QNode`, `qnode`, `draw` are no longer exported by `pennylane.tape`. Verified: pennylane/tape/qnode.py renamed to pennylane/qnode.py; pennylane/tape/__init__.py at v0.15.1 exports only QuantumTape, get_active_tape, JacobianTape, CVParamShiftTape, QubitParamShiftTape, ReversibleTape, OperationRecorder. draw now lives in pennylane.transforms (qml.draw); metric_tensor in pennylane.transforms.",
    [CL+" (#1100)", "git show v0.15.1:pennylane/tape/__init__.py", "git show v0.15.1:pennylane/transforms/__init__.py"],
    "alias_removal", "reference",
    [T("pennylane.tape.qnode"), T("pennylane.tape.QNode"), T("pennylane.tape.draw")],
    "Before: from pennylane.tape import QNode, qnode, draw / from pennylane.tape.qnode import QNode -> After: qml.QNode, qml.qnode, qml.draw (pennylane.qnode.QNode; pennylane.transforms.draw).")

add("Release 0.15.0 (#1100): `pennylane.tape.transforms` removed; its metric_tensor moved to pennylane/transforms/metric_tensor.py. Caution: the old tape-level `pennylane.tape.transforms.metric_tensor(tape, diag_approx=False, wrt=None)` is now named `metric_tensor_tape` in pennylane.transforms, while `pennylane.transforms.metric_tensor` (qml.metric_tensor) takes a QNode `(qnode, diag_approx=False, only_construct=False)`.",
    [CL+" (#1100)", "git show v0.14.1:pennylane/tape/transforms/metric_tensor.py", "git show v0.15.1:pennylane/transforms/metric_tensor.py"],
    "alias_removal", "reference", [T("pennylane.tape.transforms")],
    "Before: from pennylane.tape.transforms import metric_tensor; metric_tensor(tape) -> After: from pennylane.transforms import metric_tensor_tape; metric_tensor_tape(tape). For QNodes keep qml.metric_tensor(qnode).")

add("Release 0.15.0 (#1100): `pennylane._queuing` and `pennylane.tape.queuing` were merged into `pennylane.queuing`; `pennylane.tape` no longer re-exports AnnotatedQueue, Queue, QueuingContext. The old-core `pennylane._queuing.OperationRecorder` class was removed (OperationRecorder is now pennylane.tape.OperationRecorder). qml.QueuingContext remains importable at top level. Verified: pennylane/_queuing.py deleted, tape/queuing.py renamed to queuing.py.",
    [CL+" (#1100)", "git diff --name-status v0.14.1 v0.15.1 -- pennylane"],
    "alias_removal", "reference",
    [T("pennylane._queuing"), T("pennylane.tape.queuing"), T("pennylane.tape.AnnotatedQueue"),
     T("pennylane.tape.Queue"), T("pennylane.tape.QueuingContext")],
    "Before: from pennylane._queuing import QueuingContext / from pennylane.tape.queuing import AnnotatedQueue -> After: from pennylane.queuing import QueuingContext, AnnotatedQueue.")

add("Release 0.15.0 (#1100): `pennylane.tape.measure` merged into `pennylane.measure`; pennylane.tape no longer re-exports MeasurementProcess, state, density_matrix. Verified: tape/measure.py deleted; pennylane/measure.py now defines MeasurementProcess, state, density_matrix (qml.state, qml.density_matrix remain top-level).",
    [CL+" (#1100)", "git diff v0.14.1 v0.15.1 -- pennylane/measure.py"],
    "alias_removal", "reference",
    [T("pennylane.tape.measure"), T("pennylane.tape.MeasurementProcess"), T("pennylane.tape.state"), T("pennylane.tape.density_matrix")],
    "Before: from pennylane.tape.measure import MeasurementProcess -> After: from pennylane.measure import MeasurementProcess.")

add("Release 0.15.0 (#1100): `pennylane.tape.operation` (tape-mode patches of Operation/Tensor) and `pennylane.tape.circuit_graph` (TapeCircuitGraph) were merged into `pennylane.operation` and `pennylane.circuit_graph.CircuitGraph`. Verified: both files deleted; CircuitGraph at v0.15.1 has the former TapeCircuitGraph signature.",
    [CL+" (#1100)", "git diff --name-status v0.14.1 v0.15.1 -- pennylane/tape pennylane/circuit_graph.py"],
    "class_removal", "reference",
    [T("pennylane.tape.operation"), T("pennylane.tape.circuit_graph"), T("pennylane.tape.TapeCircuitGraph")],
    "Before: from pennylane.tape.circuit_graph import TapeCircuitGraph -> After: from pennylane.circuit_graph import CircuitGraph (same constructor (ops, obs, wires, par_info=None, trainable_params=None)). pennylane.tape.operation has no public contents to import; use pennylane.operation.")

add("Release 0.15.0 (#1100): `pennylane.tape.TapeOperationRecorder` was renamed/moved to `pennylane.tape.OperationRecorder` (pennylane/tape/operation_recorder.py); `pennylane.tape.TapeTemplateDecorator` no longer exists. Verified by grep at both tags.",
    [CL+" (#1100)", "git grep -n 'TapeOperationRecorder\\|TapeTemplateDecorator' v0.14.1 v0.15.1 -- pennylane"],
    "class_removal", "reference",
    [T("pennylane.tape.TapeOperationRecorder"), T("pennylane.tape.TapeTemplateDecorator")],
    "Before: qml.tape.TapeOperationRecorder() -> After: qml.tape.OperationRecorder(). TapeTemplateDecorator: no replacement found (use qml.template).",
    flag=True, info="No upstream evidence of a TapeTemplateDecorator replacement; qml.template is inferred only for the template decorator role.")

add("Release 0.15.0 (#1100): CircuitGraph constructor signature changed from the old-core `CircuitGraph(ops, variable_deps, wires)` to `CircuitGraph(ops, obs, wires, par_info=None, trainable_params=None)` (the former TapeCircuitGraph). In v0.14.1 tape mode patched qml.CircuitGraph with TapeCircuitGraph at import, so default clients already used the new form; only code importing pennylane.circuit_graph.CircuitGraph directly in old-core form is affected.",
    ["git show v0.14.1:pennylane/circuit_graph.py", "git show v0.15.1:pennylane/circuit_graph.py", CL+" (#1100)"],
    None, "call",
    [T("pennylane.circuit_graph.CircuitGraph","__init__"), T("pennylane.CircuitGraph","__init__")],
    "Before: CircuitGraph(ops, variable_deps, wires) -> After: CircuitGraph(ops, obs, wires, par_info=None, trainable_params=None).")

add("Release 0.15.0 (#1067, #1081): if only one argument of the function differentiated by `qml.grad` has requires_grad=True, the returned gradient is now a NumPy array instead of a tuple of length 1. Verified: `_grad.py` at v0.15.1 sets `argnum = argnum[0]` when len(argnum)==1. Code that indexes the result with [0] or unpacks it now indexes into the array.",
    [CL+" (#1067, #1081)", "git diff v0.14.1 v0.15.1 -- pennylane/_grad.py"],
    None, "call", [T("pennylane.grad"), T("pennylane._grad.grad")],
    "Before: (g,) = qml.grad(cost)(x) or g = qml.grad(cost)(x)[0] -> After: g = qml.grad(cost)(x).")

add("Release 0.15.0 (#1103): QubitDevice.statistics, estimate_probability, expval, var, sample gained the keyword arguments `shot_range=None, bin_size=None`, and QubitDevice now passes them to expval/var/sample/probability. Verified at v0.15.1 (_qubit_device.py:326, 597, 735, 747, 759). Device subclasses (plugins) overriding these methods with the old signature (e.g. `expval(self, observable)`) will raise TypeError.",
    [CL+" (#1103)", "git diff v0.14.1 v0.15.1 -- pennylane/_qubit_device.py"],
    "optional_param_addition", "subclass",
    [T("pennylane.QubitDevice"), T("pennylane._qubit_device.QubitDevice"),
     T("pennylane.devices.default_qubit.DefaultQubit"), T("pennylane.devices.DefaultQubit")],
    "Before: def expval(self, observable): -> After: def expval(self, observable, shot_range=None, bin_size=None): (same for var, sample, estimate_probability(wires=None, shot_range=None, bin_size=None), statistics(observables, shot_range=None, bin_size=None)); honour shot_range/bin_size or ignore them when only analytic.")

add("Release 0.15.0 (#1128): QubitUnitary now validates that the input matrix is two-dimensional (`U.ndim != 2 or U.shape[0] != U.shape[1]` raises ValueError 'Operator must be a square matrix.'). Verified in pennylane/ops/qubit.py diff. Inputs with ndim != 2 (e.g. 1D or 3D arrays) that previously passed or raised IndexError now raise ValueError.",
    [CL+" (#1128)", "git diff v0.14.1 v0.15.1 -- pennylane/ops/qubit.py"],
    None, "call",
    [T("pennylane.QubitUnitary","__init__"), T("pennylane.ops.qubit.QubitUnitary","__init__"), T("pennylane.ops.QubitUnitary","__init__")],
    "Pass a 2D square unitary array, e.g. qml.QubitUnitary(U.reshape(2**n, 2**n), wires=...).")

add("Release 0.15.1 (#1211): deprecation warnings were changed from DeprecationWarning to UserWarning. Verified: VQECost.__init__ warns with DeprecationWarning at v0.14.1 and UserWarning at v0.15.1 (pennylane/vqe/vqe.py:549); AmplitudeEmbedding's PendingDeprecationWarning is also gone from the tree. Code using pytest.warns(DeprecationWarning) or warning filters on that category no longer catches them.",
    [CL+" (0.15.1, #1211)", "git diff v0.14.1 v0.15.1 -- pennylane/vqe/vqe.py"],
    None, "call", [T("pennylane.VQECost","__init__"), T("pennylane.vqe.VQECost","__init__")],
    "Before: pytest.warns(DeprecationWarning) / warnings.filterwarnings('ignore', category=DeprecationWarning) -> After: use category=UserWarning (or match on the message).")

add("Release 0.15.0 (#1216): the device test suite no longer accepts `analytic`. Verified: `pennylane.devices.tests.test_device(device_name, analytic=None, shots=None, ...)` (v0.14.1) became `test_device(device_name, shots=0, skip_ops=True, ...)` (v0.15.1); the --analytic CLI option and the analytic key in the device_kwargs fixture are gone; pass shots=None for analytic mode.",
    [CL+" (#1216)", "git diff v0.14.1 v0.15.1 -- pennylane/devices/tests/__init__.py"],
    "optional_param_removal", "call", [T("pennylane.devices.tests.test_device")],
    "Before: test_device('default.qubit', analytic=False, shots=10000) -> After: test_device('default.qubit', shots=10000). Before: analytic=True -> After: shots=None.")

json.dump({"breaking_changes": bcs}, open(sys.argv[1], "w"), indent=2)
print(len(bcs))
