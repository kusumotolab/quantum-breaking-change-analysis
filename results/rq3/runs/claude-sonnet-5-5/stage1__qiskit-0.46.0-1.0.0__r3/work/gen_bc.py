import json
W='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.46.0-1.0.0__r3/work/'
RN='releasenotes/notes/1.0/'
bcs=[]
def add(desc,refs,bc_type,ctype,targets=None,adapt='',req='',argf=None,module=None):
    co={'type':ctype}
    if targets is not None: co['targets']=targets
    if argf: co['argFilters']=argf
    if module: co['moduleName']=module
    bcs.append({'Id':len(bcs),'Reference':refs,'BC_description':desc,'bc_type':bc_type,
      'Changed_object':co,'Adaptation_method':adapt,'RequireInfo':req,'RequireInfoFlag':bool(req)})
def T(*fqns): return [{'fqn':f,'member':None} for f in fqns]
SPEC={'bind_parameters','aquire_alignment','scoped_parameters','search_parameters','num_ancilla_qubits','extension_lib','snapshot','squ','hamiltonian','isometry','ucrx','ucry','ucrz','toffoli','fredkin','wait_for_final_state','name_format','apply_operation_back','apply_operation_front','convert_acquire','convert_bundled_acquires','convert_set_frequency','convert_shift_frequency','convert_set_phase','convert_shift_phase','convert_play','convert_snapshot','bind_pulse','convert_parametric'}
def M(fqns,members): return [{'fqn':f,'member':m,'uncertain':m in SPEC} for f in fqns for m in members]
QC=['qiskit.QuantumCircuit','qiskit.circuit.QuantumCircuit','qiskit.circuit.quantumcircuit.QuantumCircuit']
def ref(*notes): return [RN+n for n in notes]

add("Qiskit 1.0.0 removed the `qiskit.algorithms` module (deprecated in 0.44); the primitive-based algorithms live in the standalone `qiskit_algorithms` package.",
 ref('remove-qiskit-algorithms-a43541fe24b72208.yaml')+['git: qiskit/algorithms present at 0.46.0, absent at 1.0.0'],None,'reference',T('qiskit.algorithms'),
 "Before: `from qiskit.algorithms import VQE`  After: `pip install qiskit-algorithms` then `from qiskit_algorithms import VQE` (the release note names the package `qiskit_algorithms` but gives no per-class mapping or API-compatibility statement).",
 "Notes give the replacement package only; per-class signature compatibility of qiskit_algorithms vs the removed classes was not checked.")
add("Qiskit 1.0.0 removed the `qiskit.opflow` module (deprecated in 0.44).",
 ref('remove-opflow-qi-utils-3debd943c65b17da.yaml')+['https://qisk.it/opflow_migration','git: qiskit/opflow present at 0.46.0, absent at 1.0.0'],None,'reference',T('qiskit.opflow'),
 "See the Opflow Migration Guide (https://qisk.it/opflow_migration); the replacement depends on how opflow was used (e.g. quantum_info operators / primitives).",
 "External migration guide not fetched in this stage; no concrete Before->After taken from the repository.")
add("Qiskit 1.0.0 removed `qiskit.utils.QuantumInstance` and the modules `qiskit.utils.backend_utils`, `qiskit.utils.mitigation`, `qiskit.utils.measurement_error_mitigation`, `qiskit.utils.run_circuits` (deprecated in 0.44); functionality is superseded by primitives. The names `has_ibmq`/`has_aer` (from backend_utils) go with them.",
 ref('remove-opflow-qi-utils-3debd943c65b17da.yaml')+['https://qisk.it/qi_migration','git: qiskit/utils/{quantum_instance,backend_utils,measurement_error_mitigation,run_circuits}.py and qiskit/utils/mitigation present at 0.46.0, absent at 1.0.0'],'class_removal','reference',
 T('qiskit.utils.QuantumInstance','qiskit.utils.quantum_instance','qiskit.utils.backend_utils','qiskit.utils.has_ibmq','qiskit.utils.has_aer','qiskit.utils.mitigation','qiskit.utils.measurement_error_mitigation','qiskit.utils.run_circuits'),
 "Replace QuantumInstance-based execution with primitives (Sampler/Estimator) per https://qisk.it/qi_migration.",
 "Migration is client-specific and documented only in an external guide that was not fetched.")
add("Qiskit 1.0.0 removed algorithm-support utilities from `qiskit.utils`: `qiskit.utils.arithmetic`, `circuit_utils`, `entangler_map`, `name_unnamed_args`, `validation`, `algorithm_globals`, and the re-exported names `summarize_circuits`, `get_entangler_map`, `validate_entangler_map`, `name_args`, `algorithm_globals`. validation and algorithm_globals moved to `qiskit_algorithms.utils`.",
 ref('remove-algorithm-utils-707648b69af439dc.yaml')+['git diff 0.46.0 1.0.0 -- qiskit/utils/__init__.py (re-exports removed)'],'alias_removal','reference',
 T('qiskit.utils.arithmetic','qiskit.utils.circuit_utils','qiskit.utils.entangler_map','qiskit.utils.name_unnamed_args','qiskit.utils.validation','qiskit.utils.algorithm_globals','qiskit.utils.summarize_circuits','qiskit.utils.get_entangler_map','qiskit.utils.validate_entangler_map','qiskit.utils.name_args'),
 "Before: `from qiskit.utils import algorithm_globals`  After: `from qiskit_algorithms.utils import algorithm_globals` (validation and algorithm_globals only). The other utilities have no replacement.",
 "No replacement is documented for arithmetic/circuit_utils/entangler_map/name_unnamed_args helpers.")
add("Qiskit 1.0.0 removed the `qiskit.extensions` module (deprecated in 0.46). `DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate` are available from `qiskit.circuit.library`; `SingleQubitUnitary` (use UnitaryGate), `Snapshot` and `ExtensionError` are gone.",
 ref('remove-extensions-ce520ba419c93c58.yaml')+['git: qiskit/extensions present at 0.46.0, absent at 1.0.0'],None,'reference',T('qiskit.extensions'),
 "Before: `from qiskit.extensions import UnitaryGate`  After: `from qiskit.circuit.library import UnitaryGate` (same for the other listed gates). SingleQubitUnitary -> UnitaryGate.")
# QuantumCircuit methods
add("Qiskit 1.0.0 removed the `QuantumCircuit` extension methods `snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz` that were attached from `qiskit.extensions`.",
 ref('remove-extensions-ce520ba419c93c58.yaml')+['git: def snapshot/squ/diagonal/hamiltonian/iso/uc/ucrx/ucry/ucrz and `QuantumCircuit.isometry = QuantumCircuit.iso` in quantumcircuit.py at 0.46.0 (L5561), absent at 1.0.0'],'method_removal','reference',
 M(QC,['snapshot','squ','diagonal','hamiltonian','isometry','iso','uc','ucrx','ucry','ucrz']),
 "Append the instruction instead: `qc.append(UnitaryGate(m), [0])`, `qc.append(Isometry(iso, 0, 0), qubits)`, `qc.append(Diagonal-style DiagonalGate(diag), qubits)` etc., importing the gate from `qiskit.circuit.library`.")
add("Qiskit 1.0.0 removed the duplicated `QuantumCircuit` methods `cnot, toffoli, fredkin, mct, i`.",
 ref('remove-extensions-ce520ba419c93c58.yaml')+['git: def cnot/toffoli/fredkin/mct/i in quantumcircuit.py at 0.46.0, absent at 1.0.0'],'method_removal','reference',
 M(QC,['cnot','toffoli','fredkin','mct','i']),
 "Before: `qc.cnot(0,1)`  After: `qc.cx(0,1)`; toffoli -> ccx; fredkin -> cswap; mct -> mcx; i -> id.")
add("Qiskit 1.0.0 removed `QuantumCircuit.bind_parameters` (deprecated in 0.45).",
 ref('remove-bind-parameters-13da38072c28a881.yaml')+['git: def bind_parameters in quantumcircuit.py at 0.46.0, absent at 1.0.0'],'method_removal','reference',
 M(QC,['bind_parameters']),"Before: `qc.bind_parameters(values)`  After: `qc.assign_parameters(values)` (exists at 1.0.0; drop-in with defaults).")
add("Qiskit 1.0.0 removed the OpenQASM 2 export methods `QuantumCircuit.qasm()`, `Instruction.qasm()`, `QuantumRegister.qasm()`, `ClassicalRegister.qasm()`.",
 ref('remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml','deprecate-circuit-qasm-e5bbad027388e3f2.yaml','rollup-removals-ce8326ea90c0ad99.yaml')+['git: def qasm in circuit/quantumcircuit.py, instruction.py, register.py at 0.46.0, absent at 1.0.0'],'method_removal','reference',
 M(QC+['qiskit.circuit.Instruction','qiskit.circuit.instruction.Instruction','qiskit.circuit.QuantumRegister','qiskit.circuit.quantumregister.QuantumRegister','qiskit.QuantumRegister','qiskit.circuit.ClassicalRegister','qiskit.circuit.classicalregister.ClassicalRegister','qiskit.ClassicalRegister'],['qasm']),
 "Before: `qc.qasm()`  After: `from qiskit import qasm2; qasm2.dumps(qc)` (or `qasm2.dump(qc, path)`). Register/Instruction `.qasm()` has no replacement; export the whole circuit instead.")
add("Qiskit 1.0.0 removed the `QuantumCircuit.header` and `QuantumCircuit.extension_lib` attributes (internal details of the old QASM2 exporter).",
 ref('remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml')+['git: `extension_lib`/`self.header` in quantumcircuit.py at 0.46.0, absent at 1.0.0'],'field_removal','read',
 M(QC,['header','extension_lib']),"No replacement; use `qiskit.qasm2.dumps` for export.")
add("Qiskit 1.0.0 no longer accepts `None` when setting `QuantumCircuit.metadata` (it now raises TypeError; previously coerced to `{}` with a DeprecationWarning).",
 ref('rollup-removals-ce8326ea90c0ad99.yaml')+['git: metadata.setter at 0.46.0 (L481-494) coerces None; at 1.0.0 only accepts dict'],None,'write',
 M(QC,['metadata']),"Before: `qc.metadata = None`  After: `qc.metadata = {}`.")
add("Qiskit 1.0.0 removed `Register.name_format` (deprecated in 0.40).",
 ref('rollup-removals-ce8326ea90c0ad99.yaml')+['git: name_format in circuit/register.py at 0.46.0, absent at 1.0.0'],'field_removal','read',
 M(['qiskit.circuit.Register','qiskit.circuit.register.Register','qiskit.circuit.QuantumRegister','qiskit.circuit.ClassicalRegister'],['name_format']),
 "No replacement needed; there is no restriction on register names (old regex was `[a-z][a-zA-Z0-9_]*`).")
add("Qiskit 1.0.0 removed `Bit.register` and `Bit.index` (deprecated in 0.25).",
 ref('fixes_10744-83e5f33f5db74a22.yaml')+['git: def register/index in circuit/bit.py at 0.46.0, absent at 1.0.0'],'field_removal','read',
 M(['qiskit.circuit.Bit','qiskit.circuit.bit.Bit','qiskit.circuit.Qubit','qiskit.circuit.quantumregister.Qubit','qiskit.circuit.Clbit','qiskit.circuit.classicalregister.Clbit'],['register','index']),
 "Before: `qubit.index` / `qubit.register`  After: `loc = qc.find_bit(qubit); loc.index; loc.registers` (QuantumCircuit.find_bit exists at 1.0.0).")
add("Qiskit 1.0.0 removed `IntegerComparator.num_ancilla_qubits` (deprecated in 0.23).",
 ref('5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml')+['git: num_ancilla_qubits in integer_comparator.py at 0.46.0, absent at 1.0.0'],'field_removal','read',
 M(['qiskit.circuit.library.IntegerComparator','qiskit.circuit.library.arithmetic.IntegerComparator','qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator'],['num_ancilla_qubits']),
 "Before: `cmp.num_ancilla_qubits`  After: `cmp.num_ancilla`.")
add("Qiskit 1.0.0 no longer resolves `Int1`, `Int2`, `classical_function`, `BooleanExpression` from `qiskit.circuit` (the lazy `_DEPRECATED_NAMES` redirect was deleted).",
 ref('remove-cfun-toplevel-5d0d58bed83d57ed.yaml')+['git: _DEPRECATED_NAMES/__getattr__ in qiskit/circuit/__init__.py at 0.46.0 (L422-430), absent at 1.0.0'],'alias_removal','reference',
 T('qiskit.circuit.Int1','qiskit.circuit.Int2','qiskit.circuit.classical_function','qiskit.circuit.BooleanExpression'),
 "Before: `from qiskit.circuit import classical_function, Int1`  After: `from qiskit.circuit.classicalfunction import classical_function` and `from qiskit.circuit.classicalfunction.types import Int1` (requires `tweedledum`). The release note says `BooleanFunction`; the removed name in source is `BooleanExpression`, which lives in `qiskit.circuit.classicalfunction`.")
add("Qiskit 1.0.0 removed `qiskit.execute` / `qiskit.execute_function.execute`.",
 ref('remove-execute-699e9aca1662c174.yaml')+['git: qiskit/execute_function.py present at 0.46.0, absent at 1.0.0'],'method_removal','reference',
 T('qiskit.execute','qiskit.execute_function'),
 "Before: `job = execute(circuit, backend)`  After: `from qiskit import transpile; job = backend.run(transpile(circuit, backend))`, or `BackendSampler(backend).run(circuit)`.")
add("Qiskit 1.0.0 removed the `qiskit.providers.basicaer` module and the global `qiskit.BasicAer` (deprecated in 0.46).",
 ref('refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml')+['git: qiskit/providers/basicaer present at 0.46.0, absent at 1.0.0; qiskit/providers/basic_provider present at 1.0.0 (BasicProvider, BasicProviderJob, BasicSimulator)'],None,'reference',
 T('qiskit.BasicAer','qiskit.providers.basicaer'),
 "Mapping: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator, UnitarySimulatorPy->`quantum_info.Operator`, StatevectorSimulatorPy->`quantum_info.Statevector`. Before: `BasicAer.get_backend('qasm_simulator')`  After: `from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator')`. The new backend is not a drop-in for unitary/statevector simulators.")
add("Qiskit 1.0.0 removed `qiskit.Aer` and the `qiskit.providers.aer` import redirect (deprecated in 0.46).",
 ref('remove-aer-hooks-1144714bbbdd0fe8.yaml')+['git: AerWrapper in qiskit/__init__.py at 0.46.0, absent at 1.0.0'],None,'reference',
 T('qiskit.Aer','qiskit.providers.aer'),"Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator`  After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator`.")
add("Qiskit 1.0.0 removed the `qiskit.IBMQ` alias (deprecated in 0.40).",
 ref('remove-ibmq-4bb57a04991da9af.yaml')+['git: IBMQWrapper in qiskit/__init__.py at 0.46.0, absent at 1.0.0'],None,'reference',
 T('qiskit.IBMQ','qiskit.providers.ibmq'),
 "Migrate to the `qiskit-ibm-provider` package (https://github.com/Qiskit/qiskit-ibm-provider/blob/stable/0.6/docs/tutorials/Migration_Guide_from_qiskit-ibmq-provider.ipynb).",
 "Exact per-call Before->After depends on client use of IBMQ; only the migration guide pointer is documented.")
add("Qiskit 1.0.0 removed `qiskit.__qiskit_version__` (deprecated in 0.44).",
 ref('__qiskit_version__11305-bcf134513641462b.yaml')+['git: __qiskit_version__ = QiskitVersion() in qiskit/__init__.py at 0.46.0, absent at 1.0.0'],'field_removal','reference',
 T('qiskit.__qiskit_version__'),"Before: `qiskit.__qiskit_version__`  After: `qiskit.__version__` (other packages have their own `__version__`).")
add("Qiskit 1.0.0 removed support for extending the `qiskit` and `qiskit.providers` namespaces (`qiskit.namespace`, pkgutil.extend_path hooks).",
 ref('remove-namespace-hooks-995bdb7515a9fe35.yaml')+['git: qiskit/namespace.py present at 0.46.0, absent at 1.0.0'],None,'reference',T('qiskit.namespace'),
 "Packages that extend the qiskit namespace must use their own standalone namespace.")
add("Qiskit 1.0.0 removed the `qiskit.tools` package (`tools.visualization`, `tools.events`/`progressbar`, `tools.jupyter`, `tools.monitor`, `tools.parallel_map`) and `qiskit.test` (incl. `qiskit.test.mock`).",
 ref('remove-tools-2d13fc5ec1f45336.yaml','remove-ibmq-4bb57a04991da9af.yaml','remove-qiskit-test-8f3f43ed2a185f2f.yaml','remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml')+['git: qiskit/tools, qiskit/test present at 0.46.0, absent at 1.0.0'],None,'reference',
 T('qiskit.tools','qiskit.test'),
 "Before: `from qiskit.tools import parallel_map`  After: `from qiskit.utils import parallel_map`; `qiskit.tools.visualization` -> `qiskit.visualization`; `qiskit.test.mock` -> `qiskit.providers.fake_provider` (itself reduced, see fake_provider BC). tools.events/progressbar, tools.jupyter, tools.monitor, qiskit.test have no in-Qiskit replacement (tqdm / qiskit_ibm_provider.jupyter suggested).")
add("Qiskit 1.0.0 removed the legacy OpenQASM 2 parser package `qiskit.qasm` (Qasm, QasmError, node classes) and `qiskit.converters.ast_to_dag` (deprecated in 0.46).",
 ref('remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml')+['git: qiskit/qasm/__init__.py and node/ present at 0.46.0; only libs/*.inc remain at 1.0.0; qiskit/converters/ast_to_dag.py removed'],None,'reference',
 T('qiskit.qasm','qiskit.converters.ast_to_dag'),
 "Before: `ast_to_dag(Qasm(file).parse())`  After: `circuit_to_dag(QuantumCircuit.from_qasm_file(file))` (or use `qiskit.qasm2.load/loads`).")
fake=[l.strip() for l in open(W+'fake_names.txt') if l.strip()]
fake+=['FakeProvider','FakeProviderForBackendV2','FakeProviderFactory','FakeQasmSimulator','FakeJob','FakeQobj','FakeBackendV2','FakeBackend5QV2','FakeMumbaiFractionalCX','ConfigurableFakeBackend']
fake=sorted(set(fake)); assert 'FakeBackend' not in fake
add("Qiskit 1.0.0 removed from `qiskit.providers.fake_provider` the provider classes (`FakeProvider`, `FakeProviderForBackendV2`, `FakeProviderFactory`), every named device fake backend in `fake_provider.backends` (e.g. `FakeSherbrooke`, `FakeVigoV2`), `FakeQasmSimulator`, `FakeJob`, `FakeQobj`, `FakeBackendV2`/`FakeBackend5QV2`/`FakeMumbaiFractionalCX` (module fake_backend_v2), `ConfigurableFakeBackend`. `FakeBackend`, `FakeOpenPulse2Q/3Q`, `Fake1Q`, `Fake5QV1`.. `Fake127QPulseV1` and `GenericBackendV2` remain.",
 ref('remove-fake-provider-and-backends-2fcf5256c772935f.yaml','remove-configfake-c009f3d28b4fa12b.yaml')+['git: qiskit/providers/fake_provider/backends and fake_backend_v2.py present at 0.46.0, absent at 1.0.0; names enumerated from backends/__init__.py at 0.46.0'],'alias_removal','reference',
 T('qiskit.providers.fake_provider.backends','qiskit.providers.fake_provider.fake_backend_v2','qiskit.providers.fake_provider.fake_provider','qiskit.providers.fake_provider.fake_job','qiskit.providers.fake_provider.fake_qobj','qiskit.providers.fake_provider.fake_qasm_simulator','qiskit.providers.fake_provider.fake_mumbai_v2','qiskit.providers.fake_provider.utils.configurable_backend')+T(*['qiskit.providers.fake_provider.'+n for n in fake]),
 "Before: `from qiskit.providers.fake_provider import FakeSherbrooke`  After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke`. FakeBackend5QV2 -> `GenericBackendV2(num_qubits=5)` (generic properties, different results). ConfigurableFakeBackend -> a suitable FakeBackend. Pulse jobs are no longer supported on fake backends.")
add("Qiskit 1.0.0 changed the defaults of `add_delay` and `filter_faulty` in `qiskit.providers.convert_to_target` from False to True.",
 ref('Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml')+['git: backend_compat.py convert_to_target add_delay=False/filter_faulty=False at 0.46.0 (L38-39), True/True at 1.0.0 (L37-38)'],'default_value_change','call',
 T('qiskit.providers.convert_to_target','qiskit.providers.backend_compat.convert_to_target'),
 "Pass `add_delay=False, filter_faulty=False` explicitly to keep the old behaviour. No argFilters: the break applies when either argument is omitted and the filter language cannot express OR.")
add("Qiskit 1.0.0 changed the default of `approximation_degree` in `generate_preset_pass_manager` from None to 1.0 (no implicit approximation).",
 ref('preset-pass-manager-approximation-degree-503198b1974adf79.yaml')+['git: preset_passmanagers/__init__.py approximation_degree=None at 0.46.0 (L86), =1.0 at 1.0.0 (L87); position 14 in the old signature'],'default_value_change','call',
 T('qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager'),
 "Pass `approximation_degree=None` explicitly to keep the old default.",
 argf={'omits':[{'name':'approximation_degree','position':14}]})
add("Qiskit 1.0.0 removed `qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit`.",
 ref('deprecation-passmanager-0.25-95eb9b45b517370a.yaml')+['git: def get_vf2_call_limit in preset_passmanagers/common.py at 0.46.0, absent at 1.0.0'],'method_removal','reference',
 T('qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit'),"Use `get_vf2_limits` from the same module.")
add("Qiskit 1.0.0 removed `Target.aquire_alignment` (typo name).",
 ref('deprecate_aquire_alignment-28f64480ed838328.yaml')+['git: def aquire_alignment in transpiler/target.py at 0.46.0, absent at 1.0.0'],'method_removal','reference',
 M(['qiskit.transpiler.Target','qiskit.transpiler.target.Target'],['aquire_alignment']),"Before: `target.aquire_alignment`  After: `target.acquire_alignment`.")
add("Qiskit 1.0.0 removed `Clifford.__getitem__`/`__setitem__` (indexing a Clifford). Indexing syntax (`cliff[i]`) cannot be matched by the locator, so no pattern is emitted; recorded for the repair stage.",
 ref('deprecate_clifford_indexing-5e3500301a696bdc.yaml')+['git: def __getitem__/__setitem__ in clifford.py at 0.46.0, absent at 1.0.0'],'method_removal','environment',None,
 "Before: `cliff[i]`  After: index `cliff.tableau` instead.","Subscript/`__setitem__` use is not locatable by name; a human/agent must search for Clifford indexing.")
add("Qiskit 1.0.0: `DAGCircuit.apply_operation_back/front` no longer accept `None` for `qargs`/`cargs` (now `tuple(None)` raises TypeError).",
 ref('remove-dag-none-be220777dc246803.yaml')+['git: dagcircuit.py 1.0.0 L658-660 `qargs = tuple(qargs)`; None-handling shim present at 0.46.0'],None,'call',
 M(['qiskit.dagcircuit.DAGCircuit','qiskit.dagcircuit.dagcircuit.DAGCircuit'],['apply_operation_back','apply_operation_front']),
 "Before: `dag.apply_operation_back(op, None, None)`  After: `dag.apply_operation_back(op, (), ())`.")
# pulse
add("Qiskit 1.0.0 removed `qiskit.pulse.instructions.Call` (deprecated).",
 ref('deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml')+['git: qiskit/pulse/instructions/call.py present at 0.46.0, absent at 1.0.0'],'class_removal','reference',
 T('qiskit.pulse.Call','qiskit.pulse.instructions.Call','qiskit.pulse.instructions.call'),"No alternative pulse instruction is provided.","Release note states no replacement.")
add("Qiskit 1.0.0 removed `ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters`.",
 ref('remove-pulse-scoped-parameters-fa897399900f2ef2.yaml')+['git: def scoped_parameters/search_parameters in pulse/schedule.py at 0.46.0, absent at 1.0.0'],'method_removal','reference',
 M(['qiskit.pulse.ScheduleBlock','qiskit.pulse.schedule.ScheduleBlock'],['scoped_parameters','search_parameters']),
 "Use `ScheduleBlock.parameters` and iterate over `ScheduleBlock.references` comparing the subreferences' `.parameters`.")
add("Qiskit 1.0.0 removed the legacy pulse-builder circuit/gate functions `call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings` from `qiskit.pulse.builder` / `qiskit.pulse`.",
 ref('remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml')+['git: these defs in pulse/builder.py at 0.46.0 (e.g. L942 area), absent at 1.0.0; pulse/__init__ at 0.46.0 imports cx,u1,u2,u3,x,transpiler_settings,circuit_scheduler_settings'],'method_removal','reference',
 T(*[p+n for p in ('qiskit.pulse.builder.','qiskit.pulse.') for n in ('call_gate','cx','u1','u2','u3','x','active_transpiler_settings','active_circuit_scheduler_settings','transpiler_settings','circuit_scheduler_settings')]),
 "Build the schedule from the backend instead: `sched = backend.defaults().instruction_schedule_map.get('x', (0,))` (V1) or `backend.target['x'][(0,)].calibration` (V2), then `pulse.call(sched)` inside `pulse.build`.")
add("Qiskit 1.0.0 removed the `default_transpiler_settings` and `default_circuit_scheduler_settings` arguments of `pulse.builder.build`.",
 ref('remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml')+['git: pulse/builder.py build() at 0.46.0 L942-943 has both arguments; at 1.0.0 L774 build() lacks them'],'optional_param_removal','call',
 T('qiskit.pulse.build','qiskit.pulse.builder.build'),"Drop the keyword arguments.",
 argf={'keywords':['default_transpiler_settings']})
add("Qiskit 1.0.0 removed the public conversion methods of `InstructionToQobjConverter` and `QobjToInstructionConverter` (`convert_acquire, convert_bundled_acquires, convert_set_frequency, convert_shift_frequency, convert_set_phase, convert_shift_phase, convert_delay, convert_play, convert_snapshot, bind_pulse, convert_parametric`).",
 ref('remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml')+['git: 18 defs matched in qiskit/qobj/converters/pulse_instruction.py at 0.46.0, 0 at 1.0.0'],'method_removal','reference',
 M(['qiskit.qobj.converters.InstructionToQobjConverter','qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter'],['convert_acquire','convert_bundled_acquires','convert_set_frequency','convert_shift_frequency','convert_set_phase','convert_shift_phase','convert_delay','convert_play','convert_snapshot'])+
 M(['qiskit.qobj.converters.QobjToInstructionConverter','qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter'],['convert_acquire','convert_set_phase','convert_shift_phase','convert_set_frequency','convert_shift_frequency','convert_delay','bind_pulse','convert_parametric','convert_snapshot']),
 "Call the converter instance itself (`converter(shift, instruction)`), which dispatches to the now-protected methods.")
add("Qiskit 1.0.0 removed `qiskit.pulse.library.ParametricPulse` (and `parametric_pulses` module) and the discrete pulse library `qiskit.pulse.library.discrete` (functions `constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag`). `Gaussian`, `Drag` etc. remain as SymbolicPulse classes.",
 ref('remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml','remove-discrete-pulse-library-d7aa098a528161df.yaml')+['git: parametric_pulses.py and discrete.py present at 0.46.0, absent at 1.0.0; pulse/library/__init__.py at 1.0.0 exports only symbolic_pulses names'],None,'reference',
 T('qiskit.pulse.library.ParametricPulse','qiskit.pulse.library.parametric_pulses','qiskit.pulse.library.discrete')+T(*['qiskit.pulse.library.'+n for n in ('constant','zero','square','sawtooth','triangle','cos','sin','gaussian','gaussian_deriv','sech','sech_deriv','gaussian_square','drag')]),
 "ParametricPulse -> SymbolicPulse. Discrete functions -> the SymbolicPulse counterparts (e.g. `gaussian(...)` -> `Gaussian(...)`), see the 0.46 release notes for exact argument mapping.",
 "Per-function argument mapping (discrete -> SymbolicPulse) lives in the 0.46 release notes, which are outside the 0.46.0..1.0.0 range and were not copied here.")
# transpiler
add("Qiskit 1.0.0 removed the `Unroller` transpiler pass (`qiskit.transpiler.passes.Unroller`, module `passes.basis.unroller`).",
 ref('remove-deprecated-unroller-4693330708c681e0.yaml')+['git: qiskit/transpiler/passes/basis/unroller.py present at 0.46.0, absent at 1.0.0'],'class_removal','reference',
 T('qiskit.transpiler.passes.Unroller','qiskit.transpiler.passes.basis.Unroller','qiskit.transpiler.passes.basis.unroller'),
 "Before: `Unroller(basis_gates)`  After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `std_eqlib = StandardEquivalenceLibrary` from `qiskit.circuit.library.standard_gates.equivalence_library`.")
add("Qiskit 1.0.0 removed the `NoiseAdaptiveLayout` pass (and the `\"noise_adaptive\"` layout_method plugin) and the `CrosstalkAdaptiveSchedule` pass.",
 ref('remove-old-noise-passes-7e157023a04f5f16.yaml')+['git: class NoiseAdaptiveLayout / CrosstalkAdaptiveSchedule present at 0.46.0, absent at 1.0.0'],'class_removal','reference',
 T('qiskit.transpiler.passes.NoiseAdaptiveLayout','qiskit.transpiler.passes.layout.NoiseAdaptiveLayout','qiskit.transpiler.passes.layout.noise_adaptive_layout','qiskit.transpiler.passes.CrosstalkAdaptiveSchedule','qiskit.transpiler.passes.scheduling.CrosstalkAdaptiveSchedule','qiskit.transpiler.passes.scheduling.crosstalk_adaptive_schedule'),
 "NoiseAdaptiveLayout -> `VF2Layout`/`VF2PostLayout`. CrosstalkAdaptiveSchedule has no replacement (use Qiskit 0.46.x). A `layout_method=\"noise_adaptive\"` string argument is not locatable by this pattern language.")
add("Qiskit 1.0.0 removed the `LinearFunctionsSynthesis` pass, the import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `...scheduling.rzx_templates`.",
 ref('rollup-removals-ce8326ea90c0ad99.yaml')+['git: calibration_creators.py and rzx_templates.py under passes/scheduling present at 0.46.0, absent at 1.0.0; LinearFunctionsSynthesis class absent at 1.0.0'],'class_removal','reference',
 T('qiskit.transpiler.passes.LinearFunctionsSynthesis','qiskit.transpiler.passes.optimization.LinearFunctionsSynthesis','qiskit.transpiler.passes.optimization.linear_functions_synthesis','qiskit.transpiler.passes.scheduling.calibration_creators','qiskit.transpiler.passes.scheduling.rzx_templates'),
 "LinearFunctionsSynthesis -> `HighLevelSynthesis`. `RZXCalibrationBuilder`/`RZXCalibrationBuilderNoEcho`/`rzx_templates` -> import from `qiskit.transpiler.passes`.")
add("Qiskit 1.0.0 removed the `qiskit.transpiler.synthesis` package (`aqc`, `graysynth`, `cnot_synth`).",
 ref('remove-transpiler-synthesis-3efbd076905ed141.yaml')+['git: qiskit/transpiler/synthesis present at 0.46.0, absent at 1.0.0'],None,'reference',
 T('qiskit.transpiler.synthesis'),
 "`transpiler.synthesis.aqc` -> `qiskit.synthesis.unitary.aqc` (AQCSynthesisPlugin -> `qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin`); `graysynth` -> `qiskit.synthesis.synth_cnot_phase_aam`; `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`.")
add("Qiskit 1.0.0 removed the `qiskit.quantum_info.synthesis` module and the functions `decompose_clifford`, `decompose_cnotdihedral`, `cnot_rxx_decompose`; `OneQubitEulerDecomposer`, `TwoQubitBasisDecomposer`, `XXDecomposer`, `two_qubit_cnot_decompose` moved to `qiskit.synthesis`.",
 ref('remove_qinfo_synthesis-1917c7ccfcc62180.yaml','deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml')+['git: qiskit/quantum_info/synthesis present at 0.46.0, absent at 1.0.0'],None,'reference',
 T('qiskit.quantum_info.synthesis','qiskit.quantum_info.decompose_clifford','qiskit.quantum_info.decompose_cnotdihedral','qiskit.quantum_info.OneQubitEulerDecomposer','qiskit.quantum_info.TwoQubitBasisDecomposer','qiskit.quantum_info.XXDecomposer','qiskit.quantum_info.two_qubit_cnot_decompose'),
 "Before: `from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer`  After: `from qiskit.synthesis import OneQubitEulerDecomposer` (TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose likewise from `qiskit.synthesis`). decompose_clifford -> `synth_clifford_full`; decompose_cnotdihedral -> `synth_cnotdihedral_full`; cnot_rxx_decompose has no replacement named.",
 "Whether `qiskit.quantum_info.OneQubitEulerDecomposer` etc. (package-level re-exports) were also dropped was not separately confirmed; those targets are included as precaution only for names the notes list.")
add("Qiskit 1.0.0 removed the `target` keyword alias when calling a `TwoQubitBasisDecomposer` instance (deprecated in 0.23/0.40; `__call__` had `@deprecate_arg('target', new_alias='unitary')` at 0.46.0).",
 ref('rollup-removals-ce8326ea90c0ad99.yaml')+['git: two_qubit_decompose.py __call__ at 0.46.0 L1090-1100 vs 1.0.0 L1148'],'required_param_removal','call',
 M(['qiskit.synthesis.TwoQubitBasisDecomposer','qiskit.synthesis.two_qubit.TwoQubitBasisDecomposer','qiskit.synthesis.two_qubit.two_qubit_decompose.TwoQubitBasisDecomposer'],['__call__']),
 "Before: `decomposer(target=U)`  After: `decomposer(U)` or `decomposer(unitary=U)`.",
 argf={'keywords':['target']})
add("Qiskit 1.0.0 removed the pass-manager sugar `PassManager.append(..., condition=..., do_while=...)` (`**flow_controller_conditions`), the `max_iteration` argument of `PassManager.append`/`replace`, and `PassManager.passes`/`StagedPassManager.passes`; flow controllers lost `append`.",
 ref('upgrade-pass-manager-98aa64edde67b5bb.yaml')+['git: transpiler/passmanager.py append(passes, max_iteration, **flow_controller_conditions) at 0.46.0 L114-118, append(passes) at 1.0.0 L99-102; def passes absent at 1.0.0; flow_controllers.py def append removed'],None,'reference',
 M(['qiskit.transpiler.PassManager','qiskit.transpiler.passmanager.PassManager','qiskit.transpiler.StagedPassManager','qiskit.transpiler.passmanager.StagedPassManager'],['passes','append','replace'])+
 M(['qiskit.passmanager.flow_controllers.ConditionalController','qiskit.passmanager.flow_controllers.DoWhileController','qiskit.passmanager.flow_controllers.FlowControllerLinear','qiskit.passmanager.ConditionalController','qiskit.passmanager.DoWhileController','qiskit.passmanager.FlowControllerLinear'],['append']),
 "Before: `pm.append(p, condition=c, do_while=d)`  After: `pm.append(ConditionalController(DoWhileController(p, do_while=d), condition=c))` (from `qiskit.passmanager`). `pm.passes()` -> `pm.to_flow_controller().tasks`. Pass the task list to the controller constructor instead of `controller.append`. max_iteration: no replacement given.",
 "append/replace stay valid for plain calls; the break depends on the keyword args but `**flow_controller_conditions` accepts arbitrary names so no argFilters are written. Agent must inspect each call.")
add("Qiskit 1.0.0 removed legacy classes `qiskit.passmanager.flow_controllers.FlowController`, `qiskit.transpiler.fencedobjs.{FencedObject,FencedPropertySet,FencedDAGCircuit}` and `qiskit.transpiler.runningpassmanager.RunningPassManager`.",
 ref('upgrade-pass-manager-98aa64edde67b5bb.yaml')+['git: class FlowController, fencedobjs.py, runningpassmanager.py present at 0.46.0, absent at 1.0.0'],'class_removal','reference',
 T('qiskit.passmanager.flow_controllers.FlowController','qiskit.passmanager.FlowController','qiskit.transpiler.fencedobjs','qiskit.transpiler.runningpassmanager'),
 "No direct replacement named; use the controllers in `qiskit.passmanager` (ConditionalController, DoWhileController, FlowControllerLinear).",
 "Release note gives no per-class replacement.")
# primitives
add("Qiskit 1.0.0 removed `PrimitiveJob.submit` and `PrimitiveJob.wait_for_final_state`, and `PrimitiveJob` now inherits `BasePrimitiveJob` instead of `JobV1`.",
 ref('update-primitive-job-f5c9b31f68c3ec3d.yaml')+['git: primitive_job.py at 0.46.0 has submit/wait_for_final_state; 1.0.0 has one (class decl only)'],'method_removal','reference',
 M(['qiskit.primitives.PrimitiveJob','qiskit.primitives.primitive_job.PrimitiveJob'],['submit','wait_for_final_state']),
 "Do not call them; jobs are submitted automatically by `Sampler/Estimator.run`. The class no longer derives from `JobV1`.")
# qpy / viz
add("Qiskit 1.0.0 removed the module `qiskit.circuit.qpy_serialization`.",
 ref('rollup-removals-ce8326ea90c0ad99.yaml')+['git: qiskit/circuit/qpy_serialization.py present at 0.46.0, absent at 1.0.0'],None,'reference',T('qiskit.circuit.qpy_serialization'),
 "Before: `from qiskit.circuit.qpy_serialization import dump, load`  After: `from qiskit.qpy import dump, load`.")
add("Qiskit 1.0.0 removed `qiskit.visualization.qcstyle` and `state_visualization.num_to_latex_ket`/`numbers_to_latex_terms`.",
 ref('iqp-default-1.0-d9335e866ac8fdbc.yaml','fix_11143-d32a262538873a9d.yaml')+['git: qcstyle.py present at 0.46.0, absent at 1.0.0; the two defs 2 matches at 0.46.0, 0 at 1.0.0'],None,'reference',
 T('qiskit.visualization.qcstyle','qiskit.visualization.state_visualization.num_to_latex_ket','qiskit.visualization.state_visualization.numbers_to_latex_terms'),
 "qcstyle -> `qiskit.visualization.circuit.qcstyle`; the latex helpers: use Sympy `nsimplify` and `latex`.")
add("Qiskit 1.0.0 removed the old pulse visualization classes in `qiskit.visualization.pulse` (`SchedStyle, PulseStyle, matplotlib.EventsOutputChannels/WaveformDrawer/ScheduleDrawer, interpolation.interp1d/step_wise`).",
 ref('remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml')+['git: qiskit/visualization/pulse present at 0.46.0, absent at 1.0.0'],None,'reference',T('qiskit.visualization.pulse'),
 "Use `qiskit.visualization.pulse_drawer`.")
add("Qiskit 1.0.0 removed passing `QuasiDistribution`/`ProbDistribution`/distribution dicts to `data` of `plot_histogram`.",
 ref('remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml')+['git: counts_visualization.py references drop 4 -> 3 between tags (not a full proof); behaviour behind unchanged signature'],None,'call',
 T('qiskit.visualization.plot_histogram','qiskit.visualization.counts_visualization.plot_histogram'),
 "Before: `plot_histogram(quasi_dist)`  After: `plot_distribution(quasi_dist)`.",
 "Only partially confirmed from source diff counts; exact removed branch not inspected.")
add("Qiskit 1.0.0 changed the default circuit matplotlib style to `\"iqp\"` (circuit_drawer default style).",
 ref('iqp-default-1.0-d9335e866ac8fdbc.yaml')+['git: circuit_visualization.py docs: iqp (default) at 1.0.0'],'default_value_change','call',
 T('qiskit.visualization.circuit_drawer','qiskit.visualization.circuit.circuit_visualization.circuit_drawer'),
 "Pass `style='default'` to retain the old look (value name not confirmed in this stage).",
 "Old default style name and the exact signature position were not verified; visual-only change.")
add("Qiskit 1.0.0: `process_fidelity`, `average_gate_fidelity`, `gate_error` and `diamond_norm` no longer coerce arbitrary inputs to the expected types.",
 ref('rollup-removals-ce8326ea90c0ad99.yaml'),None,'call',
 T('qiskit.quantum_info.process_fidelity','qiskit.quantum_info.average_gate_fidelity','qiskit.quantum_info.gate_error','qiskit.quantum_info.diamond_norm'),
 "Pass inputs of the documented types (Channel/Operator) directly.",
 "Coercion removal was not confirmed in the function bodies; behavioural claim from the release note only.")
add("Qiskit 1.0.0: `Measure` and `Reset` are now immutable singleton instructions; setting `label`, `duration`, `unit`, `condition` on them raises TypeError.",
 ref('singletonize-instructions-78723f68cd0ac03f.yaml')+['git: class Measure(Instruction) at 0.46.0, Measure(SingletonInstruction)/Reset(SingletonInstruction) at 1.0.0; singleton.py L311 raises TypeError with a to_mutable() hint'],None,'write',
 M(['qiskit.circuit.Measure','qiskit.circuit.measure.Measure','qiskit.circuit.Reset','qiskit.circuit.reset.Reset'],['label','duration','unit','condition']),
 "Before: `m = Measure(); m.label = 'x'`  After: `Measure(label='x')` or `m = Measure().to_mutable(); m.label = 'x'`; use `.c_if()` for condition.")
# environment
add("Qiskit 1.0.0 is a packaging change: the `qiskit-terra`/metapackage structure is gone; `qiskit` now contains the code. `pip install -U qiskit` from 0.46.0 is unsupported; a fresh virtual environment is required, and dependants must depend on `qiskit` instead of `qiskit-terra`.",
 ref('terra-nullius-7ef598626d8118c1.yaml','prepare-1.0-e13b9b8273055775.yaml')+['https://qisk.it/1-0-packaging-migration'],None,'environment',None,
 "Create a new venv and `pip install 'qiskit>=1.0'`; replace `qiskit-terra` dependency declarations with `qiskit`.")
add("Qiskit 1.0.0 dependency/platform changes: `symengine>=0.11` is a hard requirement on all platforms; `rustworkx>=0.14.0`; `psutil` dropped (default `parallel_map` process count may change; `num_processes` argument / QISKIT_NUM_PROCS available); MSRV 1.70; macOS >= 10.12; QPY default output is format version 11 (was 10).",
 ref('platform-support-f7f693aaf5dec044.yaml','symengine_1-c907ed541eeb9a02.yaml','add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml','psutil-dependancy-removed-bf5366f516d92378.yaml','bump-msrv-f1449061b057cac5.yaml','fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml')+['git: qpy/common.py QPY_VERSION 10 -> 11'],None,'environment',None,
 "Ensure symengine>=0.11 and rustworkx>=0.14 are installable; read QPY with versions that support format 11 or pass `version=10` to qpy.dump if older readers are needed (the `version` argument was not verified here).",
 "Per-case adaptation is environment-specific.")
json.dump({'breaking_changes':bcs},open(W+'bc_final_list.json','w'),indent=1)
print(len(bcs))
