import json
import sys

REPORT = sys.argv[1]
r = json.load(open(REPORT))
locate = json.load(open(sys.argv[2]))["hits_per_bc"]

MANIFESTS = ["pyproject.toml", "requirements.txt", "requirements-core.txt", "requirements-lock.txt"]
MANIFEST_NOTE = (
    "Dependency update (policy=update): qiskit==1.4.3 -> qiskit==2.5.0 in "
    + ", ".join(MANIFESTS) + "; other pins (qiskit-aer, qiskit-ibm-runtime, numpy, ...) left unchanged."
)

NOT_FOUND_NOTE = (
    "AST locator: 0 hits in a complete run (no supplemental scan required). Text cross-check of the "
    "BC's symbols in the client (git grep over *.py/*.ipynb): no use."
)

entries = {}

entries[22] = dict(
    status="manual",
    changed_files=["src/algorithms/VQE/VQE.py", "src/problems/factorization.py"] + MANIFESTS,
    evidence=[
        "src/algorithms/VQE/VQE.py:3,25,37 (locator): V1 Estimator import, default arg, run(...).values; `import VQE` failed before the edit (exec seq 6: ImportError: cannot import name 'Estimator' from 'qiskit.primitives'); passes after (seq 12).",
        "src/problems/factorization.py:16 (locator): V1 Sampler import; name is never used in the file, so the import alone broke the module. Import checked after the edit (sandbox: src.problems.factorization ok).",
        "Grover_Adaptive_Search.ipynb cell 0 line 7 and cell 5 (locator): `Sampler()` passed to qiskit_optimization GroverOptimizer. NOT edited.",
        "Installed qiskit 2.5.0 primitives migration section (qiskit/primitives/__init__.py): V2 pattern estimator.run([(circuit, obs, params)]) and job.result()[0].data.evs.",
        "Sandbox numeric check: StatevectorEstimator exact mode returns 1.0 for the test circuit (analytic 1.0); with precision=1/sqrt(1000) it returns 0.972 (shot noise); scipy Powell minimize runs on the migrated cost function.",
    ],
    notes=(
        "VQE: Estimator -> StatevectorEstimator (BC mapping); run() takes a PUB and returns a result container, so the call and the "
        "`.values[0]` read were rewritten to the V2 form. shots=1000 is expressed as precision=1/sqrt(1000), the mapping the 2.5 "
        "BackendEstimatorV2 docstring uses (shots = ceil(1/precision^2)). Docstring type updated. "
        "factorization.py: the unused V1 Sampler import was re-pointed to StatevectorSampler (BC mapping); it has no call sites. "
        "NOT repaired: Grover_Adaptive_Search.ipynb (cell 0 and cell 5). Its GroverOptimizer comes from qiskit_optimization and "
        "gurobi_optimods, neither of which is in the sandbox, and the optimizer's sampler contract (V1 vs V2) cannot be checked here, so "
        "replacing Sampler() would be a guess. Needs a decision by someone who can run the notebook. "
        + MANIFEST_NOTE
    ),
)

entries[36] = dict(
    status="unaffected",
    changed_files=[],
    evidence=[
        "Sandbox probe of qiskit 2.5.0: transpile(circuits, backend, basis_gates, coupling_map, initial_layout, ...) has no inst_map, backend_properties, instruction_durations or timing_constraints; generate_preset_pass_manager likewise.",
        "git grep of the client for inst_map|backend_properties|instruction_durations|timing_constraints: no matches.",
        "All 36 transpile call sites pass (circuit, backend) positionally and everything else by keyword (seed_transpiler, layout_method, routing_method); none passes basis_gates or coupling_map.",
    ],
    notes=NOT_FOUND_NOTE.replace("AST locator: 0 hits in a complete run (no supplemental scan required). Text cross-check of the BC's symbols in the client (git grep over *.py/*.ipynb): no use.", "36 locator hits, all `transpile` calls; none uses a removed argument, so none is affected."),
)

entries[41] = dict(
    status="unaffected",
    changed_files=[],
    evidence=[
        "Sandbox probe of qiskit 2.5.0: GenericBackendV2.__init__(self, num_qubits, basis_gates=None, *, coupling_map, control_flow, dtm, dt, seed, noise_info); calibrate_instructions and pulse_channels absent.",
        "src/recommender/recommender_engine.py:110,475,512,584,603,619,675,704 (locator): every call is GenericBackendV2(device_qubits, basis_gates=..., coupling_map=...). git grep finds no calibrate_instructions or pulse_channels.",
        "src/tests/unit/test_optional_dependency_fallbacks.py (validation): passes after the environment was built.",
    ],
    notes="8 locator hits, all calls that pass only arguments the 2.5 signature still accepts.",
)

entries[46] = dict(
    status="unaffected",
    changed_files=[],
    evidence=[
        "The 43 hits are `.draw(...)` calls (locator, plus low-confidence `?.draw` receivers). Each drawn circuit was built and not transpiled in its scope: qc, oracle, grover_circuit, grover_qc, qaoa_qc, vqe_qc, final_circuit, qaoa_dict[\"qc\"], vqe_dict[\"qc\"].",
        "transpile outputs are bound to transpiled / transpiled_circuit / transpiled_qc / qc_transpiled / qc_t and are not drawn. Helpers that return circuits return untranspiled ones: grover() returns grover_circuit; QAOA's dict stores qc; transpile runs inside sample_results.",
        "BC 46: a circuit drawn with idle_wires=\"auto\" hides idle wires only when it has a layout (set by transpile).",
    ],
    notes="Judged from names, assignments and return values, not at runtime. A circuit drawn with a layout would need idle_wires=True, but none of the drawn circuits has one.",
)

entries[6] = dict(
    status="manual",
    changed_files=[],
    evidence=[
        "src/tests/tests.py:741 `from qiskit import assemble` and :751 `qobj = assemble(transpiled_qc, backend)` in test_def. qiskit.assemble is removed in 2.5 (BC 6). Not run by the validation commands.",
        "Stage-1 locator patterns cover only `ref qiskit.compiler.assemble` and `ref qiskit.circuit.Instruction#assemble` (locator2.json changelogId 6). They miss the top-level qiskit.assemble re-export, so the locator did not find this site.",
    ],
    notes=(
        "NOT repaired. The test checks the Qobj JSON, and the Qobj/assemble path is gone in 2.x with no mechanical replacement in the BC. "
        "A fix would have to change what the test checks; the rules forbid weakening tests. Needs a decision on the intended check. "
        "Recommend a Stage-1 fix to add qiskit.assemble to the BC 6 targets."
    ),
)

entries[28] = dict(
    status="unaffected",
    changed_files=[],
    evidence=[
        "src/circuits_library.py:8 and src/problems/factorization.py:13 import PhaseOracle; git grep finds no PhaseOracle(...) call anywhere in the client.",
        "Both modules import cleanly in the 2.5.0 sandbox.",
    ],
    notes="Imported but never constructed, so the removed synthesizer argument and the string-expression rule do not apply.",
)

entries[32] = dict(
    status="not_found",
    changed_files=[],
    evidence=[NOT_FOUND_NOTE],
    notes=(
        "src/recommender/recommender_engine.py:391,405 read `.duration` from `ibm_device.target[...]` entries, which are InstructionProperties, "
        "not Instruction; not affected by the removal of Instruction.duration."
    ),
)

entries[52] = dict(
    status="environment_checked",
    changed_files=[],
    evidence=[
        "pyproject.toml:10 requires-python = \">=3.12,<3.14\" (already excludes 3.9).",
        "Sandbox Python 3.12.15 (/venv) installed qiskit 2.5.0; validation passes there.",
    ],
    notes="Nothing to change.",
)

entries[53] = dict(
    status="manual",
    changed_files=[],
    evidence=[
        "Sandbox (new.txt lock) installs numpy 2.4.6; qiskit 2.5.0 needs numpy>=2.0 (BC 53).",
        "Client manifests still pin numpy==1.26.4 (pyproject.toml:16; requirements.txt:127; requirements-core.txt:1) for Python < 3.13, which is below the 2.0 floor. pyproject.toml:17 pins numpy==2.5.1 for 3.13.",
    ],
    notes=(
        "NOT edited. The update policy covers declarations of qiskit only, and the numpy pins belong to the client's own environment choice. "
        "The stale numpy==1.26.4 pin cannot coexist with qiskit 2.5.0; the user should decide which numpy pin to use."
    ),
)

entries[54] = dict(
    status="environment_checked",
    changed_files=[],
    evidence=[
        "git grep over *.py for sympy / symengine / dateutil imports: none.",
        "requirements.txt:169,215,216 still pin python-dateutil, symengine, sympy; these are extra pins, not required by qiskit 2.5.",
    ],
    notes="Client does not import those packages; the stale pins were left as they are.",
)

for bc in range(55):
    if bc in entries:
        e = entries[bc]
    else:
        e = dict(status="not_found", changed_files=[], evidence=[NOT_FOUND_NOTE], notes="")
    e.setdefault("notes", "")
    e["bc_id"] = bc
    e["hit_count"] = int(locate.get(str(bc), 0))
    r_entries = r["entries"]
    r_entries[bc] = {
        "bc_id": bc,
        "status": e["status"],
        "hit_count": e["hit_count"],
        "changed_files": e["changed_files"],
        "evidence": e["evidence"],
        "notes": e["notes"],
    }

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": "cd /w/src/algorithms/VQE && python -c \"import VQE\"", "status": "passed", "exec_seq": 12},
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= src/tests/unit/test_optional_dependency_fallbacks.py src/tests/unit/test_recommender_metadata_fallback.py", "status": "passed", "exec_seq": 13},
    ],
}
json.dump(r, open(REPORT, "w"), indent=2)
print("entries:", len(r["entries"]), "statuses:", {s: sum(1 for x in r["entries"] if x["status"] == s) for s in sorted({x["status"] for x in r["entries"]})})
