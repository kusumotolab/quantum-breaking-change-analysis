import json
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    data = json.load(f)
for bc in data["breaking_changes"]:
    for t in bc["Changed_object"].get("targets", []):
        if t.get("member") is not None and "uncertain" not in t:
            t["uncertain"] = False
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write("\n")
print("ok", len(data["breaking_changes"]))
