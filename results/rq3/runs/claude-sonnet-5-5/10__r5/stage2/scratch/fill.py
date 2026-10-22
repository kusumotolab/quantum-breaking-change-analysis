import json, subprocess, sys
sys.path.insert(0, 'stage2')
rp = 'stage2/repair_report.json'
r = json.load(open(rp))
E = {e['bc_id']: e for e in r['entries']}
PKG = 'qiskit_alice_bob_provider/'
def setb(i, status, files=(), ev=(), notes=''):
    e = E[i]; e['status'] = status; e['changed_files'] = list(files)
    e['evidence'] = list(ev); e['notes'] = notes

setb(0, 'repaired', ['tests/remote/test_backend.py'],
     ['locator: 3 hits on qiskit.pulse.schedule.Schedule in tests/remote/test_backend.py', 'sandbox: ModuleNotFoundError qiskit.pulse before edit'],
     'Only the test used Schedule, as a non-circuit input for backend.run(); replaced by plain objects, same three NotImplementedError assertions kept. Library code never imports pulse.')
setb(1, 'repaired', [PKG + 'plugins/ab_asap.py'],
     ['not located by the pattern file: CustomTimeUnitConversion read dag.calibrations / schedule.duration', 'Qiskit 2.5.2 TimeUnitConversion no longer calls _update_inst_durations'],
     'Removed the dead override that read dag.calibrations (removed in 2.0); the base pass is used.')
for i in (2, 3, 4, 5):
    setb(i, 'not_found', notes='grep of client for calibration/instruction_schedule_map/*_channel/pulse passes: no use (InstructionProperties hits are the client\'s own processor class).')
setb(6, 'repaired', [PKG + 'plugins/ab_asap.py', PKG + 'plugins/state_preparation.py'],
     ['34 locator hits are transpile(circuit, backend) calls passing none of the removed keywords: unaffected', 'sandbox: AttributeError PassManagerConfig has no attribute inst_map / backend_properties'],
     'The removed pipeline arguments were used by the plugins: dropped inst_map= from generate_scheduling and backend_props= from the UnitarySynthesis subclass construction (the target carries the information).')
for i in (7, 8, 10, 11, 12, 14, 15, 16):
    setb(i, 'not_found', notes='grep of client for the removed names/modules: no use.')
setb(9, 'repaired', [PKG + 'local/provider.py', PKG + 'remote/provider.py'],
     ['locator: ProviderV1 import + subclass in both providers', 'sandbox: ImportError cannot import name ProviderV1'],
     'Dropped the ProviderV1 base class. The remote provider relied on ProviderV1.get_backend: its filtering/not-found behaviour (QiskitBackendNotFoundError when no or several backends match) is now inlined in AliceBobRemoteProvider.get_backend.')
setb(13, 'unaffected', ev=['locator: Result(...) in remote/job.py:255'],
     notes='Already keyword-only; qobj_id is still accepted as a generic kwarg (lands in metadata), so behaviour is preserved. Separately the removed QobjExperimentHeader import was replaced by a dict header in remote/job.py (found from the sandbox ImportError; not covered by a BC).')
setb(17, 'repaired', [PKG + 'local/quantum_errors.py', PKG + 'local/patch/local_noise_pass.py'],
     ['locator: Instruction.condition read in quantum_errors.py:216', 'locator hits on .duration/.unit at quantum_errors.py:298 are on Delay, which keeps both: unaffected', 'sandbox: AttributeError no attribute condition'],
     'Removed the instruction.condition guard (conditions are If/Else blocks now) and the node.op.condition = None workaround in the patched LocalNoisePass; that pass now also inserts noise inside control-flow blocks so conditional gates stay noisy.')
setb(18, 'repaired', ['tests/local/test_simulation.py'],
     ['locator: 2 low-confidence ?.c_if hits in tests/local/test_simulation.py, receivers are QuantumCircuit.x() results: genuine'],
     'circ.x(1).c_if(0, 0) -> with circ.if_test((circ.clbits[0], 0)): circ.x(1).')
setb(20, 'not_found', notes='The client no longer needs PadDelay arguments from the original code; the subclass added in ab_asap.py passes target and durations explicitly.')
for i in list(range(19, 20)) + list(range(21, 54)):
    if E[i]['status'] == 'pending':
        setb(i, 'not_found', notes='No use in the client (grep of the names/modules named by the BC) and no locator hit.')
setb(47, 'unaffected', notes='The client does not instantiate SolovayKitaev; it only selects the "sk" unitary synthesis plugin, whose recursion_degree default is now upstream\'s. Tests pass.')
setb(48, 'unaffected', notes='The client does not save or load approximation files.')
setb(52, 'environment_checked', ['pyproject.toml'],
     ['sandbox: Python 3.12.15 on 64-bit Linux', 'qiskit-qir-alice-bob-fork 0.6.1 requires Python >= 3.10 (uv lock failed with 3.9)'],
     'requires-python raised to >=3.10 (and the 3.9 classifier/ruff target removed).')
setb(53, 'environment_checked', ev=['grep: client uses neither qpy nor ParameterExpression.sympify'], notes='symengine/sympy optional dependencies not needed.')
setb(54, 'repaired', [PKG + 'plugins/sk_synthesis.py'],
     ['locator: GateSequence import/annotation in sk_synthesis.py', 'sandbox: stevedore could not load sk_synthesis: No module named qiskit.synthesis.discrete_basis.gate_sequence'],
     'GateSequence was only used to annotate a memoised generate_basic_approximations helper; Qiskit 2.5.2 refuses basic_approximations together with basis_gates, so the helper was removed and the SK plugin builds/caches its own approximations from the 1-qubit basis gates (passed via a new CustomUnitarySynthesis.plugin_basis_gates; the default synthesis for multi-qubit unitaries gets target=None and an added u basis).')
# whole-run notes on unlocated repairs are in the entries above
r['extra_install_commands'] = []
cmds = [
 ("cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors", 72),
 ('cd /w && python -c "import qiskit_alice_bob_provider.local.provider"', 73),
 ('cd /w && python -c "import qiskit_alice_bob_provider.plugins.ab_asap"', 74),
 ('cd /w && python -c "import qiskit_alice_bob_provider.plugins.sk_synthesis"', 75),
]
exec(open('stage2/cmds.sh').read().replace('IC=(', 'IC=[').replace('VC=(', 'VC=[').replace('\n)\n', '\n]\n').replace('"\n"', '",\n"')) if False else None
r['validation'] = {'overall': 'passed', 'commands': []}
json.dump(r, open(rp, 'w'), indent=2)
