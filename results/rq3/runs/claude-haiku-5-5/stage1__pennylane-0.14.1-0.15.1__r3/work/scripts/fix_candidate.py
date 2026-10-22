"""Apply line-reference and reference-text corrections to bc_candidate_list.json."""
import json
import sys

path = sys.argv[1]
data = json.load(open(path, encoding="utf-8"))
fixes = {
    7: [("commit 9cd0d0c (ab1372566 'Add API documentation page for transforms (#1186)' for the transforms package); CHANGELOG .github/CHANGELOG.md @v0.15.0 (old core removed)",
         "CHANGELOG .github/CHANGELOG.md @v0.15.0 (old core removed)")],
    13: [("pennylane/_qubit_device.py:492-493 @v0.14.1", "pennylane/_qubit_device.py:492-494 @v0.14.1 (circuit_hash property)")],
    14: [("pennylane/_grad.py:96-101 @v0.14.1", "pennylane/_grad.py:82-88 @v0.14.1")],
    15: [("pennylane/ops/qubit.py:1518-1530 @v0.14.1 (class QubitUnitary)", "pennylane/ops/qubit.py:1518 (class QubitUnitary) and :1541 (shape check) @v0.14.1")],
    17: [("pennylane/devices/default_gaussian.py:435 @v0.14.1 and @v0.15.1", "pennylane/devices/default_gaussian.py:435 @v0.14.1 (mu, cov) and @v0.15.1 (cov, mu)")],
    20: [("pennylane/circuit_graph.py (CircuitGraph.__init__) @v0.14.1", "pennylane/circuit_graph.py:149 (CircuitGraph.__init__) @v0.14.1")],
}
hits = {}
for bc in data["breaking_changes"]:
    for old, new in fixes.get(bc["Id"], []):
        n = 0
        bc["Reference"] = [new if r == old else r for r in bc["Reference"]]
        if bc["Reference"] != [r for r in bc["Reference"]]:
            pass
        for k in ("BC_description", "Adaptation_method", "RequireInfo"):
            if old in bc.get(k, ""):
                bc[k] = bc[k].replace(old, new)
                n += 1
        hits[(bc["Id"], old[:40])] = "ok" if any(new == r for r in bc["Reference"]) or n else "not found"
json.dump(data, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
open(path, "a", encoding="utf-8").write("\n")
print(json.dumps({str(k): v for k, v in hits.items()}, indent=1))
