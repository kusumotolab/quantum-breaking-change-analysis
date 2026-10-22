import json
import sys

stage2 = sys.argv[1]
bcs = json.load(open("stage1/bc_final_list.json"))["breaking_changes"]
locate = json.load(open(f"{stage2}/locate-run.json"))
hits = {int(k): v for k, v in locate["hits_per_bc"].items()}
report_path = f"{stage2}/repair_report.json"
report = json.load(open(report_path))

REPAIR_FILES = [
    "piqture/gates/two_qubit_unitary.py",
    "piqture/data_encoder/image_representations/neqr.py",
    "tests/data_encoder/image_representations/test_ineqr.py",
    "tests/data_encoder/image_representations/test_neqr.py",
]
ENV_EVIDENCE = {
    44: "sandbox: psutil 5.9.8 installed (transitive, not declared by client); client source and requirements.txt do not import or declare psutil",
    45: "sandbox: symengine 0.11.0 installed (satisfies >=0.11); client does not declare or import symengine",
    46: "sandbox: numpy 1.26.4 (<2) and rustworkx 0.14.2 (>=0.14.0) installed; client requirements.txt does not pin numpy or rustworkx",
    47: "sandbox: qiskit 1.0.2 imports (version probe ok); qiskit-terra is not in uv pip list; no qiskit.tools import in client",
    48: "sandbox: graphviz not installed; client does not call plot_gate_map, plot_coupling_map, plot_error_map or plot_circuit_layout",
}
ENV_NOTE = "environment-type BC: recorded only; nothing edited"

entries = []
for bc in bcs:
    bid = bc["Id"]
    kind = bc.get("Changed_object", {}).get("type")
    n = hits.get(bid, 0)
    entry = {"bc_id": bid, "status": None, "hit_count": n, "changed_files": [], "evidence": [], "notes": ""}
    if kind == "environment":
        entry["status"] = "environment_checked"
        entry["evidence"] = [ENV_EVIDENCE[bid], "stage2/preflight.json (qiskit 0.44.0 -> 1.0.2 declaration check)"]
        entry["notes"] = ENV_NOTE
    elif bid == 14:
        entry["status"] = "repaired"
        entry["changed_files"] = REPAIR_FILES
        entry["evidence"] = [
            "releasenotes/notes/0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml (tag 1.0.2)",
            "sandbox qiskit 1.0.2: inspect.signature(QuantumCircuit.cx) and QuantumCircuit.mcx(control_qubits, target_qubit, ancilla_qubits=None, mode='noancilla'); QuantumCircuit has no cnot or mct attribute",
            "stage2/locate-run.json: 19 hits (cnot 5 in piqture/gates/two_qubit_unitary.py; mct 14 in neqr.py, test_ineqr.py, test_neqr.py); toffoli, fredkin and i: 0 hits",
            "piqture/data_encoder/image_representations/neqr.py:46,50-52: self._circuit = QuantumCircuit(...) returned by the circuit property, so the low-confidence untraced self.circuit.mct hit has a QuantumCircuit receiver",
            "stage2/baseline-validation.log: 27 failed before edits, incl. AttributeError 'cnot' (two_qubit_unitary.py:198) and 'mct' (test_ineqr.py:159)",
        ]
        entry["notes"] = (
            "Adaptation applied: cnot(a, b) -> cx(a, b) (5 sites, same arguments); mct(...) -> mcx(...) "
            "(neqr.py:66, 1 site in test_neqr.py, 12 in test_ineqr.py; keyword names control_qubits/target_qubit and positional order unchanged). "
            "Test assertions unchanged. No toffoli/fredkin/i uses in client. Post-repair pytest: 171 passed, 1 failed (test_number_pixels, not caused by BC 14; see final report)."
        )
    else:
        entry["status"] = "not_found"
        entry["notes"] = f"py_locate complete run: 0 hits for BC {bid} (no unparsed or star-import files)"
        entry["evidence"] = ["stage2/locate-run.json hits_per_bc"]
    entries.append(entry)

report["entries"] = entries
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
json.dump(report, open(report_path, "w"), indent=2, ensure_ascii=False)
print("entries:", len(entries))
from collections import Counter
print(Counter(e["status"] for e in entries))
