import json
path = "bc_final_list.json"
with open(path) as f:
    data = json.load(f)
n = 0
for bc in data["breaking_changes"]:
    for t in bc["Changed_object"].get("targets", []):
        if t.get("member") is not None and "uncertain" not in t:
            t["uncertain"] = False
            n += 1
with open(path, "w") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write("\n")
print("filled", n)
