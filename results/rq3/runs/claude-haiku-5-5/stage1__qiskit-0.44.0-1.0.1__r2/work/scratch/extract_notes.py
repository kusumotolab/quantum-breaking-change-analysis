import subprocess, sys, yaml
repo, tag = sys.argv[1], sys.argv[2]
files = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", tag, "releasenotes/notes"],
                       capture_output=True, text=True, check=True).stdout.split()
# only notes that are new in range (0.45, 1.0 dirs and root-level notes added after 0.25.0)
for f in files:
    parts = f.split("/")
    if parts[2] not in ("0.45", "1.0") and len(parts) != 3:
        continue
    if len(parts) == 3 and parts[2].endswith(".yaml") is False:
        continue
    text = subprocess.run(["git", "-C", repo, "show", f"{tag}:{f}"], capture_output=True, text=True, check=True).stdout
    data = yaml.safe_load(text) or {}
    out = []
    for sec in ("upgrade", "deprecations", "features", "fixes", "other"):
        v = data.get(sec) or []
        for item in v:
            if isinstance(item, dict):
                item = next(iter(item.values()))
            out.append(f"[{sec}] " + " ".join(str(item).split()))
    if any(s.startswith("[upgrade]") or s.startswith("[deprecations]") for s in out):
        print(f"### {f}")
        for s in out:
            if s.startswith(("[upgrade]", "[deprecations]")):
                print(s)
