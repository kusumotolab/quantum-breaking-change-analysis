import json, sys

ledger_path, locate_path = sys.argv[1], sys.argv[2]
ledger = json.load(open(ledger_path))
locate = json.load(open(locate_path))
hits_per_bc = {int(k): v for k, v in locate["hits_per_bc"].items()}

NO_HIT = "locate-run.json: 0 hits for this BC's patterns"
NAMES_ABSENT = "client search for the BC's API / hook names: no matches"

repaired = {
    0: dict(
        changed_files=["paulicirq/utils/_tf.py", "tests/utils_test.py"],
        evidence=[
            "locations.json: paulicirq/utils/_tf.py:72 cirq.subwavefunction call (high, pattern 0)",
            "sandbox probe (seq 7, 10, 13): cirq.sub_state_vector(state_vector, keep_indices, *, default, atol) exists at 0.13.1; "
            "product state returns substate, entangled state raises EntangledStateError (ValueError subclass)",
            "validation seq 25: pytest passed (utils_test SubstatesTest included)",
        ],
        notes="subwavefunction -> sub_state_vector per Adaptation_method; keep_indices/atol keywords match. "
              "Two side effects, both needed for the declared test to pass: (1) under TF 2.7 autograph wrapped the cirq "
              "EntangledStateError in StagingError, so `_substate` got @tf.autograph.experimental.do_not_convert (a plain "
              "ValueError raised through map_fn was not wrapped; the cirq subclass was); (2) tests/utils_test.py regex changed "
              "from 'Input wavefunction could not be factored' to the 0.13.1 text 'Input state vector could not be factored'; "
              "the exception type (ValueError) and indices assertion are unchanged. Not verified: whether 0.8.2 subwavefunction "
              "also applied a random global phase (sub_state_vector does); 0.8.2 source is not in this sandbox.",
    ),
    5: dict(
        changed_files=["paulicirq/gates/hadamard_test_gate.py", "paulicirq/gates/overlap_test_gate.py", "paulicirq/gates/swap_test_gate.py"],
        evidence=[
            "locations.json: hadamard_test_gate.py:4,82; overlap_test_gate.py:6,76; swap_test_gate.py:4,100 (TrialResult import + annotation, high)",
            "sandbox probe seq 7: cirq.Result exists (keyword-only params, measurements); hasattr(cirq, 'TrialResult') is False at 0.13.1",
            "pre-edit validation seq 9: ImportError cannot import name 'TrialResult' from 'cirq' (the break reproduces)",
            "validation seq 25 passed; the three gate modules are imported by paulicirq.grad (seq 24)",
        ],
        notes="Import and parameter annotations renamed TrialResult -> Result (the Adaptation's replacement). The functions only read "
              ".measurements, which Result has. The declared validation deselects hadamard_test.py, overlap_test.py and swap_test.py, "
              "so these functions' behaviour is not covered by the validation run; only import is. The string 'TrialResult' in an "
              "error message (overlap_test_gate.py:92) was left unchanged; it is text, not API.",
    ),
    9: dict(
        changed_files=["paulicirq/utils/_cirq.py"],
        evidence=[
            "locations.json: paulicirq/utils/_cirq.py:15 cirq.measurement_key(op) call (high, pattern 9)",
            "sandbox probe seq 7: cirq.measurement_key_name(val, default) exists; hasattr(cirq, 'measurement_key') is False at 0.13.1",
            "validation seq 25 passed (paulicirq.utils imported by all tests)",
        ],
        notes="cirq.measurement_key(op) -> cirq.measurement_key_name(op) per Adaptation_method; both return the key string, which "
              "is what get_all_measurement_keys collects. The function's behaviour is not directly asserted by the declared tests.",
    ),
    34: dict(
        changed_files=["requirements.txt", "setup.py"],
        evidence=[
            "preflight.json: manifest declarations of cirq found (requirements.txt, setup.py) under dependency_policy update",
            "install from /locks/new.txt: cirq-core==0.13.1 and cirq-google==0.13.1 (metapackage 'cirq' not installed); version probe seq 22: cirq-core 0.13.1",
            "client search: no import of cirq.google, cirq.aqt, cirq.ionq or cirq.pasqal submodule aliases",
            "validation seq 25 passed",
        ],
        notes="Manifest declarations now admit 0.13.1 (requirements.txt cirq==0.8.2 -> cirq==0.13.1; setup.py install_requires "
              "cirq==0.5.0 -> cirq==0.13.1), which is the Adaptation's pin. The environment is the locked cirq-core/cirq-google set "
              "from /locks/new.txt, not the metapackage; `import cirq` resolves through cirq-core. The packaging-split uninstall "
              "step is not applicable to a fresh venv.",
    ),
}

environment_checked = {
    8: "client search for the _channel_ and _has_channel_ hook definitions: no matches; no client class implements the hooks.",
    10: "client search for the _measurement_key_ hook definition: no matches; no client class implements the hook.",
}

# Breaks found by validation that the BC list does not contain (no entry to hang them on) are recorded in
# stage2/unlisted_breaks.md, not in the per-BC ledger.

entries = []
for e in ledger["entries"]:
    bid = e["bc_id"]
    n = hits_per_bc.get(bid, 0)
    if bid in repaired:
        r = repaired[bid]
        e.update(status="repaired", hit_count=n, changed_files=r["changed_files"], evidence=r["evidence"], notes=r["notes"])
    elif bid in environment_checked:
        assert n == 0, (bid, n)
        e.update(status="environment_checked", hit_count=n, changed_files=[],
                 evidence=[NAMES_ABSENT], notes=environment_checked[bid])
    else:
        assert n == 0, (bid, n)
        e.update(status="not_found", hit_count=0, changed_files=[],
                 evidence=[NO_HIT, NAMES_ABSENT],
                 notes="No locator hit for this BC's patterns; no client use of the named APIs found.")
    entries.append(e)

ledger["entries"] = entries
json.dump(ledger, open(ledger_path, "w"), indent=2)
print({e["bc_id"]: e["status"] for e in entries})
