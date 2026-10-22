"""Fill the Stage-2 repair ledger (scratch script; lives in stage2_dir)."""
import json
import sys
from collections import Counter

REPORT, BC_LIST, LOCATE = sys.argv[1], sys.argv[2], sys.argv[3]

report = json.load(open(REPORT))
hits = {int(k): v for k, v in json.load(open(LOCATE))["hits_per_bc"].items()}

NOT_FOUND = (
    "pylocate complete run (locate-run.json, status passed, no supplemental scan needed): "
    "0 hits for this BC's patterns. Config scan: conf/ and readme.md contain no matching reference."
)

# bc_id -> (status, changed_files, evidence, notes)
DECISIONS = {
    20: ("repaired", ["model.py"], [
        "model.py:98 ansatz_custom.cnot(*cnot_element) on ansatz_custom = QuantumCircuit(n_qubits) (traced, high confidence)",
        "BC adaptation: cnot -> cx, same arguments (0.45 deprecation note)",
    ], "Repaired model.py:98 cnot -> cx. toffoli/fredkin/mct/i have no hits. Runtime use of cx is NOT verified: both main.py validation runs fail earlier, at device instantiation (BC 69)."),
    22: ("unaffected", [], [
        "hamiltonian/h2.py:26 problem.hamiltonian.second_q_op(): `problem` is the ElectronicStructureProblem from PySCFDriver.run() (qiskit_nature), not a QuantumCircuit",
        "main.py:364 hydra.utils.instantiate(cfg.search.hamiltonian).create(): H2/Kagome.create() returns a SparsePauliOp, not a QuantumCircuit",
    ], "Both low-confidence untraced hits have receivers that are not QuantumCircuit (checked by reading the code). No edit."),
    65: ("repaired", ["main.py"], [
        "main.py:21 from qiskit.utils import algorithm_globals (import hit, high confidence); absent at 1.1.0 (baseline sandbox ImportError)",
        "sandbox seq 11: qiskit_algorithms.utils.algorithm_globals importable, random_seed attribute present",
        "BC adaptation: algorithm_globals -> qiskit_algorithms.utils (1.0 note)",
    ], "Repaired main.py:21 to qiskit_algorithms.utils. Other legacy qiskit.utils modules have no hits."),
    67: ("repaired", ["main.py", "vqe/custom_vqe.py", "conf/search/h2.yaml", "conf/search/kagome.yaml", "requirements.txt"], [
        "locator hits: main.py:17 (NumPyEigensolver); vqe/custom_vqe.py:6-9 (MinimumEigensolver, VQEResult, ListOrDict, MinimumEigensolverResult, Optimizer)",
        "YAML grep (outside the Python locator): conf/search/h2.yaml:30 and kagome.yaml:28, _target_ qiskit.algorithms.optimizers.SPSA",
        "sandbox seq 11-12: qiskit_algorithms top-level, list_or_dict, minimum_eigensolvers, optimizers imports all resolve",
        "sandbox seq 13: qiskit_algorithms.minimum_eigen_solvers (old path) does not import; seq 26: qiskit_algorithms.optimizers.SPSA importable",
        "requirements.txt: qiskit-algorithms==0.3.0 added (the version pinned in /locks/new.txt)",
    ], "Repaired all qiskit.algorithms references to qiskit_algorithms. Import paths verified in the sandbox (seq 34-36 pass). SPSA _target_ is importable but not exercised by a passing main.py run."),
    68: ("manual", ["main.py", "hamiltonian/h2.py", "hamiltonian/kagome.py", "vqe/custom_vqe.py"], [
        "locator hits: hamiltonian/h2.py:2,3; hamiltonian/kagome.py:3; main.py:18; vqe/custom_vqe.py:10 (5 hits)",
        "baseline sandbox seq 5-7: ModuleNotFoundError: No module named 'qiskit.opflow'; seq 34-36 pass after repair",
        "qiskit_nature 0.7.2 installed source: qiskit_nature/second_q/mappers/qubit_mapper.py:127,147 map() returns SparsePauliOp",
        "sandbox seq 15: SparsePauliOp has apply_layout and num_qubits but no permute",
        "UNRESOLVED: main.py:188 and :193 call hamiltonian.permute(...), an opflow PauliSumOp method. No verified replacement: the BC adaptation only points to an external migration guide, the opflow source is not in the environment, and GitHub access is blocked in Stage 2.",
    ], "Partially repaired: opflow imports removed (h2.py: unused `I` import also removed); PauliSumOp/OperatorBase annotations switched to SparsePauliOp (the mapper's output type). NOT complete: main.py permute() at lines 188 and 193 untouched. apply_layout may be the equivalent, but its semantics vs opflow permute are unverified, so it was not applied. Decision needed."),
    69: ("manual", [], [
        "conf/search/h2.yaml:9 _target_ qiskit.providers.fake_provider.FakeCasablanca; conf/search/kagome.yaml:8 _target_ qiskit.providers.fake_provider.FakeGuadalupe (YAML; not seen by the Python locator; found by grep of conf/)",
        "sandbox seq 24-25 and 37-38: Hydra \"Error locating target 'qiskit.providers.fake_provider.FakeCasablanca'\" / FakeGuadalupe",
        "sandbox seq 27, 29: FakeCasablanca/FakeGuadalupe absent from qiskit.providers.fake_provider in 1.1.0 (ImportError)",
        "sandbox seq 28: qiskit_ibm_runtime.fake_provider provides FakeCasablancaV2 and FakeGuadalupeV2 (BackendV2)",
        "main.py:362, 366, 374 use device.configuration().n_qubits; conf comments say 'only support V1 devices'",
    ], "Manual. No V1 replacement exists in 1.1.0. The only replacements are V2 fake backends (qiskit_ibm_runtime), which have no configuration(), so switching changes the device API used in main.py and possibly create_estimator. The BC evidence does not cover that migration, so nothing was edited. Decision needed. Both main.py validation runs fail here."),
    79: ("unaffected", [], [
        "model.py:103 transpile(ansatz_custom, ..., backend=device, initial_layout=...): one QuantumCircuit, one backend",
        "BC 79 concerns a list of values broadcast across a LIST of circuits; here there is a single circuit and a single layout",
    ], "Not affected: no list of circuits is passed. No edit."),
    88: ("environment_checked", [], [
        "sandbox: Python 3.10.22 (image pybd-py:3.10)",
    ], "Python 3.7 is not in use; the sandbox runs 3.10.22."),
    89: ("environment_checked", [], [
        "sandbox seq 39: symengine 0.11.0 installed; pinned at 0.11.0 in /locks/new.txt",
    ], "Meets the 0.11 minimum."),
    90: ("environment_checked", [], [
        "grep of workspace: no references to plot_gate_map, plot_coupling_map, plot_error_map, plot_circuit_layout",
    ], "graphviz is not used by the client and is not installed; not needed."),
    91: ("environment_checked", [], [
        "grep of workspace: no references to parallel_map, num_processes, QISKIT_NUM_PROCS",
    ], "The client does not depend on the process-count configuration. psutil 5.9.8 is in the lock."),
    92: ("environment_checked", [], [
        "sandbox seq 39: rustworkx 0.14.2 installed (minimum 0.14.0 from 1.0)",
        "requirements.txt:13 declares rustworkx==0.12.1 (below the minimum)",
    ], "The installed environment meets the minimum. The manifest declares 0.12.1, which does not. The update policy covers qiskit only, so the manifest was NOT changed. Flagged for the user."),
    93: ("environment_checked", [], [
        "sandbox seq 31: uv pip install from /locks/new.txt and /tools/wheelhouse shows no build step",
    ], "No source build happened in the sandbox install, so no Rust toolchain was needed for this environment."),
    94: ("environment_checked", [], [
        "validation host is Linux (sandbox pybd-py:3.10)",
    ], "macOS wheels: not applicable on this host; not verified on macOS."),
    95: ("environment_checked", ["requirements.txt"], [
        "grep of workspace: no references to qiskit-terra or qiskit_terra",
        "requirements.txt declares qiskit==1.1.0; sandbox seq 32: qiskit 1.1.0 installed",
    ], "The client has no qiskit-terra references. The distribution is declared as qiskit."),
}

entries = []
for e in report["entries"]:
    bc = e["bc_id"]
    e["hit_count"] = hits.get(bc, 0)
    if bc in DECISIONS:
        status, files, evidence, notes = DECISIONS[bc]
    elif e["hit_count"] == 0:
        status, files, evidence, notes = "not_found", [], [NOT_FOUND], ""
    else:
        raise SystemExit(f"BC {bc} has {e['hit_count']} hit(s) but no decision")
    e.update(status=status, changed_files=files, evidence=evidence, notes=notes)
    entries.append(e)

report["entries"] = entries
report["extra_install_commands"] = []
json.dump(report, open(REPORT, "w"), indent=2)
print("entries", len(entries))
print(Counter(e["status"] for e in entries))
