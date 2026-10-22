import json
import sys

STAGE2 = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/08__r1/stage2"
BC_LIST = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/08__r1/stage1/bc_final_list.json"
REPORT = STAGE2 + "/repair_report.json"

bcs = {b["Id"]: b for b in json.load(open(BC_LIST, encoding="utf-8"))["breaking_changes"]}
report = json.load(open(REPORT, encoding="utf-8"))
entries = {e["bc_id"]: e for e in report["entries"]}
assert set(entries) == set(bcs), "ledger ids must match the BC list"

hits = {x["changelogId"]: x["hits"] for x in json.load(open(STAGE2 + "/locate-run.json"))["hits_per_pattern"]}

ENV_NOTES = {
    77: "Client does not import psutil or call parallel_map/transpile; psutil==5.9.8 is in the locked environment regardless. Nothing to change.",
    78: "symengine==0.11.0 is in the locked environment (hard requirement satisfied). Nothing to change.",
    79: "numpy==1.26.4 is in the locked environment and satisfies numpy<2. Nothing to change.",
    80: "rustworkx==0.14.2 is in the locked environment (>=0.14). Nothing to change.",
    81: "Client has no bip-mapper/toqm extras and no BIPMapping usage. Nothing to change.",
    82: "Client calls no plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout. Nothing to change.",
    83: "Not a source build: qiskit==1.0.2 installed as a prebuilt distribution in the sandbox (exec seq 2 output). Nothing to change.",
}

for bc_id, entry in entries.items():
    entry["hit_count"] = hits.get(bc_id, 0)
    if bc_id == 46:
        entry["status"] = "repaired"
        entry["changed_files"] = [
            "piqture/data_encoder/image_representations/neqr.py",
            "piqture/gates/two_qubit_unitary.py",
            "tests/data_encoder/image_representations/test_ineqr.py",
            "tests/data_encoder/image_representations/test_neqr.py",
        ]
        entry["evidence"] = [
            "BC 46 Adaptation_method: cnot -> cx, mct -> mcx.",
            "sandbox exec seq 6 (baseline, pre-edit): AttributeError: 'QuantumCircuit' object has no attribute 'cnot' (two_qubit_unitary.py:198) and 'mct' (test_ineqr.py:159).",
            "sandbox exec seq 7: qiskit 1.0.2 has cx(control_qubit, target_qubit, ...) and mcx(control_qubits, target_qubit, ancilla_qubits=None, mode=...); hasattr(QuantumCircuit, 'cnot') and hasattr(QuantumCircuit, 'mct') are both False.",
            "sandbox exec seq 8 (post-repair): no AttributeError for cnot/mct remains; the 26 tests that failed on them now pass.",
            "neqr.py:66 was low confidence (untraced receiver self.circuit). Provenance checked: circuit is a property returning self._circuit (neqr.py:46, 50-52), a QuantumCircuit; the call is confirmed affected.",
            "Argument lists are unchanged: cnot(c, t) -> cx(c, t) and mct(control_qubits=..., target_qubit=...) or mct(list, int) -> mcx with the same arguments.",
        ]
        entry["notes"] = (
            "19 locator hits (1 low-confidence, 18 high-confidence), all in four files. "
            "All 19 are edited, including the 5 cnot calls in two_qubit_unitary.py, the 12 mct calls in test_ineqr.py (incl. the test_circuit call at line 159), "
            "the mct call in test_neqr.py and the mct call in neqr.py. Changed only the method name, no other formatting changes."
        )
    elif bc_id in ENV_NOTES:
        entry["status"] = "environment_checked"
        entry["changed_files"] = []
        entry["evidence"] = ["sandbox exec seq 2 (install) and seq 4 (version probe: qiskit 1.0.2)."]
        entry["notes"] = ENV_NOTES[bc_id]
    else:
        entry["status"] = "not_found"
        entry["changed_files"] = []
        entry["evidence"] = [
            "py_locate.py locate-run.json: complete run, supplemental_required false, hits_per_pattern 0 for every pattern of this BC.",
        ]
        entry["notes"] = "No client code matched this BC's patterns in a complete locator run."

# Environment BCs that the sandbox could not check on their own
# (installed version probe and the runtime import check are logged; no client
# use of the named APIs was found by the locator).

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "failed",
    "commands": [
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider",
            "status": "failed",
            "exec_seq": 8,
        }
    ],
}

json.dump(report, open(REPORT, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
open(REPORT, "a", encoding="utf-8").write("\n")
print("entries:", len(report["entries"]), "statuses:", sorted({e["status"] for e in report["entries"]}))
