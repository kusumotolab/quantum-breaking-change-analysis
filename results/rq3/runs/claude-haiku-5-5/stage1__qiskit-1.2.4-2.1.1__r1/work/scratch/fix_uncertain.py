# Sets the explicit `uncertain` flag the transformer requires on member targets that lack it.
import json, sys
path = sys.argv[1]
with open(path, encoding="utf-8") as fh:
    doc = json.load(fh)
n = 0
for bc in doc["breaking_changes"]:
    for t in bc["Changed_object"].get("targets", []):
        if t.get("member") is not None and "uncertain" not in t:
            t["uncertain"] = False
            n += 1
with open(path, "w", encoding="utf-8") as fh:
    json.dump(doc, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print("set uncertain on", n, "member targets")
