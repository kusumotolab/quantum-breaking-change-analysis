import json, collections, sys

STAGE2 = '/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/10__r5/stage2'
report_path = f'{STAGE2}/repair_report.json'
report = json.load(open(report_path))
locs = json.load(open(f'{STAGE2}/locations.json'))
hits = collections.Counter(loc['pattern_id'] for loc in locs)

NOT_FOUND = 'Locator (complete run, no supplemental scan needed) found no use for this BC.'
D = {}

def put(bc, status, changed=(), evidence=(), notes=''):
    D[bc] = dict(status=status, changed_files=list(changed), evidence=list(evidence), notes=notes)

PROVIDER = 'qiskit_alice_bob_provider/local/provider.py'
REMOTE_PROVIDER = 'qiskit_alice_bob_provider/remote/provider.py'
JOB = 'qiskit_alice_bob_provider/remote/job.py'
SKP = 'qiskit_alice_bob_provider/plugins/sk_synthesis.py'
SP = 'qiskit_alice_bob_provider/plugins/state_preparation.py'
ASAP = 'qiskit_alice_bob_provider/plugins/ab_asap.py'
QE = 'qiskit_alice_bob_provider/local/quantum_errors.py'
LNP = 'qiskit_alice_bob_provider/local/patch/local_noise_pass.py'
BACKEND_REMOTE = 'qiskit_alice_bob_provider/remote/backend.py'
TEST_BACKEND = 'tests/remote/test_backend.py'
TEST_SIM = 'tests/local/test_simulation.py'
PYPROJECT = 'pyproject.toml'
UVLOCK = 'uv.lock'

put(0, 'repaired', [TEST_BACKEND, BACKEND_REMOTE],
    ['tests/remote/test_backend.py:25 ModuleNotFoundError: No module named qiskit.pulse (2.5.2 has no pulse package)',
     'sandbox pytest collection error, tests/remote/test_backend.py'],
    'Pulse import removed from the test. test_input_not_quantum_circuit used two pulse Schedule objects as '
    'non-circuit inputs; they are replaced by object() so the assertion that the provider rejects non-circuit '
    'input with NotImplementedError is kept. This IS an edit to a test: review it. backend.py comment updated.')
put(1, 'not_found', evidence=[NOT_FOUND])
put(2, 'not_found', evidence=[NOT_FOUND])
put(3, 'not_found', evidence=[NOT_FOUND])
put(4, 'repaired', [JOB],
    ['qiskit.result.models import of QobjExperimentHeader raised ImportError at 2.5.2 (remote/job.py)'],
    'Qobj header replaced by a plain dict. 2.5.2 Result/ExperimentResult document header as a free-form dict '
    '(qiskit/result/result.py:39, models.py:148) and read it with .items()/.get(). The locator did not flag this: '
    'the name is imported from qiskit.result.models, not from qiskit.qobj.')
put(5, 'repaired', [JOB],
    ['qiskit/result/result.py:44-54 at 2.5.2: keyword-only parameters; no qobj_id parameter (only **kwargs)'],
    'qobj_id keyword removed from the Result(...) call in RemoteJob.result (no longer used, per the BC).')
put(6, 'not_found', evidence=[NOT_FOUND])
put(7, 'not_found', evidence=[NOT_FOUND])
put(8, 'repaired', [PROVIDER, REMOTE_PROVIDER],
    ['qiskit.providers has no ProviderV1 at 2.5.2 (ImportError in local/provider.py:31)'],
    'Both providers drop the ProviderV1 base class (BC adaptation). The remote provider relied on ProviderV1.get_backend '
    'through super(); its lookup is reimplemented in place: exactly one backend must match, else '
    'QiskitBackendNotFoundError. The 1.x semantics were reproduced from memory (the library clone was not available in '
    'this stage) and are not verified against the 1.3.1 source.')
put(9, 'not_found', evidence=[NOT_FOUND])
put(10, 'not_found', evidence=[NOT_FOUND])
put(11, 'not_found', evidence=[NOT_FOUND])
put(12, 'not_found', evidence=[NOT_FOUND])
put(13, 'repaired', [QE, LNP],
    ['quantum_errors.py:216 instruction.condition read (BC 13); local_noise_pass.py condition write',
     'qiskit/circuit/instruction.py at 2.5.2 has no condition attribute (BC evidence)'],
    'The "instruction.condition is None" clause is dropped: Qiskit 2.x has no per-instruction condition, so the clause '
    'was always true. The write of .condition on the copied op in local_noise_pass.py is removed (a no-op on 2.x).')
put(14, 'repaired', [TEST_SIM],
    ['tests/local/test_simulation.py: circ.x(1).c_if(0, 0) -> AttributeError InstructionSet has no c_if at 2.5.2'],
    'Test code migrated to if_test: c_if(0, 0) == clbit 0 is 0, written as "with circ.if_test((circ.clbits[0], False)): '
    'circ.x(1)" (BC adaptation). This is a test edit: review it. The test is still blocked by the scheduling issue below.')
put(15, 'unaffected', [],
    ['quantum_errors.py:298 reads requested.duration and .unit on a Delay',
     'runtime at 2.5.2: Delay(10, "ns").duration == 10 and .unit == "ns" (Delay keeps both, as the BC states)'],
    'Only the Delay branch of _handle_delay_params reads these; Instruction.duration/unit (removed) are not read.')
put(16, 'not_found', evidence=[NOT_FOUND])
for bc in range(17, 22):
    put(bc, 'not_found', evidence=[NOT_FOUND])
put(22, 'repaired', [ASAP, SP],
    ['ab_asap.py generate_scheduling(inst_map=...) -> AttributeError PassManagerConfig has no inst_map at 2.5.2',
     'state_preparation.py CustomUnitarySynthesis(backend_props=config.backend_properties) -> AttributeError at 2.5.2',
     'qiskit/transpiler/preset_passmanagers/common.py generate_scheduling(instruction_durations, scheduling_method, timing_constraints, target=None) has no inst_map'],
    'inst_map and backend_props removed from the calls the client makes. NOTE: the BC claims instruction_durations and '
    'timing_constraints are absent from PassManagerConfig at 2.5.2, but qiskit/transpiler/passmanager_config.py still '
    'declares both at 2.5.2. The BC over-claims for those two; the client still reads them and they still exist. '
    'The 34 transpile() calls in tests pass no removed argument (unaffected). Transpile now auto-schedules, and that '
    'is blocked by a separate break that no BC covers: see the final report.')
put(23, 'not_found', evidence=[NOT_FOUND])
put(24, 'not_found', evidence=[NOT_FOUND])
put(25, 'not_found', evidence=[NOT_FOUND])
put(26, 'manual', [],
    ['locator: 34 transpile call sites (tests); the client never passes routing_method/translation_method'],
    'Behaviour change (default routing/translation now sabre/translator). Output of the tests cannot be checked '
    'until the scheduling blocker is resolved; no edit made. Adaptation in the BC pins 1.x behaviour explicitly.')
put(27, 'unaffected', [],
    ['locator: 34 transpile call sites; none passes coupling_map or basis_gates together with backend',
     'tests/test_custom_instructions.py:29 passes basis_gates without a backend (the warning/ValueError applies only with a backend)'],
    'No call combines a backend with coupling_map/basis_gates.')
for bc in range(28, 48):
    if bc in (48,):
        continue
    put(bc, 'not_found', evidence=[NOT_FOUND])
put(48, 'repaired', [ASAP],
    ['ab_asap.py CustomTimeUnitConversion read dag.calibrations: DAGCircuit has no calibrations at 2.5.2 (checked in sandbox)'],
    'Calibration-based durations block removed (BC: no replacement). The RequireInfo says no replacement exists; the '
    'remaining durations come from the target and the user-provided durations. The docstring is updated.')
for bc in range(49, 58):
    put(bc, 'not_found', evidence=[NOT_FOUND])
put(58, 'manual', [],
    ['state_preparation.py:65 HighLevelSynthesis(...) construction reached at 2.5.2 without TypeError'],
    'The BC states a structural change (fewer wrapping layers for annotated ops) and gives no migration. Nothing '
    'in the client is adapted; output structure not checked.')
put(59, 'manual', [],
    ['translation plugins: state_preparation.py StatePreparationPlugin, sk_synthesis.py SKSynthesisPlugin subclass PassManagerStagePlugin',
     'scheduling plugin ab_asap.py is not a translation plugin (not affected)'],
    'The adaptation (append GateDirection(coupling_map, target) to the translation pipeline) is not applied: it cannot '
    'be checked here, because the directional-target tests are blocked by the scheduling issue. Decide whether '
    'StatePreparationPlugin needs the fix-up.')
put(60, 'repaired', [PYPROJECT],
    ['qiskit 2.5.2 metadata: Requires-Python >=3.10 (sandbox)'],
    'requires-python raised to >=3.10 so the update resolves. Classifiers still list 3.9 and ruff target-version is py39: not changed.')
put(61, 'environment_checked', [],
    ['pyproject.toml declares no 32-bit platform; the sandbox is x86_64 (uv: x86_64-unknown-linux-gnu)'],
    'No 32-bit support declared or needed.')
put(62, 'environment_checked', [],
    ['pyproject.toml declares no numpy/scipy; new.txt installs numpy==2.5.3 and scipy==1.18.1 (>=2.0 and >=1.14)'],
    'Environment satisfies the new floors.')
put(63, 'environment_checked', [],
    ['pyproject.toml does not declare sympy; sympy absent from /locks/new.txt and from the regenerated uv.lock'],
    'No sympy dependency declared.')
put(64, 'environment_checked', [],
    ['pyproject.toml does not declare symengine; absent from /locks/new.txt'],
    'No symengine dependency declared.')
put(65, 'environment_checked', [],
    ['pyproject.toml does not declare python-dateutil; it is installed only as a transitive dependency'],
    'No direct declaration to change.')
put(66, 'environment_checked', [],
    ['the validation image (pybd-py:3.12) imports qiskit 2.5.2 and qiskit-aer 0.17.2 successfully'],
    'glibc floor not measured directly; the environment works.')

entries = []
for bc in range(67):
    d = D[bc]
    entries.append({
        'bc_id': bc,
        'status': d['status'],
        'hit_count': int(hits.get(bc, 0)),
        'changed_files': d['changed_files'],
        'evidence': d['evidence'],
        'notes': d['notes'],
    })
report['entries'] = entries
report['extra_install_commands'] = []
json.dump(report, open(report_path, 'w'), indent=2)
print('entries', len(entries), collections.Counter(e['status'] for e in entries))
print('hits per BC with hits', {bc: hits[bc] for bc in sorted(hits)})
