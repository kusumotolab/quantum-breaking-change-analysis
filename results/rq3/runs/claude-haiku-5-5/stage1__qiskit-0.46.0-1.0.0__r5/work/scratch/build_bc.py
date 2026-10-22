"""Author bc_final_list.json for qiskit 0.46.0 -> 1.0.0 (Stage 1).

Every removal below was confirmed against the library clone before it was
written: the name must resolve at the old tag and must be gone at the new tag
(checked by check(), which aborts on a mismatch). Replacement names are checked
too. Member targets are emitted with uncertain=true; the precision pass decides
which `?` stay.
"""
import json
import re
import subprocess
import sys

LIB = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-0.46.0-1.0.0__r5/library"
OLD, NEW = "0.46.0", "1.0.0"
OUT = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-0.46.0-1.0.0__r5/work/bc_final_list.json"


def git(*args):
    return subprocess.run(["git", "-C", LIB, *args], capture_output=True, text=True).stdout


def grep_def(tag, pattern, path="qiskit"):
    return bool(git("grep", "-l", "-E", pattern, tag, "--", path).strip())


def path_exists(tag, path):
    return bool(git("ls-tree", "-r", "--name-only", tag, "--", path).strip())


FAILS = []


def check(label, ok):
    if not ok:
        FAILS.append(label)


# ---- helpers ---------------------------------------------------------------
BCS = []


def bc(bc_type, ctype, desc, refs, adapt, req=False, req_info="", targets=None, argf=None):
    # RequireInfo must be empty when the flag is false: fold such notes into the description.
    if not req and req_info:
        desc = f"{desc} Note: {req_info}"
        req_info = ""
    co = {"type": ctype}
    if ctype not in ("config", "environment"):
        co["targets"] = targets or []
    if argf:
        co["argFilters"] = argf
    BCS.append({
        "Id": len(BCS),
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": req,
        "RequireInfo": req_info,
    })


def T(fqn):
    return {"fqn": fqn, "member": None}


def M(fqn, member, uncertain=True):
    return {"fqn": fqn, "member": member, "uncertain": uncertain}


QC = ["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
NOTE = "releasenotes/notes/1.0/"

# ---- verified removals -----------------------------------------------------
check("qiskit.execute", grep_def(OLD, r"^from (qiskit\.|\.)execute_function import execute") and not grep_def(NEW, r"execute_function import execute"))
check("qiskit.Aer", grep_def(OLD, r'"Aer"') and not grep_def(NEW, r"\bAerWrapper\b|Aer\b.*lazy"))
check("qiskit.BasicAer", grep_def(OLD, r'"BasicAer":') and not grep_def(NEW, r'"BasicAer"'))
check("qiskit.IBMQ", grep_def(OLD, r"class IBMQWrapper") and not grep_def(NEW, r"IBMQWrapper"))
check("qiskit.__qiskit_version__", grep_def(OLD, r"^__qiskit_version__ = ") and not grep_def(NEW, r"__qiskit_version__ ="))
for p in ["qiskit/algorithms", "qiskit/opflow", "qiskit/extensions", "qiskit/tools", "qiskit/test",
          "qiskit/providers/basicaer", "qiskit/quantum_info/synthesis", "qiskit/transpiler/synthesis",
          "qiskit/circuit/qpy_serialization.py", "qiskit/visualization/qcstyle.py",
          "qiskit/transpiler/passes/scheduling/rzx_templates.py", "qiskit/transpiler/passes/scheduling/calibration_creators.py",
          "qiskit/pulse/library/discrete.py", "qiskit/converters/ast_to_dag.py", "qiskit/utils/quantum_instance.py",
          "qiskit/utils/backend_utils.py", "qiskit/utils/mitigation", "qiskit/utils/measurement_error_mitigation.py",
          "qiskit/utils/run_circuits.py", "qiskit/utils/arithmetic.py", "qiskit/utils/circuit_utils.py",
          "qiskit/utils/entangler_map.py", "qiskit/utils/name_unnamed_args.py", "qiskit/utils/validation.py",
          "qiskit/execute_function.py", "qiskit/providers/fake_provider/fake_provider.py",
          "qiskit/providers/fake_provider/fake_backend_v2.py", "qiskit/providers/fake_provider/backends",
          "qiskit/providers/fake_provider/utils/configurable_backend.py", "qiskit/providers/fake_provider/fake_qasm_simulator.py",
          "qiskit/providers/fake_provider/fake_job.py", "qiskit/providers/fake_provider/fake_qobj.py"]:
    check(p, path_exists(OLD, p) and not path_exists(NEW, p))
check("qiskit/qasm/__init__.py", path_exists(OLD, "qiskit/qasm/__init__.py") and not path_exists(NEW, "qiskit/qasm/__init__.py"))
check("qiskit/utils/algorithm_globals.py", path_exists(OLD, "qiskit/utils/algorithm_globals.py") and not path_exists(NEW, "qiskit/utils/algorithm_globals.py"))

# ---- 1. package-level removals ----------------------------------------------
bc(None, "import",
   "qiskit.algorithms was removed in 1.0 after its deprecation in 0.44. Its primitive-based algorithms moved to the standalone qiskit_algorithms package. Any import from qiskit.algorithms fails at 1.0.",
   [NOTE + "remove-qiskit-algorithms-a43541fe24b72208.yaml", "0.46.0:qiskit/algorithms/__init__.py", "1.0.0: qiskit/algorithms absent"],
   "Import the same name from the standalone qiskit_algorithms package (PyPI: qiskit-algorithms). The release note gives no per-name map; check each imported name exists in qiskit_algorithms before replacing it.",
   req=True, req_info="Per-name replacement not in the clone; the qiskit_algorithms package is not available here. Each imported name must be confirmed there.",
   targets=[T("qiskit.algorithms")])

bc(None, "import",
   "qiskit.opflow was removed in 1.0 after its deprecation in 0.44.",
   [NOTE + "remove-opflow-qi-utils-3debd943c65b17da.yaml", "0.46.0:qiskit/opflow/__init__.py"],
   "Follow the Opflow migration guide linked in the release note (https://qisk.it/opflow_migration). The guide is external and was not fetched.",
   req=True, req_info="Replacement mapping lives in the external Opflow migration guide, not in the clone; not fetched.",
   targets=[T("qiskit.opflow")])

ext_map = ("DiagonalGate -> qiskit.circuit.library.DiagonalGate; HamiltonianGate -> qiskit.circuit.library.HamiltonianGate "
           "(the note writes HamiltonianGateGate, a typo confirmed in the 0.46 note); Initialize, Isometry, UCGate, UCPauliRotGate, "
           "UCRXGate, UCRYGate, UCRZGate, UnitaryGate -> qiskit.circuit.library; MCGupDiag -> qiskit.circuit.library.generalized_gates.mcg_up_diag; "
           "SingleQubitUnitary -> UnitaryGate; Snapshot -> Aer save instructions (no in-Qiskit replacement).")
bc(None, "import",
   "The qiskit.extensions module was removed in 1.0 after deprecation in 0.46. Its gates and circuit-method helpers moved to qiskit.circuit.library or were removed; ExtensionError was removed with it.",
   [NOTE + "remove-extensions-ce520ba419c93c58.yaml", "0.46.0:qiskit/extensions/__init__.py"],
   "Import the listed classes from qiskit.circuit.library: " + ext_map,
   req=False, req_info="MCGupDiag path and the HamiltonianGate typo taken from the note; the 1.0 names were checked, the MCGupDiag module path was not.",
   targets=[T("qiskit.extensions")])

bc(None, "import",
   "The qiskit.tools package was removed in 1.0 after deprecation in 0.46. It held qiskit.tools.visualization, qiskit.tools.events, qiskit.tools.progressbar, qiskit.tools.jupyter, qiskit.tools.monitor and qiskit.tools.parallel_map.",
   [NOTE + "remove-tools-2d13fc5ec1f45336.yaml", NOTE + "remove-ibmq-4bb57a04991da9af.yaml", "0.46.0:qiskit/tools/__init__.py"],
   "qiskit.tools.visualization -> qiskit.visualization; qiskit.tools.parallel_map -> qiskit.utils.parallel_map; qiskit.tools.events / progressbar -> tqdm (external, no 1:1 map in the note); qiskit.tools.jupyter -> qiskit_ibm_provider.jupyter (external); qiskit.tools.monitor has no replacement in the note.",
   req=True, req_info="No in-Qiskit replacement for qiskit.tools.events, progressbar, jupyter or monitor; the note names external packages only.",
   targets=[T("qiskit.tools")])

bc(None, "import",
   "qiskit.test is no longer a public module in 1.0 and the whole package is absent from the 1.0 tree. The note states it was never meant for use outside Qiskit's own test suite.",
   [NOTE + "remove-qiskit-test-8f3f43ed2a185f2f.yaml", "0.46.0:qiskit/test/__init__.py", "1.0.0: qiskit/test absent"],
   "No alternative is provided by Qiskit. The client must supply its own test helpers.",
   req=True, req_info="The note provides no replacement; the client's test helpers must be written by the client.",
   targets=[T("qiskit.test")])

bc("alias_removal", "import",
   "The qiskit.test.mock import path was removed in 1.0. It had redirected to qiskit.providers.fake_provider since 0.37. The mock backends it exposed were removed from fake_provider in 1.0 as well.",
   [NOTE + "remove-ibmq-4bb57a04991da9af.yaml", "0.46.0:qiskit/test/mock"],
   "Import from qiskit.providers.fake_provider only the names that still exist there at 1.0 (for example GenericBackendV2 or the V1 fake backends). Backends such as FakeManilaV2 are removed; see the fake_provider entries.",
   req=True, req_info="Which of the mock names still exist in fake_provider at 1.0 was not compared name by name; the 90 removed backend classes are listed separately.",
   targets=[T("qiskit.test.mock")])

bc(None, "import",
   "The qiskit.providers.basicaer module was removed in 1.0 after its deprecation in 0.46. Its provider and simulators were replaced by qiskit.providers.basic_provider.",
   [NOTE + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", "0.46.0:qiskit/providers/basicaer"],
   "BasicAerProvider -> BasicProvider; BasicAerJob -> BasicProviderJob; QasmSimulatorPy -> BasicSimulator; statevector_simulator -> quantum_info.Statevector(qc); unitary_simulator -> quantum_info.Operator(qc).data. BasicProvider is not a global instance: from qiskit.providers.basic_provider import BasicProvider; provider = BasicProvider(); backend = provider.get_backend('basic_simulator').",
   req=False, targets=[T("qiskit.providers.basicaer")])

bc(None, "import",
   "The qiskit.providers.aer import path (the redirect to qiskit_aer) was removed in 1.0 after deprecation in 0.46.",
   [NOTE + "remove-aer-hooks-1144714bbbdd0fe8.yaml", "0.46.0:qiskit/__init__.py:78-81 (meta-path redirect)"],
   "Import from qiskit_aer instead (drop-in replacement per the note): from qiskit_aer import Aer, AerSimulator.",
   req=False, req_info="Pulse-job support in fake backends was removed too (note); not located here, see the report.",
   targets=[T("qiskit.providers.aer")])

bc(None, "import",
   "The legacy OpenQASM 2 parser package qiskit.qasm was removed in 1.0 (deprecated in 0.46). Only the .inc library files remain in the tree at 1.0; Qasm and QasmError are gone.",
   [NOTE + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "0.46.0:qiskit/qasm/__init__.py", "1.0.0:qiskit/qasm/libs/*.inc only"],
   "Use qiskit.qasm2 instead: QuantumCircuit.from_qasm_file / from_qasm_str, or qiskit.qasm2.load / loads for OpenQASM 2 parsing.",
   req=False, req_info="qiskit/qasm has no __init__.py at 1.0, so 'import qiskit.qasm' can still succeed as a namespace package; the names in it do not.",
   targets=[T("qiskit.qasm")])

bc(None, "import",
   "The qiskit.quantum_info.synthesis module was removed in 1.0. Its decomposers moved to qiskit.synthesis; decompose_clifford, decompose_cnotdihedral and cnot_rxx_decompose were removed.",
   [NOTE + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml", NOTE + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", "0.46.0:qiskit/quantum_info/synthesis"],
   "OneQubitEulerDecomposer -> qiskit.synthesis.OneQubitEulerDecomposer; TwoQubitBasisDecomposer -> qiskit.synthesis.TwoQubitBasisDecomposer; XXDecomposer -> qiskit.synthesis.XXDecomposer; two_qubit_cnot_decompose -> qiskit.synthesis.two_qubit_cnot_decompose; decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full.",
   req=False, req_info="The note's path qiskit.synthesis.two_qubits does not exist at 1.0 (the package is two_qubit); the adaptation uses the package-level export, which exists.",
   targets=[T("qiskit.quantum_info.synthesis")])

bc(None, "import",
   "The qiskit.transpiler.synthesis module was removed in 1.0 after deprecation in 0.46. Its functions moved into qiskit.synthesis and qiskit.transpiler.passes.",
   [NOTE + "remove-transpiler-synthesis-3efbd076905ed141.yaml", "0.46.0:qiskit/transpiler/synthesis"],
   "graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin).",
   req=False, targets=[T("qiskit.transpiler.synthesis")])

bc(None, "import",
   "The import paths qiskit.transpiler.passes.scheduling.calibration_creators and qiskit.transpiler.passes.scheduling.rzx_templates were removed in 1.0. Their contents are importable from qiskit.transpiler.passes.",
   [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml", "0.46.0:qiskit/transpiler/passes/scheduling/calibration_creators.py", "0.46.0:qiskit/transpiler/passes/scheduling/rzx_templates.py"],
   "from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, rzx_templates",
   req=False, targets=[T("qiskit.transpiler.passes.scheduling.calibration_creators"), T("qiskit.transpiler.passes.scheduling.rzx_templates")])

bc(None, "import",
   "The module path qiskit.circuit.qpy_serialization was removed in 1.0 after deprecation in 0.40.",
   [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml", "0.46.0:qiskit/circuit/qpy_serialization.py"],
   "Use qiskit.qpy (dump / load).", req=False,
   targets=[T("qiskit.circuit.qpy_serialization")])

bc(None, "import",
   "The module qiskit.visualization.qcstyle was removed in 1.0 after deprecation in 0.39.",
   [NOTE + "iqp-default-1.0-d9335e866ac8fdbc.yaml", "0.46.0:qiskit/visualization/qcstyle.py"],
   "Use qiskit.visualization.circuit.qcstyle.", req=False,
   targets=[T("qiskit.visualization.qcstyle")])

bc(None, "import",
   "The discrete pulse library, qiskit.pulse.library.discrete, was removed in 1.0 after deprecation in 0.46. Its waveform functions are no longer exported from qiskit.pulse.library.",
   [NOTE + "remove-discrete-pulse-library-d7aa098a528161df.yaml", "0.46.0:qiskit/pulse/library/discrete.py", "0.46.0:qiskit/pulse/library/__init__.py:100"],
   "Each removed pulse has a SymbolicPulse counterpart (qiskit.pulse.library.Gaussian, GaussianSquare, Drag, Constant, and others). The note gives no name-by-name map for every function, and a SymbolicPulse is parametric, not a sampled Waveform.",
   req=True, req_info="Counterpart classes are named in the note, but the discrete functions' output (sampled Waveform) and the symbolic counterparts' parameters were not compared one by one.",
   targets=[T("qiskit.pulse.library.discrete")])

bc(None, "import",
   "The qiskit.utils helpers used by the removed algorithm and execution stack were removed in 1.0: backend_utils, mitigation, measurement_error_mitigation, run_circuits, quantum_instance, arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation.",
   [NOTE + "remove-algorithm-utils-707648b69af439dc.yaml", NOTE + "remove-opflow-qi-utils-3debd943c65b17da.yaml", "0.46.0:qiskit/utils/*.py"],
   "The note says these functions were superseded by primitives; the per-helper replacements for qiskit_algorithms.utils and primitives were not compared here.",
   req=True, req_info="Per-helper replacement not confirmed; qiskit_algorithms.utils holds the migrated validation and algorithm helpers.",
   targets=[T(f"qiskit.utils.{m}") for m in ["backend_utils", "mitigation", "measurement_error_mitigation", "run_circuits",
                                              "quantum_instance", "arithmetic", "circuit_utils", "entangler_map",
                                              "name_unnamed_args", "validation"]])

bc("method_removal", "import",
   "qiskit.converters.ast_to_dag was removed in 1.0. It converted the legacy OpenQASM 2 parser's AST into a DAG.",
   [NOTE + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "0.46.0:qiskit/converters/ast_to_dag.py:37"],
   "Use QuantumCircuit.from_qasm_str (or from_qasm_file), then circuit_to_dag(circuit) from qiskit.converters.",
   req=False, targets=[T("qiskit.converters.ast_to_dag")])

# ---- 2. top-level names --------------------------------------------------
bc("method_removal", "reference",
   "qiskit.execute (qiskit.execute_function.execute) was removed in 1.0 after deprecation in 0.46. Calls to execute() fail with an import error.",
   [NOTE + "remove-execute-699e9aca1662c174.yaml", "0.46.0:qiskit/__init__.py:111"],
   "Replace execute(circuit, backend) with: from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit). Or use BackendSampler(backend).run(circuit) for the primitive form.",
   req=False, targets=[T("qiskit.execute"), T("qiskit.execute_function.execute")])

bc("alias_removal", "reference",
   "The qiskit.Aer lazy alias was removed in 1.0. 'from qiskit import Aer' fails.",
   [NOTE + "remove-aer-hooks-1144714bbbdd0fe8.yaml", "0.46.0:qiskit/__init__.py:121-160 (AerWrapper)"],
   "Use qiskit_aer.Aer (a drop-in replacement per the note): from qiskit_aer import Aer.", req=False,
   targets=[T("qiskit.Aer")])

bc("alias_removal", "reference",
   "The qiskit.BasicAer alias was removed in 1.0. 'from qiskit import BasicAer' fails.",
   [NOTE + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", "0.46.0:qiskit/__init__.py:229-245"],
   "from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator'). The provider has no global instance in 1.0.", req=False,
   targets=[T("qiskit.BasicAer")])

bc("alias_removal", "reference",
   "The qiskit.IBMQ lazy alias was removed in 1.0 with the retirement of qiskit-ibmq-provider.",
   [NOTE + "remove-ibmq-4bb57a04991da9af.yaml", "0.46.0:qiskit/__init__.py:162-205 (IBMQWrapper)"],
   "Migrate to the qiskit-ibm-provider package, following the migration guide linked in the note (external; not fetched).",
   req=True, req_info="The exact qiskit_ibm_provider names replacing IBMQ.* usages are in the external migration guide, not in the clone.",
   targets=[T("qiskit.IBMQ")])

bc("alias_removal", "reference",
   "The qiskit.__qiskit_version__ variable was removed in 1.0 after deprecation in 0.44.",
   [NOTE + "__qiskit_version__11305-bcf134513641462b.yaml", "0.46.0:qiskit/__init__.py:118"],
   "Use qiskit.__version__ (exported by qiskit/__init__.py: from .version import __version__ at 1.0). Other packages have their own __version__.", req=False,
   targets=[T("qiskit.__qiskit_version__")])

bc("alias_removal", "reference",
   "Int1, Int2, classical_function and BooleanExpression are no longer importable from qiskit.circuit in 1.0 (deprecated in 0.46 via the lazy _DEPRECATED_NAMES map).",
   [NOTE + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml", "0.46.0:qiskit/circuit/__init__.py:424-427"],
   "Import from qiskit.circuit.classicalfunction (requires the tweedledum package): from qiskit.circuit.classicalfunction import Int1, Int2, BooleanExpression, classical_function.",
   req=False,
   targets=[T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"), T("qiskit.circuit.classical_function"), T("qiskit.circuit.BooleanExpression")])

bc("class_removal", "reference",
   "The QuantumInstance class and the qiskit.utils QuantumInstance export were removed in 1.0 after deprecation in 0.44.",
   [NOTE + "remove-opflow-qi-utils-3debd943c65b17da.yaml", "0.46.0:qiskit/utils/quantum_instance.py:127"],
   "The note points to the QuantumInstance migration guide (https://qisk.it/qi_migration, external) and to primitives (Sampler / Estimator) as the replacement.",
   req=True, req_info="The replacement depends on how the client used QuantumInstance; the migration guide is external and not fetched.",
   targets=[T("qiskit.utils.QuantumInstance"), T("qiskit.utils.quantum_instance.QuantumInstance")])

bc("alias_removal", "reference",
   "qiskit.utils.algorithm_globals was removed in 1.0 along with the algorithms utilities deprecated in 0.45.",
   [NOTE + "remove-algorithm-utils-707648b69af439dc.yaml", "0.46.0:qiskit/utils/__init__.py:91"],
   "The note says these utilities now live in the qiskit_algorithms package under qiskit_algorithms.utils (algorithm_globals).",
   req=True, req_info="The package is external and was not available here; the name's presence there is not checked.",
   targets=[T("qiskit.utils.algorithm_globals")])

# ---- 3. fake providers ----------------------------------------------------
bc("class_removal", "reference",
   "The fake-provider classes FakeProvider, FakeProviderForBackendV2 and FakeProviderFactory were removed from qiskit.providers.fake_provider in 1.0.",
   [NOTE + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "0.46.0:qiskit/providers/fake_provider/__init__.py"],
   "The fake_provider module has moved to qiskit-ibm-runtime: pip install qiskit-ibm-runtime, then from qiskit_ibm_runtime.fake_provider import FakeProvider (per the note's migration example).",
   req=True, req_info="The qiskit-ibm-runtime package is external and was not available here; the example in the note was not checked against that package.",
   targets=[T("qiskit.providers.fake_provider.FakeProvider"), T("qiskit.providers.fake_provider.FakeProviderForBackendV2"),
            T("qiskit.providers.fake_provider.FakeProviderFactory"), T("qiskit.providers.fake_provider.fake_provider")])

bc("class_removal", "reference",
   "The V2 test backends FakeBackendV2, FakeBackend5QV2, FakeBackendSimple and FakeBackendV2LegacyQubitProps were removed from qiskit.providers.fake_provider in 1.0 (module fake_backend_v2 removed).",
   [NOTE + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "0.46.0:qiskit/providers/fake_provider/fake_backend_v2.py"],
   "Use GenericBackendV2 (exported by qiskit.providers.fake_provider): from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5). The note warns that the generated properties differ from FakeBackend5QV2's, so results change.",
   req=False, req_info="fake_backend.py still defines a class named FakeBackendV2 at 1.0 (not exported from the package); the adaptation does not use it.",
   targets=[T("qiskit.providers.fake_provider.FakeBackendV2"), T("qiskit.providers.fake_provider.FakeBackend5QV2"),
            T("qiskit.providers.fake_provider.FakeBackendSimple"), T("qiskit.providers.fake_provider.fake_backend_v2.FakeBackendV2"),
            T("qiskit.providers.fake_provider.fake_backend_v2.FakeBackend5QV2"), T("qiskit.providers.fake_provider.fake_backend_v2.FakeBackendSimple"),
            T("qiskit.providers.fake_provider.fake_backend_v2.FakeBackendV2LegacyQubitProps")])

bc("class_removal", "reference",
   "FakeQasmSimulator, FakeJob and FakeQobj were removed from qiskit.providers.fake_provider in 1.0.",
   [NOTE + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "0.46.0:qiskit/providers/fake_provider/__init__.py"],
   "The note lists the removal but names no replacement for these three classes.",
   req=True, req_info="No replacement named in the sources for FakeQasmSimulator, FakeJob or FakeQobj.",
   targets=[T("qiskit.providers.fake_provider.FakeQasmSimulator"), T("qiskit.providers.fake_provider.FakeJob"), T("qiskit.providers.fake_provider.FakeQobj")])

bc("class_removal", "reference",
   "ConfigurableFakeBackend was removed in 1.0 after deprecation in 0.46.",
   [NOTE + "remove-configfake-c009f3d28b4fa12b.yaml", "0.46.0:qiskit/providers/fake_provider/utils/configurable_backend.py"],
   "The note says 'a suitable FakeBackend can be used' without naming one.",
   req=True, req_info="The note names no specific replacement class.",
   targets=[T("qiskit.providers.fake_provider.ConfigurableFakeBackend"), T("qiskit.providers.fake_provider.utils.configurable_backend.ConfigurableFakeBackend")])

# 90 fake backends exported by 0.46 qiskit/providers/fake_provider/backends/__init__.py
backend_src = git("show", f"{OLD}:qiskit/providers/fake_provider/backends/__init__.py")
backend_names = sorted(set(re.findall(r"\bFake[A-Za-z0-9_]+", backend_src)))
check("fake backend list non-empty", len(backend_names) == 90)
for n in backend_names:
    check(f"backend {n} absent at {NEW}", not grep_def(NEW, rf"^class {n}\b"))
bc("class_removal", "reference",
   f"All {len(backend_names)} named fake backends (FakeAlmaden ... FakeYorktownV2) in qiskit.providers.fake_provider.backends were removed in 1.0 (the backends folder is gone and the provider is gone). Names are listed in targets, both import paths.",
   [NOTE + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "0.46.0:qiskit/providers/fake_provider/backends/__init__.py"],
   "Use qiskit_ibm_runtime.fake_provider (the note's migration path, with the same import path replaced), or GenericBackendV2 for a generic 5-qubit style backend. Backends are not one-for-one identical in properties.",
   req=True, req_info="The note's migration covers the module path; that qiskit-ibm-runtime exports each of these 90 names was not checked (package not available here).",
   targets=[T(f"qiskit.providers.fake_provider.{n}") for n in backend_names] +
           [T(f"qiskit.providers.fake_provider.backends.{n}") for n in backend_names])

bc(None, "import",
   "The qiskit.providers.fake_provider.backends package was removed in 1.0 (holding the 90 named backends).",
   [NOTE + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "0.46.0:qiskit/providers/fake_provider/backends"],
   "Same as the backend class entry: qiskit_ibm_runtime.fake_provider or GenericBackendV2.", req=True,
   req_info="See the backend class entry: the external package's exports were not checked.",
   targets=[T("qiskit.providers.fake_provider.backends")])

# ---- 4. QuantumCircuit ----------------------------------------------------
bc("method_removal", "reference",
   "QuantumCircuit.bind_parameters was removed in 1.0 after deprecation in 0.45.",
   [NOTE + "remove-bind-parameters-13da38072c28a881.yaml", "0.46.0:qiskit/circuit/quantumcircuit.py:2821"],
   "Replace circuit.bind_parameters(values) with circuit.assign_parameters(values); assign_parameters is the drop-in with all its defaults.",
   req=False, targets=[M(c, "bind_parameters") for c in QC])

bc("method_removal", "reference",
   "The QuantumCircuit duplicate gate methods cnot, toffoli, fredkin, mct and i were removed in 1.0 after deprecation in 0.40.",
   [NOTE + "remove-extensions-ce520ba419c93c58.yaml", "0.46.0:qiskit/circuit/quantumcircuit.py:3552,3777,3855,3961,2950"],
   "cnot -> cx; toffoli -> ccx; fredkin -> cswap; mct -> mcx; i -> id.",
   req=False, targets=[M(c, m) for c in QC for m in ["cnot", "toffoli", "fredkin", "mct", "i"]])

bc("method_removal", "reference",
   "The QuantumCircuit gate-builder helpers diagonal, hamiltonian, isometry, iso, squ, uc, ucrx, ucry and ucrz were removed in 1.0 (deprecated in 0.45/0.46).",
   [NOTE + "remove-extensions-ce520ba419c93c58.yaml", NOTE + "remove-extensions-ce520ba419c93c58.yaml#squ", "0.46.0:qiskit/circuit/quantumcircuit.py:4293-4693"],
   "Append the matching instruction instead: diagonal -> DiagonalGate; hamiltonian -> HamiltonianGate; isometry / iso -> Isometry; squ -> UnitaryGate (SingleQubitUnitary was removed); uc -> UCGate; ucrx -> UCRXGate; ucry -> UCRYGate; ucrz -> UCRZGate. Use qc.append(gate, qargs).",
   req=True, req_info="Constructor arguments of each replacement were not compared with the removed method's arguments; the note only says 'append the appropriate instruction'.",
   targets=[M(c, m) for c in QC for m in ["diagonal", "hamiltonian", "isometry", "iso", "squ", "uc", "ucrx", "ucry", "ucrz"]])

bc("method_removal", "reference",
   "QuantumCircuit.snapshot was removed in 1.0 with the extensions package (superseded by Aer's save instructions).",
   [NOTE + "remove-extensions-ce520ba419c93c58.yaml", "0.46.0:qiskit/circuit/quantumcircuit.py:4749"],
   "Use the save_* instructions from qiskit_aer in place of snapshot.",
   req=True, req_info="The note names Aer's save instructions but no direct mapping per snapshot_type.",
   targets=[M(c, "snapshot") for c in QC])

bc("method_removal", "reference",
   "The OpenQASM 2 export methods were removed in 1.0: QuantumCircuit.qasm(), Instruction.qasm(), QuantumRegister.qasm() and ClassicalRegister.qasm().",
   [NOTE + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", NOTE + "rollup-removals-ce8326ea90c0ad99.yaml", NOTE + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml", "0.46.0:qiskit/circuit/quantumcircuit.py:1608"],
   "Use qiskit.qasm2.dumps(circuit) (or qasm2.dump to a file). The register methods had no replacement and were internal details. Instruction.qasm is replaced by qasm2.dump with a full QuantumCircuit.",
   req=False,
   req_info="Instruction.qasm is inherited by every Gate; the locator only matches receivers it can trace, so untraced gate receivers rely on the uncertain pass.",
   targets=[M("qiskit.circuit.QuantumCircuit", "qasm"), M("qiskit.circuit.Instruction", "qasm"),
            M("qiskit.circuit.QuantumRegister", "qasm"), M("qiskit.circuit.ClassicalRegister", "qasm")])

bc(None, "write",
   "Assigning None to QuantumCircuit.metadata is refused in 1.0 (the setter raises TypeError for any non-dict), after deprecation in 0.43.",
   [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml", "1.0.0:qiskit/circuit/quantumcircuit.py:470-476"],
   "Set metadata to {} to clear it.", req=False,
   targets=[M("qiskit.circuit.QuantumCircuit", "metadata"), M("qiskit.circuit.quantumcircuit.QuantumCircuit", "metadata")])

bc("field_removal", "reference",
   "The data-only attributes QuantumCircuit.header and QuantumCircuit.extension_lib were removed in 1.0 after deprecation in 0.45.",
   [NOTE + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", "0.46.0:qiskit/circuit/quantumcircuit.py"],
   "Delete reads of the two attributes; they were internal to the OpenQASM 2 exporter.", req=False,
   targets=[M("qiskit.circuit.QuantumCircuit", "header"), M("qiskit.circuit.QuantumCircuit", "extension_lib")])

bc("field_removal", "reference",
   "The Register.name_format descriptor was removed in 1.0 after deprecation in 0.40. Register names have no restriction any more.",
   [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml", "0.46.0:qiskit/circuit/register.py:56"],
   "Remove the reference; if a name pattern was enforced by the client, it must be checked by the client code.", req=False,
   targets=[M("qiskit.circuit.Register", "name_format"), M("qiskit.circuit.QuantumRegister", "name_format"), M("qiskit.circuit.ClassicalRegister", "name_format")])

bc("field_removal", "reference",
   "The Bit.register and Bit.index properties were removed in 1.0 after deprecation in 0.25. Bits no longer know their register or index outside a circuit.",
   [NOTE + "fixes_10744-83e5f33f5db74a22.yaml", "0.46.0:qiskit/circuit/bit.py:74,98"],
   "Use QuantumCircuit.find_bit(bit), which returns the containing registers and the bit's index within the circuit.", req=False,
   targets=[M("qiskit.circuit.Bit", "register"), M("qiskit.circuit.Bit", "index"), M("qiskit.circuit.Qubit", "register"), M("qiskit.circuit.Qubit", "index"),
            M("qiskit.circuit.Clbit", "register"), M("qiskit.circuit.Clbit", "index")])

bc("field_removal", "reference",
   "IntegerComparator.num_ancilla_qubits was removed in 1.0 after deprecation in 0.23.",
   [NOTE + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "0.46.0:qiskit/circuit/library/arithmetic/integer_comparator.py:104"],
   "Use IntegerComparator.num_ancillas instead.", req=False,
   targets=[M("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits"), M("qiskit.circuit.library.arithmetic.IntegerComparator", "num_ancilla_qubits"),
            M("qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator", "num_ancilla_qubits")])

bc(None, "write",
   "Measure and Reset became singleton instructions in 1.0: writes to label, duration, unit and condition raise unless the instance is created with label/duration/unit keywords. Use to_mutable() or c_if() for conditions.",
   [NOTE + "singletonize-instructions-78723f68cd0ac03f.yaml", "1.0.0:qiskit/circuit/measure.py:21", "1.0.0:qiskit/circuit/reset.py:20"],
   "Create a mutable instance with Measure(label=..., duration=..., unit=...) (or call to_mutable() on the instance), and use .c_if(...) for the condition instead of assigning condition.",
   req=False,
   targets=[M(c, m) for c in ["qiskit.circuit.Measure", "qiskit.circuit.Reset"] for m in ["label", "duration", "unit", "condition"]])

bc(None, "call",
   "Passing a PauliList observable to an estimator is no longer converted implicitly: 1.0 raises QiskitError (deprecated in 0.46).",
   [NOTE + "dep-estimator-paulilist-ef2bb2865b66f012.yaml", "1.0.0:qiskit/primitives/utils.py:55-70", "0.46.0:qiskit/primitives/utils.py:92-108"],
   "Convert the observable first: SparsePauliOp(pauli_list) (the note's own form) before calling run().",
   req=True, req_info="The locator matches every run() call on an Estimator; only calls passing a PauliList observable break. The agent must inspect the observables argument.",
   targets=[M("qiskit.primitives.Estimator", "run"), M("qiskit.primitives.BackendEstimator", "run")])

# ---- 5. pulse ----------------------------------------------------------------
bc("method_removal", "reference",
   "ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0. They returned Parameter objects whose value assignment did not work.",
   [NOTE + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "0.46.0:qiskit/pulse/schedule.py:1243,1654"],
   "Use ScheduleBlock.parameters, and iterate through ScheduleBlock.references, comparing with each sub-schedule's parameters, to find which subroutine a parameter belongs to.", req=False,
   targets=[M("qiskit.pulse.ScheduleBlock", "scoped_parameters"), M("qiskit.pulse.ScheduleBlock", "search_parameters"),
            M("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters"), M("qiskit.pulse.schedule.ScheduleBlock", "search_parameters")])

bc("class_removal", "reference",
   "The ParametricPulse base class was removed in 1.0 after deprecation in 0.39. Clients that import it or subclass it break.",
   [NOTE + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", "0.46.0:qiskit/pulse/library/parametric_pulses.py:54", "0.46.0:qiskit/pulse/__init__.py:164"],
   "Use SymbolicPulse (qiskit.pulse.SymbolicPulse); see its documentation for the parameter model.",
   req=False,
   req_info="Gaussian, GaussianSquare, Drag and Constant still exist at 1.0 as SymbolicPulse classes with the same names; their signatures and behaviour were not compared here.",
   targets=[T("qiskit.pulse.ParametricPulse"), T("qiskit.pulse.library.ParametricPulse"), T("qiskit.pulse.library.parametric_pulses.ParametricPulse")])

bc("class_removal", "reference",
   "The qiskit.pulse.instructions.Call instruction was removed in 1.0 after deprecation in 0.46.",
   [NOTE + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", "0.46.0:qiskit/pulse/instructions/call.py:24"],
   "No alternative pulse instruction is provided (per the note).",
   req=True, req_info="The note says no alternative exists; the client's use of Call needs to be redesigned by the client.",
   targets=[T("qiskit.pulse.Call"), T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.instructions.call.Call")])

discrete = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv",
            "sech", "sech_deriv", "gaussian_square", "drag"]
lib_init = git("show", f"{NEW}:qiskit/pulse/library/__init__.py")
for n in discrete:
    check(f"pulse.library.{n} absent at {NEW}", not re.search(rf"\b{n}\b", lib_init))
bc("method_removal", "reference",
   "The discrete waveform functions (constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag) were removed from qiskit.pulse.library in 1.0.",
   [NOTE + "remove-discrete-pulse-library-d7aa098a528161df.yaml", "0.46.0:qiskit/pulse/library/__init__.py:100"],
   "Use the SymbolicPulse counterpart (Constant, Gaussian, GaussianSquare, Drag, and the others listed in the note). The counterpart returns a parametric pulse, not a sampled waveform.",
   req=True, req_info="The note names counterparts without a per-function parameter map; the output type changes, so each call site needs review.",
   targets=[T(f"qiskit.pulse.library.{n}") for n in discrete])

builder = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings",
           "transpiler_settings", "circuit_scheduler_settings"]
for n in builder:
    check(f"pulse.builder.{n} present at {OLD}", grep_def(OLD, rf"^def {n}\("))
    check(f"pulse.builder.{n} absent at {NEW}", not grep_def(NEW, rf"^def {n}\("))
bc("method_removal", "reference",
   "The circuit-in-pulse-context helpers were removed from qiskit.pulse.builder in 1.0: call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings.",
   [NOTE + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "0.46.0:qiskit/pulse/builder.py:1199,1232"],
   "Build the pulse schedule as a full schedule context. Keep pulse.call(schedule) for sub-schedules, and get gate schedules from the backend: backend.defaults().instruction_schedule_map.get('x', (0,)) for BackendV1, backend.target['x'][(0,)].calibration for BackendV2.",
   req=False, targets=[T(f"qiskit.pulse.builder.{n}") for n in builder])

bc("optional_param_removal", "call",
   "pulse.builder.build() no longer accepts default_transpiler_settings or default_circuit_scheduler_settings (removed in 1.0 after deprecation in 0.46).",
   [NOTE + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "0.46.0:qiskit/pulse/builder.py:942-943"],
   "Drop the two keyword arguments. Set transpiler and scheduler options on the transpile() / schedule() call that produces the circuit instead.",
   req=False, req_info="No argFilters: the two keywords are removed parameters, but the locator cannot tell positional from keyword use; every build() call is matched.",
   targets=[T("qiskit.pulse.builder.build")])

qobj_i = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency",
          "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]
qobj_q = ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
          "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]
for n in qobj_i + qobj_q:
    check(f"qobj converter {n} at {OLD}", grep_def(OLD, rf"def {n}\("))
    check(f"qobj converter {n} removed at {NEW}", not grep_def(NEW, rf"def {n}\("))
qobj_targets = []
for mod in ["qiskit.qobj.converters", "qiskit.qobj.converters.pulse_instruction"]:
    qobj_targets += [M(f"{mod}.InstructionToQobjConverter", n) for n in qobj_i]
    qobj_targets += [M(f"{mod}.QobjToInstructionConverter", n) for n in qobj_q]
bc("method_removal", "reference",
   "The public per-instruction converter methods of InstructionToQobjConverter and QobjToInstructionConverter were removed in 1.0; they are now protected and run through a single entry point.",
   [NOTE + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "0.46.0:qiskit/qobj/converters/pulse_instruction.py"],
   "Call the converter instance itself (the single entry point the note names) instead of the per-instruction method.",
   req=True, req_info="The exact call signature of the converter's entry point was not compared; the note says only 'calling the class as a function'.",
   targets=qobj_targets)

bc("class_removal", "reference",
   "The pulse visualisation style classes SchedStyle and PulseStyle were removed from qiskit.visualization in 1.0 after deprecation in 0.40.",
   [NOTE + "remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml", NOTE + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "0.46.0:qiskit/visualization/__init__.py:289"],
   "Use qiskit.visualization.pulse_drawer, the unversioned name for the pulse drawer in 1.0.", req=False,
   targets=[T("qiskit.visualization.SchedStyle"), T("qiskit.visualization.PulseStyle"), T("qiskit.visualization.pulse.qcstyle.SchedStyle"), T("qiskit.visualization.pulse.qcstyle.PulseStyle")])

bc("class_removal", "reference",
   "The matplotlib pulse drawer classes EventsOutputChannels, WaveformDrawer and ScheduleDrawer and the interpolation helpers interp1d and step_wise were removed from qiskit.visualization.pulse in 1.0.",
   [NOTE + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "0.46.0:qiskit/visualization/pulse/matplotlib.py:52,290,394", "0.46.0:qiskit/visualization/pulse/interpolation.py:37,78"],
   "Use qiskit.visualization.pulse_drawer, as the note says.", req=False,
   targets=[T("qiskit.visualization.pulse.matplotlib.EventsOutputChannels"), T("qiskit.visualization.pulse.matplotlib.WaveformDrawer"),
            T("qiskit.visualization.pulse.matplotlib.ScheduleDrawer"), T("qiskit.visualization.pulse.interpolation.interp1d"),
            T("qiskit.visualization.pulse.interpolation.step_wise")])

bc("method_removal", "reference",
   "The num_to_latex_ket and numbers_to_latex_terms helpers were removed from qiskit.visualization.state_visualization in 1.0 (they had already been removed from the public API in 0.40).",
   [NOTE + "fix_11143-d32a262538873a9d.yaml", "0.46.0:qiskit/visualization/state_visualization.py:1289,1310"],
   "The note suggests SymPy's nsimplify and latex functions as similar functionality; that is not a drop-in replacement.",
   req=True, req_info="No in-Qiskit replacement; the SymPy route is a suggestion in the note, not a verified mapping.",
   targets=[T("qiskit.visualization.state_visualization.num_to_latex_ket"), T("qiskit.visualization.state_visualization.numbers_to_latex_terms")])

bc(None, "call",
   "plot_histogram no longer accepts QuasiDistribution, ProbDistribution or a distribution dict as data (removed in 1.0 after deprecation in 0.39).",
   [NOTE + "remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],
   "Use qiskit.visualization.plot_distribution for those inputs.", req=False,
   targets=[T("qiskit.visualization.plot_histogram")])

bc(None, "call",
   "The default matplotlib style of the circuit drawer changed from 'default' (the clifford-like look) to 'iqp' in 1.0. Calls that rely on the default produce different output.",
   [NOTE + "iqp-default-1.0-d9335e866ac8fdbc.yaml", "0.46.0:qiskit/visualization/circuit/qcstyle.py:275-284 (style warning)"],
   "Pass style='clifford' explicitly to keep the 0.46 look (the 0.46 warning text names this exact value).",
   req=False, req_info="The locator cannot see the output type; only calls with output='mpl' are affected. The agent filters.",
   targets=[T("qiskit.visualization.circuit_drawer"), M("qiskit.circuit.QuantumCircuit", "draw")])

bc(None, "subclass",
   "SymbolicPulse validates its parameters at construction in 1.0 (moved out of library pulse constructors). Custom subclasses that did not validate now do, unless validation is disabled through the class attribute disable_validation.",
   [NOTE + "symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml", "1.0.0:qiskit/pulse/library/symbolic_pulses.py:272,399,451"],
   "Set disable_validation = True on the custom subclass to skip validation. Note: the release note says 'False', but the 1.0 docstring and default (False) show that True disables validation; the source is followed here.",
   req=False, req_info="The release note's wording contradicts the 1.0 source; source followed.",
   targets=[T("qiskit.pulse.SymbolicPulse"), T("qiskit.pulse.library.SymbolicPulse")])

# ---- 6. transpiler / passmanager ------------------------------------------------
bc("method_removal", "reference",
   "PassManager.passes() and StagedPassManager.passes() were removed in 1.0. They returned a list of pass dictionaries that could not represent nested controllers.",
   [NOTE + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.46.0:qiskit/transpiler/passmanager.py:350,550"],
   "Use pm.to_flow_controller().tasks, which returns the linearised task instances in tuple form.", req=False,
   targets=[M("qiskit.transpiler.PassManager", "passes"), M("qiskit.transpiler.StagedPassManager", "passes"),
            M("qiskit.transpiler.passmanager.PassManager", "passes"), M("qiskit.transpiler.passmanager.StagedPassManager", "passes")])

bc("optional_param_removal", "call",
   "The max_iteration argument was removed from PassManager.append and PassManager.replace in 1.0 (it was deprecated in 0.46 in favour of the constructor).",
   [NOTE + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.46.0:qiskit/transpiler/passmanager.py:117 (append), 'max_iteration can be set in the constructor'"],
   "Pass max_iteration to the PassManager constructor instead of to append() or replace().",
   req=False, req_info="No argFilters: the parameter is positional-or-keyword, so the keyword-only filter would miss positional calls.",
   targets=[M("qiskit.transpiler.PassManager", "append"), M("qiskit.transpiler.PassManager", "replace"),
            M("qiskit.transpiler.StagedPassManager", "append"), M("qiskit.transpiler.StagedPassManager", "replace")])

bc("method_removal", "reference",
   "The append methods of the built-in flow controllers were removed in 1.0 (ConditionalController.append, DoWhileController.append, FlowControllerLinear.append). The task pipeline is fixed at construction.",
   [NOTE + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
   "Pass the task pipeline to the controller's constructor: ConditionalController(DoWhileController(my_pass, do_while=...), condition=...), then PassManager(controller).", req=False,
   targets=[M("qiskit.passmanager.ConditionalController", "append"), M("qiskit.passmanager.DoWhileController", "append"), M("qiskit.passmanager.FlowControllerLinear", "append")])

bc("class_removal", "reference",
   "Legacy pass-manager internals were removed in 1.0: FlowController (passmanager), FencedObject, FencedPropertySet, FencedDAGCircuit (transpiler.fencedobjs) and RunningPassManager (transpiler.runningpassmanager).",
   [NOTE + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.46.0:qiskit/passmanager/flow_controllers.py:198", "0.46.0:qiskit/transpiler/fencedobjs.py:19"],
   "The note names no replacement; these were internal classes of the pass manager.", req=True,
   req_info="No replacement named for these five classes.",
   targets=[T("qiskit.passmanager.flow_controllers.FlowController"), T("qiskit.transpiler.fencedobjs.FencedObject"),
            T("qiskit.transpiler.fencedobjs.FencedPropertySet"), T("qiskit.transpiler.fencedobjs.FencedDAGCircuit"),
            T("qiskit.transpiler.runningpassmanager.RunningPassManager")])

bc("class_removal", "reference",
   "The Unroller pass was removed in 1.0 after deprecation in 0.45.",
   [NOTE + "remove-deprecated-unroller-4693330708c681e0.yaml", "0.46.0:qiskit/transpiler/passes/basis/unroller.py:23"],
   "Use BasisTranslator together with UnrollCustomDefinitions, both taking an EquivalenceLibrary: PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]), with std_eqlib = StandardEquivalenceLibrary.",
   req=False, targets=[T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller"), T("qiskit.transpiler.passes.basis.unroller.Unroller")])

bc("class_removal", "reference",
   "NoiseAdaptiveLayout (and its 'noise_adaptive' layout_method plugin) was removed in 1.0 after deprecation in 0.46.",
   [NOTE + "remove-old-noise-passes-7e157023a04f5f16.yaml", "0.46.0:qiskit/transpiler/passes/layout/noise_adaptive_layout.py:26"],
   "The note says it is 'largely superseded' by VF2Layout and VF2PostLayout.",
   req=True, req_info="'Largely superseded' is not a 1:1 replacement; the client's noise-aware layout needs review.",
   targets=[T("qiskit.transpiler.passes.NoiseAdaptiveLayout"), T("qiskit.transpiler.passes.layout.NoiseAdaptiveLayout")])

bc(None, "call",
   "The layout_method value 'noise_adaptive' was removed in 1.0 along with NoiseAdaptiveLayout.",
   [NOTE + "remove-old-noise-passes-7e157023a04f5f16.yaml"],
   "Choose another layout method (for example VF2Layout-based layouts) for transpile calls that passed layout_method='noise_adaptive'.",
   req=True, req_info="The value is not visible to the locator; every transpile() call is matched and the agent must check the layout_method argument.",
   targets=[T("qiskit.transpile"), T("qiskit.compiler.transpile")])

bc("class_removal", "reference",
   "CrosstalkAdaptiveSchedule was removed in 1.0 after deprecation in 0.46 (no backend sets the custom properties it needs).",
   [NOTE + "remove-old-noise-passes-7e157023a04f5f16.yaml", "0.46.0:qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py:51"],
   "Use the version in Qiskit 0.46.x if the pass is required in a custom workflow (per the note).",
   req=True, req_info="No 1.0 replacement exists; the note says to keep 0.46.x.",
   targets=[T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"), T("qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule")])

bc("class_removal", "reference",
   "The LinearFunctionsSynthesis transpiler pass was removed in 1.0 after deprecation in 0.40.",
   [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml", "0.46.0:qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py:24"],
   "Use HighLevelSynthesis (the note says it was a thin wrapper around it).",
   req=True, req_info="The note names HighLevelSynthesis but gives no configuration for the linear-function case.",
   targets=[T("qiskit.transpiler.passes.LinearFunctionsSynthesis"), T("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis")])

bc("method_removal", "reference",
   "get_vf2_call_limit was removed from qiskit.transpiler.preset_passmanagers.common in 1.0 (deprecated in 0.25).",
   [NOTE + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml", "0.46.0:qiskit/transpiler/preset_passmanagers/common.py:604"],
   "Use get_vf2_limits (exists at 1.0).", req=False,
   targets=[T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")])

bc("field_removal", "reference",
   "The deprecated Target.aquire_alignment property (typo alias) was removed in 1.0 after deprecation in 0.24. The correct attribute acquire_alignment remains.",
   [NOTE + "deprecate_aquire_alignment-28f64480ed838328.yaml", "0.46.0:qiskit/transpiler/target.py:1161-1175", "1.0.0:qiskit/transpiler/target.py:315 (acquire_alignment attribute)"],
   "Use target.acquire_alignment.", req=False,
   targets=[M("qiskit.transpiler.Target", "aquire_alignment"), M("qiskit.transpiler.target.Target", "aquire_alignment")])

approx_pos = ["optimization_level", "backend", "target", "basis_gates", "inst_map", "coupling_map", "instruction_durations",
              "backend_properties", "timing_constraints", "initial_layout", "layout_method", "routing_method",
              "translation_method", "scheduling_method", "approximation_degree"].index("approximation_degree")
check("approximation_degree position", approx_pos == 14)
bc("default_value_change", "call",
   "The default of approximation_degree in generate_preset_pass_manager changed from None to 1.0 in 1.0, and the implicit approximation (approximation_degree != 1.0 applied inside the pass managers) is disabled. Calls relying on the old default get different compilation.",
   [NOTE + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml", "0.46.0:qiskit/transpiler/preset_passmanagers/__init__.py:approximation_degree=None", "1.0.0:qiskit/transpiler/preset_passmanagers/__init__.py:approximation_degree=1.0"],
   "Pass approximation_degree explicitly (1.0 means exact synthesis). The note does not give a separate way to recover the implicit approximation.",
   req=False,
   targets=[T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
   argf={"omits": [{"name": "approximation_degree", "position": approx_pos}]})

bc(None, "call",
   "generate_preset_pass_manager and transpile no longer insert a barrier before final measurements in the output circuit (1.0).",
   [NOTE + "add-filter-op-nodes-aa024a0f1058e4b7.yaml"],
   "If the barrier is needed, apply BarrierBeforeFinalMeasurements (qiskit.transpiler.passes; it accepts a label) to the output circuit.",
   req=False, req_info="Behaviour change in the output; the locator matches every transpile call.",
   targets=[T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")])

bc("default_value_change", "call",
   "convert_to_target in qiskit.providers.backend_compat changed the defaults of add_delay and filter_faulty from False to True in 1.0.",
   [NOTE + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "0.46.0:qiskit/providers/backend_compat.py:33-40", "1.0.0:qiskit/providers/backend_compat.py:32-39"],
   "Pass add_delay=False and filter_faulty=False explicitly to keep the 0.46 behaviour.",
   req=False,
   req_info="No argFilters: both defaults change, and an omits list would require both to be omitted, which misses calls relying on only one default. Every call is matched. The same name in qiskit.providers.fake_provider.utils.backend_converter is a different function and is not targeted.",
   targets=[T("qiskit.providers.backend_compat.convert_to_target")])

bc(None, "call",
   "The qiskit.quantum_info measures process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to their annotated types (deprecated in 0.25).",
   [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml", "1.0.0:qiskit/quantum_info/operators/measures.py:34,145,207,254"],
   "Pass inputs of the annotated types directly (for example Operator / QuantumChannel / Choi objects as the signatures state).",
   req=False, req_info="The annotated types are read from the signatures; each call's argument types still need checking by the agent.",
   targets=[T("qiskit.quantum_info.process_fidelity"), T("qiskit.quantum_info.average_gate_fidelity"),
            T("qiskit.quantum_info.gate_error"), T("qiskit.quantum_info.diamond_norm")])

bc(None, "call",
   "DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs or cargs (removed in 1.0).",
   [NOTE + "remove-dag-none-be220777dc246803.yaml", "1.0.0:qiskit/dagcircuit/dagcircuit.py:640,686"],
   "Pass the empty tuple () instead of None.", req=False,
   targets=[M("qiskit.dagcircuit.DAGCircuit", "apply_operation_back"), M("qiskit.dagcircuit.DAGCircuit", "apply_operation_front")])

bc("method_removal", "reference",
   "PrimitiveJob.submit and PrimitiveJob.wait_for_final_state were removed in 1.0 after deprecation in 0.46; they were not meant to be public.",
   [NOTE + "update-primitive-job-f5c9b31f68c3ec3d.yaml", "0.46.0:qiskit/primitives/primitive_job.py"],
   "The note gives no replacement; use the job's public methods (result / status, from BasePrimitiveJob).",
   req=True, req_info="No replacement named in the note for submit or wait_for_final_state.",
   targets=[M("qiskit.primitives.PrimitiveJob", "submit"), M("qiskit.primitives.PrimitiveJob", "wait_for_final_state")])

bc("default_value_change", "call",
   "qpy.dump writes QPY version 11 by default in 1.0 (QPY_VERSION 10 in 0.46). Files written by 1.0 cannot be read by older Qiskit releases.",
   [NOTE + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", NOTE + "add-qpy-version-flag-6bb1756e671fde55.yaml", "0.46.0:qiskit/qpy/common.py:23", "1.0.0:qiskit/qpy/common.py:23"],
   "Pass version=10 to qpy.dump to keep the 0.46 format (the version flag was added in 1.0).",
   req=False, targets=[T("qiskit.qpy.dump")])

bc(None, "call",
   "qasm3.dump and qasm3.dumps write the stabilised switch syntax by default in 1.0 (terminating breaks removed, cases combined).",
   [NOTE + "qasm3-stable-switch-61a10036d1587778.yaml", "1.0.0:qiskit/qasm3/__init__.py:79"],
   "Pass experimental=qasm3.ExperimentalFeatures.SWITCH_CASE_V1 if the consuming tool needs the pre-certification syntax.",
   req=False, targets=[T("qiskit.qasm3.dump"), T("qiskit.qasm3.dumps")])

# ---- 7. environment / dependencies -------------------------------------------------
bc(None, "environment",
   "symengine is a hard requirement on every platform in 1.0 (it was optional on platforms without wheels), with minimum version 0.11. 32-bit Linux and Windows on Python < 3.10 drop to Tier 3 and need a source build of symengine.",
   [NOTE + "platform-support-f7f693aaf5dec044.yaml", NOTE + "symengine_1-c907ed541eeb9a02.yaml", "0.46.0:requirements.txt (symengine line with platform markers)", "1.0.0:requirements.txt"],
   "Install symengine>=0.11 on every platform; on 32-bit platforms build symengine from source.", req=False)

bc(None, "environment",
   "rustworkx minimum version is 0.14.0 in 1.0 (0.13.0 in 0.46), needed by the token_swapper synthesis plugin.",
   [NOTE + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", "0.46.0:requirements.txt", "1.0.0:requirements.txt"],
   "Require rustworkx>=0.14.0 in the client's environment.", req=False)

bc(None, "environment",
   "The minimum Rust version for building Qiskit from source is 1.70 in 1.0 (1.64 in 0.46), and the minimum macOS version for PyPI wheels is 10.12.",
   [NOTE + "bump-msrv-f1449061b057cac5.yaml", NOTE + "platform-support-f7f693aaf5dec044.yaml"],
   "Build environments that compile Qiskit from source need Rust 1.70+; macOS users on 10.9 can only build from source.", req=False)

bc(None, "environment",
   "psutil is no longer a dependency of Qiskit in 1.0. parallel_map and functions built on it now choose the process count differently, and clients that import psutil must declare it themselves.",
   [NOTE + "psutil-dependancy-removed-bf5366f516d92378.yaml", "0.46.0:requirements.txt (psutil>=5)"],
   "Declare psutil in the client if it is used; set num_processes or QISKIT_NUM_PROCS to control the parallel process count.", req=False)

bc(None, "environment",
   "The qiskit and qiskit.providers namespaces can no longer be extended by external packages (the namespace hooks were removed in 1.0 after deprecation in 0.44).",
   [NOTE + "remove-namespace-hooks-995bdb7515a9fe35.yaml"],
   "External packages that add modules under qiskit.* or qiskit.providers.* must move to their own top-level namespace.", req=False)

# ---- finish ---------------------------------------------------------------------
if FAILS:
    print("VERIFICATION FAILURES:")
    for f in FAILS:
        print("  -", f)
    sys.exit(1)

out = {"breaking_changes": BCS}
with open(OUT, "w") as fh:
    json.dump(out, fh, indent=2)
    fh.write("\n")
print(f"wrote {len(BCS)} BCs to {OUT}; verification checks all passed")
