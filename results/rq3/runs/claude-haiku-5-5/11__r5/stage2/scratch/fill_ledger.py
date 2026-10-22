"""Fill the Stage-2 repair ledger with dispositions. Writes only stage2/repair_report.json."""
import json
import sys

report_path = sys.argv[1]
with open(report_path, encoding="utf-8") as fh:
    report = json.load(fh)

NG_PROVIDER = "src/quantum_gates/_qiskit_provider/ng_provider.py"
NG_BACKEND = "src/quantum_gates/_qiskit_provider/ng_backend.py"
SIM_UTIL = "src/quantum_gates/_utility/simulations_utility.py"
TEST_NGP = "tests/qiskit_provider/test_ng_provider.py"
SIM_DEMO = "docs/tutorials/simulation_demo.py"
NB_NG = "docs/tutorials/notebooks/tutorial_qiskit_NoisyGatesProvider.ipynb"
NB_QG = "docs/tutorials/notebooks/tutorial_quantum_gates.ipynb"

VALIDATION_SEQ = "validation exec_seq 9/10/11 (see validation.commands)"

decisions = {
    3: dict(
        status="repaired",
        changed_files=[NG_PROVIDER],
        evidence=[
            "pre-repair exec: ImportError cannot import name 'ProviderV1' from 'qiskit.providers' at ng_provider.py:1 (seq 6)",
            "BC 3 Adaptation_method: drop the base class",
        ],
        notes="Removed the ProviderV1 import and base class. The client never calls get_backend() on the provider, so no compatibility method was added.",
    ),
    26: dict(
        status="repaired",
        changed_files=[NG_BACKEND],
        evidence=["BC 26 Adaptation_method: drop qobj_id (2.0 stores a qobj_id keyword in metadata)"],
        notes="Dropped the qobj_id= keyword from Result(...) in run(). The call did not raise under 2.0 (the keyword lands in metadata), so this removes a stale argument rather than fixing a crash. Side effect: result.metadata no longer carries qobj_id. The client does not read Result.qobj_id anywhere.",
    ),
    41: dict(
        status="repaired",
        changed_files=[NG_BACKEND, SIM_UTIL, TEST_NGP, SIM_DEMO, NB_NG, NB_QG],
        evidence=["BC 41 Adaptation_method: pass optimization_level=1 to keep the 1.x default"],
        notes="Added optimization_level=1 to every located transpile() call that relied on the default: ng_backend.ng_transpile (1), simulations_utility (3), tests/qiskit_provider/test_ng_provider.py (2, outside the declared validation set), docs/tutorials/simulation_demo.py (1), tutorial_qiskit_NoisyGatesProvider.ipynb cell 16 (1), tutorial_quantum_gates.ipynb cells 10, 20, 29, 34 (4). Keeps the level-1 behaviour the 1.x default gave.",
    ),
    34: dict(
        status="unaffected",
        changed_files=[],
        evidence=["grep over src, tests, docs and notebooks: no transpile() call passes inst_map, backend_properties, instruction_durations, timing_constraints or basis_gates", "all transpile() calls pass at most the circuit and backend positionally"],
        notes="All hits are transpile() calls with keyword-only extras. None uses a removed argument, so no positional shift applies. No basis_gates argument is passed to transpile().",
    ),
    42: dict(
        status="unaffected",
        changed_files=[],
        evidence=["BC 42 Adaptation_method: pass qubits_initially_zero=False only for circuits not initialised to |0>"],
        notes="The located transpile() calls take circuits built with QuantumCircuit (qubits start in |0>), so the new default True matches the old assumption for them. The break depends on the caller's input: a caller who passes ng_transpile() a circuit whose qubits are not in |0> would need qubits_initially_zero=False. Not edited, since the client itself does not produce such circuits.",
    ),
    43: dict(
        status="unaffected",
        changed_files=[],
        evidence=["located draw() calls: notebook cells 4, 9, 31; docs/tutorials/simulation_demo.py:56 are on fresh circuits (no layout)", "other draw() calls pass idle_wires explicitly"],
        notes="The BC changes drawings only for circuits with a layout. Every located draw() call is on a circuit before transpilation, so 'auto' and True draw the same wires. The post-transpile draws already pass idle_wires=False.",
    ),
    59: dict(
        status="unaffected",
        changed_files=[],
        evidence=["probe in sandbox (seq 12): Delay(10, 'dt').duration == 10 and qc.data[0].operation.duration == 10 under qiskit 2.0.0", "Instruction base class no longer defines duration (probe)"],
        notes="The located reads are operation.duration on 'delay' operations (simulator.py:419, :475), and they are Delay instances, which keep their own duration in 2.0.0. The removal applies to the base Instruction, which the client does not subclass. The legacy read at _legacy/simulator.py:146 has the same shape; it sits in the legacy path that the declared validation does not exercise, so it is recorded here rather than verified.",
    ),
    60: dict(
        status="environment_checked",
        changed_files=[],
        evidence=["sandbox probe seq 14: Python 3.9.25", "setup.py and setup.cfg python_requires >=3.9"],
        notes="Python 3.9 is the environment minimum and is supported by 2.0.0. No change needed.",
    ),
    61: dict(
        status="environment_checked",
        changed_files=[],
        evidence=["sandbox probe seq 14: platform.machine() x86_64, 64-bit pointer size"],
        notes="The sandbox is 64-bit Linux. Nothing in the client targets 32-bit platforms.",
    ),
    62: dict(
        status="environment_checked",
        changed_files=[],
        evidence=["sandbox probe seq 14: sympy 1.14.0, symengine 0.13.0 installed from /locks/new.txt", "client manifests do not declare sympy or symengine"],
        notes="The client does not declare sympy or symengine, so the removal of the hard requirement has no effect on the manifests. The lock installs both at versions that import, and validation passed.",
    ),
    63: dict(
        status="environment_checked",
        changed_files=[],
        evidence=["sandbox probe seq 14: symengine 0.13.0 is below the 0.14 cap"],
        notes="The installed symengine 0.13.0 satisfies the cap. The client does not pin symengine itself.",
    ),
}

# Hits from the complete locator run: none of these names appears in the client.
NOT_FOUND_NOTES = {
    0: "No hit. The client imports BackendV2 only (device_parameters.py:10). device_parameters.py:139 and _legacy/simulator.py:147 call backend.configuration(), which BackendV2 never had in 1.2 either, so this is not a 2.0 change. Recorded, not edited.",
    2: "No hit. The client imports qiskit_ibm_runtime.models (device_parameters.py:12), a different package from qiskit.providers.models.",
    4: "No hit. The client does not use BasicSimulator.",
    5: "No hit. Fake backends come from qiskit_ibm_runtime.fake_provider, not qiskit.providers.fake_provider.",
    57: "No hit. random_circuit is imported from qiskit.circuit.random (still present in 2.0.0); the removed alias on qiskit.circuit is not used.",
    58: "No hit. The client does not construct Instruction or subclass Gate.",
    64: "No hit. The client defines no PassManagerStagePlugin subclass.",
}

for entry in report["entries"]:
    bc = entry["bc_id"]
    if bc in decisions:
        d = decisions[bc]
    else:
        status = "not_found"
        d = dict(
            status=status,
            changed_files=[],
            evidence=["complete locator run: 0 hits for this BC", "grep of client qiskit imports and named API: none"],
            notes=NOT_FOUND_NOTES.get(bc, "No hit from the complete locator run, and the named API does not appear in the client's qiskit imports or code."),
        )
    entry.update(d)

report["extra_install_commands"] = []
with open(sys.argv[2], encoding="utf-8") as fh:
    declared = json.load(fh)["validation_commands"]
assert len(declared) == 3, declared
# exec_seq printed by sandbox.py exec for each validation run, in declared order
seqs = [9, 10, 11]
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": cmd, "status": "passed", "exec_seq": seq} for cmd, seq in zip(declared, seqs)
    ],
}

with open(report_path, "w", encoding="utf-8") as fh:
    json.dump(report, fh, indent=2)
    fh.write("\n")
print("entries:", len(report["entries"]))
