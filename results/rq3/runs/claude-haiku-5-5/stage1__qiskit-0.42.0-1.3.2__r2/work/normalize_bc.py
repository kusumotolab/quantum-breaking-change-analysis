import json, sys
src, dst = sys.argv[1], sys.argv[2]
data = json.load(open(src))
for bc in data["breaking_changes"]:
    co = bc["Changed_object"]
    for t in co.get("targets", []):
        if t.get("member") is not None and "uncertain" not in t:
            t["uncertain"] = False
json.dump(data, open(dst, "w"), indent=2, ensure_ascii=False)
open(dst, "a").write("\n")
