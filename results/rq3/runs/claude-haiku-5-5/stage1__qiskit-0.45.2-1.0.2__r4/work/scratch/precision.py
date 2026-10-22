"""Precision pass: write work/locatorN.json from locator.json (only pattern strings change).

A `?` (match on an untraced receiver) is removed when the member name is generic
(it would match unrelated objects everywhere). It is kept for library-specific
names, and for objects that clients pass around without annotations
(QuantumCircuit, DAGCircuit, ScheduleBlock, converters).
"""
import json
import pathlib
import re

WORK = pathlib.Path(__file__).resolve().parents[1]
GENERIC = {
    # generic attribute or method names
    "snapshot", "diagonal", "i", "register", "index", "metadata", "append", "passes",
    "label", "duration", "unit", "condition", "submit", "circuits", "observables",
    "parameters", "run", "draw",
}
MEMBER = re.compile(r"#(\w+)\?")

src = json.loads((WORK / "locator.json").read_text())
out, removed, kept = [], 0, 0
for p in src:
    pat = p["pattern"]
    m = MEMBER.search(pat)
    if m and m.group(1) in GENERIC:
        pat = pat.replace(m.group(0), f"#{m.group(1)}", 1)
        removed += 1
    elif m:
        kept += 1
    out.append({"pattern": pat, "changelogId": p["changelogId"]})

(WORK / "locatorN.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"locatorN.json: {len(out)} patterns, {removed} '?' removed, {kept} '?' kept")
