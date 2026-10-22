# Precision pass: write locatorN.json from locator.json. Only `pattern` strings change.
# A `?` is removed when the member name is generic (it would match unrelated objects everywhere);
# specific member names keep it, because their receivers are often passed around untraced.
import json, sys
src, dst = sys.argv[1], sys.argv[2]
GENERIC_REMOVE = {
    "i": "single letter, a common attribute name",
    "metadata": "common attribute name on many objects",
    "header": "common attribute name (also HTTP headers)",
    "snapshot": "common word for any saved state",
    "diagonal": "common word for matrices and images",
    "iso": "short abbreviation that appears in locales and other APIs",
    "register": "common attribute name (also on Bit subclasses in other libraries)",
    "index": "very common attribute name",
    "passes": "generic container attribute",
    "append": "list-like method name",
    "replace": "common method name on str and other types",
    "submit": "common method name (executors, futures)",
}
KEEP_QUESTION = {  # specific names, receivers commonly untraced: keep the '?'
    "uc": "QuantumCircuit-specific abbreviation, but only one library method uses it",
    "cnot": "library-specific gate name", "toffoli": "library-specific gate name",
    "fredkin": "library-specific gate name", "mct": "library-specific gate name",
    "bind_parameters": "library-specific method", "qasm": "library-specific OpenQASM method",
    "hamiltonian": "quantum-specific method name", "ucrx": "library-specific", "ucry": "library-specific",
    "ucrz": "library-specific", "squ": "library-specific", "extension_lib": "library-specific attribute",
    "name_format": "library-specific attribute", "passes_": "",
    "scoped_parameters": "pulse-specific", "search_parameters": "pulse-specific",
    "subgraph": "coupling-map-specific", "apply_operation_back": "DAG-specific",
    "apply_operation_front": "DAG-specific", "aquire_alignment": "misspelled library-specific name",
    "num_ancilla_qubits": "library-specific property",
}
pats = json.load(open(src))
changed, kept = [], []
for p in pats:
    text = p["pattern"]
    if text.endswith("?") and "#" in text:
        member = text.rsplit("#", 1)[1].rstrip("?")
        if member in GENERIC_REMOVE:
            p = dict(p, pattern=text[:-1])
            changed.append((p["changelogId"], text, p["pattern"]))
        else:
            kept.append((p["changelogId"], text))
    out = p
json.dump([dict(p) for p in pats_out], open(dst, "w"), indent=2) if False else None
new = []
for p, orig in zip(pats, pats):
    text = p["pattern"]
    if text.endswith("?") and "#" in text:
        member = text.rsplit("#", 1)[1].rstrip("?")
        if member in GENERIC_REMOVE:
            text = text[:-1]
    new.append({**p, "pattern": text})
assert len(new) == len(pats) and all(a["changelogId"] == b["changelogId"] for a, b in zip(new, pats))
json.dump(new, open(dst, "w"), indent=2)
print("patterns:", len(new), "| '?' removed:", len(changed), "| '?' kept:", sum(1 for p in new if p["pattern"].endswith("?")))
print("removed for:", sorted({c[1].rsplit('#',1)[1].rstrip('?') for c in changed}))
print("kept for:", sorted({k[1].rsplit('#',1)[1].rstrip('?') for k in kept}))
