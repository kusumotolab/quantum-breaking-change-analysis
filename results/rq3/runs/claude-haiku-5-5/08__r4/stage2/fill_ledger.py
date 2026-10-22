import json
import sys

REPORT = sys.argv[1]
r = json.load(open(REPORT))

LOCATE = "stage2/locate-run.json"
bcs = json.load(open("stage1/bc_final_list.json"))["breaking_changes"]
ENV_IDS = {74, 75, 76, 77, 78}
REPAIRED_FILES = [
    "piqture/data_encoder/image_representations/neqr.py",
    "piqture/gates/two_qubit_unitary.py",
    "tests/data_encoder/image_representations/test_ineqr.py",
    "tests/data_encoder/image_representations/test_neqr.py",
]

ENV_NOTES = {
    74: "Client declares qiskit only (requirements.txt), no qiskit-terra or qiskit-terra[...] anywhere; requirements.txt updated to qiskit==1.0.2 under policy update.",
    75: "Client declares no rustworkx, symengine or numpy pin (only qiskit*, torch, matplotlib, etc.); installed numpy 1.26.4 is inside numpy<2. No declaration change needed.",
    76: "No qiskit-terra[toqm] extra, no psutil use and no parallel_map usage in the client. Environment installed from wheels; no source build.",
    77: "No plot_gate_map / plot_coupling_map / plot_error_map / plot_circuit_layout use in the client; graphviz not needed.",
    78: "No stage plugin named 'default' in the client (grep of *.py for 'default' plugin names found none).",
}

for e in r["entries"]:
    bid = e["bc_id"]
    if bid == 30:
        e["status"] = "repaired"
        e["changed_files"] = REPAIRED_FILES
        e["evidence"] = [
            "stage2/locate-run.json (complete run, 19 hits, pattern_id 30)",
            "release note 1.0/remove-extensions and 0.45/deprecate-duplicates (BC 30 description)",
            "qiskit 1.0.2 in sandbox: QuantumCircuit.cx, ccx, cswap, mcx, id present; cnot, mct, toffoli, fredkin, i absent",
            "qiskit 1.0.2 in sandbox: mcx(control_qubits, target_qubit, ancilla_qubits=None, mode='noancilla') matches the removed mct keyword use",
            "stage2/validation_run1.txt: 20 AttributeError 'cnot' and 6 AttributeError 'mct' before repair (diag_tb.txt)",
        ]
        e["notes"] = (
            "cnot -> cx (5 sites in two_qubit_unitary.py, all receivers traced to QuantumCircuit(2)); "
            "mct -> mcx (1 site in neqr.py via self.circuit, a QuantumCircuit property; 12 sites in test_ineqr.py; 1 in test_neqr.py). "
            "Arguments unchanged. Test files were edited only for the rename: no assertion, test or fixture was weakened. "
            "The 19 hits were all rewritten; grep found no toffoli/fredkin/i uses."
        )
    elif bid in ENV_IDS:
        e["status"] = "environment_checked"
        e["notes"] = ENV_NOTES[bid]
    else:
        e["status"] = "not_found"
        e["notes"] = (
            f"Complete locator run ({LOCATE}) with zero hits for pattern_id {bid}; "
            "no use of the named API or import in the client. No edit."
        )
        e["evidence"] = [LOCATE]

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "failed",
    "commands": [
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider",
            "status": "failed",
            "exec_seq": 17,
        }
    ],
}

with open(REPORT, "w") as f:
    json.dump(r, f, indent=2)
    f.write("\n")

from collections import Counter

print(Counter(e["status"] for e in r["entries"]))
