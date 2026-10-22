# Print the upgrade / deprecations sections of every release note added between two tags.
import subprocess, sys
repo, old, new = sys.argv[1], sys.argv[2], sys.argv[3]
paths = subprocess.run(["git", "-C", repo, "diff", "--name-only", "--diff-filter=A", old, new, "--", "releasenotes/notes"],
                       capture_output=True, text=True, check=True).stdout.split()
for p in sorted(paths):
    text = subprocess.run(["git", "-C", repo, "show", f"{new}:{p}"], capture_output=True, text=True, check=True).stdout
    keep, section = [], None
    for line in text.splitlines():
        if line and not line.startswith(" ") and not line.startswith("-"):
            section = line.rstrip(":")
        if section in ("upgrade", "deprecations", "issues") :
            keep.append(line)
    if any(l.strip() for l in keep if not l.endswith(":")):
        print(f"=== {p}")
        print("\n".join(keep))
