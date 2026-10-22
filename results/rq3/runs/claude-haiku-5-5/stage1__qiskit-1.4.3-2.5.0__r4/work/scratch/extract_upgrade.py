import sys, glob, os
import yaml
root = sys.argv[1]
for path in sorted(glob.glob(os.path.join(root, "releasenotes/notes/2.*/*.yaml")) + glob.glob(os.path.join(root, "releasenotes/notes/prepare-2.5*.yaml"))):
    try:
        data = yaml.safe_load(open(path, encoding="utf-8")) or {}
    except Exception as e:
        print("PARSE-ERR", path, e)
        continue
    secs = {k: v for k, v in data.items() if k in ("upgrade", "upgrade_qiskit", "deprecations", "deprecations_qiskit", "deprecations_removal", "removals", "other") and v}
    if not secs:
        continue
    print("=== " + os.path.relpath(path, root))
    for k, v in secs.items():
        items = v if isinstance(v, list) else [v]
        for it in items:
            print(f"  [{k}] " + " ".join(str(it).split())[:1200])
