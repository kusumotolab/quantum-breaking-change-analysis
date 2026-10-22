import json, sys

path = sys.argv[1]
r = json.load(open(path))
hits = {2: 12, 3: 12, 7: 2, 25: 2, 28: 1}
NF = "Locator complete run: 0 candidate locations for this BC. Text search of the client found no use of the removed names."
disp = {}
for i in list(range(0, 2)) + list(range(4, 7)) + list(range(8, 28)) + list(range(29, 36)):
    disp[i] = ("not_found", [], [], NF)

disp[2] = ("repaired",
    ["main.py", "vqe/custom_vqe.py", "conf/search/h2.yaml", "conf/search/kagome.yaml", "requirements.txt"],
    ["sandbox exec seq 26-28 (imports of h2, kagome, custom_vqe) passed", "sandbox exec seq 30 (main.py search=kagome) exit 0"],
    "Imports moved from qiskit.algorithms to qiskit_algorithms (qiskit_algorithms.minimum_eigensolvers for MinimumEigensolverResult, qiskit_algorithms.list_or_dict, qiskit_algorithms.optimizers). "
    "NumPyEigensolver, VQEResult, MinimumEigensolver, SPSA are primitive-based and exist in qiskit-algorithms 0.3.0; no QuantumInstance-based class is used by the client, so the no-replacement caveat in RequireInfo does not apply. "
    "conf/search/*.yaml: SPSA _target_ moved to qiskit_algorithms.optimizers.SPSA. "
    "Outside the BC list (no BC in bc_final_list covers it): conf/search/*.yaml FakeCasablanca/FakeGuadalupe _target_ moved from qiskit.providers.fake_provider (absent in 1.1.0; verified by ImportError in sandbox) to qiskit_ibm_runtime.fake_provider (same names, V1 FakeBackend subclasses per sandbox probe). "
    "requirements.txt: qiskit==0.41.0 -> qiskit==1.1.0; qiskit-nature==0.5.2 -> 0.7.2 (the locked version the validated env installs); added qiskit-algorithms==0.3.0 and qiskit-ibm-runtime==0.24.0 (both in /locks/new.txt). qiskit-ibmq-provider==0.20.0 left untouched: no client import, not installed in the new env, flagged for review.")

disp[3] = ("manual",
    ["hamiltonian/h2.py", "hamiltonian/kagome.py", "main.py", "vqe/custom_vqe.py"],
    ["sandbox exec seq 29 (main.py search=h2) FAILED: AttributeError: 'SparsePauliOp' object has no attribute 'permute' at main.py:188 (main.py:193 is the same call)"],
    "Opflow imports and type annotations migrated to qiskit.quantum_info.SparsePauliOp (what qiskit-nature 0.7.2 mappers return, per sandbox signature probe); unused `from qiskit.opflow import I` removed from hamiltonian/h2.py; OperatorBase in custom_vqe.py replaced by SparsePauliOp. "
    "NOT RESOLVED: PauliSumOp.permute(...) at main.py:188 and main.py:193 has no verified SparsePauliOp equivalent. SparsePauliOp.apply_layout(list) exists in 1.1.0, but whether its permutation direction matches the 0.41 opflow permute could not be checked: the Stage-1 migration guide (qisk.it/opflow_migration) was not fetched, GitHub access is blocked in Stage 2, and no local qiskit 0.41 source is available. "
    "Left unchanged rather than guessed. Decider: the PauliSumOp.permute -> SparsePauliOp mapping in the opflow migration guide or the 0.23.1 source of PauliSumOp.permute. h2 validation cannot pass until it is settled.")

disp[7] = ("unaffected", [], [],
    "Two low-confidence untraced hits, neither a QuantumCircuit attribute: hamiltonian/h2.py:26 `problem.hamiltonian.second_q_op()` (qiskit-nature problem attribute) and main.py:364 `hydra.utils.instantiate(cfg.search.hamiltonian)` (config key). No call of snapshot/squ/diagonal/hamiltonian/iso/isometry/uc/ucrx/ucry/ucrz on a circuit exists in the client.")

disp[25] = ("repaired", ["main.py"],
    ["sandbox exec seq 30 (main.py search=kagome) exit 0"],
    "main.py:21 `from qiskit.utils import algorithm_globals` -> `from qiskit_algorithms.utils import algorithm_globals` (the Before->After of BC 25; sandbox import of qiskit_algorithms.utils.algorithm_globals verified). main.py:306 `algorithm_globals.random_seed = seed` is unchanged and needs no edit.")

disp[28] = ("repaired", ["model.py"],
    ["sandbox exec seq 30 (main.py search=kagome) exit 0; model.py:98 runs in that path"],
    "model.py:98 `ansatz_custom.cnot(*cnot_element)` -> `ansatz_custom.cx(*cnot_element)` (BC 28 Before->After; cnot_element is a (control, target) pair, so the argument shape is unchanged).")

for i in (36, 37, 38, 39):
    pass
disp[36] = ("environment_checked", [], ["sandbox python 3.10.22 (image pybd-py:3.10, sandbox version probe)"],
    "Python 3.7 no longer applies: the environment runs Python 3.10.22. The client declares no python_requires.")
disp[37] = ("environment_checked", [], ["sandbox install of /locks/new.txt; symengine==0.11.0 is installed"],
    "symengine >= 0.11 floor is met by the installed symengine 0.11.0. The client does not declare symengine, and nothing was changed.")
disp[38] = ("environment_checked", [], ["grep: no plot_gate_map/plot_coupling_map/plot_error_map/plot_* in the client"],
    "The client does not call any Graphviz-backed visualization, so no system Graphviz is needed for validation. Lattice.draw in hamiltonian/kagome.py is matplotlib-based.")
disp[39] = ("environment_checked", [], ["grep: no toqm / bip-mapper references in the client; requirements.txt does not declare the extras"],
    "The client uses neither the toqm nor the bip-mapper extra, so their removal does not affect it.")

for e in r["entries"]:
    st, files, ev, note = disp[e["bc_id"]]
    e["status"] = st
    e["hit_count"] = hits.get(e["bc_id"], 0)
    e["changed_files"] = files
    e["evidence"] = ev
    e["notes"] = note

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": 'cd /w/hamiltonian && python -c "import h2"', "status": "passed", "exec_seq": 26},
        {"command": 'cd /w/hamiltonian && python -c "import kagome"', "status": "passed", "exec_seq": 27},
        {"command": 'cd /w/vqe && python -c "import custom_vqe"', "status": "passed", "exec_seq": 28},
        {"command": "cd /w && python main.py search=h2 search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2", "status": "failed", "exec_seq": 29},
        {"command": "cd /w && python main.py search=kagome search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2", "status": "passed", "exec_seq": 30},
    ],
}
json.dump(r, open(path, "w"), indent=2)
print("entries:", len(r["entries"]), "statuses:", sorted({e["status"] for e in r["entries"]}))
