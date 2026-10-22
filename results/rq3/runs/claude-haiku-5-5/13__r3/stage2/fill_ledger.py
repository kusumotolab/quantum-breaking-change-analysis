import json
import sys

path = sys.argv[1]
report = json.load(open(path))

NOT_FOUND_EVIDENCE = (
    "locator (complete run, 0 hits); textual search of client *.py found no use of the names"
)

ENTRIES = {
    0: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE, "no _channel_/_has_channel_ hooks in client"],
        notes="cirq.channel / cirq.has_channel not used by the client.",
    ),
    1: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="SupportsChannel not used by the client.",
    ),
    2: dict(
        status="repaired",
        changed_files=["paulicirq/utils/_cirq.py"],
        evidence=[
            "locator hit paulicirq/utils/_cirq.py:15 (cirq.measurement_key(op)), confidence high",
            "sandbox probe (cirq-core 0.13.1): cirq.measurement_key_name exists with signature (val, default); top-level cirq.measurement_key is not bound",
        ],
        notes="cirq.measurement_key(op) -> cirq.measurement_key_name(op); both return the key as str for a keyed op.",
    ),
    3: dict(
        status="repaired",
        changed_files=[
            "paulicirq/gates/hadamard_test_gate.py",
            "paulicirq/gates/overlap_test_gate.py",
            "paulicirq/gates/swap_test_gate.py",
        ],
        evidence=[
            "locator hits: hadamard_test_gate.py:4,82; overlap_test_gate.py:6,76; swap_test_gate.py:4,100",
            "sandbox probe (cirq-core 0.13.1): cirq.Result exists, hasattr(cirq, 'TrialResult') is False",
        ],
        notes="from cirq import TrialResult -> from cirq import Result, and the run_result annotations changed to Result. The error string 'in the TrialResult' in overlap_test_gate.py:92 is message text, left unchanged.",
    ),
    4: dict(
        status="manual",
        changed_files=[],
        evidence=[
            NOT_FOUND_EVIDENCE + " for the four class names",
            "sandbox probe (cirq-core 0.13.1): StateVectorTrialResult has final_state_vector and no final_state",
        ],
        notes=(
            "The four wavefunction class names are not used by the client. The replacement's member "
            "final_state is gone, and the client reads it at paulicirq/linear_combinations.py:161 and "
            "tests/utils.py:66,68 and tests/gates_test/pauli_exp_gates_test.py:168,174,175,218. "
            "Failing: GateBlockTest.test_on, LinearSymbolicDictTest.test_simulate_lco, "
            "PauliWordExpGateTest.test_simulate, GlobalPhaseGateTest.test_symbolic_gate. "
            "No located pattern covers this member and the BC does not list it (members were not diffed), "
            "so it is not edited here. Rename to final_state_vector is what cirq 0.13.1 exposes, but the "
            "change needs a decision and a Stage-1 BC entry."
        ),
    ),
    5: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="cirq.final_wavefunction not used by the client.",
    ),
    6: dict(
        status="manual",
        changed_files=["paulicirq/utils/_tf.py"],
        evidence=[
            "locator hit paulicirq/utils/_tf.py:72 (cirq.subwavefunction), confidence high",
            "sandbox probe (cirq-core 0.13.1): cirq.sub_state_vector(state_vector, keep_indices, *, default, atol)",
            "EntangledStateError is a subclass of ValueError (checked in sandbox)",
        ],
        notes=(
            "cirq.subwavefunction -> cirq.sub_state_vector applied (first argument is already positional). "
            "Remaining failure: tests/utils_test.py::SubstatesTest::test_entangled_state asserts the old "
            "message 'Input wavefunction could not be factored into pure state over indices [1]'; cirq 0.13.1 "
            "raises EntangledStateError 'Input state vector could not be factored ...'. The assertion "
            "text is not weakened or edited here: it needs the owner's decision."
        ),
    ),
    7: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="cirq.validate_normalized_state not used by the client.",
    ),
    8: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="cirq.wavefunction_partial_trace_as_mixture not used by the client.",
    ),
    9: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="cirq.has_mixture_channel / cirq.mixture_channel not used by the client.",
    ),
    10: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="cirq.QFT not used by the client.",
    ),
    11: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="plot_state_histogram not used by the client.",
    ),
    12: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="cirq.vis.heatmap.relative_luminance not used by the client.",
    ),
    13: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="CliffordTableau not used by the client.",
    ),
    14: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="xmon_device_to_graph not used by the client.",
    ),
    15: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="calculate_quantum_volume not used by the client.",
    ),
    16: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="transform_qubits not used by the client.",
    ),
    17: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="von_neumann_entropy not used by the client.",
    ),
    18: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="cirq.Heatmap not used by the client.",
    ),
    19: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE + " (two_qubit_op_factory, random_rotations_between_grid_interaction_layers_circuit)"],
        notes="Client does not call the experiments helper whose default changed.",
    ),
    20: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "locator: 86 hits on cirq.rx/ry/rz, all calls that construct gates",
            "isinstance checks against XPowGate/YPowGate/ZPowGate (paulicirq/gates/universal_gate_set.py:8-10) still hold: Rx/Ry/Rz subclass them (BC evidence, common_gates.py:285)",
            "no exact-type checks (type(g) is ..., type(g) == ...) on rotation gates found in client *.py",
        ],
        notes="The BC requires a change only for exact-type checks; none exist in the client. No declared-suite failure is attributed to this change.",
    ),
    21: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="cirq.approx_eq not used by the client.",
    ),
    22: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE + " (run / run_sweep / gate_set on cirq.google.Engine)"],
        notes="No cirq.google Engine use; the gate_set matches are local names.",
    ),
    23: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="is_native_xmon_gate / pack_results / unpack_results not used by the client.",
    ),
    24: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE + " (.qubits reads found are on Operations and sets)"],
        notes="No PauliString.qubits order dependence found; the .qubits reads are on operations and used as sets.",
    ),
    25: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="No subclass of SimulatesIntermediateState in the client.",
    ),
    26: dict(
        status="not_found",
        changed_files=[],
        evidence=[NOT_FOUND_EVIDENCE],
        notes="CliffordState not used by the client.",
    ),
    27: dict(
        status="environment_checked",
        changed_files=[],
        evidence=[
            "/venv built with uv venv --clear and the declared install commands (not an in-place upgrade)",
            "sandbox.py version: cirq-core 0.13.1 at /venv/lib/python3.7/site-packages/cirq/__init__.py",
        ],
        notes="Environment built fresh; no cirq 0.8.2 install was upgraded in place.",
    ),
}

by_id = {e["bc_id"]: e for e in report["entries"]}
assert set(by_id) == set(ENTRIES), (sorted(by_id), sorted(ENTRIES))
for bc_id, values in ENTRIES.items():
    by_id[bc_id].update(values)
json.dump(report, open(path, "w"), indent=2)
print("entries filled:", len(ENTRIES))
