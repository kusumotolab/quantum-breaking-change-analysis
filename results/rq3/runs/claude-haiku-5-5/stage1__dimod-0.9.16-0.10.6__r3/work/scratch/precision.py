"""Precision pass: drop `?` where the member name is generic (locator-language.md)."""
import json
GENERIC = {"relabel", "index", "to_serializable", "from_serializable"}
rows = json.load(open("locator.json"))
for row in rows:
    pat = row["pattern"]
    if pat.endswith("?") and pat.split("#")[-1].rstrip("?") in GENERIC:
        row["pattern"] = pat[:-1]
with open("locator2.json", "w") as f:
    json.dump(rows, f, indent=2)
    f.write("\n")
print(len(rows), "rows; kept ? on:", sorted({r["pattern"] for r in rows if r["pattern"].endswith("?")}))
