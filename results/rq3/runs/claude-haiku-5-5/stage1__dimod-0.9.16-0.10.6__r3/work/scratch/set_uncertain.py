"""Set the explicit `uncertain` flag on every member target of bc_final_list.json."""
import json
path = "bc_final_list.json"
doc = json.load(open(path))
for bc in doc["breaking_changes"]:
    for t in bc["Changed_object"].get("targets", []):
        if t.get("member") is None:
            continue
        # constructor targets are traced through the class name; other members may sit on untraced receivers
        t["uncertain"] = t["member"] != "__init__"
with open(path, "w") as f:
    json.dump(doc, f, indent=2, ensure_ascii=False)
    f.write("\n")
