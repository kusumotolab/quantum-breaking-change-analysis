import json, sys
snap = json.load(open(sys.argv[1]))
old, new = snap["old"], snap["new"]
print("== modules removed (public, no private path part):")
for m in sorted(set(old) - set(new)):
    print("  ", m, "names:", ", ".join(sorted(old[m]["names"])[:25]))
print("== names removed from modules present in both:")
for m in sorted(set(old) & set(new)):
    gone = sorted(set(old[m]["names"]) - set(new[m]["names"]))
    if gone:
        print("  ", m, ":", ", ".join(gone))
print("== class members removed / signature changed (classes present in both):")
for m in sorted(set(old) & set(new)):
    for name in sorted(set(old[m]["names"]) & set(new[m]["names"])):
        o, n = old[m]["names"][name], new[m]["names"][name]
        if o.get("kind") == "class" and n.get("kind") == "class":
            om, nm = o["members"], n["members"]
            gone = sorted(set(om) - set(nm))
            if gone:
                print(f"   {m}.{name} removed members: {', '.join(gone)}")
            for mem in sorted(set(om) & set(nm)):
                if "sig" in om[mem] and "sig" in nm[mem] and om[mem]["sig"] != nm[mem]["sig"]:
                    print(f"   {m}.{name}.{mem} sig {om[mem]['sig']} -> {nm[mem]['sig']}")
            if o["bases"] != n["bases"]:
                print(f"   {m}.{name} bases {o['bases']} -> {n['bases']}")
        elif o.get("kind") == "function" and n.get("kind") == "function":
            if o["sig"] != n["sig"]:
                print(f"   {m}.{name} sig {o['sig']} -> {n['sig']}")
        elif o.get("kind") != n.get("kind"):
            print(f"   {m}.{name} kind {o.get('kind')} -> {n.get('kind')}")
