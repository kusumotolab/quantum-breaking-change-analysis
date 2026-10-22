import json, sys
from pathlib import Path

S = Path("/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/01__r5/stage2")
report_path = S / "repair_report.json"
report = json.loads(report_path.read_text())
bcs = {b["Id"]: b for b in json.loads(Path("/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/01__r5/stage1/bc_final_list.json").read_text())["breaking_changes"]}
preflight = json.loads((S / "preflight.json").read_text())
log = [json.loads(l) for l in (S / "exec_log.main.jsonl").read_text().splitlines() if l.strip()]

def latest_seq(cmd):
    runs = [x for x in log if x.get("command") == cmd]
    return runs[-1]["seq"], runs[-1]["exit_code"]

# BC-specific notes for the ones the name search touched
special = {
    20: "Bit.register / Bit.index: the only `index` hits in qoin/ are a comment ('Generate a random index') and a `list.append`-style use; no Bit attribute access. Notebook `metadata` hits are JSON keys.",
    25: "QuantumCircuit.metadata: the only `metadata` hits are JSON keys in notebooks/package_demo.ipynb; qoin never assigns circuit.metadata.",
    27: "PassManager.append / replace (max_iteration): no PassManager in the client; `append` hits are list.append in qoin/qrng.py.",
    28: "PassManager.append **flow_controller_conditions: no PassManager in the client; `append` hits are list.append in qoin/qrng.py.",
    11: "QuantumCircuit.qasm(): QuantumCircuit is used only as QuantumCircuit(n, n) with h/measure; no qasm() call.",
    13: "QuantumCircuit.bind_parameters: not used; the circuit has no parameters.",
    14: "QuantumCircuit gate methods cnot/toffoli/etc.: client only calls circuit.h and circuit.measure.",
    15: "QuantumCircuit squ/diagonal/hamiltonian/iso/uc*: client only calls circuit.h and circuit.measure.",
    16: "QuantumCircuit.snapshot: not used.",
    26: "Measure / Reset singleton instructions: client calls circuit.measure(...) and never builds Measure()/Reset() instances.",
    42: "DAGCircuit.apply_operation_back/front: DAGCircuit not used.",
    46: "QPY format version: qiskit.qpy.dump is not used.",
    59: "BackendProperties / PulseDefaults / FakeOpenPulse2Q: not used.",
    56: "qiskit.__qiskit_version__: not referenced.",
}
env_notes = {
    62: "Environment: symengine is now a hard runtime requirement. /locks/new.txt pins symengine==0.11.0 and it installs in the sandbox; qiskit 1.0.2 imports (version probe seq 11-12, validation seq 13-14). The client's manifests do not list symengine, so none is added.",
    63: "Environment: build requirements (Rust for source builds). Every install in the sandbox used prebuilt wheels from /locks/new.txt and /tools/wheelhouse; nothing built qiskit from source. The editable install of qoin uses setuptools only. Checked by the install commands (seq 8-10, exit 0).",
    64: "Environment: external packages extending the qiskit / qiskit.providers namespaces. The client only imports `qiskit` (QuantumCircuit, transpile) and `qiskit_aer` (AerSimulator); qoin is a top-level package and declares no qiskit plugin or entry point.",
}

for e in report["entries"]:
    bc_id = e["bc_id"]
    bc = bcs[bc_id]
    cot = (bc.get("Changed_object") or {}).get("type")
    if bc_id == 0:
        e["status"] = "repaired"
        e["changed_files"] = ["qoin/qrng.py"]
        e["evidence"] = [
            "locator: qoin/qrng.py:24 (import of qiskit.execute, high) and qoin/qrng.py:72-74 (execute(...) call in QRNG.randint, high)",
            "upstream: remove-execute release note; 0.45.2 qiskit/execute_function.py:38 and qiskit/__init__.py:87 export it; 1.0.2 has neither",
            "adaptation: Before `execute(circuit, backend)` -> After `transpile(circuit, backend)` then `backend.run(...)`, shots=1 kept as a run option",
            "validation: notebook run and `import qoin.qrng` both pass in the sandbox after the edit (exec_log seq 13, 14)",
        ]
        e["notes"] = ("Import changed to (QuantumCircuit, transpile); the call is now "
                      "self._backend.run(transpile(circuit, self._backend), shots=1).result().get_counts(). "
                      "execute() did the same transpile and backend.run, so behaviour is unchanged. "
                      "Before the edit the validation commands failed with ImportError on `execute` (exec_log seq 6-7).")
        continue
    if bc_id in env_notes:
        e["status"] = "environment_checked"
        e["notes"] = env_notes[bc_id]
        e["evidence"] = ["install commands seq 8-10 exit 0; version probe seq 11-12 = qiskit 1.0.2"]
        continue
    e["status"] = "not_found"
    hits = e["hit_count"]
    assert hits == 0, (bc_id, hits)
    e["evidence"] = [f"py_locate complete run (locate-run.json, complete=true, no unparsed files): 0 hits for BC {bc_id}"]
    note = special.get(bc_id, "")
    if cot is None:
        note = (note + " " if note else "") + "No locatable Changed_object type; checked by name search of the client."
    e["notes"] = note.strip() or "No client reference to the removed/changed API (locator and name search found none)."

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": cmd, "status": "passed", "exec_seq": latest_seq(cmd)[0]}
        for cmd in preflight["validation_commands"]
    ],
}
for c in report["validation"]["commands"]:
    assert latest_seq(c["command"])[1] == 0, c
report_path.write_text(json.dumps(report, indent=2) + "\n")
from collections import Counter
print(Counter(e["status"] for e in report["entries"]))
print(report["validation"])
