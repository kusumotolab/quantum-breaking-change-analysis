import json, re, subprocess
LIB = "/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.46.0-1.0.0__r2/library"
WORK = "/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.46.0-1.0.0__r2/work"

def show(tag, path):
    return subprocess.run(["git", "-C", LIB, "show", f"{tag}:{path}"], capture_output=True, text=True).stdout

fake_old = sorted(set(re.findall(r"import (Fake\w+)", show("0.46.0", "qiskit/providers/fake_provider/backends/__init__.py"))))
fake_extra = ["FakeProvider", "FakeProviderFactory", "FakeProviderForBackendV2", "FakeQasmSimulator", "FakeJob",
              "FakeQobj", "FakeBackendV2", "FakeBackend5QV2", "FakeMumbaiFractionalCX",
              "FakeBackendV2LegacyQubitProps", "FakeBackendSimple"]
fake_all = sorted(set(fake_old + fake_extra))
FP = "qiskit.providers.fake_provider"

bcs = []
def bc(desc, refs, otype, targets=None, adapt="", bc_type=None, filters=None, req=False, reqinfo="", module_name=None):
    co = {"type": otype}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    if module_name:
        co["moduleName"] = module_name
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": refs, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfoFlag": req, "RequireInfo": reqinfo})

def T(*fqns):
    return [{"fqn": f, "member": None} for f in fqns]
def M(fqns, members, unc=False):
    out = []
    for f in fqns:
        for m in members:
            d = {"fqn": f, "member": m, "uncertain": bool(unc)}
            out.append(d)
    return out

RN = "releasenotes/notes/1.0/"
QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]

# 0 algorithms
bc("Qiskit 1.0.0 removes the qiskit.algorithms package (deprecated since 0.44/0.45). qiskit/algorithms/__init__.py exists at 0.46.0 and is absent at 1.0.0.",
   [RN + "remove-qiskit-algorithms-a43541fe24b72208.yaml", "PR #11086", "commit 7ef954744"], "reference", T("qiskit.algorithms"),
   "Before: from qiskit.algorithms import VQE  ->  After: pip install qiskit-algorithms; from qiskit_algorithms import VQE (the primitive-based algorithms live in the standalone qiskit_algorithms package; per the release note, import paths are qiskit_algorithms.<same submodule>).")
# 1 opflow
bc("Qiskit 1.0.0 removes the qiskit.opflow package (deprecated since Terra 0.24 / 0.44). qiskit/opflow/__init__.py is absent at 1.0.0.",
   [RN + "remove-opflow-qi-utils-3debd943c65b17da.yaml", "PR #11111", "commit 20839da71"], "reference", T("qiskit.opflow"),
   "No drop-in replacement; the release note points to the Opflow Migration Guide (https://qisk.it/opflow_migration), which maps opflow operators to qiskit.quantum_info (SparsePauliOp, Operator, Statevector) and primitives (Estimator/Sampler).",
   req=True, reqinfo="The migration depends on how opflow was used (operators, expectations, gradients, evolutions); only the external Opflow Migration Guide URL is given by the release note and was not fetched. No single Before -> After is stated upstream.")
# 2 QuantumInstance & utils
utils_old = ["quantum_instance", "backend_utils", "mitigation", "measurement_error_mitigation", "run_circuits",
             "arithmetic", "circuit_utils", "entangler_map", "name_unnamed_args", "validation", "algorithm_globals"]
bc("Qiskit 1.0.0 removes legacy execution/algorithm utilities from qiskit.utils: QuantumInstance and the modules backend_utils, mitigation, measurement_error_mitigation, run_circuits, arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, and algorithm_globals; their names re-exported from qiskit.utils (QuantumInstance, summarize_circuits, get_entangler_map, validate_entangler_map, has_ibmq, has_aer, name_args, algorithm_globals) are gone from qiskit/utils/__init__.py. All module files exist at 0.46.0 and are absent at 1.0.0.",
   [RN + "remove-opflow-qi-utils-3debd943c65b17da.yaml", RN + "remove-algorithm-utils-707648b69af439dc.yaml", "PRs #11111, #11252, #11324"],
   "reference",
   T(*(["qiskit.utils." + m for m in utils_old] + ["qiskit.utils.QuantumInstance", "qiskit.utils.summarize_circuits",
     "qiskit.utils.get_entangler_map", "qiskit.utils.validate_entangler_map", "qiskit.utils.has_ibmq", "qiskit.utils.has_aer",
     "qiskit.utils.name_args", "qiskit.utils.algorithm_globals"])),
   "QuantumInstance -> use primitives (Sampler/Estimator; see https://qisk.it/qi_migration). algorithm_globals and qiskit.utils.validation helpers moved to the qiskit_algorithms package: from qiskit_algorithms.utils import algorithm_globals.",
   req=True, reqinfo="QuantumInstance migration is delegated to the external QuantumInstance Migration Guide (not fetched); no concrete Before -> After for it. Only algorithm_globals/validation have a stated destination (qiskit_algorithms.utils).")
# 3 extensions module
ext_cls = ["SingleQubitUnitary", "Snapshot", "ExtensionError", "DiagonalGate", "HamiltonianGate", "Initialize", "Isometry",
           "UCGate", "UCPauliRotGate", "UCRXGate", "UCRYGate", "UCRZGate", "UnitaryGate", "MCGupDiag"]
bc("Qiskit 1.0.0 removes the qiskit.extensions module (qiskit/extensions/__init__.py exists at 0.46.0, absent at 1.0.0). Most gates are available in qiskit.circuit.library; SingleQubitUnitary, Snapshot and ExtensionError are removed outright.",
   [RN + "remove-extensions-ce520ba419c93c58.yaml", "PR #11488", "commit 27761bdde"], "reference",
   T("qiskit.extensions") + T(*["qiskit.extensions." + c for c in ext_cls]),
   "Before: from qiskit.extensions import UnitaryGate  ->  After: from qiskit.circuit.library import UnitaryGate (same for DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, MCGupDiag via qiskit.circuit.library.generalized_gates.mcg_up_diag). SingleQubitUnitary -> UnitaryGate. Snapshot has no replacement (use Aer save instructions). ExtensionError: no replacement.")
# 4 QC extension methods
bc("Qiskit 1.0.0 removes the QuantumCircuit methods that were attached by qiskit.extensions: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. They are not defined in quantumcircuit.py or elsewhere at 1.0.0.",
   [RN + "remove-extensions-ce520ba419c93c58.yaml", "PR #11488"], "reference",
   M(QC, ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"], True),
   "Append the instruction instead, e.g. Before: qc.diagonal(diag, qubits) -> After: from qiskit.circuit.library import DiagonalGate; qc.append(DiagonalGate(diag), qubits). Likewise qc.isometry(...) -> qc.append(Isometry(...), ...), qc.hamiltonian(...) -> qc.append(HamiltonianGate(...), ...), qc.uc(...) -> qc.append(UCGate(...), ...), qc.ucrx/ucry/ucrz -> UCRXGate/UCRYGate/UCRZGate, qc.squ(U, q) -> qc.append(UnitaryGate(U), [q]). The exact constructor argument mapping of each gate was not re-derived; check the gate signatures.",
   bc_type="method_removal")
# 5 duplicated QC methods
bc("Qiskit 1.0.0 removes the deprecated, duplicated QuantumCircuit methods cnot, toffoli, fredkin, mct and i (def lines present at 0.46.0 in quantumcircuit.py, absent at 1.0.0).",
   [RN + "remove-extensions-ce520ba419c93c58.yaml", "PR #11488"], "reference",
   M(QC, ["cnot", "toffoli", "fredkin", "mct", "i"], True),
   "Before: qc.cnot(0,1) -> After: qc.cx(0,1); qc.toffoli(0,1,2) -> qc.ccx(0,1,2); qc.fredkin(0,1,2) -> qc.cswap(0,1,2); qc.mct(controls, target) -> qc.mcx(controls, target); qc.i(0) -> qc.id(0).",
   bc_type="method_removal")
# 6 bind_parameters
bc("Qiskit 1.0.0 removes QuantumCircuit.bind_parameters (deprecated in 0.45).",
   [RN + "remove-bind-parameters-13da38072c28a881.yaml", "PR #11434"], "reference", M(QC, ["bind_parameters"], True),
   "Before: qc.bind_parameters(values) -> After: qc.assign_parameters(values) (drop-in per release note; note assign_parameters defaults to inplace=False like bind_parameters).",
   bc_type="method_removal")
# 7 QuantumCircuit.qasm and other qasm()
bc("Qiskit 1.0.0 removes the legacy OpenQASM 2 exporter methods qasm(): QuantumCircuit.qasm, Instruction.qasm, QuantumRegister.qasm and ClassicalRegister.qasm (and the overrides in BlueprintCircuit, gates, control-flow builder). No def qasm( remains under qiskit/ at 1.0.0.",
   [RN + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", RN + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml", RN + "rollup-removals-ce8326ea90c0ad99.yaml", "PRs #11308, #11538"], "reference",
   M(QC + ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister",
           "qiskit.QuantumRegister", "qiskit.ClassicalRegister"], ["qasm"], True),
   "Before: s = qc.qasm() -> After: from qiskit import qasm2; s = qasm2.dumps(qc) (or qasm2.dump(qc, 'file.qasm')). Register.qasm() and Instruction.qasm() have no replacement; export the whole QuantumCircuit with qasm2.dump(s). qc.qasm(formatted=True) pygments output: use the standalone openqasm-pygments package.",
   bc_type="method_removal")
# 8 qiskit.qasm + ast_to_dag
bc("Qiskit 1.0.0 removes the legacy OpenQASM 2 parser package qiskit.qasm (no Python modules left under qiskit/qasm, only the libs data directory) and qiskit.converters.ast_to_dag (module and function re-exported from qiskit.converters).",
   [RN + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "PR #11308"], "reference",
   T("qiskit.qasm", "qiskit.converters.ast_to_dag", "qiskit.converters.ast_to_dag.ast_to_dag"),
   "Before: from qiskit.qasm import Qasm; ast = Qasm(data=s).parse(); dag = ast_to_dag(ast) -> After: qc = QuantumCircuit.from_qasm_str(s) (or from_qasm_file(path)); dag = circuit_to_dag(qc). Or use qiskit.qasm2.loads/load.")
# 9 qasm_widget handled by tools; BasicAer
bc("Qiskit 1.0.0 removes the qiskit.providers.basicaer package and the qiskit.BasicAer global (qiskit/providers/basicaer absent at 1.0.0; qiskit/__init__.py no longer defines BasicAer). Replaced by qiskit.providers.basic_provider (exists at 1.0.0) and by quantum_info classes.",
   [RN + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"], "reference",
   T("qiskit.providers.basicaer", "qiskit.BasicAer"),
   "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator') -> After: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator') (or BasicSimulator()). BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator, UnitarySimulatorPy->qiskit.quantum_info.Operator(qc).data, StatevectorSimulatorPy->qiskit.quantum_info.Statevector(qc). Note BasicProvider has no global instance and a different set of backend names.")
# 10 Aer / providers.aer / IBMQ
bc("Qiskit 1.0.0 removes qiskit.Aer (lazy wrapper in qiskit/__init__.py) and the qiskit.providers.aer namespace redirect (qiskit/namespace.py removed), and qiskit.IBMQ.",
   [RN + "remove-aer-hooks-1144714bbbdd0fe8.yaml", RN + "remove-ibmq-4bb57a04991da9af.yaml", "PRs #11442, #11513"], "reference",
   T("qiskit.Aer", "qiskit.providers.aer", "qiskit.IBMQ", "qiskit.providers.ibmq", "qiskit.namespace"),
   "Before: from qiskit import Aer / from qiskit.providers.aer import AerSimulator -> After: from qiskit_aer import Aer / from qiskit_aer import AerSimulator (pip install qiskit-aer). qiskit.IBMQ -> migrate to qiskit-ibm-provider / qiskit-ibm-runtime (see the linked qiskit-ibm-provider migration guide); no one-line replacement.",
   bc_type="alias_removal")
# 11 execute
bc("Qiskit 1.0.0 removes qiskit.execute (qiskit/execute_function.py absent; qiskit/__init__.py no longer imports it).",
   [RN + "remove-execute-699e9aca1662c174.yaml", "PR #11565"], "reference",
   T("qiskit.execute", "qiskit.execute_function"),
   "Before: from qiskit import execute; job = execute(circuit, backend) -> After: from qiskit import transpile; job = backend.run(transpile(circuit, backend)). Alternatively BackendSampler(backend).run(circuit) from qiskit.primitives.",
   bc_type="method_removal")
# 12 __qiskit_version__
bc("Qiskit 1.0.0 removes qiskit.__qiskit_version__ (QiskitVersion class removed from qiskit/__init__.py and version.py).",
   [RN + "__qiskit_version__11305-bcf134513641462b.yaml", "PR #11305"], "reference",
   T("qiskit.__qiskit_version__", "qiskit.version.QiskitVersion"),
   "Before: qiskit.__qiskit_version__ -> After: qiskit.__version__ (other packages expose their own __version__).",
   bc_type="alias_removal")
# 13 tools
bc("Qiskit 1.0.0 removes the whole qiskit.tools package: tools.jupyter, tools.monitor, tools.events (progressbar), tools.visualization and tools.parallel (parallel_map). qiskit/tools/__init__.py is absent at 1.0.0.",
   [RN + "remove-tools-2d13fc5ec1f45336.yaml", RN + "remove-ibmq-4bb57a04991da9af.yaml", RN + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "PR #11515"], "reference",
   T("qiskit.tools", "qiskit.tools.parallel_map", "qiskit.tools.parallel", "qiskit.tools.visualization", "qiskit.tools.jupyter", "qiskit.tools.monitor", "qiskit.tools.events"),
   "Before: from qiskit.tools import parallel_map -> After: from qiskit.utils import parallel_map. Before: from qiskit.tools.visualization import plot_histogram -> After: from qiskit.visualization import plot_histogram. tools.events/progressbar: use e.g. tqdm. tools.jupyter / tools.monitor (job_monitor): functionality exists only in qiskit_ibm_provider.jupyter; no direct replacement in qiskit.",
   bc_type="class_removal")
# 14 qiskit.test
bc("Qiskit 1.0.0 removes qiskit.test (including qiskit.test.mock, QiskitTestCase, decorators); not a public module any more (qiskit/test absent at 1.0.0).",
   [RN + "remove-qiskit-test-8f3f43ed2a185f2f.yaml", RN + "remove-ibmq-4bb57a04991da9af.yaml", "PRs #10998, #11445"], "reference",
   T("qiskit.test"),
   "No replacement provided; copy needed test helpers into your own test harness. qiskit.test.mock imports -> qiskit.providers.fake_provider (itself reduced, see the fake_provider BC).")
# 15 transpiler.synthesis
bc("Qiskit 1.0.0 removes qiskit.transpiler.synthesis (aqc, graysynth, cnot_synth); deprecated since 0.46.",
   [RN + "remove-transpiler-synthesis-3efbd076905ed141.yaml", "PR #11570"], "reference",
   T("qiskit.transpiler.synthesis", "qiskit.transpiler.synthesis.graysynth", "qiskit.transpiler.synthesis.cnot_synth", "qiskit.transpiler.synthesis.aqc"),
   "Before: from qiskit.transpiler.synthesis.aqc import AQC -> After: from qiskit.synthesis.unitary.aqc import AQC (AQCSynthesisPlugin is now qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin). graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh (the release note states the move; argument lists were not compared).")
# 16 quantum_info synthesis
bc("Qiskit 1.0.0 removes qiskit.quantum_info.synthesis and the names re-exported from qiskit.quantum_info (OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose were served via a deprecating module __getattr__ at 0.46.0; that table is gone at 1.0.0), plus decompose_clifford, decompose_cnotdihedral and cnot_rxx_decompose.",
   [RN + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml", RN + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", "PR #11592"], "reference",
   T("qiskit.quantum_info.synthesis") + T(*["qiskit.quantum_info." + n for n in ["OneQubitEulerDecomposer", "TwoQubitBasisDecomposer", "XXDecomposer", "two_qubit_cnot_decompose", "decompose_clifford", "decompose_cnotdihedral", "cnot_rxx_decompose"]]),
   "Before: from qiskit.quantum_info import OneQubitEulerDecomposer -> After: from qiskit.synthesis import OneQubitEulerDecomposer (same for TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full. cnot_rxx_decompose: no replacement named upstream.",
   bc_type="alias_removal")
# 17 qpy_serialization
bc("Qiskit 1.0.0 removes the module qiskit.circuit.qpy_serialization (deprecated since 0.40).",
   [RN + "rollup-removals-ce8326ea90c0ad99.yaml"], "reference", T("qiskit.circuit.qpy_serialization"),
   "Before: from qiskit.circuit.qpy_serialization import dump, load -> After: from qiskit.qpy import dump, load.")
# 18 visualization removed modules/names
bc("Qiskit 1.0.0 removes qiskit.visualization.qcstyle, qiskit.visualization.pulse (SchedStyle, PulseStyle, interpolation step_wise/linear/cubic_spline, matplotlib drawers), the re-exports step_wise, linear, cubic_spline, PulseStyle and SchedStyle from qiskit.visualization, and the functions num_to_latex_ket / numbers_to_latex_terms in qiskit.visualization.state_visualization.",
   [RN + "iqp-default-1.0-d9335e866ac8fdbc.yaml", RN + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", RN + "fix_11143-d32a262538873a9d.yaml", "commits fefa722ae (#10989), 8c7af8d6c (#11213), 98e1cc6af (#11159)"], "reference",
   T("qiskit.visualization.qcstyle", "qiskit.visualization.pulse", "qiskit.visualization.step_wise", "qiskit.visualization.linear",
     "qiskit.visualization.cubic_spline", "qiskit.visualization.PulseStyle", "qiskit.visualization.SchedStyle",
     "qiskit.visualization.state_visualization.num_to_latex_ket", "qiskit.visualization.state_visualization.numbers_to_latex_terms"),
   "qiskit.visualization.qcstyle -> qiskit.visualization.circuit.qcstyle. Pulse visualization: use qiskit.visualization.pulse_drawer. num_to_latex_ket/numbers_to_latex_terms: no qiskit replacement; see SymPy nsimplify and latex.",
   bc_type="alias_removal")
# 19 mpl default style
bc("Qiskit 1.0.0 changes the default Matplotlib circuit drawer style from 'default' (clifford-like) to 'iqp': qcstyle.py loads iqp.json at 1.0.0 whereas 0.46.0 used the 'default' style. Drawings requested with output='mpl' without an explicit style look different.",
   [RN + "iqp-default-1.0-d9335e866ac8fdbc.yaml"], "call",
   [{"fqn": "qiskit.visualization.circuit_drawer", "member": None}, {"fqn": "qiskit.visualization.circuit_visualization.circuit_drawer", "member": None}] +
   [{"fqn": f, "member": "draw", "uncertain": True} for f in QC],
   "To keep the old look: Before: qc.draw('mpl') -> After: qc.draw('mpl', style='clifford') (the 0.46 'default' style is renamed 'clifford' per qcstyle.py replacements).",
   filters={"omits": [{"name": "style", "position": 3}]}, bc_type="default_value_change")
# 20 pulse
bc("Qiskit 1.0.0 removes qiskit.pulse.instructions.Call (also exported as qiskit.pulse.Call) and the module qiskit/pulse/instructions/call.py.",
   [RN + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", "PR #11537"], "reference",
   T("qiskit.pulse.Call", "qiskit.pulse.instructions.Call", "qiskit.pulse.instructions.call"),
   "No alternative pulse instruction is provided upstream; build the schedule inline (e.g. Schedule.insert / ScheduleBlock.append the sub-schedule) -- inferred only, not stated upstream.",
   bc_type="class_removal", req=True, reqinfo="Upstream states 'No alternative pulse instruction is provided'; the client-side fix depends on the usage.")
disc = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]
bc("Qiskit 1.0.0 removes the discrete pulse library qiskit.pulse.library.discrete and its functions re-exported from qiskit.pulse.library (constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag), and the ParametricPulse base class (qiskit.pulse.ParametricPulse, qiskit.pulse.library.ParametricPulse, module parametric_pulses).",
   [RN + "remove-discrete-pulse-library-d7aa098a528161df.yaml", RN + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", "PRs #11277, #11024"], "reference",
   T("qiskit.pulse.library.discrete", "qiskit.pulse.library.parametric_pulses", "qiskit.pulse.library.ParametricPulse", "qiskit.pulse.ParametricPulse",
     *["qiskit.pulse.library." + n for n in disc]),
   "Discrete functions -> the SymbolicPulse counterparts, e.g. Before: from qiskit.pulse.library import gaussian; gaussian(duration, amp, sigma) -> After: from qiskit.pulse.library import Gaussian; Gaussian(duration, amp, sigma) (class names Constant, Gaussian, GaussianSquare, Drag, ...; consult the 0.46 notes for the full mapping). ParametricPulse -> SymbolicPulse. Not every discrete function (e.g. sech, sawtooth) has a same-named class; check qiskit.pulse.library.",
   bc_type="class_removal", req=True, reqinfo="Release note defers the per-function mapping to the 0.46 release notes; only a few counterparts (Constant, Gaussian, GaussianSquare, Drag) were seen in the source. Mapping for the others not confirmed.")
bld = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]
bc("Qiskit 1.0.0 removes the legacy pulse builder commands call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings (from qiskit.pulse.builder and qiskit.pulse) and the default_transpiler_settings / default_circuit_scheduler_settings arguments of pulse.build; call() no longer injects circuits/gates.",
   [RN + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "PR #11191"], "reference",
   T(*(["qiskit.pulse.builder." + n for n in bld] + ["qiskit.pulse." + n for n in bld])),
   "Build schedules explicitly, e.g. Before: with pulse.build(backend) as s: pulse.cx(0, 1) -> After: sched = backend.defaults().instruction_schedule_map.get('cx', (0, 1)) (BackendV1) or backend.target['cx'][(0,1)].calibration (BackendV2); then pulse.call(sched) inside the builder.",
   bc_type="method_removal")
bc("Qiskit 1.0.0 removes the default_transpiler_settings and default_circuit_scheduler_settings arguments of qiskit.pulse.builder.build (def build at 0.46.0 has them; the 1.0.0 signature does not), and pulse.call no longer accepts QuantumCircuit/Gate to inject into the context.",
   [RN + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "PR #11191"], "call",
   T("qiskit.pulse.build", "qiskit.pulse.builder.build"),
   "Before: pulse.build(backend, default_transpiler_settings={...}) -> After: drop the argument and pass an already-scheduled Schedule to pulse.call(...). Whether a given pulse.build call passes the removed keywords must be checked at repair time (no argFilter is written because the keywords could also be passed positionally).",
   bc_type="optional_param_removal")
bc("Qiskit 1.0.0 removes ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters.",
   [RN + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "PR #11692", "issue #11654"], "reference",
   M(["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"], ["scoped_parameters", "search_parameters"], True),
   "Before: block.scoped_parameters() -> After: block.parameters, plus iterating block.references and comparing each subreference's .parameters to tell which subroutine a parameter belongs to.",
   bc_type="method_removal")
conv_i = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]
conv_q = ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]
CV = "qiskit.qobj.converters.pulse_instruction."
bc("Qiskit 1.0.0 removes the public convert_* / bind_pulse methods of InstructionToQobjConverter and QobjToInstructionConverter (replaced by protected _convert_* methods called through __call__).",
   [RN + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "PR #11410"], "reference",
   M([CV + "InstructionToQobjConverter", "qiskit.qobj.converters.InstructionToQobjConverter"], conv_i, True) +
   M([CV + "QobjToInstructionConverter", "qiskit.qobj.converters.QobjToInstructionConverter"], conv_q, True),
   "Before: converter.convert_play(shift, instr) -> After: call the converter instance itself: converter(shift, instr) (InstructionToQobjConverter.__call__) / converter(qobj_inst) (QobjToInstructionConverter.__call__).",
   bc_type="method_removal")
bc("Qiskit 1.0.0 removes the Target.aquire_alignment property (misspelling) and the aquire_alignment constructor keyword of Target (0.46.0 target.py had deprecate_arg aquire_alignment -> acquire_alignment; absent at 1.0.0).",
   [RN + "deprecate_aquire_alignment-28f64480ed838328.yaml", "PR #11553"], "reference",
   M(["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"], ["aquire_alignment"], False),
   "Before: target.aquire_alignment -> After: target.acquire_alignment. Constructor keyword Target(aquire_alignment=..) -> Target(acquire_alignment=..).",
   bc_type="field_removal")
bc("Qiskit 1.0.0 rejects the removed aquire_alignment keyword in the Target constructor (deprecated alias of acquire_alignment at 0.46.0).",
   [RN + "deprecate_aquire_alignment-28f64480ed838328.yaml", "qiskit/transpiler/target.py at 0.46.0 lines 246-247 vs 1.0.0"], "call",
   M(["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"], ["__init__"], False),
   "Before: Target(aquire_alignment=n) -> After: Target(acquire_alignment=n).",
   filters={"keywords": ["aquire_alignment"]}, bc_type="optional_param_removal")
# SymbolicPulse validation
bc("Qiskit 1.0.0 moves SymbolicPulse.validate_parameters into SymbolicPulse.__init__ (symbolic_pulses.py at 1.0.0 calls it unless the class attribute disable_validation is True). Custom SymbolicPulse subclasses that previously never called validate_parameters are now validated at construction and may raise PulseError.",
   [RN + "symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml", "qiskit/pulse/library/symbolic_pulses.py lines 399, 451-452 at 1.0.0"], "subclass",
   T("qiskit.pulse.library.SymbolicPulse", "qiskit.pulse.SymbolicPulse", "qiskit.pulse.library.symbolic_pulses.SymbolicPulse"),
   "If a custom pulse's parameters are intentionally invalid at construction: set the class attribute disable_validation = True on the subclass (source line 399 declares disable_validation = False; the release note's text says 'False' but the docstring and code at 1.0.0 use True to disable).",
   bc_type=None)
# 21 Circuits fields
bc("Qiskit 1.0.0 removes Bit.register and Bit.index (qiskit/circuit/bit.py no longer defines them) and Register.name_format.",
   [RN + "fixes_10744-83e5f33f5db74a22.yaml", RN + "rollup-removals-ce8326ea90c0ad99.yaml", "PR #10996"], "reference",
   M(["qiskit.circuit.Bit", "qiskit.circuit.bit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit", "qiskit.circuit.quantumregister.Qubit",
      "qiskit.circuit.classicalregister.Clbit"], ["register", "index"], False) +
   M(["qiskit.circuit.Register", "qiskit.circuit.register.Register", "qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister"], ["name_format"], False),
   "Before: qubit.index / qubit.register -> After: qc.find_bit(qubit).index and qc.find_bit(qubit).registers (list of (register, index) tuples) -- find_bit is a QuantumCircuit method. Register.name_format: no longer needed; the old pattern was [a-z][a-zA-Z0-9_]*.",
   bc_type="field_removal")
bc("Qiskit 1.0.0 removes IntegerComparator.num_ancilla_qubits.",
   [RN + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "commit 7f6d43794 (PR #11306)"], "reference",
   M(["qiskit.circuit.library.IntegerComparator", "qiskit.circuit.library.arithmetic.IntegerComparator", "qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator"], ["num_ancilla_qubits"], False),
   "Before: comp.num_ancilla_qubits -> After: comp.num_ancilla.", bc_type="field_removal")
bc("Qiskit 1.0.0 removes the QuantumCircuit data attributes header and extension_lib (internal details of the removed qasm exporter), and no longer allows QuantumCircuit.metadata to be set to None.",
   [RN + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", RN + "rollup-removals-ce8326ea90c0ad99.yaml"], "reference",
   M(QC, ["header", "extension_lib"], False),
   "header/extension_lib: no replacement (unused). circuit.metadata = None -> circuit.metadata = {}.",
   bc_type="field_removal")
bc("Qiskit 1.0.0: setting QuantumCircuit.metadata to None now raises TypeError (0.46.0 setter emitted a deprecation warning for None; 1.0.0 setter raises 'Only a dictionary is accepted'); the type is dict.",
   [RN + "rollup-removals-ce8326ea90c0ad99.yaml"], "write",
   M(QC, ["metadata"], True), "Before: qc.metadata = None -> After: qc.metadata = {}.", bc_type=None)
bc("Qiskit 1.0.0 stops exporting Int1, Int2, classical_function and BooleanExpression from qiskit.circuit (the module-level __getattr__ shim in qiskit/circuit/__init__.py is gone).",
   [RN + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml", "PR #11486"], "reference",
   T("qiskit.circuit.Int1", "qiskit.circuit.Int2", "qiskit.circuit.classical_function", "qiskit.circuit.BooleanExpression"),
   "Before: from qiskit.circuit import classical_function, Int1 -> After: from qiskit.circuit.classicalfunction import classical_function; from qiskit.circuit.classicalfunction.types import Int1, Int2 (requires the tweedledum package; BooleanExpression: from qiskit.circuit.classicalfunction import BooleanExpression).",
   bc_type="alias_removal")
bc("Qiskit 1.0.0 makes Measure and Reset immutable singleton instructions (class Measure(SingletonInstruction) at 1.0.0, Instruction at 0.46.0): setting label, duration, unit or condition on them directly now raises.",
   [RN + "singletonize-instructions-78723f68cd0ac03f.yaml", "qiskit/circuit/measure.py"], "write",
   M(["qiskit.circuit.Measure", "qiskit.circuit.Reset"], ["label", "duration", "unit", "condition"], False),
   "Before: m = Measure(); m.label = 'x' -> After: m = Measure(label='x') or m = Measure().to_mutable(); m.label = 'x'. For condition use Instruction.c_if.",
   bc_type=None, req=True, reqinfo="Writes on instructions taken out of a circuit (qc.data[i].operation) are not traceable to Measure/Reset; the pattern only fires where the class was constructed or annotated in the same file.")
# DAG None
bc("Qiskit 1.0.0 no longer accepts None for qargs/cargs in DAGCircuit.apply_operation_back and apply_operation_front (0.46.0 dagcircuit.py had 'if qargs is None' deprecation branches, removed at 1.0.0).",
   [RN + "remove-dag-none-be220777dc246803.yaml"], "call",
   M(["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"], ["apply_operation_back", "apply_operation_front"], False),
   "Before: dag.apply_operation_back(op, None, None) -> After: dag.apply_operation_back(op, (), ()) (pass the empty tuple).",
   bc_type=None)
# PassManager
bc("Qiskit 1.0.0 removes the flow-controller keyword sugar from PassManager.append and PassManager.replace (max_iteration and **flow_controller_conditions such as condition/do_while) in qiskit/transpiler/passmanager.py (and StagedPassManager overrides).",
   [RN + "upgrade-pass-manager-98aa64edde67b5bb.yaml"], "call",
   M(["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager", "qiskit.transpiler.StagedPassManager", "qiskit.transpiler.passmanager.StagedPassManager"], ["append", "replace"], False),
   "Before: pm.append(my_pass, condition=cond, do_while=dw) -> After: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)). max_iteration argument has no direct replacement (it was removed).",
   bc_type="var_keyword_removal")
bc("Qiskit 1.0.0 removes PassManager.passes and StagedPassManager.passes, and the append methods of ConditionalController, DoWhileController and FlowControllerLinear.",
   [RN + "upgrade-pass-manager-98aa64edde67b5bb.yaml"], "reference",
   M(["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager", "qiskit.transpiler.StagedPassManager"], ["passes"], True) +
   M(["qiskit.passmanager.ConditionalController", "qiskit.passmanager.DoWhileController", "qiskit.passmanager.FlowControllerLinear",
      "qiskit.passmanager.flow_controllers.ConditionalController", "qiskit.passmanager.flow_controllers.DoWhileController", "qiskit.passmanager.flow_controllers.FlowControllerLinear"], ["append"], False),
   "Before: pm.passes() -> After: pm.to_flow_controller().tasks (a tuple of tasks). controller.append(task) -> pass all tasks to the controller constructor.",
   bc_type="method_removal")
bc("Qiskit 1.0.0 removes legacy classes qiskit.passmanager.FlowController (flow_controllers.FlowController), qiskit.transpiler.fencedobjs (FencedObject, FencedPropertySet, FencedDAGCircuit), qiskit.transpiler.runningpassmanager (RunningPassManager) and the module qiskit.transpiler.propertyset (the file is absent at 1.0.0).",
   [RN + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "PR #11448"], "reference",
   T("qiskit.passmanager.FlowController", "qiskit.passmanager.flow_controllers.FlowController", "qiskit.transpiler.fencedobjs", "qiskit.transpiler.runningpassmanager", "qiskit.transpiler.propertyset"),
   "FlowController: use the concrete controllers (FlowControllerLinear, ConditionalController, DoWhileController). RunningPassManager and Fenced* objects: no replacement named upstream. qiskit.transpiler.propertyset: not named in the notes -- import PropertySet from qiskit.transpiler (check) .",
   bc_type="class_removal", req=True, reqinfo="The removal of qiskit.transpiler.propertyset is confirmed from the tree diff only; no release note names its replacement. Verify the PropertySet import location at 1.0.0 before editing.")
bc("Qiskit 1.0.0 removes qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit.",
   [RN + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml", "PR #11540"], "reference",
   T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
   "Before: get_vf2_call_limit(optimization_level, layout_method, initial_layout) -> After: get_vf2_limits(optimization_level, layout_method, initial_layout) (returns a VF2Limits namedtuple of (call_limit, max_trials), not a bare call limit).",
   bc_type="method_removal")
bc("Qiskit 1.0.0 removes the transpiler passes Unroller, NoiseAdaptiveLayout, CrosstalkAdaptiveSchedule and LinearFunctionsSynthesis, and the layout_method plugin name 'noise_adaptive'.",
   [RN + "remove-deprecated-unroller-4693330708c681e0.yaml", RN + "remove-old-noise-passes-7e157023a04f5f16.yaml", RN + "rollup-removals-ce8326ea90c0ad99.yaml", "PRs #11581, #11400"], "reference",
   T("qiskit.transpiler.passes.Unroller", "qiskit.transpiler.passes.basis.Unroller", "qiskit.transpiler.passes.basis.unroller",
     "qiskit.transpiler.passes.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.noise_adaptive_layout",
     "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule",
     "qiskit.transpiler.passes.LinearFunctionsSynthesis", "qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"),
   "Unroller(basis_gates) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) with std_eqlib = StandardEquivalenceLibrary (note these take an EquivalenceLibrary). NoiseAdaptiveLayout -> VF2Layout / VF2PostLayout (layout_method='noise_adaptive' string also removed). CrosstalkAdaptiveSchedule: removed without replacement (use the 0.46.x version). LinearFunctionsSynthesis -> HighLevelSynthesis.",
   bc_type="class_removal")
bc("Qiskit 1.0.0 removes the import paths qiskit.transpiler.passes.scheduling.calibration_creators and qiskit.transpiler.passes.scheduling.rzx_templates and the 'target' keyword alias of calling TwoQubitBasisDecomposer.",
   [RN + "rollup-removals-ce8326ea90c0ad99.yaml"], "reference",
   T("qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates",
     "qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilder", "qiskit.transpiler.passes.scheduling.calibration_creators.RZXCalibrationBuilderNoEcho",
     "qiskit.transpiler.passes.scheduling.rzx_templates.rzx_templates"),
   "Before: from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder -> After: from qiskit.transpiler.passes import RZXCalibrationBuilder (same for RZXCalibrationBuilderNoEcho and rzx_templates).",
   bc_type="alias_removal")
bc("Qiskit 1.0.0 removes the 'target' keyword alias when calling a TwoQubitBasisDecomposer instance (decomposer(target=U)); the first argument is now only unitary (__call__ signature in two_qubit_decompose.py). At 0.46.0 __call__ carried @deprecate_arg('target', new_alias='unitary', since 0.23.0, removal 'in the Qiskit 1.0 release'); the decorator is gone at 1.0.0.",
   [RN + "rollup-removals-ce8326ea90c0ad99.yaml"], "call",
   M(["qiskit.synthesis.TwoQubitBasisDecomposer", "qiskit.synthesis.two_qubit.TwoQubitBasisDecomposer", "qiskit.synthesis.two_qubit.two_qubit_decompose.TwoQubitBasisDecomposer"], ["__call__"], False),
   "Before: decomp(target=unitary) -> After: decomp(unitary) or decomp(unitary=unitary).",
   filters={"keywords": ["target"]}, bc_type="optional_param_removal")
bc("Qiskit 1.0.0 changes the default of the add_delay and filter_faulty arguments of qiskit.providers.backend_compat.convert_to_target from False to True (backend_compat.py at 0.46.0 vs 1.0.0). Calls that rely on the defaults now get delay instructions added and faulty instructions removed.",
   [RN + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"], "call",
   T("qiskit.providers.backend_compat.convert_to_target", "qiskit.providers.convert_to_target"),
   "To keep the old result: Before: convert_to_target(conf, props, defs) -> After: convert_to_target(conf, props, defs, add_delay=False, filter_faulty=False). No argFilter is written: a call is affected if it omits either parameter, and the filter syntax cannot express OR.",
   bc_type="default_value_change")
bc("Qiskit 1.0.0 changes the default of approximation_degree in generate_preset_pass_manager from None to 1.0, disabling the implicit approximation (preset_passmanagers/__init__.py).",
   [RN + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml", "issue/PR #8595"], "call",
   T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
   "To keep the old behaviour pass approximation_degree=None explicitly (signature at 0.46.0: approximation_degree=None; at 1.0.0: =1.0). The note states the old default caused 'undue approximations'; whether passing None reproduces it exactly was not tested.",
   filters={"omits": [{"name": "approximation_degree", "position": None}]}, bc_type="default_value_change")
# Primitives
bc("Qiskit 1.0.0 no longer accepts a PauliList as observable in Estimator.run (BaseEstimator input handling).",
   [RN + "dep-estimator-paulilist-ef2bb2865b66f012.yaml", "PR #11521"], "call",
   M(["qiskit.primitives.Estimator", "qiskit.primitives.BackendEstimator", "qiskit.primitives.BaseEstimator"], ["run"], False),
   "Before: estimator.run(circuits, pauli_list) -> After: estimator.run(circuits, SparsePauliOp(pauli_list)).",
   bc_type=None, req=True, reqinfo="Break depends on the type of the observable argument, which the locator cannot see; no argFilter written. The 1.0.0 BaseEstimator source no longer mentions PauliList; the exact rejecting code path was not located.")
bc("Qiskit 1.0.0: PrimitiveJob now derives from BasePrimitiveJob instead of JobV1 (primitive_job.py), and PrimitiveJob.submit and PrimitiveJob.wait_for_final_state are removed.",
   [RN + "update-primitive-job-f5c9b31f68c3ec3d.yaml", "PR #11576"], "reference",
   M(["qiskit.primitives.PrimitiveJob", "qiskit.primitives.primitive_job.PrimitiveJob"], ["submit", "wait_for_final_state"], False) +
   T("qiskit.primitives.PrimitiveJob"),
   "Before: job.submit() / job.wait_for_final_state() -> After: do not call them (the job is submitted on construction); use job.result(). isinstance(job, JobV1) checks now fail for PrimitiveJob; use BasePrimitiveJob.",
   bc_type="base_class_removal")
# QPY
bc("Qiskit 1.0.0 changes qpy.dump: the default of use_symengine changes from False to True and a version parameter is added; the emitted QPY format version is now 11 (qiskit/qpy/interface.py at 0.46.0 vs 1.0.0). Files written by default are loadable only by Qiskit versions that support QPY 11 and, with symengine, by readers able to parse symengine-serialised parameter expressions.",
   [RN + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", "qiskit/qpy/interface.py"], "call",
   T("qiskit.qpy.dump", "qiskit.qpy.interface.dump"),
   "To keep the old output: Before: qpy.dump(qc, fh) -> After: qpy.dump(qc, fh, use_symengine=False, version=<older version>).",
   filters={"omits": [{"name": "use_symengine", "position": 3}]}, bc_type="default_value_change")
# fake provider
bc("Qiskit 1.0.0 removes FakeProvider, FakeProviderFactory, FakeProviderForBackendV2, every provider-specific fake backend (Fake<Device> and Fake<Device>V2 classes such as FakeVigo, FakeManilaV2, FakeSherbrooke), FakeBackendV2/FakeBackend5QV2/FakeBackendV2LegacyQubitProps/FakeBackendSimple, FakeQasmSimulator, FakeJob, FakeQobj, FakeMumbaiFractionalCX and ConfigurableFakeBackend from qiskit.providers.fake_provider (names exported at 0.46.0, not exported at 1.0.0), plus the modules backends, fake_provider, fake_backend_v2, fake_job, fake_qobj, fake_qasm_simulator and utils.configurable_backend. Kept at 1.0.0: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2. Pulse jobs are no longer supported in fake backends.",
   [RN + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", RN + "remove-configfake-c009f3d28b4fa12b.yaml", RN + "remove-aer-hooks-1144714bbbdd0fe8.yaml", "PRs #11376, #11568"], "reference",
   T(*([FP + "." + n for n in fake_all] + [FP + ".backends", FP + ".fake_provider", FP + ".fake_backend_v2", FP + ".fake_job", FP + ".fake_qobj",
        FP + ".fake_qasm_simulator", FP + ".utils.configurable_backend", FP + ".fake_mumbai_v2"] + ["qiskit.test.mock"])),
   "Before: from qiskit.providers.fake_provider import FakeSherbrooke -> After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke. FakeProvider().get_backend(name) -> qiskit_ibm_runtime.fake_provider.FakeProvider. FakeBackend5QV2() -> from qiskit.providers.fake_provider import GenericBackendV2; GenericBackendV2(num_qubits=5) (generates different results). ConfigurableFakeBackend -> a suitable FakeBackend. V1 pulse backends FakeAlmaden etc. -> only Fake7QPulseV1/Fake27QPulseV1/Fake127QPulseV1/Fake5QV1/Fake20QV1 remain in qiskit.",
   bc_type="class_removal")
bc("Qiskit 1.0.0 changes the model data of FakeOpenPulse2Q (BackendProperties/PulseDefaults made internally consistent with additional instructions). Compilation results against this backend differ from 0.46.",
   [RN + "fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml"], "reference",
   T("qiskit.providers.fake_provider.FakeOpenPulse2Q"),
   "If the old model is needed: transpile with Qiskit 0.46, serialise via qpy.dump, and load it in 1.0 (per the release note).", bc_type=None)
# environment
bc("Qiskit 1.0.0 dependency/platform changes: symengine>=0.11 is now a hard requirement on all platforms (sympy fallback removed); rustworkx>=0.14.0 required; psutil dependency removed (so the default number of processes of parallel_map/transpile/PassManager.run can differ; use num_processes argument, QISKIT_NUM_PROCS or user config); the Rust MSRV is 1.70; macOS wheels need >=10.12; QuantumCircuit is limited to 2^32 qubits and clbits; QPY default format version is 11.",
   [RN + "platform-support-f7f693aaf5dec044.yaml", RN + "symengine_1-c907ed541eeb9a02.yaml", RN + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", RN + "psutil-dependancy-removed-bf5366f516d92378.yaml", RN + "bump-msrv-f1449061b057cac5.yaml", RN + "bit-interning-35da0aaa76aa7fc5.yaml"],
   "environment", None,
   "Install symengine>=0.11 and rustworkx>=0.14.0 in the environment; set num_processes / QISKIT_NUM_PROCS if the parallelism default matters; no psutil is installed by qiskit any more (add it to the client's own requirements if the client imports it).",
   bc_type=None)
bc("Qiskit 1.0.0 removes the 'link_interval_dt' key of QiskitTimelineStyle (timeline stylesheet); the key is now link_interval_percent. The key is a string in a style dict and cannot be located by a name pattern.",
   [RN + "rollup-removals-ce8326ea90c0ad99.yaml", "qiskit/visualization/timeline/stylesheet.py (0.46.0: link_interval_dt present; 1.0.0: absent)"],
   "environment", None, "Before: {'formatter.link.link_interval_dt': ...} -> After: {'formatter.link.link_interval_percent': ...} (the note names the new key link_interval_percent; the full dotted key path in the stylesheet was not re-derived).",
   bc_type=None, req=True, reqinfo="String dict key; not locatable by an AST name pattern. Scan the client for the literal 'link_interval_dt'.")
# clifford, fidelity
bc("Qiskit 1.0.0 removes Clifford.__getitem__ and Clifford.__setitem__ (deprecated since 0.44). Subscript use such as cliff[0] raises. A name pattern cannot see subscripts, so this pattern matches every use of Clifford and the repair step must inspect each for indexing.",
   [RN + "deprecate_clifford_indexing-5e3500301a696bdc.yaml", "PR #11555"], "reference",
   T("qiskit.quantum_info.Clifford", "qiskit.quantum_info.operators.symplectic.Clifford", "qiskit.quantum_info.operators.symplectic.clifford.Clifford"),
   "Before: cliff[i] -> After: cliff.tableau[i] (index or iterate through the Clifford.tableau attribute).",
   bc_type="method_removal")
bc("Qiskit 1.0.0: process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to the expected types (deprecated since 0.25).",
   [RN + "rollup-removals-ce8326ea90c0ad99.yaml"], "call",
   T("qiskit.quantum_info.process_fidelity", "qiskit.quantum_info.average_gate_fidelity", "qiskit.quantum_info.gate_error", "qiskit.quantum_info.diamond_norm",
     "qiskit.quantum_info.operators.measures.process_fidelity", "qiskit.quantum_info.operators.measures.average_gate_fidelity",
     "qiskit.quantum_info.operators.measures.gate_error", "qiskit.quantum_info.operators.measures.diamond_norm"),
   "Pass the marked types directly: Before: process_fidelity(np_array, other) -> After: process_fidelity(Operator(np_array), other) (wrap raw arrays/circuits in Operator/Choi/SuperOp/Kraus as the signature expects).",
   bc_type=None, req=True, reqinfo="Which input types each function now rejects was not read from source; the release note says only 'marked expected types'. The wrapper class per function must be checked in each signature.")

json.dump({"breaking_changes": bcs}, open(WORK + "/bc_final_list.json", "w"), indent=2)
print(len(bcs), "BCs;", len(fake_all), "fake names")
