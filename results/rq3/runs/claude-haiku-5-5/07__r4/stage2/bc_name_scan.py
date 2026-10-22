import json, re, os, sys
bc_path, root = sys.argv[1], sys.argv[2]
bcs = json.load(open(bc_path))["breaking_changes"]
files = []
for dp, dn, fn in os.walk(root):
    if "/.git" in dp: continue
    for f in fn:
        if f.endswith((".py", ".ipynb", ".txt", ".toml", ".cfg", ".yml", ".yaml", ".md")):
            files.append(os.path.join(dp, f))
texts = {p: open(p, encoding="utf-8", errors="replace").read() for p in files}
for b in bcs:
    names = set()
    t = b["Changed_object"]
    for tg in t.get("targets", []) if isinstance(t, dict) else []:
        if tg.get("member"): names.add(tg["member"])
        names.add(tg["fqn"].split(".")[-1])
    hits = []
    for n in sorted(names):
        if n in ("__init__", "None") or len(n) < 4: continue
        pat = re.compile(r"\b" + re.escape(n) + r"\b")
        for p, tx in texts.items():
            if pat.search(tx):
                hits.append(f"{n}@{os.path.relpath(p, root)}")
    print(b["Id"], b["bc_type"], "names=", sorted(n for n in names if n not in ("__init__",))[:6], "HITS:" if hits else "no client hits", hits[:6])
