import json
bcs = []


def T(fqn, member=None, unc=False):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(unc)
    return d


def mods(name, *ms):
    return [T(f"{m}.{name}") for m in ms]


def add(desc, ref, bct, typ, targets, adapt, flag=False, req="", filters=None):
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref, "bc_type": bct,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfoFlag": flag, "RequireInfo": req})


R10 = "GitHub release v0.10.0 (Removed top level objects that were deprecated); commit a7f7129a Deprecate 0.10.0 deprecated items (#3854)"
R9 = "GitHub release v0.9.0 (Top level objects deprecated); v0.9.0 source has @deprecated(deadline='v0.10')"


def removed(name, old_mods, new, desc_extra, ref, adapt_extra="", bct="method_removal"):
    add(f"Removed in v0.10.0 after deprecation in v0.9.0: `cirq.{name}`. Present at v0.8.2 (modules: {', '.join(old_mods)}), absent from cirq at v0.13.1. {desc_extra}",
        [R10, R9] + ref, bct, "reference", mods(name, *old_mods),
        f"Before: cirq.{name}(...)  After: cirq.{new}(...). {adapt_extra}".strip())


removed("QFT", ["cirq", "cirq.ops", "cirq.ops.fourier_transform"], "qft",
        "Replacement `cirq.qft` exists at v0.13.1 (cirq-core/cirq/ops/fourier_transform.py:178).",
        ["commit 0068c4ea Deprecate QFT to qft (#3039)"], "Same call shape: QFT(*qubits, ...) -> qft(*qubits, ...).")
removed("final_wavefunction", ["cirq", "cirq.sim", "cirq.sim.mux"], "final_state_vector",
        "Replacement `cirq.final_state_vector` exists (cirq-core/cirq/sim/mux.py:104).",
        ["commit e9ac2ba2 Deprecation: State_vector not wavefunction (#3022)"],
        "Pass the same circuit/initial_state/qubit_order arguments.")
removed("subwavefunction", ["cirq", "cirq.linalg", "cirq.linalg.transformations"], "sub_state_vector",
        "Replacement `cirq.sub_state_vector` exists (cirq-core/cirq/linalg/transformations.py:393). Parameter names of old and new were not compared one by one.",
        ["commit e9ac2ba2"], "Check keyword names against the new signature.")
removed("wavefunction_partial_trace_as_mixture", ["cirq", "cirq.linalg", "cirq.linalg.transformations"],
        "partial_trace_of_state_vector_as_mixture",
        "Replacement exists (cirq-core/cirq/linalg/transformations.py:337).", ["commit e9ac2ba2"])
removed("validate_normalized_state", ["cirq", "cirq.qis", "cirq.qis.states", "cirq.sim", "cirq.sim.wave_function"],
        "validate_normalized_state_vector",
        "Replacement `cirq.validate_normalized_state_vector` exists (cirq-core/cirq/qis/states.py:864).",
        ["commit e9ac2ba2"], "Check the new signature (state_vector, qid_shape, dtype, atol) against the call.")
removed("decompose_two_qubit_interaction_into_four_fsim_gates_via_b", ["cirq", "cirq.optimizers", "cirq.optimizers.two_qubit_to_fsim"],
        "decompose_two_qubit_interaction_into_four_fsim_gates",
        "v0.9.0 source: @deprecated(deadline='v0.10', fix='Use cirq.decompose_two_qubit_interaction_into_four_fsim_gates.'); the old function also ran MergeSingleQubitGates on the result.",
        ["cirq/optimizers/two_qubit_to_fsim.py at v0.9.0"],
        "The replacement does not post-merge single-qubit gates (the v0.9.0 wrapper did); apply cirq.MergeSingleQubitGates().optimize_circuit(circuit) if the merged form is needed.")
for old, new in [("SimulatesIntermediateWaveFunction", "SimulatesIntermediateStateVector"),
                 ("WaveFunctionSimulatorState", "StateVectorSimulatorState"),
                 ("WaveFunctionStepResult", "StateVectorStepResult"),
                 ("WaveFunctionTrialResult", "StateVectorTrialResult")]:
    removed(old, ["cirq", "cirq.sim", "cirq.sim.wave_function_simulator"], new,
            f"Replacement class `{new}` exists in cirq-core/cirq/sim/state_vector_simulator.py at v0.13.1. The old module cirq.sim.wave_function_simulator is also gone.",
            ["v0.9.0 cirq/sim/state_vector_simulator.py (deprecated subclass shim)"],
            "Also update subclass bases and isinstance checks.", bct="class_removal")
removed("has_mixture_channel", ["cirq", "cirq.protocols", "cirq.protocols.mixture_protocol"], "has_mixture",
        "Replacement `cirq.has_mixture` exists (cirq-core/cirq/protocols/mixture_protocol.py:110).",
        ["commit b45b7ef4 Heed deprecation notice for has_mixture_channel (#3040)"],
        "Keyword `allow_decompose` is new and optional.")
removed("mixture_channel", ["cirq", "cirq.protocols", "cirq.protocols.mixture_protocol"], "mixture",
        "Replacement `cirq.mixture` exists (cirq-core/cirq/protocols/mixture_protocol.py:65).",
        ["commit 804c8e56 Deprecate mixture_channel in favor of just mixture (#3026)"])

add("Method removal in v0.10.0: `Circuit.final_wavefunction` (deprecated v0.9.0, 'Use final_state_vector instead.'). Present at v0.8.2 cirq/circuits/circuit.py:1501; `Circuit.final_state_vector` exists at v0.13.1 (cirq-core/cirq/circuits/circuit.py:1019).",
    [R10, "cirq/circuits/circuit.py at v0.9.0"], "method_removal", "call",
    [T("cirq.Circuit", "final_wavefunction", True)],
    "Before: circuit.final_wavefunction(initial_state=0)  After: circuit.final_state_vector(initial_state=0). Parameters are forwarded unchanged in the v0.9.0 shim.")
add("Method removal in v0.10.0: `expectation_from_wavefunction` on PauliString and on the linear-combination classes (deprecated v0.9.0, 'Use expectation_from_state_vector instead'). Present at v0.8.2 cirq/ops/pauli_string.py:343 and cirq/ops/linear_combinations.py:353; `expectation_from_state_vector` exists at v0.13.1 (pauli_string.py:461, linear_combinations.py:511 and :837).",
    [R10, "cirq/ops/pauli_string.py at v0.9.0"], "method_removal", "call",
    [T("cirq.PauliString", "expectation_from_wavefunction", True),
     T("cirq.PauliSum", "expectation_from_wavefunction", True),
     T("cirq.LinearCombinationOfOperations", "expectation_from_wavefunction", True)],
    "Before: ps.expectation_from_wavefunction(state, qubit_map)  After: ps.expectation_from_state_vector(state, qubit_map).")
add("Method removal: `wave_function` on CliffordState (cirq/sim/clifford/clifford_simulator.py:325 at v0.8.2) and StabilizerStateChForm (stabilizer_state_ch_form.py:127). At v0.13.1 only `state_vector` exists on both (clifford_simulator.py:236, stabilizer_state_ch_form.py:133). Part of the v0.9.0 wavefunction -> state_vector rename.",
    ["GitHub release v0.9.0 (We removed wavefunction, wave_function ...)", "cirq-core/cirq/sim/clifford/ at v0.13.1"],
    "method_removal", "call",
    [T("cirq.CliffordState", "wave_function", True), T("cirq.StabilizerStateChForm", "wave_function", True)],
    "Before: state.wave_function()  After: state.state_vector(). Check the call form (method vs property) in the new source.",
    True, "The release notes do not name this rename explicitly; the old->new mapping rests on the method names in the two sources and the release in which the old name was removed was not pinned.")
add("Methods removed from CliffordState in v0.11.0 (release notes: 'stabilizers and destabilizers methods are now removed from the CliffordSimulator class, you can find these on the CliffordTableau instead'; 'perform_measurement is now renamed to apply_measurement'). Source: v0.8.2 CliffordState defines stabilizers/destabilizers/perform_measurement (clifford_simulator.py:314,319,418); v0.13.1 CliffordState defines apply_measurement (clifford_simulator.py:251) and has no stabilizers/destabilizers; CliffordTableau has them (cirq-core/cirq/qis/clifford_tableau.py:331,336). The note says 'CliffordSimulator' but the source shows the methods lived on CliffordState.",
    ["GitHub release v0.11.0 (Removed objects that were deprecated)", "commit 187cc238 Remove CliffordTableau from CliffordState (#3645)"],
    "method_removal", "call",
    [T("cirq.CliffordState", "stabilizers", True), T("cirq.CliffordState", "destabilizers", True),
     T("cirq.CliffordState", "perform_measurement", True)],
    "Before: state.perform_measurement(qubits, prng)  After: state.apply_measurement(op, measurements, prng). For stabilizers use the CliffordTableau. The apply_measurement signature differs from perform_measurement; read clifford_simulator.py:251 before editing.",
    True, "The apply_measurement vs perform_measurement signatures and the tableau access path for a CliffordState client were not compared in detail.")
add("In v0.11.0 the simulator iteration hook was renamed: subclasses overriding `_simulator_iterator` must override `_base_iterator` ('When implementing a subclass of the Simulator class, _simulator_iterator won't work'). Source: v0.8.2 simulator.py:345 defines abstract `_simulator_iterator`; v0.13.1 simulator.py:587 defines `_base_iterator(circuit, qubit_order, initial_state)` and no `_simulator_iterator` remains.",
    ["GitHub release v0.11.0", "commit 1514cecb Split the simulators' creation of ActOnArgs and iteration (#3970)",
     "commit d485de8d Eliminate simulator boilerplate by pushing iteration into base class (#4035)"],
    None, "subclass",
    [T("cirq.SimulatesIntermediateState"), T("cirq.sim.SimulatesIntermediateState"),
     T("cirq.sim.simulator.SimulatesIntermediateState"), T("cirq.Simulator")],
    "Before: def _simulator_iterator(self, circuit, param_resolver, qubit_order, initial_state)  After: def _base_iterator(self, circuit, qubit_order, initial_state) (parameter resolution is done in the base class).",
    True, "Only the _simulator_iterator -> _base_iterator rename is evidenced; other hooks a custom simulator now needs were not enumerated.")
add("`cirq.TrialResult` removed in v0.11.0 (deprecated v0.9.0): 'TrialResult is now officially unsupported, use cirq.Result instead.' v0.8.2 defines it in cirq/study/trial_result.py (exported from cirq and cirq.study); v0.13.1 has only cirq-core/cirq/study/result.py. Both constructors take keyword-only `params`, `measurements`.",
    ["GitHub release v0.11.0", "GitHub release v0.9.1 / v0.11.1 (JSON alias)"], "class_removal", "reference",
    [T("cirq.TrialResult"), T("cirq.study.TrialResult"), T("cirq.study.trial_result.TrialResult"), T("cirq.study.trial_result")],
    "Before: cirq.TrialResult(params=p, measurements=m)  After: cirq.Result(params=p, measurements=m). For stored JSON, replace cirq_type 'TrialResult' by 'Result' (release note).")
add("`plot_state_histogram` moved (release v0.11.0: cirq.study.visualize.plot_state_histogram -> cirq.vis.plot_state_histogram); the top-level `cirq.plot_state_histogram` and `cirq.study.plot_state_histogram` are gone at v0.13.1. Signature also changed: v0.8.2 `plot_state_histogram(result: TrialResult) -> np.ndarray`; v0.13.1 `plot_state_histogram(data, ax=None, *, tick_label, xlabel, ylabel, title) -> plt.Axis` (cirq-core/cirq/vis/state_histogram.py:52): the return value is now an axis, not an array of counts.",
    ["GitHub release v0.11.0 (deprecated: moved to cirq.vis.plot_state_histogram)", "cirq-core/cirq/vis/state_histogram.py at v0.13.1"],
    "method_removal", "reference",
    [T("cirq.plot_state_histogram"), T("cirq.study.plot_state_histogram"), T("cirq.study.visualize")],
    "Before: counts = cirq.plot_state_histogram(result)  After: ax = cirq.vis.plot_state_histogram(result). Code that used the returned array must compute it with cirq.vis.get_state_histogram(result).")
add("`relative_luminance` moved from cirq.vis.heatmap to cirq.vis (release v0.11.0). Defined in cirq/vis/heatmap.py at v0.8.2; at v0.13.1 it is in cirq-core/cirq/vis/vis_utils.py and re-exported from cirq/vis/__init__.py; heatmap.py no longer defines it.",
    ["GitHub release v0.11.0"], "alias_removal", "reference",
    [T("cirq.vis.heatmap.relative_luminance")],
    "Before: from cirq.vis.heatmap import relative_luminance  After: from cirq.vis import relative_luminance.")
add("`CliffordTableau` moved (release v0.11.0: use cirq.CliffordTableau). v0.8.2 had cirq/sim/clifford/clifford_tableau.py and exported CliffordTableau from cirq.sim.clifford; v0.13.1 has cirq-core/cirq/qis/clifford_tableau.py and cirq/sim/clifford/__init__.py no longer binds it. `cirq.CliffordTableau` still works.",
    ["GitHub release v0.11.0", "commit 226ca20a Move CliffordTableau and add unit test (#4085)"], "alias_removal", "reference",
    [T("cirq.sim.clifford.CliffordTableau"), T("cirq.sim.clifford.clifford_tableau")],
    "Before: from cirq.sim.clifford import CliffordTableau  After: from cirq import CliffordTableau.")
add("`cirq.Heatmap` was redesigned (v0.10.0/v0.11.0): the setter API was removed and configuration is passed as keyword arguments. v0.8.2 cirq/vis/heatmap.py defines set_value_map, set_annotation_map, set_annotation_format, unset_annotation, set_url_map, unset_url_map, set_colorbar, unset_colorbar, set_colormap; v0.13.1 defines none of them (configuration via __init__(value_map, **kwargs) and update_config(**kwargs)).",
    ["GitHub release v0.10.0 (Breaking changes)", "GitHub release v0.11.0 (Heatmap.plot)", "commit 40757b8f Support passing config params in heatmap.plot() (#4018)"],
    "method_removal", "call",
    [T("cirq.Heatmap", m, True) for m in ["set_value_map", "set_annotation_map", "set_annotation_format", "unset_annotation",
                                         "set_url_map", "unset_url_map", "set_colorbar", "unset_colorbar", "set_colormap"]],
    "Before: Heatmap(vm).set_colormap('viridis')  After: Heatmap(vm, colormap='viridis') or heatmap.update_config(colormap='viridis'). The keyword for each former setter argument must be read from cirq-core/cirq/vis/heatmap.py (_extra_valid_kwargs / _validate_kwargs) and its tests.",
    True, "The old-setter-argument -> new-keyword mapping was not enumerated per setter.")
add("`Heatmap.plot` changed: v0.8.2 `plot(ax=None, **pcolor_options) -> Tuple[Axes, Collection, DataFrame]` (3-tuple); v0.13.1 `plot(ax=None, **kwargs) -> Tuple[Axes, Collection]` (heatmap.py:294). Release v0.11.0: plot() takes all heatmap config as **kwargs and `collection_options` is now a nested dict argument.",
    ["GitHub release v0.11.0", "cirq-core/cirq/vis/heatmap_test.py at v0.13.1 (`_, collection = heatmap.Heatmap(test_value_map).plot(ax)`)"],
    "optional_param_removal", "call",
    [T("cirq.Heatmap", "plot", True), T("cirq.vis.Heatmap", "plot", True), T("cirq.vis.heatmap.Heatmap", "plot", True)],
    "Before: ax, mesh, df = heatmap.plot(ax, cmap='x')  After: ax, mesh = heatmap.plot(ax, collection_options={'cmap': 'x'}) (see the tests). The DataFrame third element is no longer returned.")
add("Names removed from `cirq.linalg`: `one_hot` and `eye_tensor` (cirq/linalg/states.py at v0.8.2, @deprecated deadline v0.9 'Use cirq.one_hot / cirq.eye_tensor'). At v0.13.1 cirq/linalg/states.py is gone and cirq.linalg binds neither; the replacements are in cirq/qis/states.py (one_hot:1048, eye_tensor:1074) and exported from cirq.",
    ["cirq/linalg/states.py at v0.8.2 (@deprecated deadline v0.9)", "commit 2105e0c2 Deprecate 0.9 deprecated items (#3856)"],
    "alias_removal", "reference",
    [T("cirq.linalg.one_hot"), T("cirq.linalg.eye_tensor"), T("cirq.linalg.states")],
    "Before: cirq.linalg.one_hot(index=i, shape=s, dtype=np.complex64)  After: cirq.one_hot(index=i, shape=s, dtype=np.complex64).")
add("Deprecated aliases removed from `cirq.sim` and its submodules (deadline v0.9 in the v0.8.2 source): to_valid_density_matrix and von_neumann_entropy (cirq/sim/density_matrix_utils.py), and bloch_vector_from_state_vector, density_matrix_from_state_vector, dirac_notation, to_valid_state_vector, validate_normalized_state (cirq/sim/wave_function.py). At v0.13.1 cirq/sim/__init__.py binds none of them, density_matrix_utils.py defines none, and cirq/sim/wave_function.py no longer exists. The functions live in cirq.qis and are exported from cirq.",
    ["cirq/sim/density_matrix_utils.py and cirq/sim/wave_function.py at v0.8.2 (@deprecated deadline v0.9)", "commit 2105e0c2"],
    "alias_removal", "reference",
    [T(f"{m}.{n}") for n in ["to_valid_density_matrix", "von_neumann_entropy", "bloch_vector_from_state_vector",
                             "density_matrix_from_state_vector", "dirac_notation", "to_valid_state_vector"]
     for m in ["cirq.sim", "cirq.sim.wave_function", "cirq.sim.density_matrix_utils"]] + [T("cirq.sim.wave_function")],
    "Before: cirq.sim.dirac_notation(v)  After: cirq.dirac_notation(v) (same for the others: cirq.to_valid_density_matrix, cirq.von_neumann_entropy, ...).")
add("`transform_qubits` first parameter renamed `func` -> `qubit_map` (v0.10 deprecation, support removed in v0.11.0). v0.8.2: Circuit.transform_qubits(func, *, new_device) (circuit.py:487), Moment.transform_qubits(func) (moment.py:210), Operation.transform_qubits(func) (raw_types.py:429); v0.13.1: first parameter is `qubit_map` (circuit.py:1834, moment.py:302, raw_types.py:504). Only calls passing it by keyword `func=` break; positional use still works.",
    ["GitHub release v0.10.0 (parameter deprecation) and v0.11.0 (Removed)", "commit 2105e0c2"],
    "required_param_removal", "call",
    [T("cirq.Circuit", "transform_qubits", True), T("cirq.Moment", "transform_qubits", True), T("cirq.Operation", "transform_qubits", True)],
    "Before: circuit.transform_qubits(func=lambda q: ...)  After: circuit.transform_qubits(qubit_map=lambda q: ...) (a dict is accepted too).",
    filters={"keywords": ["func"]})
add("`cirq.Moment(operations=...)`: passing the operations by keyword was deprecated in the v0.8.2 source (@deprecated_parameter deadline v0.9, moment.py:48) and is not accepted at v0.13.1 (`__init__(self, *contents)`, moment.py:71).",
    ["cirq/ops/moment.py at v0.8.2 and v0.13.1"], None, "call",
    [T("cirq.Moment", "__init__")],
    "Before: cirq.Moment(operations=[a, b])  After: cirq.Moment([a, b]) or cirq.Moment(a, b).",
    filters={"keywords": ["operations"]})
add("`cirq.von_neumann_entropy` parameter `density_matrix` renamed to `state` (v0.10 deprecation, support removed v0.11.0). v0.8.2: von_neumann_entropy(density_matrix) in cirq/qis/measures.py:63; v0.13.1: von_neumann_entropy(state, qid_shape=None, validate=True, atol=1e-7) (measures.py:249). The new function accepts any QUANTUM_STATE_LIKE.",
    ["GitHub release v0.11.0", "cirq-core/cirq/qis/measures.py"], "required_param_removal", "call",
    [T("cirq.von_neumann_entropy"), T("cirq.qis.von_neumann_entropy"), T("cirq.qis.measures.von_neumann_entropy")],
    "Before: cirq.von_neumann_entropy(density_matrix=rho)  After: cirq.von_neumann_entropy(state=rho) (or pass rho positionally).",
    filters={"keywords": ["density_matrix"]})
add("Channel protocol renamed to Kraus protocol: cirq.channel, cirq.has_channel and cirq.SupportsChannel (cirq/protocols/channel.py at v0.8.2) are gone at v0.13.1; replacements cirq.kraus, cirq.has_kraus, cirq.SupportsKraus (cirq-core/cirq/protocols/kraus_protocol.py:99,179,44). Release v0.12.0 listed them as deprecated with deadline v0.13; cirq/__init__.py at v0.13.1 does not bind them. The `_channel_` magic method is still read by cirq.kraus (kraus_protocol.py:138).",
    ["GitHub release v0.12.0 (deprecations)", "cirq-core/cirq/protocols/kraus_protocol.py"], "method_removal", "reference",
    [T(f"{m}.{n}") for n in ["channel", "has_channel", "SupportsChannel"] for m in ["cirq", "cirq.protocols"]] + [T("cirq.protocols.channel")],
    "Before: cirq.channel(op)  After: cirq.kraus(op). Before: cirq.has_channel(op)  After: cirq.has_kraus(op). Before: cirq.SupportsChannel  After: cirq.SupportsKraus.")
add("`cirq.measurement_key` protocol function removed in v0.13.1 ('removes the measurement_key and measurement_keys protocols'); v0.8.2 defines it in cirq/protocols/measurement_key_protocol.py:52 and exports it from cirq; v0.13.1 exports measurement_key_name / measurement_key_names / measurement_key_obj / measurement_key_objs instead (measurement_key_protocol.py:137,231).",
    ["GitHub release v0.13.1", "commit 7d74e3cf Flush missed v0.13 backlog items (#4600)"], "method_removal", "reference",
    [T("cirq.measurement_key"), T("cirq.protocols.measurement_key"), T("cirq.protocols.measurement_key_protocol.measurement_key")],
    "Before: cirq.measurement_key(op)  After: cirq.measurement_key_name(op) (same (val, default) signature, measurement_key_protocol.py:137).")
add("`cirq.rx`, `cirq.ry`, `cirq.rz` return new classes `cirq.Rx`, `cirq.Ry`, `cirq.Rz` instead of XPowGate/YPowGate/ZPowGate instances (release v0.11.0). v0.8.2 `rx` returns XPowGate(exponent=..., global_shift=-0.5); v0.13.1 returns Rx(rads=rads), a subclass of XPowGate (common_gates.py:285,1443). Breaks code that depends on the exact type (`type(g) is XPowGate`) or on repr/JSON of the result.",
    ["GitHub release v0.11.0", "cirq-core/cirq/ops/common_gates.py"], None, "call",
    [T("cirq.rx"), T("cirq.ry"), T("cirq.rz"), T("cirq.ops.rx"), T("cirq.ops.ry"), T("cirq.ops.rz"),
     T("cirq.ops.common_gates.rx"), T("cirq.ops.common_gates.ry"), T("cirq.ops.common_gates.rz")],
    "Usually no change (Rx is an XPowGate subclass); replace exact-type checks by isinstance(g, cirq.XPowGate).")

GE = ["cirq.google.Engine", "cirq.google.engine.Engine", "cirq.google.engine.engine.Engine"]
add("`Engine.__init__` gained a `timeout` parameter placed before `context`: v0.8.2 (project_id, proto_version, service_args, verbose, context) (engine.py:120); v0.13.1 (project_id, proto_version, service_args, verbose, timeout, context) (engine.py:143). A `context` passed as the 5th positional argument is now taken as `timeout`. (Release v0.9.0 says 'context is now last'; at v0.8.2 it was already last, so the break in this range is the inserted `timeout`.)",
    ["GitHub release v0.9.0 (#3151)", "cirq-google/cirq_google/engine/engine.py:143 at v0.13.1; cirq/google/engine/engine.py:120 at v0.8.2"],
    "param_reordering", "call", [T(f, "__init__") for f in GE],
    "Before: Engine('proj', None, None, None, ctx)  After: Engine('proj', context=ctx).")
add("`Engine.run`, `Engine.run_sweep` and `Engine.create_program` no longer default `gate_set` to `gate_sets.XMON`; they raise `ValueError('No gate set provided')` when it is not given (v0.9.0, #3138). v0.8.2: `gate_set = gate_set or gate_sets.XMON` (engine.py:197,258,294); v0.13.1: `if not gate_set: raise ValueError` (engine.py:232,298). Position of gate_set in the old signatures (self excluded): run 6, run_sweep 6, create_program 2, so no single omits filter fits all three and none is written.",
    ["GitHub release v0.9.0 (#3138)", "commit 8071b0cb Remove XMON as engine default (#3138)"],
    "default_value_removal", "call",
    [T(f, m) for f in GE for m in ("run", "run_sweep", "create_program")],
    "Before: engine.run(program=c, processor_ids=['x'])  After: engine.run(program=c, processor_ids=['x'], gate_set=cirq.google.XMON) (or the gate set matching the processor).")
add("`engine_from_environment` removed; replacement `get_engine(project_id=None)`. v0.8.2 cirq/google/engine/env_config.py reads CIRQ_QUANTUM_ENGINE_DEFAULT_PROJECT_ID; v0.13.1 cirq_google.get_engine (engine.py:785) reads GOOGLE_CLOUD_PROJECT instead, so the environment variable differs too. The module cirq.google.engine.env_config is gone.",
    ["GitHub release v0.9.0 (deprecated)", "commit 74c0aa82 Add get_engine and deprecate engine_from_environment (#3151)"],
    "method_removal", "reference",
    [T("cirq.google.engine_from_environment"), T("cirq.google.engine.engine_from_environment"), T("cirq.google.engine.env_config")],
    "Before: cirq.google.engine_from_environment()  After: cirq_google.get_engine() with GOOGLE_CLOUD_PROJECT set (or get_engine('project-id')).")
add("v0.9.0: `is_native_xmon_gate`, `is_native_xmon_op`, `pack_results`, `unpack_results` removed from the cirq.google namespace. v0.8.2 cirq/google/__init__.py bound them; v0.13.1 cirq_google/__init__.py does not. They remain in cirq_google.api.v1.programs (programs.py:181,222,254,266).",
    ["GitHub release v0.9.0 (#3204)", "commit 0caaeb59 Remove cirq v1 programs from namespace (#3204)"],
    "alias_removal", "reference",
    [T(f"cirq.google.{n}") for n in ["is_native_xmon_gate", "is_native_xmon_op", "pack_results", "unpack_results"]],
    "Before: from cirq.google import pack_results  After: from cirq_google.api.v1.programs import pack_results (cirq.google.api.v1.programs also resolves through the deprecated alias).")
add("Submodules of cirq.google moved into cirq_google.serialization in the v0.11-v0.12 refactor: common_serializers, gate_sets, op_serializer, op_deserializer, serializable_gate_set, arg_func_langs (v0.8.2 cirq/google/*.py; v0.13.1 cirq-google/cirq_google/serialization/*.py). The deprecated alias `cirq.google` points at the cirq_google package, so `cirq.google.gate_sets` etc. do not exist at v0.13.1. Names bound by cirq.google/__init__ (XMON, SYC_GATESET, GateOpSerializer, SerializableGateSet, ...) are still exported from cirq_google.",
    ["file lists at v0.8.2 vs v0.13.1 (git ls-tree)", "commit 3810349a Reorganize serializers (#4385)"],
    "alias_removal", "import",
    [T(f"cirq.google.{m}") for m in ["common_serializers", "gate_sets", "op_serializer", "op_deserializer", "serializable_gate_set", "arg_func_langs"]],
    "Before: from cirq.google.gate_sets import XMON  After: from cirq_google import XMON (or cirq_google.serialization.gate_sets).")
add("Release v0.12.0 deprecated, with deadline v0.13: GateOpDeserializer.serialized_gate_id -> serialized_id, SerializableGateSet.serialize parameter use_constants_table_for_tokens -> use_constants, SerializableGateSet.with_added_gates -> with_added_types, SerializableGateSet.supported_gate_types -> supported_internal_types. Not confirmed as removed at v0.13.1: serialized_gate_id is still passed as a keyword at v0.13.1 cirq_google/serialization/common_serializers.py:88, and the other names were not checked against the v0.13.1 source. Recorded as non-locatable.",
    ["GitHub release v0.12.0"], None, "environment", None,
    "No confirmed Before/After. Compare the v0.13.1 signatures in cirq-google/cirq_google/serialization/ with the client's use.",
    True, "Release-note deprecations (deadline v0.13) were not confirmed as removals in the v0.13.1 source.")
add("`cirq.google.api.v2.results.MeasureInfo` changed from a NamedTuple (key, qubits, slot, invert_mask) to a @dataclass with a new field `tags` that has no default (v0.10.0 breaking change). v0.8.2 results.py:32; v0.13.1 results.py:33-52. Tuple unpacking, indexing, `_replace`/`_asdict` and 4-argument construction break; `find_measurements` returns these objects.",
    ["GitHub release v0.10.0", "cirq-google/cirq_google/api/v2/results.py"], "base_class_removal", "reference",
    [T("cirq.google.api.v2.MeasureInfo"), T("cirq.google.api.v2.results.MeasureInfo"),
     T("cirq.google.api.v2.find_measurements"), T("cirq.google.api.v2.results.find_measurements")],
    "Before: key, qubits, slot, mask = info  After: use the attributes info.key, info.qubits, info.slot, info.invert_mask, info.tags; construct with tags=[].")
add("`cirq.pasqal.ThreeDGridQubit` removed (v0.9.0, #3161: 'can be fully replaced by ThreeDQubit'). v0.8.2 cirq/pasqal/pasqal_qubits.py:20 ThreeDGridQubit(row, col, lay); v0.13.1 cirq_pasqal exports ThreeDQubit(x, y, z) and TwoDQubit(x, y) (pasqal_qubits.py:21,32,101). The attribute names differ (row/col/lay vs x/y/z) and the new class takes floats.",
    ["commit 3076bbad Remove ThreeDGridQubit (#3161)", "cirq-pasqal/cirq_pasqal/pasqal_qubits.py"],
    "class_removal", "reference",
    [T("cirq.pasqal.ThreeDGridQubit"), T("cirq.pasqal.pasqal_qubits.ThreeDGridQubit")],
    "Before: cirq.pasqal.ThreeDGridQubit(r, c, l)  After: cirq.pasqal.ThreeDQubit(x, y, z); replace .row/.col/.lay by .x/.y/.z.")
add("The vendor modules cirq.google, cirq.aqt, cirq.pasqal were extracted into the packages cirq_google, cirq_aqt, cirq_pasqal (v0.11.0 / v0.12.0; cirq_ionq is new in v0.10.0, not present at v0.8.2). At v0.13.1 `cirq.<name>` is a deprecated alias (`_compat.deprecated_submodule`, deadline v0.14, cirq-core/cirq/__init__.py:624-655) that emits a DeprecationWarning and requires the separate package to be installed. Not a hard break at v0.13.1 unless warnings are errors, but the old path is slated for removal in v0.14.",
    ["GitHub release v0.11.0 (Modular Cirq), v0.12.0 (vendor modules extracted)", "cirq-core/cirq/__init__.py at v0.13.1"],
    None, "reference",
    [T("cirq.google"), T("cirq.aqt"), T("cirq.pasqal")],
    "Before: import cirq.google; cirq.google.Engine  After: import cirq_google; cirq_google.Engine (install cirq-google). Same for cirq_aqt and cirq_pasqal.")
add("Default of `two_qubit_op_factory` in `cirq.experiments.random_rotations_between_grid_interaction_layers_circuit` changed from `google.SYC(a, b)` to `ops.CZPowGate()(a, b)` (release v0.10.0 says `cirq.CZ`). v0.8.2 random_quantum_circuit_generation.py:150; v0.13.1 :552. The parameter is keyword-only, so only calls that omit it are affected. (`random_rotations_between_two_qubit_circuit` does not exist at v0.8.2 and is not a break for this upgrade.)",
    ["GitHub release v0.10.0 (Breaking changes)", "cirq-core/cirq/experiments/random_quantum_circuit_generation.py"],
    "default_value_change", "call",
    [T("cirq.experiments.random_rotations_between_grid_interaction_layers_circuit"),
     T("cirq.experiments.random_quantum_circuit_generation.random_rotations_between_grid_interaction_layers_circuit")],
    "To keep the old behavior pass two_qubit_op_factory=lambda a, b, _: cirq.google.SYC(a, b) explicitly (cirq_google.SYC at v0.13.1).",
    filters={"omits": [{"name": "two_qubit_op_factory", "position": None}]})
add("`cirq.approx_eq` raises AttributeError when a sympy comparison cannot be decided; previously it returned False (v0.9.0, #3195). v0.13.1 approximate_equality_protocol.py:103-111 evaluates sympy.Basic values and raises AttributeError; v0.8.2 has no sympy branch.",
    ["GitHub release v0.9.0", "commit 4bab2d2f (#3195)"], None, "call",
    [T("cirq.approx_eq"), T("cirq.protocols.approx_eq"), T("cirq.protocols.approximate_equality_protocol.approx_eq")],
    "Wrap in try/except AttributeError or resolve symbols first if the previous False result was relied on.")
add("`cirq.resolve_parameters` changed in v0.10.0 (#3546): resolution no longer depends on alphabetical parameter order, a RecursionError is raised for loops, and int values are converted to float more eagerly. v0.13.1 resolve_parameters(val, param_resolver, recursive=True) (resolve_parameters.py:135) plus resolve_parameters_once; v0.8.2 had no `recursive` argument. Behavior change behind a compatible call.",
    ["GitHub release v0.10.0", "commit ed37d2f8 Provide one-step and recursive parameter resolution (#3546)"],
    None, "call",
    [T("cirq.resolve_parameters"), T("cirq.protocols.resolve_parameters"), T("cirq.protocols.resolve_parameters.resolve_parameters")],
    "No mechanical fix; review code that relied on alphabetical resolution order or int-typed results.",
    True, "The release note says 'in most cases you should not see a change'; no concrete failing pattern is given.")
add("Custom `_resolve_parameters_` implementations must accept a second `recursive: bool` argument: v0.8.2 protocol `_resolve_parameters_(self, param_resolver)` (resolve_parameters.py:39); v0.13.1 `_resolve_parameters_(self, resolver, recursive)` is called as getter(param_resolver, recursive) (resolve_parameters.py:51,184). Release v0.11.0: 'TypeError: _resolve_parameters_() takes 2 positional arguments but 3 were given'.",
    ["GitHub release v0.11.0 (Removed objects that were deprecated)", "commit 47f5908b Clean up _resolve_parameters_ method signatures (#3925)"],
    "required_param_addition", "subclass",
    [T("cirq.Gate"), T("cirq.Operation"), T("cirq.EigenGate"), T("cirq.SingleQubitGate"), T("cirq.GateOperation")],
    "Before: def _resolve_parameters_(self, resolver): ...  After: def _resolve_parameters_(self, resolver, recursive): ... and pass `recursive` on to cirq.resolve_parameters / resolver.value_of.",
    True, "Method definitions cannot be matched by the locator; the pattern flags subclasses of the common bases and the repairer must look for a `_resolve_parameters_` definition.")
add("`cirq.protocols.json_serialization.RESOLVER_CACHE` removed (v0.10.0 breaking-change list). v0.8.2 json_serialization.py:173 binds it; v0.13.1 has no such name.",
    ["GitHub release v0.10.0", "git grep RESOLVER_CACHE at v0.13.1 (no match)"], "alias_removal", "reference",
    [T("cirq.protocols.json_serialization.RESOLVER_CACHE")],
    "No replacement is named by the sources; custom resolvers are passed via cirq.read_json(resolvers=[...]).",
    True, "The release note says it was not public API; a client-side replacement is not evidenced.")
add("`Circuit.__add__` with a gate/operation changed in v0.9.0 (#3364): `circuit + gate` no longer appends a new moment but uses the same insertion as `+=` (earliest-moment packing). v0.8.2 wraps `other` in `Circuit(other)` and concatenates (circuit.py:260-275); v0.13.1 delegates to `__iadd__` (circuit.py:1729-1740). Operator use cannot be matched by the locator.",
    ["GitHub release v0.9.0", "commit b65e0b4e (#3364)"], None, "environment", None,
    "Review `circuit + op` sites; `circuit + cirq.Circuit(op)` or `circuit.append(op, strategy=cirq.InsertStrategy.NEW_THEN_INLINE)` may preserve a separate moment (not tested).",
    True, "Operator expressions are not locatable; the adaptation was not verified by a test.")
add("`cirq.MergeInteractions` behaviour change (v0.12.0, #4288): it skips merging CZ gates when the sequence already has equal or fewer CZs than the synthesized result, and tagged partial CZ gates are no longer let through when allow_partial_czs=False.",
    ["GitHub release v0.12.0", "commit 504bdbb9 Fix behavior of MergeInteractions for tagged partial CZ gates (#4288)"],
    None, "reference",
    [T("cirq.MergeInteractions"), T("cirq.optimizers.MergeInteractions"), T("cirq.optimizers.merge_interactions.MergeInteractions")],
    "No code change; compiled circuits can differ. Re-check expected gate counts.")
add("`GateOperation.controlled_by` may now return a GateOperation rather than a ControlledOperation when the gate has a specialised `controlled()` (v0.13.0, #4167); diagrams of controlled gates, and of CX/CCX (exponent on the target qubit, #4462), change. v0.13.1 has GateOperation.controlled_by (gate_operation.py:337), absent at v0.8.2.",
    ["GitHub release v0.13.0", "commit f48efe0f (#4167)", "commit 9f6c359e (#4462)"], None, "call",
    [T("cirq.GateOperation", "controlled_by", True), T("cirq.Operation", "controlled_by", True)],
    "Code that type-checks the result as cirq.ControlledOperation or compares diagrams must be updated; no mechanical fix.",
    True, "The set of gates with a specialised controlled() was not enumerated.")
add("Simulator behaviour changes without a signature change: step results accumulate measurements from earlier moments (v0.13.0, #4465); `step_result.get_state(copy=False)` no longer reflects in-place edits by default (v0.12.0, #4110); CliffordSimulator step-result state can no longer be mutated (v0.10.0, #3664). No API name for `get_state` was confirmed at both tags, so this is not locatable.",
    ["GitHub release v0.10.0, v0.12.0, v0.13.0", "commits 2988803b (#4465), c28646fe (#4110)"], None, "environment", None,
    "Review code that mutates simulator state arrays in place or relies on per-step measurement sets.",
    True, "No concrete API names confirmed at both tags; not locatable.")
add("Packaging: from v0.11.0 `cirq` is a metapackage depending on cirq-core and cirq-google (v0.12.0 adds cirq-aqt, cirq-ionq, cirq-pasqal, cirq-rigetti, cirq-web). Release note: upgrading over an older cirq requires `pip uninstall cirq` first, otherwise `cirq` is an empty namespace package. cirq-core runtime requirements at v0.13.1 add duet~=0.2.0 and tqdm; google-api-core and protobuf are no longer cirq-core requirements. python_requires is unchanged (>=3.6.0) in both setup.py files.",
    ["GitHub release v0.11.0", "cirq-core/requirements.txt at v0.13.1 vs requirements.txt at v0.8.2"],
    None, "environment", None,
    "pip uninstall cirq; then pip install cirq==0.13.1 (or cirq-core plus the vendor packages needed).")
json.dump({"breaking_changes": bcs}, open("../bc_final_list.json", "w"), indent=2)
print(len(bcs))
