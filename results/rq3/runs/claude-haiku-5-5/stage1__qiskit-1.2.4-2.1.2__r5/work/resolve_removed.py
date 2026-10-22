import json, sys
snap = json.load(open(sys.argv[1]))
old, new = snap["old"], snap["new"]

def resolve(mods, module, name, depth=0):
    """Return (kind, where) if module.name is public in mods, following re-exports; else None."""
    if depth > 8 or module not in mods:
        return None
    entry = mods[module]["names"].get(name)
    if entry is None:
        return None
    if entry["kind"] == "reexport":
        spec = entry["from"]
        rel, _, target = spec.partition(":")
        if rel.startswith("."):
            dots = len(rel) - len(rel.lstrip("."))
            base = module.split(".")
            # for __init__ modules the package is the module itself
            base = base[: len(base) - dots + 1] if dots else base
            sub = rel.lstrip(".")
            src = ".".join(base + ([sub] if sub else []))
        else:
            src = rel
        return resolve(mods, src, target, depth + 1) or ("reexport-unresolved", spec)
    return (entry["kind"], module)

removed = []
for m in sorted(old):
    for n, e in old[m]["names"].items():
        if e.get("kind") == "reexport":
            continue
        if resolve(old, m, n) is None:
            continue
        if resolve(new, m, n) is None:
            removed.append((m, n, e.get("kind")))
# compact summary grouped by top package
import collections
by_pkg = collections.defaultdict(list)
for m, n, k in removed:
    by_pkg[".".join(m.split(".")[:2])].append(f"{m}.{n}")
for p in sorted(by_pkg):
    print(f"[{p}] {len(by_pkg[p])}")
    for x in by_pkg[p]:
        print("   ", x)
