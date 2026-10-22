"""Precision pass: locator.json -> locator2.json (same array, only `pattern` strings edited).

A member's `?` (match on an untraced receiver) is removed when the member name is
generic: it would match unrelated objects across any client (list.append, str.replace,
numpy diagonal, executor.submit, attribute `metadata`, ...). It is kept for
library-specific names and for DAG / QuantumCircuit members, whose objects are often
passed around without annotations, so the resolver loses their provenance.
"""
import json
import re

WORK = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-0.46.0-1.0.0__r5/work/"
GENERIC = {
    "append", "replace", "run", "passes", "qasm", "i", "index", "register", "draw", "submit",
    "label", "duration", "unit", "condition", "metadata", "header", "num_ancilla_qubits",
    "diagonal", "hamiltonian", "snapshot", "iso", "uc",
}

src = json.load(open(WORK + "locator.json"))
out, removed, kept = [], [], []
for entry in src:
    pat = entry["pattern"]
    m = re.match(r"(\S+) (\S+?)(\?)?( .*)?$", pat)
    kind, target, q, rest = m.group(1), m.group(2), m.group(3), m.group(4) or ""
    if q and "#" in target and target.split("#", 1)[1] in GENERIC:
        pat = f"{kind} {target}{rest}"
        removed.append(f"{entry['changelogId']}: {target}")
    elif q:
        kept.append(f"{entry['changelogId']}: {target}")
    new = dict(entry)
    new["pattern"] = pat
    out.append(new)

assert len(out) == len(src)
assert all(a["changelogId"] == b["changelogId"] for a, b in zip(src, out))
json.dump(out, open(WORK + "locator2.json", "w"), indent=2)
open(WORK + "locator2.json", "a").write("\n")
print(f"{len(out)} patterns; removed '?' on {len(removed)}, kept '?' on {len(kept)}")
print("kept (member targets, receiver may be untraced):", sorted({k.split(': ')[1] for k in kept}))
