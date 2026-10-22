import json
import sys

REPORT = sys.argv[1]
LOCATE = json.load(open(sys.argv[2]))
hits = {int(k): v for k, v in LOCATE["hits_per_bc"].items()}

r = json.load(open(REPORT))
entries = {e["bc_id"]: e for e in r["entries"]}

LOCATOR_NOTE = (
    "locate-run.json is complete (complete=true, supplemental_required=false) "
    "and has 0 hits for this BC; "
)

specific = {
    0: (
        "Client grep for execute( / qiskit.execute found only test/test_reconstruction.py:178, "
        "a local helper function named execute, not qiskit's. "
    ),
    1: "Client grep for BasicAer / providers.basicaer found no use. ",
    2: "Client grep for qiskit.Aer / providers.aer found no use. ",
    6: "Client grep for qiskit.algorithms found no use. ",
    10: "Client grep for quantum_info.synthesis, OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose found no use. ",
    39: "Client grep for QuantumInstance / qiskit.utils found no use. ",
    41: "Client grep for Fake* provider and backend classes found no use. ",
    43: "Client grep for pauli_basis found no use. ",
    52: "Client grep for .label / .duration / .condition / .unit assignments found no use. ",
    27: "Client grep for num_ancilla_qubits found no use. ",
}

ENV_NOTES = {
    55: (
        "Environment: qiskit 1.0.2 requires Python >=3.8. The sandbox runs Python 3.10.22 "
        "(version probe, exec seq 3-4); the client's Dockerfile and CI use Python 3.8. Satisfied. "
    ),
    56: (
        "Environment: qiskit 1.0.2 requires symengine >=0.11. The new-version environment "
        "installs symengine 0.11.0 from /locks/new.txt (satisfied). "
        "STALE DECLARATION, NOT CHANGED: requirements.txt still pins symengine==0.9.2, which "
        "conflicts with qiskit 1.0.2. Companion pin, outside the policy's scope for qiskit; "
        "left for the user to decide. "
    ),
    57: (
        "Environment: qiskit 1.0.2 needs rustworkx >=0.14.0. The new environment installs "
        "rustworkx 0.14.2 (satisfied). rustworkx is not declared in requirements.txt. "
    ),
    58: (
        "Environment: qiskit 1.0.2 pins numpy <2. The new environment has numpy 1.23.5, and "
        "requirements.txt declares numpy~=1.23.5 (satisfied). "
    ),
    59: (
        "Environment: psutil is no longer a qiskit dependency. Client grep for psutil found "
        "no use. The default process count for parallel_map / transpile changed; the client "
        "does not call parallel_map. The validation run exercises transpile in tests. "
    ),
    60: (
        "Environment: the plot_* functions need graphviz. Client grep for plot_gate_map, "
        "plot_coupling_map, plot_error_map and plot_circuit_layout found no use. "
    ),
}

CHANGED = {
    22: [
        "app/model/response_cut_circuits.py",
        "app/model/response_gate_cut_circuits.py",
        "test/test_gate_cutting.py",
        "test/test_reconstruction.py",
    ],
    23: [
        "test/test_gate_cutting.py",
        "test/test_partition.py",
        "test/test_reconstruction.py",
        "test/test_reconstruction_gate_cutting.py",
    ],
    25: ["app/partition.py"],
}

for bc_id, e in entries.items():
    e["hit_count"] = hits.get(bc_id, 0)

e22 = entries[22]
e22.update(
    status="repaired",
    changed_files=CHANGED[22],
    evidence=[
        "locate-run.json / locations.json: 8 low-confidence hits, pattern 'ref qiskit.circuit.QuantumCircuit#qasm?' (pattern id 22)",
        "Pre-edit validation, exec seq 5: AttributeError: 'QuantumCircuit' object has no attribute 'qasm' (app/model/response_cut_circuits.py:44)",
        "Receivers checked in context: circuits from decompose() / EfficientSU2 / app cut outputs, all QuantumCircuit.",
        "Post-edit validation, exec seq 8: no 'qasm' AttributeError remains.",
    ],
    notes=(
        "Adaptation: circ.qasm() -> qasm2.dumps(circ) (BC Adaptation_method; qiskit.qasm2 importable "
        "in the sandbox, exec seq 6). Added 'from qiskit import qasm2' next to the existing qasm3 import "
        "in the two app files, and in test_gate_cutting.py / test_reconstruction.py. The qasm() methods on "
        "Instruction and on registers have no call sites in the client. Test assertions are unchanged. "
        "Output text of qasm2.dumps differs from the old qasm() text; the tests that round-trip it pass."
    ),
)

e23 = entries[23]
e23.update(
    status="repaired",
    changed_files=CHANGED[23],
    evidence=[
        "locate-run.json / locations.json: 4 low-confidence hits, pattern 'ref qiskit.circuit.QuantumCircuit#bind_parameters?' (pattern id 23)",
        "Pre-edit validation, exec seq 5: AttributeError: 'QuantumCircuit' object has no attribute 'bind_parameters' (6 test sites)",
        "Sandbox probe, exec seq 6: QuantumCircuit.assign_parameters exists at 1.0.2",
        "Post-edit validation, exec seq 8: no 'bind_parameters' AttributeError remains.",
    ],
    notes=(
        "Adaptation: bind_parameters(values) -> assign_parameters(values) (BC Adaptation_method, "
        "'drop-in replacement with the same defaults'). Only test call sites; the app code does not "
        "use it. The receivers are the decompose() output of EfficientSU2, a QuantumCircuit. Assertions "
        "are unchanged."
    ),
)

e25 = entries[25]
e25.update(
    status="repaired",
    changed_files=CHANGED[25],
    evidence=[
        "Pre-edit validation, exec seq 5: AttributeError: 'Qubit' object has no attribute 'index' at app/partition.py:42 (test_all_gate_cutting, test_automatic_gate_cut)",
        "Sandbox probe, exec seq 6: DAGDependency has no find_bit at 1.0.2; Bit has neither index nor register.",
        "Sandbox probe, exec seq 7: circuit_to_dagdependency(q).qubits == list(q.qubits) (True); position of b[1] in a two-register circuit is 3 = circuit-level index.",
        "Post-edit validation, exec seq 8: no 'Qubit' object has no attribute 'index' error remains.",
    ],
    notes=(
        "LOCATOR MISS: the locator reported 0 hits for BC 25. Its patterns ('read qiskit.circuit.Bit#index', "
        "'read qiskit.circuit.Bit#register') have no untraced '?' form, and qarg is an untyped element of "
        "node.qargs. The site was found by the validation run and by a client-wide grep for '.index'. "
        "Adaptation: qarg.index -> dag.qubits.index(qarg). The BC's stated replacement is circuit.find_bit(bit).index, "
        "but DAGDependency has no find_bit at 1.0.2, so the position in dag.qubits is used instead. That "
        "list is the circuit's qubit order, and the position is the circuit-level index that find_bit().index "
        "would give. The kahypar vertex ids need that global index. NOT VERIFIED: how 0.43's Bit.index "
        "compared with the circuit index for multi-register circuits, where the value may differ. No test "
        "covers that case."
    ),
)

for bc_id in (55, 56, 57, 58, 59, 60):
    entries[bc_id].update(
        status="environment_checked",
        changed_files=[],
        evidence=["Sandbox probe, exec seq 3-4 (qiskit 1.0.2, Python 3.10.22); preflight.json; /locks/new.txt"],
        notes=ENV_NOTES[bc_id],
    )

UNAFFECTED_NOTE_SUFFIX = (
    "Decision: not affected in this client. "
)
for bc_id, e in entries.items():
    if bc_id in (22, 23, 25) or bc_id in range(55, 61):
        continue
    e.update(
        status="not_found",
        changed_files=[],
        evidence=[
            "locate-run.json: complete run, 0 hits for this BC"
            + ("; client grep, see notes" if bc_id in specific else "")
        ],
        notes=(
            LOCATOR_NOTE
            + specific.get(bc_id, "")
            + "No use of this BC's API found in the client."
        ),
    )

r["entries"] = [entries[k] for k in sorted(entries)]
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
json.dump(r, open(REPORT, "w"), indent=2)
print("wrote", REPORT, len(r["entries"]), "entries")
