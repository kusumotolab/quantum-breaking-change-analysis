import sys, re
# usage: extract_notes.py <file> ... ; prints upgrade/deprecations/removal sections of reno yaml text on stdin-less paths
KEYS = ("upgrade", "deprecations", "features", "fixes", "other", "issues")
for path in sys.argv[1:]:
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    out = []
    cur = None
    for ln in lines:
        m = re.match(r"^([a-z_]+):\s*$", ln)
        if m:
            cur = m.group(1)
            if cur in ("upgrade", "deprecations"):
                out.append(f"## {cur}")
            continue
        if re.match(r"^\S", ln):
            cur = None
            continue
        if cur in ("upgrade", "deprecations"):
            out.append(ln)
    if out:
        print(f"=== {path}")
        print("\n".join(out))
