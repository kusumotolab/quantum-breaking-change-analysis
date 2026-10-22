"""Fill the Stage-2 repair ledger from the evidence gathered in this run.

Reads the initialised repair_report.json and writes it back with a disposition
for every BC. Locator hit counts come from locations.json, not from memory.
"""
import collections
import json
import sys

STATE = sys.argv[1]
report_path = f"{STATE}/repair_report.json"
report = json.load(open(report_path, encoding="utf-8"))
locations = json.load(open(f"{STATE}/locations.json", encoding="utf-8"))
preflight = json.load(open(f"{STATE}/preflight.json", encoding="utf-8"))
hits = collections.Counter(loc["pattern_id"] for loc in locations)

SIM = "src/quantum_gates/_utility/simulations_utility.py"
NG_BACKEND = "src/quantum_gates/_qiskit_provider/ng_backend.py"
NG_PROVIDER = "src/quantum_gates/_qiskit_provider/ng_provider.py"
TEST_NGP = "tests/qiskit_provider/test_ng_provider.py"
DEMO = "docs/tutorials/simulation_demo.py"
NB_QG = "docs/tutorials/notebooks/tutorial_quantum_gates.ipynb"
NB_NGP = "docs/tutorials/notebooks/tutorial_qiskit_NoisyGatesProvider.ipynb"

RUN_EVIDENCE = [
    "sandbox seq 6-7: baseline import of ng_provider fails: ImportError cannot import name 'ProviderV1' (before any edit)",
    "sandbox seq 14-15: both declared import validations exit 0 after the repair",
    "sandbox seq 16: declared pytest command exit 0: 310 passed, 45 deselected",
]

entries = {
    14: dict(
        status="repaired",
        changed_files=[SIM],
        evidence=[
            "sandbox seq 9-11 (probe): transpile(backend=AerSimulator(), coupling_map=line) raises ValueError in qiskit 2.0.0 (ccx in backend); transpile(target=sim.target, coupling_map=line) is accepted",
            "2.0.0 ValueError text: 'Gates with 3 or more qubits (ccx) ... incompatible with a custom coupling_map. ... provide a custom target instead.'",
            "Target.from_configuration(basis_gates=sim.operation_names) was tried first and raises KeyError on 'mcu2', so it is not used",
        ] + RUN_EVIDENCE,
        notes=(
            f"Repaired {SIM}:140 (coupling_map + backend=sim -> coupling_map + target=sim.target, the cited migration path). "
            "Other hits are backend-only transpile calls with no coupling_map/basis_gates, so BC14 does not apply: "
            f"{NG_BACKEND}:114, {SIM}:146, {SIM}:267, {TEST_NGP}:90,145, {DEMO}:64, and the notebook transpile calls. "
            "Deviation from the BC text: the migration guide's Target.from_configuration could not be used, so the backend's own target is passed. "
            "Not verified numerically against 1.2.0 output (no 1.2.0 environment in this sandbox); the 1.2.0 call already discarded the backend's gate durations/errors per the 2.0.0 warning."
        ),
    ),
    15: dict(
        status="repaired",
        changed_files=[NG_BACKEND, SIM, TEST_NGP, DEMO, NB_QG, NB_NGP],
        evidence=[
            "BC15: default optimization_level changed from 1 to 2 (2.0.0 transpiler.py); adaptation is to pass optimization_level=1 to keep pre-upgrade behaviour",
        ] + RUN_EVIDENCE,
        notes=(
            "Added optimization_level=1 to every transpile call that did not pass it: "
            f"{NG_BACKEND}:114; {SIM}:140, 146, 267; {TEST_NGP}:90, 145; {DEMO}:64; "
            f"{NB_QG} (4 transpile cells); {NB_NGP} (1 transpile cell). "
            "Test and notebook edits keep the reference transpiles at the pre-upgrade level. "
            "tests/qiskit_provider and the notebooks are not in the declared validation, so they were not executed."
        ),
    ),
    16: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "every transpiled circuit starts in |0...0>: QuantumCircuit(n) built fresh (demo, notebooks, tests), random_circuit (tests, simulations_utility.random_circuit), and circuit_generator output in create_qc_list",
            "NoisyGatesBackend.run fixes psi0 = [1, 0, ...] (ng_backend.py run), so the simulator assumes the same |0> start as the new default",
        ],
        notes=(
            "The flag's default (True) matches the initial state of every transpiled circuit in the client. "
            "Limit: create_qc_list accepts a caller-supplied circuit_generator; a caller who passes a non-|0> circuit would be affected, and the locator cannot see that. "
            "RequireInfoFlag is true in the BC; disposition is based on how the client builds its circuits."
        ),
    ),
    32: dict(
        status="repaired",
        changed_files=[DEMO, NB_QG, NB_NGP],
        evidence=[
            "BC32: effective default of idle_wires changed from True to 'auto' in 2.0.0; adaptation is to pass idle_wires=True",
        ] + RUN_EVIDENCE,
        notes=(
            f"Added idle_wires=True to draw('mpl') calls with no explicit idle_wires: {DEMO}:56; "
            f"{NB_QG} (2 cells); {NB_NGP} (1 cell). Calls that already pass idle_wires are unaffected. "
            "Drawing-only change; the notebooks were not executed."
        ),
    ),
    44: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            f"{NG_BACKEND}:244-253: Result(...) is built with keyword arguments only",
            "sandbox seq 8: qiskit 2.0.0 Result.__init__ is keyword-only with **kwargs",
            "sandbox seq 19: Result(..., qobj_id=123, ...) with the client's keyword form constructs; qobj_id lands in _metadata",
            "grep: no reader of result.qobj_id in src/tests/docs",
        ],
        notes="The positional-argument break does not apply; qobj_id now goes into metadata instead of an attribute, with no client reader.",
    ),
    45: dict(
        status="repaired",
        changed_files=[NG_PROVIDER],
        evidence=[
            "sandbox seq 6-7 (before): ImportError cannot import name 'ProviderV1' from 'qiskit.providers'",
            "BC45 adaptation: remove ProviderV1 as parent; keep backends() (used by the notebook as provider.backends())",
        ] + RUN_EVIDENCE,
        notes=(
            f"Removed the ProviderV1 import and base class in {NG_PROVIDER}. The class keeps its backends/ibm_backends/get_ibm_backend methods. "
            "get_backend was not added because nothing in the client calls it."
        ),
    ),
    18: dict(status="not_found", changed_files=[], evidence=["locator: 0 hits; grep PassManagerStagePlugin in src/tests/docs: none"], notes=""),
    38: dict(
        status="not_found",
        changed_files=[],
        evidence=[
            "locator: 0 hits; the only .params reads are operation.params[0] on rz gates (src/quantum_gates/_simulation/simulator.py:387, 431; _legacy/simulator.py:110), not CircuitInstruction.params on a UnitaryGate",
        ],
        notes="No code reads the unitary matrix from CircuitInstruction.params.",
    ),
    39: dict(status="not_found", changed_files=[], evidence=["locator: 0 hits; grep DAGOpNode / dagcircuit / '.op =' in src/tests/docs: none"], notes=""),
    72: dict(
        status="environment_checked",
        changed_files=[],
        evidence=["sandbox seq 12-13 and version probe: uname -m x86_64, struct 64-bit, Python 3.9.25"],
        notes="Sandbox is 64-bit Linux x86_64.",
    ),
    73: dict(
        status="environment_checked",
        changed_files=[],
        evidence=["sandbox seq 13: qiskit-2.0.0.dist-info WHEEL tag cp39-abi3-manylinux_2_17_x86_64 (prebuilt wheel; no source build)"],
        notes="No Rust toolchain is needed because qiskit is installed from a prebuilt wheel from the lock.",
    ),
    74: dict(
        status="environment_checked",
        changed_files=[],
        evidence=["sandbox seq 12: Python 3.9.25 in /venv"],
        notes="",
    ),
    75: dict(
        status="environment_checked",
        changed_files=[],
        evidence=[
            "sandbox seq 13: sympy 1.14.0 and symengine 0.13.0 are installed from /locks/new.txt",
            "grep: no sympify / array_to_latex / qpy / Operator.draw use in src/tests/docs",
        ],
        notes="Both optional packages are installed, and no client code path uses the affected functions.",
    ),
    76: dict(status="not_found", changed_files=[], evidence=["locator: 0 hits; grep qpy in src/tests/docs: none"], notes=""),
}

for entry in report["entries"]:
    bc_id = entry["bc_id"]
    spec = entries.get(bc_id, dict(
        status="not_found",
        changed_files=[],
        evidence=["locator run complete: 0 hits for this BC's patterns"],
        notes="",
    ))
    entry["status"] = spec["status"]
    entry["hit_count"] = hits.get(bc_id, 0)
    entry["changed_files"] = spec["changed_files"]
    entry["evidence"] = spec["evidence"]
    entry["notes"] = spec.get("notes", "")

# Hit counts must match the locator for every BC that has hits.
for entry in report["entries"]:
    assert entry["hit_count"] == hits.get(entry["bc_id"], 0), entry["bc_id"]

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": cmd, "status": "passed", "exec_seq": seq}
        for cmd, seq in zip(preflight["validation_commands"], [14, 15, 16])
    ],
}

json.dump(report, open(report_path, "w", encoding="utf-8"), indent=2)
print(f"wrote {report_path}: {len(report['entries'])} entries")
print(collections.Counter(e["status"] for e in report["entries"]))
