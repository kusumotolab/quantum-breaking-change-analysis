"""Author the Qiskit 0.46.0 -> 1.0.0 breaking-change list (Stage 1 scratch generator).

Writes bc_candidate_list.json (every candidate, including ones dropped in
refinement) and bc_final_list.json (refined, schema-shaped, renumbered from 0).
"""
import ast
import json
import sys
from pathlib import Path

WORK = Path(sys.argv[1])
SCRATCH = WORK / "scratch"
REL = "releasenotes/notes/1.0/"

# 90 snapshot backend names exported by 0.46.0 qiskit/providers/fake_provider/backends
_tree = ast.parse((SCRATCH / "fp" / "backends_old_init.py").read_text())
SNAPSHOT_BACKENDS = sorted(
    a.asname or a.name for n in _tree.body if isinstance(n, ast.ImportFrom) for a in n.names
)
assert len(SNAPSHOT_BACKENDS) == 90, len(SNAPSHOT_BACKENDS)

DROPPED = {"dropped"}
candidates = []


def T(fqn, member=None, uncertain=None):
    t = {"fqn": fqn}
    if member is not None:
        assert uncertain is not None, (fqn, member)
        t["member"] = member
        t["uncertain"] = bool(uncertain)
    return t


def bc(desc, refs, bc_type, usage, targets=None, argf=None, adapt="", info=None, dropped=False):
    entry = {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": {"type": usage},
        "Adaptation_method": adapt,
        "RequireInfoFlag": bool(info),
        "RequireInfo": info or "",
    }
    if targets is not None:
        entry["Changed_object"]["targets"] = targets
    if argf is not None:
        entry["Changed_object"]["argFilters"] = argf
    if dropped:
        entry["_dropped"] = True
    candidates.append(entry)


N = REL  # shorthand for release-note paths in Reference
RN = "1.0.0 release note: "

# ---- A. Removed modules and packages (import usage) -------------------------
bc("qiskit.opflow was removed in 1.0.0 (deprecated in 0.44). All 72 files under qiskit/opflow at 0.46.0 are absent at 1.0.0.",
   [RN + N + "remove-opflow-qi-utils-3debd943c65b17da.yaml", "0.46.0 source: qiskit/opflow/ (absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.opflow")],
   adapt="No in-repo Before -> After. The release note points to the external Opflow Migration Guide (https://qisk.it/opflow_migration).",
   info="The per-operator replacement is in an external guide and was not verified from this clone.")

bc("qiskit.algorithms was removed in 1.0.0 (deprecated in 0.44); its primitive-based algorithms moved to the standalone qiskit_algorithms package. Absent at 1.0.0.",
   [RN + N + "remove-qiskit-algorithms-a43541fe24b72208.yaml", "0.46.0 source: qiskit/algorithms/ (161 files, absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.algorithms")],
   adapt="Install and import from the external qiskit_algorithms package (https://github.com/qiskit-community/qiskit-algorithms).",
   info="The external package is not in this clone; its import paths and signatures were not verified here.")

bc("qiskit.extensions was removed in 1.0.0 (pending deprecation in 0.45, deprecated in 0.46). Its gates moved to qiskit.circuit.library; SingleQubitUnitary, Snapshot and ExtensionError were removed without a replacement.",
   [RN + N + "remove-extensions-ce520ba419c93c58.yaml", "0.46.0 source: qiskit/extensions/ (absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.extensions")],
   adapt="from qiskit.extensions import UnitaryGate -> from qiskit.circuit.library import UnitaryGate. DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate and UnitaryGate are present in qiskit.circuit.library at 1.0.0. Snapshot and ExtensionError have no replacement in this release.")

bc("qiskit.tools was removed in 1.0.0 (deprecated in 0.46.0): visualization, events, progressbar, jupyter and monitor are gone; parallel_map is available from qiskit.utils. qiskit/tools is absent at 1.0.0.",
   [RN + N + "remove-tools-2d13fc5ec1f45336.yaml", RN + N + "remove-ibmq-4bb57a04991da9af.yaml", "0.46.0 source: qiskit/tools/ (21 files, absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.tools")],
   adapt="qiskit.tools.visualization -> qiskit.visualization; qiskit.tools.parallel_map -> qiskit.utils.parallel_map (verified at 1.0.0). qiskit.tools.jupyter -> qiskit_ibm_provider.jupyter (external).",
   info="qiskit.tools.monitor has no replacement in this clone; the jupyter replacement is in the external qiskit-ibm-provider package.")

bc("qiskit.test is no longer public and was removed in 1.0.0, together with qiskit.test.mock (the old import path for mock backends). qiskit/test is absent at 1.0.0.",
   [RN + N + "remove-qiskit-test-8f3f43ed2a185f2f.yaml", RN + N + "remove-ibmq-4bb57a04991da9af.yaml", "0.46.0 source: qiskit/test/ (56 files, absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.test")],
   adapt="No replacement is provided. Copy the helper code you need into your own test harness, or import the mock backends from qiskit.providers.fake_provider.")

bc("qiskit.providers.basicaer was removed in 1.0.0 (deprecated in 0.46). Its simulators moved to qiskit.providers.basic_provider. Absent at 1.0.0.",
   [RN + N + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", "0.46.0 source: qiskit/providers/basicaer/ (8 files, absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.providers.basicaer")],
   adapt="from qiskit.providers.basic_provider import BasicProvider, BasicSimulator (both verified at 1.0.0). The Statevector/Operator replacements for the statevector and unitary simulators are in qiskit.quantum_info.")

bc("qiskit.circuit.qpy_serialization was removed in 1.0.0 (deprecated in 0.40). Use qiskit.qpy. Absent at 1.0.0.",
   [RN + N + "rollup-removals-ce8326ea90c0ad99.yaml", "0.46.0 source: qiskit/circuit/qpy_serialization.py (absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.circuit.qpy_serialization")],
   adapt="from qiskit.circuit.qpy_serialization import dump -> from qiskit.qpy import dump (qiskit.qpy exports dump and load at 1.0.0).")

bc("qiskit.visualization.qcstyle was removed in 1.0.0 (deprecated in 0.39). Absent at 1.0.0.",
   [RN + N + "iqp-default-1.0-d9335e866ac8fdbc.yaml", "0.46.0 source: qiskit/visualization/qcstyle.py (absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.visualization.qcstyle")],
   adapt="from qiskit.visualization.qcstyle import ... -> from qiskit.visualization.circuit.qcstyle import ... (file present at 1.0.0).")

bc("qiskit.qasm (the legacy OpenQASM 2 parser, deprecated in 0.46.0) was removed in 1.0.0. The package now holds only the qelib1 and stdgates include files.",
   [RN + N + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "0.46.0 source: qiskit/qasm/ (38 files; 1.0.0 keeps qiskit/qasm/libs only)"],
   "alias_removal", "import", [T("qiskit.qasm")],
   adapt="Parse with qiskit.qasm2 instead: QuantumCircuit.from_qasm_str(text) or qiskit.qasm2.loads(text) (verified at 1.0.0).")

bc("qiskit.quantum_info.synthesis was removed in 1.0.0 (deprecated in 0.46). Its decomposers moved to qiskit.synthesis; decompose_clifford, decompose_cnotdihedral and cnot_rxx_decompose were removed.",
   [RN + N + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml", RN + N + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", "0.46.0 source: qiskit/quantum_info/synthesis/ (8 files, absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.quantum_info.synthesis")],
   adapt="from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer -> from qiskit.synthesis import OneQubitEulerDecomposer (also TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). decompose_clifford(c) -> synth_clifford_full(c) and decompose_cnotdihedral(e) -> synth_cnotdihedral_full(e); the parameter lists match. The note's path qiskit.synthesis.two_qubits does not exist: the 1.0.0 module is qiskit.synthesis.two_qubit (singular).")

bc("qiskit.transpiler.synthesis was removed in 1.0.0 (deprecated in 0.46). aqc moved to qiskit.synthesis.unitary.aqc, graysynth to synth_cnot_phase_aam, cnot_synth to synth_cnot_count_full_pmh; AQCSynthesisPlugin moved to qiskit.transpiler.passes.synthesis.",
   [RN + N + "remove-transpiler-synthesis-3efbd076905ed141.yaml", "0.46.0 source: qiskit/transpiler/synthesis/ (absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.transpiler.synthesis")],
   adapt="from qiskit.transpiler.synthesis import cnot_synth -> from qiskit.synthesis import synth_cnot_count_full_pmh (same parameters: state, section_size). from qiskit.transpiler.synthesis import graysynth -> from qiskit.synthesis import synth_cnot_phase_aam (same parameters: cnots, angles, section_size; the angles type annotation at 1.0.0 is list[str], not compared with 0.46.0).",
   info="The angles argument of graysynth and synth_cnot_phase_aam was not compared beyond the parameter names; check the input types before switching.")

bc("The import paths qiskit.transpiler.passes.scheduling.calibration_creators and ...scheduling.rzx_templates were removed in 1.0.0.",
   [RN + N + "rollup-removals-ce8326ea90c0ad99.yaml", "0.46.0 source: qiskit/transpiler/passes/scheduling/calibration_creators.py, rzx_templates.py (absent at 1.0.0)"],
   "alias_removal", "import",
   [T("qiskit.transpiler.passes.scheduling.calibration_creators"), T("qiskit.transpiler.passes.scheduling.rzx_templates")],
   adapt="from qiskit.transpiler.passes import RZXCalibrationBuilder, rzx_templates (both exported at 1.0.0).")

bc("qiskit.providers.fake_provider.backends (the snapshot backend package) and qiskit.providers.fake_provider.fake_backend_v2 were removed in 1.0.0 (deprecated in 0.46.0).",
   [RN + N + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "0.46.0 source: qiskit/providers/fake_provider/backends/, fake_backend_v2.py (absent at 1.0.0)"],
   "alias_removal", "import",
   [T("qiskit.providers.fake_provider.backends"), T("qiskit.providers.fake_provider.fake_backend_v2")],
   adapt="For a generic simulated backend use GenericBackendV2 from qiskit.providers.fake_provider (FakeBackend5QV2 -> GenericBackendV2(num_qubits=5)). The release note warns the results differ from the snapshot backends.",
   info="GenericBackendV2 generates different noise and property values from the snapshot backends, so tests that compare results need to be re-baselined; the mapping is per backend and was not verified.")

bc("qiskit.utils modules were removed in 1.0.0: validation, arithmetic, circuit_utils, entangler_map, name_unnamed_args, algorithm_globals, quantum_instance, backend_utils, mitigation, measurement_error_mitigation, run_circuits (deprecated in 0.44/0.45/0.46).",
   [RN + N + "remove-algorithm-utils-707648b69af439dc.yaml", RN + N + "remove-opflow-qi-utils-3debd943c65b17da.yaml", "0.46.0 source: qiskit/utils/{validation,arithmetic,circuit_utils,entangler_map,name_unnamed_args,algorithm_globals,quantum_instance,backend_utils,mitigation,measurement_error_mitigation,run_circuits}.py (absent at 1.0.0)"],
   "alias_removal", "import",
   [T("qiskit.utils.validation"), T("qiskit.utils.arithmetic"), T("qiskit.utils.circuit_utils"), T("qiskit.utils.entangler_map"),
    T("qiskit.utils.name_unnamed_args"), T("qiskit.utils.algorithm_globals"), T("qiskit.utils.quantum_instance"),
    T("qiskit.utils.backend_utils"), T("qiskit.utils.mitigation"), T("qiskit.utils.measurement_error_mitigation"),
    T("qiskit.utils.run_circuits")],
   adapt="algorithm_globals and the validation/arithmetic helpers moved to qiskit_algorithms.utils (external). qiskit.utils.parallel_map is unchanged.",
   info="The qiskit_algorithms.utils replacements are in an external package and were not verified from this clone.")

bc("Names exported by qiskit.utils were removed in 1.0.0: QuantumInstance, algorithm_globals, get_entangler_map, validate_entangler_map, has_aer, has_ibmq, name_args, summarize_circuits.",
   [RN + N + "remove-opflow-qi-utils-3debd943c65b17da.yaml", "0.46.0 source: qiskit/utils/__init__.py exports (diff against 1.0.0 __init__.py)"],
   "alias_removal", "reference",
   [T("qiskit.utils.QuantumInstance"), T("qiskit.utils.algorithm_globals"), T("qiskit.utils.get_entangler_map"),
    T("qiskit.utils.validate_entangler_map"), T("qiskit.utils.has_aer"), T("qiskit.utils.has_ibmq"),
    T("qiskit.utils.name_args"), T("qiskit.utils.summarize_circuits")],
   adapt="qiskit.utils.parallel_map is unchanged. The others moved to qiskit_algorithms.utils (external).",
   info="The qiskit_algorithms.utils replacements are in an external package and were not verified from this clone.")

# ---- B. Top-level names (reference usage) -----------------------------------
bc("qiskit.Aer was removed in 1.0.0 (deprecated in 0.46). qiskit.providers.aer is no longer importable either.",
   [RN + N + "remove-aer-hooks-1144714bbbdd0fe8.yaml", "0.46.0 source: qiskit/__init__.py (AerWrapper)"],
   "alias_removal", "reference", [T("qiskit.Aer")],
   adapt="from qiskit_aer import Aer (drop-in per the release note).",
   info="The replacement is in the external qiskit-aer package and is not verifiable from this clone.")

bc("qiskit.IBMQ was removed in 1.0.0 (deprecated in 0.40). The lazy alias redirected to the retired qiskit-ibmq-provider.",
   [RN + N + "remove-ibmq-4bb57a04991da9af.yaml", "0.46.0 source: qiskit/__init__.py (IBMQWrapper)"],
   "alias_removal", "reference", [T("qiskit.IBMQ")],
   adapt="Use the qiskit-ibm-provider package (its own namespace), per the migration guide linked in the release note.",
   info="The replacement is in the external qiskit-ibm-provider package and is not verifiable from this clone.")

bc("qiskit.BasicAer was removed in 1.0.0 (deprecated in 0.46). The new provider has no global instance.",
   [RN + N + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", "0.46.0 source: qiskit/__init__.py (BasicAer lazy attribute)"],
   "alias_removal", "reference", [T("qiskit.BasicAer")],
   adapt="BasicAer.get_backend(\"qasm_simulator\") -> from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend(\"basic_simulator\") (the release note's mapping; BasicProvider verified at 1.0.0).")

bc("qiskit.__qiskit_version__ was removed in 1.0.0 (deprecated in 0.44). Use qiskit.__version__.",
   [RN + N + "__qiskit_version__11305-bcf134513641462b.yaml", "0.46.0 source: qiskit/__init__.py"],
   "alias_removal", "reference", [T("qiskit.__qiskit_version__")],
   adapt="qiskit.__qiskit_version__ -> qiskit.__version__ (defined in qiskit/version.py and imported in qiskit/__init__.py at 1.0.0).")

bc("qiskit.execute and qiskit.execute_function.execute were removed in 1.0.0 (deprecated in 0.46).",
   [RN + N + "remove-execute-699e9aca1662c174.yaml", "0.46.0 source: qiskit/execute_function.py (absent at 1.0.0)"],
   "method_removal", "reference", [T("qiskit.execute"), T("qiskit.execute_function.execute")],
   adapt="job = execute(circuit, backend) -> new_circuit = transpile(circuit, backend); job = backend.run(new_circuit). For the Sampler semantics use BackendSampler(backend) (qiskit.primitives, verified at 1.0.0).")

bc("qiskit.converters.ast_to_dag was removed in 1.0.0 together with the legacy OpenQASM 2 parser (deprecated in 0.46.0).",
   [RN + N + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "0.46.0 source: qiskit/converters/ast_to_dag.py (absent at 1.0.0)"],
   "method_removal", "reference", [T("qiskit.converters.ast_to_dag")],
   adapt="dag = circuit_to_dag(QuantumCircuit.from_qasm_str(qasm_text)) (both verified at 1.0.0).")

bc("QuantumCircuit.qasm(), Instruction.qasm(), QuantumRegister.qasm() and ClassicalRegister.qasm() were removed in 1.0.0 (deprecated in 0.44/0.45/0.46). Gate subclasses that overrode qasm() (HamiltonianGate, XGate) lose it too.",
   [RN + N + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml", RN + N + "rollup-removals-ce8326ea90c0ad99.yaml", RN + N + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "0.46.0 source: qiskit/circuit/quantumcircuit.py:1608, instruction.py:529, quantumregister.py:71, classicalregister.py:70"],
   "method_removal", "reference",
   [T("qiskit.circuit.QuantumCircuit", "qasm", True), T("qiskit.QuantumCircuit", "qasm", True),
    T("qiskit.circuit.Instruction", "qasm", True),
    T("qiskit.circuit.QuantumRegister", "qasm", True), T("qiskit.circuit.ClassicalRegister", "qasm", True)],
   adapt="qiskit.qasm2.dumps(circuit) (verified at 1.0.0) for a circuit; use qiskit.qasm2.dump to write a file.")

bc("QuantumCircuit.header and QuantumCircuit.extension_lib (deprecated OpenQASM 2 header attributes, deprecated in 0.45) were removed in 1.0.0.",
   [RN + N + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", "0.46.0 source: qiskit/circuit/quantumcircuit.py:353-370"],
   "field_removal", "read",
   [T("qiskit.circuit.QuantumCircuit", "header", True), T("qiskit.circuit.QuantumCircuit", "extension_lib", True),
    T("qiskit.QuantumCircuit", "header", True), T("qiskit.QuantumCircuit", "extension_lib", True)],
   adapt="No replacement; the release note says these were internal to the OpenQASM 2 exporter. Use qiskit.qasm2.dumps.")

bc("QuantumCircuit.bind_parameters was removed in 1.0.0 (deprecated in 0.45).",
   [RN + N + "remove-bind-parameters-13da38072c28a881.yaml", "0.46.0 source: qiskit/circuit/quantumcircuit.py:2821"],
   "method_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "bind_parameters", True), T("qiskit.QuantumCircuit", "bind_parameters", True)],
   adapt="qc.bind_parameters(v) -> qc.assign_parameters(v) (the release note's drop-in replacement).")

bc("QuantumCircuit gate-shortcut methods cnot, toffoli, fredkin, mct and i were removed in 1.0.0 (deprecated in 0.45/0.46).",
   [RN + N + "rollup-removals-ce8326ea90c0ad99.yaml", RN + N + "remove-extensions-ce520ba419c93c58.yaml", "0.46.0 source: qiskit/circuit/quantumcircuit.py:3777, 3855, 3552, 3961, 2950"],
   "method_removal", "reference",
   [T("qiskit.circuit.QuantumCircuit", "cnot", True), T("qiskit.circuit.QuantumCircuit", "toffoli", True),
    T("qiskit.circuit.QuantumCircuit", "fredkin", True), T("qiskit.circuit.QuantumCircuit", "mct", True),
    T("qiskit.circuit.QuantumCircuit", "i", False),
    T("qiskit.QuantumCircuit", "cnot", True), T("qiskit.QuantumCircuit", "toffoli", True),
    T("qiskit.QuantumCircuit", "fredkin", True), T("qiskit.QuantumCircuit", "mct", True),
    T("qiskit.QuantumCircuit", "i", False)],
   adapt="qc.cnot -> qc.cx; qc.toffoli -> qc.ccx; qc.fredkin -> qc.cswap; qc.mct -> qc.mcx; qc.i -> qc.id (all verified at 1.0.0).")

bc("QuantumCircuit construction helpers squ, diagonal, hamiltonian, iso/isometry, uc, ucrx, ucry, ucrz and snapshot were removed in 1.0.0 (deprecated in 0.45/0.46).",
   [RN + N + "remove-extensions-ce520ba419c93c58.yaml", "0.46.0 source: qiskit/circuit/quantumcircuit.py:4291-4747 (isometry alias at 5561)"],
   "method_removal", "reference",
   [T("qiskit.circuit.QuantumCircuit", m, True) for m in ("squ", "diagonal", "hamiltonian", "iso", "isometry", "uc", "ucrx", "ucry", "ucrz", "snapshot")]
   + [T("qiskit.QuantumCircuit", m, True) for m in ("squ", "diagonal", "hamiltonian", "iso", "isometry", "uc", "ucrx", "ucry", "ucrz", "snapshot")],
   adapt="Append the instruction instead: UnitaryGate, DiagonalGate, HamiltonianGate, Isometry, UCGate, UCRXGate, UCRYGate, UCRZGate (all in qiskit.circuit.library at 1.0.0). snapshot has no in-repo replacement (Aer save instructions are external).",
   info="The constructor argument mapping from each removed method to its class was not checked; snapshot and squ have no replacement in this clone.")

bc("QuantumCircuit.metadata can no longer be set to None (deprecated in 0.24, the setter now raises TypeError for non-dict values).",
   [RN + N + "rollup-removals-ce8326ea90c0ad99.yaml", "1.0.0 source: qiskit/circuit/quantumcircuit.py:469-474 (setter)"],
   None, "write", [T("qiskit.circuit.QuantumCircuit", "metadata", False), T("qiskit.QuantumCircuit", "metadata", False)],
   adapt="Use qc.metadata = {} to clear the metadata.")

bc("Bit.register and Bit.index were removed in 1.0.0 (deprecated in 0.25). The qubit or bit's register and index are now looked up on the circuit.",
   [RN + N + "fixes_10744-83e5f33f5db74a22.yaml", "0.46.0 source: qiskit/circuit/bit.py:74, 98 (absent at 1.0.0)"],
   "field_removal", "read",
   [T("qiskit.circuit.Bit", "register", True), T("qiskit.circuit.Bit", "index", True)],
   adapt="circuit.find_bit(bit) returns the containing registers and the index (verified at 1.0.0 quantumcircuit.py:1535).")

bc("Register.name_format was removed in 1.0.0 (deprecated in 0.40); register names are no longer restricted by a regular expression.",
   [RN + N + "rollup-removals-ce8326ea90c0ad99.yaml", "0.46.0 source: qiskit/circuit/register.py:33-56"],
   "field_removal", "read",
   [T("qiskit.circuit.Register", "name_format", True)],
   adapt="No replacement: the attribute and its restriction are gone.")

bc("IntegerComparator.num_ancilla_qubits was removed in 1.0.0 (deprecated in 0.23).",
   [RN + N + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "0.46.0 source: qiskit/circuit/library/arithmetic/integer_comparator.py:104-111"],
   "field_removal", "read",
   [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits", True)],
   adapt="Unverified: the release note names IntegerComparator.num_ancilla, which does not exist at 1.0.0. The 0.46.0 deprecation pointed to num_ancillas, which is also absent at 1.0.0.",
   info="No replacement attribute could be confirmed in the 1.0.0 source (num_ancilla and num_ancillas are both absent). Derive the ancilla count from the circuit or check the 1.0.0 docs before adapting.")

bc("Int1, Int2, BooleanFunction and classical_function can no longer be imported from qiskit.circuit (the lazy import was disabled in 1.0.0).",
   [RN + N + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml", "0.46.0 source: qiskit/circuit/__init__.py:424-426"],
   "alias_removal", "reference",
   [T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"), T("qiskit.circuit.BooleanFunction"), T("qiskit.circuit.classical_function")],
   adapt="from qiskit.circuit.classicalfunction import Int1, Int2, BooleanFunction, classical_function (requires the tweedledum package).")

bc("Measure and Reset are singletons in 1.0.0 and raise TypeError when their label, duration or unit is assigned. Constructor keywords still work; c_if still works through to_mutable().",
   [RN + N + "singletonize-instructions-78723f68cd0ac03f.yaml", "1.0.0 source: qiskit/circuit/singleton.py:310-314 (__setattr__), singleton.py:493 (c_if)"],
   None, "write",
   [T("qiskit.circuit.Measure", "label", False), T("qiskit.circuit.Measure", "duration", False), T("qiskit.circuit.Measure", "unit", False),
    T("qiskit.circuit.Reset", "label", False), T("qiskit.circuit.Reset", "duration", False), T("qiskit.circuit.Reset", "unit", False)],
   adapt="Pass label=/duration=/unit= to the constructor, or call .to_mutable() first and assign on the mutable copy.")

# ---- C. Removed or changed classes and functions (reference / call) ---------
bc("qiskit.pulse.instructions.Call (and qiskit.pulse.Call) was removed in 1.0.0 (deprecated in 0.45). No alternative pulse instruction is provided.",
   [RN + N + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", "0.46.0 source: qiskit/pulse/instructions/call.py (absent at 1.0.0)"],
   "class_removal", "reference", [T("qiskit.pulse.Call"), T("qiskit.pulse.instructions.Call")],
   adapt="No replacement in this release (per the release note).")

bc("qiskit.pulse.library.ParametricPulse and its subclass hierarchy were removed in 1.0.0 (deprecated in 0.39). The concrete names Gaussian, Drag, Constant and the others remain as SymbolicPulse subclasses.",
   [RN + N + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", "0.46.0 source: qiskit/pulse/library/parametric_pulses.py:54"],
   "class_removal", "reference", [T("qiskit.pulse.library.ParametricPulse"), T("qiskit.pulse.ParametricPulse")],
   adapt="Use SymbolicPulse (verified at 1.0.0). isinstance checks against the old base do not carry over to the SymbolicPulse classes.",
   info="Behaviour of isinstance checks and subclass hooks on the 1.0.0 SymbolicPulse classes was not executed here.")

bc("The discrete pulse module qiskit.pulse.library.discrete was removed in 1.0.0 (deprecated in 0.46).",
   [RN + N + "remove-discrete-pulse-library-d7aa098a528161df.yaml", "0.46.0 source: qiskit/pulse/library/discrete.py (absent at 1.0.0)"],
   "alias_removal", "import", [T("qiskit.pulse.library.discrete")],
   adapt="Use the SymbolicPulse classes (Constant, Square, Sawtooth, Triangle, Sin, Cos, Sech, SechDeriv, Gaussian, GaussianDeriv, GaussianSquare, Drag; all verified at 1.0.0).")

bc("The lowercase pulse-shape functions exported by qiskit.pulse.library (constant, zero, square, sawtooth, triangle, sin, cos, sech, sech_deriv, gaussian, gaussian_deriv, gaussian_square, drag) were removed in 1.0.0.",
   [RN + N + "remove-discrete-pulse-library-d7aa098a528161df.yaml", "0.46.0 source: qiskit/pulse/library/__init__.py:100-114"],
   "method_removal", "reference",
   [T("qiskit.pulse.library." + f) for f in ("constant", "zero", "square", "sawtooth", "triangle", "sin", "cos", "sech", "sech_deriv", "gaussian", "gaussian_deriv", "gaussian_square", "drag")],
   adapt="Use the matching SymbolicPulse class (Constant, Square, Sawtooth, Triangle, Sin, Cos, Sech, SechDeriv, Gaussian, GaussianDeriv, GaussianSquare, Drag). The release note asserts every removed pulse has a SymbolicPulse counterpart; zero has no same-named class at 1.0.0.",
   info="Mapping of zero and the parameter lists of the lowercase functions to the SymbolicPulse classes were not compared; check before adapting.")

bc("pulse.Instruction.draw was removed in 1.0.0 (deprecated in 0.23).",
   [RN + N + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "0.46.0 source: qiskit/pulse/instructions/instruction.py:236-240 (absent at 1.0.0)"],
   "method_removal", "reference", [T("qiskit.pulse.Instruction", "draw", False)],
   adapt="Draw a whole schedule with qiskit.visualization.pulse_drawer (verified at 1.0.0); the release note says individual instructions have no direct replacement.")

bc("ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0.0 (deprecated in 0.46).",
   [RN + N + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", RN + "(note 0.46) deprecate-pulse-parameter-scoping-6b6b50a394b57937.yaml", "0.46.0 source: qiskit/pulse/schedule.py:1243, 1654"],
   "method_removal", "reference",
   [T("qiskit.pulse.ScheduleBlock", "scoped_parameters", True), T("qiskit.pulse.ScheduleBlock", "search_parameters", True)],
   adapt="Use ScheduleBlock.parameters (verified at 1.0.0 schedule.py:1166). To tell subroutines apart, iterate ScheduleBlock.references and read each subroutine's parameters (both verified at 1.0.0).")

bc("The pulse builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings and circuit_scheduler_settings were removed in 1.0.0 (deprecated in 0.46).",
   [RN + N + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "0.46.0 source: qiskit/pulse/builder.py:1199-2603 (absent at 1.0.0)"],
   "method_removal", "reference",
   [T("qiskit.pulse.builder." + f, None) for f in ("call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings")],
   adapt="Build the circuit with transpile(qc, backend) and schedule(qc, backend), then pulse.call(sched) inside pulse.build (the release note's example). Schedules for a gate come from backend.target['x'][(0,)].calibration (BackendV2).")

bc("pulse.builder.build no longer accepts default_transpiler_settings or default_circuit_scheduler_settings (removed in 1.0.0).",
   [RN + N + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "0.46.0 source: qiskit/pulse/builder.py:937-944"],
   "optional_param_removal", "call",
   [T("qiskit.pulse.builder.build")],
   adapt="Drop the two keyword arguments; the settings have no replacement (the circuit-to-schedule path is transpile + schedule).")

bc("qiskit.visualization.pulse classes SchedStyle, PulseStyle, EventsOutputChannels, WaveformDrawer and ScheduleDrawer were removed in 1.0.0 (deprecated in 0.40).",
   [RN + N + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "0.46.0 source: qiskit/visualization/pulse/qcstyle.py:29,174; matplotlib.py:52,290,394"],
   "class_removal", "reference",
   [T("qiskit.visualization.pulse.qcstyle.SchedStyle"), T("qiskit.visualization.pulse.qcstyle.PulseStyle"),
    T("qiskit.visualization.pulse.matplotlib.EventsOutputChannels"), T("qiskit.visualization.pulse.matplotlib.WaveformDrawer"),
    T("qiskit.visualization.pulse.matplotlib.ScheduleDrawer")],
   adapt="Use qiskit.visualization.pulse_drawer (verified at 1.0.0).")

bc("qiskit.visualization.pulse.interpolation.step_wise and interp1d were removed in 1.0.0 (deprecated in 0.40).",
   [RN + N + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "0.46.0 source: qiskit/visualization/pulse/interpolation.py"],
   "method_removal", "reference",
   [T("qiskit.visualization.pulse.interpolation.step_wise"), T("qiskit.visualization.pulse.interpolation.interp1d")],
   adapt="Use qiskit.visualization.pulse_drawer (verified at 1.0.0).")

bc("qiskit.visualization.state_visualization.num_to_latex_ket and numbers_to_latex_terms were removed in 1.0.0 (removed in Qiskit 0.40 per the release note; still present at 0.46.0 with deprecation).",
   [RN + N + "fix_11143-d32a262538873a9d.yaml", "0.46.0 source: qiskit/visualization/state_visualization.py:1289, 1310"],
   "method_removal", "reference",
   [T("qiskit.visualization.state_visualization.num_to_latex_ket"), T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
   adapt="The release note suggests sympy's nsimplify and latex.",
   info="Sympy is not a drop-in: the output formatting was not compared to these functions.")

bc("plot_histogram no longer accepts QuasiDistribution, ProbDistribution or distribution dicts for data (the deprecated path was removed in 1.0.0).",
   [RN + N + "remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml", "0.46.0 source: qiskit/visualization/counts_visualization.py:48-62 (decorator and _is_deprecated_data_format)"],
   None, "call", [T("qiskit.visualization.plot_histogram")],
   adapt="Use plot_distribution (verified at 1.0.0) for QuasiDistribution, ProbDistribution or distribution dicts.",
   info="The exact exception or output at 1.0.0 for these inputs was not executed; the 1.0.0 deprecation helper is unused, which is the only source evidence.")

bc("The default style of the Matplotlib circuit drawer changed to \"iqp\" in 1.0.0.",
   [RN + N + "iqp-default-1.0-d9335e866ac8fdbc.yaml", "1.0.0 source: qiskit/visualization/circuit/circuit_visualization.py:101,113"],
   None, "call", [T("qiskit.visualization.circuit_drawer"), T("qiskit.QuantumCircuit", "draw", False)],
   adapt="Pass style= explicitly to keep the old look.",
   info="The style name the 0.46.0 default used was not restated in this pass; confirm it before pinning.")

bc("qiskit.quantum_info process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to their annotated types (deprecated in 0.25, removed in 1.0.0).",
   [RN + N + "rollup-removals-ce8326ea90c0ad99.yaml", "1.0.0 source: qiskit/quantum_info/operators/measures.py:34,145,207,254"],
   None, "call",
   [T("qiskit.quantum_info.process_fidelity"), T("qiskit.quantum_info.average_gate_fidelity"),
    T("qiskit.quantum_info.gate_error"), T("qiskit.quantum_info.diamond_norm")],
   adapt="Pass Operator, Choi, QuantumChannel or Statevector objects of the annotated types directly (per the release note).")

bc("The qiskit.quantum_info lazy re-exports OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer and two_qubit_cnot_decompose were removed in 1.0.0 (deprecated in 0.46).",
   [RN + N + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml", "0.46.0 source: qiskit/quantum_info/__init__.py:156-164 (_DEPRECATED_NAMES)"],
   "alias_removal", "reference",
   [T("qiskit.quantum_info.OneQubitEulerDecomposer"), T("qiskit.quantum_info.TwoQubitBasisDecomposer"),
    T("qiskit.quantum_info.XXDecomposer"), T("qiskit.quantum_info.two_qubit_cnot_decompose")],
   adapt="from qiskit.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose (all exported by qiskit.synthesis at 1.0.0).")

bc("The qiskit.transpiler.passes.Unroller class (and qiskit.transpiler.passes.basis.Unroller) was removed in 1.0.0 (deprecated in 0.45).",
   [RN + N + "remove-deprecated-unroller-4693330708c681e0.yaml", "0.46.0 source: qiskit/transpiler/passes/basis/unroller.py:23"],
   "class_removal", "reference",
   [T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller")],
   adapt="PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) with std_eqlib = StandardEquivalenceLibrary (both passes verified at 1.0.0). The arguments differ from Unroller(basis_gates).")

bc("The qiskit.transpiler.passes.LinearFunctionsSynthesis pass was removed in 1.0.0 (deprecated in 0.40).",
   [RN + N + "rollup-removals-ce8326ea90c0ad99.yaml", "0.46.0 source: qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py:24"],
   "class_removal", "reference", [T("qiskit.transpiler.passes.LinearFunctionsSynthesis")],
   adapt="Use HighLevelSynthesis (the release note's replacement; present at 1.0.0).")

bc("The transpiler passes NoiseAdaptiveLayout and CrosstalkAdaptiveSchedule were removed in 1.0.0 (deprecated in 0.46.0), together with the layout_method plugin \"noise_adaptive\".",
   [RN + N + "remove-old-noise-passes-7e157023a04f5f16.yaml", "0.46.0 source: qiskit/transpiler/passes/layout/noise_adaptive_layout.py:26, passes/optimization/crosstalk_adaptive_schedule.py:51"],
   "class_removal", "reference",
   [T("qiskit.transpiler.passes.NoiseAdaptiveLayout"), T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")],
   adapt="For noise-aware layout use VF2Layout and VF2PostLayout (both present at 1.0.0), per the release note.",
   info="VF2 passes are not a drop-in for NoiseAdaptiveLayout's output; CrosstalkAdaptiveSchedule has no replacement in this clone.")

bc("The pass-manager flow controllers and their supporting classes were removed in 1.0.0: FlowController, FencedObject, FencedPropertySet, FencedDAGCircuit and RunningPassManager (deprecated in 0.46).",
   [RN + N + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.46.0 source: qiskit/passmanager/flow_controllers.py:198; qiskit/transpiler/fencedobjs.py:19-82; qiskit/transpiler/runningpassmanager.py:46"],
   "class_removal", "reference",
   [T("qiskit.passmanager.FlowController"), T("qiskit.transpiler.fencedobjs.FencedObject"), T("qiskit.transpiler.fencedobjs.FencedPropertySet"),
    T("qiskit.transpiler.fencedobjs.FencedDAGCircuit"), T("qiskit.transpiler.runningpassmanager.RunningPassManager")],
   adapt="Instantiate the concrete controllers ConditionalController, DoWhileController or FlowControllerLinear from qiskit.passmanager (verified at 1.0.0).")

bc("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit was removed in 1.0.0 (deprecated in 0.25).",
   [RN + N + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml", "0.46.0 source: qiskit/transpiler/preset_passmanagers/common.py:604"],
   "method_removal", "reference", [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
   adapt="get_vf2_limits (the release note's replacement; present at 1.0.0 common.py:611).")

bc("DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs or cargs (deprecated in 0.45; the None branches are gone at 1.0.0).",
   [RN + N + "remove-dag-none-be220777dc246803.yaml", "0.46.0 source: qiskit/dagcircuit/dagcircuit.py:660-665, 713-718"],
   None, "call",
   [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", False), T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", False)],
   adapt="Pass the empty tuple () instead of None for qargs or cargs.")

bc("Public conversion methods of the pulse qobj converters were removed in 1.0.0 (deprecated in 0.46). The protected _convert_* methods are called from the class call.",
   [RN + N + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "0.46.0 source: qiskit/qobj/converters/pulse_instruction.py:92-1074"],
   "method_removal", "reference",
   [T("qiskit.qobj.converters.InstructionToQobjConverter", m, False) for m in ("convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot")]
   + [T("qiskit.qobj.converters.QobjToInstructionConverter", m, False) for m in ("convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot")],
   adapt="Call the converter object itself, e.g. InstructionToQobjConverter(...)(instruction), which dispatches to the protected methods.")

bc("Target.aquire_alignment (the misspelled property) was removed in 1.0.0 (deprecated in 0.43). Use acquire_alignment.",
   [RN + N + "deprecate_aquire_alignment-28f64480ed838328.yaml", "0.46.0 source: qiskit/transpiler/target.py:1161-1173"],
   "field_removal", "read", [T("qiskit.transpiler.Target", "aquire_alignment", True)],
   adapt="target.acquire_alignment (an attribute at 1.0.0, target.py:315).")

bc("Target.aquire_alignment (the misspelled property) was removed in 1.0.0; assignments to it no longer work.",
   [RN + N + "deprecate_aquire_alignment-28f64480ed838328.yaml", "0.46.0 source: qiskit/transpiler/target.py:1173"],
   "field_removal", "write", [T("qiskit.transpiler.Target", "aquire_alignment", True)],
   adapt="Assign target.acquire_alignment instead.")

# ---- D. PassManager and flow-control signatures -----------------------------
bc("PassManager.append and PassManager.replace no longer accept **flow_controller_conditions (the condition= and do_while= keywords) in 1.0.0 (deprecated in 0.45/0.46).",
   [RN + N + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.46.0 source: qiskit/transpiler/passmanager.py:114-119, 176-181; 1.0.0 passmanager.py:99-102, 113-116"],
   "var_keyword_removal", "call",
   [T("qiskit.transpiler.PassManager", "append", False), T("qiskit.transpiler.PassManager", "replace", False),
    T("qiskit.transpiler.StagedPassManager", "append", False), T("qiskit.transpiler.StagedPassManager", "replace", False)],
   adapt="pm.append(task, condition=c, do_while=d) -> pm.append(ConditionalController(DoWhileController(task, do_while=d), condition=c)), or construct the PassManager with the controller (the release note's pattern).")

bc("PassManager.append and PassManager.replace no longer accept max_iteration in 1.0.0 (it moved to the PassManager constructor).",
   [RN + N + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.46.0 source: qiskit/transpiler/passmanager.py:117, 181"],
   "optional_param_removal", "call",
   [T("qiskit.transpiler.PassManager", "append", False), T("qiskit.transpiler.PassManager", "replace", False)],
   adapt="Set max_iteration in the PassManager(...) constructor (it is a constructor argument at 1.0.0, passmanager.py:43).")

bc("PassManager.passes (returned a list of dicts) was removed in 1.0.0 (deprecated in 0.46).",
   [RN + N + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.46.0 source: qiskit/transpiler/passmanager.py:350, 550"],
   "method_removal", "reference",
   [T("qiskit.transpiler.PassManager", "passes", False), T("qiskit.transpiler.StagedPassManager", "passes", False)],
   adapt="pm.to_flow_controller().tasks returns the linearized task tuple (the release note's replacement; to_flow_controller verified at 1.0.0).")

bc("The append method of FlowControllerLinear, DoWhileController and ConditionalController was removed in 1.0.0; the task pipeline is fixed at construction.",
   [RN + N + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.46.0 source: qiskit/passmanager/flow_controllers.py:53, 110, 171"],
   "method_removal", "reference",
   [T("qiskit.passmanager.FlowControllerLinear", "append", False), T("qiskit.passmanager.DoWhileController", "append", False),
    T("qiskit.passmanager.ConditionalController", "append", False)],
   adapt="Pass the tasks to the controller constructor (FlowControllerLinear(tasks), DoWhileController(task, do_while=...), ConditionalController(task, condition=...)).")

# ---- E. Primitives ----------------------------------------------------------
bc("The primitive V1 Estimator no longer converts a PauliList observable to SparsePauliOp (the 0.46 implicit conversion with a DeprecationWarning was removed in 1.0.0).",
   [RN + N + "dep-estimator-paulilist-ef2bb2865b66f012.yaml", "0.46.0 source: qiskit/primitives/utils.py:100-104 (PauliList branch)"],
   None, "call", [T("qiskit.primitives.Estimator", "run", False)],
   adapt="Convert explicitly first: SparsePauliOp(pauli_list), then pass that to Estimator.run (per the release note).")

bc("PrimitiveJob.submit and PrimitiveJob.wait_for_final_state were removed in 1.0.0 (deprecated in 0.46).",
   [RN + N + "update-primitive-job-f5c9b31f68c3ec3d.yaml", "0.46.0 source: qiskit/primitives/primitive_job.py:44"],
   "method_removal", "reference",
   [T("qiskit.primitives.primitive_job.PrimitiveJob", "submit", False), T("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state", False)],
   adapt="No public replacement; the release note says these were never intended to be public. Use the result() method of the job.")

bc("PrimitiveJob now inherits BasePrimitiveJob instead of JobV1 (1.0.0). Subclasses and isinstance checks against JobV1 are affected.",
   [RN + N + "update-primitive-job-f5c9b31f68c3ec3d.yaml", "0.46.0 source: qiskit/primitives/primitive_job.py:27 (JobV1); 1.0.0 primitive_job.py:25 (BasePrimitiveJob)"],
   "base_class_removal", "subclass", [T("qiskit.primitives.primitive_job.PrimitiveJob")],
   adapt="Derive from BasePrimitiveJob for new job classes and test isinstance checks against BasePrimitiveJob.",
   info="Migration of JobV1-typed code is not documented in the sources read; the BasePrimitiveJob interface beyond result() was not compared.")

bc("qiskit.primitives.base.base_result.BasePrimitiveResult was removed in 1.0.0 (deprecated in 0.46).",
   [RN + N + "primitives-v2-df871c0c6ac0b94a.yaml", "0.46.0 source: qiskit/primitives/base/base_result.py:106-116"],
   "alias_removal", "reference", [T("qiskit.primitives.base.base_result.BasePrimitiveResult")],
   adapt="Use EstimatorResult or SamplerResult directly (the deprecation message's replacement; both exported at 1.0.0).")

bc("EstimatorResult and SamplerResult lost the per-experiment views experiments and num_experiments in 1.0.0 (deprecated in 0.46).",
   [RN + "(0.46 deprecation) qiskit/primitives/base/base_result.py:61-80 (0.46.0)", "1.0.0 source: qiskit/primitives/base/base_result.py (no experiments property)"],
   "field_removal", "read",
   [T("qiskit.primitives.EstimatorResult", "experiments", True), T("qiskit.primitives.EstimatorResult", "num_experiments", True),
    T("qiskit.primitives.SamplerResult", "experiments", True), T("qiskit.primitives.SamplerResult", "num_experiments", True)],
   adapt="No replacement documented in the sources read.",
   info="The 1.0.0 result classes provide no per-experiment view that the release notes name; the intended migration was not found in the sources read.")

bc("EstimatorResult and SamplerResult lost decompose() in 1.0.0 (deprecated in 0.46).",
   [RN + "(0.46 deprecation) qiskit/primitives/base/base_result.py:85-92 (0.46.0)", "1.0.0 source: qiskit/primitives/base/base_result.py (no decompose method)"],
   "method_removal", "reference",
   [T("qiskit.primitives.EstimatorResult", "decompose", False), T("qiskit.primitives.SamplerResult", "decompose", False)],
   adapt="No replacement documented in the sources read.",
   info="The 1.0.0 result classes provide no decompose replacement in the sources read; the intended migration was not found.")

# ---- F. Pulse behaviour changes ---------------------------------------------
bc("ScalableSymbolicPulse no longer accepts a complex amp; a complex amp raises PulseError in 1.0.0 (deprecated in 0.25).",
   [RN + "(0.46 deprecation) qiskit/pulse/library/symbolic_pulses.py:590-600 (0.46.0)", "1.0.0 source: qiskit/pulse/library/symbolic_pulses.py:605-632 (docstring: PulseError if amp is complex)"],
   None, "call", [T("qiskit.pulse.library.ScalableSymbolicPulse", "__init__", False)],
   adapt="Pass amp as a float magnitude and angle as a float phase.")

bc("SymbolicPulse validation now runs at construction and applies to custom subclasses (1.0.0). Set disable_validation to True to turn it off.",
   [RN + N + "symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml", "1.0.0 source: qiskit/pulse/library/symbolic_pulses.py:272 (docstring), :399 (disable_validation = False)"],
   None, "subclass", [T("qiskit.pulse.SymbolicPulse"), T("qiskit.pulse.library.SymbolicPulse")],
   adapt="Set disable_validation = True on custom subclasses that should skip the check. The release note says False disables validation, but the 1.0.0 docstring says True does; the source was followed.",
   info="The release note and the 1.0.0 docstring disagree on the value that disables validation; confirm with a test before relying on it.")

# ---- G. Transpiler and pass-manager behaviour -------------------------------
bc("transpile and generate_preset_pass_manager no longer accept translation_method=\"unroller\" (the plugin was removed in 1.0.0; deprecated in 0.45).",
   [RN + N + "remove-deprecated-unroller-4693330708c681e0.yaml", "0.46.0 source: qiskit/transpiler/preset_passmanagers/__init__.py:207, common.py:437; compiler/transpiler.py:347"],
   None, "call",
   [T("qiskit.compiler.transpile"), T("qiskit.transpile"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
   adapt="Use the default translation_method ('translator') or another plugin.")

bc("generate_preset_pass_manager no longer implicitly uses approximation_degree != 1.0 by default: the default changed from None to 1.0 in 1.0.0.",
   [RN + N + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml", "0.46.0 source: qiskit/transpiler/preset_passmanagers/__init__.py:86 (None); 1.0.0 :87 (1.0)"],
   "default_value_change", "call",
   [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
   argf={"omits": [{"name": "approximation_degree", "position": 14}]},
   adapt="Pass approximation_degree explicitly (for example approximation_degree=None to restore the old implicit behaviour, if that is wanted).")

bc("The preset pass managers (transpile and generate_preset_pass_manager) no longer insert barriers before final measurements in 1.0.0.",
   [RN + N + "add-filter-op-nodes-aa024a0f1058e4b7.yaml", "0.46.0 behaviour: barrier insertion in preset pass managers"],
   None, "call",
   [T("qiskit.compiler.transpile"), T("qiskit.transpile"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
   adapt="Insert your own barrier with qc.barrier() before measurements if you rely on it.")

bc("convert_to_target now adds delay instructions by default: the add_delay default changed from False to True in 1.0.0.",
   [RN + N + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "0.46.0 source: qiskit/providers/backend_compat.py:38; 1.0.0 :37"],
   "default_value_change", "call",
   [T("qiskit.providers.convert_to_target"), T("qiskit.providers.backend_compat.convert_to_target")],
   argf={"omits": [{"name": "add_delay", "position": 4}]},
   adapt="Pass add_delay=False explicitly to keep the old target.")

bc("convert_to_target now removes faulty instructions by default: the filter_faulty default changed from False to True in 1.0.0.",
   [RN + N + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "0.46.0 source: qiskit/providers/backend_compat.py:39; 1.0.0 :38"],
   "default_value_change", "call",
   [T("qiskit.providers.convert_to_target"), T("qiskit.providers.backend_compat.convert_to_target")],
   argf={"omits": [{"name": "filter_faulty", "position": 5}]},
   adapt="Pass filter_faulty=False explicitly to keep the old target.")

bc("qpy.dump writes QPY format version 11 by default in 1.0.0 (version 10 at 0.46.0). The new version= argument selects an older format.",
   [RN + N + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", RN + N + "add-qpy-version-flag-6bb1756e671fde55.yaml", "1.0.0 source: qiskit/qpy/common.py:23-24 (QPY_VERSION = 11, QPY_COMPATIBILITY_VERSION = 10); 0.46.0 common.py:23 (QPY_VERSION = 10)"],
   None, "call", [T("qiskit.qpy.dump")],
   adapt="Pass version=10 to qpy.dump to produce files that 0.46-era Qiskit can load (version 10 is the compatibility version in 1.0.0).")

# ---- H. Dropped in refinement: not locatable by attribute patterns ----------
bc("Clifford.__getitem__ and __setitem__ were removed in 1.0.0 (deprecated in 0.44); indexing a Clifford with cliff[i] is no longer supported.",
   [RN + N + "deprecate_clifford_indexing-5e3500301a696bdc.yaml", "0.46.0 source: qiskit/quantum_info/operators/symplectic/clifford.py:237, 247"],
   "method_removal", "reference", [T("qiskit.quantum_info.Clifford", "__getitem__", False), T("qiskit.quantum_info.Clifford", "__setitem__", False)],
   adapt="Index or iterate through the tableau attribute (cliff.tableau), per the release note.",
   info="Dropped in refinement: cliff[i] is subscript syntax, which attribute patterns cannot match, so this pattern would fire on nothing.", dropped=True)

bc("TwoQubitBasisDecomposer.__call__ no longer accepts the target= keyword alias (removed in 1.0.0, deprecated in 0.40).",
   [RN + N + "rollup-removals-ce8326ea90c0ad99.yaml", "0.46.0 source: qiskit/quantum_info/synthesis/two_qubit_decompose.py (alias); 1.0.0 synthesis/two_qubit/two_qubit_decompose.py:659"],
   "optional_param_removal", "call", [T("qiskit.synthesis.TwoQubitBasisDecomposer", "__call__", False)],
   adapt="Pass the unitary positionally or use the new name unitary=.",
   info="Dropped in refinement: the call is an instance call (decomposer(unitary, target=...)), which the attribute pattern cannot match.", dropped=True)

# ---- I. Environment -------------------------------------------------------
bc("psutil was removed as a dependency in 1.0.0 (also ply). The default number of processes used by parallel_map, transpile and PassManager.run changed as a consequence.",
   [RN + N + "psutil-dependancy-removed-bf5366f516d92378.yaml", "0.46.0 requirements.txt (psutil>=5, ply>=3.10); 1.0.0 requirements.txt (absent)"],
   None, "environment",
   adapt="Set num_processes=... on transpile / PassManager.run, or QISKIT_NUM_PROCS, if the process count matters.")

bc("rustworkx requirement raised to >=0.14.0 in 1.0.0 (0.46.0 required >=0.13.0).",
   [RN + N + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", "0.46.0 requirements.txt: rustworkx>=0.13.0; 1.0.0 requirements.txt: rustworkx>=0.14.0"],
   None, "environment",
   adapt="Install rustworkx>=0.14.0 in the client environment.")

bc("symengine is a hard requirement on all platforms in 1.0.0 (previously optional with a sympy fallback); the minimum is >=0.11.",
   [RN + N + "platform-support-f7f693aaf5dec044.yaml", RN + N + "symengine_1-c907ed541eeb9a02.yaml", "0.46.0 requirements.txt (conditional symengine); 1.0.0 requirements.txt (symengine>=0.11)"],
   None, "environment",
   adapt="Install symengine>=0.11; on platforms without wheels (i686 Linux, 32-bit Windows, s390x Linux) build it from source.")

bc("The published distribution is qiskit only from 1.0.0 (qiskit-terra is no longer published); packages that depend on qiskit-terra are incompatible with 1.0.",
   [RN + N + "platform-support-f7f693aaf5dec044.yaml", "0.46.0 source: qiskit/__init__.py:28-43 (qiskit-terra warnings)"],
   None, "environment",
   adapt="Depend on qiskit instead of qiskit-terra in pyproject, setup.py or requirements files.")

bc("Support for namespace extensions of the qiskit and qiskit.providers packages by external distributions was removed in 1.0.0 (deprecated in 0.44).",
   [RN + N + "remove-namespace-hooks-995bdb7515a9fe35.yaml"],
   None, "environment",
   adapt="Move packages that extend the qiskit namespace to their own top-level namespace.")

bc("Platform support changed in 1.0.0: i686 Linux and 32-bit Windows drop to Tier 3 on Python < 3.10, and the macOS minimum is 10.12 for the binary wheels.",
   [RN + N + "platform-support-f7f693aaf5dec044.yaml"],
   None, "environment",
   adapt="Build from source on the unsupported platforms, or move to a supported platform.")


# ---- J. Provider classes and the snapshot backends --------------------------
bc("The fake-provider classes FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeMumbaiFractionalCX, FakeQasmSimulator, FakeJob, FakeQobj and ConfigurableFakeBackend were removed in 1.0.0 (deprecated in 0.46).",
   [RN + N + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", RN + N + "remove-configfake-c009f3d28b4fa12b.yaml", "0.46.0 source: qiskit/providers/fake_provider/__init__.py:fake exports"],
   "class_removal", "reference",
   [T("qiskit.providers.fake_provider." + n) for n in ("FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeBackendV2", "FakeBackend5QV2", "FakeMumbaiFractionalCX", "FakeQasmSimulator", "FakeJob", "FakeQobj", "ConfigurableFakeBackend")],
   adapt="Use qiskit_ibm_runtime.fake_provider (external) for snapshot providers. For a generic backend use GenericBackendV2 (1.0.0); FakeBackend5QV2 -> GenericBackendV2(num_qubits=5), per the release note.",
   info="qiskit_ibm_runtime is external. GenericBackendV2 produces different values from the snapshot backends, so results need re-baselining.")

bc("The 90 snapshot fake backends (FakeAlmadenV2 ... FakeYorktownV2, FakeAlmaden ... FakeYorktown, incl. FakeSherbrooke and FakeGeneva) were removed in 1.0.0.",
   [RN + N + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "0.46.0 source: qiskit/providers/fake_provider/backends/__init__.py (90 names)"],
   "class_removal", "reference",
   [T("qiskit.providers.fake_provider." + n) for n in SNAPSHOT_BACKENDS],
   adapt="Use qiskit_ibm_runtime.fake_provider (external) for the same snapshot backends.",
   info="The external qiskit_ibm_runtime package is not in this clone; the per-backend replacement was not verified.")

bc("qiskit.providers.fake_provider.FakeOpenPulse2Q's BackendProperties and PulseDefaults were updated in 1.0.0 to be internally consistent and to add missing instructions; circuits compiled against the old models can differ.",
   [RN + N + "fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml", "1.0.0 source: qiskit/providers/fake_provider/fake_openpulse_2q.py"],
   None, "reference", [T("qiskit.providers.fake_provider.FakeOpenPulse2Q")],
   adapt="Re-transpile and re-check expected outputs; to reproduce 0.46 results, use 0.46.x or export the 0.46 compiled circuit with qpy.",
   dropped=False)

# ---- outputs ----------------------------------------------------------------
ORDER = ["Id", "Reference", "BC_description", "bc_type", "Changed_object",
         "Adaptation_method", "RequireInfo", "RequireInfoFlag"]


def shape(entry, new_id):
    out = {"Id": new_id}
    out.update({k: entry[k] for k in ORDER if k in entry and k != "Id"})
    return out


cand = []
final = []
for entry in candidates:
    dropped = entry.pop("_dropped", False)
    cand.append(shape(entry, len(cand)))
    if not dropped:
        final.append(shape(entry, len(final)))

(WORK / "bc_candidate_list.json").write_text(json.dumps({"breaking_changes": cand}, indent=2, ensure_ascii=False) + "\n")
(WORK / "bc_final_list.json").write_text(json.dumps({"breaking_changes": final}, indent=2, ensure_ascii=False) + "\n")
print("candidates", len(cand), "final", len(final), "dropped", len(cand) - len(final))
