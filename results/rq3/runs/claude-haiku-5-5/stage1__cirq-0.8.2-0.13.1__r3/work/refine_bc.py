import json, sys
src, dst = sys.argv[1], sys.argv[2]
data = json.load(open(src, encoding="utf-8"))
for bc in data["breaking_changes"]:
    if bc["Id"] == 12:
        bc["BC_description"] = bc["BC_description"].replace(
            "At v0.13.1 cirq/vis/heatmap.py does not define or import it; it is defined in",
            "At v0.13.1 cirq/vis/heatmap.py no longer defines it (it calls vis_utils.relative_luminance); the function is defined in")
    for t in bc["Changed_object"].get("targets", []):
        if t.get("member") is not None:
            t.setdefault("uncertain", False)
json.dump(data, open(dst, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
open(dst, "a", encoding="utf-8").write("\n")
print("wrote", dst, len(data["breaking_changes"]), "BCs")
