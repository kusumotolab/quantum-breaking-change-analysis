import json
import sys

REPORT = sys.argv[1]
VALIDATION_CMD = (
    "cd /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE && "
    "python /tools/nb2py.py /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/"
    "3_Hydrogen_Molecule_geometry_with_VQE.ipynb /tmp/nb.py && python /tmp/nb.py"
)
NOT_FOUND = "locator: 0 hits; text grep of client for the names: 0 matches"

notebook3 = "examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb"
dispositions = {
    0: ("not_found", [], [NOT_FOUND, "grep QNodeCollection|pennylane.collections: only stdlib `from collections import Counter`"],
        "Client never uses qml.QNodeCollection or pennylane.collections."),
    1: ("not_found", [], [NOT_FOUND], "No qml.op_sum use."),
    2: ("not_found", [], [NOT_FOUND, "grep qml.map: none; the `map(` hits are Python builtins"],
        "No qml.map use."),
    3: ("not_found", [], [NOT_FOUND], "No sparse_hamiltonian use."),
    4: ("repaired", [notebook3],
        ["locator hit: notebook 3 cell 40 line 84, `ref pennylane.grouping` (confidence high)",
         "baseline validation before edit failed: AttributeError: module 'pennylane' has no attribute 'grouping' (stage2/baseline_validation.log)",
         "after edit: validation passed exec_seq 8; log contains 'Number of qubit-wise commuting groups: 5' (stage2/validation.log)",
         "library v0.31.0 pennylane/pauli/__init__.py exports group_observables (BC evidence)"],
        "Replaced qml.grouping.group_observables with qml.pauli.group_observables (module mapping from the 0.31.0 changelog). Dependency bump of pennylane in environment.yml (==0.31.0) and examples/hybrid_jobs/6_QNSPSA_optimizer_with_embedded_simulator/source_scripts/requirements.txt (==0.31.0) is the policy update, not a BC repair."),
    5: ("not_found", [], [NOT_FOUND], "has_unitary_generator_types is not referenced."),
    6: ("not_found", [], [NOT_FOUND, "grep has_unitary_generator: 0 files"], "Attribute membership not referenced."),
    7: ("not_found", [], [NOT_FOUND, "grep ExecutionConfig: 0 files"], "Experimental ExecutionConfig not used."),
    8: ("not_found", [], [NOT_FOUND, "grep ExecutionConfig: 0 files"], "ExecutionConfig constructor not called."),
    9: ("not_found", [], [NOT_FOUND,
                          "grep .data in files mentioning pennylane: only examples/hybrid_jobs/5_Parallelize_training_for_QML/qml_script/helper_funs.py:22,32 (custom dataset class attribute, not Operator.data)"],
        "No Operator/Tensor .data use."),
    10: ("unaffected", [],
         ["locator hits: 4 (notebook 0 cell 21 line 18; notebook 4 cell 9 lines 45-46 printed; notebook 4 cell 15 line 101, ghz_drawer never invoked)",
          "sandbox check (stage2/show_matrices_check.log, seq 6): draw output identical with show_matrices=False vs default for RX/RY/CNOT circuit, BitFlip and DepolarizingChannel circuits, and QubitChannel(Kraus) circuit",
          "sandbox check (stage2/show_matrices_recheck.log, seq 7): default is show_matrices=True in 0.31.0; matrix output appears only for QubitUnitary, not for QubitChannel"],
         "Default change exists, but none of the 4 hit calls changes its output (no QubitUnitary in those circuits), so no edit. Pass show_matrices=False only if a QubitUnitary is added to these circuits."),
    11: ("not_found", [], [NOT_FOUND, "grep pulse_generator|stoch_pulse_grad: 0 files"], "Pulse gradients not used."),
    12: ("unaffected", [],
         ["locator: 0 hits",
          "text grep: argnum= appears only in notebook 6 cells as qml.grad(..., argnum=0) (4 calls); the notebook never uses jax"],
         "The argnum guard fires only under the jax interface, and these calls use the default autograd interface."),
    13: ("not_found", [], [NOT_FOUND, "grep DiagonalQubitUnitary: 0 files"], "Not used."),
}

with open(REPORT, encoding="utf-8") as fh:
    report = json.load(fh)

by_id = {e["bc_id"]: e for e in report["entries"]}
assert sorted(by_id) == list(range(14)), sorted(by_id)
for bc_id, (status, changed, evidence, notes) in dispositions.items():
    entry = by_id[bc_id]
    entry["status"] = status
    entry["changed_files"] = changed
    entry["evidence"] = evidence
    entry["notes"] = notes

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": VALIDATION_CMD, "status": "passed", "exec_seq": 8},
    ],
}

with open(REPORT, "w", encoding="utf-8") as fh:
    json.dump(report, fh, indent=2)
    fh.write("\n")
print("wrote", REPORT)
