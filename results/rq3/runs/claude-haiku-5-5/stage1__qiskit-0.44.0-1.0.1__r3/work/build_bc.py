"""Author the qiskit 0.44.0 -> 1.0.1 breaking-change list (Stage 1 scratch).

Every entry below was checked against the library clone: the named entity is
present at the old tag (0.25.0) and absent, moved or changed at the new tag
(1.0.1). Entries the sources contradict are kept only in the candidate list,
flagged, and left out of the final list. Run with: python -I build_bc.py
"""
import json
import os

WORK = os.path.dirname(os.path.abspath(__file__))

NOTES_045 = "releasenotes/notes/0.45/"
NOTES_10 = "releasenotes/notes/1.0/"


def mod(fqn):
    return {"fqn": fqn, "member": None}


def mem(fqn, name, uncertain=True):
    # __init__ is the class call itself: no receiver tracing needed, so no `?`.
    if name == "__init__":
        uncertain = False
    return {"fqn": fqn, "member": name, "uncertain": uncertain}


def bc(bc_type, otype, targets, adapt, desc, refs, flag=False, info="", argf=None):
    changed = {"type": otype}
    if targets:
        changed["targets"] = targets
    if argf:
        changed["argFilters"] = argf
    return {
        "bc_type": bc_type,
        "Changed_object": changed,
        "BC_description": desc,
        "Reference": refs,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info if flag else "",
    }


QI = "qiskit.circuit.QuantumCircuit"
TRANSPILER_PM = "qiskit.transpiler.PassManager"

# (1) Packages, modules and aliases ------------------------------------------
BCS = []

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.extensions")],
    "from qiskit.extensions import UnitaryGate -> from qiskit.circuit.library import UnitaryGate. "
    "The same move applies to Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, "
    "UCRZGate, DiagonalGate and HamiltonianGate. SingleQubitUnitary -> UnitaryGate (single qubit).",
    "Removed in 1.0 after pending deprecation in 0.45 and deprecation in 0.46. The objects it "
    "re-exported moved to qiskit.circuit.library. Snapshot, SingleQubitUnitary and ExtensionError "
    "have no terra replacement of the same kind. Verified: qiskit/extensions/__init__.py exists at "
    "0.25.0 and re-exports Initialize, SingleQubitUnitary, UCPauliRotGate, UCRXGate, UCRYGate, "
    "UCRZGate, UnitaryGate, HamiltonianGate, Snapshot; the package is absent at 1.0.1, while "
    "qiskit.circuit.library exports UnitaryGate, Initialize, Isometry, UCGate, UCPauliRotGate, "
    "UCRXGate, UCRYGate, UCRZGate, DiagonalGate and HamiltonianGate at 1.0.1.",
    [NOTES_045 + "deprecate-extensions-d7ab3fca19962e2e.yaml (0.45)",
     NOTES_10 + "remove-extensions-ce520ba419c93c58.yaml (1.0)",
     "0.25.0:qiskit/extensions/__init__.py"],
    flag=True,
    info="No terra replacement for Snapshot (superseded by Aer save instructions, outside this "
         "library) or ExtensionError. The per-class mapping is by class name; only UnitaryGate and "
         "Initialize are confirmed as exported from qiskit.circuit.library at 1.0.1 by this check.",
))

BCS.append(bc(
    "method_removal", "reference",
    [mem(QI, n) for n in ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso",
                          "uc", "ucrx", "ucry", "ucrz"]],
    "Append the instruction instead of calling the method: qc.ucrx(theta, ctrl, tgt) -> "
    "qc.append(UCRXGate(angles), [ctrl_qubits..., tgt]) with UCRXGate from qiskit.circuit.library; "
    "likewise UCRYGate, UCRZGate, UCGate, UnitaryGate (squ), Isometry (iso/isometry), "
    "DiagonalGate (diagonal), HamiltonianGate (hamiltonian). snapshot has no terra replacement.",
    "These QuantumCircuit methods were attached by qiskit.extensions at import time in 0.25 "
    "(e.g. QuantumCircuit.isometry = iso in extensions/quantum_initializer/isometry.py:627, "
    "QuantumCircuit.ucry = ucry in ucry.py:94) and are removed in 1.0 (1.0 note: 'these operations "
    "can still be performed by appending the appropriate instruction'). Verified: each def or "
    "attachment exists at 0.25.0 and none exists on QuantumCircuit at 1.0.1.",
    [NOTES_10 + "remove-extensions-ce520ba419c93c58.yaml (1.0)",
     "0.25.0:qiskit/extensions/quantum_initializer/{squ,diagonal,uc,ucrx,ucry,ucrz,isometry}.py",
     "0.25.0:qiskit/extensions/simulator/snapshot.py:67"],
    flag=True,
    info="The 1.0 note gives no per-method Before->After; the mapping to instruction classes is "
         "inferred from class names. snapshot has no terra replacement.",
))

BCS.append(bc(
    "method_removal", "reference",
    [mem(QI, "cnot"), mem(QI, "toffoli"), mem(QI, "fredkin"), mem(QI, "mct"), mem(QI, "i")],
    "qc.cnot(a, b) -> qc.cx(a, b); qc.toffoli(a, b, c) -> qc.ccx(a, b, c); "
    "qc.fredkin(c, a, b) -> qc.cswap(c, a, b); qc.mct(...) -> qc.mcx(...); qc.i(q) -> qc.id(q).",
    "Deprecated in 0.45 (duplicate gate methods) and removed in 1.0. Verified: 'def cnot(', "
    "'def toffoli(', 'def fredkin(', 'def mct(' and 'def i(self' exist in "
    "0.25.0:qiskit/circuit/quantumcircuit.py and none of them exists at 1.0.1.",
    [NOTES_045 + "deprecate-duplicates-a871f83bbbe1c96f.yaml (0.45)",
     NOTES_10 + "remove-extensions-ce520ba419c93c58.yaml (1.0)"],
))

BCS.append(bc(
    "method_removal", "reference", [mem(QI, "bind_parameters")],
    "qc.bind_parameters(values) -> qc.assign_parameters(values) (drop-in with the same defaults).",
    "Deprecated in 0.45, removed in 1.0. Verified: 'def bind_parameters(' at "
    "0.25.0:qiskit/circuit/quantumcircuit.py:2892 and absent from QuantumCircuit at 1.0.1 "
    "(assign_parameters exists there). The name also exists on operator_base in opflow, which is "
    "a different class.",
    [NOTES_045 + "deprecate-bind-parameters-283c94069e8a9142.yaml (0.45)",
     NOTES_10 + "remove-bind-parameters-13da38072c28a881.yaml (1.0)"],
))

BCS.append(bc(
    "method_removal", "reference",
    [mem(QI, "qasm"), mem("qiskit.circuit.Instruction", "qasm"),
     mem("qiskit.circuit.QuantumRegister", "qasm"), mem("qiskit.circuit.ClassicalRegister", "qasm")],
    "circuit.qasm() -> qiskit.qasm2.dumps(circuit) (qiskit.qasm2 is in qiskit 1.0). Register-level "
    "qasm() calls have no per-register replacement: export the circuit that contains them.",
    "Removed in 1.0 (deprecated 0.45/0.46). Verified: 'def qasm(' exists on QuantumCircuit "
    "(quantumcircuit.py:1601), Instruction (instruction.py:459), QuantumRegister "
    "(quantumregister.py:69) and ClassicalRegister (classicalregister.py:68) at 0.25.0; no 'def "
    "qasm(' remains in qiskit/circuit at 1.0.1. qiskit/qasm2/export.py:125 defines dumps(circuit) "
    "at 1.0.1.",
    [NOTES_10 + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml (1.0)",
     NOTES_10 + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0)",
     NOTES_10 + "rollup-removals-ce8326ea90c0ad99.yaml (1.0)"],
    flag=True,
    info="Instruction.qasm and the gate-level qasm (e.g. XGate.qasm) have no per-instruction "
         "replacement in the notes; only the circuit-level qasm2.dumps is given.",
))

BCS.append(bc(
    "field_removal", "reference", [mem(QI, "header"), mem(QI, "extension_lib")],
    "Delete the reads. The notes give no replacement: these were OpenQASM 2 exporter internals.",
    "Removed in 1.0 after deprecation in 0.45. Verified: class attributes 'header = \"OPENQASM 2.0;\"' "
    "(quantumcircuit.py:217) and 'extension_lib = ...' (quantumcircuit.py:218) at 0.25.0; neither "
    "appears in quantumcircuit.py at 1.0.1.",
    [NOTES_045 + "qasm2-new-api-4e1e4803d6a5a175.yaml (0.45)",
     NOTES_10 + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml (1.0)"],
))

BCS.append(bc(
    "field_removal", "reference",
    [mem("qiskit.circuit.Register", "name_format"), mem("qiskit.circuit.QuantumRegister", "name_format"),
     mem("qiskit.circuit.ClassicalRegister", "name_format")],
    "Delete the uses. Register names are no longer restricted by a format.",
    "Removed in 1.0 after deprecation in 0.40. Verified: 'name_format = _NameFormat()' at "
    "0.25.0:qiskit/circuit/register.py:56 with its deprecation warning; no name_format at 1.0.1.",
    [NOTES_10 + "rollup-removals-ce8326ea90c0ad99.yaml (1.0)"],
))

BCS.append(bc(
    "field_removal", "reference",
    [mem("qiskit.circuit.Bit", "register"), mem("qiskit.circuit.Bit", "index"),
     mem("qiskit.circuit.Qubit", "register"), mem("qiskit.circuit.Qubit", "index"),
     mem("qiskit.circuit.Clbit", "register"), mem("qiskit.circuit.Clbit", "index")],
    "qubit.index / qubit.register -> qc.find_bit(qubit): BitLocations(index, registers) from "
    "quantumcircuit.py (namedtuple at line 73). The bit is only meaningful inside one circuit.",
    "Removed in 1.0 after deprecation in 0.25. Verified: 'def register(self)' and 'def index(self)' "
    "properties on Bit (0.25.0:qiskit/circuit/bit.py:72,94); bit.py has neither at 1.0.1, and "
    "QuantumCircuit.find_bit exists at 1.0.1 (quantumcircuit.py:1535).",
    [NOTES_10 + "fixes_10744-83e5f33f5db74a22.yaml (1.0)"],
))

BCS.append(bc(
    "field_removal", "reference",
    [mem("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits")],
    "comparator.num_ancilla_qubits -> comparator.num_ancillas.",
    "Removed in 1.0 after deprecation in 0.23. Verified: IntegerComparator (BlueprintCircuit) defines "
    "num_ancilla_qubits at 0.25.0:integer_comparator.py:104; no such def in that file at 1.0.1.",
    [NOTES_10 + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml (1.0)"],
))

BCS.append(bc(
    None, "read",
    [mem("qiskit.circuit.library.PolynomialPauliRotations", "num_ancilla_qubits")],
    "poly.num_ancilla_qubits -> poly.num_ancillas (same value).",
    "Silent change, not a removal error. The deprecated override in PolynomialPauliRotations "
    "returned self.num_ancillas (0.25.0:polynomial_pauli_rotations.py:233). At 1.0.1 the override is "
    "gone and the attribute resolves to FunctionalPauliRotations.num_ancilla_qubits, which returns 0 "
    "(functional_pauli_rotations.py:108, unchanged). Code that reads it gets 0 without an error.",
    [NOTES_045 + "num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml (0.45)",
     "0.25.0:qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py:233",
     "1.0.1:qiskit/circuit/library/arithmetic/functional_pauli_rotations.py:108"],
))

BCS.append(bc(
    "field_removal", "reference", [mem("qiskit.transpiler.Target", "aquire_alignment")],
    "target.aquire_alignment -> target.acquire_alignment.",
    "Removed in 1.0 after deprecation in 0.43 (typo alias). Verified: the 'aquire_alignment' property "
    "with setter exists on Target at 0.25.0 (target.py:1147-1157, deprecate_arg at 245); no "
    "'aquire_alignment' at 1.0.1, and acquire_alignment is the Target init argument there.",
    [NOTES_10 + "deprecate_aquire_alignment-28f64480ed838328.yaml (1.0)"],
))

BCS.append(bc(
    "field_removal", "reference",
    [mem(TRANSPILER_PM, "passes"), mem("qiskit.transpiler.StagedPassManager", "passes")],
    "pm.passes -> [t for t in pm.to_flow_controller().tasks] (to_flow_controller at "
    "passmanager.py:399 and .tasks at passmanager/flow_controllers.py:40 at 1.0.1).",
    "Removed in 1.0 (deprecated 0.45). Verified: 'def passes(self)' properties on PassManager "
    "(0.25.0:passmanager.py:322) and StagedPassManager (passmanager.py:526); no such property at "
    "1.0.1.",
    [NOTES_10 + "upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0)",
     NOTES_045 + "add-passmanager-module-3ae30cff52cb83f1.yaml (0.45)"],
))

BCS.append(bc(
    "method_removal", "reference",
    [mem("qiskit.pulse.ScheduleBlock", "scoped_parameters"),
     mem("qiskit.pulse.ScheduleBlock", "search_parameters")],
    "block.scoped_parameters() / search_parameters(regex) -> block.parameters, and iterate "
    "block.references to tell subroutines apart (ScheduleBlock.parameters exists at 1.0.1).",
    "Removed in 1.0. Verified: 'def scoped_parameters(self)' (0.25.0:pulse/schedule.py:1228) and "
    "'def search_parameters' (schedule.py:1626) are methods of ScheduleBlock (class starts at line "
    "819); neither exists at 1.0.1.",
    [NOTES_10 + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml (1.0)"],
))

PULSE_BUILDER_REMOVED = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings",
                         "active_circuit_scheduler_settings", "transpiler_settings",
                         "circuit_scheduler_settings"]
BCS.append(bc(
    "method_removal", "reference", [mod("qiskit.pulse.builder." + n) for n in PULSE_BUILDER_REMOVED],
    "Build the circuit outside the pulse builder: qc = transpile(qc, backend); sched = "
    "schedule(qc, backend); then embed with `with pulse.build(backend) as s: pulse.call(sched)`. "
    "backend.target['x'][(0,)].calibration gives the x schedule.",
    "Removed in 1.0 after deprecation in 0.46 (circuits and gates injected into pulse contexts). "
    "Verified: each 'def name(' exists in 0.25.0:qiskit/pulse/builder.py (call_gate :2552, cx :2605, "
    "u1 :2630, u2 :2657, u3 :2684, x :2711, active_transpiler_settings :1200, "
    "active_circuit_scheduler_settings :1226, transpiler_settings :1511, circuit_scheduler_settings "
    ":1543); none is defined in 1.0.1 builder.py, which still has call (:1703).",
    [NOTES_10 + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (1.0)"],
    flag=True,
    info="The note shows the pulse.call / schedule pattern for circuits, not a replacement for each "
         "gate helper (x, cx, u1-u3 and call_gate); those need a pulse-level rewrite per client.",
))

for kw in ["default_transpiler_settings", "default_circuit_scheduler_settings"]:
    BCS.append(bc(
        "optional_param_removal", "call", [mod("qiskit.pulse.builder.build")],
        "Remove the keyword: build transpiles and schedules the circuit outside the builder "
        "(transpile(...) then schedule(...)) and passes the result to pulse.call.",
        "Removed in 1.0 with the legacy pulse-builder circuit injection. Verified: 0.25.0 "
        "pulse/builder.py build() has the keyword-only parameter " + kw + "; 1.0.1 build() is "
        "build(backend, schedule, name, default_alignment) and rejects it.",
        [NOTES_10 + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (1.0)"],
        argf={"keywords": [kw]},
    ))

BCS.append(bc(
    "class_removal", "reference",
    [mod("qiskit.pulse.Call"), mod("qiskit.pulse.instructions.Call")],
    "No replacement instruction. Call a schedule from a builder context with pulse.call(schedule); "
    "a Call instruction object in client code has no direct equivalent.",
    "Removed in 1.0 after deprecation in 0.45/1.0. Verified: 'class Call(instruction.Instruction)' "
    "at 0.25.0:qiskit/pulse/instructions/call.py:24 and exported from qiskit/pulse/__init__.py:131; "
    "no class Call at 1.0.1.",
    [NOTES_10 + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml (1.0)"],
))

BCS.append(bc(
    "class_removal", "reference",
    [mod("qiskit.pulse.library.ParametricPulse"), mod("qiskit.pulse.ParametricPulse"),
     mod("qiskit.pulse.library.parametric_pulses")],
    "isinstance(p, ParametricPulse) -> isinstance(p, SymbolicPulse) (qiskit.pulse.SymbolicPulse, "
    "exported at 1.0.1); the library pulses (Gaussian, Drag, Constant, ...) are SymbolicPulse classes.",
    "Removed in 1.0, deprecated since 0.39. Verified: 'class ParametricPulse(Pulse)' at "
    "0.25.0:qiskit/pulse/library/parametric_pulses.py:54 and exported from qiskit/pulse/__init__.py:156 "
    "and pulse/library/__init__.py:116; no ParametricPulse at 1.0.1.",
    [NOTES_10 + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml (1.0)"],
    flag=True,
    info="Attribute and constructor compatibility of the Gaussian/Drag/... SymbolicPulse classes with "
         "the old ParametricPulse subclasses was not compared in this pass.",
))

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.pulse.library.discrete")],
    "from qiskit.pulse.library.discrete import gaussian -> from qiskit.pulse.library import Gaussian "
    "(symbolic pulse class); see the function BC for the per-name mapping.",
    "Removed in 1.0 after deprecation in 0.46. Verified: qiskit/pulse/library/discrete.py exists at "
    "0.25.0 and is absent at 1.0.1.",
    [NOTES_10 + "remove-discrete-pulse-library-d7aa098a528161df.yaml (1.0)"],
))

PULSE_DISCRETE_FUNCS = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin",
                        "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]
BCS.append(bc(
    "method_removal", "reference", [mod("qiskit.pulse.library." + n) for n in PULSE_DISCRETE_FUNCS],
    "Use the SymbolicPulse classes exported by qiskit.pulse.library: Constant, Square, Sawtooth, "
    "Triangle, Cos, Sin, Gaussian, GaussianDeriv, Sech, SechDeriv, GaussianSquare, Drag. The "
    "function-to-class argument mapping is not checked here.",
    "Removed from qiskit.pulse.library in 1.0. Verified: the 13 functions are re-exported by "
    "0.25.0:qiskit/pulse/library/__init__.py (from .discrete import ...) and are absent from the "
    "1.0.1 import block, which exports the symbolic classes instead.",
    [NOTES_10 + "remove-discrete-pulse-library-d7aa098a528161df.yaml (1.0)"],
    flag=True,
    info="zero has no counterpart named in the note. The argument-level mapping from each discrete "
         "function to its symbolic class has not been checked against the 1.0.1 signatures.",
))

VIZ_PULSE_CLASSES = ["qiskit.visualization.pulse.qcstyle.SchedStyle",
                     "qiskit.visualization.pulse.qcstyle.PulseStyle",
                     "qiskit.visualization.pulse.matplotlib.EventsOutputChannels",
                     "qiskit.visualization.pulse.matplotlib.WaveformDrawer",
                     "qiskit.visualization.pulse.matplotlib.ScheduleDrawer"]
BCS.append(bc(
    "class_removal", "reference", [mod(n) for n in VIZ_PULSE_CLASSES],
    "Use qiskit.visualization.pulse_drawer (pulse_v2.draw re-exported at 1.0.1, visualization/__init__.py:276).",
    "Removed in 1.0 after deprecation in 0.40. Verified: the classes exist at 0.25.0 in "
    "visualization/pulse/qcstyle.py (:29, :172) and visualization/pulse/matplotlib.py (:52, :289, "
    ":392); the qiskit/visualization/pulse package is absent at 1.0.1.",
    [NOTES_10 + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml (1.0)"],
))

BCS.append(bc(
    "method_removal", "reference",
    [mod("qiskit.visualization.pulse.interpolation.interp1d"),
     mod("qiskit.visualization.pulse.interpolation.step_wise")],
    "Use qiskit.visualization.pulse_drawer for pulse plots; interpolation helpers have no replacement.",
    "Removed in 1.0 after deprecation in 0.40. Verified: def interp1d (0.25.0:interpolation.py:36) "
    "and def step_wise (interpolation.py:76); the visualization/pulse package is absent at 1.0.1.",
    [NOTES_10 + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml (1.0)"],
))

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.visualization.qcstyle")],
    "from qiskit.visualization.qcstyle import ... -> from qiskit.visualization.circuit.qcstyle import ...",
    "Removed in 1.0 after deprecation in 0.39. Verified: qiskit/visualization/qcstyle.py exists at "
    "0.25.0 and qiskit/visualization/circuit/qcstyle.py exists at both tags.",
    [NOTES_10 + "iqp-default-1.0-d9335e866ac8fdbc.yaml (1.0)"],
))

BCS.append(bc(
    "method_removal", "reference",
    [mod("qiskit.visualization.state_visualization.num_to_latex_ket"),
     mod("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    "Use sympy's nsimplify and latex for the same formatting (note's suggestion).",
    "Removed in 1.0 (removed from 0.40 per the note). Verified: def num_to_latex_ket (0.25.0:"
    "state_visualization.py:1302) and def numbers_to_latex_terms (:1321); neither at 1.0.1.",
    [NOTES_10 + "fix_11143-d32a262538873a9d.yaml (1.0)"],
    flag=True,
    info="The note's replacement is an external library (sympy), not a qiskit API.",
))

PLOT_STATE_RHO = ["qiskit.visualization.plot_state_hinton", "qiskit.visualization.plot_state_city",
                  "qiskit.visualization.plot_state_paulivec", "qiskit.visualization.plot_state_qsphere",
                  "qiskit.visualization.plot_bloch_multivector"]
BCS.append(bc(
    "optional_param_removal", "call", [mod(n) for n in PLOT_STATE_RHO],
    "Drop rho=...: the state argument is the density matrix or statevector to plot.",
    "Removed in 1.0 after deprecation in 0.45 (rho replaced by state). Verified: each function takes "
    "keyword-only rho=None at 0.25.0 (state_visualization.py :40 hinton, :366 city, :626 paulivec, "
    ":798 qsphere, :258 bloch_multivector); none of them takes rho at 1.0.1.",
    [NOTES_045 + "remove_depreciated_0.15_code-ee5c7d343e310888.yaml (0.45)"],
    argf={"keywords": ["rho"]},
))

BCS.append(bc(
    "optional_param_removal", "call", [mem("qiskit.providers.models.PulseBackendConfiguration", "control")],
    "backend_config.control(qubits, channel) -> backend_config.control(qubits). The channel argument "
    "had no replacement in the notes.",
    "Removed in 0.45 (deprecated in 0.33). Verified: "
    "PulseBackendConfiguration.control(self, qubits=None, channel=None) at 0.25.0 "
    "(providers/models/backendconfiguration.py) and control(self, qubits=None) at 1.0.1.",
    [NOTES_045 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (0.45)"],
    flag=True,
    info="channel is the second positional argument; a removal there shifts positional calls. "
         "No replacement is named in the note.",
))

BCS.append(bc(
    "optional_param_removal", "call",
    [mem("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"),
     mem("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho", "__init__")],
    "Drop qubit_channel_mapping and pass target=... (the Target supplies the channel map). The "
    "remaining arguments shift position.",
    "Removed in 0.45 (deprecated in 0.39). Verified: RZXCalibrationBuilder.__init__ at 0.25.0 "
    "(calibration/rzx_builder.py:55) takes (instruction_schedule_map, qubit_channel_mapping, verbose, "
    "target); 1.0.1 takes (instruction_schedule_map, verbose, target).",
    [NOTES_045 + "remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml (0.45)"],
    flag=True,
    info="The note does not say how to derive the target from a qubit_channel_mapping list.",
))

BCS.append(bc(
    "optional_param_removal", "call", [mem(TRANSPILER_PM, "append")],
    "pm.append(task, max_iteration=n) -> wrap the task in a DoWhileController/ConditionalController "
    "and append the controller (max_iteration is not a flow-controller argument at 1.0.1).",
    "Removed in 1.0 (deprecation-era keyword sugar). Verified: PassManager.append(self, passes, "
    "max_iteration=None, **flow_controller_conditions) at 0.25.0 (transpiler/passmanager.py:~"
    "append); at 1.0.1 append(self, passes) only.",
    [NOTES_10 + "upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0)"],
    flag=True,
    info="The note removes the argument without stating its replacement; the correct controller "
         "argument to use is not confirmed here.",
))

BCS.append(bc(
    "var_keyword_removal", "call", [mem(TRANSPILER_PM, "append")],
    "pm.append(task, condition=f, do_while=g) -> "
    "pm.append(ConditionalController(DoWhileController(task, do_while=g), condition=f)).",
    "Removed in 1.0 (keyword sugar for flow controllers deprecated in 0.45). Verified: "
    "0.25.0 PassManager.append accepts **flow_controller_conditions; at 1.0.1 the signature is "
    "append(self, passes) with no **kwargs.",
    [NOTES_045 + "add-passmanager-module-3ae30cff52cb83f1.yaml (0.45)",
     NOTES_10 + "upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0)"],
))

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.transpiler.runningpassmanager")],
    "from qiskit.transpiler.runningpassmanager import ConditionalController -> from qiskit.passmanager "
    "import ConditionalController (also DoWhileController, FlowControllerLinear). Pass all tasks to "
    "the controller constructor; controllers are no longer iterable.",
    "The module is removed in 1.0. The flow controllers moved to qiskit.passmanager (exported at 1.0.1 "
    "from qiskit/passmanager/__init__.py, classes in passmanager/flow_controllers.py). Verified: "
    "0.25.0:qiskit/transpiler/runningpassmanager.py defines FlowControllerLinear (:340), "
    "DoWhileController (:348), ConditionalController (:366); the module is absent at 1.0.1.",
    [NOTES_045 + "add-passmanager-module-3ae30cff52cb83f1.yaml (0.45)",
     NOTES_10 + "upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0)"],
))

BCS.append(bc(
    "class_removal", "reference",
    [mod("qiskit.transpiler.runningpassmanager.FlowController"),
     mod("qiskit.transpiler.runningpassmanager.RunningPassManager")],
    "Use qiskit.passmanager.BasePassManager (PassManager is now a subclass) and the flow controllers "
    "in qiskit.passmanager. RunningPassManager was an alias of FlowControllerLinear.",
    "Removed in 1.0 (RunningPassManager deprecated in 0.45/0.46). Verified: class FlowController "
    "(0.25.0:runningpassmanager.py:255) and class RunningPassManager (:32); the module is absent at 1.0.1.",
    [NOTES_045 + "add-passmanager-module-3ae30cff52cb83f1.yaml (0.45)",
     NOTES_10 + "upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0)"],
))

BCS.append(bc(
    "class_removal", "reference",
    [mod("qiskit.transpiler.fencedobjs.FencedObject"),
     mod("qiskit.transpiler.fencedobjs.FencedPropertySet"),
     mod("qiskit.transpiler.fencedobjs.FencedDAGCircuit")],
    "No replacement: the fenced wrappers are gone. Remove the wrapping; analysis passes must not "
    "modify their input.",
    "Removed in 1.0 (deprecated in 0.46). Verified: classes exist at 0.25.0 in "
    "transpiler/fencedobjs.py (:18, :56, :63); the module is absent at 1.0.1.",
    [NOTES_045 + "add-passmanager-module-3ae30cff52cb83f1.yaml (0.45)",
     NOTES_10 + "upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0)"],
))

BCS.append(bc(
    "class_removal", "reference", [mod("qiskit.transpiler.passes.LinearFunctionsSynthesis")],
    "Use HighLevelSynthesis (the note: a thin wrapper around it since its deprecation in 0.40).",
    "Removed in 1.0 after deprecation in 0.40. Verified: class LinearFunctionsSynthesis(HighLevelSynthesis) "
    "at 0.25.0:transpiler/passes/synthesis/linear_functions_synthesis.py:24, exported from "
    "transpiler/passes/__init__.py; no such class at 1.0.1.",
    [NOTES_10 + "rollup-removals-ce8326ea90c0ad99.yaml (1.0)"],
))

BCS.append(bc(
    "class_removal", "reference",
    [mod("qiskit.transpiler.passes.CXDirection"), mod("qiskit.transpiler.passes.CheckCXDirection")],
    "CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection (both exported from "
    "qiskit.transpiler.passes at 1.0.1, passes/utils/gate_direction.py:43 and check_gate_direction.py:20).",
    "Removed in 0.45 (deprecated in 0.37, Terra 0.21). Verified: transpiler/passes/utils/cx_direction.py:19 "
    "and check_cx_direction.py:19 at 0.25.0; neither class at 1.0.1.",
    [NOTES_045 + "removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45)"],
))

BCS.append(bc(
    "class_removal", "reference", [mod("qiskit.transpiler.passes.BIPMapping")],
    "Install the external qiskit-bip-mapper plugin package and route through the plugin; "
    "the plugin name is not confirmed in this clone.",
    "Removed in 0.45 after deprecation in 0.43 (carried into the 1.0 line). Verified: class BIPMapping "
    "at 0.25.0:transpiler/passes/routing/bip_mapping.py:34, exported from transpiler/passes/__init__.py; "
    "no class at 1.0.1.",
    [NOTES_045 + "remove-deprecated-bip-mapper-e1206c8f905502dd.yaml (0.45)"],
    flag=True,
    info="Plugin usage (routing method name and install extra) is not confirmed from this clone.",
))

BCS.append(bc(
    "class_removal", "reference", [mod("qiskit.transpiler.passes.NoiseAdaptiveLayout")],
    "Use VF2Layout or VF2PostLayout, which set the layout from the backend's noise data (the note "
    "says 'largely superseded', so this is not a drop-in).",
    "Removed in 1.0 after deprecation in 0.46. Verified: class NoiseAdaptiveLayout at 0.25.0:"
    "transpiler/passes/layout/noise_adaptive_layout.py:25 and exported from transpiler/passes/__init__.py; "
    "no class at 1.0.1.",
    [NOTES_10 + "remove-old-noise-passes-7e157023a04f5f16.yaml (1.0)"],
    flag=True,
    info="The 'noise_adaptive' layout_method plugin value is removed too; the migration from its "
         "results to VF2 scoring is not checked.",
))

BCS.append(bc(
    "class_removal", "reference", [mod("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")],
    "No replacement in terra 1.0. The note points to the 0.46.x release for the old pass.",
    "Removed in 1.0 after deprecation in 0.46. Verified: class CrosstalkAdaptiveSchedule at 0.25.0:"
    "transpiler/passes/optimization/crosstalk_adaptive_schedule.py:50 and exported from "
    "transpiler/passes/__init__.py; no class at 1.0.1.",
    [NOTES_10 + "remove-old-noise-passes-7e157023a04f5f16.yaml (1.0)"],
    flag=True,
    info="No in-library replacement; the client must drop the pass or keep its own copy.",
))

BCS.append(bc(
    "class_removal", "reference",
    [mod("qiskit.transpiler.passes.Unroller"), mod("qiskit.transpiler.passes.basis.Unroller")],
    "Use a pass manager with the two passes below (the 1.0 note's example, with the missing comma "
    "fixed):\n    pm = PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), "
    "BasisTranslator(std_eqlib, basis_gates)])\n  where std_eqlib is StandardEquivalenceLibrary "
    "from qiskit.circuit.library.standard_gates.equivalence_library. translation_method='unroller' "
    "is removed too (a value, not locatable by name).",
    "Removed in 1.0 after deprecation in 0.45. Verified: class Unroller at 0.25.0:transpiler/passes/"
    "basis/unroller.py:22 and exported from transpiler/passes/__init__.py:57; no class at 1.0.1. "
    "UnrollCustomDefinitions and BasisTranslator are exported at 1.0.1. At 0.25.0 "
    "preset_passmanagers/common.py accepted translation_method='unroller'.",
    [NOTES_045 + "deprecate-unroller-2081d35d6d83e7e9.yaml (0.45)",
     NOTES_10 + "remove-deprecated-unroller-4693330708c681e0.yaml (1.0)"],
))

BCS.append(bc(
    "alias_removal", "reference",
    [mod("qiskit.transpiler.passes.scheduling.calibration_creators"),
     mod("qiskit.transpiler.passes.scheduling.rzx_templates")],
    "from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder -> "
    "from qiskit.transpiler.passes import RZXCalibrationBuilder; rzx_templates likewise from "
    "qiskit.transpiler.passes.",
    "Removed in 1.0. Verified: both modules exist at 0.25.0 (passes/scheduling/calibration_creators.py, "
    "passes/scheduling/rzx_templates.py); both are absent at 1.0.1, while "
    "transpiler/passes/calibration/rzx_templates.py exists.",
    [NOTES_10 + "rollup-removals-ce8326ea90c0ad99.yaml (1.0)"],
))

BCS.append(bc(
    "method_removal", "reference",
    [mod("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
    "get_vf2_call_limit(...) -> get_vf2_limits(...) (preset_passmanagers/common.py:611 at 1.0.1).",
    "Removed in 1.0 (deprecated in 0.25/0.45 line). Verified: def get_vf2_call_limit at 0.25.0:"
    "preset_passmanagers/common.py:552 and def get_vf2_limits at :572; only get_vf2_limits at 1.0.1.",
    [NOTES_10 + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml (1.0)"],
))

BCS.append(bc(
    "method_removal", "reference", [mod("qiskit.converters.ast_to_dag")],
    "Parse OpenQASM 2 with QuantumCircuit.from_qasm_str / from_qasm_file, then "
    "qiskit.converters.circuit_to_dag.",
    "Removed in 1.0 after deprecation in 0.46 (it depended on the removed legacy parser). Verified: "
    "def ast_to_dag(ast) at 0.25.0:qiskit/converters/ast_to_dag.py:31 and exported from "
    "converters/__init__.py:35; no converters/ast_to_dag.py at 1.0.1.",
    [NOTES_10 + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0)"],
))

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.qasm")],
    "The legacy parser and pygments exporter are gone; use qiskit.qasm2 (parse: "
    "QuantumCircuit.from_qasm_file/_str; export: qiskit.qasm2.dump/dumps). qasm pygments output: "
    "external openqasm-pygments package.",
    "Removed in 1.0 (legacy OpenQASM 2 parser deprecated in 0.46). Verified: qiskit/qasm/__init__.py, "
    "qasm/exceptions.py and qasm/node/* exist at 0.25.0; at 1.0.1 only qiskit/qasm/libs/*.inc data "
    "files remain; qiskit/qasm2 exists at both tags.",
    [NOTES_10 + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0)"],
))

BCS.append(bc(
    "alias_removal", "reference",
    [mod("qiskit.circuit.Int1"), mod("qiskit.circuit.Int2"), mod("qiskit.circuit.classical_function"),
     mod("qiskit.circuit.BooleanExpression")],
    "from qiskit.circuit import Int1 -> from qiskit.circuit.classicalfunction.types import Int1 (the "
    "classicalfunction module needs the tweedledum package); classical_function and "
    "BooleanExpression from qiskit.circuit.classicalfunction.",
    "Removed from the qiskit.circuit lazy-import map in 1.0. Verified: _DEPRECATED_NAMES at "
    "0.25.0:qiskit/circuit/__init__.py:387-392 maps Int1, Int2, classical_function and "
    "BooleanExpression; none is importable from qiskit.circuit at 1.0.1.",
    [NOTES_10 + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml (1.0)"],
))

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.circuit.qpy_serialization")],
    "from qiskit.circuit.qpy_serialization import dump -> from qiskit.qpy import dump.",
    "Removed in 1.0 after deprecation in 0.40. Verified: qiskit/circuit/qpy_serialization.py exists at "
    "0.25.0 and is absent at 1.0.1; qiskit/qpy exists at 1.0.1.",
    [NOTES_10 + "rollup-removals-ce8326ea90c0ad99.yaml (1.0)"],
))

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.quantum_info.operators.pauli")],
    "from qiskit.quantum_info.operators.pauli import Pauli -> from qiskit.quantum_info import Pauli.",
    "Removed in 1.0 after deprecation in 0.21. Verified: qiskit/quantum_info/operators/pauli.py exists "
    "at 0.25.0 and is absent at 1.0.1 (operators/ holds symplectic/ and no pauli module).",
    [NOTES_045 + "remove_8070-09b64e3a2aca1c2d.yaml (0.45)"],
))

BCS.append(bc(
    "class_removal", "reference",
    [mod("qiskit.quantum_info.PauliTable"), mod("qiskit.quantum_info.StabilizerTable")],
    "Use qiskit.quantum_info.PauliList (and random_pauli_list for random tables).",
    "Removed in 0.45/1.0 line (deprecated in 0.43). Verified: classes PauliTable (0.25.0:"
    "quantum_info/operators/symplectic/pauli_table.py:30) and StabilizerTable (stabilizer_table.py:26), "
    "exported from quantum_info/__init__.py; neither at 1.0.1.",
    [NOTES_045 + "remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml (0.45)"],
))

BCS.append(bc(
    "method_removal", "reference",
    [mod("qiskit.quantum_info.random_pauli_table"), mod("qiskit.quantum_info.random_stabilizer_table")],
    "random_pauli_table(...) -> random_pauli_list(...) (exported at 1.0.1); "
    "random_stabilizer_table(...) -> random_pauli_list(...).",
    "Removed in 0.45/1.0 line. Verified: def random_pauli_table (0.25.0:symplectic/random.py:91) and "
    "def random_stabilizer_table (random.py:120); neither at 1.0.1, where random_pauli_list is exported.",
    [NOTES_045 + "remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml (0.45)",
     NOTES_045 + "remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (0.45)"],
))

BCS.append(bc(
    "alias_removal", "reference",
    [mod("qiskit.quantum_info.synthesis"),
     mod("qiskit.quantum_info.OneQubitEulerDecomposer"), mod("qiskit.quantum_info.TwoQubitBasisDecomposer"),
     mod("qiskit.quantum_info.XXDecomposer"), mod("qiskit.quantum_info.two_qubit_cnot_decompose")],
    "from qiskit.quantum_info import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, "
    "two_qubit_cnot_decompose -> from qiskit.synthesis import (same names; exported at 1.0.1 by "
    "qiskit/synthesis/__init__.py:171-175).",
    "Moved in 1.0 (quantum_info.synthesis removed after deprecation in 0.46). Verified: the four names are "
    "exported from qiskit/quantum_info/__init__.py at 0.25.0 and the quantum_info/synthesis package exists "
    "there; at 1.0.1 they are exported from qiskit.synthesis. The 1.0 note's path "
    "qiskit.synthesis.two_qubits does not exist; the package is qiskit.synthesis.two_qubit.",
    [NOTES_10 + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml (1.0)",
     NOTES_10 + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml (1.0)"],
))

BCS.append(bc(
    "method_removal", "reference",
    [mod("qiskit.quantum_info.decompose_clifford"),
     mod("qiskit.quantum_info.synthesis.decompose_cnotdihedral"),
     mod("qiskit.quantum_info.synthesis.cnot_rxx_decompose")],
    "decompose_clifford(c) -> qiskit.synthesis.synth_clifford_full(c) (exists at 1.0.1, "
    "synthesis/clifford/clifford_decompose_full.py:24); decompose_cnotdihedral(e) -> "
    "synth_cnotdihedral_full(e) (cnotdihedral_decompose_full.py:25). cnot_rxx_decompose has no replacement named.",
    "Removed in 1.0 (decompose_clifford and decompose_cnotdihedral deprecated in 0.40, "
    "cnot_rxx_decompose in 0.46). Verified: def decompose_clifford (0.25.0:quantum_info/synthesis/"
    "clifford_decompose.py:28), decompose_cnotdihedral (cnotdihedral_decompose.py:28), "
    "cnot_rxx_decompose (ion_decompose.py:26); none at 1.0.1.",
    [NOTES_10 + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml (1.0)",
     NOTES_10 + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml (1.0)"],
    flag=True,
    info="No replacement named for cnot_rxx_decompose.",
))

BCS.append(bc(
    "method_removal", "reference",
    [mod("qiskit.transpiler.synthesis.graysynth"), mod("qiskit.transpiler.synthesis.cnot_synth")],
    "graysynth(cnots, angles, section_size=2) -> qiskit.synthesis.synth_cnot_phase_aam(cnots, angles, "
    "section_size=2); cnot_synth(state, section_size=2) -> qiskit.synthesis.synth_cnot_count_full_pmh"
    "(state, section_size=2). Argument lists match.",
    "Moved in 1.0 (transpiler.synthesis removed after deprecation in 0.46). Verified: "
    "def graysynth(cnots, angles, section_size=2) and def cnot_synth(state, section_size=2) at "
    "0.25.0:transpiler/synthesis/graysynth.py:58 and :28; signatures match synth_cnot_phase_aam "
    "(synthesis/linear_phase/cnot_phase_synth.py:27) and synth_cnot_count_full_pmh "
    "(synthesis/linear/cnot_synth.py:26) at 1.0.1, and both docstrings describe the GraySynth algorithm.",
    [NOTES_10 + "remove-transpiler-synthesis-3efbd076905ed141.yaml (1.0)"],
))

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.transpiler.synthesis")],
    "qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc; AQCSynthesisPlugin -> "
    "from qiskit.transpiler.passes.synthesis import AQCSynthesisPlugin.",
    "Removed in 1.0. Verified: qiskit/transpiler/synthesis/ exists at 0.25.0 (aqc/aqc_plugin.py:21 "
    "defines AQCSynthesisPlugin); at 1.0.1 it is absent, qiskit/synthesis/unitary/aqc/ exists, and "
    "transpiler/passes/synthesis/aqc_plugin.py:29 defines AQCSynthesisPlugin.",
    [NOTES_10 + "remove-transpiler-synthesis-3efbd076905ed141.yaml (1.0)"],
))

BCS.append(bc(
    "optional_param_removal", "call", [mod("qiskit.quantum_info.pauli_basis")],
    "pauli_basis(n, pauli_list=...) has no replacement in the notes; build the basis with the "
    "pauli_basis(n) call and index it.",
    "Removed in 1.0 (0.22-era deprecation carried into the 1.0 list). Verified: 0.25.0 "
    "symplectic/pauli_utils.py:28 def pauli_basis(num_qubits, weight=False, pauli_list=None); "
    "1.0.1 :21 def pauli_basis(num_qubits, weight=False).",
    [NOTES_045 + "remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (0.45)"],
    flag=True,
    info="The note does not say how to replace the pauli_list argument.",
    argf={"keywords": ["pauli_list"]},
))

BCS.append(bc(
    "optional_param_removal", "call", [mem("qiskit.quantum_info.Pauli", "__init__")],
    "Pauli(z=z_arr, x=x_arr) -> Pauli((z_arr, x_arr)) (tuple form, optional phase third element).",
    "Removed in 0.45 (deprecated in 0.17). Verified: Pauli.__init__ at 0.25.0 takes keyword-only "
    "z=None (pauli.py: def __init__(self, data=None, x=None, *, z=None, label=None)); 1.0.1 "
    "takes only data.",
    [NOTES_045 + "remove_8070-09b64e3a2aca1c2d.yaml (0.45)"],
    argf={"keywords": ["z"]},
))

BCS.append(bc(
    "optional_param_removal", "call", [mem("qiskit.quantum_info.Pauli", "__init__")],
    "Pauli('XYZ', label=...) -> pass the label positionally: Pauli('XYZ').",
    "Removed in 0.45 (deprecated in 0.17). Verified: label is keyword-only at 0.25.0 pauli.py; "
    "1.0.1 Pauli.__init__ has no label argument.",
    [NOTES_045 + "remove_8070-09b64e3a2aca1c2d.yaml (0.45)"],
    argf={"keywords": ["label"]},
))

BCS.append(bc(
    "optional_param_removal", "call", [mem("qiskit.quantum_info.Pauli", "__init__")],
    "Pauli(z_or_data, x_arr) -> Pauli((z_arr, x_arr)): the second positional argument x is gone.",
    "Removed in 0.45 (deprecated in 0.17). Verified: 0.25.0 Pauli.__init__ second positional "
    "parameter is x (pauli.py); 1.0.1 has only data.",
    [NOTES_045 + "remove_8070-09b64e3a2aca1c2d.yaml (0.45)"],
))

BCS.append(bc(
    "method_removal", "reference", [mod("qiskit.utils.QuantumInstance")],
    "Use primitives: Sampler / Estimator (qiskit.primitives) with the backend wrapped in "
    "BackendSampler / BackendEstimator. The note gives the QuantumInstance migration guide URL.",
    "Removed in 1.0 after deprecation in 0.44. Verified: class QuantumInstance at 0.25.0:"
    "utils/quantum_instance.py:127, exported from utils/__init__.py:47; no quantum_instance.py at 1.0.1.",
    [NOTES_10 + "remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0)"],
    flag=True,
    info="The migration guide referenced by the note is external; the Before->After is not in this clone.",
))

UTILS_MODULES = ["arithmetic", "circuit_utils", "entangler_map", "name_unnamed_args", "validation",
                 "algorithm_globals", "quantum_instance", "backend_utils", "mitigation",
                 "measurement_error_mitigation", "run_circuits"]
BCS.append(bc(
    None, "reference", [mod("qiskit.utils." + m) for m in UTILS_MODULES],
    "qiskit.utils.validation and qiskit.utils.algorithm_globals -> qiskit_algorithms.utils (external "
    "package). The others were used only by qiskit.algorithms, opflow and QuantumInstance; no "
    "in-library replacement.",
    "Removed in 1.0 (deprecated in 0.45 and 0.46). Verified: each module file exists at 0.25.0 "
    "under qiskit/utils/ (listed) and none exists at 1.0.1, where qiskit/utils keeps classtools, "
    "deprecation, lazy_tester, multiprocessing, optionals, parallel, units.",
    [NOTES_045 + "deprecate-algorithm-utils-6cdc5856015a7e65.yaml (0.45)",
     NOTES_10 + "remove-algorithm-utils-707648b69af439dc.yaml (1.0)"],
    flag=True,
    info="validation and algorithm_globals move to the external qiskit_algorithms package, which "
         "this clone cannot check.",
))

BCS.append(bc(
    None, "reference", [mod("qiskit.opflow")],
    "Opflow was replaced by qiskit.quantum_info operators and the primitives. The 0.25 tag's "
    "docs/migration_guides/opflow_migration.rst is the guide the note points to.",
    "Removed in 1.0 after deprecation in 0.44. Verified: qiskit/opflow/ exists at 0.25.0 (5 files of "
    "primitive_ops, state_fns, expectations, ...) and is absent at 1.0.1.",
    [NOTES_10 + "remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0)",
     "0.25.0:docs/migration_guides/opflow_migration.rst"],
    flag=True,
    info="No single-line Before->After; the migration depends on each client's opflow usage. "
         "The opflow guide exists only at the 0.25.0 tag (deleted at 1.0.1).",
))

BCS.append(bc(
    None, "reference", [mod("qiskit.algorithms")],
    "qiskit.algorithms -> the standalone qiskit_algorithms package (PyPI / GitHub, see the note).",
    "Removed in 1.0 after deprecation in 0.44/0.45. Verified: qiskit/algorithms/ exists at 0.25.0 "
    "(minimum_eigensolvers, optimizers, time_evolvers, ...) and is absent at 1.0.1.",
    [NOTES_10 + "remove-qiskit-algorithms-a43541fe24b72208.yaml (1.0)",
     NOTES_045 + "deprecate-algorithm-utils-6cdc5856015a7e65.yaml (0.45)"],
    flag=True,
    info="The external qiskit_algorithms package is not in this clone; its module and class names "
         "versus the old qiskit.algorithms paths are not checked.",
))

BCS.append(bc(
    None, "reference", [mod("qiskit.tools")],
    "qiskit.tools.visualization -> qiskit.visualization; qiskit.tools.parallel_map -> "
    "qiskit.utils.parallel_map; qiskit.tools.jupyter / monitor / events / progressbar have no "
    "in-library replacement (IBM provider package or tqdm).",
    "Removed in 1.0 (deprecated in 0.46). Verified: qiskit/tools/ exists at 0.25.0 (events, jupyter, "
    "monitor, ...) and is absent at 1.0.1; qiskit/__init__.py at 1.0.1 raises an ImportError when a "
    "qiskit/tools folder shadows the package.",
    [NOTES_10 + "remove-tools-2d13fc5ec1f45336.yaml (1.0)"],
    flag=True,
    info="jupyter and monitor functionality is tied to the IBM provider packages (external).",
))

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.tools.parallel_map")],
    "from qiskit.tools import parallel_map -> from qiskit.utils import parallel_map.",
    "Moved in 1.0. Verified: parallel_map lives in qiskit/tools at 0.25.0 and qiskit/utils/parallel.py "
    "exports it at 1.0.1 (utils/__init__.py:61).",
    [NOTES_10 + "remove-tools-2d13fc5ec1f45336.yaml (1.0)"],
))

BCS.append(bc(
    None, "reference", [mod("qiskit.test")],
    "No replacement: qiskit.test was Qiskit's own test harness. Keep the helpers in your own test suite.",
    "Removed in 1.0 (qiskit.test is no longer public; qiskit.test.mock deprecated in 0.37). Verified: "
    "qiskit/test/ (incl. mock/backends) exists at 0.25.0 and is absent at 1.0.1.",
    [NOTES_10 + "remove-qiskit-test-8f3f43ed2a185f2f.yaml (1.0)"],
    flag=True,
    info="The note states no alternative; the qiskit.test.mock backends are covered by the fake-backend BCs.",
))

BCS.append(bc(
    "alias_removal", "reference",
    [mod("qiskit.BasicAer"), mod("qiskit.providers.basicaer")],
    "BasicAer.get_backend('qasm_simulator') -> BasicProvider().get_backend('basic_simulator') "
    "(from qiskit.providers.basic_provider import BasicProvider); statevector -> "
    "qiskit.quantum_info.Statevector(qc); unitary -> qiskit.quantum_info.Operator(qc).data. "
    "The provider has no global instance.",
    "Removed in 1.0 after deprecation in 0.46 (replaced by qiskit.providers.basic_provider). Verified: "
    "qiskit/__init__.py at 0.25.0 imports BasicAer (line 81) and qiskit/providers/basicaer/ exists; "
    "at 1.0.1 qiskit/__init__.py has no BasicAer and providers/basicaer is absent, while "
    "providers/basic_provider exports BasicProvider and BasicSimulator.",
    [NOTES_10 + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml (1.0)"],
))

BCS.append(bc(
    "method_removal", "reference", [mod("qiskit.execute"), mod("qiskit.execute_function")],
    "execute(circuit, backend, ...) -> transpiled = transpile(circuit, backend); job = "
    "backend.run(transpiled). For primitives: BackendSampler(backend).run(circuit).",
    "Removed in 1.0 (the note gives no deprecation version). Verified: def execute at 0.25.0:qiskit/execute_function.py:41 "
    "and qiskit/__init__.py exports it (from qiskit.execute_function import execute); no "
    "execute_function.py at 1.0.1 and no execute export in qiskit/__init__.py.",
    [NOTES_10 + "remove-execute-699e9aca1662c174.yaml (1.0)"],
))

BCS.append(bc(
    "alias_removal", "reference", [mod("qiskit.Aer"), mod("qiskit.IBMQ")],
    "qiskit.Aer -> qiskit_aer.Aer (drop-in); qiskit.IBMQ -> qiskit_ibm_provider (separate package).",
    "Removed in 1.0 (qiskit.Aer deprecated in 0.46, qiskit.IBMQ in 0.40). Verified: 0.25.0 "
    "qiskit/__init__.py defines AerWrapper and IBMQWrapper and exports Aer and IBMQ (lines 97-190); "
    "1.0.1 __init__ exports neither.",
    [NOTES_10 + "remove-aer-hooks-1144714bbbdd0fe8.yaml (1.0)",
     NOTES_10 + "remove-ibmq-4bb57a04991da9af.yaml (1.0)"],
    flag=True,
    info="Replacement packages (qiskit_aer, qiskit_ibm_provider) are external; not checked here.",
))

BCS.append(bc(
    "class_removal", "reference", [mod("qiskit.qobj.Qobj")],
    "Use qiskit.qobj.QasmQobj or qiskit.qobj.PulseQobj (both exist at 1.0.1).",
    "Removed in 0.45/1.0 line (deprecated in 0.19). Verified: class Qobj(QasmQobj) at 0.25.0:"
    "qiskit/qobj/__init__.py:81; no class Qobj at 1.0.1; QasmQobj and PulseQobj exist there.",
    [NOTES_045 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (0.45)"],
))

CONV_TO = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency",
           "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay",
           "convert_play", "convert_snapshot"]
CONV_FROM = ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
             "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric",
             "convert_snapshot"]
BCS.append(bc(
    "method_removal", "reference",
    [mem("qiskit.qobj.converters.InstructionToQobjConverter", m) for m in CONV_TO] +
    [mem("qiskit.qobj.converters.QobjToInstructionConverter", m) for m in CONV_FROM],
    "Call the converter object instead of its methods: converter(shift, instruction) with the class "
    "as a function is the single entry point that dispatches to protected methods.",
    "Removed in 1.0 (the note gives no deprecation version). Verified: the 9 + 9 public methods are defined in "
    "0.25.0:qiskit/qobj/converters/pulse_instruction.py (InstructionToQobjConverter :92, "
    "QobjToInstructionConverter :569) and none is public at 1.0.1 (the classes remain).",
    [NOTES_10 + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml (1.0)"],
    flag=True,
    info="Some call sites in pulse assembly may use these methods through the class; the 1.0 note "
         "gives the entry-point rule but not a per-method mapping.",
))

BCS.append(bc(
    "method_removal", "reference",
    [mem("qiskit.pulse.transforms.AlignmentKind", "to_dict"),
     mem("qiskit.pulse.transforms.AlignEquispaced", "to_dict"),
     mem("qiskit.pulse.transforms.AlignFunc", "to_dict")],
    "No replacement named. Serialize the alignment's constructor arguments in client code.",
    "Removed in 0.45 (deprecated in 0.37, Terra 0.21). Verified: def to_dict on AlignmentKind (0.25.0:"
    "pulse/transforms/alignments.py:49), AlignEquispaced (:334), AlignFunc (:420); alignments.py still "
    "exists at 1.0.1 with no to_dict.",
    [NOTES_045 + "removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45)"],
))

BCS.append(bc(
    "method_removal", "reference", [mem("qiskit.primitives.primitive_job.PrimitiveJob", "submit")],
    "No replacement named: primitive jobs are submitted by run(). Drop explicit submit() calls.",
    "Removed in 1.0 after deprecation in 0.46. Verified: def submit(self) at 0.25.0:"
    "qiskit/primitives/primitive_job.py:44; no submit method in primitive_job.py at 1.0.1.",
    [NOTES_10 + "update-primitive-job-f5c9b31f68c3ec3d.yaml (1.0)"],
    flag=True,
    info="The note does not say what replaces submit() for code that called it directly.",
))

FAKE_PROVIDER_SPECIAL = ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory",
                         "FakeQasmSimulator", "FakeJob", "FakeQobj", "FakeBackend5QV2",
                         "FakeBackendV2", "FakeMumbaiFractionalCX", "ConfigurableFakeBackend"]
BCS.append(bc(
    None, "reference",
    [mod("qiskit.providers.fake_provider." + n) for n in FAKE_PROVIDER_SPECIAL] +
    [mod("qiskit.providers.fake_provider.fake_backend_v2")],
    "Fake providers and IBM snapshot backends moved to the qiskit-ibm-runtime package: "
    "from qiskit_ibm_runtime.fake_provider import FakeProvider. The special test backends are "
    "superseded by qiskit.providers.fake_provider.GenericBackendV2 (in this library at 1.0.1).",
    "Removed in 1.0 (deprecated in 0.46). Verified: each name is exported by "
    "0.25.0:qiskit/providers/fake_provider/__init__.py (FakeProvider and friends from fake_provider.py; "
    "FakeBackendV2 and FakeBackend5QV2 from fake_backend_v2.py; FakeQasmSimulator, FakeJob, FakeQobj, "
    "ConfigurableFakeBackend from their modules). At 1.0.1 none is exported from fake_provider/__init__.py, "
    "which exports GenericBackendV2 and the V1 bases. FakeBackendV2 still exists at 1.0.1 inside "
    "fake_backend.py but is no longer exported by fake_provider.",
    [NOTES_10 + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml (1.0)",
     NOTES_10 + "remove-configfake-c009f3d28b4fa12b.yaml (1.0)"],
    flag=True,
    info="The qiskit_ibm_runtime.fake_provider replacement is an external package and is not "
         "verified in this clone. The 'FakeBackendV2' name left in fake_backend.py at 1.0.1 is not "
         "exported by fake_provider.",
))

BACKENDS_025 = os.path.join(WORK, ".fake_names_025.txt")
with open(BACKENDS_025) as fh:
    SNAPSHOT_FAKES = [line.strip() for line in fh if line.strip()]
BCS.append(bc(
    None, "reference",
    [mod("qiskit.providers.fake_provider." + n) for n in SNAPSHOT_FAKES] +
    [mod("qiskit.providers.fake_provider.backends")],
    "All IBM snapshot fake backends (FakeAlmaden, FakeAlmadenV2, ..., FakeYorktown, FakeYorktownV2, "
    "FakeOslo, FakeSherbrooke, ...) moved out of qiskit. Use qiskit_ibm_runtime.fake_provider "
    "(external) or qiskit.providers.fake_provider.GenericBackendV2(num_qubits=...) for a generic backend.",
    "Removed in 1.0 (deprecated in 0.46). Verified: the %d names are re-exported by "
    "0.25.0:qiskit/providers/fake_provider/backends/__init__.py and reached through the package "
    "('from .backends import *'). None of them is defined or exported by qiskit/providers/fake_provider "
    "at 1.0.1, and fake_provider/backends/ is absent." % len(SNAPSHOT_FAKES),
    [NOTES_10 + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml (1.0)"],
    flag=True,
    info="Replacement is the external qiskit-ibm-runtime package; the per-device mapping is not in "
         "this clone.",
))

BCS.append(bc(
    "field_removal", "reference", [mod("qiskit.__qiskit_version__")],
    "qiskit.__qiskit_version__['qiskit-terra'] -> qiskit.__version__; the other packages have their own __version__.",
    "Removed in 1.0 (deprecated in 0.44). Verified: 0.25.0 qiskit/__init__.py defines "
    "__qiskit_version__ = QiskitVersion() (line 94); the name is not defined at 1.0.1, which keeps "
    "__version__ from .version.",
    [NOTES_10 + "__qiskit_version__11305-bcf134513641462b.yaml (1.0)"],
))

BCS.append(bc(
    None, "write", [mem(QI, "metadata")],
    "qc.metadata = None -> qc.metadata = {}.",
    "Behaviour change: at 0.25.0 the setter accepted None with a DeprecationWarning "
    "(quantumcircuit.py:483-491); at 1.0.1 the setter raises TypeError for any non-dict "
    "(quantumcircuit.py:470-474).",
    [NOTES_10 + "rollup-removals-ce8326ea90c0ad99.yaml (1.0)"],
))

BCS.append(bc(
    None, "call", [mem("qiskit.transpiler.InstructionDurations", "get")],
    "Pass integer qubit indices to InstructionDurations.get, not Qubit objects: "
    "durations.get('x', qc.find_bit(q).index).",
    "Behaviour change: the 0.25.0 signature takes qubits as int | list[int] | Qubit | list[Qubit] "
    "(instruction_durations.py); the 1.0.1 signature is qubits: int | list[int]. Qubit arguments "
    "are no longer accepted (deprecated since 0.33).",
    [NOTES_045 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (0.45)"],
))

BCS.append(bc(
    None, "call",
    [mem("qiskit.dagcircuit.DAGCircuit", "apply_operation_back"),
     mem("qiskit.dagcircuit.DAGCircuit", "apply_operation_front")],
    "Pass () instead of None for qargs/cargs: dag.apply_operation_back(op, (), ()).",
    "Behaviour change: at 0.25.0 apply_operation_back normalises None (qargs = tuple(qargs) if qargs "
    "is not None else ()); at 1.0.1 it calls tuple(qargs) directly (dagcircuit.py:640-660), which "
    "raises for None.",
    [NOTES_045 + "dag-deprecate-none-args-e6ef868148da275d.yaml (0.45)",
     NOTES_10 + "remove-dag-none-be220777dc246803.yaml (1.0)"],
))

BCS.append(bc(
    None, "call", [mem("qiskit.synthesis.SuzukiTrotter", "__init__")],
    "Use an even order (SuzukiTrotter(order=2, ...)).",
    "Behaviour change: an odd order warned at 0.25.0 (suzuki_trotter.py:87 TODO) and raises "
    "ValueError at 1.0.1 (suzuki_trotter.py:80). Only odd order values are affected.",
    [NOTES_045 + "removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (0.45)",
     "0.25.0:qiskit/synthesis/evolution/suzuki_trotter.py:87"],
    flag=True,
    info="The argument value (odd order) is not expressible as a call filter; every constructor call "
         "is a candidate.",
))

BCS.append(bc(
    None, "call", [mem("qiskit.circuit.QuantumCircuit", "draw"), mod("qiskit.visualization.circuit_drawer")],
    "Pass style= explicitly to keep the old colours (style='clifford' is the old default look "
    "per the 0.45 note), or accept the iqp default.",
    "Behaviour change: the default matplotlib style moved to 'iqp' (1.0 note; circuit_visualization.py:"
    "113 at 1.0.1). 0.45 issued a FutureWarning for the change. At 0.25.0 the default style name is "
    "'default' (qcstyle.py:271).",
    [NOTES_045 + "change-mpl-default-55c19d84713f276c.yaml (0.45)",
     NOTES_10 + "iqp-default-1.0-d9335e866ac8fdbc.yaml (1.0)"],
    flag=True,
    info="The mapping of the 0.25 'default' style to iqx-like colours was not traced through the "
         "matplotlib code, so the exact visual change is not confirmed.",
))

BCS.append(bc(
    "default_value_change", "call", [mod("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Pass approximation_degree=None explicitly to keep the old behaviour (the inner passes approximated "
    "by default), or 1.0 to keep the new one.",
    "The default of approximation_degree changed from None (0.25.0 preset_passmanagers/__init__.py) to "
    "1.0 (1.0.1). The 1.0 note says the implicit approximation is disabled. The positional index of "
    "approximation_degree is 14 in both signatures.",
    [NOTES_10 + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml (1.0)"],
    argf={"omits": [{"name": "approximation_degree", "position": 14}]},
))

BCS.append(bc(
    "default_value_change", "call", [mod("qiskit.providers.backend_compat.convert_to_target")],
    "Pass add_delay=False to keep the old conversion.",
    "add_delay default changed from False to True (0.25.0 backend_compat.py vs 1.0.1 "
    "providers/backend_compat.py). Positional index 4.",
    [NOTES_10 + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (1.0)"],
    argf={"omits": [{"name": "add_delay", "position": 4}]},
))

BCS.append(bc(
    "default_value_change", "call", [mod("qiskit.providers.backend_compat.convert_to_target")],
    "Pass filter_faulty=False to keep the old conversion.",
    "filter_faulty default changed from False to True (same function as the add_delay change). "
    "Positional index 5.",
    [NOTES_10 + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (1.0)"],
    argf={"omits": [{"name": "filter_faulty", "position": 5}]},
))

BCS.append(bc(
    "method_removal", "reference", [mem("qiskit.transpiler.CouplingMap", "subgraph")],
    "cmap.subgraph(nodes) -> cmap.reduce(nodes) (CouplingMap.reduce at 1.0.1, coupling.py:254).",
    "Removed in 1.0 after deprecation in 0.20. Verified: def subgraph at 0.25.0 coupling.py (the "
    "method is removed; reduce is at :271); no subgraph def at 1.0.1.",
    [NOTES_045 + "removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (0.45)"],
))

BCS.append(bc(
    "optional_param_removal", "call", [mem("qiskit.visualization.circuit.latex.QCircuitImage", "__init__")],
    "Drop layout= and global_phase=; the 1.0.1 constructor takes with_layout= and circuit= instead.",
    "Removed in 0.45 (deprecated in 0.20). Verified: QCircuitImage.__init__ at 0.25.0 "
    "(circuit/latex.py:56) takes layout and global_phase; at 1.0.1 (latex.py:52) it takes "
    "with_layout and circuit instead.",
    [NOTES_045 + "removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (0.45)"],
    flag=True,
    info="QCircuitImage is not exported from qiskit.visualization; whether clients reach it is not "
         "checked. The note's qregs/cregs removals were already absent at 0.25.0.",
))

# (2) Environment and packaging -----------------------------------------------
BCS.append(bc(
    None, "environment", None,
    "Replace the qiskit-terra dependency with qiskit in every manifest and create a new virtual "
    "environment: an in-place upgrade to 1.0 is not supported ('pip install qiskit>=1.0').",
    "The qiskit metapackage was removed: from 1.0 the qiskit distribution is the code itself and "
    "qiskit-terra is no longer a dependency. Verified: 1.0.1 qiskit/__init__.py raises an ImportError if "
    "the qiskit-terra distribution is installed alongside 1.0 (importlib.metadata check).",
    [NOTES_10 + "terra-nullius-7ef598626d8118c1.yaml (1.0, critical)",
     "1.0.1:qiskit/__init__.py:20-37"],
))

BCS.append(bc(
    None, "environment", None,
    "Build and install prerequisites: symengine >= 0.11 is a hard requirement on every platform "
    "(i686 Linux, 32-bit Windows and s390x build symengine from source); rustworkx >= 0.14; source "
    "builds need Rust >= 1.70 (was 1.64 in 0.45); the macOS wheels need macOS >= 10.12; 32-bit "
    "platforms on Python < 3.10 are tier 3.",
    "Packaging changes that the client environment must satisfy at 1.0. Notes: upgrade notes for "
    "1.0 (platform-support, symengine_1, add-token-swapper, bump-msrv) and 0.45 (rust-1.64).",
    [NOTES_10 + "platform-support-f7f693aaf5dec044.yaml (1.0)",
     NOTES_10 + "symengine_1-c907ed541eeb9a02.yaml (1.0)",
     NOTES_10 + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml (1.0)",
     NOTES_10 + "bump-msrv-f1449061b057cac5.yaml (1.0)",
     NOTES_045 + "rust-1.64-add4a4a8e5ce9786.yaml (0.45)"],
    flag=True,
    info="Release-note only: the dependency pins were not compared with pyproject.toml at both tags "
         "in this pass.",
))

BCS.append(bc(
    None, "environment", None,
    "Extras and optional dependencies: psutil is no longer a dependency (parallel_map process count "
    "changes; set num_processes or QISKIT_NUM_PROCS); the 'toqm' and 'bip-mapper' extras are removed; "
    "plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout need graphviz.",
    "Changes to optional dependencies and the default process count at 1.0 and 0.45. Verified only "
    "against the notes in this pass.",
    [NOTES_10 + "psutil-dependancy-removed-bf5366f516d92378.yaml (1.0)",
     NOTES_045 + "remove-toqm-optional-extra-90e974b64ec4a3bd.yaml (0.45)",
     NOTES_045 + "remove-deprecated-bip-mapper-e1206c8f905502dd.yaml (0.45)",
     NOTES_045 + "update-gate-map-visualizations-6ea907a0502fdc1a.yaml (0.45)"],
    flag=True,
    info="Release-note only; pyproject.toml extras at both tags were not diffed.",
))

BCS.append(bc(
    None, "environment", None,
    "Clifford indexing: clifford[i] and clifford[i] = ... are removed. Read or update the tableau "
    "through the .tableau attribute instead. Subscript syntax has no name a locator can match.",
    "Removed in 1.0 (deprecated in 0.44). Verified: __getitem__ and __setitem__ on Clifford at "
    "0.25.0:quantum_info/operators/symplectic/clifford.py:225,230; not present at 1.0.1.",
    [NOTES_10 + "deprecate_clifford_indexing-5e3500301a696bdc.yaml (1.0)"],
))

BCS.append(bc(
    None, "environment", None,
    "Namespace extensions: packages that add modules under qiskit or qiskit.providers (namespace "
    "hooks) no longer work. Move them to a standalone namespace.",
    "Removed in 1.0 (deprecated in 0.44). The 1.0 note describes it; the removed hook was not "
    "compared in source in this pass.",
    [NOTES_10 + "remove-namespace-hooks-995bdb7515a9fe35.yaml (1.0)"],
    flag=True,
    info="Release-note only.",
))

BCS.append(bc(
    None, "environment", None,
    "Behaviour-only changes with no API name to match (recorded, not locatable): "
    "(a) the preset pass managers no longer insert barriers before final measurements, and no longer "
    "disable RemoveResetInZeroState for initial resets; "
    "(b) Measure, Reset and the standard gates are singletons: label/duration/unit/condition cannot be "
    "set after construction, and type(XGate()) is XGate is False; "
    "(c) QuasiDistribution repr rounds with ndigits=15; "
    "(d) the default QPY format version is 11; "
    "(e) the AQC synthesis default objective changed; "
    "(f) the 'default' plugin name is reserved for the init/layout/optimization/scheduling stages; "
    "(g) symbolic pulses validate in __init__ (disable_validation exists); "
    "(h) the VF2 passes no longer run multithreaded scoring.",
    "Release-note sections for 0.45 and 1.0 (filter-op-nodes, keep-initial-resets, singletons, "
    "singletonize-instructions, decimals_for_sampler, qpy version, aqc-faster-default, "
    "default-reserved-plugin-name, symbolic-pulse-disable-validation, vf2-threading). Source not "
    "re-read for each item in this pass.",
    [NOTES_10 + "add-filter-op-nodes-aa024a0f1058e4b7.yaml (1.0)",
     NOTES_045 + "keep-initial-resets-a5f75cb16c8edb57.yaml (0.45)",
     NOTES_045 + "singletons-83782de8bd062cbc.yaml (0.45)",
     NOTES_10 + "singletonize-instructions-78723f68cd0ac03f.yaml (1.0)",
     NOTES_045 + "decimals_for_sampler-5aaa56642cce23e0.yaml (0.45)",
     NOTES_10 + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml (1.0)",
     NOTES_10 + "aqc-faster-default-8d47c88fefd1b6f6.yaml (1.0)",
     NOTES_045 + "default-reserved-plugin-name-3825c2000a579e38.yaml (0.45)",
     NOTES_10 + "symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml (1.0)",
     NOTES_10 + "vf2-threading-b778a36de5b8832a.yaml (1.0)"],
    flag=True,
    info="Behaviour changes from release notes; none is confirmed in source in this pass. Stage 2 "
         "can only check them by test results.",
))

BCS.append(bc(
    None, "environment", None,
    "Gate definitions changed: Gate.control() may return a different (unitary-equivalent) definition "
    "because the Unroller is no longer used; the single-qubit UnitaryGate definition is in terms of "
    "UGate, not U3Gate. Use qpy to keep an exact definition across versions.",
    "Behaviour change without an API name (0.45 notes). The definition text is not compared in source "
    "in this pass.",
    [NOTES_045 + "deprecate-unroller-2081d35d6d83e7e9.yaml (0.45)",
     NOTES_045 + "unitary-u-not-u3-0a32c2d968f7890e.yaml (0.45)"],
    flag=True,
    info="Release-note only.",
))

# Candidate-only: claims the sources contradict. Kept for the record, flagged, and dropped from the final list.
DROPPED = [
    bc(None, "call", [mem("qiskit.primitives.Estimator", "run")],
       "", "Claimed: a PauliList observable is no longer accepted by Estimator.run (1.0 note "
       "dep-estimator-paulilist).", [NOTES_10 + "dep-estimator-paulilist-ef2bb2865b66f012.yaml (1.0)"],
       flag=True, info="Not confirmed: 1.0.1 qiskit/primitives/utils.py:66 still branches on "
                       "isinstance(observable, PauliList) and observables_array.py:78 still accepts it."),
    bc(None, "call", [mod("qiskit.visualization.timeline_drawer")], "",
       "Claimed: unscheduled circuits are no longer scheduled by timeline_drawer (0.45 deprecation "
       "to be removed in 1.0).", [NOTES_045 + "fix-timeline-draw-unscheduled-warning-873f7a24c6b51e2c.yaml (0.45)"],
       flag=True, info="Not confirmed: 1.0.1 visualization/timeline/core.py:157 still warns "
                       "(DeprecationWarning) and still runs the alap transpile at :165-175."),
    bc(None, "call", [mod("qiskit.visualization.plot_histogram")], "",
       "Claimed: plot_histogram no longer accepts QuasiDistribution/ProbDistribution data (1.0 note).",
       [NOTES_10 + "remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml (1.0)"],
       flag=True, info="Not confirmed: 1.0.1 visualization/counts_visualization.py:52 and :145 still "
                       "check for QuasiDistribution/ProbDistribution through _is_deprecated_data_format."),
    bc("method_removal", "reference", [mod("qiskit.utils.deprecation.deprecate_function")], "",
       "Claimed: the deprecate_function decorator was removed (0.45 note).",
       [NOTES_045 + "remove_deprecated_functionality-13b33f9dfa7d690a.yaml (0.45)"],
       flag=True, info="Not confirmed: qiskit/utils/deprecation.py:279 still defines deprecate_function "
                       "at 1.0.1."),
    bc(None, "call", [mod("qiskit.quantum_info.process_fidelity")], "",
       "Claimed: process_fidelity and friends no longer coerce inputs (1.0 note).",
       [NOTES_10 + "rollup-removals-ce8326ea90c0ad99.yaml (1.0)"],
       flag=True, info="Not confirmed: the coercion helper at quantum_info/operators/measures.py:385-386 "
                       "is still present at 1.0.1; the change was not localised."),
    bc("class_removal", "reference", [mod("qiskit.circuit.BooleanFunction")], "",
       "Claimed: BooleanFunction importable from qiskit.circuit is disabled (1.0 note).",
       [NOTES_10 + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml (1.0)"],
       flag=True, info="Not in the 0.25.0 lazy-import map (_DEPRECATED_NAMES), so it was never importable "
                       "from qiskit.circuit at the old tag."),
    bc("method_removal", "reference", [mod("qiskit.primitives.primitive_job.PrimitiveJob")], "",
       "Claimed: PrimitiveJob.wait_for_final_state removed (1.0 note).",
       [NOTES_10 + "update-primitive-job-f5c9b31f68c3ec3d.yaml (1.0)"],
       flag=True, info="Not present at 0.25.0 (primitive_job.py defines only submit), so out of range."),
    bc("optional_param_removal", "call", [mod("qiskit.qpy.dump")], "",
       "Claimed: the circuits= argument of qpy.dump removed (0.45/1.0 notes).",
       [NOTES_045 + "removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45)"],
       flag=True, info="Already absent at 0.25.0: qpy/interface.py dump(programs, file_obj, "
                       "metadata_serializer=None) has no circuits argument, so the removal predates the range."),
]

ALL_FINAL = [b for b in BCS if b is not None]
for idx, b in enumerate(ALL_FINAL):
    b["Id"] = idx

CANDIDATE = ALL_FINAL + [dict(b, Id=len(ALL_FINAL) + i) for i, b in enumerate(DROPPED)]

with open(os.path.join(WORK, "bc_candidate_list.json"), "w") as fh:
    json.dump({"breaking_changes": CANDIDATE}, fh, indent=2)
    fh.write("\n")
with open(os.path.join(WORK, "bc_final_list.json"), "w") as fh:
    json.dump({"breaking_changes": ALL_FINAL}, fh, indent=2)
    fh.write("\n")
print("candidate:", len(CANDIDATE), "final:", len(ALL_FINAL), "dropped:", len(DROPPED))
