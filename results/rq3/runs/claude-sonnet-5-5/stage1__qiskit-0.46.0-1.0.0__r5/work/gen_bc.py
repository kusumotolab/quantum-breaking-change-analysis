import json
N="releasenotes/notes/1.0/"
bcs=[]
def add(desc,ref,typ,targets=None,adapt="",bct=None,req=None,filters=None,modname=None):
    co={"type":typ}
    if targets is not None:
        co["targets"]=[t if isinstance(t,dict) else {"fqn":t,"member":None} for t in targets]
    if filters: co["argFilters"]=filters
    if modname: co["moduleName"]=modname
    bcs.append({"Id":len(bcs),"Reference":[N+r if r.endswith(".yaml") else r for r in ref],"BC_description":desc,
      "bc_type":bct,"Changed_object":co,"Adaptation_method":adapt,
      "RequireInfo":req or "","RequireInfoFlag":bool(req)})
def mem(fqns,member,unc=False):
    out=[]
    for f in fqns:
        d={"fqn":f,"member":member}
        d["uncertain"]=bool(unc)
        out.append(d)
    return out
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
PF="qiskit.providers.fake_provider"

add("Qiskit 1.0 is one package named `qiskit` (no more `qiskit-terra` + `qiskit` metapackage). In-place upgrade is impossible; `qiskit-terra` dependencies must become `qiskit`. Source: qiskit/__init__.py at 0.46.0 looks up `qiskit-terra` metadata; 1.0.0 does not.",
 ["terra-nullius-7ef598626d8118c1.yaml"],"environment",adapt="Create a new virtual environment and `pip install 'qiskit>=1.0'`; replace `qiskit-terra` requirements with `qiskit`.",
 req="Environment/packaging change; not locatable in code. Stage 2 should inspect dependency manifests.")
add("`qiskit.Aer` (lazy AerWrapper in qiskit/__init__.py at 0.46.0) is removed in 1.0.0 (absent from qiskit/__init__.py).",
 ["remove-aer-hooks-1144714bbbdd0fe8.yaml"],"reference",["qiskit.Aer"],
 "Before: `from qiskit import Aer` -> After: `from qiskit_aer import Aer` (drop-in replacement; requires qiskit-aer).","alias_removal")
add("The import redirect `qiskit.providers.aer` -> `qiskit_aer` (QiskitElementImport hook in qiskit/__init__.py at 0.46.0) is removed; importing from `qiskit.providers.aer` fails in 1.0.0.",
 ["remove-aer-hooks-1144714bbbdd0fe8.yaml"],"reference",["qiskit.providers.aer"],
 "Before: `from qiskit.providers.aer import AerSimulator` -> After: `from qiskit_aer import AerSimulator`.","alias_removal")
add("`qiskit.IBMQ` alias (IBMQWrapper in qiskit/__init__.py at 0.46.0) is removed in 1.0.0.",
 ["remove-ibmq-4bb57a04991da9af.yaml"],"reference",["qiskit.IBMQ"],
 "Migrate to the `qiskit-ibm-provider` package (see migration guide linked in the note); e.g. `from qiskit_ibm_provider import IBMProvider`. The exact mapping depends on how IBMQ was used.","alias_removal",
 req="Note gives only a link to a migration guide notebook (not fetched); exact Before->After depends on client usage.")
add("Modules `qiskit.tools.jupyter` and `qiskit.tools.monitor` removed (dirs present at 0.46.0, absent at 1.0.0). `qiskit.tools.jupyter.library.qasm_widget` also gone.",
 ["remove-ibmq-4bb57a04991da9af.yaml","remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],"reference",["qiskit.tools.jupyter","qiskit.tools.monitor"],
 "No in-package replacement; similar functionality in `qiskit_ibm_provider.jupyter` (qiskit-ibm-provider). Job monitoring has no replacement named by the notes.","class_removal",
 req="No concrete Before->After for qiskit.tools.monitor / jupyter magics; fix depends on client usage.")
add("`qiskit.test.mock` import path removed, and the whole `qiskit.test` package is no longer public/present in 1.0.0.",
 ["remove-ibmq-4bb57a04991da9af.yaml","remove-qiskit-test-8f3f43ed2a185f2f.yaml"],"reference",["qiskit.test","qiskit.test.mock"],
 "`qiskit.test.mock` -> `qiskit_ibm_runtime.fake_provider` (or `qiskit.providers.fake_provider.GenericBackendV2`). No replacement for the rest of `qiskit.test`; use own test harness.","class_removal",
 req="No official replacement for qiskit.test base classes (e.g. QiskitTestCase); notes say none is provided.")
add("The whole `qiskit.tools` package is removed in 1.0.0 (present at 0.46.0): `qiskit.tools.visualization`, `qiskit.tools.events`/`progressbar`, `qiskit.tools.parallel_map` etc.",
 ["remove-tools-2d13fc5ec1f45336.yaml"],"reference",["qiskit.tools"],
 "`from qiskit.tools import parallel_map` -> `from qiskit.utils import parallel_map` (exists in qiskit/utils/__init__.py at 1.0.0). `qiskit.tools.visualization` -> `qiskit.visualization`. `qiskit.tools.events`/`progressbar`: no replacement (use tqdm).","class_removal")
add("`qiskit.execute` / `qiskit.execute_function.execute` removed (qiskit/execute_function.py absent at 1.0.0; not exported in qiskit/__init__.py).",
 ["remove-execute-699e9aca1662c174.yaml"],"reference",["qiskit.execute","qiskit.execute_function"],
 "Before: `job = execute(circuit, backend)` -> After: `job = backend.run(transpile(circuit, backend))`, or `BackendSampler(backend).run(circuit)`.","method_removal")
add("`qiskit.__qiskit_version__` removed in 1.0.0.",
 ["__qiskit_version__11305-bcf134513641462b.yaml"],"reference",["qiskit.__qiskit_version__"],
 "Before: `qiskit.__qiskit_version__` -> After: `qiskit.__version__`.","field_removal")
add("`qiskit.BasicAer` and the `qiskit.providers.basicaer` package (BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy) are removed (directory absent at 1.0.0).",
 ["refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],"reference",["qiskit.BasicAer","qiskit.providers.basicaer"],
 "BasicAer.get_backend('qasm_simulator') -> `from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator')` (or `BasicSimulator()`); statevector -> `quantum_info.Statevector(qc)`; unitary -> `quantum_info.Operator(qc).data`. Note: no global instance; results differ in type for statevector/unitary use.","class_removal")
add("`qiskit.algorithms` removed (present at 0.46.0, absent at 1.0.0).",
 ["remove-qiskit-algorithms-a43541fe24b72208.yaml"],"reference",["qiskit.algorithms"],
 "Install `qiskit-algorithms` and change imports `qiskit.algorithms` -> `qiskit_algorithms`. Primitive-based algorithms only; legacy QuantumInstance-based algorithms have no equivalent.","class_removal",
 req="The standalone-package API differs in places (e.g., algorithm_globals location); only the package name mapping is documented in this note.")
add("`qiskit.opflow` removed (present at 0.46.0, absent at 1.0.0).",
 ["remove-opflow-qi-utils-3debd943c65b17da.yaml"],"reference",["qiskit.opflow"],
 "Follow the Opflow Migration Guide (https://qisk.it/opflow_migration); typically use `qiskit.quantum_info` operators and primitives.","class_removal",
 req="Migration is in an external guide (not fetched); mapping depends on which opflow classes are used.")
add("Legacy execution utilities removed from `qiskit.utils`: `QuantumInstance`, `backend_utils`, `mitigation`, `measurement_error_mitigation`, `run_circuits` (files absent at 1.0.0).",
 ["remove-opflow-qi-utils-3debd943c65b17da.yaml"],"reference",
 ["qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits"],
 "Replace with primitives (Sampler/Estimator, BackendSampler/BackendEstimator); see QuantumInstance Migration Guide https://qisk.it/qi_migration.","class_removal",
 req="Migration is in an external guide (not fetched); mapping depends on QuantumInstance usage.")
add("Algorithm-related utils removed from `qiskit.utils`: modules `arithmetic`, `circuit_utils`, `entangler_map`, `name_unnamed_args`, `validation`, and `algorithm_globals` (files absent at 1.0.0).",
 ["remove-algorithm-utils-707648b69af439dc.yaml"],"reference",
 ["qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals"],
 "`qiskit.utils.algorithm_globals` / `qiskit.utils.validation` -> `qiskit_algorithms.utils` (note says they migrated there). For arithmetic/circuit_utils/entangler_map/name_unnamed_args no replacement is named.","class_removal",
 req="Note names a replacement only for validation and algorithm_globals; the others have no documented replacement. Individual function names in these modules were not enumerated.")
add("`qiskit.extensions` module removed. Gate classes live in `qiskit.circuit.library`; `SingleQubitUnitary`, `Snapshot`, `ExtensionError` removed.",
 ["remove-extensions-ce520ba419c93c58.yaml"],"reference",["qiskit.extensions"],
 "`from qiskit.extensions import UnitaryGate` -> `from qiskit.circuit.library import UnitaryGate` (likewise Initialize, DiagonalGate, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, HamiltonianGate; MCGupDiag from qiskit.circuit.library.generalized_gates.mcg_up_diag). SingleQubitUnitary -> UnitaryGate. Snapshot: use Aer save instructions.","class_removal")
add("QuantumCircuit convenience methods tied to qiskit.extensions removed: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz (defs absent in qiskit/circuit/quantumcircuit.py at 1.0.0).",
 ["remove-extensions-ce520ba419c93c58.yaml"],"call",
 [d for m in ["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"] for d in mem(QC,m,True)],
 "Append the instruction directly, e.g. `qc.append(DiagonalGate(diag), qubits)`, `qc.append(Isometry(iso, 0, 0), qubits)`, `qc.append(UCGate(gates), qubits)`, `qc.append(HamiltonianGate(h, t), qubits)`, `qc.append(UnitaryGate(u), qubits)` (classes from qiskit.circuit.library). Per-method mapping beyond the note's list is not given.","method_removal",
 req="Release note only says the operations can be performed by appending the appropriate instruction; exact class-per-method mapping (e.g. ucrx -> UCRXGate) is stated only partly.")
add("Duplicate QuantumCircuit methods removed: cnot, toffoli, fredkin, mct, i (defs absent at 1.0.0).",
 ["remove-extensions-ce520ba419c93c58.yaml"],"call",
 [d for m in ["cnot","toffoli","fredkin","mct","i"] for d in mem(QC,m,True)],
 "`qc.cnot`->`qc.cx`; `qc.toffoli`->`qc.ccx`; `qc.fredkin`->`qc.cswap`; `qc.mct`->`qc.mcx`; `qc.i`->`qc.id`.","method_removal")
add("`QuantumCircuit.bind_parameters` removed (def absent at 1.0.0).",
 ["remove-bind-parameters-13da38072c28a881.yaml"],"call",mem(QC,"bind_parameters",True),
 "Before: `qc.bind_parameters(values)` -> After: `qc.assign_parameters(values)` (drop-in with defaults; note assign_parameters has inplace=False default same as old behaviour).","method_removal")
add("`QuantumCircuit.qasm()` removed (def absent at 1.0.0).",
 ["remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],"call",mem(QC,"qasm",True),
 "Before: `qc.qasm()` -> After: `from qiskit import qasm2; qasm2.dumps(qc)` (or `qasm2.dump(qc, file)`).","method_removal")
add("`QuantumCircuit.header` and `QuantumCircuit.extension_lib` data attributes removed (classproperties at quantumcircuit.py:355/367 at 0.46.0, absent at 1.0.0).",
 ["remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],"read",
 [d for m in ["header","extension_lib"] for d in mem(QC,m,True)],
 "No replacement; they were internal details of the legacy OpenQASM 2 exporter.","field_removal")
add("Legacy OpenQASM 2 parser package `qiskit.qasm` removed (only data files remain; no __init__.py at 1.0.0), and `qiskit.converters.ast_to_dag` removed.",
 ["remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],"reference",["qiskit.qasm","qiskit.converters.ast_to_dag"],
 "Use `qiskit.qasm2`: `QuantumCircuit.from_qasm_str(s)` / `QuantumCircuit.from_qasm_file(path)` / `qasm2.loads` / `qasm2.load`; for DAG: `circuit_to_dag(QuantumCircuit.from_qasm_str(s))`.","class_removal")
add("`QuantumRegister.qasm()` and `ClassicalRegister.qasm()` removed (defs at quantumregister.py:71 / classicalregister.py:70 at 0.46.0; absent at 1.0.0).",
 ["rollup-removals-ce8326ea90c0ad99.yaml"],"call",
 mem(["qiskit.QuantumRegister","qiskit.circuit.QuantumRegister","qiskit.circuit.quantumregister.QuantumRegister"],"qasm",True)+mem(["qiskit.ClassicalRegister","qiskit.circuit.ClassicalRegister","qiskit.circuit.classicalregister.ClassicalRegister"],"qasm",True),
 "No replacement needed; to export OpenQASM 2 use `qasm2.dump`/`qasm2.dumps`.","method_removal")
add("`qiskit.providers.fake_provider` legacy fake providers/backends removed: FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackendV2LegacyQubitProps, FakeBackend5QV2, FakeBackendSimple, FakeQasmSimulator, FakeJob, FakeQobj, FakeMumbaiFractionalCX, ConfigurableFakeBackend, and all `FakeXxx`/`FakeXxxV2` device backends from `.backends` (e.g. FakeVigo, FakeSherbrooke). Remaining at 1.0.0: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2.",
 ["remove-fake-provider-and-backends-2fcf5256c772935f.yaml","remove-configfake-c009f3d28b4fa12b.yaml"],"reference",
 [PF+"."+n for n in ["FakeProvider","FakeProviderForBackendV2","FakeProviderFactory","FakeBackendV2","FakeBackendV2LegacyQubitProps","FakeBackend5QV2","FakeBackendSimple","FakeQasmSimulator","FakeJob","FakeQobj","FakeMumbaiFractionalCX","ConfigurableFakeBackend"]]+
 [PF+".fake_backends",PF+".fake_backend_v2",PF+".fake_provider",PF+".fake_job",PF+".fake_qobj",PF+".fake_qasm_simulator",PF+".fake_mumbai_v2",PF+".backends",PF+".utils.configurable_backend"]+
 [PF+"."+n for n in "FakeAlmadenV2 FakeArmonkV2 FakeAthensV2 FakeAuckland FakeBelemV2 FakeBoeblingenV2 FakeBogotaV2 FakeBrooklynV2 FakeBurlingtonV2 FakeCairoV2 FakeCambridgeV2 FakeCasablancaV2 FakeEssexV2 FakeGeneva FakeGuadalupeV2 FakeHanoiV2 FakeJakartaV2 FakeJohannesburgV2 FakeKolkataV2 FakeLagosV2 FakeLimaV2 FakeLondonV2 FakeManhattanV2 FakeManilaV2 FakeMelbourneV2 FakeMontrealV2 FakeMumbaiV2 FakeNairobiV2 FakeOslo FakeOurenseV2 FakeParisV2 FakePerth FakePrague FakePoughkeepsieV2 FakeQuitoV2 FakeRochesterV2 FakeRomeV2 FakeSantiagoV2 FakeSherbrooke FakeSingaporeV2 FakeSydneyV2 FakeTorontoV2 FakeValenciaV2 FakeVigoV2 FakeWashingtonV2 FakeYorktownV2 FakeAlmaden FakeArmonk FakeAthens FakeBelem FakeBoeblingen FakeBogota FakeBrooklyn FakeBurlington FakeCairo FakeCambridge FakeCambridgeAlternativeBasis FakeCasablanca FakeEssex FakeGuadalupe FakeHanoi FakeJakarta FakeJohannesburg FakeKolkata FakeLagos FakeLima FakeLondon FakeManhattan FakeManila FakeMelbourne FakeMontreal FakeMumbai FakeNairobi FakeOurense FakeParis FakePoughkeepsie FakeQuito FakeRochester FakeRome FakeRueschlikon FakeSantiago FakeSingapore FakeSydney FakeTenerife FakeTokyo FakeToronto FakeValencia FakeVigo FakeWashington FakeYorktown".split()],
 "`pip install qiskit-ibm-runtime`; `from qiskit.providers.fake_provider import FakeSherbrooke` -> `from qiskit_ibm_runtime.fake_provider import FakeSherbrooke` (same for FakeProvider etc.). Special-purpose V2 fakes: `FakeBackend5QV2()` -> `GenericBackendV2(num_qubits=5)` (different generated results). ConfigurableFakeBackend: use a suitable FakeBackend / GenericBackendV2.","class_removal",
 req="Replacement for FakeBackendV2LegacyQubitProps / FakeBackendSimple / ConfigurableFakeBackend only loosely stated (GenericBackendV2 / 'a suitable FakeBackend'). Device list enumerated from backends/__init__.py at 0.46.0.")
add("Aer-based pulse simulation no longer supported in fake backends (note only; behaviour). Not locatable.",
 ["remove-aer-hooks-1144714bbbdd0fe8.yaml"],"environment",adapt="Use Qiskit Dynamics for pulse-level simulation.",req="Behavioural/environment; no concrete API named.")
add("`qiskit.transpiler.passes.basis.Unroller` removed (file absent at 1.0.0; absent from qiskit.transpiler.passes).",
 ["remove-deprecated-unroller-4693330708c681e0.yaml"],"reference",["qiskit.transpiler.passes.Unroller","qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller"],
 "Before: `Unroller(basis_gates)` -> After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `std_eqlib = StandardEquivalenceLibrary` from qiskit.circuit.library.standard_gates.equivalence_library.","class_removal")
add("`NoiseAdaptiveLayout` and `CrosstalkAdaptiveSchedule` transpiler passes removed; layout_method plugin name \"noise_adaptive\" removed.",
 ["remove-old-noise-passes-7e157023a04f5f16.yaml"],"reference",
 ["qiskit.transpiler.passes.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.scheduling.crosstalk_adaptive_schedule"],
 "NoiseAdaptiveLayout -> `VF2Layout` / `VF2PostLayout`. CrosstalkAdaptiveSchedule: no replacement (use Qiskit 0.46.x).","class_removal",
 req="The string layout_method=\"noise_adaptive\" in transpile() is not locatable by name patterns. crosstalk module path assumed from class location, not individually confirmed.")
add("`LinearFunctionsSynthesis` pass removed (absent from qiskit.transpiler.passes at 1.0.0).",
 ["rollup-removals-ce8326ea90c0ad99.yaml"],"reference",["qiskit.transpiler.passes.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"],
 "Use `HighLevelSynthesis` instead.","class_removal")
add("Import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `qiskit.transpiler.passes.scheduling.rzx_templates` removed.",
 ["rollup-removals-ce8326ea90c0ad99.yaml"],"reference",["qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"],
 "`from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, rzx_templates`.","alias_removal")
add("`TwoQubitBasisDecomposer.__call__` no longer accepts the deprecated `target` keyword alias (0.46.0 has `@deprecate_arg` at two_qubit_decompose.py:1089; 1.0.0 signature is `(unitary, basis_fidelity=None, approximate=True, *, _num_basis_uses=None)`).",
 ["rollup-removals-ce8326ea90c0ad99.yaml"],"call",mem(["qiskit.synthesis.TwoQubitBasisDecomposer","qiskit.synthesis.two_qubit.TwoQubitBasisDecomposer","qiskit.synthesis.two_qubit.two_qubit_decompose.TwoQubitBasisDecomposer"],"__call__"),
 "Pass the unitary positionally first, or use `unitary=` keyword instead of `target=`.","optional_param_removal",
 req="Instances are called as `decomposer(...)`; the locator may not trace instance calls. Filter `kw:target` not applied because `__call__` member matching on instances is unverified; check calls using keyword `target`.")
add("`QuantumCircuit.metadata` can no longer be set to None (must be a dict).",
 ["rollup-removals-ce8326ea90c0ad99.yaml"],"write",mem(QC,"metadata",True),
 "Before: `qc.metadata = None` -> After: `qc.metadata = {}`.",None,
 req="Source behaviour (setter raising on None) taken from the note; value-conditional.")
add("`Register.name_format` attribute removed (present at 0.46.0 register.py, absent at 1.0.0).",
 ["rollup-removals-ce8326ea90c0ad99.yaml"],"read",
 mem(["qiskit.circuit.Register","qiskit.circuit.register.Register","qiskit.QuantumRegister","qiskit.circuit.QuantumRegister","qiskit.ClassicalRegister","qiskit.circuit.ClassicalRegister"],"name_format"),
 "No replacement; register names are no longer restricted (old regex was `[a-z][a-zA-Z0-9_]*`).","field_removal")
add("`process_fidelity`, `average_gate_fidelity`, `gate_error`, `diamond_norm` no longer coerce arbitrary inputs to the expected types (0.46.0 deprecated coercion; 1.0.0 `_input_formatter` raises TypeError for non-channel/operator input).",
 ["rollup-removals-ce8326ea90c0ad99.yaml"],"call",
 [f"qiskit.quantum_info.{n}" for n in ["process_fidelity","average_gate_fidelity","gate_error","diamond_norm"]]+[f"qiskit.quantum_info.operators.measures.{n}" for n in ["process_fidelity","average_gate_fidelity","gate_error","diamond_norm"]],
 "Pass `Operator` / `QuantumChannel` objects (e.g. `Operator(gate)`) rather than raw arrays or gates-like input.",None,
 req="Only inputs of non-marked types are affected; call arguments cannot be classified statically, so no filter.")
add("`qiskit.circuit.qpy_serialization` module removed.",
 ["rollup-removals-ce8326ea90c0ad99.yaml"],"reference",["qiskit.circuit.qpy_serialization"],
 "Use `qiskit.qpy` (`qpy.dump`/`qpy.load`).","class_removal")
add("`link_interval_dt` key of `QiskitTimelineStyle` removed (present at 0.46.0 stylesheet.py; absent at 1.0.0).",
 ["rollup-removals-ce8326ea90c0ad99.yaml"],"environment",adapt="Use the key `link_interval_percent`.",
 req="Dictionary-key string in a style dict; not locatable by name patterns.")
add("`IntegerComparator.num_ancilla_qubits` property removed.",
 ["5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"],"read",
 mem(["qiskit.circuit.library.IntegerComparator","qiskit.circuit.library.arithmetic.IntegerComparator","qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator"],"num_ancilla_qubits"),
 "Before: `c.num_ancilla_qubits` -> After: `c.num_ancilla`.","field_removal")
add("`Bit.register` and `Bit.index` properties removed (bit.py defs at 0.46.0; absent at 1.0.0), so also `Qubit.index`, `Clbit.register` etc.",
 ["fixes_10744-83e5f33f5db74a22.yaml"],"read",
 [d for m in ["register","index"] for d in mem(["qiskit.circuit.Bit","qiskit.circuit.bit.Bit","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.quantumregister.Qubit","qiskit.circuit.classicalregister.Clbit"],m,False)],
 "Before: `qubit.index`, `qubit.register` -> After: `qc.find_bit(qubit)` (returns index and registers containing the bit).","field_removal")
add("`DAGCircuit.apply_operation_back/front` no longer accept `None` for qargs/cargs (note; signature present at both tags).",
 ["remove-dag-none-be220777dc246803.yaml"],"call",mem(["qiskit.dagcircuit.DAGCircuit","qiskit.converters.DAGCircuit"],"apply_operation_back")+mem(["qiskit.dagcircuit.DAGCircuit"],"apply_operation_front"),
 "Before: `dag.apply_operation_back(op, None, None)` -> After: `dag.apply_operation_back(op, (), ())`.",None,
 req="Behavioural (None rejected); argument values not statically decidable, so no filter. 0.46.0 dagcircuit signature not diffed in detail.")
add("`PrimitiveJob.submit` and `wait_for_final_state` removed; `PrimitiveJob` now derives from new `BasePrimitiveJob` (qiskit/primitives/base/base_primitive_job.py exists only at 1.0.0) instead of `JobV1`.",
 ["update-primitive-job-f5c9b31f68c3ec3d.yaml"],"call",
 mem(["qiskit.primitives.PrimitiveJob","qiskit.primitives.primitive_job.PrimitiveJob"],"submit")+mem(["qiskit.primitives.PrimitiveJob","qiskit.primitives.primitive_job.PrimitiveJob"],"wait_for_final_state"),
 "Do not call these; jobs from Sampler/Estimator.run() are already submitted. Use `job.result()`.","method_removal")
add("`PassManager.append`/`replace` lose `max_iteration` and flow-controller keyword arguments (`condition`, `do_while`); 0.46.0 `append(passes, max_iteration=None, **flow_controller_conditions)`, 1.0.0 `append(passes)`.",
 ["upgrade-pass-manager-98aa64edde67b5bb.yaml"],"call",
 mem(["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager"],"append")+mem(["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager"],"replace"),
 "Before: `pm.append(p, condition=c, do_while=d)` -> After: `pm.append(ConditionalController(DoWhileController(p, do_while=d), condition=c))` with controllers from `qiskit.passmanager`.","optional_param_removal",
 req="Filter not applied: the break is limited to calls passing max_iteration/condition/do_while/**kwargs; plain `append(passes)` unaffected, but kept broad so keyword names beyond the documented two are not missed.")
add("`passes()` method removed from `PassManager` and `StagedPassManager`; flow controller `append` removed (`ConditionalController.append`, `DoWhileController.append`, `FlowControllerLinear.append`).",
 ["upgrade-pass-manager-98aa64edde67b5bb.yaml"],"call",
 mem(["qiskit.transpiler.PassManager","qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.passmanager.StagedPassManager"],"passes")+
 mem(["qiskit.passmanager.ConditionalController","qiskit.passmanager.DoWhileController","qiskit.passmanager.flow_controllers.ConditionalController","qiskit.passmanager.flow_controllers.DoWhileController","qiskit.passmanager.flow_controllers.FlowControllerLinear"],"append"),
 "Before: `pm.passes()` -> After: `pm.to_flow_controller().tasks`. Controllers: pass the tasks at construction instead of `append`.","method_removal")
add("Legacy classes removed: `qiskit.passmanager.flow_controllers.FlowController`, `qiskit.transpiler.fencedobjs` (FencedObject, FencedPropertySet, FencedDAGCircuit), `qiskit.transpiler.runningpassmanager.RunningPassManager`.",
 ["upgrade-pass-manager-98aa64edde67b5bb.yaml"],"reference",
 ["qiskit.passmanager.flow_controllers.FlowController","qiskit.transpiler.fencedobjs","qiskit.transpiler.runningpassmanager"],
 "Use the explicit controllers (`ConditionalController`, `DoWhileController`, `FlowControllerLinear`) from qiskit.passmanager.","class_removal",
 req="No concrete replacement for FencedObject* / RunningPassManager is given in the note.")
add("`qiskit.quantum_info.synthesis` module removed; `OneQubitEulerDecomposer`, `TwoQubitBasisDecomposer`, `XXDecomposer`, `two_qubit_cnot_decompose` no longer importable from `qiskit.quantum_info` (lazy aliases at quantum_info/__init__.py:161-164 in 0.46.0); `cnot_rxx_decompose`, `decompose_clifford`, `decompose_cnotdihedral` removed.",
 ["remove_qinfo_synthesis-1917c7ccfcc62180.yaml"],"reference",
 ["qiskit.quantum_info.synthesis","qiskit.quantum_info.OneQubitEulerDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer","qiskit.quantum_info.XXDecomposer","qiskit.quantum_info.two_qubit_cnot_decompose","qiskit.quantum_info.decompose_clifford","qiskit.quantum_info.decompose_cnotdihedral"],
 "`from qiskit.quantum_info import OneQubitEulerDecomposer` -> `from qiskit.synthesis import OneQubitEulerDecomposer` (same for TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). `decompose_clifford` -> `synth_clifford_full`; `decompose_cnotdihedral` -> `synth_cnotdihedral_full`. `cnot_rxx_decompose`: no replacement named.","alias_removal",
 req="No replacement for cnot_rxx_decompose given.")
add("`qiskit.transpiler.synthesis` module removed (graysynth, cnot_synth, aqc subpackage).",
 ["remove-transpiler-synthesis-3efbd076905ed141.yaml"],"reference",["qiskit.transpiler.synthesis"],
 "`graysynth` -> `qiskit.synthesis.synth_cnot_phase_aam`; `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`; `qiskit.transpiler.synthesis.aqc.*` -> `qiskit.synthesis.unitary.aqc.*`; `AQCSynthesisPlugin` -> `qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin`.","class_removal",
 req="Signature compatibility of graysynth/cnot_synth vs the synth_* replacements not verified (different argument forms possible).")
add("`ParametricPulse` and `qiskit.pulse.library.parametric_pulses` removed (file absent at 1.0.0).",
 ["remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"],"reference",["qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses"],
 "Use `SymbolicPulse` (and its subclasses Gaussian, Drag, etc.).","class_removal")
add("Discrete pulse library `qiskit.pulse.library.discrete` removed: functions constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag no longer exported from `qiskit.pulse.library`.",
 ["remove-discrete-pulse-library-d7aa098a528161df.yaml"],"reference",
 ["qiskit.pulse.library.discrete"]+[f"qiskit.pulse.library.{n}" for n in "constant zero square sawtooth triangle cos sin gaussian gaussian_deriv sech sech_deriv gaussian_square drag".split()],
 "Use the SymbolicPulse counterparts: e.g. `Gaussian(duration, amp, sigma)`, `Drag(...)`, `GaussianSquare(...)`, `Constant(duration, amp)` (see Qiskit 0.46 release notes).","method_removal",
 req="Per-function mapping is in the 0.46 release notes, not in the 1.0 note.")
add("Pulse builder functions removed: call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings.",
 ["remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"reference",
 [f"qiskit.pulse.builder.{n}" for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()]+[f"qiskit.pulse.{n}" for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()],
 "Build schedules from pulse instructions; fetch gate schedules via `backend.defaults().instruction_schedule_map.get('x',(0,))` or `backend.target['x'][(0,)].calibration` and use `pulse.call(sched)`.","method_removal")
add("`pulse.build()` loses `default_transpiler_settings` and `default_circuit_scheduler_settings` arguments; `pulse.call` no longer accepts QuantumCircuit/Gate.",
 ["remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"call",
 ["qiskit.pulse.build","qiskit.pulse.builder.build"],
 "Drop the keyword arguments; for circuits, schedule first (`schedule(transpile(qc, backend), backend)`) and `pulse.call(sched)`.","optional_param_removal",
 req="Filter not applied to keep `pulse.call(circuit)` style usage reviewable via plain call match; `pulse.call` with a QuantumCircuit is not separately located.")
add("Public conversion methods removed from `InstructionToQobjConverter` (convert_acquire, convert_bundled_acquires, convert_set_frequency, convert_shift_frequency, convert_set_phase, convert_shift_phase, convert_delay, convert_play, convert_snapshot) and `QobjToInstructionConverter` (convert_acquire, convert_set_phase, convert_shift_phase, convert_set_frequency, convert_shift_frequency, convert_delay, bind_pulse, convert_parametric, convert_snapshot).",
 ["remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"],"call",
 [d for m in "convert_acquire convert_bundled_acquires convert_set_frequency convert_shift_frequency convert_set_phase convert_shift_phase convert_delay convert_play convert_snapshot".split() for d in mem(["qiskit.qobj.converters.InstructionToQobjConverter","qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"],m)]+
 [d for m in "convert_acquire convert_set_phase convert_shift_phase convert_set_frequency convert_shift_frequency convert_delay bind_pulse convert_parametric convert_snapshot".split() for d in mem(["qiskit.qobj.converters.QobjToInstructionConverter","qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"],m)],
 "Call the converter object itself: `converter(instruction)` (single entry point; methods are now protected).","method_removal")
add("`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` removed.",
 ["remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"],"call",
 [d for m in ["scoped_parameters","search_parameters"] for d in mem(["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"],m)],
 "Use `ScheduleBlock.parameters` and iterate `ScheduleBlock.references`, comparing against sub-reference `.parameters`.","method_removal")
add("Removed from `qiskit.visualization.pulse`: SchedStyle, PulseStyle, matplotlib.EventsOutputChannels/WaveformDrawer/ScheduleDrawer, interpolation.interp1d/step_wise (package dir qiskit/visualization/pulse absent at 1.0.0).",
 ["remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"],"reference",["qiskit.visualization.pulse"],
 "Use `qiskit.visualization.pulse_drawer` (pulse_v2 draw interface).","class_removal")
add("`qiskit.visualization.qcstyle` removed (file absent at 1.0.0).",
 ["iqp-default-1.0-d9335e866ac8fdbc.yaml"],"reference",["qiskit.visualization.qcstyle"],
 "Import from `qiskit.visualization.circuit.qcstyle`.","class_removal")
add("`num_to_latex_ket` and `numbers_to_latex_terms` removed from `qiskit.visualization.state_visualization` (defs absent at 1.0.0).",
 ["fix_11143-d32a262538873a9d.yaml"],"reference",["qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"],
 "No in-package replacement; use Sympy `nsimplify` and `latex`.","method_removal")
add("`plot_histogram` no longer accepts QuasiDistribution/ProbDistribution/distribution dict via `data` with a deprecation shim (0.46.0 had `@deprecate_arg(\"data\")` on plot_histogram; decorator absent at 1.0.0).",
 ["remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],"call",
 ["qiskit.visualization.plot_histogram","qiskit.visualization.counts_visualization.plot_histogram"],
 "Use `plot_distribution` from qiskit.visualization for QuasiDistribution/ProbDistribution/float-valued dicts.",None,
 req="Argument types are not statically decidable; 1.0.0 exact failure mode for these inputs not exercised.")
add("Default matplotlib circuit drawer style changed from \"default\" to \"iqp\" (0.46.0 qcstyle style_name \"default\"; 1.0.0 loads iqp.json). Silent change in drawer output.",
 ["iqp-default-1.0-d9335e866ac8fdbc.yaml"],"call",
 ["qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer"]+mem(QC,"draw",True),
 "To keep old look pass `style=\"default\"` (named style kept? not verified) or a style dict.",None,
 req="Whether \"default\" is still an accepted style name at 1.0.0 was not verified; only affects output='mpl'.")
add("Default of `approximation_degree` in `generate_preset_pass_manager` changed from None to 1.0 (preset_passmanagers/__init__.py: 0.46.0 `approximation_degree=None`, 1.0.0 `=1.0`); calls that omit it now get no approximation.",
 ["preset-pass-manager-approximation-degree-503198b1974adf79.yaml"],"call",
 ["qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"],
 "To keep old behaviour pass `approximation_degree=None` explicitly.","default_value_change",
 filters={"omits":[{"name":"approximation_degree","position":14}]})
add("`convert_to_target` defaults `add_delay` and `filter_faulty` changed False -> True (backend_compat.py at 0.46.0 vs 1.0.0).",
 ["Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],"call",
 ["qiskit.providers.backend_compat.convert_to_target"],
 "Pass `add_delay=False, filter_faulty=False` to keep the old behaviour.","default_value_change")
add("QPY default output version bumped from 10 to 11 (qpy/common.py QPY_VERSION): `qpy.dump` output cannot be read by qiskit<1.0.",
 ["fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml"],"call",["qiskit.qpy.dump","qiskit.qpy.interface.dump"],
 "Pass `version=10` to `qpy.dump` if older readers need the file.",None,
 req="Whether `dump` accepts a `version` argument at 1.0.0 not verified here.")
add("`Int1`, `Int2`, `BooleanFunction`, `classical_function` no longer importable from `qiskit.circuit` (lazy-import mapping in circuit/__init__.py at 0.46.0; absent at 1.0.0).",
 ["remove-cfun-toplevel-5d0d58bed83d57ed.yaml"],"import",
 ["qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.BooleanFunction","qiskit.circuit.classical_function"],
 "`from qiskit.circuit.classicalfunction import classical_function, BooleanFunction`; `from qiskit.circuit.classicalfunction.types import Int1, Int2` (requires tweedledum).","alias_removal")
add("Measure and Reset are now `SingletonInstruction`s (0.46.0 `Measure(Instruction)`); `label`, `duration`, `unit`, `condition` attributes of the standard singleton instances can no longer be set.",
 ["singletonize-instructions-78723f68cd0ac03f.yaml"],"write",
 [d for m in ["label","duration","unit","condition"] for d in mem(["qiskit.circuit.Measure","qiskit.circuit.Reset","qiskit.circuit.measure.Measure","qiskit.circuit.reset.Reset"],m)],
 "Use `inst.to_mutable()` first; for condition use `inst.c_if(...)`.",None,
 req="Instances obtained from `qc.measure(...)` are rarely traced to the class; only direct Measure()/Reset() receivers are located.")
add("`SymbolicPulse.validate_parameters` is now called in `SymbolicPulse.__init__`; custom symbolic pulses that did not call it will now be validated (can be disabled via class attribute `disable_validation`).",
 ["symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml"],"subclass",["qiskit.pulse.SymbolicPulse","qiskit.pulse.library.SymbolicPulse","qiskit.pulse.library.symbolic_pulses.SymbolicPulse"],
 "Ensure custom parameters pass `validate_parameters`, or set `disable_validation = True` on the class (note text says `False`, an apparent typo; source has the attribute at 1.0.0 only).",None,
 req="Note's sentence about the value of disable_validation is inconsistent; semantics not confirmed beyond attribute existing.")
add("`Estimator.run` no longer accepts a `PauliList` as observable (note).",
 ["dep-estimator-paulilist-ef2bb2865b66f012.yaml"],"environment",adapt="Convert first: `SparsePauliOp(pauli_list)`.",req="Argument type is not locatable statically; source not verified.")
add("QuantumCircuit limited to 2^32 qubits/clbits (bit interning).",["bit-interning-35da0aaa76aa7fc5.yaml"],"environment",req="Limit change; no API to locate.")
add("`psutil` dependency removed; default process count of `parallel_map`/`transpile`/`PassManager.run` may differ (new `num_processes` argument, QISKIT_NUM_PROCS).",["psutil-dependancy-removed-bf5366f516d92378.yaml"],"environment",req="Behavioural/dependency change.")
add("`symengine>=0.11` and `rustworkx>=0.14.0` are hard requirements; macOS >=10.12; 32-bit platform support downgraded.",["platform-support-f7f693aaf5dec044.yaml","symengine_1-c907ed541eeb9a02.yaml","add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"],"environment",req="Dependency/platform requirements.")
add("Support for extending the `qiskit` and `qiskit.providers` namespaces from external packages removed (`pkgutil.extend_path` in providers/__init__.py at 0.46.0; absent at 1.0.0).",["remove-namespace-hooks-995bdb7515a9fe35.yaml"],"environment",adapt="Use a standalone namespace for the package.",req="Packaging concern; not locatable.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
print(len(bcs))
