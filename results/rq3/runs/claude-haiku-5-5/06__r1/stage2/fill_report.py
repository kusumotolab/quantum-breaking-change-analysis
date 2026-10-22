"""Fill the Stage-2 repair ledger: one disposition per BC, then the validation record."""
import json
from pathlib import Path

STAGE2 = Path("/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/06__r1/stage2")
report_path = STAGE2 / "repair_report.json"
report = json.loads(report_path.read_text())
locate = json.loads((STAGE2 / "locate-run.json").read_text())
hits = {int(k): v for k, v in locate["hits_per_bc"].items()}

NOT_FOUND = (
    "AST locator: 0 hits over a complete run (files_scanned 9, no unparsed or star-import files). "
    "Client sweep (py/yaml) finds no use of the removed name."
)

# Entries that are not plain not_found. Keyed by BC id.
special = {
    14: dict(
        status="repaired",
        changed_files=["conf/search/h2.yaml", "conf/search/kagome.yaml", "requirements.txt"],
        evidence=[
            "installed qiskit 1.1.0: qiskit.providers.fake_provider has no FakeCasablanca/FakeGuadalupe; "
            "qiskit_ibm_runtime.fake_provider provides both (configuration().n_qubits 7 and 16)",
            "sandbox exec_seq 17 (search=h2) and 18 (search=kagome) passed",
        ],
        notes=(
            "Hydra _target_ strings in conf/search/*.yaml; the locator does not scan YAML, so this was "
            "found by a manual grep. hit_count is the locator's count (0). FakeCasablanca/FakeGuadalupe are V1 "
            "backends and emit a DeprecationWarning from qiskit-ibm-runtime 0.24; not an error. "
            "qiskit-ibmq-provider==0.20.0 removed from requirements.txt: it is not in the locked environment, "
            "nothing imports it, and it is a pre-1.0 provider; qiskit-ibm-runtime==0.24.0 declared in its place."
        ),
    ),
    17: dict(
        status="unaffected",
        evidence=["ast_context model.py:51-114: transpile() call passes no translation_method"],
        notes=(
            "The call pattern matches model.py:103 only. The client never passes translation_method, "
            "and 'unroller' does not occur in the client."
        ),
    ),
    30: dict(
        status="repaired",
        changed_files=["model.py"],
        evidence=[
            "model.py:98 ansatz_custom.cnot(*cnot_element) -> ansatz_custom.cx(*cnot_element) "
            "(BC 30 adaptation: qc.cnot -> qc.cx, 1.0 note)",
            "sandbox exec_seq 17 and 18 run circuit_search through the edited call",
        ],
        notes="cnot is a duplicate gate method of cx in 0.41 (BC text); the replacement is one-for-one.",
    ),
    31: dict(
        status="unaffected",
        evidence=[
            "ast_context hamiltonian/h2.py:15-28: problem.hamiltonian is qiskit_nature's problem attribute",
            "ast_context main.py:356-478: cfg.search.hamiltonian is a Hydra config value",
        ],
        notes=(
            "The two located hits (low confidence, untraced) are attribute reads named 'hamiltonian' on "
            "non-circuit objects. No QuantumCircuit.snapshot/squ/diagonal/hamiltonian/isometry/iso/uc/ucrx/"
            "ucry/ucrz call exists in the client."
        ),
    ),
    49: dict(
        status="repaired",
        changed_files=[
            "main.py",
            "vqe/custom_vqe.py",
            "conf/search/h2.yaml",
            "conf/search/kagome.yaml",
            "requirements.txt",
        ],
        evidence=[
            "installed qiskit_algorithms 0.3.0 provides NumPyEigensolver, MinimumEigensolver, VQEResult, "
            "list_or_dict.ListOrDict, minimum_eigensolvers.MinimumEigensolverResult, optimizers.Optimizer/SPSA, "
            "utils.algorithm_globals (sandbox probe)",
            "sandbox exec_seq 16 (import custom_vqe), 17, 18 passed",
        ],
        notes=(
            "Import rename qiskit.algorithms -> qiskit_algorithms (BC 49 adaptation). The submodule "
            "minimum_eigen_solvers is named minimum_eigensolvers in the installed package. The client uses only the "
            "eigensolver, VQE base and SPSA, none of which were built on QuantumInstance or opflow. "
            "qiskit-algorithms==0.3.0 added to requirements.txt (newly required; it is in the locked environment)."
        ),
    ),
    50: dict(
        status="repaired",
        changed_files=["hamiltonian/h2.py", "hamiltonian/kagome.py", "main.py", "vqe/custom_vqe.py"],
        evidence=[
            "PauliSumOp -> qiskit.quantum_info.SparsePauliOp in the Hamiltonian builders, main.py and custom_vqe.py "
            "annotations; unused 'from qiskit.opflow import I' removed (h2.py)",
            "main.py: PauliSumOp.permute(layout) -> SparsePauliOp.apply_layout(layout, num_qubits=device_n_qubits) "
            "in both layout branches",
            "sandbox numeric check (seq 19, 20): for asymmetric single-qubit and multi-qubit observables and layouts "
            "[2,0,1], [1,2,0], apply_layout(layout) expectation equals the transpiled circuit's expectation "
            "(virtual i -> physical layout[i])",
            "sandbox exec_seq 17 (h2 search runs the permute branch) and 18 passed",
        ],
        notes=(
            "The old opflow permute() source could not be read: upstream GitHub access is refused in Stage 2. "
            "The replacement is therefore checked against the transpiler's layout convention, not against opflow's "
            "own code; the client's use of the layout (initial_layout = same list) is consistent with that. "
            "SparsePauliOp.permute does not exist in qiskit 1.1.0, so apply_layout is the replacement. "
            "The kagome path does not reach the permute branch (device width == Hamiltonian width)."
        ),
    ),
    63: dict(
        status="repaired",
        changed_files=["main.py"],
        evidence=["installed qiskit_algorithms.utils.algorithm_globals exists (sandbox probe); exec_seq 17, 18 passed"],
        notes="from qiskit.utils import algorithm_globals -> from qiskit_algorithms.utils import algorithm_globals. "
        "qiskit.utils.validation is not used.",
    ),
    72: dict(
        status="unaffected",
        evidence=["ast_context model.py:122-146: self.metadata is an attribute of CircuitSearchModel"],
        notes=(
            "The located write (low confidence, untraced) is CircuitSearchModel.metadata, not QuantumCircuit.metadata. "
            "The value is the permutation dict from generate_permutations (main.py json.load), never None."
        ),
    ),
    76: dict(
        status="unaffected",
        evidence=["ast_context model.py:103-111: transpile(..., initial_layout=<flat int list or None>)"],
        notes=(
            "One circuit with a flat list of qubit indices is one layout, not a per-circuit list, so the removed "
            "broadcasting does not apply. sandbox exec_seq 18 (12-entry kagome layout) passed. The 0.41 behaviour was "
            "not read from source (upstream GitHub refused in Stage 2); this is reasoning from the argument shape."
        ),
    ),
    81: dict(
        status="repaired",
        changed_files=["requirements.txt"],
        evidence=[
            "requirements.txt rustworkx==0.12.1 -> rustworkx==0.14.2 (locked environment version)",
            "sandbox exec_seq 18 (kagome imports rustworkx) passed",
        ],
        notes="The 1.0 minimum is 0.14.0 (BC text); the declaration now admits the locked version.",
    ),
    83: dict(
        status="repaired",
        changed_files=["requirements.txt"],
        evidence=[
            "requirements.txt now declares qiskit==1.1.0, qiskit-aer==0.14.2, qiskit-algorithms==0.3.0, "
            "qiskit-ibm-runtime==0.24.0, qiskit-nature==0.7.2",
            "sandbox install (exec seq 1-2) installed these from /locks/new.txt; exec_seq 14-18 passed",
        ],
        notes=(
            "The client imports qiskit_aer (main.py, custom_vqe.py) and qiskit_nature, and qiskit 1.x no longer "
            "brings aer/algorithms/ibm-runtime in. qiskit-nature 0.5.2 pin moved to 0.7.2, the version the client "
            "runs against. Other requirements.txt pins (numpy, scipy, pyscf, scikit-learn, etc.) still differ from "
            "the locked environment and were not changed; see final report."
        ),
    ),
    78: dict(
        status="environment_checked",
        evidence=["sandbox python 3.10.22 (sandbox.py version output)"],
        notes=(
            "Sandbox Python 3.10.22 meets qiskit 1.1's floor (BC text: >=3.8). The client itself needs 3.10: "
            "'Aer_Estimator | BackendEstimator' union annotations are evaluated at import in custom_vqe.py, model.py "
            "and main.py. No manifest declares requires-python."
        ),
    ),
    79: dict(
        status="environment_checked",
        evidence=["/locks/new.txt pins symengine==0.11.0; installed by the declared install command"],
        notes="The client does not declare symengine; the locked environment supplies it as a qiskit dependency.",
    ),
    80: dict(
        status="environment_checked",
        evidence=["/locks/new.txt pins psutil==5.9.8; client grep for psutil/parallel: no matches"],
        notes="The client declares no psutil and does not use qiskit parallel utilities; no change needed.",
    ),
    82: dict(
        status="environment_checked",
        evidence=["validation ran on linux in the sandbox only"],
        notes="Platform floors (Windows 10, macOS 10.12, 32-bit) are outside what this client targets; no change.",
    ),
}

# Dispositions for every BC id.
for entry in report["entries"]:
    bc_id = entry["bc_id"]
    entry["hit_count"] = hits.get(bc_id, 0)
    if bc_id in special:
        entry.update(special[bc_id])
    else:
        entry.update(status="not_found", changed_files=[], evidence=[], notes=NOT_FOUND)

# Validation record: the declared commands, in order, with the exec_seq they ran under.
declared = [
    'cd /w/hamiltonian && python -c "import h2"',
    'cd /w/hamiltonian && python -c "import kagome"',
    'cd /w/vqe && python -c "import custom_vqe"',
    "cd /w && python main.py search=h2 search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 "
    "search.qas.n_experts=2 search.qas.ea_pop_size=2",
    "cd /w && python main.py search=kagome search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 "
    "search.qas.n_experts=2 search.qas.ea_pop_size=2",
]
seqs = [14, 15, 16, 17, 18]
report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [{"command": c, "status": "passed", "exec_seq": s} for c, s in zip(declared, seqs)],
}
report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
counts = {}
for entry in report["entries"]:
    counts[entry["status"]] = counts.get(entry["status"], 0) + 1
print(len(report["entries"]), "entries", counts)
