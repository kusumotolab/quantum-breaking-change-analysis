"""Precision pass: drop the untraced-receiver `?` only for generic member names."""
import json
import sys
from pathlib import Path

work = Path(sys.argv[1])
GENERIC = {"header", "diagonal", "register", "index", "experiments"}
patterns = json.loads((work / "locator.json").read_text())
changed = []
for p in patterns:
    s = p["pattern"]
    if s.endswith("?") and "#" in s and s.split("#")[-1].rstrip("?") in GENERIC:
        p["pattern"] = s[:-1]
        changed.append((p["changelogId"], s, p["pattern"]))
(work / "locator2.json").write_text(json.dumps(patterns, indent=2) + "\n")
print("patterns", len(patterns), "question marks removed", len(changed))
for c in changed:
    print("  BC", c[0], c[1], "->", c[2])
