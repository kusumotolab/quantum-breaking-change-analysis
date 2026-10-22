import json
CL="PennyLane .github/CHANGELOG.md, Release 0.15.0 'Breaking changes'"
def T(fqn,member=None,unc=None):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
bcs=[]
def add(desc,ref,bt,typ,targets,adapt,flag=False,info="",filt=None,mods=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filt: co["argFilters"]=filt
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bt,"Changed_object":co,"Adaptation_method":adapt,"RequireInfo":info,"RequireInfoFlag":flag})

DEV=["pennylane.devices.default_qubit.DefaultQubit","pennylane.devices.default_mixed.DefaultMixed","pennylane.devices.default_gaussian.DefaultGaussian","pennylane.devices.default_qubit_tf.DefaultQubitTF"]
# 0
add("0.15.0 (#1079, #1196): the `analytic` argument of devices was removed; `shots=None` now means analytic. `Device.__init__` raises DeviceError('The analytic argument has been replaced by shots=None...') when analytic is not None (checked in pennylane/_device.py at v0.15.1). The default.qubit, default.mixed, default.gaussian and default.qubit.tf constructors take `analytic` only as a keyword-only argument, and `qml.device` forwards keyword arguments, so passing the `analytic` keyword breaks.",
 [CL,"PR #1079","PR #1196","commit 9a3cee8ba","commit c5b33b46a","pennylane/_device.py v0.15.1:121-128"],None,"call",
 [T("pennylane.device")]+[T(d,"__init__") for d in DEV],
 "Before: qml.device('default.qubit', wires=2, analytic=True) / analytic=False, shots=100 -> After: qml.device('default.qubit', wires=2, shots=None) for analytic results; qml.device('default.qubit', wires=2, shots=100) for sampled results.",
 filt={"keywords":["analytic"]})
# 1
add("0.15.0 (#1079): default `shots` changed in the device constructors: DefaultQubit, DefaultMixed, DefaultGaussian, DefaultQubitTF and QubitDevice went from `shots=1000, analytic=True` to `shots=None`. At v0.14.1 `analytic=True` was the default and `shots` was ignored unless `analytic=False` was passed, so `qml.device('default.qubit', wires=2, shots=100)` returned exact results. At v0.15.1 `shots` alone decides: an integer gives stochastic, sampled estimates. Calls that pass `shots` without `analytic` change behaviour silently.",
 [CL,"PR #1079","pennylane/devices/default_qubit.py v0.14.1:128 and v0.15.1:133","pennylane/_qubit_device.py v0.14.1:115 and v0.15.1:114"],"default_value_change","call",
 [T("pennylane.device")]+[T(d,"__init__") for d in DEV],
 "Before: qml.device('default.qubit', wires=2, shots=100)  # analytic result, shots ignored -> After: qml.device('default.qubit', wires=2, shots=None)  # to keep exact results; keep shots=100 only if sampled results are intended.",
 filt={"keywords":["shots"]})
# 2
add("0.15.0 (#1079): `QubitDevice.__init__` parameters changed from `(wires=1, shots=1000, analytic=True, cache=0)` to `(wires=1, shots=None, cache=0, analytic=None)`. `analytic` moved from the third to the fourth position and a non-None value raises DeviceError. A plugin device that subclasses QubitDevice and calls `super().__init__(wires, shots, analytic)` now passes the analytic flag as `cache`. Subclasses that assign `self.analytic = ...` fail as well, since `Device.analytic` is now a read-only property (only `shots` has a setter).",
 [CL,"PR #1079","pennylane/_qubit_device.py v0.14.1:115, v0.15.1:114","pennylane/_device.py v0.15.1:209-216"],"param_reordering","subclass",
 [T("pennylane.QubitDevice"),T("pennylane._qubit_device.QubitDevice"),T("pennylane.Device"),T("pennylane._device.Device")],
 "Before: super().__init__(wires, shots, analytic, cache=cache); self.analytic = analytic -> After: super().__init__(wires, shots, cache=cache); use shots=None for analytic mode and read self.analytic (read-only property, equal to shots is None).")
# 3
add("0.15.0 (#1079): `Device.analytic` / `QubitDevice.analytic` is no longer a plain attribute. It is a read-only property derived from `shots is None`, so assignment `dev.analytic = ...` raises AttributeError. Reads still work.",
 [CL,"PR #1079","pennylane/_device.py v0.15.1:209-216 (property without setter)"],"field_removal","write",
 [T("pennylane.Device","analytic",True),T("pennylane.QubitDevice","analytic",True),T("pennylane._device.Device","analytic",True),T("pennylane._qubit_device.QubitDevice","analytic",True)],
 "Before: dev.analytic = False -> After: dev.shots = 1000 (analytic mode: dev.shots = None).")
# 4
add("0.15.0 (#1103): the QubitDevice statistics methods gained the keyword arguments `shot_range` and `bin_size`. `QubitDevice.statistics` now calls `self.expval(obs, shot_range=..., bin_size=...)`, `self.var(...)`, `self.sample(...)` and `self.probability(wires=..., shot_range=..., bin_size=...)`. Signatures at v0.14.1 were expval(self, observable), var(self, observable), sample(self, observable), probability(self, wires=None), estimate_probability(self, wires=None), statistics(self, observables). A device subclassing QubitDevice that overrides these with the old signature raises TypeError at execution.",
 [CL,"PR #1103","pennylane/_qubit_device.py v0.14.1:320,546,576,664,675,686 and v0.15.1:326,597,646,735,747,759"],"optional_param_addition","subclass",
 [T("pennylane.QubitDevice"),T("pennylane._qubit_device.QubitDevice")],
 "Before: def expval(self, observable): ... -> After: def expval(self, observable, shot_range=None, bin_size=None): ... (likewise var, sample, probability(self, wires=None, shot_range=None, bin_size=None), estimate_probability, statistics(self, observables, shot_range=None, bin_size=None)); pass them on to self.sample / self.estimate_probability, as QubitDevice does.")
# 5
add("0.15.0 (#1100): the old PennyLane core was removed: modules `pennylane.variable` (Variable class) and the package `pennylane.qnodes` (BaseQNode, JacobianQNode, CVQNode, QubitQNode, ReversibleQNode, PassthruQNode, DeviceJacobianQNode and `pennylane.qnodes.decorator.qnode`) no longer exist at v0.15.1 (git diff --name-status shows them deleted). At v0.14.1 `pennylane.qnodes` was the source of `qml.qnode`/`qml.QNode`.",
 [CL,"PR #1100","commit c02ec7896","git diff --name-status v0.14.1 v0.15.1: D pennylane/variable.py, D pennylane/qnodes/*"],"class_removal","reference",
 [T("pennylane.variable"),T("pennylane.qnodes")],
 "Before: from pennylane.qnodes import qnode, QNode -> After: from pennylane import qnode, QNode (pennylane.qnode.QNode / pennylane.qnode.qnode). No replacement for pennylane.variable.Variable and the old-core QNode subclasses; the fix depends on how the client used them.",
 flag=True,info="The notes give no migration for Variable or the old-core QNode subclasses (JacobianQNode, CVQNode, ...); only the qnode/QNode entry points have a replacement (pennylane.qnode).")
# 6
add("0.15.0 (#1100): module `pennylane._queuing` was removed; its content now lives in `pennylane.queuing` (git rename detected: pennylane/tape/queuing.py -> pennylane/queuing.py, pennylane/_queuing.py deleted). `pennylane.queuing` provides QueuingContext, Queue, AnnotatedQueue, QueuingError at v0.15.1. The old OperationRecorder from `_queuing` was merged into `pennylane.tape.OperationRecorder`.",
 [CL,"PR #1100","git diff --name-status v0.14.1 v0.15.1: D pennylane/_queuing.py, R096 pennylane/tape/queuing.py -> pennylane/queuing.py","pennylane/queuing.py v0.15.1:21-224"],"alias_removal","reference",
 [T("pennylane._queuing"),T("pennylane.tape.queuing")],
 "Before: from pennylane._queuing import QueuingContext (or pennylane.tape.queuing) -> After: from pennylane.queuing import QueuingContext (qml.QueuingContext is also exported). OperationRecorder: from pennylane.tape import OperationRecorder.")
# 7
add("0.15.0 (#1100): the new core was moved out of the `pennylane.tape` sub-packages. Deleted/renamed at v0.15.1: `pennylane.tape.interfaces` -> `pennylane.interfaces` (AutogradInterface, TFInterface, TorchInterface keep their names); `pennylane.tape.tapes[.x]` -> `pennylane.tape.x` (tape, jacobian_tape, cv_param_shift, qubit_param_shift, reversible); `pennylane.tape.qnode` -> `pennylane.qnode`; `pennylane.tape.measure` -> `pennylane.measure` (merged); `pennylane.tape.operation` deleted (merged into `pennylane.operation`); `pennylane.tape.circuit_graph` deleted (TapeCircuitGraph merged into `pennylane.circuit_graph.CircuitGraph`); `pennylane.tape.transforms[.metric_tensor]` -> `pennylane.transforms.metric_tensor`.",
 [CL,"PR #1100","git diff --name-status v0.14.1 v0.15.1 (D/R entries for pennylane/tape/*)","pennylane/tape/__init__.py v0.14.1 vs v0.15.1"],"alias_removal","reference",
 [T("pennylane.tape.interfaces"),T("pennylane.tape.tapes"),T("pennylane.tape.qnode"),T("pennylane.tape.measure"),T("pennylane.tape.operation"),T("pennylane.tape.circuit_graph"),T("pennylane.tape.transforms")],
 "Before: from pennylane.tape.interfaces.autograd import AutogradInterface -> After: from pennylane.interfaces.autograd import AutogradInterface. Before: from pennylane.tape.tapes import QuantumTape / from pennylane.tape.tapes.tape import ... -> After: from pennylane.tape import QuantumTape / from pennylane.tape.tape import .... Before: pennylane.tape.qnode -> After: pennylane.qnode. Before: pennylane.tape.measure -> After: pennylane.measure. Before: pennylane.tape.transforms.metric_tensor -> After: pennylane.transforms.metric_tensor. Before: pennylane.tape.circuit_graph.TapeCircuitGraph -> After: pennylane.circuit_graph.CircuitGraph (constructor differs, see the CircuitGraph BC). pennylane.tape.operation has no one-to-one replacement; use pennylane.operation.")
# 8
add("0.15.0 (#1100): the names that `pennylane/tape/__init__.py` re-exported at v0.14.1 are gone from the package at v0.15.1, which now only exports QuantumTape, get_active_tape, JacobianTape, CVParamShiftTape, QubitParamShiftTape, ReversibleTape and OperationRecorder: `tape.QNode`, `tape.qnode`, `tape.draw`, `tape.AnnotatedQueue`, `tape.Queue`, `tape.QueuingContext`, `tape.MeasurementProcess`, `tape.state`, `tape.density_matrix`, `tape.TapeCircuitGraph`, `tape.TapeOperationRecorder` (renamed `tape.OperationRecorder`), `tape.TapeTemplateDecorator`, and the submodules `tape.measure` and `tape.transforms`.",
 [CL,"PR #1100","pennylane/tape/__init__.py v0.14.1 and v0.15.1","pennylane/queuing.py, pennylane/measure.py, pennylane/qnode.py, pennylane/transforms/__init__.py v0.15.1"],"alias_removal","reference",
 [T("pennylane.tape."+n) for n in ["QNode","qnode","draw","AnnotatedQueue","Queue","QueuingContext","MeasurementProcess","state","density_matrix","TapeCircuitGraph","TapeOperationRecorder","TapeTemplateDecorator"]],
 "Before: qml.tape.QNode / qml.tape.qnode -> After: qml.QNode / qml.qnode. Before: qml.tape.draw -> After: qml.draw. Before: qml.tape.AnnotatedQueue / Queue / QueuingContext -> After: qml.queuing.AnnotatedQueue / Queue / QueuingContext. Before: qml.tape.MeasurementProcess / state / density_matrix -> After: qml.measure.MeasurementProcess / qml.state / qml.density_matrix. Before: qml.tape.TapeOperationRecorder -> After: qml.tape.OperationRecorder. Before: qml.tape.TapeCircuitGraph -> After: qml.CircuitGraph. qml.tape.TapeTemplateDecorator: no direct replacement (use qml.template).",
 flag=False)
# 9
add("0.15.0 (#1100): tape mode is always on, so the tape-mode switches were removed: `qml.enable_tape()`, `qml.disable_tape()`, `qml.tape_mode_active()` (and the same names in `pennylane.tape`) do not exist at v0.15.1. At v0.14.1 `pennylane/__init__.py` called enable_tape() at import, so the new-core QNode was already the default.",
 [CL,"PR #1100","pennylane/__init__.py v0.14.1:53,235","pennylane/tape/__init__.py v0.14.1"],"method_removal","reference",
 [T("pennylane.enable_tape"),T("pennylane.disable_tape"),T("pennylane.tape_mode_active"),T("pennylane.tape.enable_tape"),T("pennylane.tape.disable_tape"),T("pennylane.tape.tape_mode_active")],
 "Before: qml.enable_tape() -> After: delete the call (tape mode is the only mode). qml.disable_tape(): delete; the old non-tape core no longer exists. `if qml.tape_mode_active():` -> treat the condition as always True.")
# 10
add("0.15.0 (#1100): `CircuitGraph` merged with `TapeCircuitGraph`. `pennylane.CircuitGraph.__init__` changed from `(ops, variable_deps, wires)` to `(ops, obs, wires, par_info=None, trainable_params=None)`, and the methods `to_openqasm`, `is_sampled`, `all_sampled` and `diagonalizing_gates` were removed from CircuitGraph (v0.14.1 circuit_graph.py:264,699,714,721; absent from v0.15.1 circuit_graph.py). `QuantumTape` has `to_openqasm`, `is_sampled` and `diagonalizing_gates` at v0.15.1 (tape/tape.py:947,1086); `all_sampled` has no replacement found.",
 [CL,"PR #1100","pennylane/circuit_graph.py v0.14.1:149 and v0.15.1:113","pennylane/tape/tape.py v0.15.1"],"required_param_addition","reference",
 [T("pennylane.CircuitGraph","__init__"),T("pennylane.circuit_graph.CircuitGraph","__init__"),T("pennylane.CircuitGraph","to_openqasm",True),T("pennylane.CircuitGraph","all_sampled",True),T("pennylane.circuit_graph.CircuitGraph","to_openqasm",True),T("pennylane.circuit_graph.CircuitGraph","all_sampled",True),T("pennylane.CircuitGraph","is_sampled",True),T("pennylane.circuit_graph.CircuitGraph","is_sampled",True),T("pennylane.circuit_graph.CircuitGraph","diagonalizing_gates",True)],
 "Before: qml.CircuitGraph(ops, variable_deps, wires) -> After: qml.CircuitGraph(ops, obs, wires, par_info=None, trainable_params=None) (observables are passed separately). Before: circuit_graph.to_openqasm() / .is_sampled / .diagonalizing_gates -> After: call the same member on the QuantumTape (tape.to_openqasm(), tape.is_sampled, tape.diagonalizing_gates).",
 flag=True,info="No upstream migration guide for CircuitGraph constructor callers (the notes only say the classes were merged); the new signature comes from source. all_sampled has no replacement found. How to build `obs`/`par_info` depends on the client.")
# 11
add("0.15.0 (#1100): `Operator.check_domain` was removed from pennylane/operation.py along with the `Variable` machinery (present at v0.14.1:459, absent at v0.15.1).",
 [CL,"PR #1100","pennylane/operation.py v0.14.1:459"],"method_removal","reference",
 [T("pennylane.operation.Operator","check_domain",True),T("pennylane.operation.Operation","check_domain",True),T("pennylane.operation.Observable","check_domain",True)],
 "Before: op.check_domain(p, flattened=False) -> After: no replacement; parameters are no longer wrapped in Variable, remove the call.",
 flag=True,info="No official migration; the notes do not mention check_domain. Removal is confirmed from source only.")
# 12
add("0.15.0 (#1100, #1138): module-level helper functions removed at v0.15.1: `pennylane.interfaces.autograd.to_autograd`, `pennylane.interfaces.tf.to_tf` and `unflatten_tf`, `pennylane.interfaces.torch.to_torch`, `unflatten_torch`, `kwargs_to_numpy` (old-core interface converters; `QNode.to_tf/to_torch/to_autograd` methods remain in pennylane/qnode.py); `pennylane.templates.utils.check_no_variable`; and the template helpers `pennylane.templates.layers.random.random_layer`, `pennylane.templates.layers.strongly_entangling.strongly_entangling_layer`, `pennylane.templates.layers.simplified_two_design.entangler` (templates became Operation classes defining `expand()`).",
 [CL,"PR #1100","PR #1138","name-level AST diff of pennylane/ between v0.14.1 and v0.15.1 (def present at v0.14.1, absent at v0.15.1)"],"method_removal","reference",
 [T("pennylane.interfaces.autograd.to_autograd"),T("pennylane.interfaces.tf.to_tf"),T("pennylane.interfaces.tf.unflatten_tf"),T("pennylane.interfaces.torch.to_torch"),T("pennylane.interfaces.torch.unflatten_torch"),T("pennylane.interfaces.torch.kwargs_to_numpy"),T("pennylane.templates.utils.check_no_variable"),T("pennylane.templates.layers.random.random_layer"),T("pennylane.templates.layers.strongly_entangling.strongly_entangling_layer"),T("pennylane.templates.layers.simplified_two_design.entangler")],
 "Before: pennylane.interfaces.torch.to_torch(qnode) -> After: qnode.to_torch() (QNode method). Likewise to_tf(qnode) -> qnode.to_tf(), to_autograd(qnode) -> qnode.to_autograd(). The template helpers and check_no_variable have no public replacement.",
 flag=True,info="Replacement for to_autograd/to_tf/to_torch is the QNode method, which exists at v0.15.1 but is not named in the release notes as the migration. For unflatten_tf/unflatten_torch/kwargs_to_numpy/check_no_variable and the template helpers no migration is documented.")
# 13
add("0.15.0 (#1067, #1081): `qml.grad` (class `pennylane._grad.grad`) returns a NumPy array instead of a tuple of length 1 when only one argument has `requires_grad=True` (v0.15.1 _grad.py `if len(argnum) == 1: argnum = argnum[0]`). Client code that indexes the result `[0]` or unpacks it silently breaks or changes meaning.",
 [CL,"PR #1067","PR #1081","pennylane/_grad.py v0.15.1:84-85"],None,"call",
 [T("pennylane.grad"),T("pennylane._grad.grad")],
 "Before: (g,) = qml.grad(cost)(x) or qml.grad(cost)(x)[0] (single trainable argument) -> After: g = qml.grad(cost)(x). Multiple trainable arguments still return a tuple.")
# 14
add("0.15.0 (#1075): the name `shots` became reserved in QNodes. If the quantum function has an argument named `shots`, QNode.__init__ emits a UserWarning (qnode.py:155-162) and a `shots` keyword in a QNode call is otherwise interpreted as a per-call override of the device shots instead of reaching the quantum function (qnode.py:541-559).",
 [CL,"PR #1075","pennylane/qnode.py v0.15.1:155-162,541-559"],None,"call",
 [T("pennylane.QNode","__init__"),T("pennylane.qnode"),T("pennylane.qnode.QNode","__init__")],
 "Before: def circuit(x, shots): ... -> After: rename the argument (for example n_shots); to change the number of shots per call use circuit(x, shots=10).",
 flag=True,info="Whether a client is affected depends on the quantum function's signature, which the locator cannot see (no argFilters can express it); judged at repair time. qml.qnode is a decorator factory, matched here at the call.")
# 15
add("0.15.0 (#1128, #1106): stricter validation. QubitUnitary now rejects non-2D input (`if U.ndim != 2 or U.shape[0] != U.shape[1]: raise ValueError('Operator must be a square matrix.')`). ExpvalCost now raises ValueError when the `measure` keyword is not 'expval' (vqe.py v0.15.1).",
 [CL,"PR #1128","PR #1106","pennylane/ops/qubit.py and pennylane/vqe/vqe.py v0.15.1"],None,"call",
 [T("pennylane.QubitUnitary","__init__"),T("pennylane.ops.qubit.QubitUnitary","__init__"),T("pennylane.ExpvalCost","__init__"),T("pennylane.vqe.ExpvalCost","__init__")],
 "Before: qml.QubitUnitary(U_with_batch_dims, wires=...) -> After: pass a 2D square matrix. Before: qml.ExpvalCost(..., measure='var') -> After: use measure='expval' (or build the cost from qml.var manually).",
 flag=True,info="Break depends on argument values (matrix dimension, measure value) the locator cannot evaluate; no argFilters written.")
# 16
add("0.15.0/0.15.1 (#1211): `DeprecationWarning` instances raised by PennyLane were changed to `UserWarning` (e.g. VQECost / ExpvalCost in vqe.py), so clients filtering or asserting on DeprecationWarning from PennyLane no longer match them.",
 [CL,"PR #1211","pennylane/vqe/vqe.py diff v0.14.1..v0.15.1 (DeprecationWarning -> UserWarning)"],None,"environment",None,
 "Before: warnings.filterwarnings('error', category=DeprecationWarning) / pytest.warns(DeprecationWarning) for PennyLane warnings -> After: use UserWarning.",
 flag=True,info="Not locatable by API pattern; client warning filters and tests must be checked by hand.")
# 17
add("0.15.0 (#1088/#1079): sample-based measurements with `shots=None` on a QubitDevice now emit a UserWarning and fall back to 1000 shots (`self.shots or 1000`, _qubit_device.py v0.15.1:473-482); the changelog states `qml.sample()` can only be used on devices whose number of shots is set explicitly. With the old default `analytic=True` this case did not arise at construction time.",
 [CL,"PR #1079","pennylane/_qubit_device.py v0.15.1:473-482"],None,"call",
 [T("pennylane.sample")],
 "Before: qml.device('default.qubit', wires=2) with qml.sample(...) -> After: qml.device('default.qubit', wires=2, shots=1000).",
 flag=True,info="Depends on the device that the QNode runs on, which the locator cannot trace; every qml.sample call is listed for review.")
json.dump({"breaking_changes":bcs},open("../bc_final_list.json","w"),indent=2)
print(len(bcs))
