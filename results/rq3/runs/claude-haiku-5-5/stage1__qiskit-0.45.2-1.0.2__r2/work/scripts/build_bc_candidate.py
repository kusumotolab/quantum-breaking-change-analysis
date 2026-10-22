"""Writes bc_candidate_list.json: the breaking changes mined from the release
notes and confirmed against the 0.45.2 and 1.0.2 source (see Reference fields)."""
import json
import sys
from pathlib import Path

WORK = Path(sys.argv[1])
NOTES = "releasenotes/notes/1.0/"
TAG_OLD, TAG_NEW = "0.45.2", "1.0.2"


def T(fqn):
    return {"fqn": fqn, "member": None}


def M(fqn, member, uncertain):
    return {"fqn": fqn, "member": member, "uncertain": uncertain}


def bc(desc, refs, bc_type, kind, targets=None, adapt="", flag=False, info="", filters=None):
    co = {"type": kind}
    if targets is not None:
        co["targets"] = targets
    if filters is not None:
        co["argFilters"] = filters
    return {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info if flag else "",
    }


SRC = "qiskit/__init__.py"
bcs = []

# ---- top-level namespace -------------------------------------------------
bcs.append(bc(
    "`qiskit.execute` (and the `qiskit.execute_function` module) was removed in 1.0.0. "
    "It was exported from `qiskit/__init__.py` in 0.45.2 and is absent at 1.0.2.",
    [NOTES + "remove-execute-699e9aca1662c174.yaml", SRC + " @0.45.2 line 87 vs @1.0.2"],
    "method_removal", "reference",
    [T("qiskit.execute"), T("qiskit.execute_function.execute")],
    "Before: `job = execute(circuit, backend, shots=1024)`\n"
    "After: `qc = transpile(circuit, backend); job = backend.run(qc, shots=1024)`",
))
bcs.append(bc(
    "`qiskit.BasicAer` (the global BasicAer provider alias) was removed in 1.0.0; the module "
    "`qiskit.providers.basicaer` was replaced by `qiskit.providers.basic_provider`.",
    [NOTES + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", SRC + " @0.45.2 line 81"],
    "alias_removal", "reference", [T("qiskit.BasicAer")],
    "Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')`\n"
    "After: `from qiskit.providers.basic_provider import BasicProvider; "
    "backend = BasicProvider().get_backend('basic_simulator')`. "
    "For statevector/unitary use `qiskit.quantum_info.Statevector` / `Operator` (per the note).",
))
bcs.append(bc(
    "`qiskit.Aer` (lazy alias for the Aer provider) was removed in 1.0.0 and is no longer bound "
    "by `qiskit/__init__.py`.",
    [NOTES + "remove-aer-hooks-1144714bbbdd0fe8.yaml", SRC + " @0.45.2 lines 189-193"],
    "alias_removal", "reference", [T("qiskit.Aer")],
    "Before: `from qiskit import Aer`\nAfter: `from qiskit_aer import Aer` (drop-in per the note).",
))
bcs.append(bc(
    "`qiskit.IBMQ` (lazy alias for the retired qiskit-ibmq-provider) was removed in 1.0.0.",
    [NOTES + "remove-ibmq-4bb57a04991da9af.yaml", SRC + " @0.45.2 lines 190-197"],
    "alias_removal", "reference", [T("qiskit.IBMQ")],
    "The note points to the qiskit-ibm-provider package and its migration guide. "
    "The replacement call depends on how the client used IBMQ.",
    True,
    "The migration guide linked from the note was not fetched; the replacement calls for this "
    "client's IBMQ usage are not established from the sources here.",
))
bcs.append(bc(
    "`qiskit.__qiskit_version__` was removed in 1.0.0 (deprecated in 0.44); `qiskit.__version__` remains.",
    [NOTES + "__qiskit_version__11305-bcf134513641462b.yaml", SRC + " @0.45.2 line 94"],
    "alias_removal", "reference", [T("qiskit.__qiskit_version__")],
    "Before: `qiskit.__qiskit_version__`\nAfter: `qiskit.__version__`",
))
bcs.append(bc(
    "`Int1`, `Int2` and `classical_function` are no longer importable from `qiskit.circuit` "
    "(removed in 1.0.0). They must be imported from `qiskit.circuit.classicalfunction`.",
    [NOTES + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml",
     "qiskit/circuit/__init__.py @0.45.2 lines 423-425 (lazy map), absent at 1.0.2"],
    "alias_removal", "reference",
    [T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"), T("qiskit.circuit.classical_function")],
    "Before: `from qiskit.circuit import classical_function, Int1`\n"
    "After: `from qiskit.circuit.classicalfunction import classical_function`; "
    "`from qiskit.circuit.classicalfunction.types import Int1` (requires tweedledum, per the note).",
))

# ---- removed modules (import) ------------------------------------------
module_bcs = [
    ("`qiskit.algorithms` was removed in 1.0.0 (deprecated in 0.44); the primitive-based "
     "algorithms moved to the standalone `qiskit_algorithms` package.",
     ["qiskit/algorithms/__init__.py @0.45.2 (directory absent at 1.0.2)",
      NOTES + "remove-qiskit-algorithms-a43541fe24b72208.yaml"],
     ["qiskit.algorithms"],
     "Before: `from qiskit.algorithms import VQE`\nAfter: `pip install qiskit-algorithms` and "
     "`from qiskit_algorithms import VQE` (names per the qiskit_algorithms package).",
     False, ""),
    ("`qiskit.opflow` was removed in 1.0.0 (deprecated in 0.44); no in-library replacement.",
     ["qiskit/opflow/__init__.py @0.45.2 (directory absent at 1.0.2)",
      NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml"],
     ["qiskit.opflow"],
     "No migration is given in the sources here; the note links the Opflow migration guide "
     "(qisk.it/opflow_migration). The replacement depends on how the client used opflow.",
     True,
     "The Opflow migration guide was not fetched; the old-to-new mapping per usage is not "
     "established from the in-repo sources."),
    ("`qiskit.extensions` was removed in 1.0.0. Its circuit classes moved to "
     "`qiskit.circuit.library`; `SingleQubitUnitary`, `Snapshot` and `ExtensionError` were removed.",
     ["qiskit/extensions/__init__.py @0.45.2 (directory absent at 1.0.2)",
      NOTES + "remove-extensions-ce520ba419c93c58.yaml"],
     ["qiskit.extensions"],
     "Before: `from qiskit.extensions import UnitaryGate, Initialize, UCGate`\n"
     "After: `from qiskit.circuit.library import UnitaryGate, Initialize, UCGate`. "
     "`SingleQubitUnitary` -> `UnitaryGate`; `Snapshot` -> Aer save instructions (no in-Qiskit "
     "replacement).",
     True,
     "The `Snapshot` replacement is Aer-side and not in the Qiskit sources; the `Snapshot` and "
     "`SingleQubitUnitary` mapping is partly from the note only."),
    ("`qiskit.qasm` (the legacy OpenQASM 2 parser) was removed in 1.0.0; `qiskit.qasm2` replaces it.",
     ["qiskit/qasm/__init__.py @0.45.2 (directory absent at 1.0.2)",
      NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],
     ["qiskit.qasm"],
     "Parse OpenQASM 2 with `QuantumCircuit.from_qasm_file(path)` / `QuantumCircuit.from_qasm_str(text)` "
     "and export with `qiskit.qasm2` (both as the note describes).",
     False, ""),
    ("`qiskit.tools` (the legacy helper package: `parallel_map`, `jupyter`, `monitor`, `events`, "
     "`visualization`) was removed in 1.0.0.",
     ["qiskit/tools/__init__.py @0.45.2 (directory absent at 1.0.2)",
      NOTES + "remove-tools-2d13fc5ec1f45336.yaml"],
     ["qiskit.tools"],
     "`qiskit.tools.parallel_map` -> `qiskit.utils.parallel_map`; `qiskit.tools.visualization` -> "
     "`qiskit.visualization`; `qiskit.tools.jupyter` -> `qiskit_ibm_provider.jupyter`.",
     True,
     "`qiskit.tools.monitor` and `qiskit.tools.events` have no replacement in the note "
     "(suggests tqdm for progress bars); the client's usage decides."),
    ("`qiskit.test` is no longer a public module (removed in 1.0.0); its mock backends "
     "(`qiskit.test.mock`) went with it.",
     [NOTES + "remove-qiskit-test-8f3f43ed2a185f2f.yaml",
      NOTES + "remove-ibmq-4bb57a04991da9af.yaml",
      "qiskit/test/__init__.py @0.45.2 (directory absent at 1.0.2)"],
     ["qiskit.test"],
     "No replacement is provided; the note says to include the needed helpers in the client's "
     "own test harness.",
     False, ""),
    ("`qiskit.providers.basicaer` was removed in 1.0.0 (replaced by `qiskit.providers.basic_provider`).",
     ["qiskit/providers/basicaer/__init__.py @0.45.2 (directory absent at 1.0.2)",
      NOTES + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],
     ["qiskit.providers.basicaer"],
     "Before: `from qiskit.providers.basicaer import BasicAerProvider`\n"
     "After: `from qiskit.providers.basic_provider import BasicProvider` "
     "(`BasicSimulator` replaces `QasmSimulatorPy`).",
     False, ""),
    ("`qiskit.quantum_info.synthesis` was removed in 1.0.0; its decomposers moved to "
     "`qiskit.synthesis`.",
     ["qiskit/quantum_info/synthesis/__init__.py @0.45.2 (directory absent at 1.0.2)",
      NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml"],
     ["qiskit.quantum_info.synthesis"],
     "Before: `from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer`\n"
     "After: `from qiskit.synthesis import OneQubitEulerDecomposer` (also TwoQubitBasisDecomposer; "
     "`decompose_clifford` -> `synth_clifford_full`).",
     False, ""),
    ("`qiskit.transpiler.synthesis` was removed in 1.0.0; `aqc`, `graysynth` and `cnot_synth` "
     "moved to `qiskit.synthesis`.",
     [NOTES + "remove-transpiler-synthesis-3efbd076905ed141.yaml",
      "qiskit/transpiler/synthesis/__init__.py @0.45.2 (directory absent at 1.0.2)"],
     ["qiskit.transpiler.synthesis"],
     "Before: `from qiskit.transpiler.synthesis import graysynth, cnot_synth`\n"
     "After: `from qiskit.synthesis import synth_cnot_phase_aam, synth_cnot_count_full_pmh` "
     "(the names listed in the note; both verified in qiskit/synthesis at 1.0.2).",
     False, ""),
    ("`qiskit.circuit.qpy_serialization` was removed in 1.0.0; QPY lives in `qiskit.qpy`.",
     [NOTES + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml",
      NOTES + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml",
      "qiskit/circuit/qpy_serialization.py @0.45.2 (absent at 1.0.2); release note upgrade_qpy"],
     ["qiskit.circuit.qpy_serialization"],
     "Before: `from qiskit.circuit.qpy_serialization import dump`\nAfter: `from qiskit.qpy import dump`.",
     False, ""),
    ("`qiskit.pulse.library.discrete` was removed in 1.0.0 (deprecated in 0.46); its pulses have "
     "`SymbolicPulse` counterparts.",
     [NOTES + "remove-discrete-pulse-library-d7aa098a528161df.yaml",
      "qiskit/pulse/library/discrete.py @0.45.2 (absent at 1.0.2)"],
     ["qiskit.pulse.library.discrete"],
     "The note names the SymbolicPulse counterparts (e.g. `qiskit.pulse.library.Gaussian`, "
     "`GaussianSquare`, `Drag`, `Constant`); the call signatures of the discrete functions were "
     "not compared, so each call must be ported by hand.",
     True,
     "The discrete-to-symbolic argument mapping was not checked against the old signatures."),
    ("`qiskit.visualization.qcstyle` was removed in 1.0.0; use `qiskit.visualization.circuit.qcstyle`.",
     [NOTES + "iqp-default-1.0-d9335e866ac8fdbc.yaml",
      "qiskit/visualization/qcstyle.py @0.45.2 (absent at 1.0.2)"],
     ["qiskit.visualization.qcstyle"],
     "Before: `from qiskit.visualization.qcstyle import ...`\n"
     "After: `from qiskit.visualization.circuit.qcstyle import ...`.",
     False, ""),
    ("`qiskit.visualization.pulse` (the pulse drawers and style classes such as `SchedStyle`, "
     "`PulseStyle`, `WaveformDrawer`) was removed in 1.0.0.",
     [NOTES + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml",
      "qiskit/visualization/pulse/__init__.py @0.45.2 (directory absent at 1.0.2)"],
     ["qiskit.visualization.pulse"],
     "Before: pulse visualization through the removed classes\nAfter: "
     "`qiskit.visualization.pulse_drawer` (as the note says).",
     False, ""),
    ("`qiskit.transpiler.passes.scheduling.calibration_creators` and "
     "`qiskit.transpiler.passes.scheduling.rzx_templates` import paths were removed in 1.0.0.",
     [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
      "qiskit/transpiler/passes/scheduling/calibration_creators.py and rzx_templates.py @0.45.2 "
      "(absent at 1.0.2)"],
     ["qiskit.transpiler.passes.scheduling.calibration_creators",
      "qiskit.transpiler.passes.scheduling.rzx_templates"],
     "After: `from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, "
     "rzx_templates`.",
     False, ""),
    ("The transpiler flow-control internals `qiskit.transpiler.fencedobjs` and "
     "`qiskit.transpiler.runningpassmanager` were removed in 1.0.0.",
     [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml",
      "qiskit/transpiler/fencedobjs.py, runningpassmanager.py @0.45.2 (absent at 1.0.2)"],
     ["qiskit.transpiler.fencedobjs", "qiskit.transpiler.runningpassmanager"],
     "`FencedObject` wrappers are no longer used; flow control is done by `qiskit.passmanager` "
     "controllers (`FlowControllerLinear`, `ConditionalController`, `DoWhileController`).",
     False, ""),
    ("`qiskit.utils` legacy modules (`quantum_instance`, `backend_utils`, `mitigation`, "
     "`measurement_error_mitigation`, `run_circuits`, `arithmetic`, `circuit_utils`, "
     "`entangler_map`, `name_unnamed_args`, `validation`) were removed in 1.0.0.",
     [NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml",
      NOTES + "remove-algorithm-utils-707648b69af439dc.yaml",
      "qiskit/utils/*.py @0.45.2 (files absent at 1.0.2)"],
     ["qiskit.utils.quantum_instance", "qiskit.utils.backend_utils", "qiskit.utils.mitigation",
      "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits",
      "qiskit.utils.arithmetic", "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map",
      "qiskit.utils.name_unnamed_args", "qiskit.utils.validation"],
     "`qiskit.utils.validation` and `algorithm_globals` moved to `qiskit_algorithms.utils`; "
     "`QuantumInstance` is replaced by primitives (`qiskit.primitives`).",
     True,
     "The QuantumInstance migration guide (qisk.it/qi_migration) was not fetched, so the "
     "replacement for each use of QuantumInstance is not established from the sources."),
    ("`qiskit.providers.fake_provider` modules removed in 1.0.0: `backends`, `fake_provider`, "
     "`fake_backend_v2`, `fake_job`, `fake_qobj`, `fake_qasm_simulator`, `fake_mumbai_v2`, "
     "and `utils.configurable_backend`.",
     [NOTES + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml",
      "qiskit/providers/fake_provider/ @0.45.2 vs 1.0.2 file lists"],
     ["qiskit.providers.fake_provider.backends", "qiskit.providers.fake_provider.fake_provider",
      "qiskit.providers.fake_provider.fake_backend_v2", "qiskit.providers.fake_provider.fake_job",
      "qiskit.providers.fake_provider.fake_qobj", "qiskit.providers.fake_provider.fake_qasm_simulator",
      "qiskit.providers.fake_provider.fake_mumbai_v2",
      "qiskit.providers.fake_provider.utils.configurable_backend"],
     "`from qiskit.providers.fake_provider import GenericBackendV2`; device-specific fakes move "
     "to `qiskit_ibm_runtime.fake_provider` (the note's example).",
     True,
     "The note gives the migration for FakeProvider and the FakeBackendNV2 family only; the "
     "device-fake mapping must come from qiskit_ibm_runtime, which was not checked."),
]
for desc, refs, targets, adapt, flag, info in module_bcs:
    bcs.append(bc(desc, refs, None, "import", [T(t) for t in targets], adapt, flag, info))

# ---- removed classes and functions --------------------------------------
bcs.append(bc(
    "`qiskit.utils.QuantumInstance` class was removed in 1.0.0 (deprecated in 0.44).",
    [NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml", "qiskit/utils/quantum_instance.py @0.45.2:127"],
    "class_removal", "reference", [T("qiskit.utils.QuantumInstance")],
    "Use `qiskit.primitives` (Sampler/Estimator) per the note; the call-site mapping depends on use.",
    True,
    "The QuantumInstance migration guide was not fetched; per-call mapping is not established."
))
bcs.append(bc(
    "`qiskit.utils.algorithm_globals` is no longer bound by `qiskit.utils` (removed in 1.0.0; "
    "moved to `qiskit_algorithms.utils`).",
    [NOTES + "remove-algorithm-utils-707648b69af439dc.yaml", "qiskit/utils/__init__.py @0.45.2 line 82"],
    "alias_removal", "reference", [T("qiskit.utils.algorithm_globals")],
    "Before: `from qiskit.utils import algorithm_globals`\nAfter: `from qiskit_algorithms.utils import algorithm_globals`.",
))
bcs.append(bc(
    "`qiskit.providers.fake_provider` classes removed from the package in 1.0.0: the provider classes "
    "(`FakeProvider`, `FakeProviderForBackendV2`, `FakeProviderFactory`), the generic test backends "
    "(`FakeBackendV2`, `FakeBackend5QV2`, `FakeQasmSimulator`, `FakeJob`, `FakeQobj`), "
    "`FakeMumbaiFractionalCX`, `ConfigurableFakeBackend`, and every device-specific fake backend "
    "(V1 and V2) of the `backends` package. `Fake1Q`, `FakeOpenPulse2Q/3Q`, `Fake5QV1`, `Fake20QV1`, "
    "`Fake7QPulseV1`, `Fake27QPulseV1`, `Fake127QPulseV1`, `GenericBackendV2` still exist.",
    [NOTES + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", NOTES + "remove-configfake-c009f3d28b4fa12b.yaml",
     "qiskit/providers/fake_provider/backends/**/*.py @0.45.2 (class names), absent at 1.0.2"],
    "class_removal", "reference",
    [T("qiskit.providers.fake_provider." + n) for n in
     ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeBackendV2",
      "FakeBackend5QV2", "FakeQasmSimulator", "FakeJob", "FakeQobj", "FakeMumbaiFractionalCX",
      "ConfigurableFakeBackend"]]
    + [T("qiskit.providers.fake_provider." + n) for n in (WORK / "old_fake_names.txt").read_text().split()
       if n not in ("FakeBackend", "FakeQasmBackend", "FakePulseBackend", "FakeOpenPulse2Q", "FakeOpenPulse3Q",
                    "Fake1Q", "GenericBackendV2", "FakeBackendV2")],
    "Before: `from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke`\n"
    "After: `from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke` (note's example). "
    "Test-only V2 fakes: `from qiskit.providers.fake_provider import GenericBackendV2; "
    "backend = GenericBackendV2(num_qubits=5)` (the note says the results differ).",
    True,
    "The note gives the migration only for FakeProvider, FakeSherbrooke and the FakeBackend5QV2 "
    "family. Mapping every device fake to qiskit_ibm_runtime was not checked; "
    "GenericBackendV2 outputs differ from the old fakes.",
))
bcs.append(bc(
    "`qiskit.converters.ast_to_dag` was removed in 1.0.0 together with the legacy OpenQASM 2 parser.",
    [NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "qiskit/converters/ast_to_dag.py @0.45.2 (absent at 1.0.2)"],
    "method_removal", "reference", [T("qiskit.converters.ast_to_dag")],
    "Before: `dag = ast_to_dag(ast)`\nAfter: `qc = QuantumCircuit.from_qasm_str(text); dag = circuit_to_dag(qc)`.",
))
bcs.append(bc(
    "`qiskit.quantum_info.OneQubitEulerDecomposer` and `TwoQubitBasisDecomposer` are no longer "
    "bound by `qiskit.quantum_info` (moved to `qiskit.synthesis`).",
    [NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml",
     "qiskit/quantum_info/__init__.py @0.45.2 lines 114-115/167-169; absent at 1.0.2"],
    "alias_removal", "reference",
    [T("qiskit.quantum_info.OneQubitEulerDecomposer"), T("qiskit.quantum_info.TwoQubitBasisDecomposer")],
    "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer`\n"
    "After: `from qiskit.synthesis import OneQubitEulerDecomposer`.",
))
bcs.append(bc(
    "`qiskit.quantum_info.decompose_clifford` was removed in 1.0.0 (deprecated in 0.40).",
    [NOTES + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml",
     "qiskit/quantum_info/__init__.py @0.45.2 line 171; absent at 1.0.2"],
    "method_removal", "reference", [T("qiskit.quantum_info.decompose_clifford")],
    "Before: `decompose_clifford(cliff)`\nAfter: `from qiskit.synthesis import synth_clifford_full; synth_clifford_full(cliff)`.",
))
bcs.append(bc(
    "`QuantumCircuit.cnot`, `toffoli`, `fredkin`, `mct` and `i` were removed in 1.0.0 "
    "(deprecated in 0.45); use `cx`, `ccx`, `cswap`, `mcx` and `id`.",
    [NOTES + "remove-extensions-ce520ba419c93c58.yaml", "releasenotes/notes/0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml",
     "qiskit/circuit/quantumcircuit.py @0.45.2 lines 2934, 3535, 3756, 3830, 3932 (absent at 1.0.2)"],
    "method_removal", "reference",
    [M("qiskit.circuit.QuantumCircuit", m, True) for m in ["cnot", "toffoli", "fredkin", "mct", "i"]],
    "Before: `qc.cnot(0, 1)`\nAfter: `qc.cx(0, 1)`. Other pairs: `toffoli`->`ccx`, `fredkin`->`cswap`, "
    "`mct`->`mcx`, `i`->`id`.",
))
bcs.append(bc(
    "`QuantumCircuit.bind_parameters` was removed in 1.0.0 (deprecated in 0.45).",
    [NOTES + "remove-bind-parameters-13da38072c28a881.yaml", "qiskit/circuit/quantumcircuit.py @0.45.2 line 2806 (absent at 1.0.2)"],
    "method_removal", "reference", [M("qiskit.circuit.QuantumCircuit", "bind_parameters", True)],
    "Before: `qc.bind_parameters(values)`\nAfter: `qc.assign_parameters(values)` (drop-in, per the note).",
))
bcs.append(bc(
    "`QuantumCircuit.qasm()` was removed in 1.0.0 (deprecated in 0.46).",
    [NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "qiskit/circuit/quantumcircuit.py @0.45.2 line 1597 (absent at 1.0.2)"],
    "method_removal", "reference", [M("qiskit.circuit.QuantumCircuit", "qasm", True)],
    "Before: `qc.qasm()`\nAfter: `from qiskit import qasm2; qasm2.dumps(qc)`.",
))
bcs.append(bc(
    "`QuantumCircuit` legacy circuit-builder methods were removed in 1.0.0 with the `qiskit.extensions` "
    "module: `snapshot`, `squ`, `diagonal`, `hamiltonian`, `iso`, `uc`, `ucrx`, `ucry`, `ucrz`.",
    [NOTES + "remove-extensions-ce520ba419c93c58.yaml",
     "qiskit/circuit/quantumcircuit.py @0.45.2 lines 4264-4717 (absent at 1.0.2)"],
    "method_removal", "reference",
    [M("qiskit.circuit.QuantumCircuit", m, True) for m in
     ["snapshot", "squ", "diagonal", "hamiltonian", "iso", "uc", "ucrx", "ucry", "ucrz"]],
    "Append the equivalent instruction instead (`qc.append(UCGate(...), qubits)` etc., classes in "
    "`qiskit.circuit.library`, per the note). `snapshot` has no in-Qiskit replacement (Aer save instructions).",
    True,
    "The note does not map each method to a class with its arguments, and `snapshot` has no in-Qiskit replacement."
))
bcs.append(bc(
    "`Instruction.qasm()` was removed in 1.0.0 (deprecated in 0.45).",
    [NOTES + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml", "qiskit/circuit/instruction.py @0.45.2 line 528 (absent at 1.0.2)"],
    "method_removal", "reference", [M("qiskit.circuit.Instruction", "qasm", True)],
    "Before: `inst.qasm()`\nAfter: export the circuit with `qiskit.qasm2.dumps(circuit)`.",
))
bcs.append(bc(
    "`QuantumRegister.qasm()` and `ClassicalRegister.qasm()` were removed in 1.0.0.",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
     "qiskit/circuit/quantumregister.py:70 and classicalregister.py:69 @0.45.2 (absent at 1.0.2)"],
    "method_removal", "reference",
    [M("qiskit.circuit.QuantumRegister", "qasm", False), M("qiskit.circuit.ClassicalRegister", "qasm", False)],
    "No replacement is needed; export with `qiskit.qasm2.dumps(circuit)`.",
))
bcs.append(bc(
    "`QuantumCircuit.header` and `QuantumCircuit.extension_lib` data attributes were removed in 1.0.0 "
    "(deprecated in 0.45); they had no replacement.",
    [NOTES + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml",
     "qiskit/circuit/quantumcircuit.py @0.45.2 lines 352-361 (absent at 1.0.2)"],
    "field_removal", "reference",
    [M("qiskit.circuit.QuantumCircuit", "header", True), M("qiskit.circuit.QuantumCircuit", "extension_lib", True)],
    "No replacement; remove the reads.",
))
bcs.append(bc(
    "`Bit.register` and `Bit.index` were removed in 1.0.0 (deprecated in 0.25); bits no longer know "
    "their registers. Use `QuantumCircuit.find_bit`.",
    [NOTES + "fixes_10744-83e5f33f5db74a22.yaml", "qiskit/circuit/bit.py:73 and :96 @0.45.2 (absent at 1.0.2)"],
    "field_removal", "reference",
    [M("qiskit.circuit.Bit", "register", True), M("qiskit.circuit.Bit", "index", True),
     M("qiskit.circuit.Qubit", "register", True), M("qiskit.circuit.Qubit", "index", True),
     M("qiskit.circuit.Clbit", "register", True), M("qiskit.circuit.Clbit", "index", True)],
    "Before: `q.index` / `q.register`\nAfter: use `QuantumCircuit.find_bit(q)` to get the bit's index in the circuit and the registers that contain it (per the note).",
))
bcs.append(bc(
    "`Register.name_format` was removed in 1.0.0 (deprecated in 0.40); register names are no longer restricted.",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml", "qiskit/circuit/register.py:56 @0.45.2 (absent at 1.0.2)"],
    "field_removal", "reference", [M("qiskit.circuit.Register", "name_format", False)],
    "No replacement; remove the reads.",
))
bcs.append(bc(
    "`IntegerComparator.num_ancilla_qubits` property was removed in 1.0.0 (deprecated in 0.23).",
    [NOTES + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",
     "qiskit/circuit/library/arithmetic/integer_comparator.py:104 @0.45.2 (absent at 1.0.2)"],
    "field_removal", "reference",
    [M("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits", False)],
    "Before: `cmp.num_ancilla_qubits`\nAfter: the note names `num_ancilla`; the exact 1.0.2 attribute "
    "name was not checked in source.",
    True,
    "Confirm the replacement attribute name in qiskit/circuit/library/arithmetic at 1.0.2 before editing."
))
bcs.append(bc(
    "`Gate`/`Instruction` attributes `label`, `condition`, `duration` and `unit` can no longer be set on "
    "the singleton standard gates and on `Measure`/`Reset` (1.0.0). They are immutable unless passed as "
    "keyword arguments at construction, or the instance is made mutable with `to_mutable()`. "
    "`condition` is set with `c_if`.",
    [NOTES + "singletons-83782de8bd062cbc.yaml", NOTES + "singletonize-instructions-78723f68cd0ac03f.yaml",
     "qiskit/circuit/singleton.py @1.0.2 (immutable overrides of the Instruction/Gate setters)"],
    None, "write",
    [M("qiskit.circuit.Instruction", "label", True), M("qiskit.circuit.Instruction", "duration", True),
     M("qiskit.circuit.Instruction", "unit", True), M("qiskit.circuit.Instruction", "condition", True)],
    "Before: `h = HGate(); h.label = 'x'`\nAfter: `h = HGate(label='x')` or `h = HGate().to_mutable(); h.label = 'x'`; "
    "for conditions `inst.c_if(creg, 1)`.",
))
bcs.append(bc(
    "`DAGCircuit.apply_operation_back` and `apply_operation_front` no longer accept `None` for `qargs` "
    "or `cargs` (1.0.0; deprecated in 0.45 with the instruction to pass `()`).",
    [NOTES + "remove-dag-none-be220777dc246803.yaml", NOTES + "dag-deprecate-none-args-e6ef868148da275d.yaml",
     "qiskit/dagcircuit/dagcircuit.py:660-718 and the warning at :2128 @0.45.2; no None branch at 1.0.2"],
    None, "call",
    [M("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", True),
     M("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", True)],
    "Before: `dag.apply_operation_back(op, None, None)`\nAfter: `dag.apply_operation_back(op, (), ())`.",
))
bcs.append(bc(
    "`TwoQubitBasisDecomposer.__call__` no longer accepts the `target=` keyword alias (1.0.0; deprecated "
    "in 0.23). Pass the unitary positionally or as `unitary`.",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
     "qiskit/quantum_info/synthesis/two_qubit_decompose.py:1090 @0.45.2 with @deprecate_arg(\"target\"); "
     "no such decorator at 1.0.2 (qiskit/synthesis/two_qubit/two_qubit_decompose.py:1150)"],
    None, "call", [M("qiskit.quantum_info.TwoQubitBasisDecomposer", "__call__", False)],
    "Before: `decomposer(target=U)`\nAfter: `decomposer(U)`.",
    True,
    "Confirm that the locator resolves instance calls to `#__call__`; if it does not, the call sites "
    "must be found by class name instead.",
    {"keywords": ["target"]},
))
bcs.append(bc(
    "`Target.aquire_alignment` (misspelt alias) was removed in 1.0.0 (deprecated in 0.43).",
    [NOTES + "deprecate_aquire_alignment-28f64480ed838328.yaml", "qiskit/transpiler/target.py:1153 @0.45.2 (absent at 1.0.2)"],
    "method_removal", "reference", [M("qiskit.transpiler.Target", "aquire_alignment", True)],
    "Before: `target.aquire_alignment`\nAfter: `target.acquire_alignment` (the note's name).",
))
bcs.append(bc(
    "`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` were removed in 1.0.0.",
    [NOTES + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "qiskit/pulse/schedule.py:1228, 1626 @0.45.2 (absent at 1.0.2)"],
    "method_removal", "reference",
    [M("qiskit.pulse.ScheduleBlock", "scoped_parameters", False), M("qiskit.pulse.ScheduleBlock", "search_parameters", False)],
    "Before: `block.search_parameters(regex)`\nAfter: `block.parameters`; iterate `block.references` to tell subroutines apart (per the note).",
))
bcs.append(bc(
    "`pulse.builder` module functions `call_gate`, `cx`, `u1`, `u2`, `u3`, `x`, `active_transpiler_settings`, "
    "`active_circuit_scheduler_settings`, and the `transpiler_settings` / `circuit_scheduler_settings` helpers "
    "were removed in 1.0.0 (circuit-in-pulse-context support, deprecated in 0.46).",
    [NOTES + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml",
     "qiskit/pulse/builder.py:1200-2711 @0.45.2 (functions absent at 1.0.2)"],
    "method_removal", "reference",
    [T("qiskit.pulse.builder." + n) for n in
     ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings",
      "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]],
    "Build pulse schedules from schedules: `sched = schedule(qc, backend)` then `with pulse.build(backend) as s: pulse.call(sched)`; "
    "instruction schedules from `backend.target['x'][(0,)].calibration` (note's example).",
    True,
    "No one-to-one replacement exists for the gate functions inside the builder context; the port depends on the client's pulse code.",
))
bcs.append(bc(
    "`pulse.builder.build` no longer accepts `default_transpiler_settings` or `default_circuit_scheduler_settings` (1.0.0).",
    [NOTES + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml",
     "qiskit/pulse/builder.py:945-950 @0.45.2 vs 774-778 @1.0.2"],
    "optional_param_removal", "call", [T("qiskit.pulse.builder.build")],
    "Drop the two arguments; transpile and schedule circuits before entering the builder.",
))
bcs.append(bc(
    "`pulse.ParametricPulse` and `pulse.library.ParametricPulse` (the base class of the legacy parametric "
    "pulses) were removed in 1.0.0; `SymbolicPulse` replaces them. Same-named symbolic classes such as "
    "`Gaussian` remain.",
    [NOTES + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",
     "qiskit/pulse/library/parametric_pulses.py:54 @0.45.2 (absent at 1.0.2)"],
    "class_removal", "reference",
    [T("qiskit.pulse.ParametricPulse"), T("qiskit.pulse.library.ParametricPulse")],
    "Before: `isinstance(p, ParametricPulse)`\nAfter: `isinstance(p, SymbolicPulse)` (per the note).",
))
bcs.append(bc(
    "`pulse.Call` (`qiskit.pulse.instructions.Call`) was removed in 1.0.0 with no pulse-instruction replacement.",
    [NOTES + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", "qiskit/pulse/instructions/call.py @0.45.2 (absent at 1.0.2)"],
    "class_removal", "reference",
    [T("qiskit.pulse.Call"), T("qiskit.pulse.instructions.Call")],
    "No replacement is provided; the note says none exists.",
    True,
    "The sources give no replacement; the client's use of Call must be redesigned by hand.",
))
bcs.append(bc(
    "`PrimitiveJob.submit` was removed in 1.0.0 (deprecated in 0.46); it was not meant to be public.",
    [NOTES + "update-primitive-job-f5c9b31f68c3ec3d.yaml", "qiskit/primitives/primitive_job.py:44 @0.45.2 (absent at 1.0.2)"],
    "method_removal", "reference", [M("qiskit.primitives.PrimitiveJob", "submit", False)],
    "No replacement; the job is started by `primitive.run(...)`.",
))
bcs.append(bc(
    "`PrimitiveJob` no longer inherits `JobV1`; it inherits the new abstract `BasePrimitiveJob` (1.0.0).",
    [NOTES + "update-primitive-job-f5c9b31f68c3ec3d.yaml",
     "qiskit/primitives/primitive_job.py:27 @0.45.2 (class PrimitiveJob(JobV1)); @1.0.2:25 (BasePrimitiveJob)"],
    "base_class_removal", "subclass", [T("qiskit.primitives.PrimitiveJob")],
    "Code that relies on `JobV1` behaviour or `isinstance(job, JobV1)` must be changed; use `BasePrimitiveJob` for typing.",
    True,
    "The reliance on JobV1 members is client-specific; not determinable from the sources alone.",
))

# ---- transpiler passes and pass managers -------------------------------
bcs.append(bc(
    "`PassManager.append` and `PassManager.replace` no longer accept `max_iteration` (1.0.0). The "
    "argument is set on the constructor instead.",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "qiskit/transpiler/passmanager.py:115,173 @0.45.2; :99,113 @1.0.2"],
    "optional_param_removal", "call",
    [M("qiskit.transpiler.PassManager", "append", False), M("qiskit.transpiler.PassManager", "replace", False)],
    "Before: `pm.append(task, max_iteration=5)`\nAfter: `pm = PassManager(max_iteration=5); pm.append(task)`.",
))
bcs.append(bc(
    "`PassManager.append` and `PassManager.replace` no longer accept the flow-controller keyword conditions "
    "(`condition=`, `do_while=`) (1.0.0; their `**flow_controller_conditions` argument was removed).",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml",
     "qiskit/transpiler/passmanager.py:112-116 @0.45.2 (**flow_controller_conditions); :99-103 @1.0.2 (no **kwargs)"],
    "var_keyword_removal", "call",
    [M("qiskit.transpiler.PassManager", "append", False), M("qiskit.transpiler.PassManager", "replace", False)],
    "Before: `pm.append(task, condition=cond)`\nAfter: `pm.append(ConditionalController(task, condition=cond))` "
    "(explicit controllers; the note's `DoWhileController` example is the same pattern).",
))
bcs.append(bc(
    "`append` on `FlowControllerLinear`, `ConditionalController` and `DoWhileController` was removed in 1.0.0; "
    "the task pipeline is passed to the constructor and is frozen.",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml", NOTES + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml",
     "qiskit/passmanager/flow_controllers.py:52,108,168 @0.45.2 (append); no append at 1.0.2"],
    "method_removal", "reference",
    [M("qiskit.passmanager.FlowControllerLinear", "append", False),
     M("qiskit.passmanager.ConditionalController", "append", False),
     M("qiskit.passmanager.DoWhileController", "append", False)],
    "Before: `ctl = FlowControllerLinear([]); ctl.append(task)`\nAfter: `FlowControllerLinear([task])` (tasks passed in one go).",
))
bcs.append(bc(
    "`PassManager.passes()` and `StagedPassManager.passes()` were removed in 1.0.0; the list-of-dicts "
    "representation is gone. `to_flow_controller()` now returns a `FlowControllerLinear`.",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "qiskit/transpiler/passmanager.py:323,523 @0.45.2 (absent at 1.0.2)"],
    "method_removal", "reference",
    [M("qiskit.transpiler.PassManager", "passes", False), M("qiskit.transpiler.StagedPassManager", "passes", False)],
    "Before: `pm.passes()`\nAfter: `pm.to_flow_controller().tasks` (per the note).",
))
bcs.append(bc(
    "`qiskit.passmanager.FlowController` class was removed in 1.0.0 (its role is taken by `BaseController`).",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "qiskit/passmanager/flow_controllers.py:195 @0.45.2 (absent at 1.0.2)"],
    "class_removal", "reference", [T("qiskit.passmanager.FlowController")],
    "Use `FlowControllerLinear`, `ConditionalController`, or `DoWhileController` (exported from `qiskit.passmanager`).",
))
bcs.append(bc(
    "`Unroller` transpiler pass was removed in 1.0.0 (deprecated in 0.45); use `BasisTranslator` with "
    "`UnrollCustomDefinitions`.",
    [NOTES + "remove-deprecated-unroller-4693330708c681e0.yaml", "qiskit/transpiler/passes/basis/unroller.py:23 @0.45.2 (absent at 1.0.2)"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller")],
    "Before: `PassManager(Unroller(basis_gates))`\nAfter: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), "
    "BasisTranslator(std_eqlib, basis_gates)])` with `std_eqlib` from `qiskit.circuit.library.standard_gates.equivalence_library` "
    "(per the note; the module exists at 1.0.2).",
))
bcs.append(bc(
    "`NoiseAdaptiveLayout` transpiler pass was removed in 1.0.0 (deprecated in 0.46), together with the "
    "`layout_method` plugin `\"noise_adaptive\"`.",
    [NOTES + "remove-old-noise-passes-7e157023a04f5f16.yaml", "qiskit/transpiler/passes/layout/noise_adaptive_layout.py @0.45.2 (absent at 1.0.2)"],
    "class_removal", "reference", [T("qiskit.transpiler.passes.NoiseAdaptiveLayout")],
    "The note says `VF2Layout` and `VF2PostLayout` supersede it; no line-for-line replacement is given.",
    True,
    "The note gives no exact replacement; the client's noise-aware layout choice must be redesigned."
))
bcs.append(bc(
    "`CrosstalkAdaptiveSchedule` transpiler pass was removed in 1.0.0 (deprecated in 0.46) because no backend "
    "sets the custom properties it needs.",
    [NOTES + "remove-old-noise-passes-7e157023a04f5f16.yaml",
     "qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py @0.45.2 (absent at 1.0.2)"],
    "class_removal", "reference", [T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")],
    "No replacement; the note says the 0.46.x version can be used if still needed.",
    True,
    "No replacement is given; the client must drop the pass or pin Qiskit 0.46.x (which the policy forbids as a repair).",
))
bcs.append(bc(
    "`LinearFunctionsSynthesis` transpiler pass was removed in 1.0.0 (deprecated in 0.40); it was a thin "
    "wrapper around `HighLevelSynthesis`.",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
     "qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py:24 @0.45.2 (class absent at 1.0.2)"],
    "class_removal", "reference", [T("qiskit.transpiler.passes.LinearFunctionsSynthesis")],
    "Before: `LinearFunctionsSynthesis()`\nAfter: `HighLevelSynthesis()` (the note's recommendation).",
))
bcs.append(bc(
    "`default_value_change` of `generate_preset_pass_manager`'s `approximation_degree`: the default changed from "
    "`None` (0.45.2) to `1.0` (1.0.0), so the implicit approximation is no longer applied.",
    [NOTES + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml",
     "qiskit/transpiler/preset_passmanagers/__init__.py:71-86 @0.45.2 (approximation_degree=None) vs :72 @1.0.2 (=1.0)"],
    "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Pass `approximation_degree` explicitly where the old implicit behaviour mattered.",
    True,
    "The old implicit approximation value is not stated in the note; the client must choose the value explicitly.",
    {"omits": [{"name": "approximation_degree", "position": 14}]},
))

# ---- providers ---------------------------------------------------------
for name, param, pos, new_default in [("add_delay", "add_delay", 4, "True"), ("filter_faulty", "filter_faulty", 5, "True")]:
    bcs.append(bc(
        f"`convert_to_target`'s `{param}` default changed from `False` (0.45.2) to `{new_default}` (1.0.0), so "
        "delay instructions are added and faulty instructions are removed by default.",
        [NOTES + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml",
         "qiskit/providers/backend_compat.py:32-40 @0.45.2 vs :32-40 @1.0.2"],
        "default_value_change", "call",
        [T("qiskit.providers.backend_compat.convert_to_target")],
        f"Pass `{param}=False` explicitly to keep the old behaviour.",
        False, "",
        {"omits": [{"name": param, "position": pos}]},
    ))

bcs.append(bc(
    "`qpy.dump`'s `use_symengine` default changed from `False` (0.45.2) to `True` (1.0.0).",
    ["qiskit/qpy/interface.py:74-80 @0.45.2 vs :76-82 @1.0.2", NOTES + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml"],
    "default_value_change", "call", [T("qiskit.qpy.dump")],
    "Pass `use_symengine=False` explicitly where the old default was relied upon; symengine is now a hard requirement (see the environment BC).",
    False, "",
    {"omits": [{"name": "use_symengine", "position": 3}]},
))
bcs.append(bc(
    "`qpy.dump` writes the latest QPY format version by default (new `version` argument, default "
    "`common.QPY_VERSION`); older readers cannot load it.",
    [NOTES + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", NOTES + "add-qpy-version-flag-6bb1756e671fde55.yaml",
     "qiskit/qpy/interface.py:76-82 @1.0.2 (version parameter)"],
    None, "call", [T("qiskit.qpy.dump")],
    "Pass `version=` explicitly when the file must be read by an older release.",
    True,
    "The version number to pass for a given reader was not verified against the QPY documentation.",
))
bcs.append(bc(
    "`qasm3.dump`/`dumps` emit the stabilised OpenQASM 3 `switch` syntax by default (1.0.0); the older form "
    "needs `experimental=ExperimentalFeatures.SWITCH_CASE_V1`.",
    [NOTES + "qasm3-stable-switch-61a10036d1587778.yaml", "qiskit/qasm3/__init__.py @1.0.2 (experimental argument)"],
    None, "call", [T("qiskit.qasm3.dump"), T("qiskit.qasm3.dumps")],
    "Pass `experimental=qasm3.ExperimentalFeatures.SWITCH_CASE_V1` only if the consumer needs the pre-certification syntax.",
    True,
    "Whether the client's consumers need the old syntax is client-specific."
))
bcs.append(bc(
    "`plot_histogram` no longer accepts `QuasiDistribution`, `ProbDistribution` or distribution dicts as `data` "
    "(removed in 1.0.0, deprecated in 0.39). The old-format check is still defined in 1.0.2 but no longer called.",
    [NOTES + "remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml",
     "qiskit/visualization/counts_visualization.py:48-57 @1.0.2 (_is_deprecated_data_format unused); "
     ":63 and :157 @0.45.2 (deprecated path)"],
    None, "call", [T("qiskit.visualization.plot_histogram")],
    "Before: `plot_histogram(quasi_dist)`\nAfter: `plot_distribution(quasi_dist)` (per the note).",
))
bcs.append(bc(
    "`num_to_latex_ket` and `numbers_to_latex_terms` were removed from `qiskit.visualization.state_visualization` in 1.0.0.",
    [NOTES + "fix_11143-d32a262538873a9d.yaml", "qiskit/visualization/state_visualization.py:1288, 1308 @0.45.2 (absent at 1.0.2)"],
    "method_removal", "reference",
    [T("qiskit.visualization.state_visualization.num_to_latex_ket"),
     T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    "Use `sympy.nsimplify` and `sympy.latex`, per the note.",
))
bcs.append(bc(
    "The default style of circuit drawing changed: with `style=None` the matplotlib drawer now resolves the "
    "`\"default\"` name to `\"iqp\"` (1.0.0; it was `\"clifford\"` in 0.45.2). This affects `QuantumCircuit.draw` calls without a `style`.",
    [NOTES + "iqp-default-1.0-d9335e866ac8fdbc.yaml", NOTES + "change-mpl-default-55c19d84713f276c.yaml",
     "qiskit/visualization/circuit/qcstyle.py:212 @1.0.2 (\"iqp\", \"default\"); :307 @0.45.2 (\"default\" -> \"clifford\")"],
    None, "call", [M("qiskit.circuit.QuantumCircuit", "draw", True)],
    "Before: `qc.draw('mpl')`\nAfter: `qc.draw('mpl', style='clifford')` to keep the old look.",
    False, "",
    {"omits": [{"name": "style", "position": 3}]},
))
bcs.append(bc(
    "`InstructionToQobjConverter` and `QobjToInstructionConverter` public `convert_*` methods were removed in 1.0.0 "
    "(they remain private as `_convert_*`); the converter is used through `__call__`.",
    [NOTES + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml",
     "qiskit/qobj/converters/pulse_instruction.py:510-574 and 976-1024 @0.45.2 (no convert_* at 1.0.2)"],
    "method_removal", "reference",
    [M("qiskit.qobj.converters.InstructionToQobjConverter", m, False) for m in
     ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency",
      "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]]
    + [M("qiskit.qobj.converters.QobjToInstructionConverter", m, False) for m in
       ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency"]],
    "Call the converter instance (`InstructionToQobjConverter(...)(schedule)`) instead.",
))

# ---- quantum_info and visualization/misc -----------------------------

# ---- environment and packaging -------------------------------------------
bcs.append(bc(
    "The Python distribution is now `qiskit` (1.0.0); `qiskit-terra` is no longer published. "
    "`pip install -U qiskit` cannot upgrade from 0.46 in place, so a fresh environment is recommended.",
    ["setup.py:59 `name=\"qiskit-terra\"` @0.45.2; pyproject.toml name = \"qiskit\" @1.0.2", NOTES + "prepare-1.0-e13b9b8273055775.yaml"],
    None, "environment", None,
    "Declare `qiskit` (not `qiskit-terra`) in requirements, and rebuild the environment.",
))
bcs.append(bc(
    "Minimum dependency floors changed in 1.0.0: `rustworkx>=0.14.0` (was 0.13.0), `symengine>=0.11` "
    "(was `>=0.9,!=0.10.0` with platform markers), and `psutil` was removed as a dependency.",
    ["requirements.txt @0.45.2 vs @1.0.2", "pyproject.toml dependencies @0.45.2 vs @1.0.2",
     NOTES + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", NOTES + "symengine_1-c907ed541eeb9a02.yaml",
     NOTES + "psutil-dependancy-removed-bf5366f516d92378.yaml"],
    None, "environment", None,
    "Raise the floors in the client's manifests. psutil-dependent code must install it itself; "
    "`parallel_map` process counts may differ.",
))
bcs.append(bc(
    "Platform support changed in 1.0.0: symengine is required on all platforms (i686 Linux, 32-bit "
    "Windows and s390x must build it from source), 32-bit platforms drop to Tier 3 on Python < 3.10, "
    "macOS wheels need 10.12+, and building from source needs Rust 1.70 (was 1.64).",
    [NOTES + "platform-support-f7f693aaf5dec044.yaml", NOTES + "bump-msrv-f1449061b057cac5.yaml"],
    None, "environment", None,
    "Check the client's target platforms; build symengine and Rust 1.70+ where needed.",
))

for i, b in enumerate(bcs):
    b["Id"] = i
    ordered = {k: b[k] for k in ["Id", "BC_description", "Reference", "bc_type", "Changed_object",
                                  "Adaptation_method", "RequireInfoFlag", "RequireInfo"]}
    bcs[i] = ordered

(WORK / "bc_candidate_list.json").write_text(json.dumps({"breaking_changes": bcs}, indent=2) + "\n")
print("BCs:", len(bcs))
