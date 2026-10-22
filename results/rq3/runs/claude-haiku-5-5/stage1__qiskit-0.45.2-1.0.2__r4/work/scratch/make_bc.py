"""Build work/bc_final_list.json for qiskit 0.45.2 -> 1.0.2 (Stage 1).

Every entry was checked against the library clone at both tags (see the
Reference and BC_description fields). Member targets are written recall-first
with uncertain=true; the precision pass (locatorN.json) decides the `?` flags.
"""
import json
import pathlib

WORK = pathlib.Path(__file__).resolve().parents[1]
FAKE_REMOVED = [n.strip() for n in (WORK / "scratch/fake_removed.txt").read_text().split() if n.strip()]

ENTRIES = []


def tgt(fqn, member=None, uncertain=True):
    t = {"fqn": fqn}
    if member is not None:
        t["member"] = member
        t["uncertain"] = uncertain
    return t


def add(bc_type, otype, targets, desc, adapt, refs, flag=False, info="", argf=None):
    co = {"type": otype}
    if targets is not None:
        co["targets"] = targets
    if argf:
        co["argFilters"] = argf
    ENTRIES.append({
        "Id": len(ENTRIES),
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info,
    })


def members(fqns, names, uncertain=True):
    return [tgt(f, m, uncertain) for f in fqns for m in names]


N = "1.0.2"
OLD = "0.45.2"
QC = "qiskit.circuit.QuantumCircuit"

# ---------------------------------------------------------------- top level / aliases
add("alias_removal", "reference", [tgt("qiskit.execute"), tgt("qiskit.execute_function")],
    "qiskit.execute and the qiskit.execute_function module that defines it were removed. "
    f"Evidence: {OLD} qiskit/__init__.py:87 imports execute from qiskit.execute_function and "
    f"qiskit/execute_function.py exists at {OLD}; neither exists at {N}.",
    "Before: `from qiskit import execute; job = execute(circuit, backend)`. After (release note): "
    "`from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)`. "
    "Primitive form per the same note: `from qiskit.primitives import BackendSampler; job = BackendSampler(backend).run(circuit)`.",
    ["releasenotes/notes/1.0/remove-execute-699e9aca1662c174.yaml", "commit 1a027ac3a (#11565)"])

add("alias_removal", "reference", [tgt("qiskit.BasicAer"), tgt("qiskit.providers.basicaer")],
    "qiskit.BasicAer and the qiskit.providers.basicaer package were removed (deprecated in 0.46). "
    f"Evidence: {OLD} qiskit/__init__.py:81 imports BasicAer from qiskit.providers.basicaer; that package "
    f"(8 files) is absent at {N}, which has qiskit/providers/basic_provider instead. Its classes "
    "(BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy) go with it.",
    "Per the release-note table: provider -> `from qiskit.providers.basic_provider import BasicProvider; "
    "BasicProvider().get_backend('basic_simulator')` (no global instance); statevector -> "
    "`from qiskit.quantum_info import Statevector; Statevector(qc)`; unitary -> `Operator(qc).data`; "
    "qasm simulator -> `from qiskit.providers.basic_provider import BasicSimulator; BasicSimulator().run(qc).result()`.",
    ["releasenotes/notes/1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"])

add("alias_removal", "reference", [tgt("qiskit.Aer"), tgt("qiskit.providers.aer")],
    "qiskit.Aer (lazy AerWrapper) and the import redirect from qiskit.providers.aer* to qiskit_aer* were removed "
    f"(deprecated in 0.46). Evidence: {OLD} qiskit/__init__.py:189 `Aer = AerWrapper()` and the "
    "namespace.QiskitElementImport hook; neither exists at 1.0.2. qiskit/providers/aer is not in the "
    f"{OLD} tree; it resolved through the hook to qiskit-aer.",
    "Before: `from qiskit import Aer` or `from qiskit.providers.aer import AerSimulator`. "
    "After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (release note: a drop-in replacement).",
    ["releasenotes/notes/1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml", "commit bfc6b0dee (#11442)"],
    True, "qiskit_aer is a separate package outside library_repo; its exports were not verified here. "
    "Stage 2 must check the installed qiskit-aer version.")

add("alias_removal", "reference", [tgt("qiskit.IBMQ")],
    f"qiskit.IBMQ alias removed (deprecated in 0.40). Evidence: {OLD} qiskit/__init__.py:190 `IBMQ = IBMQWrapper()`; "
    f"no IBMQ binding in {N} qiskit/__init__.py.",
    "Migrate to the qiskit-ibm-provider package, following the migration guide linked from the release note "
    "(https://github.com/Qiskit/qiskit-ibm-provider/blob/stable/0.6/docs/tutorials/Migration_Guide_from_qiskit-ibmq-provider.ipynb).",
    ["releasenotes/notes/1.0/remove-ibmq-4bb57a04991da9af.yaml", "commit 6bcb17b2f (#11513)"],
    True, "The replacement lives in an external package and its guide was not fetched; replacement names not verified.")

add("alias_removal", "reference", [tgt("qiskit.__qiskit_version__")],
    f"qiskit.__qiskit_version__ removed (deprecated since 0.44). Evidence: {OLD} qiskit/__init__.py:94 "
    f"`__qiskit_version__ = QiskitVersion()`; absent at {N}.",
    "Before: `qiskit.__qiskit_version__`. After: `qiskit.__version__`.",
    ["releasenotes/notes/1.0/__qiskit_version__11305-bcf134513641462b.yaml", "commit b2a1f7544 (#11305)"])

# ---------------------------------------------------------------- packages removed outright
add("alias_removal", "reference", [tgt("qiskit.test")],
    f"The qiskit.test package (and the qiskit.test.mock import path) was removed; it was never public. "
    f"Evidence: {OLD} has 56 files under qiskit/test; {N} has none.",
    "No upstream replacement: the release note says to include the needed helpers in your own test harness. "
    "For mock backends see the fake_provider entry.",
    ["releasenotes/notes/1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml",
     "releasenotes/notes/1.0/remove-ibmq-4bb57a04991da9af.yaml (qiskit.test.mock)", "commits e0b435ec1 (#10998), 75c30e2d2 (#11445)"],
    True, "No upstream replacement. The mapping depends on how the client used qiskit.test.mock.")

add("alias_removal", "reference", [tgt("qiskit.tools")],
    f"The qiskit.tools package was removed except parallel_map, which moved to qiskit.utils.parallel_map. "
    f"This covers qiskit.tools.jupyter, .monitor, .visualization and .events. Evidence: {OLD} qiskit/tools has 21 files; "
    f"{N} has none; {N} qiskit/utils/__init__.py:73 `from .parallel import parallel_map`.",
    "Before: `from qiskit.tools.parallel_map import parallel_map` -> `from qiskit.utils import parallel_map`. "
    "`qiskit.tools.visualization` -> `qiskit.visualization`. `qiskit.tools.jupyter` / `qiskit.tools.monitor` -> "
    "`qiskit_ibm_provider.jupyter` for jupyter widgets; monitor has no listed replacement.",
    ["releasenotes/notes/1.0/remove-tools-2d13fc5ec1f45336.yaml", "releasenotes/notes/1.0/remove-ibmq-4bb57a04991da9af.yaml", "commit 109d6771f (#11515)"],
    True, "qiskit_ibm_provider.jupyter is external and not verified; no replacement is listed for tools.monitor.")

add("alias_removal", "reference", [tgt("qiskit.algorithms")],
    f"The qiskit.algorithms module was removed (deprecated in 0.44/0.45). Evidence: {OLD} has 161 files under "
    f"qiskit/algorithms; {N} has none.",
    "Install the standalone qiskit-algorithms package and import the same names from qiskit_algorithms (release note).",
    ["releasenotes/notes/1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", "commit 7ef954744 (#11086)"],
    True, "The replacement is in an external package outside library_repo; per-name mapping not verified.")

add("alias_removal", "reference", [tgt("qiskit.opflow")],
    f"The qiskit.opflow module was removed (deprecated in 0.44). Evidence: {OLD} has 72 files under qiskit/opflow; "
    f"{N} has none.",
    "Follow the Opflow migration guide linked from the release note (https://qisk.it/opflow_migration).",
    ["releasenotes/notes/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", "commit 20839da71 (#11111)"],
    True, "The migration guide was not fetched and the library clone has no per-class Opflow mapping.")

UTIL_MODULES = ["quantum_instance", "backend_utils", "mitigation", "measurement_error_mitigation", "run_circuits",
                "arithmetic", "circuit_utils", "entangler_map", "name_unnamed_args", "validation"]
add("alias_removal", "reference",
    [tgt("qiskit.utils.QuantumInstance"), tgt("qiskit.utils.algorithm_globals")] + [tgt(f"qiskit.utils.{m}") for m in UTIL_MODULES],
    "Algorithm and execution utilities were removed from qiskit.utils: QuantumInstance, algorithm_globals and the modules "
    "quantum_instance, backend_utils, mitigation, measurement_error_mitigation, run_circuits, arithmetic, circuit_utils, "
    f"entangler_map, name_unnamed_args, validation. Evidence: {OLD} qiskit/utils/__init__.py:62 and :82 export "
    f"QuantumInstance and algorithm_globals; each module exists at {OLD} and is absent at {N}.",
    "QuantumInstance: use primitives (release note: superseded by primitives). algorithm_globals and validation: "
    "qiskit_algorithms.utils (release note). The other modules have no mapping in the notes.",
    ["releasenotes/notes/1.0/remove-algorithm-utils-707648b69af439dc.yaml", "releasenotes/notes/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml",
     "commits ba5a1a62f (#11252), 20839da71 (#11111), 7f809a9ff (#11324)"],
    True, "qiskit_algorithms.utils is external and not verified. No replacement is listed for backend_utils, mitigation, "
    "measurement_error_mitigation, run_circuits, arithmetic, circuit_utils, entangler_map or name_unnamed_args.")

add("alias_removal", "reference", [tgt("qiskit.extensions")],
    f"The qiskit.extensions module was removed (deprecated in 0.46). It also held SingleQubitUnitary, Snapshot and "
    f"ExtensionError. Evidence: {OLD} has 6 files under qiskit/extensions; {N} has none.",
    "The gates are in qiskit.circuit.library (DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, "
    "UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate are exported at 1.0.2). SingleQubitUnitary -> "
    "library.UnitaryGate (release note). Snapshot -> Aer save instructions (release note).",
    ["releasenotes/notes/1.0/remove-extensions-ce520ba419c93c58.yaml", "commit 27761bdde (#11488)"],
    True, "Snapshot has no in-repo replacement (external Aer save instructions). MCGupDiag is not exported from "
    "qiskit.circuit.library at 1.0.2; its module path from the note was not verified.")

add("method_removal", "reference", members([QC], ["snapshot", "squ", "diagonal", "hamiltonian", "iso", "uc", "ucrx", "ucry", "ucrz"]),
    "The QuantumCircuit gate-builder methods from qiskit.extensions were removed: snapshot, squ, diagonal, hamiltonian, iso, uc, "
    f"ucrx, ucry, ucrz. Evidence: each `def` is in {OLD} qiskit/circuit/quantumcircuit.py and absent from {N}.",
    "Append the instruction instead (release note): e.g. `qc.append(UnitaryGate(...), qargs)` for squ, "
    "`qc.append(UCRXGate(...), qargs)` for ucrx.",
    ["releasenotes/notes/1.0/remove-extensions-ce520ba419c93c58.yaml", "commit 27761bdde (#11488)"],
    True, "The argument mapping from each removed method to its gate constructor is not in the notes; verify per call site.")

add("method_removal", "reference", members([QC], ["cnot", "toffoli", "fredkin", "mct", "i"]),
    f"Deprecated duplicate QuantumCircuit methods were removed: cnot, toffoli, fredkin, mct, i. Evidence: each `def` is in "
    f"{OLD} quantumcircuit.py and absent from {N}.",
    "Before -> After (release note): cnot -> cx, toffoli -> ccx, fredkin -> cswap, mct -> mcx, i -> id.",
    ["releasenotes/notes/1.0/remove-extensions-ce520ba419c93c58.yaml", "commit 27761bdde (#11488)"])

add("method_removal", "reference", [tgt(QC, "bind_parameters")],
    f"QuantumCircuit.bind_parameters removed (deprecated in 0.45). Evidence: def in {OLD} quantumcircuit.py; absent at {N}.",
    "Before: `qc.bind_parameters(values)`. After: `qc.assign_parameters(values)` (drop-in with its defaults; release note).",
    ["releasenotes/notes/1.0/remove-bind-parameters-13da38072c28a881.yaml", "commit 238f38a52 (#11434)"])

add("method_removal", "reference",
    [tgt(QC, "qasm"), tgt("qiskit.circuit.Instruction", "qasm"),
     tgt("qiskit.circuit.QuantumRegister", "qasm"), tgt("qiskit.circuit.ClassicalRegister", "qasm")],
    f"OpenQASM 2 export methods removed: QuantumCircuit.qasm(), Instruction.qasm(), and qasm() on QuantumRegister and "
    f"ClassicalRegister. Evidence: defs at {OLD} quantumcircuit.py:1597, instruction.py:528, quantumregister.py:70, "
    f"classicalregister.py:69; none at {N}.",
    "QuantumCircuit.qasm(): `qiskit.qasm2.dump(circuit, f)` or `qiskit.qasm2.dumps(circuit)` (both exist at 1.0.2). "
    "Instruction.qasm(): export a complete QuantumCircuit with qasm2 (release note). Registers: no replacement needed "
    "(internal detail of the old exporter).",
    ["releasenotes/notes/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "releasenotes/notes/1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml",
     "releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml", "commit c4a9f75cf (#11538)"],
    True, "qc.qasm(formatted=True) (pygments output) has no in-repo replacement (external openqasm-pygments per the note).")

add("method_removal", "reference", [tgt("qiskit.quantum_info.Clifford", "__getitem__", False), tgt("qiskit.quantum_info.Clifford", "__setitem__", False)],
    f"Clifford indexing magic methods removed (deprecated in 0.44): __getitem__ and __setitem__. Evidence: "
    f"qiskit/quantum_info/operators/symplectic/clifford.py:236 and :245 at {OLD}; absent at {N}.",
    "Index or iterate through the Clifford.tableau attribute (release note).",
    ["releasenotes/notes/1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml", "commit 703903799"],
    True, "Subscript syntax (cliff[i]) is not an attribute reference, so the locator's ref pattern cannot see it. "
    "Stage 2 must search subscripts on Clifford objects by hand.")

add("field_removal", "reference",
    members(["qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit"], ["register", "index"]),
    f"The Bit.register and Bit.index properties were removed, and so are the same attributes on Qubit and Clbit. Evidence: "
    f"properties at {OLD} qiskit/circuit/bit.py:73 and :96; {N} bit.py defines neither.",
    "Before: `bit.index` / `bit.register`. After: `qc.find_bit(bit)` returns the index and the containing registers "
    "(release note; find_bit exists at 1.0.2 quantumcircuit.py).",
    ["releasenotes/notes/1.0/fixes_10744-83e5f33f5db74a22.yaml", "commit 9439c8fb1 (#10996)"])

add("field_removal", "reference", [tgt("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits")],
    f"The deprecated IntegerComparator.num_ancilla_qubits property was removed. Evidence: property at {OLD} "
    f"qiskit/circuit/library/arithmetic/integer_comparator.py:104; absent at {N}.",
    "Before: `cmp.num_ancilla_qubits`. After: the `num_ancilla` attribute per the release note.",
    ["releasenotes/notes/1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "commit 7f6d43794 (#11306)"],
    True, "The name is inconsistent: the release note says `num_ancilla`, the 0.45.2 deprecation message says `num_ancillas`, "
    "and a grep of the 1.0.2 library found no `def num_ancillas`. Stage 2 must confirm the attribute at 1.0.2.")

add("field_removal", "reference",
    members(["qiskit.circuit.Register", "qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister"], ["name_format"], False),
    f"Register.name_format was removed (deprecated in 0.40). Evidence: `name_format = _NameFormat()` at {OLD} "
    f"qiskit/circuit/register.py:56; absent at {N}.",
    "No replacement: register names are no longer restricted, so delete the use (release note).",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml"])

add(None, "write", [tgt(QC, "metadata")],
    f"Setting QuantumCircuit.metadata to None is no longer accepted. Evidence: {OLD} quantumcircuit.py:476-485 converts None "
    f"to {{}} with a DeprecationWarning; {N} quantumcircuit.py:470-474 raises TypeError for any non-dict value.",
    "Before: `qc.metadata = None`. After: `qc.metadata = {}` (release note).",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml"])

add("method_removal", "reference", [tgt(QC, "extension_lib", False)],
    f"QuantumCircuit.extension_lib (classmethod) was removed (deprecated in 0.45). Evidence: {OLD} quantumcircuit.py:361; "
    f"absent at {N}. The note also lists a `header` attribute; no such attribute was located in the {OLD} quantumcircuit.py, "
    "so it is not recorded.",
    "No replacement: the note calls these internal details of the old OpenQASM 2 exporter that are no longer used.",
    ["releasenotes/notes/1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", "commit b5c4da338 (#11577)"])

add("field_removal", "reference", [tgt("qiskit.transpiler.Target", "aquire_alignment")],
    f"The deprecated Target.aquire_alignment alias (property and setter) was removed. Evidence: alias at {OLD} "
    f"qiskit/transpiler/target.py:1148-1166; {N} keeps Target.acquire_alignment.",
    "Before: `target.aquire_alignment`. After: `target.acquire_alignment`.",
    ["releasenotes/notes/1.0/deprecate_aquire_alignment-28f64480ed838328.yaml", "commit fc567f088 (#11553)"])

add("alias_removal", "reference",
    [tgt("qiskit.circuit.Int1"), tgt("qiskit.circuit.Int2"), tgt("qiskit.circuit.BooleanFunction"),
     tgt("qiskit.circuit.classical_function"), tgt("qiskit.circuit.BooleanExpression")],
    f"Classical-function names are no longer importable from qiskit.circuit (Int1, Int2, BooleanFunction, classical_function, "
    f"BooleanExpression). Evidence: lazy mapping at {OLD} qiskit/circuit/__init__.py:423-426; no such names in {N} "
    "qiskit/circuit/__init__.py.",
    "Before: `from qiskit.circuit import Int1`. After: `from qiskit.circuit.classicalfunction.types import Int1, Int2` and "
    "`from qiskit.circuit.classicalfunction import classical_function` (1.0.2 docs use these paths; release note: import from "
    "qiskit.circuit.classicalfunction, which requires tweedledum).",
    ["releasenotes/notes/1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml", "commit 654a53051 (#11486)"],
    True, "BooleanFunction and BooleanExpression new import paths were not verified in the 1.0.2 classicalfunction package.")

add("alias_removal", "reference", [tgt("qiskit.circuit.qpy_serialization")],
    f"The qiskit.circuit.qpy_serialization module was removed. Evidence: qiskit/circuit/qpy_serialization.py exists at {OLD}; "
    f"absent at {N}.",
    "Before: `from qiskit.circuit import qpy_serialization`. After: `from qiskit import qpy` (release note: use qiskit.qpy).",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml"])

add("alias_removal", "reference",
    [tgt("qiskit.transpiler.passes.scheduling.calibration_creators"), tgt("qiskit.transpiler.passes.scheduling.rzx_templates")],
    f"Import paths qiskit.transpiler.passes.scheduling.calibration_creators and .rzx_templates were removed. Evidence: "
    f"both modules exist at {OLD} and are absent at {N}.",
    "Import from the package instead: `from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho` "
    "and `from qiskit.transpiler.passes import rzx_templates` (both exported at 1.0.2).",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml"])

# ---------------------------------------------------------------- transpiler / passes
add("class_removal", "reference",
    [tgt("qiskit.transpiler.passes.Unroller"), tgt("qiskit.transpiler.passes.basis.Unroller"),
     tgt("qiskit.transpiler.passes.basis.unroller.Unroller")],
    f"The Unroller pass was removed (deprecated in 0.45). Evidence: exported at {OLD} qiskit/transpiler/passes/__init__.py:62 and "
    f"via basis/unroller.py; absent at {N}.",
    "Before: `PassManager([Unroller(basis_gates)])`. After (release note; the note's example omits a comma, fixed here):\n"
    "```\nfrom qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib\n"
    "from qiskit.transpiler import PassManager\nfrom qiskit.transpiler.passes import BasisTranslator, UnrollCustomDefinitions\n"
    "pm = PassManager([\n    UnrollCustomDefinitions(std_eqlib, basis_gates),\n    BasisTranslator(std_eqlib, basis_gates),\n])\n"
    "translated = pm.run(circuit)\n```",
    ["releasenotes/notes/1.0/remove-deprecated-unroller-4693330708c681e0.yaml", "commit cfb13c98b (#11581)"])

add("class_removal", "reference",
    [tgt("qiskit.transpiler.passes.NoiseAdaptiveLayout"), tgt("qiskit.transpiler.passes.layout.NoiseAdaptiveLayout"),
     tgt("qiskit.transpiler.passes.layout.noise_adaptive_layout.NoiseAdaptiveLayout")],
    f"The NoiseAdaptiveLayout pass was removed (deprecated in 0.46), along with the layout_method plugin 'noise_adaptive'. "
    f"Evidence: {OLD} qiskit/transpiler/passes/layout/noise_adaptive_layout.py; absent at {N}.",
    "Release note: largely superseded by VF2Layout and VF2PostLayout, which set a layout from the backend's noise "
    "characteristics. No argument-level mapping is given.",
    ["releasenotes/notes/1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", "commit ea4f6be0e (#11400)"],
    True, "Not a drop-in replacement; the mapping depends on how the client configured the pass.")

add("class_removal", "reference",
    [tgt("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"), tgt("qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule"),
     tgt("qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule.CrosstalkAdaptiveSchedule")],
    f"The CrosstalkAdaptiveSchedule pass was removed (deprecated in 0.46). Evidence: {OLD} "
    f"qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py; absent at {N}.",
    "No replacement. The release note says the pass depended on custom BackendProperties fields that no backend sets; "
    "the 0.46.x source is the only copy if it is needed.",
    ["releasenotes/notes/1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", "commit ea4f6be0e (#11400)"],
    True, "No upstream replacement.")

add("class_removal", "reference",
    [tgt("qiskit.transpiler.passes.LinearFunctionsSynthesis"), tgt("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"),
     tgt("qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis")],
    f"The LinearFunctionsSynthesis pass was removed (deprecated in 0.40). Evidence: {OLD} "
    f"qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py; absent at {N}.",
    "Use HighLevelSynthesis (release note: the pass was a thin wrapper around it; HighLevelSynthesis is exported from "
    "qiskit.transpiler.passes at 1.0.2).",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
    True, "The note gives no mapping from the pass's arguments to HighLevelSynthesis configuration.")

add("alias_removal", "reference", [tgt("qiskit.transpiler.synthesis")],
    f"The qiskit.transpiler.synthesis module was removed; its objects moved (deprecated in 0.46). Evidence: 15 files at {OLD}; "
    f"none at {N}.",
    "Per the release note: qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> "
    "qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin, verified at 1.0.2 aqc_plugin.py:29); graysynth -> "
    "qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh (all exported at 1.0.2).",
    ["releasenotes/notes/1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml", "commit 1c20b8420 (#11570)"])

add("alias_removal", "reference", [tgt("qiskit.quantum_info.synthesis")],
    f"The qiskit.quantum_info.synthesis module was removed (deprecated in 0.46). Evidence: present at {OLD}; absent at {N}.",
    "Per the release note: OneQubitEulerDecomposer and TwoQubitBasisDecomposer -> qiskit.synthesis (exported there at 1.0.2); "
    "XXDecomposer and two_qubit_cnot_decompose -> qiskit.synthesis (exported there). The note names qiskit.synthesis.two_qubits, "
    "which is not a directory at 1.0.2 (the module is qiskit/synthesis/two_qubit), so import from qiskit.synthesis.",
    ["releasenotes/notes/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml", "commit 53581108f (#11592)"],
    True, "The note's module path qiskit.synthesis.two_qubits does not exist at 1.0.2; the top-level export was used instead.")

add("alias_removal", "reference",
    [tgt("qiskit.quantum_info.OneQubitEulerDecomposer"), tgt("qiskit.quantum_info.TwoQubitBasisDecomposer"),
     tgt("qiskit.quantum_info.XXDecomposer"), tgt("qiskit.quantum_info.two_qubit_cnot_decompose"),
     tgt("qiskit.quantum_info.decompose_clifford")],
    f"Top-level names exported by qiskit.quantum_info were removed with the synthesis module: OneQubitEulerDecomposer, "
    f"TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, decompose_clifford. Evidence: exported in "
    f"{OLD} qiskit/quantum_info/__init__.py; not exported at {N}.",
    "decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> "
    "qiskit.synthesis.synth_cnotdihedral_full (both exported at 1.0.2). Moved classes: import from qiskit.synthesis.",
    ["releasenotes/notes/1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", "releasenotes/notes/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml"])

add("method_removal", "reference", [tgt("qiskit.converters.ast_to_dag")],
    f"qiskit.converters.ast_to_dag was removed (deprecated in 0.46). Evidence: def at {OLD} qiskit/converters/ast_to_dag.py:31; "
    f"absent at {N}.",
    "Before: `ast_to_dag(ast)`. After: `QuantumCircuit.from_qasm_str` or `from_qasm_file`, then `circuit_to_dag` (release note).",
    ["releasenotes/notes/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "commit 2e640b2ba (#11308)"])

add("alias_removal", "reference", [tgt("qiskit.qasm")],
    f"The legacy OpenQASM 2 parser in qiskit.qasm was removed (deprecated in 0.46). Evidence: 38 files at {OLD}; at {N} the "
    "directory holds only libs/*.inc data files and no Python package, so names imported from qiskit.qasm no longer resolve. "
    "A bare `import qiskit.qasm` may still succeed as a namespace package.",
    "Use qiskit.qasm2 (release note): load/loads to parse, dump/dumps to export (both exist at 1.0.2).",
    ["releasenotes/notes/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "commit 2e640b2ba (#11308)"])

add("method_removal", "reference", [tgt("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
    f"get_vf2_call_limit was removed (deprecated in 0.25). Evidence: def at {OLD} "
    f"qiskit/transpiler/preset_passmanagers/common.py:586; absent at {N}.",
    "Before: `get_vf2_call_limit(...)`. After: `get_vf2_limits(...)` (release note; exists at 1.0.2 common.py).",
    ["releasenotes/notes/1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml", "commit f06b9a477 (#11540)"])

add("method_removal", "reference",
    [tgt("qiskit.passmanager.ConditionalController", "append"), tgt("qiskit.passmanager.DoWhileController", "append"),
     tgt("qiskit.passmanager.FlowControllerLinear", "append")],
    f"The append() methods of the built-in flow controllers were removed: ConditionalController, DoWhileController and "
    f"FlowControllerLinear. Evidence: append defs at {OLD} qiskit/passmanager/flow_controllers.py:52, :108, :168; none at {N}.",
    "The task pipeline is frozen and must be passed to the constructor (release note): "
    "`ConditionalController(DoWhileController(my_pass, do_while=f), condition=g)`.",
    ["releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1 (#11448)"])

add("method_removal", "reference",
    [tgt("qiskit.transpiler.PassManager", "passes"), tgt("qiskit.transpiler.StagedPassManager", "passes")],
    f"PassManager.passes and StagedPassManager.passes were removed. Evidence: defs at {OLD} qiskit/transpiler/passmanager.py:323 "
    f"and :523; absent at {N}.",
    "Before: `pm.passes()`. After: `pm.to_flow_controller().tasks` (release note; returns the linearized task tuple).",
    ["releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1 (#11448)"])

add("optional_param_removal", "call",
    [tgt("qiskit.transpiler.PassManager", "append"), tgt("qiskit.transpiler.StagedPassManager", "append")],
    f"PassManager.append no longer takes max_iteration or flow-controller keyword arguments (condition, do_while). Evidence: "
    f"{OLD} qiskit/transpiler/passmanager.py:112 `append(passes, max_iteration=None, **flow_controller_conditions)`; "
    f"{N} qiskit/transpiler/passmanager.py:99 `append(passes)`. The max_iteration argument is also removed from replace().",
    "Before: `pm.append(p, condition=c, do_while=d)`. After: explicit controllers, e.g. "
    "`pm.append(ConditionalController(DoWhileController(p, do_while=d), condition=c))` (release note).",
    ["releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1 (#11448)"],
    True, "argFilters cannot express 'any of these keywords', so the call pattern is broad. Stage 2 must check calls for condition=, "
    "do_while= and max_iteration= (and positional max_iteration).")

add("class_removal", "reference",
    [tgt("qiskit.passmanager.flow_controllers.FlowController")],
    f"The FlowController base class was removed (deprecated in 0.46). Evidence: class at {OLD} qiskit/passmanager/flow_controllers.py; "
    f"absent at {N}.",
    "No replacement is listed in the release notes; subclasses should be restructured around the 1.0 controllers.",
    ["releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1 (#11448)"],
    True, "No replacement in the notes; the migration depends on the client's subclass.")

add("alias_removal", "reference", [tgt("qiskit.transpiler.fencedobjs"), tgt("qiskit.transpiler.runningpassmanager")],
    f"The fencedobjs and runningpassmanager modules were removed (deprecated in 0.46). Evidence: both exist at {OLD} and are absent at {N}.",
    "The release note gives no replacement for these modules.",
    ["releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1 (#11448)"],
    True, "No replacement in the notes.")

add(None, "call",
    [tgt("qiskit.dagcircuit.DAGCircuit", "apply_operation_back"), tgt("qiskit.dagcircuit.DAGCircuit", "apply_operation_front")],
    f"DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs or cargs. Evidence: {OLD} "
    f"qiskit/dagcircuit/dagcircuit.py:660-668 maps None to () with a warning; {N} dagcircuit.py converts with tuple(qargs), so None fails.",
    "Pass an empty tuple `()` for an empty argument (release note).",
    ["releasenotes/notes/1.0/remove-dag-none-be220777dc246803.yaml", "commit 81e5ddd3e (#11190)"],
    True, "The break depends on the argument value, which the call pattern cannot see. Stage 2 must check qargs/cargs values.")

add("optional_param_removal", "call",
    [tgt("qiskit.quantum_info.TwoQubitBasisDecomposer", "__call__", False),
     tgt("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitBasisDecomposer", "__call__", False)],
    f"The `target` keyword alias of TwoQubitBasisDecomposer.__call__ was removed. Evidence: {OLD} "
    f"qiskit/quantum_info/synthesis/two_qubit_decompose.py:1089 `@deprecate_arg(\"target\", new_alias=\"unitary\")`; "
    f"{N} qiskit/synthesis/two_qubit/two_qubit_decompose.py:1150 `__call__(self, unitary, basis_fidelity=None, ...)` has no target.",
    "Pass the argument as `unitary` or positionally (release note).",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
    True, "The locator matches the `.__call__` attribute; direct calls on a decomposer instance may not match. Stage 2 must search direct calls too.",
    argf={"keywords": ["target"]})

add(None, "write",
    members(["qiskit.circuit.Measure", "qiskit.circuit.Reset"], ["label", "duration", "unit", "condition"]),
    f"Measure and Reset became singleton instructions, so their label, duration, unit and condition cannot be written on the "
    f"default instance. Evidence: `class Measure(Instruction)` at {OLD} qiskit/circuit/measure.py:21 and `class Reset(Instruction)` "
    f"at reset.py:20; `class Measure(SingletonInstruction)` at {N} measure.py:21 and `class Reset(SingletonInstruction)` at reset.py:20. "
    "The 1.0.2 singleton docs say attribute writes on singleton instances raise TypeError.",
    "Create a mutable instance with keyword arguments (e.g. `Measure(label=...)`) or call `.to_mutable()`; use "
    "Instruction.c_if for conditions (release note).",
    ["releasenotes/notes/1.0/singletonize-instructions-78723f68cd0ac03f.yaml"],
    True, "Which write sites hit singleton instances is only known at runtime; the locator reports writes on traced receivers only.")

# ---------------------------------------------------------------- pulse
add("class_removal", "reference",
    [tgt("qiskit.pulse.Call"), tgt("qiskit.pulse.instructions.Call"), tgt("qiskit.pulse.instructions.call")],
    f"The Call pulse instruction class was removed (deprecated in 0.46). Evidence: exported at {OLD} qiskit/pulse/__init__.py:139 and "
    f"qiskit/pulse/instructions/__init__.py:63; instructions/call.py absent at {N}. The pulse.call builder function is a different API and still exists.",
    "No alternative pulse instruction is provided (release note).",
    ["releasenotes/notes/1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", "commit 0a860fd96 (#11537)"],
    True, "No upstream replacement; the note says none is provided.")

add("class_removal", "reference",
    [tgt("qiskit.pulse.library.ParametricPulse"), tgt("qiskit.pulse.ParametricPulse"), tgt("qiskit.pulse.library.parametric_pulses")],
    f"ParametricPulse and its subclasses were removed (deprecated in 0.39). Evidence: class at {OLD} "
    f"qiskit/pulse/library/parametric_pulses.py:54 (subclasses Gaussian :121, GaussianSquare :207, Drag :381, Constant :534, ...); "
    f"the module is absent at {N}. Names such as Gaussian and Drag still exist at {N} as SymbolicPulse classes, which are different "
    "classes, so code that depends on the ParametricPulse base or its old attributes breaks.",
    "Use SymbolicPulse (release note). The mapping of constructor and attribute use per class is not in the notes.",
    ["releasenotes/notes/1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", "commit ac7aca32f (#11024)"],
    True, "The note gives no per-class mapping to SymbolicPulse subclasses.")

add("alias_removal", "reference",
    [tgt("qiskit.pulse.library.discrete")] + [tgt(f"qiskit.pulse.library.{n}") for n in
     ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv",
      "sech", "sech_deriv", "gaussian_square", "drag"]],
    f"The discrete pulse library (qiskit.pulse.library.discrete and its 13 functions exported from qiskit.pulse.library) was removed "
    f"(deprecated in 0.46). Evidence: discrete.py and the import block at {OLD} qiskit/pulse/library/__init__.py:100-114; absent at {N}.",
    "Each removed pulse has a SymbolicPulse counterpart (release note).",
    ["releasenotes/notes/1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml", "commit f453b11cb (#11277)"],
    True, "The note gives no function-by-function mapping; the 0.46 release notes it cites were not in the clone.")

add("method_removal", "reference",
    [tgt("qiskit.pulse.ScheduleBlock", "scoped_parameters"), tgt("qiskit.pulse.ScheduleBlock", "search_parameters"),
     tgt("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters"), tgt("qiskit.pulse.schedule.ScheduleBlock", "search_parameters")],
    f"ScheduleBlock.scoped_parameters and search_parameters were removed. Evidence: methods at {OLD} qiskit/pulse/schedule.py:1228 "
    f"and :1626; absent at {N} schedule.py.",
    "Use ScheduleBlock.parameters; to tell which subroutine a parameter is used in, iterate ScheduleBlock.references and compare with "
    "the subroutines' parameters (release note).",
    ["releasenotes/notes/1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "commit 58188defd (#11692)"],
    True, "The replacement returns plain Parameter sets, not the scoped objects; the per-subroutine mapping is only partial.")

add("method_removal", "reference",
    [tgt(f"qiskit.pulse.builder.{n}") for n in
     ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings",
      "transpiler_settings", "circuit_scheduler_settings"]],
    f"Legacy circuit-in-pulse builder functions were removed (deprecated in 0.46): call_gate, cx, u1, u2, u3, x, "
    f"active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings. Evidence: defs at "
    f"{OLD} qiskit/pulse/builder.py; none of them at {N} qiskit/pulse/builder.py (build and call remain).",
    "Build the schedule as a pulse schedule. Release-note example: `sched = schedule(transpile(qc, backend), backend)` or "
    "`sched = backend.target['x'][(0,)].calibration`, then `with pulse.build(backend) as s: pulse.call(sched)`.",
    ["releasenotes/notes/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "commit ace6ba6f6 (#11191)"],
    True, "The note gives a pattern, not a one-to-one mapping for cx, u1, u2, u3, x or the settings helpers.")

add("optional_param_removal", "call", [tgt("qiskit.pulse.builder.build"), tgt("qiskit.pulse.build")],
    f"The default_transpiler_settings argument of pulse.builder.build was removed (deprecated in 0.46). Evidence: parameter at {OLD} "
    f"qiskit/pulse/builder.py:945-955; absent from the {N} build() signature.",
    "Drop the keyword; use the pulse-level calibrations described in the builder entry (release note).",
    ["releasenotes/notes/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "commit ace6ba6f6 (#11191)"],
    True, "No upstream mapping for the removed setting.",
    argf={"keywords": ["default_transpiler_settings"]})

add("optional_param_removal", "call", [tgt("qiskit.pulse.builder.build"), tgt("qiskit.pulse.build")],
    f"The default_circuit_scheduler_settings argument of pulse.builder.build was removed (deprecated in 0.46). Evidence: parameter at {OLD} "
    f"qiskit/pulse/builder.py:945-955; absent from the {N} build() signature.",
    "Drop the keyword; use the pulse-level calibrations described in the builder entry (release note).",
    ["releasenotes/notes/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "commit ace6ba6f6 (#11191)"],
    True, "No upstream mapping for the removed setting.",
    argf={"keywords": ["default_circuit_scheduler_settings"]})

add("base_class_removal", "subclass", [tgt("qiskit.primitives.primitive_job.PrimitiveJob")],
    f"PrimitiveJob no longer inherits from JobV1; it inherits the new BasePrimitiveJob. PrimitiveJob is not exported from "
    f"qiskit.primitives at {OLD}, so the old path is the module path. Evidence: `class PrimitiveJob(JobV1, Generic[T])` "
    f"at {OLD} qiskit/primitives/primitive_job.py:27; `class PrimitiveJob(BasePrimitiveJob[ResultT, JobStatus])` at {N} primitive_job.py:25.",
    "Code that subclasses PrimitiveJob, or checks isinstance(job, JobV1), must use BasePrimitiveJob (release note adds it as the abstract job class).",
    ["releasenotes/notes/1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml", "commit 1f8a40f6c (#11552)"],
    True, "The note gives no migration beyond the base-class change; the JobV1 methods it provided are gone too.")

add("method_removal", "reference",
    [tgt("qiskit.primitives.primitive_job.PrimitiveJob", "submit"),
     tgt("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state")],
    f"PrimitiveJob.submit and PrimitiveJob.wait_for_final_state were removed (deprecated in 0.46). Evidence: submit defined at {OLD} "
    f"qiskit/primitives/primitive_job.py:44 and wait_for_final_state inherited from JobV1 (qiskit/providers/job.py:89); neither "
    f"is defined on PrimitiveJob at {N}.",
    "No public replacement: the release note says these were not intended to be public.",
    ["releasenotes/notes/1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml", "commit 6141d74b3 (#11576)"],
    True, "No public replacement. Stage 2 should check which job-status methods BasePrimitiveJob provides at 1.0.2 (not verified).")

ESTIMATORS = ["qiskit.primitives.BaseEstimator", "qiskit.primitives.BaseEstimatorV1",
              "qiskit.primitives.Estimator", "qiskit.primitives.BackendEstimator"]
SAMPLERS = ["qiskit.primitives.BaseSampler", "qiskit.primitives.BaseSamplerV1",
            "qiskit.primitives.Sampler", "qiskit.primitives.BackendSampler"]
add("field_removal", "reference", members(ESTIMATORS, ["circuits", "observables", "parameters"]),
    f"The legacy estimator attributes circuits, observables and parameters were removed (deprecated in 0.46). Evidence: properties at "
    f"{OLD} qiskit/primitives/base/base_estimator.py:233, :242, :251; absent at {N}. Estimator and BackendEstimator subclass BaseEstimator at both tags.",
    "No replacement property. Keep such values as attributes of your own subclass, which the 0.46 deprecation advised.",
    ["releasenotes/notes/1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml (deprecations_primitives)", "commits 60de2972f (#11051), 6141d74b3 (#11576)"],
    True, "No upstream replacement is given.")

add("field_removal", "reference", members(SAMPLERS, ["circuits", "parameters"]),
    f"The legacy sampler attributes circuits and parameters were removed (deprecated in 0.46). Evidence: properties at {OLD} "
    f"qiskit/primitives/base/base_sampler.py:183 and :192; absent at {N}.",
    "No replacement property. Keep such values as attributes of your own subclass.",
    ["releasenotes/notes/1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml (deprecations_primitives)", "commits 60de2972f (#11051), 6141d74b3 (#11576)"],
    True, "No upstream replacement is given.")

add(None, "call", members(ESTIMATORS, ["run"]),
    "Estimator.run no longer accepts a PauliList as an observable: the observable conversion in qiskit/primitives/utils.py now raises "
    f"QiskitError where {OLD} warned. Evidence: commit de7a0b1e9 diff of qiskit/primitives/utils.py; {N} imports QiskitError there.",
    "Before: `estimator.run(circuits, pauli_list)`. After: `estimator.run(circuits, SparsePauliOp(pauli_list))` (release note).",
    ["releasenotes/notes/1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml", "commits de7a0b1e9 (#11521), 34773f348 (#11055)"],
    True, "The call site does not show the observable's type; Stage 2 must check the argument types.")

add(None, "call", [tgt("qiskit.providers.backend_compat.convert_to_target")],
    f"convert_to_target now adds delay instructions and removes faulty instructions by default. Evidence: "
    f"add_delay and filter_faulty default False at {OLD} qiskit/providers/backend_compat.py:38-39 and True at {N} :37-38.",
    "Pass `add_delay=False, filter_faulty=False` to keep the 0.45 behaviour.",
    ["releasenotes/notes/1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"])

# ---------------------------------------------------------------- qpy / transpile / visualization defaults
add("default_value_change", "call", [tgt("qiskit.qpy.dump"), tgt("qiskit.qpy.interface.dump")],
    f"qpy.dump now defaults use_symengine to True (was False). Evidence: `use_symengine=False` at {OLD} qiskit/qpy/interface.py:74-79 and "
    f"`use_symengine: bool = True` at {N} qiskit/qpy/interface.py:76-82.",
    "Pass `use_symengine=False` explicitly to keep the 0.45 default (symengine is now required; see the environment entries).",
    ["qiskit/qpy/interface.py (0.45.2 vs 1.0.2)"],
    argf={"omits": [{"name": "use_symengine", "position": 3}]})

add(None, "call", [tgt("qiskit.qpy.dump"), tgt("qiskit.qpy.interface.dump")],
    f"qpy.dump writes QPY format version 11 by default; the default version constant moved from 10 to 11, and dump gained a version "
    f"argument defaulting to it. Evidence: QPY_VERSION = 10 at {OLD} qiskit/qpy/common.py:23 and 11 at {N} common.py:23; "
    f"{N} qiskit/qpy/interface.py:81 `version: int = common.QPY_VERSION`.",
    "Pass `version=10` if older readers must load the output (whether 10 is still accepted at 1.0.2 was not verified).",
    ["releasenotes/notes/1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml (upgrade_qpy)"],
    True, "Whether version=10 is still accepted at 1.0.2 was not verified; readers of QPY 11 are outside this repo.")

add("default_value_change", "call", [tgt("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"), tgt("qiskit.transpiler.generate_preset_pass_manager")],
    f"generate_preset_pass_manager's approximation_degree default changed from None to 1.0 (the implicit approximation is disabled). "
    f"Evidence: `approximation_degree=None` at {OLD} qiskit/transpiler/preset_passmanagers/__init__.py:86 and `approximation_degree=1.0` at {N} :87.",
    "Pass approximation_degree explicitly, choosing the value deliberately.",
    ["releasenotes/notes/1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml"],
    True, "Whether approximation_degree=None in 1.0.2 reproduces the 0.45 behaviour was not verified.",
    argf={"omits": [{"name": "approximation_degree", "position": 14}]})

add(None, "call", [tgt("qiskit.visualization.circuit_drawer"), tgt("qiskit.circuit.QuantumCircuit", "draw")],
    f"The default circuit drawing style changed to 'iqp' when no style is given. Evidence: style=None in both signatures "
    f"({OLD} circuit_visualization.py:52; {N} :59) but the default style documented at {N} :113 is 'iqp'; the 0.45 default came from "
    f"the circuit_mpl_style configuration (:103).",
    "Pass `style=` explicitly to keep the look you had (release note: IQP is the new default).",
    ["releasenotes/notes/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml"],
    True, "The style name that reproduces the 0.45 default is not stated in the notes; the default also depends on user configuration.",
    argf={"omits": [{"name": "style", "position": 3}]})

# ---------------------------------------------------------------- qobj converters
QOBJ_TO = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency",
           "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]
QOBJ_FROM = ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
             "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]
add("method_removal", "reference",
    members(["qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"], QOBJ_TO) +
    members(["qiskit.qobj.converters.QobjToInstructionConverter", "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"], QOBJ_FROM),
    f"Deprecated public conversion methods were removed from InstructionToQobjConverter and QobjToInstructionConverter (deprecated in 0.46). "
    f"Evidence: the methods are defined at {OLD} qiskit/qobj/converters/pulse_instruction.py; only protected _convert_acquire remains at {N}.",
    "Call the converter instance itself: the single remaining entry point is calling the class as a function (release note).",
    ["releasenotes/notes/1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "commit 506098965 (#11410)"])

# ---------------------------------------------------------------- pulse validation (subclass)
add(None, "subclass", [tgt("qiskit.pulse.SymbolicPulse"), tgt("qiskit.pulse.library.SymbolicPulse")],
    f"SymbolicPulse subclasses now validate their parameters during initialisation through a class attribute, disable_validation. "
    f"Evidence: {N} qiskit/pulse/library/symbolic_pulses.py:399 `disable_validation = False` and :451 `if not self.__class__.disable_validation:`; "
    f"at {OLD} validation ran only where a subclass called validate_parameters() (parametric_pulses.py:91).",
    "Set `disable_validation = True` on a custom subclass that should skip validation (the 1.0.2 docstring at symbolic_pulses.py:272 says this).",
    ["releasenotes/notes/1.0/symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml"],
    True, "The release note says setting disable_validation to False disables validation, which conflicts with the code and the docstring; the code/docstring reading was used.")

# ---------------------------------------------------------------- visualization
add("alias_removal", "reference", [tgt("qiskit.visualization.pulse")],
    f"The qiskit.visualization.pulse package was removed, including SchedStyle, PulseStyle, matplotlib.EventsOutputChannels, "
    f"WaveformDrawer, ScheduleDrawer, interpolation.interp1d and step_wise (deprecated in 0.40). Evidence: {OLD} "
    f"qiskit/visualization/pulse/ (matplotlib.py, qcstyle.py, interpolation.py) exists; no such directory at {N}.",
    "Use qiskit.visualization.pulse_drawer (release note).",
    ["releasenotes/notes/1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "commit 8c7af8d6c (#11213)"])

add("alias_removal", "reference", [tgt("qiskit.visualization.qcstyle")],
    f"The deprecated qiskit.visualization.qcstyle module was removed (deprecated since 0.39). Evidence: qiskit/visualization/qcstyle.py "
    f"at {OLD}; absent at {N}, which has qiskit/visualization/circuit/qcstyle.py.",
    "Before: `from qiskit.visualization.qcstyle import ...`. After: `from qiskit.visualization.circuit.qcstyle import ...` (release note).",
    ["releasenotes/notes/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml"])

add("method_removal", "reference",
    [tgt("qiskit.visualization.state_visualization.num_to_latex_ket"), tgt("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    f"num_to_latex_ket and numbers_to_latex_terms were removed from qiskit.visualization.state_visualization. Evidence: defs at {OLD} "
    f"qiskit/visualization/state_visualization.py:1288 and :1308; absent at {N}.",
    "The release note suggests Sympy's nsimplify and latex functions for similar output; this is not a drop-in replacement.",
    ["releasenotes/notes/1.0/fix_11143-d32a262538873a9d.yaml", "commit 98e1cc6af (#11159)"],
    True, "Not a drop-in replacement; the output formatting differs.")

# ---------------------------------------------------------------- providers
FAKE_TARGETS = [tgt(f"qiskit.providers.fake_provider.{n}") for n in sorted(set(FAKE_REMOVED + ["FakeProviderFactory", "FakeBackendV2"]))]
FAKE_TARGETS += [tgt(f"qiskit.providers.fake_provider.{m}") for m in
                 ["backends", "fake_backend_v2", "fake_provider", "fake_qasm_simulator", "fake_job", "fake_qobj", "fake_mumbai_v2"]]
add("class_removal", "reference", FAKE_TARGETS,
    f"Device-specific and legacy fake backends were removed from qiskit.providers.fake_provider, with FakeProvider, FakeProviderForBackendV2, "
    f"FakeProviderFactory, FakeQasmSimulator, FakeJob, FakeQobj, FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps and the "
    f"fake_backend_v2 module. Evidence: {OLD} defines 106 Fake* classes under qiskit/providers/fake_provider; {N} defines 12 of them "
    f"(FakeBackend, FakeBackendV2 in fake_backend.py, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, "
    f"Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1) and qiskit/providers/fake_provider/backends/ is absent. FakeBackendV2 still exists in "
    f"fake_backend.py at {N} but is no longer exported from the package. Pulse jobs are no longer supported in fake backends (release note).",
    "Device fakes: use qiskit_ibm_runtime.fake_provider (release-note migration example: `from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke`). "
    "Generic V2 replacement: `GenericBackendV2(num_qubits=5)`, which produces different results from FakeBackend5QV2.",
    ["releasenotes/notes/1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "commit 84f0d9bf7 (#11376)"],
    True, "qiskit_ibm_runtime is external and not verified; the per-backend mapping is not in the notes; GenericBackendV2 results differ.")

add("class_removal", "reference", [tgt("qiskit.providers.fake_provider.ConfigurableFakeBackend"), tgt("qiskit.providers.fake_provider.utils.configurable_backend")],
    f"ConfigurableFakeBackend was removed (deprecated in 0.46). Evidence: class at {OLD} qiskit/providers/fake_provider/utils/configurable_backend.py:34; "
    f"absent at {N}.",
    "The release note says a suitable FakeBackend can be used; no specific mapping is given.",
    ["releasenotes/notes/1.0/remove-configfake-c009f3d28b4fa12b.yaml", "commit 0139103ff (#11568)"],
    True, "No specific mapping in the notes.")

# ---------------------------------------------------------------- environment / packaging
add(None, "environment", None,
    "The core SDK is now the single `qiskit` package; `qiskit-terra` is no longer published and cannot be mixed with 1.0. Evidence: "
    f"{N} qiskit/__init__.py:17-36 fails the import when qiskit-terra is installed alongside a 0.x qiskit/tools tree.",
    "Create a new virtual environment and depend on `qiskit>=1.0`; replace any `qiskit-terra` requirement (release-note packaging section; "
    "the migration guide at https://qisk.it/1-0-packaging-migration was not fetched).",
    ["releasenotes/notes/1.0/terra-nullius-7ef598626d8118c1.yaml", "releasenotes/notes/1.0/prepare-1.0-e13b9b8273055775.yaml"])

add(None, "environment", None,
    f"Minimum dependency versions changed: symengine is required on every platform (>=0.11; {OLD} allowed >=0.9 only on some), and "
    f"rustworkx >=0.14.0 (was >=0.13.0). Evidence: requirements.txt at {OLD} and {N}.",
    "Declare symengine>=0.11 and rustworkx>=0.14.0 in client environments; on platforms without wheels (i686 Linux, 32-bit Windows, "
    "s390x) build symengine from source.",
    ["releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml", "releasenotes/notes/1.0/symengine_1-c907ed541eeb9a02.yaml",
     "releasenotes/notes/1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"])

add(None, "environment", None,
    "Platform and toolchain support changed: macOS minimum 10.12 for the published wheels; i686 Linux and 32-bit Windows on Python <3.10 "
    "dropped to Tier 3; minimum supported Rust for building from source raised to 1.70 (from 1.64).",
    "Check target platforms against the support table; when building from source install Rust >=1.70.",
    ["releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml", "releasenotes/notes/1.0/bump-msrv-f1449061b057cac5.yaml"])

add(None, "environment", None,
    f"psutil is no longer a dependency. Default parallel process counts used by parallel_map, transpile and PassManager.run may change. "
    f"Evidence: psutil>=5 in {OLD} requirements.txt, absent at {N}.",
    "Set `num_processes` on the functions, or QISKIT_NUM_PROCS / num_processes in the user configuration (release note). Install psutil yourself if your code imported it transitively.",
    ["releasenotes/notes/1.0/psutil-dependancy-removed-bf5366f516d92378.yaml", "commit b5aaffbf2 (#11336)"])

add(None, "environment", None,
    "The qiskit-terra[toqm] extra was removed; nothing in qiskit uses the toqm package any more. The release note's example spells the extra as `topm`.",
    "Install the qiskit-toqm package directly (release note).",
    ["releasenotes/notes/0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml"])

add(None, "environment", None,
    f"Support for packages extending the qiskit and qiskit.providers namespaces was removed (deprecated in 0.44). Evidence: "
    f"qiskit/namespace.py and the extend_path hook exist at {OLD} and are absent at {N}.",
    "A package that extends the namespace should move to a standalone Python namespace (release note).",
    ["releasenotes/notes/1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml", "commit dab572ae5 (#11223)"])

add(None, "environment", None,
    "QuantumCircuit is limited to 2^32 qubits and 2^32 clbits (each type separately), and to 2^32 unique index sequences per circuit "
    "for CircuitInstruction qubits/clbits (bit interning).",
    "None unless your circuits approach these sizes (release note).",
    ["releasenotes/notes/1.0/bit-interning-35da0aaa76aa7fc5.yaml"])

add(None, "environment", None,
    "Transpiled output no longer contains barriers before final measurements (preset pass managers and transpile). Evidence: release note "
    "entry of type `other`; no API location.",
    "Code that inspects barriers in transpiled circuits must be reviewed; there is no API replacement.",
    ["releasenotes/notes/1.0/add-filter-op-nodes-aa024a0f1058e4b7.yaml"],
    True, "Behaviour only; the note is the only evidence and the change was not reproduced in this stage.")

# ---------------------------------------------------------------- write
out = {"breaking_changes": ENTRIES}
(WORK / "bc_final_list.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print(len(ENTRIES), "breaking changes written")
