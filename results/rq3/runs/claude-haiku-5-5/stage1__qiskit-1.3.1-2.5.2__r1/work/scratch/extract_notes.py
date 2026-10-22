"""Print the upgrade/deprecation/critical/feature sections of reno notes (no PyYAML here)."""
import re
import subprocess
import sys

REPO, OLD, NEW = sys.argv[1], sys.argv[2], sys.argv[3]
KEYS = re.compile(r"^(upgrade\w*|deprecations?\w*|critical\w*):\s*$")
TOP = re.compile(r"^[A-Za-z_]\w*:")

files = subprocess.run(
    ["git", "-C", REPO, "log", "--format=", "--name-only", "--diff-filter=A",
     f"{OLD}..{NEW}", "--", "releasenotes/notes"],
    capture_output=True, text=True, check=True).stdout.split()
files = sorted({f for f in files if f.endswith(".yaml")})
for f in files:
    add = subprocess.run(["git", "-C", REPO, "log", "--format=%H", "--diff-filter=A",
                          f"{OLD}..{NEW}", "--", f],
                         capture_output=True, text=True, check=True).stdout.split()[-1]
    text = subprocess.run(["git", "-C", REPO, "show", f"{add}:{f}"],
                          capture_output=True, text=True, check=True).stdout
    out, keep = [], False
    for line in text.splitlines():
        if TOP.match(line) or line.startswith("---"):
            keep = bool(KEYS.match(line))
        if keep and line.strip():
            out.append(line)
    if out:
        print(f"=== {f} (added {add[:9]})")
        print("\n".join(out))
