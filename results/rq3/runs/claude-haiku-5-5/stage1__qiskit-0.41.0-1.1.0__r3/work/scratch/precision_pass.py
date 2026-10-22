"""Precision pass: locator.json -> locator2.json (same array; only `pattern` strings edited).

A '?' (untraced receiver) is kept only for a member name that is specific to the library.
It is removed for names that other libraries and plain Python objects also use
(append, index, register, qasm, diagonal, ...), where it would match unrelated code.
"""
import json
import pathlib

WORK = pathlib.Path(__file__).resolve().parent.parent
GENERIC = {"i", "iso", "uc", "snapshot", "diagonal", "qasm", "header", "extension_lib",
           "register", "index", "condition", "passes", "append", "submit", "subgraph"}

src = json.loads((WORK / "locator.json").read_text())
out, removed = [], []
for entry in src:
    pat = entry["pattern"]
    if pat.endswith("?") and "#" in pat:
        member = pat.rsplit("#", 1)[1].rstrip("?")
        if member in GENERIC:
            pat = pat[:-1]
            removed.append((entry["changelogId"], entry["pattern"], pat))
    out.append({**entry, "pattern": pat})
(WORK / "locator2.json").write_text(json.dumps(out, indent=2) + "\n")
print("patterns:", len(out), "| '?' removed:", len(removed), "| '?' kept:", sum(e["pattern"].endswith("?") for e in out))
for cid, before, after in removed:
    print(f"  BC{cid}: {before} -> {after}")
