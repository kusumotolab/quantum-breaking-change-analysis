"""For each BC target fqn qiskit.<pkg...>.<Name> (no member), report whether the
package __init__ at the old tag names it. Scratch check; run with python -I."""
import json, os, subprocess, sys
REPO, WORK = sys.argv[1], sys.argv[2]
bcs = json.load(open(os.path.join(WORK, "bc_final_list.json")))["breaking_changes"]
seen = set()
for b in bcs:
    for t in b["Changed_object"].get("targets", []):
        fqn, member = t["fqn"], t["member"]
        if member is not None or fqn in seen:
            continue
        seen.add(fqn)
        parts = fqn.split(".")
        if len(parts) < 3:
            continue
        pkg, name = ".".join(parts[:-1]), parts[-1]
        init = pkg.replace(".", "/") + "/__init__.py"
        r = subprocess.run(["git", "-C", REPO, "show", f"0.24.0:{init}"], capture_output=True, text=True)
        if r.returncode != 0:
            print(f"NO-PKG-INIT(old) {fqn}")
            continue
        if name not in r.stdout:
            print(f"not in old {init}: {name}   (BC {b['Id']})")
print("checked", len(seen), "entry paths")
