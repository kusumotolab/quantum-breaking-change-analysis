# 30 quantum_info.synthesis
add("The package `qiskit.quantum_info.synthesis` and its re-exports from `qiskit.quantum_info` were removed in Qiskit 1.0 (absent at 1.3.2; `qiskit.quantum_info.__init__` no longer exports them). `OneQubitEulerDecomposer`, `TwoQubitBasisDecomposer`, `XXDecomposer`, `two_qubit_cnot_decompose` moved to `qiskit.synthesis`; `decompose_clifford`, `decompose_cnotdihedral` were replaced; `cnot_rxx_decompose` was dropped. The internal `TwoQubitWeyl*Equiv` subclasses of that module are gone as well (TwoQubitWeylDecomposition no longer specialises into subclasses since 1.1), and the `target=` call alias of `TwoQubitBasisDecomposer.__call__` was removed (new name `unitary`).","reference",
 mods("qiskit.quantum_info.synthesis","qiskit.quantum_info.OneQubitEulerDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer","qiskit.quantum_info.XXDecomposer","qiskit.quantum_info.two_qubit_cnot_decompose","qiskit.quantum_info.decompose_clifford","qiskit.quantum_info.decompose_cnotdihedral","qiskit.quantum_info.operators.symplectic.clifford_circuits.decompose_clifford"),
 "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose` -> After: `from qiskit.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose`; `decompose_clifford(c)` -> `qiskit.synthesis.synth_clifford_full(c)`; `decompose_cnotdihedral(e)` -> `qiskit.synthesis.synth_cnotdihedral_full(e)`; `decomposer(target=u)` -> `decomposer(u)` / `decomposer(unitary=u)`.",
 [N+"1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml (upgrade_quantum_info)",N+"1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler)",N+"1.1/rust-two-qubit-weyl-ec551f3f9c812124.yaml"],"alias_removal")
# 31 transpiler.synthesis
add("The module `qiskit.transpiler.synthesis` was removed in Qiskit 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.transpiler.synthesis"),
 "`qiskit.transpiler.synthesis.aqc` -> `qiskit.synthesis.unitary.aqc` (except `AQCSynthesisPlugin` -> `qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin`); `graysynth` -> `qiskit.synthesis.synth_cnot_phase_aam`; `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`.",
 [N+"1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml (upgrade_transpiler)"],None)
# 32 Unroller
add("The `Unroller` transpiler pass was removed in Qiskit 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.transpiler.passes.Unroller","qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller"),
 "Before: `Unroller(basis_gates)` -> After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib` (arguments differ: both new passes need an EquivalenceLibrary).",
 [N+"1.0/remove-deprecated-unroller-4693330708c681e0.yaml (upgrade_transpiler)"],"class_removal")
# 33 CXDirection
add("`CXDirection` and `CheckCXDirection` transpiler passes were removed in 0.45 (absent at 1.3.2).","reference",
 mods("qiskit.transpiler.passes.CXDirection","qiskit.transpiler.passes.CheckCXDirection","qiskit.transpiler.passes.utils.CXDirection","qiskit.transpiler.passes.utils.CheckCXDirection","qiskit.transpiler.passes.utils.cx_direction","qiskit.transpiler.passes.utils.check_cx_direction"),
 "Before: `CXDirection(coupling_map)` / `CheckCXDirection(coupling_map)` -> After: `GateDirection(coupling_map)` / `CheckGateDirection(coupling_map)`.",
 [N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"class_removal")
# 34 other passes
add("Transpiler passes `NoiseAdaptiveLayout` (and the layout_method plugin `\"noise_adaptive\"`), `CrosstalkAdaptiveSchedule`, `BIPMapping`, and `LinearFunctionsSynthesis` were removed (BIPMapping in 0.45, others in 1.0); none exist at 1.3.2.","reference",
 mods("qiskit.transpiler.passes.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule","qiskit.transpiler.passes.BIPMapping","qiskit.transpiler.passes.routing.BIPMapping","qiskit.transpiler.passes.routing.bip_mapping","qiskit.transpiler.passes.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"),
 "`LinearFunctionsSynthesis(basis)` -> `HighLevelSynthesis` (thin wrapper before). `NoiseAdaptiveLayout` -> `VF2Layout` / `VF2PostLayout`; `BIPMapping` -> external package `qiskit-bip-mapper`. `CrosstalkAdaptiveSchedule` has no replacement (use Qiskit 0.46.x).",
 [N+"1.0/remove-old-noise-passes-7e157023a04f5f16.yaml (upgrade_transpiler)",N+"0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler)"],"class_removal")
# 35 import paths
add("Import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `qiskit.transpiler.passes.scheduling.rzx_templates` were removed in 1.0.","import",
 mods("qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"),
 "Import `RZXCalibrationBuilder`, `RZXCalibrationBuilderNoEcho` and `rzx_templates` directly from `qiskit.transpiler.passes`.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler)"],"alias_removal")
# 36 RZX
add("`RZXCalibrationBuilder` no longer accepts `qubit_channel_mapping` (removed 0.45). 0.23.2 `__init__(instruction_schedule_map, qubit_channel_mapping, verbose, target)`; 1.3.2 `(instruction_schedule_map, verbose, target)`.","call",
 [T("qiskit.transpiler.passes.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","__init__"),T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilderNoEcho","__init__"),T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilderNoEcho","__init__")],
 "Remove the `qubit_channel_mapping` argument (the note gives no replacement); note that a positional second argument now binds `verbose`.",
 [N+"0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"],"optional_param_removal")
# 37 PassManager.append/replace
PM=["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager"]
add("The keyword sugar on `PassManager.append`/`replace` (`condition=`, `do_while=`, `max_iteration=`, other flow-controller kwargs) was removed in Qiskit 1.0; the 1.3.2 signatures are `append(passes)` and `replace(index, passes)`.","call",
 members(PM+["qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"],["append","replace"]),
 "Before: `pm.append(my_pass, condition=cond, do_while=dw)` -> After: `from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))`. `max_iteration` has no replacement argument.",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler)"],"optional_param_removal",True,"No evidence-backed argFilter: the break only affects calls passing condition/do_while/max_iteration (keyword or positional max_iteration), which a single filter cannot express; the agent must check each call at repair time.")
# 38 passes()
add("`PassManager.passes` and `StagedPassManager.passes` (list-of-dict description of passes) were removed in 1.0.","reference",
 members(PM+["qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"],["passes"],False),
 "Before: `pm.passes()` -> After: `pm.to_flow_controller().tasks` (tuple of linearised base tasks).",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler)"],"method_removal")
# 39 flow controllers
add("`FlowController`, `FencedObject`/`FencedPropertySet`/`FencedDAGCircuit`, `RunningPassManager` and the `.append` method of `ConditionalController`/`DoWhileController`/`FlowControllerLinear` were removed (1.0; flow controllers' iteration since 0.45); `fencedobjs.py` and `runningpassmanager.py` are absent at 1.3.2 and `FlowController` is no longer defined in `qiskit/passmanager/flow_controllers.py`.","reference",
 mods("qiskit.passmanager.flow_controllers.FlowController","qiskit.passmanager.FlowController","qiskit.transpiler.fencedobjs","qiskit.transpiler.runningpassmanager")+
 members(["qiskit.passmanager.ConditionalController","qiskit.passmanager.DoWhileController","qiskit.passmanager.FlowControllerLinear","qiskit.passmanager.flow_controllers.ConditionalController","qiskit.passmanager.flow_controllers.DoWhileController","qiskit.passmanager.flow_controllers.FlowControllerLinear"],["append"],False),
 "Pass the task pipeline when instantiating the controller (`ConditionalController(passes, condition=...)`, `PassManager(controller)`); `RunningPassManager` -> `PassManager.to_flow_controller()`; Fenced objects have no replacement (they were unused protection wrappers).",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler)",N+"0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"],"class_removal")
# 40 tools
add("The `qiskit.tools` package (incl. `jupyter`, `monitor`, `events`/`progressbar`, `visualization`, `parallel_map`) was removed in 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.tools"),
 "Before: `from qiskit.tools import parallel_map` -> After: `from qiskit.utils import parallel_map`; `qiskit.tools.visualization` -> `qiskit.visualization`; `qiskit.tools.jupyter`/`monitor` -> `qiskit_ibm_provider.jupyter` / no equivalent in Qiskit; `progressbar` -> e.g. `tqdm`.",
 [N+"1.0/remove-tools-2d13fc5ec1f45336.yaml (upgrade_misc)",N+"1.0/remove-ibmq-4bb57a04991da9af.yaml (upgrade_misc)"],None)
# 41 test
add("`qiskit.test` (including `qiskit.test.mock`, `QiskitTestCase`) is no longer a public module and was removed in 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.test"),"No replacement is provided; copy any needed test helpers into the client's own test harness. `qiskit.test.mock` imports -> `qiskit.providers.fake_provider` (moved to `qiskit_ibm_runtime.fake_provider`, see the fake provider BC).",
 [N+"1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml (upgrade_misc)",N+"1.0/remove-ibmq-4bb57a04991da9af.yaml (upgrade_misc)"],None)
# 42 fake provider
FP="qiskit.providers.fake_provider."
fake_names="""FakeAlmaden FakeAlmadenV2 FakeArmonk FakeArmonkV2 FakeAthens FakeAthensV2 FakeAuckland FakeBelem FakeBelemV2 FakeBoeblingen FakeBoeblingenV2 FakeBogota FakeBogotaV2 FakeBrooklyn FakeBrooklynV2 FakeBurlington FakeBurlingtonV2 FakeCairo FakeCairoV2 FakeCambridge FakeCambridgeAlternativeBasis FakeCambridgeV2 FakeCasablanca FakeCasablancaV2 FakeEssex FakeEssexV2 FakeGeneva FakeGuadalupe FakeGuadalupeV2 FakeHanoi FakeHanoiV2 FakeJakarta FakeJakartaV2 FakeJohannesburg FakeJohannesburgV2 FakeKolkata FakeKolkataV2 FakeLagos FakeLagosV2 FakeLima FakeLimaV2 FakeLondon FakeLondonV2 FakeManhattan FakeManhattanV2 FakeManila FakeManilaV2 FakeMelbourne FakeMelbourneV2 FakeMontreal FakeMontrealV2 FakeMumbai FakeMumbaiV2 FakeNairobi FakeNairobiV2 FakeOslo FakeOurense FakeOurenseV2 FakeParis FakeParisV2 FakePerth FakePoughkeepsie FakePoughkeepsieV2 FakePrague FakeQuito FakeQuitoV2 FakeRochester FakeRochesterV2 FakeRome FakeRomeV2 FakeRueschlikon FakeSantiago FakeSantiagoV2 FakeSherbrooke FakeSingapore FakeSingaporeV2 FakeSydney FakeSydneyV2 FakeTenerife FakeTokyo FakeToronto FakeTorontoV2 FakeValencia FakeValenciaV2 FakeVigo FakeVigoV2 FakeWashington FakeWashingtonV2 FakeYorktown FakeYorktownV2""".split()
extra="FakeProvider FakeProviderFactory FakeProviderForBackendV2 FakeBackendV2 FakeBackend5QV2 FakeBackendV2LegacyQubitProps FakeBackendSimple FakeQasmSimulator FakeJob FakeQobj FakeMumbaiFractionalCX ConfigurableFakeBackend".split()
add("Most of `qiskit.providers.fake_provider` was removed in Qiskit 1.0 and migrated to `qiskit_ibm_runtime.fake_provider`: `FakeProvider*`, every named fake backend (`FakeVigo`, `FakeSherbrooke`, ... and their `V2` variants, the `backends` package), `FakeBackendV2`, `FakeBackend5QV2`, `FakeBackendSimple`, `FakeQasmSimulator`, `FakeJob`, `FakeQobj`, `ConfigurableFakeBackend`. At 1.3.2 the package only exports FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and GenericBackendV2.","reference",
 mods(FP+"backends",FP+"fake_provider",FP+"fake_backend_v2",FP+"fake_job",FP+"fake_qobj",FP+"fake_qasm_simulator",FP+"fake_mumbai_v2",FP+"utils.configurable_backend")+[T(FP+n) for n in fake_names+extra],
 "Before: `from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke` -> After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke`. `FakeBackend5QV2()` -> `GenericBackendV2(num_qubits=5)` (generates generic properties, results differ).",
 [N+"1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml (upgrade_providers)",N+"1.0/remove-configfake-c009f3d28b4fa12b.yaml (upgrade_providers)",N+"0.24/rename-fake-backends-b08f8a66bc19088b.yaml"],None,True,"Whether every individual fake backend name exists in qiskit_ibm_runtime.fake_provider cannot be verified from this repository; the note states the import path replacement generally. Pulse simulation with fake backends is no longer supported.")
# 43 pulse
PL="qiskit.pulse.library."
add("Removed in Qiskit 1.0 from `qiskit.pulse`: the discrete pulse library (`qiskit.pulse.library.discrete` and the lowercase functions `constant`, `zero`, `square`, `sawtooth`, `triangle`, `cos`, `sin`, `gaussian`, `gaussian_deriv`, `sech`, `sech_deriv`, `gaussian_square`, `drag`), `ParametricPulse`, and the `Call` instruction; all absent at 1.3.2.","reference",
 mods(PL+"discrete",PL+"parametric_pulses",PL+"ParametricPulse","qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call","qiskit.pulse.Call")+[T(PL+n) for n in "constant zero square sawtooth triangle cos sin gaussian gaussian_deriv sech sech_deriv gaussian_square drag".split()],
 "Discrete pulses -> the `SymbolicPulse` counterpart (e.g. `gaussian(...)` waveform -> `pulse.Gaussian(duration, amp, sigma)`); `ParametricPulse` -> `SymbolicPulse`; `Call` has no replacement (call a `ScheduleBlock` via `pulse.call`, which creates a `Reference`).",
 [N+"1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml (upgrade_pulse)",N+"1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml (upgrade_pulse)",N+"1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml (upgrade_pulse)"],None,True,"The note for discrete pulses defers to the 0.46 release notes for the per-function SymbolicPulse mapping; not mirrored in this repository.")
PB="qiskit.pulse.builder."
add("Pulse builder functions that inject circuits/gates were removed in 1.0: `call_gate`, `cx`, `u1`, `u2`, `u3`, `x`, `active_transpiler_settings`, `active_circuit_scheduler_settings`, `transpiler_settings`, `circuit_scheduler_settings`; the `default_transpiler_settings` and `default_circuit_scheduler_settings` arguments of `pulse.build` were removed too (old `build` had them; 1.3.2 `build(backend, schedule, name, default_alignment)`).","reference",
 [T(PB+n) for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()]+[T("qiskit.pulse."+n) for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()]+[T("qiskit.pulse.builder.build"),T("qiskit.pulse.build")],
 "Build the schedule from a full schedule context: `sched = schedule(qc, backend)` or `backend.defaults().instruction_schedule_map.get('x', (0,))` / `backend.target['x'][(0,)].calibration`, then `with pulse.build(backend) as s: pulse.call(sched)`.",
 [N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (upgrade)"],None)
add("`to_dict` of `AlignmentKind`, `AlignEquispaced` and `AlignFunc`, the public conversion methods of `InstructionToQobjConverter`/`QobjToInstructionConverter` (`convert_acquire`, `convert_bundled_acquires`, `convert_set_frequency`, ..., `bind_pulse`, `convert_parametric`, `convert_snapshot`) were removed (0.45 / 1.0).","reference",
 members(["qiskit.pulse.transforms.AlignmentKind","qiskit.pulse.transforms.AlignEquispaced","qiskit.pulse.transforms.AlignFunc","qiskit.pulse.transforms.alignments.AlignmentKind","qiskit.pulse.transforms.alignments.AlignEquispaced","qiskit.pulse.transforms.alignments.AlignFunc"],["to_dict"])+
 members(["qiskit.qobj.converters.InstructionToQobjConverter","qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"],"convert_acquire convert_bundled_acquires convert_set_frequency convert_shift_frequency convert_set_phase convert_shift_phase convert_delay convert_play convert_snapshot".split())+
 members(["qiskit.qobj.converters.QobjToInstructionConverter","qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"],"convert_acquire convert_set_phase convert_shift_phase convert_set_frequency convert_shift_frequency convert_delay bind_pulse convert_parametric convert_snapshot".split()),
 "Call the converter instance as a function (`converter(shift, instruction)`) instead of the removed per-type public methods; `to_dict` has no replacement.",
 [N+"1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml (upgrade_pulse)",N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"method_removal")
# 44 visualization
VZ="qiskit.visualization."
add("`rho` argument of `plot_state_hinton`, `plot_bloch_multivector`, `plot_state_city`, `plot_state_paulivec`, `plot_state_qsphere` was removed (0.45); the argument is now `state` (e.g. 1.3.2 `plot_state_hinton(state, title='', ...)`).","call",
 [T(VZ+n) for n in "plot_state_hinton plot_bloch_multivector plot_state_city plot_state_paulivec plot_state_qsphere".split()]+[T(VZ+"state_visualization."+n) for n in "plot_state_hinton plot_bloch_multivector plot_state_city plot_state_paulivec plot_state_qsphere".split()],
 "Before: `plot_state_city(rho=state)` -> After: `plot_state_city(state=state)` (or pass it positionally).",
 [N+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],"optional_param_removal",argf={"keywords":["rho"]})
add("Removed from `qiskit.visualization` in 0.45/1.0: `qiskit.visualization.qcstyle`, the legacy pulse drawer (`qiskit.visualization.pulse`, `SchedStyle`, `PulseStyle`, `interp1d`, `step_wise`, `linear`, `cubic_spline`), `state_visualization.num_to_latex_ket`, `numbers_to_latex_terms`, and the `QiskitTimelineStyle` key `link_interval_dt`.","reference",
 mods(VZ+"qcstyle",VZ+"pulse",VZ+"PulseStyle",VZ+"SchedStyle",VZ+"step_wise",VZ+"linear",VZ+"cubic_spline",VZ+"interpolation",VZ+"state_visualization.num_to_latex_ket",VZ+"state_visualization.numbers_to_latex_terms"),
 "`qiskit.visualization.qcstyle` -> `qiskit.visualization.circuit.qcstyle`; legacy pulse drawer -> `qiskit.visualization.pulse_drawer`; `num_to_latex_ket`/`numbers_to_latex_terms` -> Sympy `nsimplify` and `latex`; timeline style key `link_interval_dt` -> `link_interval_percent`.",
 [N+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (upgrade_visualization)",N+"1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml (upgrade_visualization)",N+"1.0/fix_11143-d32a262538873a9d.yaml (upgrade_visualization)",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_visualization)"],None)
add("`plot_histogram` no longer accepts a `QuasiDistribution`, `ProbDistribution` or distribution dict via `data` (removed 1.0; 1.3.2 signature `plot_histogram(data, figsize, color, number_to_keep, sort, target_string, legend, bar_labels, title, ax, filename)`).","call",
 [T(VZ+"plot_histogram"),T(VZ+"counts_visualization.plot_histogram")],
 "Before: `plot_histogram(prob_distribution)` -> After: `plot_distribution(prob_distribution)` (from `qiskit.visualization`).",
 [N+"1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml (upgrade_visualization)"],None)
add("`plot_gate_map`, `plot_coupling_map`, `plot_error_map` and `plot_circuit_layout` now require the external `graphviz` binaries to be installed (0.45).","call",
 [T(VZ+n) for n in "plot_gate_map plot_coupling_map plot_error_map plot_circuit_layout".split()],
 "Install graphviz (https://graphviz.org/download/) in the runtime environment.",
 [N+"0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"],None)
# 45 qpy
add("The module `qiskit.circuit.qpy_serialization` was removed in 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.circuit.qpy_serialization"),
 "Before: `from qiskit.circuit.qpy_serialization import dump, load` -> After: `from qiskit import qpy; qpy.dump(...)`, `qpy.load(...)`.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_qpy)"],None)
add("The `circuits` keyword alias of `qpy.dump` was removed (0.45): 0.23.2 has `@deprecate_arguments({\"circuits\": \"programs\"}) def dump(programs, file_obj, metadata_serializer)`, 1.3.2 has no such alias.","call",
 [T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
 "Before: `qpy.dump(circuits=qc, file_obj=f)` -> After: `qpy.dump(programs=qc, file_obj=f)`.",
 [N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"optional_param_removal",argf={"keywords":["circuits"]})
add("The default QPY format version emitted by `qpy.dump` increased from 8 (0.25) through 11 (1.0) to 13 (1.3.0); payloads written with defaults at 1.3.2 can only be loaded by Qiskit >= 1.3.0. 0.23.2 `dump` has no `version` argument; 1.3.2 has `version=common.QPY_VERSION`.","call",
 [T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
 "If another reader runs an older Qiskit, pass `version=<older QPY version>` to `qpy.dump` (see the qpy_compatibility table).",
 [N+"1.3/add-qpy-v13-3b22ae33045af6c1.yaml (upgrade_qpy)",N+"1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml (upgrade_qpy)",N+"0.25/qpy-layout-927ab34f2b47f4aa.yaml"],None)
