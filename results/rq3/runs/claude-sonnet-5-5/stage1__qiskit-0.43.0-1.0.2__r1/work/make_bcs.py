import json, sys
sys.path.insert(0,'.')
from entries import entries
BCS=[]
N='releasenotes/notes/'
def ents(name, defmod=None, drop=()):
    return [e for e in entries(name, defmod=defmod) if e not in drop]
def T(fqns, member=None, unc=False):
    out=[]
    for f in fqns:
        t={"fqn":f,"member":member}
        if member: t["uncertain"]=bool(unc)
        out.append(t)
    return out
def M(fqns): return T(fqns)
def add(desc, refs, bc_type, ctype, targets=None, adapt="", flag=False, info="", filt=None, modulename=None):
    co={"type":ctype}
    if targets is not None: co["targets"]=targets
    if filt: co["argFilters"]=filt
    if modulename: co["moduleName"]=modulename
    BCS.append({"Id":len(BCS),"Reference":refs,"BC_description":desc,"bc_type":bc_type,
        "Changed_object":co,"Adaptation_method":adapt,"RequireInfo":info,"RequireInfoFlag":flag})
def cls(name, **kw): return ents(name, **kw)
QC=['qiskit.QuantumCircuit','qiskit.circuit.QuantumCircuit','qiskit.circuit.quantumcircuit.QuantumCircuit']
INS=['qiskit.circuit.Instruction','qiskit.circuit.instruction.Instruction']

# ---- removed modules ------------------------------------------------------
def modrm(mods, desc, refs, adapt, flag=False, info="", bc_type=None):
    add(desc, refs, bc_type, "reference", M(mods), adapt, flag, info)

modrm(['qiskit.util'],
 "Qiskit Terra 0.25 / Qiskit 1.0 removed the module qiskit.util (deprecated since Terra 0.17). Verified: qiskit/util.py exists at 0.24.0 and not at 1.0.2. Note qiskit.utils is a different, kept package.",
 [N+"0.25/remove-util-3cd9eae2efc95176.yaml [upgrade]"],
 "Before: from qiskit.util import local_hardware_info  After: from qiskit.utils import local_hardware_info")
modrm(['qiskit.algorithms'],
 "qiskit.algorithms was deprecated in 0.25 (0.44 notes) and removed in 1.0; the primitive-based algorithms live in the standalone qiskit-algorithms package (import root qiskit_algorithms). Legacy QuantumInstance-based algorithms were not migrated. Verified: package absent at 1.0.2.",
 [N+"0.25/deprecate-algorithms-7149dee2da586549.yaml [deprecations]", N+"1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml [upgrade]"],
 "Before: from qiskit.algorithms import VQE  After: pip install qiskit-algorithms; from qiskit_algorithms import VQE (primitive-based classes only; see https://qisk.it/algo_migration for QuantumInstance-based code).")
modrm(['qiskit.opflow'],
 "qiskit.opflow was removed in 1.0 (deprecated since Terra 0.24). Verified: package absent at 1.0.2. The replacement depends on how opflow was used (see the migration guide); no single drop-in.",
 [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml [upgrade_algorithms]","https://qisk.it/opflow_migration"],
 "See the Opflow Migration Guide (https://qisk.it/opflow_migration): typically opflow operators -> qiskit.quantum_info (SparsePauliOp, Operator, Statevector) and primitives.",
 True, "The release note defers to an external migration guide; the correct replacement depends on the opflow classes used and is not given in the repository.")
modrm(['qiskit.utils.quantum_instance','qiskit.utils.backend_utils','qiskit.utils.mitigation','qiskit.utils.measurement_error_mitigation','qiskit.utils.run_circuits'],
 "The legacy execution utility modules qiskit.utils.backend_utils, mitigation, measurement_error_mitigation, run_circuits and quantum_instance were removed in 1.0. Verified: all five files exist at 0.24.0 and are absent at 1.0.2.",
 [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml [upgrade_algorithms]","https://qisk.it/qi_migration"],
 "Replace QuantumInstance-based execution by primitives (qiskit.primitives.Sampler/Estimator or BackendSampler/BackendEstimator); see https://qisk.it/qi_migration.",
 True, "Migration is delegated to an external guide; no one-to-one replacement for utilities like backend_utils.")
add("qiskit.utils.QuantumInstance class (re-exported from qiskit.utils) was removed in 1.0. Verified: class QuantumInstance present at 0.24.0, absent at 1.0.2.",
 [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml [upgrade_algorithms]"],"class_removal","reference",
 M(['qiskit.utils.QuantumInstance','qiskit.utils.quantum_instance.QuantumInstance']),
 "Use primitives (e.g. qiskit.primitives.BackendSampler(backend).run(circuit)) instead of QuantumInstance.execute; see https://qisk.it/qi_migration.",True,"No drop-in replacement; depends on usage.")
modrm(['qiskit.utils.arithmetic','qiskit.utils.circuit_utils','qiskit.utils.entangler_map','qiskit.utils.name_unnamed_args','qiskit.utils.validation','qiskit.utils.algorithm_globals'],
 "Algorithm-oriented helpers in qiskit.utils (arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals) were removed in 1.0. Verified: each module exists at 0.24.0 and is absent at 1.0.2. qiskit.utils.validation / algorithm_globals have counterparts under qiskit_algorithms.utils; the others have no stated replacement.",
 [N+"1.0/remove-algorithm-utils-707648b69af439dc.yaml [upgrade_algorithms]",N+"0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml"],
 "Before: from qiskit.utils import algorithm_globals  After: from qiskit_algorithms.utils import algorithm_globals (validation/algorithm_globals only); no replacement is documented for arithmetic, circuit_utils, entangler_map, name_unnamed_args.",
 True,"No replacement documented for arithmetic/circuit_utils/entangler_map/name_unnamed_args.")
add("algorithm_globals and the names from qiskit.utils.validation were also importable directly from qiskit.utils; those top-level names were removed in 1.0.",
 [N+"1.0/remove-algorithm-utils-707648b69af439dc.yaml"],"alias_removal","reference",
 M(['qiskit.utils.algorithm_globals','qiskit.utils.validation']),
 "Before: from qiskit.utils import algorithm_globals  After: from qiskit_algorithms.utils import algorithm_globals")
modrm(['qiskit.extensions'],
 "qiskit.extensions was removed in 1.0. Its operations (DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate, MCGupDiag) live in qiskit.circuit.library; SingleQubitUnitary, Snapshot and ExtensionError are removed without in-package replacement (SingleQubitUnitary -> UnitaryGate). Verified: package absent at 1.0.2.",
 [N+"1.0/remove-extensions-ce520ba419c93c58.yaml [upgrade_circuits]",N+"0.45/deprecate-extensions-d7ab3fca19962e2e.yaml"],
 "Before: from qiskit.extensions import UnitaryGate  After: from qiskit.circuit.library import UnitaryGate (same for the other listed gates).")
SNAP=['snapshot','squ','diagonal','hamiltonian','isometry','iso','uc','ucrx','ucry','ucrz']
SPEC=['snapshot','squ','ucrx','ucry','ucrz','hamiltonian','isometry']
for m in SNAP:
    pass
add("QuantumCircuit methods snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz were removed in 1.0 together with qiskit.extensions. Verified: def present in 0.24.0 quantumcircuit.py, absent in 1.0.2.",
 [N+"1.0/remove-extensions-ce520ba419c93c58.yaml [upgrade_circuits]"],"method_removal","reference",
 [t for m in SNAP for t in T(QC,m,unc=(m in SPEC))],
 "Append the corresponding instruction instead, e.g. Before: qc.diagonal(d, qubits)  After: from qiskit.circuit.library import Diagonal/DiagonalGate; qc.append(DiagonalGate(d), qubits). Same for qc.hamiltonian -> HamiltonianGate, qc.isometry/iso -> Isometry, qc.uc* -> UCGate/UCRXGate/UCRYGate/UCRZGate, qc.squ -> UnitaryGate; qc.snapshot has no replacement (use Aer save instructions).")
add("Duplicate gate methods on QuantumCircuit were removed in 1.0: cnot, toffoli, fredkin, mct, i. Verified: defs present at 0.24.0, absent at 1.0.2.",
 [N+"1.0/remove-extensions-ce520ba419c93c58.yaml [upgrade_circuits]",N+"0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml"],"method_removal","reference",
 [t for m in ['cnot','toffoli','fredkin','mct','i'] for t in T(QC,m,unc=(m!='i'))],
 "Before: qc.cnot(0,1) / qc.toffoli(0,1,2) / qc.fredkin(0,1,2) / qc.mct([0,1],2) / qc.i(0)  After: qc.cx(0,1) / qc.ccx(0,1,2) / qc.cswap(0,1,2) / qc.mcx([0,1],2) / qc.id(0)")
add("QuantumCircuit.bind_parameters was removed in 1.0 (deprecated in 0.45). Verified: absent at 1.0.2.",
 [N+"1.0/remove-bind-parameters-13da38072c28a881.yaml [upgrade_circuits]"],"method_removal","reference",
 T(QC,'bind_parameters',unc=True),
 "Before: qc.bind_parameters({theta: 1.0})  After: qc.assign_parameters({theta: 1.0})")
add("QuantumCircuit.qasm(), Instruction.qasm() and Register.qasm() (QuantumRegister/ClassicalRegister) were removed in 1.0. Verified: def qasm present at 0.24.0 in quantumcircuit.py, instruction.py, quantumregister.py, classicalregister.py; absent at 1.0.2.",
 [N+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml [upgrade_circuits]",N+"1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_qasm]"],"method_removal","reference",
 T(QC,'qasm',unc=True)+T(INS,'qasm',unc=True)+T(cls('QuantumRegister'),'qasm',unc=True)+T(cls('ClassicalRegister'),'qasm',unc=True),
 "Before: s = qc.qasm()  After: from qiskit import qasm2; s = qasm2.dumps(qc). No replacement for Instruction.qasm()/Register.qasm() on an isolated object.")
add("QuantumCircuit class attributes header and extension_lib were removed in 1.0 (internal details of the old OpenQASM 2 exporter). Verified: extension_lib occurs at 0.24.0 quantumcircuit.py and not at 1.0.2.",
 [N+"1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml [upgrade_circuits]"],"field_removal","read",
 T(QC,'header',unc=False)+T(QC,'extension_lib',unc=True),
 "No replacement; use qiskit.qasm2.dumps(qc) to obtain OpenQASM 2 text.")
modrm(['qiskit.qasm','qiskit.converters.ast_to_dag'],
 "The legacy OpenQASM 2 parser package qiskit.qasm and qiskit.converters.ast_to_dag were removed in 1.0. Verified: qiskit/qasm absent at 1.0.2 (qiskit.qasm2 and qiskit.qasm3 are separate packages and unaffected).",
 [N+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml [upgrade_qasm]"],
 "Before: from qiskit.qasm import Qasm; ast = Qasm(filename=f).parse(); dag = ast_to_dag(ast)  After: from qiskit import QuantumCircuit; from qiskit.converters import circuit_to_dag; dag = circuit_to_dag(QuantumCircuit.from_qasm_file(f))")
add("ast_to_dag was also importable from qiskit.converters; it was removed in 1.0.",
 [N+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],"method_removal","reference",
 M(ents('ast_to_dag')),"Before: ast_to_dag(ast)  After: circuit_to_dag(QuantumCircuit.from_qasm_file(path))")
modrm(['qiskit.tools'],
 "The qiskit.tools package (jupyter, monitor, visualization, events, progressbar, parallel_map) was removed in 1.0. Verified: absent at 1.0.2. parallel_map lives in qiskit.utils.",
 [N+"1.0/remove-tools-2d13fc5ec1f45336.yaml [upgrade_misc]",N+"1.0/remove-ibmq-4bb57a04991da9af.yaml"],
 "Before: from qiskit.tools import parallel_map  After: from qiskit.utils import parallel_map; Before: qiskit.tools.visualization  After: qiskit.visualization. jupyter/monitor have no replacement in Qiskit.")
modrm(['qiskit.test'],
 "qiskit.test (including qiskit.test.mock) is no longer a public module in 1.0. Verified: qiskit/test absent at 1.0.2.",
 [N+"1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml [upgrade_misc]",N+"1.0/remove-ibmq-4bb57a04991da9af.yaml"],
 "No replacement; copy needed test helpers into the client's own test harness. qiskit.test.mock imports -> qiskit.providers.fake_provider (itself reduced; see fake_provider BC).")
add("qiskit.execute / qiskit.execute_function.execute and the execute_function module were removed in 1.0. Verified: qiskit/execute_function.py absent at 1.0.2 and `execute` not in qiskit/__init__.py.",
 [N+"1.0/remove-execute-699e9aca1662c174.yaml [upgrade_misc]"],"method_removal","reference",
 M(['qiskit.execute','qiskit.execute_function','qiskit.execute_function.execute']),
 "Before: job = execute(circuit, backend)  After: from qiskit import transpile; job = backend.run(transpile(circuit, backend)); or BackendSampler(backend).run(circuit)")
add("qiskit.IBMQ alias was removed in 1.0 (deprecated in 0.40). Verified: IBMQ absent from qiskit/__init__.py at 1.0.2.",
 [N+"1.0/remove-ibmq-4bb57a04991da9af.yaml [upgrade_misc]"],"alias_removal","reference",
 M(['qiskit.IBMQ']),"Migrate to qiskit-ibm-provider / qiskit-ibm-runtime (Before: from qiskit import IBMQ  After: from qiskit_ibm_provider import IBMProvider).",True,"Migration refers to an external guide.")
add("qiskit.Aer and importing from qiskit.providers.aer were removed in 1.0 (namespace hook). Use the qiskit_aer package. Verified: qiskit/__init__.py at 0.24.0 contained the Aer lazy loader and the qiskit.providers.aer extend_path hook; both are gone at 1.0.2.",
 [N+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml [upgrade_misc]",N+"1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml"],"alias_removal","reference",
 M(['qiskit.Aer','qiskit.providers.aer']),
 "Before: from qiskit import Aer / from qiskit.providers.aer import AerSimulator  After: from qiskit_aer import Aer / from qiskit_aer import AerSimulator (pip install qiskit-aer)")
add("qiskit.BasicAer and the qiskit.providers.basicaer package (BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy) were removed in 1.0. Replacement is qiskit.providers.basic_provider, or quantum_info Statevector/Operator for the statevector/unitary simulators. Verified: basicaer absent and basic_provider present at 1.0.2.",
 [N+"1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml [upgrade_providers]"],None,"reference",
 M(['qiskit.BasicAer','qiskit.providers.basicaer']),
 "Before: BasicAer.get_backend('qasm_simulator')  After: from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator'). statevector_simulator -> qiskit.quantum_info.Statevector(qc); unitary_simulator -> qiskit.quantum_info.Operator(qc).data")
FAKE=['FakeProvider','FakeProviderForBackendV2','FakeProviderFactory','FakeBackendV2','FakeBackend5QV2','FakeQasmSimulator','FakeJob','FakeQobj','FakeMumbaiFractionalCX','ConfigurableFakeBackend']
import subprocess
def v1v2():
    s=subprocess.run(['git','-C','/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.43.0-1.0.2__r1/library','show','0.24.0:qiskit/providers/fake_provider/backends/__init__.py'],capture_output=True,text=True).stdout
    import re
    return sorted(set(re.findall(r'import (Fake\w+)',s)))
FB=[n for n in v1v2() if n!='FakeCambridgeAlternativeBasis']
add("The qiskit.providers.fake_provider.backends package, the legacy providers and several special fake backends were removed in 1.0 (moved to qiskit_ibm_runtime.fake_provider or superseded by GenericBackendV2): modules backends, fake_provider, fake_backend_v2, fake_job, fake_qobj, utils.configurable_backend. Verified: those modules exist at 0.24.0 and not at 1.0.2.",
 [N+"1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml [upgrade_providers]",N+"1.0/remove-configfake-c009f3d28b4fa12b.yaml"],None,"reference",
 M(['qiskit.providers.fake_provider.backends','qiskit.providers.fake_provider.fake_provider','qiskit.providers.fake_provider.fake_backend_v2','qiskit.providers.fake_provider.fake_job','qiskit.providers.fake_provider.fake_qobj','qiskit.providers.fake_provider.fake_qasm_simulator','qiskit.providers.fake_provider.fake_mumbai_v2','qiskit.providers.fake_provider.utils.configurable_backend']),
 "Before: from qiskit.providers.fake_provider.backends import FakeSherbrooke  After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke")
add("Names removed from the qiskit.providers.fake_provider namespace in 1.0: FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeQasmSimulator, FakeJob, FakeQobj, FakeMumbaiFractionalCX, ConfigurableFakeBackend and all %d named device backends (FakeVigo, FakeSherbrooke, FakeAlmadenV2, ...). Only FakeBackend/FakeQasmBackend/FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and GenericBackendV2 remain. Verified from fake_provider/__init__.py at both tags." % len(FB),
 [N+"1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml [upgrade_providers]",N+"1.0/remove-configfake-c009f3d28b4fa12b.yaml"],"alias_removal","reference",
 M(['qiskit.providers.fake_provider.'+n for n in FAKE+FB]),
 "Before: from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke  After: from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke. Before: FakeBackend5QV2()  After: from qiskit.providers.fake_provider import GenericBackendV2; GenericBackendV2(num_qubits=5) (different generated properties).")
add("convert_to_target defaults changed in 1.0: add_delay False->True and filter_faulty False->True (delay instructions are now added and faulty qubits/gates filtered by default). Verified in backend_compat.py signatures at both tags. This is the add_delay half.",
 [N+"1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml [upgrade_providers]"],"default_value_change","call",
 M(['qiskit.providers.convert_to_target','qiskit.providers.backend_compat.convert_to_target']),
 "Before: convert_to_target(config, props, defs)  After: convert_to_target(config, props, defs, add_delay=False) to keep old behaviour.",
 filt={"omits":[{"name":"add_delay","position":4}]})
add("convert_to_target default filter_faulty changed False->True in 1.0 (see add_delay BC). Verified at both tags.",
 [N+"1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml [upgrade_providers]"],"default_value_change","call",
 M(['qiskit.providers.convert_to_target','qiskit.providers.backend_compat.convert_to_target']),
 "Pass filter_faulty=False explicitly to keep the old behaviour.",
 filt={"omits":[{"name":"filter_faulty","position":5}]})
add("generate_preset_pass_manager default approximation_degree changed None -> 1.0 in 1.0 (no implicit approximation). Verified in transpiler/preset_passmanagers/__init__.py at both tags.",
 [N+"1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml [upgrade_transpiler]"],"default_value_change","call",
 M(ents('generate_preset_pass_manager')),
 "To keep the old behaviour pass approximation_degree=None explicitly.",
 filt={"omits":[{"name":"approximation_degree","position":14}]})
add("Passing None as qargs/cargs to DAGCircuit.apply_operation_back / apply_operation_front is no longer allowed in 1.0 (old code did `tuple(qargs) if qargs is not None else ()`; new signature defaults to ()). Verified in dagcircuit.py at both tags.",
 [N+"1.0/remove-dag-none-be220777dc246803.yaml [upgrade_transpiler]",N+"0.45/dag-deprecate-none-args-e6ef868148da275d.yaml"],None,"call",
 T(cls('DAGCircuit'),'apply_operation_back',unc=True)+T(cls('DAGCircuit'),'apply_operation_front',unc=True),
 "Before: dag.apply_operation_back(op, None, None)  After: dag.apply_operation_back(op, (), ())")
add("PrimitiveJob.submit and PrimitiveJob.wait_for_final_state were removed and PrimitiveJob now inherits BasePrimitiveJob instead of JobV1 (1.0).",
 [N+"1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml"],"method_removal","reference",
 T(['qiskit.primitives.primitive_job.PrimitiveJob'],'submit')+T(['qiskit.primitives.primitive_job.PrimitiveJob'],'wait_for_final_state'),
 "No replacement; jobs are submitted on construction by Sampler/Estimator.run.")
add("Target.aquire_alignment (misspelled) was removed in 1.0 (deprecated in 0.43). Verified: absent at 1.0.2 target.py.",
 [N+"1.0/deprecate_aquire_alignment-28f64480ed838328.yaml [upgrade_transpiler]"],"method_removal","reference",
 T(cls('Target'),'aquire_alignment',unc=True),"Before: target.aquire_alignment  After: target.acquire_alignment")
add("CouplingMap.subgraph was removed in 1.0 (deprecated in 0.20); use CouplingMap.reduce. Verified: `def subgraph` present at 0.24.0 coupling.py only.",
 [N+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml [upgrade]"],"method_removal","reference",
 T(cls('CouplingMap'),'subgraph'),"Before: cmap.subgraph(nodes)  After: cmap.reduce(nodes)",True,"The note does not state whether reduce is a drop-in (return semantic/ordering); not verified against the removed function body.")
add("get_vf2_call_limit in qiskit.transpiler.preset_passmanagers.common was removed in 1.0; use get_vf2_limits. Verified: only get_vf2_limits at 1.0.2.",
 [N+"1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml [upgrade_transpiler]"],"method_removal","reference",
 M(['qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit']),"Use get_vf2_limits (different signature: see common.py).",True,"get_vf2_limits has a different signature and return value; the mapping was not read in detail.")
add("Pass classes removed in 1.0: Unroller, CXDirection, CheckCXDirection, NoiseAdaptiveLayout, CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, BIPMapping. Verified: class absent at 1.0.2 for each.",
 [N+"1.0/remove-deprecated-unroller-4693330708c681e0.yaml",N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",N+"1.0/remove-old-noise-passes-7e157023a04f5f16.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml",N+"0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"],"class_removal","reference",
 M(sum([ents(n) for n in ['Unroller','CXDirection','CheckCXDirection','NoiseAdaptiveLayout','CrosstalkAdaptiveSchedule','LinearFunctionsSynthesis','BIPMapping']],[])),
 "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]); CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection; LinearFunctionsSynthesis -> HighLevelSynthesis; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout; BIPMapping -> external qiskit-bip-mapper plugin; CrosstalkAdaptiveSchedule: no replacement.")
modrm(['qiskit.transpiler.passes.scheduling.calibration_creators','qiskit.transpiler.passes.scheduling.rzx_templates','qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule','qiskit.transpiler.passes.layout.noise_adaptive_layout','qiskit.transpiler.passes.basis.unroller','qiskit.transpiler.passes.utils.cx_direction','qiskit.transpiler.passes.utils.check_cx_direction','qiskit.transpiler.passes.routing.bip_mapping','qiskit.transpiler.passes.routing.algorithms.bip_model'],
 "Transpiler pass modules removed in 1.0. calibration_creators and rzx_templates are removed import paths (RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho and rzx_templates remain importable from qiskit.transpiler.passes). Verified: each file exists at 0.24.0 and is absent at 1.0.2.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_transpiler]",N+"1.0/remove-old-noise-passes-7e157023a04f5f16.yaml"],
 "Before: from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder  After: from qiskit.transpiler.passes import RZXCalibrationBuilder")
modrm(['qiskit.transpiler.fencedobjs','qiskit.transpiler.runningpassmanager'],
 "qiskit.transpiler.fencedobjs and qiskit.transpiler.runningpassmanager (FlowController, FlowControllerLinear, ConditionalController, DoWhileController, RunningPassManager, FencedObject*) were removed in 1.0. Flow controllers are now in qiskit.passmanager.flow_controllers (ConditionalController, DoWhileController, FlowControllerLinear) with a different construction API. Verified: modules absent at 1.0.2.",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml [upgrade_transpiler]",N+"0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"],
 "Before: from qiskit.transpiler.runningpassmanager import ConditionalController  After: from qiskit.passmanager import ConditionalController (and pass all tasks to the constructor).")
add("PassManager.append/replace no longer accept max_iteration or the flow-controller keyword arguments (condition, do_while, ...); the controllers must be instantiated explicitly (1.0). Verified: append(passes, max_iteration, **flow_controller_conditions) at 0.24.0 vs append(passes) at 1.0.2. Also PassManager.passes() / StagedPassManager.passes() were removed (use pm.to_flow_controller().tasks).",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml [upgrade_transpiler]"],"optional_param_removal","call",
 T(['qiskit.transpiler.PassManager','qiskit.transpiler.passmanager.PassManager','qiskit.transpiler.StagedPassManager','qiskit.transpiler.passmanager.StagedPassManager'],'append')+T(['qiskit.transpiler.PassManager','qiskit.transpiler.passmanager.PassManager'],'replace'),
 "Before: pm.append(my_pass, condition=cond, do_while=dw)  After: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))")
add("PassManager.passes() and StagedPassManager.passes() were removed in 1.0.",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml [upgrade_transpiler]"],"method_removal","reference",
 T(['qiskit.transpiler.PassManager','qiskit.transpiler.passmanager.PassManager','qiskit.transpiler.StagedPassManager','qiskit.transpiler.passmanager.StagedPassManager'],'passes'),
 "Before: pm.passes()  After: pm.to_flow_controller().tasks")
modrm(['qiskit.transpiler.synthesis'],
 "qiskit.transpiler.synthesis (aqc, graysynth, cnot_synth) was removed in 1.0: aqc -> qiskit.synthesis.unitary.aqc; AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin; graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh. Verified: package absent at 1.0.2.",
 [N+"1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml [upgrade_transpiler]"],
 "Before: from qiskit.transpiler.synthesis import graysynth  After: from qiskit.synthesis import synth_cnot_phase_aam",
 True,"graysynth/cnot_synth replacements may have different signatures; not compared.")
modrm(['qiskit.quantum_info.synthesis'],
 "qiskit.quantum_info.synthesis was removed in 1.0. OneQubitEulerDecomposer -> qiskit.synthesis (one_qubit); TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose -> qiskit.synthesis (two_qubits); decompose_clifford -> synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full; cnot_rxx_decompose removed. Verified: module absent at 1.0.2.",
 [N+"1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml [upgrade_quantum_info]",N+"1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"],
 "Before: from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer  After: from qiskit.synthesis import OneQubitEulerDecomposer")
add("decompose_clifford, decompose_cnotdihedral and cnot_rxx_decompose were removed in 1.0 (also from qiskit.quantum_info top-level).",
 [N+"1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",N+"1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml"],"method_removal","reference",
 M(ents('decompose_clifford')+ents('decompose_cnotdihedral')+ents('cnot_rxx_decompose')),
 "decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full; cnot_rxx_decompose has no replacement.")
add("PauliTable, StabilizerTable, random_pauli_table and random_stabilizer_table were removed in 1.0 (PauliList / random_pauli_list replace them). Verified: classes/functions absent at 1.0.2.",
 [N+"0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",N+"0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],"class_removal","reference",
 M(sum([ents(n) for n in ['PauliTable','StabilizerTable','random_pauli_table','random_stabilizer_table']],[])+['qiskit.quantum_info.operators.symplectic.pauli_table','qiskit.quantum_info.operators.symplectic.stabilizer_table']),
 "Before: PauliTable.from_labels(['XX'])  After: PauliList(['XX']); random_pauli_table(n) / random_stabilizer_table(n) -> random_pauli_list(n)")
add("pauli_basis no longer accepts the pauli_list argument (1.0). Verified signature pauli_basis(num_qubits, weight=False, pauli_list=None) -> pauli_basis(num_qubits, weight=False).",
 [N+"0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],"optional_param_removal","call",
 M(ents('pauli_basis')),"Drop pauli_list=...; the result is always a PauliList.",
 filt={"keywords":["pauli_list"]})
add("Pauli constructor lost the separate z, x arrays (second positional x and keyword z) and the label keyword in 1.0. Verified: Pauli.__init__(self, data=None, x=None, *, z=None, label=None) at 0.24.0, Pauli.__init__(self, data=None) at 1.0.2.",
 [N+"0.45/remove_8070-09b64e3a2aca1c2d.yaml [upgrade]"],"optional_param_removal","call",
 T(ents('Pauli'),'__init__'),
 "Before: Pauli(z, x) / Pauli(z=z, x=x) / Pauli(label='XYZ')  After: Pauli((z, x)) / Pauli((z, x, phase)) / Pauli('XYZ')")
modrm(['qiskit.quantum_info.operators.pauli'],
 "Importing from qiskit.quantum_info.operators.pauli was removed in 1.0 (deprecated 0.21). Verified: module absent at 1.0.2 (symplectic.pauli is the real module).",
 [N+"0.45/remove_8070-09b64e3a2aca1c2d.yaml [upgrade]"],"Before: from qiskit.quantum_info.operators.pauli import Pauli  After: from qiskit.quantum_info import Pauli")
add("process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to their marked types (1.0). Behaviour change behind an unchanged signature.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_quantum_info]"],None,"call",
 M(ents('process_fidelity')+ents('average_gate_fidelity')+ents('gate_error',defmod='qiskit.quantum_info.operators.measures')+ents('diamond_norm')),
 "Convert inputs yourself first, e.g. process_fidelity(Operator(channel), Operator(target)) / pass QuantumChannel or Operator objects directly.")
add("Using a PauliList as an observable in Estimator.run is no longer supported in 1.0; convert it with SparsePauliOp(pauli_list). Behaviour change.",
 [N+"1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml [upgrade_quantum_info]"],None,"call",
 T(['qiskit.primitives.Estimator','qiskit.primitives.BaseEstimator','qiskit.primitives.BackendEstimator'],'run',unc=False),
 "Before: estimator.run(circuits, pauli_list)  After: estimator.run(circuits, SparsePauliOp(pauli_list))",True,"Cannot be located precisely: affected calls pass a PauliList argument whose type the locator cannot see; matches are all Estimator.run calls. Source of the classes not re-verified.")
add("Clifford.__getitem__ / __setitem__ (clifford[i]) were removed in 1.0; index clifford.tableau instead.",
 [N+"1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml [upgrade_quantum_info]"],"method_removal","environment",None,
 "Before: cliff[i]  After: cliff.tableau[i]",True,"Subscript use of a Clifford instance is not expressible as a locator pattern; recorded only. Verified: __getitem__/__setitem__ defs present at 0.24.0, absent at 1.0.2.")
add("qiskit.circuit.qpy_serialization was removed in 1.0 (use qiskit.qpy). Verified: module absent.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_qpy]"],None,"reference",M(['qiskit.circuit.qpy_serialization']),
 "Before: from qiskit.circuit.qpy_serialization import dump, load  After: from qiskit.qpy import dump, load")
add("qpy.dump no longer accepts the circuits keyword (alias of programs; removed in 1.0). Verified: @deprecate_arg('circuits', new_alias='programs') present at 0.24.0, gone at 1.0.2.",
 [N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml [upgrade]"],"optional_param_removal","call",
 M(['qiskit.qpy.dump','qiskit.qpy.interface.dump']),"Before: qpy.dump(circuits=qc, file_obj=f)  After: qpy.dump(programs=qc, file_obj=f)",
 filt={"keywords":["circuits"]})
add("InstructionSet.__init__ lost circuit_cregs (use resource_requester) in 1.0. Verified at both tags.",
 [N+"0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml [upgrade]"],"optional_param_removal","call",
 T(cls('InstructionSet'),'__init__'),"Pass resource_requester=<callable> instead; see the release note example.")
add("The internal drawer classes MatplotlibDrawer and QCircuitImage lost the layout, global_phase, qregs and cregs constructor arguments in 1.0 (inferred from the circuit). Verified: arguments present in both __init__ at 0.24.0, absent at 1.0.2. (TextDrawing already lost them in 0.24.0, before the range.)",
 [N+"0.25/remove-deprecated-mpl-drawer-9d6eaa40d5a86777.yaml [upgrade]",N+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml [upgrade]"],"optional_param_removal","call",
 T(['qiskit.visualization.circuit.matplotlib.MatplotlibDrawer','qiskit.visualization.circuit.latex.QCircuitImage'],'__init__'),
 "Remove layout=, global_phase=, qregs=, cregs= arguments; they are derived from the circuit.")
add("qiskit.visualization.pulse (SchedStyle, PulseStyle, matplotlib.EventsOutputChannels/WaveformDrawer/ScheduleDrawer, interpolation.interp1d/step_wise) was removed in 1.0 (deprecated 0.40). Verified: package absent at 1.0.2. Use qiskit.visualization.pulse_drawer.",
 [N+"1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml [upgrade_visualization]"],None,"reference",M(['qiskit.visualization.pulse']),
 "Before: from qiskit.visualization.pulse import ...  After: from qiskit.visualization import pulse_drawer",True,"Old-class to new-interface mapping is not one-to-one; the note only names pulse_drawer.")
add("plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec and plot_state_qsphere lost the rho keyword (replaced by state) in 1.0. Verified: rho=None present in signatures at 0.24.0, absent at 1.0.2.",
 [N+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml [upgrade]"],"optional_param_removal","call",
 M(sum([ents(n) for n in ['plot_state_hinton','plot_bloch_multivector','plot_state_city','plot_state_paulivec','plot_state_qsphere']],[])),
 "Before: plot_state_city(rho=dm)  After: plot_state_city(state=dm) or plot_state_city(dm)",filt={"keywords":["rho"]})
modrm(['qiskit.scheduler.utils','qiskit.visualization.qcstyle'],
 "qiskit.scheduler.utils (format_meas_map, measure, measure_all) and qiskit.visualization.qcstyle were removed in 1.0. Verified: both modules absent at 1.0.2. Moves: scheduler.utils.format_meas_map -> qiskit.pulse.utils.format_meas_map; measure/measure_all -> qiskit.pulse.macros.measure/measure_all; visualization.qcstyle -> qiskit.visualization.circuit.qcstyle.",
 [N+"0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml",N+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",N+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml"],
 "Before: from qiskit.scheduler.utils import measure  After: from qiskit.pulse.macros import measure")
add("num_to_latex_ket and numbers_to_latex_terms in qiskit.visualization.state_visualization were removed in 1.0. Verified absent at 1.0.2.",
 [N+"1.0/fix_11143-d32a262538873a9d.yaml [upgrade_visualization]"],"method_removal","reference",
 M(ents('num_to_latex_ket')+ents('numbers_to_latex_terms')),"Use sympy nsimplify and latex.")
add("plot_histogram no longer accepts a QuasiDistribution, ProbDistribution or distribution dict as data in 1.0; use plot_distribution. Behaviour change behind an unchanged signature.",
 [N+"1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml [upgrade_visualization]"],None,"call",
 M(ents('plot_histogram')),"Before: plot_histogram(quasi_dist)  After: plot_distribution(quasi_dist)",True,"Whether a call passes a quasi-distribution cannot be decided by locator; matches are all plot_histogram calls.")
add("The default matplotlib circuit drawer style changed from 'default' (the old iqx look) to 'iqp' in 1.0; the old default is available as style='clifford'. Verified in qcstyle.py/circuit_visualization.py at both tags (0.24.0 style_name='default'; 1.0.2 doc: 'iqp' default). Affects circuit_drawer / QuantumCircuit.draw output with mpl and no style.",
 [N+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml [upgrade_visualization]",N+"0.45/change-mpl-default-55c19d84713f276c.yaml"],None,"call",
 M(ents('circuit_drawer'))+T(QC,'draw'),
 "To keep the old look pass style='clifford'.",False,"")
add("qiskit.visualization.timeline QiskitTimelineStyle key link_interval_dt was renamed link_interval_percent (removed 1.0). Verified: key present in stylesheet.py at 0.24.0 only. A dict key is not locatable.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_visualization]"],None,"environment",None,
 "Use link_interval_percent.",True,"Style dictionary keys are not locatable by AST patterns; recorded only.")
add("InstructionDurations.get no longer accepts Qubit objects for qubits (only int indices) in 1.0. Verified signature qubits: Union[int, List[int], Qubit, List[Qubit]] -> int | list[int].",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml [upgrade]"],"attribute_type_change","call",
 T(ents('InstructionDurations'),'get',unc=False),"Before: durations.get('cx', [qc.qubits[0]])  After: durations.get('cx', [0])")
add("PulseBackendConfiguration.control lost the channel argument in 1.0 (use qubits). Verified: control(self, qubits=None, channel=None) -> control(self, qubits=None).",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml [upgrade]"],"optional_param_removal","call",
 T(ents('PulseBackendConfiguration'),'control'),"Use the qubits argument instead of channel.",filt=None)
add("qiskit.qobj.Qobj class was removed in 1.0; use QasmQobj or PulseQobj. Verified: class Qobj absent at 1.0.2.",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml [upgrade]"],"class_removal","reference",M(['qiskit.qobj.Qobj']),
 "Before: Qobj(...)  After: QasmQobj(...) or PulseQobj(...)")
add("RZXCalibrationBuilder lost the qubit_channel_mapping argument in 1.0. Verified: parameter absent at 1.0.2 rzx_builder.py.",
 [N+"0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml [upgrade]"],"optional_param_removal","call",
 T(ents('RZXCalibrationBuilder'),'__init__'),"Remove the argument; it was already ignored.",filt={"keywords":["qubit_channel_mapping"]})
add("InstructionToQobjConverter and QobjToInstructionConverter lost their public convert_* / bind_pulse methods (now protected, reached through __call__) in 1.0.",
 [N+"1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml [upgrade_pulse]"],"method_removal","reference",
 [t for c in ['qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter','qiskit.qobj.converters.InstructionToQobjConverter'] for m in ['convert_acquire','convert_bundled_acquires','convert_set_frequency','convert_shift_frequency','convert_set_phase','convert_shift_phase','convert_delay','convert_play','convert_snapshot'] for t in T([c],m)]+
 [t for c in ['qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter','qiskit.qobj.converters.QobjToInstructionConverter'] for m in ['convert_acquire','convert_set_phase','convert_shift_phase','convert_set_frequency','convert_shift_frequency','convert_delay','bind_pulse','convert_parametric','convert_snapshot'] for t in T([c],m)],
 "Call the converter object itself: converter(shift, instruction) instead of converter.convert_x(shift, instruction).")
add("qiskit.pulse.library.ParametricPulse and subclasses (and module parametric_pulses), the discrete pulse library qiskit.pulse.library.discrete, and qiskit.pulse.instructions.Call were removed in 1.0. Use SymbolicPulse (and its library: Gaussian, Drag, ...) and pulse.builder.call. Verified: modules/classes absent at 1.0.2.",
 [N+"1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",N+"1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml",N+"1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"],"class_removal","reference",
 M(ents('ParametricPulse')+ents('Call')+['qiskit.pulse.library.discrete','qiskit.pulse.library.parametric_pulses','qiskit.pulse.instructions.call']),
 "ParametricPulse subclass -> SymbolicPulse equivalent (e.g. Gaussian); discrete pulses -> their SymbolicPulse counterparts; Call -> no replacement (use pulse.call in a builder context with a Schedule).",True,"The mapping from each discrete pulse to its SymbolicPulse counterpart is deferred to the 0.46 release notes, not in the repository tree at these tags.")
add("qiskit.pulse.builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings were removed in 1.0. Verified: defs present at 0.24.0, absent at 1.0.2.",
 [N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml [upgrade]"],"method_removal","reference",
 M(sum([ents(n,defmod='qiskit.pulse.builder') for n in ['call_gate','cx','u1','u2','u3','x','active_transpiler_settings','active_circuit_scheduler_settings','transpiler_settings','circuit_scheduler_settings']],[])),
 "Build a Schedule from the circuit first: sched = schedule(transpile(qc, backend), backend); with pulse.build(backend) as s: pulse.call(sched).")
add("pulse.builder.build lost default_transpiler_settings and default_circuit_scheduler_settings in 1.0. Verified signature at both tags.",
 [N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml [upgrade]"],"optional_param_removal","call",
 M(['qiskit.pulse.builder.build','qiskit.pulse.build']),"Drop the two arguments.")
add("ScheduleBlock.scoped_parameters and search_parameters were removed in 1.0. Use ScheduleBlock.parameters and iterate references. Verified: defs present at 0.24.0, absent at 1.0.2.",
 [N+"1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml [upgrade]","https://github.com/Qiskit/qiskit/issues/11654"],"method_removal","reference",
 T(ents('ScheduleBlock'),'scoped_parameters',unc=True)+T(ents('ScheduleBlock'),'search_parameters',unc=True),
 "Before: block.scoped_parameters()  After: block.parameters (and block.references to separate subroutine scopes)")
add("to_dict methods of AlignmentKind, AlignEquispaced and AlignFunc were removed in 1.0. Verified: three defs at 0.24.0, none at 1.0.2.",
 [N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml [upgrade]"],"method_removal","reference",
 T(ents('AlignmentKind')+ents('AlignEquispaced')+ents('AlignFunc'),'to_dict',unc=True),"No replacement stated.",True,"No replacement documented.")
add("SuzukiTrotter(order=odd) now raises instead of warning in 1.0. Verified: 0.24.0 used a deprecate-arg predicate (order % 2 == 1 warns), 1.0.2 raises ValueError.",
 [N+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml [upgrade]"],None,"call",T(ents('SuzukiTrotter'),'__init__'),
 "Pass an even order (default is 2).")
add("Gate classes backing the standard gates became singletons in 1.0: Measure and Reset and ~30 standard gates are immutable; setting label/duration/unit/condition (and ctrl_state) after creation raises; type(XGate()) is XGate no longer holds. Not locatable per class without an exhaustive writer enumeration.",
 [N+"0.45/singletons-83782de8bd062cbc.yaml [upgrade]",N+"1.0/singletonize-instructions-78723f68cd0ac03f.yaml [upgrade_circuits]"],"attribute_type_change","environment",None,
 "Before: g = XGate(); g.label = 'a'  After: g = XGate(label='a')  or  g = XGate().to_mutable(); g.label = 'a'",True,"A locator for attribute writes would need every singleton gate class and its entry points; not enumerated, recorded only. The exact set of gate classes comes from the 0.45 singletons note list.")
add("Bit.register and Bit.index were removed in 1.0 (use QuantumCircuit.find_bit). Verified: defs present at 0.24.0 bit.py, absent at 1.0.2.",
 [N+"1.0/fixes_10744-83e5f33f5db74a22.yaml [upgrade_circuits]"],"field_removal","read",
 T(['qiskit.circuit.Bit','qiskit.circuit.bit.Bit','qiskit.circuit.Qubit','qiskit.circuit.Clbit','qiskit.circuit.quantumregister.Qubit','qiskit.circuit.classicalregister.Clbit'],'register')+T(['qiskit.circuit.Bit','qiskit.circuit.bit.Bit','qiskit.circuit.Qubit','qiskit.circuit.Clbit','qiskit.circuit.quantumregister.Qubit','qiskit.circuit.classicalregister.Clbit'],'index'),
 "Before: qubit.index / qubit.register  After: info = qc.find_bit(qubit); info.index / info.registers")
add("Register.name_format was removed in 1.0. Verified: present at 0.24.0 register.py only.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_circuits]"],"field_removal","read",
 T(['qiskit.circuit.register.Register','qiskit.circuit.Register','qiskit.circuit.QuantumRegister','qiskit.circuit.ClassicalRegister'],'name_format'),"No restriction on names; the former regex was [a-z][a-zA-Z0-9_]*.")
add("IntegerComparator.num_ancilla_qubits and PolynomialPauliRotations.num_ancilla_qubits were removed in 1.0 (use num_ancillas). Verified: occurrences present at 0.24.0, absent at 1.0.2.",
 [N+"1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",N+"0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"],"field_removal","read",
 T(ents('IntegerComparator')+ents('PolynomialPauliRotations'),'num_ancilla_qubits',unc=True),"Before: obj.num_ancilla_qubits  After: obj.num_ancillas")
add("QuantumCircuit.metadata can no longer be set to None in 1.0; set {} instead. Behaviour change behind a property.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_circuits]"],None,"write",T(QC,'metadata'),
 "Before: qc.metadata = None  After: qc.metadata = {}",True,"Locator matches all writes to .metadata; the None value cannot be filtered.")
add("Importing Int1, Int2, BooleanExpression and classical_function from qiskit.circuit (served by a deprecated module __getattr__ at 0.24.0) was disabled in 1.0; import from qiskit.circuit.classicalfunction (needs tweedledum). The release note calls the class BooleanFunction, but the source name is BooleanExpression (_DEPRECATED_NAMES in qiskit/circuit/__init__.py at 0.24.0; no __getattr__ at 1.0.2); the source name is used.",
 [N+"1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml [upgrade_circuits]"],"alias_removal","reference",
 M(['qiskit.circuit.Int1','qiskit.circuit.Int2','qiskit.circuit.BooleanExpression','qiskit.circuit.classical_function']),
 "Before: from qiskit.circuit import classical_function  After: from qiskit.circuit.classicalfunction import classical_function")
add("qiskit.__qiskit_version__ was removed in 1.0; use qiskit.__version__. Verified: absent from qiskit/__init__.py at 1.0.2.",
 [N+"1.0/__qiskit_version__11305-bcf134513641462b.yaml [upgrade_misc]"],"field_removal","reference",M(['qiskit.__qiskit_version__']),
 "Before: qiskit.__qiskit_version__['qiskit']  After: qiskit.__version__")
add("The decorator qiskit.utils.deprecation.deprecate_function was reported removed by a release note, but `def deprecate_function` is still present at 1.0.2 (qiskit/utils/deprecation.py line 279). Not a break; recorded so the stale note is not acted on.",
 [N+"0.45/remove_deprecated_functionality-13b33f9dfa7d690a.yaml"," qiskit/utils/deprecation.py @1.0.2"],None,"environment",None,
 "No change needed.",True,"Release note claims removal; source at 1.0.2 still defines it. Dropped as a locatable BC for lack of confirmation.")
add("transpile() no longer broadcasts lists of per-circuit argument values (e.g. coupling_map=[...] for a list of circuits) in 1.0. Behaviour change behind an unchanged signature; a list of circuits as the first argument still works.",
 [N+"0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml [upgrade]"],None,"call",M(ents('transpile')),
 "Before: transpile([qc]*3, coupling_map=[cm1, cm2, cm3])  After: [transpile(qc, coupling_map=cm) for cm in (cm1, cm2, cm3)]")
add("The TwoQubitBasisDecomposer instance call dropped the deprecated target keyword alias for unitary (1.0). Instance calls are not expressible as locator patterns.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_transpiler]"],"optional_param_removal","environment",None,
 "Before: decomposer(target=u)  After: decomposer(u) or decomposer(unitary=u)",True,"Calling an instance as a function is not locatable; recorded only.")
add("QuantumCircuit.from_qasm_str/from_qasm_file now use the Rust parser (0.25) and the OpenQASM 3 exporter output changed (fewer register aliases); transpiler/sabre/pass-manager default changes (Sabre at level 1 for control flow, RemoveResetInZeroState disabled, VF2 trial limits, 'default' plugin name reserved); ParameterExpression binding values in assign_parameters; Clifford.from_circuit recursion; ControlledGate definition differences; QPY emitted version raised to 11. Behavioural changes without a callable API change; recorded only.",
 [N+"0.25/new-circuit-qasm2-methods-b1a06ee2859e2cce.yaml",N+"0.25/qasm3-alias-refactor-3389bfce3e29e4cf.yaml",N+"0.25/sabre-ctrl-flow-o1-431cd25a19adbcdc.yaml",N+"0.45/keep-initial-resets-a5f75cb16c8edb57.yaml",N+"0.25/preset-pm-vf2-max-trials-958bb8a36fff472f.yaml",N+"0.45/default-reserved-plugin-name-3825c2000a579e38.yaml",N+"0.25/circuit-assign-parameter-to-concrete-value-7cad75c97183257f.yaml",N+"1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml"],None,"environment",None,
 "Review results of transpilation/export when moving; no code change is prescribed by the notes.",True,"Pure behavioural/result changes; no API to locate.")
add("Environment requirements changed: Python >=3.8 (3.7 dropped in 0.25; python_requires '>=3.7' at 0.24.0, requires-python '>=3.8' at 1.0.2); symengine is a hard requirement (>=0.11); rustworkx>=0.14.0; psutil dependency removed (default parallel process count may change); graphviz now needed for plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout; bip-mapper and toqm extras removed; Python 3.12/Rust MSRV changes for source builds.",
 [N+"0.25/drop-python3.7-8689e1fa349a49df.yaml",N+"1.0/platform-support-f7f693aaf5dec044.yaml",N+"1.0/symengine_1-c907ed541eeb9a02.yaml",N+"1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml",N+"1.0/psutil-dependancy-removed-bf5366f516d92378.yaml",N+"0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml",N+"0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml"],None,"environment",None,
 "Upgrade Python to >=3.8, install symengine>=0.11 and rustworkx>=0.14.0.",False,"")
add("QuantumCircuit limited to 2^32 qubits and clbits (bit interning), and SymbolicPulse validation now runs in __init__ and can be disabled via SymbolicPulse.disable_validation; recorded only.",
 [N+"1.0/bit-interning-35da0aaa76aa7fc5.yaml",N+"1.0/symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml"],None,"environment",None,"No code change prescribed.",True,"No API to locate.")

# unique-target hygiene: drop duplicate target dicts
for b in BCS:
    t=b["Changed_object"].get("targets")
    if t is not None:
        seen=set(); out=[]
        for x in t:
            k=(x["fqn"],x.get("member"))
            if k in seen: continue
            seen.add(k); out.append(x)
        b["Changed_object"]["targets"]=out
json.dump({"breaking_changes":BCS},open('bc_final_list.json','w'),indent=1)
print(len(BCS))
