import json

path = "repair_report.json"
r = json.load(open(path))
run = json.load(open("locate-run.json"))
hits_by_bc = run["hits_per_bc"]

NOT_FOUND = "locator complete (complete=true, no unparsed or star-import files); every pattern of this BC has 0 hits."

notes = {
    10: ("manual",
         ["qiskit_alice_bob_provider/plugins/state_preparation.py"],
         "Plugin HLS constructor (_get_high_level_synthesis) now passes qubits_initially_zero=False (the BC's adaptation): the plugin's pass stage initializes qubits to non-|0> states, so the 1.3.1 default is not safe there. "
         "NOT DECIDED: 28 test transpile() sites (tests/local/test_backend.py, test_scheduling.py, test_simulation.py, tests/remote/*) were not edited. Qiskit's own preset stages (qiskit/transpiler/preset_passmanagers/common.py ~470-525, builtin_plugins.py) still build HighLevelSynthesis from config.qubits_initially_zero (default True), so these calls can reach the changed default when HLS uses ancillas; whether they do depends on the runtime circuits, which was not established. "
         "OPEN: tests/local/test_backend.py::test_translation_plugin fails in the final run. It is nondeterministic across fresh processes: with the kwarg it failed 5 of 5 runs, without it 2 of 4 passed. The qubit-to-label mapping of the Initialize breakdown varies between processes (not seeded), so it is not settled whether the kwarg is the cause."),
    14: ("repaired",
         ["qiskit_alice_bob_provider/plugins/state_preparation.py",
          "qiskit_alice_bob_provider/custom_instructions.py",
          "qiskit_alice_bob_provider/local/patch/substitute_node_with_dag.py",
          "pyproject.toml"],
         "Hit state_preparation.py:259 (low-confidence ?.op write). The receiver is the loop variable of dag.op_nodes(ControlFlowOp), so the write lands on a copy in 1.3.1. Repaired to new_op = ...; dag.substitute_node(node, new_op) (the BC's adaptation). "
         "Also: the vendored qiskit_alice_bob_provider/local/patch/substitute_node_with_dag.py imported _additional_wires and _may_have_additional_wires from qiskit.dagcircuit.dagcircuit, which 1.3.1 no longer has (DAGCircuit is Rust-backed; BC 14 reference dag_circuit.rs substitute_node_with_dag). It monkeypatched DAGCircuit at import, so every import failed. The file and the monkeypatch were removed, and the native 1.3.1 DAGCircuit.substitute_node_with_dag is used. The pyproject qiskit pin was updated (see the dependency note), as its comment tied the pin to this patch. "
         "Verification limit: GitHub access is blocked in Stage 2, so the vendored else-branch fix was not compared with 1.3.1 native source. Tests covering measure_x, all_gates and conditional/control-flow paths pass in the final run."),
    9: ("manual",
         [],
         "No locator hits. Linked, unconfirmed: tests/local/test_simulation.py::test_interpolated_cat fails with 'Cannot unroll ... Instruction delay not found'. The 1.3.1 UnrollCustomDefinitions checks target.instruction_supported('delay', qargs) per qubit; transpile put the delay on physical qubit 1 under some layouts, and the processor data gives delay only for qubit 0 (InterpolatedCatProcessor.all_instructions). "
         "No listed BC covers this, so it may need Stage 1 re-mining. The fix would be a processor-model change, which the handoff does not evidence; not repaired."),
    19: ("environment_checked",
         [],
         "pyproject.toml requires-python '>=3.8, <3.13', the 3.8 and 3.9 classifiers and the CI matrix are unchanged. qiskit 1.3.1 requires Python >=3.9. The sandbox runs CPython 3.12.15, which satisfies both. "
         "Declared floor NOT changed: the supported-Python policy is a maintainer decision. Not verified on 3.8 to 3.11."),
}

for e in r["entries"]:
    bc = e["bc_id"]
    count = int(hits_by_bc.get(str(bc)) or 0)
    e["hit_count"] = count
    if bc in notes:
        status, changed, text = notes[bc]
        e["status"] = status
        e["changed_files"] = changed
        e["notes"] = text
    else:
        e["status"] = "not_found"
        e["changed_files"] = []
        e["notes"] = NOT_FOUND
    e["evidence"] = [f"stage2/locate-run.json hits_per_bc[{bc}]={count}"]

by_id = {e["bc_id"]: e for e in r["entries"]}
by_id[10]["evidence"] = [
    "stage1/bc_final_list.json BC 10 Reference",
    "stage2/locations.json: 28 transpile call hits (tests), 1 HighLevelSynthesis.__init__ hit (state_preparation.py:65)",
    "scratch probe: Initialize labels with qubits_initially_zero True vs False",
]
by_id[14]["evidence"] = [
    "stage1/bc_final_list.json BC 14 Reference",
    "stage2/locations.json: state_preparation.py:259 write ?.op",
    "stage2/pytest-final.log",
]
by_id[9]["evidence"] = ["stage2/pytest-final.log (FAILED tests/local/test_simulation.py::test_interpolated_cat)"]
by_id[19]["evidence"] = [
    "sandbox version probe: qiskit 1.3.1 on CPython 3.12.15",
    "pyproject.toml requires-python",
]

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": "cd /w/qiskit_alice_bob_provider && python /w/qiskit_alice_bob_provider/custom_instructions.py", "status": "passed", "exec_seq": 32},
        {"command": "cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors", "status": "passed", "exec_seq": 33},
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/local/test_backend.py tests/local/test_coupling_maps.py tests/local/test_instruction_durations.py tests/local/test_proc_to_qiskit.py tests/local/test_provider.py tests/local/test_quantum_errors.py tests/local/test_readout_errors.py tests/local/test_scheduling.py tests/local/test_simulation.py tests/local/test_target.py tests/plugins/test_state_preparation.py tests/processor/serialization/test_interpolation.py tests/processor/test_interpolated_cat.py tests/processor/test_logical_cat.py tests/processor/test_physical_cat.py tests/processor/test_utils.py tests/remote/test_api.py tests/remote/test_backend.py tests/remote/test_provider.py tests/remote/test_qir_to_qiskit.py tests/remote/test_version.py", "status": "failed", "exec_seq": 34},
    ],
}
json.dump(r, open(path, "w"), indent=2)
print("entries", len(r["entries"]), {e["bc_id"]: e["status"] for e in r["entries"]})
