import subprocess, sys, re
repo, tag, listfile = sys.argv[1], sys.argv[2], sys.argv[3]
files = [l.strip() for l in open(listfile) if l.strip()]
for f in files:
    txt = subprocess.run(["git", "-C", repo, "show", f"{tag}:{f}"], capture_output=True, text=True).stdout
    # keep only upgrade / deprecations / features-like sections
    secs = re.split(r'^(\w+):\s*$', txt, flags=re.M)
    out = []
    for i in range(1, len(secs) - 1, 2):
        key, body = secs[i], secs[i + 1]
        if key in ("upgrade", "deprecations"):
            out.append(f"[{key}]\n" + body.strip())
    if out:
        print("=== " + f)
        print("\n".join(out))
