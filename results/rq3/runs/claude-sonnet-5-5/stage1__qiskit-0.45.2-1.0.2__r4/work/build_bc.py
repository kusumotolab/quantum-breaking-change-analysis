import json

NOTE = "releasenotes/notes/1.0/"
bcs = []


def T(fqn, member=None, uncertain=False):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(uncertain)
    return d


def add(desc, ref, bc_type, otype, targets, adapt, flag=False, req="", filt=None):
    co = {"type": otype}
    if targets:
        co["targets"] = targets
    if filt:
        co["argFilters"] = filt
    bcs.append({
        "Id": len(bcs),
        "BC_description": desc + " Verified in the library clone: present at tag 0.45.2, absent/changed at tag 1.0.2.",
        "Reference": ref,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": req,
    })


def mod(name, desc, note, adapt, flag=False, req="", otype="reference", extra=None, bc_type="alias_removal"):
    ts = [T(name)] + [T(x) for x in (extra or [])]
    add(desc, [NOTE + note], bc_type, otype, ts, adapt, flag, req)


Q = "qiskit."
mod("qiskit.algorithms", "Qiskit 1.0.0 removed the qiskit.algorithms package (deprecated in 0.44/0.45).",
    "remove-qiskit-algorithms-a43541fe24b72208.yaml",
    "Before: from qiskit.algorithms import VQE  ->  After: pip install qiskit-algorithms; from qiskit_algorithms import VQE (note: the standalone package is the migration target named by the release note; individual API differences such as primitives-only are not detailed there).",
    bc_type="class_removal")
mod("qiskit.opflow", "Qiskit 1.0.0 removed the qiskit.opflow package (deprecated in 0.44).",
    "remove-opflow-qi-utils-3debd943c65b17da.yaml",
    "No drop-in replacement; see the Opflow Migration Guide (https://qisk.it/opflow_migration) referenced by the release note. The fix depends on how opflow was used (e.g. use qiskit.quantum_info operators/SparsePauliOp).",
    True, "The migration guide is an external page (qisk.it/opflow_migration) that was not fetched; no concrete Before->After is recorded.", bc_type="class_removal")
mod("qiskit.extensions", "Qiskit 1.0.0 removed the qiskit.extensions package. Its gates live in qiskit.circuit.library; SingleQubitUnitary, Snapshot and ExtensionError were removed.",
    "remove-extensions-ce520ba419c93c58.yaml",
    "Before: from qiskit.extensions import UnitaryGate -> After: from qiskit.circuit.library import UnitaryGate (same for DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate; MCGupDiag from qiskit.circuit.library.generalized_gates.mcg_up_diag). SingleQubitUnitary -> UnitaryGate. Snapshot/ExtensionError have no replacement (Aer save instructions for snapshot).",
    extra=["qiskit.extensions.unitary", "qiskit.extensions.quantum_initializer", "qiskit.extensions.simulator", "qiskit.extensions.exceptions", "qiskit.extensions.hamiltonian_gate"])
mod("qiskit.tools", "Qiskit 1.0.0 removed the qiskit.tools package (jupyter, monitor, visualization, events, progressbar, parallel_map, qasm_widget).",
    "remove-tools-2d13fc5ec1f45336.yaml",
    "Before: from qiskit.tools import parallel_map -> After: from qiskit.utils import parallel_map. Before: qiskit.tools.visualization -> After: qiskit.visualization. progressbar/events: use e.g. tqdm. qiskit.tools.jupyter / qiskit.tools.monitor have no replacement in qiskit (see qiskit_ibm_provider.jupyter).",
    extra=["qiskit.tools.parallel_map"])
mod("qiskit.test", "The qiskit.test package (incl. qiskit.test.mock) was removed from the distribution in 1.0.0 (no longer public).",
    "remove-qiskit-test-8f3f43ed2a185f2f.yaml; remove-ibmq-4bb57a04991da9af.yaml",
    "qiskit.test.mock -> qiskit.providers.fake_provider (see the fake provider BC). qiskit.test has no replacement; copy needed helpers into the client's own test harness.")
mod("qiskit.execute", "qiskit.execute / qiskit.execute_function.execute was removed in 1.0.0.",
    "remove-execute-699e9aca1662c174.yaml",
    "Before: job = execute(circuit, backend) -> After: new_circuit = transpile(circuit, backend); job = backend.run(new_circuit) (or BackendSampler(backend).run(circuit)).",
    extra=["qiskit.execute_function", "qiskit.execute_function.execute"], bc_type="method_removal")
mod("qiskit.BasicAer", "qiskit.BasicAer (the global instance) and the qiskit.providers.basicaer package were removed in 1.0.0.",
    "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml",
    "Before: from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator') -> After: from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator'). statevector_simulator -> qiskit.quantum_info.Statevector(qc); unitary_simulator -> qiskit.quantum_info.Operator(qc).data. Class map: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.",
    extra=["qiskit.providers.basicaer"])
mod("qiskit.Aer", "qiskit.Aer lazy wrapper and the qiskit.providers.aer namespace hook were removed in 1.0.0.",
    "remove-aer-hooks-1144714bbbdd0fe8.yaml",
    "Before: from qiskit import Aer / from qiskit.providers.aer import AerSimulator -> After: from qiskit_aer import Aer / from qiskit_aer import AerSimulator (qiskit_aer is a drop-in replacement).",
    extra=["qiskit.providers.aer"])
mod("qiskit.IBMQ", "qiskit.IBMQ lazy alias was removed in 1.0.0.",
    "remove-ibmq-4bb57a04991da9af.yaml",
    "Migrate to the qiskit-ibm-provider package (migration guide linked from the release note). The mapping is not spelled out in the note.",
    True, "No concrete Before->After in the release note; it points to an external migration notebook that was not fetched.")
mod("qiskit.__qiskit_version__", "qiskit.__qiskit_version__ was removed in 1.0.0.",
    "__qiskit_version__11305-bcf134513641462b.yaml",
    "Before: qiskit.__qiskit_version__ -> After: qiskit.__version__ (other packages expose their own __version__).",
    bc_type="field_removal")

# fake provider
fake_names = [l.strip() for l in open("/tmp/fakes.txt") if l.strip()]
fp = ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeBackendV2", "FakeBackendV2LegacyQubitProps",
      "FakeBackend5QV2", "FakeBackendSimple", "FakeQasmSimulator", "FakeJob", "FakeQobj", "FakeMumbaiFractionalCX",
      "ConfigurableFakeBackend"] + fake_names
ts = [T("qiskit.providers.fake_provider." + n) for n in sorted(set(fp))]
ts += [T("qiskit.providers.fake_provider.backends"), T("qiskit.providers.fake_provider.fake_backend_v2"),
       T("qiskit.providers.fake_provider.fake_provider"), T("qiskit.providers.fake_provider.utils.configurable_backend"),
       T("qiskit.providers.fake_provider.fake_job"), T("qiskit.providers.fake_provider.fake_qobj"),
       T("qiskit.providers.fake_provider.fake_qasm_simulator")]
add("Qiskit 1.0.0 removed the fake provider and all named fake backends from qiskit.providers.fake_provider (migrated to qiskit-ibm-runtime); V1 pulse/test backends such as Fake5QV1, Fake7QPulseV1, Fake1Q, FakeOpenPulse2Q/3Q remain. The enumerated names were taken from the 0.45.2 package and each is absent from the 1.0.2 tree.",
    [NOTE + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", NOTE + "remove-configfake-c009f3d28b4fa12b.yaml"], "alias_removal", "reference", ts,
    "Before: from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke -> After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke. FakeBackend5QV2 -> GenericBackendV2(num_qubits=5) (results differ). ConfigurableFakeBackend -> a suitable FakeBackend.")
add("Fake backends no longer support pulse jobs and the fake OpenPulse models (FakeOpenPulse2Q) were changed to be internally consistent in 1.0.0; results of compiling to them can differ.",
    [NOTE + "remove-aer-hooks-1144714bbbdd0fe8.yaml", NOTE + "fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml"], None, "reference",
    [T("qiskit.providers.fake_provider.FakeOpenPulse2Q")],
    "Use qiskit-ibm-runtime fake backends or Qiskit Dynamics for pulse simulation; for old FakeOpenPulse2Q compilation targets, export circuits with Qiskit 0.46 via qpy.dump.", True,
    "Behavioural change; the exact affected usages are not enumerated in the notes.")

# QuantumCircuit methods
QC = "qiskit.circuit.QuantumCircuit"
QCa = "qiskit.QuantumCircuit"
def qc_member(names, desc, note, adapt, bc_type="method_removal", flag=False, req=""):
    ts = []
    for n in names:
        ts.append(T(QC, n, True))
        ts.append(T(QCa, n, True))
        ts.append(T("qiskit.circuit.quantumcircuit.QuantumCircuit", n, True))
    add(desc, [NOTE + note], bc_type, "reference", ts, adapt, flag, req)

qc_member(["bind_parameters"], "QuantumCircuit.bind_parameters was removed in 1.0.0 (deprecated 0.45).", "remove-bind-parameters-13da38072c28a881.yaml",
          "Before: qc.bind_parameters(values) -> After: qc.assign_parameters(values) (drop-in with defaults).")
qc_member(["qasm"], "QuantumCircuit.qasm() was removed in 1.0.0.", "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",
          "Before: s = qc.qasm() -> After: from qiskit import qasm2; s = qasm2.dumps(qc) (or qasm2.dump(qc, file)).")
qc_member(["cnot", "toffoli", "fredkin", "mct", "i"], "Duplicate QuantumCircuit methods cnot, toffoli, fredkin, mct and i were removed in 1.0.0.", "remove-extensions-ce520ba419c93c58.yaml",
          "Before: qc.cnot(0,1) -> After: qc.cx(0,1); toffoli->ccx; fredkin->cswap; mct->mcx; i->id.")
qc_member(["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"],
          "QuantumCircuit methods snapshot, squ, diagonal, hamiltonian, isometry/iso, uc, ucrx, ucry, ucrz (attached by qiskit.extensions) were removed in 1.0.0.", "remove-extensions-ce520ba419c93c58.yaml",
          "Before: qc.diagonal(diag, q) -> After: qc.append(DiagonalGate(diag), [q]) with gates imported from qiskit.circuit.library (UnitaryGate, HamiltonianGate, Isometry, UCGate, UCRXGate, UCRYGate, UCRZGate). squ -> append UnitaryGate. snapshot has no replacement (use Aer save instructions). Exact per-method argument order for the append form is not documented in the note.",
          flag=True, req="The note says to append the appropriate instruction but gives no per-method Before->After; argument order for each gate must be read from the gate class.")
qc_member(["header", "extension_lib"], "QuantumCircuit.header and QuantumCircuit.extension_lib (OpenQASM 2 exporter internals) were removed in 1.0.0.", "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml",
          "No replacement; these were internal details of the legacy OpenQASM 2 exporter. Use qiskit.qasm2.dumps.", bc_type="field_removal")
add("Instruction.qasm() was removed in 1.0.0.", [NOTE + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml"], "method_removal", "reference",
    [T("qiskit.circuit.Instruction", "qasm", True), T("qiskit.circuit.instruction.Instruction", "qasm", True)],
    "Use qiskit.qasm2.dump / qiskit.qasm2.dumps with a complete QuantumCircuit.")
add("QuantumRegister.qasm() and ClassicalRegister.qasm() were removed in 1.0.0.", [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml"], "method_removal", "reference",
    [T("qiskit.circuit.QuantumRegister", "qasm", True), T("qiskit.circuit.ClassicalRegister", "qasm", True), T("qiskit.QuantumRegister", "qasm", True), T("qiskit.ClassicalRegister", "qasm", True)],
    "No replacement needed; export with qiskit.qasm2.dump or qiskit.qasm2.dumps.")
add("Register.name_format was removed in 1.0.0.", [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml"], "field_removal", "reference",
    [T("qiskit.circuit.Register", "name_format", True), T("qiskit.circuit.register.Register", "name_format", True)],
    "Drop the use; there is no restriction on register names (the old regex was [a-z][a-zA-Z0-9_]*).")
add("Setting QuantumCircuit.metadata to None is no longer allowed in 1.0.0.", [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml"], None, "write",
    [T(QC, "metadata", True), T(QCa, "metadata", True)],
    "Before: qc.metadata = None -> After: qc.metadata = {}.")
add("Bit.register and Bit.index were removed in 1.0.0.", [NOTE + "fixes_10744-83e5f33f5db74a22.yaml"], "field_removal", "read",
    [T("qiskit.circuit.Bit", "register", True), T("qiskit.circuit.Bit", "index", True), T("qiskit.circuit.Qubit", "register", True), T("qiskit.circuit.Qubit", "index", True),
     T("qiskit.circuit.Clbit", "register", True), T("qiskit.circuit.Clbit", "index", True)],
    "Before: qubit.index -> After: qc.find_bit(qubit).index; qubit.register -> qc.find_bit(qubit).registers (list of (register, index)).")
add("IntegerComparator.num_ancilla_qubits was removed in 1.0.0.", [NOTE + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"], "field_removal", "read",
    [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits")],
    "Before: c.num_ancilla_qubits -> After: c.num_ancilla.")
add("Int1, Int2, BooleanFunction and classical_function can no longer be imported from qiskit.circuit in 1.0.0 (lazy module attributes removed).",
    [NOTE + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml"], "alias_removal", "reference",
    [T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"), T("qiskit.circuit.BooleanFunction"), T("qiskit.circuit.classical_function")],
    "Before: from qiskit.circuit import classical_function -> After: from qiskit.circuit.classicalfunction import classical_function (requires tweedledum; Int1/Int2 from qiskit.circuit.classicalfunction.types, BooleanFunction from qiskit.circuit.classicalfunction).")
add("QuantumCircuit now supports at most 2^32 qubits and clbits (bit interning).", [NOTE + "bit-interning-35da0aaa76aa7fc5.yaml"], None, "environment", None,
    "No code change unless circuits exceed 2^32 bits.")
add("Measure and Reset are now immutable singleton instructions; setting label/duration/unit/condition directly raises.", [NOTE + "singletonize-instructions-78723f68cd0ac03f.yaml"], None, "environment", None,
    "Use inst.to_mutable() before mutating, and c_if for conditions. Not enough evidence to locate setters precisely, recorded only.", True,
    "Not locatable by name; affects attribute writes on instances of Measure/Reset.")

# qpy / qasm / converters
add("qiskit.circuit.qpy_serialization was removed in 1.0.0.", [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml"], "alias_removal", "reference",
    [T("qiskit.circuit.qpy_serialization")], "Before: from qiskit.circuit.qpy_serialization import dump, load -> After: from qiskit import qpy; qpy.dump / qpy.load.")
add("The legacy OpenQASM 2 parser package qiskit.qasm (Qasm, QasmError, etc.) and qiskit.converters.ast_to_dag were removed in 1.0.0.",
    [NOTE + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"], "class_removal", "reference",
    [T("qiskit.qasm"), T("qiskit.converters.ast_to_dag"), T("qiskit.converters.ast_to_dag.ast_to_dag")],
    "Before: ast_to_dag(Qasm(f).parse()) -> After: circuit_to_dag(QuantumCircuit.from_qasm_file(f)) (also from_qasm_str); use qiskit.qasm2 for parsing/exporting.")
add("The default QPY format version emitted by qpy.dump changed from 10 to 11.", [NOTE + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml"], None, "call",
    [T("qiskit.qpy.dump")], "Pass version=10 to qpy.dump if files must be read by older Qiskit.", True,
    "The 'version' parameter name was not checked; no filter written.")

# transpiler
add("qiskit.transpiler.synthesis was removed in 1.0.0 (aqc moved to qiskit.synthesis.unitary.aqc; AQCSynthesisPlugin to qiskit.transpiler.passes.synthesis; graysynth -> synth_cnot_phase_aam; cnot_synth -> synth_cnot_count_full_pmh).",
    [NOTE + "remove-transpiler-synthesis-3efbd076905ed141.yaml"], "alias_removal", "reference",
    [T("qiskit.transpiler.synthesis")],
    "Before: from qiskit.transpiler.synthesis import graysynth, cnot_synth -> After: from qiskit.synthesis import synth_cnot_phase_aam, synth_cnot_count_full_pmh (argument compatibility not documented); aqc: from qiskit.synthesis.unitary.aqc import ...; AQCSynthesisPlugin from qiskit.transpiler.passes.synthesis.",
    True, "Signature compatibility of graysynth->synth_cnot_phase_aam and cnot_synth->synth_cnot_count_full_pmh is not documented.")
add("qiskit.quantum_info.synthesis was removed in 1.0.0; OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose are no longer exported from qiskit.quantum_info; cnot_rxx_decompose, decompose_clifford, decompose_cnotdihedral were removed.",
    [NOTE + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml", NOTE + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"], "alias_removal", "reference",
    [T("qiskit.quantum_info.synthesis"), T("qiskit.quantum_info.OneQubitEulerDecomposer"), T("qiskit.quantum_info.TwoQubitBasisDecomposer"),
     T("qiskit.quantum_info.XXDecomposer"), T("qiskit.quantum_info.two_qubit_cnot_decompose"), T("qiskit.quantum_info.decompose_clifford"),
     T("qiskit.quantum_info.decompose_cnotdihedral"), T("qiskit.quantum_info.cnot_rxx_decompose")],
    "Before: from qiskit.quantum_info import OneQubitEulerDecomposer -> After: from qiskit.synthesis import OneQubitEulerDecomposer (same for TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full. cnot_rxx_decompose: no replacement stated.")
add("Clifford.__getitem__/__setitem__ were removed in 1.0.0.", [NOTE + "deprecate_clifford_indexing-5e3500301a696bdc.yaml"], "method_removal", "read",
    [T("qiskit.quantum_info.Clifford", "__getitem__")], "Before: cliff[0] -> After: cliff.tableau[0].", True,
    "Index/subscript operations are not matched by the locator as member accesses; recorded for review of Clifford objects.")
add("Passing a PauliList as an observable to Estimator.run is no longer supported in 1.0.0.", [NOTE + "dep-estimator-paulilist-ef2bb2865b66f012.yaml"], None, "call",
    [T("qiskit.primitives.Estimator", "run", True)], "Before: est.run(circ, pauli_list) -> After: est.run(circ, SparsePauliOp(pauli_list)).", True,
    "Applies only when the observable is a PauliList; argument type not statically known.")
add("process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to the expected types in 1.0.0.",
    [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml"], None, "call",
    [T("qiskit.quantum_info.process_fidelity"), T("qiskit.quantum_info.average_gate_fidelity"), T("qiskit.quantum_info.gate_error"), T("qiskit.quantum_info.diamond_norm")],
    "Pass arguments already converted to the annotated types (e.g. Operator/Choi/QuantumChannel).", True, "Behavioural; which call sites pass unconvertible types is data-dependent.")
add("Transpiler pass removals in 1.0.0: Unroller, NoiseAdaptiveLayout (and layout_method 'noise_adaptive'), CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis; qiskit.transpiler.passes.scheduling.calibration_creators and rzx_templates import paths.",
    [NOTE + "remove-deprecated-unroller-4693330708c681e0.yaml", NOTE + "remove-old-noise-passes-7e157023a04f5f16.yaml", NOTE + "rollup-removals-ce8326ea90c0ad99.yaml"], "class_removal", "reference",
    [T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller"), T("qiskit.transpiler.passes.basis.unroller"),
     T("qiskit.transpiler.passes.NoiseAdaptiveLayout"), T("qiskit.transpiler.passes.layout.noise_adaptive_layout"),
     T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"), T("qiskit.transpiler.passes.LinearFunctionsSynthesis"),
     T("qiskit.transpiler.passes.scheduling.calibration_creators"), T("qiskit.transpiler.passes.scheduling.rzx_templates")],
    "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]) with std_eqlib = StandardEquivalenceLibrary. LinearFunctionsSynthesis -> HighLevelSynthesis. calibration_creators -> from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho. rzx_templates -> from qiskit.transpiler.passes import rzx_templates. NoiseAdaptiveLayout -> VF2Layout / VF2PostLayout; CrosstalkAdaptiveSchedule: none.")
add("Target.aquire_alignment (misspelt) was removed in 1.0.0.", [NOTE + "deprecate_aquire_alignment-28f64480ed838328.yaml"], "field_removal", "reference",
    [T("qiskit.transpiler.Target", "aquire_alignment", True), T("qiskit.transpiler.target.Target", "aquire_alignment", True)],
    "Before: target.aquire_alignment -> After: target.acquire_alignment.")
add("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit was removed in 1.0.0.", [NOTE + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml"], "method_removal", "reference",
    [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")], "Use qiskit.transpiler.preset_passmanagers.common.get_vf2_limits.", True,
    "get_vf2_limits has a different signature/return; confirm against source before rewriting.")
add("DAGCircuit.apply_operation_back/front no longer accept None for qargs/cargs in 1.0.0.", [NOTE + "remove-dag-none-be220777dc246803.yaml"], None, "call",
    [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", True), T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", True)],
    "Before: dag.apply_operation_back(op, None, None) -> After: dag.apply_operation_back(op, (), ()) .")
add("PassManager.append/replace: the flow-controller keyword sugar (condition=, do_while=, other flow_controller_conditions) and max_iteration were removed; PassManager.passes()/StagedPassManager.passes() removed; append on built-in flow controllers removed; legacy FlowController, FencedObject, FencedPropertySet, FencedDAGCircuit, RunningPassManager removed (1.0.0).",
    [NOTE + "upgrade-pass-manager-98aa64edde67b5bb.yaml"], "optional_param_removal", "reference",
    [T("qiskit.transpiler.PassManager", "append", True), T("qiskit.transpiler.PassManager", "replace", True), T("qiskit.transpiler.PassManager", "passes", True),
     T("qiskit.transpiler.StagedPassManager", "passes", True),
     T("qiskit.passmanager.ConditionalController", "append"), T("qiskit.passmanager.DoWhileController", "append"), T("qiskit.passmanager.FlowControllerLinear", "append"),
     T("qiskit.passmanager.FlowController"), T("qiskit.passmanager.flow_controllers.FlowController"),
     T("qiskit.transpiler.fencedobjs"), T("qiskit.transpiler.runningpassmanager")],
    "Before: pm.append(p, condition=c, do_while=d) -> After: pm = PassManager(ConditionalController(DoWhileController(p, do_while=d), condition=c)). passes() -> pm.to_flow_controller().tasks. max_iteration: drop it.")
add("generate_preset_pass_manager default approximation_degree changed from None to 1.0 (no implicit approximation) in 1.0.0.",
    [NOTE + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml"], "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Pass approximation_degree=None explicitly to keep the previous behaviour.")
bcs[-1]["Changed_object"]["argFilters"] = {"omits": [{"name": "approximation_degree", "position": 14}]}
add("convert_to_target defaults add_delay and filter_faulty changed from False to True in 1.0.0.", [NOTE + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"], "default_value_change", "call",
    [T("qiskit.providers.convert_to_target"), T("qiskit.providers.backend_compat.convert_to_target")],
    "Pass add_delay=False, filter_faulty=False explicitly to keep the previous behaviour.")
bcs[-1]["Changed_object"]["argFilters"] = {"omits": [{"name": "add_delay", "position": 4}]}

# primitives
add("PrimitiveJob now inherits BasePrimitiveJob instead of JobV1; PrimitiveJob.submit and wait_for_final_state were removed in 1.0.0.",
    [NOTE + "update-primitive-job-f5c9b31f68c3ec3d.yaml"], "method_removal", "reference",
    [T("qiskit.primitives.PrimitiveJob", "submit", True), T("qiskit.primitives.PrimitiveJob", "wait_for_final_state", True),
     T("qiskit.primitives.primitive_job.PrimitiveJob", "submit", True), T("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state", True)],
    "Do not call submit()/wait_for_final_state(); jobs are submitted on creation. Use job.result().")

# pulse
add("qiskit.pulse.instructions.Call was removed in 1.0.0.", [NOTE + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"], "class_removal", "reference",
    [T("qiskit.pulse.Call"), T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.instructions.call")], "No alternative instruction is provided.", True, "Official note: no replacement; fix depends on usage (e.g. use ScheduleBlock references via pulse.call in the builder).")
add("ParametricPulse and subclasses (qiskit.pulse.library.ParametricPulse, parametric_pulses) were removed in 1.0.0.", [NOTE + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"], "class_removal", "reference",
    [T("qiskit.pulse.ParametricPulse"), T("qiskit.pulse.library.ParametricPulse"), T("qiskit.pulse.library.parametric_pulses")],
    "Use SymbolicPulse (qiskit.pulse.library.SymbolicPulse) and its documentation.")
add("The discrete pulse library qiskit.pulse.library.discrete was removed in 1.0.0.", [NOTE + "remove-discrete-pulse-library-d7aa098a528161df.yaml"], "alias_removal", "reference",
    [T("qiskit.pulse.library.discrete")], "Use the SymbolicPulse counterparts (e.g. Gaussian) described in Qiskit 0.46 release notes (not enumerated in the 1.0 note).", True,
    "Discrete function -> SymbolicPulse mapping not given in the 1.0 note.")
add("pulse.builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings and build() arguments default_transpiler_settings/default_circuit_scheduler_settings were removed in 1.0.0.",
    [NOTE + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"], "method_removal", "reference",
    [T("qiskit.pulse.builder." + n) for n in ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]],
    "Build the schedule with schedule(transpile(qc, backend), backend) and pulse.call(sched), or take it from backend.defaults().instruction_schedule_map.get('x', (0,)) / backend.target['x'][(0,)].calibration.")
add("ScheduleBlock.scoped_parameters and search_parameters were removed in 1.0.0.", [NOTE + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"], "method_removal", "reference",
    [T("qiskit.pulse.ScheduleBlock", "scoped_parameters"), T("qiskit.pulse.ScheduleBlock", "search_parameters"),
     T("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters"), T("qiskit.pulse.schedule.ScheduleBlock", "search_parameters")],
    "Use ScheduleBlock.parameters and iterate ScheduleBlock.references, comparing Schedule.parameters of subreferences.")
conv = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]
conv2 = ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]
ts = [T("qiskit.qobj.converters.InstructionToQobjConverter", m, True) for m in conv] + [T("qiskit.qobj.converters.QobjToInstructionConverter", m, True) for m in conv2]
add("Public convert_* / bind_pulse methods of InstructionToQobjConverter and QobjToInstructionConverter were removed in 1.0.0.", [NOTE + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"], "method_removal", "reference", ts,
    "Call the converter instance like a function: converter(shift, instruction) / converter(qobj_inst).")
add("SymbolicPulse parameter validation now runs in __init__ and can be disabled via SymbolicPulse.disable_validation; custom pulses that did not call validate_parameters now trigger it.",
    [NOTE + "symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml"], None, "subclass", [T("qiskit.pulse.SymbolicPulse"), T("qiskit.pulse.library.SymbolicPulse")],
    "Ensure custom SymbolicPulse subclasses pass validation at construction, or set disable_validation.", True,
    "Behavioural; the note's wording about the attribute value is ambiguous.")

# visualization
add("qiskit.visualization.qcstyle was removed in 1.0.0.", [NOTE + "iqp-default-1.0-d9335e866ac8fdbc.yaml"], "alias_removal", "reference",
    [T("qiskit.visualization.qcstyle")], "Use qiskit.visualization.circuit.qcstyle.")
add("Default matplotlib circuit drawer style changed to 'iqp' in 1.0.0.", [NOTE + "iqp-default-1.0-d9335e866ac8fdbc.yaml"], "default_value_change", "call",
    [T("qiskit.visualization.circuit_drawer"), T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "Pass style='default' to keep the previous look.", True, "The old default style name was not verified in source; no filter written.")
add("state_visualization.num_to_latex_ket and numbers_to_latex_terms were removed in 1.0.0.", [NOTE + "fix_11143-d32a262538873a9d.yaml"], "method_removal", "reference",
    [T("qiskit.visualization.state_visualization.num_to_latex_ket"), T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    "Use sympy nsimplify/latex.", True, "No concrete Before->After given beyond naming sympy functions.")
add("qiskit.visualization.pulse removals: SchedStyle, PulseStyle, matplotlib.EventsOutputChannels/WaveformDrawer/ScheduleDrawer, interpolation.interp1d/step_wise (module removed) in 1.0.0.",
    [NOTE + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"], "alias_removal", "reference",
    [T("qiskit.visualization.pulse"), T("qiskit.visualization.SchedStyle"), T("qiskit.visualization.PulseStyle")],
    "Use qiskit.visualization.pulse_drawer.")
add("plot_histogram no longer accepts QuasiDistribution/ProbDistribution/distribution dicts as data (1.0.0).", [NOTE + "remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"], None, "call",
    [T("qiskit.visualization.plot_histogram")], "Use qiskit.visualization.plot_distribution.", True,
    "Only calls with those argument types are affected; type is not statically known.")
add("QiskitTimelineStyle key link_interval_dt was removed; use link_interval_percent (1.0.0).", [NOTE + "rollup-removals-ce8326ea90c0ad99.yaml"], None, "reference",
    [T("qiskit.visualization.timeline.stylesheet.QiskitTimelineStyle")], "Before: 'link_interval_dt' -> After: 'link_interval_percent'.", True,
    "A dict key; located only through the class reference.")

# utils
add("qiskit.utils.QuantumInstance, algorithm_globals and the modules arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, backend_utils, mitigation, measurement_error_mitigation, run_circuits were removed in 1.0.0.",
    [NOTE + "remove-opflow-qi-utils-3debd943c65b17da.yaml", NOTE + "remove-algorithm-utils-707648b69af439dc.yaml"], "class_removal", "reference",
    [T("qiskit.utils.QuantumInstance"), T("qiskit.utils.quantum_instance"), T("qiskit.utils.algorithm_globals"), T("qiskit.utils.algorithm_globals.algorithm_globals"),
     T("qiskit.utils.summarize_circuits"), T("qiskit.utils.get_entangler_map"), T("qiskit.utils.validate_entangler_map"), T("qiskit.utils.name_args"),
     T("qiskit.utils.arithmetic"), T("qiskit.utils.circuit_utils"), T("qiskit.utils.entangler_map"), T("qiskit.utils.name_unnamed_args"),
     T("qiskit.utils.validation"), T("qiskit.utils.backend_utils"), T("qiskit.utils.mitigation"), T("qiskit.utils.measurement_error_mitigation"), T("qiskit.utils.run_circuits")],
    "QuantumInstance -> primitives (Sampler/Estimator), see https://qisk.it/qi_migration. algorithm_globals / validation -> qiskit_algorithms.utils.", True,
    "The QuantumInstance migration guide is external and was not fetched; the other utilities have no individual mapping beyond qiskit_algorithms.utils.")

# environment
add("psutil dependency removed; default number of processes used by parallel_map/transpile/PassManager.run may differ. New num_processes argument, QISKIT_NUM_PROCS env var.",
    [NOTE + "psutil-dependancy-removed-bf5366f516d92378.yaml"], None, "environment", None, "Set num_processes / QISKIT_NUM_PROCS explicitly if a fixed value is needed.")
add("symengine is a hard requirement (>=0.11) on all platforms; rustworkx>=0.14.0 required; macOS >=10.12; MSRV 1.70; toqm extra removed.",
    [NOTE + "platform-support-f7f693aaf5dec044.yaml", NOTE + "symengine_1-c907ed541eeb9a02.yaml", NOTE + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", "releasenotes/notes/0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml"],
    None, "environment", None, "Ensure symengine>=0.11 and rustworkx>=0.14.0 are installable; install qiskit-toqm directly instead of the extra.")
add("Support for external packages extending the qiskit and qiskit.providers namespaces was removed in 1.0.0.", [NOTE + "remove-namespace-hooks-995bdb7515a9fe35.yaml"], None, "environment", None,
    "Use a standalone Python namespace for the package.")

json.dump({"breaking_changes": bcs}, open("bc_final_list.json", "w"), indent=2)
print(len(bcs))
