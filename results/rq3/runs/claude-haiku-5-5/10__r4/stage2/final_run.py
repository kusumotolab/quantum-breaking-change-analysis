import json, subprocess, sys
i = json.load(open('inputs.json'))
def ex(cmd, label):
    r = subprocess.run([sys.executable, 'skill/scripts/sandbox.py', 'exec', '--state-dir', 'stage2', '--timeout', '1700', '--label', label, '--', cmd], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)
for c in i['install_commands']:
    rc, out = ex(c, 'install')
    print('INSTALL', rc, c[:60]); 
    if rc: print(out[-800:]); sys.exit(1)
rc, out = subprocess.run([sys.executable, 'skill/scripts/sandbox.py', 'version', '--state-dir', 'stage2', '--dist', i['probe_dist'], '--module', 'qiskit'], capture_output=True, text=True).stdout, 0
print('VERSION', rc)
results = []
for c in i['validation_commands']:
    rc, out = ex(c, 'validation')
    seq = [l for l in out.splitlines() if l.startswith('[sandbox] seq=')]
    print('VAL exit', rc, seq[-1] if seq else 'no seq', c[:70])
    results.append({'command': c, 'exit': rc, 'seq': seq[-1] if seq else None})
json.dump(results, open('stage2/final_validation.json', 'w'), indent=1)
