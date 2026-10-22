import json, subprocess, sys
LIB = "/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.42.0-1.3.2__r1/library"
OUT = "/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.42.0-1.3.2__r1/work/bc_final_list.json"

def note(path):
    p = "releasenotes/notes/" + path
    r = subprocess.run(["git", "-C", LIB, "cat-file", "-e", "1.3.2:" + p])
    assert r.returncode == 0, p
    return p

BCS = []
def bc(desc, refs, bc_type, typ, targets=None, adapt="", info=None, argFilters=None, moduleName=None):
    o = {"Id": len(BCS), "BC_description": desc, "Reference": refs, "bc_type": bc_type}
    co = {"type": typ}
    if targets is not None: co["targets"] = targets
    if argFilters: co["argFilters"] = argFilters
    if moduleName: co["moduleName"] = moduleName
    o["Changed_object"] = co
    o["Adaptation_method"] = adapt
    o["RequireInfoFlag"] = bool(info)
    o["RequireInfo"] = info or ""
    BCS.append(o)

def T(fqn, member=None, uncertain=False):
    d = {"fqn": fqn, "member": member}
    if member is not None: d["uncertain"] = bool(uncertain)
    return d
def mods(*fqns): return [T(f) for f in fqns]

QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
def QCm(m, u=False): return [T(c, m, u) for c in QC]
TAG = "Source-verified: present at tag 0.23.2, absent at tag 1.3.2 (git show/ls-tree on the library clone)."

# 0 execute
bc("Qiskit 1.0.0 removed `qiskit.execute_function.execute` and the top-level `qiskit.execute` function (and the `qiskit.execute_function` module). "
   "`qiskit/execute_function.py` exists at 0.23.2 and not at 1.3.2; `qiskit/__init__.py` at 1.3.2 no longer imports `execute`. " + TAG,
   [note("1.0/remove-execute-699e9aca1662c174.yaml")], "method_removal", "reference",
   mods("qiskit.execute", "qiskit.execute_function", "qiskit.execute_function.execute"),
   "Before: `from qiskit import execute; job = execute(circuit, backend)`  After: `from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)` (release note; the Sampler primitive / BackendSampler is the alternative). Options such as shots go to backend.run(); transpile options go to transpile().")
# 1 BasicAer
bc("Qiskit 1.0.0 removed `qiskit.BasicAer` and the `qiskit.providers.basicaer` module (BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy, BasicAerError...). The new provider is `qiskit.providers.basic_provider` and has no global instance.",
   [note("1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml")], None, "reference",
   mods("qiskit.BasicAer", "qiskit.providers.basicaer"),
   "Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')`  After: `from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')`. Statevector simulator -> `qiskit.quantum_info.Statevector(qc)`; unitary simulator -> `qiskit.quantum_info.Operator(qc).data` (mapping table in the release note). Class renames: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.")
# 2 Aer hooks
bc("Qiskit 1.0.0 removed the `qiskit.Aer` object and the `qiskit.providers.aer` namespace hook (import redirect to `qiskit_aer`) deprecated in 0.46. `qiskit/namespace.py` is gone at 1.3.2 and `qiskit/__init__.py` no longer defines `Aer`.",
   [note("1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml")], "alias_removal", "reference",
   mods("qiskit.Aer", "qiskit.providers.aer"),
   "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator`  After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (qiskit_aer must be installed separately; release note says it is a drop-in replacement).")
# 3 IBMQ
bc("Qiskit 1.0.0 removed the deprecated `qiskit.IBMQ` alias (lazy redirect to `qiskit.providers.ibmq.IBMQ`); `qiskit-ibmq-provider` was retired.",
   [note("1.0/remove-ibmq-4bb57a04991da9af.yaml")], "alias_removal", "reference",
   mods("qiskit.IBMQ"),
   "Migrate to the `qiskit-ibm-provider` package per its migration guide (https://github.com/Qiskit/qiskit-ibm-provider/blob/stable/0.6/docs/tutorials/Migration_Guide_from_qiskit-ibmq-provider.ipynb). The exact replacement code depends on the client's use of IBMQ.",
   info="The release note gives no concrete Before->After snippet, only a pointer to the external provider migration guide; the fix depends on how IBMQ was used (account loading, backend selection).")
# 4 extensions module
bc("Qiskit 1.0.0 removed the `qiskit.extensions` package (UnitaryGate, Initialize, Isometry, UCGate, DiagonalGate, HamiltonianGate, SingleQubitUnitary, Snapshot, ExtensionError, ...). The operations remain importable from `qiskit.circuit.library` except SingleQubitUnitary (use UnitaryGate), Snapshot (use Aer save instructions) and ExtensionError.",
   [note("1.0/remove-extensions-ce520ba419c93c58.yaml")], None, "reference",
   mods("qiskit.extensions"),
   "Before: `from qiskit.extensions import UnitaryGate, Initialize`  After: `from qiskit.circuit.library import UnitaryGate, Initialize` (also DiagonalGate, HamiltonianGate, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate). `SingleQubitUnitary` -> `UnitaryGate`. Snapshot/ExtensionError have no replacement.")
# 5 QuantumCircuit methods removed with extensions + duplicates
bc("Qiskit 1.0.0 removed QuantumCircuit methods that were monkeypatched in by `qiskit.extensions` (snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz) and the duplicated aliases cnot, toffoli, fredkin, mct, i. At 0.23.2 `QuantumCircuit.cnot/toffoli/fredkin/mct/i` are defined in quantumcircuit.py and the others assigned in qiskit/extensions/*; none exist at 1.3.2.",
   [note("1.0/remove-extensions-ce520ba419c93c58.yaml")], "method_removal", "reference",
   sum([QCm(m, True) for m in ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz", "cnot", "toffoli", "fredkin", "mct"]], []) + QCm("i"),
   "`qc.cnot(a,b)` -> `qc.cx(a,b)`; `qc.toffoli(...)` -> `qc.ccx(...)`; `qc.fredkin(...)` -> `qc.cswap(...)`; `qc.mct(...)` -> `qc.mcx(...)`; `qc.i(q)` -> `qc.id(q)`. For the extension methods, append the gate from `qiskit.circuit.library` instead, e.g. `qc.append(UnitaryGate(m), [q])` / `qc.append(Isometry(...), qubits)`.")
# 6 opflow
bc("Qiskit 1.0.0 removed `qiskit.opflow` (deprecated in 0.24/0.44).", [note("1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml")], None, "reference",
   mods("qiskit.opflow"), "Migrate per the Opflow Migration Guide (https://qisk.it/opflow_migration): operator classes in `qiskit.quantum_info` (SparsePauliOp, Pauli, Operator, Statevector) and primitives (Estimator/Sampler).",
   info="The release note only links an external migration guide; the mapping from each opflow class to quantum_info/primitives is not given in the repository, so a concrete Before->After cannot be authored without that page.")
# 7 algorithms
bc("Qiskit 1.0.0 removed the `qiskit.algorithms` module (VQE, QAOA, optimizers such as L_BFGS_B/COBYLA, AmplitudeEstimation, ...). It moved to the standalone `qiskit_algorithms` package. `qiskit/algorithms` has 171 files at 0.23.2 and none at 1.3.2.",
   [note("1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml")], None, "reference",
   mods("qiskit.algorithms"),
   "Before: `from qiskit.algorithms import VQE` / `from qiskit.algorithms.optimizers import COBYLA`  After: `pip install qiskit-algorithms`; `from qiskit_algorithms import VQE` / `from qiskit_algorithms.optimizers import COBYLA`. Note qiskit_algorithms' minimum_eigensolvers/ primitives-based API is the only one carried over; the legacy QuantumInstance-based classes (qiskit.algorithms.minimum_eigen_solvers, eigen_solvers, evolvers) have no equivalent.",
   info="Release note states the primitives-based algorithms were migrated to qiskit_algorithms but does not list per-class mapping; legacy (QuantumInstance-based) algorithm modules have no documented replacement.")
# 8 QuantumInstance and utils
bc("Qiskit 1.0.0 removed `qiskit.utils.QuantumInstance` and the modules qiskit.utils.backend_utils, mitigation, measurement_error_mitigation, run_circuits, plus qiskit.utils.arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation and `algorithm_globals` (and top-level qiskit.utils names has_aer, has_ibmq, get_entangler_map, validate_entangler_map, summarize_circuits, name_args). Verified: files absent at 1.3.2; `qiskit.utils.__init__` no longer exports them.",
   [note("1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"), note("1.0/remove-algorithm-utils-707648b69af439dc.yaml")], None, "reference",
   mods("qiskit.utils.QuantumInstance", "qiskit.utils.quantum_instance", "qiskit.utils.algorithm_globals", "qiskit.utils.backend_utils",
        "qiskit.utils.mitigation", "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits", "qiskit.utils.arithmetic",
        "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map", "qiskit.utils.name_unnamed_args", "qiskit.utils.validation",
        "qiskit.utils.has_aer", "qiskit.utils.has_ibmq", "qiskit.utils.get_entangler_map", "qiskit.utils.validate_entangler_map",
        "qiskit.utils.summarize_circuits", "qiskit.utils.name_args"),
   "Replace QuantumInstance with primitives (`qiskit.primitives.Sampler/Estimator`, or `BackendSampler/BackendEstimator`), see https://qisk.it/qi_migration. `algorithm_globals` and the arithmetic/circuit_utils/entangler_map/name_unnamed_args/validation utils moved to `qiskit_algorithms.utils` (release note).",
   info="QuantumInstance migration is described only on an external guide (https://qisk.it/qi_migration); no repo-local Before->After.")
# 9 tools
bc("Qiskit 1.0.0 removed the `qiskit.tools` package (tools.jupyter magics/widgets, tools.visualization redirect, tools.events/progressbar, tools.parallel_map, tools.monitor...). 21 files at 0.23.2, none at 1.3.2.",
   [note("1.0/remove-tools-2d13fc5ec1f45336.yaml")], None, "reference",
   mods("qiskit.tools"),
   "`from qiskit.tools.visualization import plot_histogram` -> `from qiskit.visualization import plot_histogram`; `qiskit.tools.parallel_map` -> `qiskit.utils.parallel_map`; progressbar -> e.g. tqdm; jupyter magics have no replacement.",
   info="Only the tools.visualization -> qiskit.visualization mapping and events->tqdm suggestion are in the release note; the parallel_map location (qiskit.utils) was confirmed in source, but no replacement for the jupyter magics/widgets and monitor was found in the sources read.")
# 10 qiskit.test
bc("Qiskit 1.0.0 made `qiskit.test` non-public and removed it from the package (56 files at 0.23.2, none at 1.3.2): e.g. `qiskit.test.QiskitTestCase`, `qiskit.test.mock`.",
   [note("1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml")], None, "reference", mods("qiskit.test"),
   "No alternative is provided; include equivalent test harness code in the client's own test suite (for fake backends use `qiskit.providers.fake_provider.GenericBackendV2` or `qiskit_ibm_runtime.fake_provider`).")
# 11 qasm legacy
bc("Qiskit 1.0.0 removed the legacy OpenQASM 2 parser module `qiskit.qasm` (Qasm, QasmError, node classes, pygments helpers); only data files under qiskit/qasm/libs remain at 1.3.2 (no `__init__.py`). Superseded by `qiskit.qasm2`.",
   [note("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml")], None, "reference", mods("qiskit.qasm"),
   "Before: `from qiskit.qasm import Qasm` / `Qasm(filename=f).parse()`  After: `from qiskit import qasm2; qc = qasm2.load(f)` or `qasm2.loads(s)` (QuantumCircuit.from_qasm_file/from_qasm_str still exist). The pygments helpers have no direct replacement (standalone `openqasm-pygments` package).")
# 12 ast_to_dag
bc("Qiskit 1.0.0 removed `qiskit.converters.ast_to_dag` (it consumed the removed legacy OpenQASM 2 parser AST).",
   [note("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml")], "method_removal", "reference",
   mods("qiskit.converters.ast_to_dag"),
   "Parse OpenQASM 2 into a circuit and convert: `from qiskit import qasm2; from qiskit.converters import circuit_to_dag; dag = circuit_to_dag(qasm2.load(path))`.")
# 13 QuantumCircuit.qasm
bc("Qiskit 1.0.0 removed `QuantumCircuit.qasm()`, `Instruction.qasm()` and the `QuantumRegister.qasm()` / `ClassicalRegister.qasm()` methods (deprecated in 0.46/0.25).",
   [note("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"), note("1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml")], "method_removal", "reference",
   QCm("qasm") + [T("qiskit.circuit.Instruction", "qasm"), T("qiskit.circuit.instruction.Instruction", "qasm"),
                  T("qiskit.circuit.QuantumRegister", "qasm"), T("qiskit.circuit.quantumregister.QuantumRegister", "qasm"),
                  T("qiskit.circuit.ClassicalRegister", "qasm"), T("qiskit.circuit.classicalregister.ClassicalRegister", "qasm"),
                  T("qiskit.QuantumRegister", "qasm"), T("qiskit.ClassicalRegister", "qasm")],
   "Before: `s = qc.qasm()`  After: `from qiskit import qasm2; s = qasm2.dumps(qc)` (or `qasm2.dump(qc, path)`). Register/Instruction `qasm()` have no replacement (export the whole circuit with qasm2.dump/dumps).")
# 14 bind_parameters
bc("Qiskit 1.0.0 removed `QuantumCircuit.bind_parameters` (deprecated in 0.45); `assign_parameters` is a drop-in replacement.",
   [note("1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml")], "method_removal", "reference", QCm("bind_parameters", True),
   "Before: `qc.bind_parameters({theta: 0.5})`  After: `qc.assign_parameters({theta: 0.5})`.")
# 15 header, extension_lib
bc("Qiskit 1.0.0 removed the data attributes `QuantumCircuit.header` and `QuantumCircuit.extension_lib` (internal details of the legacy OpenQASM 2 exporter).",
   [note("1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml")], "field_removal", "reference", QCm("header") + QCm("extension_lib"),
   "No replacement; remove the use. Use `qiskit.qasm2.dump(s)` for export.")
# 16 Register.name_format
bc("The class attribute `Register.name_format` (and via subclasses QuantumRegister/ClassicalRegister) was removed in 1.0.0; register names are no longer restricted to OpenQASM-2 identifiers.",
   [note("1.0/rollup-removals-ce8326ea90c0ad99.yaml")], "field_removal", "reference",
   [T("qiskit.circuit.Register", "name_format"), T("qiskit.circuit.register.Register", "name_format"),
    T("qiskit.circuit.QuantumRegister", "name_format"), T("qiskit.circuit.ClassicalRegister", "name_format"),
    T("qiskit.QuantumRegister", "name_format"), T("qiskit.ClassicalRegister", "name_format")],
   "Before: `re.match(QuantumRegister.name_format, name)`  After: no restriction exists any more; if a check is wanted use the former regular expression `[a-z][a-zA-Z0-9_]*` directly (stated in the note).")
# 17 Bit.register / index
bc("`Bit.register` and `Bit.index` (Qubit/Clbit) were removed in 1.0.0 (deprecated in 0.17). Bits only live in the context of a QuantumCircuit.",
   [note("1.0/fixes_10744-83e5f33f5db74a22.yaml")], "field_removal", "read",
   [T("qiskit.circuit.Bit", "register", True), T("qiskit.circuit.Bit", "index", True), T("qiskit.circuit.Qubit", "register", True),
    T("qiskit.circuit.Qubit", "index", True), T("qiskit.circuit.Clbit", "register", True), T("qiskit.circuit.Clbit", "index", True)],
   "Before: `qubit.index` / `qubit.register`  After: `qc.find_bit(qubit)` which returns `BitLocations(index, registers)`: `loc = qc.find_bit(qubit); loc.index; loc.registers`.")
# 18 fake_provider
old_fake = """FakeAlmaden FakeAlmadenV2 FakeArmonk FakeArmonkV2 FakeAthens FakeAthensV2 FakeAuckland FakeBelem FakeBelemV2 FakeBoeblingen FakeBoeblingenV2 FakeBogota FakeBogotaV2 FakeBrooklyn FakeBrooklynV2 FakeBurlington FakeBurlingtonV2 FakeCairo FakeCairoV2 FakeCambridge FakeCambridgeAlternativeBasis FakeCambridgeV2 FakeCasablanca FakeCasablancaV2 FakeEssex FakeEssexV2 FakeGeneva FakeGuadalupe FakeGuadalupeV2 FakeHanoi FakeHanoiV2 FakeJakarta FakeJakartaV2 FakeJohannesburg FakeJohannesburgV2 FakeKolkata FakeKolkataV2 FakeLagos FakeLagosV2 FakeLima FakeLimaV2 FakeLondon FakeLondonV2 FakeManhattan FakeManhattanV2 FakeManila FakeManilaV2 FakeMelbourne FakeMelbourneV2 FakeMontreal FakeMontrealV2 FakeMumbai FakeMumbaiV2 FakeNairobi FakeNairobiV2 FakeOslo FakeOurense FakeOurenseV2 FakeParis FakeParisV2 FakePerth FakePoughkeepsie FakePoughkeepsieV2 FakePrague FakeQuito FakeQuitoV2 FakeRochester FakeRochesterV2 FakeRome FakeRomeV2 FakeRueschlikon FakeSantiago FakeSantiagoV2 FakeSherbrooke FakeSingapore FakeSingaporeV2 FakeSydney FakeSydneyV2 FakeTenerife FakeTokyo FakeToronto FakeTorontoV2 FakeValencia FakeValenciaV2 FakeVigo FakeVigoV2 FakeWashington FakeWashingtonV2 FakeYorktown FakeYorktownV2""".split()
fp = "qiskit.providers.fake_provider."
fake_t = mods(*[fp + n for n in old_fake + ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeBackendV2", "FakeBackend5QV2",
                "FakeBackendSimple", "FakeBackendV2LegacyQubitProps", "FakeQasmSimulator", "FakeJob", "FakeQobj", "ConfigurableFakeBackend", "FakeMumbaiFractionalCX"]]
              + [fp + m for m in ["backends", "fake_backend_v2", "fake_provider", "fake_job", "fake_qobj", "fake_qasm_simulator", "fake_mumbai_v2", "utils.configurable_backend"]])
bc("Qiskit 1.0.0 removed from `qiskit.providers.fake_provider` FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2 (+FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps), FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend and every device-specific fake backend (FakeVigo, FakeVigoV2, FakeSherbrooke, FakeAlmaden, ...). Only Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, FakeOpenPulse2Q/3Q and GenericBackendV2 remain at 1.3.2 (verified from qiskit/providers/fake_provider/__init__.py).",
   [note("1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml"), note("1.0/remove-configfake-c009f3d28b4fa12e.yaml") if False else note("1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml")], None, "reference", fake_t,
   "Before: `from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke`  After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke` (same names). For the removed testing backends: `FakeBackend5QV2()` -> `from qiskit.providers.fake_provider import GenericBackendV2; GenericBackendV2(num_qubits=5)` (generic properties, results differ).")
# 19 quantum_info tables
bc("PauliTable, StabilizerTable, random_pauli_table and random_stabilizer_table were removed from `qiskit.quantum_info` in 1.0.0 (deprecated in 0.43/0.24 and 0.22). The modules `operators/symplectic/pauli_table.py` and `stabilizer_table.py` are gone at 1.3.2.",
   [note("0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml")], "class_removal", "reference",
   mods("qiskit.quantum_info.PauliTable", "qiskit.quantum_info.StabilizerTable", "qiskit.quantum_info.random_pauli_table", "qiskit.quantum_info.random_stabilizer_table",
        "qiskit.quantum_info.operators.PauliTable", "qiskit.quantum_info.operators.StabilizerTable", "qiskit.quantum_info.operators.symplectic.PauliTable",
        "qiskit.quantum_info.operators.symplectic.StabilizerTable", "qiskit.quantum_info.operators.symplectic.pauli_table",
        "qiskit.quantum_info.operators.symplectic.stabilizer_table", "qiskit.quantum_info.operators.symplectic.random.random_pauli_table",
        "qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table"),
   "Use `qiskit.quantum_info.PauliList` and `qiskit.quantum_info.random_pauli_list` (release note). PauliList is the stated replacement; API details (e.g. phase handling) differ from PauliTable.")
# 20 Clifford table
bc("`Clifford.table`, `Clifford.stabilizer` and `Clifford.destabilizer` (which returned/accepted PauliTable/StabilizerTable) no longer exist at 1.3.2 (defined at 0.23.2 in clifford.py, absent at 1.3.2); `Clifford.__getitem__/__setitem__` were also removed in 1.0.",
   ["qiskit/quantum_info/operators/symplectic/clifford.py (diff 0.23.2..1.3.2)", note("1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml")],
   "field_removal", "reference",
   [T(c, m) for c in ["qiskit.quantum_info.Clifford", "qiskit.quantum_info.operators.symplectic.clifford.Clifford"] for m in ["table", "stabilizer", "destabilizer"]],
   "Use the `Clifford.tableau` array or the `Clifford.stab` / `Clifford.destab` attributes (present at 1.3.2).",
   info="The release notes in the repo only mention removal of Clifford __getitem__/__setitem__ (use Clifford.tableau); that table/stabilizer/destabilizer are gone was found from source only, and the replacement types differ (numpy arrays instead of StabilizerTable); the exact migration depends on how the table was used.")
# 21 quantum_info.synthesis
bc("Qiskit 1.0.0 removed the `qiskit.quantum_info.synthesis` module and the names OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, decompose_clifford and decompose_cnotdihedral from `qiskit.quantum_info` (verified: absent from quantum_info/__init__.py at 1.3.2). They live in `qiskit.synthesis`; cnot_rxx_decompose was removed.",
   [note("1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml")], None, "reference",
   mods("qiskit.quantum_info.synthesis", "qiskit.quantum_info.OneQubitEulerDecomposer", "qiskit.quantum_info.TwoQubitBasisDecomposer",
        "qiskit.quantum_info.XXDecomposer", "qiskit.quantum_info.two_qubit_cnot_decompose", "qiskit.quantum_info.decompose_clifford",
        "qiskit.quantum_info.decompose_cnotdihedral"),
   "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer` / `from qiskit.quantum_info.synthesis import TwoQubitBasisDecomposer`  After: `from qiskit.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose`. `decompose_clifford(c)` -> `qiskit.synthesis.synth_clifford_full(c)`; `decompose_cnotdihedral` -> `qiskit.synthesis.synth_cnotdihedral_full`.")
# 22 Pauli args & operators.pauli
bc("`Pauli.__init__` no longer accepts the separate `z` / `x` arrays (second positional argument) or the `label` keyword (removed in 0.45/1.0; deprecated 0.17): the signature changed from `(data=None, x=None, *, z=None, label=None)` at 0.23.2 to `(data=None)` at 1.3.2. The module path `qiskit.quantum_info.operators.pauli` was also removed.",
   [note("0.45/remove_8070-09b64e3a2aca1c2d.yaml")], "optional_param_removal", "call",
   [T("qiskit.quantum_info.Pauli", "__init__"), T("qiskit.quantum_info.operators.symplectic.Pauli", "__init__"),
    T("qiskit.quantum_info.operators.symplectic.pauli.Pauli", "__init__")],
   "Before: `Pauli(z, x)` / `Pauli(z=z, x=x)` / `Pauli(label='XYZ')`  After: `Pauli((z, x))` / `Pauli((z, x, phase))` / `Pauli('XYZ')`.")
bc("The module path `qiskit.quantum_info.operators.pauli` was removed in 0.45/1.0 (deprecated 0.21). `qiskit/quantum_info/operators/pauli.py` exists at 0.23.2 and not at 1.3.2.",
   [note("0.45/remove_8070-09b64e3a2aca1c2d.yaml")], None, "reference", mods("qiskit.quantum_info.operators.pauli"),
   "Before: `from qiskit.quantum_info.operators.pauli import Pauli`  After: `from qiskit.quantum_info import Pauli`.")
# 23 transpiler passes
def pass_bc(desc, ref, fqns, adapt, bct="class_removal", info=None):
    bc(desc, [note(ref)], bct, "reference", mods(*fqns), adapt, info)
pass_bc("The transpiler passes `CXDirection` and `CheckCXDirection` were removed (deprecated in 0.21): `passes/utils/cx_direction.py` and `check_cx_direction.py` absent at 1.3.2 and not exported from `qiskit.transpiler.passes`.",
        "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",
        ["qiskit.transpiler.passes.CXDirection", "qiskit.transpiler.passes.CheckCXDirection", "qiskit.transpiler.passes.utils.CXDirection",
         "qiskit.transpiler.passes.utils.CheckCXDirection", "qiskit.transpiler.passes.utils.cx_direction", "qiskit.transpiler.passes.utils.check_cx_direction"],
        "Before: `CXDirection(coupling_map)` / `CheckCXDirection(coupling_map)`  After: `GateDirection(coupling_map)` / `CheckGateDirection(coupling_map)` from `qiskit.transpiler.passes`.")
pass_bc("The `Unroller` transpiler pass was removed (deprecated in 0.45).", "1.0/remove-deprecated-unroller-4693330708c681e0.yaml",
        ["qiskit.transpiler.passes.Unroller", "qiskit.transpiler.passes.basis.Unroller", "qiskit.transpiler.passes.basis.unroller"],
        "Before: `Unroller(basis_gates)`  After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib` (note: these take an EquivalenceLibrary argument).")
pass_bc("The `NoiseAdaptiveLayout` pass and the `\"noise_adaptive\"` layout_method plugin name, and the `CrosstalkAdaptiveSchedule` pass, were removed in 1.0.",
        "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml",
        ["qiskit.transpiler.passes.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.noise_adaptive_layout",
         "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule",
         "qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule"],
        "NoiseAdaptiveLayout -> use `VF2Layout` / `VF2PostLayout` (release note); `layout_method='noise_adaptive'` is no longer valid. CrosstalkAdaptiveSchedule has no replacement (the note suggests copying the pass from an older release).",
        info="`layout_method=\"noise_adaptive\"` (a string argument to transpile) cannot be located by name; only the pass classes are patterned. CrosstalkAdaptiveSchedule has no replacement.")
pass_bc("The `LinearFunctionsSynthesis` pass was removed in 1.0 (deprecated in 0.40); `HighLevelSynthesis` supersedes it.", "1.0/rollup-removals-ce8326ea90c0ad99.yaml",
        ["qiskit.transpiler.passes.LinearFunctionsSynthesis", "qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis",
         "qiskit.transpiler.passes.synthesis.linear_functions_synthesis"],
        "Before: `LinearFunctionsSynthesis()`  After: `HighLevelSynthesis()` from `qiskit.transpiler.passes`.")
pass_bc("The `BIPMapping` routing pass (and the `bip-mapper` extra) was removed in 1.0 (deprecated in 0.43); it is now the external plugin package `qiskit-bip-mapper`.",
        "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml",
        ["qiskit.transpiler.passes.BIPMapping", "qiskit.transpiler.passes.routing.BIPMapping", "qiskit.transpiler.passes.routing.bip_mapping"],
        "Install the external plugin package `qiskit-bip-mapper` (https://github.com/qiskit-community/qiskit-bip-mapper), per the release note.",
        info="The note points to the external package's repository; the plugin's routing_method name and usage were not verified from the sources read.")
pass_bc("`qiskit.transpiler.synthesis` was removed in 1.0: aqc moved to `qiskit.synthesis.unitary.aqc` (AQCSynthesisPlugin to `qiskit.transpiler.passes.synthesis`), graysynth -> `qiskit.synthesis.synth_cnot_phase_aam`, cnot_synth -> `qiskit.synthesis.synth_cnot_count_full_pmh`.",
        "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml",
        ["qiskit.transpiler.synthesis"], "Before: `from qiskit.transpiler.synthesis import graysynth, cnot_synth`  After: `from qiskit.synthesis import synth_cnot_phase_aam, synth_cnot_count_full_pmh`; `qiskit.transpiler.synthesis.aqc` -> `qiskit.synthesis.unitary.aqc`.", None)
pass_bc("The import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `qiskit.transpiler.passes.scheduling.rzx_templates` were removed in 1.0.",
        "1.0/rollup-removals-ce8326ea90c0ad99.yaml",
        ["qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates"],
        "Import RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho from `qiskit.transpiler.passes`; rzx_templates (used by `rzx_templates()`) has no stated replacement beyond the release note.",
        bct=None, info="Note names rzx_templates removal, but the replacement import for `rzx_templates()` is not stated in the part of the note I could read.")
bc("RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho no longer accept the `qubit_channel_mapping` argument (removed in 1.0, deprecated 0.22). Source: the string occurs 4 times in rzx_builder.py at 0.23.2 and 0 at 1.3.2.",
   [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml") if False else note("1.0/rollup-removals-ce8326ea90c0ad99.yaml")], "optional_param_removal", "call",
   [T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"), T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho", "__init__"),
    T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilder", "__init__"), T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilderNoEcho", "__init__")],
   "Drop the `qubit_channel_mapping` argument (it had no effect).")
bc("`FlowController`, `FencedDAGCircuit` and `FencedPropertySet` are no longer exported from `qiskit.transpiler` at 1.3.2 (present in the 0.23.2 `transpiler/__init__.py`). Flow controllers are now `qiskit.passmanager.BaseController` subclasses (ConditionalController, DoWhileController, FlowControllerLinear).",
   [note("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml")], "alias_removal", "reference",
   mods("qiskit.transpiler.FlowController", "qiskit.transpiler.FencedDAGCircuit", "qiskit.transpiler.FencedPropertySet", "qiskit.transpiler.fencedobjs",
        "qiskit.transpiler.runningpassmanager.FlowController"),
   "Import ConditionalController / DoWhileController / FlowControllerLinear from `qiskit.passmanager`. No replacement for the Fenced* classes.",
   info="No replacement is documented for FencedDAGCircuit/FencedPropertySet; FlowController (the base class) has no direct equivalent (BaseController is the new base).")
bc("`PassManager.append` / `replace` no longer accept flow-controller keyword arguments (`condition=`, `do_while=`, ...). At 0.23.2 they take `**flow_controller_conditions`; at 1.3.2 the signature is `(passes)` only.",
   [note("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml")], "var_keyword_removal", "call",
   [T("qiskit.transpiler.PassManager", "append"), T("qiskit.transpiler.PassManager", "replace"), T("qiskit.transpiler.passmanager.PassManager", "append"),
    T("qiskit.transpiler.passmanager.PassManager", "replace")],
   "Before: `pm.append(my_pass, condition=cond, do_while=dw)`  After: `from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))`.")
bc("`Target.aquire_alignment` (misspelled attribute) was removed in 1.0 (deprecated 0.43); use `Target.acquire_alignment`.",
   [note("1.0/deprecate_aquire_alignment-28f64480ed838328.yaml")], "field_removal", "reference",
   [T("qiskit.transpiler.Target", "aquire_alignment"), T("qiskit.transpiler.target.Target", "aquire_alignment")],
   "Before: `target.aquire_alignment`  After: `target.acquire_alignment`.")
bc("`CouplingMap.subgraph` was removed (deprecated 0.20); `CouplingMap.reduce` is the replacement.",
   [note("0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml")], "method_removal", "reference",
   [T("qiskit.transpiler.CouplingMap", "subgraph"), T("qiskit.transpiler.coupling.CouplingMap", "subgraph")],
   "Before: `cmap.subgraph(nodelist)`  After: `cmap.reduce(mapping)` (note: reduce takes a list of physical qubits to keep; the returned CouplingMap is relabeled).",
   info="The release note states only 'reduce can be used in place of subgraph'; the argument semantics were not compared in detail (subgraph took a node list, reduce takes the physical qubits to keep and relabels), so a drop-in claim is not confirmed.")
bc("`qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` was removed in 1.0 (deprecated 0.25); use `get_vf2_limits`.",
   [note("1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml")], "method_removal", "reference",
   mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
   "Before: `get_vf2_call_limit(optimization_level, ...)`  After: `qiskit.transpiler.preset_passmanagers.common.get_vf2_limits(...)` (returns a VF2Limits object; signature differs).",
   info="Release note names get_vf2_limits as replacement; its parameter list differs and the old->new argument mapping was not compared in the sources I read.")
bc("`qiskit.transpiler.preset_passmanagers.PassManagerConfig` and `target_to_backend_properties` are no longer exported from `qiskit.transpiler.preset_passmanagers` at 1.3.2 (re-exports present at 0.23.2). `PassManagerConfig` is still available from `qiskit.transpiler`.",
   ["qiskit/transpiler/preset_passmanagers/__init__.py (diff 0.23.2..1.3.2)"], "alias_removal", "reference",
   mods("qiskit.transpiler.preset_passmanagers.PassManagerConfig", "qiskit.transpiler.preset_passmanagers.target_to_backend_properties"),
   "Before: `from qiskit.transpiler.preset_passmanagers import PassManagerConfig`  After: `from qiskit.transpiler import PassManagerConfig`; `target_to_backend_properties` is importable from `qiskit.transpiler.target`.")
bc("`BlockCollector` and `BlockCollapser` are no longer exported from `qiskit.dagcircuit` at 1.3.2; they remain in `qiskit.dagcircuit.collect_blocks`.",
   ["qiskit/dagcircuit/__init__.py (diff 0.23.2..1.3.2)"], "alias_removal", "reference",
   mods("qiskit.dagcircuit.BlockCollector", "qiskit.dagcircuit.BlockCollapser"),
   "Before: `from qiskit.dagcircuit import BlockCollector`  After: `from qiskit.dagcircuit.collect_blocks import BlockCollector, BlockCollapser`.",
   info="Found only by diffing the package __init__ (no release note); the new import path is verified in qiskit/transpiler/passes/optimization/collect_and_collapse.py at 1.3.2.")
# transpile
bc("`transpile()` no longer accepts lists of per-circuit argument values (broadcasting of coupling_map, basis_gates, initial_layout, ... lists across a list of circuits) - removed in 0.25 (deprecated 0.23). A list of circuits for the first argument is still accepted.",
   [note("0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml")], None, "call",
   mods("qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"),
   "Before: `transpile([qc]*6, coupling_map=cmaps)` with a list of coupling maps  After: `[transpile(qc, coupling_map=cm) for cm in cmaps]` (call transpile once per circuit/argument set).",
   info="The break depends on whether any argument besides the circuit list is itself a list per circuit; this cannot be expressed as an argument filter, so every transpile call is reported for review.")
bc("The default of `transpile(optimization_level=...)` changed from 1 to 2 in Qiskit 1.3.0 (`config.get('transpile_optimization_level', 1)` at 0.23.2, `... 2` at 1.3.2), and `generate_preset_pass_manager`'s `optimization_level` gained a default of 2 (it was a required first argument). Calls that omit it now run the heavier level-2 pipeline and may produce different circuits.",
   ["PR #12150 / commit c8c53cc6f81f43f628f1c64ddf67f27a9d1fdb4c (first in tag 1.3.0)", "qiskit/compiler/transpiler.py (0.23.2 vs 1.3.2)"], "default_value_change", "call",
   mods("qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"),
   "To keep the previous behaviour pass `optimization_level=1` explicitly: `transpile(qc, backend, optimization_level=1)`.",
   argFilters={"omits": [{"name": "optimization_level", "position": 16}]})
bc("`generate_preset_pass_manager` changed: `approximation_degree` now defaults to 1.0 instead of None (no implicit approximation; 1.0 note), and `optimization_level` became optional (default 2). Signature at 0.23.2 had `optimization_level` first, `approximation_degree=None` at index 14.",
   [note("1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml"), "PR #12150 / commit c8c53cc6f"], "default_value_change", "call",
   mods("qiskit.transpiler.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
   "To keep the previous approximation behaviour: `generate_preset_pass_manager(level, backend, approximation_degree=None)`; to keep level 1 pass `optimization_level=1` explicitly.")
bc("In Qiskit 1.0 the preset pass managers changed defaults: level 1 and 2 use SabreLayout/SabreSwap by default (was DenseLayout/StochasticSwap for level 2 and for level 1 circuits with control flow), RemoveResetInZeroState is no longer run, VF2 trial limits were introduced, level 2 was reworked, and `transpile` gained `qubits_initially_zero=True` (assumes qubits start in |0>). Output circuits for a fixed seed change. This is a behaviour change behind an unchanged signature.",
   [note("0.45/keep-initial-resets-a5f75cb16c8edb57.yaml"), note("1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml")], None, "call",
   mods("qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile", "qiskit.transpiler.generate_preset_pass_manager",
        "qiskit.transpiler.preset_passmanagers.level_1_pass_manager", "qiskit.transpiler.preset_passmanagers.level_2_pass_manager",
        "qiskit.transpiler.preset_passmanagers.level_3_pass_manager"),
   "To pin old behaviour pass `layout_method='dense'` and `routing_method='stochastic'` (level 2); or generate circuits with the old release and serialise with `qiskit.qpy` (per release notes).",
   info="Behavioural change; no single argument condition; results differ only for seeded/layout-sensitive output. The reporting of all transpile calls is intended for review only.")
# execute / assemble max_credits
bc("The `max_credits` argument was removed from `assemble` and all Qobj config classes (QasmQobjConfig, PulseQobjConfig, ...) in 0.24 (the `execute` function lost it too). Source: `max_credits` appears in qobj/qasm_qobj.py, qobj/pulse_qobj.py and compiler/assembler.py at 0.23.2 and not at 1.3.2.",
   [note("0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml")], "optional_param_removal", "call",
   mods("qiskit.assemble", "qiskit.compiler.assemble", "qiskit.compiler.assembler.assemble", "qiskit.qobj.QasmQobjConfig", "qiskit.qobj.PulseQobjConfig",
        "qiskit.qobj.qasm_qobj.QasmQobjConfig", "qiskit.qobj.pulse_qobj.PulseQobjConfig"),
   "Delete the `max_credits=...` argument (it had no effect; no alternative needed).", argFilters={"keywords": ["max_credits"]})
bc("`qiskit.qobj.Qobj` was removed (deprecated 0.19; `Qobj` base class dropped from qiskit.qobj exports).",
   [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml")], "class_removal", "reference",
   mods("qiskit.qobj.Qobj"), "Use `qiskit.qobj.QasmQobj` or `qiskit.qobj.PulseQobj`.")
bc("Deprecated methods of the pulse Qobj converters (convert_acquire, convert_bundled_acquires, convert_set_frequency, convert_shift_frequency, convert_set_phase, convert_shift_phase, convert_delay, convert_play, convert_snapshot, bind_pulse, convert_parametric) were removed from `InstructionToQobjConverter` / `QobjToInstructionConverter` in 1.0; call the converter instance instead.",
   [note("1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml")], "method_removal", "reference",
   [T(c, m, True) for c in ["qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"]
    for m in ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]]
   + [T(c, m, True) for c in ["qiskit.qobj.converters.QobjToInstructionConverter", "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"]
      for m in ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]],
   "Before: `converter.convert_play(shift, instruction)`  After: `converter(shift, instruction)` / `converter = QobjToInstructionConverter(); converter(pulse_qobj)` (release note 0.22 text).",
   info="The note gives the example for QobjToInstructionConverter only; the call signature of the instance-call for InstructionToQobjConverter (shift, instruction) was not verified.")
# circuit misc
bc("`IntegerComparator.num_ancilla_qubits` and `PolynomialPauliRotations.num_ancilla_qubits` were removed in 1.0 (deprecated 0.23); use `num_ancillas` / `num_ancilla`.",
   [note("1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"), note("0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml")], "field_removal", "reference",
   [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits"), T("qiskit.circuit.library.PolynomialPauliRotations", "num_ancilla_qubits")],
   "`PolynomialPauliRotations.num_ancilla_qubits` -> `PolynomialPauliRotations.num_ancillas`; `IntegerComparator.num_ancilla_qubits` -> `IntegerComparator.num_ancillas` (release note says `num_ancilla` for IntegerComparator; `QuantumCircuit.num_ancillas` exists at 1.3.2).",
   info="The two release notes disagree on the replacement name for IntegerComparator (`num_ancilla`) versus PolynomialPauliRotations (`num_ancillas`); QuantumCircuit.num_ancillas exists at 1.3.2. Confirm in the client's context.")
bc("`InstructionSet.__init__(circuit_cregs=...)` was removed (deprecated 0.19) in 0.25; pass `resource_requester` instead.",
   [note("0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml")], "optional_param_removal", "call",
   [T("qiskit.circuit.InstructionSet", "__init__"), T("qiskit.circuit.instructionset.InstructionSet", "__init__")],
   "Pass a callable `resource_requester=` returning the clbit/register for a given specifier (example in the release note) instead of `circuit_cregs`.",
   argFilters={"keywords": ["circuit_cregs"]})
bc("Importing `Int1`, `Int2`, `BooleanExpression`/`BooleanFunction` and `classical_function` from `qiskit.circuit` no longer works (removed from `qiskit/circuit/__init__.py`). They live in `qiskit.circuit.classicalfunction` and require tweedledum.",
   [note("1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml")], "alias_removal", "reference",
   mods("qiskit.circuit.Int1", "qiskit.circuit.Int2", "qiskit.circuit.BooleanExpression", "qiskit.circuit.BooleanFunction", "qiskit.circuit.classical_function"),
   "Before: `from qiskit.circuit import classical_function, Int1`  After: `from qiskit.circuit.classicalfunction import classical_function; from qiskit.circuit.classicalfunction.types import Int1, Int2` (needs `pip install tweedledum`).")
bc("Setting `QuantumCircuit.metadata = None` is no longer allowed (type is dict, default `{}`); removed in 1.0 (deprecated 0.43).",
   [note("1.0/rollup-removals-ce8326ea90c0ad99.yaml")], None, "write", [T(c, "metadata") for c in QC],
   "Before: `qc.metadata = None`  After: `qc.metadata = {}`.")
bc("`qiskit.circuit.qpy_serialization` was removed in 1.0 (deprecated 0.40); use `qiskit.qpy`. Also `qpy.dump(circuits=...)` keyword was removed in favour of `programs=`.",
   [note("1.0/rollup-removals-ce8326ea90c0ad99.yaml")], None, "reference", mods("qiskit.circuit.qpy_serialization"),
   "Before: `from qiskit.circuit.qpy_serialization import dump, load`  After: `from qiskit.qpy import dump, load`.")
bc("`qpy.dump(circuits=...)` keyword was removed in 0.45/1.0 (deprecated 0.21): `dump(programs, file_obj, ...)` at 1.3.2.",
   [note("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml")], "optional_param_removal", "call",
   mods("qiskit.qpy.dump", "qiskit.qpy.interface.dump"), "Before: `dump(circuits=qc, file_obj=f)`  After: `dump(programs=qc, file_obj=f)`.",
   argFilters={"keywords": ["circuits"]})
# qiskit version
bc("`qiskit.__qiskit_version__` (and the `QiskitVersion` class) were removed in 1.0 (deprecated 0.44).",
   [note("1.0/__qiskit_version__11305-bcf134513641462b.yaml")], "field_removal", "reference",
   mods("qiskit.__qiskit_version__", "qiskit.version.QiskitVersion"), "Before: `qiskit.__qiskit_version__['qiskit']`  After: `qiskit.__version__`; other packages use their own `__version__`.")
# pulse
bc("The pulse `Call` instruction (`qiskit.pulse.Call`, `qiskit.pulse.instructions.Call`) was removed in 1.0 (deprecated 0.25); calls to subroutines use `ScheduleBlock.references`.",
   [note("1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml") if False else note("0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml")], "class_removal", "reference",
   mods("qiskit.pulse.Call", "qiskit.pulse.instructions.Call"), "No alternative instruction is provided (release note). Access the called program via `ScheduleBlock.references` (0.23 note).",
   info="Release note says no alternative pulse instruction exists; fix depends on how Call was used.")
bc("`qiskit.pulse.library.ParametricPulse` and its subclasses, and the discrete pulse library functions (`constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag`; module `qiskit.pulse.library.discrete`) were removed in 1.0.",
   [note("1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml")], None, "reference",
   mods("qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses", "qiskit.pulse.library.discrete") +
   mods(*["qiskit.pulse.library." + n for n in ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]]),
   "ParametricPulse -> `qiskit.pulse.library.SymbolicPulse`. Discrete functions have `SymbolicPulse` counterparts: `gaussian(duration, amp, sigma)` -> `Gaussian(duration, amp, sigma)` (class names are capitalised: Constant, Gaussian, GaussianSquare, Drag, Sin, Cos, Sawtooth, Triangle, Square, Sech...).",
   info="The note says each removed discrete pulse has a SymbolicPulse counterpart and points to the 0.46 release note for details; the exact per-function parameter mapping and return types (a Waveform vs a SymbolicPulse) were not read, so only the class-name mapping is stated.")
bc("`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` were removed in 1.0.", [note("1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml")],
   "method_removal", "reference", [T("qiskit.pulse.ScheduleBlock", "scoped_parameters"), T("qiskit.pulse.ScheduleBlock", "search_parameters"),
                                  T("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters"), T("qiskit.pulse.schedule.ScheduleBlock", "search_parameters")],
   "Use `ScheduleBlock.parameters` and iterate through `ScheduleBlock.references`, comparing with each sub-reference's `.parameters` (release note; see issue #11654).")
bc("The legacy pulse builder commands that inject circuits/gates into the pulse context were removed in 1.0: `pulse.builder.call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings`, and the `default_transpiler_settings` / `default_circuit_scheduler_settings` arguments of `pulse.build`. Also `qiskit.pulse.utils.deprecated_functionality` was removed.",
   [note("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml")], None, "reference",
   mods(*[p + n for p in ["qiskit.pulse.", "qiskit.pulse.builder."] for n in ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]] +
        ["qiskit.pulse.utils.deprecated_functionality"]),
   "Build the full schedule yourself: transpile + `schedule(qc, backend)` and `pulse.call(sched)` instead of `pulse.cx(...)`/`pulse.call(gate)` (example in release note).",
   info="The note's migration example was truncated in my read; the pulse-level equivalent for each removed gate command depends on the backend's calibrations. `build(default_transpiler_settings=...)` keyword removal is not separately patterned.")
bc("The class `qiskit.pulse.channels.Channel`/`Instruction` ... (no change)", [], None, "environment") if False else None
# scheduler
bc("`qiskit.scheduler.utils` (format_meas_map, measure, measure_all) and the names `measure` / `measure_all` exported by `qiskit.scheduler` were removed (deprecated 0.15), now in `qiskit.pulse.macros` / `qiskit.pulse.utils`.",
   [note("0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml")], None, "reference",
   mods("qiskit.scheduler.utils", "qiskit.scheduler.measure", "qiskit.scheduler.measure_all", "qiskit.scheduler.format_meas_map"),
   "`qiskit.scheduler.utils.measure` -> `qiskit.pulse.macros.measure`; `measure_all` -> `qiskit.pulse.macros.measure_all`; `format_meas_map` -> `qiskit.pulse.utils.format_meas_map`.")
# visualization
bc("The deprecated `qiskit.visualization.qcstyle` module and the pulse visualization stack `qiskit.visualization.pulse` (SchedStyle, PulseStyle, matplotlib.WaveformDrawer/ScheduleDrawer/EventsOutputChannels, interpolation.interp1d/step_wise; names `cubic_spline`, `linear`, `step_wise` exported from `qiskit.visualization`) were removed in 1.0.",
   [note("1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"), note("1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml")], None, "reference",
   mods("qiskit.visualization.qcstyle", "qiskit.visualization.pulse", "qiskit.visualization.PulseStyle", "qiskit.visualization.SchedStyle",
        "qiskit.visualization.cubic_spline", "qiskit.visualization.linear", "qiskit.visualization.step_wise"),
   "`qiskit.visualization.qcstyle` -> `qiskit.visualization.circuit.qcstyle`; for pulse drawing use `qiskit.visualization.pulse_drawer` (or `Schedule.draw()`).")
bc("The `rho` keyword was removed from `plot_state_hinton`, `plot_bloch_multivector`, `plot_state_city`, `plot_state_paulivec`, `plot_state_qsphere` (replaced by `state`; deprecated 0.15). At 0.23.2 `plot_state_hinton(..., *, rho=None, filename=None)`; at 1.3.2 no `rho`.",
   [note("0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml")], "optional_param_removal", "call",
   mods(*["qiskit.visualization." + n for n in ["plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"]]),
   "Before: `plot_state_city(rho=state)`  After: `plot_state_city(state)` (or `state=state`).", argFilters={"keywords": ["rho"]})
bc("`plot_histogram` no longer accepts a QuasiDistribution/ProbDistribution/distribution dict for `data` (removed 1.0, deprecated 0.39) and no longer hard-codes style options (1.0).",
   [note("1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml")], None, "call",
   mods("qiskit.visualization.plot_histogram", "qiskit.visualization.counts_visualization.plot_histogram"),
   "Before: `plot_histogram(quasi_dist)`  After: `plot_distribution(quasi_dist)` from `qiskit.visualization`.",
   info="Whether a call is affected depends on the type of the `data` argument, which cannot be expressed as a filter; review every call.")
bc("The default style of the Matplotlib circuit drawer (`circuit_drawer(output='mpl')`, `QuantumCircuit.draw('mpl')`) changed to `\"iqp\"` in 1.0 (old default is the `\"clifford\"` style).",
   [note("1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml")], "default_value_change", "call",
   mods("qiskit.visualization.circuit_drawer", "qiskit.visualization.circuit.circuit_visualization.circuit_drawer") + [T(c, "draw") for c in QC],
   "To keep the previous look pass `style='clifford'`: `qc.draw('mpl', style='clifford')`.",
   info="Only mpl output is affected, which cannot be expressed as a filter (output may be positional/`'mpl'` default from user config); every circuit_drawer/draw call is reported.")
# primitives
bc("Qiskit 1.0 removed the V1 primitives' deprecated call interface: `BaseSampler.__call__` / `BaseEstimator.__call__`, the constructor arguments `circuits`, `observables`, `parameters` (constructors are now keyword-only `(*, options=None)`), and the context-manager use of primitives; `Sampler`/`Estimator` take `run(circuits, [observables], parameter_values)` only.",
   [note("0.22/primitive-run-5d1afab3655330a6.yaml"), "qiskit/primitives/sampler.py, estimator.py, base/base_sampler.py, base/base_estimator.py (0.23.2 vs 1.3.2)"],
   "optional_param_removal", "call",
   [T(c, "__init__") for c in ["qiskit.primitives.Sampler", "qiskit.primitives.Estimator", "qiskit.primitives.BaseSampler", "qiskit.primitives.BaseEstimator"]],
   "Before: `Sampler(circuits=[qc]); result = sampler([0], [values])`  After: `sampler = Sampler(); result = sampler.run([qc], [values]).result()` ; Estimator: `Estimator().run(circuits, observables, parameter_values).result()`.",
   info="Source-verified from constructor signatures (circuits/observables/parameters arguments gone); the removal of `__call__` is dunder-based and cannot be located by the locator, and the 0.2x deprecation note carries the Before/After example. Release note for the removal itself was not located.")
bc("Using a `PauliList` as an observable for `Estimator.run` is no longer supported (1.0).",
   [note("1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml")], None, "call",
   [T(c, "run") for c in ["qiskit.primitives.Estimator", "qiskit.primitives.BackendEstimator", "qiskit.primitives.BaseEstimator"]],
   "Before: `estimator.run(circuits, pauli_list)`  After: `estimator.run(circuits, SparsePauliOp(pauli_list))`.",
   info="Only run() calls whose observable is a PauliList are affected; cannot be filtered.")
# providers
bc("`convert_to_target` (qiskit.providers.backend_compat) changed defaults: `add_delay` False->True, and a new `filter_faulty=True` parameter (both in 1.0). Delay instructions are added and faulty qubits/gates removed by default.",
   [note("1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml")], "default_value_change", "call",
   mods("qiskit.providers.backend_compat.convert_to_target"),
   "To keep the old result pass `add_delay=False, filter_faulty=False`.")
bc("`InstructionDurations.get` no longer accepts `Qubit` objects (or lists of Qubits) for `qubits` (removed 0.45/1.0, deprecated 0.19); pass integer indices.",
   [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml")], None, "call", [T("qiskit.transpiler.InstructionDurations", "get"), T("qiskit.transpiler.instruction_durations.InstructionDurations", "get")],
   "Before: `durations.get('cx', [q0, q1])` with Qubit objects  After: `durations.get('cx', [0, 1])` with integer indices (`qc.find_bit(q).index`).",
   info="Only calls passing Qubit objects are affected; not expressible as a filter.")
bc("`PulseBackendConfiguration.control(channel=...)` keyword argument was removed (deprecated 0.19) - use `qubits`.",
   [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml")], "optional_param_removal", "call",
   [T("qiskit.providers.models.PulseBackendConfiguration", "control"), T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control")],
   "Before: `config.control(channel=...)`  After: `config.control(qubits=...)`.", argFilters={"keywords": ["channel"]})
# environment
bc("Runtime requirements changed across 0.23.2 -> 1.3.2: `requires-python >= 3.9` (pyproject.toml at 1.3.2), `rustworkx>=0.15.0`, `symengine>=0.11,<0.14` (a hard dependency on every platform since 1.0, sympy fallback gone), psutil dropped (default parallel process count may differ; `num_processes` / QISKIT_NUM_PROCS), and `plot_gate_map` / `plot_coupling_map` / `plot_error_map` / `plot_circuit_layout` need graphviz installed. Minima are read from requirements.txt and pyproject.toml at tag 1.3.2.",
   [note("1.0/platform-support-f7f693aaf5dec044.yaml"), note("0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"), "requirements.txt and pyproject.toml at tag 1.3.2"], None, "environment", None,
   "Run on Python >= 3.9 with rustworkx>=0.15.0 and symengine>=0.11,<0.14 installed; install graphviz for the gate-map plotting functions. The new qiskit distribution (>=1.0) is `qiskit` (not `qiskit-terra`), and sub-packages formerly bundled (qiskit-aer, qiskit-ibmq-provider, qiskit-algorithms, qiskit-ibm-runtime fake backends) are separate pip packages.")

json.dump({"breaking_changes": BCS}, open(OUT, "w"), indent=2, ensure_ascii=False)
print(len(BCS), "BCs")
