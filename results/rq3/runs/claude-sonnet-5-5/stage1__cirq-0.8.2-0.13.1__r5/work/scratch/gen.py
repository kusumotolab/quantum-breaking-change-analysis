import json
bcs=[]
def T(*f): return [{"fqn":x,"member":None} for x in f]
def M(fqn,*ms,u=False):
    return [dict(fqn=fqn,member=m,uncertain=u) for m in ms]
def add(desc,ref,bt,typ,targets,adapt,flag=False,req="",filters=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bt,"Changed_object":co,"Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":req})
R9="GitHub release notes v0.9.0 (breaking changes / deprecations); commit 2105e0c2 (#3856)"
R10="GitHub release notes v0.10.0 ('Removed top level objects that were deprecated'); commit a7f7129a (#3854)"
R11="GitHub release notes v0.11.0 ('Removed objects that were deprecated'); commit 6f9eedca (#4099)"
R12="GitHub release notes v0.12.0 (deprecations); commit d6c47b7d (#4414)"
R13="GitHub release notes v0.13.0 (deprecations); commit 033c604c (#4567)"
add("Wavefunction-named API removed (deprecated in 0.9.0 in favour of state_vector naming, removed in 0.10.0): cirq.final_wavefunction, cirq.subwavefunction, cirq.wavefunction_partial_trace_as_mixture, cirq.validate_normalized_state, cirq.SimulatesIntermediateWaveFunction, cirq.WaveFunctionSimulatorState, cirq.WaveFunctionStepResult, cirq.WaveFunctionTrialResult. Absent from cirq/__init__.py at v0.13.1; modules cirq/sim/wave_function.py and wave_function_simulator.py are gone.",
 [R9,R10,"library: cirq/__init__.py at v0.8.2 vs cirq-core/cirq/__init__.py at v0.13.1"],"method_removal","reference",
 T("cirq.final_wavefunction","cirq.sim.mux.final_wavefunction","cirq.subwavefunction","cirq.linalg.transformations.subwavefunction","cirq.wavefunction_partial_trace_as_mixture","cirq.linalg.transformations.wavefunction_partial_trace_as_mixture","cirq.validate_normalized_state","cirq.qis.states.validate_normalized_state","cirq.SimulatesIntermediateWaveFunction","cirq.WaveFunctionSimulatorState","cirq.WaveFunctionStepResult","cirq.WaveFunctionTrialResult","cirq.sim.wave_function","cirq.sim.wave_function_simulator"),
 "Before: cirq.final_wavefunction(c) -> After: cirq.final_state_vector(c); cirq.subwavefunction -> cirq.sub_state_vector; cirq.wavefunction_partial_trace_as_mixture -> cirq.partial_trace_of_state_vector_as_mixture; cirq.validate_normalized_state -> cirq.validate_normalized_state_vector; cirq.SimulatesIntermediateWaveFunction -> cirq.SimulatesIntermediateStateVector; cirq.WaveFunctionSimulatorState -> cirq.StateVectorSimulatorState; cirq.WaveFunctionStepResult -> cirq.StateVectorStepResult; cirq.WaveFunctionTrialResult -> cirq.StateVectorTrialResult. Replacement names confirmed exported by cirq/__init__.py at v0.13.1; the release notes list them as the new names, but signature equivalence of each was not individually diffed.")
add("cirq.TrialResult removed (deprecated 0.9.0, unsupported from 0.11.0); cirq.Result (cirq-core/cirq/study/result.py) replaces it. Module cirq/study/trial_result.py is gone.",
 [R9,R11],"class_removal","reference",T("cirq.TrialResult","cirq.study.TrialResult","cirq.study.trial_result"),
 "Before: cirq.TrialResult -> After: cirq.Result. Release notes: search and replace TrialResult with Result in old JSON.")
add("Channel protocol renamed to Kraus (deprecated 0.12.0, removed 0.13.0): cirq.channel -> cirq.kraus, cirq.has_channel -> cirq.has_kraus, cirq.SupportsChannel -> cirq.SupportsKraus; module cirq/protocols/channel.py replaced by kraus_protocol.py. The `_channel_` / `_has_channel_` magic methods are no longer consulted by the protocol (renamed `_kraus_` / `_has_kraus_`; GateOperation._channel_ removed in 033c604c). Defining `_channel_` in a client class is not locatable by this pattern set.",
 [R12,R13,"PR #4139, #4195, #4204, #4454"],"method_removal","reference",
 T("cirq.channel","cirq.has_channel","cirq.SupportsChannel","cirq.protocols.channel","cirq.protocols.channel.channel","cirq.protocols.channel.has_channel","cirq.protocols.channel.SupportsChannel"),
 "Before: cirq.channel(op) -> After: cirq.kraus(op); cirq.has_channel(op) -> cirq.has_kraus(op); cirq.SupportsChannel -> cirq.SupportsKraus; in custom classes rename def _channel_(self) -> def _kraus_(self) and _has_channel_ -> _has_kraus_.")
add("cirq.measurement_key protocol function removed (renamed in #4403 to measurement_key_str, then measurement_key_name by v0.13.1). Only measurement_key_name / measurement_key_names / measurement_key_obj(s) exist at v0.13.1.",
 [R12,"PR #4403","library: cirq-core/cirq/protocols/measurement_key_protocol.py at v0.13.1"],"method_removal","reference",
 T("cirq.measurement_key","cirq.protocols.measurement_key","cirq.protocols.measurement_key_protocol.measurement_key"),
 "Before: cirq.measurement_key(op) -> After: cirq.measurement_key_name(op) (returns the string key; signature `val, default` matches the old one).")
add("cirq.mixture_channel and cirq.has_mixture_channel removed (deprecated 0.9.0, removed 0.10.0) in favour of cirq.mixture / cirq.has_mixture.",
 [R9,R10],"method_removal","reference",
 T("cirq.mixture_channel","cirq.has_mixture_channel","cirq.protocols.mixture_protocol.mixture_channel","cirq.protocols.mixture_protocol.has_mixture_channel"),
 "Before: cirq.mixture_channel(v) -> After: cirq.mixture(v); cirq.has_mixture_channel(v) -> cirq.has_mixture(v).")
add("cirq.QFT removed (deprecated 0.9.0, removed 0.10.0); lowercase cirq.qft exists (ops/fourier_transform.py).",
 [R9,R10],"method_removal","reference",T("cirq.QFT","cirq.ops.fourier_transform.QFT"),
 "Before: cirq.QFT(*qubits) -> After: cirq.qft(*qubits). Signature of qft was not diffed against QFT.")
add("cirq.decompose_two_qubit_interaction_into_four_fsim_gates_via_b renamed to decompose_two_qubit_interaction_into_four_fsim_gates (removed in 0.10.0). Signature (interaction, *, fsim_gate, qubits=None) identical at both tags.",
 [R10,"library: cirq/optimizers/two_qubit_to_fsim.py at both tags"],"method_removal","reference",
 T("cirq.decompose_two_qubit_interaction_into_four_fsim_gates_via_b","cirq.optimizers.decompose_two_qubit_interaction_into_four_fsim_gates_via_b","cirq.optimizers.two_qubit_to_fsim.decompose_two_qubit_interaction_into_four_fsim_gates_via_b"),
 "Before: cirq.decompose_two_qubit_interaction_into_four_fsim_gates_via_b(op, fsim_gate=g) -> After: cirq.decompose_two_qubit_interaction_into_four_fsim_gates(op, fsim_gate=g).")
add("cirq.plot_state_histogram / cirq.study.visualize removed: moved to cirq.vis.plot_state_histogram (deprecated 0.11.0, removed 0.12 flush). cirq/study/visualize.py is gone; cirq.vis exports plot_state_histogram and get_state_histogram. The new function takes a cirq.Result.",
 [R11,R12],"alias_removal","reference",
 T("cirq.plot_state_histogram","cirq.study.plot_state_histogram","cirq.study.visualize"),
 "Before: from cirq.study.visualize import plot_state_histogram -> After: from cirq.vis import plot_state_histogram (or cirq.vis.plot_state_histogram).")
add("CliffordTableau moved: cirq.sim.clifford.CliffordTableau and cirq.sim.CliffordTableau and module cirq/sim/clifford/clifford_tableau.py are gone (deprecated shim removed in 0.13 flush); class now at cirq.qis (exported as cirq.CliffordTableau).",
 [R11,R12,"PR #4085"],"alias_removal","reference",
 T("cirq.sim.clifford.CliffordTableau","cirq.sim.CliffordTableau","cirq.sim.clifford.clifford_tableau"),
 "Before: from cirq.sim.clifford import CliffordTableau -> After: cirq.CliffordTableau.")
add("Argument rename in transform_qubits: the `func` parameter of Circuit/Moment/Operation.transform_qubits was deprecated in 0.10.0 and removed in 0.11.0; use `qubit_map` (accepts a dict or callable). Only calls passing func= by keyword break; positional use still works.",
 [R10,R11,"library: cirq/circuits/circuit.py, ops/moment.py, ops/raw_types.py at both tags"],"required_param_removal","call",
 M("cirq.Circuit","transform_qubits",u=True)+M("cirq.Moment","transform_qubits",u=True)+M("cirq.Operation","transform_qubits",u=True),
 "Before: circuit.transform_qubits(func=f) -> After: circuit.transform_qubits(qubit_map=f) (or positional).",filters={"keywords":["func"]})
add("cirq.von_neumann_entropy keyword `density_matrix` renamed to `state` (deprecated 0.10.0, removed 0.11.0); `state` accepts any QUANTUM_STATE_LIKE. Also cirq.sim.density_matrix_utils.von_neumann_entropy alias (deprecated in 0.8.2) no longer exists.",
 [R10,R11,"library: cirq/qis/measures.py at both tags"],"required_param_removal","call",
 T("cirq.von_neumann_entropy","cirq.qis.von_neumann_entropy","cirq.qis.measures.von_neumann_entropy","cirq.sim.density_matrix_utils.von_neumann_entropy"),
 "Before: cirq.von_neumann_entropy(density_matrix=rho) -> After: cirq.von_neumann_entropy(state=rho) (positional call unchanged). For the density_matrix_utils alias use cirq.von_neumann_entropy.",
 filters=None)
add("CliffordState.perform_measurement renamed to apply_measurement (deprecated 0.10.0, removed 0.11.0). Note signature differs in new version; compare before use.",
 [R10,R11,"library: cirq/sim/clifford/clifford_simulator.py at both tags"],"method_removal","call",
 M("cirq.CliffordState","perform_measurement",u=True),
 "Before: state.perform_measurement(qubits, prng) -> After: state.apply_measurement(op, qubit_map, prng, ...). New signature starts at clifford_simulator.py:251 (v0.13.1); the exact mapping of arguments was not verified.",flag=True,req="Argument mapping between perform_measurement (old) and apply_measurement (new, takes an op and qubit_map) not confirmed from a migration guide.")
add("CliffordState.stabilizers() and destabilizers() removed (0.11.0); available on the CliffordTableau (state.tableau).",
 [R11,"library: cirq/sim/clifford/clifford_simulator.py (v0.8.2 lines ~314,319); absent at v0.13.1"],"method_removal","call",
 M("cirq.CliffordState","stabilizers","destabilizers",u=True),
 "Before: state.stabilizers() -> After: state.tableau.stabilizers() (per release notes: 'you can find these on the CliffordTableau instead').")
add("Simulator subclass hook renamed: SimulatesIntermediateState._simulator_iterator replaced by _base_iterator (deprecated 0.10.0, removed 0.11.0). Subclasses implementing the old hook no longer work.",
 [R10,R11,"library: cirq/sim/simulator.py at both tags"],"method_removal","subclass",
 T("cirq.SimulatesIntermediateState","cirq.sim.simulator.SimulatesIntermediateState","cirq.Simulator","cirq.DensityMatrixSimulator","cirq.sim.sparse_simulator.Simulator"),
 "Before: def _simulator_iterator(self, circuit, param_resolver, qubit_order, initial_state) -> After: def _base_iterator(self, circuit, qubit_order, initial_state) (v0.13.1 simulator.py:587; param resolution is done by the caller).",flag=True,req="Signature of _base_iterator differs; exact override migration for custom simulators not given by a migration guide.")
add("cirq.Heatmap redesigned (0.10.0, 0.11.0): the fluent setters set_value_map, set_annotation_map, set_annotation_format, unset_annotation, set_url_map, unset_url_map, set_colorbar, unset_colorbar, set_colormap are removed from cirq.vis.Heatmap; configuration is passed as **kwargs to the constructor and plot() (collection_options is a nested dict). Confirmed none of the setters are defined in cirq/vis at v0.13.1.",
 [R10,R11,"library: cirq/vis/heatmap.py at both tags"],"method_removal","call",
 M("cirq.Heatmap","set_value_map","set_annotation_map","set_annotation_format","unset_annotation","set_url_map","unset_url_map","set_colorbar","unset_colorbar","set_colormap",u=True)+M("cirq.vis.Heatmap","set_value_map","set_annotation_map","set_annotation_format","unset_annotation","set_url_map","unset_url_map","set_colorbar","unset_colorbar","set_colormap",u=True)+M("cirq.vis.heatmap.Heatmap","set_value_map","set_annotation_map","set_annotation_format","unset_annotation","set_url_map","unset_url_map","set_colorbar","unset_colorbar","set_colormap",u=True),
 "Before: Heatmap(vm).set_colormap('viridis').plot() -> After: Heatmap(vm, colormap='viridis').plot(). Keyword names are in cirq/vis/heatmap.py at v0.13.1 and the tests/tutorials; per-option mapping not verified one by one.",flag=True,req="Keyword names for each removed setter (e.g. annotation_map, colorbar_options) not individually diffed.")
add("cirq.vis.heatmap.relative_luminance moved to cirq.vis.vis_utils (exported as cirq.vis.relative_luminance); the heatmap-module name is gone (0.11.0).",
 [R11,"library: cirq/vis/heatmap.py at v0.8.2; cirq-core/cirq/vis/vis_utils.py, vis/__init__.py at v0.13.1"],"alias_removal","reference",
 T("cirq.vis.heatmap.relative_luminance"),
 "Before: from cirq.vis.heatmap import relative_luminance -> After: from cirq.vis import relative_luminance.")
add("Default of two_qubit_op_factory changed (0.10.0) in random_rotations_between_grid_interaction_layers_circuit from lambda a,b,_: google.SYC(a,b) to lambda a,b,_: ops.CZPowGate()(a,b). Calls that omit it silently produce CZ layers instead of SYC.",
 [R10,"library: cirq/experiments/random_quantum_circuit_generation.py v0.8.2 line 152 vs cirq-core/... v0.13.1 line 554"],"default_value_change","call",
 T("cirq.experiments.random_rotations_between_grid_interaction_layers_circuit","cirq.experiments.random_quantum_circuit_generation.random_rotations_between_grid_interaction_layers_circuit"),
 "Before: random_rotations_between_grid_interaction_layers_circuit(qubits, depth) -> After: pass two_qubit_op_factory=lambda a, b, _: cirq.google.SYC(a, b) (cirq_google.SYC) explicitly to keep the old behaviour.",
 filters={"omits":[{"name":"two_qubit_op_factory","position":None}]})
add("cirq.approx_eq now raises AttributeError when symbolic evaluation cannot decide equality (0.9.0); previously returned False. Confirmed: raise AttributeError present in approximate_equality_protocol.py at v0.13.1, absent at v0.8.2.",
 [R9,"PR #3195"],None,"call",T("cirq.approx_eq","cirq.protocols.approx_eq"),
 "Before: cirq.approx_eq(a_symbolic, b) returning False -> After: catch AttributeError or resolve parameters before comparing. No upstream example given.",flag=True,req="No upstream before/after example; fix depends on client use of symbolic values.")
add("cirq.rx, cirq.ry, cirq.rz now return the new classes cirq.Rx, cirq.Ry, cirq.Rz (0.11.0) instead of XPowGate/YPowGate/ZPowGate with global_shift=-0.5. Code that checks the returned type (isinstance XPowGate, .exponent / .global_shift) can break.",
 [R11,"library: cirq/ops/common_gates.py at both tags"],None,"call",T("cirq.rx","cirq.ry","cirq.rz","cirq.ops.common_gates.rx","cirq.ops.common_gates.ry","cirq.ops.common_gates.rz"),
 "Before: isinstance(cirq.rx(t), cirq.XPowGate) -> After: isinstance(cirq.rx(t), cirq.Rx) (Rx still subclasses XPowGate per the release notes' 'should work in most cases'; subclass relation not verified).",flag=True,req="Whether Rx/Ry/Rz still subclass XPowGate etc. not verified.")
add("calculate_quantum_volume: keyword device_or_qubits removed (deprecated 0.11.0, removed in 0.13 flush #4414); pass device_graph (a networkx graph). Old code built the graph with ccr.gridqubits_to_graph_device(qubits) (list of qubits or device.qubits).",
 [R11,R12,"git show v0.12.0:cirq-core/cirq/contrib/quantum_volume/quantum_volume.py (_get_device_graph)"],"required_param_removal","call",
 T("cirq.contrib.quantum_volume.calculate_quantum_volume","cirq.contrib.quantum_volume.quantum_volume.calculate_quantum_volume"),
 "Before: calculate_quantum_volume(..., device_or_qubits=qubits) -> After: calculate_quantum_volume(..., device_graph=cirq.contrib.routing.gridqubits_to_graph_device(qubits)).",
 filters={"keywords":["device_or_qubits"]})
add("cirq.contrib.routing.xmon_device_to_graph removed (deprecated 0.11.0, removed 0.13 flush). The release notes name `grid_qubits_to_graph_device` as the replacement, but the source only defines gridqubits_to_graph_device (cirq-core/cirq/contrib/routing/device.py:37).",
 [R11,R12,"library: contrib/routing/device.py at both tags"],"method_removal","reference",
 T("cirq.contrib.routing.xmon_device_to_graph","cirq.contrib.routing.device.xmon_device_to_graph"),
 "Before: ccr.xmon_device_to_graph(device) -> After: ccr.gridqubits_to_graph_device(device.qubits) (mapping used by the removed deprecation shim in quantum_volume._get_device_graph).")
add("cirq.google.Engine / cirq.google.EngineContext: Engine.run, run_sweep, create_program (and run_batch) now raise ValueError('No gate set provided') when gate_set is not given; at v0.8.2 gate_set defaulted to gate_sets.XMON (0.9.0, #3138). Applies to cirq_google.Engine at v0.13.1.",
 [R9,"PR #3138","library: cirq/google/engine/engine.py v0.8.2 line 197; cirq-google/cirq_google/engine/engine.py v0.13.1 line 232"],None,"call",
 M("cirq.google.Engine","run","run_sweep","create_program",u=True)+M("cirq.google.engine.Engine","run","run_sweep","create_program",u=True),
 "Before: engine.run(program=c, ...) -> After: engine.run(program=c, ..., gate_set=cirq.google.XMON) (cirq_google.XMON after switching package).",
 flag=True,req="Only run() raising was seen at v0.13.1; run_sweep/create_program behaviour taken from the release notes.")
add("cirq.google.Engine constructor: a `timeout` parameter was inserted before `context` in Engine.__init__ (project_id, proto_version, service_args, verbose, timeout, context). Callers passing `context` positionally as the 5th argument now bind it to timeout.",
 [R9,"library: cirq/google/engine/engine.py L120-127 vs cirq-google/cirq_google/engine/engine.py L143-151"],"param_reordering","call",
 M("cirq.google.Engine","__init__",u=False)+M("cirq.google.engine.Engine","__init__",u=False),
 "Before: Engine('p', None, None, None, ctx) -> After: Engine('p', context=ctx).")
add("cirq.google.engine_from_environment removed (deprecated 0.9.0); use get_engine. Also removed from the cirq.google namespace in 0.9.0: is_native_xmon_gate, is_native_xmon_op, pack_results, unpack_results (still accessible via cirq.google.api.v1.programs; verified pack_results/unpack_results/is_native_xmon_op in cirq_google/api/v1/programs.py).",
 [R9,"PR #3151, #3204","library: cirq-google/cirq_google/engine/engine.py:785 get_engine"],"method_removal","reference",
 T("cirq.google.engine_from_environment","cirq.google.engine.engine_from_environment","cirq.google.engine.env_config.engine_from_environment","cirq.google.is_native_xmon_gate","cirq.google.is_native_xmon_op","cirq.google.pack_results","cirq.google.unpack_results"),
 "Before: cirq.google.engine_from_environment() -> After: cirq.google.get_engine() (cirq_google.get_engine(project_id=None)); Before: cirq.google.pack_results -> After: cirq.google.api.v1.programs.pack_results (same for unpack_results, is_native_xmon_op).",
 flag=True,req="is_native_xmon_gate absence from api.v1.programs at v0.13.1 not confirmed; get_engine semantics beyond name not diffed.")
add("Ion trap: cirq.IonDevice.can_add_operation_into_moment override removed (#4271, 0.12).",
 ["commit 608e678b (#4271)","library: cirq/ion/ion_device.py:113 at v0.8.2, absent at v0.13.1"],"method_removal","call",
 M("cirq.IonDevice","can_add_operation_into_moment",u=False),
 "No migration documented; the base cirq.Device method may still apply.",flag=True,req="No replacement stated upstream and base-class behaviour not verified.")
add("Packaging/environment: since 0.11.0 `cirq` is a metapackage of cirq-core and cirq-google; `pip install --upgrade cirq` over a <0.11 install leaves an empty namespace package, so `pip uninstall cirq` first. cirq.google, cirq.aqt, cirq.ionq, cirq.pasqal are deprecated shims (deadline v0.14) that need cirq-google/-aqt/-ionq/-pasqal installed and emit DeprecationWarning; the standalone Python 3.6 support was dropped (#3574, then reverted in #3798). Not locatable.",
 [R11,"release notes v0.11.0, v0.12.0","library: cirq-core/cirq/__init__.py:624-655 deprecated_submodule"],None,"environment",None,
 "Uninstall old cirq before upgrading; replace `import cirq.google` with `import cirq_google` (likewise cirq_aqt, cirq_ionq, cirq_pasqal).")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
