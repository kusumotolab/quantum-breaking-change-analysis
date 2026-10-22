import json, re, subprocess

LIB = '../library'
OUT = 'bc_final_list.json'
bcs = []
N = "releasenotes/notes/1.0/"
N45 = "releasenotes/notes/0.45/"


def T(fqn, member=None, unc=False):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(unc)
    return d


def add(desc, ref, typ, targets, adapt, bct=None, info=None, flt=None):
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if flt:
        co["argFilters"] = flt
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref, "bc_type": bct,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfoFlag": bool(info), "RequireInfo": info or ""})


def mods(*names):
    return [T(n) for n in names]


add("Qiskit 1.0.0 removed `qiskit.execute` / `qiskit.execute_function.execute` (qiskit/execute_function.py is gone at 1.0.1; `execute` is no longer bound in qiskit/__init__.py).",
    [N + "remove-execute-699e9aca1662c174.yaml"], "reference", mods("qiskit.execute", "qiskit.execute_function"),
    "Before: `from qiskit import execute; job = execute(circuit, backend)` -> After: `from qiskit import transpile; job = backend.run(transpile(circuit, backend))` (or `BackendSampler(backend).run(circuit)` from qiskit.primitives). Run options go to backend.run, transpile options to transpile.", "method_removal")
add("Qiskit 1.0.0 removed `qiskit.BasicAer` and the `qiskit.providers.basicaer` package (replaced by `qiskit.providers.basic_provider`, which has no global instance; basic_provider is absent at 0.25.0 and present at 1.0.1).",
    [N + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"], "reference", mods("qiskit.BasicAer", "qiskit.providers.basicaer"),
    "Before: `from qiskit import BasicAer; b = BasicAer.get_backend('qasm_simulator')` -> After: `from qiskit.providers.basic_provider import BasicProvider; b = BasicProvider().get_backend('basic_simulator')` (or `BasicSimulator()`). Class map: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator; statevector_simulator -> `quantum_info.Statevector(qc)`; unitary_simulator -> `quantum_info.Operator(qc).data`.")
add("Qiskit 1.0.0 removed `qiskit.Aer` and the `qiskit.providers.aer` import path; use the qiskit_aer package.",
    [N + "remove-aer-hooks-1144714bbbdd0fe8.yaml"], "reference", mods("qiskit.Aer", "qiskit.providers.aer"),
    "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator` -> After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator`.", "alias_removal")
add("Qiskit 1.0.0 removed the `qiskit.IBMQ` alias (deprecated 0.40).",
    [N + "remove-ibmq-4bb57a04991da9af.yaml"], "reference", mods("qiskit.IBMQ"),
    "Migrate to the qiskit-ibm-provider package (the note links its migration guide; the guide was not fetched here).", "alias_removal",
    info="The note gives no concrete Before->After beyond 'use qiskit-ibm-provider'.")
add("Qiskit 1.0.0 removed `qiskit.__qiskit_version__` (and the QiskitVersion class).",
    [N + "__qiskit_version__11305-bcf134513641462b.yaml"], "reference", mods("qiskit.__qiskit_version__", "qiskit.QiskitVersion"),
    "Before: `qiskit.__qiskit_version__` -> After: `qiskit.__version__`.", "field_removal")
add("Qiskit 1.0.0 removed the `qiskit.extensions` module. Objects moved to qiskit.circuit.library (DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate); SingleQubitUnitary, Snapshot and ExtensionError were removed outright.",
    [N + "remove-extensions-ce520ba419c93c58.yaml"], "reference", mods("qiskit.extensions"),
    "Before: `from qiskit.extensions import UnitaryGate, Initialize` -> After: `from qiskit.circuit.library import UnitaryGate, Initialize`. SingleQubitUnitary -> `UnitaryGate`; Snapshot -> Aer save instructions; ExtensionError has no replacement.")

qc = ["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]


def qcm(*ms):
    return [T(c, m) for c in qc for m in ms]


add("Qiskit 1.0.0 removed duplicate QuantumCircuit gate methods: cnot, toffoli, fredkin, mct, i (defined in quantumcircuit.py at 0.25.0, absent at 1.0.1).",
    [N + "remove-extensions-ce520ba419c93c58.yaml"], "reference",
    qcm("cnot", "toffoli", "fredkin", "mct", "i"),
    "qc.cnot(a,b)->qc.cx(a,b); qc.toffoli(a,b,c)->qc.ccx(a,b,c); qc.fredkin(a,b,c)->qc.cswap(a,b,c); qc.mct(...)->qc.mcx(...); qc.i(q)->qc.id(q).", "method_removal")
add("Qiskit 1.0.0 removed the QuantumCircuit methods that qiskit.extensions attached at import time (monkey-patched in qiskit/extensions at 0.25.0, e.g. `QuantumCircuit.iso = iso`): snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. They are not defined anywhere at 1.0.1.",
    [N + "remove-extensions-ce520ba419c93c58.yaml"], "reference",
    qcm("snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"),
    "Append the instruction directly, e.g. `qc.append(UnitaryGate(m), qubits)`, `qc.append(DiagonalGate(diag), qubits)`, `qc.append(UCGate(gates), qubits)` using the classes in qiskit.circuit.library.", "method_removal",
    info="The note only says the operations can still be performed by appending the instruction; exact per-method argument mapping was not verified against the class signatures.")
add("Qiskit 1.0.0 removed QuantumCircuit.bind_parameters (deprecated 0.45; absent at 1.0.1).",
    [N + "remove-bind-parameters-13da38072c28a881.yaml"], "reference", qcm("bind_parameters"),
    "Before: `qc.bind_parameters(values)` -> After: `qc.assign_parameters(values)` (drop-in replacement with defaults, per the note).", "method_removal")
add("Qiskit 1.0.0 removed the OpenQASM 2 export methods QuantumCircuit.qasm, Instruction.qasm, QuantumRegister.qasm, ClassicalRegister.qasm and the QuantumCircuit.header / extension_lib attributes.",
    [N + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", N + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml", N + "rollup-removals-ce8326ea90c0ad99.yaml", N + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"], "reference",
    qcm("qasm", "header", "extension_lib") + [
        T("qiskit.circuit.Instruction", "qasm"), T("qiskit.circuit.instruction.Instruction", "qasm"),
        T("qiskit.circuit.QuantumRegister", "qasm"), T("qiskit.circuit.ClassicalRegister", "qasm"),
        T("qiskit.circuit.register.Register", "qasm"),
        T("qiskit.circuit.quantumregister.QuantumRegister", "qasm"), T("qiskit.circuit.classicalregister.ClassicalRegister", "qasm")],
    "Before: `qc.qasm()` -> After: `from qiskit import qasm2; qasm2.dumps(qc)` (or `qasm2.dump(qc, path)`). header/extension_lib and register.qasm have no replacement.", "method_removal")
add("Qiskit 1.0.0 removed the legacy OpenQASM 2 parser module `qiskit.qasm` and `qiskit.converters.ast_to_dag`.",
    [N + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"], "reference", mods("qiskit.qasm", "qiskit.converters.ast_to_dag"),
    "Before: `ast_to_dag(Qasm(data=s).parse())` -> After: `circuit_to_dag(QuantumCircuit.from_qasm_str(s))` (`from_qasm_file` for files).")
add("Qiskit 1.0.0 removed the `qiskit.opflow` module and the legacy QuantumInstance and execution utilities (qiskit.utils.QuantumInstance, backend_utils, mitigation, measurement_error_mitigation, run_circuits; has_aer/has_ibmq lived in backend_utils and are gone from qiskit.utils).",
    [N + "remove-opflow-qi-utils-3debd943c65b17da.yaml", "https://qisk.it/opflow_migration", "https://qisk.it/qi_migration"], "reference",
    mods("qiskit.opflow", "qiskit.utils.QuantumInstance", "qiskit.utils.quantum_instance", "qiskit.utils.backend_utils", "qiskit.utils.mitigation", "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits", "qiskit.utils.has_aer", "qiskit.utils.has_ibmq"),
    "Migrate to primitives (Sampler/Estimator) and quantum_info operators; the concrete mapping depends on the use, see the linked Opflow and QuantumInstance migration guides.",
    info="The linked migration guides (qisk.it/opflow_migration, qisk.it/qi_migration) were not fetched; the note gives no concrete Before->After.")
add("Qiskit 1.0.0 removed the `qiskit.algorithms` module (moved to the standalone qiskit_algorithms package).",
    [N + "remove-qiskit-algorithms-a43541fe24b72208.yaml"], "reference", mods("qiskit.algorithms"),
    "Before: `from qiskit.algorithms import VQE` -> After: `pip install qiskit-algorithms; from qiskit_algorithms import VQE` (primitive-based algorithms only; legacy QuantumInstance-based ones were not migrated).")
add("Qiskit 1.0.0 removed algorithm utilities from qiskit.utils: modules arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation and `algorithm_globals` (and the package-level names summarize_circuits, get_entangler_map, validate_entangler_map, name_args; confirmed by the qiskit/utils/__init__.py diff).",
    [N + "remove-algorithm-utils-707648b69af439dc.yaml"], "reference",
    mods("qiskit.utils.algorithm_globals", "qiskit.utils.validation", "qiskit.utils.arithmetic", "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map", "qiskit.utils.name_unnamed_args",
         "qiskit.utils.summarize_circuits", "qiskit.utils.get_entangler_map", "qiskit.utils.validate_entangler_map", "qiskit.utils.name_args"),
    "Before: `from qiskit.utils import algorithm_globals` -> After: `from qiskit_algorithms.utils import algorithm_globals` (also validation); the other utilities have no replacement.", "alias_removal")
add("Qiskit 1.0.0 removed the `qiskit.tools` package (jupyter, monitor, events/progressbar, visualization, parallel). Only parallel_map survives, as qiskit.utils.parallel_map.",
    [N + "remove-tools-2d13fc5ec1f45336.yaml", N + "remove-ibmq-4bb57a04991da9af.yaml", N + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"], "reference",
    mods("qiskit.tools"),
    "`from qiskit.tools import parallel_map` -> `from qiskit.utils import parallel_map`; `qiskit.tools.visualization` -> `qiskit.visualization`; `qiskit.tools.events` -> e.g. tqdm; jupyter/monitor have no direct replacement.")
add("Qiskit 1.0.0 removed the `qiskit.test` module (including `qiskit.test.mock`).",
    [N + "remove-qiskit-test-8f3f43ed2a185f2f.yaml", N + "remove-ibmq-4bb57a04991da9af.yaml"], "reference", mods("qiskit.test"),
    "No alternative provided for qiskit.test; for `qiskit.test.mock` use fake backends from qiskit_ibm_runtime.fake_provider or qiskit.providers.fake_provider.GenericBackendV2.")

fake_old = subprocess.run(['git', 'show', '0.25.0:qiskit/providers/fake_provider/backends/__init__.py'], cwd=LIB, capture_output=True, text=True).stdout
fnames = sorted(set(re.findall(r'\bimport (Fake\w+)', fake_old)))
base = "qiskit.providers.fake_provider"
fk = [T(base + "." + n) for n in fnames + ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeBackend5QV2", "FakeQasmSimulator", "FakeJob", "FakeQobj", "ConfigurableFakeBackend", "FakeMumbaiFractionalCX", "FakeBackendV2"]]
fk += [T(base + "." + m) for m in ["backends", "fake_provider", "fake_backend_v2", "fake_job", "fake_qobj", "fake_qasm_simulator", "fake_mumbai_v2", "utils.configurable_backend"]]
add("Qiskit 1.0.0 removed from qiskit.providers.fake_provider: FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2 (as exported from the package / fake_backend_v2 module), FakeBackend5QV2, FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend, FakeMumbaiFractionalCX and every device fake backend under `fake_provider.backends` (FakeManila, FakeSherbrooke, ...; names enumerated from the 0.25.0 backends/__init__.py). Kept at 1.0.1: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2. A different `FakeBackendV2` class still exists in fake_backend.py but is not exported from the package at 1.0.1.",
    [N + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", N + "remove-configfake-c009f3d28b4fa12b.yaml", "git show 0.25.0:qiskit/providers/fake_provider/backends/__init__.py"], "reference", fk,
    "Before: `from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke` -> After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke`. FakeBackend5QV2() -> `GenericBackendV2(num_qubits=5)` (generates different results). ConfigurableFakeBackend -> a suitable FakeBackend.", "alias_removal")
add("Qiskit 1.0.0 removed legacy transpiler passes: Unroller, CXDirection, CheckCXDirection, NoiseAdaptiveLayout, CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, BIPMapping (class files and package exports are absent at 1.0.1).",
    [N + "remove-deprecated-unroller-4693330708c681e0.yaml", N + "remove-old-noise-passes-7e157023a04f5f16.yaml", N + "rollup-removals-ce8326ea90c0ad99.yaml", N45 + "removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", N45 + "remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"], "reference",
    [T(f"qiskit.transpiler.passes.{n}") for n in ["Unroller", "CXDirection", "CheckCXDirection", "NoiseAdaptiveLayout", "CrosstalkAdaptiveSchedule", "LinearFunctionsSynthesis", "BIPMapping"]] +
    mods("qiskit.transpiler.passes.basis.Unroller", "qiskit.transpiler.passes.basis.unroller", "qiskit.transpiler.passes.utils.CXDirection", "qiskit.transpiler.passes.utils.CheckCXDirection",
         "qiskit.transpiler.passes.utils.cx_direction", "qiskit.transpiler.passes.utils.check_cx_direction",
         "qiskit.transpiler.passes.layout.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.noise_adaptive_layout",
         "qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule",
         "qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis", "qiskit.transpiler.passes.synthesis.linear_functions_synthesis",
         "qiskit.transpiler.passes.routing.BIPMapping", "qiskit.transpiler.passes.routing.bip_mapping"),
    "Unroller(basis) -> `PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)])` with `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib` (these take an equivalence library as first argument). CXDirection/CheckCXDirection -> GateDirection/CheckGateDirection. NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout. LinearFunctionsSynthesis -> HighLevelSynthesis. BIPMapping -> external qiskit-bip-mapper plugin. CrosstalkAdaptiveSchedule: no replacement.", "class_removal")
add("Qiskit 1.0.0 removed the 'unroller' translation_method and 'noise_adaptive' layout_method plugin names together with their passes. Which calls are affected depends on the string value passed.",
    [N + "remove-deprecated-unroller-4693330708c681e0.yaml", N + "remove-old-noise-passes-7e157023a04f5f16.yaml"], "call",
    [T("qiskit.compiler.transpile"), T("qiskit.transpile"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Use translation_method='translator' (default) and a layout_method such as 'sabre' or 'vf2' (VF2Layout is run by default in the preset pass managers).",
    info="The string value of translation_method / layout_method cannot be expressed as an argFilter; the locator matches every call and the agent must inspect the arguments.")
add("Qiskit 1.0.0 removed the modules `qiskit.transpiler.passes.scheduling.calibration_creators` and `.rzx_templates` (import RZXCalibrationBuilder / rzx_templates from qiskit.transpiler.passes).",
    [N + "rollup-removals-ce8326ea90c0ad99.yaml"], "reference",
    mods("qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates"),
    "`from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder` -> `from qiskit.transpiler.passes import RZXCalibrationBuilder`; same for `rzx_templates`.")
add("Qiskit 1.0.0 removed the `qubit_channel_mapping` argument of RZXCalibrationBuilder.__init__ (present at 0.25.0 in rzx_builder.py, absent at 1.0.1).",
    [N45 + "remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"], "call",
    [T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"), T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder", "__init__")],
    "Drop the `qubit_channel_mapping` argument.", "optional_param_removal", flt={"keywords": ["qubit_channel_mapping"]})
add("Qiskit 1.0.0 removed qiskit.transpiler.synthesis (aqc moved to qiskit.synthesis.unitary.aqc, graysynth -> synth_cnot_phase_aam, cnot_synth -> synth_cnot_count_full_pmh) and qiskit.quantum_info.synthesis. OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose and decompose_clifford are no longer exported from qiskit.quantum_info (confirmed in the qiskit/quantum_info/__init__.py diff); decompose_cnotdihedral / cnot_rxx_decompose are removed too.",
    [N + "remove-transpiler-synthesis-3efbd076905ed141.yaml", N + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml", N + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", "git diff 0.25.0 1.0.1 -- qiskit/quantum_info/__init__.py"], "reference",
    mods("qiskit.transpiler.synthesis", "qiskit.quantum_info.synthesis", "qiskit.quantum_info.OneQubitEulerDecomposer", "qiskit.quantum_info.TwoQubitBasisDecomposer", "qiskit.quantum_info.XXDecomposer", "qiskit.quantum_info.two_qubit_cnot_decompose", "qiskit.quantum_info.decompose_clifford"),
    "`from qiskit.quantum_info import OneQubitEulerDecomposer` -> `from qiskit.synthesis import OneQubitEulerDecomposer` (TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose live in qiskit.synthesis.two_qubits per the note); decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full.",
    info="Whether the package `qiskit.synthesis` itself re-exports every moved name was not verified; the note names submodules (.one_qubit, .two_qubits).")
add("Qiskit 1.0.0 removed qiskit.transpiler.runningpassmanager (RunningPassManager, FlowController), qiskit.transpiler.fencedobjs (FencedObject, FencedPropertySet, FencedDAGCircuit); the controller classes now live in qiskit.passmanager.flow_controllers.",
    [N + "upgrade-pass-manager-98aa64edde67b5bb.yaml", N45 + "add-passmanager-module-3ae30cff52cb83f1.yaml"], "reference",
    mods("qiskit.transpiler.runningpassmanager", "qiskit.transpiler.fencedobjs", "qiskit.transpiler.FlowController", "qiskit.transpiler.FencedPropertySet", "qiskit.transpiler.FencedDAGCircuit"),
    "Use `qiskit.passmanager.ConditionalController/DoWhileController/FlowControllerLinear`, constructed with their task list.", "class_removal")
pm = ["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager"]
spm = ["qiskit.transpiler.StagedPassManager", "qiskit.transpiler.passmanager.StagedPassManager"]
add("Qiskit 1.0.0 removed the flow-controller keyword sugar from PassManager.append/replace (condition=, do_while=, other controller keywords, and max_iteration; at 0.25.0 append(passes, max_iteration=None, **flow_controller_conditions)), the `passes()` method of PassManager/StagedPassManager, and the append methods of ConditionalController, DoWhileController, FlowControllerLinear.",
    [N + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "git show 0.25.0:qiskit/transpiler/passmanager.py"], "call",
    [T(c, m) for c in pm for m in ("append", "replace", "passes")] + [T(c, "passes") for c in spm] +
    [T(f"qiskit.passmanager.{c}", "append") for c in ("ConditionalController", "DoWhileController", "FlowControllerLinear")] +
    [T(f"qiskit.passmanager.flow_controllers.{c}", "append") for c in ("ConditionalController", "DoWhileController", "FlowControllerLinear")],
    "Before: `pm.append(p, condition=f, do_while=g)` -> After: `pm.append(ConditionalController(DoWhileController(p, do_while=g), condition=f))` (`from qiskit.passmanager import ConditionalController, DoWhileController`); `pm.passes()` -> `pm.to_flow_controller().tasks`; max_iteration moves to the PassManager constructor.",
    "optional_param_removal",
    info="Plain append/replace calls remain valid; the locator cannot tell keyword-sugar calls (arbitrary keywords) from plain ones, so no argFilter is written.")
add("Qiskit 1.0.0 removed `qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` (get_vf2_limits remains).",
    [N + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml"], "reference", mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
    "Use `get_vf2_limits` from the same module (signature differs, check it at 1.0.1).", "method_removal")
add("Qiskit 1.0.0 removed `Target.aquire_alignment` (misspelled; absent from target.py at 1.0.1).",
    [N + "deprecate_aquire_alignment-28f64480ed838328.yaml"], "reference",
    [T("qiskit.transpiler.Target", "aquire_alignment"), T("qiskit.transpiler.target.Target", "aquire_alignment")],
    "Use `Target.acquire_alignment`.", "method_removal")
add("Qiskit 1.0.0 removed CouplingMap.subgraph (absent from coupling.py at 1.0.1).",
    [N45 + "removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"], "reference",
    [T("qiskit.transpiler.CouplingMap", "subgraph"), T("qiskit.transpiler.coupling.CouplingMap", "subgraph")],
    "The note says `reduce` can be used in place of `subgraph`; the argument mapping was not verified.", "method_removal",
    info="Replacement `CouplingMap.reduce(mapping)` is only named by the note, not checked against subgraph semantics.")
add("Qiskit 1.0.0 removed support for passing Qubit objects to InstructionDurations.get (qubits must be int indices; the Qubit handling and deprecate_arg are gone from instruction_durations.py).",
    [N45 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], "call",
    [T("qiskit.transpiler.InstructionDurations", "get"), T("qiskit.transpiler.instruction_durations.InstructionDurations", "get")],
    "Pass integer qubit indices instead of Qubit objects: `durations.get('cx', [0, 1])`.",
    info="The break depends on the argument type (Qubit vs int), which argFilters cannot express; the agent must inspect each call.")
add("Qiskit 1.0.0 removed the `channel` argument of PulseBackendConfiguration.control (signature at 1.0.1: control(self, qubits=None)).",
    [N45 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], "call",
    [T("qiskit.providers.models.PulseBackendConfiguration", "control"), T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control")],
    "Use the `qubits` argument instead of `channel`.", "optional_param_removal", flt={"keywords": ["channel"]})
add("Qiskit 1.0.0 removed the `qiskit.qobj.Qobj` class (use QasmQobj or PulseQobj; no longer exported from qiskit.qobj).",
    [N45 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], "reference", mods("qiskit.qobj.Qobj", "qiskit.qobj.common.Qobj"),
    "Use `qiskit.qobj.QasmQobj` or `qiskit.qobj.PulseQobj`.", "class_removal")
add("Qiskit 1.0.0 removed PauliTable, StabilizerTable, random_pauli_table, random_stabilizer_table and the module path qiskit.quantum_info.operators.pauli (absent at 1.0.1; exports gone from the quantum_info __init__ files).",
    [N45 + "remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", N45 + "remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", N45 + "remove_8070-09b64e3a2aca1c2d.yaml"], "reference",
    mods("qiskit.quantum_info.PauliTable", "qiskit.quantum_info.StabilizerTable", "qiskit.quantum_info.random_pauli_table", "qiskit.quantum_info.random_stabilizer_table",
         "qiskit.quantum_info.operators.PauliTable", "qiskit.quantum_info.operators.StabilizerTable",
         "qiskit.quantum_info.operators.symplectic.PauliTable", "qiskit.quantum_info.operators.symplectic.StabilizerTable",
         "qiskit.quantum_info.operators.symplectic.pauli_table", "qiskit.quantum_info.operators.symplectic.stabilizer_table",
         "qiskit.quantum_info.operators.symplectic.random.random_pauli_table", "qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table",
         "qiskit.quantum_info.operators.pauli"),
    "PauliTable / StabilizerTable -> PauliList; random_pauli_table / random_stabilizer_table -> `random_pauli_list`; `from qiskit.quantum_info.operators.pauli import Pauli` -> `from qiskit.quantum_info import Pauli`.", "class_removal")
add("Qiskit 1.0.0 removed the `x`, `z` and `label` arguments of Pauli.__init__ (0.25.0: Pauli(data=None, x=None, *, z=None, label=None); 1.0.1: Pauli(data=None)).",
    [N45 + "remove_8070-09b64e3a2aca1c2d.yaml", "git show 0.25.0:qiskit/quantum_info/operators/symplectic/pauli.py"], "call",
    [T("qiskit.quantum_info.Pauli", "__init__"), T("qiskit.quantum_info.operators.symplectic.pauli.Pauli", "__init__"), T("qiskit.quantum_info.operators.symplectic.Pauli", "__init__")],
    "Before: `Pauli(z=z, x=x)` / `Pauli(z, x)` -> After: `Pauli((z, x))` (with phase: `Pauli((z, x, phase))`); `Pauli(label='XYZ')` -> `Pauli('XYZ')`.", "optional_param_removal",
    info="A positional second argument (x) and the keywords x/z/label are affected; argFilters cannot express that OR, so none is written.")
add("Qiskit 1.0.0 removed the `pauli_list` argument of pauli_basis (present at 0.25.0, absent at 1.0.1).",
    [N45 + "remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"], "call",
    [T("qiskit.quantum_info.pauli_basis"), T("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis")],
    "Drop the `pauli_list` argument (it had no effect).", "optional_param_removal", flt={"keywords": ["pauli_list"]})
add("Qiskit 1.0.0 removed Clifford.__getitem__ / __setitem__ (indexing; gone from clifford.py).",
    [N + "deprecate_clifford_indexing-5e3500301a696bdc.yaml"], "reference",
    [T("qiskit.quantum_info.Clifford", "__getitem__"), T("qiskit.quantum_info.Clifford", "__setitem__"), T("qiskit.quantum_info.operators.symplectic.clifford.Clifford", "__getitem__"), T("qiskit.quantum_info.operators.symplectic.clifford.Clifford", "__setitem__")],
    "Index or iterate `Clifford.tableau` instead of the Clifford itself.", "method_removal",
    info="Subscript expressions (cliff[i]) are probably not matched by member-access patterns, so the locator may miss them.")
add("Qiskit 1.0.0: process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to the expected types.",
    [N + "rollup-removals-ce8326ea90c0ad99.yaml"], "call",
    [T(f"qiskit.quantum_info.{n}") for n in ("process_fidelity", "average_gate_fidelity", "gate_error", "diamond_norm")],
    "Pass inputs of the declared types directly, e.g. `process_fidelity(Operator(m), target)`.",
    info="The behaviour change depends on argument types; the coercion code was not diffed here.")
add("Qiskit 1.0.0 removed ScheduleBlock.scoped_parameters and search_parameters (absent from schedule.py at 1.0.1).",
    [N + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"], "reference",
    [T(c, m) for c in ("qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock") for m in ("scoped_parameters", "search_parameters")],
    "Use `ScheduleBlock.parameters` and iterate `ScheduleBlock.references`, comparing with the sub-references' `.parameters`.", "method_removal")
disc = ("constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag")
bfun = ("call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings")
add("Qiskit 1.0.0 removed pulse items: instructions.Call, library.ParametricPulse (and subclasses), the discrete pulse library (qiskit.pulse.library.discrete: constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag) and the builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings.",
    [N + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", N + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", N + "remove-discrete-pulse-library-d7aa098a528161df.yaml", N + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"], "reference",
    mods("qiskit.pulse.Call", "qiskit.pulse.instructions.Call", "qiskit.pulse.instructions.call.Call", "qiskit.pulse.ParametricPulse", "qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses", "qiskit.pulse.library.discrete") +
    [T(f"qiskit.pulse.library.{n}") for n in disc] + [T(f"qiskit.pulse.{n}") for n in bfun] + [T(f"qiskit.pulse.builder.{n}") for n in bfun],
    "Discrete pulses -> SymbolicPulse counterparts (e.g. `pulse.Gaussian(duration, amp, sigma)`); builder gate injection -> build a schedule from a circuit with `schedule(qc, backend)` and `pulse.call(sched)`, or read `backend.target['x'][(0,)].calibration`. Call has no alternative.",
    info="The per-pulse discrete -> SymbolicPulse mapping is in the 0.46 release notes, which are not in the clone; not verified here.")
add("Qiskit 1.0.0 removed the `default_transpiler_settings` and `default_circuit_scheduler_settings` arguments of pulse.build.",
    [N + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"], "call", [T("qiskit.pulse.build"), T("qiskit.pulse.builder.build")],
    "Drop both arguments.", "optional_param_removal", flt={"keywords": ["default_transpiler_settings"]},
    info="The filter names one keyword only; calls passing only default_circuit_scheduler_settings are missed.")
conv_i = ("convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot")
conv_q = ("convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot")
add("Qiskit 1.0.0 removed the public converter methods of InstructionToQobjConverter and QobjToInstructionConverter (e.g. convert_acquire, bind_pulse, convert_parametric; absent from pulse_instruction.py at 1.0.1).",
    [N + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"], "reference",
    [T("qiskit.qobj.converters.InstructionToQobjConverter", m) for m in conv_i] + [T("qiskit.qobj.converters.QobjToInstructionConverter", m) for m in conv_q],
    "Call the converter instance as a function (`converter(shift, instruction)` / `converter(instruction)`); the methods became protected.", "method_removal")
add("Qiskit 1.0.0 removed the `qiskit.scheduler.utils` module (format_meas_map, measure, measure_all) and the measure / measure_all re-exports from qiskit.scheduler.",
    [N45 + "remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml"], "reference",
    mods("qiskit.scheduler.utils", "qiskit.scheduler.measure", "qiskit.scheduler.measure_all", "qiskit.scheduler.format_meas_map"),
    "format_meas_map -> `qiskit.pulse.utils.format_meas_map`; measure -> `qiskit.pulse.macros.measure`; measure_all -> `qiskit.pulse.macros.measure_all`.")
add("Qiskit 1.0.0 removed legacy visualization modules: qiskit.visualization.pulse (SchedStyle, PulseStyle, matplotlib.*, interpolation.*) and qiskit.visualization.qcstyle, plus the exports qiskit.visualization.{SchedStyle, PulseStyle, cubic_spline, linear, step_wise}.",
    [N + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", N + "iqp-default-1.0-d9335e866ac8fdbc.yaml"], "reference",
    mods("qiskit.visualization.pulse", "qiskit.visualization.qcstyle", "qiskit.visualization.SchedStyle", "qiskit.visualization.PulseStyle", "qiskit.visualization.cubic_spline", "qiskit.visualization.linear", "qiskit.visualization.step_wise"),
    "Use `qiskit.visualization.pulse_drawer` for pulse drawing; `qiskit.visualization.qcstyle` -> `qiskit.visualization.circuit.qcstyle`.")
add("Qiskit 1.0.0 removed state_visualization.num_to_latex_ket and numbers_to_latex_terms.",
    [N + "fix_11143-d32a262538873a9d.yaml"], "reference",
    mods("qiskit.visualization.state_visualization.num_to_latex_ket", "qiskit.visualization.state_visualization.numbers_to_latex_terms"),
    "Use Sympy's `nsimplify` and `latex`.", "method_removal")
plots = ("plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere")
add("Qiskit 1.0.0 removed the `rho` argument of plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec and plot_state_qsphere (the @deprecate_arg('rho') alias and the parameter are gone at 1.0.1).",
    [N45 + "remove_depreciated_0.15_code-ee5c7d343e310888.yaml"], "call",
    [T(f"qiskit.visualization.{n}") for n in plots] + [T(f"qiskit.visualization.state_visualization.{n}") for n in plots],
    "Before: `plot_state_city(rho=dm)` -> After: `plot_state_city(state=dm)` (or positionally).", "optional_param_removal", flt={"keywords": ["rho"]})
add("Qiskit 1.0.0 removed support for passing QuasiDistribution / ProbDistribution objects (or distribution dicts) as plot_histogram's data.",
    [N + "remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"], "call",
    [T("qiskit.visualization.plot_histogram"), T("qiskit.visualization.counts_visualization.plot_histogram")],
    "Use `plot_distribution` for QuasiDistribution/ProbDistribution inputs.",
    info="The break depends on the argument type; the agent must inspect calls.")
add("Qiskit 1.0.0 removed the `link_interval_dt` key of QiskitTimelineStyle (use link_interval_percent; the _deprecated_keys alias is gone from timeline/stylesheet.py).",
    [N + "rollup-removals-ce8326ea90c0ad99.yaml"], "reference", mods("qiskit.visualization.timeline.stylesheet.QiskitTimelineStyle"),
    "Replace `formatter.margin.link_interval_dt` with `formatter.margin.link_interval_percent`.",
    info="The key is a string inside a dict, which patterns cannot locate; the whole class is matched.")
add("Qiskit 1.0.0 changed the default matplotlib circuit drawer style from 'clifford' to 'iqp' (silent behaviour change for draw('mpl') / circuit_drawer(output='mpl') without a style).",
    [N + "iqp-default-1.0-d9335e866ac8fdbc.yaml", N45 + "change-mpl-default-55c19d84713f276c.yaml"], "call",
    [T("qiskit.visualization.circuit_drawer"), T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer"), T("qiskit.circuit.QuantumCircuit", "draw"), T("qiskit.circuit.quantumcircuit.QuantumCircuit", "draw")],
    "To keep the old look: `circuit.draw('mpl', style='clifford')`.",
    info="Only mpl output without a style is affected; output may come from user config, so no argFilter is written.")
add("Qiskit 1.0.0 removed Bit.register and Bit.index properties (defined in bit.py at 0.25.0, absent at 1.0.1).",
    [N + "fixes_10744-83e5f33f5db74a22.yaml"], "reference",
    [T(f"qiskit.circuit.{c}", m) for c in ("Bit", "Qubit", "Clbit") for m in ("register", "index")],
    "Before: `qubit.index`, `qubit.register` -> After: `qc.find_bit(qubit).index` and `qc.find_bit(qubit).registers`.", "field_removal")
add("Qiskit 1.0.0 removed the ability to import Int1, Int2, BooleanFunction, classical_function from qiskit.circuit.",
    [N + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml"], "reference",
    mods("qiskit.circuit.Int1", "qiskit.circuit.Int2", "qiskit.circuit.BooleanFunction", "qiskit.circuit.classical_function"),
    "Import from `qiskit.circuit.classicalfunction` (requires tweedledum).", "alias_removal")
add("Qiskit 1.0.0 removed IntegerComparator.num_ancilla_qubits and PolynomialPauliRotations.num_ancilla_qubits (confirmed in source).",
    [N + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", N45 + "num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"], "reference",
    [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits"), T("qiskit.circuit.library.PolynomialPauliRotations", "num_ancilla_qubits")],
    "IntegerComparator: use `.num_ancillas` per the code base convention; PolynomialPauliRotations: `.num_ancillas` (note).", "field_removal",
    info="The two notes name different replacement spellings (IntegerComparator.num_ancilla vs PolynomialPauliRotations.num_ancillas); the replacement attributes were not verified in source.")
add("Qiskit 1.0.0 removed the module qiskit.circuit.qpy_serialization (use qiskit.qpy).",
    [N + "rollup-removals-ce8326ea90c0ad99.yaml"], "reference", mods("qiskit.circuit.qpy_serialization"),
    "`from qiskit.circuit.qpy_serialization import dump, load` -> `from qiskit.qpy import dump, load`.")
add("Qiskit 1.0.0 removed the `circuits` keyword of qpy.dump (use `programs`; the @deprecate_arg alias is gone from interface.py).",
    [N45 + "removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"], "call", [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
    "`qpy.dump(circuits=qc, file_obj=f)` -> `qpy.dump(programs=qc, file_obj=f)`.", "optional_param_removal", flt={"keywords": ["circuits"]})
add("Qiskit 1.0.0 removed the `target` keyword alias when calling a TwoQubitBasisDecomposer instance (decomposer(target=...)); pass the unitary positionally or as `unitary=`. At 0.25.0 __call__ carried @deprecate_arg('target', new_alias='unitary'); at 1.0.1 it does not. The class now lives in qiskit.synthesis.",
    [N + "rollup-removals-ce8326ea90c0ad99.yaml"], "call",
    [T("qiskit.synthesis.TwoQubitBasisDecomposer", "__call__"), T("qiskit.synthesis.two_qubit.two_qubit_decompose.TwoQubitBasisDecomposer", "__call__")],
    "`decomposer(target=u)` -> `decomposer(u)` or `decomposer(unitary=u)`.", "optional_param_removal", flt={"keywords": ["target"]},
    info="Whether the locator matches a call of an instance through a `__call__` member target was not verified; matches may be missed.")
add("Qiskit 1.0.0: QuantumCircuit.metadata can no longer be set to None (set `{}`).",
    [N + "rollup-removals-ce8326ea90c0ad99.yaml"], "write", qcm("metadata"),
    "Before: `qc.metadata = None` -> After: `qc.metadata = {}`.", "attribute_type_change",
    info="Only assignment of None is affected; not expressible as a filter.")
add("Qiskit 1.0.0 removed Register.name_format.",
    [N + "rollup-removals-ce8326ea90c0ad99.yaml"], "reference",
    [T(f"qiskit.circuit.{c}", "name_format") for c in ("Register", "QuantumRegister", "ClassicalRegister")] + [T("qiskit.circuit.register.Register", "name_format")],
    "No replacement: any register name is allowed.", "field_removal")
add("The 0.45 note claims `qiskit.utils.deprecation.deprecate_function` was removed, but it STILL EXISTS at 1.0.1 (qiskit/utils/deprecation.py:279). No breaking change confirmed; recorded without a locatable pattern.",
    [N45 + "remove_deprecated_functionality-13b33f9dfa7d690a.yaml", "git show 1.0.1:qiskit/utils/deprecation.py"], "environment", None,
    "None needed: the function still exists at 1.0.1.", info="Release note contradicts source; no breaking change confirmed.")
add("Qiskit 1.0.0 no longer accepts None for qargs/cargs in DAGCircuit.apply_operation_back / apply_operation_front (pass `()`).",
    [N + "remove-dag-none-be220777dc246803.yaml"], "call",
    [T(c, m) for c in ("qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit") for m in ("apply_operation_back", "apply_operation_front")],
    "Pass `()` instead of None for qargs/cargs.", info="The break depends on a None argument value; not expressible as a filter.")
add("Qiskit 1.0.0 removed BlockCollapser, BlockCollector, BlockSplitter from the qiskit.dagcircuit package namespace (not in the release notes; found by diffing qiskit/dagcircuit/__init__.py). The classes remain in qiskit.dagcircuit.collect_blocks.",
    ["git diff 0.25.0 1.0.1 -- qiskit/dagcircuit/__init__.py"], "reference",
    mods("qiskit.dagcircuit.BlockCollapser", "qiskit.dagcircuit.BlockCollector", "qiskit.dagcircuit.BlockSplitter"),
    "`from qiskit.dagcircuit import BlockCollector` -> `from qiskit.dagcircuit.collect_blocks import BlockCollector`.", "alias_removal")
add("Qiskit 1.0.0 changed the default of `add_delay` in convert_to_target from False to True (silent behaviour change; add_delay is parameter index 4 as written by a caller).",
    [N + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "git show 0.25.0:qiskit/providers/backend_compat.py", "git show 1.0.1:qiskit/providers/backend_compat.py"], "call",
    [T("qiskit.providers.backend_compat.convert_to_target")],
    "To keep the old behaviour pass `add_delay=False` explicitly.", "default_value_change", flt={"omits": [{"name": "add_delay", "position": 4}]})
add("Qiskit 1.0.0 changed the default of `filter_faulty` in convert_to_target from False to True (silent behaviour change; parameter index 5 as written by a caller).",
    [N + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "git show 0.25.0:qiskit/providers/backend_compat.py", "git show 1.0.1:qiskit/providers/backend_compat.py"], "call",
    [T("qiskit.providers.backend_compat.convert_to_target")],
    "To keep the old behaviour pass `filter_faulty=False` explicitly.", "default_value_change", flt={"omits": [{"name": "filter_faulty", "position": 5}]})
add("Qiskit 1.0.0: generate_preset_pass_manager no longer implicitly uses approximation_degree != 1.0 by default (now aligned with transpile).",
    [N + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml"], "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "To keep the old approximation pass `approximation_degree` explicitly.",
    info="The old default value and the parameter position were not confirmed in source here, so no omits filter is written.")
add("Qiskit 1.0.0 made PrimitiveJob inherit BasePrimitiveJob instead of JobV1 and removed PrimitiveJob.submit and wait_for_final_state.",
    [N + "update-primitive-job-f5c9b31f68c3ec3d.yaml"], "reference",
    [T(c, m) for c in ("qiskit.primitives.PrimitiveJob", "qiskit.primitives.primitive_job.PrimitiveJob") for m in ("submit", "wait_for_final_state")],
    "Do not call these; the job is submitted on creation. Use `job.result()`.", "method_removal")

gates = ["DCXGate", "ECRGate", "HGate", "IGate", "iSwapGate", "SGate", "SdgGate", "SwapGate", "SXGate", "SXdgGate", "TGate", "TdgGate", "XGate", "RCCXGate", "RC3XGate", "YGate", "ZGate"]
cg = ["CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate"]
tg = []
for g in gates + cg:
    for pkg in ("qiskit.circuit.library", "qiskit.circuit.library.standard_gates"):
        for m in ("label", "duration", "unit", "condition") + (("ctrl_state",) if g in cg else ()):
            tg.append(T(f"{pkg}.{g}", m))
for g in ("Measure", "Reset"):
    for m in ("label", "duration", "unit", "condition"):
        tg.append(T(f"qiskit.circuit.{g}", m))
add("Singleton gates (0.45/1.0): the standard gates XGate, HGate, CXGate, ... plus Measure and Reset are immutable singletons; setting label, condition, duration, unit (and ctrl_state on controlled gates) on an instance raises TypeError (qiskit/circuit/singleton.py exists at 1.0.1, absent at 0.25.0). Use `to_mutable()` or pass label/duration/unit at construction.",
    [N + "singletonize-instructions-78723f68cd0ac03f.yaml", N45 + "singletons-83782de8bd062cbc.yaml"], "write", tg,
    "Before: `g = XGate(); g.label = 'x'` -> After: `g = XGate(label='x')` or `g = XGate().to_mutable(); g.label = 'x'`; `g.condition = c` -> `g.c_if(...)`.",
    info="Gates reached only through circuit data (qc.data[i].operation) are not traceable by the locator.")
add("Qiskit 1.0.0 changed `QuantumCircuit.assign_parameters` to bind numeric values straight into instruction params (floats instead of bound ParameterExpression); code using isinstance(p, ParameterExpression) on bound params can behave differently, and QPY serializes the bound value at a different precision.",
    ["releasenotes/notes/0.25/circuit-assign-parameter-to-concrete-value-7cad75c97183257f.yaml"], "call", qcm("assign_parameters"),
    "Use `float(param)` on instruction params, which works for both cases (per the note).",
    info="Behavioural change only; the note gives no concrete Before->After, and matching every assign_parameters call is broad.")
add("Qiskit 1.0.0 ENVIRONMENT: `qiskit` is no longer a metapackage and qiskit-terra is no longer published (`pip install -U qiskit` cannot upgrade 0.46 -> 1.0 in place; use a fresh virtualenv); symengine>=0.11 is a hard requirement; rustworkx>=0.14.0; the psutil dependency is dropped (default process count of transpile/parallel_map may change; new `num_processes` argument and QISKIT_NUM_PROCS); plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout now require graphviz; the `bip-mapper` and `toqm` extras are removed; MSRV 1.70; extending the `qiskit` and `qiskit.providers` namespaces from external packages is no longer supported.",
    [N + "prepare-1.0-e13b9b8273055775.yaml", N + "platform-support-f7f693aaf5dec044.yaml", N + "symengine_1-c907ed541eeb9a02.yaml", N + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", N + "psutil-dependancy-removed-bf5366f516d92378.yaml", N + "remove-namespace-hooks-995bdb7515a9fe35.yaml", N45 + "update-gate-map-visualizations-6ea907a0502fdc1a.yaml"], "environment", None,
    "Create a fresh environment and `pip install qiskit==1.0.1`; do not install qiskit-terra or the 0.x metapackage extras alongside it.",
    info="Environment record, not locatable. The packaging migration guide (https://qisk.it/1-0-packaging-migration) was not fetched.")
add("Qiskit 1.0.0 silent behaviour changes without a concrete API target: QPY emitted version is 11 by default (was 8 at 0.25.0), Gate.control definitions may differ, preset pass managers no longer run RemoveResetInZeroState, VF2 trials are capped at levels 1-3, the plugin name `default` is reserved for transpiler stage plugins, and (claimed by a 1.0 note) Estimator.run no longer accepts a PauliList observable. The PauliList claim could NOT be confirmed in source (no PauliList handling in qiskit/primitives/estimator.py at either tag). Recorded without locatable patterns.",
    [N + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", N + "dep-estimator-paulilist-ef2bb2865b66f012.yaml", N45 + "keep-initial-resets-a5f75cb16c8edb57.yaml", "releasenotes/notes/0.25/preset-pm-vf2-max-trials-958bb8a36fff472f.yaml", N45 + "default-reserved-plugin-name-3825c2000a579e38.yaml"], "environment", None,
    "No code migration given; review transpiler output and QPY consumers.", info="Behavioural notes without a concrete API target; the Estimator/PauliList claim is unconfirmed.")

json.dump({"breaking_changes": bcs}, open(OUT, 'w'), indent=1)
print(len(bcs))
