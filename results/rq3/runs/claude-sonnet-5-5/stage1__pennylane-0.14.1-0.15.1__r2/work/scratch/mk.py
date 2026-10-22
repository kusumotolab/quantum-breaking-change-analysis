import json
CL="CHANGELOG.md (.github/CHANGELOG.md, v0.15.0 'Breaking changes')"
def T(fqn, member=None, unc=False):
    d={"fqn":fqn,"member":member}
    if unc: d["uncertain"]=True
    return d
bcs=[]
def add(desc, ref, typ, ch, ad, bt=None, req=False, ri=""):
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bt,
      "Changed_object":ch,"Adaptation_method":ad,"RequireInfoFlag":req,"RequireInfo":ri})
devs=["pennylane.devices.default_qubit.DefaultQubit","pennylane.devices.DefaultQubit",
 "pennylane.devices.default_gaussian.DefaultGaussian","pennylane.devices.DefaultGaussian",
 "pennylane.devices.default_mixed.DefaultMixed","pennylane.devices.DefaultMixed",
 "pennylane.devices.default_qubit_tf.DefaultQubitTF","pennylane.devices.default_qubit_autograd.DefaultQubitAutograd",
 "pennylane.devices.default_qubit_jax.DefaultQubitJax"]
# 0
add("Release 0.15.0 (#1079, #1196): the `analytic` argument of devices is removed. Passing `analytic=` to Device/QubitDevice or to the built-in devices (DefaultQubit, DefaultGaussian, DefaultMixed, DefaultQubitTF/Autograd/Jax) now raises DeviceError('The analytic argument has been replaced by shots=None'); the parameter is keyword-only and defaults to None in 0.15.1 (v0.14.1: `analytic=True`). Confirmed in pennylane/_device.py (lines 121-127 at v0.15.1).",
 [CL,"PR #1079","PR #1196","pennylane/_device.py@v0.15.1"],"call",
 {"type":"call","targets":[T("pennylane.device")]+[T(d) for d in devs],"argFilters":{"keywords":["analytic"]}},
 "Before: qml.device('default.qubit', wires=2, analytic=True) / analytic=False, shots=100\nAfter: qml.device('default.qubit', wires=2, shots=None) / shots=100 (shots=None is the analytic mode).",
 "optional_param_removal")
# 1
add("Release 0.15.0 (#1079): `shots` became the single source of truth for analytic vs sampled results, and its default changed from 1000 (with analytic=True) to None on QubitDevice, DefaultQubit, DefaultGaussian, DefaultMixed, DefaultQubitTF/Autograd/Jax and beta DefaultTensor. Consequently a device created with an explicit `shots=N` and no `analytic=False` was analytic (shots ignored) in 0.14.1 and now returns finite-sample stochastic results. Confirmed from __init__ signatures at both tags.",
 [CL,"PR #1079","pennylane/devices/default_qubit.py@v0.14.1:128 vs @v0.15.1:133"],"call",
 {"type":"call","targets":[T("pennylane.device")]+[T(d) for d in devs]+[T("pennylane.beta.devices.default_tensor.DefaultTensor")],"argFilters":{"keywords":["shots"]}},
 "Before: qml.device('default.qubit', wires=2, shots=1000)  # analytic in 0.14\nAfter: use shots=None to keep exact analytic results; keep shots=N only if sampled results are wanted.",
 "default_value_change")
# 2
add("Release 0.15.0 (#1100): the `analytic` attribute of devices is no longer a plain attribute set in the constructor. In 0.15.1 `Device.analytic` is a read-only property (`shots is None`), so assigning `dev.analytic = ...` raises AttributeError; reading still works for backwards compatibility. No setter exists at v0.15.1 (git grep analytic.setter finds nothing).",
 [CL,"PR #1079","pennylane/_device.py@v0.15.1:209-214"],"write",
 {"type":"write","targets":[T("pennylane.Device","analytic",True),T("pennylane._device.Device","analytic",True),T("pennylane.QubitDevice","analytic",True),T("pennylane._qubit_device.QubitDevice","analytic",True)]},
 "Before: dev.analytic = False\nAfter: dev.shots = <int> (or dev.shots = None for analytic).",
 "field_removal")
# 3 QubitDevice.__init__ reorder
add("Release 0.15.0 (#1079): QubitDevice.__init__ signature changed from (wires=1, shots=1000, analytic=True, cache=0) at v0.14.1 to (wires=1, shots=None, cache=0, analytic=None) at v0.15.1: `cache` and `analytic` swapped positions, and `analytic` now raises. Device subclasses calling super().__init__ positionally break.",
 [CL,"pennylane/_qubit_device.py@v0.14.1:115 vs @v0.15.1:114"],"subclass",
 {"type":"subclass","targets":[T("pennylane.QubitDevice"),T("pennylane._qubit_device.QubitDevice")]},
 "Before: super().__init__(wires, shots, analytic, cache)\nAfter: super().__init__(wires, shots, cache=cache)  # drop analytic; use shots=None for analytic",
 "param_reordering")
# 4 shot_range/bin_size
add("Release 0.15.0 (#1103): QubitDevice.expval/var/sample/probability/estimate_probability/statistics gain keyword arguments `shot_range=None, bin_size=None` (v0.14.1: expval(self, observable), var(self, observable), sample(self, observable), statistics(self, observables), probability(self, wires=None)). Device subclasses overriding these methods, or calling them with the old signature, must accept the new keywords since the base class now passes them. Signatures confirmed at both tags.",
 [CL,"PR #1103","pennylane/_qubit_device.py@v0.15.1:326,597,646,735,747,759"],"subclass",
 {"type":"subclass","targets":[T("pennylane.QubitDevice"),T("pennylane._qubit_device.QubitDevice")]},
 "Before: def expval(self, observable): ...\nAfter: def expval(self, observable, shot_range=None, bin_size=None): ...  (same for var, sample, probability, estimate_probability, statistics)",
 "optional_param_addition")
# 5 qnodes / variable
add("Release 0.15.0 (#1100): the old (non-tape) PennyLane core is removed. Modules pennylane.qnodes (BaseQNode, CVQNode, JacobianQNode, QubitQNode, PassthruQNode, ReversibleQNode, qnode, QNode, QuantumFunctionError) and pennylane.variable (Variable) are deleted (all files absent at v0.15.1). The top-level qml.QNode / qml.qnode / qml.QuantumFunctionError remain (qml.QNode now from pennylane.qnode; QuantumFunctionError defined in pennylane/__init__.py). The changelog names `pennylane.variables`; the actual module in the source is pennylane/variable.py, so both are listed.",
 [CL,"PR #1100","git diff --name-status v0.14.1 v0.15.1"],"reference",
 {"type":"reference","targets":[T("pennylane.qnodes"),T("pennylane.variable"),T("pennylane.variables")]},
 "Before: from pennylane.qnodes import QNode, qnode / QuantumFunctionError; from pennylane.variable import Variable\nAfter: from pennylane import QNode, qnode, QuantumFunctionError (or pennylane.qnode.QNode). Variable has no replacement: use the tape-based QNode and plain arguments.",
 "class_removal")
# 6 tape mode
add("Release 0.15.0 (#1100): all tape-mode functions are removed because tape mode is now the only mode: enable_tape, disable_tape and tape_mode_active are gone from pennylane and pennylane.tape (defined in pennylane/tape/__init__.py at v0.14.1, absent at v0.15.1; top-level `from .tape import enable_tape...` removed).",
 [CL,"PR #1100","pennylane/tape/__init__.py@v0.14.1:166,219,237"],"reference",
 {"type":"reference","targets":[T("pennylane.enable_tape"),T("pennylane.disable_tape"),T("pennylane.tape_mode_active"),T("pennylane.tape.enable_tape"),T("pennylane.tape.disable_tape"),T("pennylane.tape.tape_mode_active")]},
 "Before: qml.enable_tape(); if qml.tape_mode_active(): ...\nAfter: delete the calls; tape mode is always on (qml.tape_mode_active() == True).",
 "method_removal")
# 7 tape submodules moved
add("Release 0.15.0 (#1100): the pennylane.tape subpackage was restructured; contrary to the changelog's 'no effect on import location', the old locations no longer exist: pennylane.tape.qnode -> pennylane.qnode; pennylane.tape.measure -> pennylane.measure; pennylane.tape.operation -> pennylane.operation; pennylane.tape.queuing -> pennylane.queuing; pennylane._queuing -> pennylane.queuing; pennylane.tape.circuit_graph (TapeCircuitGraph) -> pennylane.circuit_graph.CircuitGraph; pennylane.tape.tapes.* -> pennylane.tape.*; pennylane.tape.transforms(.metric_tensor) -> pennylane.transforms(.metric_tensor); pennylane.tape.interfaces -> pennylane.interfaces. The tape package __init__ no longer re-exports QNode, qnode, draw, MeasurementProcess, state, density_matrix, AnnotatedQueue, Queue, QueuingContext, TapeCircuitGraph, measure, transforms. Confirmed from `git diff -M --name-status` (deleted/renamed files) and pennylane/tape/__init__.py at v0.15.1 (imports only QuantumTape, get_active_tape, JacobianTape, CVParamShiftTape, QubitParamShiftTape, ReversibleTape, OperationRecorder).",
 [CL,"PR #1100","git diff -M --name-status v0.14.1 v0.15.1","pennylane/tape/__init__.py@v0.15.1"],"reference",
 {"type":"reference","targets":[T(x) for x in [
 "pennylane.tape.qnode","pennylane.tape.measure","pennylane.tape.operation","pennylane.tape.queuing","pennylane._queuing",
 "pennylane.tape.circuit_graph","pennylane.tape.tapes","pennylane.tape.transforms","pennylane.tape.interfaces",
 "pennylane.tape.QNode","pennylane.tape.draw","pennylane.tape.MeasurementProcess","pennylane.tape.state","pennylane.tape.density_matrix",
 "pennylane.tape.AnnotatedQueue","pennylane.tape.Queue","pennylane.tape.QueuingContext","pennylane.tape.TapeCircuitGraph"]]},
 "Before: from pennylane.tape.qnode import QNode; from pennylane.tape.tapes import QuantumTape; from pennylane._queuing import AnnotatedQueue; from pennylane.tape.interfaces.autograd import AutogradInterface\nAfter: from pennylane.qnode import QNode; from pennylane.tape import QuantumTape; from pennylane.queuing import AnnotatedQueue; from pennylane.interfaces.autograd import AutogradInterface. TapeCircuitGraph -> pennylane.CircuitGraph; pennylane.tape.measure.X -> pennylane.measure.X; pennylane.tape.transforms.metric_tensor -> pennylane.transforms.metric_tensor.",
 "alias_removal")
# 8 recorders
add("Release 0.15.0 (#1100): the OperationRecorder classes were merged: the old queue-based `pennylane._queuing.OperationRecorder` and `pennylane.tape.TapeOperationRecorder` are removed in favour of `pennylane.tape.OperationRecorder` (pennylane/tape/operation_recorder.py, a QuantumTape subclass). The new class is a tape, not a Queue, so its interface differs from the removed _queuing version.",
 [CL,"PR #1100","pennylane/tape/operation_recorder.py@v0.15.1"],"reference",
 {"type":"reference","targets":[T("pennylane._queuing.OperationRecorder"),T("pennylane.tape.TapeOperationRecorder")]},
 "Before: from pennylane._queuing import OperationRecorder / qml.tape.TapeOperationRecorder\nAfter: from pennylane.tape import OperationRecorder (a QuantumTape; read .operations/.queue)",
 "class_removal",True,"The release note only lists the merge; the semantic differences of the tape-based OperationRecorder against the removed queue-based one were not enumerated or checked.")
# 9 old interfaces functions
add("Release 0.15.0 (#1100): the old-core interface converters in pennylane.interfaces are removed: to_autograd, to_tf, to_torch, unflatten_tf, unflatten_torch, kwargs_to_numpy (pennylane/interfaces/{autograd,tf,torch}.py at v0.14.1 define them; at v0.15.1 these files hold the tape AutogradInterface, TFInterface, TorchInterface classes instead; args_to_numpy is kept in interfaces/torch.py). git grep finds no to_autograd/to_tf/to_torch definition at v0.15.1; qnode.to_tf()/to_torch() methods are on QNode.",
 [CL,"PR #1100","git diff v0.14.1 v0.15.1 -- pennylane/interfaces"],"reference",
 {"type":"reference","targets":[T("pennylane.interfaces.autograd.to_autograd"),T("pennylane.interfaces.tf.to_tf"),T("pennylane.interfaces.tf.unflatten_tf"),T("pennylane.interfaces.torch.to_torch"),T("pennylane.interfaces.torch.unflatten_torch"),T("pennylane.interfaces.torch.kwargs_to_numpy")]},
 "Before: from pennylane.interfaces.torch import to_torch; to_torch(qnode)\nAfter: use the QNode method `qnode.to_torch()` / `qnode.to_tf()` or construct QNode(..., interface='torch'|'tf'|'autograd').",
 "method_removal",True,"No migration is given by the upstream notes for these helpers; the QNode-method replacement is inferred from source and is not documented as an official mapping.")
# 10 grad
add("Release 0.15.0 (#1067, #1081): qml.grad now returns a NumPy array rather than a tuple of length 1 when only one argument has requires_grad=True (argnum collapsed to an int when len(argnum)==1 in pennylane/_grad.py). Return type change behind an unchanged signature; confirmed by the diff of _grad.py.",
 [CL,"PR #1067","PR #1081","pennylane/_grad.py@v0.15.1"],"call",
 {"type":"call","targets":[T("pennylane.grad"),T("pennylane._grad.grad")]},
 "Before: (g,) = qml.grad(cost)(x)  or  g = qml.grad(cost)(x)[0]\nAfter: g = qml.grad(cost)(x)",
 None)
# 11 test suite
add("Release 0.15.0 (#1216): the device test suite (pennylane.devices.tests) no longer accepts the `analytic` keyword: conftest at v0.14.1 built device_kwargs['analytic'] from the --analytic option; at v0.15.1 it is removed from device kwargs (the option string remains in conftest but is no longer forwarded). Only relevant to plugins running the device test suite.",
 [CL,"PR #1216","pennylane/devices/tests/conftest.py"],"environment",
 {"type":"environment"},
 "Before: pytest --device=X --analytic=False\nAfter: pytest --device=X --shots=None (analytic) or --shots=N; conftest at v0.15.1 defines --shots and 'None' maps to shots=None, and no longer forwards analytic.",
 None)
json.dump({"breaking_changes":bcs},open("../bc_final_list.json","w"),indent=2)
