"""Compare two api_snapshot.py outputs, following imports and base classes.

Usage: api_diff.py <old.json> <new.json>
Reports public names of the old tag that no longer resolve, and signature
changes of functions and of class members (inherited members included).
Cython-implemented names are reported as unknown, not as removed.
"""
import json
import sys

old = json.load(open(sys.argv[1]))
new = json.load(open(sys.argv[2]))
OM, NM = old["modules"], new["modules"]
NCY = set(new["cython_only_modules"])


def resolve(mods, mod, name, depth=0):
    """Follow `import` / `module` entries until a concrete definition or None."""
    if depth > 10 or mod not in mods:
        return None, mod
    d = mods[mod].get(name)
    if d is None:
        return None, mod
    if d.get("kind") == "import":
        return resolve(mods, d["from"], d["name"], depth + 1)
    if d.get("kind") == "module":
        return d, d["module"]
    return d, mod


def members_of(mods, mod, cls, seen=()):
    """Own + inherited members of a class. Returns dict name -> (sig, owner) and unknown bases."""
    d, owner = resolve(mods, mod, cls)
    if not d or d.get("kind") != "class":
        return None, ["<unresolved>"]
    out, unknown = {}, []
    for bname in d["bases"]:
        base_short = bname.split(".")[-1]
        if base_short in ("object", "ABC", "metaclass=abc.ABCMeta"):
            continue
        bd, bowner = resolve(mods, owner, base_short) if "." not in bname else (None, None)
        if bd is None:
            unknown.append(bname)
            continue
        bm, bu = members_of(mods, bowner, base_short, seen + ((owner, cls),))
        unknown += bu
        for k, v in (bm or {}).items():
            out.setdefault(k, v)
    for k, v in d["members"].items():
        out[k] = (v, owner)
    return out, unknown


def public(mods, mod):
    return {k for k, v in mods[mod].items() if isinstance(v, dict) and not k.startswith("_")}


removed = []
for mod in sorted(OM):
    if mod not in NM:
        removed.append(("MODULE", mod))
        continue
    for name in sorted(public(OM, mod)):
        o = OM[mod][name]
        if o.get("kind") == "import" and o["name"] == "absolute_import":
            continue
        nd, _ = resolve(NM, mod, name)
        if nd is None:
            if mod in NCY:
                removed.append(("CYTHON?", f"{mod}.{name}"))
            else:
                removed.append(("NAME", f"{mod}.{name}"))

print("== names that no longer resolve (old public name, new tag)")
for kind, n in removed:
    print(kind, n)

print("\n== signature / member changes (resolved through imports and bases)")
for mod in sorted(OM):
    if mod not in NM:
        continue
    for name in sorted(public(OM, mod)):
        od, oowner = resolve(OM, mod, name)
        nd, nowner = resolve(NM, mod, name)
        if od is None or nd is None:
            continue
        if od["kind"] == "function" and nd["kind"] == "function":
            if od["sig"] != nd["sig"]:
                print(f"FUNC {mod}.{name}")
                print("   old:", [(p["name"], p["kind"], p["required"]) for p in od["sig"]])
                print("   new:", [(p["name"], p["kind"], p["required"]) for p in nd["sig"]])
        elif od["kind"] == "class" and nd["kind"] == "class":
            om, ou = members_of(OM, mod, name)
            nm, nu = members_of(NM, mod, name)
            if om is None or nm is None:
                print(f"CLASS {mod}.{name}: unresolved")
                continue
            gone = sorted(k for k in om if k not in nm and not k.startswith("__"))
            if gone:
                print(f"CLASS {mod}.{name}: members absent in new: {gone}")
            if (od["bases"] != nd["bases"]) or ou or nu:
                print(f"CLASS {mod}.{name}: bases old={od['bases']} new={nd['bases']} unknown_old={ou} unknown_new={nu}")
            for k in sorted(om):
                if k in nm and not isinstance(om[k][0], str) and not isinstance(nm[k][0], str):
                    if om[k][0] != nm[k][0]:
                        print(f"  METHOD {mod}.{name}.{k}")
                        print("     old:", [(p["name"], p["kind"], p["required"]) for p in om[k][0]])
                        print("     new:", [(p["name"], p["kind"], p["required"]) for p in nm[k][0]])
        elif od["kind"] != nd["kind"]:
            print(f"KIND {mod}.{name}: {od['kind']} -> {nd['kind']}")
