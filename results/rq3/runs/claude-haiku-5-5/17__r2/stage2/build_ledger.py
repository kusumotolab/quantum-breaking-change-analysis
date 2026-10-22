import json
import sys

REPORT = sys.argv[1]
r = json.load(open(REPORT))

NOT_USED = "no use of this API in the client (grep of workspace *.py and requirements.txt)"

repaired = {
    0: (
        ["app/partition.py"],
        [
            "stage2/exec_outputs/main-0005.txt: baseline AttributeError 'Qubit' object has no attribute 'index' (app/partition.py:42)",
            "locate: pattern hits 0 (untraced receiver qarg from node.qargs); supplemental grep_locate scope=all candidate app/partition.py:42",
        ],
        "Qubit.index removed. qarg.index replaced by dag.qubits.index(qarg): the position of the qubit in the DAG's qubit list, which is what the hypergraph needs (n = len(dag.qubits)). DAGDependency has no find_bit in 1.0.2 (checked in sandbox), so the BC's qc.find_bit adaptation does not apply to a DAG. Same-register circuits give the same numbers as the old _index.",
    ),
    3: (
        [
            "test/test_gate_cutting.py",
            "test/test_partition.py",
            "test/test_reconstruction.py",
            "test/test_reconstruction_gate_cutting.py",
        ],
        [
            "locate: 8 hits, all receivers are QuantumCircuit from EfficientSU2(...).decompose(); baseline AttributeError 'QuantumCircuit' object has no attribute 'bind_parameters'",
            "BC Adaptation: bind_parameters -> assign_parameters (drop-in with defaults)",
        ],
        "Test-helper call sites only (the client's app/ code does not bind parameters). Test assertions unchanged. Note: assign_parameters is the 1.0 replacement; its list-argument order follows circuit.parameters, as bind_parameters did.",
    ),
    5: (
        [
            "app/model/response_cut_circuits.py",
            "app/model/response_gate_cut_circuits.py",
            "test/test_gate_cutting.py",
            "test/test_reconstruction.py",
        ],
        [
            "stage2/exec_outputs/main-0005.txt: AttributeError 'QuantumCircuit' object has no attribute 'qasm' at app/model/response_cut_circuits.py:44",
            "BC Adaptation: qc.qasm() -> qiskit.qasm2.dumps(qc); qiskit.qasm2 exists in the sandbox's qiskit 1.0.2 and produces the same OPENQASM 2.0 header for a single-register circuit",
        ],
        "Receivers are QuantumCircuit objects (wire/gate cutter outputs, and circuits built by the tests). Added qasm2 to the existing 'from qiskit import ...' lines. The app/ edit is in the 'openqasm2' branch only; openqasm3 and qiskit branches are untouched.",
    ),
    86: (
        ["requirements.txt"],
        [
            "sandbox: uv pip install from /locks/new.txt installed rustworkx==0.14.2 (>=0.14 required)",
            "sandbox.py version --dist qiskit --module qiskit -> 1.0.2",
        ],
        "Environment check: the locked environment satisfies rustworkx >= 0.14 (0.14.2). requirements.txt does not declare rustworkx. The file is changed only for the qiskit declaration under dependency_policy update (qiskit==0.43.0 -> qiskit==1.0.2); no other pin was moved.",
    ),
}

environment_checked = {
    83: (
        "sandbox image pybd-py:3.10 (python 3.10.22 per sandbox.py version); the client Dockerfile uses python:3.8-slim-buster, which meets qiskit 1.0's >=3.8.",
    ),
    84: (
        "symengine: qiskit 1.0.2 needs symengine>=0.11; the locked environment installs symengine==0.11.0. requirements.txt still declares symengine==0.9.2, which is below that floor. Not changed (dependency_policy update covers only package_name). The manifest needs a human decision.",
    ),
    85: (
        "psutil: the client does not import psutil and does not declare it in requirements.txt; no change needed.",
    ),
    88: (
        "graphviz: the client does not call plot_gate_map / plot_coupling_map / plot_error_map / plot_circuit_layout; no change needed.",
    ),
}

unaffected = {
    4: "Instruction.qasm: the only .qasm() call sites in the client take a QuantumCircuit (the AttributeError traceback names QuantumCircuit), not a gate instance. No Instruction-level call exists.",
    6: "QuantumRegister/ClassicalRegister.qasm: no register-level .qasm() call in the client. The matched sites are circuit-level (see BC 5).",
    56: "transpile: the one transpile call with a list (test/test_reconstruction.py:176) is a list comprehension, transpile(c, backend=...) per single circuit; no non-circuit argument is passed a list. Not a broadcast call.",
    57: "assign_parameters: calls added by this repair (BC 3) are the only ones; nothing in the client type-checks bound instruction parameters (no isinstance on parameters; the isinstance hits in app/ and test/ check dicts, ints, lists and ndarrays).",
}

not_found_only = {
    1: NOT_USED, 2: NOT_USED,
    7: NOT_USED, 8: NOT_USED, 9: NOT_USED, 10: NOT_USED, 11: NOT_USED,
    12: NOT_USED, 13: NOT_USED, 14: NOT_USED, 15: NOT_USED, 16: NOT_USED,
    17: NOT_USED, 18: NOT_USED, 19: NOT_USED, 20: NOT_USED, 21: NOT_USED,
    22: NOT_USED, 23: NOT_USED, 24: NOT_USED,
    25: NOT_USED, 26: NOT_USED, 27: NOT_USED, 28: NOT_USED,
    29: NOT_USED, 30: NOT_USED, 31: NOT_USED, 32: NOT_USED, 33: NOT_USED, 34: NOT_USED,
    35: NOT_USED, 36: NOT_USED, 37: NOT_USED, 38: NOT_USED, 39: NOT_USED, 40: NOT_USED,
    41: NOT_USED, 42: NOT_USED, 43: NOT_USED, 44: NOT_USED, 45: NOT_USED, 46: NOT_USED,
    47: NOT_USED, 48: NOT_USED, 49: NOT_USED, 50: NOT_USED, 51: NOT_USED,
    52: NOT_USED, 53: NOT_USED, 54: NOT_USED, 55: NOT_USED,
    58: NOT_USED, 59: NOT_USED, 60: NOT_USED, 61: NOT_USED, 62: NOT_USED,
    63: NOT_USED, 64: NOT_USED, 65: NOT_USED, 66: NOT_USED, 67: NOT_USED, 68: NOT_USED,
    69: NOT_USED, 70: NOT_USED, 71: NOT_USED, 72: NOT_USED, 73: NOT_USED,
    74: "qiskit.Aer: no 'qiskit.Aer' use; the only 'Aer' text is the comment at test/test_reconstruction_gate_cutting.py:65 and the qiskit_aer imports.",
    75: NOT_USED, 76: NOT_USED,
    77: "qiskit.test: no import or use of qiskit.test in the client (the tests use unittest).",
    78: NOT_USED, 79: NOT_USED, 80: NOT_USED, 81: NOT_USED, 82: NOT_USED,
    87: NOT_USED,
}

by_id = {e["bc_id"]: e for e in r["entries"]}
assert set(by_id) == set(range(89)), sorted(set(range(89)) - set(by_id))

for bc, (files, evidence, notes) in repaired.items():
    e = by_id[bc]
    e.update(status="repaired", changed_files=files, evidence=evidence, notes=notes)

for bc, (notes,) in environment_checked.items():
    e = by_id[bc]
    e.update(status="environment_checked", evidence=["sandbox.py version / sandbox exec (see stage2/exec_log.main.jsonl)"], notes=notes)

for bc, notes in unaffected.items():
    e = by_id[bc]
    e.update(status="unaffected", evidence=["stage2/locations.json; stage2/exec_outputs/main-0005.txt"], notes=notes)

for bc, notes in not_found_only.items():
    e = by_id[bc]
    e.update(status="not_found", evidence=["grep of workspace (*.py, requirements.txt)"], notes=notes)

missing = [e["bc_id"] for e in r["entries"] if e["status"] == "pending"]
assert not missing, missing

r["validation"] = {
    "overall": "failed",
    "commands": [
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider",
            "status": "failed",
            "exec_seq": 8,
        }
    ],
}
r["extra_install_commands"] = []

json.dump(r, open(REPORT, "w"), indent=2)
print("entries:", len(r["entries"]), "statuses:", sorted({e["status"] for e in r["entries"]}))
