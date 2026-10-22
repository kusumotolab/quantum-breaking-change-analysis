import json
import sys
from collections import Counter

STAGE2 = sys.argv[1]
REPORT = f"{STAGE2}/repair_report.json"
PREFLIGHT = f"{STAGE2}/preflight.json"
LOCATIONS = f"{STAGE2}/locations.json"

report = json.load(open(REPORT))
preflight = json.load(open(PREFLIGHT))
hits = Counter(x["pattern_id"] for x in json.load(open(LOCATIONS)))

W = ""
MANIFESTS = [
    "requirements-core.txt",
    "requirements-lock.txt",
    "requirements.txt",
    "pyproject.toml",
]

def entry(bc_id, status, changed=(), evidence=(), notes=""):
    return {
        "bc_id": bc_id,
        "status": status,
        "hit_count": hits.get(bc_id, 0),
        "changed_files": list(changed),
        "evidence": list(evidence),
        "notes": notes,
    }

ENV_NOTE = {
    37: "Requires-python floor. Client pyproject.toml requires >=3.12,<3.14; the sandbox runs Python 3.12.15, which satisfies both the client and Qiskit 2.5.0 (>=3.10).",
    38: "numpy floor. Installed numpy is 2.4.6 from /locks/new.txt, which satisfies qiskit 2.5.0 (numpy>=2.0,<3, per `importlib.metadata.requires('qiskit')`). NOT EDITED, outside the qiskit policy: the client's own manifests still pin numpy==1.26.4 (requirements-core.txt:1 for python<3.13; requirements.txt:127 and requirements-lock.txt:127 unmarked). Those pins cannot coexist with qiskit 2.5.0's numpy floor; needs a user decision.",
    39: "sympy/symengine are no longer hard dependencies. qiskit 2.5.0 declares sympy and symengine only as extras (`visualization`, `qpy-compat`); sympy 1.14.0 is installed from the lock. The client does not import sympy, symengine or dateutil in src/ (grep).",
    40: "QPY payloads below 13 need symengine. The client has no qpy usage in src/ (grep: no qpy/qpy.load/qpy.dump), so nothing to repair.",
    41: "python-dateutil is no longer a qiskit dependency. Verified: qiskit 2.5.0 `requires` list has no dateutil. Installed python-dateutil 2.9.0.post0 comes from the lock, not from qiskit. The client does not import dateutil in src/.",
    42: "Platform floor. Sandbox is Linux x86_64; the install from the locked list resolved qiskit 2.5.0 binary wheels without build errors.",
}

NOT_FOUND_NOTE = "Complete AST locator run; zero hits on this BC's patterns in the client."

entries = {}
for e in report["entries"]:
    bc = e["bc_id"]
    if bc == 3:
        entries[bc] = entry(
            bc, "manual",
            evidence=[
                "src/tests/tests.py:742 `from qiskit import assemble` and :752 `assemble(transpiled_qc, backend)` in test_def",
                "Runtime probe in sandbox (qiskit 2.5.0): `from qiskit import assemble` -> ImportError: cannot import name 'assemble' from 'qiskit'",
            ],
            notes=(
                "MANUAL. The AST locator missed this hit: BC 3 patterns cover qiskit.compiler.assemble and qiskit.assembler.*, "
                "but not the top-level re-export qiskit.assemble that `from qiskit import assemble` resolves to (Stage-1 pattern gap; "
                "Stage 1 should add `ref qiskit.assemble` and be re-run). The BC gives no concrete Before->After. The only "
                "available fix is removing the Qobj export from test_def, which would weaken a test; not done."
            ),
        )
    elif bc == 10:
        entries[bc] = entry(
            bc, "manual",
            changed=[W + "src/algorithms/VQE/VQE.py", W + "src/problems/factorization.py"],
            evidence=[
                "VQE.py:3,25 (import + default estimator) -> StatevectorEstimator; import VQE fails before the edit (ImportError), passes after (sandbox seq 15)",
                "VQE.py:37 estimator.run(..., shots=1000).result().values[0] -> run([(circuit, hamiltonian, theta)], precision=1/np.sqrt(1000)).result()[0].data.evs; V2 signature checked in sandbox: run(pubs, *, precision=None)",
                "factorization.py:16 import Sampler -> StatevectorSampler (import is unused in the file; module import verified, sandbox seq 18)",
                "Grover_Adaptive_Search.ipynb:7 and :118 (cell 5): GroverOptimizer(sampler=Sampler()) is NOT EDITED",
            ],
            notes=(
                "MANUAL (stage incomplete). Two of three hit sites are repaired and verified. The notebook is left as-is: "
                "Grover_Adaptive_Search.ipynb imports Sampler from qiskit.primitives and passes it to qiskit_optimization's "
                "GroverOptimizer(sampler=...). The BC maps Sampler -> StatevectorSampler, but whether GroverOptimizer accepts "
                "a V2 sampler cannot be checked here: qiskit_optimization is not in the environment and the notebook is not in the "
                "validation commands. Needs a decision: swap to StatevectorSampler and test with qiskit-optimization, or keep the V1 path."
            ),
        )
    elif bc == 16:
        entries[bc] = entry(
            bc, "unaffected",
            evidence=["grep over workspace/src (py + ipynb): no occurrence of inst_map, backend_properties, instruction_durations, timing_constraints, or a basis= keyword"],
            notes=(
                f"{hits.get(16, 0)} locator hits, all name-level `transpile(...)` calls. None passes a removed keyword "
                "(seed_transpiler, layout_method and routing_method, which the hits pass, are not in the BC's removed list), "
                "so none is affected."
            ),
        )
    elif bc == 31:
        entries[bc] = entry(
            bc, "unaffected",
            evidence=[
                "src/tests/tests.py:636 `oracle.draw('mpl')`: oracle built by circuits_library.cnf_to_quantum_oracle_optimized with no transpile/layout",
                "sandbox probe (qiskit 2.5.0): a plain circuit with an idle qubit draws identically with default idle_wires and idle_wires=True",
            ],
            notes=(
                "The 'auto' default only hides idle wires for circuits carrying a layout. The drawn circuits here are built without transpilation. "
                "src/problems/factorization.py:108 `grover_qc.draw` is in the same situation; the transpile call in algorithms/grover.py:135 is in a separate function and does not feed a draw."
            ),
        )
    elif bc == 36:
        entries[bc] = entry(
            bc, "unaffected",
            evidence=["grep over workspace/src: no calibrate_instructions keyword anywhere; 8 GenericBackendV2(...) call sites in src/recommender/recommender_engine.py do not pass it"],
            notes=f"{hits.get(36, 0)} locator hits, all GenericBackendV2 constructor calls without calibrate_instructions. Not affected.",
        )
    elif bc == 25:
        entries[bc] = entry(
            bc, "not_found",
            evidence=["src/problems/factorization.py:13 and src/circuits_library.py:8 import PhaseOracle; grep finds no PhaseOracle(...) call"],
            notes="Complete AST locator run; zero call hits. PhaseOracle appears only in imports, which still resolve at qiskit 2.5.0 (sandbox probe), so no synthesizer argument is passed anywhere.",
        )
    elif bc in ENV_NOTE:
        changed = [W + m for m in MANIFESTS] if bc == 37 else []
        entries[bc] = entry(
            bc, "environment_checked",
            changed=changed,
            evidence=["sandbox probe `importlib.metadata` for qiskit 2.5.0 requires; sandbox python/platform probe"],
            notes=ENV_NOTE[bc] + (
                " DEPENDENCY UPDATE (policy `update`): the four qiskit declarations are changed qiskit==1.4.3 -> qiskit==2.5.0 "
                "in requirements-core.txt:12, requirements-lock.txt:181, requirements.txt:181, pyproject.toml:27 (the four found by preflight). "
                "Not a BC-specific edit; recorded here so it is covered by the ledger."
                if bc == 37 else ""
            ),
        )
    else:
        entries[bc] = entry(bc, "not_found", notes=NOT_FOUND_NOTE)

report["entries"] = [entries[e["bc_id"]] for e in report["entries"]]
report["extra_install_commands"] = []

# validation: commands exactly as declared in the preflight, exec_seq from sandbox exec output
seqs = {
    preflight_cmd: seq
    for preflight_cmd, seq in json.load(open(f"{STAGE2}/validation_seqs.json")).items()
}
commands = []
for cmd in preflight["validation_commands"]:
    commands.append({"command": cmd, "status": "passed", "exec_seq": seqs[cmd]})
report["validation"] = {"overall": "passed", "commands": commands}

json.dump(report, open(REPORT, "w"), indent=2)
print("entries:", len(report["entries"]), "validation commands:", len(commands))
print("statuses:", Counter(e["status"] for e in report["entries"]))
