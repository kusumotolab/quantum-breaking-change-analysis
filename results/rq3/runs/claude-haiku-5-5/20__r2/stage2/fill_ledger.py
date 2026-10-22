import json
from collections import Counter

R = 'stage2/repair_report.json'
r = json.load(open(R))
hits = {int(k): v for k, v in json.load(open('stage2/locate-run.json'))['hits_per_bc'].items()}
LOC = 'stage2/locate-run.json (complete, supplemental_required=false)'
special = {
    68: dict(status='unaffected', evidence=['stage2/locations.json: utility/circuits.py:132 transpile(...)',
             'utility/circuits.py:132-137: no translation_method argument; no translation_method anywhere in the client'],
             notes='transpile is called without translation_method, so the removed "unroller" option is not used.'),
    70: dict(status='unaffected', evidence=['utility/circuits.py:126 qc_measurement.barrier() is called before measure()',
             'utility/circuits.py:132 transpile(...) (local_transpilation only)'],
             notes='The client already places its own barrier before the final measurements, so the barrier that 1.0.0 no longer inserts was not relied on.'),
    80: dict(status='repaired', changed_files=['utility/backends.py'],
             evidence=['utility/backends.py:30-40 (original line 33 imported FakeBackendV2, FakeSherbrooke, FakeGuadalupeV2 from qiskit.providers.fake_provider)',
                       'sandbox: qiskit_ibm_runtime 0.19.1 fake_provider exports FakeSherbrooke and FakeGuadalupeV2 (probe-ibm, seq 8)',
                       'validation: cd /w && python -c "import utility.backends" passed (exec_seq 14)'],
             notes='Adaptation: qiskit_ibm_runtime.fake_provider for the snapshot backends (per BC 80). FakeBackendV2 is now imported as qiskit.providers.BackendV2 for the FAKE_PROVIDERS annotation. qiskit_ibm_runtime is already a declared dependency. RequireInfo not closed: the snapshot values come from a different package, so results are not re-baselined; this is a residual risk, not checked here. Dependencies: requirements.txt qiskit ~= 0.44 -> ~= 1.0 (the client has no lockfile).'),
    81: dict(status='repaired', changed_files=['utility/backends.py'],
             evidence=['utility/backends.py:33 FakeSherbrooke, FakeGuadalupeV2 (FAKE_PROVIDERS at lines 36-41)',
                       'validation: cd /w && python -c "import utility.backends" passed (exec_seq 14)'],
             notes='Same edit as BC 80. Only FakeSherbrooke and FakeGuadalupeV2 are used by the client; both are in qiskit_ibm_runtime 0.19.1 fake_provider. RequireInfo: not re-baselined, as for BC 80.'),
    65: dict(status='manual', changed_files=[],
             evidence=['utility/tomography.py:63-64 result_group.decompose() (receiver is untraced, so the locator reported 0 hits)',
                       'validation: cd /w && python main.py failed: AttributeError: SamplerResult has no attribute decompose (exec_seq 15, stage2/validation-2.out)'],
             notes='Not repaired. BC 65 says no replacement is documented (RequireInfo). The 0.46.0 decompose() semantics needed to write an equivalent are not in the sources available to this run: the installed package is 1.0.0 and the upstream fetch was refused by the run isolation hook. tomography.py:71 (measurements[0].metadata) depends on the same result shape. A migration needs the 0.46.0 base_result.py or the migration guide. Stage 2 is incomplete.'),
    64: dict(status='not_found', evidence=['recall check over workspace: no .experiments or num_experiments use'],
             notes='No use of the removed per-experiment views in the client.'),
}
envc = {
    74: 'psutil is not declared by the client; the pinned lock has psutil==5.9.8. The client sets no num_processes (recall check). Nothing to repair.',
    75: 'The client does not declare rustworkx; the pinned lock has rustworkx==0.14.0, which satisfies >=0.14.0.',
    76: 'The client does not declare symengine; the pinned lock has symengine==0.11.0, which satisfies >=0.11.',
    77: 'requirements.txt declares qiskit only; no qiskit-terra declaration in the client.',
    78: 'The client imports no external packages that extend the qiskit namespace (imports checked by the locator and recall check).',
    79: 'Sandbox runs linux, Python 3.10.22 (pybd-py:3.10); the client has no platform-specific code.',
}
for e in r['entries']:
    i = e['bc_id']
    if i in special:
        s = special[i]
        e['status'] = s['status']
        e['hit_count'] = hits.get(i, 0)
        e['changed_files'] = s.get('changed_files', [])
        e['evidence'] = s['evidence'] + ([LOC] if i in (68, 70, 80, 81) else [])
        e['notes'] = s['notes']
    elif 74 <= i <= 79:
        e['status'] = 'environment_checked'
        e['hit_count'] = 0
        e['evidence'] = ['env/locks/new.txt; workspace/requirements.txt']
        e['notes'] = envc[i]
    else:
        e['status'] = 'not_found'
        e['hit_count'] = hits.get(i, 0)
        e['evidence'] = [LOC]
        e['notes'] = 'No hit in the complete locate run.'
r['extra_install_commands'] = []
r['validation'] = {
    'overall': 'failed',
    'commands': [
        {'command': 'cd /w && python -c "import utility.backends"', 'status': 'passed', 'exec_seq': 14},
        {'command': 'cd /w && python main.py', 'status': 'failed', 'exec_seq': 15},
    ],
}
json.dump(r, open(R, 'w'), indent=2)
print(Counter(e['status'] for e in r['entries']))
