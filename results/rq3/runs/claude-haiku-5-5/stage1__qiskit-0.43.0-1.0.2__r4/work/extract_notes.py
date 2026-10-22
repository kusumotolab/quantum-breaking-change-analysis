import subprocess, sys
REPO = sys.argv[1]
def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, check=True).stdout
files = git("diff", "--name-only", "--diff-filter=A", "0.24.0", "1.0.2", "--", "releasenotes/notes").split()
out = []
for f in files:
    if not f.endswith(".yaml"):
        continue
    body = git("show", f"1.0.2:{f}")
    keep = []
    section = None
    for line in body.splitlines():
        if line and not line.startswith(" ") and line.endswith(":"):
            section = line[:-1]
            continue
        if section in ("upgrade", "deprecations", "features", "fixes") and line.strip():
            keep.append((section, line))
    if any(s in ("upgrade", "deprecations") for s, _ in keep):
        out.append(f"=== {f}")
        for s, l in keep:
            if s in ("upgrade", "deprecations"):
                out.append(f"[{s}] {l}")
print("\n".join(out))
