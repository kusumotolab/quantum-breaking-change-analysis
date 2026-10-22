import subprocess, sys, re
REPO, TAG, LIST, OUT = sys.argv[1:5]
paths = [p.strip() for p in open(LIST) if p.strip()]
pat = re.compile(r"^(upgrade|deprecat|removal|breaking|api)[\w]*:\s*$")
with open(OUT, "w") as out:
    for p in paths:
        txt = subprocess.run(["git", "-C", REPO, "show", f"{TAG}:{p}"], capture_output=True, text=True).stdout
        sect, buf = None, []
        def flush():
            if sect and sect.startswith(("upgrade_", "deprecat", "removal", "breaking", "api")) and buf:
                out.write(f"## {p} [{sect}]\n" + "\n".join(buf) + "\n")
        for ln in txt.splitlines():
            if ln and not ln.startswith((" ", "-", "\t")) and ln.endswith(":"):
                flush(); sect = ln.strip(":"); buf = []
            elif sect:
                buf.append(ln)
        flush()
