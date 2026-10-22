import json, sys
W = sys.argv[1]
N = "releasenotes/notes/"
fake_old = [l.strip() for l in open(W + "/scratch/fake_old.txt") if l.strip()]

bcs = []
def bc(desc, refs, ctype, targets, adapt, bt=None, flag=False, info="", filters=None, mod=None):
    co = {"type": ctype}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    if mod:
        co["moduleName"] = mod
    bcs.append({"Id": len(bcs), "Reference": refs, "BC_description": desc, "bc_type": bt,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfo": info if (flag or info) else "", "RequireInfoFlag": flag})
def T(fqn, member=None, unc=False):
    t = {"fqn": fqn, "member": member}
    if member is not None: t["uncertain"] = bool(unc)
    return t
def mods(*f): return [T(x) for x in f]
def members(fqns, ms, unc=True): return [T(f, m, unc) for f in fqns for m in ms]

QC = ["qiskit.circuit.QuantumCircuit", "qiskit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]

# --- top-level / packaging removals ---
bc("Qiskit 1.0.0 removed the top-level `qiskit.execute` function and the module `qiskit.execute_function` (present at 0.23.1 in qiskit/__init__.py and qiskit/execute_function.py; neither exists at 1.1.0).",
   [N+"1.0/remove-execute-699e9aca1662c174.yaml [upgrade_misc]"], "reference",
   mods("qiskit.execute", "qiskit.execute_function"),
   "Before: `from qiskit import execute; job = execute(circuit, backend)`  After: `from qiskit import transpile; job = backend.run(transpile(circuit, backend))`, or `from qiskit.primitives import BackendSampler; job = BackendSampler(backend).run(circuit)` (both from the release note).", "method_removal")
bc("Qiskit 1.0.0 removed `qiskit.BasicAer` and the module `qiskit.providers.basicaer` (BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy). The replacement `qiskit.providers.basic_provider` has no global instance.",
   [N+"1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml [upgrade_providers]"], "reference",
   mods("qiskit.BasicAer", "qiskit.providers.basicaer"),
   "Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')`  After: `from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')` (or `BasicSimulator()`). statevector_simulator -> `qiskit.quantum_info.Statevector(qc)`; unitary_simulator -> `qiskit.quantum_info.Operator(qc).data`. Results are not drop-in identical for the last two (different return types).", "alias_removal")
bc("Qiskit 1.0.0 removed the lazy `qiskit.Aer` and `qiskit.IBMQ` objects and the `qiskit` / `qiskit.providers` namespace-extension hooks (qiskit/namespace.py is gone), so `qiskit.providers.aer` and `qiskit.providers.ibmq` imports no longer work through qiskit.",
   [N+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml [upgrade_misc]", N+"1.0/remove-ibmq-4bb57a04991da9af.yaml [upgrade_misc]", N+"1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml [upgrade_misc]"], "reference",
   mods("qiskit.Aer", "qiskit.IBMQ", "qiskit.providers.aer", "qiskit.providers.ibmq"),
   "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator`  After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator`. For `qiskit.IBMQ` there is no drop-in: migrate to the qiskit-ibm-provider package (migration guide linked in the note).", "alias_removal")
bc("Qiskit 1.0.0 removed `qiskit.__qiskit_version__` (and `QiskitVersion` use through it); `qiskit.__version__` is the only version string.",
   [N+"1.0/__qiskit_version__11305-bcf134513641462b.yaml [upgrade_misc]"], "reference", mods("qiskit.__qiskit_version__"),
   "Before: `qiskit.__qiskit_version__`  After: `qiskit.__version__`.", "field_removal")
bc("Qiskit 1.0.0 removed the whole `qiskit.algorithms` package (171 files at 0.23.1, none at 1.1.0). The primitives-based algorithms live in the separate `qiskit-algorithms` package.",
   [N+"1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml [upgrade_misc]"], "reference", mods("qiskit.algorithms"),
   "Before: `from qiskit.algorithms import VQE`  After: add `qiskit-algorithms` to requirements and `from qiskit_algorithms import VQE`. Legacy QuantumInstance/opflow-based algorithms were not migrated (see their own BCs).", "class_removal")
bc("Qiskit 1.0.0 removed the `qiskit.opflow` package (including PauliSumOp and the operator-flow classes).",
   [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml [upgrade_algorithms]"], "reference", mods("qiskit.opflow"),
   "Follow the Opflow Migration Guide https://qisk.it/opflow_migration (e.g. use qiskit.quantum_info.SparsePauliOp instead of PauliSumOp); the exact mapping depends on which opflow classes were used.", "class_removal", True,
   "No per-class mapping in the release note; it only links the external opflow migration guide, which was not fetched.")
bc("Qiskit 1.0.0 removed `qiskit.utils.QuantumInstance` and the modules `qiskit.utils.quantum_instance`, `backend_utils`, `mitigation`, `measurement_error_mitigation` and `run_circuits` (files present at 0.23.1, absent at 1.1.0).",
   [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml [upgrade_algorithms]"], "reference",
   mods("qiskit.utils.QuantumInstance", "qiskit.utils.quantum_instance", "qiskit.utils.backend_utils", "qiskit.utils.mitigation", "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits"),
   "Replace QuantumInstance usage by primitives (BackendSampler / BackendEstimator / Sampler); see https://qisk.it/qi_migration.", "class_removal", True,
   "The QuantumInstance migration guide is only linked, not fetched; no concrete per-call mapping confirmed.")
bc("Qiskit 1.0.0 removed the algorithm helper modules `qiskit.utils.arithmetic`, `circuit_utils`, `entangler_map`, `name_unnamed_args`, `validation` and `algorithm_globals`.",
   [N+"1.0/remove-algorithm-utils-707648b69af439dc.yaml [upgrade_algorithms]"], "reference",
   mods("qiskit.utils.arithmetic", "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map", "qiskit.utils.name_unnamed_args", "qiskit.utils.validation", "qiskit.utils.algorithm_globals"),
   "validation and algorithm_globals: `from qiskit_algorithms.utils import algorithm_globals` (and `qiskit_algorithms.utils.validation`). The other modules have no replacement.", "alias_removal")
bc("Qiskit 1.0.0 removed the `qiskit.extensions` package. Its gates now live in `qiskit.circuit.library`; SingleQubitUnitary, Snapshot and ExtensionError were removed outright.",
   [N+"1.0/remove-extensions-ce520ba419c93c58.yaml [upgrade_circuits]"], "reference", mods("qiskit.extensions"),
   "Before: `from qiskit.extensions import UnitaryGate, Initialize`  After: `from qiskit.circuit.library import UnitaryGate, Initialize` (likewise DiagonalGate, HamiltonianGate, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, MCGupDiag). SingleQubitUnitary -> UnitaryGate.", "class_removal")
ext_methods = ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]
bc("Qiskit 1.0.0 removed the QuantumCircuit methods that qiskit.extensions attached at import time (QuantumCircuit.snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz). At 0.23.1 they are assigned in qiskit/extensions/*; no such assignment exists at 1.1.0.",
   [N+"1.0/remove-extensions-ce520ba419c93c58.yaml [upgrade_circuits]"], "reference", members(QC, ext_methods),
   "Append the instruction explicitly: `qc.append(DiagonalGate(diag), qubits)`, `qc.append(UnitaryGate(u), qubits)`, `qc.append(Isometry(iso, 0, 0), qubits)`, etc. (classes in qiskit.circuit.library). Snapshot/squ have no replacement.", "method_removal", True,
   "Exact append-form per method is inferred from the note sentence 'can still be performed by appending the appropriate instruction'; constructor argument mapping per class not confirmed.")
bc("Qiskit 1.0.0 removed the duplicate QuantumCircuit gate methods cnot, toffoli, fredkin, mct and i.",
   [N+"1.0/remove-extensions-ce520ba419c93c58.yaml [upgrade_circuits]"], "reference", members(QC, ["cnot", "toffoli", "fredkin", "mct", "i"]),
   "`qc.cnot` -> `qc.cx`; `qc.toffoli` -> `qc.ccx`; `qc.fredkin` -> `qc.cswap`; `qc.mct` -> `qc.mcx`; `qc.i` -> `qc.id`.", "method_removal")
bc("Qiskit 1.0.0 removed QuantumCircuit.bind_parameters.",
   [N+"1.0/remove-bind-parameters-13da38072c28a881.yaml [upgrade_circuits]"], "reference", members(QC, ["bind_parameters"]),
   "Before: `qc.bind_parameters(values)`  After: `qc.assign_parameters(values)` (drop-in with defaults; note assign_parameters defaults to inplace=False).", "method_removal")
bc("Qiskit 1.0.0 removed the OpenQASM 2 export helpers: QuantumCircuit.qasm(), Instruction.qasm() (and overrides), QuantumRegister.qasm()/ClassicalRegister.qasm() and the QuantumCircuit.header / extension_lib attributes, plus Register.name_format.",
   [N+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml [upgrade_circuits]", N+"1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml [upgrade_circuits]", N+"1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml [upgrade_circuits]", N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_qasm, upgrade_circuits]"], "reference",
   members(QC, ["qasm", "header", "extension_lib"]) + members(["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"], ["qasm"]) +
   members(["qiskit.circuit.Register", "qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister", "qiskit.QuantumRegister", "qiskit.ClassicalRegister"], ["qasm", "name_format"]),
   "Before: `qc.qasm()`  After: `from qiskit import qasm2; qasm2.dumps(qc)` (or `qasm2.dump(qc, path)`). header/extension_lib: no replacement. Register.qasm: no replacement needed.", "method_removal")
bc("Qiskit 1.0.0 removed the legacy OpenQASM 2 parser package `qiskit.qasm` (class Qasm; only .inc data files remain) and `qiskit.converters.ast_to_dag`.",
   [N+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml [upgrade_qasm]"], "reference", mods("qiskit.qasm", "qiskit.converters.ast_to_dag"),
   "Before: `from qiskit.qasm import Qasm; ast = Qasm(filename=f).parse(); dag = ast_to_dag(ast)`  After: `qc = QuantumCircuit.from_qasm_file(f)` (or `qiskit.qasm2.load(f)`), then `dag = circuit_to_dag(qc)`.", "class_removal")
bc("Qiskit 1.0.0 removed Bit.register and Bit.index (also on Qubit, Clbit, AncillaQubit).",
   [N+"1.0/fixes_10744-83e5f33f5db74a22.yaml [upgrade_circuits]"], "reference",
   members(["qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit", "qiskit.circuit.AncillaQubit"], ["register", "index"]),
   "Before: `bit.index` / `bit.register`  After: `qc.find_bit(bit).index` and `qc.find_bit(bit).registers` (list of (register, index) pairs) on the containing circuit.", "field_removal")
bc("Qiskit 1.0.0 removed the deprecated top-level imports `qiskit.circuit.Int1`, `Int2`, `BooleanExpression`, `classical_function` (the module-level __getattr__ shim in qiskit/circuit/__init__.py is gone).",
   [N+"1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml [upgrade_circuits]"], "reference",
   mods("qiskit.circuit.Int1", "qiskit.circuit.Int2", "qiskit.circuit.BooleanExpression", "qiskit.circuit.classical_function", "qiskit.circuit.BooleanFunction"),
   "Before: `from qiskit.circuit import classical_function, Int1`  After: `from qiskit.circuit.classicalfunction import classical_function` and `from qiskit.circuit.classicalfunction.types import Int1` (requires the tweedledum package).", "alias_removal")
bc("Qiskit 1.0.0 removed the module `qiskit.circuit.qpy_serialization`.",
   [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_qpy]"], "reference", mods("qiskit.circuit.qpy_serialization"),
   "Before: `from qiskit.circuit.qpy_serialization import dump, load`  After: `from qiskit.qpy import dump, load`.", "alias_removal")
bc("Qiskit 1.0.0 made QuantumCircuit.metadata dict-only: assigning None is no longer allowed.",
   [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_circuits]", N+"0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml"], "write",
   members(QC, ["metadata"], False), "Before: `qc.metadata = None`  After: `qc.metadata = {}`.", None, False)
bc("Qiskit 1.0.0 removed the `qiskit.tools` package (jupyter, monitor, events, progressbar, visualization). Only parallel_map survives, as qiskit.utils.parallel_map.",
   [N+"1.0/remove-tools-2d13fc5ec1f45336.yaml [upgrade_misc]", N+"1.0/remove-ibmq-4bb57a04991da9af.yaml [upgrade_misc]"], "reference", mods("qiskit.tools"),
   "`from qiskit.tools import parallel_map` -> `from qiskit.utils import parallel_map`; `qiskit.tools.visualization` -> `qiskit.visualization`; jupyter/monitor/events have no replacement in qiskit (use qiskit_ibm_provider.jupyter or tqdm).", "class_removal")
bc("Qiskit 1.0.0 removed `qiskit.test` as a public module (including qiskit.test.mock).",
   [N+"1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml [upgrade_misc]", N+"1.0/remove-ibmq-4bb57a04991da9af.yaml [upgrade_misc]"], "reference", mods("qiskit.test"),
   "No replacement for qiskit.test (QiskitTestCase etc.); copy what is needed into the client's own test harness. qiskit.test.mock imports -> qiskit_ibm_runtime.fake_provider.", "class_removal")
bc("Qiskit 1.0.0 removed `qiskit.util` (compat shim for qiskit.utils; present at 0.23.1, removed in 0.25).",
   [N+"0.25/remove-util-3cd9eae2efc95176.yaml [upgrade]"], "reference", mods("qiskit.util"),
   "Before: `from qiskit.util import X`  After: `from qiskit.utils import X`.", "alias_removal")
fake_t = [T("qiskit.providers.fake_provider." + n) for n in fake_old]
fake_t += [T("qiskit.providers.fake_provider." + n) for n in ["FakeProvider", "FakeProviderFactory", "FakeProviderForBackendV2", "FakeQasmSimulator", "FakeJob", "FakeQobj", "FakeBackendV2", "FakeBackend5QV2", "FakeBackendV2LegacyQubitProps", "FakeBackendSimple", "FakeMumbaiFractionalCX", "ConfigurableFakeBackend"]]
fake_t += mods("qiskit.providers.fake_provider.backends", "qiskit.providers.fake_provider.fake_backend_v2", "qiskit.providers.fake_provider.fake_provider", "qiskit.providers.fake_provider.fake_qasm_simulator", "qiskit.providers.fake_provider.fake_job", "qiskit.providers.fake_provider.fake_qobj", "qiskit.providers.fake_provider.fake_mumbai_v2", "qiskit.providers.fake_provider.utils.configurable_backend")
seen=set(); fake_t=[t for t in fake_t if not (t["fqn"] in seen or seen.add(t["fqn"]))]
bc("Qiskit 1.0.0 removed every device-specific fake backend (all 90 FakeXxx / FakeXxxV2 classes under qiskit.providers.fake_provider.backends), FakeProvider, FakeProviderFactory, FakeProviderForBackendV2, FakeBackendV2 and its test variants, FakeQasmSimulator, FakeJob, FakeQobj, FakeMumbaiFractionalCX and ConfigurableFakeBackend. Kept at 1.1.0: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2.",
   [N+"1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml [upgrade_providers]", N+"1.0/remove-configfake-c009f3d28b4fa12b.yaml [upgrade_providers]"], "reference", fake_t,
   "Before: `from qiskit.providers.fake_provider import FakeSherbrooke`  After: `pip install qiskit-ibm-runtime`; `from qiskit_ibm_runtime.fake_provider import FakeSherbrooke`. FakeBackend5QV2 -> `GenericBackendV2(num_qubits=5)` (different generated properties). Pulse jobs are no longer supported on fake backends.", "class_removal")

# --- pulse ---
disc = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]
bc("Qiskit 1.0.0 removed the discrete pulse library `qiskit.pulse.library.discrete` (functions constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag) and ParametricPulse (module parametric_pulses).",
   [N+"1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml [upgrade_pulse]", N+"1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml [upgrade_pulse]"], "reference",
   [T("qiskit.pulse.library." + n) for n in disc] + [T("qiskit.pulse.library.ParametricPulse")] + mods("qiskit.pulse.library.discrete", "qiskit.pulse.library.parametric_pulses"),
   "Use the SymbolicPulse classes: e.g. `from qiskit.pulse.library import Gaussian; Gaussian(duration, amp, sigma)` instead of `gaussian(...)`; `ParametricPulse` -> `SymbolicPulse`.", "method_removal", True,
   "Per-function mapping (e.g. discrete `drag` -> `Drag(duration, amp, sigma, beta)`, returning a pulse object not a Waveform) is only described as 'consult the 0.46 release notes'; not verified.")
bc("Qiskit 1.0.0 removed the pulse instruction `qiskit.pulse.instructions.Call` (qiskit/pulse/instructions/call.py is gone).",
   [N+"1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml [upgrade_pulse]"], "reference",
   mods("qiskit.pulse.instructions.Call", "qiskit.pulse.Call", "qiskit.pulse.instructions.call"),
   "No replacement instruction; use `pulse.call(...)` inside a pulse builder context (which creates a reference).", "class_removal")
bld = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]
bc("Qiskit 1.0.0 removed pulse builder functions that injected circuit/gate operations (call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings).",
   [N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml [upgrade_pulse]"], "reference",
   [T("qiskit.pulse.builder." + n) for n in bld] + [T("qiskit.pulse." + n) for n in bld if n not in ("cx", "u1", "u2", "u3", "x")],
   "Build schedules from backend-provided calibrations: `sched = backend.defaults().instruction_schedule_map.get('x', (0,))` (V1) or `backend.target['x'][(0,)].calibration` (V2), then `pulse.call(sched)`.", "method_removal")
bc("Qiskit 1.0.0 removed the `default_transpiler_settings` and `default_circuit_scheduler_settings` arguments of `qiskit.pulse.builder.build` (the 1.1.0 signature is build(backend, schedule, name, default_alignment, default_transpiler_settings gone).",
   [N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml [upgrade_pulse]"], "call",
   mods("qiskit.pulse.builder.build", "qiskit.pulse.build"), "Remove the keyword arguments; build schedules from calibrations as in the note.", "optional_param_removal", False, "",
   None)
conv = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]
conv2 = ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]
bc("Qiskit 1.0.0 removed the public convert_* / bind_pulse methods of the pulse Qobj converters InstructionToQobjConverter and QobjToInstructionConverter; they are now protected and reached by calling the converter instance.",
   [N+"1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml [upgrade_pulse]"], "reference",
   members(["qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"], conv) +
   members(["qiskit.qobj.converters.QobjToInstructionConverter", "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"], conv2),
   "Before: `converter.convert_play(shift, instr)`  After: call the converter itself: `converter(shift, instr)` / `converter(qobj_instruction)`.", "method_removal")
bc("Qiskit 1.0.0 removed ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters.",
   [N+"1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml [upgrade_pulse]"], "reference",
   members(["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"], ["scoped_parameters", "search_parameters"]),
   "Use `ScheduleBlock.parameters` and iterate `ScheduleBlock.references`, comparing with the `parameters` of each sub-reference (issue #11654).", "method_removal")
bc("Qiskit 1.0.0 removed `qiskit.visualization.pulse` (SchedStyle, PulseStyle, WaveformDrawer, ScheduleDrawer, EventsOutputChannels, interp1d, step_wise) and `qiskit.visualization.qcstyle`.",
   [N+"1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml [upgrade_visualization]", N+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml [upgrade_visualization]"], "reference",
   mods("qiskit.visualization.pulse", "qiskit.visualization.qcstyle"),
   "Pulse: use `qiskit.visualization.pulse_drawer`. qcstyle: `qiskit.visualization.circuit.qcstyle`.", "alias_removal")
bc("Qiskit 0.45 removed the module `qiskit.scheduler.utils` (format_meas_map, measure, measure_all); the functions live in `qiskit.pulse`.",
   [N+"0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml [upgrade]", N+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml [upgrade]"], "reference", mods("qiskit.scheduler.utils"),
   "`qiskit.scheduler.utils.format_meas_map` -> `qiskit.pulse.utils.format_meas_map`; `.measure` -> `qiskit.pulse.macros.measure`; `.measure_all` -> `qiskit.pulse.macros.measure_all`.", "alias_removal")

# --- transpiler ---
passes = {
 "CXDirection": ("utils", "cx_direction"), "CheckCXDirection": ("utils", "check_cx_direction"),
 "NoiseAdaptiveLayout": ("layout", "noise_adaptive_layout"), "CrosstalkAdaptiveSchedule": ("optimization", "crosstalk_adaptive_schedule"),
 "LinearFunctionsSynthesis": ("synthesis", "linear_functions_synthesis"), "Unroller": ("basis", "unroller"), "BIPMapping": ("routing", "bip_mapping")}
def pass_targets(names):
    out = []
    for n in names:
        sub, mod = passes[n]
        out += [T("qiskit.transpiler.passes." + n), T("qiskit.transpiler.passes.%s.%s" % (sub, n)), T("qiskit.transpiler.passes.%s.%s" % (sub, mod))]
    return out
bc("Qiskit 0.45/1.0 removed the transpiler passes CXDirection, CheckCXDirection (0.45), BIPMapping (0.45), and NoiseAdaptiveLayout, CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, Unroller (1.0). The layout_method plugin name 'noise_adaptive' and translation_method 'unroller' are removed as well (string arguments, not locatable by name).",
   [N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml [upgrade]", N+"0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml [upgrade]", N+"1.0/remove-old-noise-passes-7e157023a04f5f16.yaml [upgrade_transpiler]", N+"1.0/remove-deprecated-unroller-4693330708c681e0.yaml [upgrade_transpiler]", N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_transpiler]"], "reference",
   pass_targets(list(passes)),
   "CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection; LinearFunctionsSynthesis -> HighLevelSynthesis; Unroller(basis) -> `PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)])` with `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib`; BIPMapping -> external qiskit-bip-mapper plugin; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout; CrosstalkAdaptiveSchedule: no replacement.", "class_removal")
bc("Qiskit 1.0.0 removed the import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `qiskit.transpiler.passes.scheduling.rzx_templates`.",
   [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_transpiler]"], "reference",
   mods("qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates"),
   "Import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho and rzx_templates from `qiskit.transpiler.passes`.", "alias_removal")
bc("Qiskit 1.0.0 removed the package `qiskit.transpiler.synthesis`; contents moved (aqc -> qiskit.synthesis.unitary.aqc, AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis, graysynth -> qiskit.synthesis.synth_cnot_phase_aam, cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh).",
   [N+"1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml [upgrade_transpiler]", N+"0.23/linear_function_synthesis_utils-f2f96924ca45e1fb.yaml [upgrade]"], "reference", mods("qiskit.transpiler.synthesis"),
   "Before: `from qiskit.transpiler.synthesis import graysynth, cnot_synth`  After: `from qiskit.synthesis import synth_cnot_phase_aam, synth_cnot_count_full_pmh`; `from qiskit.transpiler.synthesis.aqc import X` -> `from qiskit.synthesis.unitary.aqc import X`. Signature equivalence of graysynth/synth_cnot_phase_aam was not checked.", "alias_removal", True,
   "Argument/return equivalence of graysynth vs synth_cnot_phase_aam and cnot_synth vs synth_cnot_count_full_pmh not verified from source.")
bc("Qiskit 1.0.0 removed `qiskit.quantum_info.synthesis` and the re-exports `qiskit.quantum_info.OneQubitEulerDecomposer`, `TwoQubitBasisDecomposer`, `XXDecomposer`, `two_qubit_cnot_decompose`, `decompose_clifford`, `decompose_cnotdihedral` (not exported from qiskit/quantum_info/__init__.py at 1.1.0), and `cnot_rxx_decompose`.",
   [N+"1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml [upgrade_quantum_info]", N+"1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml [upgrade_synthesis]"], "reference",
   [T("qiskit.quantum_info." + n) for n in ["OneQubitEulerDecomposer", "TwoQubitBasisDecomposer", "XXDecomposer", "two_qubit_cnot_decompose", "decompose_clifford", "decompose_cnotdihedral", "cnot_rxx_decompose"]] + mods("qiskit.quantum_info.synthesis"),
   "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer`  After: `from qiskit.synthesis import OneQubitEulerDecomposer` (same for TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). decompose_clifford -> `qiskit.synthesis.synth_clifford_full`; decompose_cnotdihedral -> `qiskit.synthesis.synth_cnotdihedral_full`. cnot_rxx_decompose has no replacement.", "alias_removal")
bc("Qiskit 1.0.0 removed `qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit`.",
   [N+"1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml [upgrade_transpiler]"], "reference",
   mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"), "Use `get_vf2_limits` from the same module (new function; signature differs and returns a limits object).", "method_removal", True,
   "Signature/return shape of get_vf2_limits vs get_vf2_call_limit not compared.")
bc("Qiskit 1.0.0 removed Target.aquire_alignment (typo attribute) and the `aquire_alignment` constructor keyword; the correct spelling `acquire_alignment` exists at 1.1.0.",
   [N+"1.0/deprecate_aquire_alignment-28f64480ed838328.yaml [upgrade_transpiler]"], "reference",
   members(["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"], ["aquire_alignment"], False), "`Target(aquire_alignment=..)` / `target.aquire_alignment` -> `acquire_alignment`.", "field_removal")
bc("Qiskit 1.0.0 removed the legacy pass-manager APIs: `qiskit.transpiler.runningpassmanager` (RunningPassManager), `qiskit.transpiler.fencedobjs` (FencedObject, FencedPropertySet, FencedDAGCircuit), `qiskit.passmanager.flow_controllers.FlowController`.",
   [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml [upgrade_transpiler]"], "reference",
   mods("qiskit.transpiler.runningpassmanager", "qiskit.transpiler.fencedobjs", "qiskit.passmanager.flow_controllers.FlowController"),
   "Use the flow controllers `qiskit.passmanager.ConditionalController`, `DoWhileController`, `FlowControllerLinear` directly; there is no replacement for the Fenced* wrappers.", "class_removal")
bc("Qiskit 1.0.0 removed the keyword-argument flow-controller syntax of PassManager.append / replace (`condition=`, `do_while=`, `max_iteration=`).",
   [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml [upgrade_transpiler]"], "call",
   members(["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager", "qiskit.transpiler.StagedPassManager", "qiskit.transpiler.passmanager.StagedPassManager"], ["append", "replace"], False),
   "Before: `pm.append(my_pass, condition=cond, do_while=dw)`  After: `from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))`. `max_iteration` has no replacement in the note.", "optional_param_removal")
bc("Qiskit 1.0.0 removed the `append` methods of ConditionalController, DoWhileController and FlowControllerLinear (task pipeline must be passed to the constructor), and the `passes()` method of PassManager and StagedPassManager.",
   [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml [upgrade_transpiler]"], "reference",
   members(["qiskit.passmanager.ConditionalController", "qiskit.passmanager.DoWhileController", "qiskit.passmanager.FlowControllerLinear"], ["append"], False) +
   members(["qiskit.transpiler.PassManager", "qiskit.transpiler.StagedPassManager", "qiskit.transpiler.passmanager.PassManager", "qiskit.transpiler.passmanager.StagedPassManager"], ["passes"], True),
   "controller.append(x) -> pass all tasks to the constructor. `pm.passes()` -> `pm.to_flow_controller().tasks`.", "method_removal")
bc("Qiskit 1.0.0 no longer accepts None for the qargs/cargs parameters of DAGCircuit.apply_operation_back and apply_operation_front (0.23.1 converted None to (); 1.1.0 calls tuple(qargs)).",
   [N+"1.0/remove-dag-none-be220777dc246803.yaml [upgrade_transpiler]"], "call",
   members(["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"], ["apply_operation_back", "apply_operation_front"], False),
   "Pass `()` instead of None.", "default_value_change", False, "")
bc("Qiskit 0.45/1.0 changed pass-manager internals: flow controllers (FlowControllerLinear, ConditionalController, DoWhileController) are no longer iterable; RunningPassManager removed.",
   [N+"0.45/add-passmanager-module-3ae30cff52cb83f1.yaml [upgrade]"], "subclass",
   mods("qiskit.passmanager.FlowControllerLinear", "qiskit.passmanager.ConditionalController", "qiskit.passmanager.DoWhileController"),
   "Do not iterate or subclass-extend controllers' internals; pass tasks to the controller constructor.", None, True,
   "Note text is descriptive; no concrete adaptation for subclasses beyond constructor usage.")
bc("The preset pass managers changed what they produce: Sabre layout/routing became default for optimization_level 1 and 2 (0.22/0.25), approximation_degree is no longer implicitly <1 in generate_preset_pass_manager (1.0, now aligned with transpile), and the level-2 pipeline was reworked in 1.1. Output circuits for the same input and seed can differ.",
   [N+"1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml [upgrade_transpiler]", N+"1.1/optimization-level2-2c8c1488173aed31.yaml [upgrade_transpiler]", N+"0.25/sabre-ctrl-flow-o1-431cd25a19adbcdc.yaml [upgrade]", N+"0.24/sabre-sort-rng-056f26f205e38bab.yaml [upgrade]"], "call",
   mods("qiskit.compiler.transpile", "qiskit.transpile", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "qiskit.transpiler.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.level_1_pass_manager", "qiskit.transpiler.preset_passmanagers.level_2_pass_manager"),
   "To keep earlier results, build the pass manager manually or pin `approximation_degree=None` (previous implicit behaviour) explicitly; no exact restoration for level 2 other than using an older release + qpy.", None, True,
   "Behavioural change, not a signature change; the note gives no drop-in way to reproduce old level-1/2 output.")
bc("Qiskit 0.25 removed broadcasting of list arguments in `transpile`: lists may still be passed for the circuits argument, but other arguments (coupling_map, basis_gates, ...) can no longer be lists matched to each circuit.",
   [N+"0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml [upgrade]"], "call", mods("qiskit.compiler.transpile", "qiskit.transpile"),
   "Before: `transpile([qc]*6, coupling_map=cmaps)`  After: `[transpile(qc, coupling_map=cm) for cm in cmaps]` (or parallel_map).", None, True,
   "Which calls broadcast cannot be determined from arguments statically (no argFilters written).")

# --- quantum_info / primitives ---
tabs = ["PauliTable", "StabilizerTable", "random_pauli_table", "random_stabilizer_table"]
bc("Qiskit 0.45 removed `qiskit.quantum_info.PauliTable`, `StabilizerTable`, `random_pauli_table` and `random_stabilizer_table`; also removed the `qiskit.quantum_info.operators.symplectic.pauli_table` / `stabilizer_table` modules.",
   [N+"0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml [upgrade]", N+"0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml [upgrade]"], "reference",
   [T("qiskit.quantum_info." + n) for n in tabs] + mods("qiskit.quantum_info.operators.symplectic.pauli_table", "qiskit.quantum_info.operators.symplectic.stabilizer_table") +
   [T("qiskit.quantum_info.operators.PauliTable"), T("qiskit.quantum_info.operators.StabilizerTable")],
   "PauliTable/StabilizerTable -> `qiskit.quantum_info.PauliList`; random_pauli_table/random_stabilizer_table -> `qiskit.quantum_info.random_pauli_list`.", "class_removal")
bc("Qiskit 0.45 removed Clifford.table (property and setter) and Clifford.__getitem__/__setitem__ (the latter in 1.0). Subscripting a Clifford is not locatable by name.",
   [N+"1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml [upgrade_quantum_info]", N+"0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml [deprecations]"], "reference",
   members(["qiskit.quantum_info.Clifford", "qiskit.quantum_info.operators.symplectic.clifford.Clifford"], ["table", "__getitem__", "__setitem__"], False),
   "Index/iterate `Clifford.tableau` instead of the Clifford itself; `Clifford.table` -> operate on `Clifford.tableau` directly.", "method_removal", True,
   "`cliff[i]` subscripting cannot be matched by the locator; review clients that index Clifford objects manually.")
bc("Qiskit 0.45 removed the `pauli_list` argument of `qiskit.quantum_info.pauli_basis` (it always returns PauliList).",
   [N+"0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml [upgrade]"], "call", mods("qiskit.quantum_info.pauli_basis"),
   "Drop `pauli_list=`; the result is always a PauliList.", "optional_param_removal", False, "", {"keywords": ["pauli_list"]})
bc("Qiskit 0.45 removed the `x`, `z` and `label` constructor keywords of `qiskit.quantum_info.Pauli`. 1.1.0 signature: Pauli(data=None).",
   [N+"0.45/remove_8070-09b64e3a2aca1c2d.yaml [upgrade]"], "call", [T("qiskit.quantum_info.Pauli", "__init__"), T("qiskit.quantum_info.operators.Pauli", "__init__")],
   "Before: `Pauli(z=z, x=x)` / `Pauli(label='XYZ')`  After: `Pauli((z, x))` / `Pauli('XYZ')`. ", "optional_param_removal")
bc("Qiskit 0.45 removed the module `qiskit.quantum_info.operators.pauli` (file gone at 1.1.0).",
   [N+"0.45/remove_8070-09b64e3a2aca1c2d.yaml [upgrade]"], "reference", mods("qiskit.quantum_info.operators.pauli"),
   "Import directly from `qiskit.quantum_info`.", "alias_removal")
bc("Qiskit 1.0.0: Estimator.run no longer accepts a PauliList as observable (primitives/utils.py now raises QiskitError 'observable type not supported').",
   [N+"1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml [upgrade_quantum_info]"], "call",
   members(["qiskit.primitives.Estimator", "qiskit.primitives.BackendEstimator", "qiskit.primitives.BaseEstimator"], ["run"], False),
   "Before: `estimator.run(circ, pauli_list)`  After: `estimator.run(circ, SparsePauliOp(pauli_list))`.", None)
bc("Qiskit 1.0.0 reworked the primitives base classes: BaseSampler/BaseEstimator are now aliases of BaseSamplerV1/BaseEstimatorV1 and their constructors are keyword-only (`options`); the `circuits`, `observables`, `parameters` constructor arguments, the `circuits`/`observables`/`parameters` properties, `__call__`, the context-manager protocol and `close()` no longer exist on Sampler, Estimator, BackendSampler, BackendEstimator and the base classes (checked in qiskit/primitives/base/base_sampler.py and base_estimator.py). PrimitiveJob now derives from BasePrimitiveJob instead of JobV1.",
   [N+"0.22/primitive-run-5d1afab3655330a6.yaml [deprecations]", N+"1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml [upgrade_primitives]"], "call",
   [T(c, "__init__") for c in ["qiskit.primitives.Sampler", "qiskit.primitives.Estimator", "qiskit.primitives.BaseSampler", "qiskit.primitives.BaseEstimator", "qiskit.primitives.BackendSampler", "qiskit.primitives.BackendEstimator"]] +
   members(["qiskit.primitives.Sampler", "qiskit.primitives.Estimator", "qiskit.primitives.BaseSampler", "qiskit.primitives.BaseEstimator", "qiskit.primitives.BackendSampler", "qiskit.primitives.BackendEstimator"], ["__call__", "circuits", "observables", "parameters"], False),
   "Before: `estimator = Estimator(); result = estimator(circuits, observables, params)`  After: `result = Estimator().run(circuits, observables, parameter_values).result()`; `Sampler().run(circuits, parameter_values).result()`. Instead of context manager use the primitive directly (sessions come from qiskit-ibm-runtime).", "optional_param_removal")
bc("The QPY default format version emitted by `qiskit.qpy.dump` rose from 8 to 12 across the range, so files written by default are not readable by older loaders.",
   [N+"1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml [upgrade_qpy]", N+"1.1/storage-var-a00a33fcf9a71f3f.yaml [upgrade_qpy]", N+"0.25/qpy-layout-927ab34f2b47f4aa.yaml [upgrade]"], "call", mods("qiskit.qpy.dump", "qiskit.qpy.interface.dump"),
   "Pass `version=<n>` (new parameter at 1.1.0) to dump to an older QPY format if older readers are needed.", "optional_param_addition", False, "", None)

# --- providers / visualization / misc ---
bc("Qiskit 1.0.0 changed the defaults of `convert_to_target`: add_delay False -> True, and a new filter_faulty=True parameter that drops faulty qubits/instructions.",
   [N+"1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml [upgrade_providers]"], "call",
   mods("qiskit.providers.backend_compat.convert_to_target"),
   "To keep old behaviour pass `add_delay=False, filter_faulty=False`.", "default_value_change")
bc("Qiskit 1.0.0 removed the `channel` argument of PulseBackendConfiguration.control (1.1.0 signature control(qubits=None)).",
   [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml [upgrade]"], "call",
   members(["qiskit.providers.models.PulseBackendConfiguration", "qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"], ["control"], False),
   "Use the `qubits` argument.", "optional_param_removal", False, "", None)
bc("Qiskit 0.24 removed the `max_credits` argument of `assemble`, `execute` and the Qobj/run configs (QasmQobjConfig, PulseQobjConfig, RunConfig); absent from qiskit/ at 1.1.0.",
   [N+"0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml [upgrade]"], "call",
   mods("qiskit.compiler.assemble", "qiskit.assemble", "qiskit.qobj.QasmQobjConfig", "qiskit.qobj.PulseQobjConfig", "qiskit.assembler.RunConfig"),
   "Delete the `max_credits=` keyword; no alternative needed.", "optional_param_removal", False, "", {"keywords": ["max_credits"]})
bc("Qiskit 0.45 removed `qiskit.qobj.Qobj` (QasmQobj / PulseQobj remain), the `qobj_id`/`qobj_header` arguments of execute (execute itself is gone in 1.0), and the `circuits` alias of qpy.dump.",
   [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml [upgrade]"], "reference", mods("qiskit.qobj.Qobj"),
   "Use `qiskit.qobj.QasmQobj` or `qiskit.qobj.PulseQobj`.", "class_removal")
bc("Qiskit 1.0.0 removed the `rho` keyword of plot_state_hinton / plot_bloch_multivector / plot_state_city / plot_state_paulivec / plot_state_qsphere (removed in 0.45) and the helper functions state_visualization.num_to_latex_ket / numbers_to_latex_terms.",
   [N+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml [upgrade]", N+"1.0/fix_11143-d32a262538873a9d.yaml [upgrade_visualization]"], "call",
   [T("qiskit.visualization." + n) for n in ["plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"]] +
   mods("qiskit.visualization.state_visualization.num_to_latex_ket", "qiskit.visualization.state_visualization.numbers_to_latex_terms"),
   "Use `state=` instead of `rho=`. For the latex helpers use sympy's `nsimplify` and `latex`.", "optional_param_removal")
bc("Qiskit 1.0.0 removed passing QuasiDistribution / ProbDistribution / distribution dicts through the `data` argument of plot_histogram.",
   [N+"1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml [upgrade_visualization]", N+"0.22/plot-hist-797bfaeea2156c53.yaml [upgrade]"], "call", mods("qiskit.visualization.plot_histogram"),
   "Use `qiskit.visualization.plot_distribution` for quasi/probability distributions.", None, True,
   "Which calls pass a distribution object cannot be decided by argument filters; review each plot_histogram call.")
bc("Qiskit 1.0.0 changed the default matplotlib circuit-drawer style to 'iqp' (previously 'default'/clifford-like), so `draw('mpl')` / `circuit_drawer(output='mpl')` look different when `style` is not given. Applies only to the mpl output.",
   [N+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml [upgrade_visualization]", N+"0.45/change-mpl-default-55c19d84713f276c.yaml [upgrade]"], "call",
   members(QC, ["draw"], False) + mods("qiskit.visualization.circuit_drawer", "qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),
   "To keep the old look pass `style='clifford'` (documented as the old default).", "default_value_change", False, "", {"omits": [{"name": "style", "position": 3}]})
bc("Qiskit 0.45 turned instances of many standard gates (X, H, S, T, SX, CX, CCX, CZ, Swap, ...) into immutable singletons, and Measure/Reset in 1.0: setting label, condition, duration or unit on an existing instance now raises. Use `.to_mutable()` or pass label/duration/unit to the constructor, `c_if` for condition.",
   [N+"0.45/singletons-83782de8bd062cbc.yaml [upgrade]", N+"1.0/singletonize-instructions-78723f68cd0ac03f.yaml [upgrade_circuits]"], "write",
   members(["qiskit.circuit.library." + g for g in ["DCXGate", "ECRGate", "HGate", "IGate", "iSwapGate", "SGate", "SdgGate", "SwapGate", "SXGate", "SXdgGate", "TGate", "TdgGate", "XGate", "RCCXGate", "RC3XGate", "YGate", "ZGate", "CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate"]] + ["qiskit.circuit.Measure", "qiskit.circuit.Reset"], ["label", "condition", "duration", "unit"], True),
   "Before: `g = XGate(); g.label = 'x'`  After: `g = XGate(label='x')` or `g = XGate().to_mutable(); g.label = 'x'`; condition via `g.c_if(...)`.", None, True,
   "Entry points via `qiskit.circuit.library.standard_gates.*` and the `qiskit.circuit.Instruction`/`Gate` base classes are not enumerated; setters on Gate-typed variables will only be found by the `?` pattern.")
bc("Qiskit 0.25 removed the `circuit_cregs` argument of InstructionSet.__init__, and 0.45 removed CouplingMap.subgraph. (Also removed in 1.0: the `target` keyword alias when calling a TwoQubitBasisDecomposer instance, now `unitary`; calling an instance is not locatable and is not given a pattern.)",
   [N+"0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml [upgrade]", N+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml [upgrade]", N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_transpiler]"], "reference",
   members(["qiskit.circuit.InstructionSet", "qiskit.circuit.instructionset.InstructionSet"], ["__init__"], False) +
   members(["qiskit.transpiler.CouplingMap", "qiskit.transpiler.coupling.CouplingMap"], ["subgraph"], False),
   "InstructionSet: pass `resource_requester=` callable instead of circuit_cregs (example in the note). CouplingMap.subgraph -> CouplingMap.reduce.", "method_removal")
bc("Qiskit 1.0.0 removed DAGDepNode.condition (attribute and constructor keyword).",
   [N+"0.24/6110-709f6fa891bdb26b.yaml [upgrade]"], "reference",
   members(["qiskit.dagcircuit.DAGDepNode", "qiskit.dagcircuit.dagdepnode.DAGDepNode"], ["condition"], False), "Use `node.op.condition`.", "field_removal")

# --- environment ---
bc("Environment: Qiskit now requires Python >= 3.8 (3.7 dropped in 0.25; 1.1.0 pyproject: requires-python >=3.8), symengine>=0.11 and rustworkx>=0.14.0 as hard dependencies (symengine was optional on some platforms at 0.23.1), numpy<3; psutil and the shared-memory38/typing-extensions<3.8 shims are no longer dependencies; the toqm/bip-mapper extras are gone.",
   [N+"0.25/drop-python3.7-8689e1fa349a49df.yaml [upgrade]", N+"1.0/platform-support-f7f693aaf5dec044.yaml [upgrade]", N+"1.0/symengine_1-c907ed541eeb9a02.yaml [upgrade]", N+"1.0/psutil-dependancy-removed-bf5366f516d92378.yaml [upgrade]", "requirements.txt / pyproject.toml diff between 0.23.1 and 1.1.0"],
   "environment", None, "Run on Python >= 3.8, with symengine >= 0.11 and rustworkx >= 0.14 installable; remove psutil if it was only needed for qiskit. Install `qiskit-aer`, `qiskit-ibm-runtime`, `qiskit-algorithms`, `tweedledum` separately when their functionality is used.", None)
bc("Environment: the pip distribution layout changed. The `qiskit` 0.41.0 metapackage pulled in qiskit-terra, qiskit-aer and qiskit-ibmq-provider; `qiskit` 1.1.0 is the former qiskit-terra only, so Aer, IBMQ provider and `qiskit.providers.aer`/`qiskit.providers.ibmq` namespaces must be installed and imported from their own packages (qiskit_aer, qiskit_ibm_provider / qiskit_ibm_runtime).",
   [N+"0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml [upgrade]", N+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml [upgrade_misc]", N+"1.0/remove-ibmq-4bb57a04991da9af.yaml [upgrade_misc]"],
   "environment", None, "Add `qiskit-aer` / `qiskit-ibm-runtime` / `qiskit-ibm-provider` to the client's requirements as needed.", None, True,
   "The metapackage 0.41.0 contents (qiskit-aer/ibmq pins) are not in the library clone, so the exact bundled versions are unverified from source here; derived from the notes only.")

json.dump({"breaking_changes": bcs}, open(W + "/bc_final_list.json", "w"), indent=2)
print(len(bcs), "BCs")
