# Fill the Stage-2 repair ledger: one disposition per BC, then the validation record.
import json
import sys

STATE = sys.argv[1]
report_path = f"{STATE}/repair_report.json"
report = json.load(open(report_path, encoding="utf-8"))
preflight = json.load(open(f"{STATE}/preflight.json", encoding="utf-8"))
exec_log = [json.loads(line) for line in open(f"{STATE}/exec_log.main.jsonl", encoding="utf-8")]

SRC_NG_PROVIDER = "src/quantum_gates/_qiskit_provider/ng_provider.py"
OPT_FILES = [
    "src/quantum_gates/_qiskit_provider/ng_backend.py",
    "src/quantum_gates/_utility/simulations_utility.py",
    "tests/qiskit_provider/test_ng_provider.py",
    "docs/tutorials/simulation_demo.py",
    "docs/tutorials/notebooks/tutorial_quantum_gates.ipynb",
    "docs/tutorials/notebooks/tutorial_qiskit_NoisyGatesProvider.ipynb",
]
TRANSPILE_SITES = (
    "pylocate hits: simulations_utility.py:140,146,267; ng_backend.py:114; "
    "tests/qiskit_provider/test_ng_provider.py:90,145; docs/tutorials/simulation_demo.py:64; "
    "tutorial_quantum_gates.ipynb cells 10,20,29,34; tutorial_qiskit_NoisyGatesProvider.ipynb cell 16"
)
VALIDATED = "declared validation run in sandbox (exec_seq 9-11), passed"

def entry(bc_id, status, changed=(), evidence=(), notes=""):
    e = next(x for x in report["entries"] if x["bc_id"] == bc_id)
    e["status"] = status
    e["changed_files"] = list(changed)
    e["evidence"] = list(evidence)
    e["notes"] = notes

# BCs with a locator hit that break the client
entry(7, "repaired", [SRC_NG_PROVIDER],
      ["pylocate: ng_provider.py:1 (import ProviderV1), :8 (subclass)",
       "pre-edit validation (exec_seq 6-8) failed: ImportError cannot import name 'ProviderV1' from 'qiskit.providers'",
       VALIDATED],
      "Removed the ProviderV1 import and base class; NoisyGatesProvider is now a plain class, methods unchanged. "
      "No get_backend() added: no client code calls it. Dependency policy (update): environment.yml qiskit==1.2 -> "
      "qiskit==2.0.0; setup.cfg qiskit>=1.2 already admits 2.0.0 and is unchanged.")

entry(28, "repaired", [SRC_NG_PROVIDER.replace("ng_provider.py", "ng_backend.py")] and [
          "src/quantum_gates/_qiskit_provider/ng_backend.py",
          "src/quantum_gates/_utility/simulations_utility.py",
          "tests/qiskit_provider/test_ng_provider.py",
          "docs/tutorials/simulation_demo.py",
          "docs/tutorials/notebooks/tutorial_quantum_gates.ipynb",
          "docs/tutorials/notebooks/tutorial_qiskit_NoisyGatesProvider.ipynb"],
      [TRANSPILE_SITES,
       "upstream: optimization_level default 1 -> 2; adaptation: pass optimization_level=1 explicitly",
       VALIDATED,
       "informational smoke test (exec_seq 16, not a declared command): NoisyGatesBackend.ng_transpile + run ok"],
      "All 12 transpile sites omitted optimization_level; each now passes optimization_level=1, keeping the 1.2 default. "
      "The test's reference transpile calls were changed too, so they stay comparable with ng_transpile (also level 1). "
      "Notebook edits are text inserts into the JSON source (asserted match counts, valid JSON, nothing else changed).")

# Locator hits judged unaffected
entry(23, "unaffected", [], [TRANSPILE_SITES,
      "upstream BC: transpile()/generate_preset_pass_manager() dropped inst_map, backend_properties, "
      "instruction_durations, timing_constraints; basis_gates custom gates raise"],
      "None of the 12 call sites passes inst_map, backend_properties, instruction_durations, timing_constraints, or "
      "basis_gates. Calls pass only circuits/backend/coupling_map/initial_layout/scheduling_method/seed_transpiler.")

entry(25, "unaffected", [], ["pylocate: ng_backend.py:244 Result(...)",
      "smoke test exec_seq 16 ran through this call on qiskit 2.0.0"],
      "Result(...) is called with keyword arguments only (backend_name, backend_version, qobj_id, job_id, results, status, "
      "success, time_taken); the keyword-only change does not apply. qobj_id is passed as a keyword.")

entry(30, "unaffected", [], ["pylocate: docs/tutorials/simulation_demo.py:56; tutorial_quantum_gates.ipynb cells 4, 31; "
      "tutorial_qiskit_NoisyGatesProvider.ipynb cell 9",
      "upstream BC: 'auto' hides idle wires only for laid-out circuits (circuit_visualization.py:228-232, cited in Stage 1; "
      "library clone not available in Stage 2)"],
      "Each hit draws a fresh untranspiled QuantumCircuit with no layout, so 'auto' draws the same wires as True. "
      "Other draw calls in the notebooks already pass idle_wires=False explicitly.")

entry(31, "unaffected", [], [TRANSPILE_SITES,
      "tests/simulation/test_anderson_simulator.py uses hadamard_reverse_qft_circ, whose docstring says it maps |0..0> to "
      "the equal superposition and back (src/quantum_gates/_utility/quantum_algorithms.py:8-12)"],
      "The default qubits_initially_zero=True matches every input here: circuits are built from |0...0>, and the simulator's "
      "initial state psi0 is |0...0>. No input circuit starts from a non-zero state, so no qubits_initially_zero=False.")

# Zero-hit BCs that are environment / config checks
entry(13, "unaffected", [], ["text sweep: .duration reads at src/quantum_gates/_simulation/simulator.py:419,475 and "
      "src/quantum_gates/_legacy/simulator.py:146",
      "sandbox probe exec_seq 12: qiskit 2.0.0 Delay.duration -> 10; X operation has no .duration (AttributeError)"],
      "The duration reads are in branches guarded by name == 'delay' (simulator.py:416,473; legacy simulator.py:144). "
      "Delay keeps its own duration in 2.0.0, and non-delay operations are never read. The locator did not flag these "
      "(its hit count is 0), so this was checked by text sweep.")

entry(35, "unaffected", [], ["text sweep: .params reads at src/quantum_gates/_simulation/simulator.py:387,431"],
      "The params reads are under name == 'rz' guards (simulator.py:386,430, 233). No UnitaryGate is read, so the "
      "UnitaryGate params change does not apply.")

env_notes = {
    51: "setup.cfg python_requires >=3.9 already; sandbox Python 3.9.25. No change needed.",
    52: "Sandbox is Linux x86_64, 64-bit (probe exec_seq 13). No change needed.",
    53: "Install output shows qiskit==2.0.0 installed from the locked set and wheelhouse, with no qiskit source build; "
        "the only build is the client's own editable install (Building quantum-gates @ file:///w). No change needed.",
    54: "No sympy/symengine import in the client (text sweep) and neither is declared by the client. sympy==1.14.0 "
        "comes from the locked environment only. No change needed.",
}
for bc_id, note in env_notes.items():
    entry(bc_id, "environment_checked", [], ["sandbox probe / install output / text sweep"], note)

# Everything else: the complete locator run found no site
not_found_notes = {
    7: None,
}
for e in report["entries"]:
    if e["status"] == "pending":
        entry(e["bc_id"], "not_found", [],
              ["py_locate complete run (60 files, no unparsed or star-import files): 0 hits for this BC's patterns"],
              "No call, reference, or subclass in the client matches this BC's patterns.")

# Validation: the three declared commands, with the exec_seq of their passing runs
def latest_seq(command):
    runs = [r for r in exec_log if r.get("command") == command and r.get("label") == "round1"]
    assert runs and runs[-1]["exit_code"] == 0, command
    return runs[-1]["seq"]

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": cmd, "status": "passed", "exec_seq": latest_seq(cmd)}
        for cmd in preflight["validation_commands"]
    ],
}
json.dump(report, open(report_path, "w", encoding="utf-8"), indent=2)
print("entries:", len(report["entries"]), "statuses:",
      sorted({e["status"] for e in report["entries"]}))
print("validation:", [(c["exec_seq"], c["status"]) for c in report["validation"]["commands"]])
