import json
import sys

path = sys.argv[1]
report = json.load(open(path))
VALIDATION_CMD_1 = 'cd /w && python -c "import paulicirq.grad"'
VALIDATION_CMD_2 = None  # filled from preflight below

pre = json.load(open(report["preflight"]))
VALIDATION_CMD_2 = pre["validation_commands"][1]
VALIDATION_CMD_1 = pre["validation_commands"][0]

repaired = {
    2: dict(
        changed_files=["paulicirq/utils/_tf.py"],
        evidence=[
            "py_locate: utils/_tf.py:72 call 'cirq.subwavefunction' (pattern 'ref cirq.subwavefunction', high)",
            "sandbox cirq-core 0.13.1: cirq/linalg/transformations.py defines sub_state_vector (keep_indices, atol)",
        ],
        notes=(
            "Renamed the call to cirq.sub_state_vector; keep_indices/atol unchanged. "
            "Residual failure, NOT resolved: tests/utils_test.py::SubstatesTest::test_entangled_state. "
            "sub_state_vector raises EntangledStateError with 'Input state vector could not be factored "
            "into pure state over indices [1]'; the test expects ValueError with the old wording "
            "'Input wavefunction could not be factored ...', and tf.map_fn wraps the error in StagingError. "
            "This is a behaviour change beyond the rename; the test assertion was not edited."
        ),
    ),
    11: dict(
        changed_files=[
            "paulicirq/gates/hadamard_test_gate.py",
            "paulicirq/gates/overlap_test_gate.py",
            "paulicirq/gates/swap_test_gate.py",
        ],
        evidence=[
            "py_locate: 6 hits for 'ref cirq.TrialResult' (import + annotation in each of hadamard_test_gate.py, overlap_test_gate.py, swap_test_gate.py)",
            "sandbox cirq-core 0.13.1: 'from cirq import Result' imports; TrialResult absent (ImportError before the edit)",
        ],
        notes=(
            "Renamed TrialResult -> Result in the import and the run_result annotation. "
            "The word 'TrialResult' inside an error-message string in overlap_test_gate.py is text, not an API use, and was left unchanged. "
            "Those three modules are excluded by the declared validation command (deselected), so this repair is verified only by the import check."
        ),
    ),
    18: dict(
        changed_files=["paulicirq/utils/_cirq.py"],
        evidence=[
            "py_locate: utils/_cirq.py:15 call 'cirq.measurement_key' (high)",
            "BC 18 adaptation: measurement_key_name(val, default) has the same signature",
        ],
        notes=(
            "Renamed the call to cirq.measurement_key_name(op). The call sits in get_all_measurement_keys, "
            "which the deselected gate tests exercise; not independently confirmed by the declared validation."
        ),
    ),
}

not_found_note = "py_locate complete run (complete=true, supplemental_required=false): 0 hits for this BC's patterns"
for e in report["entries"]:
    bc = e["bc_id"]
    if bc in repaired:
        e.update(status="repaired", **repaired[bc])
    else:
        e.update(status="not_found", evidence=[not_found_note], notes="")

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": VALIDATION_CMD_1, "exec_seq": 15, "status": "passed"},
        {"command": VALIDATION_CMD_2, "exec_seq": 16, "status": "failed"},
    ],
}
json.dump(report, open(path, "w"), indent=2)
print("ledger written:", path)
