import json
import sys

path = sys.argv[1]
report = json.load(open(path))

REPAIRED = {9}
ENV_CHECKED = {
    4: "Client does not use external namespace-extension packages (qiskit.Aer / qiskit.providers.aer absent from the client). Installed qiskit 1.0.2 imports in the sandbox.",
    16: "Client never constructs standard gate objects or sets label/condition/duration/unit/ctrl_state on them (grep: no Gate(, Measure, Reset). Gates are added via QuantumCircuit methods only.",
    18: "Clifford is not used anywhere in the client (grep: none). Subscript indexing not present.",
    75: "Client does not call qpy.dump / qpy.dumps / qpy.load (grep: none), so the QPY default version change does not reach the client.",
    76: "Client does not call assign_parameters (grep: none).",
    77: "Environment: lock pins symengine==0.11.0 and rustworkx==0.14.2; qiskit 1.0.2 imports in the sandbox (version probe seq 4/5). Client declares neither package; no client manifest change needed.",
    78: "Client does not import psutil and does not call parallel_map / transpile / PassManager.run (grep: none). Non-breaking runtime default only.",
    79: "Client does not call plot_gate_map, plot_coupling_map, plot_error_map or plot_circuit_layout (grep: none). graphviz not required by the client.",
    80: "Client does not use TwoQubitBasisDecomposer (grep: none).",
}
NOT_FOUND_NOTE = (
    "Complete AST locate run (locate-run.json): 0 hits for this BC. Client imports only "
    "qiskit.circuit (QuantumCircuit, ParameterVector, Parameter); the removed name is not used."
)

REPAIR_NOTE = (
    "Removed QuantumCircuit gate aliases: cnot -> cx, mct -> mcx. "
    "19 locator hits: 5 cnot (two_qubit_unitary.py, resolver/high), 14 mct (tests/test_ineqr.py, "
    "tests/test_neqr.py resolver/high) and neqr.py:66 (untraced/low): its receiver self.circuit is a "
    "QuantumCircuit built at neqr.py:46 (_circuit = QuantumCircuit(...)), so it is affected. "
    "Each replacement keeps arguments; mcx signature (control_qubits, target_qubit, ancilla_qubits, mode) matches mct's use. "
    "Dependency policy update: requirements.txt qiskit==0.44.0 -> qiskit==1.0.2 (setup.py declares no dependencies; no lockfile in client)."
)

REPAIR_EVIDENCE = [
    "stage1/bc_final_list.json BC 9 Reference: library@0.25.0 defines cnot/mct; library@1.0.2 has cx/ccx/cswap/mcx/id and no cnot/mct",
    "stage2/exec_log.main.jsonl seq 8 (probe-api): in qiskit 1.0.2, hasattr(QuantumCircuit,'mct') False, hasattr(QuantumCircuit,'cnot') False; cx and mcx present",
    "stage2/baseline-validation.txt (seq 6): AttributeError 'QuantumCircuit' object has no attribute 'cnot' / 'mct' before the repair",
    "stage2/validation-after-repair.txt (seq 9): 171 passed, 1 failed (see validation.overall)",
]

REPAIRED_FILES = [
    "piqture/gates/two_qubit_unitary.py",
    "piqture/data_encoder/image_representations/neqr.py",
    "tests/data_encoder/image_representations/test_ineqr.py",
    "tests/data_encoder/image_representations/test_neqr.py",
]

for entry in report["entries"]:
    bc = entry["bc_id"]
    if bc in REPAIRED:
        entry["status"] = "repaired"
        entry["changed_files"] = REPAIRED_FILES
        entry["evidence"] = REPAIR_EVIDENCE
        entry["notes"] = REPAIR_NOTE
    elif bc in ENV_CHECKED:
        entry["status"] = "environment_checked"
        entry["changed_files"] = []
        entry["evidence"] = []
        entry["notes"] = ENV_CHECKED[bc]
    else:
        entry["status"] = "not_found"
        entry["changed_files"] = []
        entry["evidence"] = []
        entry["notes"] = NOT_FOUND_NOTE

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "failed",
    "commands": [
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider",
            "status": "failed",
            "exec_seq": 9,
        }
    ],
}

json.dump(report, open(path, "w"), indent=2)
print("entries:", len(report["entries"]))
