"""Fill the Stage-2 repair ledger with the dispositions decided in this run."""
import json
import sys
from pathlib import Path

STAGE2 = Path(sys.argv[1])
report_path = STAGE2 / "repair_report.json"
report = json.loads(report_path.read_text())

NOT_FOUND = ("AST locator: complete run, zero hits for this BC's patterns. The client's "
             "qiskit surface is QuantumCircuit, Qubit/QuantumRegister, Aer/execute, "
             "transpile and the data/find_bit accessors; none of this BC's names appear "
             "in src/ or test/ (grep of every qiskit reference in the .py files).")

ENTRIES = {
    0: dict(
        status="repaired",
        changed_files=["src/pqca/backend.py"],
        evidence=[
            "stage1 BC 0 Reference: qiskit/__init__.py @0.23.2 imports execute; @1.3.2 absent",
            "locator hit: src/pqca/backend.py:22 qskt.execute(circuit, backend, shots=1)",
            "sandbox seq 35: test/test_automaton.py::test_aer_backend passes on the new call path",
        ],
        notes=("qskt.execute(circuit, backend, shots=1).result() -> new_circuit = "
               "qskt.transpile(circuit, backend); results = backend.run(new_circuit, shots=1).result(). "
               "This is the Adaptation_method's first option, keeping shots=1 and the rest of the "
               "function unchanged."),
    ),
    2: dict(
        status="repaired",
        changed_files=["src/pqca/backend.py", "setup.cfg"],
        evidence=[
            "stage1 BC 2 RequireInfo: qiskit_aer Aer export not verified in the library clone",
            "locator hit: src/pqca/backend.py:8 default qskt.Aer.get_backend(...), evaluated at import",
            "sandbox seq 6-7 (before repair): AttributeError: module 'qiskit' has no attribute 'Aer'",
            "sandbox (after repair, qiskit-aer==0.15.1): from qiskit_aer import Aer; "
            "Aer.get_backend('qasm_simulator') returns QasmSimulator",
        ],
        notes=("Added 'from qiskit_aer import Aer' next to 'import qiskit as qskt' and changed the "
               "default to Aer.get_backend(...); the docstring now names qiskit_aer.Aer. The "
               "replacement lives in qiskit-aer, which is a new runtime dependency: added "
               "'qiskit-aer==0.15.1' to setup.cfg install_requires (the newest release that resolves "
               "under the environment's 2025-02-06 cutoff). Extra install (--no-deps, same cutoff) "
               "in extra_install_commands; psutil==6.1.1 is qiskit-aer's only dependency the lock "
               "lacked (dry run showed no pinned package would move)."),
    ),
    23: dict(
        status="repaired",
        changed_files=["src/pqca/update_frame.py"],
        evidence=[
            "stage1 BC 23 Reference: qiskit/circuit/quantumcircuit.py @1.3.2 def find_bit (line 3121)",
            "sandbox seq 24 (before repair): 4 failed; "
            "src/pqca/update_frame.py:61 AttributeError: 'Qubit' object has no attribute 'index'",
            "sandbox seq 25 (after repair): 19 passed",
        ],
        notes=("Locator MISS: the AST locator did not flag update_frame.py:61 (q is bound by "
               "iterating circuit.data, an untraced receiver), so this was found by running the "
               "validation commands. Changed q.index -> circuit.find_bit(q).index, the stage1 "
               "Adaptation_method. Equal to the old register-local index for a circuit with one "
               "register at offset 0, which is the only case this client handles (it uses "
               "circuit.qregs[0] alone). A circuit with several registers would see different indices."),
    ),
    59: dict(
        status="unaffected",
        changed_files=[],
        evidence=["locator: 0 hits before repair; the one new transpile call passes a single circuit"],
        notes=("BC 59 is about list-valued arguments being broadcast across a list of circuits. "
               "The new qskt.transpile(circuit, backend) call in backend.py passes one circuit and "
               "a single backend, so nothing is broadcast."),
    ),
    60: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "stage1 BC 60 RequireInfo: changes output only for circuits that rely on the zero-initial state",
            "sandbox seq 35: test suite passes with the new transpile call",
        ],
        notes=("The repair adds one transpile call (backend.py) in place of the transpile that "
               "execute() ran internally. The circuit is run by the simulator from |0>, so the "
               "zero-initial-state assumption holds and qubits_initially_zero=False is not needed."),
    ),
}

for entry in report["entries"]:
    bc_id = entry["bc_id"]
    if bc_id in ENTRIES:
        entry.update(ENTRIES[bc_id])
    else:
        assert entry["hit_count"] == 0, f"BC {bc_id} has hits but no decision"
        entry.update(status="not_found", changed_files=[], evidence=[], notes=NOT_FOUND)

report["extra_install_commands"] = [
    "uv pip install --no-deps --exclude-newer 2025-02-06T15:16:41+00:00 psutil==6.1.1 qiskit-aer==0.15.1",
]
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": 'cd /w && python -c "import pqca.automaton"', "status": "passed", "exec_seq": 32},
        {"command": 'cd /w && python -c "import pqca.backend"', "status": "passed", "exec_seq": 33},
        {"command": 'cd /w && python -c "import pqca.update_frame"', "status": "passed", "exec_seq": 34},
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider", "status": "passed", "exec_seq": 35},
    ],
}
report_path.write_text(json.dumps(report, indent=2) + "\n")
print("entries:", len(report["entries"]))
