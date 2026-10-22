"""Author bc_final_list.json for qiskit 0.46.0 -> 1.0.0 (Stage 1 mining).

Every entry was confirmed against the library clone (git show / git grep at both
tags) and the release notes cited in Reference. Scratch script; writes only into
the work directory it is given.
"""

import json
import sys

OUT = sys.argv[1]

NOTE_PREP = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (deprecations, tag 0.46.0)"
NOTE_ALG = "releasenotes/notes/1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml (upgrade, tag 1.0.0)"
NOTE_PSUTIL = "releasenotes/notes/1.0/psutil-dependancy-removed-bf5366f516d92378.yaml (upgrade, tag 1.0.0)"
NOTE_PLAT = "releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml (upgrade, tag 1.0.0)"
NOTE_SYMENGINE = "releasenotes/notes/1.0/symengine_1-c907ed541eeb9a02.yaml (upgrade, tag 1.0.0)"
NOTE_TOKEN = "releasenotes/notes/1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml (upgrade, tag 1.0.0)"
NOTE_MSRV = "releasenotes/notes/1.0/bump-msrv-f1449061b057cac5.yaml (upgrade, tag 1.0.0)"
NOTE_PULSE_SCOPE = "releasenotes/notes/1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml (upgrade, tag 1.0.0)"
NOTE_PULSE_BUILDER = "releasenotes/notes/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (upgrade, tag 1.0.0)"
NOTE_UNROLLER = "releasenotes/notes/0.45/deprecate-unroller-2081d35d6d83e7e9.yaml (deprecations, tag 1.0.0)"
NOTE_QUANTUM_INFO_SYN = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (quantum_info.synthesis, tag 0.46.0)"
NOTE_REMOVED_021 = "releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (upgrade, tag 1.0.0)"
NOTE_DUP_GATES = "releasenotes/notes/0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml (deprecations, tag 1.0.0)"
NOTE_BIND = "releasenotes/notes/0.45/deprecate-bind-parameters-283c94069e8a9142.yaml (deprecations, tag 1.0.0)"
NOTE_ALG_UTILS = "releasenotes/notes/0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml (deprecations, tag 1.0.0)"
NOTE_EXT = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (extensions, tag 0.46.0)"
NOTE_QASM2_ATTR = "releasenotes/notes/0.45/qasm2-new-api-4e1e4803d6a5a175.yaml (deprecations, tag 1.0.0)"
NOTE_PARAM_PULSE = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (ParametricPulse, tag 0.46.0)"
NOTE_NOISE = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (NoiseAdaptiveLayout, tag 0.46.0)"
NOTE_CROSSTALK = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (CrosstalkAdaptiveSchedule, tag 0.46.0)"
NOTE_DISCRETE = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (discrete pulse library, tag 0.46.0)"
NOTE_FAKE = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (fake_provider, tag 0.46.0)"
NOTE_BASICAER = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (basicaer, tag 0.46.0)"
NOTE_TOOLS = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (qiskit.tools, qiskit.test, tag 0.46.0)"
NOTE_QASM = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (legacy qasm / ast_to_dag / QuantumCircuit.qasm, tag 0.46.0)"
NOTE_TRANSPILE_SYN = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (transpiler.synthesis, tag 0.46.0)"
NOTE_RESULT = "git commit 6141d74b3 'Remove deprecated features in 0.46 in primitives' (#11576)"
NOTE_EXECUTE = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (execute, tag 0.46.0)"
NOTE_PULSE_LIB = "releasenotes/notes/0.46/prepare-0.46.0-c3857463a3c052f7.yaml (pulse library, tag 0.46.0)"
NOTE_COMMIT_FAKE = "git commit 84f0d9bf7 'Remove provider-specific fake backends, FakeProvider class and related tools in 1.0' (#11376)"
NOTE_COMMIT_TEST = "git commit e0b435ec1 'Remove qiskit.test' (#10998)"
NOTE_COMMIT_FINAL = "git commit 4c410ed0b 'Effect final removals from Qiskit 1.0' (#11711)"
NOTE_COMMIT_SCOPE = "git commit 58188defd 'Remove pulse scoped_parameters and search_parameters' (#11692)"
NOTE_COMMIT_UNROLLER = "git commits cfb13c98b 'Remove deprecated feature in 0.45 in unroller' (#11581) and 47dc6f289 'Remove Unroller entry-point registration' (#11684)"
NOTE_COMMIT_QI = "git commit 53581108f 'Remove qiskit.quantum_info.synthesis for Qiskit 1.0 release' (#11592)"
NOTE_COMMIT_TS = "git commit 1c20b8420 'Remove qiskit.transpiler.synthesis for Qiskit 1.0 release' (#11570)"
NOTE_COMMIT_DRAW = "git commit fefa722ae 'Remove visualization code deprecated in 0.22' (#10989)"

QC = [
    "qiskit.QuantumCircuit",
    "qiskit.circuit.QuantumCircuit",
    "qiskit.circuit.quantumcircuit.QuantumCircuit",
]


def members(fqns, names, uncertain=None):
    """One member target per (entry point, member). `uncertain` names get the `?` form."""
    uncertain = set(uncertain or [])
    out = []
    for fqn in fqns:
        for name in names:
            out.append({"fqn": fqn, "member": name, "uncertain": name in uncertain})
    return out


def funcs(fqns):
    return [{"fqn": f, "member": None} for f in fqns]


BCS = []


def bc(**kw):
    kw["Id"] = len(BCS)
    BCS.append(kw)


def ref(description, targets_type, targets, bc_type, adaptation, refs, flag, require="", extra=None):
    changed = {"type": targets_type}
    if targets is not None:
        changed["targets"] = targets
    if extra:
        changed.update(extra)
    bc(
        BC_description=description,
        Reference=refs,
        bc_type=bc_type,
        Changed_object=changed,
        Adaptation_method=adaptation,
        RequireInfoFlag=flag,
        RequireInfo=require if flag else "",
    )


# 1. execute() removed ---------------------------------------------------------
ref(
    "qiskit.execute (qiskit.execute_function.execute) was removed in Qiskit 1.0.0. It was deprecated in 0.46.0, "
    "and its qobj_id/qobj_header arguments were removed earlier (0.45 notes). The top-level qiskit/__init__.py "
    "no longer imports execute, and qiskit/execute_function.py is deleted between the tags.",
    "reference",
    funcs(["qiskit.execute", "qiskit.execute_function.execute"]),
    "method_removal",
    "Before: job = execute(circuit, backend). After: new_circuit = transpile(circuit, backend); job = backend.run(new_circuit) "
    "(0.46.0 note). Sampler-based equivalent: from qiskit.primitives import BackendSampler; sampler = BackendSampler(backend); "
    "job = sampler.run(circuit).",
    [NOTE_EXECUTE, NOTE_REMOVED_021, "git diff 0.46.0 1.0.0 -- qiskit/__init__.py", "qiskit/execute_function.py deleted"],
    False,
)

# 2. qiskit.tools removed -------------------------------------------------------
ref(
    "The qiskit.tools package (including qiskit.tools.jupyter, .monitor, .events, .visualization and the parallel_map alias) "
    "was removed in Qiskit 1.0.0; it was deprecated in 0.46.0. In the 1.0.0 tree no qiskit/tools files remain.",
    "import",
    funcs(["qiskit.tools"]),
    None,
    "parallel_map: from qiskit.tools import parallel_map -> from qiskit.utils import parallel_map (exists at 1.0.0). "
    "qiskit.tools.visualization -> qiskit.visualization. qiskit.tools.jupyter, qiskit.tools.monitor and qiskit.tools.events "
    "have no in-Qiskit replacement (jupyter/monitor point to qiskit-ibm-provider; progressbar to tqdm).",
    [NOTE_TOOLS, "git ls-tree -r 1.0.0 qiskit/tools (empty)", "0.46.0 qiskit/tools/__init__.py _DEPRECATED_NAMES"],
    True,
    "Replacement for jupyter/monitor/events tooling is external (qiskit-ibm-provider / tqdm) and cannot be confirmed in this clone.",
)

# 3. qiskit.test removed --------------------------------------------------------
ref(
    "The qiskit.test package was removed in Qiskit 1.0.0 (commit e0b435ec1). It was deprecated in 0.46.0 as internal test tooling.",
    "import",
    funcs(["qiskit.test"]),
    None,
    "No replacement module. The 0.46.0 note advises copying any still-needed helper code into the client's own test infrastructure.",
    [NOTE_TOOLS, NOTE_COMMIT_TEST, "git ls-tree -r 1.0.0 qiskit/test (empty)"],
    True,
    "The note gives no in-library replacement; the fix depends on which qiskit.test helper the client used.",
)

# 4. legacy qasm parser removed ---------------------------------------------------
ref(
    "The legacy OpenQASM 2 parser package qiskit.qasm (lexer, parser, pygments) was removed in Qiskit 1.0.0; deprecated in 0.46.0 "
    "in favour of qiskit.qasm2. qiskit/qasm/__init__.py is deleted between the tags.",
    "import",
    funcs(["qiskit.qasm"]),
    None,
    "Before: from qiskit.qasm import ... / legacy parser. After: from qiskit import qasm2; qasm2.load / qasm2.loads "
    "(qiskit/qasm2/__init__.py exports load, loads, dump, dumps at 1.0.0). Parser output and errors may differ from the legacy parser.",
    [NOTE_QASM, "git diff 0.46.0 1.0.0 -- qiskit/qasm/", "qiskit/qasm2/__init__.py __all__ at 1.0.0"],
    True,
    "qasm2 is a replacement for the parser, not a drop-in; behaviour differences are not verified here.",
)

# 5. converters.ast_to_dag removed ------------------------------------------------
ref(
    "qiskit.converters.ast_to_dag was removed in Qiskit 1.0.0. It converted the AST produced by the legacy OpenQASM 2 parser "
    "(deprecated in 0.46.0). Exported from qiskit/converters/__init__.py at 0.46.0; the module file is deleted at 1.0.0.",
    "reference",
    funcs(["qiskit.converters.ast_to_dag"]),
    "method_removal",
    "Before: dag = ast_to_dag(ast). After: qc = QuantumCircuit.from_qasm_str(src); dag = circuit_to_dag(qc) "
    "(0.46.0 note; circuit_to_dag is exported by qiskit.converters at 1.0.0).",
    [NOTE_QASM, "git show 0.46.0:qiskit/converters/__init__.py line 35"],
    False,
)

# 6. QuantumCircuit.qasm removed -------------------------------------------------
ref(
    "QuantumCircuit.qasm() was removed in Qiskit 1.0.0. It was deprecated in 0.46.0 with the note that qasm2.dump/dumps "
    "provide the same OpenQASM 2 output (pygments output moved to the openqasm-pygments package).",
    "reference",
    members(QC, ["qasm"], uncertain=["qasm"]),
    "method_removal",
    "Before: text = qc.qasm(). After: from qiskit import qasm2; text = qasm2.dumps(qc).",
    [NOTE_QASM, "git grep 'def qasm' 0.46.0 -- qiskit/circuit/quantumcircuit.py:1608", "git grep 'def qasm' 1.0.0 -- qiskit/circuit (empty)"],
    False,
)

# 7. qasm() on Instruction / registers removed ------------------------------------
ref(
    "The qasm() method was also removed from Instruction (and so from every gate class that overrides it, e.g. XGate), "
    "ClassicalRegister and QuantumRegister in Qiskit 1.0.0. Confirmed by the absence of any 'def qasm' under qiskit/circuit at 1.0.0.",
    "reference",
    members(
        [
            "qiskit.circuit.instruction.Instruction",
            "qiskit.circuit.classicalregister.ClassicalRegister",
            "qiskit.circuit.quantumregister.QuantumRegister",
            "qiskit.ClassicalRegister",
            "qiskit.QuantumRegister",
        ],
        ["qasm"],
        uncertain=["qasm"],
    ),
    "method_removal",
    "No replacement is given in the release notes for the per-instruction / per-register OpenQASM text. Use qasm2.dumps on a "
    "QuantumCircuit that contains the instruction, if that is what the client needs.",
    [NOTE_QASM, "git grep 'def qasm' 0.46.0 -- qiskit/circuit (instruction.py:529, classicalregister.py:70, quantumregister.py:71)"],
    True,
    "The notes do not name a per-instruction replacement, so the adaptation depends on how the client used qasm() on instructions or registers.",
)

# 8. QuantumCircuit.header / extension_lib removed ---------------------------------
ref(
    "QuantumCircuit.header and QuantumCircuit.extension_lib (class-level OpenQASM 2 strings) were removed in Qiskit 1.0.0. "
    "The 0.45 note deprecated them as scheduled for removal.",
    "reference",
    members(QC, ["header", "extension_lib"], uncertain=["extension_lib"]),
    "method_removal",
    "No replacement is provided upstream (the note says they were internal details).",
    [NOTE_QASM2_ATTR, "git show 0.46.0:qiskit/circuit/quantumcircuit.py lines 355 and 367"],
    True,
    "No upstream replacement. Clients should not depend on these strings; the fix depends on their use.",
)

# 9. deprecated QuantumCircuit circuit methods removed ------------------------------
ref(
    "The QuantumCircuit methods diagonal, hamiltonian, iso, uc, ucrx, ucry and ucrz were removed in Qiskit 1.0.0. The 0.46.0 "
    "release deprecated them as part of the qiskit.extensions move; the 0.45 note lists them as pending deprecation.",
    "reference",
    members(QC, ["diagonal", "hamiltonian", "iso", "uc", "ucrx", "ucry", "ucrz"], uncertain=["hamiltonian", "iso", "uc", "ucrx", "ucry", "ucrz"]),
    "method_removal",
    "The notes name the replacement classes, not the call mapping. Use qc.append(<class>(...), qargs): DiagonalGate, HamiltonianGate, "
    "Isometry, UCGate, UCRXGate, UCRYGate, UCRZGate from qiskit.circuit.library (all exported at 1.0.0).",
    [NOTE_EXT, NOTE_PREP, "git show 0.46.0:qiskit/circuit/quantumcircuit.py lines 4293-4632"],
    True,
    "Constructor arguments of the library classes differ from the removed methods' arguments; the mapping is not in the sources.",
)

# 10. duplicate gate methods removed ------------------------------------------------
ref(
    "QuantumCircuit.cnot, toffoli, fredkin, mct and i were removed in Qiskit 1.0.0. They were deprecated in 0.45 in favour of "
    "cx, ccx, cswap, mcx and id.",
    "reference",
    members(QC, ["cnot", "toffoli", "fredkin", "mct", "i"], uncertain=["cnot", "toffoli", "fredkin", "mct"]),
    "method_removal",
    "Before: qc.cnot(0, 1) / qc.toffoli(0, 1, 2) / qc.fredkin(0, 1, 2) / qc.mct([0, 1], 2) / qc.i(0). "
    "After: qc.cx(0, 1) / qc.ccx(0, 1, 2) / qc.cswap(0, 1, 2) / qc.mcx([0, 1], 2) / qc.id(0).",
    [NOTE_DUP_GATES, "git grep 'def (cnot|toffoli|fredkin|mct|i)' 0.46.0 -- qiskit/circuit/quantumcircuit.py", "1.0.0 quantumcircuit.py defines cx, ccx, cswap, mcx, id"],
    False,
)

# 11. QuantumCircuit.bind_parameters removed ----------------------------------------
ref(
    "QuantumCircuit.bind_parameters was removed in Qiskit 1.0.0. It was deprecated in 0.45 because it overlapped with "
    "assign_parameters.",
    "reference",
    members(QC, ["bind_parameters"], uncertain=["bind_parameters"]),
    "method_removal",
    "Before: qc.bind_parameters(values). After: qc.assign_parameters(values).",
    [NOTE_BIND, "git show 0.46.0:qiskit/circuit/quantumcircuit.py line 2821", "1.0.0 quantumcircuit.py defines assign_parameters"],
    False,
)

# 12. ScheduleBlock scoped/search parameters removed --------------------------------
ref(
    "ScheduleBlock.scoped_parameters() and ScheduleBlock.search_parameters() were removed in Qiskit 1.0.0 (commit 58188defd). "
    "They were deprecated in 0.46.0 because the scoped Parameter objects did not stay linked to the originals on assignment.",
    "reference",
    members(
        ["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"],
        ["scoped_parameters", "search_parameters"],
        uncertain=["scoped_parameters", "search_parameters"],
    ),
    "method_removal",
    "Use ScheduleBlock.parameters for the set of free parameters, and iterate ScheduleBlock.references and compare with each "
    "subroutine's Schedule.parameters when the subroutine matters (1.0.0 note).",
    [NOTE_PULSE_SCOPE, NOTE_COMMIT_SCOPE, "git show 0.46.0:qiskit/pulse/schedule.py (ScheduleBlock at line 820)", "1.0.0 schedule.py defines parameters and references"],
    True,
    "The note gives no before/after code for the scoped-parameter pattern; the client's use decides the rewrite.",
)

# 13. pulse.builder gate-injection functions removed --------------------------------
ref(
    "The pulse.builder functions that inject circuit gates into a pulse context (call_gate, cx, u1, u2, u3, x) were removed in "
    "Qiskit 1.0.0; the 0.46.0 release deprecated them.",
    "reference",
    funcs(["qiskit.pulse.builder." + n for n in ["call_gate", "cx", "u1", "u2", "u3", "x"]]),
    "method_removal",
    "Before: with pulse.build(backend) as s: pulse.builder.x(0). After: schedule the circuit and call the schedule: "
    "qc_t = transpile(qc, backend); sched = schedule(qc_t, backend); with pulse.build(backend) as s: pulse.call(sched). "
    "For a single gate use the calibration: sched = backend.target['x'][(0,)].calibration; pulse.call(sched) (1.0.0 note).",
    [NOTE_PULSE_BUILDER, NOTE_PREP, "git show 0.46.0:qiskit/pulse/builder.py lines 2548-2717", "1.0.0 builder.py has only build()"],
    False,
)

# 14. pulse.builder settings functions removed ----------------------------------------
ref(
    "The pulse.builder functions active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings and "
    "circuit_scheduler_settings were removed in Qiskit 1.0.0 (0.46.0 deprecated them with the gate-injection functions).",
    "reference",
    funcs(["qiskit.pulse.builder." + n for n in [
        "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]]),
    "method_removal",
    "No replacement is named in the notes. Their purpose (configuring transpile/schedule settings for injected circuits) goes away with "
    "the injection; call transpile() and schedule() with explicit arguments instead.",
    [NOTE_PULSE_BUILDER, NOTE_PREP, "git show 0.46.0:qiskit/pulse/builder.py lines 1199-1563"],
    True,
    "No upstream replacement is documented for these settings helpers.",
)

# 15. pulse.build() keyword arguments removed ------------------------------------------
ref(
    "pulse.builder.build() lost its default_transpiler_settings and default_circuit_scheduler_settings keyword arguments in "
    "Qiskit 1.0.0 (0.46.0 deprecated them). The 1.0.0 signature is build(backend, schedule, name, default_alignment).",
    "call",
    [
        {"fqn": "qiskit.pulse.builder.build", "member": None},
    ],
    "optional_param_removal",
    "Drop the two keyword arguments. Do the transpile/schedule step explicitly (see the gate-injection entry).",
    [NOTE_PULSE_BUILDER, NOTE_PREP, "git show 0.46.0:qiskit/pulse/builder.py build() signature", "git show 1.0.0:qiskit/pulse/builder.py build() signature"],
    True,
    "The keyword arguments only exist to feed the removed injection path; no direct replacement is documented.",
)

# 16. discrete pulse library functions removed from qiskit.pulse.library -----------------
DISCRETE = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv",
            "sech", "sech_deriv", "gaussian_square", "drag"]
ref(
    "The discrete pulse functions exported by qiskit.pulse.library (constant, zero, square, sawtooth, triangle, cos, sin, gaussian, "
    "gaussian_deriv, sech, sech_deriv, gaussian_square, drag) were removed from the qiskit.pulse.library namespace in Qiskit 1.0.0. "
    "qiskit/pulse/library/discrete.py is deleted; continuous.py remains as a module but its functions are not re-exported.",
    "reference",
    funcs(["qiskit.pulse.library." + n for n in DISCRETE]),
    "alias_removal",
    "Use the symbolic pulse classes with get_waveform(): pulse.gaussian(100, 0.5, 10) -> pulse.Gaussian(100, 0.5, 10).get_waveform() "
    "(0.46.0 note). Constant, GaussianSquare and Drag have symbolic classes at 1.0.0; there is no symbolic class for zero, square, "
    "sawtooth, triangle, cos, sin, sech, sech_deriv or gaussian_deriv.",
    [NOTE_DISCRETE, "git ls-tree 1.0.0 qiskit/pulse/library (no discrete.py)", "1.0.0 symbolic_pulses.py classes: Gaussian, GaussianSquare, Drag, Constant"],
    True,
    "No symbolic replacement exists in 1.0.0 for zero, square, sawtooth, triangle, cos, sin, sech, sech_deriv, gaussian_deriv; "
    "the 0.46 note also says Square/Sawtooth phase conventions differ. Also, the discrete functions' signatures differ from the symbolic classes.",
)

# 17. ParametricPulse family removed ---------------------------------------------------------
ref(
    "ParametricPulse and its pulse subclasses in qiskit.pulse.library.parametric_pulses were removed in Qiskit 1.0.0 (0.46.0 "
    "deprecated them). The module is deleted and ParametricPulse is no longer exported from qiskit.pulse or qiskit.pulse.library. "
    "The names Gaussian, GaussianSquare, Drag and Constant still exist, bound to the symbolic classes.",
    "reference",
    funcs(["qiskit.pulse.library.ParametricPulse", "qiskit.pulse.ParametricPulse", "qiskit.pulse.library.parametric_pulses.ParametricPulse"]),
    "class_removal",
    "The note says the class is superseded by SymbolicPulse and the corresponding pulse library. No code migration is given.",
    [NOTE_PARAM_PULSE, "git show 0.46.0:qiskit/pulse/library/__init__.py line 115; 0.46.0:qiskit/pulse/__init__.py line 164", "git ls-tree 1.0.0 qiskit/pulse/library (no parametric_pulses.py)"],
    True,
    "No before/after code is documented. isinstance(x, ParametricPulse) checks and parametric-only attributes need manual review, since Gaussian/Drag/Constant/GaussianSquare now refer to the symbolic classes.",
)

# 18. Unroller pass removed -----------------------------------------------------------
ref(
    "The Unroller transpiler pass (qiskit.transpiler.passes.basis.unroller.Unroller) was removed in Qiskit 1.0.0 "
    "(0.45 deprecation, removed in 0.46->1.0 range by commit cfb13c98b). Its entry-point registration was removed too (47dc6f289).",
    "reference",
    funcs([
        "qiskit.transpiler.passes.Unroller",
        "qiskit.transpiler.passes.basis.Unroller",
        "qiskit.transpiler.passes.basis.unroller.Unroller",
    ]),
    "class_removal",
    "Before: PassManager([Unroller(basis)]).run(qc). After (from the 0.45 note): "
    "PassManager([UnrollCustomDefinitions(sel, basis_gates=basis_gates), BasisTranslator(sel, target_basis=basis_gates)]).run(qc), "
    "with sel = qiskit.circuit.equivalence_library.SessionEquivalenceLibrary. Both passes exist at 1.0.0.",
    [NOTE_UNROLLER, NOTE_COMMIT_UNROLLER, "git show 0.46.0:qiskit/transpiler/passes/basis/__init__.py line 16", "git grep Unroller 1.0.0 -- qiskit/transpiler/passes/__init__.py (empty)"],
    False,
)

# 19. translation_method='unroller' removed --------------------------------------------
ref(
    "transpile(translation_method='unroller') is no longer accepted in Qiskit 1.0.0: the 'unroller' translation plugin's "
    "entry point is gone from pyproject.toml and the deprecation warning path is removed. The 1.0.0 docstring still lists "
    "'unroller' among the accepted values, which contradicts the code.",
    "call",
    [
        {"fqn": "qiskit.compiler.transpile", "member": None},
        {"fqn": "qiskit.transpile", "member": None},
    ],
    None,
    "Before: transpile(qc, backend, translation_method='unroller'). After: translation_method='translator' (the default; the 0.45 "
    "note says it works similarly and supports more targets).",
    [NOTE_UNROLLER, NOTE_COMMIT_UNROLLER, "git show 0.46.0:qiskit/compiler/transpiler.py (unroller DeprecationWarning)", "1.0.0 pyproject.toml [project.entry-points.\"qiskit.transpiler.translation\"]"],
    False,
)

# 20. NoiseAdaptiveLayout removed -------------------------------------------------------
ref(
    "NoiseAdaptiveLayout (and the 'noise_adaptive' layout stage) was removed in Qiskit 1.0.0; deprecated in 0.46.0.",
    "reference",
    funcs([
        "qiskit.transpiler.passes.NoiseAdaptiveLayout",
        "qiskit.transpiler.passes.layout.NoiseAdaptiveLayout",
        "qiskit.transpiler.passes.layout.noise_adaptive_layout.NoiseAdaptiveLayout",
    ]),
    "class_removal",
    "The 0.46.0 note says VF2Layout and VF2PostLayout largely supersede it (they choose a layout from reported backend noise). "
    "Not a drop-in: VF2 layouts require an exact or subgraph match.",
    [NOTE_NOISE, "git show 0.46.0:qiskit/transpiler/passes/__init__.py lines 29, 187", "1.0.0 layout list lacks noise_adaptive (pyproject.toml transpiler.layout entries)"],
    True,
    "VF2 is documented as the successor but is not drop-in; the layout the client needs is not determined by the sources.",
)

# 21. layout_method='noise_adaptive' removed ----------------------------------------------
ref(
    "transpile(layout_method='noise_adaptive') is no longer a supported value in Qiskit 1.0.0 (the 1.0.0 docstring lists 'trivial', "
    "'dense', 'sabre'; the 'noise_adaptive' layout plugin entry is gone).",
    "call",
    [
        {"fqn": "qiskit.compiler.transpile", "member": None},
        {"fqn": "qiskit.transpile", "member": None},
    ],
    None,
    "Use layout_method='dense' or 'sabre' (or VF2Layout / VF2PostLayout in a custom pass manager), per the layout the client needs.",
    [NOTE_NOISE, "git show 0.46.0:qiskit/compiler/transpiler.py line 133", "git show 1.0.0:qiskit/compiler/transpiler.py docstring"],
    True,
    "The value is not replaced one-to-one; the choice between dense/sabre/VF2 depends on the client's intent.",
)

# 22. CrosstalkAdaptiveSchedule removed ----------------------------------------------------
ref(
    "CrosstalkAdaptiveSchedule was removed in Qiskit 1.0.0; deprecated in 0.46.0 because it depended on custom BackendProperties "
    "fields that no backend sets.",
    "reference",
    funcs([
        "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule",
        "qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule",
        "qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule.CrosstalkAdaptiveSchedule",
    ]),
    "class_removal",
    "No replacement is documented.",
    [NOTE_CROSSTALK, "git show 0.46.0:qiskit/transpiler/passes/__init__.py lines 86, 229"],
    True,
    "No upstream replacement is documented.",
)

# 23. qiskit.transpiler.synthesis removed -------------------------------------------------
ref(
    "The qiskit.transpiler.synthesis module was removed in Qiskit 1.0.0 (commit 1c20b8420); deprecated in 0.46.0. "
    "Its AQC and CNOT-synthesis helpers moved into qiskit.synthesis.",
    "import",
    funcs(["qiskit.transpiler.synthesis"]),
    None,
    "graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh (both exist at 1.0.0). "
    "aqc -> qiskit.synthesis.unitary.aqc; AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin (0.46.0 note).",
    [NOTE_TRANSPILE_SYN, NOTE_COMMIT_TS, "git ls-tree -r 1.0.0 qiskit/transpiler/synthesis (empty)", "1.0.0 qiskit/synthesis/linear_phase/cnot_phase_synth.py: synth_cnot_phase_aam"],
    False,
)

# 24. quantum_info.synthesis removed ---------------------------------------------------------
ref(
    "The qiskit.quantum_info.synthesis module was removed in Qiskit 1.0.0 (commit 53581108f); deprecated in 0.46.0. "
    "OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer and two_qubit_cnot_decompose moved to qiskit.synthesis. "
    "Quaternion is still importable from qiskit.quantum_info. cnot_rxx_decompose was deprecated with no public replacement.",
    "import",
    funcs(["qiskit.quantum_info.synthesis"]),
    None,
    "Before: from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer. After: from qiskit.synthesis import OneQubitEulerDecomposer "
    "(likewise TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose; all exported by qiskit.synthesis at 1.0.0). "
    "Quaternion: from qiskit.quantum_info import Quaternion.",
    [NOTE_QUANTUM_INFO_SYN, NOTE_COMMIT_QI, "1.0.0 qiskit/synthesis/__init__.py exports", "1.0.0 qiskit/quantum_info/__init__.py exports Quaternion"],
    True,
    "cnot_rxx_decompose has no public replacement in the sources; clients using it need manual handling.",
)

# 25. qiskit.visualization.qcstyle removed --------------------------------------------------------
ref(
    "The module qiskit.visualization.qcstyle was removed in Qiskit 1.0.0; deprecated in 0.46.0.",
    "import",
    funcs(["qiskit.visualization.qcstyle"]),
    None,
    "Before: from qiskit.visualization.qcstyle import ... After: from qiskit.visualization.circuit.qcstyle import ... "
    "(0.46.0 note; the module exists at 1.0.0).",
    [NOTE_PREP, "git ls-tree 1.0.0 qiskit/visualization/circuit/qcstyle.py"],
    False,
)

# 26. qiskit.extensions removed ----------------------------------------------------------------------
ref(
    "The qiskit.extensions package was removed in Qiskit 1.0.0 (its __init__.py, exceptions.py, quantum_initializer and simulator "
    "subpackages are deleted). 0.45 made it pending deprecation and 0.46.0 deprecated it; the gate classes moved to qiskit.circuit.library.",
    "import",
    funcs(["qiskit.extensions"]),
    None,
    "Before: from qiskit.extensions import UnitaryGate, Initialize, Isometry, UCGate, DiagonalGate, HamiltonianGate, UCRXGate, "
    "UCRYGate, UCRZGate, UCPauliRotGate, MCGupDiag. After: the same names from qiskit.circuit.library (exported at 1.0.0). "
    "SingleQubitUnitary -> UnitaryGate (0.45 note). Snapshot has no replacement in the library (the note points to Aer save instructions).",
    [NOTE_EXT, "releasenotes/notes/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml", "git diff --name-status 0.46.0 1.0.0 -- qiskit/extensions"],
    True,
    "qiskit.extensions.Snapshot and ExtensionError have no in-library replacement documented; Snapshot users are pointed to Aer save instructions.",
)

# 27. qiskit.providers.basicaer removed ---------------------------------------------------------------
ref(
    "The qiskit.providers.basicaer module and all of its classes were removed in Qiskit 1.0.0; deprecated in 0.46.0 in favour of "
    "qiskit.providers.basic_provider.",
    "import",
    funcs(["qiskit.providers.basicaer"]),
    None,
    "Migration table in the 0.46.0 note: BasicAerProvider -> BasicProvider; BasicAerJob -> BasicProviderJob; QasmSimulatorPy -> "
    "BasicSimulator; UnitarySimulatorPy -> quantum_info.Operator; StatevectorSimulatorPy -> quantum_info.Statevector. "
    "The provider is not exposed as a global; use: from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend(...).",
    [NOTE_BASICAER, "git ls-tree -r 0.46.0 qiskit/providers/basicaer; absent at 1.0.0"],
    False,
)

# 28. qiskit.BasicAer and qiskit.Aer lazy globals removed -------------------------------------------
ref(
    "The top-level attributes qiskit.BasicAer and qiskit.Aer were removed in Qiskit 1.0.0. qiskit/__init__.py at 0.46.0 defined a lazy "
    "BasicAer import and an AerWrapper for Aer; neither is present at 1.0.0. Deprecated in 0.46.0.",
    "reference",
    funcs(["qiskit.BasicAer", "qiskit.Aer"]),
    "alias_removal",
    "Before: from qiskit import Aer / BasicAer. After: from qiskit_aer import Aer (external drop-in, per the 0.46.0 note); for the basic "
    "simulator use qiskit.providers.basic_provider.BasicProvider.",
    [NOTE_PREP, "git show 0.46.0:qiskit/__init__.py lines 121-240", "git diff 0.46.0 1.0.0 -- qiskit/__init__.py"],
    True,
    "The qiskit_aer replacement is outside this clone; its availability and API are not verified here.",
)

# 29. FakeProvider family and named fake backends removed -------------------------------------------
FAKE_NAMES_046 = [
    "FakeProviderForBackendV2", "FakeProvider", "FakeProviderFactory", "FakeQasmSimulator", "FakeJob", "FakeQobj",
    "FakeBackendV2", "FakeBackend5QV2", "FakeMumbaiFractionalCX", "ConfigurableFakeBackend",
    "FakeAlmadenV2", "FakeArmonkV2", "FakeAthensV2", "FakeAuckland", "FakeBelemV2", "FakeBoeblingenV2", "FakeBogotaV2",
    "FakeBrooklynV2", "FakeBurlingtonV2", "FakeCairoV2", "FakeCambridgeV2", "FakeCasablancaV2", "FakeEssexV2", "FakeGeneva",
    "FakeGuadalupeV2", "FakeHanoiV2", "FakeJakartaV2", "FakeJohannesburgV2", "FakeKolkataV2", "FakeLagosV2", "FakeLimaV2",
    "FakeLondonV2", "FakeManhattanV2", "FakeManilaV2", "FakeMelbourneV2", "FakeMontrealV2", "FakeMumbaiV2", "FakeNairobiV2",
    "FakeOslo", "FakeOurenseV2", "FakeParisV2", "FakePerth", "FakePrague", "FakePoughkeepsieV2", "FakeQuitoV2",
    "FakeRochesterV2", "FakeRomeV2", "FakeSantiagoV2", "FakeSherbrooke", "FakeSingaporeV2", "FakeSydneyV2", "FakeTorontoV2",
    "FakeValenciaV2", "FakeVigoV2", "FakeWashingtonV2", "FakeYorktownV2", "FakeAlmaden", "FakeArmonk", "FakeAthens",
    "FakeBelem", "FakeBoeblingen", "FakeBogota", "FakeBrooklyn", "FakeBurlington", "FakeCairo", "FakeCambridge",
    "FakeCasablanca", "FakeEssex", "FakeGuadalupe", "FakeHanoi", "FakeJakarta", "FakeJohannesburg", "FakeKolkata",
    "FakeLagos", "FakeLima", "FakeLondon", "FakeManhattan", "FakeManila", "FakeMelbourne", "FakeMontreal", "FakeMumbai",
    "FakeNairobi", "FakeOurense", "FakeParis", "FakePoughkeepsie", "FakeQuito", "FakeRochester", "FakeRome",
    "FakeRueschlikon", "FakeSantiago", "FakeSingapore", "FakeSydney", "FakeTenerife", "FakeTokyo", "FakeToronto",
    "FakeValencia", "FakeVigo", "FakeWashington", "FakeYorktown",
]
ref(
    "The FakeProvider family and the named provider-specific fake backends in qiskit.providers.fake_provider were removed in "
    "Qiskit 1.0.0 (commit 84f0d9bf7). They were deprecated in 0.46.0 and migrated to qiskit-ibm-runtime. Names still exported at "
    "1.0.0 include GenericBackendV2, FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q and the V1 fakes "
    "Fake5QV1 ... Fake127QPulseV1.",
    "reference",
    funcs(["qiskit.providers.fake_provider." + n for n in FAKE_NAMES_046]),
    "class_removal",
    "Before: from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke; backend = FakeProvider().get_backend('fake_ourense'). "
    "After (0.46.0 note): from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke. For generic test backends use "
    "GenericBackendV2(num_qubits=N) from qiskit.providers.fake_provider.",
    [NOTE_FAKE, NOTE_COMMIT_FAKE, "git show 0.46.0:qiskit/providers/fake_provider/__init__.py (export list)", "1.0.0 fake_provider/__init__.py exports"],
    True,
    "The replacement lives in qiskit-ibm-runtime, outside this clone; those backends' results are not verified here.",
)

# 30. FakeBackend5QV2 / FakeBackendV2 -> GenericBackendV2 ---------------------------------------------
ref(
    "FakeBackendV2 and FakeBackend5QV2 (the special-purpose V2 test fakes) were removed from qiskit.providers.fake_provider in "
    "Qiskit 1.0.0; deprecated in 0.46.0 and superseded by GenericBackendV2.",
    "reference",
    [
        {"fqn": "qiskit.providers.fake_provider.FakeBackendV2", "member": None},
        {"fqn": "qiskit.providers.fake_provider.FakeBackend5QV2", "member": None},
    ],
    "class_removal",
    "Before: from qiskit.providers.fake_provider import FakeBackend5QV2; backend = FakeBackend5QV2(). After: "
    "from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5).",
    [NOTE_FAKE, "git show 0.46.0:qiskit/providers/fake_provider/__init__.py (FakeBackendV2, FakeBackend5QV2)"],
    True,
    "The 0.46.0 note warns that GenericBackendV2 produces different results from FakeBackend5QV2; any test that depends on exact results must be re-baselined.",
)

# 31. Primitive result members removed ------------------------------------------------------------
ref(
    "SamplerResult and EstimatorResult lost the decompose(), experiments and num_experiments members in Qiskit 1.0.0 (they came from the "
    "base result class and were deprecated in 0.46.0; the base result is now private as _BasePrimitiveResult).",
    "reference",
    members(
        [
            "qiskit.primitives.SamplerResult",
            "qiskit.primitives.EstimatorResult",
            "qiskit.primitives.base.sampler_result.SamplerResult",
            "qiskit.primitives.base.estimator_result.EstimatorResult",
        ],
        ["decompose", "experiments", "num_experiments"],
        uncertain=["experiments", "num_experiments"],
    ),
    "method_removal",
    "The sources give no replacement for these helpers; use the result's own fields (data / metadata) directly.",
    [NOTE_RESULT, "git show 0.46.0:qiskit/primitives/base/base_result.py lines 65-90", "git grep 'def (num_experiments|experiments|decompose)' 1.0.0 -- qiskit/primitives (empty)"],
    True,
    "The sources do not name a replacement for these helpers; the fix depends on how the client used them.",
)

# 32. Estimator implicit dense-operator conversion removed ----------------------------------------
ref(
    "Passing a dense BaseOperator (not a Pauli-based operator) as an Estimator observable was converted implicitly to a SparsePauliOp; "
    "the conversion was deprecated in 0.46.0 and is gone at 1.0.0 (the SparsePauliOp.from_operator call in primitives/utils.py no longer exists).",
    "call",
    [
        {"fqn": "qiskit.primitives.Estimator", "member": "run", "uncertain": False},
    ],
    None,
    "Before: estimator.run(circuits, observables=[Operator(...)]). After: explicitly convert: "
    "observables=[SparsePauliOp.from_operator(op)] (0.46.0 deprecation message).",
    [NOTE_PREP, "git show 0.46.0:qiskit/primitives/utils.py lines 84-98 (DeprecationWarning path)", "git grep from_operator 1.0.0 -- qiskit/primitives (empty)"],
    False,
)

# 33. utils algorithm helpers removed ---------------------------------------------------------------
ALG_UTILS = [
    "algorithm_globals", "QuantumInstance", "summarize_circuits", "get_entangler_map", "validate_entangler_map",
    "has_ibmq", "has_aer", "name_args",
]
ref(
    "The qiskit.utils helpers used by qiskit.algorithms and qiskit.opflow were removed in Qiskit 1.0.0: algorithm_globals, "
    "QuantumInstance, summarize_circuits, get_entangler_map, validate_entangler_map, has_ibmq, has_aer and name_args. Their modules are "
    "deleted between the tags (algorithm_globals.py, quantum_instance.py, circuit_utils.py, entangler_map.py, backend_utils.py, "
    "name_unnamed_args.py, validation.py, arithmetic.py, run_circuits.py, measurement_error_mitigation.py).",
    "reference",
    funcs(["qiskit.utils." + n for n in ALG_UTILS]),
    "alias_removal",
    "The 0.45 note points to qiskit_algorithms.utils for algorithm_globals and validation helpers (external package, not verified here). "
    "Legacy functionality was not migrated.",
    [NOTE_ALG_UTILS, NOTE_ALG, "git show 0.46.0:qiskit/utils/__init__.py lines 71-91", "git show 1.0.0:qiskit/utils/__init__.py (no such names)"],
    True,
    "qiskit_algorithms is an external package; the replacements' names and signatures are not confirmed in this clone.",
)

# 34. qiskit.algorithms and qiskit.opflow removed ----------------------------------------------------
ref(
    "The qiskit.algorithms package was removed in Qiskit 1.0.0 following its 0.44 deprecation; the primitive-based algorithms moved to "
    "the standalone qiskit_algorithms package. qiskit.opflow was also removed (its whole directory is deleted between the tags); "
    "0.46.0 had already deprecated the opflow package and its helpers.",
    "import",
    funcs(["qiskit.algorithms", "qiskit.opflow"]),
    None,
    "qiskit.algorithms -> qiskit_algorithms (external package; the 1.0.0 note names it). qiskit.opflow has no migration path in the notes; "
    "the 0.46.0 note recommends the primitives (Estimator/Sampler) and quantum_info operators.",
    [NOTE_ALG, "git diff --name-status 0.46.0 1.0.0 -- qiskit/algorithms qiskit/opflow (all deleted)", NOTE_PREP],
    True,
    "qiskit_algorithms is external and its names are not verified in this clone. No direct opflow -> primitives mapping is documented.",
)

# ---- environment / dependency BCs -------------------------------------------------------------------
ref(
    "symengine is now a hard requirement on every platform in Qiskit 1.0.0 (previously optional where there were no wheels, with sympy as fallback). "
    "32-bit Linux and Windows (Python < 3.10) moved from Tier 2 to Tier 3 support, and i686, 32-bit Windows and s390x need to build symengine from source.",
    "environment",
    None,
    None,
    "Install symengine>=0.11 on all platforms; on i686/32-bit Windows/s390x build symengine from source.",
    [NOTE_SYMENGINE, NOTE_PLAT, "git diff 0.46.0 1.0.0 -- requirements.txt"],
    False,
)
ref(
    "The minimum rustworkx version rose from 0.13.0 to 0.14.0 in Qiskit 1.0.0 (for the token_swapper PermutationGate plugin). "
    "The typing-extensions requirement is no longer conditional on Python < 3.11.",
    "environment",
    None,
    None,
    "Require rustworkx>=0.14.0 in the client's dependency declarations if Qiskit is installed.",
    [NOTE_TOKEN, "git diff 0.46.0 1.0.0 -- requirements.txt"],
    False,
)
ref(
    "psutil and ply were removed as Qiskit dependencies in 1.0.0. Qiskit no longer detects physical CPU count / memory via psutil, so the default "
    "number of processes used by parallel_map, transpile and PassManager.run can differ from 0.46.0.",
    "environment",
    None,
    None,
    "Set num_processes explicitly on transpile() (new argument), or set QISKIT_NUM_PROCS / the user config num_processes, where the process count matters.",
    [NOTE_PSUTIL, "git diff 0.46.0 1.0.0 -- requirements.txt", "git diff 0.46.0 1.0.0 -- qiskit/compiler/transpiler.py (num_processes)"],
    False,
)
ref(
    "Building Qiskit from source now needs Rust 1.70 (the MSRV was 1.64 in 0.45.x and 0.46.0).",
    "environment",
    None,
    None,
    "Use a Rust toolchain >= 1.70 when building from source.",
    [NOTE_MSRV],
    False,
)
ref(
    "The minimum macOS version for the precompiled wheels is 10.12 in Qiskit 1.0.0 (previously 10.9 for macOS x86_64 binary wheels).",
    "environment",
    None,
    None,
    "Run on macOS >= 10.12 for the published wheels, or build from source on older macOS.",
    [NOTE_PLAT],
    False,
)

with open(OUT, "w") as fh:
    json.dump({"breaking_changes": BCS}, fh, indent=2)
    fh.write("\n")

print("wrote", len(BCS), "breaking changes to", OUT)
