import subprocess, sys, re
LIB = sys.argv[1]
files = [l.strip() for l in open(sys.argv[2]) if l.strip()]
out = []
for f in files:
    txt = subprocess.run(["git", "-C", LIB, "show", f"2.5.0:{f}"], capture_output=True, text=True).stdout
    if not txt:
        continue
    lines = txt.splitlines()
    sections = {}
    cur = None
    for ln in lines:
        m = re.match(r"^([a-z_]+):\s*$", ln)
        if m:
            cur = m.group(1)
            sections.setdefault(cur, [])
            continue
        if re.match(r"^\S", ln) and not ln.startswith("#"):
            cur = None
            continue
        if cur and (cur.startswith("upgrade") or cur.startswith("deprecations")):
            sections[cur].append(ln)
    for k in list(sections):
        if sections.get(k) and any(s.strip() for s in sections[k]):
            out.append(f"### {f} [{k}]")
            out.extend(sections[k])
            out.append("")
print("\n".join(out))
