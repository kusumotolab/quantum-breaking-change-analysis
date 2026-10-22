"""Precision pass: drop the untraced-receiver '?' on generic member names only.

Generic (locator-language.md): the member name would match unrelated objects
everywhere, and the class is reached through a direct import in clients.
Everything else keeps its '?' (library-specific names; receivers often arrive unannotated).
"""
import json
from pathlib import Path

GENERIC = {"index", "register", "i", "draw", "control", "append", "replace", "passes"}
WORK = Path(__file__).resolve().parent
src = json.loads((WORK / "locator.json").read_text())
out, dropped = [], []
for item in src:
    pat = item["pattern"]
    parts = pat.split(" ")
    target = parts[1]
    if "#" in target and target.endswith("?"):
        member = target.split("#", 1)[1][:-1]
        if member in GENERIC:
            parts[1] = target[:-1]
            dropped.append((item["changelogId"], target, parts[1]))
            pat = " ".join(parts)
    out.append({"pattern": pat, "changelogId": item["changelogId"]})
(WORK / "locator2.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"{len(src)} patterns, {len(dropped)} '?' removed")
for d in dropped:
    print("  BC", d[0], d[1], "->", d[2])
