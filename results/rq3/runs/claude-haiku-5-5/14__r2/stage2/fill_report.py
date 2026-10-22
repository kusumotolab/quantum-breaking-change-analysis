"""Fill the Stage-2 repair ledger: per-BC dispositions, extra installs, validation record.

Only repair_report.json in the stage2 directory is written. The validator
(repair_report.py validate) checks these entries against the sandbox log.
"""
import json
import sys

STATE = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/14__r2/stage2"
REPORT = STATE + "/repair_report.json"
HYDRO = "examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb"
GETTING = "examples/pennylane/0_Getting_started/0_Getting_started.ipynb"
NOISY = ("examples/pennylane/4_Simulation_of_noisy_quantum_circuits_on_Amazon_Braket_with_PennyLane/"
         "4_Simulation_of_noisy_quantum_circuits_on_Amazon_Braket_with_PennyLane.ipynb")
LOCATE = "locate-run.json (py_locate complete run, 0 hits for this BC)"
POST = "locate-post-edit-run.json (complete re-run on the edited tree, 0 hits)"
TEXT = "grep-all-run.json (text recall over all 121 files)"
NOT_FOUND = ("No import-resolved hit: " + LOCATE + ". Repo-wide text search (" + TEXT + ") shows no "
             "matching API use. ")

ENTRIES = {
    0: ("not_found", 0, [], [NOT_FOUND + "No sparse_hamiltonian reference anywhere in the client."],
        "qml.utils.sparse_hamiltonian is not used."),
    1: ("not_found", 0, [], [NOT_FOUND + "Text-only hits for 'collections' and 'map' are the stdlib "
                             "`from collections import Counter` and the builtin `map(tuple, s)`, "
                             "not pennylane names."],
        "qml.collections / qml.QNodeCollection / qml.map are not used."),
    2: ("not_found", 0, [], [NOT_FOUND + "No op_sum reference."],
        "qml.op_sum is not used."),
    3: ("repaired", 1, [HYDRO],
        ["Hit: " + HYDRO + " cell 40 line 1 (notebook line 538): qml.grouping.group_observables(h.ops, h.coeffs).",
         "Baseline validation (before edit) failed: AttributeError: module 'pennylane' has no attribute 'grouping' (sandbox seq 5).",
         "Repair: qml.grouping.group_observables -> qml.pauli.group_observables (Adaptation_method).",
         POST],
        "Edited with a raw-text replacement (JSON stays valid; outputs untouched). The validation run "
        "passed after this edit (sandbox seq 8), which exercises qml.pauli.group_observables on pennylane 0.31.0. "
        "environment.yml pennylane==0.30.0 -> pennylane==0.31.0 under the update policy (see BC 11 notes for the other manifest note)."),
    4: ("unaffected", 0, [], [
            "The gradient-transform patterns (qml.gradients.param_shift / finite_diff / ... with argnum) have 0 hits in " + LOCATE + ".",
            "The only argnum uses are qml.grad(..., argnum=0) in examples/pennylane/6_Adjoint_gradient_computation/"
            "6_Adjoint_gradient_computation.ipynb (lines 259, 433, 677, 751). qml.grad is the autograd wrapper, not a "
            "gradient transform, and the notebook does not use the Jax interface (grep -i jax: no matches).",
        ],
        "The BC applies only to gradient transforms under Jax. Those qml.grad calls are not affected and were not edited."),
    5: ("not_found", 0, [], [NOT_FOUND + "The text hit on 'metric_tensor' (examples/hybrid_jobs/6_QNSPSA) is "
                             "self.metric_tensor, an attribute of the optimizer class, not a call to qml.metric_tensor."],
        "No qml.metric_tensor call with argnum."),
    6: ("not_found", 0, [], [NOT_FOUND + "No class derives from pennylane.devices.experimental.Device. The text hits "
                             "are Braket or local Device names (qaoa_algorithm.py has no pennylane import of Device)."],
        "No experimental Device subclass in the client."),
    7: ("not_found", 0, [], [NOT_FOUND + "No ExecutionConfig reference. The text hits on '.shots' in "
                             "Using_the_tensor_network_simulator_TN1.ipynb and qcbm.py are unrelated attributes."],
        "ExecutionConfig.shots is not read by the client."),
    8: ("not_found", 0, [], [NOT_FOUND + "No ExecutionConfig constructor call."],
        "ExecutionConfig(shots=...) is not used."),
    9: ("not_found", 0, [], [NOT_FOUND + "No qml.CY or pennylane.ops.qubit import. The text hit in "
                             "examples/advanced_circuits_algorithms/Quantum_Amplitude_Amplification/utils_circuit.py:124 "
                             "is the string comparison op_name == \"CY\"."],
        "CY is not imported from the qubit modules."),
    10: ("not_found", 0, [], [NOT_FOUND + "No DiagonalQubitUnitary reference."],
         "DiagonalQubitUnitary.decomposition is not used."),
    11: ("repaired", 4, [GETTING, NOISY],
         ["Hits (qml.draw with no show_matrices argument, call pennylane.draw): " + GETTING + " cell 21 line 2 (notebook line 209); "
          + NOISY + " cell 9 lines 13, 14 (notebook lines 211, 212) and cell 15 line 4 (notebook line 362).",
          "Adaptation_method: pass show_matrices=False to keep the pre-0.31 output (matrices are not printed).",
          "Repair: qml.draw(x) -> qml.draw(x, show_matrices=False) at the 4 hits.",
          POST],
         "The 0_Getting_started and noisy-simulation notebooks are not part of the validation command; the edits "
         "were checked for valid notebook JSON (json.loads), not run. The 3_Hydrogen notebook has no qml.draw call."),
    12: ("not_found", 0, [], [NOT_FOUND + "Text hits on '.data' are torch Dataset attributes "
                              "(hybrid_jobs/5 helper_funs.py, train_*.py) and class fields, not pennylane Operator.data."],
         "No Operator.data read through a pennylane operator."),
    13: ("not_found", 0, [], [NOT_FOUND + "No pulse gradient (stoch_pulse_grad) reference."],
         "No stochastic pulse parameter-shift applied to a QNode."),
    14: ("not_found", 0, [], [NOT_FOUND + "No has_unitary_generator reference."],
         "No use of has_unitary_generator."),
    15: ("not_found", 0, [], [NOT_FOUND + "No has_unitary_generator_types reference."],
         "No use of has_unitary_generator_types."),
}

EXTRA = []  # no extra installs needed: the locked environment provides every import the client uses

VALIDATION = [
    {
        "command": ("cd /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE && python /tools/nb2py.py "
                    "/w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb "
                    "/tmp/nb.py && python /tmp/nb.py"),
        "status": "passed",
        "exec_seq": 8,
    },
]


def main():
    with open(REPORT, encoding="utf-8") as f:
        report = json.load(f)
    by_id = {e["bc_id"]: e for e in report["entries"]}
    if set(by_id) != set(ENTRIES):
        print("BC id set mismatch:", sorted(by_id), file=sys.stderr)
        return 1
    for bc_id, (status, hits, files, evidence, notes) in ENTRIES.items():
        entry = by_id[bc_id]
        entry.update({
            "status": status,
            "hit_count": hits,
            "changed_files": files,
            "evidence": evidence,
            "notes": notes,
        })
    report["extra_install_commands"] = EXTRA
    report["validation"] = {"overall": "passed", "commands": VALIDATION}
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print("wrote", REPORT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
