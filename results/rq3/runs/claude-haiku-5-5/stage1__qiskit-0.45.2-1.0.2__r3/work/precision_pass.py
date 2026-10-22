"""Precision pass over locator.json -> locator2.json (Stage 1 `?` refinement).

Scratch script in work_dir. Keeps the array identical and edits only `pattern` strings: a `?`
(untraced receiver) is removed when the member name is generic (it would match unrelated objects
everywhere). Every decision is logged to precision_log.json so the review can be checked.
Run: python -I precision_pass.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# Generic member names: `?` would match `.name` on any object in a client.
GENERIC = {
    "append", "replace", "passes", "run", "draw", "metadata", "label", "duration", "unit", "condition",
    "register", "index", "submit", "diagonal", "i", "squ", "uc", "iso", "x", "cx", "u1", "u2", "u3",
    "header", "snapshot", "num_ancilla_qubits", "wait_for_final_state", "build", "call",
}

PAT = re.compile(r"^(?P<kind>\w+) (?P<target>\S+?)(?P<q>\?)?(?P<rest>( .*)?)$")


def main():
    with open(os.path.join(HERE, "locator.json"), encoding="utf-8") as fh:
        patterns = json.load(fh)
    log = []
    out = []
    for entry in patterns:
        pat = entry["pattern"]
        m = PAT.match(pat)
        new = pat
        if m and m.group("q"):
            member = m.group("target").split("#")[-1]
            if member in GENERIC:
                new = f"{m.group('kind')} {m.group('target')}{m.group('rest')}"
                log.append({"changelogId": entry["changelogId"], "from": pat, "to": new,
                            "reason": f"generic member name '{member}'"})
            else:
                log.append({"changelogId": entry["changelogId"], "from": pat, "to": pat,
                            "reason": f"specific member name '{member}': receivers often untraced"})
        out.append({"pattern": new, "changelogId": entry["changelogId"]})
    with open(os.path.join(HERE, "locator2.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")
    with open(os.path.join(HERE, "precision_log.json"), "w", encoding="utf-8") as fh:
        json.dump(log, fh, indent=2)
        fh.write("\n")
    print(f"{len(out)} patterns; {len(log)} `?` decisions logged")


if __name__ == "__main__":
    main()
