"""Diff two api_surface.py outputs: removed/changed public names per module."""
import json, sys
old = json.load(open(sys.argv[1])); new = json.load(open(sys.argv[2]))

def resolve(surf, mod, name, depth=0):
    """Return the defining entry for mod.name following import chains."""
    info = surf.get(mod)
    if not info or "names" not in info or depth > 8:
        return None
    ent = info["names"].get(name)
    if ent is None:
        return None
    if ent["kind"] == "import" and ent.get("orig_name"):
        return resolve(surf, ent["origin"], ent["orig_name"], depth + 1) or {"kind": "external", "origin": ent["origin"]}
    if ent["kind"] == "import":
        return {"kind": "external", "origin": ent["origin"]}
    return ent

rows = []
for mod, info in sorted(old.items()):
    if "names" not in info:
        continue
    for name, ent in sorted(info["names"].items()):
        if name == "*":
            continue
        new_ent = resolve(new, mod, name)
        if new_ent is None:
            if mod in new and "names" in new[mod] and name in new[mod]["names"]:
                new_ent = {"kind": "present-unresolved"}
            else:
                rows.append(("REMOVED", f"{mod}.{name}", ent["kind"]))
                continue
        if ent["kind"] in ("function", "class") and new_ent.get("kind") in ("function", "class"):
            if ent["kind"] != new_ent["kind"]:
                rows.append(("KIND", f"{mod}.{name}", f"{ent['kind']}->{new_ent['kind']}"))
            if ent["kind"] == "class":
                for m, sig in ent["methods"].items():
                    nm = new_ent.get("methods", {}).get(m)
                    if nm is None:
                        rows.append(("METHOD_REMOVED", f"{mod}.{name}#{m}", ""))
                    elif [p["name"] for p in sig["params"]] != [p["name"] for p in nm["params"]] or \
                            [(p["name"], p.get("has_default")) for p in sig["params"]] != [(p["name"], p.get("has_default")) for p in nm["params"]]:
                        rows.append(("METHOD_SIG", f"{mod}.{name}#{m}",
                                     f"{[(p['name'], p.get('has_default')) for p in sig['params']]} -> {[(p['name'], p.get('has_default')) for p in nm['params']]}"))
                missing_attrs = set(ent["attrs"]) - set(new_ent.get("attrs", []))
                for a in sorted(missing_attrs):
                    rows.append(("ATTR_REMOVED?", f"{mod}.{name}.{a}", "(class-level attr; may be instance-level)"))
                if ent["bases"] != new_ent.get("bases"):
                    rows.append(("BASES", f"{mod}.{name}", f"{ent['bases']} -> {new_ent.get('bases')}"))
            else:
                if [(p["name"], p["kind"], p.get("has_default")) for p in ent["params"]] != \
                        [(p["name"], p["kind"], p.get("has_default")) for p in new_ent["params"]]:
                    rows.append(("FUNC_SIG", f"{mod}.{name}",
                                 f"{[(p['name'], p.get('has_default')) for p in ent['params']]} -> {[(p['name'], p.get('has_default')) for p in new_ent.get('params', [])]}"))
for r in rows:
    print("\t".join(r))
