import json
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    data = json.load(f)
moved = []
for bc in data["breaking_changes"]:
    if not bc["RequireInfoFlag"] and bc["RequireInfo"]:
        bc["BC_description"] = bc["BC_description"].rstrip() + " " + bc["RequireInfo"].strip()
        bc["RequireInfo"] = ""
        moved.append(bc["Id"])
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write("\n")
print("moved RequireInfo into description for Ids:", moved)
