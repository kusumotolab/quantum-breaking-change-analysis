"""Scratch generator for bc_final_list.json (not a deliverable)."""
import json, sys

BCS = []
RN = "releasenotes/notes/"


def add(desc, refs, bc_type, otype, targets, adapt, flag=False, req="", filters=None):
    co = {"type": otype}
    if targets:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    BCS.append({
        "Id": len(BCS), "Reference": refs, "BC_description": desc, "bc_type": bc_type,
        "Changed_object": co, "Adaptation_method": adapt,
        "RequireInfo": req if flag else "", "RequireInfoFlag": flag,
    })


def T(*fqns):
    return [{"fqn": f, "member": None} for f in fqns]


def M(fqns, members, uncertain=False):
    return [{"fqn": f, "member": m, "uncertain": uncertain} for f in fqns for m in members]


QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
FAKE = "qiskit.providers.fake_provider."

# ---- removed packages / modules -------------------------------------------------
add("Removed in 1.0.0: the `qiskit.algorithms` package (deprecated in 0.44/0.45). Present at tag 0.25.0, absent at 1.0.1. The primitive-based algorithms live in the separate `qiskit_algorithms` package.",
    [RN + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", "git ls-tree 0.25.0 vs 1.0.1 qiskit/algorithms"],
    None, "reference", T("qiskit.algorithms"),
    "Before: `from qiskit.algorithms import VQE`\nAfter: `pip install qiskit-algorithms` and `from qiskit_algorithms import VQE`. The legacy QuantumInstance-based algorithms were not migrated.",
    True, "The replacement package (qiskit_algorithms) is not in the library clone, so name-by-name equivalence of each algorithm class and its constructor arguments could not be checked; legacy (QuantumInstance based) algorithms have no replacement.")
add("Removed in 1.0.0: the `qiskit.opflow` package (deprecated since 0.24 terra / 0.44). Present at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", "https://qisk.it/opflow_migration"],
    None, "reference", T("qiskit.opflow"),
    "Migrate to qiskit.quantum_info operators (SparsePauliOp, Operator, Statevector) and primitives following the Opflow Migration Guide.",
    True, "The Opflow Migration Guide is an external page that was not read here; the per-class mapping (e.g. PauliSumOp -> SparsePauliOp) is not confirmed from the library source.")
add("Removed in 1.0.0: `qiskit.utils.QuantumInstance` and the modules quantum_instance, backend_utils, mitigation, measurement_error_mitigation, run_circuits (deprecated in 0.44). All files exist at 0.25.0 and are absent at 1.0.1; `has_ibmq`/`has_aer` (exported from qiskit.utils at 0.25.0 via backend_utils) are gone too.",
    [RN + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", "https://qisk.it/qi_migration"],
    "class_removal", "reference",
    T("qiskit.utils.QuantumInstance", "qiskit.utils.quantum_instance", "qiskit.utils.backend_utils",
      "qiskit.utils.mitigation", "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits",
      "qiskit.utils.has_ibmq", "qiskit.utils.has_aer"),
    "Replace QuantumInstance based execution with primitives, e.g. `from qiskit.primitives import Sampler/Estimator` (or BackendSampler(backend)).",
    True, "The QuantumInstance Migration Guide (external) was not read; the old->new mapping depends on how QuantumInstance was used.")
add("Removed in 1.0.0: algorithm-oriented utilities in qiskit.utils (arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals and the names summarize_circuits, get_entangler_map, validate_entangler_map, name_args). Each file exists at 0.25.0 and is absent at 1.0.1.",
    [RN + "1.0/remove-algorithm-utils-707648b69af439dc.yaml", RN + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml"],
    None, "reference",
    T("qiskit.utils.arithmetic", "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map", "qiskit.utils.name_unnamed_args",
      "qiskit.utils.validation", "qiskit.utils.algorithm_globals", "qiskit.utils.summarize_circuits",
      "qiskit.utils.get_entangler_map", "qiskit.utils.validate_entangler_map", "qiskit.utils.name_args"),
    "Before: `from qiskit.utils import algorithm_globals`\nAfter: `from qiskit_algorithms.utils import algorithm_globals` (validation helpers: `qiskit_algorithms.utils.validation`). Legacy functionality was not migrated.")
add("Removed in 1.0.0: the `qiskit.extensions` package (pending deprecation in 0.45, deprecated in 0.46). Operations were moved to qiskit.circuit.library. Package is absent at 1.0.1. SingleQubitUnitary, Snapshot and ExtensionError were deleted without a direct replacement (SingleQubitUnitary -> UnitaryGate).",
    [RN + "1.0/remove-extensions-ce520ba419c93c58.yaml", RN + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml"],
    None, "reference", T("qiskit.extensions"),
    "Before: `from qiskit.extensions import UnitaryGate`\nAfter: `from qiskit.circuit.library import UnitaryGate` (likewise DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate; MCGupDiag is in qiskit.circuit.library.generalized_gates.mcg_up_to_diagonal). Snapshot has no replacement (use Aer save instructions); SingleQubitUnitary -> UnitaryGate.")
add("Removed in 1.0.0: the `qiskit.tools` package (deprecated in 0.46): jupyter magics/widgets, monitor, events/progressbar, visualization redirect and parallel.py. All files exist at 0.25.0 and are absent at 1.0.1.",
    [RN + "1.0/remove-tools-2d13fc5ec1f45336.yaml", RN + "1.0/remove-ibmq-4bb57a04991da9af.yaml"],
    None, "reference", T("qiskit.tools"),
    "Before: `from qiskit.tools import parallel_map`\nAfter: `from qiskit.utils import parallel_map`\nBefore: `from qiskit.tools.visualization import plot_histogram`\nAfter: `from qiskit.visualization import plot_histogram`\njupyter/monitor/events have no replacement in Qiskit (use qiskit_ibm_provider.jupyter, tqdm).")
add("Removed in 1.0.0: `qiskit.test` is no longer public (the directory is absent at 1.0.1), including the legacy redirect `qiskit.test.mock`.",
    [RN + "1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml", RN + "1.0/remove-ibmq-4bb57a04991da9af.yaml"],
    None, "reference", T("qiskit.test"),
    "No replacement; copy any test helpers you need into your own test harness. For `qiskit.test.mock` fake backends see the fake_provider BC.",
    True, "The release note states no alternative is provided; the right fix depends on which qiskit.test helper the client used.")
add("Removed in 1.0.0: `qiskit.providers.basicaer` and `qiskit.BasicAer` (deprecated in 0.46). Replaced by qiskit.providers.basic_provider (exists at 1.0.1) and by quantum_info classes for statevector/unitary simulation.",
    [RN + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],
    None, "reference", T("qiskit.BasicAer", "qiskit.providers.basicaer"),
    "Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')`\nAfter: `from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')` (or `BasicSimulator()`).\nBefore: statevector_simulator -> After: `qiskit.quantum_info.Statevector(qc)`; unitary_simulator -> `qiskit.quantum_info.Operator(qc).data`.")
add("Removed in 1.0.0: `qiskit.Aer` and the `qiskit.providers.aer` redirect hook (deprecated in 0.46/0.44). 0.25.0 installs a meta-path finder redirecting qiskit.providers.aer to qiskit_aer and exposes qiskit.Aer; 1.0.1 has neither.",
    [RN + "1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml", "git show 0.25.0:qiskit/__init__.py"],
    None, "reference", T("qiskit.Aer", "qiskit.providers.aer"),
    "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator`\nAfter: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (pip install qiskit-aer).")
add("Removed in 1.0.0: the `qiskit.IBMQ` lazy alias (deprecated in 0.40). 0.25.0 defines IBMQWrapper in qiskit/__init__.py; 1.0.1 does not.",
    [RN + "1.0/remove-ibmq-4bb57a04991da9af.yaml"],
    None, "reference", T("qiskit.IBMQ", "qiskit.providers.ibmq"),
    "Migrate to the qiskit-ibm-provider package; see the migration guide linked in the release note.",
    True, "The migration guide is an external notebook that was not read; the old IBMQ.load_account()/get_provider() flow does not map one-to-one to qiskit_ibm_provider.IBMProvider.")
add("Removed in 1.0.0: `qiskit.execute` (function in qiskit/execute_function.py, exported from qiskit/__init__.py at 0.25.0). Both the file and the export are absent at 1.0.1.",
    [RN + "1.0/remove-execute-699e9aca1662c174.yaml"],
    "method_removal", "reference", T("qiskit.execute", "qiskit.execute_function", "qiskit.execute_function.execute"),
    "Before: `job = execute(circuit, backend)`\nAfter: `new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)` (or `BackendSampler(backend).run(circuit)`). Options passed to execute must be split between transpile(...) and backend.run(...).")

fakes = """FakeAlmadenV2 FakeArmonkV2 FakeAthensV2 FakeAuckland FakeBelemV2 FakeBoeblingenV2 FakeBogotaV2 FakeBrooklynV2 FakeBurlingtonV2 FakeCairoV2 FakeCambridgeV2 FakeCasablancaV2 FakeEssexV2 FakeGeneva FakeGuadalupeV2 FakeHanoiV2 FakeJakartaV2 FakeJohannesburgV2 FakeKolkataV2 FakeLagosV2 FakeLimaV2 FakeLondonV2 FakeManhattanV2 FakeManilaV2 FakeMelbourneV2 FakeMontrealV2 FakeMumbaiV2 FakeNairobiV2 FakeOslo FakeOurenseV2 FakeParisV2 FakePerth FakePrague FakePoughkeepsieV2 FakeQuitoV2 FakeRochesterV2 FakeRomeV2 FakeSantiagoV2 FakeSherbrooke FakeSingaporeV2 FakeSydneyV2 FakeTorontoV2 FakeValenciaV2 FakeVigoV2 FakeWashingtonV2 FakeYorktownV2 FakeAlmaden FakeArmonk FakeAthens FakeBelem FakeBoeblingen FakeBogota FakeBrooklyn FakeBurlington FakeCairo FakeCambridge FakeCambridgeAlternativeBasis FakeCasablanca FakeEssex FakeGuadalupe FakeHanoi FakeJakarta FakeJohannesburg FakeKolkata FakeLagos FakeLima FakeLondon FakeManhattan FakeManila FakeMelbourne FakeMontreal FakeMumbai FakeNairobi FakeOurense FakeParis FakePoughkeepsie FakeQuito FakeRochester FakeRome FakeRueschlikon FakeSantiago FakeSingapore FakeSydney FakeTenerife FakeTokyo FakeToronto FakeValencia FakeVigo FakeWashington FakeYorktown""".split()
fake_other = ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeJob", "FakeQobj",
              "FakeQasmSimulator", "FakeBackendV2", "FakeBackend5QV2", "FakeBackendV2LegacyQubitProps",
              "FakeBackendSimple", "ConfigurableFakeBackend", "FakeMumbaiFractionalCX"]
add("Removed in 1.0.0 (deprecated in 0.46): the fake backends, fake providers and helper classes exported by qiskit.providers.fake_provider at 0.25.0 (everything from `.backends`, FakeProvider*, FakeJob, FakeQobj, FakeQasmSimulator, FakeBackendV2, FakeBackend5QV2, ConfigurableFakeBackend, FakeMumbaiFractionalCX). At 1.0.1 qiskit/providers/fake_provider/__init__.py only exports FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and GenericBackendV2. The submodules backends, fake_provider, fake_job, fake_qobj, fake_qasm_simulator, fake_backend_v2, fake_mumbai_v2 and utils.configurable_backend are gone.",
    [RN + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", RN + "1.0/remove-configfake-c009f3d28b4fa12b.yaml", "git show 0.25.0:qiskit/providers/fake_provider/__init__.py", "git show 1.0.1:qiskit/providers/fake_provider/__init__.py"],
    "class_removal", "reference",
    T(*[FAKE + n for n in fakes + fake_other]) + T(*[FAKE + s for s in
        ["backends", "fake_provider", "fake_job", "fake_qobj", "fake_qasm_simulator", "fake_backend_v2", "fake_mumbai_v2", "utils.configurable_backend"]]),
    "Before: `from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke`\nAfter: `pip install qiskit-ibm-runtime` and `from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke`.\nBefore: `FakeBackend5QV2()` -> After: `GenericBackendV2(num_qubits=5)` (generic properties, results differ).")
add("Removed in 1.0.0: the legacy OpenQASM 2 parser package `qiskit.qasm` (deprecated in 0.46) and `qiskit.converters.ast_to_dag`. At 1.0.1 qiskit/qasm only holds .inc data files (no __init__.py), so `from qiskit.qasm import Qasm` fails.",
    [RN + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "git ls-tree 1.0.1 qiskit/qasm"],
    None, "reference", T("qiskit.qasm", "qiskit.converters.ast_to_dag"),
    "Before: `dag = ast_to_dag(Qasm(path).parse())`\nAfter: `circuit_to_dag(QuantumCircuit.from_qasm_file(path))` (from_qasm_str for strings). For qiskit.qasm2 use the qiskit.qasm2 module.")
add("Removed in 1.0.0: `qiskit.transpiler.synthesis` (deprecated in 0.46). Moved: aqc -> qiskit.synthesis.unitary.aqc; AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin; graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh (all exist at 1.0.1).",
    [RN + "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml"],
    None, "reference", T("qiskit.transpiler.synthesis"),
    "Before: `from qiskit.transpiler.synthesis import graysynth, cnot_synth`\nAfter: `from qiskit.synthesis import synth_cnot_phase_aam, synth_cnot_count_full_pmh`. The argument lists of the renamed functions were not compared; check them at repair time.",
    True, "Only the names were confirmed at 1.0.1; the signatures of graysynth/cnot_synth versus synth_cnot_phase_aam/synth_cnot_count_full_pmh were not compared.")
add("Removed in 1.0.0: `qiskit.quantum_info.synthesis` (deprecated in 0.46) and the names re-exported from qiskit.quantum_info (OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, decompose_clifford). qiskit/quantum_info/__init__.py at 1.0.1 exports none of them. cnot_rxx_decompose, decompose_clifford and decompose_cnotdihedral were deleted.",
    [RN + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml", RN + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"],
    "alias_removal", "reference",
    T("qiskit.quantum_info.synthesis", "qiskit.quantum_info.OneQubitEulerDecomposer", "qiskit.quantum_info.TwoQubitBasisDecomposer",
      "qiskit.quantum_info.XXDecomposer", "qiskit.quantum_info.two_qubit_cnot_decompose", "qiskit.quantum_info.decompose_clifford"),
    "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer`\nAfter: `from qiskit.synthesis import OneQubitEulerDecomposer` (TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose likewise). decompose_clifford -> `qiskit.synthesis.synth_clifford_full`; decompose_cnotdihedral -> `qiskit.synthesis.synth_cnotdihedral_full`.")
add("Removed in 1.0.0: `qiskit.visualization.qcstyle` (use qiskit.visualization.circuit.qcstyle) and the legacy `qiskit.visualization.pulse` package (SchedStyle, PulseStyle, matplotlib.*, interpolation.*); both paths are absent at 1.0.1.",
    [RN + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", RN + "1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"],
    None, "reference", T("qiskit.visualization.qcstyle", "qiskit.visualization.pulse"),
    "Before: `from qiskit.visualization.qcstyle import DefaultStyle`\nAfter: `from qiskit.visualization.circuit.qcstyle import DefaultStyle`. For pulses use `qiskit.visualization.pulse_drawer`.")
add("Removed in 1.0.0: `num_to_latex_ket` and `numbers_to_latex_terms` from qiskit.visualization.state_visualization (present at 0.25.0, absent at 1.0.1).",
    [RN + "1.0/fix_11143-d32a262538873a9d.yaml"],
    "method_removal", "reference",
    T("qiskit.visualization.state_visualization.num_to_latex_ket", "qiskit.visualization.state_visualization.numbers_to_latex_terms"),
    "No Qiskit replacement; the note points at sympy's `nsimplify` and `latex`.", True,
    "The release note only suggests sympy functions; no concrete Before->After is given.")
add("Removed in 1.0.0: the module path `qiskit.circuit.qpy_serialization` (use qiskit.qpy), and the transpiler import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `...scheduling.rzx_templates` (files absent at 1.0.1). `Int1`, `Int2`, `BooleanExpression`, `classical_function` can no longer be imported from `qiskit.circuit` (the lazy `_DEPRECATED_NAMES` table in qiskit/circuit/__init__.py at 0.25.0 is gone; the release note spells BooleanExpression as BooleanFunction).",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", RN + "1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml"],
    "alias_removal", "reference",
    T("qiskit.circuit.qpy_serialization", "qiskit.transpiler.passes.scheduling.calibration_creators",
      "qiskit.transpiler.passes.scheduling.rzx_templates", "qiskit.circuit.Int1", "qiskit.circuit.Int2",
      "qiskit.circuit.BooleanExpression", "qiskit.circuit.classical_function"),
    "Before: `from qiskit.circuit.qpy_serialization import dump`\nAfter: `from qiskit.qpy import dump`\nBefore: `from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder`\nAfter: `from qiskit.transpiler.passes import RZXCalibrationBuilder` (rzx_templates likewise).\nBefore: `from qiskit.circuit import classical_function`\nAfter: `from qiskit.circuit.classicalfunction import classical_function, BooleanExpression` (needs the tweedledum package); Int1/Int2 from `qiskit.circuit.classicalfunction.types`.")
add("Removed in 1.0.0: `qiskit.__qiskit_version__`, `qiskit.version.QiskitVersion` (and `qiskit.version.__qiskit_version__`); qiskit/version.py at 1.0.1 only keeps `__version__`.",
    [RN + "1.0/__qiskit_version__11305-bcf134513641462b.yaml", "git show 1.0.1:qiskit/version.py"],
    "field_removal", "reference",
    T("qiskit.__qiskit_version__", "qiskit.version.QiskitVersion", "qiskit.version.__qiskit_version__"),
    "Before: `qiskit.__qiskit_version__`\nAfter: `qiskit.__version__`; other packages expose their own `__version__`.")
add("Removed in 1.0.0: namespace-extension support (`qiskit.namespace`, pkgutil.extend_path in qiskit/__init__.py) for external packages extending `qiskit` / `qiskit.providers`. qiskit/namespace.py exists at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml"],
    None, "reference", T("qiskit.namespace"),
    "Packages that extend the qiskit namespace must move to their own top-level namespace.", True,
    "No concrete code migration is given; it depends on the extending package.")

# ---- pulse -----------------------------------------------------------------------
add("Removed in 1.0.0: the discrete pulse library qiskit.pulse.library.discrete and its functions exported by qiskit.pulse.library (constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag). Deprecated pending since 0.25.0.",
    [RN + "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml", "git show 0.25.0:qiskit/pulse/library/discrete.py"],
    "method_removal", "reference",
    T("qiskit.pulse.library.discrete", *["qiskit.pulse.library." + n for n in
      "constant zero square sawtooth triangle cos sin gaussian gaussian_deriv sech sech_deriv gaussian_square drag".split()]),
    "Before: `constant(duration, amp)`\nAfter: `pulse.Constant(duration, amp).get_waveform()` (deprecation message of discrete.constant at 0.25.0).",
    True, "Only `constant` has an explicit mapping in the 0.25.0 source; the other functions map to SymbolicPulse counterparts (Gaussian, GaussianSquare, Drag, Sin, Cos, ...) whose parameters (amp/angle instead of complex amp; Square phase semantics) differ and were not compared one by one.")
add("Removed in 1.0.0: `qiskit.pulse.library.ParametricPulse` and the module parametric_pulses (deprecated since 0.22; file absent at 1.0.1).",
    [RN + "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"],
    "class_removal", "reference",
    T("qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses"),
    "Use `qiskit.pulse.library.SymbolicPulse` (or ScalableSymbolicPulse) as the base class / type.")
add("Removed in 1.0.0: pulse instruction `Call` (`qiskit.pulse.Call`, `qiskit.pulse.instructions.Call`, module instructions.call); absent at 1.0.1. No alternative instruction is provided.",
    [RN + "1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"],
    "class_removal", "reference",
    T("qiskit.pulse.Call", "qiskit.pulse.instructions.Call", "qiskit.pulse.instructions.call"),
    "No replacement instruction. `pulse.call(schedule)` in the builder context is still supported for schedules.",
    True, "The note says no alternative is provided; the fix depends on the client's use of Call.")
add("Removed in 1.0.0: pulse builder functions that injected circuits/gates into the pulse context: call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings (all in qiskit/pulse/builder.py at 0.25.0, absent at 1.0.1).",
    [RN + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
    "method_removal", "reference",
    T(*[p + n for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()
        for p in ("qiskit.pulse.builder.", "qiskit.pulse.")]),
    "Build schedules from pulse instructions; use `pulse.call(schedule)`; get calibrations from `backend.defaults().instruction_schedule_map.get('x', (0,))` (BackendV1) or `backend.target['x'][(0,)].calibration` (BackendV2).",
    True, "No automatic mapping: the replacement depends on the gate being injected and the backend model.")
add("Removed in 1.0.0: arguments `default_transpiler_settings` and `default_circuit_scheduler_settings` of `pulse.build` (present at 0.25.0 qiskit/pulse/builder.py:533, absent at 1.0.1).",
    [RN + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
    "optional_param_removal", "call",
    T("qiskit.pulse.build", "qiskit.pulse.builder.build"),
    "Drop the two keyword arguments; construct the schedule without a transpiler/scheduler context.", False, "",
    {"keywords": ["default_transpiler_settings"]})
add("Removed in 1.0.0: public convert_* / bind_pulse methods of InstructionToQobjConverter and QobjToInstructionConverter (replaced by protected methods called through __call__).",
    [RN + "1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"],
    "method_removal", "reference",
    M(["qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"],
      "convert_acquire convert_bundled_acquires convert_set_frequency convert_shift_frequency convert_set_phase convert_shift_phase convert_delay convert_play convert_snapshot".split())
    + M(["qiskit.qobj.converters.QobjToInstructionConverter", "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"],
        "convert_acquire convert_set_phase convert_shift_phase convert_set_frequency convert_shift_frequency convert_delay bind_pulse convert_parametric convert_snapshot".split()),
    "Call the converter instance directly: `converter(shift, instruction)` (InstructionToQobjConverter) or `converter(qobj_instruction)` (QobjToInstructionConverter) instead of the individual convert_* methods.",
    True, "The note only says the methods became protected and are reached via __call__; the exact call arguments of each converter were not compared at the two tags.")
add("Removed in 1.0.0: `ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` (qiskit/pulse/schedule.py).",
    [RN + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "https://github.com/Qiskit/qiskit/issues/11654"],
    "method_removal", "reference",
    M(["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"], ["scoped_parameters", "search_parameters"], True),
    "Use `ScheduleBlock.parameters` and iterate `ScheduleBlock.references` comparing against sub-schedule `.parameters` to tell subroutine scopes apart.")
add("Removed in 1.0.0: `to_dict` of pulse alignment contexts AlignmentKind, AlignEquispaced, AlignFunc (qiskit/pulse/transforms/alignments.py).",
    [RN + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
    "method_removal", "reference",
    M(["qiskit.pulse.transforms.AlignmentKind", "qiskit.pulse.transforms.AlignEquispaced", "qiskit.pulse.transforms.AlignFunc",
       "qiskit.pulse.transforms.alignments.AlignmentKind", "qiskit.pulse.transforms.alignments.AlignEquispaced", "qiskit.pulse.transforms.alignments.AlignFunc"],
      ["to_dict"]),
    "No replacement given in the note; remove the to_dict call.", True, "The release note gives no alternative to to_dict.")
add("Removed in 1.0.0: keyword `channel` of `PulseBackendConfiguration.control` (signature at 0.25.0: control(qubits=None, channel=None); at 1.0.1: control(qubits=None)).",
    [RN + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],
    "optional_param_removal", "call",
    M(["qiskit.providers.models.PulseBackendConfiguration", "qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"], ["control"], False),
    "Before: `config.control(channel=0)`\nAfter: `config.control(qubits=(0, 1))` (use the `qubits` argument).", False, "",
    {"keywords": ["channel"]})
add("Changed in 1.0.0: the pulse `SymbolicPulse` now calls `validate_parameters()` from its constructor (unless the class attribute `SymbolicPulse.disable_validation` is True); custom SymbolicPulse subclasses that did not call it before now trigger the validation.",
    [RN + "1.0/symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml", "git show 1.0.1:qiskit/pulse/library/symbolic_pulses.py (L451)"],
    None, "subclass", T("qiskit.pulse.SymbolicPulse", "qiskit.pulse.library.SymbolicPulse", "qiskit.pulse.library.symbolic_pulses.SymbolicPulse"),
    "Make sure validate_parameters() of the custom pulse accepts the parameters passed at construction, or set `SymbolicPulse.disable_validation = True`.")

# ---- transpiler / passes ----------------------------------------------------------
add("Removed in 1.0.0: transpiler pass `Unroller` (deprecated in 0.45). `qiskit/transpiler/passes/basis/unroller.py` exists at 0.25.0 and is absent at 1.0.1; the name is no longer exported by qiskit.transpiler.passes. The `translation_method='unroller'` plugin goes with it.",
    [RN + "1.0/remove-deprecated-unroller-4693330708c681e0.yaml", RN + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml"],
    "class_removal", "reference",
    T("qiskit.transpiler.passes.Unroller", "qiskit.transpiler.passes.basis.Unroller", "qiskit.transpiler.passes.basis.unroller"),
    "Before: `Unroller(basis_gates)`\nAfter: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib`. Note the new passes take an EquivalenceLibrary argument.")
add("Removed in 1.0.0: transpiler passes CXDirection and CheckCXDirection (deprecated in 0.21); replaced by GateDirection and CheckGateDirection (exist at 1.0.1).",
    [RN + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
    "class_removal", "reference",
    T("qiskit.transpiler.passes.CXDirection", "qiskit.transpiler.passes.CheckCXDirection",
      "qiskit.transpiler.passes.utils.CXDirection", "qiskit.transpiler.passes.utils.CheckCXDirection",
      "qiskit.transpiler.passes.utils.cx_direction", "qiskit.transpiler.passes.utils.check_cx_direction"),
    "Before: `CXDirection(coupling_map)` / `CheckCXDirection(coupling_map)`\nAfter: `GateDirection(coupling_map)` / `CheckGateDirection(coupling_map)` (at 0.25.0 CXDirection already subclassed GateDirection).")
add("Removed in 1.0.0: transpiler passes NoiseAdaptiveLayout, CrosstalkAdaptiveSchedule and BIPMapping (and the `noise_adaptive` layout_method plugin). All exist at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", RN + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"],
    "class_removal", "reference",
    T("qiskit.transpiler.passes.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.noise_adaptive_layout",
      "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule",
      "qiskit.transpiler.passes.BIPMapping", "qiskit.transpiler.passes.routing.BIPMapping", "qiskit.transpiler.passes.routing.bip_mapping"),
    "NoiseAdaptiveLayout -> VF2Layout / VF2PostLayout; BIPMapping -> the external `qiskit-bip-mapper` plugin; CrosstalkAdaptiveSchedule has no replacement (use Qiskit 0.46.x).",
    True, "NoiseAdaptiveLayout/VF2Layout are not drop-in (different constructor arguments); the note gives no code for the swap and CrosstalkAdaptiveSchedule has none.")
add("Removed in 1.0.0: transpiler pass LinearFunctionsSynthesis (deprecated in 0.40; a thin HighLevelSynthesis subclass at 0.25.0).",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", "git show 0.25.0:qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py"],
    "class_removal", "reference",
    T("qiskit.transpiler.passes.LinearFunctionsSynthesis", "qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis",
      "qiskit.transpiler.passes.synthesis.linear_functions_synthesis"),
    "Before: `LinearFunctionsSynthesis()`\nAfter: `HighLevelSynthesis()` (qiskit.transpiler.passes.HighLevelSynthesis).")
add("Removed in 1.0.0: `get_vf2_call_limit` in qiskit.transpiler.preset_passmanagers.common (deprecated 0.25.0). Replacement `get_vf2_limits` has the same arguments but returns a VF2Limits namedtuple (call_limit, max_trials) rather than an int/None.",
    [RN + "1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml", "git show 1.0.1:qiskit/transpiler/preset_passmanagers/common.py (L611)"],
    "method_removal", "reference", T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
    "Before: `limit = get_vf2_call_limit(level, layout_method, initial_layout)`\nAfter: `limit = get_vf2_limits(level, layout_method, initial_layout).call_limit`")
add("Removed in 1.0.0: `Target.aquire_alignment` (typo name, deprecated 0.43); use `Target.acquire_alignment`. At 0.25.0 target.py defines aquire_alignment (property + setter); at 1.0.1 only acquire_alignment is set in __init__.",
    [RN + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml"],
    "field_removal", "reference",
    M(["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"], ["aquire_alignment"], True),
    "Before: `target.aquire_alignment`\nAfter: `target.acquire_alignment`")
add("Removed in 1.0.0: `CouplingMap.subgraph` (deprecated in 0.20); the note names `reduce` as the replacement, which exists at 1.0.1 as `reduce(mapping, check_if_connected=True)`.",
    [RN + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", "git show 1.0.1:qiskit/transpiler/coupling.py (L254)"],
    "method_removal", "reference",
    M(["qiskit.transpiler.CouplingMap", "qiskit.transpiler.coupling.CouplingMap"], ["subgraph"], False),
    "Before: `cmap.subgraph(nodelist)`\nAfter: `cmap.reduce(nodelist)` as suggested by the release note (reduce takes a mapping of qubits, check_if_connected defaults to True).",
    True, "The semantic equivalence of subgraph(nodelist) and reduce(mapping) (argument meaning, error on a disconnected subset) was only taken from the release note, not from a migration example.")
add("Removed in 1.0.0: argument `qubit_channel_mapping` of RZXCalibrationBuilder (and RZXCalibrationBuilderNoEcho, which inherits the constructor). Signature at 0.25.0 had it (deprecated 0.22), absent at 1.0.1.",
    [RN + "0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"],
    "optional_param_removal", "call",
    M(["qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.calibration.RZXCalibrationBuilder",
       "qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder", "qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho",
       "qiskit.transpiler.passes.calibration.RZXCalibrationBuilderNoEcho", "qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilderNoEcho"],
      ["__init__"], False),
    "Before: `RZXCalibrationBuilder(instruction_schedule_map, qubit_channel_mapping=m)`\nAfter: `RZXCalibrationBuilder(instruction_schedule_map)` (the argument was already ignored at 0.25.0: `del qubit_channel_mapping`).", False, "",
    {"keywords": ["qubit_channel_mapping"]})
add("Removed in 1.0.0: runtime pass-manager classes `qiskit.transpiler.runningpassmanager` (FlowController, ConditionalController, DoWhileController, FlowControllerLinear, RunningPassManager) and `qiskit.transpiler.fencedobjs` (FencedObject, FencedPropertySet, FencedDAGCircuit). Both files exist at 0.25.0 and are absent at 1.0.1. Flow controllers now live in qiskit.passmanager.",
    [RN + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", RN + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"],
    None, "reference",
    T("qiskit.transpiler.runningpassmanager", "qiskit.transpiler.fencedobjs"),
    "Before: `from qiskit.transpiler.runningpassmanager import ConditionalController`\nAfter: `from qiskit.passmanager import ConditionalController` (DoWhileController likewise; flow controllers take their tasks in the constructor). RunningPassManager -> use `PassManager.to_flow_controller()`; FencedObject has no replacement.",
    True, "Only ConditionalController/DoWhileController/FlowControllerLinear have confirmed replacements; FlowController.controller_factory and RunningPassManager subclassing have no one-to-one migration.")
add("Removed in 1.0.0: the keyword-argument flow controller sugar of `PassManager.append` / `PassManager.replace` (parameters `max_iteration` and `**flow_controller_conditions`, e.g. condition=, do_while=). 0.25.0 signature: append(passes, max_iteration=None, **flow_controller_conditions); 1.0.1: append(passes).",
    [RN + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", "git show 1.0.1:qiskit/transpiler/passmanager.py (L99)"],
    "var_keyword_removal", "call",
    M(["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager"], ["append", "replace"], False),
    "Before: `pm.append(my_pass, condition=cond, do_while=dw)`\nAfter: `pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))` with `from qiskit.passmanager import ConditionalController, DoWhileController`.")
add("Removed in 1.0.0: `PassManager.passes()` and `StagedPassManager.passes()` (list-of-dict representation); no `def passes` in qiskit/transpiler/passmanager.py at 1.0.1 (the release note spells it `passess`).",
    [RN + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"],
    "method_removal", "reference",
    M(["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager", "qiskit.transpiler.StagedPassManager", "qiskit.transpiler.passmanager.StagedPassManager"], ["passes"], False),
    "Before: `pm.passes()`\nAfter: `pm.to_flow_controller().tasks` (tuple of tasks; no per-set dict with flow_controllers).")
add("Removed in 1.0.0: passing `None` as `qargs`/`cargs` to DAGCircuit.apply_operation_back / apply_operation_front now fails (signatures default to () at both tags; the 0.45 deprecation became an error).",
    [RN + "1.0/remove-dag-none-be220777dc246803.yaml", RN + "0.45/dag-deprecate-none-args-e6ef868148da275d.yaml"],
    None, "call",
    M(["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"], ["apply_operation_back", "apply_operation_front"], True),
    "Before: `dag.apply_operation_back(op, None, None)`\nAfter: `dag.apply_operation_back(op, (), ())`")
add("Removed in 1.0.0: `InstructionDurations.get` no longer accepts Qubit objects for `qubits` (type at 0.25.0: int | list[int] | Qubit | list[Qubit]; 1.0.1: int | list[int]).",
    [RN + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],
    None, "call",
    M(["qiskit.transpiler.InstructionDurations", "qiskit.transpiler.instruction_durations.InstructionDurations"], ["get"], False),
    "Before: `durations.get('cx', [qc.qubits[0], qc.qubits[1]])`\nAfter: `durations.get('cx', [0, 1])` (integer qubit indices).")
add("Changed in 1.0.0: `generate_preset_pass_manager` default `approximation_degree` changed from None to 1.0 (no approximation by default, as in `transpile`). Source: signature diff at both tags.",
    [RN + "1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml", "https://github.com/Qiskit/qiskit/pull/8595"],
    "default_value_change", "call",
    T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
    "To keep the previous behaviour pass `approximation_degree=None` explicitly; otherwise nothing to change.", False, "",
    {"omits": [{"name": "approximation_degree", "position": 14}]})
add("Changed in 1.0.0: `qiskit.providers.backend_compat.convert_to_target` default `add_delay` changed False -> True.",
    [RN + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "git diff 0.25.0 1.0.1 -- qiskit/providers/backend_compat.py"],
    "default_value_change", "call",
    T("qiskit.providers.backend_compat.convert_to_target", "qiskit.providers.convert_to_target"),
    "To keep the old result pass `add_delay=False` explicitly.", False, "",
    {"omits": [{"name": "add_delay", "position": 4}]})
add("Changed in 1.0.0: `qiskit.providers.backend_compat.convert_to_target` default `filter_faulty` changed False -> True (faulty qubits/gates are now removed).",
    [RN + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "git diff 0.25.0 1.0.1 -- qiskit/providers/backend_compat.py"],
    "default_value_change", "call",
    T("qiskit.providers.backend_compat.convert_to_target", "qiskit.providers.convert_to_target"),
    "To keep the old result pass `filter_faulty=False` explicitly.", False, "",
    {"omits": [{"name": "filter_faulty", "position": 5}]})

# ---- circuit ---------------------------------------------------------------------
add("Removed in 1.0.0: duplicate gate methods on QuantumCircuit: cnot, toffoli, fredkin, mct, i (deprecated 0.45). Absent at 1.0.1.",
    [RN + "1.0/remove-extensions-ce520ba419c93c58.yaml", RN + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml"],
    "method_removal", "reference", M(QC, ["cnot", "toffoli", "fredkin", "mct", "i"], True),
    "Before: `qc.cnot(0, 1)`\nAfter: `qc.cx(0, 1)`; toffoli -> ccx; fredkin -> cswap; mct -> mcx; i -> id.")
add("Removed in 1.0.0 with qiskit.extensions: QuantumCircuit methods snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. At 0.25.0 each was `return self.append(<Gate>(...), qubits)`; absent at 1.0.1.",
    [RN + "1.0/remove-extensions-ce520ba419c93c58.yaml", "git show 0.25.0:qiskit/extensions/quantum_initializer/*.py"],
    "method_removal", "reference", M(QC, "snapshot squ diagonal hamiltonian isometry iso uc ucrx ucry ucrz".split(), True),
    "Before: `qc.diagonal(diag, qubit)`\nAfter: `qc.append(DiagonalGate(diag), qubit)` (from qiskit.circuit.library). Same pattern: uc -> `qc.append(UCGate(gate_list, up_to_diagonal), [q_target] + q_controls)`; ucrx/ucry/ucrz -> `qc.append(UCRXGate(angle_list), [q_target] + q_controls, [])` (UCRYGate/UCRZGate); squ -> `qc.append(UnitaryGate(matrix), [qubit])`. isometry/iso -> `Isometry(isometry, num_ancillas_zero, num_ancillas_dirty, epsilon=...)` and hamiltonian -> `HamiltonianGate(operator, time, label)`; snapshot has no replacement.",
    True, "hamiltonian, isometry/iso and snapshot bodies were only partially read (argument order for the appended qubits not verified).")
add("Removed in 1.0.0: `QuantumCircuit.bind_parameters` (deprecated 0.45).",
    [RN + "1.0/remove-bind-parameters-13da38072c28a881.yaml", RN + "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml"],
    "method_removal", "reference", M(QC, ["bind_parameters"], True),
    "Before: `qc.bind_parameters(values)`\nAfter: `qc.assign_parameters(values)` (drop-in with its defaults).")
add("Removed in 1.0.0: QuantumCircuit class attributes `header` and `extension_lib` (OpenQASM 2 exporter internals, deprecated 0.45).",
    [RN + "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],
    "field_removal", "reference", M(QC, ["header", "extension_lib"], False),
    "No replacement; remove the use.", True, "No alternative is provided by upstream.")
add("Removed in 1.0.0: `.qasm()` methods of Instruction, QuantumCircuit, QuantumRegister, ClassicalRegister (deprecated 0.46; the circuit one 0.46, instruction one 0.45).",
    [RN + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", RN + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml", RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
    "method_removal", "reference",
    M(QC + ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.QuantumRegister",
            "qiskit.circuit.quantumregister.QuantumRegister", "qiskit.circuit.ClassicalRegister", "qiskit.circuit.classicalregister.ClassicalRegister"],
      ["qasm"], True),
    "Before: `qc.qasm()`\nAfter: `from qiskit import qasm2; qasm2.dumps(qc)` (or qasm2.dump(qc, file)). Register/Instruction .qasm() have no replacement; export the whole circuit instead.")
add("Removed in 1.0.0: setting `QuantumCircuit.metadata` to None (deprecated 0.43). The setter at 1.0.1 raises TypeError for non-dict.",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", "git show 1.0.1:qiskit/circuit/quantumcircuit.py (L470)"],
    None, "write", M(QC, ["metadata"], False),
    "Before: `qc.metadata = None`\nAfter: `qc.metadata = {}`")
add("Removed in 1.0.0: `Bit.register` and `Bit.index` (Qubit/Clbit properties, deprecated since 0.25 of the old numbering). Absent from qiskit/circuit/bit.py at 1.0.1.",
    [RN + "1.0/fixes_10744-83e5f33f5db74a22.yaml"],
    "field_removal", "reference",
    M(["qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit", "qiskit.circuit.AncillaQubit", "qiskit.circuit.bit.Bit",
       "qiskit.circuit.quantumregister.Qubit", "qiskit.circuit.classicalregister.Clbit"], ["register", "index"], False),
    "Before: `qubit.index` / `qubit.register`\nAfter: `loc = qc.find_bit(qubit); loc.index; loc.registers` (QuantumCircuit.find_bit returns BitLocations).")
add("Removed in 1.0.0: `Register.name_format` (deprecated 0.40; module attribute absent in qiskit/circuit/register.py at 1.0.1).",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
    "field_removal", "reference",
    M(["qiskit.circuit.Register", "qiskit.circuit.register.Register", "qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister"], ["name_format"], False),
    "No restriction on register names any more; the old pattern was `[a-z][a-zA-Z0-9_]*`.")
add("Removed in 1.0.0: `IntegerComparator.num_ancilla_qubits` and `PolynomialPauliRotations.num_ancilla_qubits` (confirmed absent at 1.0.1; the base FunctionalPauliRotations.num_ancilla_qubits still exists).",
    [RN + "1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", RN + "0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"],
    "field_removal", "reference",
    M(["qiskit.circuit.library.IntegerComparator", "qiskit.circuit.library.arithmetic.IntegerComparator", "qiskit.circuit.library.PolynomialPauliRotations",
       "qiskit.circuit.library.arithmetic.PolynomialPauliRotations"], ["num_ancilla_qubits"], False),
    "Before: `comparator.num_ancilla_qubits`\nAfter: `comparator.num_ancillas` (QuantumCircuit.num_ancillas exists at 1.0.1; the IntegerComparator note spells it `num_ancilla`, which is not defined in 1.0.1).")

_gates = "DCXGate ECRGate HGate IGate iSwapGate SGate SdgGate SwapGate SXGate SXdgGate TGate TdgGate XGate RCCXGate RC3XGate YGate ZGate CHGate CSGate CSdgGate CSwapGate CSXGate CXGate CCXGate C3SXGate C3XGate C4XGate CYGate CZGate".split()
_ctrl = "CHGate CSGate CSdgGate CSwapGate CSXGate CXGate CCXGate C3SXGate C3XGate C4XGate CYGate CZGate".split()
_t = []
for g in _gates:
    for path in ("qiskit.circuit.library.", "qiskit.circuit.library.standard_gates."):
        for m in ["label", "condition", "duration", "unit"] + (["ctrl_state"] if g in _ctrl else []):
            _t.append({"fqn": path + g, "member": m, "uncertain": False})
for g, p in (("Measure", "qiskit.circuit.measure."), ("Reset", "qiskit.circuit.reset.")):
    for path in ("qiskit.circuit.", p):
        for m in ["label", "condition", "duration", "unit"]:
            _t.append({"fqn": path + g, "member": m, "uncertain": False})
add("Changed in 0.45/1.0: standard gates (DCX, ECR, H, I, iSwap, S, Sdg, Swap, SX, SXdg, T, Tdg, X, RCCX, RC3X, Y, Z, CH, CS, CSdg, CSwap, CSX, CX, CCX, C3SX, C3X, C4X, CY, CZ) and the Measure / Reset instructions became immutable singletons: assigning label, condition, duration, unit (and ctrl_state on controlled gates) after construction raises. type(XGate()) is XGate is no longer true; instances are shared.",
    [RN + "0.45/singletons-83782de8bd062cbc.yaml", RN + "1.0/singletonize-instructions-78723f68cd0ac03f.yaml", "git show 1.0.1:qiskit/circuit/singleton.py"],
    None, "write", _t,
    "Before: `g = XGate(); g.label = 'x'`\nAfter: `g = XGate(label='x')` (mutable instance returned automatically) or `g = XGate().to_mutable(); g.label = 'x'`; `condition` via `g.c_if(...)`. Use `isinstance` (or `.base_class`) instead of `type(g) is XGate`.")

# ---- quantum_info / synthesis ----------------------------------------------------
add("Removed in 1.0.0: `PauliTable` and `StabilizerTable` (deprecated 0.24) and the functions `random_pauli_table`, `random_stabilizer_table`. Files pauli_table.py / stabilizer_table.py are absent at 1.0.1 and the names are no longer exported.",
    [RN + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", RN + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],
    "class_removal", "reference",
    T("qiskit.quantum_info.PauliTable", "qiskit.quantum_info.StabilizerTable", "qiskit.quantum_info.operators.PauliTable",
      "qiskit.quantum_info.operators.StabilizerTable", "qiskit.quantum_info.operators.symplectic.PauliTable",
      "qiskit.quantum_info.operators.symplectic.StabilizerTable", "qiskit.quantum_info.operators.symplectic.pauli_table",
      "qiskit.quantum_info.operators.symplectic.stabilizer_table", "qiskit.quantum_info.random_pauli_table",
      "qiskit.quantum_info.random_stabilizer_table", "qiskit.quantum_info.operators.symplectic.random.random_pauli_table",
      "qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table"),
    "Before: `PauliTable.from_labels(...)` / `random_pauli_table(n)`\nAfter: `PauliList(...)` / `random_pauli_list(n)`; random_stabilizer_table -> `random_pauli_list`. The tables are not API-identical to PauliList (attribute names differ).",
    True, "The release notes name the replacements but PauliTable/PauliList method-level differences were not compared.")
add("Removed in 1.0.0: the module path `qiskit.quantum_info.operators.pauli` (file absent at 1.0.1).",
    [RN + "0.45/remove_8070-09b64e3a2aca1c2d.yaml"],
    "alias_removal", "reference", T("qiskit.quantum_info.operators.pauli"),
    "Before: `from qiskit.quantum_info.operators.pauli import Pauli`\nAfter: `from qiskit.quantum_info import Pauli`")
for kw, desc in (("label", "the `label` keyword"), ("z", "the `z` keyword"), ("x", "the `x` keyword")):
    add(f"Removed in 1.0.0: {desc} of the Pauli constructor (0.25.0: __init__(data=None, x=None, *, z=None, label=None); 1.0.1: __init__(data=None)).",
        [RN + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", "git show 1.0.1:qiskit/quantum_info/operators/symplectic/pauli.py (L161)"],
        "optional_param_removal", "call", M(["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli", "qiskit.quantum_info.operators.symplectic.Pauli",
                                            "qiskit.quantum_info.operators.symplectic.pauli.Pauli"], ["__init__"], False),
        'Before: `Pauli(label="XYZ")` / `Pauli(z=z, x=x)`\nAfter: `Pauli("XYZ")` / `Pauli((z, x))` (or `Pauli((z, x, phase))`).', False, "",
        {"keywords": [kw]})
add("Removed in 1.0.0: second positional argument `x` of the Pauli constructor (symplectic z, x arrays given separately; 0.25.0 __init__(data, x=None, ...)).",
    [RN + "0.45/remove_8070-09b64e3a2aca1c2d.yaml"],
    "optional_param_removal", "call", M(["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli", "qiskit.quantum_info.operators.symplectic.Pauli",
                                        "qiskit.quantum_info.operators.symplectic.pauli.Pauli"], ["__init__"], False),
    "Before: `Pauli(z, x)`\nAfter: `Pauli((z, x))`", False, "", {"minArgs": 2, "maxArgs": 4})
add("Removed in 1.0.0: argument `pauli_list` of `qiskit.quantum_info.pauli_basis` (0.25.0 signature pauli_basis(num_qubits, weight=False, pauli_list=None); 1.0.1 pauli_basis(num_qubits, weight=False)).",
    [RN + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],
    "optional_param_removal", "call",
    T("qiskit.quantum_info.pauli_basis", "qiskit.quantum_info.operators.pauli_basis", "qiskit.quantum_info.operators.symplectic.pauli_basis",
      "qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis"),
    "Drop the `pauli_list` argument (it only selected the output container type at 0.25.0; the result is a PauliList).",
    True, "The meaning of the removed `pauli_list` argument at 0.25.0 was not read, so how to emulate it is unconfirmed.")
add("Removed in 1.0.0: `Clifford.__getitem__` / `__setitem__` (deprecated 0.44). Index/iterate through `Clifford.tableau` instead. Subscript syntax (`cliff[i]`) cannot be matched by a name locator, so the Clifford class itself is the locatable target.",
    [RN + "1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml", "git grep __getitem__ 0.25.0 -- qiskit/quantum_info/operators/symplectic/clifford.py"],
    "method_removal", "reference", T("qiskit.quantum_info.Clifford", "qiskit.quantum_info.operators.symplectic.Clifford", "qiskit.quantum_info.operators.symplectic.clifford.Clifford"),
    "Before: `cliff[i]`\nAfter: `cliff.tableau[i]`")
add("Removed in 1.0.0: argument `target` alias of `TwoQubitBasisDecomposer.__call__` (deprecated 0.23 via deprecate_arg target->unitary); 1.0.1 __call__(unitary, basis_fidelity=None, approximate=True, *, _num_basis_uses=None).",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
    "optional_param_removal", "reference",
    T("qiskit.synthesis.TwoQubitBasisDecomposer", "qiskit.synthesis.two_qubit.TwoQubitBasisDecomposer", "qiskit.synthesis.two_qubit.two_qubit_decompose.TwoQubitBasisDecomposer"),
    "Before: `decomposer(target=U)`\nAfter: `decomposer(U)` or `decomposer(unitary=U)`.",
    True, "The break is at the call of a decomposer instance (`dec(target=...)`); a trial run of the locator on a toy file showed a `#__call__` pattern does not match calls of an instance, so the class is located instead and the `target=` keyword must be checked at repair time.")
add("Changed in 1.0.0: SuzukiTrotter now raises ValueError for an odd `order` in the constructor (it was a deprecation warning at 0.25.0).",
    [RN + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", "git show 1.0.1:qiskit/synthesis/evolution/suzuki_trotter.py (L79)"],
    None, "call", T("qiskit.synthesis.SuzukiTrotter", "qiskit.synthesis.evolution.SuzukiTrotter", "qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter"),
    "Use an even `order` (e.g. 2, 4).")
add("Removed in 1.0.0: the deprecated keyword `circuits` of `qiskit.qpy.dump` (0.25.0 wrapped dump(programs, file_obj, ...) in deprecate_arg('circuits', new_alias='programs'); the alias is gone at 1.0.1).",
    [RN + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "git show 0.25.0:qiskit/qpy/interface.py (L75)"],
    None, "call", T("qiskit.qpy.dump", "qiskit.qpy.interface.dump"),
    "Before: `dump(circuits=qc, file_obj=f)`\nAfter: `dump(programs=qc, file_obj=f)` (or pass the circuit positionally).", False, "",
    {"keywords": ["circuits"]})
add("Removed in 1.0.0: keyword `rho` of plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec, plot_state_qsphere (0.25.0: deprecate_arg rho -> state; absent at 1.0.1).",
    [RN + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],
    "optional_param_removal", "call",
    T(*[p + n for n in "plot_state_hinton plot_bloch_multivector plot_state_city plot_state_paulivec plot_state_qsphere".split()
        for p in ("qiskit.visualization.", "qiskit.visualization.state_visualization.")]),
    "Before: `plot_state_city(rho=dm)`\nAfter: `plot_state_city(state=dm)` (or positionally).", False, "", {"keywords": ["rho"]})
add("Removed in 1.0.0: constructor arguments qregs, cregs, layout, global_phase of qiskit.visualization.circuit.latex.QCircuitImage (deprecated 0.20; not in the 1.0.1 signature).",
    [RN + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],
    "optional_param_removal", "call", M(["qiskit.visualization.circuit.latex.QCircuitImage"], ["__init__"], False),
    "Drop those arguments; pass `circuit=` (with_layout stays).")
add("Removed in 1.0.0: QiskitTimelineStyle's deprecated key `link_interval_dt` (0.25.0 stylesheet.py _deprecated_keys); replaced by `link_interval_percent`.",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", "git show 1.0.1:qiskit/visualization/timeline/stylesheet.py (L198)"],
    None, "reference", T("qiskit.visualization.timeline.stylesheet.QiskitTimelineStyle"),
    "Before: `{'formatter.margin.link_interval_dt': 30}`\nAfter: `{'formatter.margin.link_interval_percent': 0.01}` (rename the key; the 0.25.0 stylesheet already maps link_interval_dt to link_interval_percent).",
    True, "The dictionary key is a string and cannot be located by name; the locator can only flag uses of the style class, and whether the old value kept its unit was not compared.")
add("Removed in 1.0.0: PrimitiveJob.submit and PrimitiveJob.wait_for_final_state (non-public leftovers of the JobV1 base); PrimitiveJob now inherits BasePrimitiveJob instead of JobV1.",
    [RN + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml", "git show 1.0.1:qiskit/primitives/primitive_job.py"],
    "method_removal", "reference",
    M(["qiskit.primitives.PrimitiveJob", "qiskit.primitives.primitive_job.PrimitiveJob"], ["submit", "wait_for_final_state"], False),
    "Do not call submit() (the job is submitted at construction) and use job.result() instead of wait_for_final_state().")

# ---- environment/config records (not locatable) ---------------------------------
for desc, refs in (
    ("Qiskit 1.0 requires `symengine>=0.11` on every platform (it was optional with sympy fallback) and `rustworkx>=0.14.0`; `psutil` is no longer a dependency (default process count of parallel_map/transpile may change; use `num_processes` / QISKIT_NUM_PROCS).",
     [RN + "1.0/platform-support-f7f693aaf5dec044.yaml", RN + "1.0/symengine_1-c907ed541eeb9a02.yaml", RN + "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", RN + "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml"]),
    ("The optional extras `bip-mapper` and `toqm` of the qiskit-terra/qiskit distribution were removed; install qiskit-bip-mapper / qiskit-toqm directly. Building from source needs Rust >= 1.70. macOS wheels need >= 10.12.",
     [RN + "0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml", RN + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml", RN + "1.0/bump-msrv-f1449061b057cac5.yaml"]),
    ("plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout need the external `graphviz` installed; the matplotlib circuit drawer default style is now `iqp` (old default `clifford`); QPY dump emits format version 11 by default; the plugin name `default` is reserved for the init/layout/optimization/scheduling stage plugins.",
     [RN + "0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml", RN + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", RN + "1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", RN + "0.45/default-reserved-plugin-name-3825c2000a579e38.yaml"]),
):
    add(desc, refs, None, "environment", None,
        "Update the environment / dependency declarations accordingly; no source rewrite is generally needed.", False, "")

json.dump({"breaking_changes": BCS}, open(sys.argv[1], "w"), indent=1)
print(len(BCS), "BCs")
