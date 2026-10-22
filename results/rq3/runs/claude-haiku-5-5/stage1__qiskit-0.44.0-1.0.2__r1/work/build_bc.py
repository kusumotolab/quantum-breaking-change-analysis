"""Build bc_candidate_list.json and bc_final_list.json for qiskit 0.44.0 -> 1.0.2.

Every entry was checked against the library clone (tags 0.25.0, 0.46.3, 1.0.2)
before it was written here; see the Reference / RequireInfo text of each entry.
Entries listed in REJECTED were checked and dropped; they stay in the candidate
list only, so the reason is on record.
"""
import json
import os

WORK = os.path.dirname(os.path.abspath(__file__))
NOTES = "releasenotes/notes"


def T(fqn, member=None, uncertain=False):
    # Member targets always carry an explicit uncertain flag (the transformer requires it).
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = bool(uncertain)
    return t


def members(fqns, names, uncertain=False):
    return [T(f, n, uncertain) for f in fqns for n in names]


def bc(desc, refs, bc_type, kind, targets=None, adapt="", flag=False, info="",
       arg_filters=None):
    obj = {"type": kind}
    if targets is not None:
        obj["targets"] = targets
    if arg_filters:
        obj["argFilters"] = arg_filters
    if not flag and info:
        # The schema keeps RequireInfo empty unless RequireInfoFlag is set; the
        # caveat is therefore carried in the description.
        desc = f"{desc} Caveat: {info}"
        info = ""
    return {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": obj,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info,
    }


QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit",
      "qiskit.circuit.quantumcircuit.QuantumCircuit"]

# Fake backends removed from qiskit.providers.fake_provider (0.46.3 exports minus 1.0.2 exports).
with open(os.path.join(WORK, ".fp_removed.txt")) as fh:
    FAKE_REMOVED = [line.strip() for line in fh if line.strip()]

ENTRIES = []
REJECTED = []


def add(entry):
    ENTRIES.append(entry)


def reject(entry, why):
    entry["RequireInfoFlag"] = True
    entry["RequireInfo"] = "REJECTED in verification: " + why
    REJECTED.append(entry)


# ---- Whole modules / packages removed -------------------------------------
add(bc(
    "qiskit.opflow was removed in 1.0 after its deprecation in 0.44. Any import or use of the package fails.",
    [f"{NOTES}/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0.2)",
     "git: qiskit/opflow present at 0.46.3, absent at 1.0.2"],
    None, "reference", [T("qiskit.opflow")],
    "No in-repo Before -> After. The note points to the external Opflow Migration Guide (https://qisk.it/opflow_migration), which is not in the clone.",
    True, "Per-call migration needs the external Opflow Migration Guide, not fetched in this stage."))

add(bc(
    "qiskit.algorithms was removed in 1.0 after its deprecation in 0.44; the primitive-based algorithms moved to the standalone qiskit_algorithms package.",
    [f"{NOTES}/1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml (1.0.2)",
     "git: qiskit/algorithms present at 0.46.3, absent at 1.0.2"],
    None, "reference", [T("qiskit.algorithms")],
    "Import the same names from qiskit_algorithms (package moved, see the note).",
    True, "The note states the package moved but does not give a per-symbol map; the symbol mapping was not checked against qiskit_algorithms."))

add(bc(
    "qiskit.extensions was removed in 1.0. Its gate classes moved to qiskit.circuit.library and the circuit methods were removed.",
    [f"{NOTES}/1.0/remove-extensions-ce520ba419c93c58.yaml (1.0.2)",
     f"{NOTES}/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml (0.45)",
     "git: qiskit/extensions present at 0.46.3, absent at 1.0.2"],
    None, "reference", [T("qiskit.extensions")],
    "from qiskit.extensions import UnitaryGate (etc.) -> from qiskit.circuit.library import UnitaryGate. Objects the note lists as moved: DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate. SingleQubitUnitary and Snapshot were removed, not moved; use UnitaryGate / Aer save instructions.",
    False, ""))

add(bc(
    "qiskit.test is no longer a public module (it was never intended to be). Its contents, including qiskit.test.mock, have no replacement.",
    [f"{NOTES}/1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml (1.0.2)",
     f"{NOTES}/1.0/remove-tools-2d13fc5ec1f45336.yaml (1.0.2)",
     "git: qiskit/test present at 0.46.3, absent at 1.0.2"],
    None, "reference", [T("qiskit.test")],
    "No replacement; copy the helpers the client needs into its own test harness.", False, ""))

add(bc(
    "The qiskit.tools package was removed in 1.0 (deprecated in 0.46). Its visualization, jupyter, monitor and events modules are gone; parallel_map moved to qiskit.utils.",
    [f"{NOTES}/1.0/remove-tools-2d13fc5ec1f45336.yaml (1.0.2)",
     f"{NOTES}/1.0/remove-ibmq-4bb57a04991da9af.yaml (1.0.2)",
     "git: qiskit/tools present at 0.46.3, absent at 1.0.2"],
    None, "reference", [T("qiskit.tools")],
    "from qiskit.tools import parallel_map -> from qiskit.utils import parallel_map; from qiskit.tools.visualization import X -> from qiskit.visualization import X; qiskit.tools.jupyter -> qiskit_ibm_provider.jupyter.",
    False, ""))

add(bc(
    "The qiskit.providers.basicaer package was removed in 1.0 (deprecated in 0.46). Its providers and simulators are replaced by qiskit.providers.basic_provider and quantum_info.",
    [f"{NOTES}/1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml (1.0.2)",
     "git: qiskit/providers/basicaer present at 0.46.3, absent at 1.0.2; qiskit/providers/basic_provider present at 1.0.2"],
    None, "reference", [T("qiskit.providers.basicaer")],
    "from qiskit.providers.basicaer import BasicAerProvider -> from qiskit.providers.basic_provider import BasicProvider; QasmSimulatorPy -> BasicSimulator; UnitarySimulatorPy -> quantum_info.Operator; StatevectorSimulatorPy -> quantum_info.Statevector. The note's examples: Statevector(qc), Operator(qc).data, BasicProvider().get_backend('basic_simulator').",
    False, ""))

add(bc(
    "Utility modules for the old execution stack (QuantumInstance, backend_utils, measurement error mitigation, run_circuits) were removed in 1.0 after their deprecation in 0.46.",
    [f"{NOTES}/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0.2)",
     "git: utils/quantum_instance.py, backend_utils.py, measurement_error_mitigation.py, run_circuits.py present at 0.46.3, absent at 1.0.2"],
    None, "reference",
    [T(f"qiskit.utils.{m}") for m in ["quantum_instance", "backend_utils", "measurement_error_mitigation", "run_circuits"]],
    "Run circuits through primitives: QuantumInstance-based execution -> qiskit.primitives Sampler/Estimator. The note links the QuantumInstance Migration Guide (https://qisk.it/qi_migration), which is external and was not fetched.",
    True, "No in-repo Before -> After for QuantumInstance; the external migration guide is required."))

add(bc(
    "Utility modules used only by qiskit.algorithms and qiskit.opflow (arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals) were removed in 1.0.",
    [f"{NOTES}/1.0/remove-algorithm-utils-707648b69af439dc.yaml (1.0.2)",
     f"{NOTES}/0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml (0.45)",
     "git: those utils modules present at 0.46.3, absent at 1.0.2"],
    None, "reference",
    [T(f"qiskit.utils.{m}") for m in ["arithmetic", "circuit_utils", "entangler_map", "name_unnamed_args", "validation", "algorithm_globals"]],
    "validation and algorithm_globals: import from qiskit_algorithms.utils. The other four have no stated replacement.",
    True, "No replacement is stated for arithmetic, circuit_utils, entangler_map, name_unnamed_args; the client's use must decide."))

add(bc(
    "The legacy OpenQASM 2 parser in qiskit.qasm (Qasm, QasmError, the lexer, parser and node modules) was removed in 1.0 (deprecated in 0.46).",
    [f"{NOTES}/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0.2)",
     "git: 0.46.3 qiskit/qasm/__init__.py exports Qasm and QasmError; 1.0.2 qiskit/qasm has only libs/*.inc"],
    None, "reference",
    [T("qiskit.qasm.Qasm"), T("qiskit.qasm.QasmError"), T("qiskit.qasm.qasm"),
     T("qiskit.qasm.qasmparser"), T("qiskit.qasm.qasmlexer"), T("qiskit.qasm.node"),
     T("qiskit.qasm.pygments")],
    "Parse with QuantumCircuit.from_qasm_str / from_qasm_file (or qiskit.qasm2) and write with qiskit.qasm2.dump / dumps.",
    False, ""))

add(bc(
    "qiskit.converters.ast_to_dag was removed in 1.0 (deprecated in 0.46) together with the legacy parser it consumed.",
    [f"{NOTES}/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0.2)",
     "git: qiskit/converters/__init__.py exports ast_to_dag at 0.46.3; absent at 1.0.2"],
    "method_removal", "reference", [T("qiskit.converters.ast_to_dag")],
    "ast_to_dag(ast) -> circuit_to_dag(QuantumCircuit.from_qasm_str(src)) (note text).",
    False, ""))

add(bc(
    "qiskit.quantum_info.synthesis was removed in 1.0 (deprecated in 0.46); its contents moved to qiskit.synthesis.",
    [f"{NOTES}/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml (1.0.2)",
     "git: qiskit/quantum_info/synthesis present at 0.46.3, absent at 1.0.2"],
    None, "reference", [T("qiskit.quantum_info.synthesis")],
    "OneQubitEulerDecomposer -> qiskit.synthesis.one_qubit; TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose -> qiskit.synthesis.two_qubits (note).",
    False, ""))

add(bc(
    "Names re-exported from qiskit.quantum_info that moved to qiskit.synthesis (or were removed) in 1.0.",
    [f"{NOTES}/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml (1.0.2)",
     f"{NOTES}/1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml (1.0.2)",
     "git: OneQubitEulerDecomposer etc. exported from quantum_info at 0.46.3, absent at 1.0.2"],
    "alias_removal", "reference",
    [T("qiskit.quantum_info.OneQubitEulerDecomposer"), T("qiskit.quantum_info.TwoQubitBasisDecomposer"),
     T("qiskit.quantum_info.XXDecomposer"), T("qiskit.quantum_info.two_qubit_cnot_decompose"),
     T("qiskit.quantum_info.synthesis.decompose_clifford"),
     T("qiskit.quantum_info.synthesis.decompose_cnotdihedral")],
    "decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full (note). Moved classes: import from qiskit.synthesis.",
    False, ""))

add(bc(
    "qiskit.transpiler.synthesis was removed in 1.0 (deprecated in 0.46). aqc, graysynth and cnot_synth moved to qiskit.synthesis / passes.",
    [f"{NOTES}/1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml (1.0.2)",
     "git: qiskit/transpiler/synthesis present at 0.46.3, absent at 1.0.2"],
    None, "reference", [T("qiskit.transpiler.synthesis")],
    "graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin) (note).",
    False, ""))

add(bc(
    "The import paths qiskit.transpiler.passes.scheduling.calibration_creators and ...scheduling.rzx_templates were removed in 1.0.",
    [f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.2)",
     "git: both modules present at 0.46.3, absent at 1.0.2"],
    "alias_removal", "reference",
    [T("qiskit.transpiler.passes.scheduling.calibration_creators"),
     T("qiskit.transpiler.passes.scheduling.rzx_templates")],
    "Import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho and rzx_templates from qiskit.transpiler.passes (note).",
    False, ""))

add(bc(
    "qiskit.visualization.qcstyle and qiskit.visualization.pulse were removed in 1.0 after their deprecations.",
    [f"{NOTES}/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (1.0.2)",
     f"{NOTES}/1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml (1.0.2)",
     "git: qiskit/visualization/qcstyle.py and qiskit/visualization/pulse present at 0.46.3, absent at 1.0.2"],
    None, "reference", [T("qiskit.visualization.qcstyle"), T("qiskit.visualization.pulse")],
    "qcstyle -> qiskit.visualization.circuit.qcstyle. Pulse drawing -> qiskit.visualization.pulse_drawer (note).",
    False, ""))

add(bc(
    "qiskit.scheduler.utils (format_meas_map, measure, measure_all) is gone: the 0.25.0 deprecation shim was removed.",
    [f"{NOTES}/1.0/remove_depreciated_0.15_code-ee5c7d343e310888.yaml (1.0.2)",
     f"{NOTES}/0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml (0.45)",
     "git: qiskit/scheduler/utils.py present at 0.25.0 (deprecate_function shims), absent at 0.46.3"],
    None, "reference", [T("qiskit.scheduler.utils")],
    "qiskit.scheduler.utils.format_meas_map -> qiskit.pulse.utils.format_meas_map; measure / measure_all -> qiskit.pulse.macros (0.25.0 shim messages and note).",
    False, "", None))

add(bc(
    "The qiskit.quantum_info.operators.pauli shim module was removed; import from qiskit.quantum_info.",
    [f"{NOTES}/0.45/remove_8070-09b64e3a2aca1c2d.yaml (0.45)",
     "git: qiskit/quantum_info/operators/pauli.py present at 0.25.0, absent at 0.46.3"],
    None, "reference", [T("qiskit.quantum_info.operators.pauli")],
    "from qiskit.quantum_info.operators.pauli import Pauli -> from qiskit.quantum_info import Pauli (note).",
    False, ""))

add(bc(
    "The module qiskit.circuit.qpy_serialization was removed; QPY is qiskit.qpy.",
    ["git: qiskit/circuit/qpy_serialization.py present at 0.25.0, absent at 0.46.3",
     f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.2)"],
    None, "import", [T("qiskit.circuit.qpy_serialization")],
    "from qiskit.circuit.qpy_serialization import dump, load -> from qiskit.qpy import dump, load (note).",
    False, ""))

add(bc(
    "The qiskit.providers.aer import path works only through a namespace hook in 0.46 (qiskit_aer installed) and is gone in 1.0.",
    ["git 0.46.3: qiskit/__init__.py:76-82 (namespace.QiskitElementImport('qiskit.providers.aer', 'qiskit_aer'))",
     f"{NOTES}/1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (1.0.2)",
     f"{NOTES}/1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml (1.0.2)"],
    None, "import", [T("qiskit.providers.aer")],
    "from qiskit.providers.aer import AerSimulator -> from qiskit_aer import AerSimulator; qiskit.Aer -> qiskit_aer.Aer (note: drop-in replacement).",
    False, ""))

add(bc(
    "The fake_provider backend classes that moved to the qiskit-ibm-runtime package were removed in 1.0 (deprecated in 0.46). Also removed: FakeProvider, FakeProviderFactory, FakeProviderForBackendV2, FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend and the legacy V1-style generic backends FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps. The names are checked against qiskit/providers/fake_provider/__init__.py at 0.46.3 vs 1.0.2.",
    [f"{NOTES}/1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml (1.0.2)",
     f"{NOTES}/1.0/remove-configfake-c009f3d28b4fa12b.yaml (1.0.2)",
     "git: class set diff of qiskit/providers/fake_provider between 0.46.3 and 1.0.2 (101 names)"],
    "class_removal", "reference",
    [T(f"qiskit.providers.fake_provider.{n}") for n in FAKE_REMOVED],
    "IBM fake backends: from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke (note). Legacy generic backends: GenericBackendV2(num_qubits=5) for FakeBackend5QV2 (note: results differ). FakeBackendV2 is still exported under that name at 1.0.2 and is not targeted.",
    False, ""))

add(bc(
    "The fake_provider module fake_backend_v2 was removed in 1.0. It defined the 0.46 FakeBackendV2 (with FakeBackend5QV2, FakeBackendSimple and FakeBackendV2LegacyQubitProps). At 1.0.2 the name FakeBackendV2 still resolves, but to a different class in fake_backend.py.",
    [f"{NOTES}/1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml (1.0.2)",
     "git: 0.46.3 qiskit/providers/fake_provider/fake_backend_v2.py:38 class FakeBackendV2; absent at 1.0.2; 1.0.2 fake_backend.py:53 class FakeBackendV2",
     "official Qiskit 1.0 feature-changes guide: FakeBackendV2 -> GenericBackendV2 (https://quantum.cloud.ibm.com/docs/en/guides/qiskit-1.0-features)"],
    None, "reference",
    [T("qiskit.providers.fake_provider.fake_backend_v2"), T("qiskit.providers.fake_provider.FakeBackendV2")],
    "FakeBackendV2 / FakeBackend5QV2 -> GenericBackendV2(num_qubits=N) from qiskit.providers.fake_provider (note and guide; the generic backend gives different results than the fixed fake backends).",
    True, "The name FakeBackendV2 resolves at 1.0.2 to a different class, so imports that still succeed can still change behaviour; that behaviour was not compared."))

add(bc(
    "qiskit.Aer and qiskit.IBMQ top-level aliases were removed in 1.0 after their deprecation in 0.40-0.46.",
    [f"{NOTES}/1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (1.0.2)",
     f"{NOTES}/1.0/remove-ibmq-4bb57a04991da9af.yaml (1.0.2)",
     "git: 0.46.3 qiskit/__init__.py has AerWrapper/IBMQWrapper; 1.0.2 qiskit/__init__.py has neither"],
    "alias_removal", "reference", [T("qiskit.Aer"), T("qiskit.IBMQ")],
    "qiskit.Aer -> qiskit_aer.Aer; qiskit.IBMQ -> qiskit_ibm_provider (note).",
    False, ""))

add(bc(
    "qiskit.BasicAer was removed as a top-level name in 1.0 (it was bound in qiskit/__init__.py at 0.25.0).",
    [f"{NOTES}/1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml (1.0.2)",
     "git: 0.25.0 qiskit/__init__.py:81 'from qiskit.providers.basicaer import BasicAer'; absent at 1.0.2"],
    "alias_removal", "reference", [T("qiskit.BasicAer")],
    "BasicAer.get_backend('qasm_simulator') -> from qiskit.providers.basic_provider import BasicSimulator; BasicSimulator().run(qc) (note).",
    False, ""))

add(bc(
    "qiskit.execute and the qiskit.execute_function module were removed in 1.0 (deprecated in 0.46).",
    [f"{NOTES}/1.0/remove-execute-699e9aca1662c174.yaml (1.0.2)",
     "git: 0.25.0 qiskit/__init__.py:87 'from qiskit.execute_function import execute'; qiskit/execute_function.py absent at 1.0.2"],
    "method_removal", "reference", [T("qiskit.execute"), T("qiskit.execute_function.execute"), T("qiskit.execute_function")],
    "job = execute(circuit, backend) -> new_circuit = transpile(circuit, backend); job = backend.run(new_circuit) (note). Sampler alternative: BackendSampler(backend).run(circuit).",
    False, ""))

add(bc(
    "qiskit.__qiskit_version__ was removed in 1.0 after its deprecation in 0.44.",
    [f"{NOTES}/1.0/__qiskit_version__11305-bcf134513641462b.yaml (1.0.2)",
     "git: 0.46.3 qiskit/__init__.py:119 defines __qiskit_version__; absent at 1.0.2"],
    "alias_removal", "reference", [T("qiskit.__qiskit_version__")],
    "qiskit.__qiskit_version__ -> qiskit.__version__ (note).",
    False, ""))

add(bc(
    "Int1, Int2 and classical_function are no longer importable from qiskit.circuit (1.0); they live in qiskit.circuit.classicalfunction and need tweedledum.",
    [f"{NOTES}/1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml (1.0.2)",
     "git: 0.46.3 qiskit/circuit/__init__.py lazy map has Int1, Int2, classical_function; 1.0.2 has no such map"],
    "alias_removal", "reference",
    [T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"), T("qiskit.circuit.classical_function")],
    "from qiskit.circuit import Int1 -> from qiskit.circuit.classicalfunction import Int1 (note; requires tweedledum).",
    False, ""))

# ---- Removed classes and functions ---------------------------------------
add(bc(
    "quantum_info.PauliTable and StabilizerTable were removed (deprecated in 0.43, removed in 0.45/0.46 line before 1.0).",
    [f"{NOTES}/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml (0.45)",
     "git: exported from qiskit/quantum_info/__init__.py at 0.25.0 (4 matches), absent at 0.46.3"],
    "class_removal", "reference",
    [T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable")],
    "Use PauliList (and random_pauli_list) in place of PauliTable / StabilizerTable (note).",
    False, ""))

add(bc(
    "quantum_info.random_pauli_table and random_stabilizer_table were removed (0.45 line).",
    [f"{NOTES}/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml (0.45)",
     f"{NOTES}/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (0.45)",
     "git: symplectic/random.py defines both at 0.25.0; no definition at 0.46.3"],
    "method_removal", "reference",
    [T("qiskit.quantum_info.random_pauli_table"), T("qiskit.quantum_info.random_stabilizer_table")],
    "Use qiskit.quantum_info.random_pauli_list (note).",
    False, ""))

add(bc(
    "pauli_basis no longer accepts the pauli_list argument (0.45 line). Calls that pass it fail.",
    [f"{NOTES}/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (0.45)",
     "git: 0.25.0 pauli_basis(num_qubits, weight=False, pauli_list=None); 0.46.3 pauli_basis(num_qubits, weight=False)"],
    "optional_param_removal", "call", [T("qiskit.quantum_info.pauli_basis")],
    "The note gives no replacement for pauli_list; select the wanted entries from the returned PauliList.",
    True, "No replacement stated in the note; the client's use of pauli_list decides the fix."))

add(bc(
    "Pauli.__init__ lost its keyword arguments label, x and z (0.45 line); a Pauli is built from one data argument.",
    [f"{NOTES}/0.45/remove_8070-09b64e3a2aca1c2d.yaml (0.45)",
     "git: 0.25.0 Pauli.__init__(data, x=None, *, z=None, label=None); 0.46.3 and 1.0.2 Pauli.__init__(data)"],
    "optional_param_removal", "call",
    [T("qiskit.quantum_info.Pauli", "__init__"),
     T("qiskit.quantum_info.operators.Pauli", "__init__"),
     T("qiskit.quantum_info.operators.symplectic.Pauli", "__init__")],
    "Pauli(z=..., x=...) -> Pauli((z, x[, phase])) tuple form; Pauli(label=...) -> Pauli(label) positional (note).",
    False, ""))

add(bc(
    "The discrete pulse library (qiskit.pulse.library.discrete, exported as constant, square, gaussian, drag, ...) was removed in 1.0 after its deprecation in 0.46.",
    [f"{NOTES}/1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml (1.0.2)",
     "git: 0.46.3 qiskit/pulse/library/__init__.py re-exports discrete.* ; 1.0.2 does not"],
    "method_removal", "reference",
    [T("qiskit.pulse.library.discrete")] + [T(f"qiskit.pulse.library.{n}") for n in
        ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian",
         "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]],
    "Use the SymbolicPulse classes (Constant, Square, Sawtooth, Triangle, Cos, Sin, Gaussian, GaussianDeriv, Sech, SechDeriv, GaussianSquare, Drag). The note gives no per-function map and has no counterpart for zero.",
    True, "Per-function mapping is inferred from names only, and zero has no stated counterpart; confirm each use."))

add(bc(
    "The ParametricPulse base class and the parametric_pulses module were removed in 1.0 (replaced by SymbolicPulse).",
    [f"{NOTES}/1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml (1.0.2)",
     "git: qiskit/pulse/library/parametric_pulses.py present at 0.46.3, absent at 1.0.2"],
    "class_removal", "reference",
    [T("qiskit.pulse.ParametricPulse"), T("qiskit.pulse.library.ParametricPulse"),
     T("qiskit.pulse.library.parametric_pulses")],
    "Use qiskit.pulse.SymbolicPulse (note). isinstance(x, ParametricPulse) must become isinstance(x, SymbolicPulse).",
    False, ""))

add(bc(
    "The pulse Call instruction (qiskit.pulse.instructions.Call) was removed in 1.0.",
    [f"{NOTES}/1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml (1.0.2)",
     "git: 0.46.3 qiskit/pulse/instructions/call.py defines Call; absent at 1.0.2"],
    "class_removal", "reference",
    [T("qiskit.pulse.Call"), T("qiskit.pulse.instructions.Call")],
    "The note states no alternative instruction is provided. The builder function pulse.call(schedule) still exists at 1.0.2 (verified), but is not stated to be a drop-in for Call.",
    True, "No stated replacement for the Call instruction; the client must decide."))

add(bc(
    "The circuit-level pulse builder functions cx, u1, u2, u3, x, call_gate and the transpiler/scheduler settings helpers were removed from qiskit.pulse.builder in 1.0. Circuits and gates are no longer injected into pulse contexts.",
    [f"{NOTES}/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (1.0.2)",
     "git: 0.46.3 qiskit/pulse/builder.py defines these 10 functions; 1.0.2 does not"],
    "method_removal", "reference",
    [T(f"qiskit.pulse.builder.{n}") for n in
        ["cx", "u1", "u2", "u3", "x", "call_gate", "active_transpiler_settings",
         "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]],
    "Build the schedule for the operation and inline it with pulse.call(sched); get calibrated schedules from backend.defaults().instruction_schedule_map.get('x', (0,)) or backend.target['x'][(0,)].calibration (note examples).",
    False, ""))

add(bc(
    "pulse.builder.call no longer injects QuantumCircuit or Gate operations into a pulse context (1.0). Calls that pass a circuit or gate fail.",
    [f"{NOTES}/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (1.0.2)",
     "git: 0.46.3 qiskit/pulse/builder.py:2025 def call; 1.0.2 qiskit/pulse/builder.py:1703 def call",
     "official Qiskit 1.0 feature-changes guide: builder.call with QuantumCircuit removed (https://quantum.cloud.ibm.com/docs/en/guides/qiskit-1.0-features)"],
    None, "call", [T("qiskit.pulse.builder.call")],
    "Schedule the circuit first (schedule(qc, backend)) and pass the Schedule to pulse.call(sched), as the note's example does.",
    False, "Only calls whose argument is a QuantumCircuit or Gate break; the repair decides."))

add(bc(
    "pulse.builder.build no longer takes default_transpiler_settings or default_circuit_scheduler_settings (1.0).",
    [f"{NOTES}/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (1.0.2)"],
    "optional_param_removal", "call", [T("qiskit.pulse.builder.build")],
    "Remove the two keyword arguments; no replacement is needed (note).",
    False, "Calls that do not pass these keywords are unaffected; the locator matches every build call and the repair decides."))

add(bc(
    "The qiskit.qobj.Qobj class was removed (deprecated in 0.33/0.45); QasmQobj and PulseQobj replace it.",
    [f"{NOTES}/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (0.45)",
     "git: 0.25.0 qiskit/qobj/__init__.py:81 class Qobj(QasmQobj); absent at 0.46.3 and 1.0.2"],
    "class_removal", "reference", [T("qiskit.qobj.Qobj")],
    "Use qiskit.qobj.QasmQobj or qiskit.qobj.PulseQobj (note).", False, ""))

add(bc(
    "The pulse-to-qobj and qobj-to-pulse converters lost their per-instruction public methods (convert_play, convert_acquire, ..., bind_pulse) in 1.0; these are protected and driven by calling the converter.",
    [f"{NOTES}/1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml (1.0.2)",
     "git: 0.46.3 qiskit/qobj/converters/pulse_instruction.py has 18 such methods; 1.0.2 has none"],
    "method_removal", "reference",
    [T("qiskit.qobj.converters.InstructionToQobjConverter", m) for m in
        ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency",
         "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]] +
    [T("qiskit.qobj.converters.QobjToInstructionConverter", m) for m in
        ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
         "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]],
    "Call the converter instance directly (for example InstructionToQobjConverter(...)(shift, instruction)) instead of the removed per-instruction methods (note).",
    False, ""))

add(bc(
    "The deprecated qiskit.transpiler.Unroller pass was removed in 1.0 (qiskit.transpiler.passes.basis.Unroller).",
    [f"{NOTES}/1.0/remove-deprecated-unroller-4693330708c681e0.yaml (1.0.2)",
     "git: 0.46.3 qiskit/transpiler/passes/basis/unroller.py defines Unroller and is exported from passes; absent at 1.0.2"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller"),
     T("qiskit.transpiler.passes.basis.unroller.Unroller")],
    "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) with std_eqlib = StandardEquivalenceLibrary (note; the note's snippet is missing a comma, corrected here).",
    False, ""))

add(bc(
    "The LinearFunctionsSynthesis pass was removed in 1.0 (it had been a thin wrapper over HighLevelSynthesis).",
    [f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.2)",
     "git: 0.46.3 qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py; absent at 1.0.2"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.LinearFunctionsSynthesis"),
     T("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis")],
    "Use HighLevelSynthesis (note).", False, ""))

add(bc(
    "NoiseAdaptiveLayout and CrosstalkAdaptiveSchedule passes were removed in 1.0 (deprecated in 0.46).",
    [f"{NOTES}/1.0/remove-old-noise-passes-7e157023a04f5f16.yaml (1.0.2)",
     "git: both classes defined at 0.46.3; absent at 1.0.2"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.NoiseAdaptiveLayout"), T("qiskit.transpiler.passes.layout.NoiseAdaptiveLayout"),
     T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"),
     T("qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule")],
    "NoiseAdaptiveLayout -> VF2Layout / VF2PostLayout (note). CrosstalkAdaptiveSchedule: the note says the pass could not work without BackendProperties fields no backend sets; the note gives no replacement.",
    True, "No replacement for CrosstalkAdaptiveSchedule is stated; the client's use decides."))

add(bc(
    "CXDirection and CheckCXDirection passes were removed (deprecated in 0.37; removed in the 0.45 line).",
    [f"{NOTES}/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45)",
     "git: 0.25.0 transpiler/passes/__init__.py exports both; no definition at 0.46.3"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.CXDirection"), T("qiskit.transpiler.passes.CheckCXDirection")],
    "Use GateDirection / CheckGateDirection (note).", False, ""))

add(bc(
    "CouplingMap.subgraph was removed (0.45 line; deprecated in 0.20).",
    [f"{NOTES}/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (0.45)",
     "git: transpiler/coupling.py defines subgraph at 0.25.0; no definition at 0.46.3"],
    "method_removal", "reference",
    [T("qiskit.transpiler.CouplingMap", "subgraph"), T("qiskit.transpiler.coupling.CouplingMap", "subgraph")],
    "Use CouplingMap.reduce in place of subgraph (note).",
    True, "The note names reduce as the replacement; the argument types differ (subgraph takes a node list), not compared in source."))

add(bc(
    "RZXCalibrationBuilder no longer accepts qubit_channel_mapping (0.45 line; deprecated in 0.39).",
    [f"{NOTES}/0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml (0.45)",
     "git: 0.25.0 calibration/rzx_builder.py has qubit_channel_mapping; absent at 0.46.3"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"),
     T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilder", "__init__")],
    "Drop the argument (the note gives no replacement).",
    True, "No replacement stated; the client's use of the argument decides."))

add(bc(
    "PulseBackendConfiguration.control no longer accepts the channel argument (0.45 line).",
    [f"{NOTES}/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml (0.45)",
     f"{NOTES}/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (0.45)",
     "git: 0.25.0 backendconfiguration.py control(qubits, channel=None); 0.46.3 and 1.0.2 control(qubits)"],
    "optional_param_removal", "call",
    [T("qiskit.providers.models.PulseBackendConfiguration", "control"),
     T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control")],
    "Use the qubits argument (note). Drop channel=.",
    False, ""))

add(bc(
    "The QuantumCircuit, QuantumRegister and ClassicalRegister OpenQASM 2 methods were removed: qasm() on each class.",
    [f"{NOTES}/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0.2)",
     f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.2)",
     "git: 0.46.3 quantumcircuit.py:1608, classicalregister.py:70, quantumregister.py; absent at 1.0.2"],
    "method_removal", "reference",
    [T(f, "qasm", True) for f in QC] +
    [T("qiskit.circuit.QuantumRegister", "qasm", True), T("qiskit.circuit.ClassicalRegister", "qasm", True)],
    "qasm2.dumps(circuit) / qasm2.dump(circuit, f) (note: from qiskit import qasm2).",
    False, ""))

add(bc(
    "The deprecated QuantumCircuit gate aliases cnot, toffoli, fredkin, mct and i were removed in 1.0 (deprecated in 0.45).",
    [f"{NOTES}/1.0/remove-extensions-ce520ba419c93c58.yaml (1.0.2)",
     f"{NOTES}/0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml (0.45)",
     "git: 0.46.3 quantumcircuit.py defines cnot, toffoli, fredkin, mct, i; none at 1.0.2"],
    "method_removal", "reference",
    [T(c, m, True) for c in QC for m in ["cnot", "toffoli", "fredkin", "mct", "i"]],
    "cnot -> cx, toffoli -> ccx, fredkin -> cswap, mct -> mcx, i -> id (note).",
    False, ""))

add(bc(
    "QuantumCircuit.bind_parameters was removed in 1.0 (deprecated in 0.45); assign_parameters is the drop-in replacement.",
    [f"{NOTES}/1.0/remove-bind-parameters-13da38072c28a881.yaml (1.0.2)",
     f"{NOTES}/0.45/deprecate-bind-parameters-283c94069e8a9142.yaml (0.45)",
     "git: 0.46.3 quantumcircuit.py:2823 def bind_parameters; none at 1.0.2"],
    "method_removal", "reference", [T(c, "bind_parameters", True) for c in QC],
    "qc.bind_parameters(values) -> qc.assign_parameters(values) (note: drop-in with the same defaults).",
    False, ""))

add(bc(
    "The QuantumCircuit circuit-builder methods snapshot, squ, diagonal, hamiltonian, iso, uc, ucrx, ucry and ucrz were removed in 1.0 (pending deprecation in 0.45, removed in 1.0).",
    [f"{NOTES}/1.0/remove-extensions-ce520ba419c93c58.yaml (1.0.2)",
     f"{NOTES}/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml (0.45)",
     "git: each def present at 0.46.3 quantumcircuit.py; none at 1.0.2"],
    "method_removal", "reference",
    [T(c, m, True) for c in QC for m in ["snapshot", "squ", "diagonal", "hamiltonian", "iso", "uc", "ucrx", "ucry", "ucrz"]],
    "Append the instruction directly: diagonal -> DiagonalGate, hamiltonian -> HamiltonianGate, iso -> Isometry, uc -> UCGate, ucrx -> UCRXGate, ucry -> UCRYGate, ucrz -> UCRZGate (classes in qiskit.circuit.library, per the note). squ -> QuantumCircuit.unitary (official Qiskit 1.0 feature-changes guide; the method exists at 1.0.2). snapshot has no in-repo replacement; the note points to Aer save instructions.",
    True, "The note lists the moved classes but not the per-method pairing (paired here by name only; argument lists not compared). snapshot has no in-repo replacement."))

add(bc(
    "The OpenQASM 2 Instruction.qasm() method was removed in 1.0 (deprecated in 0.45).",
    [f"{NOTES}/1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml (1.0.2)",
     "git: 0.46.3 qiskit/circuit/instruction.py:528 def qasm; absent at 1.0.2"],
    "method_removal", "reference", [T("qiskit.circuit.Instruction", "qasm", True)],
    "Use qiskit.qasm2.dump with a complete QuantumCircuit (note).", False, ""))

add(bc(
    "The per-circuit QASM 2 header and extension_lib attributes were removed from QuantumCircuit (deprecated in 0.45).",
    [f"{NOTES}/1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml (1.0.2)",
     f"{NOTES}/0.45/qasm2-new-api-4e1e4803d6a5a175.yaml (0.45)",
     "git: 0.46.3 quantumcircuit.py:355 header; no header/extension_lib at 1.0.2"],
    "field_removal", "reference",
    [T("qiskit.QuantumCircuit", "header", True), T("qiskit.QuantumCircuit", "extension_lib", True),
     T("qiskit.circuit.QuantumCircuit", "header", True), T("qiskit.circuit.QuantumCircuit", "extension_lib", True),
     T("qiskit.circuit.quantumcircuit.QuantumCircuit", "header", True),
     T("qiskit.circuit.quantumcircuit.QuantumCircuit", "extension_lib", True)],
    "No replacement; the note says these were internal details of the OpenQASM 2 exporter. Remove the reads.",
    True, "The note gives no replacement; whether any client read them as data is a judgement for the repair."))

add(bc(
    "Register.name_format was removed (deprecated in 0.40 and 0.23 notes): register names have no restriction any more.",
    [f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.2)",
     "git: 0.46.3 qiskit/circuit/register.py:56 name_format; absent at 1.0.2"],
    "field_removal", "reference",
    [T("qiskit.circuit.Register", "name_format"), T("qiskit.circuit.QuantumRegister", "name_format"),
     T("qiskit.circuit.ClassicalRegister", "name_format")],
    "Remove the reference; there is no restriction on names now (note).", False, ""))

add(bc(
    "Bit.register and Bit.index were removed (deprecated in 0.25): bits live only in the context of a circuit.",
    [f"{NOTES}/1.0/fixes_10744-83e5f33f5db74a22.yaml (1.0.2)",
     "git: 0.46.3 qiskit/circuit/bit.py:74 register, :98 index; absent at 1.0.2"],
    "field_removal", "reference",
    [T(c, m, True) for c in ["qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit"]
     for m in ["register", "index"]],
    "Use QuantumCircuit.find_bit(bit) to get the containing registers and the index of the bit in the circuit (note).",
    False, ""))

add(bc(
    "IntegerComparator.num_ancilla_qubits was removed in 1.0 (deprecated in 0.23); use num_ancillas.",
    [f"{NOTES}/1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml (1.0.2)",
     "git: 0.46.3 integer_comparator.py:104 num_ancilla_qubits property; absent at 1.0.2"],
    "field_removal", "reference",
    [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits", True),
     T("qiskit.circuit.library.arithmetic.IntegerComparator", "num_ancilla_qubits", True),
     T("qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator", "num_ancilla_qubits", True)],
    "Use IntegerComparator.num_ancillas (note).", False, ""))

add(bc(
    "The deprecated Clifford indexing magic methods __getitem__ and __setitem__ were removed (deprecated in 0.44).",
    [f"{NOTES}/1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml (1.0.2)",
     "git: 0.46.3 quantum_info/operators/symplectic/clifford.py defines __getitem__; no __getitem__ at 1.0.2"],
    "method_removal", "reference",
    [T("qiskit.quantum_info.Clifford", "__getitem__", True), T("qiskit.quantum_info.Clifford", "__setitem__", True)],
    "Index or iterate through Clifford.tableau (note).",
    True, "Subscript syntax (c[i]) is not a method call; the locator may not match it. Search for subscripts on Clifford objects by hand."))

add(bc(
    "Target.aquire_alignment (misspelt) was removed (deprecated in 0.43); the attribute is Target.acquire_alignment.",
    [f"{NOTES}/1.0/deprecate_aquire_alignment-28f64480ed838328.yaml (1.0.2)",
     "git: 0.46.3 transpiler/target.py defines aquire_alignment; 1.0.2 target.py:315 sets self.acquire_alignment"],
    "method_removal", "reference",
    [T("qiskit.transpiler.Target", "aquire_alignment", True), T("qiskit.transpiler.target.Target", "aquire_alignment", True)],
    "target.aquire_alignment -> target.acquire_alignment (note).", False, ""))

add(bc(
    "PrimitiveJob.submit and PrimitiveJob.wait_for_final_state were removed (deprecated in 0.46); they were not meant to be public.",
    [f"{NOTES}/1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml (1.0.2)",
     "git: 0.46.3 primitives/primitive_job.py defines both; absent at 1.0.2"],
    "method_removal", "reference",
    [T("qiskit.primitives.primitive_job.PrimitiveJob", "submit", True),
     T("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state", True)],
    "Remove the calls; obtain results with job.result() (the primitive job API at 1.0.2).",
    True, "job.result() is not verified in this stage; the note does not state a replacement."))

add(bc(
    "PrimitiveJob now inherits BasePrimitiveJob, not JobV1, so JobV1-only behaviour (and isinstance(job, JobV1)) no longer applies.",
    [f"{NOTES}/1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml (1.0.2)",
     "git: 0.46.3 primitive_job.py:27 class PrimitiveJob(JobV1); 1.0.2 primitive_job.py:25 class PrimitiveJob(BasePrimitiveJob)"],
    "base_class_removal", "subclass", [T("qiskit.primitives.primitive_job.PrimitiveJob")],
    "Check isinstance / JobV1-specific use; use BasePrimitiveJob for the abstract type (note).",
    False, ""))

add(bc(
    "ScheduleBlock.scoped_parameters and search_parameters were removed (returned parameters that did not assign correctly).",
    [f"{NOTES}/1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml (1.0.2)",
     "git: 0.46.3 pulse/schedule.py defines both; absent at 1.0.2"],
    "method_removal", "reference",
    [T("qiskit.pulse.ScheduleBlock", "scoped_parameters", True), T("qiskit.pulse.ScheduleBlock", "search_parameters", True),
     T("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters", True),
     T("qiskit.pulse.schedule.ScheduleBlock", "search_parameters", True)],
    "Use ScheduleBlock.parameters; to tell which subroutine a parameter belongs to, iterate ScheduleBlock.references and compare with each subroutine's .parameters (note).",
    False, ""))

add(bc(
    "The 'passes' property of PassManager and StagedPassManager was removed (1.0).",
    [f"{NOTES}/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.2)",
     "git: 0.46.3 transpiler/passmanager.py:350 and :550 def passes; no def passes at 1.0.2"],
    "field_removal", "reference",
    [T("qiskit.transpiler.PassManager", "passes", True), T("qiskit.transpiler.StagedPassManager", "passes", True)],
    "pm.passes -> pm.to_flow_controller().tasks (note).", False, ""))

add(bc(
    "PassManager.append no longer accepts the flow-controller keyword arguments (condition=, do_while=, ...).",
    [f"{NOTES}/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.2)",
     "git: 0.46.3 passmanager.py:114 append(passes, max_iteration=None, **flow_controller_conditions); 1.0.2 append(passes)"],
    "var_keyword_removal", "call",
    [T("qiskit.transpiler.PassManager", "append"), T("qiskit.transpiler.StagedPassManager", "append")],
    "pm.append(p, condition=f) -> pm.append(ConditionalController(p, condition=f)); do_while=... -> DoWhileController(p, do_while=...) (note code).",
    False, "No filter: every append call is a candidate; only calls passing flow-controller keywords break."))

add(bc(
    "PassManager.append and PassManager.replace no longer take max_iteration (1.0). The PassManager constructor keeps it.",
    [f"{NOTES}/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.2)",
     "git: 0.46.3 passmanager.py:46 max_iteration on append; 1.0.2 PassManager.__init__(max_iteration=...) kept at passmanager.py:43"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.PassManager", "append"), T("qiskit.transpiler.PassManager", "replace")],
    "Pass max_iteration to the PassManager constructor instead of append/replace (1.0.2 __init__ signature checked).",
    False, ""))

add(bc(
    "The append methods of FlowControllerLinear, DoWhileController and ConditionalController were removed: the task pipeline is passed to the constructor.",
    [f"{NOTES}/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.2)",
     f"{NOTES}/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml (0.45)",
     "git: 0.46.3 passmanager/flow_controllers.py append at :53, :110, :171; no append at 1.0.2"],
    "method_removal", "reference",
    [T("qiskit.passmanager.FlowControllerLinear", "append", False),
     T("qiskit.passmanager.DoWhileController", "append", False),
     T("qiskit.passmanager.ConditionalController", "append", False)],
    "Pass all tasks to the controller's constructor: ConditionalController([task1, task2], condition=...) (note).",
    False, ""))

add(bc(
    "The legacy pass-manager classes FlowController, FencedObject, FencedPropertySet, FencedDAGCircuit and RunningPassManager were removed in 1.0.",
    [f"{NOTES}/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.2)",
     f"{NOTES}/0.45/add-passmanager-module-3ae30cff52cb83f1.yaml (0.45)",
     "git: 0.46.3 passmanager/flow_controllers.py:198, transpiler/fencedobjs.py:19/66/82, transpiler/runningpassmanager.py:46; none at 1.0.2"],
    "class_removal", "reference",
    [T("qiskit.passmanager.flow_controllers.FlowController"), T("qiskit.transpiler.fencedobjs.FencedObject"),
     T("qiskit.transpiler.fencedobjs.FencedPropertySet"), T("qiskit.transpiler.fencedobjs.FencedDAGCircuit"),
     T("qiskit.transpiler.runningpassmanager.RunningPassManager")],
    "No per-class replacement is stated. The 0.45 note says RunningPassManager becomes an alias of FlowControllerLinear and subclassing it is discouraged.",
    True, "No per-class replacement for the Fenced* classes; the client's use decides."))

add(bc(
    "The deprecated qiskit.utils.quantum_instance (QuantumInstance) class was removed (see the module removal entry).",
    [f"{NOTES}/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0.2)",
     "git: 0.46.3 qiskit/utils/__init__.py exports QuantumInstance; no QuantumInstance at 1.0.2"],
    "class_removal", "reference", [T("qiskit.utils.QuantumInstance")],
    "Use qiskit.primitives (Sampler/Estimator) per the QuantumInstance Migration Guide, external (https://qisk.it/qi_migration).",
    True, "External migration guide required; not fetched in this stage."))

# ---- Removed or moved public functions ---------------------------------
add(bc(
    "visualization.num_to_latex_ket and numbers_to_latex_terms were removed in 1.0 (the note says removed in 0.40; the clone shows them at 0.46.3).",
    [f"{NOTES}/1.0/fix_11143-d32a262538873a9d.yaml (1.0.2)",
     "git: state_visualization.py defines both at 0.25.0 and 0.46.3; absent at 1.0.2"],
    "method_removal", "reference",
    [T("qiskit.visualization.state_visualization.num_to_latex_ket"),
     T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    "For similar functionality the note suggests sympy's nsimplify and latex. That is not a Before -> After in the sources.",
    True, "The note gives no in-repo replacement; the client's use decides."))

add(bc(
    "The rho argument was removed from five state-plotting functions (0.45 line). The density matrix goes in the state argument.",
    [f"{NOTES}/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml (0.45)",
     "git: 0.25.0 state_visualization.py has rho= in plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec, plot_state_qsphere; 0.46.3 signatures do not"],
    "optional_param_removal", "call",
    [T("qiskit.visualization.plot_state_hinton"), T("qiskit.visualization.plot_bloch_multivector"),
     T("qiskit.visualization.plot_state_city"), T("qiskit.visualization.plot_state_paulivec"),
     T("qiskit.visualization.plot_state_qsphere")],
    "Pass the density matrix as state instead of rho= (note).",
    False, "Calls that do not pass rho are unaffected; no filter, so the repair decides."))

add(bc(
    "plot_histogram no longer accepts QuasiDistribution, ProbDistribution or a distribution dict as data (1.0).",
    [f"{NOTES}/1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml (1.0.2)"],
    None, "call", [T("qiskit.visualization.plot_histogram")],
    "Use plot_distribution for these inputs (note).",
    False, "Only calls that pass a distribution object break; the repair decides."))

add(bc(
    "Quantum_info coercion of arbitrary inputs was removed from process_fidelity, average_gate_fidelity, gate_error and diamond_norm (1.0). Inputs must be of the marked types.",
    [f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.2)"],
    None, "call",
    [T("qiskit.quantum_info.process_fidelity"), T("qiskit.quantum_info.average_gate_fidelity"),
     T("qiskit.quantum_info.gate_error"), T("qiskit.quantum_info.diamond_norm")],
    "Pass Operator / Channel objects of the marked types (note).",
    False, "Only calls with non-canonical inputs break; the repair decides."))

# ---- Behaviour and default changes ----------------------------------------
add(bc(
    "The default style of the matplotlib circuit drawer changed from clifford to iqp in 1.0. The style argument default now resolves to iqp.",
    [f"{NOTES}/0.45/change-mpl-default-55c19d84713f276c.yaml (0.45)",
     f"{NOTES}/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (1.0.2)",
     "git: 0.46.3 circuit/qcstyle.py:283 FutureWarning on the old default; 1.0.2 circuit_visualization.py:113 'iqp' is the default; style is position 3 in QuantumCircuit.draw and circuit_drawer"],
    None, "call",
    [T("qiskit.QuantumCircuit", "draw", True), T("qiskit.circuit.QuantumCircuit", "draw", True),
     T("qiskit.circuit.quantumcircuit.QuantumCircuit", "draw", True),
     T("qiskit.visualization.circuit_drawer")],
    "Pass style='clifford' to keep the old colours, or style='iqp' to make the new default explicit (note).",
    False, "", {"omits": [{"name": "style", "position": 3}]}))

add(bc(
    "generate_preset_pass_manager no longer enables an implicit approximation_degree != 1.0 by default (its default is now 1.0).",
    [f"{NOTES}/1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml (1.0.2)",
     "git: 0.46.3 preset_passmanagers/__init__.py:86 approximation_degree=None; 1.0.2 :87 approximation_degree=1.0 (position 14)"],
    "default_value_change", "call",
    [T("qiskit.transpiler.generate_preset_pass_manager"),
     T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Whether to keep an approximation is the client's decision; the note says the old default could cause unexpected approximations. No Before -> After is given.",
    True, "The sources say the implicit approximation was disabled but give no exact replacement value for a client that wanted it.",
    {"omits": [{"name": "approximation_degree", "position": 14}]}))

add(bc(
    "qpy.dump defaults use_symengine to True in 1.0 (False in 0.46). Client code that does not pass it gets a different encoding.",
    ["git: 0.46.3 qiskit/qpy/interface.py:78 use_symengine: bool = False; 1.0.2 interface.py:80 use_symengine: bool = True",
     f"{NOTES}/1.0/fix-qpy-use-symengine-bool-like-d17550057a58abf2.yaml (1.0.2)"],
    "default_value_change", "call",
    [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
    "Pass use_symengine=False explicitly to keep the 0.46 encoding (the parameter exists at both tags).",
    False, "", {"omits": [{"name": "use_symengine", "position": 3}]}))

add(bc(
    "The default QPY format version written by qpy.dump changed: version 8 from 0.25 (layout) and version 11 from 1.0 (custom instruction names).",
    [f"{NOTES}/0.25/qpy-layout-927ab34f2b47f4aa.yaml (0.25)",
     f"{NOTES}/1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml (1.0.2)",
     "git: 1.0.2 releasenotes/notes/1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml"],
    None, "call", [T("qiskit.qpy.dump")],
    "No client code change is needed for the call; files written by 1.0 need a reader that understands format version 11.",
    True, "Compatibility of files with older readers is outside the client's call sites; no source edit is implied."))

add(bc(
    "convert_to_target now adds delay instructions and removes faulty ones by default (add_delay and filter_faulty default to True in 1.0).",
    [f"{NOTES}/1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (1.0.2)",
     "git: 0.46.3 providers/backend_compat.py:45-46 defaults False; 1.0.2 :37-38 defaults True"],
    None, "call",
    [T("qiskit.providers.convert_to_target"), T("qiskit.providers.backend_compat.convert_to_target")],
    "Pass add_delay=False, filter_faulty=False explicitly to keep the old behaviour (both parameters exist at 1.0.2).",
    False, ""))

add(bc(
    "Estimator.run no longer accepts a PauliList as the observable (1.0), nor a dense BaseOperator through the implicit SparsePauliOp.from_operator conversion (0.46 deprecation in primitives/utils.py). Convert the observable to a SparsePauliOp first.",
    [f"{NOTES}/1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml (1.0.2)",
     "git: 0.46.3 primitives/base/base_estimator.py:159 documents the implicit PauliList -> SparsePauliOp conversion; 0.46.3 primitives/utils.py:94-98 SparsePauliOp.from_operator; no from_operator in primitives at 1.0.2",
     "official Qiskit 1.0 feature-changes guide: V1 PauliList observable removed, use SparsePauliOp(pauli_list) (https://quantum.cloud.ibm.com/docs/en/guides/qiskit-1.0-features)"],
    None, "call",
    [T("qiskit.primitives.Estimator", "run"), T("qiskit.primitives.BaseEstimator", "run"),
     T("qiskit.primitives.BackendEstimator", "run")],
    "observables: SparsePauliOp(pauli_list) instead of the PauliList (note).",
    False, ""))

add(bc(
    "DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs or cargs (1.0). Pass ().",
    [f"{NOTES}/1.0/remove-dag-none-be220777dc246803.yaml (1.0.2)",
     f"{NOTES}/0.45/dag-deprecate-none-args-e6ef868148da275d.yaml (0.45)",
     "git: 0.46.3 dagcircuit/dagcircuit.py:641+ 'if qargs is None' deprecation branch; none at 1.0.2"],
    None, "call",
    [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", True),
     T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", True)],
    "Pass () instead of None (note).",
    False, ""))

add(bc(
    "Custom SymbolicPulse subclasses now run validate_parameters at construction (1.0). A subclass that depends on not being validated can now fail.",
    [f"{NOTES}/1.0/symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml (1.0.2)",
     "git: 1.0.2 pulse/library/symbolic_pulses.py:399 disable_validation = False"],
    None, "subclass", [T("qiskit.pulse.SymbolicPulse")],
    "Review custom subclasses; disable_validation is the class-level switch (1.0.2 symbolic_pulses.py:399).",
    True, "The note's wording on the polarity of disable_validation is ambiguous; the source default is False. Behaviour of a given subclass was not tested."))

# ---- Environment / dependency changes (not locatable) ---------------------
add({
    "BC_description": "psutil is no longer a dependency of qiskit (1.0). The default parallel process count is also computed differently, so parallel_map / transpile may use a different number of processes.",
    "Reference": ["requirements.txt at 0.46.3 lists psutil>=5; 1.0.2 does not",
                  f"{NOTES}/1.0/psutil-dependancy-removed-bf5366f516d92378.yaml (1.0.2)"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "If the client imports psutil, declare it itself. Use num_processes or QISKIT_NUM_PROCS to fix the parallelism (note).",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})
add({
    "BC_description": "symengine is now a hard requirement on every platform (1.0): it was conditional at 0.46 and not installable as a wheel on i686 Linux, 32-bit Windows and s390x, where it has to be built from source. Tier-3 for 32-bit Python < 3.10.",
    "Reference": ["requirements.txt at 0.46.3: symengine>=0.11 under a platform marker; 1.0.2: symengine>=0.11 unconditional",
                  f"{NOTES}/1.0/platform-support-f7f693aaf5dec044.yaml (1.0.2)",
                  f"{NOTES}/1.0/symengine_1-c907ed541eeb9a02.yaml (1.0.2)"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Install symengine>=0.11 in the environment; on i686 / 32-bit Windows / s390x build it from source (note).",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})
add({
    "BC_description": "numpy upper bound tightened: qiskit 1.0 requires numpy<2 (0.46 allowed numpy<3). Clients that pin or install numpy>=2 cannot install qiskit 1.0.2.",
    "Reference": ["requirements.txt at 0.46.3: numpy>=1.17,<3; 1.0.2: numpy>=1.17,<2"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Constrain numpy to <2 in the client's dependency declarations, or upgrade the client to a numpy-2-compatible qiskit after this change.",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})
add({
    "BC_description": "rustworkx minimum version raised to 0.14 (1.0), for the token_swapper PermutationGate plugin.",
    "Reference": ["requirements.txt at 0.46.3: rustworkx>=0.13.0; 1.0.2: rustworkx>=0.14.0",
                  f"{NOTES}/1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml (1.0.2)"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Install rustworkx>=0.14.0 (note).",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})
add({
    "BC_description": "The optional extras 'bip-mapper' (cplex, docplex) and 'toqm' (qiskit-toqm) were removed; the BIPMapping pass is a separate plugin package.",
    "Reference": ["git 0.25.0 pyproject/setup.py defines bip-mapper and toqm extras",
                  f"{NOTES}/0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml (0.45)",
                  f"{NOTES}/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml (0.45)"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Install qiskit-bip-mapper or qiskit-toqm as separate packages if the client uses them (note).",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})
add({
    "BC_description": "The plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout functions need the graphviz system package (1.0).",
    "Reference": [f"{NOTES}/0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml (0.45)",
                  "git: 1.0.2 qiskit/visualization/gate_map.py imports graphviz (3 matches)"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Install graphviz (https://graphviz.org/download/) where these plots run (note).",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})
add({
    "BC_description": "Building qiskit from source needs Rust 1.70 or newer (raised from 1.64 in 0.45/0.46); macOS wheels need macOS 10.12 or newer (1.0).",
    "Reference": [f"{NOTES}/1.0/bump-msrv-f1449061b057cac5.yaml (1.0.2)",
                  f"{NOTES}/1.0/platform-support-f7f693aaf5dec044.yaml (1.0.2)",
                  f"{NOTES}/0.45/rust-1.64-add4a4a8e5ce9786.yaml (0.45)"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Use a Rust toolchain of 1.70+ when building from source; on macOS older than 10.12 use a source build (note).",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})

# ---- Rejected: checked and dropped (kept in the candidate list only) ------
reject(bc(
    "qiskit.utils.deprecation.deprecate_function decorator was removed in 1.0.",
    [f"{NOTES}/1.0/remove_deprecated_functionality-13b33f9dfa7d690a.yaml (1.0.2)",
     "git: 1.0.2 qiskit/utils/deprecation.py:279 still defines deprecate_function"],
    "method_removal", "reference", [T("qiskit.utils.deprecation.deprecate_function")], "", False, ""),
    "1.0.2 still defines deprecate_function (qiskit/utils/deprecation.py:279); the release-note removal is not visible in the source.")

reject(bc(
    "QuantumCircuit.assign_parameters binds numeric values as plain floats/ints (0.25.x).",
    [f"{NOTES}/0.25/circuit-assign-parameter-to-concrete-value-7cad75c97183257f.yaml (0.25)"],
    None, "call", [T("qiskit.QuantumCircuit", "assign_parameters")], "", False, ""),
    "The change could not be located in quantumcircuit.py at 0.25.0 or 1.0.2 by name; not confirmed from source in this pass.")

reject(bc(
    "The timeline drawer no longer accepts unscheduled circuits (note says removal in 1.0).",
    [f"{NOTES}/0.45/fix-timeline-draw-unscheduled-warning-873f7a24c6b51e2c.yaml (0.45)",
     "git: 1.0.2 visualization/timeline/core.py:158 still emits the 'has been deprecated' warning"],
    None, "call", [T("qiskit.visualization.timeline_drawer")], "", False, ""),
    "Still a deprecation warning at 1.0.2, not a removal (source checked).")

reject(bc(
    "qpy.dump no longer takes the 'circuits' argument (0.45 note).",
    [f"{NOTES}/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45)",
     "git: 0.25.0 qiskit/qpy/interface.py:76 dump(programs, file_obj, ...); no 'circuits' parameter"],
    "optional_param_removal", "call", [T("qiskit.qpy.dump")], "", False, ""),
    "No 'circuits' parameter exists at 0.25.0 (the client's baseline); the removal is not inside the range.")

reject(bc(
    "QuantumCircuit.isometry was removed in 1.0 (note).",
    [f"{NOTES}/1.0/remove-extensions-ce520ba419c93c58.yaml (1.0.2)"],
    "method_removal", "reference", [T("qiskit.QuantumCircuit", "isometry", True)], "", False, ""),
    "No 'isometry' method is defined on QuantumCircuit at 0.46.3; the name is only the isometry argument. The iso method is covered by the extension-method entry.")

reject(bc(
    "PolynomialPauliRotations.num_ancilla_qubits was removed (0.45 note).",
    [f"{NOTES}/0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml (0.45)",
     "git: 1.0.2 functional_pauli_rotations.py:108 keeps num_ancilla_qubits in the base class PolynomialPauliRotations inherits"],
    "field_removal", "reference", [T("qiskit.circuit.library.PolynomialPauliRotations", "num_ancilla_qubits", True)],
    "", False, ""),
    "The attribute is still reachable through the base class at 1.0.2; the removal claim does not hold in source.")

reject(bc(
    "InstructionDurations.get no longer accepts Qubit objects (only integer indices) (0.45).",
    [f"{NOTES}/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (0.45)"],
    None, "call", [T("qiskit.transpiler.InstructionDurations", "get")], "", False, ""),
    "Qubit-handling code is not visibly removed in instruction_durations.py at 1.0.2; not confirmed.")

reject(bc(
    "Transpile/preset pass managers no longer remove resets in zero state (0.45 'keep-initial-resets').",
    [f"{NOTES}/0.45/keep-initial-resets-a5f75cb16c8edb57.yaml (0.45)"],
    None, "call", [T("qiskit.transpile")], "", False, ""),
    "Internal transpiler behaviour, not a call-site change; no locatable pattern. Recorded here only.")

reject(bc(
    "The preset VF2 trial limits (2,500 / 25,000 / 250,000) on levels 1-3 (0.25.x).",
    [f"{NOTES}/0.25/preset-pm-vf2-max-trials-958bb8a36fff472f.yaml (0.25)"],
    None, "call", [T("qiskit.transpiler.generate_preset_pass_manager")], "", False, ""),
    "Internal pass-manager configuration with no call-site signature; a call-site pattern would fire on every transpile.")

reject(bc(
    "transpile(translation_method='unroller') no longer accepted (1.0).",
    [f"{NOTES}/0.45/deprecate-unroller-2081d35d6d83e7e9.yaml (0.45)",
     "git: 0.46.3 compiler/transpiler.py:344 'unroller' branch; no 'unroller' at 1.0.2"],
    None, "call", [T("qiskit.transpile")], "", False, ""),
    "Value-level change; a keyword filter would miss positional use and a call pattern would fire on every transpile. Recorded here only.")

def finish(items, path):
    out = []
    for i, entry in enumerate(items):
        e = {"Id": i}
        e.update(entry)
        out.append(e)
    with open(path, "w") as fh:
        json.dump({"breaking_changes": out}, fh, indent=2)
        fh.write("\n")
    return len(out)


n_final = finish(ENTRIES, os.path.join(WORK, "bc_final_list.json"))
n_cand = finish(ENTRIES + REJECTED, os.path.join(WORK, "bc_candidate_list.json"))
print("final:", n_final, "candidate:", n_cand, "rejected:", len(REJECTED))
