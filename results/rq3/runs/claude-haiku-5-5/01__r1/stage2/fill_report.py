import json
import sys

STAGE2 = sys.argv[1]
report_path = f"{STAGE2}/repair_report.json"
report = json.load(open(report_path))
preflight = json.load(open(f"{STAGE2}/preflight.json"))

LOCATE = "py_locate: complete run (complete=true, supplemental_required=false, 4 files scanned); 0 hits for this BC"

ENV_NOTES = {
    70: ("Namespace extension hooks (qiskit.namespace). qoin/ does not extend the qiskit namespace (grep: only `from qiskit import` in qoin/qrng.py); "
         "validation imports qiskit 1.0.2 and qoin.qrng with exit 0 (exec seq 15).", "stage2 version probe seq 12; exec seq 15"),
    74: ("qiskit-terra metapackage. No manifest declares qiskit-terra (requirements.txt, pyproject.toml, setup.py declare qiskit); "
         "/locks/new.txt installs qiskit==1.0.2 and no qiskit-terra.", "env/locks/new.txt; manifests; exec seq 10"),
    75: ("symengine >= 0.11 hard requirement. /locks/new.txt installs symengine==0.11.0, which meets it.", "env/locks/new.txt"),
    76: ("rustworkx >= 0.14.0 requirement. /locks/new.txt installs rustworkx==0.14.2, which meets it.", "env/locks/new.txt"),
    77: ("psutil removed as a qiskit dependency. grep finds no psutil use in the client; the lock still installs psutil==5.9.8, "
         "and validation passes with it present. Clients that relied on transitive psutil are not affected in this client.", "grep client; exec seq 14, 15"),
    78: ("Platform/toolchain support. Validated only on the sandbox image pybd-py:3.11 (Linux, CPython 3.11.17); "
         "32-bit and macOS wheel support are outside what was checked here.", "exec seq 10, 11, 14, 15"),
    79: ("toqm optional extra removed. No manifest or source references toqm or qiskit-terra[toqm].", "grep client manifests"),
}

for e in report["entries"]:
    bc = e["bc_id"]
    if bc == 12:
        e["status"] = "repaired"
        e["changed_files"] = ["qoin/qrng.py", "requirements.txt"]
        e["evidence"] = [
            "py_locate: qoin/qrng.py:24 import (qiskit.execute, high); qoin/qrng.py:72 call (qiskit.execute.result.get_counts, high)",
            "Before edits: exec seq 6 (notebook) and seq 7 (import) failed with ImportError: cannot import name 'execute' from 'qiskit'",
            "Adaptation (bc_final_list BC 12): execute -> transpile + backend.run; API confirmed on qiskit 1.0.2 in sandbox (exec seq 8: transpile + AerSimulator().run(..., shots=1).result().get_counts() returns counts)",
            "After edits: exec seq 14 (notebook) and seq 15 (import) passed",
        ]
        e["notes"] = (
            "qoin/qrng.py: import changed to `from qiskit import (QuantumCircuit, transpile)`; in randint, "
            "`execute(circuit, self._backend, shots=1)` replaced by `new_circuit = transpile(circuit, self._backend)` followed by "
            "`self._backend.run(new_circuit, shots=1)`. shots=1 and the .result().get_counts() chain preserved; formatting kept. "
            "requirements.txt: `qiskit == 0.45.2` -> `qiskit == 1.0.2` (policy update). pyproject.toml and setup.py declare unpinned qiskit, which already admits 1.0.2; left unchanged. "
            "No lockfile in the client; none regenerated. Hit at line 24 is the import; hit at line 72 is the call that executes the circuit."
        )
    elif bc in ENV_NOTES:
        note, ev = ENV_NOTES[bc]
        e["status"] = "environment_checked"
        e["evidence"] = [ev]
        e["notes"] = note
    else:
        e["status"] = "not_found"
        e["evidence"] = [LOCATE]
        e["notes"] = "No hit in the complete locator run; no client source or notebook reference to this BC's names."

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": preflight["validation_commands"][0] if "validation_commands" in preflight else None, "status": "passed", "exec_seq": 14},
        {"command": preflight["validation_commands"][1] if "validation_commands" in preflight else None, "status": "passed", "exec_seq": 15},
    ],
}
json.dump(report, open(report_path, "w"), indent=2)
print("updated", report_path)
