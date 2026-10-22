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
