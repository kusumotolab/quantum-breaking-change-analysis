# usage: showdef.py REPO TAG PATH PATTERN [LINES]  -- prints lines from PATTERN's first match (git show)
import subprocess, sys
repo, tag, path, pat = sys.argv[1:5]
n = int(sys.argv[5]) if len(sys.argv) > 5 else 12
try:
    text = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True, check=True).stdout
except subprocess.CalledProcessError as e:
    print(f"[{tag}:{path}] not found"); sys.exit(0)
lines = text.splitlines()
hits = [i for i, l in enumerate(lines) if pat in l]
if not hits:
    print(f"[{tag}:{path}] no match for {pat!r}"); sys.exit(0)
for i in hits[:2]:
    print(f"--- {tag}:{path}:{i+1}")
    for j in range(i, min(i + n, len(lines))):
        print(f"{j+1}: {lines[j]}")
