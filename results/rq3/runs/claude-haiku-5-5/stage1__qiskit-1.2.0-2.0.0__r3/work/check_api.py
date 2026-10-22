"""Query the static surfaces: check_api.py <surf_old.json> <surf_new.json> <spec>...
spec = module.Name  or  module.Name#member  or  module  (module presence only)."""
import json, sys
sys.path.insert(0, sys.argv[0].rsplit('/', 1)[0] if '/' in sys.argv[0] else '.')
old = json.load(open(sys.argv[1])); new = json.load(open(sys.argv[2]))

def resolve(surf, mod, name, depth=0):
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

import os
DEF = os.environ.get("DEF")

def fmt(params):
    if DEF:
        return ",".join(p["name"] + ("=" + str(p.get("default")) if p.get("has_default") else "") for p in params)
    return ",".join((p["name"] + ("=" if p.get("has_default") else "")) for p in params)

def describe(surf, spec):
    if "#" in spec:
        cls_spec, member = spec.split("#")
    else:
        cls_spec, member = spec, None
    mod, _, name = cls_spec.rpartition(".")
    if cls_spec in surf and "names" not in surf[cls_spec]:
        return "NO"
    if member is None and mod in surf and surf[mod].get("names") is not None:
        pass
    ent = resolve(surf, mod, name) if mod else None
    if ent is None:
        if cls_spec in surf and "names" in surf[cls_spec]:
            return "MODULE"
        return "ABSENT"
    if member is None:
        if ent["kind"] == "function":
            return "func(" + fmt(ent["params"]) + ")"
        if ent["kind"] == "class":
            init = ent.get("methods", {}).get("__init__")
            sig = fmt(init["params"]) if init else "-"
            return f"class(bases={ent['bases']}; init={sig})@{ent['origin']}"
        return f"{ent['kind']}@{ent['origin']}"
    if ent["kind"] != "class":
        return f"NOT-CLASS({ent['kind']})"
    if member in ent.get("methods", {}):
        m = ent["methods"][member]
        return "method(" + fmt(m["params"]) + ")" + (" static" if m["static"] else "")
    if member in ent.get("attrs", []):
        return "attr"
    return "MISSING-MEMBER"

for spec in sys.argv[3:]:
    print(f"{spec:70s} | 1.2.0: {describe(old, spec):70s} | 2.0.0: {describe(new, spec)}")
