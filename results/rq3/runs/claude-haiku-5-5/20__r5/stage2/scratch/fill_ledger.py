import json
import sys

ledger_path, locate_path = sys.argv[1], sys.argv[2]
report = json.load(open(ledger_path))
hits = {int(k): v for k, v in json.load(open(locate_path))['hits_per_bc'].items()}

special = {
    26: ('repaired', ['utility/backends.py'], [
        'utility/backends.py:33-36: FakeBackendV2 annotation and the removed fake_provider import replaced.',
        'sandbox seq 8: qiskit.providers.fake_provider exports GenericBackendV2; seq 9 failed on FakeBackendV2 from qiskit_ibm_runtime.fake_provider (not exported there).',
        'sandbox seq 15: import utility.backends passes after the edit.']),
    29: ('repaired', ['utility/backends.py'], [
        'sandbox seq 9: FakeSherbrooke and FakeGuadalupeV2 import from qiskit_ibm_runtime.fake_provider (qiskit-ibm-runtime 0.19.1, pinned in /locks/new.txt); both subclass the BackendV2 base.',
        'Only FakeSherbrooke and FakeGuadalupeV2 are referenced by the client (6 locator hits).']),
    62: ('unaffected', [], [
        'utility/circuits.py:132 transpile(...) passes optimization_level and seed_transpiler only; no layout_method argument. No noise_adaptive in the client.']),
    68: ('unaffected', [], [
        'utility/circuits.py:27 the client inserts its own qc_measurement.barrier() before the final measurements, so it does not depend on the barrier transpile used to insert.']),
    75: ('environment_checked', [], ['sandbox seq 20: symengine 0.11.0 installed (lock pins 0.11.0); x86_64 Linux, Python 3.10.22.']),
    76: ('environment_checked', [], ['sandbox seq 20: rustworkx 0.14.0 installed (lock pins 0.14.0).']),
    77: ('environment_checked', [], ['Installed from wheels (no source build in the install commands); the Rust toolchain and macOS wheel floor do not apply to this x86_64 Linux environment.']),
    78: ('environment_checked', [], ['No psutil import in the client (grep); psutil 5.9.8 is installed by the pinned lock, not declared by the client.']),
    79: ('environment_checked', [], ['No client code extends the qiskit or qiskit.providers namespaces (grep for pkgutil, extend_path, __path__).']),
}

for e in report['entries']:
    bc = e['bc_id']
    e['hit_count'] = hits.get(bc, 0)
    if bc in special:
        status, files, evidence = special[bc]
        e['status'], e['changed_files'], e['evidence'] = status, files, evidence
    elif e['hit_count'] == 0:
        e['status'] = 'not_found'
        e['changed_files'] = []
        e['evidence'] = ['locate-run.json: complete run, 0 hits for this BC.']
    else:
        raise SystemExit(f'unexpected hits for BC {bc}')

e26 = next(e for e in report['entries'] if e['bc_id'] == 26)
e26['notes'] = ('Adaptation_method suggested GenericBackendV2; not used, because it would change the simulated backends '
                'FAKE_PROVIDERS selects. The same-named backends from qiskit_ibm_runtime.fake_provider are used instead (BC 29 path). '
                'The annotation is qiskit.providers.BackendV2, the base class of those backends (FakeBackendV2 is not exported by qiskit_ibm_runtime.fake_provider).')
e29 = next(e for e in report['entries'] if e['bc_id'] == 29)
e29['notes'] = ('Client uses two of the 90 names. The BC caveat applies: fake-backend properties differ from the 0.46 backends, '
                'so simulated results can differ.')
e62 = next(e for e in report['entries'] if e['bc_id'] == 62)
e62['notes'] = 'The BC\'s RequireInfo (layout_method value not visible to the locator) was checked against the call: the argument is not passed.'

e0 = next(e for e in report['entries'] if e['bc_id'] == 0)
for e in report['entries']:
    if e['status'] == 'not_found' and not e['notes']:
        e['notes'] = ''

report['extra_install_commands'] = []
report['validation'] = {
    'overall': 'failed',
    'commands': [
        {'command': 'cd /w && python -c "import utility.backends"', 'status': 'passed', 'exec_seq': 15},
        {'command': 'cd /w && python main.py', 'status': 'failed', 'exec_seq': 16},
    ],
}
json.dump(report, open(ledger_path, 'w'), indent=2)
print('entries', len(report['entries']))
from collections import Counter
print(Counter(e['status'] for e in report['entries']))
