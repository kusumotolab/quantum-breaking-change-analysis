import sys, subprocess, re
repo, tag, files = sys.argv[1], sys.argv[2], open(sys.argv[3]).read().split()
keys = ("upgrade:", "deprecations:", "removals:", "deprecation:", "removal:", "breaking")
for f in files:
    txt = subprocess.run(["git", "-C", repo, "show", f"{tag}:{f}"], capture_output=True, text=True).stdout
    if not txt:
        continue
    secs = re.split(r"(?m)^(\w+):\s*$", txt)
    # secs: [pre, key, body, key, body...]
    out = []
    for i in range(1, len(secs) - 1, 2):
        k = secs[i]
        if k in ("upgrade", "deprecations", "removals", "deprecation", "removal"):
            out.append(f"[{k}]\n" + secs[i + 1].rstrip())
    if out:
        print("=== " + f)
        print("\n".join(out))
