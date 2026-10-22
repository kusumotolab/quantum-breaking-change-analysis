import json, sys
OUT = sys.argv[1]
BCS = []
def T(fqn, member=None, unc=False):
    d = {"fqn": fqn}
    if member is not None:
        d["member"] = member
        d["uncertain"] = unc
    return d
def N(rel): return "releasenotes/notes/" + rel
def add(desc, refs, bct, ctype, targets, adapt, filters=None, flag=False, req="", **kw):
    co = {"type": ctype}
    if targets: co["targets"] = targets
    if filters: co["argFilters"] = filters
    BCS.append({"Id": len(BCS), "Reference": refs, "BC_description": desc, "bc_type": bct,
                "Changed_object": co, "Adaptation_method": adapt, "RequireInfo": req, "RequireInfoFlag": flag})

QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
def qcm(m, unc=False): return [T(c, m, unc) for c in QC]
def mods(*names): return [T(n) for n in names]

# ---- top-level removals -------------------------------------------------
add("qiskit.execute (the function re-exported at the top level) and the qiskit.execute_function module were removed in 1.0.0 (deprecated in 0.46). Source: qiskit/execute_function.py exists at 0.23.2 and is gone at 1.3.2, and qiskit/__init__.py no longer imports execute.",
    [N("1.0/remove-execute-699e9aca1662c174.yaml (upgrade_misc, 1.0.0)")], None, "reference",
    mods("qiskit.execute", "qiskit.execute_function"),
    "Before: from qiskit import execute; job = execute(circuit, backend)\nAfter: from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)\n(or use BackendSampler: from qiskit.primitives import BackendSampler; job = BackendSampler(backend).run(circuit)). Source: 1.0 release note.")
add("The BasicAer provider (qiskit.BasicAer and the qiskit.providers.basicaer module: BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy) was removed in 1.0.0. qiskit/providers/basicaer exists at 0.23.2 and is gone at 1.3.2; qiskit/providers/basic_provider is new.",
    [N("1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml (upgrade_providers, 1.0.0)")], None, "reference",
    mods("qiskit.BasicAer", "qiskit.providers.basicaer"),
    "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')\nAfter: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator') (or BasicSimulator() directly).\nstatevector_simulator -> qiskit.quantum_info.Statevector(qc); unitary_simulator -> qiskit.quantum_info.Operator(qc).data. Class map: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator. Source: 1.0 release note.")
add("qiskit.Aer (lazy Aer entry point) was removed in 1.0.0 and importing from the qiskit.providers.aer namespace no longer works because namespace extension of qiskit / qiskit.providers (pkgutil.extend_path in qiskit/__init__.py and qiskit/providers/__init__.py at 0.23.2, absent at 1.3.2) was removed. The Aer provider lives in the separate qiskit_aer package.",
    [N("1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (upgrade_misc, 1.0.0)"), N("1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml (upgrade_misc, 1.0.0)")], None, "reference",
    mods("qiskit.Aer", "qiskit.providers.aer"),
    "Before: from qiskit import Aer / from qiskit.providers.aer import AerSimulator\nAfter: from qiskit_aer import Aer / from qiskit_aer import AerSimulator (pip install qiskit-aer). Source: 1.0 release note ('drop-in replacement').")
add("qiskit.IBMQ was removed in 1.0.0 (it redirected to qiskit.providers.ibmq, which is no longer reachable because the qiskit.providers namespace extension hook was removed). qiskit-ibmq-provider was retired.",
    [N("1.0/remove-ibmq-4bb57a04991da9af.yaml (upgrade_misc, 1.0.0)"), N("1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml (upgrade_misc, 1.0.0)")], None, "reference",
    mods("qiskit.IBMQ", "qiskit.providers.ibmq"),
    "Migrate to the qiskit-ibm-provider / qiskit-ibm-runtime package (they keep their own namespace), per the migration guide linked in the release note: https://github.com/Qiskit/qiskit-ibm-provider/blob/stable/0.6/docs/tutorials/Migration_Guide_from_qiskit-ibmq-provider.ipynb. The exact rewrite depends on how IBMQ was used; no mechanical Before -> After is given by the notes.",
    flag=True, req="The release note gives only a pointer to an external migration guide; the concrete replacement (qiskit_ibm_provider vs qiskit_ibm_runtime) depends on the client's usage and was not verified here (outside the library clone).")
add("The qiskit.opflow module was removed in 1.0.0 (deprecated in 0.44). qiskit/opflow exists at 0.23.2 and is gone at 1.3.2.",
    [N("1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (upgrade_algorithms, 1.0.0)")], None, "reference", mods("qiskit.opflow"),
    "Follow the Opflow Migration Guide referenced by the release note (https://qisk.it/opflow_migration); the replacement is qiskit.quantum_info operators / primitives and depends on the usage.",
    flag=True, req="The release note defers to an external migration guide (not in the library clone); no concrete Before -> After available from the library sources.")
add("The qiskit.algorithms module was removed in 1.0.0 (deprecated in 0.44); the primitive-based algorithms live in the separate qiskit_algorithms package. qiskit/algorithms exists at 0.23.2 and is gone at 1.3.2. (The 0.24.0 removal of qiskit.algorithms.factorizers / linear_solvers is subsumed.)",
    [N("1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml (upgrade_algorithms, 1.0.0)"), N("0.24/remove-deprecated-factorizers-linear-solvers-4631870129749624.yaml (upgrade, 0.24.0)")], None, "reference", mods("qiskit.algorithms"),
    "Before: from qiskit.algorithms import VQE\nAfter: pip install qiskit-algorithms; from qiskit_algorithms import VQE (module path qiskit.algorithms.X -> qiskit_algorithms.X; algorithm_globals -> qiskit_algorithms.utils.algorithm_globals). Source: 1.0 release note. Note qiskit_algorithms' primitives-only API differs from the QuantumInstance-based algorithms of 0.23.",
    flag=True, req="The release note only says the algorithms were migrated to qiskit_algorithms; behavioural differences of the migrated algorithms (QuantumInstance -> primitives) are not described in the library clone.")
add("The legacy quantum-execution utilities were removed in 1.0.0 (deprecated in 0.44): qiskit.utils.QuantumInstance and the modules qiskit.utils.quantum_instance, backend_utils, mitigation, measurement_error_mitigation and run_circuits. Each file exists at 0.23.2 and is gone at 1.3.2.",
    [N("1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (upgrade_algorithms, 1.0.0)")], None, "reference",
    mods("qiskit.utils.QuantumInstance", "qiskit.utils.quantum_instance", "qiskit.utils.backend_utils", "qiskit.utils.mitigation", "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits"),
    "Replace QuantumInstance-based execution with primitives (Sampler/Estimator, e.g. qiskit.primitives.BackendSampler / BackendEstimator) per the QuantumInstance Migration Guide https://qisk.it/qi_migration.",
    flag=True, req="The release note defers to an external migration guide (https://qisk.it/qi_migration); no concrete Before -> After in the library clone.")
add("Algorithm-oriented helpers in qiskit.utils were removed in 1.0.0: arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation and algorithm_globals. Files exist at 0.23.2 and are gone at 1.3.2. qiskit.utils.algorithm_globals / validation moved to qiskit_algorithms.utils.",
    [N("1.0/remove-algorithm-utils-707648b69af439dc.yaml (upgrade_algorithms, 1.0.0)")], None, "reference",
    mods("qiskit.utils.arithmetic", "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map", "qiskit.utils.name_unnamed_args", "qiskit.utils.validation", "qiskit.utils.algorithm_globals"),
    "Before: from qiskit.utils import algorithm_globals\nAfter: from qiskit_algorithms.utils import algorithm_globals (for validation helpers: qiskit_algorithms.utils.validation). No replacement is given for arithmetic / circuit_utils / entangler_map / name_unnamed_args other than the qiskit_algorithms.utils copies mentioned in the note.",
    flag=True, req="The note says the utilities 'have also been migrated' to qiskit_algorithms.utils but does not map each function; only algorithm_globals and validation are named.")
add("The qiskit.extensions module was removed in 1.0.0 (pending deprecation 0.45, deprecated 0.46): ExtensionError, Snapshot, SingleQubitUnitary and the gate/instruction classes, which are available from qiskit.circuit.library (DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate). qiskit/extensions exists at 0.23.2 and is gone at 1.3.2.",
    [N("1.0/remove-extensions-ce520ba419c93c58.yaml (upgrade_circuits, 1.0.0)")], None, "reference", mods("qiskit.extensions"),
    "Before: from qiskit.extensions import UnitaryGate\nAfter: from qiskit.circuit.library import UnitaryGate (same for Initialize, Isometry, UCGate, ...). SingleQubitUnitary -> qiskit.circuit.library.UnitaryGate; Snapshot has no replacement in Qiskit (superseded by Aer save instructions). Source: 1.0 release note.")
ext_methods = ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]
add("The QuantumCircuit methods that were attached by qiskit.extensions (snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz) were removed in 1.0.0. At 0.23.2 they are assigned as QuantumCircuit.<name> = ... inside qiskit/extensions/*; at 1.3.2 none exists.",
    [N("1.0/remove-extensions-ce520ba419c93c58.yaml (upgrade_circuits, 1.0.0)")], "method_removal", "reference",
    [t for m in ext_methods for t in qcm(m, True)],
    "Append the instruction explicitly: Before: qc.diagonal(diag, qubits) / qc.uc(gates, q_controls, q_target) / qc.isometry(iso, q_input, q_ancillas_for_output)\nAfter: qc.append(DiagonalGate(diag), qubits) / qc.append(UCGate(gates), [q_target] + q_controls) / qc.append(Isometry(iso, num_ancillas_zero, num_ancillas_dirty), q_input + q_ancillas_for_output), importing the gate class from qiskit.circuit.library. Source: 1.0 release note ('can still be performed by appending the appropriate instruction'). Check argument order against the class docstring (qubit ordering of UCGate differs: controls then target).")
add("Deprecated duplicate QuantumCircuit gate methods were removed in 1.0.0: cnot, toffoli, fredkin, mct, i. Confirmed absent from qiskit/circuit/quantumcircuit.py at 1.3.2 (present at 0.23.2).",
    [N("1.0/remove-extensions-ce520ba419c93c58.yaml (second upgrade_circuits entry, 1.0.0)")], "method_removal", "reference",
    [t for m in ["cnot", "toffoli", "fredkin", "mct", "i"] for t in qcm(m, True)],
    "Before: qc.cnot(0, 1); qc.toffoli(0, 1, 2); qc.fredkin(0, 1, 2); qc.mct([0, 1, 2], 3); qc.i(0)\nAfter: qc.cx(0, 1); qc.ccx(0, 1, 2); qc.cswap(0, 1, 2); qc.mcx([0, 1, 2], 3); qc.id(0). Source: 1.0 release note.")
add("QuantumCircuit.bind_parameters was removed in 1.0.0 (deprecated in 0.45).",
    [N("1.0/remove-bind-parameters-13da38072c28a881.yaml (upgrade_circuits, 1.0.0)")], "method_removal", "reference", qcm("bind_parameters", True),
    "Before: bound = qc.bind_parameters({theta: 1.0})\nAfter: bound = qc.assign_parameters({theta: 1.0}) (drop-in replacement; note assign_parameters(inplace=False) default returns a new circuit, as bind_parameters did). Source: 1.0 release note.")
add("OpenQASM 2 export helpers were removed in 1.0.0: QuantumCircuit.qasm(), Instruction.qasm(), QuantumRegister.qasm(), ClassicalRegister.qasm(), and the QuantumCircuit attributes header and extension_lib. All absent at 1.3.2 (qasm defs only remain in the removed-or-unrelated files at 0.23.2).",
    [N("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (upgrade_circuits, 1.0.0)"), N("1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml (upgrade_circuits, 1.0.0)"), N("1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_qasm, 1.0.0)"), N("1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml (upgrade_circuits, 1.0.0)")], "method_removal", "reference",
    qcm("qasm", True) + qcm("header", False) + qcm("extension_lib", False) + [T("qiskit.circuit.Instruction", "qasm", True), T("qiskit.circuit.QuantumRegister", "qasm", False), T("qiskit.circuit.ClassicalRegister", "qasm", False)],
    "Before: qasm_str = qc.qasm()\nAfter: from qiskit import qasm2; qasm_str = qasm2.dumps(qc) (or qasm2.dump(qc, path)). For pygments-formatted output use the standalone openqasm-pygments package. QuantumRegister/ClassicalRegister.qasm and Instruction.qasm have no replacement (use qasm2.dump with a complete circuit). header/extension_lib: no replacement needed. Source: 1.0 release notes.")
add("The legacy OpenQASM 2 parser package qiskit.qasm (Qasm, QasmError, ...) and qiskit.converters.ast_to_dag were removed in 1.0.0. qiskit/qasm/__init__.py is gone at 1.3.2 (only .inc data files remain); qiskit/converters/ast_to_dag.py is gone.",
    [N("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (upgrade_qasm, 1.0.0)")], None, "reference", mods("qiskit.qasm", "qiskit.converters.ast_to_dag"),
    "Before: from qiskit.qasm import Qasm; ast = Qasm(data=s).parse(); dag = ast_to_dag(ast)\nAfter: qc = QuantumCircuit.from_qasm_str(s) (or qiskit.qasm2.loads(s)); dag = qiskit.converters.circuit_to_dag(qc). Source: 1.0 release note.")
add("The qiskit.tools package was removed in 1.0.0 (deprecated 0.46): qiskit.tools.jupyter (magics, widgets, qasm_widget), qiskit.tools.monitor, qiskit.tools.events / progressbar, qiskit.tools.visualization and qiskit.tools.parallel_map. qiskit/tools exists at 0.23.2 and is gone at 1.3.2.",
    [N("1.0/remove-tools-2d13fc5ec1f45336.yaml (upgrade_misc, 1.0.0)"), N("1.0/remove-ibmq-4bb57a04991da9af.yaml (upgrade_misc, 1.0.0)"), N("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (upgrade_misc, 1.0.0)")], None, "reference", mods("qiskit.tools"),
    "Before: from qiskit.tools import parallel_map / from qiskit.tools.visualization import plot_histogram\nAfter: from qiskit.utils import parallel_map / from qiskit.visualization import plot_histogram. tools.events/progressbar: use e.g. tqdm; tools.jupyter and tools.monitor: no replacement in Qiskit (qiskit_ibm_provider.jupyter offers similar). Source: 1.0 release note.")
add("The qiskit.test package (including qiskit.test.mock, an old redirect to the fake backends) is no longer public/available: qiskit/test exists at 0.23.2 and is gone at 1.3.2.",
    [N("1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml (upgrade_misc, 1.0.0)"), N("1.0/remove-ibmq-4bb57a04991da9af.yaml (upgrade_misc, 1.0.0)")], None, "reference", mods("qiskit.test"),
    "No alternative is provided for qiskit.test (QiskitTestCase etc.): include equivalent helpers in the client's own test harness. qiskit.test.mock imports -> qiskit_ibm_runtime.fake_provider (or qiskit.providers.fake_provider.GenericBackendV2). Source: 1.0 release notes.")
fake_removed = """FakeAlmaden FakeAlmadenV2 FakeArmonk FakeArmonkV2 FakeAthens FakeAthensV2 FakeAuckland FakeBackend5QV2 FakeBackendV2 FakeBelem FakeBelemV2 FakeBoeblingen FakeBoeblingenV2 FakeBogota FakeBogotaV2 FakeBrooklyn FakeBrooklynV2 FakeBurlington FakeBurlingtonV2 FakeCairo FakeCairoV2 FakeCambridge FakeCambridgeV2 FakeCasablanca FakeCasablancaV2 FakeEssex FakeEssexV2 FakeGeneva FakeGuadalupe FakeGuadalupeV2 FakeHanoi FakeHanoiV2 FakeJakarta FakeJakartaV2 FakeJob FakeJohannesburg FakeJohannesburgV2 FakeKolkata FakeKolkataV2 FakeLagos FakeLagosV2 FakeLima FakeLimaV2 FakeLondon FakeLondonV2 FakeManhattan FakeManhattanV2 FakeManila FakeManilaV2 FakeMelbourne FakeMelbourneV2 FakeMontreal FakeMontrealV2 FakeMumbai FakeMumbaiFractionalCX FakeMumbaiV2 FakeNairobi FakeNairobiV2 FakeOslo FakeOurense FakeOurenseV2 FakeParis FakeParisV2 FakePerth FakePoughkeepsie FakePoughkeepsieV2 FakePrague FakeProvider FakeProviderFactory FakeProviderForBackendV2 FakeQasmSimulator FakeQobj FakeQuito FakeQuitoV2 FakeRochester FakeRochesterV2 FakeRome FakeRomeV2 FakeRueschlikon FakeRueschlikonV2 FakeSantiago FakeSantiagoV2 FakeSherbrooke FakeSingapore FakeSingaporeV2 FakeSydney FakeSydneyV2 FakeTenerife FakeTenerifeV2 FakeTokyo FakeTokyoV2 FakeToronto FakeTorontoV2 FakeValencia FakeValenciaV2 FakeVigo FakeVigoV2 FakeWashington FakeWashingtonV2 FakeYorktown FakeYorktownV2 ConfigurableFakeBackend FakeBackendV2LegacyQubitProps FakeBackendSimple""".split()
add("The device-specific fake backends and fake providers in qiskit.providers.fake_provider were removed in 1.0.0 (migrated to qiskit_ibm_runtime.fake_provider): " + str(len(fake_removed)) + " names exported at 0.23.2 (FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeJob, FakeQobj, FakeQasmSimulator, every FakeXxx / FakeXxxV2 device, FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps, ConfigurableFakeBackend) are not exported at 1.3.2. Names kept at 1.3.2: Fake1Q, FakeBackend, FakeOpenPulse2Q, FakeOpenPulse3Q, FakePulseBackend, FakeQasmBackend, GenericBackendV2 plus new Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. The V2 variants' names also lost their '_v2' suffix (0.24).",
    [N("1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml (upgrade_providers, 1.0.0)"), N("1.0/remove-configfake-c009f3d28b4fa12b.yaml (upgrade_providers, 1.0.0)"), N("0.24/rename-fake-backends-b08f8a66bc19088b.yaml (upgrade, 0.24.0)")], "alias_removal", "reference",
    [T("qiskit.providers.fake_provider." + n) for n in fake_removed if n not in ("FakeBackendV2LegacyQubitProps", "FakeBackendSimple", "ConfigurableFakeBackend")]
    + [T("qiskit.providers.fake_provider.fake_backend_v2." + n) for n in ("FakeBackendV2", "FakeBackend5QV2", "FakeBackendV2LegacyQubitProps", "FakeBackendSimple")]
    + [T("qiskit.providers.fake_provider.utils.configurable_backend.ConfigurableFakeBackend")]
    + mods("qiskit.providers.fake_provider.backends", "qiskit.providers.fake_provider.fake_backend_v2", "qiskit.providers.fake_provider.fake_job", "qiskit.providers.fake_provider.fake_provider", "qiskit.providers.fake_provider.fake_qasm_simulator", "qiskit.providers.fake_provider.fake_qobj", "qiskit.providers.fake_provider.fake_mumbai_v2", "qiskit.providers.fake_provider.utils.configurable_backend"),
    "Before: from qiskit.providers.fake_provider import FakeSherbrooke, FakeProvider\nAfter: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke, FakeProvider (same names). For generic test backends: from qiskit.providers.fake_provider import GenericBackendV2; GenericBackendV2(num_qubits=5) replaces FakeBackend5QV2 (different noise values). Source: 1.0 release note.")
add("Pulse jobs are no longer supported in fake backends and the BackendV1 fake pulse payloads of retired devices were dropped; fake backend objects from qiskit.providers.fake_provider that remain (Fake7QPulseV1 etc.) no longer run pulse simulation (removal of the Aer pulse simulator).",
    [N("1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (upgrade_misc, 1.0.0)")], None, "environment", [],
    "For pulse-level simulation use a special-purpose library such as Qiskit Dynamics (per the release note). Not locatable.", flag=True,
    req="Behavioural removal in the Aer-simulation path; no API name to locate. Recorded for completeness; client-specific.")

# ---- pulse ------------------------------------------------------------------
add("qiskit.pulse.instructions.Call (also qiskit.pulse.Call) was removed in 1.0.0; qiskit/pulse/instructions/call.py is gone at 1.3.2.",
    [N("1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml (upgrade_pulse, 1.0.0)")], "class_removal", "reference",
    mods("qiskit.pulse.instructions.Call", "qiskit.pulse.Call", "qiskit.pulse.instructions.call"),
    "No alternative instruction is provided (release note). For called schedules use ScheduleBlock.references instead of looking for Call instructions.", flag=False)
builder_removed = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]
add("The pulse-builder functions that inject circuits/gates into pulse contexts were removed in 1.0.0: " + ", ".join("pulse.builder." + b for b in builder_removed) + ". Each is a module-level def in qiskit/pulse/builder.py at 0.23.2 and absent at 1.3.2.",
    [N("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (upgrade_pulse, 1.0.0)")], "method_removal", "reference",
    [T("qiskit.pulse.builder." + b) for b in builder_removed],
    "Build full pulse schedules instead of injecting gates: Before: with pulse.build(backend) as s: pulse.cx(0, 1)\nAfter: sched = backend.defaults().instruction_schedule_map.get('cx', (0, 1)) (BackendV1) or backend.target['cx'][(0, 1)].calibration (BackendV2); then pulse.call(sched) inside a builder context. Source: 1.0 release note.")
for kwn in ("default_transpiler_settings", "default_circuit_scheduler_settings"):
    add("The %s argument of qiskit.pulse.build was removed in 1.0.0 (it existed at 0.23.2 in qiskit/pulse/builder.py build(), absent at 1.3.2)." % kwn,
        [N("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (upgrade_pulse, 1.0.0)")], "optional_param_removal", "call",
        mods("qiskit.pulse.build", "qiskit.pulse.builder.build"), "Drop the keyword: with pulse.build(backend) as sched: ... (transpiler/scheduler settings contexts were removed together with it). Source: 1.0 release note.",
        filters={"keywords": [kwn]})
add("ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0.0.",
    [N("1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml (upgrade_pulse, 1.0.0)"), "https://github.com/Qiskit/qiskit/issues/11654"], "method_removal", "reference",
    [T(c, m, True) for c in ("qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock") for m in ("scoped_parameters", "search_parameters")],
    "Use ScheduleBlock.parameters and iterate ScheduleBlock.references, comparing to each sub-reference's .parameters, to tell which subroutine a parameter belongs to. Source: 1.0 release note.")
add("ParametricPulse (qiskit.pulse.library.ParametricPulse) and its module qiskit.pulse.library.parametric_pulses were removed in 1.0.0; qiskit/pulse/library/parametric_pulses.py is gone at 1.3.2.",
    [N("1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml (upgrade_pulse, 1.0.0)")], "class_removal", "reference",
    mods("qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses"),
    "Use SymbolicPulse (qiskit.pulse.library.SymbolicPulse) and its documentation; library pulses Gaussian, Drag, ... are SymbolicPulse subclasses already. Source: 1.0 release note.")
disc = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]
add("The discrete pulse library (qiskit.pulse.library.discrete and the lower-case waveform functions constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag exported from qiskit.pulse.library) was removed in 1.0.0. At 0.23.2 pulse/library/__init__.py imports them from .discrete; at 1.3.2 it does not and discrete.py is gone.",
    [N("1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml (upgrade_pulse, 1.0.0)")], "alias_removal", "reference",
    mods("qiskit.pulse.library.discrete") + [T("qiskit.pulse.library." + d) for d in disc] ,
    "Use the SymbolicPulse counterparts: gaussian(...) -> pulse.Gaussian(duration, amp, sigma).get_waveform() or use pulse.Gaussian directly; the other lower-case functions have CamelCase counterparts (Constant, Square, Sawtooth, Triangle, Cos, Sin, GaussianDeriv, Sech, SechDeriv, GaussianSquare, Drag); zero(d) -> pulse.Constant(d, 0). Source: 1.0 release note says 'All of the removed pulses have a SymbolicPulse counterpart' and points to the 0.46 notes.",
    flag=True, req="The 1.0 note defers the exact per-function mapping to the 0.46 release notes (not part of this clone's range); the CamelCase mapping here is from the note's statement plus class names, argument-level equivalence not verified.")
conv_m = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot", "bind_pulse", "convert_parametric"]
add("Public per-instruction methods of qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter and QobjToInstructionConverter (convert_acquire, convert_bundled_acquires, convert_set_frequency, convert_shift_frequency, convert_set_phase, convert_shift_phase, convert_delay, convert_play, convert_snapshot, bind_pulse, convert_parametric) were removed in 1.0.0 and replaced by protected ones dispatched from the single entry point (calling the converter object).",
    [N("1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml (upgrade_pulse, 1.0.0)")], "method_removal", "reference",
    [T(c, m, False) for c in ("qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter", "qiskit.qobj.converters.QobjToInstructionConverter", "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter") for m in conv_m],
    "Call the converter object itself: Before: converter.convert_play(shift, instruction)\nAfter: converter(shift, instruction). Source: 1.0 release note ('calling the class as like a function').", flag=False)
add("qiskit.visualization.pulse (SchedStyle, PulseStyle, matplotlib.EventsOutputChannels / WaveformDrawer / ScheduleDrawer, interpolation.interp1d / step_wise) was removed in 1.0.0; qiskit/visualization/pulse is gone at 1.3.2.",
    [N("1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml (upgrade_visualization, 1.0.0)")], None, "reference", mods("qiskit.visualization.pulse"),
    "Use qiskit.visualization.pulse_drawer (new interface) per the release note.")
add("Methods to_dict of qiskit.pulse.transforms AlignmentKind, AlignEquispaced and AlignFunc were removed in 0.45.0 (to_dict removed in alignments.py: 3 defs at 0.23.2, 0 at 1.3.2).",
    [N("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (upgrade, 0.45.0)")], "method_removal", "reference",
    [T("qiskit.pulse.transforms." + c, "to_dict", True) for c in ("AlignmentKind", "AlignEquispaced", "AlignFunc")] + [T("qiskit.pulse.transforms.alignments." + c, "to_dict", True) for c in ("AlignmentKind", "AlignEquispaced", "AlignFunc")],
    "No replacement is given in the release note.", flag=True, req="Release note names no replacement for AlignmentKind.to_dict.")
add("qiskit.scheduler.utils (format_meas_map, measure, measure_all) was removed in 0.45.0; functions moved earlier to qiskit.pulse.utils.format_meas_map, qiskit.pulse.macros.measure, qiskit.pulse.macros.measure_all. qiskit/scheduler/utils.py exists at 0.23.2 and is gone at 1.3.2.",
    [N("0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml (upgrade, 0.45.0)"), N("0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml (upgrade, 0.45.0)")], None, "reference", mods("qiskit.scheduler.utils"),
    "Before: from qiskit.scheduler.utils import measure\nAfter: from qiskit.pulse.macros import measure (measure_all likewise; format_meas_map -> qiskit.pulse.utils.format_meas_map). Source: 0.45 release notes.")

# ---- quantum_info ------------------------------------------------------------
add("qiskit.quantum_info.PauliTable, StabilizerTable and random_pauli_table, random_stabilizer_table were removed in 0.45.0.",
    [N("0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml (upgrade, 0.45.0)"), N("0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (upgrade, 0.45.0)")], "class_removal", "reference",
    mods("qiskit.quantum_info.PauliTable", "qiskit.quantum_info.StabilizerTable", "qiskit.quantum_info.random_pauli_table", "qiskit.quantum_info.random_stabilizer_table",
         "qiskit.quantum_info.random.random_pauli_table", "qiskit.quantum_info.random.random_stabilizer_table",
         "qiskit.quantum_info.operators.symplectic.pauli_table", "qiskit.quantum_info.operators.symplectic.stabilizer_table"),
    "Before: PauliTable / StabilizerTable / random_pauli_table(n) / random_stabilizer_table(n)\nAfter: PauliList / StabilizerTable -> PauliList, random_pauli_list(n); random_stabilizer_table -> qiskit.quantum_info.random.random_pauli_list. Source: 0.45 release notes.")
add("The qiskit.quantum_info.synthesis module was removed in 1.0.0. The names OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, decompose_clifford, decompose_cnotdihedral and cnot_rxx_decompose are no longer exported from qiskit.quantum_info (they were in __init__ at 0.23.2, not at 1.3.2). Also TwoQubitBasisDecomposer.__call__'s first parameter was renamed from target to unitary (the 'target' keyword alias was removed).",
    [N("1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml (upgrade_quantum_info, 1.0.0)"), N("1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml (upgrade_synthesis, 1.0.0)"), N("1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler, 1.0.0)")], "alias_removal", "reference",
    mods("qiskit.quantum_info.synthesis", "qiskit.quantum_info.OneQubitEulerDecomposer", "qiskit.quantum_info.TwoQubitBasisDecomposer", "qiskit.quantum_info.XXDecomposer", "qiskit.quantum_info.two_qubit_cnot_decompose", "qiskit.quantum_info.decompose_clifford"),
    "Before: from qiskit.quantum_info import OneQubitEulerDecomposer, TwoQubitBasisDecomposer\nAfter: from qiskit.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose. decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full; cnot_rxx_decompose has no replacement. A decomposer called as decomp(target=U) must become decomp(U) or decomp(unitary=U). Source: 1.0 release notes.")
add("Pauli constructor arguments changed in 0.45.0: the separate z / x array arguments and the label argument were removed (Pauli.__init__ is (data) only at 1.3.2; (data=None, x=None, *, z=None, label=None) at 0.23.2). Pauli(z, x) with two positional/keyword args is broken.",
    [N("0.45/remove_8070-09b64e3a2aca1c2d.yaml (upgrade, 0.45.0)")], "optional_param_removal", "call",
    [T(e, "__init__", False) for e in ("qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli", "qiskit.quantum_info.operators.symplectic.Pauli", "qiskit.quantum_info.operators.symplectic.pauli.Pauli")],
    "Before: Pauli(z, x) / Pauli(z=z, x=x)\nAfter: Pauli((z, x)) or Pauli((z, x, phase)). Source: 0.45 release note.", filters={"minArgs": 2, "maxArgs": 64})
add("Pauli(label=...) keyword was removed in 0.45.0 (Pauli.__init__ takes only data at 1.3.2).",
    [N("0.45/remove_8070-09b64e3a2aca1c2d.yaml (upgrade, 0.45.0)")], "optional_param_removal", "call",
    [T(e, "__init__", False) for e in ("qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli", "qiskit.quantum_info.operators.symplectic.Pauli", "qiskit.quantum_info.operators.symplectic.pauli.Pauli")],
    "Before: Pauli(label='XYZ')\nAfter: Pauli('XYZ'). Source: 0.45 release note.", filters={"keywords": ["label"]})
add("Pauli(z=...) keyword was removed in 0.45.0 (Pauli.__init__ takes only data at 1.3.2).",
    [N("0.45/remove_8070-09b64e3a2aca1c2d.yaml (upgrade, 0.45.0)")], "optional_param_removal", "call",
    [T(e, "__init__", False) for e in ("qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli", "qiskit.quantum_info.operators.symplectic.Pauli", "qiskit.quantum_info.operators.symplectic.pauli.Pauli")],
    "Before: Pauli(z=z_array, x=x_array)\nAfter: Pauli((z_array, x_array)). Source: 0.45 release note.", filters={"keywords": ["z"]})
add("The import path qiskit.quantum_info.operators.pauli was removed in 0.45.0 (file gone at 1.3.2).",
    [N("0.45/remove_8070-09b64e3a2aca1c2d.yaml (upgrade, 0.45.0)")], None, "reference", mods("qiskit.quantum_info.operators.pauli"),
    "Before: from qiskit.quantum_info.operators.pauli import Pauli\nAfter: from qiskit.quantum_info import Pauli. Source: 0.45 release note.")
add("pauli_basis lost its pauli_list argument in 0.45.0 (signature pauli_basis(num_qubits, weight=False) at 1.3.2; had pauli_list=None at 0.23.2); the return type is always PauliList.",
    [N("0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (upgrade, 0.45.0)")], "optional_param_removal", "call",
    mods("qiskit.quantum_info.pauli_basis", "qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis"),
    "Drop pauli_list=...: Before: pauli_basis(2, pauli_list=True)\nAfter: pauli_basis(2) (PauliList is the only return type). Source: 0.45 release note.", filters={"keywords": ["pauli_list"]})
add("Clifford.__getitem__ / __setitem__ (indexing a Clifford) were removed in 1.0.0 (def at 0.23.2 clifford.py, none at 1.3.2). Indexing syntax cannot be located by the AST locator.",
    [N("1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml (upgrade_quantum_info, 1.0.0)")], "method_removal", "environment", [],
    "Index or iterate the tableau instead: Before: cliff[i]\nAfter: cliff.tableau[i]. Source: 1.0 release note.", flag=True,
    req="Subscript syntax on Clifford objects is not expressible as a locator pattern; stage 2 must search for indexing of Clifford instances manually.")

# ---- transpiler / passmanager -----------------------------------------------
def pas(name): return [T(m + "." + name) for m in ("qiskit.transpiler.passes", "qiskit.transpiler.passes.basis", "qiskit.transpiler.passes.basis.unroller") if True]
add("The Unroller transpiler pass was removed in 1.0.0 (deprecated 0.45); qiskit/transpiler/passes/basis/unroller.py is gone at 1.3.2.",
    [N("1.0/remove-deprecated-unroller-4693330708c681e0.yaml (upgrade_transpiler, 1.0.0)")], "class_removal", "reference", pas("Unroller"),
    "Before: Unroller(basis_gates)\nAfter: from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib; PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]). Source: 1.0 release note.")
add("BIPMapping routing pass was removed in 0.45.0 (moved to the external qiskit-bip-mapper plugin; the bip-mapper extra was removed too).",
    [N("0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml (upgrade, 0.45.0)")], "class_removal", "reference",
    mods("qiskit.transpiler.passes.BIPMapping", "qiskit.transpiler.passes.routing.BIPMapping", "qiskit.transpiler.passes.routing.algorithms.bip_model", "qiskit.transpiler.passes.routing.bip_mapping"),
    "pip install qiskit-bip-mapper and use it as a transpile routing_method plugin (https://github.com/qiskit-community/qiskit-bip-mapper). Source: 0.45 release note.", flag=True, req="Exact plugin routing_method string is documented in the external package, not in this clone.")
add("Transpiler passes NoiseAdaptiveLayout and CrosstalkAdaptiveSchedule were removed in 1.0.0, together with the layout_method plugin 'noise_adaptive'.",
    [N("1.0/remove-old-noise-passes-7e157023a04f5f16.yaml (upgrade_transpiler, 1.0.0)")], "class_removal", "reference",
    mods("qiskit.transpiler.passes.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.noise_adaptive_layout", "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule"),
    "Use VF2Layout / VF2PostLayout for noise-aware layouts; no replacement for CrosstalkAdaptiveSchedule (use Qiskit 0.46.x if needed). layout_method='noise_adaptive' must be changed. Source: 1.0 release note.")
add("Transpiler passes CXDirection and CheckCXDirection were removed in 0.45.0.",
    [N("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (upgrade, 0.45.0)")], "class_removal", "reference",
    mods("qiskit.transpiler.passes.CXDirection", "qiskit.transpiler.passes.utils.CXDirection", "qiskit.transpiler.passes.utils.cx_direction", "qiskit.transpiler.passes.CheckCXDirection", "qiskit.transpiler.passes.utils.CheckCXDirection", "qiskit.transpiler.passes.utils.check_cx_direction"),
    "Before: CXDirection(coupling_map) / CheckCXDirection(coupling_map)\nAfter: GateDirection(coupling_map) / CheckGateDirection(coupling_map). Source: 0.45 release note.")
add("LinearFunctionsSynthesis transpiler pass was removed in 1.0.0 (a thin wrapper over HighLevelSynthesis).",
    [N("1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler, 1.0.0)")], "class_removal", "reference",
    [T(m + ".LinearFunctionsSynthesis") for m in ("qiskit.transpiler.passes", "qiskit.transpiler.passes.synthesis")],
    "Use HighLevelSynthesis instead. Source: 1.0 release note.")
add("Import paths qiskit.transpiler.passes.scheduling.calibration_creators and qiskit.transpiler.passes.scheduling.rzx_templates were removed in 1.0.0 (files gone at 1.3.2).",
    [N("1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler, 1.0.0)")], None, "reference",
    mods("qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates"),
    "Import RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho / rzx_templates directly from qiskit.transpiler.passes. Source: 1.0 release note.")
add("The qiskit.transpiler.synthesis module was removed in 1.0.0 (aqc moved to qiskit.synthesis.unitary.aqc; graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin). qiskit/transpiler/synthesis is gone at 1.3.2.",
    [N("1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml (upgrade_transpiler, 1.0.0)")], None, "reference", mods("qiskit.transpiler.synthesis"),
    "Before: from qiskit.transpiler.synthesis import graysynth, cnot_synth\nAfter: from qiskit.synthesis import synth_cnot_phase_aam, synth_cnot_count_full_pmh; AQC: from qiskit.synthesis.unitary import aqc. Source: 1.0 release note.")
add("preset_passmanagers.common.get_vf2_call_limit was removed in 1.0.0 (replaced by get_vf2_limits).",
    [N("1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml (upgrade_transpiler, 1.0.0)")], "method_removal", "reference",
    mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
    "Before: get_vf2_call_limit(...)\nAfter: get_vf2_limits(...). Source: 1.0 release note (check the new return shape in qiskit/transpiler/preset_passmanagers/common.py).", flag=True,
    req="Replacement exists but its signature/return shape was not compared against get_vf2_call_limit.")
add("Target.aquire_alignment (typo name) was removed in 1.0.0.",
    [N("1.0/deprecate_aquire_alignment-28f64480ed838328.yaml (upgrade_transpiler, 1.0.0)")], "method_removal", "reference",
    [T("qiskit.transpiler.Target", "aquire_alignment", False), T("qiskit.transpiler.target.Target", "aquire_alignment", False)],
    "Before: target.aquire_alignment\nAfter: target.acquire_alignment. Source: 1.0 release note.")
add("CouplingMap.subgraph was removed in 0.45.0 (def exists at 0.23.2 coupling.py, absent at 1.3.2).",
    [N("0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (upgrade, 0.45.0)")], "method_removal", "reference",
    [T("qiskit.transpiler.CouplingMap", "subgraph", True), T("qiskit.transpiler.coupling.CouplingMap", "subgraph", True)],
    "Use CouplingMap.reduce in place of subgraph (per release note); note the two have different semantics (reduce returns a CouplingMap with relabelled qubits); check the reduce docstring.", flag=True,
    req="Release note names reduce as the substitute but argument/return equivalence with subgraph was not verified.")
add("RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho no longer accept qubit_channel_mapping (removed in 0.45.0; argument was ignored with a warning at 0.23.2).",
    [N("0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml (upgrade, 0.45.0)")], "optional_param_removal", "call",
    [T(m + "." + c, "__init__", False) for c in ("RZXCalibrationBuilder", "RZXCalibrationBuilderNoEcho") for m in ("qiskit.transpiler.passes", "qiskit.transpiler.passes.calibration.rzx_builder")],
    "Drop the qubit_channel_mapping argument. Source: 0.45 release note.", filters={"keywords": ["qubit_channel_mapping"]})
add("PassManager.append and PassManager.replace no longer accept max_iteration or flow-controller keyword conditions (condition=, do_while=, ...): at 1.3.2 they are append(passes) and replace(index, passes) only (1.0.0 removal; signatures at 0.23.2 had max_iteration and **flow_controller_conditions).",
    [N("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler, 1.0.0)")], "var_keyword_removal", "call",
    [T("qiskit.transpiler.PassManager", "append", True), T("qiskit.transpiler.passmanager.PassManager", "append", True)],
    "Before: pm.append(my_pass, condition=cond, do_while=dw)\nAfter: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)). Source: 1.0 release note.",
    filters={"minArgs": 2, "maxArgs": 64})
add("PassManager.replace no longer accepts max_iteration or flow-controller condition keywords (1.0.0).",
    [N("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler, 1.0.0)")], "var_keyword_removal", "call",
    [T("qiskit.transpiler.PassManager", "replace", True), T("qiskit.transpiler.passmanager.PassManager", "replace", True)],
    "Before: pm.replace(0, my_pass, condition=cond)\nAfter: pm.replace(0, ConditionalController(my_pass, condition=cond)). Source: 1.0 release note.",
    filters={"minArgs": 3, "maxArgs": 64})
add("PassManager.passes() / StagedPassManager.passes() (list-of-dict representation) were removed in 1.0.0 (the flow-controller append methods removed at the same time only existed in 0.45-1.0 and are not reachable from 0.42 code).",
    [N("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler, 1.0.0)")], "method_removal", "reference",
    [T("qiskit.transpiler.PassManager", "passes", True), T("qiskit.transpiler.passmanager.PassManager", "passes", True), T("qiskit.transpiler.StagedPassManager", "passes", True), T("qiskit.transpiler.passmanager.StagedPassManager", "passes", True),
     ],
    "Before: pm.passes()\nAfter: pm.to_flow_controller().tasks (linearised tuple of tasks). Controllers' task pipeline is frozen: pass it at construction. Source: 1.0 release note.")
add("Legacy pass-manager classes were removed in 1.0.0: qiskit.passmanager.flow_controllers.FlowController, qiskit.transpiler.fencedobjs (FencedObject, FencedPropertySet, FencedDAGCircuit) and qiskit.transpiler.runningpassmanager.RunningPassManager (runningpassmanager.py and fencedobjs.py are gone at 1.3.2).",
    [N("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler, 1.0.0)"), N("0.45/add-passmanager-module-3ae30cff52cb83f1.yaml (upgrade, 0.45.0)")], "class_removal", "reference",
    mods("qiskit.transpiler.runningpassmanager", "qiskit.transpiler.fencedobjs", "qiskit.transpiler.runningpassmanager.RunningPassManager"),
    "Use the passmanager flow controllers: qiskit.passmanager.ConditionalController, DoWhileController, FlowControllerLinear (BaseController subclasses). Fenced objects have no replacement. Source: 1.0 release note.")
# ---- circuit ----------------------------------------------------------------
add("IntegerComparator.num_ancilla_qubits was removed in 1.0.0 (the deprecated property no longer exists in integer_comparator.py); PolynomialPauliRotations.num_ancilla_qubits was removed in 0.45.0 (the class now inherits FunctionalPauliRotations.num_ancilla_qubits, which returns 0 instead of the old deprecated value).",
    [N("1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml (upgrade_circuits, 1.0.0)"), N("0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml (upgrade, 0.45.0)")], "field_removal", "read",
    [T(m + ".IntegerComparator", "num_ancilla_qubits", False) for m in ("qiskit.circuit.library", "qiskit.circuit.library.arithmetic")] + [T(m + ".PolynomialPauliRotations", "num_ancilla_qubits", False) for m in ("qiskit.circuit.library", "qiskit.circuit.library.arithmetic")],
    "Before: comparator.num_ancilla_qubits\nAfter: comparator.num_ancillas (same for PolynomialPauliRotations). Source: release notes.")
add("Bit.register and Bit.index were removed in 1.0.0 (bits live only in the context of a circuit).",
    [N("1.0/fixes_10744-83e5f33f5db74a22.yaml (upgrade_circuits, 1.0.0)")], "field_removal", "read",
    [T(c, m, True) for c in ("qiskit.circuit.Qubit", "qiskit.circuit.Clbit", "qiskit.circuit.bit.Bit", "qiskit.circuit.AncillaQubit") for m in ("register", "index")],
    "Before: qubit.register, qubit.index\nAfter: loc = qc.find_bit(qubit); loc.registers (list of (register, index)), loc.index. Source: 1.0 release note.")
add("Importing Int1, Int2, classical_function and BooleanExpression (the old name of BooleanFunction) from qiskit.circuit stopped working in 1.0.0: at 0.23.2 qiskit/circuit/__init__.py serves them through a _DEPRECATED_NAMES module __getattr__; at 1.3.2 it is gone. The release note lists BooleanFunction (the new class name in qiskit.circuit.classicalfunction).",
    [N("1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml (upgrade_circuits, 1.0.0)")], "alias_removal", "reference",
    [T("qiskit.circuit." + n) for n in ("Int1", "Int2", "BooleanExpression", "classical_function")],
    "Before: from qiskit.circuit import classical_function\nAfter: from qiskit.circuit.classicalfunction import classical_function (BooleanExpression is named BooleanFunction there; Int1/Int2 from qiskit.circuit.classicalfunction.types); requires the tweedledum package. Source: 1.0 release note.")
add("Register.name_format was removed in 1.0.0 (register names are unrestricted); the module qiskit.circuit.qpy_serialization was removed in 1.0.0 (use qiskit.qpy).",
    [N("1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_circuits, upgrade_qpy, 1.0.0)")], "field_removal", "reference",
    [T("qiskit.circuit.qpy_serialization"), T("qiskit.circuit.register.Register", "name_format", False), T("qiskit.circuit.QuantumRegister", "name_format", False), T("qiskit.circuit.ClassicalRegister", "name_format", False)],
    "Before: from qiskit.circuit import qpy_serialization\nAfter: from qiskit import qpy. name_format: no replacement needed (regex was [a-z][a-zA-Z0-9_]*, no longer enforced). Source: 1.0 release note.")
add("The circuit_cregs argument of InstructionSet's constructor was removed in 0.25.0 (InstructionSet.__init__ takes only keyword resource_requester at 1.3.2).",
    [N("0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml (upgrade, 0.25.0)")], "optional_param_removal", "call",
    [T("qiskit.circuit.InstructionSet", "__init__", False), T("qiskit.circuit.instructionset.InstructionSet", "__init__", False)],
    "Before: InstructionSet(circuit_cregs)\nAfter: InstructionSet(resource_requester=callable) (see release note example). Source: 0.25 release note.",
    filters={"minArgs": 1, "maxArgs": 64})
add("QuantumCircuit.metadata can no longer be None: it always returns a dict and the setter raises TypeError for anything but a dict (0.24.0; setter confirmed in quantumcircuit.py at 1.3.2). DAGCircuit/DAGDependency metadata default changed from None to {}.",
    [N("0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml (upgrade, 0.24.0)"), N("1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_circuits, 1.0.0)")], "attribute_type_change", "write",
    [T(c, "metadata", True) for c in QC],
    "Before: qc.metadata = None / if qc.metadata is None\nAfter: qc.metadata = {} (clear with {}) / if not qc.metadata. Source: 0.24 and 1.0 release notes.")
add("DAGDepNode.condition was removed in 0.24.0 (property exists at 0.23.2 dagdepnode.py, absent at 1.3.2).",
    [N("0.24/6110-709f6fa891bdb26b.yaml (upgrade, 0.24.0)")], "field_removal", "read",
    [T("qiskit.dagcircuit.DAGDepNode", "condition", False), T("qiskit.dagcircuit.dagdepnode.DAGDepNode", "condition", False)],
    "Before: node.condition\nAfter: node.op.condition when node.type == 'op'. Source: 0.24 release note.")
single = ["DCXGate", "ECRGate", "HGate", "IGate", "iSwapGate", "SGate", "SdgGate", "SwapGate", "SXGate", "SXdgGate", "TGate", "TdgGate", "XGate", "RCCXGate", "RC3XGate", "YGate", "ZGate", "CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate", "Measure", "Reset"]
ctrl = {"CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate"}
def sing_targets():
    out = []
    for g in single:
        mods_ = ["qiskit.circuit." + g] if g in ("Measure", "Reset") else ["qiskit.circuit.library." + g]
        for fq in mods_:
            for m in ("label", "duration", "unit", "condition") + (("ctrl_state",) if g in ctrl else ()):
                out.append(T(fq, m, False))
    return out
add("The standard singleton gates/instructions (DCXGate, ECRGate, HGate, IGate, iSwapGate, SGate, SdgGate, SwapGate, SXGate, SXdgGate, TGate, TdgGate, XGate, RCCXGate, RC3XGate, YGate, ZGate, CHGate, CSGate, CSdgGate, CSwapGate, CSXGate, CXGate, CCXGate, C3SXGate, C3XGate, C4XGate, CYGate, CZGate in 0.45.0; Measure and Reset in 1.0.0) are immutable shared instances: setting label, duration, unit, condition (and ctrl_state for controlled gates) after construction raises an error. SingletonGate / SingletonControlledGate / SingletonInstruction do not exist at 0.23.2 and exist at 1.3.2.",
    [N("0.45/singletons-83782de8bd062cbc.yaml (upgrade, 0.45.0)"), N("1.0/singletonize-instructions-78723f68cd0ac03f.yaml (upgrade_circuits, 1.0.0)")], "attribute_type_change", "write", sing_targets(),
    "Before: g = XGate(); g.label = 'foo'\nAfter: g = XGate(label='foo') (a mutable instance is returned), or g = XGate().to_mutable(); g.label = 'foo'. condition: use g.c_if(...) (which returns a mutable copy). Source: 0.45 / 1.0 release notes. Also type(XGate()) is XGate may now be False; use isinstance or Instruction.base_class.")
add("QuantumCircuit/Gate usage that assumes unique instruction instances changes with the singleton gates (0.45.0) and Rust-backed circuits (1.2.0): shared references mean CircuitInstruction.operation / DAGOpNode.op mutation by reference (e.g. qc.data[0].operation.params[0] = x, node.op.params[0] = x) no longer changes the circuit/DAG (1.2.0), and DAGNode objects are fresh objects per access (1.3.0).",
    [N("0.45/singletons-83782de8bd062cbc.yaml (upgrade, 0.45.0)"), N("1.2/circuit-gates-rust-5c6ab6c58f7fd2c9.yaml (upgrade_circuits, 1.2.0; tag 1.2.4)"), N("1.3/dag-oxide-60b3d7219cb21703.yaml (upgrade_transpiler, 1.3.0)")], None, "environment", [],
    "Replace in-place mutation: op = qc.data[0].operation; op.params[0] = 3.14; qc.data[0] = qc.data[0].replace(operation=op); for DAGs: dag.substitute_node(node, new_op). Source: release notes.", flag=True,
    req="Attribute-chain mutation cannot be expressed as a locator pattern; stage 2 must review code mutating .operation/.op/.params in place.")

# ---- transpile / defaults ------------------------------------------------------
add("transpile() no longer accepts lists of per-circuit values for arguments other than circuits (broadcasting removed in 0.25.0).",
    [N("0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml (upgrade, 0.25.0)")], None, "call",
    mods("qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"),
    "Before: transpile([qc]*6, coupling_map=cmaps)\nAfter: [transpile(qc, coupling_map=cm) for cm in cmaps] (or qiskit.utils.parallel_map). Source: 0.25 release note.", flag=True,
    req="Whether a given call broadcasts lists cannot be decided from the call syntax; the repair step must inspect the argument values.")
add("transpile() now assumes qubits start in |0> (new argument qubits_initially_zero=True, 1.3.0), which lets the compiler optimise away resets/ancilla preparation; calls that do not pass qubits_initially_zero get the new behaviour. The 0.25.0 transpile also gets different results by default (see output-change record).",
    [N("1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml (upgrade_transpiler, 1.3.0)")], "optional_param_addition", "call",
    mods("qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
    "Pass qubits_initially_zero=False to keep the previous assumption. Source: 1.3 release note; signature confirmed in qiskit/compiler/transpiler.py at 1.3.2.",
    filters={"omits": [{"name": "qubits_initially_zero", "position": None}]})
add("generate_preset_pass_manager's approximation_degree default changed from None to 1.0 (1.0.0; signature confirmed at both tags: the function lives in qiskit/transpiler/preset_passmanagers/__init__.py at 0.23.2 with approximation_degree=None, and in generate_preset_pass_manager.py at 1.3.2 with 1.0). optimization_level also gained default 2.",
    [N("1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml (upgrade_transpiler, 1.0.0)")], "default_value_change", "call",
    mods("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
    "To keep the old behaviour pass approximation_degree=None explicitly. Source: 1.0 release note.",
    filters={"omits": [{"name": "approximation_degree", "position": 14}]})
add("convert_to_target's add_delay default changed from False to True (1.0.0; confirmed at both tags: add_delay: bool = False at 0.23.2, = True at 1.3.2, position 4).",
    [N("1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (upgrade_providers, 1.0.0)")], "default_value_change", "call",
    mods("qiskit.providers.backend_compat.convert_to_target"),
    "Pass add_delay=False to keep the previous behaviour. Source: 1.0 release note.", filters={"omits": [{"name": "add_delay", "position": 4}]})
add("convert_to_target gained filter_faulty=True (1.0.0): faulty qubits/gates are removed by default (new parameter at 1.3.2, absent at 0.23.2).",
    [N("1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (upgrade_providers, 1.0.0)")], "optional_param_addition", "call",
    mods("qiskit.providers.backend_compat.convert_to_target"),
    "Pass filter_faulty=False to keep faulty qubits/gates in the converted Target. Source: 1.0 release note.", filters={"omits": [{"name": "filter_faulty", "position": None}]})
add("The default Matplotlib circuit drawer style changed to 'iqp' in 1.0.0 (0.45.0 first warned; qiskit/visualization/circuit/qcstyle.py defaults to iqp.json at 1.3.2; the old default is available as 'clifford'). Affects circuit_drawer / QuantumCircuit.draw with output='mpl' without a style.",
    [N("1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (upgrade_visualization, 1.0.0)"), N("0.45/change-mpl-default-55c19d84713f276c.yaml (upgrade, 0.45.0)")], "default_value_change", "call",
    [T("qiskit.visualization.circuit_drawer"), T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "To keep the old look: circuit.draw('mpl', style='clifford') / circuit_drawer(circuit, output='mpl', style='clifford'). Source: release notes.",
    filters={"omits": [{"name": "style", "position": 3}]})
add("QuantumCircuit.draw with output='mpl' and no style also changed to the 'iqp' default style (see circuit_drawer BC).",
    [N("1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (upgrade_visualization, 1.0.0)")], "default_value_change", "call",
    [T(c, "draw", True) for c in QC], "circuit.draw('mpl', style='clifford') keeps the old style. Source: 1.0 release note.",
    filters={"omits": [{"name": "style", "position": 3}]})
for fn in ("plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"):
    pass
add("The rho argument of plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec and plot_state_qsphere was removed in 0.45.0 (replaced by state). Confirmed in state_visualization.py: rho=None / @deprecate_arguments({'rho': 'state'}) at 0.23.2 (10 occurrences), none at 1.3.2.",
    [N("0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml (upgrade, 0.45.0)")], "optional_param_removal", "call",
    [T(m + "." + fn) for fn in ("plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere") for m in ("qiskit.visualization", "qiskit.visualization.state_visualization")],
    "Before: plot_state_city(rho=dm)\nAfter: plot_state_city(state=dm) (or positionally). Source: 0.45 release note.", filters={"keywords": ["rho"]})
add("qiskit.visualization.qcstyle was removed in 1.0.0, and the helper functions num_to_latex_ket / numbers_to_latex_terms in qiskit.visualization.state_visualization were removed (absent at 1.3.2).",
    [N("1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (upgrade_visualization, 1.0.0)"), N("1.0/fix_11143-d32a262538873a9d.yaml (upgrade_visualization, 1.0.0)")], None, "reference",
    mods("qiskit.visualization.qcstyle", "qiskit.visualization.state_visualization.num_to_latex_ket", "qiskit.visualization.state_visualization.numbers_to_latex_terms"),
    "qcstyle -> qiskit.visualization.circuit.qcstyle. num_to_latex_ket / numbers_to_latex_terms: use sympy nsimplify and latex (per release note).", flag=False)
add("The visualization helper circuit attributes removed: QCircuitImage constructor arguments qregs, cregs, layout, global_phase were removed in 0.45.0 (and the equivalent MatplotlibDrawer and TextDrawing arguments in 0.24/0.25.0; internal classes).",
    [N("0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (upgrade, 0.45.0)"), N("0.25/remove-deprecated-mpl-drawer-9d6eaa40d5a86777.yaml (upgrade, 0.25.0)"), N("0.24/circuit_visualization_args_removed-73399f362ab863b3.yaml (upgrade, 0.24.0)")], "optional_param_removal", "call",
    [T("qiskit.visualization.circuit.latex.QCircuitImage", "__init__", False), T("qiskit.visualization.circuit.matplotlib.MatplotlibDrawer", "__init__", False), T("qiskit.visualization.circuit.text.TextDrawing", "__init__", False)],
    "These objects are inferred from the circuit now; drop the layout, global_phase, qregs, cregs arguments. Internal worker classes; unlikely in client code. Source: release notes.", filters={"keywords": ["qregs"]})
add("The max_credits argument of assemble() and of the Qobj configuration classes was removed in 0.24.0 (assembler.py still has max_credits at 0.23.2, none at 1.3.2).",
    [N("0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml (upgrade, 0.24.0)")], "optional_param_removal", "call",
    mods("qiskit.assemble", "qiskit.compiler.assemble", "qiskit.compiler.assembler.assemble"),
    "Drop max_credits=...; no alternative is necessary (credits system unused). Source: 0.24 release note.", filters={"keywords": ["max_credits"]})
add("qiskit.qpy.dump no longer accepts the circuits keyword (removed in 0.45.0; programs is the only name at 1.3.2).",
    [N("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (upgrade, 0.45.0)")], "optional_param_removal", "call",
    mods("qiskit.qpy.dump", "qiskit.qpy.interface.dump"), "Before: qpy.dump(circuits=qcs, file_obj=f)\nAfter: qpy.dump(programs=qcs, file_obj=f) (or positional). Source: 0.45 release note.", filters={"keywords": ["circuits"]})
add("PulseBackendConfiguration.control no longer accepts the channel argument (removed in 0.45.0; use qubits).",
    [N("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (upgrade, 0.45.0)")], "optional_param_removal", "call",
    [T("qiskit.providers.models.PulseBackendConfiguration", "control", True), T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control", True)],
    "Before: config.control(channel=ch)\nAfter: config.control(qubits=(0, 1)). Source: 0.45 release note.", filters={"keywords": ["channel"]})
add("qiskit.qobj.Qobj was removed in 0.45.0 (class defined in qiskit/qobj/__init__.py at 0.23.2, absent at 1.3.2).",
    [N("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (upgrade, 0.45.0)")], "class_removal", "reference", mods("qiskit.qobj.Qobj"),
    "Use qiskit.qobj.QasmQobj or qiskit.qobj.PulseQobj. Source: 0.45 release note.")
add("qiskit.util module alias was removed in 0.25.0 (qiskit/util.py gone at 1.3.2), and qiskit.__qiskit_version__ was removed in 1.0.0 (0.17-0.45 it was a mapping; no longer defined in qiskit/__init__.py).",
    [N("0.25/remove-util-3cd9eae2efc95176.yaml (upgrade, 0.25.0)"), N("1.0/__qiskit_version__11305-bcf134513641462b.yaml (upgrade_misc, 1.0.0)")], None, "reference",
    mods("qiskit.util", "qiskit.__qiskit_version__"),
    "Before: from qiskit.util import local_hardware_info / qiskit.__qiskit_version__\nAfter: from qiskit.utils import ... / qiskit.__version__ (other packages expose their own __version__). Source: release notes.")
add("Primitive classes: PrimitiveJob no longer inherits JobV1; it inherits the new BasePrimitiveJob (1.0.0, confirmed in primitive_job.py).",
    [N("1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml (upgrade_primitives, 1.0.0)")], "base_class_removal", "subclass",
    mods("qiskit.primitives.primitive_job.PrimitiveJob"),
    "Code relying on JobV1 behaviour of PrimitiveJob should use BasePrimitiveJob; isinstance(job, JobV1) is now False. Source: 1.0 release note.", flag=True,
    req="Only subclassing is located here; isinstance(job, JobV1) checks cannot be located by pattern.")
add("SuzukiTrotter now raises a ValueError for odd order (>1) instead of a deprecation warning (0.45.0; the raise is present in suzuki_trotter.py at 1.3.2).",
    [N("0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (upgrade, 0.45.0)")], None, "call",
    [T(m, "__init__", False) for m in ("qiskit.synthesis.SuzukiTrotter", "qiskit.synthesis.evolution.SuzukiTrotter", "qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter")],
    "Use an even order (Suzuki product formulae are symmetric). Source: 0.45 release note.", flag=True,
    req="Break depends on the runtime value of order (odd and > 1); not decidable from call syntax.")
add("transpile / BackendV1 transpiler stack: TranspilerError family and pass-manager exceptions. 0.45.0 added PassManagerError as the base of TranspilerError.",
    [N("0.45/add-passmanager-module-3ae30cff52cb83f1.yaml (upgrade, 0.45.0)")], None, "environment", [],
    "No client change required (TranspilerError is now a subclass of PassManagerError).", flag=True, req="Not a break on its own; recorded only.")

# ---- environment / output-change records ------------------------------------------
add("Runtime/dependency requirements changed across 0.24..1.3: Python 3.7 dropped (0.25.0), Python >= 3.9 (1.3.0); rustworkx >= 0.15.0 (1.2.0); symengine >= 0.11 is a hard requirement on all platforms (1.0.0) and psutil is no longer a dependency; tweedledum is no longer installed (needed for qiskit.circuit.classicalfunction); the qiskit-terra/qiskit-aer/qiskit-ibmq-provider bundle of the 0.42 'qiskit' metapackage is gone (qiskit 1.x is a single distribution named qiskit; Aer is qiskit-aer, fake backends are qiskit-ibm-runtime); plot_gate_map / plot_coupling_map / plot_error_map / plot_circuit_layout need graphviz (0.45.0); toqm and bip-mapper extras removed; building from source needs Rust >= 1.70.",
    [N("0.25/drop-python3.7-8689e1fa349a49df.yaml"), N("1.3/py3.9-min-now-c9781484a0eb288e.yaml"), N("1.2/update-rustworkx-min-version-4f07aacfebccae80.yaml (tag 1.2.4)"), N("1.0/platform-support-f7f693aaf5dec044.yaml"), N("1.0/symengine_1-c907ed541eeb9a02.yaml"), N("1.0/psutil-dependancy-removed-bf5366f516d92378.yaml"), N("0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"), N("0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml"), N("1.0/bump-msrv-f1449061b057cac5.yaml"), N("0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml")], None, "environment", [],
    "Update dependency declarations: qiskit>=1.3 (replacing qiskit==0.42 / qiskit-terra), Python >=3.9, add qiskit-aer / qiskit-ibm-runtime / qiskit-algorithms / tweedledum / graphviz as the client needs them. Source: release notes.")
add("Results of transpilation and random-seeded circuit generation change across releases: optimization levels 1-3 default pass lists (Sabre layout/routing at levels 0-1, VF2 limits, level-2 rework 1.1.0, peephole before routing 1.2.0, RemoveResetInZeroState disabled 0.45.0, Gate.control definitions 0.45.0), QuantumVolume seeds (1.1.0, 1.3.0), Sabre seed sensitivity (0.24.0), PauliEvolutionGate/EvolvedOperatorAnsatz/PauliFeatureMap now use SXGate to diagonalise Y (1.3.0), LieTrotter/SuzukiTrotter no longer wrap terms (1.2.0), QPY default format version 13 (1.3.0), OpenQASM 3 export uses fewer register aliases (0.25.0). Fixed-seed tests or exact-gate assertions can fail.",
    [N("0.24/sabre-sort-rng-056f26f205e38bab.yaml"), N("0.25/sabre-ctrl-flow-o1-431cd25a19adbcdc.yaml"), N("0.25/qasm3-alias-refactor-3389bfce3e29e4cf.yaml"), N("0.45/keep-initial-resets-a5f75cb16c8edb57.yaml"), N("0.45/deprecate-unroller-2081d35d6d83e7e9.yaml"), N("1.1/optimization-level2-2c8c1488173aed31.yaml"), N("1.1/qv-perf-be76290f472e4777.yaml"), N("1.2/peephole-before-routing-c3d184b740bb7a8b.yaml (tag 1.2.4)"), N("1.2/product-formula-improvements-1bc40650151cf107.yaml (tag 1.2.4)"), N("1.2/sabre_level0-1524f01965257f3f.yaml (tag 1.2.4)"), N("1.3/pauli-evo-plugins-612850146c3f7d49.yaml"), N("1.3/add-qpy-v13-3b22ae33045af6c1.yaml"), N("1.3/add-qv-function-a8990e248d5e7e1a.yaml")], None, "environment", [],
    "Where exact outputs matter, re-baseline expectations, or build with an older release and exchange circuits via qiskit.qpy (the release notes' own suggestion). Not locatable.", flag=True,
    req="Output-equivalence changes with no API name; the affected client code depends on how results are used.")

json.dump({"breaking_changes": BCS}, open(OUT, "w"), indent=1)
print(len(BCS), "BCs")
