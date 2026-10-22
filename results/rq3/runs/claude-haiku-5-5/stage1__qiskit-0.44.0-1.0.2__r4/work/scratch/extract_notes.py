# Print the upgrade / deprecation / removal sections (reno keys, with optional _suffix) of each note listed in a file.
import subprocess, sys, re
repo, listfile = sys.argv[1], sys.argv[2]
keys = ("upgrade", "deprecations", "critical", "removal")
for path in open(listfile).read().split():
    text = subprocess.run(["git", "-C", repo, "show", "1.0.2:" + path],
                          capture_output=True, text=True).stdout
    out, on = [], False
    for line in text.splitlines():
        m = re.match(r"^([a-z_]+):\s*$", line)
        if m:
            on = m.group(1).split("_")[0] in keys
            if on:
                out.append(f"  [{m.group(1)}]")
            continue
        if re.match(r"^\S", line):
            on = False
        if on and line.strip():
            out.append("  " + line.rstrip())
    if out:
        print("== " + path)
        print("\n".join(out))
