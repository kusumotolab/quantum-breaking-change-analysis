import subprocess, sys
REPO, LIST, KEYS = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
paths = [p.strip() for p in open(LIST) if p.strip()]
for p in paths:
    if not p.endswith('.yaml'):
        continue
    text = subprocess.run(['git', '-C', REPO, 'show', f'1.3.2:{p}'], capture_output=True, text=True).stdout
    if not text:
        continue
    out, cur = [], None
    for line in text.splitlines():
        if line and not line[0].isspace() and line.rstrip().endswith(':'):
            cur = line.rstrip()[:-1]
            if cur in KEYS:
                out.append(f'  [{cur}]')
            continue
        if cur in KEYS and line.strip():
            out.append('  ' + line)
    if out:
        print(f'## {p}')
        print('\n'.join(out))
