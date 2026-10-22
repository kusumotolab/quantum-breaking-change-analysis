import json, subprocess, re
LIB = "/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.2__r5/library"
OUT = "/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.2__r5/work/bc_final_list.json"
bcs = []
N = "releasenotes/notes/1.0/"
def T(fqn, member=None, uncertain=False):
    d = {"fqn": fqn, "member": member}
    if member is not None: d["uncertain"] = bool(uncertain)
    return d
def add(desc, ref, bc_type, typ, targets, adapt, flag=False, info="", filt=None):
    co = {"type": typ}
    if targets is not None: co["targets"] = targets
    if filt: co["argFilters"] = filt
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfoFlag": flag, "RequireInfo": info})
def mods(*names): return [T(n) for n in names]
def members(clss, names, unc=()):
    return [T(c, n, n in unc) for c in clss for n in names]

# 0 algorithms
add("qiskit.algorithms was deprecated in 0.25.x/0.44 and removed in Qiskit 1.0.0; the primitive-based algorithms live in the standalone qiskit-algorithms package (module qiskit_algorithms). The directory qiskit/algorithms exists at 0.25.0 and not at 1.0.2.",
    [N+"remove-qiskit-algorithms-a43541fe24b72208.yaml", "releasenotes/notes/0.25/deprecate-algorithms-7149dee2da586549.yaml", "commit 7ef954744 (#11086)"],
    None, "reference", mods("qiskit.algorithms"),
    "Before: from qiskit.algorithms import VQE  ->  After: pip install qiskit-algorithms; from qiskit_algorithms import VQE. Legacy QuantumInstance-based algorithms are not in qiskit_algorithms (see the QuantumInstance BC).")
# 1 opflow / QuantumInstance
add("qiskit.opflow, qiskit.utils.QuantumInstance and the modules qiskit.utils.backend_utils, mitigation, measurement_error_mitigation, run_circuits (and quantum_instance) were removed in 1.0.0 (deprecated in 0.44/0.24). Functionality is superseded by primitives.",
    [N+"remove-opflow-qi-utils-3debd943c65b17da.yaml", "commit 20839da71 (#11111)", "https://qisk.it/opflow_migration", "https://qisk.it/qi_migration"],
    None, "reference", mods("qiskit.opflow","qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits"),
    "Migrate to primitives (qiskit.primitives Sampler/Estimator) following the opflow and QuantumInstance migration guides.",
    True, "Release note only links external migration guides (qisk.it/opflow_migration, qisk.it/qi_migration) that were not fetched; no concrete Before->After from the library. Fix depends on how the client used opflow/QuantumInstance.")
# 2 algorithm utils
add("Algorithm utilities were removed in 1.0.0: qiskit.utils.arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation and algorithm_globals (qiskit.utils.algorithm_globals module and object).",
    [N+"remove-algorithm-utils-707648b69af439dc.yaml", "commits ba5a1a62f (#11252), 7f6d43794/7f809a9ff (#11324)"],
    None, "reference", mods("qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals"),
    "Before: from qiskit.utils import algorithm_globals  ->  After: from qiskit_algorithms.utils import algorithm_globals (validation utils are also in qiskit_algorithms.utils). No replacement is documented for arithmetic, circuit_utils, entangler_map, name_unnamed_args.",
    True, "Replacement is documented only for validation and algorithm_globals (qiskit_algorithms.utils); the other removed utils have no documented replacement.")
# 3 extensions
add("The qiskit.extensions module was removed in 1.0.0. Gates moved to qiskit.circuit.library: DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate. SingleQubitUnitary, Snapshot, ExtensionError were removed without a drop-in replacement (SingleQubitUnitary -> UnitaryGate). qiskit/extensions exists at 0.25.0, absent at 1.0.2; new classes verified in qiskit/circuit/library at 1.0.2.",
    [N+"remove-extensions-ce520ba419c93c58.yaml", "releasenotes/notes/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml", "commit 27761bdde (#11488)"],
    None, "reference", mods("qiskit.extensions"),
    "Before: from qiskit.extensions import UnitaryGate  ->  After: from qiskit.circuit.library import UnitaryGate (same for DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate). SingleQubitUnitary -> UnitaryGate. Snapshot: use Aer save instructions.")
# 4 circuit methods from extensions
add("QuantumCircuit methods that were attached by qiskit.extensions were removed in 1.0.0: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. They can be replaced by appending the corresponding gate/instruction.",
    [N+"remove-extensions-ce520ba419c93c58.yaml"],
    "method_removal", "reference",
    members(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.QuantumCircuit"],
            ["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"], unc={"squ","ucrx","ucry","ucrz","hamiltonian","isometry","snapshot"}),
    "Append the instruction instead, e.g. Before: qc.diagonal(diag, qubits) -> After: qc.append(DiagonalGate(diag), qubits) with DiagonalGate from qiskit.circuit.library (analogously HamiltonianGate, Isometry, UCGate, UCRXGate, UCRYGate, UCRZGate).",
    True, "The release note only says 'append the appropriate instruction'; the exact argument mapping per method (and for squ/snapshot, which have no replacement) was not derived from the removed method bodies.")
# 5 duplicate gate methods
add("Duplicate QuantumCircuit gate methods were removed in 1.0.0 (deprecated in 0.45): cnot, toffoli, fredkin, mct, i. Each is absent from quantumcircuit.py at 1.0.2 and present at 0.25.0.",
    [N+"remove-extensions-ce520ba419c93c58.yaml", "releasenotes/notes/0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml", "commit b5c4da338 (#11577)"],
    "method_removal", "reference",
    members(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.QuantumCircuit"], ["cnot","toffoli","fredkin","mct","i"], unc={"cnot","toffoli","fredkin","mct"}),
    "qc.cnot(a, b) -> qc.cx(a, b); qc.toffoli(a, b, c) -> qc.ccx(a, b, c); qc.fredkin(a, b, c) -> qc.cswap(a, b, c); qc.mct(controls, target) -> qc.mcx(controls, target); qc.i(q) -> qc.id(q).")
# 6 bind_parameters
add("QuantumCircuit.bind_parameters was removed in 1.0.0 (deprecated in 0.45).",
    [N+"remove-bind-parameters-13da38072c28a881.yaml", "commit 238f38a52 (#11434)"],
    "method_removal", "reference",
    members(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.QuantumCircuit"], ["bind_parameters"], unc={"bind_parameters"}),
    "Before: qc.bind_parameters(values) -> After: qc.assign_parameters(values) (drop-in with defaults; note assign_parameters has inplace=False default, same as bind_parameters).")
# 7 QuantumCircuit.qasm
add("QuantumCircuit.qasm() was removed in 1.0.0 (deprecated 0.46). Use qiskit.qasm2.dump / dumps.",
    [N+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "commit 2e640b2ba (#11308)"],
    "method_removal", "reference",
    members(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.QuantumCircuit"], ["qasm"]),
    "Before: s = qc.qasm() -> After: from qiskit import qasm2; s = qasm2.dumps(qc); and qc.qasm(filename=f) -> qasm2.dump(qc, f). For pygments formatting use the standalone openqasm-pygments package.")
# 8 Instruction.qasm, Register.qasm
add("Instruction.qasm (deprecated 0.45) and QuantumRegister.qasm / ClassicalRegister.qasm were removed in 1.0.0. No replacement exists for a single instruction/register; export a whole circuit with qiskit.qasm2.dump(s).",
    [N+"deprecate-circuit-qasm-e5bbad027388e3f2.yaml", N+"rollup-removals-ce8326ea90c0ad99.yaml", "commit c4a9f75cf (#11538)"],
    "method_removal", "reference",
    members(["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister"], ["qasm"]),
    "Before: inst.qasm() -> After: no per-instruction replacement; use qiskit.qasm2.dumps(circuit) for a complete QuantumCircuit.")
# 9 header/extension_lib
add("The QuantumCircuit class attributes header and extension_lib were removed in 1.0.0 (deprecated 0.45); they were internal details of the OpenQASM 2 exporter.",
    [N+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],
    "field_removal", "reference",
    members(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.QuantumCircuit"], ["header","extension_lib"]),
    "No alternative is provided; remove the usage.")
# 10 metadata None
add("Setting QuantumCircuit.metadata to None now raises TypeError (it previously warned and coerced to {}), following deprecation in 0.43/0.24.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml"],
    None, "write", members(["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.QuantumCircuit"], ["metadata"]),
    "Before: qc.metadata = None -> After: qc.metadata = {}.")
# 11 Bit.register/index
add("Bit.register and Bit.index were removed in 1.0.0 (deprecated in 0.17/0.25-era). Bits live only in the context of a circuit.",
    [N+"fixes_10744-83e5f33f5db74a22.yaml", "commit 9439c8fb1 (#10996)"],
    "field_removal", "reference",
    members(["qiskit.circuit.Bit","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.AncillaQubit"], ["register","index"], unc={"register","index"}),
    "Before: qubit.index, qubit.register -> After: loc = qc.find_bit(qubit); loc.index, loc.registers (list of (register, index_in_register)).")
# 12 name_format
add("Register.name_format was removed in 1.0.0 (deprecated 0.40); register names are no longer restricted (old pattern [a-z][a-zA-Z0-9_]*).",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml"],
    "field_removal", "reference",
    members(["qiskit.circuit.Register","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister","qiskit.circuit.register.Register"], ["name_format"]),
    "Remove the usage; if needed use re.compile(r'[a-z][a-zA-Z0-9_]*') directly.")
# 13 num_ancilla_qubits
add("IntegerComparator.num_ancilla_qubits (deprecated 0.23) and PolynomialPauliRotations.num_ancilla_qubits were removed. Replacements: IntegerComparator.num_ancillas, PolynomialPauliRotations.num_ancillas.",
    [N+"5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "releasenotes/notes/0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml", "commit 7f6d43794 (#11306)"],
    "field_removal", "reference",
    members(["qiskit.circuit.library.IntegerComparator","qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator","qiskit.circuit.library.PolynomialPauliRotations","qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations"], ["num_ancilla_qubits"]),
    "Before: comparator.num_ancilla_qubits -> After: comparator.num_ancillas (note text cites IntegerComparator.num_ancilla; PolynomialPauliRotations.num_ancillas for the other class).")
# 14 qiskit.circuit lazy names
add("Importing Int1, Int2, BooleanExpression, classical_function from qiskit.circuit no longer works in 1.0.0; qiskit.circuit's lazy __getattr__ was removed. Import from qiskit.circuit.classicalfunction (requires tweedledum). The release note names BooleanFunction, but source at 0.25.0 lists BooleanExpression (not BooleanFunction) in qiskit/circuit/__init__.py _DEPRECATED_NAMES, so BooleanExpression is the target.",
    [N+"remove-cfun-toplevel-5d0d58bed83d57ed.yaml", "commit 654a53051 (#11486)"],
    "alias_removal", "reference",
    mods("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.BooleanExpression","qiskit.circuit.classical_function"),
    "Before: from qiskit.circuit import classical_function, Int1 -> After: from qiskit.circuit.classicalfunction import classical_function; from qiskit.circuit.classicalfunction.types import Int1.")
# 15 singleton gates
gates = ["DCXGate","ECRGate","HGate","IGate","iSwapGate","SGate","SdgGate","SwapGate","SXGate","SXdgGate","TGate","TdgGate","XGate","RCCXGate","RC3XGate","YGate","ZGate","CHGate","CSGate","CSdgGate","CSwapGate","CSXGate","CXGate","CCXGate","C3SXGate","C3XGate","C4XGate","CYGate","CZGate"]
tg = [T("qiskit.circuit.library."+g, m) for g in gates for m in ("label","duration","unit")]
add("The listed standard gates became immutable singletons in 0.45 (SingletonGate/SingletonControlledGate): setting label, duration, unit (and ctrl_state) on an instance after construction raises; condition can only be set via c_if. Pass label/duration/unit to the constructor (returns a mutable instance) or call to_mutable() first. Also type(XGate()) is XGate may no longer hold; use isinstance or Instruction.base_class.",
    ["releasenotes/notes/0.45/singletons-83782de8bd062cbc.yaml"],
    None, "write", tg,
    "Before: g = XGate(); g.label = 'x' -> After: g = XGate(label='x') or g = XGate().to_mutable(); g.label = 'x'. For condition: g.c_if(creg, val).")
# 16 Measure / Reset
add("Measure and Reset became singleton/immutable instructions in 1.0.0: setting label, duration, unit, condition directly raises unless the instance is mutable (constructed with those kwargs or obtained via to_mutable()).",
    [N+"singletonize-instructions-78723f68cd0ac03f.yaml"],
    None, "write",
    members(["qiskit.circuit.Measure","qiskit.circuit.measure.Measure","qiskit.circuit.Reset","qiskit.circuit.reset.Reset"], ["label","duration","unit"]),
    "Before: m = Measure(); m.label = 'm' -> After: m = Measure(label='m') or m = Measure().to_mutable(); m.label = 'm'.")
# 17 execute
add("qiskit.execute (qiskit.execute_function.execute) was removed in 1.0.0; the module qiskit/execute_function.py is absent at 1.0.2.",
    [N+"remove-execute-699e9aca1662c174.yaml", "commit 1a027ac3a (#11565)"],
    "method_removal", "reference", mods("qiskit.execute","qiskit.execute_function"),
    "Before: job = execute(circuit, backend) -> After: from qiskit import transpile; job = backend.run(transpile(circuit, backend)). Or: from qiskit.primitives import BackendSampler; BackendSampler(backend).run(circuit).")
# 18 BasicAer
add("qiskit.BasicAer and the qiskit.providers.basicaer module were removed in 1.0.0 (deprecated 0.46); replaced by qiskit.providers.basic_provider (BasicProvider, BasicSimulator) and quantum_info.",
    [N+"refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", "qiskit/providers/basic_provider exists only at 1.0.2"],
    None, "reference", mods("qiskit.BasicAer","qiskit.providers.basicaer"),
    "Before: from qiskit import BasicAer; b = BasicAer.get_backend('qasm_simulator') -> After: from qiskit.providers.basic_provider import BasicProvider; b = BasicProvider().get_backend('basic_simulator') (or BasicSimulator()). statevector_simulator -> qiskit.quantum_info.Statevector(qc); unitary_simulator -> qiskit.quantum_info.Operator(qc).data. Class map: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.")
# 19 Aer
add("qiskit.Aer and imports from qiskit.providers.aer were removed in 1.0.0 (deprecated 0.46) together with the namespace hooks.",
    [N+"remove-aer-hooks-1144714bbbdd0fe8.yaml", "commit bfc6b0dee (#11442)"],
    None, "reference", mods("qiskit.Aer","qiskit.providers.aer"),
    "Before: from qiskit import Aer / from qiskit.providers.aer import AerSimulator -> After: from qiskit_aer import Aer / from qiskit_aer import AerSimulator (pip install qiskit-aer).")
# 20 IBMQ
add("The qiskit.IBMQ alias object (and qiskit.providers.ibmq redirect) was removed in 1.0.0 (deprecated 0.40).",
    [N+"remove-ibmq-4bb57a04991da9af.yaml", "commit 6bcb17b2f (#11513)"],
    None, "reference", mods("qiskit.IBMQ","qiskit.providers.ibmq"),
    "Migrate to the qiskit-ibm-provider package (per the note's migration guide link).",
    True, "Note only links an external migration notebook (qiskit-ibm-provider docs); no concrete Before->After in the library sources.")
# 21 __qiskit_version__
add("qiskit.__qiskit_version__ (and QiskitVersion) was removed in 1.0.0 (deprecated 0.44).",
    [N+"__qiskit_version__11305-bcf134513641462b.yaml", "commit b2a1f7544 (#11305)"],
    "field_removal", "reference", mods("qiskit.__qiskit_version__","qiskit.QiskitVersion"),
    "Before: qiskit.__qiskit_version__ -> After: qiskit.__version__ (string); other packages expose their own __version__.")
# 22 tools
add("The qiskit.tools module was removed in 1.0.0 (deprecated 0.46): tools.jupyter, tools.monitor, tools.events/progressbar, tools.visualization. Only tools.parallel_map moved to qiskit.utils.parallel_map; tools.visualization maps to qiskit.visualization.",
    [N+"remove-tools-2d13fc5ec1f45336.yaml", N+"remove-ibmq-4bb57a04991da9af.yaml", "commit 109d6771f (#11515)"],
    None, "reference", mods("qiskit.tools"),
    "Before: from qiskit.tools import parallel_map -> After: from qiskit.utils import parallel_map. from qiskit.tools.visualization import plot_histogram -> from qiskit.visualization import plot_histogram. jupyter, monitor, events/progressbar: no replacement in Qiskit (tqdm suggested for progress bars; qiskit_ibm_provider.jupyter for similar widgets).")
# 23 qiskit.test
add("The qiskit.test module (including qiskit.test.mock redirect) is no longer public/was removed in 1.0.0; no replacement is provided.",
    [N+"remove-qiskit-test-8f3f43ed2a185f2f.yaml", N+"remove-ibmq-4bb57a04991da9af.yaml", "commits e0b435ec1, 75c30e2d2"],
    None, "reference", mods("qiskit.test"),
    "Before: from qiskit.test.mock import FakeVigo -> After: use qiskit_ibm_runtime.fake_provider / GenericBackendV2; test helpers (QiskitTestCase) must be copied into your own test harness.")
# 24 qiskit.qasm / ast_to_dag
add("The legacy OpenQASM 2 parser package qiskit.qasm (Qasm, qasm nodes, pygments lexer) was removed in 1.0.0 (deprecated 0.46) and qiskit.converters.ast_to_dag was removed. qiskit/qasm retains only data files at 1.0.2.",
    [N+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "commit 2e640b2ba (#11308)"],
    None, "reference", mods("qiskit.qasm","qiskit.converters.ast_to_dag"),
    "Before: ast = qiskit.qasm.Qasm(filename='f.qasm').parse(); dag = ast_to_dag(ast) -> After: from qiskit.converters import circuit_to_dag; dag = circuit_to_dag(QuantumCircuit.from_qasm_file('f.qasm')) (or qiskit.qasm2.load/loads).")
# 25 fake provider removals
def fake_names():
    def names(tag):
        s = subprocess.check_output(["git","-C",LIB,"show",tag+":qiskit/providers/fake_provider/__init__.py"],text=True)
        return set(re.findall(r"\b(Fake[A-Za-z0-9_]+|ConfigurableFakeBackend)\b", s))
    return sorted(names("0.25.0") - names("1.0.2"))
fn = fake_names()
ft = [T("qiskit.providers.fake_provider."+n) for n in fn]
ft += mods("qiskit.providers.fake_provider.backends","qiskit.providers.fake_provider.fake_provider","qiskit.providers.fake_provider.fake_backend_v2","qiskit.providers.fake_provider.utils.configurable_backend")
add("In 1.0.0 the provider-specific fake backends (all Fake<Device> and Fake<Device>V2 classes), FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2 and its test variants (FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps), FakeQasmSimulator, FakeJob, FakeQobj and ConfigurableFakeBackend were removed from qiskit.providers.fake_provider; they moved to qiskit-ibm-runtime. Kept: FakeBackend, FakeQasmBackend, FakePulseBackend, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, FakeOpenPulse2Q/3Q, plus the new GenericBackendV2. The target list is the set of Fake*/Configurable* names exported by fake_provider/__init__.py at 0.25.0 and not at 1.0.2.",
    [N+"remove-fake-provider-and-backends-2fcf5256c772935f.yaml", N+"remove-configfake-c009f3d28b4fa12b.yaml", "commits 84f0d9bf7 (#11376), 0139103ff (#11568)"],
    None, "reference", ft,
    "Before: from qiskit.providers.fake_provider import FakeSherbrooke, FakeProvider -> After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke, FakeProvider. FakeBackend5QV2() -> from qiskit.providers.fake_provider import GenericBackendV2; GenericBackendV2(num_qubits=5) (generic properties, results differ).")
# 26-27 convert_to_target defaults
for nm, pos in (("add_delay",4),("filter_faulty",5)):
    add(f"The default of convert_to_target(..., {nm}=...) changed from False to True in 1.0.0, so the converted Target now %s by default (verified in qiskit/providers/backend_compat.py at both tags)." % ("includes delay instructions" if nm=="add_delay" else "drops faulty qubits/instructions"),
        [N+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],
        "default_value_change", "call",
        mods("qiskit.providers.convert_to_target","qiskit.providers.backend_compat.convert_to_target"),
        f"To keep the old behaviour pass {nm}=False explicitly.", filt={"omits":[{"name":nm,"position":pos}]})
# 28 approximation_degree
add("generate_preset_pass_manager's approximation_degree default changed from None (implicit approximation) to 1.0 (exact) in 1.0.0, matching transpile (verified in preset_passmanagers/__init__.py at both tags).",
    [N+"preset-pass-manager-approximation-degree-503198b1974adf79.yaml"],
    "default_value_change", "call",
    mods("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"[:0] or "qiskit.transpiler.generate_preset_pass_manager"),
    "To keep the previous behaviour pass approximation_degree=None explicitly.", filt={"omits":[{"name":"approximation_degree","position":14}]})
# 29 PassManager append kwargs
add("PassManager.append / PassManager.replace no longer accept the flow-controller keyword arguments (condition, do_while) nor max_iteration; controllers must be built explicitly with ConditionalController / DoWhileController from qiskit.passmanager. Verified: 0.25.0 passmanager.py defines append(passes, max_iteration=None, **flow_controller_conditions), removed at 1.0.2.",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1 (#11448)"],
    "optional_param_removal", "call",
    members(["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager"], ["append","replace"]),
    "Before: pm.append(my_pass, condition=cond, do_while=dw) -> After: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)). max_iteration: set on PassManager(max_iteration=...) constructor.")
# 30 passes method
add("PassManager.passes() and StagedPassManager.passes() (list-of-dicts view) were removed in 1.0.0.",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml"],
    "method_removal", "reference",
    members(["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"], ["passes"]),
    "Before: pm.passes() -> After: pm.to_flow_controller().tasks (tuple of base task instances).")
# 31 runningpassmanager / fenced / controllers
add("Legacy pass-manager classes were removed in 1.0.0: qiskit.transpiler.runningpassmanager (RunningPassManager, FlowController and the controllers defined there), qiskit.transpiler.fencedobjs (FencedObject, FencedPropertySet, FencedDAGCircuit), and the methods append of ConditionalController/DoWhileController/FlowControllerLinear. Controllers now live in qiskit.passmanager and take their tasks in the constructor.",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml", "releasenotes/notes/0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"],
    None, "reference",
    mods("qiskit.transpiler.runningpassmanager","qiskit.transpiler.fencedobjs"),
    "Before: from qiskit.transpiler.runningpassmanager import ConditionalController -> After: from qiskit.passmanager import ConditionalController, DoWhileController; pass all tasks to the constructor instead of calling .append(). RunningPassManager/FencedObject have no public replacement.",
    True, "At 1.0.2 qiskit.passmanager.flow_controllers.FlowController and the old runningpassmanager module are gone; no explicit replacement is documented for RunningPassManager, Fenced* classes or FlowController.controller_factory.")
# 32 vf2 call limit
add("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit was removed in 1.0.0 (deprecated 0.25); replaced by get_vf2_limits.",
    [N+"deprecation-passmanager-0.25-95eb9b45b517370a.yaml", "commit f06b9a477 (#11540)"],
    "method_removal", "reference", mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
    "Use get_vf2_limits from qiskit.transpiler.preset_passmanagers.common.",
    True, "get_vf2_limits exists at 0.25.0 and 1.0.2 but its signature differs from get_vf2_call_limit and the argument mapping was not derived.")
# 33 Unroller
add("The Unroller transpiler pass was removed in 1.0.0 (deprecated 0.45), as was the 'unroller' translation plugin entry point.",
    [N+"remove-deprecated-unroller-4693330708c681e0.yaml", "commits cfb13c98b (#11581), 47dc6f289 (#11684)"],
    "class_removal", "reference",
    mods("qiskit.transpiler.passes.Unroller","qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller"),
    "Before: PassManager([Unroller(basis_gates)]) -> After: from qiskit.transpiler.passes import UnrollCustomDefinitions, BasisTranslator; from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib; PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]).")
add("translation_method='unroller' is no longer a registered plugin in 1.0.0 (entry point removed with Unroller). Only calls passing translation_method are affected.",
    [N+"remove-deprecated-unroller-4693330708c681e0.yaml", "releasenotes/notes/0.45/deprecate-unroller-2081d35d6d83e7e9.yaml"],
    None, "call",
    mods("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
    "Before: transpile(qc, translation_method='unroller') -> After: use the default translation_method='translator' (BasisTranslator).",
    filt={"keywords":["translation_method"]})
# 35 cx direction
add("The CXDirection and CheckCXDirection transpiler passes were removed (deprecated 0.37).",
    ["releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "commit d86e708f1 (#10754)"],
    "class_removal", "reference",
    mods("qiskit.transpiler.passes.CXDirection","qiskit.transpiler.passes.CheckCXDirection","qiskit.transpiler.passes.utils.cx_direction","qiskit.transpiler.passes.utils.check_cx_direction","qiskit.transpiler.passes.utils.CXDirection","qiskit.transpiler.passes.utils.CheckCXDirection"),
    "CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection (same arguments: coupling_map / target).")
# 36 noise passes
add("NoiseAdaptiveLayout (and layout_method 'noise_adaptive') and CrosstalkAdaptiveSchedule were removed in 1.0.0 (deprecated 0.46).",
    [N+"remove-old-noise-passes-7e157023a04f5f16.yaml", "commit ea4f6be0e (#11400)"],
    "class_removal", "reference",
    mods("qiskit.transpiler.passes.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule"),
    "NoiseAdaptiveLayout -> VF2Layout / VF2PostLayout (layout_method='noise_adaptive' no longer valid). CrosstalkAdaptiveSchedule has no replacement (use Qiskit 0.46.x copy).",
    True, "NoiseAdaptiveLayout->VF2Layout is a conceptual supersession, not a drop-in with the same arguments; no concrete mapping documented.")
# 37 BIPMapping
add("BIPMapping (qiskit.transpiler.passes.BIPMapping) was removed (deprecated 0.43) and moved to the external plugin package qiskit-bip-mapper; the 'bip-mapper' extra was removed.",
    ["releasenotes/notes/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"],
    "class_removal", "reference",
    mods("qiskit.transpiler.passes.BIPMapping","qiskit.transpiler.passes.routing.BIPMapping","qiskit.transpiler.passes.routing.bip_mapping"),
    "pip install qiskit-bip-mapper and use routing_method='bip' via transpile.",
    True, "Note says the pass moved to qiskit-bip-mapper plugin; the plugin routing_method name was not verified from library sources.")
# 38 LinearFunctionsSynthesis
add("LinearFunctionsSynthesis transpiler pass was removed in 1.0.0 (deprecated 0.40); it was a thin wrapper around HighLevelSynthesis.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml"],
    "class_removal", "reference",
    mods("qiskit.transpiler.passes.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis"),
    "Before: LinearFunctionsSynthesis() -> After: HighLevelSynthesis() (from qiskit.transpiler.passes).")
# 39 scheduling paths
add("Import paths qiskit.transpiler.passes.scheduling.calibration_creators and qiskit.transpiler.passes.scheduling.rzx_templates were removed in 1.0.0.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml"],
    "alias_removal", "reference",
    mods("qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"),
    "Before: from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder -> After: from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, rzx_templates.")
# 40 RZXCalibrationBuilder
add("The qubit_channel_mapping argument of RZXCalibrationBuilder was removed (deprecated 0.39).",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml", "commit eef868d38 (#10872)"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilder","__init__")],
    "Drop the qubit_channel_mapping argument; no replacement is documented.",
    True, "No replacement documented; the argument's position in the old signature was not used for a filter.")
# 41 quantum_info.synthesis
add("qiskit.quantum_info.synthesis and qiskit.transpiler.synthesis were removed in 1.0.0 (deprecated 0.46). OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose moved to qiskit.synthesis (the top-level qiskit.quantum_info exports of these names are gone as well); decompose_clifford, decompose_cnotdihedral, cnot_rxx_decompose were removed; aqc moved to qiskit.synthesis.unitary.aqc; graysynth -> synth_cnot_phase_aam; cnot_synth -> synth_cnot_count_full_pmh. Also the 'target' keyword alias when calling a TwoQubitBasisDecomposer instance was removed (use the first positional argument or 'unitary').",
    [N+"remove_qinfo_synthesis-1917c7ccfcc62180.yaml", N+"remove-transpiler-synthesis-3efbd076905ed141.yaml", N+"deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", N+"rollup-removals-ce8326ea90c0ad99.yaml", "commits 53581108f (#11592), 1c20b8420 (#11570)"],
    None, "reference",
    mods("qiskit.quantum_info.synthesis","qiskit.transpiler.synthesis","qiskit.quantum_info.OneQubitEulerDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer","qiskit.quantum_info.XXDecomposer","qiskit.quantum_info.two_qubit_cnot_decompose","qiskit.quantum_info.decompose_clifford"),
    "from qiskit.quantum_info import OneQubitEulerDecomposer -> from qiskit.synthesis import OneQubitEulerDecomposer (same for TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full; transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc; graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh. decomposer(target=u) -> decomposer(u).")
# 42 PauliTable
add("PauliTable, StabilizerTable, random_pauli_table and random_stabilizer_table were removed (deprecated 0.24/0.22).",
    ["releasenotes/notes/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", "releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", "commit 62467839e (#10815)"],
    "class_removal", "reference",
    mods("qiskit.quantum_info.PauliTable","qiskit.quantum_info.StabilizerTable","qiskit.quantum_info.random_pauli_table","qiskit.quantum_info.random_stabilizer_table","qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table","qiskit.quantum_info.operators.symplectic.PauliTable","qiskit.quantum_info.operators.symplectic.StabilizerTable","qiskit.quantum_info.operators.symplectic.random.random_pauli_table","qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table"),
    "PauliTable/StabilizerTable -> PauliList; random_pauli_table -> random_pauli_list; random_stabilizer_table -> random_pauli_list (from qiskit.quantum_info).")
# 43 Pauli ctor
add("Pauli(z, x[, phase]) with separate arrays, and the x=, z=, label= arguments of Pauli.__init__ were removed (deprecated 0.17); the qiskit.quantum_info.operators.pauli module path was removed. Source: 0.25.0 Pauli.__init__(data, x=None, *, z=None, label=None) vs 1.0.2 Pauli.__init__(data).",
    [N.replace("1.0","0.45")+"remove_8070-09b64e3a2aca1c2d.yaml", "commit d36500940 (#10717)"],
    "optional_param_removal", "call",
    [T("qiskit.quantum_info.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.pauli.Pauli","__init__")]
    ,"Before: Pauli(z_array, x_array) -> After: Pauli((z_array, x_array)) (optionally (z, x, phase)); Pauli(label='XYZ') -> Pauli('XYZ'). Import from qiskit.quantum_info, not qiskit.quantum_info.operators.pauli.")
add("The module path qiskit.quantum_info.operators.pauli was removed (deprecated 0.21); import from qiskit.quantum_info.",
    ["releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml"],
    "alias_removal", "reference", mods("qiskit.quantum_info.operators.pauli"),
    "Before: from qiskit.quantum_info.operators.pauli import Pauli -> After: from qiskit.quantum_info import Pauli.")
# 45 pauli_basis
add("The pauli_list argument of qiskit.quantum_info.pauli_basis was removed (deprecated 0.39; it had no effect).",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],
    "optional_param_removal", "call",
    mods("qiskit.quantum_info.pauli_basis","qiskit.quantum_info.operators.symplectic.pauli_basis","qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis"),
    "Drop the pauli_list argument.")
# 46 Clifford indexing -- not locatable? use Clifford ref? skip
# 46 process_fidelity coercion
add("process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to their expected types (Operator/QuantumChannel/DensityMatrix); deprecated since 0.25.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml"],
    None, "call",
    mods("qiskit.quantum_info.process_fidelity","qiskit.quantum_info.average_gate_fidelity","qiskit.quantum_info.gate_error","qiskit.quantum_info.diamond_norm"),
    "Pass inputs already converted, e.g. process_fidelity(Operator(circ), target) instead of passing a circuit/array directly.",
    True, "Which inputs previously worked by coercion is not enumerated in the note; exact conversions depend on the client's argument types.")
# 47 ParametricPulse
add("qiskit.pulse.library.ParametricPulse (module parametric_pulses.py) was removed in 1.0.0 (deprecated 0.39); use SymbolicPulse.",
    [N+"remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", "commit ac7aca32f (#11024)"],
    "class_removal", "reference",
    mods("qiskit.pulse.library.ParametricPulse","qiskit.pulse.ParametricPulse","qiskit.pulse.library.parametric_pulses"),
    "Subclass qiskit.pulse.library.SymbolicPulse instead of ParametricPulse (see SymbolicPulse docs).",
    True, "Note defers to SymbolicPulse documentation; no concrete Before->After for custom ParametricPulse subclasses.")
# 48 discrete pulse library
dn = ["constant","zero","square","sawtooth","triangle","cos","sin","gaussian","gaussian_deriv","sech","sech_deriv","gaussian_square","drag"]
add("The discrete pulse library (qiskit.pulse.library.discrete and the sampled functions constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag exported from qiskit.pulse.library) was removed in 1.0.0 (deprecated 0.46).",
    [N+"remove-discrete-pulse-library-d7aa098a528161df.yaml", "commit f453b11cb (#11277)"],
    "alias_removal", "reference",
    mods("qiskit.pulse.library.discrete")+[T("qiskit.pulse.library."+n) for n in dn],
    "Use the SymbolicPulse counterpart, e.g. Gaussian(duration, amp, sigma) instead of gaussian(duration, amp, sigma); the SymbolicPulse classes (Constant, Square, Sawtooth, Triangle, Cos, Sin, Gaussian, GaussianDeriv, Sech, SechDeriv, GaussianSquare, Drag) are exported from qiskit.pulse.library.",
    True, "Per-function argument mapping (and the fact that discrete functions returned Waveform while the new classes return SymbolicPulse) is deferred by the note to the 0.46 release notes, not available here.")
# 49 complex amp
add("Initializing ScalableSymbolicPulse, Gaussian, GaussianSquare, Drag or Constant with a complex amp was deprecated in 0.25 and removed in 1.0.0; use float amp and angle (amp * exp(1j*angle)).",
    ["releasenotes/notes/0.25/deprecate-complex-amp-41381bd9722bc878.yaml", "commit 970f1f58f (#11403)"],
    None, "call",
    [T("qiskit.pulse.library."+c,"__init__") for c in ("ScalableSymbolicPulse","Gaussian","GaussianSquare","Drag","Constant")]+[T("qiskit.pulse.library.symbolic_pulses."+c,"__init__") for c in ("ScalableSymbolicPulse","Gaussian","GaussianSquare","Drag","Constant")],
    "Before: Gaussian(160, 0.1+0.1j, 40) -> After: Gaussian(160, abs(c), 40, angle=np.angle(c)) with c = 0.1+0.1j.")
# 50 Call
add("qiskit.pulse.instructions.Call (deprecated 0.25) was removed in 1.0.0. No alternative instruction; use pulse.call inside a pulse builder context.",
    [N+"deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", "releasenotes/notes/0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml", "commit 0a860fd96 (#11537)"],
    "class_removal", "reference",
    mods("qiskit.pulse.instructions.Call","qiskit.pulse.Call","qiskit.pulse.instructions.call"),
    "Before: Call(subroutine) -> After: with pulse.build() as s: pulse.call(subroutine) (builder function).")
# 51 builder
pulse_old = set(re.findall(r"\b\w+\b", subprocess.check_output(["git","-C",LIB,"show","0.25.0:qiskit/pulse/__init__.py"],text=True)))
bn = ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]
add("Legacy pulse-builder circuit/gate injection was removed in 1.0.0 (deprecated 0.46): pulse.builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings (also exported from qiskit.pulse), and the default_transpiler_settings / default_circuit_scheduler_settings arguments of pulse.build, and calling a QuantumCircuit/Gate in pulse.call.",
    [N+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "commit ace6ba6f6 (#11191)"],
    None, "reference",
    [T("qiskit.pulse.builder."+n) for n in bn]+[T("qiskit.pulse."+n) for n in bn if n in pulse_old],
    "Build full schedules instead: sched = schedule(transpile(qc, backend), backend); with pulse.build(backend) as s: pulse.call(sched). Or fetch from backend.defaults().instruction_schedule_map.get('x', (0,)) (V1) / backend.target['x'][(0,)].calibration (V2).")
add("The default_transpiler_settings and default_circuit_scheduler_settings arguments of pulse.build were removed in 1.0.0.",
    [N+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
    "optional_param_removal", "call",
    mods("qiskit.pulse.build","qiskit.pulse.builder.build"),
    "Drop the two arguments.")
# ScheduleBlock
add("ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0.0.",
    [N+"remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "commit 58188defd (#11692)", "issue #11654"],
    "method_removal", "reference",
    members(["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"], ["scoped_parameters","search_parameters"]),
    "Use ScheduleBlock.parameters and iterate ScheduleBlock.references, comparing to each subreference's .parameters.")
# converters
cm = ["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot"]
qm = ["convert_acquire","convert_set_phase","convert_shift_phase","convert_set_frequency","convert_shift_frequency","convert_delay","bind_pulse","convert_parametric","convert_snapshot"]
add("Public per-instruction methods of InstructionToQobjConverter and QobjToInstructionConverter were removed in 1.0.0 (replaced by protected methods dispatched via __call__).",
    [N+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "commit 506098965 (#11410)"],
    "method_removal", "reference",
    [T(c,m) for c in ("qiskit.qobj.converters.InstructionToQobjConverter","qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter") for m in cm]
    +[T(c,m) for c in ("qiskit.qobj.converters.QobjToInstructionConverter","qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter") for m in qm],
    "Call the converter instance as a function: converter(shift, instruction) / converter(qobj_instruction) instead of converter.convert_xxx(...).")
add("to_dict methods of pulse.transforms.AlignmentKind, AlignEquispaced and AlignFunc were removed (deprecated 0.37).",
    ["releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
    "method_removal", "reference",
    members(["qiskit.pulse.transforms.AlignmentKind","qiskit.pulse.transforms.AlignEquispaced","qiskit.pulse.transforms.AlignFunc"], ["to_dict"]),
    "No replacement is documented.", True, "Release note gives no replacement for to_dict.")
# scheduler utils
add("qiskit.scheduler.utils was removed (functions moved to qiskit.pulse.macros / qiskit.pulse.utils; deprecated 0.15/0.20).",
    ["releasenotes/notes/0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml", "commit 023569b7c (#10779)"],
    None, "reference", mods("qiskit.scheduler.utils"),
    "format_meas_map -> qiskit.pulse.utils.format_meas_map; measure -> qiskit.pulse.macros.measure; measure_all -> qiskit.pulse.macros.measure_all.")
# plot_state rho
fs = ["plot_state_hinton","plot_bloch_multivector","plot_state_city","plot_state_paulivec","plot_state_qsphere"]
add("The rho keyword (deprecated 0.15, replaced by state) of plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec and plot_state_qsphere was removed. At 0.25.0 rho is keyword-only (*, rho=None), so the keyword filter is exact.",
    ["releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml", "commit 023569b7c (#10779)"],
    "optional_param_removal", "call",
    [T("qiskit.visualization."+f) for f in fs]+[T("qiskit.visualization.state_visualization."+f) for f in fs],
    "Before: plot_state_city(rho=dm) -> After: plot_state_city(state=dm) (or positionally).", filt={"keywords":["rho"]})
add("state_visualization.num_to_latex_ket and numbers_to_latex_terms were removed.",
    [N+"fix_11143-d32a262538873a9d.yaml", "commit 98e1cc6af (#11159)"],
    "method_removal", "reference",
    mods("qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
    "Use sympy's nsimplify and latex functions for similar functionality.")
add("The module qiskit.visualization.qcstyle was removed (deprecated 0.39); use qiskit.visualization.circuit.qcstyle.",
    [N+"iqp-default-1.0-d9335e866ac8fdbc.yaml"],
    "alias_removal", "reference", mods("qiskit.visualization.qcstyle"),
    "Before: from qiskit.visualization.qcstyle import DefaultStyle -> After: from qiskit.visualization.circuit.qcstyle import DefaultStyle.")
add("qiskit.visualization.pulse (SchedStyle, PulseStyle, matplotlib.EventsOutputChannels/WaveformDrawer/ScheduleDrawer, interpolation.interp1d/step_wise) was removed (deprecated 0.40).",
    [N+"remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "commit 8c7af8d6c (#11213)"],
    None, "reference", mods("qiskit.visualization.pulse"),
    "Use qiskit.visualization.pulse_drawer.")
add("The default matplotlib circuit drawer style changed from 'clifford' to 'iqp' in 1.0.0 (0.45 emitted a FutureWarning). Calls that rely on the default style render differently.",
    [N+"iqp-default-1.0-d9335e866ac8fdbc.yaml", "releasenotes/notes/0.45/change-mpl-default-55c19d84713f276c.yaml"],
    "default_value_change", "call",
    [T("qiskit.circuit.QuantumCircuit","draw"),T("qiskit.circuit.quantumcircuit.QuantumCircuit","draw"),T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "To keep the old look pass style='clifford' (e.g. qc.draw('mpl', style='clifford')).",
    False, "", None)
add("Passing a QuasiDistribution, ProbDistribution or distribution dict to plot_histogram's data argument was removed (deprecated 0.39); use plot_distribution.",
    [N+"remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml", "commit fefa722ae (#10989)"],
    None, "call", mods("qiskit.visualization.plot_histogram"),
    "Before: plot_histogram(quasi_dist) -> After: plot_distribution(quasi_dist) (plot_histogram still accepts Counts-style dicts).")
add("qiskit.circuit.qpy_serialization was removed (deprecated 0.40); use qiskit.qpy.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml"],
    "alias_removal", "reference", mods("qiskit.circuit.qpy_serialization"),
    "Before: from qiskit.circuit.qpy_serialization import dump, load -> After: from qiskit.qpy import dump, load.")
add("The circuits keyword of qpy.dump was removed (deprecated 0.21); use programs. In 0.25.0 the argument was handled by @deprecate_arg('circuits', new_alias='programs').",
    ["releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
    "optional_param_removal", "call",
    mods("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
    "Before: dump(circuits=qc, file_obj=f) -> After: dump(programs=qc, file_obj=f) (or positionally).", filt={"keywords":["circuits"]})
add("The default QPY format version emitted by qpy.dump rose from 8 (0.25) to 11 (1.0): files written by 1.0 cannot be read by older Qiskit unless version= is lowered.",
    [N+"fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", "releasenotes/notes/0.25/qpy-layout-927ab34f2b47f4aa.yaml"],
    None, "call", mods("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
    "If consumers on older Qiskit read the files, pass version=<older QPY version> (add-qpy-version-flag note).",
    True, "The 'version' argument of qpy.dump (add-qpy-version-flag-6bb1756e671fde55.yaml) was not read in detail.")
add("InstructionDurations.get no longer accepts Qubit objects for qubits (only int indices) (deprecated 0.33).",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],
    None, "call", [T("qiskit.transpiler.InstructionDurations","get"),T("qiskit.transpiler.instruction_durations.InstructionDurations","get")],
    "Before: durations.get('x', qc.qubits[0]) -> After: durations.get('x', qc.find_bit(qc.qubits[0]).index) (or an int).")
add("PulseBackendConfiguration.control lost its channel argument (deprecated 0.33); use qubits.",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],
    "optional_param_removal", "call",
    [T("qiskit.providers.models.PulseBackendConfiguration","control"),T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration","control")],
    "Before: cfg.control(channel=c) -> After: cfg.control(qubits=(q0, q1)).", filt={"keywords":["channel"]})
add("CouplingMap.subgraph was removed (deprecated 0.20). The note says reduce can be used instead; reduce(mapping, check_if_connected=True) has a different signature.",
    ["releasenotes/notes/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],
    "method_removal", "reference",
    [T("qiskit.transpiler.CouplingMap","subgraph",True),T("qiskit.transpiler.coupling.CouplingMap","subgraph",True)],
    "Use CouplingMap.reduce(mapping) where mapping maps old physical qubits to new indices.",
    True, "subgraph(nodelist) and reduce(mapping) take different arguments and the note gives no concrete example.")
add("SuzukiTrotter now raises ValueError for an odd order instead of a deprecation warning.",
    ["releasenotes/notes/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],
    None, "call",
    [T("qiskit.synthesis.SuzukiTrotter","__init__"),T("qiskit.synthesis.evolution.SuzukiTrotter","__init__"),T("qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter","__init__")],
    "Use an even order (2, 4, ...).")
add("Constructor arguments qregs, cregs, layout and global_phase of QCircuitImage were removed (deprecated 0.20).",
    ["releasenotes/notes/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],
    "optional_param_removal", "call",
    [T("qiskit.visualization.circuit.latex.QCircuitImage","__init__")],
    "Drop the removed arguments; no replacement is documented.", True, "Note gives no replacement; the new constructor signature was not mapped.")
add("qiskit.qobj.Qobj was removed (deprecated 0.19); use QasmQobj or PulseQobj.",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],
    "class_removal", "reference", mods("qiskit.qobj.Qobj"),
    "Before: Qobj(...) -> After: QasmQobj(...) or PulseQobj(...) from qiskit.qobj.")
add("DAGCircuit.apply_operation_back/front no longer accept None for qargs or cargs (deprecated 0.45); pass ().",
    [N+"remove-dag-none-be220777dc246803.yaml"],
    None, "call", members(["qiskit.dagcircuit.DAGCircuit"], ["apply_operation_back","apply_operation_front"]),
    "Before: dag.apply_operation_back(op, None, None) -> After: dag.apply_operation_back(op, (), ()).")
add("Estimator.run no longer accepts a PauliList as an observable (removed in 1.0.0).",
    [N+"dep-estimator-paulilist-ef2bb2865b66f012.yaml", "commit de7a0b1e9 (#11521)"],
    None, "call", members(["qiskit.primitives.Estimator","qiskit.primitives.BackendEstimator"], ["run"]),
    "Before: est.run(circ, pauli_list) -> After: est.run(circ, SparsePauliOp(pauli_list)).")
add("Primitive base-class internals were removed in 1.0.0 (deprecated 0.46): BaseEstimator/BaseSampler properties circuits, observables, parameters, the _validate_* helper methods and the init-attribute __getattr__ fallback; BasePrimitiveResult (qiskit.primitives.base.base_result); PrimitiveJob.submit. Subclasses must initialise these attributes themselves. PrimitiveJob now inherits BasePrimitiveJob instead of JobV1 (isinstance(job, JobV1) is False).",
    ["commit 6141d74b3 (#11576)", "commit 05d958bbe (#11052)", N+"update-primitive-job-f5c9b31f68c3ec3d.yaml"],
    "base_class_removal", "subclass",
    mods("qiskit.primitives.BaseEstimator","qiskit.primitives.BaseSampler","qiskit.primitives.base.BaseEstimator","qiskit.primitives.base.BaseSampler"),
    "In subclasses, store circuits/observables/parameters yourself in __init__ and import validation helpers from qiskit.primitives.base.validation (private); use PrimitiveJob via BasePrimitiveJob.",
    True, "No 1.0 release note documents the base-class internals; evidence is the source diff of commits 6141d74b3/05d958bbe only.")
add("PrimitiveJob now derives from BasePrimitiveJob rather than JobV1, and PrimitiveJob.submit was removed.",
    [N+"update-primitive-job-f5c9b31f68c3ec3d.yaml", "commit 6141d74b3"],
    "base_class_removal", "reference",
    [T("qiskit.primitives.primitive_job.PrimitiveJob"),T("qiskit.primitives.base.base_result.BasePrimitiveResult")],
    "Use BasePrimitiveJob / primitive job result APIs; do not call .submit() on the returned job (run() already submits).",
    True, "Only the base-class note exists; guidance for code relying on JobV1 behaviour is not documented.")
# environment BCs
add("Qiskit 1.0 requires rustworkx>=0.14.0 (was >=0.13.0) and symengine>=0.11 as a hard requirement on all platforms (was >=0.9,<0.10 only on some platforms; sympy fallback is removed). psutil is no longer a dependency, which can change the default number of processes used by parallel_map/transpile.",
    [N+"add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", N+"platform-support-f7f693aaf5dec044.yaml", N+"symengine_1-c907ed541eeb9a02.yaml", N+"psutil-dependancy-removed-bf5366f516d92378.yaml", "requirements.txt at 0.25.0 vs 1.0.2"],
    None, "environment", None,
    "Update environment constraints: rustworkx>=0.14.0, symengine>=0.11; use num_processes argument or QISKIT_NUM_PROCS to control parallelism.")
add("Packaging: for >= 1.0.0 only the 'qiskit' package is published (qiskit-terra is no longer used) and upgrading in place from qiskit 0.4x via pip is not supported; the old metapackage elements (qiskit-aer, qiskit-ibmq-provider) are no longer installed with it. The 'toqm' and 'bip-mapper' extras were removed. Optional graphviz is now required for plot_gate_map, plot_coupling_map, plot_error_map, plot_circuit_layout.",
    [N+"prepare-1.0-e13b9b8273055775.yaml", "releasenotes/notes/0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml", "releasenotes/notes/0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml", "https://qisk.it/1-0-packaging-migration (not fetched)"],
    None, "environment", None,
    "Create a fresh virtual environment and 'pip install qiskit>=1.0.2'; install qiskit-aer / qiskit-ibm-runtime separately if used; install graphviz for the gate-map visualizations.")
add("The plugin name 'default' is reserved for the init, layout, optimization and scheduling transpiler stage plugin entry-point groups; third-party plugins named 'default' conflict.",
    ["releasenotes/notes/0.45/default-reserved-plugin-name-3825c2000a579e38.yaml"],
    None, "environment", None, "Rename any stage plugin entry point named 'default'.")
json.dump({"breaking_changes": bcs}, open(OUT, "w"), indent=1)
print(len(bcs), "BCs")
