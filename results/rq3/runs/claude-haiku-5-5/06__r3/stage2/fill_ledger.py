"""Fill the Stage-2 repair ledger dispositions (scratch script, lives in stage2_dir)."""
import json
import sys

LEDGER = sys.argv[1]
HANDOFF = sys.argv[2]

VALIDATION_COMMANDS = [
    'cd /w/hamiltonian && python -c "import h2"',
    'cd /w/hamiltonian && python -c "import kagome"',
    'cd /w/vqe && python -c "import custom_vqe"',
    "cd /w && python main.py search=h2 search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2",
    "cd /w && python main.py search=kagome search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2",
]
# exec_seq printed by sandbox.py exec for the final, post-install runs
VALIDATION_SEQ = [30, 31, 32, 33, 34]

NOT_FOUND = "AST locator (locator2.json): 0 hits for this BC in the client."

special = {
    6: dict(
        status="repaired",
        hit_count=1,
        changed_files=["model.py"],
        evidence=[
            "py_locate hits_per_bc[6]=1: model.py:98 `ansatz_custom.cnot(*cnot_element)` (medium, resolver)",
            "ast_context model.py:97-98: ansatz_custom is the QuantumCircuit built in the same function",
            "BC Adaptation_method: qc.cnot(a, b) -> qc.cx(a, b)",
        ],
        notes="Replaced with `ansatz_custom.cx(*cnot_element)`; arguments unchanged. "
              "The other removed duplicates (toffoli, fredkin, mct, i) have no call sites.",
    ),
    7: dict(
        status="unaffected",
        hit_count=2,
        changed_files=[],
        evidence=[
            "py_locate hits_per_bc[7]=2: hamiltonian/h2.py:26 (`problem.hamiltonian`, untraced, low); main.py:364 (`cfg.search.hamiltonian`, untraced, low)",
        ],
        notes="Neither hit is QuantumCircuit.hamiltonian. h2.py:26 reads the `hamiltonian` attribute of a qiskit_nature "
              "problem from driver.run(); main.py:364 reads a Hydra config key. The client calls no snapshot, squ, "
              "diagonal, isometry/iso, uc, ucrx, ucry or ucrz. Not edited.",
    ),
    68: dict(
        status="not_found",
        hit_count=0,
        changed_files=[],
        evidence=[
            "py_locate hits_per_bc[68]=0",
            "grep of the client: no reference to FakeProvider, FakeJob, FakeQobj, FakeBackendV2, FakeBackend5QV2 or FakeQasmSimulator",
        ],
        notes="The client imports only qiskit.providers.fake_provider.fake_backend.FakeBackend, which still exists at 1.1.0 "
              "(checked in the sandbox).",
    ),
    69: dict(
        status="repaired",
        hit_count=0,
        changed_files=["conf/search/h2.yaml", "conf/search/kagome.yaml"],
        evidence=[
            "py_locate hits_per_bc[69]=0 (the locator reads .py files only); text search of the client: conf/search/h2.yaml:9 FakeCasablanca, conf/search/kagome.yaml:8 FakeGuadalupe",
            "sandbox: `from qiskit.providers.fake_provider import FakeCasablanca` and FakeGuadalupe fail with ImportError at 1.1.0 (before the edit)",
            "sandbox: qiskit_ibm_runtime 0.24.0 fake_provider.FakeCasablanca / FakeGuadalupe are V1 backends (FakePulseBackend, configuration() present, 7 and 16 qubits) — the same devices the configs named",
        ],
        notes="`_target_` retargeted to qiskit_ibm_runtime.fake_provider.FakeCasablanca and FakeGuadalupe. The V1 API is kept, so "
              "main.py's device.configuration().n_qubits calls are unchanged. The noisy estimator path "
              "(create_estimator with noise: true, BackendEstimator(backend=device)) is not exercised by the validation commands.",
    ),
    70: dict(
        status="not_found",
        hit_count=0,
        changed_files=[],
        evidence=["py_locate hits_per_bc[70]=0", "grep of the client: no ConfigurableFakeBackend reference"],
        notes=NOT_FOUND,
    ),
    71: dict(
        status="repaired",
        hit_count=5,
        changed_files=["hamiltonian/h2.py", "hamiltonian/kagome.py", "main.py", "vqe/custom_vqe.py"],
        evidence=[
            "py_locate hits_per_bc[71]=5: hamiltonian/h2.py:2,3; hamiltonian/kagome.py:3; main.py:18; vqe/custom_vqe.py:10",
            "sandbox before edit: ModuleNotFoundError: No module named 'qiskit.opflow' (h2.py:2, kagome.py:3 import checks)",
            "sandbox: qiskit_nature 0.7.2 JordanWignerMapper.map and LogarithmicMapper.map are annotated to return SparsePauliOp",
            "sandbox: SparsePauliOp.apply_layout(layout, num_qubits) maps qubit i to layout[i] and expands to num_qubits (tested on a sample operator)",
        ],
        notes="PauliSumOp / OperatorBase imports and annotations -> qiskit.quantum_info.SparsePauliOp (the type the mappers return "
              "and the primitives accept). The unused `from qiskit.opflow import I` in h2.py is removed. "
              "PauliSumOp.permute -> SparsePauliOp.apply_layout(layout, num_qubits=device_n_qubits) at the two sites in main.py, "
              "because SparsePauliOp has no permute in 1.1. The old opflow source is not available in this environment, so the "
              "equivalence of permute and apply_layout rests on the qubit i -> layout[i] convention, not on a side-by-side run. "
              "RequireInfo (what the client computes with opflow): the client only builds the Hamiltonian and passes it to the "
              "estimator and NumPyEigensolver, which take SparsePauliOp.",
    ),
    72: dict(
        status="repaired",
        hit_count=6,
        changed_files=["main.py", "vqe/custom_vqe.py", "conf/search/h2.yaml", "conf/search/kagome.yaml"],
        evidence=[
            "py_locate hits_per_bc[72]=6: main.py:17; vqe/custom_vqe.py:6 (x2), 7, 8, 9",
            "yaml (not in the .py locator): conf/search/h2.yaml:30 and conf/search/kagome.yaml:28 `_target_: qiskit.algorithms.optimizers.SPSA`",
            "sandbox: qiskit_algorithms 0.3.0 exports MinimumEigensolver, VQEResult, NumPyEigensolver, MinimumEigensolverResult, "
            "list_or_dict.ListOrDict, optimizers.Optimizer and optimizers.SPSA",
        ],
        notes="Imports -> qiskit_algorithms (the package named by the BC note). MinimumEigensolverResult is imported from the top-level "
              "package, because qiskit_algorithms.minimum_eigen_solvers does not exist. The client uses no QuantumInstance- or "
              "opflow-based algorithm (grep), so the BC's RequireInfo gap does not apply. The SPSA targets are retargeted in both YAMLs. "
              "qiskit-algorithms 0.3.0 is added to requirements.txt.",
    ),
    73: dict(
        status="not_found",
        hit_count=0,
        changed_files=[],
        evidence=["py_locate hits_per_bc[73]=0", "grep of the client: no QuantumInstance reference"],
        notes=NOT_FOUND,
    ),
    75: dict(
        status="repaired",
        hit_count=1,
        changed_files=["main.py"],
        evidence=[
            "py_locate hits_per_bc[75]=1: main.py:21 `from qiskit.utils import algorithm_globals`",
            "sandbox: qiskit_algorithms.utils.algorithm_globals imports",
        ],
        notes="Import -> `from qiskit_algorithms.utils import algorithm_globals` (the 0.45 note's path). The client uses only "
              "algorithm_globals.random_seed (main.py:306). arithmetic, circuit_utils, entangler_map, name_unnamed_args and "
              "validation are not used by the client.",
    ),
    62: dict(
        status="not_found",
        hit_count=0,
        changed_files=[],
        evidence=["py_locate hits_per_bc[62]=0", "validation: main.py h2 and kagome runs, exec_seq 33 and 34, passed"],
        notes="No transpile call broadcasts a list of layouts over several circuits; model.py passes one circuit with one "
              "initial_layout. The validation runs exercise that call path.",
    ),
    76: dict(
        status="not_found",
        hit_count=0,
        changed_files=[],
        evidence=["py_locate hits_per_bc[76]=0"],
        notes="Int1, Int2 and classical_function are not imported from qiskit.circuit by the client.",
    ),
    77: dict(
        status="environment_checked",
        hit_count=0,
        changed_files=["requirements.txt"],
        evidence=[
            "requirements.txt: qiskit==0.41.0 -> qiskit==1.1.0 (the distribution is now `qiskit`; the client declares no qiskit-terra)",
            "the client has no setup.py or pyproject.toml dependency block",
        ],
        notes="Only manifest is requirements.txt; updated per dependency_policy=update.",
    ),
    78: dict(
        status="environment_checked",
        hit_count=0,
        changed_files=[],
        evidence=["sandbox python 3.10.22 (pybd-py:3.10) satisfies >=3.8"],
        notes="The client declares no requires-python.",
    ),
    79: dict(
        status="environment_checked",
        hit_count=0,
        changed_files=["requirements.txt"],
        evidence=[
            "sandbox: symengine 0.11.0 and rustworkx 0.14.2 installed from /locks/new.txt (floors symengine>=0.11, rustworkx>=0.14.0 met)",
            "requirements.txt rustworkx==0.12.1 was below the 0.14.0 floor -> rustworkx==0.14.2",
        ],
        notes="kagome.py (rustworkx PyGraph) runs under the new pin (validation exec_seq 34). symengine is pulled in by qiskit 1.1 "
              "and the client does not declare it.",
    ),
    80: dict(
        status="environment_checked",
        hit_count=0,
        changed_files=[],
        evidence=["sandbox is a Linux container (pybd-py:3.10)"],
        notes="Windows and 32-bit platform floors do not apply to this Linux sandbox, and the client builds no binaries.",
    ),
    81: dict(
        status="environment_checked",
        hit_count=0,
        changed_files=[],
        evidence=["requirements.txt declares no extras"],
        notes="bip-mapper and toqm extras are not declared by the client.",
    ),
}

report = json.load(open(LEDGER))
handoff = json.load(open(HANDOFF))
bc_ids = [e["bc_id"] for e in report["entries"]]
assert len(bc_ids) == 82, len(bc_ids)

new_entries = []
for e in report["entries"]:
    bc = e["bc_id"]
    if bc in special:
        d = dict(special[bc])
    elif bc in (0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
                31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56,
                57, 58, 59, 60, 61, 63, 64, 65, 66, 67, 74):
        d = dict(status="not_found", hit_count=0, changed_files=[],
                 evidence=[f"py_locate hits_per_bc[{bc}]=0"], notes=NOT_FOUND)
    else:
        raise SystemExit(f"no disposition planned for BC {bc}")
    d["bc_id"] = bc
    new_entries.append(d)

report["entries"] = new_entries
report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": c, "status": "passed", "exec_seq": s}
        for c, s in zip(VALIDATION_COMMANDS, VALIDATION_SEQ)
    ],
}
json.dump(report, open(LEDGER, "w"), indent=2)
print("wrote", LEDGER, len(new_entries), "entries")
