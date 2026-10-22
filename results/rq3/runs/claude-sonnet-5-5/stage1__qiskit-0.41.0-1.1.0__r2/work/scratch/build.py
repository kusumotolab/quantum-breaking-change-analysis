import json,sys,subprocess,ast,os
sys.path.insert(0,os.path.dirname(__file__))
from names import names
LIB='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.41.0-1.1.0__r2/library'
os.chdir(LIB)
RN='releasenotes/notes/'
BCS=[]
def bc(desc,refs,bc_type,typ,targets,adapt,info='',flag=False,filters=None):
    o={"Id":len(BCS),"BC_description":desc,"Reference":refs,"bc_type":bc_type,
       "Changed_object":{"type":typ},"Adaptation_method":adapt,"RequireInfo":info,"RequireInfoFlag":flag}
    if targets is not None:
        o["Changed_object"]["targets"]=[t if isinstance(t,dict) else {"fqn":t,"member":None} for t in targets]
    if filters: o["Changed_object"]["argFilters"]=filters
    BCS.append(o)
def mem(fqns,members,unc=True):
    return [{"fqn":f,"member":m,"uncertain":unc} for f in fqns for m in members]
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
def N1(p,tag='1.0'):return RN+tag+'/'+p
# ---- 0 execute
bc("`qiskit.execute` (qiskit.execute_function.execute) was removed in Qiskit 1.0 (deprecated in 0.46). `import qiskit.execute_function` also fails. Removal of `qiskit.execute` also drops its `qobj_id`/`qobj_header` handling.",
   [N1('remove-execute-699e9aca1662c174.yaml')],"method_removal","reference",
   ["qiskit.execute","qiskit.execute_function","qiskit.execute_function.execute"],
   "Before: `from qiskit import execute; job = execute(circuit, backend)`  After: `from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)`; or `from qiskit.primitives import BackendSampler; job = BackendSampler(backend).run(circuit)`.")
# ---- 1 BasicAer
bc("`qiskit.BasicAer` and the module `qiskit.providers.basicaer` were removed in Qiskit 1.0 (deprecated 0.46); replaced by `qiskit.providers.basic_provider` and `quantum_info`.",
   [N1('refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml')],"alias_removal","reference",
   ["qiskit.BasicAer","qiskit.providers.basicaer"],
   "Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')`  After: `from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')` (or `BasicSimulator()`). statevector_simulator -> `quantum_info.Statevector(qc)`; unitary_simulator -> `quantum_info.Operator(qc).data`. Mapping: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.")
# ---- 2 Aer / providers.aer
bc("`qiskit.Aer` and the import hook `qiskit.providers.aer` were removed in Qiskit 1.0 (deprecated 0.46). Aer must come from the separate `qiskit_aer` package. Note the old `qiskit` 0.x metapackage pulled qiskit-aer in transitively; it must now be installed explicitly.",
   [N1('remove-aer-hooks-1144714bbbdd0fe8.yaml'),"git show 0.23.1:qiskit/__init__.py (AerWrapper, `Aer = AerWrapper()`); 1.1.0 __init__.py has no Aer"],"alias_removal","reference",
   ["qiskit.Aer","qiskit.providers.aer"],
   "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator`  After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (pip install qiskit-aer).")
bc("`qiskit.IBMQ` (lazy alias to qiskit-ibmq-provider) was removed in Qiskit 1.0; `qiskit.providers.ibmq` imports no longer redirect.",
   [N1('remove-ibmq-4bb57a04991da9af.yaml'),"git show 0.23.1:qiskit/__init__.py (IBMQWrapper)"],"alias_removal","reference",
   ["qiskit.IBMQ","qiskit.providers.ibmq"],
   "Migrate to `qiskit-ibm-provider` (or qiskit-ibm-runtime): `from qiskit_ibm_provider import IBMProvider`. See upstream migration guide notebook in the 1.0 note.",
   "Exact replacement calls depend on how the client used IBMQ (load_account/get_provider); only the package-level migration guide is given upstream.",True)
# ---- 3 algorithms, opflow, QI
bc("The `qiskit.algorithms` package was removed in Qiskit 1.0 (deprecated in 0.25/0.44); moved to standalone `qiskit-algorithms` (module `qiskit_algorithms`). Legacy QuantumInstance/opflow based algorithms were not migrated.",
   [N1('remove-qiskit-algorithms-a43541fe24b72208.yaml'),RN+'0.25/deprecate-algorithms-7149dee2da586549.yaml'],"class_removal","reference",
   ["qiskit.algorithms"],
   "Before: `from qiskit.algorithms import VQE` (or any submodule)  After: `pip install qiskit-algorithms` and `from qiskit_algorithms import VQE`. Migrate QuantumInstance-based algorithms per https://qisk.it/algo_migration first.")
bc("The `qiskit.opflow` package was removed in Qiskit 1.0 (deprecated in 0.24).",
   [N1('remove-opflow-qi-utils-3debd943c65b17da.yaml')],"class_removal","reference",["qiskit.opflow"],
   "Migrate with the Opflow Migration Guide https://qisk.it/opflow_migration (use `qiskit.quantum_info.SparsePauliOp`, `Estimator`/`Sampler` primitives instead of opflow operators).",
   "No mechanical Before->After is given; the replacement depends on the opflow classes used (guide URL only).",True)
bc("`qiskit.utils.QuantumInstance` and the modules `qiskit.utils.backend_utils`, `mitigation`, `measurement_error_mitigation`, `run_circuits` were removed in Qiskit 1.0 (deprecated 0.24). This also removes `qiskit.utils.has_aer` and `qiskit.utils.has_ibmq` (defined in backend_utils).",
   [N1('remove-opflow-qi-utils-3debd943c65b17da.yaml'),"git show 0.23.1:qiskit/utils/__init__.py"],"class_removal","reference",
   ["qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits","qiskit.utils.has_aer","qiskit.utils.has_ibmq"],
   "Replace QuantumInstance with the primitives (`Sampler`/`Estimator`/`BackendSampler`); see QuantumInstance Migration Guide https://qisk.it/qi_migration. For optional-dependency checks use `qiskit.utils.optionals.HAS_AER` (exists at 1.1.0; replacement not named in the note).",
   "The note names no replacement for has_aer/has_ibmq; HAS_AER exists in qiskit/utils/optionals.py at 1.1.0 but the mapping is not stated upstream.",True)
bc("Helper modules used only by qiskit.algorithms/opflow were removed in Qiskit 1.0: `qiskit.utils.arithmetic`, `circuit_utils` (`summarize_circuits`), `entangler_map` (`get_entangler_map`, `validate_entangler_map`), `name_unnamed_args` (`name_args`), `validation`, and `algorithm_globals`.",
   [N1('remove-algorithm-utils-707648b69af439dc.yaml'),RN+'0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml'],"class_removal","reference",
   ["qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals","qiskit.utils.summarize_circuits","qiskit.utils.get_entangler_map","qiskit.utils.validate_entangler_map","qiskit.utils.name_args"],
   "Before: `from qiskit.utils import algorithm_globals`  After: `from qiskit_algorithms.utils import algorithm_globals` (pip install qiskit-algorithms); validation utils are also in `qiskit_algorithms.utils`. Arithmetic/circuit_utils/entangler_map/name_unnamed_args have no stated replacement.")
# ---- extensions
bc("The `qiskit.extensions` module was removed in Qiskit 1.0 (pending deprecation 0.45, deprecated 0.46). Its gates live in `qiskit.circuit.library`: DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate. `SingleQubitUnitary`, `Snapshot` and `ExtensionError` have no direct replacement (use UnitaryGate / Aer save instructions).",
   [N1('remove-extensions-ce520ba419c93c58.yaml'),RN+'0.45/deprecate-extensions-d7ab3fca19962e2e.yaml'],"class_removal","reference",
   ["qiskit.extensions"],
   "Before: `from qiskit.extensions import UnitaryGate`  After: `from qiskit.circuit.library import UnitaryGate`. `SingleQubitUnitary` -> `UnitaryGate`.")
bc("QuantumCircuit methods removed together with qiskit.extensions in Qiskit 1.0: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz.",
   [N1('remove-extensions-ce520ba419c93c58.yaml')],"method_removal","reference",
   mem(QC,["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"]),
   "Append the instruction directly: Before `qc.hamiltonian(op, time, qubits)`  After `qc.append(HamiltonianGate(op, time), qubits)` with `from qiskit.circuit.library import HamiltonianGate` (likewise DiagonalGate, Isometry, UCGate, UCRXGate/UCRYGate/UCRZGate; `squ` -> UnitaryGate).")
bc("Duplicate QuantumCircuit gate methods removed in Qiskit 1.0: cnot, toffoli, fredkin, mct, i.",
   [N1('remove-extensions-ce520ba419c93c58.yaml'),RN+'0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml'],"method_removal","reference",
   mem(QC,["cnot","toffoli","fredkin","mct","i"]),
   "`qc.cnot(a,b)` -> `qc.cx(a,b)`; `qc.toffoli` -> `qc.ccx`; `qc.fredkin` -> `qc.cswap`; `qc.mct` -> `qc.mcx`; `qc.i(q)` -> `qc.id(q)`.")
bc("`QuantumCircuit.bind_parameters` was removed in Qiskit 1.0 (deprecated 0.45).",
   [N1('remove-bind-parameters-13da38072c28a881.yaml')],"method_removal","reference",
   mem(QC,["bind_parameters"]),"Before: `qc.bind_parameters(values)`  After: `qc.assign_parameters(values)` (drop-in with defaults).")
bc("`QuantumCircuit.header` and `QuantumCircuit.extension_lib` data attributes were removed in Qiskit 1.0 (deprecated 0.45); no replacement.",
   [N1('remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml'),RN+'0.45/qasm2-new-api-4e1e4803d6a5a175.yaml'],"field_removal","read",
   mem(QC,["header","extension_lib"]),"No replacement; they were internal details of the legacy OpenQASM 2 exporter. Remove their use.")
bc("`.qasm()` methods removed in Qiskit 1.0: `QuantumCircuit.qasm`, `Instruction.qasm` (and subclasses), `QuantumRegister.qasm`, `ClassicalRegister.qasm`.",
   [N1('remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml'),N1('deprecate-circuit-qasm-e5bbad027388e3f2.yaml'),N1('rollup-removals-ce8326ea90c0ad99.yaml')],"method_removal","reference",
   mem(QC+["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister","qiskit.QuantumRegister","qiskit.ClassicalRegister"],["qasm"]),
   "Before: `qc.qasm()`  After: `from qiskit import qasm2; qasm2.dumps(qc)` (or `qasm2.dump(qc, file)`). Per-instruction/register qasm() has no replacement. For pygments-colored output use the `openqasm-pygments` package.")
bc("The legacy OpenQASM 2 parser package `qiskit.qasm` and `qiskit.converters.ast_to_dag` were removed in Qiskit 1.0 (deprecated 0.46). Only data files remain in `qiskit/qasm`.",
   [N1('remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml')],"class_removal","reference",
   ["qiskit.qasm","qiskit.converters.ast_to_dag","qiskit.converters.ast_to_dag.ast_to_dag"],
   "Before: `from qiskit.qasm import Qasm; dag = ast_to_dag(Qasm(data=s).parse())`  After: `qc = QuantumCircuit.from_qasm_str(s); dag = circuit_to_dag(qc)` (or `qiskit.qasm2.loads`).")
# ---- tools / test / util / namespace
bc("The `qiskit.tools` package was removed in Qiskit 1.0 (deprecated 0.46), including `qiskit.tools.jupyter`, `qiskit.tools.monitor`, `qiskit.tools.events`/`progressbar`, `qiskit.tools.visualization`; `parallel_map` moved to `qiskit.utils`.",
   [N1('remove-tools-2d13fc5ec1f45336.yaml'),N1('remove-ibmq-4bb57a04991da9af.yaml')],"class_removal","reference",
   ["qiskit.tools"],
   "Before: `from qiskit.tools import parallel_map`  After: `from qiskit.utils import parallel_map`. `qiskit.tools.visualization` -> `qiskit.visualization`. Jupyter/monitor/events tools have no replacement in qiskit (qiskit_ibm_provider.jupyter, tqdm for progress).")
bc("The `qiskit.test` module is no longer public and was removed from the package in Qiskit 1.0 (including `qiskit.test.mock`, the old redirect to fake backends).",
   [N1('remove-qiskit-test-8f3f43ed2a185f2f.yaml'),N1('remove-ibmq-4bb57a04991da9af.yaml')],"class_removal","reference",
   ["qiskit.test"],"No replacement for qiskit.test; for `qiskit.test.mock` use `qiskit_ibm_runtime.fake_provider` / `qiskit.providers.fake_provider.GenericBackendV2`.")
bc("The `qiskit.util` import location was removed in 0.25 (deprecated since 0.17).",
   [RN+'0.25/remove-util-3cd9eae2efc95176.yaml'],"class_removal","reference",["qiskit.util"],"Before: `from qiskit.util import X`  After: `from qiskit.utils import X`.")
bc("`qiskit.__qiskit_version__` (and `qiskit.QiskitVersion`) was removed in Qiskit 1.0 (deprecated 0.44).",
   [N1('__qiskit_version__11305-bcf134513641462b.yaml')],"field_removal","reference",
   ["qiskit.__qiskit_version__","qiskit.QiskitVersion"],"Before: `qiskit.__qiskit_version__['qiskit']`  After: `qiskit.__version__` (a string).")
bc("Namespace extension hooks of `qiskit` and `qiskit.providers` by external packages were removed in Qiskit 1.0 (deprecated 0.44). External packages must not install into `qiskit.*` namespaces.",
   [N1('remove-namespace-hooks-995bdb7515a9fe35.yaml')],None,"environment",None,
   "Move the package to its own top-level namespace (e.g. `qiskit_foo`) instead of `qiskit.x`.")
# ---- fake provider
oldb=names('0.23.1','qiskit/providers/fake_provider/backends/__init__.py')
newtop=names('1.1.0','qiskit/providers/fake_provider/__init__.py')
gone=sorted(n for n in oldb if n[0].isupper() and n not in newtop)
extra=["FakeProvider","FakeProviderForBackendV2","FakeProviderFactory","FakeBackendV2","FakeBackend5QV2","FakeJob","FakeQobj","FakeQasmSimulator","ConfigurableFakeBackend","FakeMumbaiFractionalCX"]
fp=["qiskit.providers.fake_provider."+n for n in sorted(set(gone+extra))]
bc("Fake backends and fake providers in `qiskit.providers.fake_provider` were removed in Qiskit 1.0 (moved to `qiskit_ibm_runtime.fake_provider`): FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend, every fake device (FakeManila, FakeAlmaden, ... and their V2 variants), submodules `backends`, `fake_backend_v2`, `fake_provider`, `fake_job`, `fake_qobj`, `fake_qasm_simulator`, `fake_mumbai_v2`, `utils.configurable_backend`. Retained in 1.1.0: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2. Pulse jobs on fake backends are also no longer supported.",
   [N1('remove-fake-provider-and-backends-2fcf5256c772935f.yaml'),N1('remove-configfake-c009f3d28b4fa12b.yaml'),N1('remove-aer-hooks-1144714bbbdd0fe8.yaml')],"class_removal","reference",
   fp+["qiskit.providers.fake_provider.backends","qiskit.providers.fake_provider.fake_backend_v2","qiskit.providers.fake_provider.fake_provider","qiskit.providers.fake_provider.fake_job","qiskit.providers.fake_provider.fake_qobj","qiskit.providers.fake_provider.fake_qasm_simulator","qiskit.providers.fake_provider.fake_mumbai_v2","qiskit.providers.fake_provider.utils.configurable_backend"],
   "Before: `from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke`  After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke`. `FakeBackend5QV2()` -> `GenericBackendV2(num_qubits=5)` (generic properties; results differ). `ConfigurableFakeBackend` -> a suitable `FakeBackend`.")
# ---- pulse
bc("`qiskit.pulse.instructions.Call` was removed in Qiskit 1.0 (deprecated 0.25); no alternative instruction.",
   [N1('deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml'),RN+'0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml'],"class_removal","reference",
   ["qiskit.pulse.Call","qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call"],
   "Use the pulse builder function `pulse.call(schedule)` inside an active builder context (0.25 note); `Call` has no direct instruction replacement.")
pb=["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]
bc("Pulse builder functions removed in Qiskit 1.0 (injection of circuits/gates into the pulse context, deprecated 0.46): "+", ".join("pulse.builder."+x for x in pb)+". Also `pulse.builder.call` no longer accepts QuantumCircuit/Gate.",
   [N1('remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml')],"method_removal","reference",
   [f"qiskit.pulse.builder.{x}" for x in pb]+[f"qiskit.pulse.{x}" for x in pb if x not in ("call_gate",)],
   "Build schedules from a full schedule: `qc = transpile(qc, backend); sched = schedule(qc, backend); with pulse.build(backend) as s: pulse.call(sched)`; or `backend.defaults().instruction_schedule_map.get('x', (0,))` (V1) / `backend.target['x'][(0,)].calibration` (V2).")
for kw in ("default_transpiler_settings","default_circuit_scheduler_settings"):
    bc(f"The `{kw}` argument of `qiskit.pulse.builder.build` was removed in Qiskit 1.0.",
       [N1('remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml'),"git show 0.23.1:qiskit/pulse/builder.py (build signature)"],"optional_param_removal","call",
       ["qiskit.pulse.build","qiskit.pulse.builder.build"],"Drop the keyword; build schedules from full pulse schedules.",filters={"keywords":[kw]})
dnames=["constant","cos","drag","gaussian","gaussian_deriv","gaussian_square","sawtooth","sech","sech_deriv","sin","square","triangle","zero"]
bc("The discrete pulse library (`qiskit.pulse.library.discrete`: constant, cos, drag, gaussian, gaussian_deriv, gaussian_square, sawtooth, sech, sech_deriv, sin, square, triangle, zero) was removed in Qiskit 1.0. Each has a SymbolicPulse counterpart.",
   [N1('remove-discrete-pulse-library-d7aa098a528161df.yaml')],"method_removal","reference",
   ["qiskit.pulse.library.discrete"]+[f"qiskit.pulse.library.{x}" for x in dnames],
   "Before: `from qiskit.pulse.library import gaussian; gaussian(160, 0.1, 40)`  After: `from qiskit.pulse.library import Gaussian; Gaussian(160, 0.1, 40)` (SymbolicPulse; lowercase function -> CamelCase class, e.g. constant->Constant, drag->Drag, gaussian_square->GaussianSquare). Pulses without a stated one-to-one mapping (cos, sin, sawtooth, triangle, square, sech) -> Cos, Sin, Sawtooth, Triangle, Square, Sech classes (confirm in qiskit/pulse/library/symbolic_pulses.py).",
   "Note names the replacement as 'a SymbolicPulse counterpart' and defers to 0.46 notes; exact signatures per pulse must be checked (argument order and complex amp vs amp/angle may differ).",True)
bc("`qiskit.pulse.library.ParametricPulse` and its legacy subclasses (module `parametric_pulses`) were removed in Qiskit 1.0 (deprecated 0.22).",
   [N1('remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml')],"class_removal","reference",
   ["qiskit.pulse.ParametricPulse","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses"],
   "Use `SymbolicPulse` (and its library subclasses Gaussian, Drag, ...); see SymbolicPulse docs for custom envelopes.")
bc("`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` were removed in Qiskit 1.0.",
   [N1('remove-pulse-scoped-parameters-fa897399900f2ef2.yaml')],"method_removal","reference",
   mem(["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"],["scoped_parameters","search_parameters"]),
   "Use `ScheduleBlock.parameters` and iterate `ScheduleBlock.references`, comparing each subreference's `.parameters` (see issue #11654).")
bc("Pulse-qobj `max_credits` configuration parameter and `max_credits` argument of `assemble` were removed (0.24).",
   [RN+'0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml'],"optional_param_removal","call",
   ["qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler.assemble",{"fqn":"qiskit.qobj.QasmQobjConfig","member":"__init__","uncertain":False},{"fqn":"qiskit.qobj.PulseQobjConfig","member":"__init__","uncertain":False}],
   "Remove the `max_credits=...` argument; no alternative is necessary.",filters={"keywords":["max_credits"]})
# ---- transpiler
bc("`CXDirection` and `CheckCXDirection` transpiler passes were removed in 0.45 (deprecated 0.37).",
   [RN+'0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml'],"class_removal","reference",
   ["qiskit.transpiler.passes.CXDirection","qiskit.transpiler.passes.CheckCXDirection","qiskit.transpiler.passes.utils.cx_direction","qiskit.transpiler.passes.utils.check_cx_direction","qiskit.transpiler.passes.utils.CXDirection","qiskit.transpiler.passes.utils.CheckCXDirection"],
   "`CXDirection(coupling_map)` -> `GateDirection(coupling_map)`; `CheckCXDirection(...)` -> `CheckGateDirection(...)`.")
bc("The `Unroller` pass was removed in Qiskit 1.0 (deprecated 0.45). `BasisTranslator` + `UnrollCustomDefinitions` take an EquivalenceLibrary argument.",
   [N1('remove-deprecated-unroller-4693330708c681e0.yaml'),RN+'0.45/deprecate-unroller-2081d35d6d83e7e9.yaml'],"class_removal","reference",
   ["qiskit.transpiler.passes.Unroller","qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller"],
   "Before: `Unroller(basis_gates)`  After: `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib; PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])`.")
bc("`NoiseAdaptiveLayout` (and the `layout_method='noise_adaptive'` plugin) and `CrosstalkAdaptiveSchedule` passes were removed in Qiskit 1.0 (deprecated 0.46).",
   [N1('remove-old-noise-passes-7e157023a04f5f16.yaml')],"class_removal","reference",
   ["qiskit.transpiler.passes.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule"],
   "NoiseAdaptiveLayout -> `VF2Layout` / `VF2PostLayout`. CrosstalkAdaptiveSchedule has no replacement (use Qiskit 0.46.x). The string `layout_method='noise_adaptive'` is no longer valid (string literals are not located).")
bc("`LinearFunctionsSynthesis` was removed in Qiskit 1.0 (deprecated 0.40); it was a thin wrapper around `HighLevelSynthesis`.",
   [N1('rollup-removals-ce8326ea90c0ad99.yaml')],"class_removal","reference",
   ["qiskit.transpiler.passes.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"],
   "Use `HighLevelSynthesis` instead.")
bc("`BIPMapping` routing pass was removed in 0.45 (deprecated 0.43); replaced by plugin package `qiskit-bip-mapper`.",
   [RN+'0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml'],"class_removal","reference",
   ["qiskit.transpiler.passes.BIPMapping","qiskit.transpiler.passes.routing.BIPMapping","qiskit.transpiler.passes.routing.bip_mapping"],
   "Install the external plugin package `qiskit-bip-mapper` (https://github.com/qiskit-community/qiskit-bip-mapper) and select it through the transpiler plugin interface; consult that package for the plugin name.",
   "Plugin name not stated in the release note; only the package name/URL is given.",True)
bc("Import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `qiskit.transpiler.passes.scheduling.rzx_templates` were removed in Qiskit 1.0.",
   [N1('rollup-removals-ce8326ea90c0ad99.yaml')],"alias_removal","reference",
   ["qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"],
   "Import `RZXCalibrationBuilder`, `RZXCalibrationBuilderNoEcho`, `rzx_templates` directly from `qiskit.transpiler.passes`.")
bc("The `qiskit.transpiler.synthesis` module was removed in Qiskit 1.0 (deprecated 0.46): aqc -> `qiskit.synthesis.unitary.aqc`; AQCSynthesisPlugin -> `qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin`; graysynth -> `qiskit.synthesis.synth_cnot_phase_aam`; cnot_synth -> `qiskit.synthesis.synth_cnot_count_full_pmh`.",
   [N1('remove-transpiler-synthesis-3efbd076905ed141.yaml')],"class_removal","reference",["qiskit.transpiler.synthesis"],
   "Before: `from qiskit.transpiler.synthesis import graysynth`  After: `from qiskit.synthesis import synth_cnot_phase_aam`; `cnot_synth` -> `synth_cnot_count_full_pmh`.")
bc("`qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` was removed in Qiskit 1.0 (deprecated 0.25).",
   [N1('deprecation-passmanager-0.25-95eb9b45b517370a.yaml')],"method_removal","reference",
   ["qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"],"Use `get_vf2_limits` from the same module.")
bc("Legacy pass-manager classes were removed in Qiskit 1.0 (deprecated 0.46): `qiskit.transpiler.runningpassmanager` (RunningPassManager, FlowController), `qiskit.transpiler.fencedobjs` (FencedObject, FencedPropertySet, FencedDAGCircuit), and the top-level `qiskit.transpiler.FlowController`, `FencedDAGCircuit`, `FencedPropertySet`. The `FlowController` factory is replaced by `qiskit.passmanager.{ConditionalController,DoWhileController,FlowControllerLinear}`.",
   [N1('upgrade-pass-manager-98aa64edde67b5bb.yaml'),RN+'0.45/add-passmanager-module-3ae30cff52cb83f1.yaml'],"class_removal","reference",
   ["qiskit.transpiler.runningpassmanager","qiskit.transpiler.fencedobjs","qiskit.transpiler.FlowController","qiskit.transpiler.FencedDAGCircuit","qiskit.transpiler.FencedPropertySet"],
   "Instantiate controllers explicitly: `from qiskit.passmanager import ConditionalController, DoWhileController`. No replacement for Fenced* objects (they were removed with no equivalent).")
for kw,txt in (("condition","condition"),("do_while","do_while"),("max_iteration","max_iteration")):
    ad = "Before: `pm.append(my_pass, condition=cond, do_while=dw)`  After: `pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))` with `from qiskit.passmanager import ConditionalController, DoWhileController`." if kw!="max_iteration" else "Remove `max_iteration`; use `DoWhileController`/set limits on the controller."
    bc(f"`PassManager.append`/`PassManager.replace` no longer accept the `{kw}` keyword (flow-controller keyword sugar and `max_iteration` removed in Qiskit 1.0; the old signature was `append(passes, max_iteration=None, **flow_controller_conditions)`, new is `append(passes)`).",
       [N1('upgrade-pass-manager-98aa64edde67b5bb.yaml'),"git show 0.23.1:qiskit/transpiler/passmanager.py (append/replace); git show 1.1.0:qiskit/transpiler/passmanager.py"],"optional_param_removal","call",
       mem(["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.StagedPassManager"],["append","replace"],unc=False),
       ad,filters={"keywords":[kw]})
bc("`PassManager.passes()` and `StagedPassManager.passes()` were removed in Qiskit 1.0; `ConditionalController.append`, `DoWhileController.append`, `FlowControllerLinear.append` were also removed (controllers are frozen at construction).",
   [N1('upgrade-pass-manager-98aa64edde67b5bb.yaml')],"method_removal","reference",
   mem(["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"],["passes"]),
   "Before: `pm.passes()`  After: `pm.to_flow_controller().tasks` (tuple of tasks; different representation than the old list of dicts).")
bc("`CouplingMap.subgraph` was removed in 0.45 (deprecated 0.20).",
   [RN+'0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml'],"method_removal","reference",
   mem(["qiskit.transpiler.CouplingMap","qiskit.transpiler.coupling.CouplingMap"],["subgraph"]),
   "The note says `reduce` can be used in place of `subgraph` (`CouplingMap.reduce(mapping)`); note it takes a qubit mapping, a different signature.",
   "Note only says `reduce` 'can be used in place'; semantics/argument differ from `subgraph(nodelist)`, not verified against a migration example.",True)
bc("`Target.aquire_alignment` (misspelled attribute) and the `aquire_alignment` constructor keyword were removed in Qiskit 1.0 (deprecated 0.43). The misspelling no longer exists anywhere in qiskit at 1.1.0.",
   [N1('deprecate_aquire_alignment-28f64480ed838328.yaml'),RN+'0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml'],"field_removal","reference",
   mem(["qiskit.transpiler.Target","qiskit.transpiler.target.Target"],["aquire_alignment"]),
   "Before: `Target(aquire_alignment=16)` / `target.aquire_alignment`  After: `Target(acquire_alignment=16)` / `target.acquire_alignment`.")
bc("`Target(...)` keyword `aquire_alignment` removed (ctor argument form of the same rename).",
   [N1('deprecate_aquire_alignment-28f64480ed838328.yaml'),"git show 1.1.0:qiskit/transpiler/target.py (Target.__init__ has acquire_alignment)"],"optional_param_removal","call",
   [{"fqn":"qiskit.transpiler.Target","member":"__init__","uncertain":False},{"fqn":"qiskit.transpiler.target.Target","member":"__init__","uncertain":False}],
   "Rename the keyword: `Target(acquire_alignment=...)`.",filters={"keywords":["aquire_alignment"]})
bc("The `qubit_channel_mapping` argument of `RZXCalibrationBuilder` (and `RZXCalibrationBuilderNoEcho`) was removed in 0.45 (deprecated 0.39). It was the 2nd positional parameter; `verbose` is now 2nd, so positional use silently shifts.",
   [RN+'0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml',"git show 0.23.1/1.1.0:qiskit/transpiler/passes/calibration/rzx_builder.py (__init__)"],"optional_param_removal","call",
   [{"fqn":"qiskit.transpiler.passes.RZXCalibrationBuilder","member":"__init__","uncertain":False},{"fqn":"qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","member":"__init__","uncertain":False},{"fqn":"qiskit.transpiler.passes.calibration.RZXCalibrationBuilder","member":"__init__","uncertain":False},{"fqn":"qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder","member":"__init__","uncertain":False}],
   "Drop `qubit_channel_mapping`; pass `verbose=` by keyword if needed.")
bc("`generate_preset_pass_manager` default `approximation_degree` changed from `None` to `1.0` (no implicit approximation) in Qiskit 1.0, aligning it with `transpile`.",
   [N1('preset-pass-manager-approximation-degree-503198b1974adf79.yaml'),"git show 0.23.1:qiskit/transpiler/preset_passmanagers/__init__.py; git show 1.1.0:... (approximation_degree=1.0)"],"default_value_change","call",
   ["qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.generate_preset_pass_manager"],
   "To keep the old behaviour pass `approximation_degree=None` explicitly.",filters={"omits":[{"name":"approximation_degree","position":14}]})
bc("`qiskit.providers.backend_compat.convert_to_target` defaults changed: `add_delay` False->True and new `filter_faulty=True` (delays added and faulty instructions removed by default) in Qiskit 1.0.",
   [N1('Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml'),"git show 0.23.1/1.1.0:qiskit/providers/backend_compat.py"],"default_value_change","call",
   ["qiskit.providers.backend_compat.convert_to_target"],"To keep the old result pass `add_delay=False, filter_faulty=False`.")
bc("`DAGCircuit.apply_operation_back`/`apply_operation_front` no longer accept `None` for `qargs`/`cargs` (0.45 deprecation, removed in 1.0).",
   [N1('remove-dag-none-be220777dc246803.yaml')],None,"call",
   mem(["qiskit.dagcircuit.DAGCircuit","qiskit.converters.circuit_to_dag"][:1],["apply_operation_back","apply_operation_front"],unc=True),
   "Pass `()` instead of `None`: `dag.apply_operation_back(op, qargs=(), cargs=())`.")
# ---- QI
bc("`PauliTable`, `StabilizerTable`, `random_pauli_table`, `random_stabilizer_table` were removed (0.45; `random_stabilizer_table` deprecated 0.22, tables 0.24).",
   [RN+'0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml',RN+'0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml'],"class_removal","reference",
   ["qiskit.quantum_info.PauliTable","qiskit.quantum_info.StabilizerTable","qiskit.quantum_info.random_pauli_table","qiskit.quantum_info.random_stabilizer_table","qiskit.quantum_info.operators.symplectic.PauliTable","qiskit.quantum_info.operators.symplectic.StabilizerTable","qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table","qiskit.quantum_info.operators.symplectic.random.random_pauli_table","qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table"],
   "Use `PauliList` and `random_pauli_list`. `Clifford.table` -> `Clifford.tableau`.")
bc("`qiskit.quantum_info.pauli_basis` no longer accepts the `pauli_list` argument (always returns PauliList).",
   [RN+'0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml'],"optional_param_removal","call",
   ["qiskit.quantum_info.pauli_basis","qiskit.quantum_info.operators.pauli_basis","qiskit.quantum_info.operators.symplectic.pauli_basis","qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis"],"Drop `pauli_list=...`.",filters={"keywords":["pauli_list"]})
bc("The `qiskit.quantum_info.synthesis` module was removed in Qiskit 1.0 (deprecated 0.46). `OneQubitEulerDecomposer`, `TwoQubitBasisDecomposer`, `XXDecomposer`, `two_qubit_cnot_decompose` (also exported from `qiskit.quantum_info`) moved to `qiskit.synthesis`; `cnot_rxx_decompose`, `decompose_clifford`, `decompose_cnotdihedral` were removed.",
   [N1('remove_qinfo_synthesis-1917c7ccfcc62180.yaml'),N1('deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml')],"class_removal","reference",
   ["qiskit.quantum_info.synthesis","qiskit.quantum_info.OneQubitEulerDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer","qiskit.quantum_info.XXDecomposer","qiskit.quantum_info.two_qubit_cnot_decompose","qiskit.quantum_info.decompose_clifford" ],
   "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer`  After: `from qiskit.synthesis import OneQubitEulerDecomposer` (likewise TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). `decompose_clifford` -> `qiskit.synthesis.synth_clifford_full`; `decompose_cnotdihedral` -> `synth_cnotdihedral_full`; `cnot_rxx_decompose` has no replacement.")
bc("`Pauli(...)` no longer accepts separate `z` and `x` arrays (0.45). New signature is `Pauli(data=None)`; any call with 2+ arguments breaks.",
   [RN+'0.45/remove_8070-09b64e3a2aca1c2d.yaml',"git show 0.23.1:qiskit/quantum_info/operators/symplectic/pauli.py; git show 1.1.0:... (__init__(self, data=None))"],"optional_param_removal","call",
   [{"fqn":"qiskit.quantum_info.Pauli","member":"__init__","uncertain":False},{"fqn":"qiskit.quantum_info.operators.symplectic.pauli.Pauli","member":"__init__","uncertain":False},{"fqn":"qiskit.quantum_info.operators.Pauli","member":"__init__","uncertain":False}],
   "Before: `Pauli(z, x)` / `Pauli(z=z, x=x)`  After: `Pauli((z, x))` or `Pauli((z, x, phase))`.",filters={"minArgs":2,"maxArgs":4})
bc("`Pauli(label=...)` keyword removed (0.45); pass the label positionally.",
   [RN+'0.45/remove_8070-09b64e3a2aca1c2d.yaml'],"optional_param_removal","call",
   [{"fqn":"qiskit.quantum_info.Pauli","member":"__init__","uncertain":False},{"fqn":"qiskit.quantum_info.operators.symplectic.pauli.Pauli","member":"__init__","uncertain":False},{"fqn":"qiskit.quantum_info.operators.Pauli","member":"__init__","uncertain":False}],
   "Before: `Pauli(label='XYZ')`  After: `Pauli('XYZ')`.",filters={"keywords":["label"]})
bc("Importing from `qiskit.quantum_info.operators.pauli` is no longer possible (0.45; deprecated 0.21).",
   [RN+'0.45/remove_8070-09b64e3a2aca1c2d.yaml'],"alias_removal","reference",["qiskit.quantum_info.operators.pauli"],
   "Before: `from qiskit.quantum_info.operators.pauli import Pauli`  After: `from qiskit.quantum_info import Pauli`.")
# ---- circuit
bc("`Bit.register` and `Bit.index` properties were removed in Qiskit 1.0 (deprecated 0.25).",
   [N1('fixes_10744-83e5f33f5db74a22.yaml')],"field_removal","read",
   mem(["qiskit.circuit.Bit","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.AncillaQubit","qiskit.circuit.bit.Bit","qiskit.circuit.quantumregister.Qubit","qiskit.circuit.classicalregister.Clbit","qiskit.circuit.quantumregister.AncillaQubit"],["register","index"]),
   "Use `QuantumCircuit.find_bit(bit)`, which returns the index and containing registers within that circuit.")
bc("`IntegerComparator.num_ancilla_qubits` was removed in Qiskit 1.0 (deprecated 0.23); the property `num_ancillas` (QuantumCircuit attribute) is the replacement.",
   [N1('5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml'),"git show 0.23.1:qiskit/circuit/library/arithmetic/integer_comparator.py (deprecated property returns self.num_ancillas)"],"field_removal","read",
   mem(["qiskit.circuit.library.IntegerComparator","qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator"],["num_ancilla_qubits"],unc=False),
   "Before: `comparator.num_ancilla_qubits`  After: `comparator.num_ancillas`.")
bc("Setting `QuantumCircuit.metadata` to `None` raises (1.0; deprecated 0.43). It must be a dict.",
   [N1('rollup-removals-ce8326ea90c0ad99.yaml'),RN+'0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml'],None,"write",
   mem(QC,["metadata"]),"Before: `qc.metadata = None`  After: `qc.metadata = {}`.")
bc("`Register.name_format` was removed in Qiskit 1.0 (deprecated 0.40); register names are unrestricted.",
   [N1('rollup-removals-ce8326ea90c0ad99.yaml')],"field_removal","read",
   mem(["qiskit.circuit.Register","qiskit.circuit.register.Register","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister"],["name_format"],unc=False),
   "Use the regex `[a-z][a-zA-Z0-9_]*` if validation is still wanted; no attribute replacement.")
bc("Module `qiskit.circuit.qpy_serialization` was removed in Qiskit 1.0 (deprecated 0.40).",
   [N1('rollup-removals-ce8326ea90c0ad99.yaml')],"alias_removal","reference",["qiskit.circuit.qpy_serialization"],"Use `qiskit.qpy` (`qpy.dump`, `qpy.load`).")
bc("`qiskit.qpy.dump` keyword `circuits` (alias of `programs`) was removed in 0.45.",
   [RN+'0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml',"git show 0.23.1:qiskit/qpy/interface.py (@deprecate_arguments({'circuits': 'programs'}))"],"optional_param_removal","call",
   ["qiskit.qpy.dump","qiskit.qpy.interface.dump"],"Before: `qpy.dump(circuits=qc, file_obj=f)`  After: `qpy.dump(programs=qc, file_obj=f)` (or positional).",filters={"keywords":["circuits"]})
bc("`qiskit.circuit.Int1`, `Int2`, `classical_function`, `BooleanExpression` can no longer be imported from `qiskit.circuit` (removed from the module `__getattr__` in 1.0; deprecated 0.22).",
   [N1('remove-cfun-toplevel-5d0d58bed83d57ed.yaml'),"git show 0.23.1:qiskit/circuit/__init__.py (lazy _DEPRECATED_NAMES) vs 1.1.0"],"alias_removal","reference",
   ["qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.classical_function","qiskit.circuit.BooleanExpression"],
   "Import from `qiskit.circuit.classicalfunction` (requires `tweedledum`).")
bc("`DAGDepNode.condition` attribute removed (0.24; deprecated 0.18).",
   [RN+'0.24/6110-709f6fa891bdb26b.yaml'],"field_removal","read",
   mem(["qiskit.dagcircuit.DAGDepNode","qiskit.dagcircuit.dagdepnode.DAGDepNode"],["condition"],unc=False),
   "Use `node.op.condition` when the node is an `op` node.")
# ---- visualization
bc("`qiskit.visualization.qcstyle` module removed in Qiskit 1.0 (deprecated 0.39); and the pulse-visualization legacy classes (`SchedStyle`, `PulseStyle`, `matplotlib.*`, `interpolation.*`; package `qiskit.visualization.pulse`) removed (deprecated 0.40).",
   [N1('iqp-default-1.0-d9335e866ac8fdbc.yaml'),N1('remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml')],"class_removal","reference",
   ["qiskit.visualization.qcstyle","qiskit.visualization.pulse","qiskit.visualization.SchedStyle","qiskit.visualization.PulseStyle"],
   "`qiskit.visualization.qcstyle` -> `qiskit.visualization.circuit.qcstyle`; pulse drawing -> `qiskit.visualization.pulse_drawer`.")
bc("`qiskit.visualization.state_visualization.num_to_latex_ket` and `numbers_to_latex_terms` were removed in Qiskit 1.0.",
   [N1('fix_11143-d32a262538873a9d.yaml')],"method_removal","reference",
   ["qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"],
   "Use Sympy's `nsimplify` and `latex` for similar functionality.",
   "Note gives no concrete Before->After; only names Sympy functions.",True)
sv=["plot_state_hinton","plot_bloch_multivector","plot_state_city","plot_state_paulivec","plot_state_qsphere"]
bc("The `rho` keyword (replaced by `state`) of plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec, plot_state_qsphere was removed in 0.45.",
   [RN+'0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml'],"optional_param_removal","call",
   [f"qiskit.visualization.{x}" for x in sv]+[f"qiskit.visualization.state_visualization.{x}" for x in sv],
   "Before: `plot_state_city(rho=dm)`  After: `plot_state_city(state=dm)` (or positional).",filters={"keywords":["rho"]})
bc("The default Matplotlib circuit-drawer style changed from `\"clifford\"` to `\"iqp\"` in Qiskit 1.0 (a FutureWarning in 0.45): `circuit.draw('mpl')` output changes silently.",
   [N1('iqp-default-1.0-d9335e866ac8fdbc.yaml'),RN+'0.45/change-mpl-default-55c19d84713f276c.yaml'],None,"call",
   mem(QC,["draw"],unc=False)+["qiskit.visualization.circuit_drawer"],
   "To keep the old look pass `style='clifford'`: `circuit.draw('mpl', style='clifford')`.",
   "Only affects output='mpl' calls; the output kind is not filtered (cannot be expressed reliably).",True)
# ---- misc modules
bc("`qiskit.scheduler.utils` (format_meas_map, measure, measure_all) was removed in 0.45 (deprecated 0.15); `qiskit.qobj.Qobj` was removed in 0.45 (deprecated 0.19).",
   [RN+'0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml',RN+'0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml',RN+'0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml'],"class_removal","reference",
   ["qiskit.scheduler.utils","qiskit.qobj.Qobj"],
   "`qiskit.scheduler.utils.format_meas_map` -> `qiskit.pulse.utils.format_meas_map`; `measure`/`measure_all` -> `qiskit.pulse.macros.measure`/`measure_all`; `Qobj` -> `QasmQobj` or `PulseQobj`.")
bc("`PrimitiveJob.submit` and `PrimitiveJob.wait_for_final_state` were removed in Qiskit 1.0 (deprecated 0.46); `PrimitiveJob` now derives from `BasePrimitiveJob` instead of `JobV1`.",
   [N1('update-primitive-job-f5c9b31f68c3ec3d.yaml')],"method_removal","reference",
   mem(["qiskit.primitives.PrimitiveJob","qiskit.primitives.primitive_job.PrimitiveJob"],["submit","wait_for_final_state"],unc=False),
   "Do not call them; jobs are submitted by `run()`; use `job.result()` to wait.")
bc("`PulseBackendConfiguration.control(..., channel=...)` argument removed in 0.45 (deprecated 0.19).",
   [RN+'0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml'],"optional_param_removal","call",
   mem(["qiskit.providers.models.PulseBackendConfiguration","qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"],["control"],unc=False),
   "Use the `qubits` argument instead of `channel`.",filters={"keywords":["channel"]})
bc("`QuantumVolume` random-number use changed in 1.1: a fixed seed gives a different circuit, and the internal UnitaryGates no longer carry the `su4_<seed>` label.",
   [N1('qv-perf-be76290f472e4777.yaml','1.1')],None,"call",["qiskit.circuit.library.QuantumVolume","qiskit.circuit.library.quantum_volume.QuantumVolume"],
   "No code change; regenerate any stored reference circuits/results, and read matrices through `Gate.to_matrix()` rather than label.")
bc("`transpile` no longer broadcasts lists of argument values over a list of circuits (removed in 0.25, deprecated 0.23): e.g. `transpile([qc]*6, coupling_map=[cm1,...])`.",
   [RN+'0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml'],None,"call",["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"],
   "Call transpile once per circuit: `results = [transpile(qc, coupling_map=cm) for cm in cmaps]` (or use `parallel_map`).",
   "Only calls that pass a list for a non-circuit argument are affected; no sound argFilter can express that, so every transpile call is listed and must be judged.",True)
# ---- Singleton gates
sg=["DCXGate","ECRGate","HGate","IGate","iSwapGate","SGate","SdgGate","SwapGate","SXGate","SXdgGate","TGate","TdgGate","XGate","RCCXGate","RC3XGate","YGate","ZGate","CHGate","CSGate","CSdgGate","CSwapGate","CSXGate","CXGate","CCXGate","C3SXGate","C3XGate","C4XGate","CYGate","CZGate","Measure","Reset"]
tg=[]
for g in sg:
    ents=["qiskit.circuit.library."+g] if g not in("Measure","Reset") else ["qiskit.circuit."+g]
    tg+=mem(ents,["label","duration","unit","condition"],unc=False)
bc("The standard gates (DCX, ECR, H, I, iSwap, S, Sdg, Swap, SX, SXdg, T, Tdg, X, RCCX, RC3X, Y, Z, CH, CS, CSdg, CSwap, CSX, CX, CCX, C3SX, C3X, C4X, CY, CZ; Measure and Reset in 1.0) became immutable singletons in 0.45: setting `label`, `duration`, `unit`, `condition` (and `ctrl_state`) after construction raises. Instances are shared, and `type(XGate()) is XGate` no longer holds.",
   [RN+'0.45/singletons-83782de8bd062cbc.yaml',N1('singletonize-instructions-78723f68cd0ac03f.yaml')],"attribute_type_change" if False else None,"write",tg,
   "Before: `g = XGate(); g.label = 'x'`  After: `g = XGate(label='x')` (mutable instance) or `g = XGate().to_mutable(); g.label = 'x'`; condition via `g.c_if(...)`; use `isinstance` not `type(...) is`.",
   "Entry points limited to `qiskit.circuit.library.<Gate>` (and `qiskit.circuit.<Measure|Reset>`); deep module paths, `ctrl_state` writes and instances created by other routes (e.g. `circuit.data[i].operation`) are not enumerated.",True)
# ---- Environment / config
bc("Python 3.7 support was dropped in 0.25 (3.8 minimum). Python 3.8 support is deprecated in 1.1 and removed in 1.3.0.",
   [RN+'0.25/drop-python3.7-8689e1fa349a49df.yaml',N1('deprecate-3.8-a9db071fa3c85b1a.yaml','1.1')],None,"environment",None,"Run on Python >= 3.8 (>= 3.9 recommended).")
bc("Dependency changes across the range: `symengine>=0.11` is a hard requirement on all platforms (1.0); `rustworkx>=0.14.0` (1.0); `psutil` dependency removed, changing default `parallel_map` process counts (1.0); `graphviz` required by plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout (0.45); `qiskit-algorithms`, `qiskit-aer`, `qiskit-ibm-provider`/`qiskit-ibm-runtime` must be installed explicitly for functionality moved out of qiskit; the `toqm` and `bip-mapper` setuptools extras were removed (0.45).",
   [N1('platform-support-f7f693aaf5dec044.yaml'),N1('symengine_1-c907ed541eeb9a02.yaml'),N1('add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml'),N1('psutil-dependancy-removed-bf5366f516d92378.yaml'),RN+'0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml',RN+'0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml'],None,"environment",None,
   "Update requirements: `qiskit>=1.1`, `symengine>=0.11`, `rustworkx>=0.14`, plus `qiskit-aer`, `qiskit-algorithms`, `qiskit-ibm-runtime`/`qiskit-ibm-provider` as needed; set `num_processes`/`QISKIT_NUM_PROCS` to control parallelism.")
bc("The pip distribution `qiskit` changed identity: `qiskit` 0.x was a metapackage (qiskit-terra + qiskit-aer + qiskit-ibmq-provider); since 0.45 the `qiskit` distribution is the terra code itself (commit e91947e1b 'Replace qiskit metapackage with qiskit-terra'). Aer and IBMQ provider are no longer installed transitively, and an in-place upgrade from 0.41 leaves stale `qiskit-terra` files behind.",
   ["git show e91947e1b (library clone)"],None,"environment",None,"Create a fresh environment; `pip install qiskit qiskit-aer` (+ `qiskit-ibm-provider`/`qiskit-ibm-runtime` if used). Do not upgrade in place over qiskit-terra.",
   "The contents of the 0.41.0 metapackage are not in the library clone (it holds the terra code at tag 0.23.1); this is inferred from the replacing commit message and the 1.0 notes.",True)
json.dump({"breaking_changes":BCS},open('/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.41.0-1.1.0__r2/work/bc_final_list.json','w'),indent=1)
print(len(BCS),'BCs',sum(len(b['Changed_object'].get('targets',[])) for b in BCS),'targets')
