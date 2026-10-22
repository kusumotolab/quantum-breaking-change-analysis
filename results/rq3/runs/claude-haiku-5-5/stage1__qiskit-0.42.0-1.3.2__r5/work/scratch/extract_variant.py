import re, subprocess, sys
REPO, LIST = sys.argv[1], sys.argv[2]
KEY = re.compile(r"^(upgrade\w*|deprecations\w*|critical|other)\s*:\s*$")
paths = [p.strip() for p in open(LIST) if p.strip().endswith('.yaml')]
for p in paths:
    text = subprocess.run(['git', '-C', REPO, 'show', f'1.3.2:{p}'], capture_output=True, text=True).stdout
    out, cur = [], None
    for line in text.splitlines():
        if line and not line[0].isspace() and line.rstrip().endswith(':'):
            cur = line.rstrip()[:-1]
            if KEY.match(line.rstrip()):
                out.append(f'  [{cur}]')
            else:
                cur = None
            continue
        if cur and line.strip():
            out.append('  ' + line)
    if out and any(not o.strip().startswith('[') for o in out):
        if p.split('/')[-2] in ('0.22', '0.23') or True:
            print(f'## {p}')
            print('\n'.join(out))
