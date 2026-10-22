import json
bcs=[]
def T(fqn,member=None,unc=None):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def add(desc,bt,typ,targets,adapt,ref,info="",filters=None):
    co={"type":typ}
    if targets: co["targets"]=targets
    if filters: co["argFilters"]=filters
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bt,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfo":info,"RequireInfoFlag":bool(info)})
R10="GitHub release v0.10.0 notes (Removed top level objects that were deprecated); commit 2105e0c2 / a7f7129a (#3854, #3856); verified with git show v0.8.2 / v0.13.1"
def ren(old,new,mods,ver,bt="method_removal",extra_ref=""):
    add(f"`{old}` was deprecated in 0.9 and removed by {ver}; it is no longer bound in cirq or any submodule. Replacement `{new}` exists at v0.13.1 with the same positional signature (parameter names changed from wavefunction/wave_function to state_vector where applicable).",
        bt,"reference",[T(m) for m in mods],
        f"Before: cirq.{old}(...)  ->  After: cirq.{new}(...)",[R10+extra_ref])
ren("QFT","qft",["cirq.QFT","cirq.ops.QFT","cirq.ops.fourier_transform.QFT"],"0.10.0")
ren("final_wavefunction","final_state_vector",["cirq.final_wavefunction","cirq.sim.final_wavefunction","cirq.sim.mux.final_wavefunction"],"0.10.0")
bcs[-1]["BC_description"]+=" The keyword parameters are unchanged except initial_state typing."
ren("subwavefunction","sub_state_vector",["cirq.subwavefunction","cirq.linalg.subwavefunction","cirq.linalg.transformations.subwavefunction"],"0.10.0")
bcs[-1]["Adaptation_method"]="Before: cirq.subwavefunction(wavefunction, keep_indices, atol=1e-8)  ->  After: cirq.sub_state_vector(state_vector, keep_indices, atol=1e-8) (first parameter renamed wavefunction -> state_vector; keyword callers must rename)"
ren("wavefunction_partial_trace_as_mixture","partial_trace_of_state_vector_as_mixture",["cirq.wavefunction_partial_trace_as_mixture","cirq.linalg.wavefunction_partial_trace_as_mixture","cirq.linalg.transformations.wavefunction_partial_trace_as_mixture"],"0.10.0")
bcs[-1]["Adaptation_method"]="Before: cirq.wavefunction_partial_trace_as_mixture(wavefunction, keep_indices)  ->  After: cirq.partial_trace_of_state_vector_as_mixture(state_vector, keep_indices) (first parameter renamed wavefunction -> state_vector)"
ren("validate_normalized_state","validate_normalized_state_vector",["cirq.validate_normalized_state","cirq.qis.validate_normalized_state","cirq.qis.states.validate_normalized_state","cirq.sim.validate_normalized_state"],"0.10.0")
bcs[-1]["Adaptation_method"]="Before: cirq.validate_normalized_state(state, qid_shape=..., dtype=np.complex64, atol=...)  ->  After: cirq.validate_normalized_state_vector(state_vector, qid_shape=..., dtype=None, atol=...) (first parameter renamed state -> state_vector; dtype default changed to None)"
ren("SimulatesIntermediateWaveFunction","SimulatesIntermediateStateVector",["cirq.SimulatesIntermediateWaveFunction","cirq.sim.SimulatesIntermediateWaveFunction","cirq.sim.wave_function_simulator.SimulatesIntermediateWaveFunction"],"0.10.0","class_removal")
ren("WaveFunctionSimulatorState","StateVectorSimulatorState",["cirq.WaveFunctionSimulatorState","cirq.sim.WaveFunctionSimulatorState","cirq.sim.wave_function_simulator.WaveFunctionSimulatorState"],"0.10.0","class_removal")
ren("WaveFunctionStepResult","StateVectorStepResult",["cirq.WaveFunctionStepResult","cirq.sim.WaveFunctionStepResult","cirq.sim.wave_function_simulator.WaveFunctionStepResult"],"0.10.0","class_removal")
ren("WaveFunctionTrialResult","StateVectorTrialResult",["cirq.WaveFunctionTrialResult","cirq.sim.WaveFunctionTrialResult","cirq.sim.wave_function_simulator.WaveFunctionTrialResult"],"0.10.0","class_removal")
ren("has_mixture_channel","has_mixture",["cirq.has_mixture_channel","cirq.protocols.has_mixture_channel","cirq.protocols.mixture_protocol.has_mixture_channel"],"0.10.0")
ren("mixture_channel","mixture",["cirq.mixture_channel","cirq.protocols.mixture_channel","cirq.protocols.mixture_protocol.mixture_channel"],"0.10.0")
ren("decompose_two_qubit_interaction_into_four_fsim_gates_via_b","decompose_two_qubit_interaction_into_four_fsim_gates",["cirq.decompose_two_qubit_interaction_into_four_fsim_gates_via_b","cirq.optimizers.decompose_two_qubit_interaction_into_four_fsim_gates_via_b","cirq.optimizers.two_qubit_to_fsim.decompose_two_qubit_interaction_into_four_fsim_gates_via_b"],"0.10.0")
bcs[-1]["Adaptation_method"]="Before: cirq.decompose_two_qubit_interaction_into_four_fsim_gates_via_b(...)  ->  After: cirq.decompose_two_qubit_interaction_into_four_fsim_gates(...) (name only checked; parameters not compared)"
bcs[-1]["RequireInfo"]="Parameter-level equivalence of the renamed function was not compared; the 0.10.0 notes only list the removal and the replacement is inferred from the identical name stem in source."; bcs[-1]["RequireInfoFlag"]=True
# 11 TrialResult
add("`cirq.TrialResult` was deprecated in 0.9 and removed in 0.11.0 (release notes: 'TrialResult is now officially unsupported, use cirq.Result instead'). At v0.13.1 no class TrialResult exists and cirq.study exports only Result (cirq-core/cirq/study/result.py).",
 "class_removal","reference",[T("cirq.TrialResult"),T("cirq.study.TrialResult"),T("cirq.study.trial_result.TrialResult")],
 "Before: isinstance(r, cirq.TrialResult)  ->  After: isinstance(r, cirq.Result). Serialized JSON with cirq_type TrialResult should be rewritten to Result (release 0.11.0; 0.11.1 re-aliases it in the JSON resolver).",
 ["GitHub release v0.11.0 notes","GitHub release v0.11.1 notes (commit 12b438ac, #4319)","GitHub release v0.9.1 (#3381)"])
# 12 channel -> kraus
add("`cirq.channel`, `cirq.has_channel` and `cirq.SupportsChannel` were deprecated in 0.12 (deadline v0.13) and removed in 0.13.0 (commit 033c604c #4567; renamed in #4195, #4139, #4438). The `_channel_` magic method was renamed `_kraus_`. At v0.13.1 only kraus, has_kraus, SupportsKraus exist and the module protocols/channel.py became kraus_protocol.py.",
 "method_removal","reference",[T("cirq.channel"),T("cirq.has_channel"),T("cirq.SupportsChannel"),T("cirq.protocols.channel"),T("cirq.protocols.has_channel"),T("cirq.protocols.SupportsChannel")],
 "Before: cirq.channel(op) / cirq.has_channel(op) / cirq.SupportsChannel  ->  After: cirq.kraus(op) / cirq.has_kraus(op) / cirq.SupportsKraus. Classes defining `_channel_` must define `_kraus_` (and `_has_channel_` -> `_has_kraus_`).",
 ["GitHub release v0.12.0 notes (deprecated list)","commits 55873b90 (#4195), bc4123ef (#4139), aa8184c7 (#4438), 033c604c (#4567)"],
 "The `_channel_`/`_has_channel_` magic-method rename is not locatable by these patterns; check user classes that define them.")
# 13 measurement_key
add("The `cirq.measurement_key` protocol function was renamed `measurement_key_name` (and `measurement_key_obj` added) in 0.13.0 (#4403); it was meant to be removed in 0.13.0 but was only actually removed in 0.13.1 (commit 7d74e3cf #4600). At v0.13.1 `cirq.measurement_key` is not bound. Semantics: `measurement_key_name(val)` returns the key string.",
 "method_removal","reference",[T("cirq.measurement_key"),T("cirq.protocols.measurement_key"),T("cirq.protocols.measurement_key_protocol.measurement_key")],
 "Before: cirq.measurement_key(op)  ->  After: cirq.measurement_key_name(op) (string) or cirq.measurement_key_obj(op) (MeasurementKey object)",
 ["GitHub release v0.13.1 notes","GitHub release v0.13.0 notes","commits 36904401 (#4403), 7d74e3cf (#4600)"])
# 14 plot_state_histogram
add("`cirq.plot_state_histogram` was moved to `cirq.vis.plot_state_histogram` (deprecated 0.11, removed from top level and cirq.study by v0.13.1).",
 "alias_removal","reference",[T("cirq.plot_state_histogram"),T("cirq.study.plot_state_histogram"),T("cirq.study.visualize.plot_state_histogram")],
 "Before: cirq.plot_state_histogram(result)  ->  After: cirq.vis.plot_state_histogram(result)",
 ["GitHub release v0.11.0 notes","git grep v0.13.1 cirq-core/cirq/vis/__init__.py"])
# 15 transform_qubits func kw
add("`transform_qubits` on Circuit, Moment and Operation: the first parameter `func` was renamed `qubit_map` (also accepts a dict); support for the `func` keyword was removed in 0.11.0 after deprecation in 0.10. Only callers passing `func=` by keyword break; positional callers are unaffected. Subclasses overriding transform_qubits(self, func) also no longer match the base signature.",
 "required_param_removal","call",
 [T("cirq.Circuit","transform_qubits",True),T("cirq.circuits.Circuit","transform_qubits",True),T("cirq.Moment","transform_qubits",True),T("cirq.ops.Moment","transform_qubits",True),T("cirq.Operation","transform_qubits",True),T("cirq.ops.Operation","transform_qubits",True)],
 "Before: circuit.transform_qubits(func=lambda q: ...)  ->  After: circuit.transform_qubits(qubit_map=lambda q: ...) or circuit.transform_qubits(lambda q: ...)",
 ["GitHub release v0.10.0 and v0.11.0 notes","git show v0.8.2:cirq/circuits/circuit.py (def transform_qubits(self, func,...))","git show v0.13.1:cirq-core/cirq/circuits/circuit.py:1834 (qubit_map)"],
 filters={"keywords":["func"]})
# 16 von_neumann_entropy
add("`cirq.von_neumann_entropy`: the first parameter `density_matrix` was renamed `state` (any quantum state like) and removal of `density_matrix` keyword support became final in 0.11.0. New signature (state, qid_shape=None, validate=True, atol=1e-7). Only keyword callers using `density_matrix=` break.",
 "required_param_removal","call",[T("cirq.von_neumann_entropy"),T("cirq.qis.von_neumann_entropy"),T("cirq.qis.measures.von_neumann_entropy")],
 "Before: cirq.von_neumann_entropy(density_matrix=rho)  ->  After: cirq.von_neumann_entropy(state=rho) (or positional)",
 ["GitHub release v0.10.0 and v0.11.0 notes","git show v0.8.2:cirq/qis/measures.py:63","git show v0.13.1:cirq-core/cirq/qis/measures.py:249"],
 filters={"keywords":["density_matrix"]})
# 17 CliffordState
add("`cirq.CliffordState` (cirq.sim.clifford.CliffordState): methods `stabilizers()`, `destabilizers()`, `wave_function()` were removed and `perform_measurement` was renamed `apply_measurement` (0.11.0). NOTE: the 0.11.0 notes attribute stabilizers/destabilizers to CliffordSimulator, but in v0.8.2 source they are CliffordState methods (clifford_simulator.py:314); they now live only on cirq.CliffordTableau (qis/clifford_tableau.py:331) and CliffordState no longer exposes a tableau at v0.13.1.",
 "method_removal","call",
 [T("cirq.CliffordState","stabilizers",True),T("cirq.CliffordState","destabilizers",True),T("cirq.CliffordState","perform_measurement",True),T("cirq.CliffordState","wave_function",True),
  T("cirq.sim.CliffordState","stabilizers",False),T("cirq.sim.CliffordState","destabilizers",False),T("cirq.sim.CliffordState","perform_measurement",False),T("cirq.sim.CliffordState","wave_function",False),
  T("cirq.sim.clifford.CliffordState","stabilizers",False),T("cirq.sim.clifford.CliffordState","destabilizers",False),T("cirq.sim.clifford.CliffordState","perform_measurement",False),T("cirq.sim.clifford.CliffordState","wave_function",False)],
 "Before: state.perform_measurement(qubits, prng) -> After: state.apply_measurement(op, measurements, prng) (signature differs: takes a measurement operation and dict, not qubits). stabilizers/destabilizers/wave_function: use cirq.CliffordTableau.stabilizers()/destabilizers() or state.to_numpy() / state.ch_form.to_state_vector().",
 ["GitHub release v0.10.0 and v0.11.0 notes","git show v0.8.2:cirq/sim/clifford/clifford_simulator.py:259-420","git show v0.13.1:cirq-core/cirq/sim/clifford/clifford_simulator.py:184-260"],
 "No migration for obtaining a tableau from CliffordState at v0.13.1 was found; how a client should migrate stabilizers() depends on its use. The apply_measurement signature differs from perform_measurement.")
# 18 StabilizerStateChForm.wave_function
add("`StabilizerStateChForm.wave_function()` was removed (renamed `to_state_vector()`), part of the 0.9/0.10 wavefunction -> state_vector rename.",
 "method_removal","call",[T("cirq.StabilizerStateChForm","wave_function",True),T("cirq.sim.StabilizerStateChForm","wave_function",False),T("cirq.sim.clifford.StabilizerStateChForm","wave_function",False)],
 "Before: ch_form.wave_function()  ->  After: ch_form.to_state_vector()",
 ["GitHub release v0.9.0 notes ('state_vector is consistently used')","git show v0.8.2:cirq/sim/clifford/stabilizer_state_ch_form.py:127","git show v0.13.1:cirq-core/cirq/sim/clifford/stabilizer_state_ch_form.py:239"])
# 19 expectation_from_wavefunction
add("`PauliString.expectation_from_wavefunction` and `PauliSum.expectation_from_wavefunction` were removed; replaced by `expectation_from_state_vector` (0.9-0.10 rename).",
 "method_removal","call",[T("cirq.PauliString","expectation_from_wavefunction",True),T("cirq.ops.PauliString","expectation_from_wavefunction",False),T("cirq.PauliSum","expectation_from_wavefunction",True),T("cirq.ops.PauliSum","expectation_from_wavefunction",False)],
 "Before: ps.expectation_from_wavefunction(wf, qubit_map)  ->  After: ps.expectation_from_state_vector(state_vector, qubit_map)",
 ["GitHub release v0.9.0 notes","git show v0.8.2:cirq/ops/pauli_string.py:343","git show v0.13.1:cirq-core/cirq/ops/pauli_string.py:461"])
# 20 Circuit.final_wavefunction
add("`Circuit.final_wavefunction()` was removed; replaced by `Circuit.final_state_vector()` (v0.13.1 circuits/circuit.py:1019).",
 "method_removal","call",[T("cirq.Circuit","final_wavefunction",True),T("cirq.circuits.Circuit","final_wavefunction",False)],
 "Before: circuit.final_wavefunction(...)  ->  After: circuit.final_state_vector(...)",
 ["GitHub release v0.9.0/v0.10.0 notes","git show v0.8.2:cirq/circuits/circuit.py:1501"],
 "The parameter list of Circuit.final_state_vector was not compared with the old method.")
# 21 Heatmap
add("`cirq.Heatmap` was redesigned (0.10.0, PR number not confirmed: config via **kwargs; 0.11 `plot()` takes config kwargs): the chainable setters/unsetters `set_value_map`, `set_annotation_map`, `set_annotation_format`, `unset_annotation`, `set_url_map`, `unset_url_map`, `set_colorbar`, `unset_colorbar`, `set_colormap` no longer exist at v0.13.1; only `update_config(**kwargs)` and constructor kwargs remain.",
 "method_removal","call",
 [T("cirq.Heatmap",m,True) for m in ["set_value_map","set_annotation_map","set_annotation_format","unset_annotation","set_url_map","unset_url_map","set_colorbar","unset_colorbar","set_colormap"]]
 +[T("cirq.vis.Heatmap",m,False) for m in ["set_value_map","set_annotation_map","set_annotation_format","unset_annotation","set_url_map","unset_url_map","set_colorbar","unset_colorbar","set_colormap"]]
 +[T("cirq.vis.heatmap.Heatmap",m,False) for m in ["set_value_map","set_annotation_map","set_annotation_format","unset_annotation","set_url_map","unset_url_map","set_colorbar","unset_colorbar","set_colormap"]],
 "Before: Heatmap(vm).set_colorbar(position='right').set_colormap('viridis').plot()  ->  After: Heatmap(vm, colorbar_position='right', colormap='viridis').plot() or Heatmap(vm).update_config(...). Option names must be read from heatmap.py _validate_kwargs.",
 ["GitHub release v0.10.0 and v0.11.0 notes (Breaking changes)","git show v0.8.2:cirq/vis/heatmap.py","git show v0.13.1:cirq-core/cirq/vis/heatmap.py"],
 "Exact kwarg names replacing each setter were not read out of heatmap.py's validation list; PR number for the redesign not confirmed.")
# 22 relative_luminance
add("`cirq.vis.heatmap.relative_luminance` moved to `cirq.vis.relative_luminance` (defined in cirq/vis/vis_utils.py at v0.13.1); `cirq.vis.heatmap` no longer defines it.",
 "alias_removal","reference",[T("cirq.vis.heatmap.relative_luminance")],
 "Before: from cirq.vis.heatmap import relative_luminance  ->  After: from cirq.vis import relative_luminance",
 ["GitHub release v0.11.0 notes","git show v0.13.1:cirq-core/cirq/vis/__init__.py:25"])
# 23 two_qubit_op_factory default
add("`cirq.experiments.random_rotations_between_grid_interaction_layers_circuit`: the default of `two_qubit_op_factory` changed from `lambda a,b,_: google.SYC(a,b)` to `lambda a,b,_: ops.CZPowGate()(a,b)` (0.10.0; the notes say cirq.CZ). Only calls that omit it are affected; it is keyword-only.",
 "default_value_change","call",[T("cirq.experiments.random_rotations_between_grid_interaction_layers_circuit"),T("cirq.experiments.random_quantum_circuit_generation.random_rotations_between_grid_interaction_layers_circuit")],
 "Before: random_rotations_between_grid_interaction_layers_circuit(qubits, depth)  (used SYC)  ->  After: pass two_qubit_op_factory=lambda a, b, _: cirq.google.SYC(a, b) (cirq_google.SYC) to keep the old behavior",
 ["GitHub release v0.10.0 notes (Breaking changes)","git show v0.8.2:cirq/experiments/random_quantum_circuit_generation.py:146-152","git show v0.13.1:cirq-core/cirq/experiments/random_quantum_circuit_generation.py:548-554"],
 filters={"omits":[{"name":"two_qubit_op_factory","position":None}]})
# 24 Simulator _simulator_iterator
add("Subclasses of `SimulatesIntermediateState` implementing the abstract hook `_simulator_iterator` break: the hook no longer exists at v0.13.1 (src: simulator.py defines `_base_iterator` instead; 0.11.0 notes: 'When implementing a subclass of the Simulator class, _simulator_iterator won't work, you will have to use _base_iterator').",
 "method_removal","subclass",[T("cirq.SimulatesIntermediateState"),T("cirq.sim.SimulatesIntermediateState"),T("cirq.sim.simulator.SimulatesIntermediateState")],
 "Before: def _simulator_iterator(self, circuit, param_resolver, qubit_order, initial_state)  ->  After: implement the new hook per cirq.sim.simulator_base.SimulatorBase / simulator.py at v0.13.1.",
 ["GitHub release v0.10.0 and v0.11.0 notes","git show v0.8.2:cirq/sim/simulator.py:345","git show v0.13.1:cirq-core/cirq/sim/simulator.py:587"],
 "The exact replacement hook signature and which base class to subclass at v0.13.1 (SimulatorBase vs SimulatesIntermediateState) were not worked out; depends on the client's simulator.")
# 25 rx ry rz
add("`cirq.rx`, `cirq.ry`, `cirq.rz` now return the new classes `cirq.Rx`, `cirq.Ry`, `cirq.Rz` (subclasses of the pow gates) instead of `XPowGate/YPowGate/ZPowGate` (0.11.0). Code depending on `type(...) is cirq.XPowGate`, equality or repr/JSON may differ.",
 None,"call",[T("cirq.rx"),T("cirq.ry"),T("cirq.rz"),T("cirq.ops.rx"),T("cirq.ops.ry"),T("cirq.ops.rz")],
 "Before: type(cirq.rx(0.1)) is cirq.XPowGate  ->  After: isinstance(cirq.rx(0.1), cirq.XPowGate) or cirq.Rx",
 ["GitHub release v0.11.0 notes (Breaking changes)","git show v0.13.1:cirq-core/cirq/ops/common_gates.py:1443"])
# 26 approx_eq
add("`cirq.approx_eq` now raises `AttributeError` when symbolic evaluation cannot decide the comparison, where v0.8.2 returned False (0.9.0, #3195).",
 None,"call",[T("cirq.approx_eq"),T("cirq.protocols.approx_eq"),T("cirq.protocols.approximate_equality_protocol.approx_eq")],
 "Before: cirq.approx_eq(sympy_expr, other) -> False  ->  After: handle AttributeError, or resolve symbols before comparing.",
 ["GitHub release v0.9.0 notes (#3195)","git show v0.13.1:cirq-core/cirq/protocols/approximate_equality_protocol.py:106"],
 "Which inputs trigger the new AttributeError (only unresolved sympy inputs) was taken from the release note, not traced in source.")
# 27 RESOLVER_CACHE
add("`cirq.protocols.json_serialization.RESOLVER_CACHE` was removed (0.10.0, #3532 refactor of default json resolver); not bound at v0.13.1.",
 "field_removal","reference",[T("cirq.protocols.json_serialization.RESOLVER_CACHE")],
 "Before: RESOLVER_CACHE.cirq_class_resolver_dictionary  ->  After: cirq.DEFAULT_RESOLVER / cirq.JsonResolver (cirq-core/cirq/protocols/json_serialization.py)",
 ["GitHub release v0.10.0 notes","commit 47d34182 (#3532)"],
 "The replacement for direct users of the cache is inferred from the new module, not stated upstream.")
# 28 Moment operations kw
add("`cirq.Moment(operations=[...])`: keyword `operations` was deprecated (deadline v0.9) and removed; the constructor is `Moment(*contents)` at v0.13.1.",
 "required_param_removal","call",[T("cirq.Moment","__init__",False),T("cirq.ops.Moment","__init__",False),T("cirq.ops.moment.Moment","__init__",False)],
 "Before: cirq.Moment(operations=[a, b])  ->  After: cirq.Moment([a, b]) or cirq.Moment(a, b)",
 ["git show v0.8.2:cirq/ops/moment.py:48-56 (deprecated_parameter deadline v0.9)","git show v0.13.1:cirq-core/cirq/ops/moment.py:71"],
 filters={"keywords":["operations"]})
# 29 deprecated v0.9 sim module aliases
add("Deprecated (v0.9 deadline) module-level aliases in cirq.sim were removed: `cirq.sim.wave_function` module (`bloch_vector_from_state_vector`, `density_matrix_from_state_vector`, `dirac_notation`, `to_valid_state_vector`, `validate_normalized_state`) and `cirq.sim.density_matrix_utils.to_valid_density_matrix` / `von_neumann_entropy`. wave_function.py is not in the v0.13.1 tree; density_matrix_utils.py no longer defines those two names.",
 "alias_removal","reference",[T("cirq.sim.wave_function"),T("cirq.sim.density_matrix_utils.to_valid_density_matrix"),T("cirq.sim.density_matrix_utils.von_neumann_entropy"),T("cirq.sim.wave_function_simulator")],
 "Before: cirq.sim.wave_function.dirac_notation(...)  ->  After: cirq.dirac_notation(...) (likewise cirq.bloch_vector_from_state_vector, cirq.density_matrix_from_state_vector, cirq.to_valid_state_vector, cirq.to_valid_density_matrix, cirq.von_neumann_entropy)",
 ["git show v0.8.2:cirq/sim/wave_function.py:34-47, cirq/sim/density_matrix_utils.py:26-31 (deprecated, deadline v0.9)","git ls-tree v0.13.1 cirq-core/cirq/sim"],
 "")
# 30 linalg one_hot eye_tensor deprecated
add("`cirq.google` (and `cirq.aqt`, `cirq.ionq`, `cirq.pasqal`) were extracted to separate packages `cirq_google`, `cirq_aqt`, `cirq_ionq`, `cirq_pasqal` (0.11.0 / 0.12.0). At v0.13.1 the old names still resolve through `_compat.deprecated_submodule(... deadline='v0.14')` and emit a DeprecationWarning; they are not removed yet, and any `cirq.google.X` where X was itself removed (below) fails. Also `pip install --upgrade cirq` alone does not upgrade across 0.11: uninstall cirq first (metapackage now depends on cirq-core and cirq-google).",
 None,"reference",[T("cirq.google"),T("cirq.aqt"),T("cirq.ionq"),T("cirq.pasqal")],
 "Before: import cirq.google as cg  ->  After: import cirq_google as cg (likewise cirq_aqt, cirq_ionq, cirq_pasqal)",
 ["GitHub release v0.11.0 and v0.12.0 notes","git show v0.13.1:cirq-core/cirq/__init__.py:624-655 (deprecated_submodule, deadline v0.14)"])
# 31 google removed
add("`cirq.google.is_native_xmon_gate`, `is_native_xmon_op`, `pack_results`, `unpack_results` were removed from the top-level `cirq.google` namespace in 0.9.0 (#3204); at v0.13.1 they only exist in `cirq_google.api.v1` (programs module).",
 "alias_removal","reference",[T(f"cirq.google.{n}") for n in ["is_native_xmon_gate","is_native_xmon_op","pack_results","unpack_results"]],
 "Before: cirq.google.pack_results(...)  ->  After: cirq_google.api.v1.pack_results(...) (cirq.google.api.v1.programs.pack_results)",
 ["GitHub release v0.9.0 notes (#3204)","git grep v0.13.1 cirq-google/cirq_google/__init__.py (absent), cirq-google/cirq_google/api/v1/__init__.py:26-31"])
# 32 engine_from_environment
add("`cirq.google.engine_from_environment` was deprecated in 0.9 (replaced by `get_engine`) and is not bound at v0.13.1 in cirq_google.",
 "method_removal","reference",[T("cirq.google.engine_from_environment"),T("cirq.google.engine.engine_from_environment"),T("cirq.google.engine.engine.engine_from_environment")],
 "Before: cirq.google.engine_from_environment()  ->  After: cirq.google.get_engine() (cirq_google.get_engine)",
 ["GitHub release v0.9.0 (#3151, commit 74c0aa82)","git grep v0.13.1 cirq-google (get_engine at engine/engine.py:785)"],
 "Whether get_engine accepts the same arguments as engine_from_environment was not compared (get_engine(project_id=None)).")
# 33 Engine behaviour
add("`cirq.google.Engine` methods `run`, `run_sweep`, `create_program` require `gate_set` (raise ValueError 'No gate set provided' at v0.13.1; XMON no longer default), and the `Engine` constructor gained `timeout` before `context` (v0.13.1: project_id, proto_version, service_args, verbose, timeout, context), so a positional `context` as 5th arg is now `timeout`. 0.9.0 (#3138, #3151).",
 "param_reordering","call",[T("cirq.google.Engine","__init__",False),T("cirq.google.engine.Engine","__init__",False),T("cirq.google.engine.engine.Engine","__init__",False),
  T("cirq.google.Engine","run",True),T("cirq.google.Engine","run_sweep",True),T("cirq.google.Engine","create_program",True)],
 "Before: Engine('proj', None, None, None, ctx) / engine.run(program=c, ...)  ->  After: Engine('proj', context=ctx) / engine.run(program=c, gate_set=cirq_google.SYC_GATESET, ...)",
 ["GitHub release v0.9.0 notes (#3138, #3151)","git show v0.8.2:cirq/google/engine/engine.py:120-127","git show v0.13.1:cirq-google/cirq_google/engine/engine.py:143-150, 228-231"],
 "The default gate_set for run/run_sweep/create_program is not given upstream; the right gate set depends on the processor.")
# 34 pasqal ThreeDGridQubit
add("`cirq.pasqal.ThreeDGridQubit` was removed in 0.9.0 (#3161, 'Removing ThreeDGridQubit'); not exported by cirq_pasqal at v0.13.1 (cirq.pasqal now aliases cirq_pasqal).",
 "class_removal","reference",[T("cirq.pasqal.ThreeDGridQubit")],
 "Before: cirq.pasqal.ThreeDGridQubit(x, y, z)  ->  After: no upstream mapping; cirq_pasqal.ThreeDQubit exists but is unconfirmed as a replacement",
 ["GitHub release v0.9.0 commit list (3076bbad, #3161)","git grep v0.13.1 cirq-pasqal/cirq_pasqal/__init__.py"],
 "ThreeDQubit exists in cirq_pasqal at v0.13.1, but no upstream note maps ThreeDGridQubit to it and its signature was not compared.")
# 35 SQRT_ISWAP? old name never existed in 0.8.2 -> skip
json.dump({"breaking_changes":bcs},open("../bc_final_list.json","w"),indent=2)
print(len(bcs))
