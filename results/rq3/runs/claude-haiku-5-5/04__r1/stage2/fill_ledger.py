import json
import sys

path = sys.argv[1]
report = json.load(open(path))

EV_LOCATOR = "py_locate: complete run, 0 hits (locate-run.json, hits_per_bc)"
EV_TEXT = "git grep over the client for the BC's API names: no match"
NOT_USED = f"{EV_LOCATOR}; {EV_TEXT}"

notes = {
    0: (
        "No client call to pennylane.grad. maskit/optimizers.py subclasses "
        "pennylane's GradientDescentOptimizer and only delegates to its "
        "compute_grad/apply_grad, which are library internals. The main.py run "
        "(exec_seq 15) trains 1000 steps through step_cost_and_grad and "
        "completes, so the gradient path is exercised."
    ),
    1: (
        "main.py:22 raised DeviceError 'The analytic argument has been replaced "
        "by shots=None' at baseline (sandbox seq 7, exit 1). Fixed in get_device: "
        "analytic=True -> shots=None (exact results, as before); analytic=False -> "
        "shots=1000 (the v0.14.1 default). All callers (main.py:83, :185) use the "
        "default analytic=True. Validation: exec_seq 15 (main.py) and 16 (pytest) pass."
    ),
    2: (
        "Two locator hits. main.py:22 (get_device) is repaired by passing shots "
        "explicitly, as in BC 1. tests/utils.py:8 (device helper) is unaffected: "
        "its circuit returns qml.probs only, nothing reads dev.shots, nothing "
        "samples, and v0.14.1 default.qubit was analytic=True, so results are "
        "exact before and after. Left unedited. test_ensembles.py and test_masks.py "
        "pass (exec_seq 16)."
    ),
    3: NOT_USED + ". No qml.sample / measure.sample call in the client.",
    4: NOT_USED + ". No read or write of a device .analytic attribute; only "
        "main.py get_device uses the name analytic, and that is the BC 1 call.",
    5: NOT_USED + ". No QubitDevice subclass or super().__init__ call in the client.",
    6: NOT_USED + ". No QubitDevice/Device subclass overriding expval/var/sample.",
    7: NOT_USED + ". No import of pennylane.qnodes, pennylane.variable or "
        "pennylane._queuing. The open RequireInfo (Variable replacement) does "
        "not apply, since the client does not use Variable.",
    8: NOT_USED + ". No import or attribute access under pennylane.tape.",
    9: NOT_USED + ". No enable_tape / disable_tape / tape_mode_active use.",
    10: NOT_USED + ". No pennylane.tape class import (QNode, TapeCircuitGraph, "
        "Queue, etc.).",
    11: NOT_USED + ". No random_layer / strongly_entangling_layer / entangler use. "
        "The open RequireInfo does not apply to this client.",
    12: NOT_USED + ". No to_autograd / to_tf / to_torch / unflatten / kwargs_to_numpy use.",
    13: NOT_USED + ". No ExpvalCost use (and no measure= keyword).",
    14: NOT_USED + ". No DeprecationWarning / PendingDeprecationWarning reference.",
    15: NOT_USED + ". No QubitUnitary use.",
    16: NOT_USED + ". No qchem molecular_hamiltonian use.",
    17: NOT_USED + ". No qchem meanfield use.",
    18: NOT_USED + ". No qchem read_structure use.",
}

repaired = {1: ["main.py"], 2: ["main.py"]}

for e in report["entries"]:
    bc = e["bc_id"]
    e["status"] = "repaired" if bc in repaired else "not_found"
    e["changed_files"] = repaired.get(bc, [])
    e["evidence"] = (
        ["sandbox.py exec seq 7: main.py DeviceError at baseline",
         "sandbox.py exec seq 15 (main.py) and 16 (pytest): pass after repair"]
        if bc in repaired else []
    )
    e["notes"] = notes[bc]

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": "cd /w && python /w/main.py", "exec_seq": 15, "status": "passed"},
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= "
            "tests/test_ensembles.py tests/test_masks.py",
            "exec_seq": 16,
            "status": "passed",
        },
    ],
}

json.dump(report, open(path, "w"), indent=2)
print("updated", path, "entries:", len(report["entries"]))
