import json, collections
base = '/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/20__r4/'
r = json.load(open(base + 'stage2/repair_report.json'))
bcs = {b['Id']: b for b in json.load(open(base + 'stage1/bc_final_list.json'))['breaking_changes']}
hits = collections.Counter(l['pattern_id'] for l in json.load(open(base + 'stage2/locations.json')))
for e in r['entries']:
    i = e['bc_id']
    b = bcs[i]
    e['hit_count'] = hits.get(i, 0)
    if i == 30:
        e['status'] = 'repaired'
        e['changed_files'] = ['utility/backends.py', 'utility/tomography.py', 'requirements.txt']
        e['evidence'] = [
            'BC 30 adaptation: fake backends moved to qiskit_ibm_runtime.fake_provider (0.19.1 installed in sandbox)',
            'FakeBackendV2 (annotation only) still exists at qiskit.providers.fake_provider.fake_backend at 1.0.0']
        e['notes'] = (
            'utility/backends.py: FakeSherbrooke/FakeGuadalupeV2 now imported from qiskit_ibm_runtime.fake_provider; '
            'FakeBackendV2 from qiskit.providers.fake_provider.fake_backend. '
            'requirements.txt: qiskit ~= 0.44 -> ~= 1.0 (no lockfile). Also, outside any listed BC, running main.py '
            'showed SamplerResult.decompose() missing in 1.0 (no BC covers it); utility/tomography.py now reads '
            'result.quasi_dists / metadata[:1] directly, equivalent to the old per-experiment decompose.')
    elif b['Changed_object']['type'] == 'environment':
        e['status'] = 'environment_checked'
        e['notes'] = 'Environment-type BC; sandbox runs Python 3.10 with qiskit 1.0.0 installed and validated.'
    elif e['hit_count'] == 0:
        e['status'] = 'not_found'
        e['notes'] = 'No locator hit in the client after a complete locate run.'
    else:
        e['status'] = 'unaffected'
r['extra_install_commands'] = []
r['validation'] = {'overall': 'passed', 'commands': [
    {'command': 'cd /w && python -c "import utility.backends"', 'status': 'passed', 'exec_seq': 24},
    {'command': 'cd /w && python main.py', 'status': 'passed', 'exec_seq': 25}]}
json.dump(r, open(base + 'stage2/repair_report.json', 'w'), indent=2)
print(collections.Counter(e['status'] for e in r['entries']))
