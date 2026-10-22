import json
import sys

LEDGER = sys.argv[1]
r = json.load(open(LEDGER))

TESTS_BIND = [
    "test/test_gate_cutting.py",
    "test/test_partition.py",
    "test/test_reconstruction.py",
    "test/test_reconstruction_gate_cutting.py",
]
QASM_FILES = [
    "app/model/response_cut_circuits.py",
    "app/model/response_gate_cut_circuits.py",
    "test/test_gate_cutting.py",
    "test/test_reconstruction.py",
]

special = {
    20: dict(
        status="repaired",
        changed_files=TESTS_BIND,
        evidence=[
            "baseline validation (exec seq 5): 8 x AttributeError: 'QuantumCircuit' object has no attribute 'bind_parameters'",
            "locator hits: test/test_gate_cutting.py:39, test/test_partition.py:21, test/test_reconstruction.py:49, test/test_reconstruction_gate_cutting.py:51 (low confidence, untraced receiver)",
            "ast_context: receiver is EfficientSU2(...).decompose() -> QuantumCircuit in each file",
            "post-repair validation (exec seq 11): no bind_parameters AttributeError remains",
        ],
        notes="bind_parameters(values) -> assign_parameters(values); same positional argument, default inplace=False returns a new circuit as before.",
    ),
    25: dict(
        status="repaired",
        changed_files=[
            "app/model/response_cut_circuits.py",
            "app/model/response_gate_cut_circuits.py",
            "test/test_gate_cutting.py",
            "test/test_reconstruction.py",
        ],
        evidence=[
            "baseline validation (exec seq 5): AttributeError: 'QuantumCircuit' object has no attribute 'qasm' at app/model/response_cut_circuits.py:44",
            "locator found none (receiver untraced); supplemental text scan (stage2/supplemental-run.json) found app/model/response_cut_circuits.py:44,46; app/model/response_gate_cut_circuits.py:39; test/test_gate_cutting.py:137; test/test_reconstruction.py:67,69,109,133",
            "installed qiskit 1.0.2 qiskit/qasm2/__init__.py exports dump/dumps ('Serialize a QuantumCircuit in OpenQASM 2 format')",
            "post-repair validation (exec seq 11): test_reconstruction*, test_gate_cutting, test_circuit_cutting OpenQASM 2 round trips pass",
        ],
        notes="Stage-1 mapping was 'Likely: qiskit.qasm2.dumps' and marked unconfirmed; confirmed here by the 1.0.2 export module. Output was not byte-compared with the 0.43 qasm() string; the affected round-trip tests pass. Added 'qasm2' to the existing qiskit import lines.",
    ),
    26: dict(
        status="repaired",
        changed_files=["app/partition.py"],
        evidence=[
            "baseline validation (exec seq 5): 2 x AttributeError: 'Qubit' object has no attribute 'index' at app/partition.py:42",
            "supplemental text scan hit app/partition.py:42 (read qiskit.circuit.Bit#index); AST locator did not trace the loop variable",
            "installed qiskit 1.0.2 qiskit/dagcircuit/dagdependency.py: self.qubits is an ordered list (lines 106, 185); the library itself indexes it with self.qubits.index(elem) (line 390)",
            "post-repair validation (exec seq 11): test_get_partitions and gate-cutting partition paths no longer raise",
        ],
        notes="The BC's suggested QuantumCircuit.find_bit does not apply: dag is a DAGDependency, which has no find_bit in 1.0.2. Replacement dag.qubits.index(qarg) matches the vertex range the code already uses (n = len(dag.qubits)). Behaviour difference: Bit.index was register-relative in 0.43; this is circuit-wide. Identical for single-register circuits; the client's vertex range already assumes circuit-wide indices. Bit.register: no use in the client (text scan).",
    ),
    23: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "supplemental text scan matched 'ref qiskit.circuit.Instruction#qasm' only on lines that call .qasm() on QuantumCircuit receivers (app/model/response_cut_circuits.py:44,46; app/model/response_gate_cut_circuits.py:39; test/test_gate_cutting.py:137; test/test_reconstruction.py:67,69,109,133)",
        ],
        notes="No Instruction receiver is called .qasm() in the client; those sites are covered by BC 25.",
    ),
    24: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "supplemental text scan matched 'ref qiskit.circuit.QuantumRegister#qasm' / ClassicalRegister#qasm only on the same QuantumCircuit.qasm() lines listed under BC 25",
        ],
        notes="No register receiver calls qasm(); the sites are QuantumCircuit objects (runtime error names QuantumCircuit).",
    ),
    49: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "locator hit test/test_reconstruction.py:176 'call qiskit.transpile' (high confidence)",
            "ast_context: transpile(c, backend=ibm_qpu) inside a list comprehension; c is one QuantumCircuit per call and backend is one AerSimulator; no list-valued argument",
        ],
        notes="The BC is about list-valued arguments being broadcast; none is passed. Other transpile hits: test/test_reconstruction.py:17 import only.",
    ),
    50: dict(
        status="environment_checked",
        changed_files=[],
        evidence=[
            "Dockerfile: FROM python:3.8-slim-buster",
            "sandbox interpreter: Python 3.10.22 (install command uv venv --python /usr/local/bin/python)",
        ],
        notes="1.0.2 requires Python >= 3.8; the client's Dockerfile base (3.8) satisfies it and the sandbox (3.10) was used for validation. No edit.",
    ),
    51: dict(
        status="environment_checked",
        changed_files=[],
        evidence=[
            "text scan of the client for qiskit-terra / qiskit_terra: no matches",
            "requirements.txt now declares qiskit==1.0.2; the sandbox installed qiskit 1.0.2 into a fresh venv",
        ],
        notes="No qiskit-terra install or reference in the client; nothing to change.",
    ),
}

NOT_FOUND_NOTE = "Complete AST locator run (stage2/locate-run.json, complete=true, 0 hits for this pattern) and supplemental text scan (stage2/supplemental-run.json) found no use of this API in the client."

for e in r["entries"]:
    bid = e["bc_id"]
    if bid in special:
        e.update(special[bid])
    else:
        e.update(
            status="not_found",
            changed_files=[],
            evidence=["locator hits: 0 (complete run); supplemental text scan: no match for this API"],
            notes=NOT_FOUND_NOTE,
        )
    # BC 19 (draw style): explicit note, the client has no draw() call
    if bid == 19:
        e["notes"] = "No QuantumCircuit.draw() call in the client (text scan and complete locator run). " 
    if bid == 0:
        e["notes"] = "qiskit.execute not imported; the only execute() in the client is a local helper in test/test_reconstruction.py:178. " + NOT_FOUND_NOTE

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "failed",
    "commands": [
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider",
            "status": "failed",
            "exec_seq": 11,
        }
    ],
}
json.dump(r, open(LEDGER, "w"), indent=2)
print("entries:", len(r["entries"]), "statuses:", {s: sum(1 for e in r["entries"] if e["status"] == s) for s in sorted({e["status"] for e in r["entries"]})})
