"""Fill the Stage-2 repair ledger with the dispositions decided in this run."""
import json
import sys

LEDGER = sys.argv[1]
PREFLIGHT = sys.argv[2]

report = json.load(open(LEDGER))
preflight = json.load(open(PREFLIGHT))
locate = json.load(open(sys.argv[3]))
hits = {int(k): v for k, v in locate["hits_per_bc"].items()}

NOT_FOUND_NOTE = ("No locator hit in a complete AST run (locate-run.json, complete: true); "
                  "no supplemental scan was required.")

decided = {
    5: dict(
        status="manual",
        changed_files=[],
        evidence=[
            "locations.json: archived-work/trailhead_III_B1.py:13 (import), :161 (call); "
            "archived-work/trailhead_IV_A1.py:13 (import)",
            "BC 5 Adaptation_method gives no Before->After; RequireInfoFlag is true",
        ],
        notes=("Not repaired. The V2 run() takes PUBs and returns PrimitiveResult, so each call site "
               "needs its own rewrite, and the handoff does not specify it. The migration guide is not "
               "in the handoff, and GitHub access is refused in Stage 2. The affected files are under "
               "archived-work/, which no validation command runs. Decision needed: rewrite these scripts "
               "to StatevectorEstimator / BackendEstimatorV2, or leave them as archived."),
    ),
    47: dict(
        status="repaired",
        changed_files=["run/functions.py"],
        evidence=[
            "BC 47: the 1.4.4 default was QPY 13 (qiskit/qpy/common.py:28); 2.2.0 default is 16",
            "qiskit 2.2.0 qpy.dump signature: version: int = 16",
            "sandbox probe (seq 11): qpy.dump(version=13) writes header version 13 and loads back "
            "with the same op counts",
        ],
        notes=("run/functions.py:340 now passes version=13, which keeps the 1.4.4 default so the files "
               "stay readable by Qiskit 1.x. This line runs only when save_circuit_to_qpy is true; "
               "run/state_prep.py sets it false, so no validation command exercises it."),
    ),
    48: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "qiskit 2.2.0 qpy/interface.py:135-137: use_symengine is 'no longer used by QPY versions "
            "supported by this function' and has no impact on the payload except an unused header field",
        ],
        notes="The call writes QPY 13 or 16 only, so the changed default has no effect here.",
    ),
    49: dict(
        status="unaffected",
        changed_files=[],
        evidence=["BC 49: minimum writable QPY version is 13 in 2.x"],
        notes=("The call relies on the default (16 before the BC 47 repair, 13 after), and both are "
               "at least 13. No call passes a version below 13."),
    ),
    52: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "sandbox probe (seq 11): transpile(qc, optimization_level=3) with no backend or coupling "
            "map leaves circuit.layout None",
            "same probe: draw(idle_wires=None) and draw(idle_wires='auto') give identical output for that circuit",
            "both save_circuit callers (run/state_prep.py:68, run/time_evol.py:73) transpile without a "
            "backend or coupling map before saving",
        ],
        notes=("BC 52 hides idle wires only for circuits with a layout, and the drawn circuits have none. "
               "Not edited. A circuit that is later transpiled to a backend would be affected."),
    ),
}
for bc in (59, 60, 61, 62, 63):
    decided[bc] = dict(
        status="environment_checked",
        changed_files=[],
        evidence=["sandbox env-arch (seq 18): x86_64, Linux, Python 3.12.15"],
        notes="",
    )
decided[59]["notes"] = ("Platform is x86_64 Linux, so the i686 and 32-bit Windows removal does not apply.")
decided[60]["notes"] = ("sympy is not in the environment and no client file imports it (name grep over *.py).")
decided[61]["notes"] = ("symengine is not in the environment and no client file imports it. The QPY 13 "
                        "writes do not use it.")
decided[62]["notes"] = ("python-dateutil is installed only as a dependency of pandas and matplotlib; "
                        "no client file imports dateutil directly.")
decided[63]["notes"] = ("tweedledum is not in the environment and no client file uses classical_function "
                        "or PhaseOracle.")

for entry in report["entries"]:
    bc = entry["bc_id"]
    if bc in decided:
        d = decided[bc]
    else:
        d = dict(status="not_found", changed_files=[], evidence=[NOT_FOUND_NOTE], notes="")
    entry["status"] = d["status"]
    entry["hit_count"] = hits.get(bc, 0)
    entry["changed_files"] = d["changed_files"]
    entry["evidence"] = d["evidence"]
    entry["notes"] = d["notes"]

commands = preflight["validation_commands"]
report["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": commands[0], "status": "passed", "exec_seq": 16},
        {"command": commands[1], "status": "failed", "exec_seq": 17},
    ],
}
report["extra_install_commands"] = []

json.dump(report, open(LEDGER, "w"), indent=2)
from collections import Counter
print(Counter(e["status"] for e in report["entries"]))
