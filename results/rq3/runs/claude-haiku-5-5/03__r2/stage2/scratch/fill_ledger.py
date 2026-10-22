import json
import sys

REPORT = sys.argv[1]
r = json.load(open(REPORT))
pre = json.load(open(sys.argv[2]))
hits = {2: 27, 8: 34, 9: 1, 13: 1}
ENV_NOTE = (
    "Sandbox runs Python 3.12.15 (satisfies >=3.9). pyproject.toml:32 still declares "
    "requires-python >=3.8, <3.13, which admits 3.8; left unchanged in this stage."
)
NOT_FOUND = "Complete AST locate run (locate-run.json, complete=true) found no use of this API in the client."
IMPORT_GAP = (
    "Blocks every validation command: substitute_node_with_dag.py imports the private helpers "
    "_additional_wires and _may_have_additional_wires from qiskit.dagcircuit.dagcircuit, which are absent in 1.3.1 "
)

dispo = {
    0: ("environment_checked", ENV_NOTE, ["sandbox: python 3.12.15 in /venv"]),
    1: ("not_found", NOT_FOUND, []),
    2: ("blocked",
        "27 transpile() hits, almost all in tests/. Whether qubits_initially_zero matters depends on the "
        "circuits, which only the validation run can show. Validation cannot be collected: " + IMPORT_GAP +
        "(see BC 23). Not edited.",
        ["stage2/locations.json (pattern_id 2)", "stage2/logs/val3.txt"]),
    3: ("not_found", NOT_FOUND, []),
    4: ("not_found", NOT_FOUND, []),
    5: ("not_found", NOT_FOUND, []),
    6: ("not_found", NOT_FOUND, []),
    7: ("not_found", NOT_FOUND, []),
    8: ("blocked",
        "34 hits: HighLevelSynthesis construction in plugins/state_preparation.py:33,65 and transpile() calls in "
        "tests/. The BC changes output (no re-synthesis of already-supported instructions), not the signature. "
        "Whether any test depends on that output needs the validation run, which cannot be collected: " +
        IMPORT_GAP + "(see BC 23). Not edited.",
        ["stage2/locations.json (pattern_id 8)", "stage2/logs/val3.txt"]),
    9: ("unaffected",
        "Only hit is local/patch/substitute_node_with_dag.py:125 (low, untraced). The receiver is input_dag, a "
        "DAGCircuit, not a QuantumCircuit; DAGCircuit.copy_empty_like exists in 1.3.1 and is a different API from "
        "the one BC 9 describes. Not edited.",
        ["sandbox probe seq=14: DAGCircuit.copy_empty_like present in 1.3.1"]),
    10: ("not_found", NOT_FOUND, []),
    11: ("not_found", NOT_FOUND, []),
    12: ("not_found", NOT_FOUND, []),
    13: ("repaired",
        "plugins/state_preparation.py:259 wrote node.op on a node from dag.op_nodes(). In 1.3.1 that assignment "
        "does not reach the DAG (probe: False). Replaced with new_op = node.op.replace_blocks(...) followed by "
        "dag.substitute_node(node, new_op), as the BC's adaptation says. Probe seq=16 confirmed substitute_node "
        "applies the new op. The file cannot be imported yet (see BC 23), so tests have not exercised this edit.",
        ["sandbox probe seq=14: node.op assignment not applied to dag", "sandbox probe seq=16: substitute_node applied"]),
    14: ("not_found", NOT_FOUND, []),
    15: ("not_found", NOT_FOUND, []),
    16: ("not_found", NOT_FOUND, []),
    17: ("not_found", NOT_FOUND, []),
    18: ("not_found", NOT_FOUND, []),
    19: ("not_found", NOT_FOUND, []),
    20: ("not_found", NOT_FOUND, []),
    21: ("not_found", NOT_FOUND, []),
    22: ("not_found", NOT_FOUND, []),
    23: ("not_found",
        NOT_FOUND + " Stage-1 gap: substitute_node_with_dag.py imports _additional_wires and "
        "_may_have_additional_wires from qiskit.dagcircuit.dagcircuit. Neither name exists in the installed 1.3.1 "
        "package, and no BC in the list covers them. This is the import error that blocks every validation command. "
        "Not repaired: the 1.2.4 bodies are not available in this stage (GitHub access is refused here).",
        ["stage2/logs/val1.txt", "stage2/logs/val3.txt"]),
    24: ("not_found", NOT_FOUND, []),
    25: ("not_found", NOT_FOUND, []),
    26: ("not_found", NOT_FOUND, []),
    27: ("not_found", NOT_FOUND, []),
    28: ("not_found", NOT_FOUND, []),
}
changed = {13: ["qiskit_alice_bob_provider/plugins/state_preparation.py"]}

for e in r["entries"]:
    status, notes, evidence = dispo[e["bc_id"]]
    e["status"] = status
    e["hit_count"] = hits.get(e["bc_id"], 0)
    e["changed_files"] = changed.get(e["bc_id"], [])
    e["evidence"] = [f"stage2/locate-run.json: hits_per_bc[{e['bc_id']}]={e['hit_count']}"] + evidence
    e["notes"] = notes

r["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": c, "status": "failed", "exec_seq": seq}
        for c, seq in zip(pre["validation_commands"], [23, 24, 25])
    ],
}
r["extra_install_commands"] = []
json.dump(r, open(REPORT, "w"), indent=2)
print("entries:", len(r["entries"]), "statuses:", sorted({e["status"] for e in r["entries"]}))
