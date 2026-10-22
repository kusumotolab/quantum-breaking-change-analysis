import collections
import json

ST = "stage2/repair_report.json"
R = json.load(open(ST))
P = json.load(open("stage2/preflight.json"))
L = json.load(open("stage2/locations.json"))
hits = collections.Counter(x["pattern_id"] for x in L)

LOC = "locate-run.json: complete=true, supplemental_required=false, 54 hits"
NONE = "No locator hit in the complete locate run; no supplemental scan required."
ENV = "sandbox probe (exec seq 24)"

special = {
    2: ("repaired", ["qdao/qiskit/gate.py"],
        [LOC, "qiskit 1.0.1 exposes qiskit.circuit.library.UnitaryGate (exec seq 10)",
         "validation exec seq 20-22 passed"],
        "gate.py:72 import and :93 call (power()) moved from qiskit.extensions.unitary to qiskit.circuit.library; "
        "docstring at :66 updated to match. No other qiskit.extensions names in the client."),
    6: ("repaired", ["example.py", "README.md", "tests/qdao/engine_test.py"],
        ["qiskit 1.0.1 has no QuantumCircuit.qasm (exec seq 10); qasm2.dumps exists and emits OPENQASM 2.0 (exec seq 23)",
         "receivers checked by reading the code: circ is a transpile() or random_circuit()/from_qasm_file() result, i.e. QuantumCircuit",
         "validation exec seq 20-22 passed"],
        "Locator returned 0 hits for this BC: its patterns need a traced receiver, and circ.qasm() has an untraced receiver. "
        "The 8 sites were surfaced by BC 7's untraced pattern and are dispositioned here: example.py:23, README.md (snippet), "
        "engine_test.py at 184, 234, 264, 294, 354, 449, 534 (the 5 commented lines are left as-is). "
        "Each became qasm2.dumps(circ), with `from qiskit import qasm2` added beside the existing qiskit import. "
        "example.py, README and engine_test.py need quafu, which is not installed here: parsed only, not run."),
    7: ("unaffected", [],
        ["the 8 untraced hits are all QuantumCircuit receivers (see BC 6)",
         "client has no Instruction.qasm receiver; qdao/qiskit/instruction.py's qasm() is qdao's own method"],
        "Same-named API on a different class. Nothing to change under BC 7; the sites are repaired under BC 6."),
    24: ("repaired", ["qdao/qiskit/instruction.py"],
         [LOC, "qiskit 1.0.1 qasm2 exports QASM2ExportError (exec seq 10)",
          "qiskit/qasm2/export.py raises QASM2ExportError with the same message on non-register conditions (exec seq 13)",
          "validation exec seq 20-22 passed"],
         "instruction.py:45 import changed from qiskit.qasm.exceptions.QasmError to qiskit.qasm2.QASM2ExportError; "
         ":479 raise changed to match. QasmError is not caught anywhere in the client. This import was the baseline failure."),
    56: ("unaffected", [],
         [LOC, "the note names no code change",
          "qdao/qiskit/initializer.py:75 relies on the leading reset in Initialize's definition, which 1.0 keeps",
          "random_circuit is never called with reset=True in the client (source scan)"],
         "Transpile calls in example.py, example.ipynb and tests: the client's random circuits carry no resets, so the only "
         "affected circuits are Initialize's, where the reset should be kept. No edit; does not fail validation."),
    60: ("unaffected", [],
         [LOC, "sandbox probe (exec seq 11): aer_simulator coupling_map is None",
          "transpile to a backend without a coupling map runs no VF2 layout, so the max_trials limit does not apply"],
         "No edit. Transpile targets the Aer simulator (example.py, notebook, qdao/qiskit/simulator.py); it has no coupling map, "
         "so the VF2 layout the note limits is not run."),
    74: ("unaffected", [],
         [LOC, "qiskit 1.0.1 utils/parallel.py:147: parallel_map runs serially when len(values)==1",
          "all client transpile() calls take a single circuit"],
         "No edit. The psutil-based process count only matters for parallel_map over several items; the client's transpiles are single-circuit."),
}
env = {
    87: "symengine 0.11.0 satisfies >=0.11 (exec seq 24)",
    88: "rustworkx 0.14.1 satisfies >=0.14.0 (exec seq 24)",
    89: "psutil 5.9.8 installed via the lock (exec seq 24); the client has no psutil import (source scan)",
    90: "container is x86_64 Linux, Python 3.11.17; the install resolved wheels for this platform (exec seq 24; installs)",
    91: "client calls no plot_gate_map / plot_coupling_map / plot_error_map / plot_circuit_layout (source scan); graphviz not installed (exec seq 24)",
    92: "client declares no qiskit[toqm] extra in requirements.txt or pyproject.toml (source scan); toqm absent from the lock",
}

for e in R["entries"]:
    b = e["bc_id"]
    if b in special:
        status, files, evidence, notes = special[b]
        e.update(status=status,
                 hit_count=0 if b == 6 else hits.get(b, 0),
                 changed_files=files, evidence=evidence, notes=notes)
    elif b in env:
        e.update(status="environment_checked", hit_count=0, changed_files=[],
                 evidence=[ENV, env[b]],
                 notes="Environment/declaration BC; checked, no edit. Dependency policy is none, so manifests are not changed.")
    else:
        e.update(status="not_found", hit_count=0, changed_files=[], evidence=[LOC], notes=NONE)

R["extra_install_commands"] = []
R["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": P["validation_commands"][0], "status": "passed", "exec_seq": 20},
        {"command": P["validation_commands"][1], "status": "passed", "exec_seq": 21},
        {"command": P["validation_commands"][2], "status": "passed", "exec_seq": 22},
    ],
}
json.dump(R, open(ST, "w"), indent=2)
print(collections.Counter(e["status"] for e in R["entries"]), len(R["entries"]))
