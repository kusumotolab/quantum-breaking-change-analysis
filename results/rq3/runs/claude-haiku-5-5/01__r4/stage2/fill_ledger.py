import json
import sys

LEDGER = sys.argv[1]
BC_LIST = sys.argv[2]

report = json.load(open(LEDGER))
bcs = {b["Id"]: b for b in json.load(open(BC_LIST))["breaking_changes"]}

ENV_NOTES = {
    67: "qiskit-terra is not declared by the client (requirements.txt, pyproject.toml, setup.py name only qiskit / qiskit_aer) and is not in the new lock (/locks/new.txt) installed at exec_seq 2. Nothing to change.",
    68: "Minimum-version change: symengine is required; the new lock installs symengine==0.11.0 (exec_seq 2), which meets the >=0.11 minimum named in the BC. Client has no direct dependency on these minimums.",
    69: "Platform/toolchain change: only the linux container (Python 3.11.17) was checked (exec_seq 4/8, 2). macOS, Windows and i686 support were not checked here; the client has no platform-specific code.",
    70: "psutil is no longer required by qiskit; the lock still installs psutil==5.9.8 (exec_seq 2), which is harmless. The client does not import psutil or call parallel_map.",
    71: "qiskit-terra[toqm] extra: client does not request it (plain qiskit in all three declarations). Nothing to change.",
    72: "Namespace-package extension support removed: the client ships only the qoin package and does not extend the qiskit or qiskit.providers namespaces.",
    73: "Qubit/clbit limits: the client builds circuits of ceil(log2(delta)) qubits (qoin/qrng.py randint), far below the limits. Not affected.",
    74: "Barrier-before-measurement change in transpiled output: randint reads only the measurement counts from the run, so the barrier change does not alter the result. Validated by exec_seq 10 (notebook calls randint) and exec_seq 11.",
}

ENV_EVIDENCE = [
    "exec_seq 2: uv pip install -r /locks/new.txt (qiskit==1.0.2, qiskit-aer==0.13.3, symengine==0.11.0, no qiskit-terra)",
    "exec_seq 9: sandbox.py version qiskit 1.0.2 on Python 3.11.17",
]

for entry in report["entries"]:
    bc_id = entry["bc_id"]
    bc = bcs[bc_id]
    if bc_id == 0:
        entry["status"] = "repaired"
        entry["hit_count"] = 2
        entry["changed_files"] = ["qoin/qrng.py"]
        entry["evidence"] = [
            "stage2/locations.json: qoin/qrng.py:24 (import qiskit.execute) and qoin/qrng.py:72-74 (call execute(...)), confidence high",
            "exec_seq 7 (before repair): ImportError: cannot import name 'execute' from 'qiskit' at qoin/qrng.py:24",
            "exec_seq 10 (after repair): notebook validation exit 0",
            "exec_seq 11 (after repair): cd /w && python -c \"import qoin.qrng\" exit 0",
            "BC Reference: " + "; ".join(bc["Reference"]),
        ]
        entry["notes"] = (
            "Adaptation from the Stage-1 BC list: execute(circuit, self._backend, shots=1) became "
            "self._backend.run(transpile(circuit, self._backend), shots=1), and the import changed from "
            "execute to transpile. transpile is explicit because 0.45's execute() transpiled internally. "
            "Formatting kept: continuation lines aligned to the new call. Not re-verified against the "
            "library clone (no library_repo in Stage-2 inputs); the adaptation is the one recorded in "
            "bc_final_list.json. The qiskit==0.45.2 pin in requirements.txt was moved to 1.0.2 under the "
            "update policy (a dependency change, not part of this BC's repair)."
        )
    elif bc_id in ENV_NOTES:
        entry["status"] = "environment_checked"
        entry["hit_count"] = 0
        entry["changed_files"] = []
        entry["evidence"] = list(ENV_EVIDENCE)
        entry["notes"] = ENV_NOTES[bc_id]
    else:
        entry["status"] = "not_found"
        entry["hit_count"] = 0
        entry["changed_files"] = []
        entry["evidence"] = ["stage2/locate-run.json: complete run, 0 hits for this BC's patterns"]
        entry["notes"] = (
            "No client reference to the BC's objects in the complete AST locator run (4 files scanned, "
            "0 unparsed); the only qiskit names used by the client are QuantumCircuit, execute, transpile "
            "and AerSimulator (qiskit_aer). QuantumCircuit.h/measure, used in randint, are not among this BC's targets."
        )

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {
            "command": "cd /w/notebooks && python /tools/nb2py.py /w/notebooks/package_demo.ipynb /tmp/nb.py && python /tmp/nb.py",
            "status": "passed",
            "exec_seq": 10,
        },
        {
            "command": "cd /w && python -c \"import qoin.qrng\"",
            "status": "passed",
            "exec_seq": 11,
        },
    ],
}

json.dump(report, open(LEDGER, "w"), indent=2)
print("entries:", len(report["entries"]))
