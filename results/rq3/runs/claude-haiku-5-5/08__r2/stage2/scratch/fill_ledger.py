import json
import sys
from collections import Counter

report_path, locate_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
report = json.load(open(report_path))
locate = json.load(open(locate_path))
hits = {int(k): v for k, v in locate["hits_per_bc"].items()}

ENV_NOTES = {
    59: "symengine==0.11.0 in /locks/new.txt, satisfies >=0.11. The client does not import symengine. No action.",
    60: "rustworkx==0.14.2 in /locks/new.txt, satisfies >=0.14.0. The client does not import rustworkx. No action.",
    61: "numpy==1.26.4 in /locks/new.txt, satisfies <2. The pin is met. Separately, numpy 1.26 raises ValueError from np.array on ragged input, which fails tests/data_encoder/image_representations/test_ineqr.py::test_number_pixels. That failure is not caused by this BC and is not repaired (see report).",
    62: "The client does not import psutil and psutil is not in its requirements.txt. No action.",
    63: "The client has no bip-mapper or toqm extras and does not reference either. No action.",
    64: "The client has no plot_gate_map, plot_coupling_map, plot_error_map or plot_circuit_layout call (grep over the client). graphviz not needed. No action.",
    65: "Sandbox runs Python 3.11.17 (pybd-py:3.11) on Linux. Host platforms other than this sandbox were not checked.",
}

REPAIR_12 = [
    "piqture/gates/two_qubit_unitary.py",
    "piqture/data_encoder/image_representations/neqr.py",
    "tests/data_encoder/image_representations/test_ineqr.py",
    "tests/data_encoder/image_representations/test_neqr.py",
]

REPAIR_12_EVIDENCE = [
    "stage2/locate-run.json: complete=true, 19 AST hits for BC 12 (18 resolver high; 1 untraced low at neqr.py:66, confirmed by reading self.circuit at neqr.py:46).",
    "Baseline pytest in sandbox (seq=6, before edits, qiskit 1.0.2 installed): 27 failed; AttributeError 'QuantumCircuit' object has no attribute 'cnot' or 'mct' at the sites above.",
    "Installed qiskit 1.0.2 (sandbox): cx, ccx, cswap, mcx, id present; cnot, mct, toffoli, fredkin, i absent. mcx(control_qubits, target_qubit, ancilla_qubits=None, mode='noancilla'); cx(control_qubit, target_qubit, label=None, ctrl_state=None).",
    "Post-repair pytest in sandbox (seq=16): 171 passed, 1 failed. No BC 12 AttributeError remains.",
]

for entry in report["entries"]:
    bc = entry["bc_id"]
    entry["hit_count"] = hits.get(bc, 0)
    if bc == 12:
        entry["status"] = "repaired"
        entry["changed_files"] = list(REPAIR_12)
        entry["evidence"] = list(REPAIR_12_EVIDENCE)
        entry["notes"] = (
            "Adaptation: qc.cnot -> qc.cx (5 sites in two_qubit_unitary.py), qc.mct -> qc.mcx (neqr.py, test_ineqr.py, test_neqr.py). "
            "Arguments unchanged; the BC's Adaptation_method, confirmed against the qiskit 1.0.2 signatures. "
            "The test-file renames are API-only so the suite runs against the new names; no assertion or test was removed or weakened. "
            "The qiskit==0.44.0 -> qiskit==1.0.2 bump in requirements.txt is the dependency policy step, not this BC's edit."
        )
    elif bc in ENV_NOTES:
        entry["status"] = "environment_checked"
        entry["changed_files"] = []
        entry["evidence"] = [
            "env: /locks/new.txt (pins qiskit==1.0.2, numpy==1.26.4, rustworkx==0.14.2, symengine==0.11.0)",
            "stage2/preflight.json: passed",
        ]
        entry["notes"] = ENV_NOTES[bc]
    elif hits.get(bc, 0) == 0:
        entry["status"] = "not_found"
        entry["changed_files"] = []
        entry["evidence"] = [
            "stage2/locate-run.json: complete=true, files_scanned=56, unparsed_files=[], star_import_files=[]; hits_per_bc[%d]=0" % bc
        ]
        entry["notes"] = "No client call site matched this BC's pattern in a complete locator run. No edit."
    else:
        raise SystemExit("unexpected hits for BC %d" % bc)

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider", "status": "failed", "exec_seq": 16}
    ],
}
json.dump(report, open(out_path, "w"), indent=2, ensure_ascii=False)
print("entries:", len(report["entries"]))
print(Counter(e["status"] for e in report["entries"]))
