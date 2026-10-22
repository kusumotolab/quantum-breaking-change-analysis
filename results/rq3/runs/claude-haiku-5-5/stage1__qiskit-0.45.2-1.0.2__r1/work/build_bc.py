"""Build the qiskit 0.45.2 -> 1.0.2 breaking-change candidate list (scratch, Stage 1)."""
import json
import os
import sys

WORK = os.path.dirname(os.path.abspath(__file__))
NOTES = "releasenotes/notes/1.0/"


def mem(fqn, member, uncertain):
    return {"fqn": fqn, "member": member, "uncertain": uncertain}


def ent(fqn):
    return {"fqn": fqn, "member": None}


def members(fqns, names, uncertain):
    return [mem(f, n, uncertain) for f in fqns for n in names]


def modules(fqns):
    return [ent(f) for f in fqns]


BCS = []


def add(desc, refs, bc_type, ctype, targets=None, adapt="", req=False, req_info="", argf=None):
    if bc_type in ("null", "environment"):
        bc_type = None  # not one of the 16 categories
    co = {"type": ctype}
    if targets is not None:
        co["targets"] = targets
    if argf:
        co["argFilters"] = argf
    BCS.append({
        "Id": len(BCS),
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": req,
        "RequireInfo": req_info if req else "",
    })


QC = ["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
FAKE = "qiskit.providers.fake_provider"

# --- removed packages / modules -------------------------------------------------
add(
    "qiskit.algorithms package removed (deprecated in 0.44). Its algorithms moved to the standalone "
    "qiskit_algorithms package. 0.45.2 has 161 files under qiskit/algorithms; 1.0.2 has none.",
    [NOTES + "remove-qiskit-algorithms-a43541fe24b72208.yaml"],
    "alias_removal", "import", modules(["qiskit.algorithms"]),
    "from qiskit.algorithms import X -> from qiskit_algorithms import X (pip install qiskit-algorithms).",
    True,
    "qiskit_algorithms is an external package not in the library clone; the note gives the package "
    "only, so each imported name must be confirmed against qiskit-algorithms.",
)
add(
    "qiskit.opflow package removed (deprecated in 0.44). 0.45.2 has 72 files under qiskit/opflow; 1.0.2 has none.",
    [NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml"],
    "alias_removal", "import", modules(["qiskit.opflow"]),
    "Follow the Opflow migration guide cited in the note (https://qisk.it/opflow_migration).",
    True,
    "The migration guide is external and not in the clone; no per-class mapping was verified here.",
)
add(
    "qiskit.extensions module removed (pending deprecation in 0.45, removed in 1.0). Its gates moved to "
    "qiskit.circuit.library; SingleQubitUnitary, Snapshot and ExtensionError were removed.",
    [NOTES + "remove-extensions-ce520ba419c93c58.yaml", "commit 27761bdde (Remove qiskit.extensions #11488)"],
    "alias_removal", "import", modules(["qiskit.extensions"]),
    "from qiskit.extensions import UnitaryGate -> from qiskit.circuit.library import UnitaryGate. "
    "Verified at 1.0.2: UnitaryGate, Initialize, DiagonalGate, HamiltonianGate, Isometry, UCGate, "
    "UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate are exported from qiskit.circuit.library.",
    True,
    "MCGupDiag is not exported from qiskit.circuit.library at 1.0.2 (the note's list is not confirmed for it). "
    "SingleQubitUnitary -> UnitaryGate per the note, but argument mapping is not documented. Snapshot -> Aer "
    "save instructions per the note (Aer is external). ExtensionError has no replacement in the note.",
)
add(
    "qiskit.tools package removed (deprecated in 0.46). Its contents were removed, except parallel_map, which "
    "moved to qiskit.utils.parallel_map. Removed submodules: jupyter, monitor, events, visualization.",
    [NOTES + "remove-tools-2d13fc5ec1f45336.yaml", "commit 109d6771f (Remove qiskit.tools module #11515)"],
    "alias_removal", "import", modules(["qiskit.tools"]),
    "qiskit.tools.parallel_map -> qiskit.utils.parallel_map (verified exported at 1.0.2); "
    "qiskit.tools.visualization -> qiskit.visualization; jupyter -> qiskit_ibm_provider.jupyter (external).",
    True,
    "Replacements for qiskit.tools.jupyter and qiskit.tools.monitor are in external packages; the events "
    "module has no replacement in the note (tqdm is suggested).",
)
add(
    "qiskit.test package removed (no longer public, removed in 1.0). Includes the qiskit.test.mock redirect "
    "removed earlier.",
    [NOTES + "remove-qiskit-test-8f3f43ed2a185f2f.yaml", "commit e0b435ec1 (Remove qiskit.test #10998)",
     "commit 75c30e2d2 (Remove most of qiskit.test #11445)"],
    "alias_removal", "import", modules(["qiskit.test"]),
    "No alternative provided; include the needed helpers in the client's own test harness.",
)
add(
    "qiskit.qasm package (legacy OpenQASM 2 parser) removed. 1.0.2 keeps only the qelib1.inc / stdgates.inc "
    "libraries under qiskit/qasm/libs.",
    [NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],
    "alias_removal", "import", modules(["qiskit.qasm"]),
    "Use qiskit.qasm2 instead: qiskit.qasm2.load / loads / dump / dumps (verified at 1.0.2 in qiskit/qasm2).",
)
add(
    "qiskit.converters.ast_to_dag module removed; its function converted the legacy OpenQASM 2 AST to a DAG.",
    [NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],
    "alias_removal", "import", modules(["qiskit.converters.ast_to_dag"]),
    "QuantumCircuit.from_qasm_str / from_qasm_file, then qiskit.converters.circuit_to_dag (verified at 1.0.2).",
)
add(
    "qiskit.providers.basicaer package removed (deprecated in 0.46). Replaced by qiskit.providers.basic_provider; "
    "the provider is no longer a global instance.",
    [NOTES + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],
    "alias_removal", "import", modules(["qiskit.providers.basicaer"]),
    "from qiskit.providers.basicaer import BasicAer -> from qiskit.providers.basic_provider import BasicProvider "
    "(verified at 1.0.2: BasicProvider, BasicProviderJob, BasicSimulator). Instantiate the provider manually; "
    "BasicAerProvider -> BasicProvider, QasmSimulatorPy -> BasicSimulator (per the note's table).",
)
add(
    "qiskit.BasicAer global attribute removed (deprecated in 0.46).",
    [NOTES + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],
    "alias_removal", "reference", [ent("qiskit.BasicAer")],
    "from qiskit import BasicAer -> from qiskit.providers.basic_provider import BasicProvider; "
    "BasicProvider().get_backend('basic_simulator').",
)
add(
    "qiskit.Aer object removed and the qiskit.providers.aer import redirect removed (both deprecated in 0.46).",
    [NOTES + "remove-aer-hooks-1144714bbbdd0fe8.yaml", "commit bfc6b0dee (Remove Aer and imports from qiskit.providers.aer #11442)"],
    "alias_removal", "reference", [ent("qiskit.Aer"), ent("qiskit.providers.aer")],
    "from qiskit import Aer / from qiskit.providers.aer import ... -> from qiskit_aer import Aer (drop-in per the note).",
)
add(
    "qiskit.IBMQ object removed (deprecated in 0.40; qiskit-ibmq-provider retired).",
    [NOTES + "remove-ibmq-4bb57a04991da9af.yaml"],
    "alias_removal", "reference", [ent("qiskit.IBMQ")],
    "Migrate to qiskit-ibm-provider (the note links a migration guide, which is external to the clone).",
    True,
    "The qiskit-ibm-provider migration guide is external; no per-call mapping was verified.",
)
add(
    "qiskit.__qiskit_version__ and qiskit.version.QiskitVersion removed (deprecated in 0.44).",
    [NOTES + "__qiskit_version__11305-bcf134513641462b.yaml", "commit (0.45.2 qiskit/__init__.py: __qiskit_version__ = QiskitVersion())"],
    "alias_removal", "reference",
    [ent("qiskit.__qiskit_version__"), mem("qiskit.version", "QiskitVersion", False)],
    "qiskit.__qiskit_version__ -> qiskit.__version__ (verified: 1.0.2 __init__ exposes __version__ from .version).",
)
add(
    "qiskit.execute_function module and the qiskit.execute function removed (execute deprecated before 1.0).",
    [NOTES + "remove-execute-699e9aca1662c174.yaml", "commit 1a027ac3a (Remove execute() function #11565)"],
    "method_removal", "reference", [ent("qiskit.execute"), ent("qiskit.execute_function")],
    "job = execute(circuit, backend) -> new_circuit = transpile(circuit, backend); job = backend.run(new_circuit). "
    "For a Sampler-style call use qiskit.primitives.BackendSampler(backend) (verified exported at 1.0.2).",
)
add(
    "qiskit.circuit.qpy_serialization module removed (deprecated in 0.40).",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
    "alias_removal", "import", modules(["qiskit.circuit.qpy_serialization"]),
    "Use qiskit.qpy (the note's replacement).",
)
add(
    "qiskit.utils helper modules removed: quantum_instance (QuantumInstance), backend_utils, algorithm_globals, "
    "circuit_utils, entangler_map, name_unnamed_args, mitigation, measurement_error_mitigation, run_circuits.",
    [NOTES + "remove-algorithm-utils-707648b69af439dc.yaml", NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml"],
    "alias_removal", "import",
    modules([f"qiskit.utils.{m}" for m in ["quantum_instance", "backend_utils", "algorithm_globals",
                                           "circuit_utils", "entangler_map", "name_unnamed_args",
                                           "mitigation", "measurement_error_mitigation", "run_circuits"]]),
    "Algorithm utilities -> qiskit_algorithms.utils (per the note). QuantumInstance -> qiskit.primitives "
    "(per the note, which links an external migration guide).",
    True,
    "The new locations for the algorithm utilities are in the external qiskit_algorithms package, and the "
    "QuantumInstance migration guide is external. Names are confirmed removed at 1.0.2 (utils/__init__ no longer imports them).",
)
add(
    "Names re-exported by qiskit.utils at 0.45.2 are gone at 1.0.2: QuantumInstance, algorithm_globals, "
    "has_ibmq, has_aer, summarize_circuits, get_entangler_map, validate_entangler_map, name_args.",
    [NOTES + "remove-algorithm-utils-707648b69af439dc.yaml", "library: qiskit/utils/__init__.py at 0.45.2 vs 1.0.2"],
    "alias_removal", "reference",
    [ent("qiskit.utils.QuantumInstance"), ent("qiskit.utils.algorithm_globals"), ent("qiskit.utils.has_ibmq"),
     ent("qiskit.utils.has_aer"), ent("qiskit.utils.summarize_circuits"), ent("qiskit.utils.get_entangler_map"),
     ent("qiskit.utils.validate_entangler_map"), ent("qiskit.utils.name_args")],
    "See the algorithm-utils and QuantumInstance notes; there is no direct drop-in for these names in the clone.",
    True,
    "No replacement for has_ibmq/has_aer or QuantumInstance is documented in the clone; depends on how the client uses them.",
)
add(
    "qiskit.visualization.pulse package removed (legacy pulse drawer: interpolation, matplotlib, qcstyle).",
    [NOTES + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "commit fefa722ae (Remove visualization code deprecated in 0.22 #10989)"],
    "alias_removal", "import", modules(["qiskit.visualization.pulse"]),
    "Use the new interface qiskit.visualization.pulse_drawer (verified exported at 1.0.2 from pulse_v2).",
)
add(
    "qiskit.visualization.PulseStyle and qiskit.visualization.SchedStyle exports removed.",
    [NOTES + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "library: qiskit/visualization/__init__.py at 0.45.2 lines 288-289"],
    "class_removal", "reference", [ent("qiskit.visualization.PulseStyle"), ent("qiskit.visualization.SchedStyle")],
    "Use qiskit.visualization.pulse_drawer for pulse drawing (per the note).",
)
add(
    "qiskit.visualization.step_wise, linear and cubic_spline exports removed (they came from the legacy pulse interpolation module).",
    ["library: qiskit/visualization/__init__.py at 0.45.2 lines 288-289; qiskit/visualization/pulse/interpolation.py"],
    "method_removal", "reference",
    [ent("qiskit.visualization.step_wise"), ent("qiskit.visualization.linear"), ent("qiskit.visualization.cubic_spline")],
    "",
    True,
    "No replacement is documented in the note; the legacy interpolation module is removed and the note does not name a successor.",
)
add(
    "qiskit.pulse.library.discrete module removed (discrete pulses deprecated in 0.46).",
    [NOTES + "remove-discrete-pulse-library-d7aa098a528161df.yaml"],
    "alias_removal", "import", modules(["qiskit.pulse.library.discrete"]),
    "Use the SymbolicPulse counterpart of each removed pulse (per the note).",
    True,
    "The note refers to the Qiskit 0.46 release notes for the exact counterparts; those are not in the clone.",
)
add(
    "qiskit.circuit top-level exports Int1, Int2, BooleanFunction and classical_function removed (importing them "
    "from qiskit.circuit is disabled); they must come from qiskit.circuit.classicalfunction.",
    [NOTES + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml"],
    "alias_removal", "reference",
    [ent("qiskit.circuit.Int1"), ent("qiskit.circuit.Int2"), ent("qiskit.circuit.BooleanFunction"),
     ent("qiskit.circuit.classical_function")],
    "from qiskit.circuit import Int1 -> from qiskit.circuit.classicalfunction import Int1 (requires the tweedledum package, per the note).",
)

# --- transpiler / synthesis -----------------------------------------------------
add(
    "qiskit.transpiler.synthesis package removed. aqc moved to qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin to "
    "qiskit.transpiler.passes.synthesis); graysynth -> synth_cnot_phase_aam; cnot_synth -> synth_cnot_count_full_pmh.",
    [NOTES + "remove-transpiler-synthesis-3efbd076905ed141.yaml", "commit 1c20b8420 (Remove qiskit.transpiler.synthesis #11570)"],
    "alias_removal", "import", modules(["qiskit.transpiler.synthesis"]),
    "qiskit.transpiler.synthesis.graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> "
    "qiskit.synthesis.synth_cnot_count_full_pmh (both verified at 1.0.2); AQCSynthesisPlugin -> "
    "qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin (verified).",
)
add(
    "qiskit.quantum_info.synthesis package removed (deprecated in 0.46). Its decomposers moved to qiskit.synthesis; "
    "decompose_clifford and decompose_cnotdihedral removed (deprecated earlier); cnot_rxx_decompose removed.",
    [NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml", NOTES + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",
     "commit 53581108f (Remove qiskit.quantum_info.synthesis #11592)"],
    "alias_removal", "import", modules(["qiskit.quantum_info.synthesis"]),
    "OneQubitEulerDecomposer -> qiskit.synthesis.one_qubit; TwoQubitBasisDecomposer, XXDecomposer, "
    "two_qubit_cnot_decompose -> qiskit.synthesis.two_qubit (the note's path 'two_qubits' does not exist; the "
    "real package is qiskit.synthesis.two_qubit, verified); decompose_clifford -> synth_clifford_full; "
    "decompose_cnotdihedral -> synth_cnotdihedral_full (both verified at 1.0.2).",
    True,
    "cnot_rxx_decompose has no replacement in the clone; the note's module path was corrected to qiskit.synthesis.two_qubit.",
)
add(
    "Top-level quantum_info exports OneQubitEulerDecomposer, TwoQubitBasisDecomposer and XXDecomposer removed "
    "(0.45.2 re-exported them from quantum_info.synthesis).",
    [NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml", "library: qiskit/quantum_info/__init__.py at 0.45.2 lines 114-170"],
    "class_removal", "reference",
    [ent("qiskit.quantum_info.OneQubitEulerDecomposer"), ent("qiskit.quantum_info.TwoQubitBasisDecomposer"),
     ent("qiskit.quantum_info.XXDecomposer")],
    "Import from qiskit.synthesis.one_qubit / qiskit.synthesis.two_qubit instead (the classes are defined there at 1.0.2).",
)
add(
    "transpiler passes removed: Unroller (class), via qiskit.transpiler.passes; its entry is gone and the "
    "class was deprecated in 0.45.",
    [NOTES + "remove-deprecated-unroller-4693330708c681e0.yaml", "commit 47dc6f289 (Remove Unroller entry-point registration #11684)"],
    "class_removal", "reference",
    [ent("qiskit.transpiler.passes.Unroller"), ent("qiskit.transpiler.passes.basis.unroller.Unroller")],
    "Replace with the BasisTranslator and UnrollCustomDefinitions passes (per the note): "
    "PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) with "
    "std_eqlib = qiskit.circuit.library.standard_gates.equivalence_library.StandardEquivalenceLibrary.",
)
add(
    "transpiler pass LinearFunctionsSynthesis removed (deprecated in 0.40; a thin wrapper around HighLevelSynthesis).",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
    "class_removal", "reference",
    [ent("qiskit.transpiler.passes.LinearFunctionsSynthesis"),
     ent("qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis")],
    "Use HighLevelSynthesis (per the note).",
    True,
    "The argument mapping from LinearFunctionsSynthesis to HighLevelSynthesis is not documented in the note.",
)
add(
    "transpiler passes NoiseAdaptiveLayout removed (deprecated in 0.46); the 'noise_adaptive' layout_method plugin "
    "was removed with it.",
    [NOTES + "remove-old-noise-passes-7e157023a04f5f16.yaml"],
    "class_removal", "reference",
    [ent("qiskit.transpiler.passes.NoiseAdaptiveLayout"),
     ent("qiskit.transpiler.passes.layout.noise_adaptive_layout.NoiseAdaptiveLayout")],
    "The note says the pass is largely superseded by VF2Layout and VF2PostLayout.",
    True,
    "The note does not give an exact migration; layout_method='noise_adaptive' callers must be changed by hand.",
)
add(
    "transpiler pass CrosstalkAdaptiveSchedule removed (deprecated in 0.46). It depended on custom BackendProperties "
    "fields that no backend sets.",
    [NOTES + "remove-old-noise-passes-7e157023a04f5f16.yaml"],
    "class_removal", "reference",
    [ent("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"),
     ent("qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule.CrosstalkAdaptiveSchedule")],
    "No replacement; the note says the 0.46.x version can be used by those who depend on it.",
    True,
    "No replacement is provided in 1.0.2; the note only points to the 0.46.x version.",
)
add(
    "transpiler scheduling import paths removed: calibration_creators (RZXCalibrationBuilder) and rzx_templates.",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
    "alias_removal", "import",
    modules(["qiskit.transpiler.passes.scheduling.calibration_creators",
             "qiskit.transpiler.passes.scheduling.rzx_templates"]),
    "from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder -> "
    "from qiskit.transpiler.passes import RZXCalibrationBuilder; rzx_templates -> from qiskit.transpiler.passes import rzx_templates "
    "(verified at 1.0.2).",
)
add(
    "transpiler.Target.aquire_alignment deprecated alias removed; use acquire_alignment.",
    [NOTES + "deprecate_aquire_alignment-28f64480ed838328.yaml", "commit fc567f088 (remove deprecated aquire alignment #11553)"],
    "field_removal", "reference",
    [mem("qiskit.transpiler.Target", "aquire_alignment", True),
     mem("qiskit.transpiler.target.Target", "aquire_alignment", True)],
    "target.aquire_alignment -> target.acquire_alignment (getter and setter).",
)
add(
    "qiskit.transpiler.PassManager.passes removed; the pass list is read from the flow controller instead.",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
    "method_removal", "reference",
    [mem("qiskit.transpiler.PassManager", "passes", False), mem("qiskit.transpiler.passmanager.PassManager", "passes", False)],
    "pm.passes() -> pm.to_flow_controller().tasks (per the note; to_flow_controller verified at 1.0.2).",
)
add(
    "PassManager.append and PassManager.replace lose the max_iteration argument (deprecated before 1.0; 'max_iteration' "
    "must now be set in the flow-controller constructor).",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "library: qiskit/transpiler/passmanager.py at 0.45.2 (deprecation message)"],
    "optional_param_removal", "call",
    members(["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager"], ["append", "replace"], False),
    "Pass max_iteration to the DoWhileController constructor instead of to append/replace (the 0.45.2 deprecation "
    "message says it 'can be set in the constructor').",
)
add(
    "PassManager.append and PassManager.replace lose **flow_controller_conditions (the condition= and do_while= "
    "keywords).",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
    "var_keyword_removal", "call",
    members(["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager"], ["append", "replace"], False),
    "pm.append(p, condition=c, do_while=d) -> pm.append(ConditionalController(DoWhileController(p, do_while=d), condition=c)) "
    "with ConditionalController and DoWhileController from qiskit.passmanager (per the note).",
)
add(
    "append() removed from the built-in flow controllers ConditionalController, DoWhileController and FlowControllerLinear.",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
    "method_removal", "reference",
    members(["qiskit.passmanager.flow_controllers.ConditionalController",
             "qiskit.passmanager.flow_controllers.DoWhileController",
             "qiskit.passmanager.flow_controllers.FlowControllerLinear"], ["append"], False),
    "Pass the task pipeline when the controller is constructed (per the note).",
)
add(
    "qiskit.passmanager.flow_controllers.FlowController base class and its add/remove/controller_factory helpers removed.",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml", "library: qiskit/passmanager/flow_controllers.py at 0.45.2 line 195"],
    "class_removal", "reference", [ent("qiskit.passmanager.flow_controllers.FlowController")],
    "Use the concrete controllers ConditionalController, DoWhileController or FlowControllerLinear (they exist at 1.0.2).",
    True,
    "The note removes the legacy base class but does not give a direct replacement for its helper methods.",
)
add(
    "qiskit.transpiler.fencedobjs and qiskit.transpiler.runningpassmanager modules removed (legacy pass-manager internals).",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
    "alias_removal", "import",
    modules(["qiskit.transpiler.fencedobjs", "qiskit.transpiler.runningpassmanager"]),
    "",
    True,
    "The note removes these internals with no replacement; code using them must be reviewed by hand.",
)
add(
    "preset pass manager helper get_vf2_call_limit removed; get_vf2_limits replaces it.",
    [NOTES + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml", "library: qiskit/transpiler/preset_passmanagers/common.py"],
    "method_removal", "reference",
    [ent("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
    "limit = get_vf2_call_limit(opt, layout_method, initial_layout) -> "
    "limit = get_vf2_limits(opt, layout_method, initial_layout).call_limit. The 1.0.2 source returns a VF2Limits "
    "namedtuple, not an int (verified).",
)
add(
    "generate_preset_pass_manager: approximation_degree default changed from None to 1.0 (0.45 implicitly "
    "approximated by default).",
    [NOTES + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml", "library: qiskit/transpiler/preset_passmanagers/__init__.py (signatures at 0.45.2 and 1.0.2)"],
    "default_value_change", "call",
    [ent("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Pass approximation_degree explicitly where the old implicit behaviour is needed.",
    True,
    "Whether approximation_degree=None reproduces the old implicit approximation in 1.0.2 is not verified here.",
    {"omits": [{"name": "approximation_degree", "position": 14}]},
)
add(
    "transpiler target conversion: convert_to_target default add_delay changed from False to True.",
    [NOTES + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "library: qiskit/providers/backend_compat.py at 0.45.2 and 1.0.2"],
    "default_value_change", "call",
    [ent("qiskit.providers.convert_to_target"), ent("qiskit.providers.backend_compat.convert_to_target")],
    "Pass add_delay=False explicitly to keep the 0.45 behaviour.",
    False, "",
    {"omits": [{"name": "add_delay", "position": 4}]},
)
add(
    "transpiler target conversion: convert_to_target default filter_faulty changed from False to True.",
    [NOTES + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "library: qiskit/providers/backend_compat.py at 0.45.2 and 1.0.2"],
    "default_value_change", "call",
    [ent("qiskit.providers.convert_to_target"), ent("qiskit.providers.backend_compat.convert_to_target")],
    "Pass filter_faulty=False explicitly to keep the 0.45 behaviour.",
    False, "",
    {"omits": [{"name": "filter_faulty", "position": 5}]},
)

# --- circuit / instructions / registers / bits ---------------------------------
add(
    "QuantumCircuit duplicate gate aliases removed (deprecated in 0.45): cnot, toffoli, fredkin, mct, i.",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml", NOTES + "remove-extensions-ce520ba419c93c58.yaml",
     "commit b5c4da338 (Remove deprecated features in 0.45 in quantumcircuit #11577)"],
    "method_removal", "reference",
    members(QC, ["cnot", "toffoli", "fredkin", "mct"], True) + members(QC, ["i"], False),
    "qc.cnot -> qc.cx; qc.toffoli -> qc.ccx; qc.fredkin -> qc.cswap; qc.mct -> qc.mcx; qc.i -> qc.id "
    "(all verified present at 1.0.2).",
)
add(
    "QuantumCircuit.bind_parameters removed (deprecated in 0.45).",
    [NOTES + "remove-bind-parameters-13da38072c28a881.yaml"],
    "method_removal", "reference", members(QC, ["bind_parameters"], True),
    "qc.bind_parameters(values) -> qc.assign_parameters(values) (drop-in with its defaults, per the note).",
)
add(
    "QuantumCircuit.qasm() removed (deprecated in 0.46).",
    [NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
    "method_removal", "reference", members(QC, ["qasm"], True),
    "qc.qasm() -> qiskit.qasm2.dumps(qc) (or qiskit.qasm2.dump(qc, file)). Pygments output: use the openqasm-pygments package (per the note).",
)
add(
    "Instruction.qasm() removed (deprecated in 0.45).",
    [NOTES + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml", "commit c4a9f75cf (Removed Deprecated Instruction.qasm Function #11538)"],
    "method_removal", "reference",
    [mem("qiskit.circuit.Instruction", "qasm", False), mem("qiskit.circuit.instruction.Instruction", "qasm", False)],
    "inst.qasm() -> qiskit.qasm2.dumps on a QuantumCircuit that contains the instruction (per the note).",
)
add(
    "QuantumRegister.qasm() and ClassicalRegister.qasm() removed (internal to the legacy exporter).",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
    "method_removal", "reference",
    [mem("qiskit.circuit.QuantumRegister", "qasm", False), mem("qiskit.circuit.ClassicalRegister", "qasm", False),
     mem("qiskit.circuit.quantumregister.QuantumRegister", "qasm", False),
     mem("qiskit.circuit.classicalregister.ClassicalRegister", "qasm", False)],
    "No replacement needed; export the whole circuit with qiskit.qasm2.dumps (per the note).",
)
add(
    "QuantumCircuit methods diagonal, iso, uc, ucrx, ucry, ucrz removed (deprecated in 0.45). Note: 0.45.2 has no "
    "QuantumCircuit.isometry method, only iso.",
    [NOTES + "remove-extensions-ce520ba419c93c58.yaml", "library: qiskit/circuit/quantumcircuit.py at 0.45.2 (def iso at line 4313)"],
    "method_removal", "reference", members(QC, ["diagonal", "iso", "uc", "ucrx", "ucry", "ucrz"], True),
    "The note says to append the replacement instruction; the classes it names exist at 1.0.2 (DiagonalGate, Isometry, "
    "UCGate, UCRXGate, UCRYGate, UCRZGate). Per-call argument mapping is not documented.",
    True,
    "The note gives the replacement classes but no per-method argument mapping, so each call site must be mapped by hand.",
)
add(
    "QuantumCircuit methods snapshot, hamiltonian and squ removed (deprecated in 0.45).",
    [NOTES + "remove-extensions-ce520ba419c93c58.yaml"],
    "method_removal", "reference", members(QC, ["snapshot", "hamiltonian", "squ"], True),
    "snapshot -> Aer save instructions (per the note; Aer is external). squ was built on SingleQubitUnitary, which the note maps to UnitaryGate.",
    True,
    "No mapping for hamiltonian is documented in the clone; the note does not give argument mapping for squ or snapshot.",
)
add(
    "IntegerComparator.num_ancilla_qubits property removed (deprecated in 0.23).",
    [NOTES + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "library: integer_comparator.py at 0.45.2 line 104 (deprecation message names num_ancillas)"],
    "field_removal", "reference",
    [mem("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits", True),
     mem("qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator", "num_ancilla_qubits", True)],
    "comparator.num_ancilla_qubits -> comparator.num_ancillas. The note says num_ancilla, but the 0.45.2 deprecation "
    "message names num_ancillas, which is the QuantumCircuit property at 1.0.2 (quantumcircuit.py line 1930).",
)
add(
    "Bit.register and Bit.index properties removed (deprecated in 0.25). Qubits and clbits now live only in a circuit context.",
    [NOTES + "fixes_10744-83e5f33f5db74a22.yaml", "library: qiskit/circuit/bit.py at 0.45.2 lines 73 and 96"],
    "field_removal", "reference",
    members(["qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit"], ["register", "index"], False),
    "Use QuantumCircuit.find_bit(bit), which returns the containing registers and the index in the circuit "
    "(verified at 1.0.2, quantumcircuit.py line 1535).",
)
add(
    "Register.name_format attribute removed (deprecated in 0.40; there is no name restriction in 1.0).",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml", "library: qiskit/circuit/register.py at 0.45.2 line 56"],
    "field_removal", "reference",
    members(["qiskit.circuit.Register", "qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister"], ["name_format"], False),
    "Remove the reference. The old regex was [a-z][a-zA-Z0-9_]*; register names are no longer restricted (per the note).",
)
add(
    "QuantumCircuit data-only attributes header and extension_lib removed (deprecated in 0.45; internal to the OpenQASM 2 exporter).",
    [NOTES + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", "library: qiskit/circuit/quantumcircuit.py at 0.45.2 lines 352, 361"],
    "field_removal", "reference",
    members(QC, ["header", "extension_lib"], False),
    "No replacement; remove reads of these attributes (per the note).",
)
add(
    "QuantumCircuit.metadata can no longer be set to None (deprecated in 0.43); the setter now raises TypeError for non-dict values.",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml", "library: qiskit/circuit/quantumcircuit.py at 1.0.2 lines 469-474"],
    "null", "write", members(QC, ["metadata"], True),
    "qc.metadata = None -> qc.metadata = {} (per the note).",
)
add(
    "Measure and Reset are immutable singletons when constructed without label, duration or unit; setting these "
    "attributes raises TypeError.",
    [NOTES + "singletonize-instructions-78723f68cd0ac03f.yaml", "library: qiskit/circuit/singleton.py at 1.0.2 lines 306-315"],
    "null", "write",
    members(["qiskit.circuit.Measure", "qiskit.circuit.measure.Measure", "qiskit.circuit.Reset",
             "qiskit.circuit.reset.Reset"], ["label", "duration", "unit"], False),
    "m = Measure(); m.label = 'x' -> m = Measure(label='x') (or m = Measure().to_mutable() and then set the attribute). "
    "Setting condition is done with c_if on a mutable instance (per the note).",
    True,
    "Only the shared singleton (no label/duration/unit keyword) is immutable. The write pattern cannot tell whether "
    "the instance is the singleton, so each site needs review.",
)
add(
    "DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs/cargs.",
    [NOTES + "remove-dag-none-be220777dc246803.yaml", "library: qiskit/dagcircuit/dagcircuit.py at 0.45.2 (line 660) and 1.0.2 (line 653: qargs = tuple(qargs))"],
    "null", "call",
    members(["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"],
            ["apply_operation_back", "apply_operation_front"], False),
    "Pass () instead of None for an empty qargs/cargs argument (per the note).",
)
add(
    "Clifford subscript access (__getitem__ / __setitem__) removed (deprecated in 0.44).",
    [NOTES + "deprecate_clifford_indexing-5e3500301a696bdc.yaml", "commit 703903799 (remove deprecated clifford get/set item #11555)"],
    "method_removal", "reference",
    [mem("qiskit.quantum_info.Clifford", "__getitem__", False), mem("qiskit.quantum_info.Clifford", "__setitem__", False),
     mem("qiskit.quantum_info.operators.symplectic.clifford.Clifford", "__getitem__", False),
     mem("qiskit.quantum_info.operators.symplectic.clifford.Clifford", "__setitem__", False)],
    "cliff[i] -> cliff.tableau[i]; iterate through cliff.tableau (per the note).",
    True,
    "Subscript syntax (cliff[i], cliff[i] = x) is not a member access, so the pattern only matches explicit "
    "__getitem__/__setitem__ calls. Subscripting of Clifford objects must be found by hand.",
)

# --- pulse ----------------------------------------------------------------------
add(
    "ScheduleBlock.scoped_parameters and search_parameters removed (their returned Parameter objects did not "
    "assign correctly).",
    [NOTES + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "commit 58188defd (Remove pulse scoped_parameters and search_parameters #11692)"],
    "method_removal", "reference",
    members(["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"],
            ["scoped_parameters", "search_parameters"], True),
    "Use ScheduleBlock.parameters; to distinguish subroutines iterate ScheduleBlock.references and compare with each "
    "subroutine's Schedule.parameters (per the note).",
)
add(
    "PrimitiveJob.submit removed (deprecated in 0.46; it was a legacy of an incorrect inheritance structure).",
    [NOTES + "update-primitive-job-f5c9b31f68c3ec3d.yaml", "commit 1f8a40f6c (Add BasePrimitiveJob and deprecate PrimitiveJob.submit #11552)"],
    "method_removal", "reference",
    [mem("qiskit.primitives.primitive_job.PrimitiveJob", "submit", False)],
    "Remove the call. No replacement is documented in the note.",
    True,
    "The note gives no replacement; confirm that run() already submits the job in 1.0.2 before deleting calls.",
)
add(
    "PrimitiveJob.wait_for_final_state removed. In 0.45.2 it came from JobV1; PrimitiveJob now derives from BasePrimitiveJob.",
    [NOTES + "update-primitive-job-f5c9b31f68c3ec3d.yaml", "library: qiskit/providers/job.py line 89 (0.45.2), qiskit/primitives/base/base_primitive_job.py (1.0.2)"],
    "method_removal", "reference",
    [mem("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state", False)],
    "",
    True,
    "The 1.0.2 BasePrimitiveJob offers result(), status() and done(); result() blocks until completion, but the note "
    "gives no mapping, so equivalence must be confirmed before adopting it.",
)
add(
    "Pulse builder gate-level functions removed: call_gate, cx, u1, u2, u3, x (the builder no longer injects circuits or gates).",
    [NOTES + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "commit 0a860fd96 (Removed Deprecated Pulse Call Instruction #11537)"],
    "method_removal", "reference",
    modules(["qiskit.pulse.builder.call_gate", "qiskit.pulse.builder.cx", "qiskit.pulse.builder.u1",
             "qiskit.pulse.builder.u2", "qiskit.pulse.builder.u3", "qiskit.pulse.builder.x"]),
    "Transpile and schedule the circuit first, then call the schedule in the pulse context: "
    "sched = schedule(transpile(qc, backend), backend); with pulse.build(backend) as s: pulse.call(sched) (per the note).",
    True,
    "The note gives this circuit-to-schedule pattern, not a per-gate mapping for cx/u1/u2/u3/x/call_gate.",
)
add(
    "Pulse builder transpiler and circuit-scheduler settings removed: active_transpiler_settings, "
    "active_circuit_scheduler_settings, transpiler_settings and circuit_scheduler_settings (also re-exported from qiskit.pulse).",
    [NOTES + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
    "method_removal", "reference",
    modules(["qiskit.pulse.builder.active_transpiler_settings", "qiskit.pulse.builder.active_circuit_scheduler_settings",
             "qiskit.pulse.builder.transpiler_settings", "qiskit.pulse.builder.circuit_scheduler_settings",
             "qiskit.pulse.active_transpiler_settings", "qiskit.pulse.active_circuit_scheduler_settings",
             "qiskit.pulse.circuit_scheduler_settings"]),
    "Transpile and schedule explicitly before pulse.call (per the note's example).",
)
add(
    "pulse.build keyword arguments default_transpiler_settings and default_circuit_scheduler_settings removed.",
    [NOTES + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "library: qiskit/pulse/builder.py at 0.45.2 (build signature)"],
    "optional_param_removal", "call",
    [ent("qiskit.pulse.build"), ent("qiskit.pulse.builder.build")],
    "Remove the two keyword arguments and transpile/schedule explicitly before pulse.call (per the note).",
)
add(
    "qiskit.pulse.instructions.Call instruction removed (deprecated in 0.45). The pulse.builder.call function remains.",
    [NOTES + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", "commit 0a860fd96 (Removed Deprecated Pulse Call Instruction #11537)"],
    "class_removal", "reference",
    [ent("qiskit.pulse.Call"), ent("qiskit.pulse.instructions.Call")],
    "No alternative pulse instruction is provided (per the note). Do not confuse it with the builder function pulse.call, which still exists at 1.0.2.",
)
add(
    "qiskit.pulse.ParametricPulse class and all subclasses removed (deprecated in 0.39). Gaussian and the other pulse names "
    "remain as SymbolicPulse classes, so isinstance checks against ParametricPulse now fail.",
    [NOTES + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", "commit (qiskit/pulse/library/parametric_pulses.py removed at 1.0.2)"],
    "class_removal", "reference",
    [ent("qiskit.pulse.ParametricPulse"), ent("qiskit.pulse.library.ParametricPulse")],
    "Use SymbolicPulse (per the note) for isinstance checks and type hints.",
)

# --- visualization / providers / qobj -------------------------------------------
add(
    "qiskit.visualization.circuit.circuit_visualization default style changed: matplotlib circuit drawing uses 'iqp' "
    "by default.",
    [NOTES + "iqp-default-1.0-d9335e866ac8fdbc.yaml", "commit 073d49dee (Make iqp the matplotlib default style #11536)"],
    "null", "call",
    [ent("qiskit.visualization.circuit_drawer"), ent("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "",
    True,
    "The note only says the default changed to 'iqp'; the note does not give the 0.45 style name to pin, so the "
    "adaptation must be chosen by the client.",
)
add(
    "qiskit.qpy.dump default format version changed from 10 to 11 (QPY_VERSION).",
    [NOTES + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", "library: qiskit/qpy/common.py (QPY_VERSION 10 at 0.45.2, 11 at 1.0.2)"],
    "null", "call",
    [ent("qiskit.qpy.dump")],
    "Pass version=10 to qpy.dump if the reader is older than 1.0.",
    True,
    "The note says version 11 is now emitted by default; that version=10 output remains loadable by older readers is not verified here.",
)
add(
    "Estimator.run no longer accepts a PauliList as an observable; 1.0.2 raises QiskitError for unsupported observable types.",
    [NOTES + "dep-estimator-paulilist-ef2bb2865b66f012.yaml", "commit de7a0b1e9 (remove PauliList support as observable type for Estimator.run #11521)"],
    "null", "call",
    [mem("qiskit.primitives.Estimator", "run", False), mem("qiskit.primitives.BackendEstimator", "run", False),
     mem("qiskit.primitives.estimator.Estimator", "run", False)],
    "estimator.run(circuits, pauli_list) -> estimator.run(circuits, SparsePauliOp(pauli_list)) (per the note and the commit).",
)
add(
    "Provider-level fake backends removed: FakeProvider, FakeProviderFactory, FakeProviderForBackendV2, FakeQasmSimulator, "
    "FakeJob, FakeQobj.",
    [NOTES + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "commit 84f0d9bf7 (Remove provider-specific fake backends, FakeProvider class #11376)"],
    "class_removal", "reference",
    [ent(f"{FAKE}.{n}") for n in ["FakeProvider", "FakeProviderFactory", "FakeProviderForBackendV2",
                                  "FakeQasmSimulator", "FakeJob", "FakeQobj"]],
    "from qiskit.providers.fake_provider import FakeProvider -> from qiskit_ibm_runtime.fake_provider import FakeProvider "
    "(pip install qiskit-ibm-runtime, per the note).",
)
add(
    "V2 fake backends removed: FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps, FakeMumbaiFractionalCX; "
    "the fake_backend_v2 and fake_mumbai_v2 modules are gone.",
    [NOTES + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "library: qiskit/providers/fake_provider/fake_backend_v2.py at 0.45.2"],
    "class_removal", "reference",
    [ent(f"{FAKE}.{n}") for n in ["FakeBackend5QV2", "FakeBackendSimple", "FakeBackendV2LegacyQubitProps",
                                  "FakeMumbaiFractionalCX"]]
    + modules([f"{FAKE}.fake_backend_v2", f"{FAKE}.fake_mumbai_v2"]),
    "FakeBackend5QV2() -> GenericBackendV2(num_qubits=5) (per the note; the note warns the results differ). "
    "The note gives no replacement for FakeMumbaiFractionalCX.",
    True,
    "GenericBackendV2 produces different results from FakeBackend5QV2 (per the note), and FakeMumbaiFractionalCX has no "
    "documented replacement. Note that FakeBackendV2 still exists at 1.0.2 in fake_provider/fake_backend.py as a different class.",
)
BACKENDS_OLD = os.path.join(WORK, "evidence", "fake_backend_classes_old.txt")
with open(BACKENDS_OLD, encoding="utf-8") as fh:
    v1_names = [line.strip() for line in fh if line.strip()]
add(
    "Provider-specific V1 fake backends removed (90 classes under qiskit/providers/fake_provider/backends, such as "
    "FakeAlmaden, FakeSherbrooke, FakeMontreal). The backends package is gone at 1.0.2.",
    [NOTES + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "commit 84f0d9bf7", "library: qiskit/providers/fake_provider/backends at 0.45.2"],
    "class_removal", "reference",
    [ent(f"{FAKE}.{n}") for n in v1_names] + modules([f"{FAKE}.backends"]),
    "from qiskit.providers.fake_provider import FakeSherbrooke -> from qiskit_ibm_runtime.fake_provider import FakeSherbrooke "
    "(per the note, which says any fake backend in fake_provider.backends moved).",
)
add(
    "qiskit.providers.fake_provider.ConfigurableFakeBackend removed (deprecated in 0.46).",
    [NOTES + "remove-configfake-c009f3d28b4fa12b.yaml", "commit 0139103ff (Remove ConfigurableFakeBackend #11568)"],
    "class_removal", "reference", [ent(f"{FAKE}.ConfigurableFakeBackend")],
    "Use a suitable FakeBackend (per the note).",
    True,
    "The note names no concrete replacement class.",
)
add(
    "Namespace extension hooks removed: the qiskit.namespace machinery, so external packages that extend the qiskit or "
    "qiskit.providers namespaces no longer load.",
    [NOTES + "remove-namespace-hooks-995bdb7515a9fe35.yaml", "library: qiskit/namespace.py at 0.45.2"],
    "environment", "environment", None,
    "Packages that extend qiskit.* or qiskit.providers.* must use their own top-level namespace (per the note).",
)
add(
    "qobj converter deprecated methods removed from InstructionToQobjConverter and QobjToInstructionConverter; the single "
    "entry point is calling the class.",
    [NOTES + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "commit 506098965 (Remove deprecated functions in pulse qobj converter #11410)"],
    "method_removal", "reference",
    members(["qiskit.qobj.converters.InstructionToQobjConverter",
             "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"],
            ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency",
             "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"], True)
    + members(["qiskit.qobj.converters.QobjToInstructionConverter",
               "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"],
              ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
               "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"], True),
    "Call the converter instance instead of the removed method, e.g. InstructionToQobjConverter(...)(instruction) "
    "(per the note: the methods are now protected and called from the single entry point).",
)
add(
    "qiskit.circuit.controlflow ControlFlowBuilderBlock.request_classical_resource removed (undocumented in the release notes).",
    ["library: qiskit/circuit/controlflow/builder.py at 0.45.2 line 301; commit a79e87966 (Track runtime variables in control-flow builders #10977)"],
    "method_removal", "reference",
    [mem("qiskit.circuit.controlflow.builder.ControlFlowBuilderBlock", "request_classical_resource", False)],
    "",
    True,
    "No release note covers this removal, and no replacement is named in the source. Check whether the client calls it at all.",
)
add(
    "qiskit.visualization.circuit.qcstyle.set_style removed (undocumented in the release notes).",
    ["library: qiskit/visualization/circuit/qcstyle.py at 0.45.2 line 371; commit 073d49dee (Make iqp the matplotlib default style #11536)"],
    "method_removal", "reference",
    [ent("qiskit.visualization.circuit.qcstyle.set_style")],
    "",
    True,
    "No release note covers this removal, and no replacement is named in the source. Check callers and the 1.0.2 style API before adapting.",
)

# --- environment / packaging ----------------------------------------------------
add(
    "qiskit-terra metapackage removed: Qiskit 1.0 is the single package 'qiskit'. An in-place upgrade from 0.45 is not "
    "possible; dependencies on qiskit-terra must change to qiskit.",
    [NOTES + "terra-nullius-7ef598626d8118c1.yaml"],
    "environment", "environment", None,
    "pip install 'qiskit>=1.0' in a fresh virtual environment; replace qiskit-terra dependencies with qiskit (per the note).",
)
add(
    "symengine is now a hard requirement on all platforms (minimum >=0.11).",
    [NOTES + "platform-support-f7f693aaf5dec044.yaml", NOTES + "symengine_1-c907ed541eeb9a02.yaml"],
    "environment", "environment", None,
    "Install symengine >= 0.11 (building from source on i686 Linux, 32-bit Windows and s390x Linux).",
)
add(
    "rustworkx minimum version raised to 0.14.0 for the token_swapper synthesis plugin.",
    [NOTES + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"],
    "environment", "environment", None,
    "Require rustworkx >= 0.14.0 in the client's environment.",
)
add(
    "psutil dependency removed. Clients that relied on psutil being installed transitively break, and the default "
    "parallel process count of parallel_map/transpile may change.",
    [NOTES + "psutil-dependancy-removed-bf5366f516d92378.yaml", "commit b5aaffbf2 (Remove psutil as a dependency #11336)"],
    "environment", "environment", None,
    "Install psutil directly if the client needs it. Use num_processes or QISKIT_NUM_PROCS to set the process count (per the note).",
)
add(
    "Platform and toolchain support changed: 32-bit platforms downgraded to Tier 3 on Python < 3.10; macOS wheels require "
    "macOS 10.12+; building from source needs Rust 1.70 (MSRV).",
    [NOTES + "platform-support-f7f693aaf5dec044.yaml", NOTES + "bump-msrv-f1449061b057cac5.yaml"],
    "environment", "environment", None,
    "Check the target platform matrix; source builds need Rust >= 1.70.",
)
add(
    "The toqm optional extra (pip install qiskit-terra[toqm]) was removed.",
    ["releasenotes/notes/0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml", "commit 15aea9781 (remove toqm from reserved names list #11792)"],
    "environment", "environment", None,
    "Install qiskit-toqm directly to use the TOQM transpiler plugin (per the note).",
)

with open(os.path.join(WORK, "bc_candidate_list.json"), "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": BCS}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(len(BCS), "BCs written")
