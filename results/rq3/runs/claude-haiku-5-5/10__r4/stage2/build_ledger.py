import json, collections
ledger = json.load(open('stage2/repair_report.json'))
locs = json.load(open('stage2/locations.json'))
hits = collections.Counter(x['pattern_id'] for x in locs)

S = {
 0: ('not_found', 'No BackendV1, BackendV2Converter, backend_compat or providers.models use in the client (grep).'),
 1: ('repaired', 'remote/job.py: QobjExperimentHeader (removed with the qobj workflow) replaced by the free-form dict header that Qiskit 2.5.2 Result reads (result.py: header is a dict, header.get("name")). Result(qobj_id=...) is still accepted and unchanged. The locator had no assemble hits.'),
 2: ('not_found', 'No qiskit.primitives Estimator/Sampler/Backend* use in the client.'),
 3: ('repaired', 'tests/remote/test_backend.py: the qiskit.pulse Schedule import is removed; the two Schedule() inputs become object(). remote/backend.py run() takes the same NotImplementedError branch for any non-QuantumCircuit input, so the assertions are unchanged. This is a test edit: please review it. Locator hits: 3.'),
 4: ('not_found', 'No pulse-calibration transpiler pass use in the client.'),
 5: ('repaired', 'plugins/ab_asap.py: CustomTimeUnitConversion read dag.calibrations, which Qiskit 2.5.2 DAGCircuit no longer has (checked: hasattr is False). The branch is removed; calibrations no longer exist in 2.x so it contributed nothing. The locator did not flag it (untraced receiver).'),
 6: ('not_found', 'No Target calibration or pulse-channel member use in the client.'),
 7: ('not_found', 'GenericBackendV2 is not used in the client.'),
 8: ('manual', 'Repaired: local/quantum_errors.py drops the instruction.condition check (no condition attribute in 2.x; Delay.duration/unit still exist, so the Delay reads are unaffected). tests/local/test_simulation.py: two c_if(0, 0) calls become if_test((clbits[0], 0)) blocks, same assertions. NOT FINISHED: test_conditional_instruction fails ({"00": 1} != {"10": 1}) because local/patch/local_noise_pass.py iterates only top-level DAG nodes, so the X inside the if_test block gets no Z-flip noise. Deciding how noise should apply inside control-flow blocks (and checking it against the 1.x semantics) is needed; not changed here.'),
 9: ('not_found', 'qiskit.circuit.add_control is not used in the client.'),
 10: ('not_found', 'classical_function is not used in the client.'),
 11: ('not_found', 'PhaseOracle is not used in the client.'),
 12: ('repaired', 'Transpile calls in tests/ and the client pass no removed kwarg (inst_map, backend_properties, instruction_durations, timing_constraints), so they are unaffected. Repaired: plugins/state_preparation.py drops backend_props=config.backend_properties (no such PassManagerConfig field in 2.5.2); plugins/ab_asap.py drops inst_map= from generate_scheduling (2.5.2 signature: instruction_durations, scheduling_method, timing_constraints, target). Out of the BC list, found by validation and repaired here: (a) ab_asap.py CustomASAPScheduleAnalysis looks up durations with the instruction, because 2.5.2 BaseScheduler passes node.name only and the client durations need params (instruction_durations.py uses inst.params when given an Instruction); (b) ab_asap.py CustomPadDelay reads durations from the target durations, because 2.5.2 BasePadding reads target instruction properties, which hold no duration for the all-to-all entries; (c) ab_asap.py pm.replace() was called with the position inside a task instead of the task index. Also not in the BC list: state_preparation.py DefaultUnitarySynthesis moved to qiskit.transpiler.passes.synthesis.default_unitary_synth_plugin. NOT FINISHED: test_all_gates fails for dcx, ch, cry, crz with QiskitError("Failed to decompose unitary") on the sk_synthesis translation path. Root cause not established.'),
 13: ('not_found', 'generate_routing_passmanager is not used in the client.'),
 14: ('not_found', 'DenseLayout is not used in the client.'),
 15: ('not_found', 'StochasticSwap and routing_method="stochastic" are not used in the client.'),
 16: ('not_found', 'CXCancellation is not used in the client.'),
 17: ('not_found', 'The client uses ASAPScheduleAnalysis, which 2.5.2 still has; no ASAPSchedule, ALAPSchedule, DynamicalDecoupling or AlignMeasures use.'),
 18: ('repaired', 'local/provider.py and remote/provider.py: ProviderV1 import and base class removed (no ProviderV1 in 2.5.2 qiskit.providers). remote/provider.py get_backend() no longer calls super().get_backend(); it looks the backend up with self.backends(name) and raises QiskitBackendNotFoundError for zero or several matches. The two error messages are written from memory of the 1.x ProviderV1.get_backend; the 1.3.1 source was not available in this environment, so verify them.'),
 19: ('not_found', 'deprecate_function and deprecate_arguments are not used in the client.'),
 20: ('not_found', 'BasicSimulator.configuration/run_experiment are not used in the client.'),
 21: ('not_found', 'No V1 fake backend is used in the client.'),
 22: ('not_found', 'qiskit.result.mitigation is not used in the client.'),
 23: ('not_found', 'The internal QuantumCircuit helpers in BC 23 are not used in the client.'),
 24: ('not_found', 'DAGCircuit.control_flow_op_nodes is not used in the client.'),
 25: ('not_found', 'measure_active is not used in the client.'),
 26: ('not_found', 'copy_empty_like is not used in the client.'),
 27: ('not_found', 'QuantumCircuit.draw is not called in the client code. README.md line 105 shows transpile(...).draw(); documentation only, not changed.'),
 28: ('not_found', 'circuit_drawer is not used in the client.'),
 29: ('not_found', 'ProductFormula and atomic_evolution are not used in the client.'),
 30: ('not_found', 'qpy is not used in the client.'),
 31: ('repaired', 'plugins/sk_synthesis.py: the plugin config passes recursion_degree=3 (before the caller override), keeping the 1.x default. 2.5.2 SolovayKitaevSynthesis.run() reads config.get("recursion_degree", 5). Tests still pass with 3.'),
 32: ('repaired', 'plugins/sk_synthesis.py: GateSequence now comes from qiskit.synthesis.discrete_basis.solovay_kitaev (the gate_sequence module is gone) and generate_basic_approximations from qiskit.synthesis.discrete_basis.generate_basis_approximations. The function is deprecated since 2.3 but still works; migrating to SolovayKitaevDecomposition is a follow-up. The client does not load or save basis-approximation files. Also in plugins/state_preparation.py: basis_gates is removed from the kwargs when basic_approximations is set, because 2.5.2 SolovayKitaevDecomposition rejects both together. This is not in the BC list.'),
 33: ('not_found', 'qs_decomposition is not used in the client.'),
 34: ('not_found', 'No control(annotated=...) use in the client.'),
 35: ('not_found', 'excitation_preserving and ExcitationPreserving are not used in the client.'),
 36: ('repaired', 'pyproject.toml: requires-python raised from >=3.9 to >=3.10 (qiskit 2.5.2 requires >=3.10). The sandbox runs CPython 3.12.15.'),
 37: ('environment_checked', 'The client does not declare numpy or scipy. The sandbox environment has numpy 2.5.3 and scipy 1.18.1, which satisfy NumPy>=2.0 and SciPy>=1.14.'),
 38: ('environment_checked', 'The client does not import sympy, symengine or dateutil (grep). The sandbox has python-dateutil from the lock and no sympy or symengine; no QPY v10-v12 loading.'),
 39: ('environment_checked', 'Sandbox platform: x86_64 (uname -m).'),
 40: ('environment_checked', 'Sandbox base: Debian 12 with glibc 2.36, which is at or above the 2.28 floor.'),
}
CHANGED = {
 1: ['qiskit_alice_bob_provider/remote/job.py'],
 3: ['tests/remote/test_backend.py'],
 5: ['qiskit_alice_bob_provider/plugins/ab_asap.py'],
 8: ['qiskit_alice_bob_provider/local/quantum_errors.py', 'tests/local/test_simulation.py'],
 12: ['qiskit_alice_bob_provider/plugins/state_preparation.py', 'qiskit_alice_bob_provider/plugins/ab_asap.py'],
 18: ['qiskit_alice_bob_provider/local/provider.py', 'qiskit_alice_bob_provider/remote/provider.py'],
 31: ['qiskit_alice_bob_provider/plugins/sk_synthesis.py'],
 32: ['qiskit_alice_bob_provider/plugins/sk_synthesis.py', 'qiskit_alice_bob_provider/plugins/state_preparation.py'],
 36: ['pyproject.toml'],
}
EVID = {
 1: ['stage1 BC 1 Reference: qiskit/qobj absent at 2.5.2', 'python -c import remote.job (validation command 3 family) passes'],
 3: ['stage1 BC 3 Reference: qiskit.pulse absent at 2.5.2', 'pytest tests/remote/test_backend.py collects and passes'],
 5: ['DAGCircuit has no calibrations attribute at 2.5.2 (probe in sandbox)'],
 8: ['stage1 BC 8 Reference: 2.5.2 Instruction has no condition/duration/unit', 'pytest: tests/local/test_simulation.py::test_conditional_instruction FAILED'],
 12: ['PassManagerConfig fields at 2.5.2 (probe in sandbox)', 'generate_scheduling signature at 2.5.2 (probe in sandbox)'],
 18: ['qiskit.providers at 2.5.2 exports BackendV2, QiskitBackendNotFoundError and no ProviderV1'],
 31: ['2.5.2 solovay_kitaev_synthesis.py run(): config.get("recursion_degree", 5)'],
 32: ['2.5.2 generate_basis_approximations.py: deprecate_func(since="2.3")', 'pytest: test_all_gates still FAILED for controlled 2q gates'],
 36: ['pyproject.toml requires-python >=3.10 after edit'],
}
for e in ledger['entries']:
    bc = e['bc_id']
    e['status'], e['notes'] = S[bc]
    e['hit_count'] = hits.get(bc, 0)
    e['changed_files'] = CHANGED.get(bc, [])
    e['evidence'] = EVID.get(bc, [])
ledger['extra_install_commands'] = []
val = json.load(open('stage2/final_validation.json'))
cmds = []
for v in val:
    cmds.append({'command': v['command'], 'status': 'passed' if v['exit'] == 0 else 'failed',
                 'exec_seq': int(v['seq'].split('seq=')[1].split()[0]) if v['seq'] else None})
ledger['validation'] = {'overall': 'failed', 'commands': cmds}
json.dump(ledger, open('stage2/repair_report.json', 'w'), indent=2)
print('hits', dict(hits))
print({k: v for k, v in [(c['command'][:40], c['status']) for c in cmds]})
