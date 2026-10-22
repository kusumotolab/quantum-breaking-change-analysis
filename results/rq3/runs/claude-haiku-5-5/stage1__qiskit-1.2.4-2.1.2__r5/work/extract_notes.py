import re, subprocess, sys
LIB = sys.argv[1]
files = [l.strip() for l in open(sys.argv[2]) if l.strip()]
key_re = re.compile(r'^([A-Za-z_]+):\s*$')
for f in files:
    text = subprocess.run(["git", "-C", LIB, "show", f"2.1.2:{f}"], capture_output=True, text=True).stdout
    sections = {}
    cur = None
    for line in text.splitlines():
        m = key_re.match(line)
        if m:
            cur = m.group(1)
            sections.setdefault(cur, [])
            continue
        if re.match(r'^\S', line):
            cur = None
            continue
        if cur is not None:
            sections[cur].append(line)
    hits = {k: v for k, v in sections.items() if re.match(r'^(upgrade|deprecations|removals|critical)', k)}
    if hits:
        print("#####", f)
        for k, v in hits.items():
            print(f"  [{k}]")
            print("\n".join("    " + x for x in v if x.strip())[:4000])
