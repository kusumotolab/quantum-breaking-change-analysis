import sys, subprocess, yaml
repo = sys.argv[1]; rev = sys.argv[2]
files = [l.strip() for l in open(sys.argv[3]) if l.strip()]
keys = ["upgrade", "deprecations", "features", "fixes", "critical", "issues"]
for f in files:
    txt = subprocess.run(["git", "-C", repo, "show", f"{rev}:{f}"], capture_output=True, text=True).stdout
    try:
        d = yaml.safe_load(txt) or {}
    except Exception as e:
        print(f"## {f} PARSE ERROR {e}"); continue
    out = []
    for k in ["upgrade", "upgrade_lang", "upgrade_circuits", "upgrade_providers", "upgrade_transpiler", "upgrade_synthesis", "upgrade_qpy", "upgrade_primitives", "upgrade_visualization", "upgrade_other", "deprecations", "deprecations_transpiler", "deprecations_circuits", "deprecations_providers", "deprecations_primitives", "deprecations_qpy", "deprecations_synthesis", "deprecations_other", "deprecations_visualization"]:
        if k in d and d[k]:
            out.append(f"  [{k}]")
            for item in d[k]:
                out.append("   - " + str(item).replace("\n", "\n     "))
    if out:
        print(f"## {f}")
        print("\n".join(out))
