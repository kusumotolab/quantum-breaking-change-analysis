import json
RN = 'GitHub release notes quantumlib/Cirq '
BCS = []
def bc(desc, bc_type, otype, targets, adapt, refs, req=None, filt=None):
    t = []
    for x in targets:
        if isinstance(x, tuple):
            d = {"fqn": x[0], "member": x[1]}
            d["uncertain"] = bool(len(x) > 2 and x[2])
        else:
            d = {"fqn": x, "member": None}
        t.append(d)
    co = {"type": otype, "targets": t}
    if filt:
        co["argFilters"] = filt
    BCS.append({"Id": len(BCS), "Reference": refs, "BC_description": desc, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfo": req or "", "RequireInfoFlag": bool(req)})

def both(name, mods):
    return [m + '.' + name for m in mods]

# --- removed wavefunction / deprecated top-level objects (0.10.0 removal of 0.9 deprecations)
bc("cirq.final_wavefunction was removed (deprecated in v0.9, removed in v0.10.0). Absent from cirq/__init__.py, cirq/sim/__init__.py and cirq/sim/mux.py at v0.13.1.",
   "method_removal", "reference", both('final_wavefunction', ['cirq', 'cirq.sim', 'cirq.sim.mux']),
   "Before: cirq.final_wavefunction(program, initial_state=0, ...)\nAfter: cirq.final_state_vector(program, initial_state=0, ...)  (same keyword parameters: initial_state, param_resolver, qubit_order, dtype, seed; verified in cirq-core/cirq/sim/mux.py at v0.13.1)",
   [RN+'v0.9.0, v0.10.0 (Removed top level objects)', 'commit a7f7129a (#3854)', 'commit e9ac2ba2 (#3022)'])
bc("Circuit.final_wavefunction was removed (deprecated v0.9, removed v0.10.0); the method is now Circuit.final_state_vector with the same parameters.",
   "method_removal", "call", [("cirq.Circuit", "final_wavefunction", True)],
   "Before: circuit.final_wavefunction(initial_state, qubit_order, qubits_that_should_be_present, ignore_terminal_measurements, dtype)\nAfter: circuit.final_state_vector(initial_state, qubit_order, qubits_that_should_be_present, ignore_terminal_measurements, dtype)  (identical parameter list at v0.13.1, cirq-core/cirq/circuits/circuit.py)",
   ['commit a7f7129a (#3854)', 'commit e9ac2ba2 (#3022)'])
bc("cirq.QFT was removed (deprecated v0.9, removed v0.10.0) in favour of the lower-case cirq.qft with an identical signature (*qubits, without_reverse, inverse).",
   "method_removal", "reference", both('QFT', ['cirq', 'cirq.ops', 'cirq.ops.fourier_transform']),
   "Before: cirq.QFT(*qubits, without_reverse=False, inverse=False)\nAfter: cirq.qft(*qubits, without_reverse=False, inverse=False)",
   [RN+'v0.10.0', 'commit 0068c4ea (#3039)', 'commit a7f7129a'])
bc("cirq.subwavefunction and cirq.wavefunction_partial_trace_as_mixture were removed (deprecated v0.9, removed v0.10.0). Replacements take the first parameter as `state_vector` instead of `wavefunction`.",
   "method_removal", "reference",
   both('subwavefunction', ['cirq', 'cirq.linalg', 'cirq.linalg.transformations']) + both('wavefunction_partial_trace_as_mixture', ['cirq', 'cirq.linalg', 'cirq.linalg.transformations']),
   "Before: cirq.subwavefunction(wavefunction, keep_indices, default=..., atol=...)\nAfter: cirq.sub_state_vector(state_vector, keep_indices, default=..., atol=...)\nBefore: cirq.wavefunction_partial_trace_as_mixture(wavefunction, keep_indices, atol=...)\nAfter: cirq.partial_trace_of_state_vector_as_mixture(state_vector, keep_indices, atol=...)",
   [RN+'v0.10.0', 'commit a7f7129a (#3854)'])
bc("cirq.validate_normalized_state was removed (deprecated v0.9, removed v0.10.0). Replacement cirq.validate_normalized_state_vector renames the first parameter `state` to `state_vector`; the dtype default changed from np.complex64 to None.",
   "method_removal", "reference", both('validate_normalized_state', ['cirq', 'cirq.qis', 'cirq.qis.states', 'cirq.sim']),
   "Before: cirq.validate_normalized_state(state, qid_shape=shape, dtype=np.complex64, atol=1e-7)\nAfter: cirq.validate_normalized_state_vector(state_vector, qid_shape=shape, dtype=..., atol=1e-7)  (dtype=None infers from the vector; pass dtype explicitly to keep the old check)",
   [RN+'v0.10.0', 'commit a7f7129a', 'cirq-core/cirq/qis/states.py at v0.13.1'])
cls = ['SimulatesIntermediateWaveFunction', 'WaveFunctionSimulatorState', 'WaveFunctionStepResult', 'WaveFunctionTrialResult']
bc("The WaveFunction* simulator classes were removed (deprecated v0.9, removed v0.10.0) in favour of their StateVector* equivalents.",
   "class_removal", "reference", sum([both(c, ['cirq', 'cirq.sim', 'cirq.sim.wave_function_simulator']) for c in cls], []),
   "SimulatesIntermediateWaveFunction -> cirq.SimulatesIntermediateStateVector\nWaveFunctionSimulatorState -> cirq.StateVectorSimulatorState\nWaveFunctionStepResult -> cirq.StateVectorStepResult\nWaveFunctionTrialResult -> cirq.StateVectorTrialResult\n(deprecation 'fix' strings in commit a7f7129a; all four exist at v0.13.1 in cirq/sim/state_vector_simulator.py)",
   [RN+'v0.10.0', 'commit a7f7129a'])
bc("cirq.mixture_channel and cirq.has_mixture_channel were removed (deprecated v0.9, removed v0.10.0) in favour of cirq.mixture and cirq.has_mixture.",
   "method_removal", "reference", both('mixture_channel', ['cirq', 'cirq.protocols', 'cirq.protocols.mixture_protocol']) + both('has_mixture_channel', ['cirq', 'cirq.protocols', 'cirq.protocols.mixture_protocol']),
   "Before: cirq.mixture_channel(val)\nAfter: cirq.mixture(val)\nBefore: cirq.has_mixture_channel(val)\nAfter: cirq.has_mixture(val)",
   [RN+'v0.10.0', 'commit 804c8e56 (#3026)', 'commit a7f7129a'])
bc("cirq.decompose_two_qubit_interaction_into_four_fsim_gates_via_b was removed (deprecated, removed v0.10.0); the replacement without the _via_b suffix has the same signature.",
   "method_removal", "reference", both('decompose_two_qubit_interaction_into_four_fsim_gates_via_b', ['cirq', 'cirq.optimizers', 'cirq.optimizers.two_qubit_to_fsim']),
   "Before: cirq.decompose_two_qubit_interaction_into_four_fsim_gates_via_b(interaction, fsim_gate=g, qubits=q)\nAfter: cirq.decompose_two_qubit_interaction_into_four_fsim_gates(interaction, fsim_gate=g, qubits=q)",
   [RN+'v0.10.0', 'commit 1a614232 (#3860) deprecation text: Use cirq.decompose_two_qubit_interaction_into_four_fsim_gates', 'cirq-core/cirq/optimizers/two_qubit_to_fsim.py at v0.13.1'],
   req="Release notes do not describe the 0.9 behaviour change of the replacement (commit 'Do not perform extra optimizations in via B decomposition #3370', 'Un-invert B gate #3373'): output circuits may differ, not verified.")
bc("cirq.channel, cirq.has_channel and cirq.SupportsChannel were removed (deprecated v0.12 and removed in v0.13) in favour of cirq.kraus, cirq.has_kraus and cirq.SupportsKraus; the module cirq/protocols/channel.py no longer exists (now kraus_protocol.py).",
   "method_removal", "reference",
   ['cirq.channel', 'cirq.has_channel', 'cirq.SupportsChannel', 'cirq.protocols.channel', 'cirq.protocols.has_channel', 'cirq.protocols.SupportsChannel'],
   "Before: cirq.channel(val, default)\nAfter: cirq.kraus(val, default)\nBefore: cirq.has_channel(val, allow_decompose=True)\nAfter: cirq.has_kraus(val, allow_decompose=True)\nBefore: cirq.SupportsChannel\nAfter: cirq.SupportsKraus\nImplementations of the `_channel_` / `_has_channel_` magic methods must be renamed `_kraus_` / `_has_kraus_`.",
   [RN+'v0.12.0 (deprecations, deadline v0.13)', 'commit 55873b90 (#4195)', 'commit 033c604c (#4567)', 'cirq-core/cirq/protocols/kraus_protocol.py at v0.13.1'])
bc("The cirq.measurement_key protocol was removed in v0.13.1 (deprecated earlier, 'supposed to be removed in 0.13.0 but missed'). Same call shape now lives in measurement_key_name / measurement_key_obj.",
   "method_removal", "reference", both('measurement_key', ['cirq', 'cirq.protocols', 'cirq.protocols.measurement_key_protocol']),
   "Before: cirq.measurement_key(val, default)\nAfter: cirq.measurement_key_name(val, default)  (returns str; cirq.measurement_key_obj returns cirq.MeasurementKey)",
   [RN+'v0.13.1', 'commit 7d74e3cf (#4600)', 'commit 36904401 (#4403)'],
   req="Release notes name only the removal; the measurement_key_name replacement is confirmed in source (measurement_key_protocol.py at v0.13.1) but the old->new mapping is not stated in an upstream guide. Also custom `_measurement_key_` implementations were not checked.")
bc("Circuit.all_measurement_keys was removed (v0.13.1, commit 7d74e3cf). At v0.8.2 it returned List[str]; Circuit.all_measurement_key_names returns an AbstractSet[str] (unordered, no duplicates).",
   None, "call", [("cirq.Circuit", "all_measurement_keys", True)],
   "Before: circuit.all_measurement_keys()  # List[str]\nAfter: circuit.all_measurement_key_names()  # AbstractSet[str]; wrap in sorted()/list() where order or indexing was relied on",
   ['commit 7d74e3cf (#4600)', 'commit 6d9bbacd (#4540)', 'cirq-core/cirq/circuits/circuit.py at v0.13.1'],
   req="The mapping is read from source (method list at v0.13.1), no upstream migration note exists for the 0.8.2 List-returning method.")
bc("cirq.TrialResult was removed (renamed to cirq.Result in v0.9.0, deprecated alias removed in v0.11.0; module cirq/study/trial_result.py no longer exists, now study/result.py).",
   "class_removal", "reference", both('TrialResult', ['cirq', 'cirq.study', 'cirq.study.trial_result']),
   "Before: cirq.TrialResult\nAfter: cirq.Result  (cirq.study.result.Result; old JSON can be fixed by replacing TrialResult with Result)",
   [RN+'v0.9.0, v0.9.1, v0.11.0, v0.11.1', 'commit fa433c39 (#3344)', 'commit 6f9eedca (#4099)'])
bc("plot_state_histogram is no longer exported from cirq or cirq.study (moved to cirq.vis.plot_state_histogram; cirq/study/visualize.py removed in v0.13).",
   "alias_removal", "reference", ['cirq.plot_state_histogram', 'cirq.study.plot_state_histogram', 'cirq.study.visualize.plot_state_histogram'],
   "Before: cirq.plot_state_histogram(result)\nAfter: cirq.vis.plot_state_histogram(result)  (note: v0.13.1 signature in cirq-core/cirq/vis/state_histogram.py)",
   [RN+'v0.11.0 (deprecations)', 'commit d6c47b7d (#4414)', 'commit 6f9eedca'],
   req="The new function in cirq/vis/state_histogram.py has a different signature from the old study.visualize one (not diffed in detail); the adaptation from the release note covers only the location.")
names = ['dirac_notation', 'bloch_vector_from_state_vector', 'density_matrix_from_state_vector', 'to_valid_state_vector', 'to_valid_density_matrix', 'von_neumann_entropy', 'STATE_VECTOR_LIKE']
bc("The state-vector / density-matrix helpers re-exported from cirq.sim (and cirq.sim.wave_function / cirq.sim.density_matrix_utils) were removed in v0.10.0 (deprecated v0.9: 'Use cirq.X instead'); they live in cirq.qis and are re-exported by cirq.",
   "alias_removal", "reference", sum([both(n, ['cirq.sim']) for n in names], []) + both('to_valid_density_matrix', ['cirq.sim.density_matrix_utils']) + both('von_neumann_entropy', ['cirq.sim.density_matrix_utils']),
   "Before: cirq.sim.dirac_notation(...)  /  from cirq.sim import to_valid_state_vector\nAfter: cirq.dirac_notation(...)  /  cirq.to_valid_state_vector(...)  (same for the other names; STATE_VECTOR_LIKE -> cirq.STATE_VECTOR_LIKE)",
   ['commit 2105e0c2 (#3856)', 'cirq-core/cirq/sim/__init__.py at v0.13.1'])
bc("cirq.linalg.one_hot / cirq.linalg.eye_tensor were removed (deprecated v0.9, removed v0.10.0); they live in cirq.qis and are exported from cirq.",
   "alias_removal", "reference", both('one_hot', ['cirq.linalg', 'cirq.linalg.states']) + both('eye_tensor', ['cirq.linalg', 'cirq.linalg.states']),
   "Before: cirq.linalg.one_hot(...)\nAfter: cirq.one_hot(...)\nBefore: cirq.linalg.eye_tensor(...)\nAfter: cirq.eye_tensor(...)",
   ['commit 2105e0c2 (#3856)', 'cirq-core/cirq/linalg/__init__.py at v0.13.1'])
bc("Modules renamed or removed between v0.8.2 and v0.13.1: cirq.sim.wave_function (now cirq.sim.state_vector), cirq.sim.wave_function_simulator (now cirq.sim.state_vector_simulator). Importing from the old module paths fails.",
   "alias_removal", "reference", ['cirq.sim.wave_function', 'cirq.sim.wave_function_simulator'],
   "Before: from cirq.sim.wave_function import sample_state_vector\nAfter: from cirq.sim import sample_state_vector  (or cirq.sim.state_vector)\nBefore: from cirq.sim.wave_function_simulator import X\nAfter: from cirq.sim.state_vector_simulator import X",
   ['git ls-tree v0.8.2 vs v0.13.1 (files cirq/sim/wave_function.py, wave_function_simulator.py absent, state_vector*.py added)', 'commit e9ac2ba2 (#3022)'],
   req="Per-name mapping for module members other than the ones covered in other BCs not exhaustively enumerated.")
bc("cirq.value.value_equality module was replaced by cirq.value.value_equality_attr; importing from the old module path fails (the decorator is still cirq.value_equality).",
   "alias_removal", "import", ['cirq.value.value_equality'],
   "Before: from cirq.value.value_equality import value_equality, ValueEquality...\nAfter: from cirq.value import value_equality  (or cirq.value.value_equality_attr)",
   ['git ls-tree v0.8.2 vs v0.13.1 (value/value_equality.py -> value/value_equality_attr.py)'],
   req="Imports of `from cirq.value import value_equality` resolve to the same fqn and will be reported as false positives; module-level members were not enumerated.")
bc("CliffordTableau moved from cirq.sim.clifford.clifford_tableau to cirq.qis.clifford_tableau; the deprecated cirq.sim.CliffordTableau / cirq.sim.clifford.CliffordTableau aliases were removed in v0.13 (deprecated v0.11).",
   "alias_removal", "reference", ['cirq.sim.CliffordTableau', 'cirq.sim.clifford.CliffordTableau', 'cirq.sim.clifford.clifford_tableau'],
   "Before: cirq.sim.CliffordTableau(...)\nAfter: cirq.CliffordTableau(...)",
   [RN+'v0.11.0 (deprecations)', 'commit d6c47b7d (#4414)', 'commit 226ca20a (#4085)'])
# --- parameter renames
st = ['bloch_vector_from_state_vector', 'density_matrix_from_state_vector', 'dirac_notation', 'validate_qid_shape']
tg = both('bloch_vector_from_state_vector', ['cirq', 'cirq.qis', 'cirq.qis.states', 'cirq.sim']) + both('density_matrix_from_state_vector', ['cirq', 'cirq.qis', 'cirq.qis.states', 'cirq.sim']) + both('dirac_notation', ['cirq', 'cirq.qis', 'cirq.qis.states', 'cirq.sim']) + ['cirq.qis.validate_qid_shape', 'cirq.qis.states.validate_qid_shape'] + both('sample_state_vector', ['cirq', 'cirq.sim']) + both('measure_state_vector', ['cirq', 'cirq.sim'])
bc("The first parameter `state` of bloch_vector_from_state_vector, density_matrix_from_state_vector, dirac_notation, validate_qid_shape, sample_state_vector and measure_state_vector was renamed `state_vector` (keyword `state=` deprecated v0.9, removed v0.10.0). Positional use is unaffected.",
   "required_param_removal", "call", tg,
   "Before: cirq.dirac_notation(state=vec)\nAfter: cirq.dirac_notation(state_vector=vec)  (same for the other five functions)",
   ['commit a7f7129a (#3854)', 'commit e9ac2ba2 (#3022)', 'cirq-core/cirq/qis/states.py and sim/state_vector.py at v0.13.1'],
   filt={"keywords": ["state"]})
bc("cirq.von_neumann_entropy: keyword `density_matrix` removed (deprecated v0.10, removed v0.11.0); use `state`.",
   "required_param_removal", "call", both('von_neumann_entropy', ['cirq', 'cirq.qis', 'cirq.qis.measures']),
   "Before: cirq.von_neumann_entropy(density_matrix=rho)\nAfter: cirq.von_neumann_entropy(state=rho)",
   [RN+'v0.11.0', 'commit 6f9eedca (#4099)'], filt={"keywords": ["density_matrix"]})
bc("Operation / Circuit / Moment `transform_qubits`: the keyword `func` was removed (deprecated v0.10, removed v0.11.0); the parameter is `qubit_map` (a dict or callable).",
   "required_param_removal", "call", [("cirq.Circuit", "transform_qubits", True), ("cirq.Moment", "transform_qubits", True), ("cirq.Operation", "transform_qubits", True)],
   "Before: circuit.transform_qubits(func=lambda q: ...)\nAfter: circuit.transform_qubits(qubit_map=lambda q: ...)  (or pass a dict, or pass positionally)",
   [RN+'v0.10.0, v0.11.0', 'commit 6f9eedca (#4099)', 'commit 3882d593 (#3727)'], filt={"keywords": ["func"]})
bc("cirq.Moment(operations=...) keyword removed (deprecated v0.8.x, removed v0.10.0): Moment takes operations as *contents positionally.",
   "required_param_removal", "call", [("cirq.Moment", "__init__")],
   "Before: cirq.Moment(operations=[...])\nAfter: cirq.Moment([...])",
   ['commit 2105e0c2 (#3856)', 'cirq-core/cirq/ops/moment.py at v0.13.1'], filt={"keywords": ["operations"]})
bc("PauliString/PauliSum.expectation_from_wavefunction was removed (deprecated v0.9, removed v0.10.0); the replacement is expectation_from_state_vector(state_vector, qubit_map, ...).",
   "method_removal", "call", [("cirq.PauliString", "expectation_from_wavefunction", True), ("cirq.PauliSum", "expectation_from_wavefunction", True)],
   "Before: ps.expectation_from_wavefunction(state, qubit_map)\nAfter: ps.expectation_from_state_vector(state_vector, qubit_map)  (first parameter renamed state -> state_vector)",
   ['commit a7f7129a (#3854)', 'cirq-core/cirq/ops/pauli_string.py, linear_combinations.py at v0.13.1'])
bc("CliffordState / StabilizerStateChForm: method `wave_function()` removed (deprecated v0.9, removed v0.10.0); use `state_vector()`.",
   "method_removal", "call", [("cirq.CliffordState", "wave_function"), ("cirq.StabilizerStateChForm", "wave_function")],
   "Before: state.wave_function\nAfter: state.state_vector()",
   ['commit a7f7129a (#3854)', 'cirq-core/cirq/sim/clifford/stabilizer_state_ch_form.py:133 and clifford_simulator.py:236 at v0.13.1'])
bc("cirq.CliffordState: stabilizers() / destabilizers() were removed (deprecated v0.10, removed v0.11.0; read them from the CliffordTableau) and perform_measurement was renamed apply_measurement with a different signature: (op, measurements, prng, collapse_state_vector=True) instead of (qubits, prng, collapse_wavefunction=True).",
   "method_removal", "call", [("cirq.CliffordState", "stabilizers"), ("cirq.CliffordState", "destabilizers"), ("cirq.CliffordState", "perform_measurement")],
   "Before: state.perform_measurement(qubits, prng, collapse_wavefunction=True)\nAfter: state.apply_measurement(op, measurements, prng, collapse_state_vector=True)\nstabilizers()/destabilizers(): see cirq.CliffordTableau.stabilizers() / destabilizers()",
   [RN+'v0.11.0', 'commit 6f9eedca (#4099)', 'cirq-core/cirq/sim/clifford/clifford_simulator.py at v0.13.1'],
   req="Mapping of (qubits) to (op, measurements) arguments is not documented; depends on caller context. CliffordTableau stabilizers()/destabilizers() presence at v0.13.1 not verified for CliffordState-held tableau.")
bc("Simulators: the abstract hook SimulatesIntermediateState._simulator_iterator(circuit, param_resolver, qubit_order, initial_state) is gone at v0.13.1 (removed v0.11.0); SimulatesIntermediateState._base_iterator(circuit, qubit_order, initial_state) is the wrapper and _core_iterator/_create_simulator_trial_result are the abstract hooks.",
   None, "subclass", ['cirq.SimulatesIntermediateState', 'cirq.sim.SimulatesIntermediateState', 'cirq.sim.simulator.SimulatesIntermediateState'],
   "Subclass overriding _simulator_iterator must be rewritten against _base_iterator / _core_iterator (see cirq-core/cirq/sim/simulator.py at v0.13.1).",
   [RN+'v0.10.0, v0.11.0', 'commit 6f9eedca', 'cirq-core/cirq/sim/simulator.py at v0.13.1'],
   req="Release note only says to use _base_iterator; its signature differs (no param_resolver) and v0.13.1 also requires _core_iterator; no worked migration upstream.")
bc("cirq.experiments.random_rotations_between_grid_interaction_layers_circuit: default of two_qubit_op_factory changed from google.SYC to cirq.CZ (v0.10.0). Affects only calls that omit it.",
   "default_value_change", "call", both('random_rotations_between_grid_interaction_layers_circuit', ['cirq.experiments', 'cirq.experiments.random_quantum_circuit_generation']),
   "Before (implicit): two_qubit_op_factory=lambda a, b, _: cirq.google.SYC(a, b)\nAfter: pass two_qubit_op_factory=lambda a, b, _: cirq.google.SYC(a, b) explicitly to keep the old behaviour",
   [RN+'v0.10.0', 'cirq/experiments/random_quantum_circuit_generation.py at v0.8.2 vs cirq-core/... at v0.13.1'],
   filt={"omits": [{"name": "two_qubit_op_factory", "position": None}]})
bc("cirq.vis.Heatmap was redesigned (v0.10.0): the set_*/unset_* configuration methods were removed; options are now passed as **kwargs to the constructor / update_config(**kwargs) / plot(**kwargs). cirq.vis.heatmap.relative_luminance moved to cirq.vis.relative_luminance (v0.11.0).",
   "method_removal", "call",
   [("cirq.vis.Heatmap", m) for m in ['set_value_map', 'set_annotation_map', 'set_annotation_format', 'unset_annotation', 'set_url_map', 'unset_url_map', 'set_colorbar', 'unset_colorbar', 'set_colormap']] + ['cirq.vis.heatmap.relative_luminance'],
   "Before: Heatmap(vm).set_colormap('viridis').plot()\nAfter: Heatmap(vm, colormap='viridis').plot()  (or heatmap.update_config(colormap='viridis'))\nBefore: cirq.vis.heatmap.relative_luminance(c)\nAfter: cirq.vis.relative_luminance(c)",
   [RN+'v0.10.0, v0.11.0', 'cirq/vis/heatmap.py at v0.8.2 vs cirq-core/cirq/vis/heatmap.py at v0.13.1'],
   req="Per-option kwarg names (e.g. colorbar_*, annotation_*) not mapped one by one; see Heatmap._validate_kwargs and tests at v0.13.1. Heatmap.plot(**pcolor_options) is also reworked and returns a tuple (ax, collection) rather than the Axes alone, not verified here.")
# --- cirq.google
bc("cirq.google.engine_from_environment was removed (deprecated v0.9, removed v0.10.0); use cirq.google.get_engine().",
   "method_removal", "reference", both('engine_from_environment', ['cirq.google', 'cirq.google.engine', 'cirq.google.engine.env_config']),
   "Before: cirq.google.engine_from_environment()\nAfter: cirq.google.get_engine()",
   [RN+'v0.9.0, v0.10.0', 'commit 74c0aa82 (#3151)', 'commit a7f7129a'])
bc("cirq.google.is_native_xmon_gate, is_native_xmon_op, pack_results and unpack_results are no longer exported from cirq.google (v0.9.0); they remain in cirq.google.api.v1.programs.",
   "alias_removal", "reference", [f'cirq.google.{n}' for n in ['is_native_xmon_gate', 'is_native_xmon_op', 'pack_results', 'unpack_results']],
   "Before: cirq.google.pack_results(...)\nAfter: cirq.google.api.v1.programs.pack_results(...)  (same for the other three)",
   [RN+'v0.9.0 (Breaking changes)', 'commit 0caaeb59 (#3204)', 'cirq-google/cirq_google/api/v1/programs.py at v0.13.1'])
bc("cirq.google.Engine.__init__: new parameter `timeout` inserted before `context` (v0.10.0), so `context` moved from the 5th to the 6th positional position (project_id, proto_version, service_args, verbose, timeout, context).",
   "param_reordering", "call", [(m + '.Engine', '__init__') for m in ['cirq.google', 'cirq.google.engine', 'cirq.google.engine.engine']],
   "Before: cirq.google.Engine('proj', None, None, None, ctx)\nAfter: cirq.google.Engine('proj', context=ctx)  (pass context by keyword)",
   [RN+'v0.9.0 (Breaking changes: context last)', 'cirq/google/engine/engine.py at v0.8.2 (verbose, context) vs cirq-google/cirq_google/engine/engine.py at v0.13.1 (verbose, timeout, context)'],
   filt={"minArgs": 5, "maxArgs": 5})
bc("cirq.google.Engine.run, run_sweep and create_program no longer default gate_set to cirq.google.gate_sets.XMON; they raise ValueError('No gate set provided') when gate_set is not given (v0.9.0, #3138).",
   None, "call", [(m + '.Engine', f) for m in ['cirq.google', 'cirq.google.engine', 'cirq.google.engine.engine'] for f in ['run', 'run_sweep', 'create_program']],
   "Before: engine.run(program=c, processor_ids=['p'])\nAfter: engine.run(program=c, processor_ids=['p'], gate_set=cirq.google.SYC_GATESET)  (choose the gate set the processor expects; XMON was the old default: cirq.google.XMON)",
   [RN+'v0.9.0 (Breaking changes)', 'commit 8071b0cb (#3138)', 'cirq-google/cirq_google/engine/engine.py lines 232-233, 298-299, 490-491 at v0.13.1'],
   req="Which gate set the client should select depends on the target processor; not stated upstream.")
bc("cirq.google.ProtoVersion.V1 is no longer supported: constructing an Engine/EngineContext with proto_version=ProtoVersion.V1 raises ValueError('ProtoVersion V1 no longer supported') (v0.9.0, #3147).",
   None, "read", [(m + '.ProtoVersion', 'V1') for m in ['cirq.google', 'cirq.google.engine']],
   "Before: cirq.google.Engine(project_id='p', proto_version=cirq.google.ProtoVersion.V1)\nAfter: omit proto_version (defaults to V2)",
   ['commit ee35ee98 (#3147)', 'cirq-google/cirq_google/engine/engine.py line 107-108 at v0.13.1'])
bc("cirq.google.api.v2.results.MeasureInfo changed from a NamedTuple to a dataclass with an extra `tags` field (v0.10.0); tuple unpacking / indexing of MeasureInfo (as returned by find_measurements) no longer works.",
   "base_class_removal", "reference", [f'cirq.google.api.v2.{n}' for n in ['MeasureInfo', 'find_measurements']] + [f'cirq.google.api.v2.results.{n}' for n in ['MeasureInfo', 'find_measurements']],
   "Before: key, qubits, slot, invert_mask = info\nAfter: key, qubits, slot, invert_mask = info.key, info.qubits, info.slot, info.invert_mask",
   [RN+'v0.10.0 (Breaking changes)', 'cirq-google/cirq_google/api/v2/results.py at v0.13.1'])
bc("cirq.pasqal.ThreeDGridQubit was removed (v0.9.0, #3161); cirq.pasqal now offers ThreeDQubit and TwoDQubit.",
   "class_removal", "reference", ['cirq.pasqal.ThreeDGridQubit', 'cirq.pasqal.pasqal_qubits.ThreeDGridQubit'],
   "Before: cirq.pasqal.ThreeDGridQubit(x, y, z)\nAfter: cirq.pasqal.ThreeDQubit(x, y, z)",
   ['commit 3076bbad (#3161)', 'commit 72808f36 (#3133)', 'cirq-pasqal/cirq_pasqal/pasqal_qubits.py at v0.13.1'],
   req="Release notes say only 'Removing ThreeDGridQubit'; ThreeDQubit(x, y, z) as a drop-in is inferred from source existence, constructor semantics not diffed.")
bc("cirq.contrib.routing.xmon_device_to_graph was removed (deprecated v0.11, removed v0.12); cirq.contrib.quantum_volume.compile_circuit: keyword `device_or_qubits` removed in favour of `device_graph`.",
   "method_removal", "reference", both('xmon_device_to_graph', ['cirq.contrib.routing', 'cirq.contrib.routing.device']),
   "Before: ccr.xmon_device_to_graph(device)\nAfter: build a networkx graph with ccr.gridqubits_to_graph_device(device.qubits)",
   [RN+'v0.11.0 (deprecations)', 'commit d6c47b7d (#4414)'],
   req="Release note names cirq.contrib.grid_qubits_to_graph_device; the actual exported name at v0.13.1 is gridqubits_to_graph_device and the mapping from a device object to its qubits is not upstream-documented.")
bc("cirq.contrib.quantum_volume.compile_circuit(device_or_qubits=...) was removed (deprecated v0.11, removed v0.12): pass device_graph (a networkx graph) instead.",
   "required_param_removal", "call", both('compile_circuit', ['cirq.contrib.quantum_volume', 'cirq.contrib.quantum_volume.quantum_volume']),
   "Before: compile_circuit(circuit, device_or_qubits=qubits, routing_attempts=3)\nAfter: compile_circuit(circuit, device_graph=ccr.gridqubits_to_graph_device(qubits), routing_attempts=3)",
   [RN+'v0.11.0', 'commit d6c47b7d (#4414)', 'old code at v0.8.2 quantum_volume.py:433-485'], filt={"keywords": ["device_or_qubits"]})
# --- behaviour changes
bc("cirq.approx_eq now raises AttributeError when a sympy expression comparison cannot be decided (v0.9.0, #3195); before it returned False.",
   None, "call", both('approx_eq', ['cirq', 'cirq.protocols']),
   "Wrap approx_eq on symbolic values in try/except AttributeError, or resolve parameters before comparing.",
   [RN+'v0.9.0', 'commit 4bab2d2f (#3195)', 'cirq-core/cirq/protocols/approximate_equality_protocol.py:107'])
bc("cirq.rx, cirq.ry and cirq.rz now return the new classes cirq.Rx, cirq.Ry, cirq.Rz instead of XPowGate/YPowGate/ZPowGate (v0.11.0). Code relying on the exact return type (isinstance checks, attribute access like .exponent) can change behaviour.",
   None, "call", both('rx', ['cirq']) + both('ry', ['cirq']) + both('rz', ['cirq']),
   "Check isinstance(gate, cirq.XPowGate) style tests: cirq.Rx subclasses XPowGate (common_gates.py:285), so most uses keep working; exact `type(g) is` comparisons need updating.",
   [RN+'v0.11.0 (Breaking changes)', 'cirq-core/cirq/ops/common_gates.py:1443 at v0.13.1'],
)
bc("cirq.MergeInteractions skips merging CZ gates if the existing sequence already uses equal or fewer than the synthesized result; tagged partial CZ gates are no longer left unoptimized when allow_partial_czs=False (v0.12.0, #4288). Optimized circuits can differ.",
   None, "reference", ['cirq.MergeInteractions', 'cirq.optimizers.MergeInteractions'],
   "No code change; update expectations on optimized-circuit output.",
   [RN+'v0.12.0', 'commit 504bdbb9 (#4288)'], req="Behaviour-only; exact output differences not enumerated.")
bc("SimulatorBase step results: step_result.get_state(copy=False) no longer reflects manual in-place edits unless split_untangled_qubits=False (v0.12.0, #4110); Clifford simulator now copies states so mutating step results no longer affects the simulation (v0.10.0, #3664); step results include all prior measurements (v0.13.0, #4465).",
   None, "call", [("cirq.StepResult", "get_state", True)],
   "Do not rely on in-place mutation of the array returned by get_state(copy=False); construct Simulator(split_untangled_qubits=False) if needed.",
   [RN+'v0.12.0, v0.10.0, v0.13.0', 'commit c28646fe (#4110)', 'commit 2a9fff78 (#3664)', 'commit 2988803b (#4465)'],
   req="get_state is on specific StepResult subclasses (e.g. StateVectorStepResult.state_vector); the exact member to target was not confirmed. Behaviour-only.")
bc("Controlled gates / operations: gate_operation.controlled_by can return a GateOperation instead of ControlledOperation for gates with specialized controlled(), diagrams of controlled and CX/CCX gates change (v0.13.0, #4167, #4462). Results of op.controlled_by(...) and gate.controlled(...) differ in type and diagrams.",
   None, "call", [("cirq.Gate", "controlled", True), ("cirq.Operation", "controlled_by", True)],
   "Tests comparing diagrams or isinstance(op, cirq.ControlledOperation) must be updated.",
   [RN+'v0.13.0 (Breaking changes)', 'commit f48efe0f (#4167)', 'commit 9f6c359e (#4462)'],
   req="Behaviour-only; affected call sites depend on the gates used.")
bc("`circuit + operation`/`circuit + gate` no longer creates an extra Moment: Circuit.__add__ now matches __iadd__ (v0.9.0, #3364). Not locatable by name (operator use).",
   None, "environment", [],
   "Review code that adds an operation/OP_TREE to a Circuit with `+` and relies on moment layout.",
   [RN+'v0.9.0 (Breaking changes)', 'commit b65e0b4e (#3364)'],
   req="Operator-level behaviour change; not locatable by the AST locator. Only the release note and the diff of Circuit.__add__ were checked; a before/after moment layout was not reproduced.")
bc("Packaging: from v0.11.0 `cirq` is a metapackage (cirq-core + cirq-google + ...); older cirq versions must be uninstalled first, and cirq.google/aqt/ionq/pasqal are deprecated shims for cirq_google/cirq_aqt/cirq_ionq/cirq_pasqal (deadline v0.14, still importable at v0.13.1 when the extracted package is installed).",
   None, "environment", [],
   "pip uninstall cirq && pip install cirq==0.13.1 (installs cirq-core, cirq-google, cirq-aqt, cirq-ionq, cirq-pasqal, cirq-rigetti, cirq-web); optionally switch `import cirq.google` to `import cirq_google`.",
   [RN+'v0.11.0, v0.12.0', 'cirq-core/cirq/__init__.py lines 624-655 at v0.13.1 (deprecated_submodule)'])
json.dump({"breaking_changes": BCS}, open('bc_final_list.json', 'w'), indent=2)
print(len(BCS))
