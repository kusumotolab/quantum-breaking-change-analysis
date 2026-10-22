import json, re, subprocess, sys
bcs = json.load(open(sys.argv[1]))["breaking_changes"]
target = sys.argv[2]
for bc in bcs:
    names = set()
    co = bc.get("Changed_object") or {}
    for t in co.get("targets") or []:
        fqn = t.get("fqn") or ""
        m = t.get("member")
        for part in (fqn.split(".")[-1], m):
            if part and re.fullmatch(r"[A-Za-z_]\w+", part) and part not in ("qiskit", "execute_function"):
                names.add(part)
    hits = {}
    for n in sorted(names):
        out = subprocess.run(["grep", "-rnw", "--include=*.py", "--include=*.ipynb", n, target],
                             capture_output=True, text=True).stdout.strip()
        hits[n] = len([l for l in out.splitlines() if l and "/.git/" not in l])
    print(bc["Id"], co.get("type"), json.dumps(hits))
