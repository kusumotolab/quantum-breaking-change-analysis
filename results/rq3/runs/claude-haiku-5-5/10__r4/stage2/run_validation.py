import json, subprocess, sys
i = json.load(open('inputs.json'))
only = sys.argv[1:]  # optional indices
for idx, c in enumerate(i['validation_commands']):
    if only and str(idx) not in only:
        continue
    r = subprocess.run([sys.executable, 'skill/scripts/sandbox.py', 'exec', '--state-dir', 'stage2', '--label', 'validation', '--', c], capture_output=True, text=True)
    text = (r.stdout + r.stderr).strip().splitlines()
    print(f'[{idx}] exit={r.returncode}')
    print('\n'.join(text[-(25 if idx == 4 else 12):]))
    print('======')
