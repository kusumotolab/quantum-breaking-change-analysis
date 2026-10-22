import json, sys
from pathlib import Path

R = Path(sys.argv[1])
rep_path = R / "stage2" / "repair_report.json"
rep = json.loads(rep_path.read_text())
pre = json.loads((R / "stage2" / "preflight.json").read_text())

by_id = {e["bc_id"]: e for e in rep["entries"]}
hits = {e["bc_id"]: e["hit_count"] for e in rep["entries"]}

NO_HIT = "locate run complete (complete=true, supplemental_required=false) with 0 hits for this BC in hits_per_bc"

repaired = {
    0: dict(
        changed_files=[
            "paulicirq/gates/hadamard_test_gate.py",
            "paulicirq/gates/overlap_test_gate.py",
            "paulicirq/gates/swap_test_gate.py",
        ],
        evidence=[
            "sandbox cirq 0.13.1: hasattr(cirq, 'TrialResult') is False; cirq.Result is cirq.study.result.Result",
            "sandbox cirq 0.13.1: Result has a 'measurements' attribute (the only member the client reads on run_result)",
            "client reads run_result.measurements at hadamard_test_gate.py:87, overlap_test_gate.py:81, swap_test_gate.py:104",
            "validation: hadamard_test, overlap_test and swap_test collect and pass (pytest seq 58)",
        ],
        notes=("Import and annotation renamed TrialResult -> Result (6 hits: 3 imports, 3 annotations). "
               "The overlap_test_gate.py ValueError message still names 'TrialResult' (a string, left unchanged). "
               "RequireInfo for member-level use is closed only for .measurements, the one member the client uses."),
    ),
    12: dict(
        changed_files=["paulicirq/utils/_tf.py"],
        evidence=[
            "sandbox cirq 0.13.1: hasattr(cirq, 'subwavefunction') is False",
            "sandbox cirq 0.13.1: sub_state_vector(state_vector, keep_indices, *, default=..., atol=1e-8)",
            "call passes the state positionally and keep_indices/atol by keyword, so no argument changes",
            "validation: tests/utils_test.py::SubstatesTest passes (seq 58)",
        ],
        notes=("cirq.subwavefunction -> cirq.sub_state_vector (1 hit). "
               "The same file also has a change not covered by any BC: @tf.autograph.experimental.do_not_convert on _substate; "
               "without it TF 2.7 autograph wraps EntangledStateError in StagingError, which breaks SubstatesTest. See the report's unlisted section."),
    ),
    16: dict(
        changed_files=["paulicirq/utils/_cirq.py"],
        evidence=[
            "sandbox cirq 0.13.1: hasattr(cirq, 'measurement_key') is False",
            "sandbox cirq 0.13.1: measurement_key_name(val, default) exists",
            "sandbox probe: cirq.measurement_key_name(cirq.measure(q0,q1,q2, key='m')) == 'm' (a measurement op has one key, so the multi-key ValueError cannot fire at the call site guarded by cirq.is_measurement)",
        ],
        notes="cirq.measurement_key(op) -> cirq.measurement_key_name(op) (1 hit).",
    ),
    26: dict(
        changed_files=[],
        evidence=[
            "all 86 hits are call sites of cirq.rx/ry/rz; none is changed",
            "sandbox cirq 0.13.1: cirq.rx(0.3) is cirq.ops.common_gates.Rx, a subclass of XPowGate (MRO includes XPowGate)",
            "no exact-type checks in the client: grep for 'type(... is|==)', '__class__' and repr-based logic finds none that test a rotation class (op_tree.py __class__ use is unrelated)",
            "isinstance dispatch on the base classes is unchanged for the subclasses: paulicirq/grad.py:48,61,74 and paulicirq/gates/universal_gate_set.py:8-10",
            "sandbox probe: op_grad of ControlledGate(rx(rad)) matches the expected LCO unitary (max abs diff 0.0)",
        ],
        notes=("rx/ry/rz return Rx/Ry/Rz subclasses at 0.13.1. The client does not check exact return types, so no call site is affected. "
               "No migration needed."),
    ),
}

for bc_id, e in by_id.items():
    if bc_id in repaired:
        e.update(status="repaired" if repaired[bc_id]["changed_files"] else "unaffected", **repaired[bc_id])
    elif hits[bc_id] == 0:
        e.update(status="not_found", changed_files=[], evidence=[NO_HIT], notes="no client location matches this BC")
    else:
        raise SystemExit(f"BC {bc_id} has hits but no disposition")

rep["extra_install_commands"] = []

rep["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": pre["validation_commands"][0], "status": "passed", "exec_seq": 50},
        {"command": pre["validation_commands"][1], "status": "passed", "exec_seq": 58},
    ],
}
rep_path.write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n")
print("entries:", len(rep["entries"]), "statuses:", {s: sum(1 for e in rep["entries"] if e["status"] == s) for s in set(e["status"] for e in rep["entries"])})
