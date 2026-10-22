import json, sys
def brief(x):
    if not isinstance(x, dict): return str(x)
    f = x.get("found")
    out = [str(f)]
    if x.get("kind"): out.append(x["kind"])
    if x.get("via"): out.append("via " + x["via"].split(" -> ")[-1])
    if x.get("member"):
        m = x["member"]; out.append("member=" + str(m.get("found")) + ("/" + m["kind"] if m.get("kind") else ""))
        if m.get("sig") is not None: out.append("sig=" + json.dumps(m["sig"]))
    if x.get("member_probe"):
        m = x["member_probe"]; out.append("member=" + str(m.get("found")) + ("/" + m["kind"] if m.get("kind") else ""))
    if x.get("sig") is not None: out.append("sig=" + json.dumps(x["sig"]))
    if x.get("init_sig") is not None: out.append("init=" + json.dumps(x["init_sig"]))
    if not x.get("found") and x.get("why"): out.append("(" + x["why"] + ")")
    return " | ".join(out)
for r in json.load(sys.stdin):
    tgt = r["fqn"] + ("#" + r["member"] if r["member"] else "")
    print(tgt)
    print("   OLD:", brief(r["old"]))
    print("   NEW:", brief(r["new"]))
