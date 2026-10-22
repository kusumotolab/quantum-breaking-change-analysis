import json, sys
N = "releasenotes/notes/"
bcs = []

def T(fqn, member=None, uncertain=False):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(uncertain)
    return d

def add(desc, refs, typ, targets=None, bc_type=None, adapt="", info="", filt=None, **kw):
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if filt:
        co["argFilters"] = filt
    if typ in ("config", "environment"):
        co["moduleName"] = kw.get("moduleName", [])
        if not co["moduleName"]:
            del co["moduleName"]
    bcs.append({
        "Id": len(bcs), "BC_description": desc,
        "Reference": [N + r if not r.startswith(("http", "#")) else r for r in refs],
        "bc_type": bc_type, "Changed_object": co, "Adaptation_method": adapt,
        "RequireInfo": info, "RequireInfoFlag": bool(info)})

def mods(*names):
    return [T(n) for n in names]

QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
def qcm(m, unc=False):
    return [T(q, m, unc) for q in QC]

add("Qiskit 1.0 removes qiskit.execute (qiskit.execute_function.execute); also qiskit.execute no longer importable from qiskit. In 0.45 execute() already dropped qobj_id/qobj_header.",
    ["1.0/remove-execute-699e9aca1662c174.yaml", "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
    "reference", mods("qiskit.execute", "qiskit.execute_function"), "method_removal",
    "Before: job = execute(circuit, backend, shots=1024)\nAfter: from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit, shots=1024)  (or BackendSampler(backend).run(circuit)).")

add("qiskit.BasicAer and the qiskit.providers.basicaer package (BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy) are removed in 1.0 (deprecated in 0.46). Replaced by qiskit.providers.basic_provider (new in 1.0).",
    ["1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],
    "reference", mods("qiskit.BasicAer", "qiskit.providers.basicaer"), "alias_removal",
    "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')\nAfter: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator'). Statevector simulator -> qiskit.quantum_info.Statevector(qc); unitary simulator -> qiskit.quantum_info.Operator(qc).data.")

add("qiskit.Aer (alias) and the qiskit.providers.aer namespace hook are removed in 1.0; qiskit.IBMQ alias is removed; qiskit.providers.ibmq no longer redirected.",
    ["1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml", "1.0/remove-ibmq-4bb57a04991da9af.yaml"],
    "reference", mods("qiskit.Aer", "qiskit.providers.aer", "qiskit.IBMQ"), "alias_removal",
    "Before: from qiskit import Aer / from qiskit.providers.aer import AerSimulator\nAfter: from qiskit_aer import Aer, AerSimulator (pip install qiskit-aer). IBMQ -> qiskit_ibm_provider (migration guide referenced in the note).")

add("qiskit.__qiskit_version__ is removed in 1.0 (deprecated in 0.44); qiskit-terra no longer reported in 0.45.",
    ["1.0/__qiskit_version__11305-bcf134513641462b.yaml", "0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml"],
    "reference", mods("qiskit.__qiskit_version__"), "field_removal",
    "Before: qiskit.__qiskit_version__\nAfter: qiskit.__version__")

add("The qiskit.extensions module is removed in 1.0 (deprecated 0.46). Operations moved to qiskit.circuit.library (DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate). SingleQubitUnitary, Snapshot, ExtensionError removed outright.",
    ["1.0/remove-extensions-ce520ba419c93c58.yaml", "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml"],
    "reference", mods("qiskit.extensions"), "alias_removal",
    "Before: from qiskit.extensions import UnitaryGate, Initialize\nAfter: from qiskit.circuit.library import UnitaryGate, Initialize (same for the other moved classes). SingleQubitUnitary -> UnitaryGate; Snapshot has no replacement in Qiskit (use Aer save instructions).")

meths = ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]
add("QuantumCircuit methods snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz (attached by qiskit.extensions) are removed in 1.0.",
    ["1.0/remove-extensions-ce520ba419c93c58.yaml"],
    "reference", sum([qcm(m) for m in meths], []), "method_removal",
    "Before: qc.hamiltonian(op, time, qubits)\nAfter: qc.append(HamiltonianGate(op, time), qubits) (imported from qiskit.circuit.library); likewise append the corresponding library instruction for the other methods. snapshot/squ: no replacement for snapshot; squ -> UnitaryGate.",
    info="Release note only says 'appending the appropriate instruction'; exact per-method mapping (e.g. uc -> UCGate, ucrx -> UCRXGate, isometry/iso -> Isometry, diagonal -> DiagonalGate) was not verified against a PR here.")

add("Duplicate QuantumCircuit gate methods removed in 1.0 (deprecated 0.45): cnot, toffoli, fredkin, mct, i.",
    ["1.0/remove-extensions-ce520ba419c93c58.yaml", "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml"],
    "reference",
    sum([qcm("cnot", True), qcm("toffoli", True), qcm("fredkin", True), qcm("mct", True), qcm("i")], []), "method_removal",
    "Before: qc.cnot(0,1); qc.toffoli(0,1,2); qc.fredkin(0,1,2); qc.mct(c,t); qc.i(0)\nAfter: qc.cx(0,1); qc.ccx(0,1,2); qc.cswap(0,1,2); qc.mcx(c,t); qc.id(0)")

add("QuantumCircuit.bind_parameters removed in 1.0 (deprecated 0.45).",
    ["1.0/remove-bind-parameters-13da38072c28a881.yaml", "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml"],
    "reference", qcm("bind_parameters", True), "method_removal",
    "Before: qc.bind_parameters(values)\nAfter: qc.assign_parameters(values)")

add("OpenQASM 2 export methods removed in 1.0: QuantumCircuit.qasm, Instruction.qasm, QuantumRegister.qasm / ClassicalRegister.qasm (Register.qasm), and QuantumCircuit.header / extension_lib attributes.",
    ["1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml", "1.0/rollup-removals-ce8326ea90c0ad99.yaml", "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],
    "reference",
    qcm("qasm", True) + [T("qiskit.circuit.Instruction", "qasm"), T("qiskit.circuit.instruction.Instruction", "qasm"),
     T("qiskit.circuit.QuantumRegister", "qasm"), T("qiskit.circuit.ClassicalRegister", "qasm"),
     T("qiskit.circuit.register.Register", "qasm")] + qcm("header") + qcm("extension_lib"),
    "method_removal",
    "Before: qasm_str = qc.qasm()\nAfter: from qiskit import qasm2; qasm_str = qasm2.dumps(qc)  (qasm2.dump(qc, path) for files). Register.qasm, Instruction.qasm, header and extension_lib: no replacement.")

add("Legacy OpenQASM 2 parser qiskit.qasm (Qasm, QasmError, ...) removed and qiskit.converters.ast_to_dag removed in 1.0 (qiskit/qasm now only holds .inc libs). Replaced by qiskit.qasm2.",
    ["1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],
    "reference", mods("qiskit.qasm", "qiskit.converters.ast_to_dag", "qiskit.converters.ast_to_dag.ast_to_dag"), "alias_removal",
    "Before: from qiskit.qasm import Qasm; dag = ast_to_dag(Qasm(filename=f).parse())\nAfter: qc = QuantumCircuit.from_qasm_file(f) (or from_qasm_str); dag = circuit_to_dag(qc)")

add("qiskit.algorithms removed in 1.0 (deprecated 0.44); moved to standalone qiskit_algorithms package.",
    ["1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml"],
    "reference", mods("qiskit.algorithms"), "alias_removal",
    "Before: from qiskit.algorithms import VQE\nAfter: from qiskit_algorithms import VQE (pip install qiskit-algorithms); note legacy (non-primitive) functionality was not migrated.")

add("qiskit.opflow removed in 1.0 (deprecated 0.44), plus QuantumInstance and modules qiskit.utils.backend_utils, measurement_error_mitigation, run_circuits (and qiskit.utils.mitigation as named in the note).",
    ["1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"],
    "reference",
    mods("qiskit.opflow", "qiskit.utils.QuantumInstance", "qiskit.utils.quantum_instance", "qiskit.utils.backend_utils",
         "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits", "qiskit.utils.mitigation"), "alias_removal",
    "Migrate to primitives (Sampler/Estimator); see Opflow Migration Guide (https://qisk.it/opflow_migration) and QuantumInstance Migration Guide (https://qisk.it/qi_migration).",
    info="No concrete Before/After in release notes; fix depends on how opflow/QuantumInstance was used. qiskit/utils/mitigation.py does not exist at 0.25.0 (only named in the note).")

add("Algorithm utilities removed from qiskit.utils in 1.0: arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals.",
    ["1.0/remove-algorithm-utils-707648b69af439dc.yaml", "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml"],
    "reference",
    mods("qiskit.utils.arithmetic", "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map", "qiskit.utils.name_unnamed_args",
         "qiskit.utils.validation", "qiskit.utils.algorithm_globals"), "alias_removal",
    "Before: from qiskit.utils import algorithm_globals\nAfter: from qiskit_algorithms.utils import algorithm_globals (validation utils likewise under qiskit_algorithms.utils). Other utils: no replacement.")

add("qiskit.tools removed in 1.0 (deprecated 0.46): tools.jupyter, tools.monitor, tools.visualization, tools.events/progressbar; only tools.parallel_map is available as qiskit.utils.parallel_map.",
    ["1.0/remove-tools-2d13fc5ec1f45336.yaml", "1.0/remove-ibmq-4bb57a04991da9af.yaml", "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],
    "reference", mods("qiskit.tools"), "alias_removal",
    "Before: from qiskit.tools import parallel_map / from qiskit.tools.visualization import plot_histogram\nAfter: from qiskit.utils import parallel_map / from qiskit.visualization import plot_histogram. jupyter, monitor, events, progressbar: no in-Qiskit replacement (tqdm suggested for progress bars).")

add("qiskit.test is no longer public (removed, includes qiskit.test.mock redirect and QiskitTestCase).",
    ["1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml", "1.0/remove-ibmq-4bb57a04991da9af.yaml"],
    "reference", mods("qiskit.test"), "alias_removal",
    "Before: from qiskit.test import QiskitTestCase / from qiskit.test.mock import FakeX\nAfter: no alternative for qiskit.test; use your own test base class. qiskit.test.mock -> qiskit.providers.fake_provider (see fake provider BC).")

fk_old = [l.strip() for l in open("/tmp/fk_old.txt") if l.strip()]
fake_names = sorted(set(fk_old) | {"FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeBackendV2", "FakeBackend5QV2",
    "FakeBackendV2LegacyQubitProps", "FakeBackendSimple", "FakeQasmSimulator", "FakeJob", "FakeQobj", "ConfigurableFakeBackend", "FakeMumbaiFractionalCX"})
ft = [T("qiskit.providers.fake_provider." + n) for n in fake_names]
ft += mods("qiskit.providers.fake_provider.backends", "qiskit.providers.fake_provider.fake_provider", "qiskit.providers.fake_provider.fake_backend_v2",
           "qiskit.providers.fake_provider.fake_qasm_simulator", "qiskit.providers.fake_provider.fake_job",
           "qiskit.providers.fake_provider.fake_qobj", "qiskit.providers.fake_provider.utils.configurable_backend")
add("Most of qiskit.providers.fake_provider removed in 1.0 (deprecated 0.46): FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, every named fake device backend (FakeAlmaden..., V1 and V2), FakeBackendV2/FakeBackend5QV2/FakeBackendSimple, FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend, FakeMumbaiFractionalCX. Retained: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2 (new).",
    ["1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "1.0/remove-configfake-c009f3d28b4fa12b.yaml"],
    "reference", ft, "alias_removal",
    "Before: from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke\nAfter: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke. Special-purpose: FakeBackend5QV2() -> GenericBackendV2(num_qubits=5) (different results).",
    info="The name list was derived from qiskit/providers/fake_provider/backends/__init__.py at 0.25.0 (90 names) and the names in the note; device names added to the runtime package after 0.25.0 are irrelevant here.")

add("Pass manager syntactic sugar removed in 1.0: PassManager.append/replace no longer accept max_iteration or flow-controller keyword conditions (condition, do_while, ...); explicit controllers (qiskit.passmanager.ConditionalController, DoWhileController) must be built.",
    ["1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"],
    "call", [T("qiskit.transpiler.PassManager", "append"), T("qiskit.transpiler.passmanager.PassManager", "append"),
             T("qiskit.transpiler.PassManager", "replace"), T("qiskit.transpiler.passmanager.PassManager", "replace"),
             T("qiskit.transpiler.StagedPassManager", "append"), T("qiskit.transpiler.StagedPassManager", "replace"),
             T("qiskit.transpiler.passmanager.StagedPassManager", "append"), T("qiskit.transpiler.passmanager.StagedPassManager", "replace")],
    "var_keyword_removal",
    "Before: pm.append(my_pass, condition=cond, do_while=dw)\nAfter: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))")

add("PassManager.passes() and StagedPassManager.passes() removed in 1.0.",
    ["1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"],
    "reference", [T("qiskit.transpiler.PassManager", "passes"), T("qiskit.transpiler.passmanager.PassManager", "passes"),
                  T("qiskit.transpiler.StagedPassManager", "passes"), T("qiskit.transpiler.passmanager.StagedPassManager", "passes")],
    "method_removal", "Before: pm.passes()\nAfter: pm.to_flow_controller().tasks (tuple of tasks; different shape than the list of dicts).")

add("Flow controller/legacy classes removed in 1.0: ConditionalController/DoWhileController/FlowControllerLinear .append, qiskit.passmanager.flow_controllers.FlowController, qiskit.transpiler.fencedobjs (FencedObject, FencedPropertySet, FencedDAGCircuit), qiskit.transpiler.runningpassmanager (RunningPassManager). Note: flow_controllers.py did not exist at 0.25.0 (the 0.25 FlowController lived in qiskit.transpiler.runningpassmanager); verified runningpassmanager.py and fencedobjs.py are gone at 1.0.2.",
    ["1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"],
    "reference",
    mods("qiskit.transpiler.fencedobjs", "qiskit.transpiler.runningpassmanager", "qiskit.passmanager.flow_controllers.FlowController",
         "qiskit.transpiler.runningpassmanager.FlowController", "qiskit.transpiler.runningpassmanager.RunningPassManager")
    + [T("qiskit.passmanager.flow_controllers.ConditionalController", "append"), T("qiskit.passmanager.flow_controllers.DoWhileController", "append"),
       T("qiskit.passmanager.flow_controllers.FlowControllerLinear", "append")],
    "class_removal",
    "Pass all tasks to the controller constructor, e.g. FlowControllerLinear([p1, p2]); use PassManager.append(controller). RunningPassManager -> use PassManager / flow controllers from qiskit.passmanager.")

add("Transpiler passes removed in 1.0: Unroller, CXDirection, CheckCXDirection (0.45), NoiseAdaptiveLayout (+ layout_method 'noise_adaptive'), CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, BIPMapping (0.45).",
    ["1.0/remove-deprecated-unroller-4693330708c681e0.yaml", "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", "1.0/rollup-removals-ce8326ea90c0ad99.yaml",
     "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"],
    "reference",
    mods("qiskit.transpiler.passes.Unroller", "qiskit.transpiler.passes.basis.Unroller", "qiskit.transpiler.passes.basis.unroller",
         "qiskit.transpiler.passes.CXDirection", "qiskit.transpiler.passes.CheckCXDirection",
         "qiskit.transpiler.passes.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.noise_adaptive_layout",
         "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.LinearFunctionsSynthesis",
         "qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis", "qiskit.transpiler.passes.BIPMapping",
         "qiskit.transpiler.passes.routing.bip_mapping"),
    "class_removal",
    "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]) with std_eqlib = qiskit.circuit.library.standard_gates.equivalence_library.StandardEquivalenceLibrary. CXDirection->GateDirection, CheckCXDirection->CheckGateDirection, LinearFunctionsSynthesis->HighLevelSynthesis, NoiseAdaptiveLayout->VF2Layout/VF2PostLayout, BIPMapping -> qiskit-bip-mapper plugin. CrosstalkAdaptiveSchedule: no replacement.")

add("transpile / generate_preset_pass_manager: layout_method 'noise_adaptive' and translation_method 'unroller' plugin names removed.",
    ["1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml"],
    "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"),
             T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    None, "Use layout_method='sabre'/'dense' or VF2 (default); translation_method='translator' replaces 'unroller'.",
    info="Break depends on string value of layout_method/translation_method; keyword values cannot be expressed as argFilters, so every transpile call is a candidate.")

add("Module paths removed in 1.0: qiskit.transpiler.passes.scheduling.calibration_creators, qiskit.transpiler.passes.scheduling.rzx_templates, qiskit.transpiler.synthesis (aqc, graysynth, cnot_synth), qiskit.circuit.qpy_serialization, qiskit.visualization.qcstyle, qiskit.scheduler.utils.",
    ["1.0/rollup-removals-ce8326ea90c0ad99.yaml", "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml", "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],
    "reference",
    mods("qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates",
         "qiskit.transpiler.synthesis", "qiskit.circuit.qpy_serialization", "qiskit.visualization.qcstyle", "qiskit.scheduler.utils"),
    "alias_removal",
    "calibration_creators -> from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho; rzx_templates -> from qiskit.transpiler.passes import rzx_templates; transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis); graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; qpy_serialization -> qiskit.qpy; visualization.qcstyle -> qiskit.visualization.circuit.qcstyle; scheduler.utils.format_meas_map/measure/measure_all -> qiskit.pulse.utils.format_meas_map / qiskit.pulse.macros.measure / measure_all.")

add("Function removals: qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit removed (use get_vf2_limits); Target.aquire_alignment removed (use acquire_alignment); qiskit.quantum_info decompose_clifford / decompose_cnotdihedral removed; qiskit.quantum_info.random.random_stabilizer_table removed; random_pauli_table, PauliTable and StabilizerTable removed.",
    ["1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml", "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml", "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",
     "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml"],
    "reference",
    mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit", "qiskit.quantum_info.decompose_clifford", "qiskit.quantum_info.decompose_cnotdihedral",
         "qiskit.quantum_info.random_stabilizer_table", "qiskit.quantum_info.random.random_stabilizer_table",
         "qiskit.quantum_info.random_pauli_table", "qiskit.quantum_info.PauliTable", "qiskit.quantum_info.StabilizerTable")
    + [T("qiskit.transpiler.Target", "aquire_alignment", True), T("qiskit.transpiler.target.Target", "aquire_alignment", True)],
    "method_removal",
    "get_vf2_call_limit -> get_vf2_limits; Target.aquire_alignment -> Target.acquire_alignment; decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full; random_stabilizer_table/random_pauli_table -> random_pauli_list; PauliTable/StabilizerTable -> PauliList/StabilizerTable->PauliList.",
    info="get_vf2_limits has the same parameters as get_vf2_call_limit but returns a VF2Limits namedtuple (call_limit, max_trials) instead of an int (verified in source); the replacement is not drop-in.")

add("qiskit.quantum_info.Pauli: x, z (separate arrays) and label initializer arguments removed; qiskit.quantum_info.operators.pauli module removed; pauli_basis no longer accepts pauli_list. At 1.0.2 Pauli.__init__ takes only `data`.",
    ["0.45/remove_8070-09b64e3a2aca1c2d.yaml", "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],
    "call", [T("qiskit.quantum_info.Pauli"), T("qiskit.quantum_info.operators.symplectic.Pauli"), T("qiskit.quantum_info.operators.symplectic.pauli.Pauli"),
             T("qiskit.quantum_info.pauli_basis"), T("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis")],
    "optional_param_removal",
    "Before: Pauli(z=z, x=x) / Pauli(label='XYZ')\nAfter: Pauli((z, x[, phase])) / Pauli('XYZ'). pauli_basis(num_qubits, weight=False) without pauli_list.",
    info="Break depends on how many/which arguments are passed (x positional second arg, z=, label=, pauli_list=); not filtered because OR-conditions cannot be expressed.")
add("Import path qiskit.quantum_info.operators.pauli removed.",
    ["0.45/remove_8070-09b64e3a2aca1c2d.yaml"], "reference", mods("qiskit.quantum_info.operators.pauli"), "alias_removal",
    "Before: from qiskit.quantum_info.operators.pauli import Pauli\nAfter: from qiskit.quantum_info import Pauli")

add("process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to their expected types (Operator / QuantumChannel); behaviour change behind an unchanged signature.",
    ["1.0/rollup-removals-ce8326ea90c0ad99.yaml"], "call",
    mods("qiskit.quantum_info.process_fidelity", "qiskit.quantum_info.average_gate_fidelity", "qiskit.quantum_info.gate_error", "qiskit.quantum_info.diamond_norm",
         "qiskit.quantum_info.operators.measures.process_fidelity", "qiskit.quantum_info.operators.measures.average_gate_fidelity",
         "qiskit.quantum_info.operators.measures.gate_error", "qiskit.quantum_info.operators.measures.diamond_norm"),
    None, "Convert inputs explicitly, e.g. process_fidelity(Operator(circuit), Operator(target)).",
    info="_input_formatter coercion deleted from measures.py (verified); which call sites pass non-Operator arguments needs context.")

add("Bit.register and Bit.index properties removed (qubits/clbits are no longer tied to a register); use QuantumCircuit.find_bit.",
    ["1.0/fixes_10744-83e5f33f5db74a22.yaml"], "read",
    [T(f, m, True) for f in ("qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit") for m in ("register", "index")],
    "field_removal", "Before: qubit.index / qubit.register\nAfter: loc = qc.find_bit(qubit); loc.index; loc.registers (list of (register, index)).")

add("IntegerComparator.num_ancilla_qubits and PolynomialPauliRotations.num_ancilla_qubits properties removed (use num_ancillas).",
    ["1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"],
    "read", [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits", True), T("qiskit.circuit.library.PolynomialPauliRotations", "num_ancilla_qubits", True)],
    "field_removal", "Before: c.num_ancilla_qubits\nAfter: c.num_ancillas (QuantumCircuit.num_ancillas property exists at 1.0.2, qiskit/circuit/quantumcircuit.py:1930; the IntegerComparator note says 'num_ancilla' but only num_ancillas exists in source).")

add("QuantumCircuit.metadata can no longer be set to None (must be a dict); Register.name_format attribute removed.",
    ["1.0/rollup-removals-ce8326ea90c0ad99.yaml"], "write",
    [T(q, "metadata") for q in QC],
    None, "Before: qc.metadata = None\nAfter: qc.metadata = {}",
    info="Cannot filter on assigned value None; every metadata write is a candidate. Register.name_format removal is separate (see next BC).")
add("Register.name_format class attribute removed (no register-name restriction).",
    ["1.0/rollup-removals-ce8326ea90c0ad99.yaml"], "read",
    [T("qiskit.circuit.Register", "name_format"), T("qiskit.circuit.QuantumRegister", "name_format"), T("qiskit.circuit.ClassicalRegister", "name_format"),
     T("qiskit.circuit.register.Register", "name_format")], "field_removal", "No restriction on register names; drop usage (the old regex was [a-z][a-zA-Z0-9_]*).")

add("qiskit.qobj.Qobj (class, subclass of QasmQobj) removed (verified absent at 1.0.2).",
    ["0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], "reference",
    mods("qiskit.qobj.Qobj"), "class_removal",
    "Before: Qobj(...)\nAfter: QasmQobj(...) or PulseQobj(...)")
add("InstructionDurations.get(inst, qubits): qubits no longer accept Qubit objects (use integer indices).",
    ["0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], "call",
    [T("qiskit.transpiler.InstructionDurations", "get", True), T("qiskit.transpiler.instruction_durations.InstructionDurations", "get", True)],
    None, "Before: durations.get('cx', [q0, q1])\nAfter: durations.get('cx', [0, 1])",
    info="Break depends on argument type (Qubit objects); not statically filterable.")
add("PulseBackendConfiguration.control(qubits, channel): `channel` argument removed (use qubits). Verified signature at 1.0.2: control(self, qubits).",
    ["0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], "call",
    [T("qiskit.providers.models.PulseBackendConfiguration", "control"), T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control")],
    "optional_param_removal", "Before: config.control(channel=...)\nAfter: config.control(qubits=(q0, q1))",
    filt={"keywords": ["channel"]})

add("RZXCalibrationBuilder/RZXCalibrationBuilderNoEcho: qubit_channel_mapping constructor argument removed (verified: signature at 1.0.2 is (instruction_schedule_map, verbose, target)). Note: positional args shift.",
    ["0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"], "call",
    [T("qiskit.transpiler.passes.RZXCalibrationBuilder"), T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"),
     T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder"), T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilderNoEcho")],
    "optional_param_removal", "Before: RZXCalibrationBuilder(inst_map, qubit_channel_mapping, verbose)\nAfter: RZXCalibrationBuilder(inst_map, verbose=..., target=...)")

add("visualization: rho= argument removed from plot_state_hinton/city/paulivec/qsphere/plot_bloch_multivector (use state=); plot_histogram no longer accepts QuasiDistribution/ProbDistribution/dict through `data`... (use plot_distribution); num_to_latex_ket and numbers_to_latex_terms removed; QiskitTimelineStyle key link_interval_dt removed.",
    ["0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml", "1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml", "1.0/fix_11143-d32a262538873a9d.yaml", "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
    "reference",
    mods("qiskit.visualization.state_visualization.num_to_latex_ket", "qiskit.visualization.state_visualization.numbers_to_latex_terms", "qiskit.visualization.num_to_latex_ket",
         "qiskit.visualization.numbers_to_latex_terms"),
    "method_removal", "num_to_latex_ket/numbers_to_latex_terms: no replacement in Qiskit; use sympy nsimplify/latex.")
add("plot_state_* functions and plot_bloch_multivector: keyword `rho` removed.",
    ["0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"], "call",
    mods("qiskit.visualization.plot_state_hinton", "qiskit.visualization.plot_bloch_multivector", "qiskit.visualization.plot_state_city",
         "qiskit.visualization.plot_state_paulivec", "qiskit.visualization.plot_state_qsphere"),
    "optional_param_removal", "Before: plot_state_city(rho=dm)\nAfter: plot_state_city(state=dm)", filt={"keywords": ["rho"]})
add("plot_histogram `data` argument no longer accepts QuasiDistribution/ProbDistribution/distribution dicts (behaviour change; deprecated 0.39).",
    ["1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"], "call",
    mods("qiskit.visualization.plot_histogram"), None, "Use plot_distribution for QuasiDistribution/ProbDistribution inputs.",
    info="Unconfirmed from source which call sites pass such objects; plot_histogram of counts dicts is unaffected.")
add("Timeline style key link_interval_dt removed from QiskitTimelineStyle (use link_interval_percent).",
    ["1.0/rollup-removals-ce8326ea90c0ad99.yaml"], "reference",
    mods("qiskit.visualization.timeline.stylesheet.QiskitTimelineStyle"), None,
    "Before: {'formatter.margin.link_interval_dt': ...}\nAfter: {'formatter.margin.link_interval_percent': ...}",
    info="Key is a string inside a dict; the locator can only flag QiskitTimelineStyle uses.")
add("qiskit.visualization.pulse (SchedStyle, PulseStyle, matplotlib.EventsOutputChannels/WaveformDrawer/ScheduleDrawer, interpolation) removed.",
    ["1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"], "reference",
    mods("qiskit.visualization.pulse"), "alias_removal", "Use qiskit.visualization.pulse_drawer / pulse_v2 interface.")

add("Matplotlib circuit drawer default style changed to 'iqp' (formerly 'iqx'; old look is 'clifford'): output differs when no style is passed.",
    ["1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", "0.45/change-mpl-default-55c19d84713f276c.yaml"], "call",
    [T(q, "draw") for q in QC] + [T("qiskit.visualization.circuit_drawer"), T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "default_value_change", "Before: qc.draw('mpl')\nAfter: qc.draw('mpl', style='clifford') to keep the old look.",
    filt={"omits": [{"name": "style", "position": 3}]})

add("convert_to_target: add_delay and filter_faulty defaults changed False -> True (verified in qiskit/providers/backend_compat.py).",
    ["1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"], "call",
    mods("qiskit.providers.backend_compat.convert_to_target"), "default_value_change",
    "Pass add_delay=False, filter_faulty=False explicitly to keep old behaviour.")

add("generate_preset_pass_manager: approximation_degree default changed None -> 1.0 (no implicit approximation).",
    ["1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml"], "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")], "default_value_change",
    "Pass approximation_degree=None to keep the old implicit behaviour (note says previous default caused !=1.0 approximation).",
    filt={"omits": [{"name": "approximation_degree", "position": 14}]})

add("qiskit.pulse changes removed in 1.0: pulse.instructions.Call, ParametricPulse, discrete pulse library (constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag), builder.call_gate/cx/u1/u2/u3/x and transpiler/scheduler settings functions, default_transpiler_settings/default_circuit_scheduler_settings of build(), ScheduleBlock.scoped_parameters/search_parameters, AlignmentKind.to_dict methods, InstructionToQobjConverter.convert_* and QobjToInstructionConverter.convert_*/bind_pulse.",
    ["1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml",
     "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml",
     "1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
    "reference",
    [T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.Call"), T("qiskit.pulse.instructions.call.Call"), T("qiskit.pulse.library.ParametricPulse"), T("qiskit.pulse.library.parametric_pulses"),
     T("qiskit.pulse.library.discrete")]
    + [T("qiskit.pulse.library." + n) for n in ("constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag")]
    + [T("qiskit.pulse.builder." + n) for n in ("call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings")]
    + [T("qiskit.pulse." + n) for n in ("call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings")]
    + [T(f, m, True) for f in ("qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock") for m in ("scoped_parameters", "search_parameters")]
    + [T(f, "to_dict") for f in ("qiskit.pulse.transforms.alignments.AlignmentKind", "qiskit.pulse.transforms.alignments.AlignEquispaced", "qiskit.pulse.transforms.alignments.AlignFunc")]
    + [T(f + ".InstructionToQobjConverter", m) for f in ("qiskit.qobj.converters", "qiskit.qobj.converters.pulse_instruction") for m in
       ("convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot")]
    + [T(f + ".QobjToInstructionConverter", m) for f in ("qiskit.qobj.converters", "qiskit.qobj.converters.pulse_instruction") for m in
       ("convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot")],
    "method_removal",
    "Discrete pulses -> SymbolicPulse counterparts (e.g. qiskit.pulse.library.Gaussian); ParametricPulse -> SymbolicPulse; scoped_parameters/search_parameters -> ScheduleBlock.parameters; converter methods -> call the converter instance like a function; builder gate commands: build the schedule from the circuit via schedule() and pulse.call(sched).",
    info="Per-pulse argument mapping (discrete function -> SymbolicPulse class) was not read from the 0.46 notes; the 1.0 note refers to the 0.46 release notes. Converter classes verified in qiskit/qobj/converters/pulse_instruction.py at 0.25.0.")

add("Primitive jobs: PrimitiveJob.submit and wait_for_final_state removed; PrimitiveJob now derives from BasePrimitiveJob rather than JobV1 (not a JobV1 any more).",
    ["1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml"], "reference",
    [T("qiskit.primitives.primitive_job.PrimitiveJob", "submit", True), T("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state", True),
     T("qiskit.primitives.PrimitiveJob", "submit", True), T("qiskit.primitives.PrimitiveJob", "wait_for_final_state", True)],
    "method_removal", "Primitive jobs start on creation; drop .submit(); poll with job.status()/job.result().")

add("DAGCircuit.apply_operation_back/apply_operation_front: passing None as qargs/cargs no longer allowed (use ()).",
    ["1.0/remove-dag-none-be220777dc246803.yaml", "0.45/dag-deprecate-none-args-e6ef868148da275d.yaml"], "call",
    [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back"), T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front")],
    None, "Before: dag.apply_operation_back(op, None, None)\nAfter: dag.apply_operation_back(op, (), ())",
    info="Break depends on the argument value None; not statically filterable.")

add("qiskit.qpy.dump: `circuits` keyword removed (use programs); QPY default format version is now 11 (was 8 in 0.25).",
    ["0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", "0.25/qpy-layout-927ab34f2b47f4aa.yaml"],
    "call", [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")], "optional_param_removal",
    "Before: qpy.dump(circuits=qc, file_obj=f)\nAfter: qpy.dump(programs=qc, file_obj=f)", filt={"keywords": ["circuits"]})

add("SuzukiTrotter now raises for odd `order`; TwoQubitBasisDecomposer instances no longer accept `target` keyword (use first positional or `unitary`); CouplingMap.subgraph removed (use reduce); QCircuitImage constructor args qregs/cregs/layout/global_phase removed.",
    ["0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", "1.0/rollup-removals-ce8326ea90c0ad99.yaml"], "reference",
    [T("qiskit.transpiler.CouplingMap", "subgraph"), T("qiskit.transpiler.coupling.CouplingMap", "subgraph")]
    + [T("qiskit.synthesis.SuzukiTrotter"), T("qiskit.synthesis.evolution.SuzukiTrotter"), T("qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter")]
    + [T(f, "__call__") for f in ("qiskit.quantum_info.TwoQubitBasisDecomposer", "qiskit.quantum_info.synthesis.TwoQubitBasisDecomposer", "qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitBasisDecomposer")]
    + [T("qiskit.visualization.circuit.latex.QCircuitImage")],
    "method_removal",
    "CouplingMap.subgraph(nodelist) -> CouplingMap.reduce(nodelist) (note: 'reduce' is suggested; verify semantics). SuzukiTrotter order must be even. TwoQubitBasisDecomposer()(target=u) -> decomposer(u) or decomposer(unitary=u).",
    info="Mixed BC (class paths verified at 0.25.0); the SuzukiTrotter odd-order and TwoQubitBasisDecomposer `target=` breaks depend on argument values/keywords that a single filter cannot express. The note's exact removed QCircuitImage/ SuzukiTrotter semantics were not read from a PR.")

add("Environment/default behaviour changes in 1.0: qiskit.utils.deprecation.deprecate_function — note claims removal, but the function still exists at 1.0.2 (source contradicts note; not locatable).",
    ["0.45/remove_deprecated_functionality-13b33f9dfa7d690a.yaml"], "environment", None, None,
    "None; function still defined at 1.0.2 (qiskit/utils/deprecation.py:279). Do not rewrite.",
    info="Contradiction between release note and source: git grep at 1.0.2 shows deprecate_function still defined.")

add("Environment requirements changed in 1.0: symengine>=0.11 required on all platforms (sympy fallback gone), rustworkx>=0.14.0, psutil dependency removed (default parallel process count may change; use num_processes / QISKIT_NUM_PROCS), graphviz needed for plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout (0.45), toqm/bip-mapper extras removed.",
    ["1.0/platform-support-f7f693aaf5dec044.yaml", "1.0/symengine_1-c907ed541eeb9a02.yaml", "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml",
     "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml", "0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml", "0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml"],
    "environment", None, None, "Install the new requirements; ensure environment satisfies them.")

add("Behaviour changes (not locatable by name): standard gates (HGate, XGate, CXGate, ...) are singletons and immutable (setting label/duration/unit/condition raises; use to_mutable()/c_if); Measure and Reset immutable; circuit instances shared; assign_parameters binds floats directly; preset passmanagers cap VF2 trials and no longer run RemoveResetInZeroState; UnitaryGate 1q definition uses UGate; Gate.control definitions may differ; default plugin name reserved; QuasiDistribution repr rounding; BasicAer h/p/u basis; symbolic pulse validation moved to __init__; 2^32 bit limit.",
    ["0.45/singletons-83782de8bd062cbc.yaml", "1.0/singletonize-instructions-78723f68cd0ac03f.yaml",
     "0.25/circuit-assign-parameter-to-concrete-value-7cad75c97183257f.yaml", "0.25/preset-pm-vf2-max-trials-958bb8a36fff472f.yaml", "0.45/keep-initial-resets-a5f75cb16c8edb57.yaml",
     "0.45/default-reserved-plugin-name-3825c2000a579e38.yaml", "1.0/symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml", "1.0/bit-interning-35da0aaa76aa7fc5.yaml"],
    "environment", None, None, "Use gate.to_mutable() before mutating; don't rely on per-instance identity.",
    info="Behavioural; recorded only. No signature-level evidence checked beyond release notes.")

json.dump({"breaking_changes": bcs}, open(sys.argv[1], "w"), indent=2)
print(len(bcs))
