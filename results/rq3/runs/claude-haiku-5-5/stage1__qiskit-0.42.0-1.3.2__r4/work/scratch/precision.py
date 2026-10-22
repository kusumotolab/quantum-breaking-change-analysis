"""Precision pass: decide per member pattern whether the '?' (untraced receiver) is kept.

Reads work/locator.json, writes work/locatorN.json (same array, only `pattern` strings edited)
and work/precision_review.txt (one line per decision). Run with: python -I precision.py
"""
import json
import os
import re

WORK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Specific to the library: no other object in a client is likely to carry these names, and
# circuits / instructions / registers / schedules are commonly passed without annotations.
KEEP = {
    "cnot", "toffoli", "fredkin", "mct",                      # QuantumCircuit duplicates
    "snapshot", "squ", "hamiltonian", "isometry", "iso",      # extension-attached methods
    "ucrx", "ucry", "ucrz",
    "bind_parameters", "qasm", "extension_lib",
    "num_ancilla_qubits", "subgraph",
    "scoped_parameters", "search_parameters",
}
# Generic names (or names numpy / pandas / Python objects share): '?' would match unrelated
# receivers everywhere in a client. Constructors ('__init__') never carry '?'.
DROP = {
    "i", "uc", "diagonal", "header", "register", "index", "name_format", "condition",
    "label", "duration", "unit", "metadata", "draw", "append", "replace",
}

PATTERN = re.compile(r"^(?P<kind>\w+) (?P<target>[^ ]+?)(?P<q>\?)?(?P<rest>( .*)?)$")


def decide(pattern):
    m = PATTERN.match(pattern)
    if not m or "#" not in m.group("target"):
        return pattern, None
    member = m.group("target").split("#", 1)[1]
    if m.group("q") is None:
        return pattern, "no '?' in locator.json"
    if member in KEEP:
        return pattern, "keep '?'"
    if member in DROP:
        return f"{m.group('kind')} {m.group('target')}{m.group('rest')}", "drop '?' (generic name)"
    return pattern, "keep '?' (not in review sets)"


def main():
    with open(os.path.join(WORK_DIR, "locator.json"), encoding="utf-8") as fh:
        patterns = json.load(fh)
    out, log = [], []
    for entry in patterns:
        new, why = decide(entry["pattern"])
        out.append({"pattern": new, "changelogId": entry["changelogId"]})
        if why:
            log.append(f"{entry['changelogId']:>3}  {entry['pattern']:<80} -> {new:<80} {why}")
    with open(os.path.join(WORK_DIR, "locatorN.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    with open(os.path.join(WORK_DIR, "precision_review.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(log) + "\n")
    kept = sum(1 for l in log if "keep" in l)
    dropped = sum(1 for l in log if "drop" in l)
    print(f"{len(out)} patterns; '?' reviewed on {len(log)}: kept {kept}, dropped {dropped}")


if __name__ == "__main__":
    main()
