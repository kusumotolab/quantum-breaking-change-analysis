"""Precision pass: only the `?` on generic member names is taken off (locator-language.md)."""
import json
import re
import sys
from pathlib import Path

WORK = Path(sys.argv[1])
GENERIC = {"i", "iso", "uc", "diagonal"}  # short or generic names: untraced receivers would match everywhere

patterns = json.loads((WORK / "locator.json").read_text())
changed = 0
for p in patterns:
    m = re.search(r"#(\w+)\?$", p["pattern"])
    if m and m.group(1) in GENERIC:
        p["pattern"] = p["pattern"].replace("?", "", 1)
        changed += 1
(WORK / "locator2.json").write_text(json.dumps(patterns, indent=2) + "\n")
print(f"{len(patterns)} patterns, {changed} `?` removed, kept {sum('?' in p['pattern'] for p in patterns)} `?`")
