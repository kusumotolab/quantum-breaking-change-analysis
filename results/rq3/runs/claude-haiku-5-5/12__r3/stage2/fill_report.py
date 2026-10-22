import json
import sys

STATE = sys.argv[1]
bcs = {str(b["Id"]): b for b in json.load(open(f"{STATE}/../stage1/bc_final_list.json"))["breaking_changes"]}
report = json.load(open(f"{STATE}/repair_report.json"))
hits = json.load(open(f"{STATE}/locate-run.json"))["hits_per_bc"]
LOC = "locate-run.json complete=true, unparsed_files=[], star_import_files=[]"
VAL_EVIDENCE = "sandbox exec_seq 17 (import purplecaffeine.core) and 18 (pytest: 11 passed), both after the edits"
PRE = "pre-edit validation exec_seq 7 and 8 failed: ImportError cannot import name '__qiskit_version__' from 'qiskit'"

NOTES = {
    "7": (
        "Repaired. qiskit 1.0.2 has only `__version__` (a string); the old `__qiskit_version__` was a dict of "
        "package->version, and the loop in Trial.__exit__ depended on that shape. Replaced the loop with "
        "`self.add_version(\"qiskit\", __version__)`, which follows the BC's adaptation. Consequence: the trial now "
        "records only the qiskit metapackage version; per-component versions (e.g. qiskit-terra) are no longer recorded. "
        "test_trial.py imported the removed symbol and asserted the old dict; its expectation is now the strict equality "
        "`[[\"qiskit\", __version__]]` (not loosened). Upstream release note could not be re-read: GitHub access is refused in Stage 2."
    ),
    "10": (
        "Repaired (notebook only). The two `qiskit.algorithms` import lines in cell 1 now import from `qiskit_algorithms`, "
        "per the BC's adaptation. `qiskit.algorithms` is confirmed absent in the sandbox (exec_seq 19). The notebook was not "
        "executed: `qiskit-algorithms` is not in /tools/wheelhouse and not installed. OPEN: `qiskit-algorithms` is not declared "
        "in any manifest because no version could be verified offline. The string labels \"qiskit.algorithms.optimizers.COBYLA\" "
        "(cells 8 and 13, recorded as trial parameters) were left unchanged."
    ),
}

ENV_NOTES = {
    "93": "environment_checked. Sandbox runs Python 3.11.17 (exec_seq 19), which satisfies qiskit 1.0.2's >=3.8. Not edited: client setup.py still declares python_requires>=3.7 and a 3.7 classifier, which 1.0.2 does not support. Flagged for the owner.",
    "94": "environment_checked. symengine 0.11.0 is installed as a hard requirement (exec_seq 19). No client change needed.",
    "95": "environment_checked. rustworkx 0.14.2 is installed, satisfying >=0.14.0 (exec_seq 19). No client change needed.",
    "96": "environment_checked. numpy 1.26.4 is installed, satisfying <2 (exec_seq 19). The client does not pin numpy. No change.",
    "97": "environment_checked. psutil is not installed (exec_seq 19); qiskit 1.0.2 does not need it. The client does not import psutil (no locator hits). No change.",
    "98": "environment_checked. The logged installs used the wheelhouse and performed no source build of qiskit (sandbox install output, exec_seq 2 and 12). Not applicable to this client.",
    "99": "environment_checked. The client has no locator hits for plot_gate_map, plot_coupling_map, plot_error_map or plot_circuit_layout (hits_per_bc 0). No change.",
    "100": "environment_checked. Client requirements.txt declares qiskit>=0.43.0 with no extras; toqm and bip-mapper extras are not used. No change.",
    "101": "environment_checked. The 32-bit Tier-3 change applies only to Python below 3.10; the sandbox runs Python 3.11. Not applicable.",
}

for entry in report["entries"]:
    key = str(entry["bc_id"])
    bc = bcs[key]
    if key == "7":
        entry["status"] = "repaired"
        entry["changed_files"] = ["client/purplecaffeine/core.py", "client/tests/test_trial.py"]
        entry["evidence"] = [PRE, VAL_EVIDENCE, LOC]
        entry["notes"] = NOTES["7"]
    elif key == "10":
        entry["status"] = "repaired"
        entry["changed_files"] = ["docs/guides/03_tracking_qubo.ipynb"]
        entry["evidence"] = ["sandbox exec_seq 19: qiskit.algorithms not present in qiskit 1.0.2", LOC]
        entry["notes"] = NOTES["10"]
    elif key in ENV_NOTES:
        entry["status"] = "environment_checked"
        entry["evidence"] = ["sandbox exec_seq 19 (environment probe)", "sandbox version probe qiskit 1.0.2 (sandbox.py version)"]
        entry["notes"] = ENV_NOTES[key]
    elif bc["Changed_object"]["type"] == "config":
        raise SystemExit(f"config BC {key} needs a scan; none expected")
    else:
        assert hits.get(key, 0) == 0, key
        entry["status"] = "not_found"
        entry["evidence"] = [LOC + f"; hits_per_bc[{key}]=0"]
        entry["notes"] = (
            f"not_found: no client location for {bc['Changed_object']['type']} "
            f"{bc['Changed_object']['targets'][0]['fqn']}."
        )

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": 'cd /w/client && python -c "import purplecaffeine.core"', "status": "passed", "exec_seq": 17},
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= client/tests/helpers/test_conf.py client/tests/test_trial.py client/tests/test_widget.py client/tests/utils/test_json.py", "status": "passed", "exec_seq": 18},
    ],
}
json.dump(report, open(f"{STATE}/repair_report.json", "w"), indent=2)
from collections import Counter
print(Counter(e["status"] for e in report["entries"]))
