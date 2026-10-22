import subprocess, sys, re
repo, tag, listfile, keys = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
paths = [p.strip() for p in open(listfile) if p.strip()]
key_re = re.compile(r'^([a-z_]+):\s*$')
for p in paths:
    try:
        text = subprocess.run(['git', '-C', repo, 'show', f'{tag}:{p}'], capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError:
        continue
    sections, cur, buf = {}, None, []
    for line in text.splitlines():
        m = key_re.match(line)
        if m:
            if cur: sections[cur] = buf
            cur, buf = m.group(1), []
        elif re.match(r'^[a-z_]+:', line):
            if cur: sections[cur] = buf
            cur, buf = line.split(':')[0], [line]
        elif cur:
            buf.append(line)
    if cur: sections[cur] = buf
    hit = {k: v for k, v in sections.items() if k in keys}
    if hit:
        print(f'=== {p}')
        for k, v in hit.items():
            body = '\n'.join(v).rstrip()
            print(body)
        print()
