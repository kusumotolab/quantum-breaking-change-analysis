import json
import sys

REPORT = sys.argv[1]
report = json.load(open(REPORT))
entries = {e["bc_id"]: e for e in report["entries"]}

decisions = {
    31: ("repaired",
         ["test/test_gate_cutting.py", "test/test_partition.py",
          "test/test_reconstruction.py", "test/test_reconstruction_gate_cutting.py"],
         ["locations.json: test_gate_cutting.py:39, test_partition.py:21, test_reconstruction.py:49, test_reconstruction_gate_cutting.py:51 (receiver is a QuantumCircuit from EfficientSU2(...).decompose())",
          "baseline pytest: AttributeError: 'QuantumCircuit' object has no attribute 'bind_parameters'",
          "exec_seq 14: test_gate_cutting, test_partition, test_reconstruction pass; the bind_parameters lines no longer raise"],
         "bind_parameters(params) -> assign_parameters(params), the BC's drop-in replacement. The list is matched to circuit.parameters in order, as before. Test bodies and assertions unchanged."),
    32: ("repaired",
         ["app/model/response_cut_circuits.py", "app/model/response_gate_cut_circuits.py",
          "test/test_gate_cutting.py", "test/test_reconstruction.py"],
         ["locations.json: response_cut_circuits.py:44,46; response_gate_cut_circuits.py:39; test_gate_cutting.py:137; test_reconstruction.py:67,69,109,133",
          "baseline pytest: AttributeError: 'QuantumCircuit' object has no attribute 'qasm' at app/model/response_cut_circuits.py:44",
          "exec_seq 14: test_circuit_cutting::test_automatic_cutting and the reconstruction tests pass"],
         "circ.qasm() -> qasm2.dumps(circ) per the BC adaptation; added `from qiskit import qasm2` next to the existing qasm3 import. The receivers are QuantumCircuit objects (see the error messages), so this is the QuantumCircuit.qasm() removal and not Instruction/Gate/Register."),
    37: ("repaired",
         ["app/partition.py"],
         ["baseline pytest: AttributeError: 'Qubit' object has no attribute 'index' at app/partition.py:42 (test_partition.py::test_get_partitions)",
          "pylocate did not report partition.py:42 (loop variable qarg from node.qargs is untraced); grep_locate --scope all reported it at partition.py:42",
          "exec_seq 14: test_partition passes"],
         "qarg.index -> dag.qubits.index(qarg). DAGDependency has no find_bit; dag.qubits is the circuit-ordered list whose length is n in dag_to_hypergraph, so the position is the circuit-level index the BC names. For single-register circuits it equals the old register index."),
    3: ("unaffected",
         ["requirements.txt"],
         ["pylocate: 0 hits; grep_locate: test_reconstruction_gate_cutting.py:65 is a comment ('Qiskit Aer Sampler')",
          "client already imports AerSimulator / Sampler from qiskit_aer"],
         "No code change for this BC: the client already imports from qiskit_aer. The requirements.txt change is recorded here as its dependency consequence: qiskit==0.43.0 -> qiskit==1.0.2 (update policy) and qiskit-aer==0.14.0.1 added, since qiskit 1.0.2 no longer provides Aer. The lock /locks/new.txt pins both versions."),
    0: ("unaffected", [],
        ["pylocate: 0 hits", "grep_locate: test_reconstruction.py:178,195 are a local `def execute(...)` inside the test, not qiskit.execute"],
        "No import or call of qiskit.execute exists."),
    9: ("unaffected", [],
        ["grep_locate text hit at test_gate_cutting.py:17 is `from test.test_reconstruction import NumpyEncoder` (fuzzy match), not qiskit.test"],
        "No qiskit.test import or call in the client."),
    14: ("unaffected", [],
         ["pylocate: 0 hits", "grep_locate text hits (wire_cutter.py:141-157, etc.) are `QuantumCircuit.from_qasm_str` lines; no qiskit.qasm import"],
         "No qiskit.qasm import. The client uses QuantumCircuit.from_qasm_str and qiskit.qasm3, which are unaffected."),
    27: ("unaffected", [],
         ["grep_locate text hits (gate_cutter.py:31, gate_cutting_reconstruct_distribution.py:29,32, wire_cutter.py:42, test files) are `from app.utils import ...` lines (fuzzy match)"],
         "No qiskit.scheduler import in the client."),
    33: ("unaffected", [],
         ["pylocate reports the same 16 call sites as BC 32; ast_context shows QuantumCircuit receivers; test errors say 'QuantumCircuit' object"],
         "No Instruction.qasm() or Gate.qasm() call exists; the call sites are QuantumCircuit.qasm() and are repaired under BC 32."),
    34: ("unaffected", [],
         ["pylocate reports the same call sites as BC 32; receivers are QuantumCircuit objects, not registers"],
         "No QuantumRegister.qasm() or ClassicalRegister.qasm() call exists; the call sites are repaired under BC 32."),
    58: ("unaffected", [],
         ["grep_locate text hit at wire_cutter.py:35 is `from qiskit.transpiler.passes import RemoveBarriers` (fuzzy match)"],
         "No PassManager.passes() or StagedPassManager.passes() call."),
    78: ("unaffected", [],
         ["pylocate: test_reconstruction.py:176 transpile(c, backend=AerSimulator()) on circuits from QASM with only h/cx/sdg/x/s gates"],
         "No control-flow circuits, so the level-1 Sabre/swap change does not apply."),
    79: ("unaffected", [],
         ["sandbox probe: AerSimulator().coupling_map is None (exec_seq 9); no coupling map means no VF2 layout search"],
         "The VF2 max_trials cap cannot change the layout here, since no layout search runs."),
    80: ("unaffected", [],
         ["pylocate: test_reconstruction.py:176 passes one circuit and one backend, no lists"],
         "No list broadcasting to transpile."),
    81: ("unaffected", [],
         ["grep: no `reset` in client source; the QASM fixtures in test_reconstruction.py contain no reset; measure_all adds none"],
         "No leading resets exist in the transpiled inputs, so the disabled RemoveResetInZeroState cannot change the output. RequireInfoFlag was true; resolved from the inputs, not from a migration."),
    93: ("environment_checked", [],
         ["sandbox: Python 3.10.22 (exec_seq 9 version probe); Dockerfile base python:3.8-slim-buster also satisfies >=3.8"],
         "Python >=3.8 holds. The Dockerfile was not changed."),
    94: ("environment_checked", ["requirements.txt"],
         ["lock /locks/new.txt pins symengine==0.11.0; install output (exec_outputs/main-0002.txt) has no build markers"],
         "symengine>=0.11 is hard-required by qiskit 1.0.2. The client declared symengine==0.9.2, which cannot resolve with qiskit 1.0.2, so the declaration is now symengine==0.11.0 (the locked version)."),
    95: ("environment_checked", [],
         ["lock pins rustworkx==0.14.2; sandbox install succeeded"],
         "rustworkx>=0.14 is satisfied by the locked version. The client does not declare rustworkx directly."),
    96: ("environment_checked", [],
         ["requirements.txt: numpy~=1.23.5 (<2); lock pins numpy==1.23.5"],
         "numpy<2 is satisfied by the declaration and the lock."),
    97: ("environment_checked", [],
         ["grep: the client imports no psutil"],
         "The client does not depend on psutil through Qiskit; no change."),
    98: ("environment_checked", [],
         ["install output (exec_outputs/main-0002.txt) has no build markers (0 matches for Building/Compiling/cmake/rustc/sdist); install used wheels"],
         "No source build of Qiskit occurred, so Rust 1.70 is not needed here."),
    99: ("environment_checked", [],
         ["grep: the client calls no plot_gate_map, plot_coupling_map, plot_error_map or plot_circuit_layout"],
         "graphviz not needed by this client."),
    100: ("environment_checked", [],
          ["requirements.txt declares no toqm or bip-mapper extras; grep finds no use"],
          "Not used by the client."),
    101: ("environment_checked", [],
          ["sandbox: uname -m = x86_64, Python 3.10.22, linux"],
          "The sandbox is not a 32-bit platform below Python 3.10."),
}

for bc_id, e in entries.items():
    if bc_id in decisions:
        status, files, evidence, notes = decisions[bc_id]
        e["status"] = status
        e["changed_files"] = files
        e["evidence"] = evidence
        e["notes"] = notes
    elif e["hit_count"] == 0:
        e["status"] = "not_found"
        e["changed_files"] = []
        e["evidence"] = ["pylocate complete run: 0 hits; grep_locate --scope all: 0 hits"]
        e["notes"] = "Not present in the client."
    else:
        raise SystemExit(f"BC {bc_id} has hits but no decision")

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "failed",
    "commands": [
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider",
            "status": "failed",
            "exec_seq": 14,
        }
    ],
}
report["entries"] = [entries[k] for k in sorted(entries)]
json.dump(report, open(REPORT, "w"), indent=2)
print("entries:", len(report["entries"]))
