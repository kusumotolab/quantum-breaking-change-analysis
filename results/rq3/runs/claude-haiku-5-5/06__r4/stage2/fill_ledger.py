import json
import sys

LEDGER = sys.argv[1]
r = json.load(open(LEDGER))

REPO_EVID_NOT_FOUND = "grep over client *.py and conf/*.yaml: no occurrence of the removed name"

decided = {}


def put(ids, status, files, evidence, notes):
    for i in ids:
        decided[i] = (status, files, evidence, notes)


put(
    [15],
    "repaired",
    ["model.py"],
    [
        "model.py:98 cnot(*cnot_element) -> cx(*cnot_element); BC Adaptation: qc.cnot -> qc.cx",
        "validation: main.py h2 and kagome runs exit 0 (exec_seq 17, 18)",
    ],
    "Only cnot is used by the client (toffoli, fredkin, mct, i not referenced). The commented-out line 96 is left unchanged.",
)

put(
    [67],
    "repaired",
    ["conf/search/h2.yaml", "conf/search/kagome.yaml"],
    [
        "BC Adaptation points to qiskit_ibm_runtime.fake_provider; installed qiskit-ibm-runtime 0.24.0 exports V1 FakeCasablanca (configuration().n_qubits=7) and FakeGuadalupe (16), sandbox probe",
        "FakeBackend (fake_provider.fake_backend, still present in 1.1, sandbox probe) is used in main.py:18/35 and model.py:16/64/131: unaffected",
        "validation: main.py h2 and kagome runs exit 0 (exec_seq 17, 18)",
    ],
    "The removed names were the config _target_ strings FakeCasablanca (h2.yaml) and FakeGuadalupe (kagome.yaml); both now point to qiskit_ibm_runtime.fake_provider. GenericBackendV2 was not used because the BC says it changes results. Not verified: the replacement's device data was not compared with qiskit 0.41's fake backends (no 0.41 copy is available here). Loading a V1 fake emits a DeprecationWarning from qiskit-ibm-runtime 0.24. qiskit-ibm-runtime is now declared in requirements.txt.",
)

put(
    [70],
    "repaired",
    ["main.py"],
    [
        "qiskit_algorithms.utils.algorithm_globals imports in the new environment (sandbox probe)",
        "main.py:306 set_seed() runs in both validation runs (exec_seq 17, 18)",
    ],
    "Only algorithm_globals is used from qiskit.utils (main.py:21 import, main.py:306 seed assignment). The BC's RequireInfo asked for verification of the external package; it was checked by importing it in the sandbox, not from upstream source.",
)

put(
    [71],
    "repaired",
    ["main.py", "vqe/custom_vqe.py", "conf/search/h2.yaml", "conf/search/kagome.yaml"],
    [
        "qiskit_algorithms 0.3.0 exports NumPyEigensolver, VQEResult, MinimumEigensolver, MinimumEigensolverResult, ListOrDict (qiskit_algorithms.list_or_dict), Optimizer and SPSA (qiskit_algorithms.optimizers): import probe in the sandbox",
        "validation: custom_vqe import (exec_seq 16) and both main runs exit 0 (exec_seq 17, 18)",
    ],
    "No QuantumInstance-based algorithm is used by the client. Moved: NumPyEigensolver (main.py:17), the VQE interface and result types (custom_vqe.py), SPSA target in both configs. The module path minimum_eigen_solvers became minimum_eigensolvers.",
)

put(
    [72],
    "repaired",
    ["hamiltonian/h2.py", "hamiltonian/kagome.py", "main.py", "vqe/custom_vqe.py"],
    [
        "qiskit-nature 0.7.2 JordanWignerMapper.map returns SparsePauliOp (sandbox signature probe); the client's operator type is now SparsePauliOp throughout",
        "SparsePauliOp.apply_layout(layout, num_qubits) in 1.1 (sandbox source): operator qubit i is composed onto physical qubit layout[i]",
        "numerical check in the sandbox: a 4-qubit circuit placed on layout [0,3,5,1] of 7 qubits gives the same <H> as the logical circuit with H.apply_layout([0,3,5,1], 7); the identity placement does not (0.0524 vs 0.1858)",
        "validation: custom_vqe import (exec_seq 16) and both main runs exit 0 (exec_seq 17, 18)",
    ],
    "PauliSumOp -> SparsePauliOp in annotations and docstrings; unused `from qiskit.opflow import I` removed from h2.py. PauliSumOp.permute -> apply_layout(layout, num_qubits=device_n_qubits) at the two main.py branches where the device is larger than the Hamiltonian; num_qubits is the device size so the observable matches the device-sized ansatz. UNVERIFIED: the 0.41 PauliSumOp.permute qubit convention and the Opflow migration guide could not be checked (no GitHub or web access in Stage 2). The equivalence rests on the 1.1 convention check above and on the assumption that the 0.41 client placed qubits the same way. The h2 None-layout branch (main.py:188) is exercised by the h2 validation run; the list-layout branch (main.py:193) is not exercised by any validation command, and its ListConfig argument was checked only by the probe above.",
)

put(
    [78],
    "repaired",
    ["requirements.txt"],
    [
        "kagome.py imports rustworkx; sandbox has rustworkx 0.14.2 installed",
    ],
    "rustworkx==0.12.1 raised to rustworkx==0.14.2 (1.0 requires >=0.14.0).",
)

put(
    [75],
    "environment_checked",
    [],
    [
        "sandbox: qiskit 1.1.0 installed; qiskit-terra not installed (importlib.metadata probe)",
        "no qiskit-terra pin in any manifest (requirements.txt declares qiskit==1.1.0)",
    ],
    "The client never declared qiskit-terra; the qiskit pin was updated directly.",
)

put(
    [76],
    "environment_checked",
    [],
    ["sandbox: Python 3.10.22 (requirement >=3.8)"],
    "Client runs on the sandbox's Python 3.10.",
)

put(
    [79],
    "environment_checked",
    [],
    ["sandbox: symengine 0.11.0 installed by the environment lock (requirement >=0.11)"],
    "The client does not declare symengine; the environment provides it.",
)

put(
    [81],
    "environment_checked",
    [],
    ["sandbox: x86_64 Linux, Python 3.10.22"],
    "Only Linux x86_64 was checked; other platforms were not verified.",
)

put(
    [82],
    "environment_checked",
    [],
    ["sandbox: install commands built the environment from the lock; validation passed"],
    "Applies only to source builds. This repair did not build Qiskit from source, so the Rust toolchain requirement does not apply here.",
)

put(
    [16],
    "unaffected",
    [],
    [
        "hit h2.py:26 problem.hamiltonian.second_q_op(): qiskit-nature problem attribute, not a QuantumCircuit",
        "hit main.py:364 hydra.utils.instantiate(cfg.search.hamiltonian).create(): the client's own Hamiltonian class method",
    ],
    "Both hits are low-confidence untraced matches; the client calls no QuantumCircuit extension method (snapshot, squ, diagonal, hamiltonian, isometry, iso, uc*).",
)

put(
    [54],
    "unaffected",
    [],
    [
        "model.py:103 transpile(...) passes no approximation_degree; 1.1 transpile default approximation_degree=1.0 (inspect.signature in sandbox)",
    ],
    "Not verified: the 0.41 default for this path was not checked here.",
)

put(
    [59],
    "unaffected",
    [],
    ["vqe/custom_vqe.py:39 estimator.run([circuit], [operator], [x]) passes a SparsePauliOp in a list, not a PauliList"],
    "The PauliList trigger is not present.",
)

put(
    [60],
    "unaffected",
    [],
    ["model.py:103 transpile(ansatz_custom, ...) is the only transpile call in the client and takes one circuit, not a list"],
    "The BC asked for a manual check of every transpile call; the single call was checked.",
)

put(
    [74],
    "unaffected",
    [],
    [
        "main.py:16 from qiskit import qpy (already the replacement for qiskit.circuit.qpy_serialization)",
        "qpy.dump(circuit, fileobj) matches the 1.1 signature (sandbox); the call runs in both validation runs",
    ],
    "No change needed.",
)

put([77], "not_found", [], [REPO_EVID_NOT_FOUND + " psutil"], "The client does not import psutil; it is only in the environment lock.")
put([80], "not_found", [], [REPO_EVID_NOT_FOUND + " (plot_gate_map, plot_coupling_map, plot_error_map, plot_circuit_layout)"], "No graphviz-dependent plotting in the client.")
put([19, 20], "not_found", [], [REPO_EVID_NOT_FOUND + " (QuantumCircuit.metadata / DAGCircuit.metadata)"], "model.py's metadata is the client's own dict attribute, not a circuit's.")
put([2], "not_found", [], [REPO_EVID_NOT_FOUND + " (from qiskit import Aer, qiskit.Aer)"], "The client imports qiskit_aer directly (main.py:22, custom_vqe.py:12).")

for i in range(83):
    if i in decided:
        continue
    put([i], "not_found", [], [REPO_EVID_NOT_FOUND], "")

commands = [
    ('cd /w/hamiltonian && python -c "import h2"', 14),
    ('cd /w/hamiltonian && python -c "import kagome"', 15),
    ('cd /w/vqe && python -c "import custom_vqe"', 16),
    ("cd /w && python main.py search=h2 search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2", 17),
    ("cd /w && python main.py search=kagome search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2", 18),
]

for e in r["entries"]:
    status, files, evidence, notes = decided[e["bc_id"]]
    e["status"] = status
    e["changed_files"] = files
    e["evidence"] = evidence
    e["notes"] = notes

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "passed",
    "commands": [{"command": c, "status": "passed", "exec_seq": s} for c, s in commands],
}

json.dump(r, open(LEDGER, "w"), indent=2)
print("entries", len(r["entries"]))
