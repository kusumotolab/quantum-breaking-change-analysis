import subprocess, sys
REPO, TAG, LIST, OUT = sys.argv[1:5]
paths = [p.strip() for p in open(LIST) if p.strip()]
want = ("upgrade:", "deprecations:", "deprecation:", "issues:")
with open(OUT, "w") as out:
    for p in paths:
        txt = subprocess.run(["git", "-C", REPO, "show", f"{TAG}:{p}"], capture_output=True, text=True).stdout
        lines = txt.splitlines()
        sect, buf = None, []
        for ln in lines:
            if ln and not ln.startswith((" ", "-", "\t")) and ln.endswith(":"):
                if sect in want and buf:
                    out.write(f"## {p} [{sect}]\n" + "\n".join(buf) + "\n")
                sect = ln.strip(); buf = []
            elif sect in want:
                buf.append(ln)
        if sect in want and buf:
            out.write(f"## {p} [{sect}]\n" + "\n".join(buf) + "\n")
