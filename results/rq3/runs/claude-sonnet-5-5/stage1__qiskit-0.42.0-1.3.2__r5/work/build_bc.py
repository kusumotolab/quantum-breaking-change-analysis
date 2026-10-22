import json
W='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.42.0-1.3.2__r5/work'
exec(open(W+'/symdiff.py').read())
BCS=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def add(bc_type,desc,refs,ctype,targets=None,adapt="",req=False,reqinfo="",filters=None,modname=None):
    co={"type":ctype}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if modname: co["moduleName"]=modname
    BCS.append({"Id":len(BCS),"Reference":refs,"BC_description":desc,"bc_type":bc_type,"Changed_object":co,"Adaptation_method":adapt,"RequireInfo":reqinfo if req else "","RequireInfoFlag":req})
def N(f): return "releasenotes/notes/"+f
def R(fqns): return [T(f) for f in fqns]
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
def qcm(names,unc=False): return [T(q,m,unc) for m in names for q in QC]
def A(t,*a,**k):
    global bc_type; bc_type=t; add(t,*a,**k)

# 0
A("alias_removal","Qiskit 1.0 removed the `qiskit.algorithms` package (deprecated in 0.25 in favour of the standalone `qiskit-algorithms` distribution). At 0.23.2 `qiskit/algorithms/` exists; at 1.3.2 it is absent from the source tree, so every `qiskit.algorithms[...]` import fails.",
  [N("1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml"),N("0.25/deprecate-algorithms-7149dee2da586549.yaml")],"reference",R(["qiskit.algorithms"]),
  "Before: `from qiskit.algorithms import VQE` -> After: install `qiskit-algorithms` and `from qiskit_algorithms import VQE` (update imports from `qiskit.algorithms` to `qiskit_algorithms`, per the 0.25 deprecation note). The new package does not contain the QuantumInstance/opflow based legacy algorithms; see https://qisk.it/algo_migration.")
# 1 opflow
A("alias_removal","`qiskit.opflow` was removed in Qiskit 1.0 (deprecated since 0.24). The package is absent at 1.3.2.",
  [N("1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"),N("0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml")],"reference",R(["qiskit.opflow"]),
  "No drop-in replacement; follow the official Opflow Migration Guide https://qisk.it/opflow_migration (operators move to qiskit.quantum_info, e.g. SparsePauliOp; execution to the primitives).",True,"The release note defers to an external migration guide (https://qisk.it/opflow_migration); the per-class mapping was not read, so the exact replacement depends on which opflow classes the client uses.")
# 2 QuantumInstance & utils
A("class_removal","`qiskit.utils.QuantumInstance` and the legacy execution utility modules `qiskit.utils.backend_utils`, `qiskit.utils.mitigation`, `qiskit.utils.measurement_error_mitigation`, `qiskit.utils.run_circuits` (and `qiskit.utils.quantum_instance`) were removed in 1.0 (deprecated 0.24). Static comparison of `qiskit/utils/__init__.py` confirms `QuantumInstance` and these submodules are gone at 1.3.2.",
  [N("1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"),N("0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml")],"reference",
  R(["qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits"]),
  "Replace QuantumInstance with primitives: `Sampler`/`Estimator` from qiskit.primitives (or `BackendSampler(backend)`); see https://qisk.it/qi_migration.",True,"Release note defers to https://qisk.it/qi_migration; the per-use mapping was not read.")
# 3 algorithm utils
A("alias_removal","Utilities in `qiskit.utils.arithmetic`, `circuit_utils`, `entangler_map`, `name_unnamed_args`, `validation` and `algorithm_globals` were removed in 1.0 (deprecated 0.45/0.46). At 1.3.2 `qiskit/utils/` has no such modules; top-level names `get_entangler_map`, `validate_entangler_map`, `name_args`, `summarize_circuits`, `has_aer`, `has_ibmq` are also gone from `qiskit.utils`.",
  [N("1.0/remove-algorithm-utils-707648b69af439dc.yaml"),N("0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml")],"reference",
  R(["qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals","qiskit.utils.get_entangler_map","qiskit.utils.validate_entangler_map","qiskit.utils.name_args","qiskit.utils.summarize_circuits","qiskit.utils.has_aer","qiskit.utils.has_ibmq"]),
  "`algorithm_globals` and `validation` utilities: `from qiskit_algorithms.utils import algorithm_globals` (per the 0.45 deprecation note). No replacement is documented for the other removed helpers (arithmetic, circuit_utils, entangler_map, name_unnamed_args, has_aer, has_ibmq).",True,"No replacement documented for arithmetic/circuit_utils/entangler_map/name_unnamed_args, nor for has_aer/has_ibmq/summarize_circuits/name_args (found removed only by static diff).")
# 4 execute
A("method_removal","`qiskit.execute` / `qiskit.execute_function.execute` was removed in 1.0. At 0.23.2 `qiskit/execute_function.py` exists and `qiskit.__init__` binds `execute`; at 1.3.2 both are gone.",
  [N("1.0/remove-execute-699e9aca1662c174.yaml")],"reference",R(["qiskit.execute","qiskit.execute_function"]),
  "Before: `from qiskit import execute; job = execute(circuit, backend)` -> After: `from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)`; or `from qiskit.primitives import BackendSampler; job = BackendSampler(backend).run(circuit)`.")
# 5 BasicAer
A("alias_removal","`qiskit.BasicAer` and the `qiskit.providers.basicaer` module were removed in 1.0 (replaced by `qiskit.providers.basic_provider`, and by `quantum_info` Statevector/Operator for the statevector/unitary simulators). `qiskit/providers/basicaer` is absent at 1.3.2 and `basic_provider` exists.",
  [N("1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml")],"reference",R(["qiskit.BasicAer","qiskit.providers.basicaer"]),
  "Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')` -> After: `from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')` (or `BasicSimulator()`). Statevector simulator -> `qiskit.quantum_info.Statevector(qc)`; unitary simulator -> `qiskit.quantum_info.Operator(qc).data`. Class names: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.")
# 6 Aer / IBMQ
A("alias_removal","`qiskit.Aer` and imports from `qiskit.providers.aer` were removed in 1.0 (deprecated 0.46); `qiskit.IBMQ` (alias to `qiskit.providers.ibmq.IBMQ`) was also removed. `qiskit.__init__` no longer binds `Aer`, `IBMQ`.",
  [N("1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml"),N("1.0/remove-ibmq-4bb57a04991da9af.yaml")],"reference",R(["qiskit.Aer","qiskit.providers.aer","qiskit.IBMQ","qiskit.providers.ibmq"]),
  "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator` -> After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (drop-in). `qiskit.IBMQ` -> migrate to the `qiskit-ibm-provider` package (migration guide linked in the note).")
# 7 extensions
A("alias_removal","The `qiskit.extensions` module was removed in 1.0. Moved to `qiskit.circuit.library`: DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate. Removed outright: SingleQubitUnitary, Snapshot, ExtensionError. (`qiskit/extensions` absent at 1.3.2.)",
  [N("1.0/remove-extensions-ce520ba419c93c58.yaml"),N("0.45/deprecate-extensions-d7ab3fca19962e2e.yaml")],"reference",R(["qiskit.extensions"]),
  "Before: `from qiskit.extensions import UnitaryGate, Initialize` -> After: `from qiskit.circuit.library import UnitaryGate, Initialize` (likewise for the other moved classes). SingleQubitUnitary -> `UnitaryGate`. Snapshot -> Aer save instructions. ExtensionError: no replacement.")
# 8 QC duplicates
A("method_removal","Duplicate gate methods on QuantumCircuit were removed in 1.0 (deprecated 0.45): `cnot`, `toffoli`, `fredkin`, `mct`, `i`. Verified: `def cnot/toffoli/fredkin/mct/i` exist in `quantumcircuit.py` at 0.23.2 and not at 1.3.2.",
  [N("1.0/remove-extensions-ce520ba419c93c58.yaml"),N("0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml")],"reference",qcm(["cnot","toffoli","fredkin","mct"],True)+qcm(["i"]),
  "`qc.cnot(a,b)` -> `qc.cx(a,b)`; `qc.toffoli` -> `qc.ccx`; `qc.fredkin` -> `qc.cswap`; `qc.mct` -> `qc.mcx`; `qc.i(q)` -> `qc.id(q)`.")
# 9 QC extension methods
A("method_removal","QuantumCircuit methods injected by `qiskit.extensions` were removed in 1.0: `snapshot`, `squ`, `diagonal`, `hamiltonian`, `isometry`, `iso`, `uc`, `ucrx`, `ucry`, `ucrz`. Source: the defining `qiskit/extensions` code is absent at 1.3.2.",
  [N("1.0/remove-extensions-ce520ba419c93c58.yaml")],"reference",qcm(["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"]),
  "Append the instruction directly, e.g. `qc.append(DiagonalGate(diag), qubits)` / `qc.append(UnitaryGate(u), qubits)` with the class from `qiskit.circuit.library` (note: 'These operations can still be performed by appending the appropriate instruction'). `snapshot`/`squ` have no replacement beyond Aer save instructions / UnitaryGate.")
# 10 bind_parameters
A("method_removal","`QuantumCircuit.bind_parameters` was removed in 1.0 (deprecated 0.45).",
  [N("1.0/remove-bind-parameters-13da38072c28a881.yaml"),N("0.45/deprecate-bind-parameters-283c94069e8a9142.yaml")],"reference",qcm(["bind_parameters"],True),
  "Before: `qc.bind_parameters(values)` -> After: `qc.assign_parameters(values)` (drop-in).")
# 11 qasm()
A("method_removal","`QuantumCircuit.qasm()`, `Instruction.qasm()`, `QuantumRegister.qasm()` and `ClassicalRegister.qasm()` were removed (Instruction.qasm and the circuit method in 1.0, register methods in 1.0 rollup). Verified: `def qasm` exists in quantumcircuit/instruction/quantumregister/classicalregister at 0.23.2 and nowhere in 1.3.2.",
  [N("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"),N("1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml"),N("1.0/rollup-removals-ce8326ea90c0ad99.yaml")],"call",
  qcm(["qasm"],True)+[T("qiskit.circuit.Instruction","qasm"),T("qiskit.circuit.QuantumRegister","qasm"),T("qiskit.circuit.ClassicalRegister","qasm")],
  "Before: `qc.qasm()` -> After: `from qiskit import qasm2; qasm2.dumps(qc)` (or `qasm2.dump(qc, file)`). Per-instruction/register qasm: no replacement. For pygments-formatted output use the standalone `openqasm-pygments` package.")
# 12 header/extension_lib
A("field_removal","`QuantumCircuit.header` and `QuantumCircuit.extension_lib` data attributes were removed in 1.0 (deprecated 0.45); they were OpenQASM 2 exporter internals.",
  [N("1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"),N("0.45/qasm2-new-api-4e1e4803d6a5a175.yaml")],"reference",[T(q,m) for m in ["header","extension_lib"] for q in QC],
  "No alternative is provided; stop using these attributes.")
# 13 metadata None
A(None,"`QuantumCircuit.metadata` can no longer be set to `None` (setter raises TypeError for non-dict); it always returns a dict (default `{}`). Behavior introduced in 0.24, deprecation of None assignment, enforced in 1.0. Verified in the 1.3.2 `metadata.setter`: raises TypeError if not a dict.",
  [N("0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml"),N("1.0/rollup-removals-ce8326ea90c0ad99.yaml")],"write",[T(q,"metadata") for q in QC],
  "Before: `qc.metadata = None` -> After: `qc.metadata = {}`. Code testing `qc.metadata is None` should test for an empty dict.")
# 14 Bit.register/index
A("field_removal","`Bit.register` and `Bit.index` properties (and so `Qubit`/`Clbit`/`AncillaQubit`) were removed in 1.0 (deprecated 0.25). At 1.3.2 `circuit/bit.py` no longer defines them.",
  [N("1.0/fixes_10744-83e5f33f5db74a22.yaml")],"read",[T(c,m) for m in ["register","index"] for c in ["qiskit.circuit.bit.Bit","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.quantumregister.AncillaQubit","qiskit.circuit.quantumregister.Qubit","qiskit.circuit.classicalregister.Clbit"]],
  "Before: `qubit.index` / `qubit.register` -> After: `qc.find_bit(qubit).index` and `qc.find_bit(qubit).registers` (registers containing the bit with the index inside each).")
# 15 num_ancilla_qubits
A(None,"`IntegerComparator.num_ancilla_qubits` and `PolynomialPauliRotations.num_ancilla_qubits` overrides were removed (deprecated 0.23). Source note: `FunctionalPauliRotations.num_ancilla_qubits` still exists in the base class and returns 0 at 1.3.2, so code does not raise but silently receives 0 instead of `num_ancillas`.",
  [N("1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"),N("0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml")],"read",
  [T("qiskit.circuit.library.IntegerComparator","num_ancilla_qubits"),T("qiskit.circuit.library.PolynomialPauliRotations","num_ancilla_qubits"),T("qiskit.circuit.library.arithmetic.IntegerComparator","num_ancilla_qubits"),T("qiskit.circuit.library.arithmetic.PolynomialPauliRotations","num_ancilla_qubits")],
  "Before: `comp.num_ancilla_qubits` -> After: `comp.num_ancillas`.")
# 16 classicalfunction toplevel
A("alias_removal","Importing `Int1`, `Int2`, `BooleanExpression`/`BooleanFunction`, `classical_function` from `qiskit.circuit` was removed in 1.0 (deprecated 0.22). They are only in `qiskit.circuit.classicalfunction` (requires tweedledum).",
  [N("1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml"),N("0.22/begin-tweedledum-removal-25bb68fc72804f00.yaml")],"import",R(["qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.classical_function","qiskit.circuit.BooleanExpression","qiskit.circuit.BooleanFunction"]),
  "Before: `from qiskit.circuit import classical_function, Int1` -> After: `from qiskit.circuit.classicalfunction import classical_function, Int1` (needs the optional `tweedledum` package).")
# 17 fake_provider
o=names('src_old','qiskit.providers.fake_provider'); n=names('src_new','qiskit.providers.fake_provider')
fk=sorted(x for x in (o-n) if '#' not in x and (x.startswith('Fake') or x=='ConfigurableFakeBackend'))
A("class_removal","Following the move of fake backends to `qiskit-ibm-runtime`, the fake backend classes in `qiskit.providers.fake_provider` (every `Fake<Device>`/`Fake<Device>V2` snapshot backend, FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeJob, FakeQasmSimulator, FakeQobj, ConfigurableFakeBackend ...) were removed in 1.0 (deprecated 0.46). The target list below is every Fake*/ConfigurableFakeBackend name bound by the module at 0.23.2 and not at 1.3.2 (static comparison). Retained at 1.3.2: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2.",
  [N("1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml"),N("1.0/remove-configfake-c009f3d28b4fa12b.yaml")],"reference",R(["qiskit.providers.fake_provider."+x for x in fk]+["qiskit.providers.fake_provider.backends","qiskit.providers.fake_provider.fake_backend_v2","qiskit.providers.fake_provider.fake_provider"]),
  "Before: `from qiskit.providers.fake_provider import FakeSherbrooke` -> After: `pip install qiskit-ibm-runtime`; `from qiskit_ibm_runtime.fake_provider import FakeSherbrooke`. FakeBackend5QV2 -> `GenericBackendV2(num_qubits=5)` (generic properties, results differ). ConfigurableFakeBackend -> a suitable FakeBackend.")
# 18 tools
A("alias_removal","The `qiskit.tools` package (jupyter, monitor, events, progressbar, visualization) was removed in 1.0 (deprecated 0.46); `qiskit.tools.parallel_map` remains available as `qiskit.utils.parallel_map`. `qiskit/tools` absent at 1.3.2.",
  [N("1.0/remove-tools-2d13fc5ec1f45336.yaml"),N("1.0/remove-ibmq-4bb57a04991da9af.yaml")],"reference",R(["qiskit.tools"]),
  "`from qiskit.tools import parallel_map` -> `from qiskit.utils import parallel_map`; `qiskit.tools.visualization` -> `qiskit.visualization`; `qiskit.tools.events` progress bars -> e.g. `tqdm`. `qiskit.tools.jupyter`/`monitor`: no in-package replacement (qiskit_ibm_provider.jupyter for similar functionality).")
# 19 test
A("alias_removal","`qiskit.test` (incl. `qiskit.test.mock`) is no longer a public module and was removed in 1.0; `qiskit/test` absent at 1.3.2.",
  [N("1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml"),N("1.0/remove-ibmq-4bb57a04991da9af.yaml")],"reference",R(["qiskit.test"]),
  "No alternative is provided for qiskit.test helpers; `qiskit.test.mock` imports -> `qiskit.providers.fake_provider` (itself reduced, see fake-provider BC).")
# 20 qasm legacy
A("alias_removal","The legacy OpenQASM 2 parser package `qiskit.qasm` (Qasm class, lexer, parser, nodes, pygments helpers) was removed in 1.0 (deprecated 0.46); `qiskit.converters.ast_to_dag` was removed with it. At 1.3.2 `qiskit/qasm/` contains only `libs/*.inc` data files, no Python.",
  [N("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml")],"reference",R(["qiskit.qasm","qiskit.converters.ast_to_dag"]),
  "Use `qiskit.qasm2` (`qasm2.load`/`qasm2.loads`) or `QuantumCircuit.from_qasm_file`/`from_qasm_str`; for DAG, `circuit_to_dag(QuantumCircuit.from_qasm_str(...))`.")
# 21 qpy_serialization / qiskit.util
A("alias_removal","Removed module paths: `qiskit.circuit.qpy_serialization` (-> `qiskit.qpy`, removed 1.0) and `qiskit.util` (-> `qiskit.utils`, removed 0.25). Both absent at 1.3.2.",
  [N("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),N("0.25/remove-util-3cd9eae2efc95176.yaml")],"reference",R(["qiskit.circuit.qpy_serialization","qiskit.util"]),
  "`from qiskit.circuit.qpy_serialization import dump, load` -> `from qiskit.qpy import dump, load`; `qiskit.util` -> `qiskit.utils`.")
# 22 quantum_info.synthesis
A("alias_removal","The `qiskit.quantum_info.synthesis` module and the names OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, decompose_clifford, decompose_cnotdihedral, cnot_rxx_decompose were removed from `qiskit.quantum_info` in 1.0 (deprecated 0.40/0.46). Static diff of `qiskit.quantum_info` namespace confirms the names are no longer bound.",
  [N("1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml"),N("1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml")],"reference",
  R(["qiskit.quantum_info.synthesis"]+["qiskit.quantum_info."+x for x in ["OneQubitEulerDecomposer","TwoQubitBasisDecomposer","XXDecomposer","two_qubit_cnot_decompose","decompose_clifford"]]),
  "OneQubitEulerDecomposer -> `qiskit.synthesis.one_qubit` (also `qiskit.synthesis`); TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose -> `qiskit.synthesis.two_qubits`; decompose_clifford -> `qiskit.synthesis.synth_clifford_full`; decompose_cnotdihedral -> `qiskit.synthesis.synth_cnotdihedral_full`. cnot_rxx_decompose: no replacement stated.")
# 23 transpiler.synthesis
A("alias_removal","`qiskit.transpiler.synthesis` was removed in 1.0 (deprecated 0.46). `aqc` moved to `qiskit.synthesis.unitary.aqc` (AQCSynthesisPlugin to `qiskit.transpiler.passes.synthesis`), `graysynth` -> `qiskit.synthesis.synth_cnot_phase_aam`, `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`.",
  [N("1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml")],"reference",R(["qiskit.transpiler.synthesis"]),
  "`from qiskit.transpiler.synthesis import graysynth, cnot_synth` -> `from qiskit.synthesis import synth_cnot_phase_aam, synth_cnot_count_full_pmh`; `qiskit.transpiler.synthesis.aqc` -> `qiskit.synthesis.unitary.aqc`.")
# 24 passes removed
A("alias_removal","Transpiler passes removed in `qiskit.transpiler.passes`: Unroller (deprecated 0.45), CXDirection, CheckCXDirection (0.21 deprecation, removed 0.45), BIPMapping (removed 0.45), NoiseAdaptiveLayout (and `layout_method='noise_adaptive'`), CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis. Static check: none of these names is bound by `qiskit.transpiler.passes` at 1.3.2. Also the import paths `...passes.scheduling.calibration_creators` and `...passes.scheduling.rzx_templates` are removed.",
  [N("1.0/remove-deprecated-unroller-4693330708c681e0.yaml"),N("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"),N("0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"),N("1.0/remove-old-noise-passes-7e157023a04f5f16.yaml"),N("1.0/rollup-removals-ce8326ea90c0ad99.yaml")],"reference",
  R([p+x for x in ["Unroller","CXDirection","CheckCXDirection","BIPMapping","NoiseAdaptiveLayout","CrosstalkAdaptiveSchedule","LinearFunctionsSynthesis"] for p in ["qiskit.transpiler.passes.","qiskit.transpiler.passes.basis."] if not (p.endswith("basis.") and x!="Unroller")]+["qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"]),
  "Unroller(basis) -> `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `StandardEquivalenceLibrary as std_eqlib`; CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection; LinearFunctionsSynthesis -> HighLevelSynthesis; BIPMapping -> external `qiskit-bip-mapper` plugin; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout; calibration_creators / rzx_templates -> import RZXCalibrationBuilder(NoEcho)/rzx_templates from `qiskit.transpiler.passes`. CrosstalkAdaptiveSchedule: no replacement (use Qiskit 0.46.x copy).")
# 25 Pass manager API
A(None,"Pass manager framework rework in 1.0: keyword sugar `PassManager.append(passes, condition=..., do_while=...)` removed; `max_iteration` argument removed from `PassManager.append/replace`; `FlowControllerLinear.append`, `DoWhileController.append`, `ConditionalController.append`, `PassManager.passes()` / `StagedPassManager.passes()` removed; `FlowController`, `FencedObject`, `FencedPropertySet`, `FencedDAGCircuit`, `RunningPassManager` removed. Verified at 1.3.2: `PassManager.append(self, passes)` has no keyword arguments; `transpiler.passmanager` no longer defines RunningPassManager/FlowController.",
  [N("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"),N("0.45/add-passmanager-module-3ae30cff52cb83f1.yaml")],"reference",
  R(["qiskit.transpiler.runningpassmanager","qiskit.transpiler.fencedobjs","qiskit.transpiler.FlowController","qiskit.transpiler.FencedDAGCircuit","qiskit.transpiler.FencedPropertySet","qiskit.transpiler.passmanager.FlowController","qiskit.transpiler.passmanager.RunningPassManager"])
  +[T(c,m) for c in ["qiskit.transpiler.PassManager","qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.PassManager"] for m in ["passes"]]
  ,
  "`pm.append(p, condition=c, do_while=d)` -> `pm.append(ConditionalController(DoWhileController(p, do_while=d), condition=c))` using `from qiskit.passmanager import ConditionalController, DoWhileController`; `pm.passes()` -> `pm.to_flow_controller().tasks`; flow-controller `.append` -> pass all tasks to the constructor.")
# 25b pm.append keywords
A("optional_param_removal","`PassManager.append` / `PassManager.replace` lost the keyword arguments (condition, do_while, max_iteration and other flow-control kwargs) in 1.0.",
  [N("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml")],"call",
  [T("qiskit.transpiler.PassManager","append"),T("qiskit.transpiler.PassManager","replace"),T("qiskit.transpiler.StagedPassManager","append"),T("qiskit.transpiler.passmanager.PassManager","append"),T("qiskit.transpiler.passmanager.PassManager","replace")],
  "See flow controller instantiation: `pm.append(ConditionalController(DoWhileController(p, do_while=d), condition=c))`. `max_iteration` has no stated replacement.",
  True,"The removed keywords (condition, do_while, max_iteration) are not separable by a single argFilter (keywords are ANDed); the repair step must check which keyword the call passes.")
# 26 DAG apply_operation None
A(None,"Passing `None` as `qargs`/`cargs` to `DAGCircuit.apply_operation_back`/`apply_operation_front` is no longer allowed (deprecated 0.45, removed 1.0). The new signatures default to `()`.",
  [N("1.0/remove-dag-none-be220777dc246803.yaml"),N("0.45/dag-deprecate-none-args-e6ef868148da275d.yaml")],"call",
  [T("qiskit.dagcircuit.DAGCircuit","apply_operation_back",True),T("qiskit.dagcircuit.DAGCircuit","apply_operation_front",True)],
  "Before: `dag.apply_operation_back(op, None, None)` -> After: `dag.apply_operation_back(op, (), ())`.")
# 27 DAGCircuit BlockCollector
A("alias_removal","`BlockCollector` and `BlockCollapser` are no longer exported from `qiskit.dagcircuit` (the 0.23.2 `__init__` has `from .collect_blocks import BlockCollector, BlockCollapser`; the 1.3.2 `__init__` does not). The classes still live in `qiskit.dagcircuit.collect_blocks`. Not in any release note; found by source comparison.",
  ["git diff 0.23.2 1.3.2 -- qiskit/dagcircuit/__init__.py"],"reference",R(["qiskit.dagcircuit.BlockCollector","qiskit.dagcircuit.BlockCollapser"]),
  "`from qiskit.dagcircuit import BlockCollector` -> `from qiskit.dagcircuit.collect_blocks import BlockCollector` (class exists at 1.3.2 in `collect_blocks.py`; the move itself is not documented in a note).",True,"Removal from the package namespace is not documented in release notes; only inferred from `__init__.py` diff. Possibly BlockCollector moved elsewhere in 1.x.")
# 27b DAGDepNode.condition
A("field_removal","`DAGDepNode.condition` property and the `condition` constructor keyword were removed in 0.24 (deprecated 0.18). 1.3.2 `dagdepnode.py` has no `def condition`.",
  [N("0.24/6110-709f6fa891bdb26b.yaml")],"read",[T("qiskit.dagcircuit.DAGDepNode","condition"),T("qiskit.dagcircuit.dagdepnode.DAGDepNode","condition")],
  "Before: `node.condition` -> After: `node.op.condition` if the node is of type `op`.")
# 28 Estimator PauliList / primitives __call__
A("method_removal","`BaseSampler.__call__` and `BaseEstimator.__call__` (and their Sampler/Estimator subclasses' call syntax) were removed (deprecated 0.22). Verified: `def __call__` exists in `base_sampler.py`/`base_estimator.py` at 0.23.2 and not at 1.3.2. Primitive context-manager use and constructor-bound circuits/observables/parameters were part of the same deprecation.",
  [N("0.22/primitive-run-5d1afab3655330a6.yaml"),"git diff 0.23.2 1.3.2 -- qiskit/primitives/base/base_sampler.py qiskit/primitives/base/base_estimator.py"],"call",
  [T("qiskit.primitives.BaseSampler","__call__"),T("qiskit.primitives.BaseEstimator","__call__"),T("qiskit.primitives.Sampler","__call__"),T("qiskit.primitives.Estimator","__call__"),T("qiskit.primitives.BackendSampler","__call__"),T("qiskit.primitives.BackendEstimator","__call__")],
  "Before: `result = estimator(circuits, observables, parameters)` -> After: `estimator = Estimator(); result = estimator.run(circuits, observables, parameter_values).result()`; `result = sampler.run(circuits, parameter_values).result()`.",True,"`__call__` invocation `estimator(...)` may not be matched by the `#__init__`-style member pattern; the locator can only see the class use.")
A(None,"`Estimator.run` no longer accepts a `PauliList` as an observable (1.0); `PrimitiveJob` now derives from `BasePrimitiveJob` rather than `JobV1`, and `PrimitiveJob.submit` / `wait_for_final_state` were removed (verified: no `def submit` in 1.3.2 `primitive_job.py`).",
  [N("1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml"),N("1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml")],"call",
  [T("qiskit.primitives.primitive_job.PrimitiveJob","submit"),T("qiskit.primitives.primitive_job.PrimitiveJob","wait_for_final_state")],
  "Observable: `SparsePauliOp(pauli_list)` instead of passing the PauliList. `PrimitiveJob.submit` was not a public method; remove calls (the job starts on `Estimator.run`/`Sampler.run`).")
# 29 quantum_info removals
A("class_removal","`PauliTable`, `StabilizerTable`, `random_pauli_table`, `random_stabilizer_table` were removed from `qiskit.quantum_info` (0.45); `pauli_basis(pauli_list=...)` argument removed; `Pauli(z=, x=, label=)` keyword arguments removed (Pauli now `__init__(self, data=None)`); import from `qiskit.quantum_info.operators.pauli` removed.",
  [N("0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml"),N("0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"),N("0.45/remove_8070-09b64e3a2aca1c2d.yaml")],"reference",
  R(["qiskit.quantum_info.PauliTable","qiskit.quantum_info.StabilizerTable","qiskit.quantum_info.random_pauli_table","qiskit.quantum_info.random_stabilizer_table","qiskit.quantum_info.operators.pauli","qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table"]),
  "PauliTable/StabilizerTable -> `PauliList`; random_pauli_table/random_stabilizer_table -> `random_pauli_list`; `from qiskit.quantum_info.operators.pauli import Pauli` -> `from qiskit.quantum_info import Pauli`.")
A("required_param_removal","Pauli constructor: arguments `z` and `x` as separate arrays and `label` keyword removed (0.45). New signature `Pauli(data=None)` at 1.3.2.",
  [N("0.45/remove_8070-09b64e3a2aca1c2d.yaml")],"call",[T("qiskit.quantum_info.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.pauli.Pauli","__init__")],
  "Before: `Pauli(z, x)` / `Pauli(label='XYZ')` -> After: `Pauli((z, x))` / `Pauli('XYZ')`.",True,"The break applies only to calls passing z/x as separate arrays or the `label` keyword; an argFilter cannot express OR, so all Pauli constructor calls are reported.")
A("optional_param_removal","`pauli_basis(num_qubits, weight=False, pauli_list=None)` lost the `pauli_list` argument (0.45); it always returns a PauliList. Verified in source: new signature `(num_qubits, weight=False)`.",
  [N("0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml")],"call",
  [T("qiskit.quantum_info.pauli_basis"),T("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis")],
  "Drop the `pauli_list` argument.",False,"",{"keywords":["pauli_list"]})
A("method_removal","`Clifford.table`/`__getitem__`/`__setitem__` indexing removed (`__getitem__`/`__setitem__` removed in 1.0, deprecated 0.44; `Clifford.table` deprecated 0.24 with PauliTable). Index-style access cannot be located statically.",
  [N("1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml"),N("0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml")],"read",[T("qiskit.quantum_info.Clifford","table",False)],
  "Index/iterate `Clifford.tableau` instead of `cliff[i]` / `cliff.table`.",True,"Subscript syntax `cliff[i]` is not locatable by member patterns; only `.table` reads are.")
A(None,"`process_fidelity`, `average_gate_fidelity`, `gate_error`, `diamond_norm` no longer coerce arbitrary inputs to Operator/channel types (1.0).",
  [N("1.0/rollup-removals-ce8326ea90c0ad99.yaml")],"call",R(["qiskit.quantum_info.process_fidelity","qiskit.quantum_info.average_gate_fidelity","qiskit.quantum_info.gate_error","qiskit.quantum_info.diamond_norm"]),
  "Pass inputs of the declared types (Operator or QuantumChannel) directly, e.g. wrap raw matrices in `Operator(...)`.")
# 30 version
A("field_removal","`qiskit.__qiskit_version__` (QiskitVersion) was removed in 1.0 (deprecated 0.25/0.44).",
  [N("1.0/__qiskit_version__11305-bcf134513641462b.yaml")],"reference",R(["qiskit.__qiskit_version__","qiskit.QiskitVersion"]),
  "Before: `qiskit.__qiskit_version__` -> After: `qiskit.__version__` (a string); other packages have their own `__version__`.")
# 31 visualization
A("alias_removal","Visualization removals: `qiskit.visualization.qcstyle` module (-> `qiskit.visualization.circuit.qcstyle`), `qiskit.visualization.pulse` classes SchedStyle, PulseStyle and functions `interpolation.interp1d`/`step_wise`, top-level `SchedStyle`, `PulseStyle`, `cubic_spline`, `linear`, `step_wise` names, `state_visualization.num_to_latex_ket` and `numbers_to_latex_terms` (verified absent at 1.3.2), `link_interval_dt` key in QiskitTimelineStyle (-> `link_interval_percent`).",
  [N("1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml"),N("1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"),N("1.0/fix_11143-d32a262538873a9d.yaml"),N("1.0/rollup-removals-ce8326ea90c0ad99.yaml")],"reference",
  R(["qiskit.visualization.qcstyle","qiskit.visualization.SchedStyle","qiskit.visualization.PulseStyle","qiskit.visualization.cubic_spline","qiskit.visualization.linear","qiskit.visualization.step_wise","qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms","qiskit.visualization.pulse"]),
  "`qiskit.visualization.qcstyle` -> `qiskit.visualization.circuit.qcstyle`; pulse drawing -> `qiskit.visualization.pulse_drawer`; num_to_latex_ket -> sympy `nsimplify`/`latex`; `link_interval_dt` -> `link_interval_percent`.")
A("optional_param_removal","The `rho` keyword was removed from `plot_state_hinton`, `plot_bloch_multivector`, `plot_state_city`, `plot_state_paulivec`, `plot_state_qsphere` (0.45; deprecated 0.15). Verified: `rho=None` in the 0.23.2 `plot_state_hinton` signature, absent at 1.3.2.",
  [N("0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml")],"call",R(["qiskit.visualization.plot_state_hinton","qiskit.visualization.plot_bloch_multivector","qiskit.visualization.plot_state_city","qiskit.visualization.plot_state_paulivec","qiskit.visualization.plot_state_qsphere"]),
  "Before: `plot_state_city(rho=state)` -> After: `plot_state_city(state)` (the `state` argument).",False,"",{"keywords":["rho"]})
A(None,"Visual/behavioural changes: matplotlib circuit drawer default style is now `\"iqp\"` (1.0); `plot_histogram` no longer accepts QuasiDistribution/ProbDistribution/dict-distributions in `data` for distributions and hard-coded style removed (1.0/1.1); `plot_gate_map`, `plot_coupling_map`, `plot_error_map`, `plot_circuit_layout` need graphviz (0.45). These change output, not APIs.",
  [N("1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml"),N("1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"),N("1.1/histogram-style-03807965c3cc2e8a.yaml"),N("0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml")],"call",
  R(["qiskit.visualization.plot_histogram","qiskit.visualization.plot_gate_map","qiskit.visualization.plot_coupling_map","qiskit.visualization.plot_error_map","qiskit.visualization.plot_circuit_layout"]),
  "For the old matplotlib style pass `style='clifford'`; for plotting a distribution use `plot_distribution`; install graphviz for the map plots.")
# 32 pulse
A("alias_removal","Pulse-module removals in 1.0: `pulse.builder` functions `call_gate`, `cx`, `u1`, `u2`, `u3`, `x`, `active_transpiler_settings`, `active_circuit_scheduler_settings`, `transpiler_settings`, `circuit_scheduler_settings`; `default_transpiler_settings`/`default_circuit_scheduler_settings` args of `pulse.build`; `pulse.instructions.Call`; `pulse.library.ParametricPulse` and the discrete pulse library (`qiskit.pulse.library.discrete`: constant, cos, drag, gaussian, gaussian_deriv, gaussian_square, sawtooth, sech, sech_deriv, sin, square, triangle, zero). Static namespace diff confirms.",
  [N("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"),N("1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"),N("1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"),N("1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml")],"reference",
  R(["qiskit.pulse.builder."+x for x in ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]]
    +["qiskit.pulse."+x for x in ["cx","u1","u2","u3","x","Call","ParametricPulse","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]]
    +["qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call.Call","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses","qiskit.pulse.library.discrete"]
    +["qiskit.pulse.library."+x for x in ["constant","cos","drag","gaussian","gaussian_deriv","gaussian_square","sawtooth","sech","sech_deriv","sin","square","triangle","zero"]]),
  "Pulse builder: build a schedule from circuits with `schedule(transpile(qc, backend), backend)` and use `pulse.call(sched)` inside `pulse.build(backend)`. ParametricPulse -> `SymbolicPulse`. Discrete library functions -> the `SymbolicPulse` counterparts (Gaussian, Drag, Constant, ...). `Call` instruction: no alternative (use `pulse.call` builder function).")
A("method_removal","`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` were removed in 1.0; plus the public convert_* methods on `InstructionToQobjConverter`/`QobjToInstructionConverter` (replaced by protected ones; use the call entry point).",
  [N("1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"),N("1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml")],"call",
  [T(c,m) for c in ["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"] for m in ["scoped_parameters","search_parameters"]]
  +[T(c,m) for c in ["qiskit.qobj.converters.InstructionToQobjConverter"] for m in ["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot"]]
  +[T(c,m) for c in ["qiskit.qobj.converters.QobjToInstructionConverter"] for m in ["convert_acquire","convert_set_phase","convert_shift_phase","convert_set_frequency","convert_shift_frequency","convert_delay","bind_pulse","convert_parametric","convert_snapshot"]],
  "Use `ScheduleBlock.parameters` and iterate `ScheduleBlock.references`; for converters call the converter instance as a function.")
A("optional_param_removal","Also removed: `InstructionDurations.get(..., qubits)` no longer accepts `Qubit` objects; `PulseBackendConfiguration.control(channel=...)` argument removed (verified: new signature `control(self, qubits=None)`); `TwoQubitBasisDecomposer.__call__(target=...)` alias removed; qpy `dump(circuits=...)` keyword removed (old used `@deprecate_arguments({'circuits': 'programs'})`); `execute(qobj_id=..., qobj_header=...)` and `max_credits` argument of execute/assemble/Qobj configs removed (verified `max_credits` appears nowhere at 1.3.2).",
  [N("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"),N("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"),N("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),N("0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml")],"call",
  [T("qiskit.providers.models.PulseBackendConfiguration","control"),T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump"),T("qiskit.compiler.assemble"),T("qiskit.assembler.assemble_circuits"),T("qiskit.assembler.assemble_schedules"),T("qiskit.qobj.QasmQobjConfig"),T("qiskit.qobj.PulseQobjConfig"),T("qiskit.quantum_info.TwoQubitBasisDecomposer","__call__"),T("qiskit.transpiler.InstructionDurations","get")],
  "`qpy.dump(circuits=x, ...)` -> `qpy.dump(programs=x, ...)`; `control(channel=...)` -> `control(qubits=...)`; `TwoQubitBasisDecomposer(...)(target=u)` -> `(u)` or `unitary=u`; qubit indices as ints for InstructionDurations.get; drop `max_credits`.",True,"Argument-specific conditions not encoded as argFilters (calls cannot be narrowed without risking false negatives); which keyword was used must be checked at repair time.")
A("class_removal","`qiskit.qobj.Qobj` removed (0.45); `qiskit.scheduler.utils` (`format_meas_map`, `measure`, `measure_all`) removed (0.45), moved to `qiskit.pulse.utils.format_meas_map`, `qiskit.pulse.macros.measure`, `measure_all`.",
  [N("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"),N("0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml")],"reference",
  R(["qiskit.qobj.Qobj","qiskit.scheduler.utils","qiskit.scheduler.measure","qiskit.scheduler.measure_all"]),
  "`Qobj` -> `QasmQobj` or `PulseQobj`; `qiskit.scheduler.utils.measure` -> `qiskit.pulse.macros.measure`; `format_meas_map` -> `qiskit.pulse.utils.format_meas_map`.")
# 33 transpile broadcast / gpm default
A("default_value_change","`generate_preset_pass_manager(approximation_degree=...)` default changed from `None` to `1.0` in 1.0 (verified: 0.23.2 signature `approximation_degree=None` at position 14, 1.3.2 `approximation_degree=1.0`). Calls relying on the default now disable implicit approximation.",
  [N("1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml"),"git diff 0.23.2 1.3.2 -- qiskit/transpiler/preset_passmanagers/"],"call",
  [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager")],
  "To keep the previous behaviour pass `approximation_degree=None` explicitly.",False,"",{"omits":[{"name":"approximation_degree","position":14}]})
A("optional_param_removal","Support for broadcasting lists of values for the other arguments of `transpile()` (e.g. `coupling_map=[...]` with a list of circuits) was removed in 0.25.",
  [N("0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml")],"call",R(["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"]),
  "Call `transpile` once per circuit: `results = [transpile(qc, coupling_map=cm) for cm in cmaps]`.",True,"Which calls pass lists is argument-value dependent; no argFilter possible.")
A("default_value_change","`qiskit.providers.convert_to_target` defaults changed in 1.0: `add_delay` False->True; new `filter_faulty=True` (verified in `backend_compat.py` at both tags).",
  [N("1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml")],"call",R(["qiskit.providers.convert_to_target","qiskit.providers.backend_compat.convert_to_target"]),
  "To keep the previous result pass `add_delay=False, filter_faulty=False`.",False,"",{"omits":[{"name":"add_delay","position":4}]})
A("method_removal","Removed in 0.24-0.25: `InstructionSet(circuit_cregs=...)`; `get_vf2_call_limit` in `preset_passmanagers.common` (-> `get_vf2_limits`); `Target.aquire_alignment` (attribute and constructor keyword, -> `acquire_alignment`); `CouplingMap.subgraph` (-> `reduce`) ; `SuzukiTrotter(order=odd)` raises instead of warning.",
  [N("0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml"),N("1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml"),N("1.0/deprecate_aquire_alignment-28f64480ed838328.yaml"),N("0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml")],"reference",
  [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),T("qiskit.transpiler.Target","aquire_alignment"),T("qiskit.transpiler.target.Target","aquire_alignment"),T("qiskit.transpiler.CouplingMap","subgraph"),T("qiskit.transpiler.coupling.CouplingMap","subgraph")],
  "`get_vf2_call_limit` -> `get_vf2_limits`; `aquire_alignment` -> `acquire_alignment`; `CouplingMap.subgraph` -> `CouplingMap.reduce`.")
A("optional_param_removal","`Target(aquire_alignment=...)` constructor keyword was removed along with the attribute (1.0).",
  [N("1.0/deprecate_aquire_alignment-28f64480ed838328.yaml")],"call",[T("qiskit.transpiler.Target","__init__"),T("qiskit.transpiler.target.Target","__init__")],
  "Use `acquire_alignment=`.",False,"",{"keywords":["aquire_alignment"]})
# singleton gates
gates=["DCXGate","ECRGate","HGate","IGate","iSwapGate","SGate","SdgGate","SwapGate","SXGate","SXdgGate","TGate","TdgGate","XGate","RCCXGate","RC3XGate","YGate","ZGate","CHGate","CSGate","CSdgGate","CSwapGate","CSXGate","CXGate","CCXGate","C3SXGate","C3XGate","C4XGate","CYGate","CZGate","Measure","Reset"]
ctrl=["CHGate","CSGate","CSdgGate","CSwapGate","CSXGate","CXGate","CCXGate","C3SXGate","C3XGate","C4XGate","CYGate","CZGate"]
tg=[]
for g in gates:
    for pre in ["qiskit.circuit.library.","qiskit.circuit.library.standard_gates."] if g not in("Measure","Reset") else ["qiskit.circuit."]:
        for m in ["label","duration","unit","condition"]+(["ctrl_state"] if g in ctrl else []):
            tg.append(T(pre+g,m))
A(None,"Standard gates (listed in the note) plus Measure and Reset became singleton immutable instances in 0.45/1.0: after construction `label`, `condition`, `duration`, `unit` (and `ctrl_state` for controlled gates) can no longer be set; setting raises. Also `type(XGate()) is XGate` no longer holds (use isinstance).",
  [N("0.45/singletons-83782de8bd062cbc.yaml"),N("1.0/singletonize-instructions-78723f68cd0ac03f.yaml")],"write",tg,
  "Use `gate.to_mutable()` and set on the copy, e.g. `g = XGate().to_mutable(); g.label = 'x'`; pass `label=`/`duration=`/`unit=` at construction; use `gate.c_if(...)` for conditions; `instr.base_class` to get the base type.")
# DAG nodes
A(None,"DAGOpNode/DAGNode objects returned by DAGCircuit methods are no longer shared references (1.3); mutating `node.op` (or other attributes) of a returned node no longer updates the DAG.",
  [N("1.3/dag-oxide-60b3d7219cb21703.yaml")],"write",[T(c,m) for c in ["qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.dagnode.DAGOpNode"] for m in ["op","qargs","cargs"]],
  "Before: `for node in dag.op_nodes(): node.op = new_op` -> After: `dag.substitute_node(node, new_op)` (or `substitute_node_with_dag`).")
# QuantumVolume
A(None,"`QuantumVolume` generates different circuits for a fixed seed (1.1 and 1.3 changes to the random generation; the internal UnitaryGate label `su4_<seed>` was dropped in 1.1).",
  [N("1.1/qv-perf-be76290f472e4777.yaml"),N("1.3/add-qv-function-a8990e248d5e7e1a.yaml")],"call",R(["qiskit.circuit.library.QuantumVolume","qiskit.circuit.library.quantum_volume.QuantumVolume"]),
  "Generate the circuit with Qiskit 0.46/1.2 and export with `qpy.dump` if the exact circuit is needed.",True,"Behaviour change with no migration besides pinning; affected only if seeded circuits are compared against fixed expected results.")
# PauliEvolution
A(None,"PauliEvolutionGate, EvolvedOperatorAnsatz and PauliFeatureMap use sqrt(X) (SXGate) to diagonalize Y (1.3), changing circuits; also fake-backend based and default preset changes (level 2 reworked 1.1, `qubits_initially_zero` assumed True in `transpile` 1.3).",
  [N("1.3/pauli-evo-plugins-612850146c3f7d49.yaml"),N("1.1/optimization-level2-2c8c1488173aed31.yaml"),N("1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml")],"call",R(["qiskit.circuit.library.PauliEvolutionGate","qiskit.circuit.library.EvolvedOperatorAnsatz","qiskit.circuit.library.PauliFeatureMap"]),
  "To keep the old circuits export them with `qpy.dump` from an older release or write a custom TransformationPass; `transpile(..., qubits_initially_zero=False)` disables the new assumption.",True,"Output-level changes; no code migration documented.")
# environment
A(None,"Packaging and environment (critical): from Qiskit 1.0 the package `qiskit` IS the core library (formerly `qiskit-terra`); in-place upgrade from 0.x is not supported, a fresh virtual environment is required and dependencies on `qiskit-terra` should become `qiskit`. Other runtime requirements: Python >= 3.9 (1.3), `symengine` required (>=0.11), `rustworkx` >= 0.14, `psutil` removed (default `parallel_map` process count changes), QPY dump default version 13 (1.3), Python 3.7 dropped (0.25).",
  [N("1.0/terra-nullius-7ef598626d8118c1.yaml"),N("1.3/py3.9-min-now-c9781484a0eb288e.yaml"),N("1.0/platform-support-f7f693aaf5dec044.yaml"),N("1.0/psutil-dependancy-removed-bf5366f516d92378.yaml"),N("1.0/symengine_1-c907ed541eeb9a02.yaml"),N("1.3/add-qpy-v13-3b22ae33045af6c1.yaml"),N("0.25/drop-python3.7-8689e1fa349a49df.yaml")],"environment",None,
  "Create a new virtual environment and `pip install 'qiskit>=1.0'`; replace `qiskit-terra` requirements with `qiskit`; use Python >= 3.9.")
# namespace
A(None,"Support for extending the `qiskit` / `qiskit.providers` namespaces from external packages was removed in 1.0 (`qiskit/namespace.py` absent). External packages like qiskit-aer legacy namespace plugins (`qiskit.providers.aer`, `qiskit.providers.ibmq`) therefore no longer import.",
  [N("1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml")],"environment",None,
  "Use standalone namespaces (`qiskit_aer`, `qiskit_ibm_provider`).")
# evolved_operator_ansatz module path
A("alias_removal","Module path `qiskit.circuit.library.evolved_operator_ansatz` no longer exists at 1.3.2 (the module file moved to `n_local/evolved_operator_ansatz.py`; `qiskit.circuit.library.__init__` still exposes the n_local submodule as an attribute, so only statement-form `from qiskit.circuit.library.evolved_operator_ansatz import ...` is expected to fail). Found by static namespace diff; undocumented in release notes.",
  ["git diff --stat 0.23.2 1.3.2 -- qiskit/circuit/library/evolved_operator_ansatz.py"],"import",R(["qiskit.circuit.library.evolved_operator_ansatz"]),
  "`from qiskit.circuit.library.evolved_operator_ansatz import EvolvedOperatorAnsatz` -> `from qiskit.circuit.library import EvolvedOperatorAnsatz` (public export).",True,"Replacement path inferred from the public `qiskit.circuit.library` namespace, not from a release note; check it is exported at 1.3.2.")
# rzx qubit_channel_mapping
A("optional_param_removal","`RZXCalibrationBuilder(qubit_channel_mapping=...)` removed (0.45; deprecated 0.22). New `__init__(instruction_schedule_map=None, verbose=True, target=None)` confirmed in 1.3.2 source.",
  [N("0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml")],"call",[T("qiskit.transpiler.passes.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","__init__")],
  "Drop the `qubit_channel_mapping` argument (it had no effect).",False,"",{"keywords":["qubit_channel_mapping"]})
# providers v1 JobV1 etc
A(None,"`QuantumCircuit.from_qasm_str` / `from_qasm_file` now use the Rust-based `qiskit.qasm2` parser (0.25); BasicAer-based/legacy `qiskit.qasm` parser gone. Output for non-conforming inputs can differ.",
  [N("0.25/new-circuit-qasm2-methods-b1a06ee2859e2cce.yaml")],"call",qcm(["from_qasm_str","from_qasm_file"],False),
  "Prefer `qiskit.qasm2.load`/`loads` for control over parsing options.",True,"Behavioural change; no concrete incompatibility enumerated in the note.")
json.dump({"breaking_changes":BCS},open(W+'/bc_final_list.json','w'),indent=1)
print(len(BCS))
