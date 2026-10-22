import json, sys

path = sys.argv[1]
with open(path) as fh:
    data = json.load(fh)
for bc in data["breaking_changes"]:
    for target in bc["Changed_object"].get("targets", []):
        if target.get("member") is not None and "uncertain" not in target:
            target["uncertain"] = False
with open(path, "w") as fh:
    json.dump(data, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
