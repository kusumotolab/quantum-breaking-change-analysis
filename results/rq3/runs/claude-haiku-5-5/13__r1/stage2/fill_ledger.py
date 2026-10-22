"""Fill the Stage-2 repair ledger with per-BC dispositions (scratch script, stage2 dir only)."""
import json
import sys

SD = sys.argv[1]
REPORT = f"{SD}/repair_report.json"
BC = json.load(open(f"{SD}/../stage1/bc_final_list.json"))["breaking_changes"]
LOC = json.load(open(f"{SD}/locate-run.json"))["hits_per_bc"]

W = "paulicirq"
CHANGED_40 = [
    f"{W}/op_tree.py",
    f"{W}/gates/gate_block.py",
    f"{W}/gates/general_rotation.py",
    f"{W}/gates/pauli_exp_gates.py",
    f"{W}/linear_combinations.py",
    f"{W}/utils/_cirq.py",
]

EVIDENCE_40 = [
    "cirq 0.13.1 installed in sandbox: protocols/resolve_parameters.py:51 "
    "`_resolve_parameters_(self, resolver, recursive: bool)`; :184 `getter(param_resolver, recursive)`",
    "pytest before the change: TypeError: _resolve_parameters_() takes 2 positional arguments but 3 were given",
    "grep `def _resolve_parameters_` in client: 7 definitions in 6 files",
]

entries = {}


def put(bc_id, status, hits, changed=(), evidence=(), notes=""):
    entries[bc_id] = {
        "bc_id": bc_id,
        "status": status,
        "hit_count": hits,
        "changed_files": list(changed),
        "evidence": list(evidence),
        "notes": notes,
    }


for b in BC:
    i = b["Id"]
    targets = ", ".join(t["fqn"] for t in b["Changed_object"].get("targets", []))
    if b["Changed_object"]["type"] == "environment":
        continue
    hits = LOC.get(str(i), 0)
    if hits == 0:
        put(i, "not_found", 0,
            evidence=["py_locate run complete=true, 0 hits for this BC (locate-run.json hits_per_bc)"],
            notes=f"No locatable use of {targets} in the client.")

put(8, "unaffected", int(LOC["8"]),
    evidence=[
        "13 resolve_parameters call sites (locations.json, pattern 8) all pass 2 args; default recursive=True keeps them unchanged",
        "cirq 0.13.1 resolve_parameters.py:184 protocol passes recursive=True by default",
    ],
    notes="Calls keep working for ordinary inputs (BC adaptation). No client code builds self-referencing "
          "parameters, so the RecursionError path is not reached. The protocol-method signature part of the "
          "change is recorded under BC 40. The int->float and alphabetisation changes are not verified against "
          "v0.8.2 behaviour (RequireInfo), so this is 'unaffected' by the BC's own adaptation, not a numerical check.")

put(12, "manual", int(LOC["12"]),
    changed=[],
    evidence=[
        "paulicirq/utils/_tf.py:72 cirq.subwavefunction(...) inside substates()",
        "tests/utils_test.py SubstatesTest::test_direct_product, test_entangled_state fail: AttributeError (validation cmd 2)",
        "cirq 0.13.1: subwavefunction absent (probe: hasattr(cirq, 'subwavefunction') == False)",
    ],
    notes="No upstream replacement is named for subwavefunction (BC RequireInfo). Re-implementing it would be "
          "an invented migration, so the call site is left unchanged. The stage is NOT complete: the human "
          "must decide the replacement semantics (keep_indices + atol product-state extraction) or drop substates().")

put(17, "repaired", int(LOC["17"]),
    changed=[f"{W}/gates/hadamard_test_gate.py", f"{W}/gates/overlap_test_gate.py", f"{W}/gates/swap_test_gate.py"],
    evidence=[
        "cirq 0.13.1: cirq.Result exists (cirq.study.result.Result); cirq.TrialResult absent",
        "cirq 0.13.1 Result has a `measurements` property; the client only reads run_result.measurements",
        "validation cmd 2 runs tests/gates_test/hadamard_test.py, overlap_test.py, swap_test.py (positional args)",
    ],
    notes="Import and annotations renamed TrialResult -> Result (BC Adaptation). The string literal "
          "'...in the TrialResult, which is {}' in overlap_test_gate.py is a message, not an API reference; left as is. "
          "cirq.SimulationTrialResult (op_tree.py, a test type comment) still exists in 0.13.1 and is untouched.")

put(20, "unaffected", int(LOC["20"]),
    evidence=[
        "86 rx/ry/rz call sites; cirq 0.13.1 Rx/Ry/Rz subclass XPowGate/YPowGate/ZPowGate",
        "grad.py:48,61,74 and universal_gate_set.py:8-10 use isinstance(..., XPowGate|YPowGate|ZPowGate): still True for Rx/Ry/Rz",
        "grep: no `type(...) is`, repr or JSON comparison on the gate returned by rx/ry/rz",
    ],
    notes="Adaptation needed only for exact-type checks, none present. Diagnostic run with a final_state shim "
          "(not part of validation, client files untouched) passed the grad, linear-combination and gate tests that "
          "exercise these gates.")

put(31, "repaired", int(LOC["31"]),
    changed=[f"{W}/utils/_cirq.py"],
    evidence=[
        "cirq 0.13.1: cirq.measurement_key absent; measurement_key_name(val, default) returns the single key",
        "validation cmd 2: tests that reach get_all_measurement_keys pass after the change",
    ],
    notes="cirq.measurement_key(op) -> cirq.measurement_key_name(op), same single-key semantics (returns str).")

put(40, "repaired", 0,
    changed=CHANGED_40,
    evidence=EVIDENCE_40,
    notes="Environment-type BC; not locatable by the AST locator (targets are method definitions, not call sites). "
          "Found by the failing test run and a grep for `def _resolve_parameters_`. Each protocol method now takes "
          "`recursive: bool = True` and forwards it to value_of / resolve_parameters / resolve_scalar / "
          "_resolve_parameters_of_term. Recursive resolution is the default, so pre-upgrade behaviour is preserved. "
          "Locator gap for Stage 1: BC 8's targets do not include the protocol method definitions.")

ENV_NOTES = {
    37: ("No pre-0.11 `cirq` distribution in the rebuilt venv (uv pip list: cirq-core 0.13.1, cirq-google 0.13.1 only). "
         "The lock does not install the `cirq` metapackage; `import cirq` resolves through cirq-core. "
         "requirements.txt and setup.py now declare cirq==0.13.1 (policy update), which the lock does not install as a "
         "distribution. Mismatch to review."),
    38: "grep for `_channel_` / `_kraus_` in the client: no use.",
    39: "grep for `_measurement_key_` / `_measurement_keys_`: no definitions in the client.",
    41: ("`circuit_prepend_of_state{1,2} += cirq.I(q)` (layers/swaptest.py:212,218) changes moment packing only, "
         "not the operations or unitary. No code indexes moments. layers_test is not in the declared validation, "
         "so this is a reasoned check, not a test result."),
    42: "No CliffordSimulator use in the client.",
    43: ("No controlled-gate diagram-text assertions in the tests. The client's own diagram_info methods are not affected. "
         "pauli_exp_gates_test diagram test is in the declared validation and passes."),
    44: "No step results or log_of_measurement_results use in the client (grep StepResult, .step(, simulate_moment_steps).",
    45: "No cirq.google / cirq_google use in the client.",
}
for i, n in ENV_NOTES.items():
    put(i, "repaired" if i == 40 else "environment_checked", 0, notes=n)

ledger = json.load(open(REPORT))
ids = {b["Id"] for b in BC}
for e in ledger["entries"]:
    if e["bc_id"] in entries:
        e.update(entries[e["bc_id"]])
    else:
        raise SystemExit(f"no disposition for BC {e['bc_id']}")
missing = ids - {e["bc_id"] for e in ledger["entries"]}
assert not missing, missing

ledger["extra_install_commands"] = []
json.dump(ledger, open(REPORT, "w"), indent=2)
print("entries:", len(ledger["entries"]), "statuses:",
      sorted({e["status"] for e in ledger["entries"]}))
