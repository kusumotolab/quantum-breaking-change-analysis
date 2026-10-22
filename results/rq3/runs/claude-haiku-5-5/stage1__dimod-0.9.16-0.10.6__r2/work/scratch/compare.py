import json, sys
old = json.load(open("old_api.json")); new = json.load(open("new_api.json"))
print("== modules removed:", sorted(set(old) - set(new)))
print("== modules added:", sorted(set(new) - set(old)))
for m in sorted(set(old) & set(new)):
    o, n = old[m], new[m]
    on, nn = o.get("names", {}), n.get("names", {})
    rem = sorted(set(on) - set(nn)); add = sorted(set(nn) - set(on))
    if rem: print(f"{m}: names REMOVED {rem}")
    if add: print(f"{m}: names ADDED {add}")
    oc, nc = o.get("classes", {}), n.get("classes", {})
    for c in sorted(set(oc) & set(nc)):
        om, nm = oc[c]["members"], nc[c]["members"]
        r = sorted(set(om) - set(nm)); a = sorted(set(nm) - set(om))
        if r: print(f"{m}.{c}: members REMOVED {r}")
        if a: print(f"{m}.{c}: members ADDED {a}")
        if oc[c]["bases"] != nc[c]["bases"]: print(f"{m}.{c}: bases {oc[c]['bases']} -> {nc[c]['bases']}")
        for k in sorted(set(om) & set(nm)):
            if "params" in om[k] and "params" in nm[k] and om[k]["params"] != nm[k]["params"]:
                print(f"{m}.{c}.{k}: params {om[k]['params']} -> {nm[k]['params']}")
    for c in sorted(set(oc) - set(nc)):
        pass
    for f in sorted(set(on) & set(nn)):
        a, b = on[f], nn[f]
        if a.get("kind") == "function" and b.get("kind") == "function" and a["params"] != b["params"]:
            print(f"{m}.{f}: params {a['params']} -> {b['params']}")
        if a.get("kind") != b.get("kind"):
            print(f"{m}.{f}: kind {a.get('kind')} -> {b.get('kind')}")
