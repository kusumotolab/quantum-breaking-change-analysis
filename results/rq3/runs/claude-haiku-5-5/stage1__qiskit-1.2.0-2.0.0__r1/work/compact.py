import json, sys
def fx(x):
    """old/new -> (found, member_found, sig/init)"""
    if not isinstance(x, dict): return ("?", None, None)
    f = x.get("found")
    m = x.get("member") or x.get("member_probe")
    mf = None
    if isinstance(m, dict): mf = m.get("found")
    sig = x.get("sig", x.get("init_sig"))
    if isinstance(m, dict) and m.get("sig") is not None: sig = m["sig"]
    return (f, mf, sig)
def short(sig):
    if sig is None: return "-"
    return ",".join(a[0] + ("=" + a[1] if a[1] not in (None,) else "") for a in sig)
for r in json.load(sys.stdin):
    tgt = r["fqn"] + ("#" + r["member"] if r["member"] else "")
    o, n = fx(r["old"]), fx(r["new"])
    why_o = r["old"].get("why", "") if isinstance(r["old"], dict) else ""
    why_n = r["new"].get("why", "") if isinstance(r["new"], dict) else ""
    so, sn = short(o[2]), short(n[2])
    same = "SAME" if so == sn else "DIFF"
    print(f"{tgt}\n  old={o[0]} mem={o[1]} | new={n[0]} mem={n[1]} | sig:{same}" + (f"\n  OLDSIG {so}\n  NEWSIG {sn}" if (o[2] is not None or n[2] is not None) and same=="DIFF" else (f"\n  SIG {so}" if o[2] is not None and same=="SAME" else "")) + (f"\n  note-old: {why_o}" if why_o else "") + (f"\n  note-new: {why_n}" if why_n else ""))
