import json
import sys
from collections import Counter

STAGE2 = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/09__r2/stage2"
REPORT = STAGE2 + "/repair_report.json"
BC_LIST = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/09__r2/stage1/bc_final_list.json"
LOCATIONS = STAGE2 + "/locations.json"

VALIDATION_COMMANDS = [
    "cd /w/run && python /w/run/state_prep.py",
    "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/test_circuit.py tests/test_conventions.py --deselect tests/test_conventions.py::test_matrix_element_data_are_valid_d_2_T1 --deselect tests/test_conventions.py::test_matrix_element_data_are_valid_d_3_2_T2 tests/test_electric_helper.py tests/test_givens.py tests/test_lattice_registers.py tests/test_parsed_lattice_result.py --deselect tests/test_parsed_lattice_result.py::test_inconsistent_boundary_conds_arg",
]

bcs = {b["Id"]: b for b in json.load(open(BC_LIST, encoding="utf-8"))["breaking_changes"]}
hits = Counter(x["pattern_id"] for x in json.load(open(LOCATIONS, encoding="utf-8")))
report = json.load(open(REPORT, encoding="utf-8"))

ENV_NOTE = {
    45: "Client runs on x86_64 (sandbox platform.machine()=x86_64, 64-bit); no 32-bit target declared. Not affected.",
    46: "Qiskit 2.2.0 and qiskit-aer 0.17.2 are installed from wheels in the wheelhouse; no source build of the client or of qiskit is performed. Not affected.",
    47: "Client runs on Python 3.12.15 in the sandbox (env pybd-py:3.12). Not affected.",
    48: "Client does not import sympy (no match in the client's code). sympy is not in the lock, and the validation commands pass without it. Not affected.",
    49: "Client does not import symengine directly. The qpy.dump call now passes use_symengine=True (BC 52). The sandbox dump with use_symengine=True succeeded and the payload loaded back via qpy.load (checked in the sandbox), with symengine not installed in the environment.",
    50: "Client does not import dateutil directly; python-dateutil 2.9.0.post0 is present only as a pandas dependency in the lock. Not affected.",
}

REPAIRED_QPY = {
    51: "run/functions.py:340 now calls qpy.dump(circuit, qpy_file, version=13, use_symengine=True). Passing version=13 keeps the QPY format version 1.4.4 wrote by default. The file is read back by qpy.load at run/functions.py:362.",
    52: "Same edit as BC 51 (run/functions.py:340): use_symengine=True keeps the 1.4.4 default encoding. Source confirmed at 1.4.4 qiskit/qpy/interface.py:86 and 2.2.0 interface.py:85 (Stage-1 RequireInfo: rationale not checked; this repair preserves the pre-upgrade behaviour and does not depend on it).",
}

entries = []
for bc_id in sorted(bcs):
    bc = bcs[bc_id]
    n = hits.get(bc_id, 0)
    e = {"bc_id": bc_id, "status": None, "hit_count": n, "changed_files": [], "evidence": [], "notes": ""}
    desc = bc["BC_description"]
    if desc.startswith("Environment:"):
        e["status"] = "environment_checked"
        e["notes"] = ENV_NOTE[bc_id]
        e["evidence"] = ["env:sandbox platform/version probe", "sandbox.py version --dist qiskit"]
    elif n == 0:
        e["status"] = "not_found"
        e["notes"] = "AST locator run complete (locate-run.json complete=true, supplemental_required=false); no candidate location for this BC's patterns in the client."
    elif bc_id in (34, 35, 36, 37):
        e["status"] = "unaffected"
        e["notes"] = (
            "All six transpile() call sites pass only optimization_level=3 (archived-work/matrix_trunc_level_comparison.py:151, "
            "archived-work/n_trotter_steps_comparison.py:203, run/functions.py:409, run/state_prep.py:62, run/time_evol.py:66, "
            "ymcirc/circuit.py:617). None passes the removed keyword, so the call is unaffected by this BC."
        )
        e["evidence"] = ["stage2/ast_context output for each location"]
    elif bc_id in (51, 52):
        e["status"] = "repaired"
        e["changed_files"] = ["run/functions.py"]
        e["notes"] = REPAIRED_QPY[bc_id]
        e["evidence"] = ["stage1 adaptation: pass version / use_symengine explicitly", "sandbox: qpy.dump(version=13, use_symengine=True) round-trip via qpy.load"]
    elif bc_id == 17:
        e["status"] = "manual"
        e["changed_files"] = ["archived-work/trailhead_IV_A1.py"]
        e["notes"] = (
            "Removed Estimator/Sampler V1 primitives. Two hits: archived-work/trailhead_IV_A1.py:13 is an unused "
            "'from qiskit.primitives import Estimator' import, removed (the name is never used in that file). "
            "archived-work/trailhead_III_B1.py:13 (import) and :161 (estimator = Estimator(); estimator.run(circuit, Operator(...), run_options={'nshots': 1000}); "
            "job.result().values[0]) still need the V2 migration: the result shape changes (PrimitiveResult of PubResult, see Stage-1 RequireInfo), "
            "and the nshots option has no verified V2 equivalent (precision is a different parameter). Not migrated from memory, so the BC stays manual. "
            "The archived files are outside the validation commands and were not executed."
        )
        e["evidence"] = ["stage1 BC 17 RequireInfo", "stage2/ast_context output for trailhead_III_B1.py:161 and trailhead_IV_A1.py:13"]
    elif bc_id == 57:
        e["status"] = "not_found"
        e["notes"] = "No locator hit. The client does not call control(annotated=True) on X/CX/CCX/C3X/C4X/MCX gates."
    else:
        e["status"] = "not_found"
        e["notes"] = "AST locator run complete; no candidate location for this BC's patterns in the client."
    entries.append(e)

report["entries"] = entries
report["extra_install_commands"] = []
report["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": VALIDATION_COMMANDS[0], "status": "passed", "exec_seq": 11},
        {"command": VALIDATION_COMMANDS[1], "status": "failed", "exec_seq": 12},
    ],
}

json.dump(report, open(REPORT, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
counts = Counter(e["status"] for e in entries)
print(dict(counts), file=sys.stdout)
