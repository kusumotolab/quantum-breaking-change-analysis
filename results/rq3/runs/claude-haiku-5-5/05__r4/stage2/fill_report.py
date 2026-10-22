import json
import sys

report_path = sys.argv[1]
report = json.load(open(report_path))

ENV_EVIDENCE = {
    44: "pyproject.toml requires-python '>=3.12,<3.14'; sandbox python 3.12.15 (seq 11)",
    45: "sandbox numpy 2.4.6, scipy 1.18.0 (seq 11); client requirements.txt still pins numpy==1.26.4 and scipy==1.13.1 (not a qiskit declaration, left unchanged)",
    46: "grep of client .py/.ipynb: no import of sympy; only requirements*.txt list it",
    47: "grep of client .py/.ipynb: no import of dateutil; only requirements*.txt list python-dateutil",
    48: "grep of client .py/.ipynb: no import of symengine; only requirements*.txt list symengine",
    49: "sandbox is x86_64 (seq 11); client has no 32-bit target",
    50: "sandbox glibc 2.36 (seq 11) >= 2.28 required by qiskit 2.4+ manylinux_2_28 wheels",
}

REMAINING = {
    1: {
        "status": "manual",
        "changed_files": [],
        "evidence": [
            "locate: src/tests/tests.py:741 (import qiskit.assemble, in test_def), :751 (call)",
            "upstream: releasenotes/notes/2.0/remove-assemble-2d5d9cea4ca504f5.yaml (tag 2.5.0); git 2.5.0 qiskit/compiler/__init__.py exports only transpile",
            "installed qiskit 2.5.0 has no assemble/Qobj (BC 2 also not hit)",
        ],
        "notes": (
            "Not repaired. test_def exists to build a Qobj from assemble() and dump it to JSON; the release "
            "note gives no replacement and no Before->After, and Qobj itself is removed in 2.5. Any rewrite "
            "would change what the test checks, and tests must not be weakened. Needs a human decision: "
            "rewrite the test around a 2.x artifact, or drop the Qobj check. src/tests/tests.py is not in the "
            "declared validation commands, so the validation result does not cover this hit."
        ),
    },
    5: {
        "status": "manual",
        "changed_files": ["src/algorithms/VQE/VQE.py", "src/problems/factorization.py"],
        "evidence": [
            "locate: src/algorithms/VQE/VQE.py:3 (import Estimator), :25 (default arg Estimator()); src/problems/factorization.py:16 (import Sampler, unused in file)",
            "locate: src/algorithms/GAS/Grover_Adaptive_Search.ipynb cell 0 line 7 (import Sampler), cell 5 line 1 (GroverOptimizer(..., sampler=Sampler()))",
            "upstream mapping: releasenotes/notes/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (tag 2.5.0): Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler",
            "installed qiskit 2.5.0: StatevectorEstimator.run(pubs, *, precision=None) has no shots kwarg; precision is the estimation precision (base_estimator.py)",
            "baseline (before edits): `python -c \"import VQE\"` failed with ImportError: cannot import name 'Estimator' (seq 7)",
            "after edits: `python -c \"import VQE\"` passed (seq 14); VQE smoke call cost_func_vqe returns a scalar-shaped value (seq 16)",
        ],
        "notes": (
            "Partly repaired. VQE.py: Estimator -> StatevectorEstimator in import and default; the call is now "
            "estimator.run([(circuit, hamiltonian, theta)], precision=1/np.sqrt(1000)).result()[0].data.evs. "
            "The shots=1000 -> precision=1/sqrt(shots) mapping is the standard V1->V2 relation; it is not "
            "quoted from the local sources, so the user should confirm it. factorization.py: the import is "
            "unused, so the drop-in StatevectorSampler import is behaviour-neutral. "
            "NOT repaired: Grover_Adaptive_Search.ipynb cell 0 and cell 5 pass Sampler() into "
            "qiskit_optimization.GroverOptimizer. Whether GroverOptimizer accepts a V2 sampler depends on the "
            "qiskit-optimization version, which is not pinned or installed here, and the GitHub source could not "
            "be checked in Stage 2. Left as manual. "
            "Dependency updates (policy update): qiskit==1.4.3 -> qiskit==2.5.0 in requirements.txt, "
            "requirements-core.txt, requirements-lock.txt and pyproject.toml (4 declarations, preflight-counted). "
            "requirements-lock.txt looks like a freeze file; only the qiskit line was edited by hand and it "
            "should be regenerated with its own tool. Not regenerated, no lockfile of the listed kinds."
        ),
    },
}

ENV_BC = {44, 45, 46, 47, 48, 49, 50}
hits = {1: 2, 5: 5}

for entry in report["entries"]:
    bc = entry["bc_id"]
    if bc in REMAINING:
        info = REMAINING[bc]
        entry["status"] = info["status"]
        entry["hit_count"] = hits[bc]
        entry["changed_files"] = info["changed_files"]
        entry["evidence"] = info["evidence"]
        entry["notes"] = info["notes"]
    elif bc in ENV_BC:
        entry["status"] = "environment_checked"
        entry["hit_count"] = 0
        entry["changed_files"] = []
        entry["evidence"] = [ENV_EVIDENCE[bc]]
        entry["notes"] = "Recorded, not locatable. Checked against the sandbox and the client; no edit needed."
    else:
        entry["status"] = "not_found"
        entry["hit_count"] = 0
        entry["changed_files"] = []
        entry["evidence"] = ["py_locate complete run (locate-run.json status passed, complete true): 0 hits"]
        entry["notes"] = "No locator hit in the client; no repair needed."

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {
            "command": 'cd /w/src/algorithms/VQE && python -c "import VQE"',
            "status": "passed",
            "exec_seq": 14,
        },
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= src/tests/unit/test_optional_dependency_fallbacks.py src/tests/unit/test_recommender_metadata_fallback.py",
            "status": "passed",
            "exec_seq": 15,
        },
    ],
}

json.dump(report, open(report_path, "w"), indent=2)
print("entries:", len(report["entries"]))
