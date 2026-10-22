import subprocess, sys, yaml
repo, tag = sys.argv[1], sys.argv[2]
files = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", tag, "releasenotes/notes"],
                       capture_output=True, text=True, check=True).stdout.split()
for f in files:
    parts = f.split("/")
    if not f.endswith(".yaml"):
        continue
    if len(parts) == 4 and parts[2] not in ("0.45", "1.0"):
        continue
    text = subprocess.run(["git", "-C", repo, "show", f"{tag}:{f}"], capture_output=True, text=True, check=True).stdout
    data = yaml.safe_load(text) or {}
    lines = []
    for sec, v in data.items():
        if sec.startswith("fixes"):
            continue
        for item in (v or []):
            if isinstance(item, dict):
                item = next(iter(item.values()))
            lines.append(f"[{sec}] " + " ".join(str(item).split()))
    if any(l.startswith(("[upgrade", "[deprecat", "[other", "[critical", "[features")) for l in lines):
        print(f"### {f}")
        for l in lines:
            print(l)
