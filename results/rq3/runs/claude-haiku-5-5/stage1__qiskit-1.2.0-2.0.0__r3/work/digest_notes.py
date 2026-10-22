import sys
lib = sys.argv[1]
files = [l.strip() for l in open(sys.argv[2]) if l.strip()]
import os
for f in files:
    if not f.endswith('.yaml') or '/1.2/' in f and False:
        continue
    text = open(os.path.join(lib, f), encoding='utf-8', errors='replace').read()
    out, cur, keep = [], None, False
    for line in text.splitlines():
        if line and not line.startswith(' ') and line.endswith(':'):
            cur = line[:-1]
            keep = cur.startswith(('upgrade', 'deprecat', 'removal'))
            if keep:
                out.append(line)
            continue
        if keep:
            out.append(line)
    if out:
        print('=== ' + f)
        print('\n'.join(out))
