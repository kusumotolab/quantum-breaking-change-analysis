import json, sys
path = sys.argv[1]
with open(path, encoding="utf-8") as fh:
    data = json.load(fh)
for bc in data["breaking_changes"]:
    for tgt in bc["Changed_object"].get("targets", []):
        if tgt.get("member") is not None and "uncertain" not in tgt:
            tgt["uncertain"] = False
with open(path, "w", encoding="utf-8") as fh:
    json.dump(data, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print("ok", len(data["breaking_changes"]))
