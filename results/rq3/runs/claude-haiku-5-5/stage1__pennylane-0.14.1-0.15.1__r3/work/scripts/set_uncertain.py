"""Set explicit uncertain flag on every member target (transform_targets requires it)."""
import json
import sys

path = sys.argv[1]
data = json.load(open(path, encoding="utf-8"))
n = 0
for bc in data["breaking_changes"]:
    for t in bc.get("Changed_object", {}).get("targets", []):
        if t.get("member") is not None and "uncertain" not in t:
            t["uncertain"] = False
            n += 1
json.dump(data, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
open(path, "a", encoding="utf-8").write("\n")
print("set", n)
