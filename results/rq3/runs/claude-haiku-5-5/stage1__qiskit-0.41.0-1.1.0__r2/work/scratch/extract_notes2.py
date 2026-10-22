import re, subprocess, sys
REV = sys.argv[1]
files = [l.strip() for l in open(sys.argv[2]) if l.strip().endswith(".yaml")]
for f in files:
    txt = subprocess.run(["git", "show", f"{REV}:{f}"], capture_output=True, text=True, cwd=sys.argv[3]).stdout
    out, cur = [], None
    for line in txt.splitlines():
        m = re.match(r"^([a-z_]+):\s*$", line)
        if m:
            cur = m.group(1); continue
        if re.match(r"^\S", line):
            cur = None
        if cur and re.match(r"^(upgrade|deprecat|removal|breaking)", cur) and line.strip():
            out.append(line)
    if out:
        print(f"== {f}")
        print("\n".join(out))
