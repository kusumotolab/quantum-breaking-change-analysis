import json
def resolve(mods, module, name, depth=0):
    if depth > 8 or module not in mods:
        return None
    entry = mods[module]["names"].get(name)
    if entry is None:
        return None
    if entry["kind"] == "reexport":
        rel, _, target = entry["from"].partition(":")
        if rel.startswith("."):
            dots = len(rel) - len(rel.lstrip("."))
            base = module.split(".")
            base = base[: len(base) - dots + 1] if dots else base
            sub = rel.lstrip(".")
            src = ".".join(base + ([sub] if sub else []))
        else:
            src = rel
        return resolve(mods, src, target, depth + 1) or ("reexport-unresolved", entry["from"])
    return (entry["kind"], module)

snap = json.load(open("api_snapshot.json"))
old, new = snap["old"], snap["new"]
targets = {}
for m in sorted(old):
    for n in old[m]["names"]:
        if resolve(old, m, n) is not None:
            targets.setdefault(n, []).append(m)
for name, mods in sorted(targets.items()):
    gone = [m for m in mods if resolve(new, m, name) is None]
    if not gone:
        continue
    still = sorted(m for m in new if name in new[m]["names"] and resolve(new, m, name) is not None)
    print(f"{name}: gone {len(gone)}/{len(mods)} | still-public-at {still[:5]}")
