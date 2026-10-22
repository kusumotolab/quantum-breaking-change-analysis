import json, sys
path = sys.argv[1]
d = json.load(open(path))
for bc in d["breaking_changes"]:
    for t in bc["Changed_object"].get("targets", []):
        if t.get("member") is None:
            continue
        # constructors and classmethods are reached by name, not through a receiver
        t["uncertain"] = t["member"] not in ("__init__", "from_configuration")
json.dump(d, open(path, "w"), indent=2, ensure_ascii=False)
open(path, "a").write("\n")
print("updated")
