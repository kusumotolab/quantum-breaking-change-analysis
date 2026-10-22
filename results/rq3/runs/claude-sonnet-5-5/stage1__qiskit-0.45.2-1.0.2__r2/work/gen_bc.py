import json, re, subprocess
LIB="/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.45.2-1.0.2__r2/library"
W="/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.45.2-1.0.2__r2/work"
N="releasenotes/notes/"
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def add(desc,refs,bct,typ,targets=None,adapt="",req=False,reqinfo="",filters=None,modname=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if modname: co["moduleName"]=modname
    bcs.append({"Id":len(bcs),"Reference":refs,"BC_description":desc,"bc_type":bct,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfo":reqinfo,"RequireInfoFlag":req})
R=lambda *f:[N+x for x in f]
def mods(*names): return [T(n) for n in names]

add("Qiskit 1.0.0 removes the whole qiskit.algorithms package (deprecated in 0.44); verified: qiskit/algorithms has 161 files at 0.45.2 and none at 1.0.2. The primitive-based algorithms live in the separate qiskit_algorithms package.",
    R("1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml"),"class_removal","reference",mods("qiskit.algorithms"),
    "Before: from qiskit.algorithms import VQE\nAfter: pip install qiskit-algorithms; from qiskit_algorithms import VQE (the release note names the package but gives no per-class mapping; qiskit_algorithms.utils holds the migrated utils).",
    True,"Release note only says the algorithms were migrated to qiskit_algorithms; per-class API differences between qiskit.algorithms and qiskit_algorithms are not documented in the note and were not checked (qiskit_algorithms is outside the library clone).")
add("Qiskit 1.0.0 removes the qiskit.opflow package (deprecated in 0.44). Verified: 72 files at 0.45.2, none at 1.0.2. There is no drop-in replacement; the note points to the external Opflow Migration Guide.",
    R("1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml","1.0/remove-algorithm-utils-707648b69af439dc.yaml"),"class_removal","reference",mods("qiskit.opflow"),
    "Migrate to quantum_info operators (SparsePauliOp, Operator, Statevector) and primitives as described in https://qisk.it/opflow_migration.",
    True,"Migration depends on how opflow was used; only an external guide URL (https://qisk.it/opflow_migration) is given and it was not fetched, so no concrete Before->After is recorded.")
add("Qiskit 1.0.0 removes qiskit.utils.QuantumInstance and the modules qiskit.utils.backend_utils, mitigation, measurement_error_mitigation and run_circuits (deprecated in 0.44). Verified: files absent at 1.0.2 and qiskit.utils no longer exports QuantumInstance (or has_ibmq/has_aer, imported from backend_utils at 0.45.2). Superseded by primitives.",
    R("1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"),"class_removal","reference",
    mods("qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.has_ibmq","qiskit.utils.has_aer","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits"),
    "Use primitives (e.g. qiskit.primitives.Sampler/BackendSampler/Estimator) or backend.run(transpile(...)); see https://qisk.it/qi_migration.",
    True,"No concrete Before->After in the release note; the QuantumInstance migration guide (https://qisk.it/qi_migration) was not fetched.")
add("Qiskit 1.0.0 removes algorithm-related helpers from qiskit.utils: modules arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals, plus the names exported from qiskit.utils (summarize_circuits, get_entangler_map, validate_entangler_map, name_args, algorithm_globals). Verified: modules absent at 1.0.2 and removed from qiskit/utils/__init__.py. qiskit_algorithms.utils carries the migrated validation/algorithm_globals.",
    R("1.0/remove-algorithm-utils-707648b69af439dc.yaml","1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml"),"method_removal","reference",
    mods("qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals",
         "qiskit.utils.summarize_circuits","qiskit.utils.get_entangler_map","qiskit.utils.validate_entangler_map","qiskit.utils.name_args"),
    "Before: from qiskit.utils import algorithm_globals\nAfter: from qiskit_algorithms.utils import algorithm_globals (release note: utilities migrated under qiskit_algorithms.utils). No replacement is named for the other helpers.",
    True,"Release note names qiskit_algorithms.utils only for the validation utilities and algorithm_globals; replacements for the arithmetic/circuit_utils/entangler_map/name_unnamed_args helpers are not stated.")
add("Qiskit 1.0.0 removes qiskit.BasicAer and the qiskit.providers.basicaer package (deprecated in 0.46). Verified: qiskit/providers/basicaer has 8 files at 0.45.2, none at 1.0.2, and `from qiskit.providers.basicaer import BasicAer` is gone from qiskit/__init__.py. Mapping: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator, UnitarySimulatorPy->quantum_info.Operator, StatevectorSimulatorPy->quantum_info.Statevector.",
    R("1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"),"class_removal","reference",
    mods("qiskit.BasicAer","qiskit.providers.basicaer"),
    "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')\nAfter: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')  # or BasicSimulator()\nStatevector: Statevector(qc); unitary: Operator(qc).data")
add("Qiskit 1.0.0 removes the qiskit.Aer lazy wrapper object and the ability to import from qiskit.providers.aer (namespace extension hooks removed). Verified: AerWrapper/IBMQWrapper and Aer/IBMQ names are gone from qiskit/__init__.py at 1.0.2.",
    R("1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml","1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml"),"class_removal","reference",
    mods("qiskit.Aer","qiskit.providers.aer"),
    "Before: from qiskit import Aer  /  from qiskit.providers.aer import AerSimulator\nAfter: from qiskit_aer import Aer  /  from qiskit_aer import AerSimulator")
add("Qiskit 1.0.0 removes the qiskit.IBMQ alias (deprecated 0.40). Verified: IBMQWrapper and IBMQ are absent from qiskit/__init__.py at 1.0.2.",
    R("1.0/remove-ibmq-4bb57a04991da9af.yaml"),"class_removal","reference",mods("qiskit.IBMQ"),
    "Migrate to the qiskit-ibm-provider package (release note links its migration guide notebook); the exact replacement depends on how IBMQ was used.",
    True,"Release note gives only a link to the qiskit-ibm-provider migration notebook, no concrete Before->After; not fetched.")
add("Qiskit 1.0.0 removes qiskit.execute and the qiskit.execute_function module. Verified: qiskit/execute_function.py absent at 1.0.2 and `execute` is no longer imported in qiskit/__init__.py.",
    R("1.0/remove-execute-699e9aca1662c174.yaml"),"method_removal","reference",
    mods("qiskit.execute","qiskit.execute_function"),
    "Before: from qiskit import execute; job = execute(circuit, backend)\nAfter: from qiskit import transpile; job = backend.run(transpile(circuit, backend))\nor: BackendSampler(backend).run(circuit)")
add("Qiskit 1.0.0 removes the whole qiskit.extensions module (qiskit/extensions has 6 files at 0.45.2, none at 1.0.2): its gates exist in qiskit.circuit.library (DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate); SingleQubitUnitary, Snapshot and ExtensionError are removed outright.",
    R("1.0/remove-extensions-ce520ba419c93c58.yaml"),"class_removal","reference",
    mods("qiskit.extensions"),
    "Before: from qiskit.extensions import UnitaryGate\nAfter: from qiskit.circuit.library import UnitaryGate (SingleQubitUnitary -> UnitaryGate; Snapshot has no replacement, use Aer save instructions).")
add("Qiskit 1.0.0 removes QuantumCircuit methods snapshot, squ, diagonal, hamiltonian, isometry/iso, uc, ucrx, ucry, ucrz together with qiskit.extensions. Verified: `def snapshot/squ/diagonal/hamiltonian/iso/uc/ucrx/ucry/ucrz` are in quantumcircuit.py at 0.45.2 (isometry is an alias assigned at line 5529) and absent at 1.0.2.",
    R("1.0/remove-extensions-ce520ba419c93c58.yaml"),"method_removal","call",
    [T("qiskit.circuit.QuantumCircuit",m,True) for m in ["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"]],
    "Append the instruction explicitly, e.g. Before: qc.ucrx(angles, q_controls, q_target)  After: from qiskit.circuit.library import UCRXGate; qc.append(UCRXGate(angles), [*q_controls, q_target]). Same for the other methods (UnitaryGate, DiagonalGate, Isometry, HamiltonianGate, UCGate).")
add("Qiskit 1.0.0 removes duplicate QuantumCircuit methods cnot, toffoli, fredkin, mct and i. Verified: defined at 0.45.2 and absent in 1.0.2.",
    R("1.0/remove-extensions-ce520ba419c93c58.yaml"),"method_removal","call",
    [T("qiskit.circuit.QuantumCircuit",m,True) for m in ["cnot","toffoli","fredkin","mct","i"]],
    "cnot->cx, toffoli->ccx, fredkin->cswap, mct->mcx, i->id (e.g. qc.cnot(0,1) -> qc.cx(0,1)).")
add("Qiskit 1.0.0 removes QuantumCircuit.bind_parameters (deprecated 0.45). Verified: `def bind_parameters` at 0.45.2, absent at 1.0.2; assign_parameters exists in both.",
    R("1.0/remove-bind-parameters-13da38072c28a881.yaml"),"method_removal","call",
    [T("qiskit.circuit.QuantumCircuit","bind_parameters",True)],
    "Before: qc.bind_parameters(values)\nAfter: qc.assign_parameters(values)  # drop-in with defaults")
add("Qiskit 1.0.0 removes the OpenQASM 2 export helpers QuantumCircuit.qasm(), Instruction.qasm(), QuantumRegister.qasm(), ClassicalRegister.qasm() and the QuantumCircuit.header / extension_lib attributes. Verified: absent at 1.0.2, present at 0.45.2.",
    R("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml","1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml","1.0/rollup-removals-ce8326ea90c0ad99.yaml","1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml"),"method_removal","reference",
    [T("qiskit.circuit.QuantumCircuit","qasm",True),T("qiskit.circuit.QuantumCircuit","header"),T("qiskit.circuit.QuantumCircuit","extension_lib"),
     T("qiskit.circuit.Instruction","qasm",True),T("qiskit.circuit.QuantumRegister","qasm"),T("qiskit.circuit.ClassicalRegister","qasm")],
    "Before: s = qc.qasm()\nAfter: from qiskit import qasm2; s = qasm2.dumps(qc)  # or qasm2.dump(qc, 'f.qasm'). Register.qasm() has no replacement. For pygments-coloured output use the openqasm-pygments package.")
add("Qiskit 1.0.0 removes the legacy OpenQASM 2 parser module qiskit.qasm and qiskit.converters.ast_to_dag. Verified: qiskit/qasm contains only .inc libs at 1.0.2; converters/ast_to_dag.py absent.",
    R("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"),"class_removal","reference",
    mods("qiskit.qasm","qiskit.converters.ast_to_dag"),
    "Before: from qiskit.qasm import Qasm; ast_to_dag(Qasm(filename=f).parse())\nAfter: from qiskit.converters import circuit_to_dag; circuit_to_dag(QuantumCircuit.from_qasm_file(f))  # or from_qasm_str; qiskit.qasm2 has the new parser")
add("Qiskit 1.0.0 removes the qiskit.tools package (deprecated 0.46): tools.jupyter, tools.monitor, tools.events/progressbar, tools.visualization, tools.parallel_map (now qiskit.utils.parallel_map), and the qiskit.test.mock redirect. Verified: qiskit/tools has 21 files at 0.45.2, none at 1.0.2.",
    R("1.0/remove-tools-2d13fc5ec1f45336.yaml","1.0/remove-ibmq-4bb57a04991da9af.yaml"),"class_removal","reference",
    mods("qiskit.tools"),
    "Before: from qiskit.tools import parallel_map; from qiskit.tools.visualization import plot_histogram\nAfter: from qiskit.utils import parallel_map; from qiskit.visualization import plot_histogram. jupyter/monitor/events have no in-tree replacement (qiskit_ibm_provider.jupyter, tqdm).")
add("Qiskit 1.0.0 makes qiskit.test a non-public module and removes qiskit.test.mock. Verified: qiskit/test has 56 files at 0.45.2 and none at 1.0.2.",
    R("1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml","1.0/remove-ibmq-4bb57a04991da9af.yaml"),"class_removal","reference",
    mods("qiskit.test"),
    "No replacement; include needed test helpers in the project's own test harness. For qiskit.test.mock imports use fake backends from qiskit_ibm_runtime.fake_provider.")
# fake provider
names=sorted(set(re.findall(r"\bFake\w+",subprocess.check_output(["git","-C",LIB,"show","0.45.2:qiskit/providers/fake_provider/backends/__init__.py"]).decode())))
fp="qiskit.providers.fake_provider"
fk=[]
for n in names: fk+= [T(f"{fp}.{n}"),T(f"{fp}.backends.{n}")]
fk+=mods(*[f"{fp}.{x}" for x in ["FakeProvider","FakeProviderForBackendV2","FakeProviderFactory","FakeBackendV2","FakeBackend5QV2","FakeQasmSimulator","FakeJob","FakeQobj","FakeMumbaiFractionalCX","ConfigurableFakeBackend",
    "fake_provider","fake_backend_v2","fake_job","fake_qobj","fake_qasm_simulator","fake_mumbai_v2","backends","utils.configurable_backend"]])
add("Qiskit 1.0.0 removes FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeBackendV2LegacyQubitProps, FakeBackendSimple, FakeQasmSimulator, FakeJob, FakeQobj, FakeMumbaiFractionalCX, ConfigurableFakeBackend and every device-specific fake backend (FakeSherbrooke, FakeManilaV2, ...) from qiskit.providers.fake_provider (deprecated 0.46). Verified: qiskit/providers/fake_provider/backends is gone and the 1.0.2 __init__ only exports FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and GenericBackendV2. Pulse jobs are also no longer supported in fake backends.",
    R("1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml","1.0/remove-configfake-c009f3d28b4fa12b.yaml","1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml"),"alias_removal","reference",fk,
    "Before: from qiskit.providers.fake_provider import FakeSherbrooke\nAfter: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke\nSpecial test backends: from qiskit.providers.fake_provider import GenericBackendV2; GenericBackendV2(num_qubits=5)  (generates different results than FakeBackend5QV2). ConfigurableFakeBackend: use a suitable FakeBackend.")
add("Qiskit 1.0.0 changes the defaults of add_delay and filter_faulty of qiskit.providers.convert_to_target from False to True. Verified in qiskit/providers/backend_compat.py: `add_delay: bool = False, filter_faulty: bool = False` at 0.45.2, `= True` at 1.0.2. Calls that do not pass these arguments change behaviour silently. No argFilters: a call omitting either argument is affected.",
    R("1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"),"default_value_change","call",
    [T("qiskit.providers.convert_to_target"),T("qiskit.providers.backend_compat.convert_to_target")],
    "To keep the old behaviour pass add_delay=False, filter_faulty=False explicitly.",
    False,"")
add("Qiskit 1.0.0 changes the default of approximation_degree in generate_preset_pass_manager from None to 1.0 (verified in qiskit/transpiler/preset_passmanagers/__init__.py: `approximation_degree=None` at 0.45.2, `=1.0` at 1.0.2). Calls that do not pass it behave differently (no implicit approximation).",
    R("1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml"),"default_value_change","call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "To keep the old behaviour pass approximation_degree=None explicitly (the old default); the new default matches transpile().")
add("Qiskit 1.0.0 removes the psutil dependency; the default num_processes for qiskit.utils.parallel_map (and transpile/PassManager.run) may now use more or fewer processes. Verified: parallel.py at 1.0.2 uses `num_processes=CPU_COUNT`. Not locatable as an API change.",
    R("1.0/psutil-dependancy-removed-bf5366f516d92378.yaml"),None,"environment",None,
    "Set num_processes=, the QISKIT_NUM_PROCS environment variable or the user config file if the process count matters.")
add("Qiskit 1.0.0 removes Bit.register and Bit.index (deprecated 0.25) from qiskit.circuit.Bit and subclasses Qubit/Clbit. Verified: the properties exist at 0.45.2 (bit.py) and are gone at 1.0.2.",
    R("1.0/fixes_10744-83e5f33f5db74a22.yaml"),"field_removal","read",
    [T("qiskit.circuit.Bit","register"),T("qiskit.circuit.Bit","index"),T("qiskit.circuit.Qubit","register"),T("qiskit.circuit.Qubit","index"),T("qiskit.circuit.Clbit","register"),T("qiskit.circuit.Clbit","index")],
    "Before: qubit.index / qubit.register\nAfter: loc = qc.find_bit(qubit); loc.index, loc.registers")
add("Qiskit 1.0.0 removes IntegerComparator.num_ancilla_qubits (deprecated 0.23). Verified: defined at 0.45.2 with a deprecation, absent at 1.0.2.",
    R("1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"),"field_removal","read",
    [T("qiskit.circuit.library.IntegerComparator","num_ancilla_qubits",True)],
    "Before: cmp.num_ancilla_qubits\nAfter: cmp.num_ancilla")
add("Qiskit 1.0.0 removes qiskit.__qiskit_version__ (deprecated 0.44). Verified: the name is not defined in qiskit/__init__.py at 1.0.2.",
    R("1.0/__qiskit_version__11305-bcf134513641462b.yaml"),"field_removal","reference",mods("qiskit.__qiskit_version__"),
    "Before: qiskit.__qiskit_version__\nAfter: qiskit.__version__")
add("Qiskit 1.0.0 disables the lazy re-export of Int1, Int2, classical_function and BooleanExpression from qiskit.circuit. Verified: at 0.45.2 qiskit/circuit/__init__.py has a _DEPRECATED_NAMES/__getattr__ mapping to qiskit.circuit.classicalfunction; at 1.0.2 the mapping and __getattr__ are gone. (The note names BooleanFunction; the source mapping names BooleanExpression, so both are listed.)",
    R("1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml"),"alias_removal","reference",
    mods("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.classical_function","qiskit.circuit.BooleanExpression","qiskit.circuit.BooleanFunction"),
    "Before: from qiskit.circuit import classical_function, Int1\nAfter: from qiskit.circuit.classicalfunction import classical_function; from qiskit.circuit.classicalfunction.types import Int1 (requires tweedledum).")
add("Qiskit 1.0.0 removes qiskit.visualization.qcstyle, state_visualization.num_to_latex_ket / numbers_to_latex_terms, and the legacy pulse visualization classes SchedStyle, PulseStyle, matplotlib.EventsOutputChannels/WaveformDrawer/ScheduleDrawer, interpolation.interp1d/step_wise. Verified: each exists at 0.45.2 and is absent at 1.0.2.",
    R("1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml","1.0/fix_11143-d32a262538873a9d.yaml","1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"),"class_removal","reference",
    mods("qiskit.visualization.qcstyle","qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms",
         "qiskit.visualization.pulse.qcstyle","qiskit.visualization.pulse.matplotlib","qiskit.visualization.pulse.interpolation"),
    "qcstyle -> qiskit.visualization.circuit.qcstyle; pulse drawing -> qiskit.visualization.pulse_drawer; latex helpers -> sympy nsimplify/latex.")
add("Qiskit 1.0.0 changes the default matplotlib circuit drawer style (verified: 1.0.2 qcstyle.py loads styles/iqp.json by default) to 'iqp'. Behavioural/visual only; not locatable by name.",
    R("1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml"),None,"environment",None,
    "Pass style='clifford' explicitly to keep the previous look (0.45.2 qcstyle.py load_style: default style 'default', with a warning naming style='clifford' as the current default).",False,"")
add("Qiskit 1.0.0 removes support for passing QuasiDistribution/ProbDistribution/distribution dict as `data` to plot_histogram (deprecated 0.39). Verified: counts_visualization.py emits a deprecation at 0.45.2; at 1.0.2 plot_distribution exists for these. Breaks only for those argument types, which cannot be decided statically.",
    R("1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"),None,"call",
    [T("qiskit.visualization.plot_histogram")],
    "Before: plot_histogram(quasi_dist)\nAfter: plot_distribution(quasi_dist)",False,"")
add("Qiskit 1.0.0 removes the `link_interval_dt` key of QiskitTimelineStyle (renamed link_interval_percent). Verified: _deprecated_keys mapping at 0.45.2. Style dict key; not locatable by name.",
    R("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),None,"environment",None,"Use the key link_interval_percent.")
add("Qiskit 1.0.0 removes qiskit.pulse.instructions.Call (deprecated). Verified: Call is exported at 0.45.2 and absent at 1.0.2. No alternative pulse instruction is provided.",
    R("1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"),"class_removal","reference",
    mods("qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call"),"No replacement; inline the called schedule.",True,"Release note: no alternative provided.")
add("Qiskit 1.0.0 removes qiskit.pulse.library.ParametricPulse and the discrete pulse library (qiskit.pulse.library.discrete and the lowercase constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag). Verified: exported at 0.45.2, absent from qiskit/pulse/library/__init__.py at 1.0.2.",
    R("1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml","1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml"),"class_removal","reference",
    mods("qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses","qiskit.pulse.library.discrete")+
    [T("qiskit.pulse.library."+n) for n in "constant zero square sawtooth triangle cos sin gaussian gaussian_deriv sech sech_deriv gaussian_square drag".split()],
    "Use SymbolicPulse and its subclasses: e.g. pulse.library.gaussian(...) -> pulse.library.Gaussian(...).get_waveform() (parameters per the Qiskit 0.46 release notes, not in this tag range).",
    True,"The per-pulse parameter mapping lives in 0.46 release notes outside the provided range; the 1.0 note only says 'consult the Qiskit 0.46 release notes'.")
add("Qiskit 1.0.0 removes public conversion methods of InstructionToQobjConverter (convert_acquire, convert_bundled_acquires, convert_set_frequency, convert_shift_frequency, convert_set_phase, convert_shift_phase, convert_delay, convert_play, convert_snapshot) and QobjToInstructionConverter (convert_acquire, convert_set_phase, convert_shift_phase, convert_set_frequency, convert_shift_frequency, convert_delay, bind_pulse, convert_parametric, convert_snapshot). Verified: convert_acquire/play/bind_pulse etc. defined at 0.45.2, absent at 1.0.2.",
    R("1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"),"method_removal","call",
    [T("qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter",m) for m in "convert_acquire convert_bundled_acquires convert_set_frequency convert_shift_frequency convert_set_phase convert_shift_phase convert_delay convert_play convert_snapshot".split()]+
    [T("qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter",m) for m in "convert_acquire convert_set_phase convert_shift_phase convert_set_frequency convert_shift_frequency convert_delay bind_pulse convert_parametric convert_snapshot".split()],
    "Call the converter instance itself, e.g. converter(shift, instruction), instead of the per-type public methods.")
add("Qiskit 1.0.0 removes ScheduleBlock.scoped_parameters and search_parameters. Verified: defined in qiskit/pulse/schedule.py at 0.45.2, absent at 1.0.2.",
    R("1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"),"method_removal","call",
    [T("qiskit.pulse.ScheduleBlock","scoped_parameters"),T("qiskit.pulse.ScheduleBlock","search_parameters")],
    "Use ScheduleBlock.parameters and iterate ScheduleBlock.references, comparing with the subreferences' parameters.")
add("Qiskit 1.0.0 removes pulse builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings, and the default_transpiler_settings / default_circuit_scheduler_settings arguments of pulse.builder.build. Verified: defs at 0.45.2 builder.py, gone at 1.0.2. Also circuits/gates can no longer be injected into the pulse builder context.",
    R("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"),"method_removal","reference",
    [T("qiskit.pulse.builder."+n) for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()]+
    [T("qiskit.pulse."+n) for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()],
    "Build a schedule first and call it: sched = backend.defaults().instruction_schedule_map.get('x',(0,)) / backend.target['x'][(0,)].calibration; with pulse.build(backend): pulse.call(sched).")
add("The default_transpiler_settings and default_circuit_scheduler_settings keyword arguments of pulse.builder.build are removed in 1.0.0 (build at 0.45.2 takes them; verified absent at 1.0.2).",
    R("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"),"optional_param_removal","call",
    [T("qiskit.pulse.build"),T("qiskit.pulse.builder.build")],"Drop the two keyword arguments; no replacement is documented.",
    False,"",filters={"keywords":["default_transpiler_settings"]})
add("Qiskit 1.0.0 removes Target.aquire_alignment (misspelling, deprecated 0.43). Verified: deprecated alias at target.py line ~246 at 0.45.2; absent at 1.0.2.",
    R("1.0/deprecate_aquire_alignment-28f64480ed838328.yaml"),"field_removal","read",
    [T("qiskit.transpiler.Target","aquire_alignment")],"Before: target.aquire_alignment\nAfter: target.acquire_alignment")
add("Qiskit 1.0.0 removes qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit. Verified: defined at common.py:586 at 0.45.2, absent at 1.0.2.",
    R("1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml"),"method_removal","reference",
    mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),"Use get_vf2_limits (same module, per the release note).")
add("Qiskit 1.0.0 removes transpiler passes Unroller, NoiseAdaptiveLayout (and layout_method 'noise_adaptive'), CrosstalkAdaptiveSchedule and LinearFunctionsSynthesis. Verified: classes at 0.45.2, absent at 1.0.2 (also from transpiler.passes exports).",
    R("1.0/remove-deprecated-unroller-4693330708c681e0.yaml","1.0/remove-old-noise-passes-7e157023a04f5f16.yaml","1.0/rollup-removals-ce8326ea90c0ad99.yaml"),"class_removal","reference",
    mods("qiskit.transpiler.passes.Unroller","qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller",
         "qiskit.transpiler.passes.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.noise_adaptive_layout",
         "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule",
         "qiskit.transpiler.passes.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.linear_functions_synthesis"),
    "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]) with std_eqlib = StandardEquivalenceLibrary; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout; LinearFunctionsSynthesis -> HighLevelSynthesis; CrosstalkAdaptiveSchedule: none (use 0.46.x). The string layout_method='noise_adaptive' passed to transpile() is not locatable by this pattern.")
add("Qiskit 1.0.0 removes the import paths qiskit.transpiler.passes.scheduling.calibration_creators and .rzx_templates, and the qiskit.transpiler.synthesis module (aqc, graysynth, cnot_synth). Verified: files absent at 1.0.2.",
    R("1.0/rollup-removals-ce8326ea90c0ad99.yaml","1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml"),"alias_removal","reference",
    mods("qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates","qiskit.transpiler.synthesis"),
    "Import RZXCalibrationBuilder(NoEcho) and rzx_templates from qiskit.transpiler.passes; transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc; graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin.")
add("Qiskit 1.0.0 removes qiskit.quantum_info.synthesis (OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose moved to qiskit.synthesis) plus decompose_clifford, decompose_cnotdihedral and cnot_rxx_decompose. Verified: files under qiskit/quantum_info/synthesis (18) absent at 1.0.2; qiskit.quantum_info.__init__ no longer re-exports these names.",
    R("1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml","1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"),"alias_removal","reference",
    mods("qiskit.quantum_info.synthesis","qiskit.quantum_info.OneQubitEulerDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer","qiskit.quantum_info.XXDecomposer","qiskit.quantum_info.two_qubit_cnot_decompose",
         "qiskit.quantum_info.decompose_clifford","qiskit.quantum_info.decompose_cnotdihedral","qiskit.quantum_info.cnot_rxx_decompose"),
    "Before: from qiskit.quantum_info import OneQubitEulerDecomposer\nAfter: from qiskit.synthesis import OneQubitEulerDecomposer (TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose likewise); decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full; cnot_rxx_decompose: no replacement.")
add("Qiskit 1.0.0 removes Clifford.__getitem__ / __setitem__ (deprecated 0.44). Verified: defined at clifford.py:236/245 at 0.45.2, absent at 1.0.2. Subscript usage (`cliff[i]`) is not locatable by the AST locator; only explicit dunder calls are matched.",
    R("1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml"),"method_removal","call",
    [T("qiskit.quantum_info.Clifford","__getitem__"),T("qiskit.quantum_info.Clifford","__setitem__")],
    "Index the tableau: cliff.tableau[i] instead of cliff[i].",True,"Subscript expressions on Clifford objects cannot be located by the pattern language; the dunder names only match explicit calls.")
add("Qiskit 1.0.0 removes argument coercion in process_fidelity, average_gate_fidelity, gate_error and diamond_norm: inputs must be already of the marked types (deprecated 0.25). Raises/behaves differently for non-typed inputs; not statically decidable.",
    R("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),None,"call",
    [T("qiskit.quantum_info.process_fidelity"),T("qiskit.quantum_info.average_gate_fidelity"),T("qiskit.quantum_info.gate_error"),T("qiskit.quantum_info.diamond_norm")],
    "Convert inputs explicitly (e.g. Operator(x) / Choi(x)) before calling.",True,"The exact marked types per argument were not read from source; no concrete Before->After from the note.")
add("Release note: passing a PauliList as the observable of Estimator.run is no longer supported (upgrade_quantum_info note). Not confirmed in source: base_estimator/utils at 0.45.2 do not mention PauliList and 1.0.2 only registers PauliList as a list type in ObservablesArray, so the exact failing call shape is unknown. Recorded as non-locatable.",
    R("1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml"),None,"environment",None,
    "Before: estimator.run(circ, pauli_list)\nAfter (from the note): estimator.run(circ, SparsePauliOp(pauli_list))",True,"Source change not confirmed; only the release note supports it, so no locatable pattern is emitted.")
add("Qiskit 1.0.0: DAGCircuit.apply_operation_back/front no longer accept None for qargs/cargs (default is now ()). Verified: dagcircuit.py at 0.45.2 has `if qargs is None:` handling; signature at 1.0.2 is `qargs=(), cargs=()`.",
    R("1.0/remove-dag-none-be220777dc246803.yaml","0.45/dag-deprecate-none-args-e6ef868148da275d.yaml"),None,"call",
    [T("qiskit.dagcircuit.DAGCircuit","apply_operation_back"),T("qiskit.dagcircuit.DAGCircuit","apply_operation_front")],
    "Pass () instead of None.",False,"")
add("Qiskit 1.0.0 removes qiskit.circuit.qpy_serialization (deprecated 0.40) and moves the default QPY output version from 10 to 11 (common.py QPY_VERSION). Verified both.",
    R("1.0/rollup-removals-ce8326ea90c0ad99.yaml","1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml"),"alias_removal","reference",
    mods("qiskit.circuit.qpy_serialization"),"Before: from qiskit.circuit import qpy_serialization\nAfter: from qiskit import qpy (qpy.dump / qpy.load). Files written by 1.0 use QPY version 11 by default, which 0.45 readers cannot load.")
add("Qiskit 1.0.0 removes Register.name_format (deprecated 0.40). Verified: `name_format` appears twice in register.py at 0.45.2 and not at 1.0.2.",
    R("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),"field_removal","reference",
    [T("qiskit.circuit.Register","name_format"),T("qiskit.circuit.QuantumRegister","name_format"),T("qiskit.circuit.ClassicalRegister","name_format")],
    "Drop usage: there is no restriction on register names any more; the former regular expression was [a-z][a-zA-Z0-9_]*.")
add("Qiskit 1.0.0: setting QuantumCircuit.metadata to None now raises TypeError (setter requires a dict). Verified in quantumcircuit.py (0.45.2 setter has `if metadata is None` branch; 1.0.2 raises TypeError for non-dict).",
    R("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),None,"write",[T("qiskit.circuit.QuantumCircuit","metadata")],
    "Before: qc.metadata = None\nAfter: qc.metadata = {}")
add("Qiskit 1.0.0: Measure and Reset become singleton instructions (class Measure(SingletonInstruction) at 1.0.2; Instruction at 0.45.2). Setting label, duration, unit or condition on such an instance now raises; use to_mutable() / c_if().",
    R("1.0/singletonize-instructions-78723f68cd0ac03f.yaml"),None,"write",
    [T("qiskit.circuit.Measure",m) for m in ["label","duration","unit","condition"]]+[T("qiskit.circuit.Reset",m) for m in ["label","duration","unit","condition"]],
    "Before: m = Measure(); m.label = 'x'\nAfter: m = Measure(label='x') or m = Measure().to_mutable(); m.label = 'x'. Use inst.c_if(...) for conditions.")
add("Qiskit 1.0.0: the keyword `target` alias when calling a TwoQubitBasisDecomposer instance is removed (verified: @deprecate_arg('target', new_alias='unitary') on __call__ at 0.45.2, absent from the 1.0.2 signature); the argument is `unitary`. The class itself moved to qiskit.synthesis (see the quantum_info.synthesis BC). Instance calls `decomp(...)` are only matched when the receiver is traced.",
    R("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),"optional_param_removal","call",
    [T("qiskit.quantum_info.TwoQubitBasisDecomposer","__call__"),T("qiskit.quantum_info.synthesis.TwoQubitBasisDecomposer","__call__")],
    "Before: decomp(target=U)\nAfter: decomp(U) or decomp(unitary=U)",False,"")
add("Qiskit 1.0.0: SymbolicPulse.validate_parameters is now called in SymbolicPulse.__init__ (custom symbolic pulses that did not call it now trigger it); class attribute SymbolicPulse.disable_validation added (default False). Verified at symbolic_pulses.py:399. Affects custom subclasses.",
    R("1.0/symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml"),None,"subclass",
    [T("qiskit.pulse.library.SymbolicPulse"),T("qiskit.pulse.library.ScalableSymbolicPulse")],
    "Ensure custom parameter validation tolerates being called at construction, or set disable_validation = True on the class.")
add("Qiskit 1.0.0: PrimitiveJob now inherits the new BasePrimitiveJob instead of JobV1, and PrimitiveJob.submit / wait_for_final_state are removed (verified: class PrimitiveJob(JobV1) at 0.45.2, BasePrimitiveJob at 1.0.2; submit defined at 0.45.2 only).",
    R("1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml"),"base_class_removal","reference",
    [T("qiskit.primitives.PrimitiveJob","submit"),T("qiskit.primitives.PrimitiveJob","wait_for_final_state"),T("qiskit.primitives.primitive_job.PrimitiveJob","submit"),T("qiskit.primitives.primitive_job.PrimitiveJob","wait_for_final_state")],
    "Remove explicit submit()/wait_for_final_state() calls (public submit() at 0.45.2 became private _submit() at 1.0.2); the release note gives no replacement.")
add("Qiskit 1.0.0 removes the PassManager keyword-argument flow-controller sugar: PassManager.append(passes, condition=..., do_while=...) and the max_iteration argument of PassManager.append/replace. Verified in transpiler/passmanager.py: 0.45.2 `append(self, passes, max_iteration=None, **flow_controller_conditions)`; 1.0.2 `append(self, passes)`.",
    R("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"),"var_keyword_removal","call",
    [T("qiskit.transpiler.PassManager","append"),T("qiskit.transpiler.PassManager","replace"),T("qiskit.transpiler.StagedPassManager","append"),T("qiskit.transpiler.StagedPassManager","replace")],
    "Before: pm.append(p, condition=c, do_while=d)\nAfter: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(p, do_while=d), condition=c)). max_iteration: set in the PassManager constructor.",
    False,"")
add("Qiskit 1.0.0 removes PassManager.passes / StagedPassManager.passes, the append methods of ConditionalController, DoWhileController and FlowControllerLinear, and the legacy classes FlowController (passmanager.flow_controllers), FencedObject/FencedPropertySet/FencedDAGCircuit (transpiler.fencedobjs) and RunningPassManager (transpiler.runningpassmanager). Verified: `def passes` at transpiler/passmanager.py:323 at 0.45.2, absent at 1.0.2.",
    R("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"),"method_removal","reference",
    [T("qiskit.transpiler.PassManager","passes"),T("qiskit.transpiler.StagedPassManager","passes"),
     T("qiskit.passmanager.ConditionalController","append"),T("qiskit.passmanager.DoWhileController","append"),T("qiskit.passmanager.FlowControllerLinear","append"),
     T("qiskit.passmanager.flow_controllers.FlowController"),T("qiskit.transpiler.fencedobjs"),T("qiskit.transpiler.runningpassmanager")],
    "Before: pm.passes()\nAfter: pm.to_flow_controller().tasks. Pass the task list when constructing the flow controller.")
add("Qiskit 1.0.0: the models behind FakeOpenPulse2Q (BackendProperties, PulseDefaults) were rewritten to be internally consistent; compilation results against it change. Behavioural; fake backend still exists at 1.0.2.",
    R("1.0/fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml"),None,"reference",
    [T("qiskit.providers.fake_provider.FakeOpenPulse2Q")],"Tests that depend on the old model values must be updated; no mechanical migration.",True,"No mechanical fix; depends on the test.")
add("Qiskit 1.0.0: the toqm optional extra is removed; a dependency hard requirement changed: symengine is required on all platforms (>=0.11), rustworkx>=0.14.0, psutil no longer required, Rust MSRV 1.70, macOS >= 10.12. Environment-level.",
    R("0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml","1.0/platform-support-f7f693aaf5dec044.yaml","1.0/symengine_1-c907ed541eeb9a02.yaml","1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml","1.0/bump-msrv-f1449061b057cac5.yaml"),None,"environment",None,
    "pip install 'qiskit-terra[toqm]' -> pip install qiskit-toqm; ensure symengine>=0.11 and rustworkx>=0.14.0 are installable.")
add("Qiskit 1.0.0 limits QuantumCircuit to 2^32 qubits and clbits (bit interning). Environment-level limit.",
    R("1.0/bit-interning-35da0aaa76aa7fc5.yaml"),None,"environment",None,"No code change unless circuits exceed 2^32 bits.")
json.dump({"breaking_changes":bcs},open(W+"/bc_final_list.json","w"),indent=1)
print(len(bcs))
