import json
bcs = []
def T(fqn, member=None, unc=None):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(unc)
    return d
def add(desc, ref, bc_type, typ, targets=None, adapt="", info="", filters=None, modules=None):
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    if modules:
        co["moduleName"] = modules
    bcs.append({"Id": len(bcs), "Reference": ref, "BC_description": desc, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfo": info, "RequireInfoFlag": bool(info)})
N = "releasenotes/notes/"   # reno notes were deleted from the 1.0.2 tree for some; the adding commit is cited
def mod(*names): return [T(n) for n in names]

# ---- module / package removals
add("Qiskit 1.0.0 removed the `qiskit.algorithms` module (deprecated since 0.44). Present at 0.45.2 (qiskit/algorithms), absent at 1.0.2.",
    [N+"1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", "commit 7ef954744 (#11086)"], "alias_removal", "reference", mod("qiskit.algorithms"),
    "Before: from qiskit.algorithms import VQE  ->  After: pip install qiskit-algorithms; from qiskit_algorithms import VQE. The note says the primitive-based algorithms migrated to the standalone `qiskit_algorithms` package; per-class mapping and API differences (e.g. removed pre-primitive algorithms) are not given in the sources read.",
    "Release note gives only the package name qiskit_algorithms; exact per-class mapping not verified (qiskit_algorithms is not in the library clone).")
add("Qiskit 1.0.0 removed the `qiskit.opflow` module (deprecated since 0.44/terra 0.24) together with `qiskit.utils.QuantumInstance` and the legacy execution utils.",
    [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", "commit 20839da71 (#11111)", "https://qisk.it/opflow_migration"], "alias_removal", "reference", mod("qiskit.opflow"),
    "Migrate per the Opflow Migration Guide (https://qisk.it/opflow_migration) referenced by the release note; typically operators move to qiskit.quantum_info (SparsePauliOp, Operator).",
    "Concrete Before->After mapping lives in the external Opflow migration guide, which was not fetched or verified here.")
add("Qiskit 1.0.0 removed `qiskit.utils.QuantumInstance` and the modules backend_utils, mitigation, measurement_error_mitigation and run_circuits from qiskit.utils, plus helpers used only by algorithms/opflow (arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals). All present at 0.45.2 and absent at 1.0.2.",
    [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", N+"1.0/remove-algorithm-utils-707648b69af439dc.yaml", "commits 20839da71, 7f809a9ff, ba5a1a62f"], "alias_removal", "reference",
    mod("qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits",
        "qiskit.utils.algorithm_globals","qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation",
        "qiskit.utils.has_ibmq","qiskit.utils.has_aer","qiskit.utils.summarize_circuits","qiskit.utils.get_entangler_map","qiskit.utils.validate_entangler_map","qiskit.utils.name_args"),
    "QuantumInstance -> use primitives (https://qisk.it/qi_migration). algorithm_globals and the validation utils -> `qiskit_algorithms.utils` (note: 'They can be found in the new package under qiskit_algorithms.utils'). No replacement is named for the other helpers.",
    "No migration given for arithmetic/circuit_utils/entangler_map/name_unnamed_args/has_ibmq/has_aer helpers; QuantumInstance migration is in an external guide not fetched.")
add("`qiskit.execute` / `qiskit.execute_function.execute` removed in 1.0.0 (was exported from `qiskit/__init__.py` at 0.45.2).",
    [N+"1.0/remove-execute-699e9aca1662c174.yaml", "commit 1a027ac3a (#11565)"], "method_removal", "reference",
    mod("qiskit.execute","qiskit.execute_function"),
    "Before: from qiskit import execute; job = execute(circuit, backend)  ->  After: from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)")
add("`qiskit.BasicAer` and the `qiskit.providers.basicaer` module were removed in 1.0.0 and replaced by `qiskit.providers.basic_provider` (BasicProvider, BasicSimulator) and `qiskit.quantum_info`.",
    [N+"1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", "commit 377344481 (#11422)"], "alias_removal", "reference",
    mod("qiskit.BasicAer","qiskit.providers.basicaer"),
    "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')  ->  After: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator'). Statevector simulator -> qiskit.quantum_info.Statevector(qc) (after qc.remove_final_measurements()); unitary simulator -> qiskit.quantum_info.Operator(qc).data. Names: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.")
add("`qiskit.Aer`, the `qiskit.providers.aer` import redirect and `qiskit.IBMQ` were removed in 1.0.0 (the `qiskit.providers.aer` meta-path hook and the lazy wrappers in qiskit/__init__.py are gone).",
    [N+"remove-aer-hooks-1144714bbbdd0fe8.yaml (commit bfc6b0dee #11442)", "commit 6bcb17b2f (#11513) remove-ibmq-4bb57a04991da9af.yaml"], "alias_removal", "reference",
    mod("qiskit.Aer","qiskit.providers.aer","qiskit.IBMQ"),
    "Before: from qiskit import Aer / from qiskit.providers.aer import AerSimulator  ->  After: from qiskit_aer import Aer / from qiskit_aer import AerSimulator (qiskit-aer must be installed separately). qiskit.IBMQ -> the qiskit-ibm-provider package (see its migration guide).")
add("`qiskit.extensions` module removed in 1.0.0; its gates live in `qiskit.circuit.library`. `SingleQubitUnitary`, `Snapshot` and `ExtensionError` have no direct counterpart.",
    [N+"remove-extensions-ce520ba419c93c58.yaml", "commit 27761bdde (#11488)"], "alias_removal", "reference",
    mod("qiskit.extensions"),
    "Before: from qiskit.extensions import UnitaryGate  ->  After: from qiskit.circuit.library import UnitaryGate (same for DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate; MCGupDiag from qiskit.circuit.library.generalized_gates.mcg_up_diag). SingleQubitUnitary -> library.UnitaryGate; Snapshot -> Qiskit Aer save instructions.")
add("QuantumCircuit methods monkey-patched by `qiskit.extensions` were removed in 1.0.0: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. Verified: `QuantumCircuit.isometry = QuantumCircuit.iso` existed at 0.45.2 and nothing defines them at 1.0.2.",
    [N+"remove-extensions-ce520ba419c93c58.yaml", "commit 27761bdde (#11488)"], "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", m, True) for m in ["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"]],
    "These operations can still be performed by appending the instruction: e.g. Before: qc.diagonal(d, qubits)  ->  After: qc.append(DiagonalGate(d), qubits) (the note says 'appending the appropriate instruction'; exact constructor args per gate are not given).",
    "Release note gives no per-method Before->After code; the library gate classes exist but their argument mapping was not verified.")
add("Duplicate QuantumCircuit gate methods removed in 1.0.0: cnot, toffoli, fredkin, mct, i.",
    [N+"remove-extensions-ce520ba419c93c58.yaml (second entry)", "commit 27761bdde"], "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", m, m != "i") for m in ["cnot","toffoli","fredkin","mct","i"]],
    "qc.cnot -> qc.cx; qc.toffoli -> qc.ccx; qc.fredkin -> qc.cswap; qc.mct -> qc.mcx; qc.i -> qc.id.")
add("`QuantumCircuit.bind_parameters` removed in 1.0.0 (deprecated in 0.45).",
    [N+"remove-bind-parameters-13da38072c28a881.yaml", "commit 238f38a52 (#11434)"], "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit","bind_parameters",True)],
    "Before: qc.bind_parameters(values)  ->  After: qc.assign_parameters(values) (drop-in replacement per the note).")
add("OpenQASM 2 export methods removed in 1.0.0: `QuantumCircuit.qasm()`, `Instruction.qasm()`, `QuantumRegister.qasm()`/`ClassicalRegister.qasm()` (and the BlueprintCircuit/HamiltonianGate/MCX overrides). The legacy OpenQASM 2 parser module `qiskit.qasm` (class `Qasm`, pygments lexers/styles) and `qiskit.converters.ast_to_dag` were removed too.",
    [N+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (commit 2e640b2ba #11308)", N+"deprecate-circuit-qasm-e5bbad027388e3f2.yaml (c4a9f75cf)", N+"rollup-removals-ce8326ea90c0ad99.yaml (4c410ed0b)"], "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit","qasm",True),T("qiskit.circuit.Instruction","qasm",True),T("qiskit.circuit.QuantumRegister","qasm",False),T("qiskit.circuit.ClassicalRegister","qasm",False),
     T("qiskit.qasm"),T("qiskit.converters.ast_to_dag"),T("qiskit.converters.ast_to_dag.ast_to_dag")],
    "Before: qc.qasm()  ->  After: from qiskit import qasm2; qasm2.dumps(qc) (or qasm2.dump(qc, file)). ast_to_dag -> QuantumCircuit.from_qasm_file/from_qasm_str then circuit_to_dag. Register.qasm: no replacement needed. For pygments-highlighted output use the `openqasm-pygments` package.")
add("`QuantumCircuit.header` and `QuantumCircuit.extension_lib` removed in 1.0.0.",
    [N+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", "commit b5c4da338 (#11577)"], "field_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit","header",False),T("qiskit.circuit.QuantumCircuit","extension_lib",False)],
    "No alternative provided by upstream.", "")
add("The whole `qiskit.tools` package was removed in 1.0.0 (tools.visualization, tools.events/progressbar, tools.jupyter, tools.monitor, tools.parallel_map, tools.qi...).",
    [N+"remove-tools-2d13fc5ec1f45336.yaml", N+"remove-ibmq-4bb57a04991da9af.yaml", "commit 109d6771f (#11515)"], "alias_removal", "reference",
    mod("qiskit.tools"),
    "qiskit.tools.parallel_map -> qiskit.utils.parallel_map; qiskit.tools.visualization -> qiskit.visualization; qiskit.tools.events/progressbar -> use e.g. tqdm; qiskit.tools.jupyter and qiskit.tools.monitor have no replacement (see qiskit_ibm_provider.jupyter for similar functionality).")
add("`qiskit.test` is no longer public (removed in 1.0.0); `qiskit.test.mock` shim also gone.",
    [N+"remove-qiskit-test-8f3f43ed2a185f2f.yaml", N+"1.0/remove_qiskit_test-84bee228d8d768df.yaml", "commits 75c30e2d2, e0b435ec1"], "alias_removal", "reference",
    mod("qiskit.test"),
    "No alternative provided; write own test harness. qiskit.test.mock -> qiskit.providers.fake_provider (now partly in qiskit_ibm_runtime.fake_provider).")
add("`qiskit.quantum_info.synthesis` module removed in 1.0.0. OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose (and qs_decomposition) moved to `qiskit.synthesis`; they are no longer exported from `qiskit.quantum_info` (verified in qiskit/quantum_info/__init__.py). `cnot_rxx_decompose`, `decompose_clifford`, `decompose_cnotdihedral` removed. Quaternion stays in qiskit.quantum_info.",
    [N+"remove_qinfo_synthesis-1917c7ccfcc62180.yaml", "commits 53581108f (#11592), 8887f4436"], "alias_removal", "reference",
    mod("qiskit.quantum_info.synthesis","qiskit.quantum_info.OneQubitEulerDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer","qiskit.quantum_info.XXDecomposer","qiskit.quantum_info.two_qubit_cnot_decompose"),
    "Before: from qiskit.quantum_info import OneQubitEulerDecomposer  ->  After: from qiskit.synthesis import OneQubitEulerDecomposer (likewise TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, qs_decomposition). decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full. cnot_rxx_decompose: no replacement stated.")
add("`qiskit.transpiler.synthesis` module removed in 1.0.0.",
    [N+"remove-transpiler-synthesis-3efbd076905ed141.yaml", "commit 1c20b8420 (#11570)"], "alias_removal", "reference",
    mod("qiskit.transpiler.synthesis"),
    "qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin); graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh.")
add("Provider-specific fake backends and fake-provider helpers removed from `qiskit.providers.fake_provider` in 1.0.0: FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeBackendV2LegacyQubitProps, FakeBackendSimple, FakeMumbaiFractionalCX, FakeQasmSimulator, FakeJob, FakeQobj and every named fake device (FakeSherbrooke, FakeManila, FakeVigoV2, ...). Only Fake1Q, FakeOpenPulse2Q/3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and GenericBackendV2 remain (verified from fake_provider/__init__.py at both tags).",
    [N+"remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "commit 84f0d9bf7 (#11376)"], "alias_removal", "reference",
    mod("qiskit.providers.fake_provider.backends","qiskit.providers.fake_provider.fake_provider","qiskit.providers.fake_provider.fake_backend_v2","qiskit.providers.fake_provider.fake_mumbai_v2","qiskit.providers.fake_provider.fake_qasm_simulator","qiskit.providers.fake_provider.fake_job","qiskit.providers.fake_provider.fake_qobj")
    + mod(*["qiskit.providers.fake_provider."+n for n in "FakeProvider FakeProviderForBackendV2 FakeProviderFactory FakeBackendV2 FakeBackend5QV2 FakeMumbaiFractionalCX FakeQasmSimulator FakeJob FakeQobj".split()])
    + mod(*["qiskit.providers.fake_provider."+n for n in "FakeAlmadenV2 FakeArmonkV2 FakeAthensV2 FakeAuckland FakeBelemV2 FakeBoeblingenV2 FakeBogotaV2 FakeBrooklynV2 FakeBurlingtonV2 FakeCairoV2 FakeCambridgeV2 FakeCasablancaV2 FakeEssexV2 FakeGeneva FakeGuadalupeV2 FakeHanoiV2 FakeJakartaV2 FakeJohannesburgV2 FakeKolkataV2 FakeLagosV2 FakeLimaV2 FakeLondonV2 FakeManhattanV2 FakeManilaV2 FakeMelbourneV2 FakeMontrealV2 FakeMumbaiV2 FakeNairobiV2 FakeOslo FakeOurenseV2 FakeParisV2 FakePerth FakePrague FakePoughkeepsieV2 FakeQuitoV2 FakeRochesterV2 FakeRomeV2 FakeSantiagoV2 FakeSherbrooke FakeSingaporeV2 FakeSydneyV2 FakeTorontoV2 FakeValenciaV2 FakeVigoV2 FakeWashingtonV2 FakeYorktownV2 FakeAlmaden FakeArmonk FakeAthens FakeBelem FakeBoeblingen FakeBogota FakeBrooklyn FakeBurlington FakeCairo FakeCambridge FakeCambridgeAlternativeBasis FakeCasablanca FakeEssex FakeGuadalupe FakeHanoi FakeJakarta FakeJohannesburg FakeKolkata FakeLagos FakeLima FakeLondon FakeManhattan FakeManila FakeMelbourne FakeMontreal FakeMumbai FakeNairobi FakeOurense FakeParis FakePoughkeepsie FakeQuito FakeRochester FakeRome FakeRueschlikon FakeSantiago FakeSingapore FakeSydney FakeTenerife FakeTokyo FakeToronto FakeValencia FakeVigo FakeWashington FakeYorktown".split()]),
    "Before: from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke  ->  After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke. FakeBackend5QV2() -> GenericBackendV2(num_qubits=5) (generates different results).")
add("`ConfigurableFakeBackend` removed in 1.0.0 (qiskit.providers.fake_provider.utils.configurable_backend deleted).",
    [N+"remove-configfake-c009f3d28b4fa12b.yaml", "commit 0139103ff (#11568)"], "class_removal", "reference",
    mod("qiskit.providers.fake_provider.ConfigurableFakeBackend","qiskit.providers.fake_provider.utils.configurable_backend"),
    "Use a suitable FakeBackend (per the note); GenericBackendV2 is the generic replacement introduced in the same release.",
    "Note says only 'a suitable FakeBackend can be used'; exact replacement depends on usage.")
# ---- passmanager / transpiler
add("`Unroller` transpiler pass removed in 1.0.0.",
    [N+"remove-deprecated-unroller-4693330708c681e0.yaml", "commit cfb13c98b (#11581)"], "class_removal", "reference",
    mod("qiskit.transpiler.passes.Unroller","qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller"),
    "Before: Unroller(basis_gates)  ->  After: PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) with std_eqlib = StandardEquivalenceLibrary (from qiskit.circuit.library.standard_gates.equivalence_library). Argument signatures differ.")
add("`NoiseAdaptiveLayout`, `CrosstalkAdaptiveSchedule` removed in 1.0.0, along with the 'noise_adaptive' layout_method plugin.",
    [N+"remove-old-noise-passes-7e157023a04f5f16.yaml", "commit ea4f6be0e (#11400)"], "class_removal", "reference",
    mod("qiskit.transpiler.passes.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.noise_adaptive_layout",
        "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule"),
    "NoiseAdaptiveLayout -> VF2Layout / VF2PostLayout. CrosstalkAdaptiveSchedule has no replacement (use Qiskit 0.46.x if needed). layout_method='noise_adaptive' strings are not locatable by pattern.",
    "The string value layout_method='noise_adaptive' passed to transpile()/generate_preset_pass_manager is also broken but cannot be located by a name pattern.")
add("`LinearFunctionsSynthesis` transpiler pass removed in 1.0.0.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml", "commit 4c410ed0b (#11711)"], "class_removal", "reference",
    mod("qiskit.transpiler.passes.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis"),
    "Use HighLevelSynthesis instead (it was a thin wrapper).")
add("Import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `qiskit.transpiler.passes.scheduling.rzx_templates` removed in 1.0.0.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml", "commit 4c410ed0b"], "alias_removal", "reference",
    mod("qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"),
    "Import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho and rzx_templates directly from qiskit.transpiler.passes.")
add("`PassManager.append`/`replace` (and StagedPassManager equivalents) no longer accept `max_iteration` or flow-controller keyword arguments (condition=, do_while=, ...). Signatures at 0.45.2: `append(passes, max_iteration=None, **flow_controller_conditions)`; at 1.0.2: `append(passes)`.",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1 (#11448)"], "var_keyword_removal", "call",
    [T("qiskit.transpiler.PassManager","append",True),T("qiskit.transpiler.PassManager","replace",False),
     T("qiskit.transpiler.StagedPassManager","append",False),T("qiskit.transpiler.StagedPassManager","replace",False),
     T("qiskit.transpiler.passmanager.PassManager","append",False),T("qiskit.transpiler.passmanager.PassManager","replace",False)],
    "Before: pm.append(my_pass, condition=cond, do_while=dw)  ->  After: from qiskit.passmanager.flow_controllers import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)).",
    "No argFilter written: the set of removed keywords is open-ended (any registered flow-controller condition), so only calls that actually pass extra keywords are affected; judge at repair time.")
add("`PassManager.passes()` / `StagedPassManager.passes()` removed in 1.0.0 (absent from qiskit/transpiler/passmanager.py at 1.0.2).",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1"], "method_removal", "call",
    [T("qiskit.transpiler.PassManager","passes",False),T("qiskit.transpiler.StagedPassManager","passes",False),T("qiskit.transpiler.passmanager.PassManager","passes",False)],
    "Before: pm.passes()  ->  After: pm.to_flow_controller().tasks (returns a tuple of task instances, not a list of dicts).")
add("`append` removed from the builtin flow controllers ConditionalController, DoWhileController and FlowControllerLinear; the task list must be passed at construction.",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1"], "method_removal", "call",
    [T("qiskit.passmanager.flow_controllers."+c,"append",False) for c in ["ConditionalController","DoWhileController","FlowControllerLinear"]],
    "Pass the tasks when instantiating the controller, e.g. DoWhileController([p1, p2], do_while=cond).")
add("Legacy pass-manager classes removed in 1.0.0: `FlowController` (qiskit.passmanager / qiskit.transpiler), `FencedObject`, `FencedPropertySet`, `FencedDAGCircuit`, `RunningPassManager` (modules qiskit.transpiler.fencedobjs and qiskit.transpiler.runningpassmanager deleted).",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml", "commit b8d21aee1"], "class_removal", "reference",
    mod("qiskit.passmanager.flow_controllers.FlowController","qiskit.passmanager.FlowController","qiskit.transpiler.FlowController","qiskit.transpiler.fencedobjs","qiskit.transpiler.runningpassmanager"),
    "Use the explicit controllers ConditionalController/DoWhileController/FlowControllerLinear from qiskit.passmanager.flow_controllers.",
    "The note gives no replacement for FencedObject/FencedPropertySet/FencedDAGCircuit/RunningPassManager (internal machinery).")
add("`qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` removed in 1.0.0.",
    [N+"deprecation-passmanager-0.25-95eb9b45b517370a.yaml", "commit f06b9a477 (#11540)"], "method_removal", "reference",
    mod("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"), "Use get_vf2_limits (same module).")
add("`Target.aquire_alignment` (misspelled) removed in 1.0.0.",
    [N+"deprecate_aquire_alignment-28f64480ed838328.yaml", "commit fc567f088 (#11553)"], "field_removal", "reference",
    [T("qiskit.transpiler.Target","aquire_alignment",True),T("qiskit.transpiler.target.Target","aquire_alignment",True)],
    "Before: target.aquire_alignment  ->  After: target.acquire_alignment")
add("Default of `approximation_degree` in `generate_preset_pass_manager` changed from None to 1.0 (verified in qiskit/transpiler/preset_passmanagers/__init__.py; parameter index 14 at 0.45.2). Unspecified callers get exact (non-approximated) synthesis now.",
    [N+"preset-pass-manager-approximation-degree-503198b1974adf79.yaml", "commit 9dfb66889 (#11695)"], "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.__init__.generate_preset_pass_manager")],
    "To keep the old behaviour pass approximation_degree=None explicitly (the old default value in source).", "",
    filters={"omits":[{"name":"approximation_degree","position":14}]})
add("`backend_compat.convert_to_target` default of `add_delay` changed False -> True.",
    [N+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "commit 828ad4d62"], "default_value_change", "call",
    [T("qiskit.providers.backend_compat.convert_to_target")],
    "To keep old behaviour pass add_delay=False explicitly.", "", filters={"omits":[{"name":"add_delay","position":4}]})
add("`backend_compat.convert_to_target` default of `filter_faulty` changed False -> True.",
    [N+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "commit 828ad4d62"], "default_value_change", "call",
    [T("qiskit.providers.backend_compat.convert_to_target")],
    "To keep old behaviour pass filter_faulty=False explicitly.", "", filters={"omits":[{"name":"filter_faulty","position":5}]})
add("`qiskit.qpy.dump` default `use_symengine` changed False -> True (QPY version 11 default, new `version` keyword added). Verified from qiskit/qpy/interface.py at both tags.",
    [N+"fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml (QPY v11)", "source: qiskit/qpy/interface.py"], "default_value_change", "call",
    [T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
    "To keep the old symengine-less payload pass use_symengine=False explicitly (note: QPY files written with symengine need symengine to be read by older readers).", "",
    filters={"omits":[{"name":"use_symengine","position":3}]})
add("The default Matplotlib circuit drawer style changed to \"iqp\" (was the old default style at 0.45.2) and the module `qiskit.visualization.qcstyle` was removed (now qiskit.visualization.circuit.qcstyle).",
    [N+"iqp-default-1.0-d9335e866ac8fdbc.yaml", "commit 073d49dee (#11536)"], "null", "reference",
    mod("qiskit.visualization.qcstyle"),
    "Import from qiskit.visualization.circuit.qcstyle. For the old look pass style='clifford'.",
    "The visual default change behind circuit_drawer/QuantumCircuit.draw(output='mpl') is not located by a name pattern (no argument filter would be sound).")
bcs[-1]["bc_type"] = "alias_removal"
add("Pulse builder legacy circuit/gate injection removed in 1.0.0: pulse.builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings (also exported from qiskit.pulse); `build()` lost its default_transpiler_settings / default_circuit_scheduler_settings arguments, and `call()` no longer takes a QuantumCircuit.",
    [N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "commit ace6ba6f6 (#11191)"], "method_removal", "reference",
    [T(p+"."+n) for p in ("qiskit.pulse.builder","qiskit.pulse") for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()],
    "Build the schedule from a transpiled circuit first: sched = qiskit.schedule(transpile(qc, backend), backend); with pulse.build(backend) as s: pulse.call(sched). Single-gate schedules: backend.defaults().instruction_schedule_map.get('x', (0,)) (V1) or backend.target['x'][(0,)].calibration (V2).")
for kw in ["default_transpiler_settings","default_circuit_scheduler_settings"]:
    add(f"`qiskit.pulse.build()` argument `{kw}` removed in 1.0.0.",
        [N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "commit ace6ba6f6"], "optional_param_removal", "call",
        [T("qiskit.pulse.builder.build"),T("qiskit.pulse.build")],
        f"Drop the `{kw}` argument; transpile circuits before calling them in the builder.", "", filters={"keywords":[kw]})
add("`qiskit.pulse.instructions.Call` removed in 1.0.0 (also exported as qiskit.pulse.Call).",
    [N+"deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", "commit 0a860fd96 (#11537)"], "class_removal", "reference",
    mod("qiskit.pulse.Call","qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call"), "No alternative pulse instruction is provided.")
add("`ParametricPulse` and the discrete pulse library removed in 1.0.0: `qiskit.pulse.ParametricPulse`, `qiskit.pulse.library.ParametricPulse`, module `qiskit.pulse.library.parametric_pulses`, and the discrete pulse functions (constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag; module qiskit.pulse.library.discrete).",
    [N+"remove-discrete-pulse-library-d7aa098a528161df.yaml", N+"releasenotes/notes/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", "commits f453b11cb (#11277), ac7aca32f (#11024)"], "alias_removal", "reference",
    mod("qiskit.pulse.ParametricPulse","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses","qiskit.pulse.library.discrete")
    + mod(*["qiskit.pulse.library."+n for n in "constant zero square sawtooth triangle cos sin gaussian gaussian_deriv sech sech_deriv gaussian_square drag".split()]),
    "ParametricPulse -> SymbolicPulse. Discrete function -> corresponding SymbolicPulse class with get_waveform(): pulse.gaussian(100,0.5,10) -> pulse.Gaussian(100,0.5,10).get_waveform() (from the 0.46 deprecation note; Sawtooth/Square phase convention differs).")
add("`ScheduleBlock.scoped_parameters()` and `ScheduleBlock.search_parameters()` removed in 1.0.0.",
    [N+"1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "commit 58188defd (#11692)", "https://github.com/Qiskit/qiskit/issues/11654"], "method_removal", "call",
    [T("qiskit.pulse.ScheduleBlock",m,True) for m in ["scoped_parameters","search_parameters"]],
    "Use ScheduleBlock.parameters; iterate ScheduleBlock.references and compare the sub-references' .parameters to see which subroutine a parameter belongs to.")
add("Complex `amp` is rejected (PulseError) by ScalableSymbolicPulse and the Gaussian/GaussianSquare/Drag/Constant pulse constructors since 1.0.0; `angle` now defaults to 0.0 instead of None. Verified in commit 970f1f58f (#11403).",
    ["commit 970f1f58f (#11403)", "source: qiskit/pulse/library/symbolic_pulses.py"], None, "call",
    [T("qiskit.pulse.library.ScalableSymbolicPulse","__init__",False)]+[T("qiskit.pulse.library."+c,"__init__",False) for c in ["Gaussian","GaussianSquare","Drag","Constant"]],
    "Pass a real float amp (magnitude) and a float angle instead of a complex amp: Gaussian(duration, amp=abs(c), sigma=s, angle=cmath.phase(c)) (derived from the old deprecation message 'use a float for amp and a float for angle').",
    "Only calls passing a complex amp break; a filter on the value is impossible, so every constructor call is reported.")
add("`qiskit.visualization.pulse` module (SchedStyle, PulseStyle, EventsOutputChannels, WaveformDrawer, ScheduleDrawer, interp1d, step_wise) removed in 1.0.0.",
    [N+"remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "commit 8c7af8d6c (#11213)"], "alias_removal", "reference",
    mod("qiskit.visualization.pulse"), "Use qiskit.visualization.pulse_drawer.",)
add("`qiskit.visualization.state_visualization.num_to_latex_ket` and `numbers_to_latex_terms` removed in 1.0.0.",
    [N+"fix_11143-d32a262538873a9d.yaml", "commit 98e1cc6af"], "method_removal", "reference",
    mod("qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
    "No direct replacement; the note points to sympy's nsimplify and latex functions for similar functionality.")
add("Pulse qobj converter public methods removed in 1.0.0 (replaced with protected ones called via __call__): InstructionToQobjConverter.convert_acquire/convert_bundled_acquires/convert_set_frequency/convert_shift_frequency/convert_set_phase/convert_shift_phase/convert_delay/convert_play/convert_snapshot and QobjToInstructionConverter.convert_acquire/convert_set_phase/convert_shift_phase/convert_set_frequency/convert_shift_frequency/convert_delay/bind_pulse/convert_parametric/convert_snapshot.",
    [N+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "commit 506098965 (#11410)"], "method_removal", "call",
    [T(p+"."+c,m,True) for p in ("qiskit.qobj.converters","qiskit.qobj.converters.pulse_instruction") for c,ms in (("InstructionToQobjConverter","convert_acquire convert_bundled_acquires convert_set_frequency convert_shift_frequency convert_set_phase convert_shift_phase convert_delay convert_play convert_snapshot"),("QobjToInstructionConverter","convert_acquire convert_set_phase convert_shift_phase convert_set_frequency convert_shift_frequency convert_delay bind_pulse convert_parametric convert_snapshot")) for m in ms.split()],
    "Call the converter instance itself (its __call__ dispatches to the protected methods): converter(instruction) / converter(qobj_instruction).")
# ---- circuit / quantum_info
add("`Bit.register` and `Bit.index` properties removed in 1.0.0 (Qubit/Clbit/AncillaQubit inherit this).",
    [N+"fixes_10744-83e5f33f5db74a22.yaml", "commit 9439c8fb1 (#10996)"], "field_removal", "read",
    [T(c,m,False) for c in ("qiskit.circuit.Bit","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.AncillaQubit") for m in ("register","index")],
    "Before: qubit.index / qubit.register  ->  After: qc.find_bit(qubit).index / qc.find_bit(qubit).registers (find_bit returns the containing registers and index within the circuit).")
add("`Register.name_format` removed in 1.0.0.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml", "commit 4c410ed0b"], "field_removal", "read",
    [T(c,"name_format",False) for c in ("qiskit.circuit.Register","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister")],
    "No restriction on register names remains; the old regex was [a-z][a-zA-Z0-9_]*.")
add("`QuantumCircuit.metadata` can no longer be set to None (TypeError at 1.0.2; at 0.45.2 None was coerced to {} with a DeprecationWarning).",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml", "source: qiskit/circuit/quantumcircuit.py metadata.setter"], None, "write",
    [T("qiskit.circuit.QuantumCircuit","metadata",False)], "Before: qc.metadata = None  ->  After: qc.metadata = {}")
add("`IntegerComparator.num_ancilla_qubits` removed in 1.0.0.",
    [N+"5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "commit 7f6d43794 (#11306)"], "field_removal", "read",
    [T(c,"num_ancilla_qubits",False) for c in ("qiskit.circuit.library.IntegerComparator","qiskit.circuit.library.arithmetic.IntegerComparator","qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator")],
    "Use IntegerComparator.num_ancilla.")
add("`Clifford.__getitem__` / `__setitem__` removed in 1.0.0 (indexing a Clifford).",
    [N+"deprecate_clifford_indexing-5e3500301a696bdc.yaml", "commit 703903799 (#11555)"], "method_removal", "environment", None,
    "Index or iterate through Clifford.tableau instead.",
    "Subscript syntax (cliff[i]) is not expressible as a name pattern, so this is recorded but not locatable.")
bcs[-1]["Changed_object"]["moduleName"] = []
add("`DAGCircuit.apply_operation_back/front` no longer accept `qargs=None` / `cargs=None` (previously warned and coerced to `()`; the None branch is gone from the body at 1.0.2).",
    [N+"remove-dag-none-be220777dc246803.yaml", "commit 81e5ddd3e (#11190)"], None, "call",
    [T("qiskit.dagcircuit.DAGCircuit",m,False) for m in ("apply_operation_back","apply_operation_front")],
    "Pass () instead of None for empty qargs/cargs.",
    "No argFilter: a None literal cannot be expressed by the filter language, all calls on a DAGCircuit are reported.")
add("`qiskit.__qiskit_version__` and `qiskit.version.QiskitVersion` removed in 1.0.0.",
    [N+"__qiskit_version__11305-bcf134513641462b.yaml", "commit b2a1f7544 (#11305)"], "field_removal", "reference",
    mod("qiskit.__qiskit_version__","qiskit.version.QiskitVersion"), "Use qiskit.__version__.")
bcs[-1]["BC_description"] = "`qiskit.__qiskit_version__` and `qiskit.version.QiskitVersion` removed in 1.0.0 (QiskitVersion no longer defined at 1.0.2)."
add("`qiskit.circuit.qpy_serialization` module removed in 1.0.0.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml", "commit 4c410ed0b"], "alias_removal", "reference", mod("qiskit.circuit.qpy_serialization"), "Use qiskit.qpy.")
add("Top-level `qiskit.circuit` lazy exports of Int1, Int2, BooleanFunction, classical_function disabled in 1.0.0.",
    [N+"remove-cfun-toplevel-5d0d58bed83d57ed.yaml", "commit 654a53051 (#11486)"], "alias_removal", "reference",
    mod(*["qiskit.circuit."+n for n in ("Int1","Int2","BooleanFunction","classical_function")]),
    "Import from qiskit.circuit.classicalfunction (requires tweedledum); Int1/Int2 from qiskit.circuit.classicalfunction.types.")
add("Singleton/immutable standard gates and Measure/Reset: attributes label/duration/unit/condition cannot be set on shared instances; types of singleton gates no longer satisfy `type(XGate()) is XGate`. (Introduced in the 0.45 series for gates; Measure/Reset made singleton in 1.0.0 via 741295107.)",
    [N+"singletonize-instructions-78723f68cd0ac03f.yaml", "commit 741295107"], None, "write",
    [T("qiskit.circuit.Measure",m,False) for m in ("label","duration","unit","condition")]+[T("qiskit.circuit.Reset",m,False) for m in ("label","duration","unit","condition")],
    "Create a mutable copy first: m = Measure().to_mutable(); m.label = 'x' (use c_if for condition).",
    "Only Measure/Reset are new in range; standard gates were singleton already at 0.45.2 and are not targeted.")
# ---- primitives
add("`Estimator.run` no longer accepts a `PauliList` as an observable (qiskit.primitives.utils.init_observable raises QiskitError for PauliList at 1.0.2; at 0.45.2 it was converted).",
    [N+"dep-estimator-paulilist-ef2bb2865b66f012.yaml", "commit de7a0b1e9 (#11521)"], None, "call",
    [T("qiskit.primitives.Estimator","run",False),T("qiskit.primitives.BackendEstimator","run",False),T("qiskit.primitives.BaseEstimator","run",False)],
    "Convert first: estimator.run(circuits, SparsePauliOp(pauli_list), ...)",
    "No argFilter: argument type cannot be expressed; every Estimator.run call is reported.")
add("Primitive base-class helper API removed in 1.0.0 (commits 05d958bbe, 60de2972f, 6141d74b3): BaseEstimator.circuits/observables/parameters, BaseSampler.circuits/parameters, the `_validate_*` / `_cross_validate_*` methods, `BasePrimitiveResult` (now private `_BasePrimitiveResult`) and its experiments/num_experiments/decompose helpers. BaseEstimator/BaseSampler are now aliases of the V1 classes.",
    ["commits 05d958bbe (#11052), 60de2972f (#11051), 6141d74b3 (#11576)", N+"dep-primitives-attr-6b4ec9fde34c42e8.yaml (deprecation)"], "field_removal", "reference",
    [T("qiskit.primitives.BaseEstimator",m,True) for m in ("circuits","observables","parameters")]+[T("qiskit.primitives.BaseSampler",m,True) for m in ("circuits","parameters")]
    +[T(c,m,False) for c in ("qiskit.primitives.BaseEstimator","qiskit.primitives.BaseSampler") for m in ("_validate_circuits","_validate_observables","_cross_validate_circuits_observables","_validate_parameter_values","_cross_validate_circuits_parameter_values")]
    +[T("qiskit.primitives.BasePrimitiveResult"),T("qiskit.primitives.base.BasePrimitiveResult"),T("qiskit.primitives.base.base_result.BasePrimitiveResult")],
    "Subclasses that relied on the attributes should initialise them themselves; the validation helpers now exist only as private module functions (qiskit.primitives.base.validation._validate_circuits etc.), so no public replacement exists.",
    "The deprecation note says only that subclasses 'should now manually initialize' the attributes; exact replacement for each removed method and for BasePrimitiveResult was not read from a migration guide.")
add("`PrimitiveJob` now inherits `BasePrimitiveJob` instead of `JobV1`; `PrimitiveJob.submit` and `wait_for_final_state` are deprecated.",
    [N+"update-primitive-job-f5c9b31f68c3ec3d.yaml", "commit 1f8a40f6c (#11552)"], "base_class_removal", "subclass",
    [T("qiskit.primitives.PrimitiveJob"),T("qiskit.primitives.primitive_job.PrimitiveJob")],
    "Do not rely on JobV1 behaviour/isinstance(job, JobV1) for primitive jobs; use BasePrimitiveJob.", "")
# ---- misc
add("Support for extending the `qiskit` and `qiskit.providers` namespaces from external packages removed (qiskit.namespace hooks deleted).",
    [N+"remove-namespace-hooks-995bdb7515a9fe35.yaml", "commit dab572ae5 (#11223)"], "alias_removal", "reference",
    mod("qiskit.namespace"), "Packages extending the Qiskit namespace must use their own standalone namespace.")
add("ENVIRONMENT: Qiskit 1.0 is the single `qiskit` distribution; `qiskit-terra` is gone and an in-place upgrade from 0.x fails (qiskit/__init__.py raises ImportError when qiskit-terra metadata is present). Dependencies that name `qiskit-terra` must name `qiskit`.",
    [N+"terra-nullius-7ef598626d8118c1.yaml", "commit e91947e1b", "source: qiskit/__init__.py"], None, "environment", None,
    "Create a fresh virtual environment and `pip install 'qiskit>=1.0'`; replace qiskit-terra requirements by qiskit.")
add("ENVIRONMENT: dependency changes in 1.0: rustworkx>=0.14.0 (was >=0.13.0), symengine>=0.11 required on every platform (sympy fallback removed), typing-extensions required on all Python versions, psutil and ply no longer dependencies (diff of requirements.txt). Default parallel_map process count may change because psutil CPU detection was removed; use num_processes / QISKIT_NUM_PROCS.",
    [N+"platform-support-f7f693aaf5dec044.yaml", N+"symengine_1-c907ed541eeb9a02.yaml", N+"add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", N+"psutil-dependancy-removed-bf5366f516d92378.yaml", "source: git diff 0.45.2 1.0.2 -- requirements.txt"], None, "environment", None,
    "Install with a resolver that satisfies the new constraints; build symengine from source on platforms without wheels (i686, 32-bit Windows, s390x).")
add("ENVIRONMENT: Rust MSRV for source builds raised to 1.70, macOS wheels need >=10.12.",
    [N+"bump-msrv-f1449061b057cac5.yaml", N+"platform-support-f7f693aaf5dec044.yaml"], None, "environment", None,
    "Only relevant for building from source / old macOS.")
for b in bcs:
    if b["Changed_object"]["type"] == "environment":
        b["Changed_object"].pop("targets", None)
json.dump({"breaking_changes": bcs}, open("bc_final_list.json","w"), indent=1)
print(len(bcs))
