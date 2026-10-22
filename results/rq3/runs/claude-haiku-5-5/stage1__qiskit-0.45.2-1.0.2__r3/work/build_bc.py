"""Builds bc_final_list.json for qiskit 0.45.2 -> 1.0.2 (Stage 1 mining).

Scratch script in work_dir. Every entry was confirmed against the library clone:
release notes at tag 1.0.2 and the source trees work/src-old (0.45.2) and work/src-new (1.0.2).
Run: python -I build_bc.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "bc_final_list.json")
NOTES = "releasenotes/notes/1.0/"
OLD = "0.45.2"
NEW = "1.0.2"


def T(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        # Member targets must state `uncertain`. Authoring marks every member that objects of the class
        # commonly pass around without a traceable receiver (uncertain=True); the precision pass
        # (precision_pass.py) removes the `?` again for generic member names.
        if uncertain is None:
            uncertain = member != "__init__"
        t["uncertain"] = bool(uncertain)
    return t


def BC(bc_type, ctype, desc, adapt, refs, targets=None, flag=False, info="", arg=None):
    """bc_type None (JSON null) for changes outside the 16 categories."""
    obj = {"type": ctype}
    if targets is not None:
        obj["targets"] = targets
    if arg is not None:
        obj["argFilters"] = arg
    return {
        "bc_type": bc_type,
        "Changed_object": obj,
        "BC_description": desc,
        "Adaptation_method": adapt,
        "Reference": refs,
        "RequireInfoFlag": flag,
        "RequireInfo": info if flag else "",
    }


def members(fqn, names):
    return [T(fqn, n) for n in names]


def read_names(path):
    with open(os.path.join(HERE, path), encoding="utf-8") as fh:
        return [line.strip()[len("class "):] for line in fh if line.strip()]


# Fake backend classes in the 0.45.2 backends package that the 1.0.2 package no longer defines.
OLD_FAKE = read_names("old_backend_classes.txt")
NEW_FAKE = set(read_names("new_fake_classes.txt"))
REMOVED_SNAPSHOT_FAKES = [n for n in OLD_FAKE if n not in NEW_FAKE]

bcs = []

# ------------------------------------------------------------ circuit
bcs.append(BC(
    "field_removal", "reference",
    f"IntegerComparator.num_ancilla_qubits (deprecated since 0.16 / 0.23) is removed in {NEW}. Source: property "
    f"at {OLD} qiskit/circuit/library/arithmetic/integer_comparator.py:103-111 (returns self.num_ancillas); "
    f"absent from the class at {NEW}.",
    "Before: comparator.num_ancilla_qubits\nAfter:  comparator.num_ancillas\n"
    "(the 0.45 deprecation text says to use num_ancillas; the release note spells it num_ancilla, but the "
    f"attribute the {NEW} source uses is num_ancillas).",
    [NOTES + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",
     "source: qiskit/circuit/library/arithmetic/integer_comparator.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits"),
             T("qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator", "num_ancilla_qubits")],
))

bcs.append(BC(
    "alias_removal", "reference",
    f"The module attribute qiskit.__qiskit_version__ is removed in {NEW} (deprecated since 0.44). Source: "
    f"qiskit/__init__.py:94 and version.py:181 at {OLD}; absent at {NEW}.",
    "Before: from qiskit import __qiskit_version__\nAfter:  from qiskit import __version__",
    [NOTES + "__qiskit_version__11305-bcf134513641462b.yaml",
     "source: qiskit/__init__.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.__qiskit_version__")],
))

bcs.append(BC(
    "method_removal", "reference",
    "The OpenQASM 2 text-export methods are removed: Instruction.qasm (deprecated 0.45), QuantumCircuit.qasm "
    "(deprecated 0.46), and the QuantumRegister / ClassicalRegister qasm() methods. Source: def qasm at "
    f"{OLD} circuit/instruction.py:528, circuit/quantumcircuit.py and circuit/register.py; no qasm method in "
    f"{NEW} circuit/. Gate subclasses inherit Instruction, so the Instruction target is uncertain (untraced receivers).",
    "Before: circuit.qasm()\nAfter:  from qiskit import qasm2; qasm2.dumps(circuit)  (or qasm2.dump(circuit, fh))",
    [NOTES + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml",
     NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
     NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",
     "source: circuit/instruction.py, quantumcircuit.py, register.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.circuit.Instruction", "qasm"),
             T("qiskit.circuit.QuantumCircuit", "qasm"),
             T("qiskit.circuit.QuantumRegister", "qasm"),
             T("qiskit.circuit.ClassicalRegister", "qasm")],
))

bcs.append(BC(
    "method_removal", "reference",
    f"QuantumCircuit.bind_parameters is removed in {NEW} (deprecated in 0.45). Source: def bind_parameters at "
    f"{OLD} circuit/quantumcircuit.py:2806; absent at {NEW}.",
    "Before: qc.bind_parameters(values)\nAfter:  qc.assign_parameters(values)  (drop-in, same defaults)",
    [NOTES + "remove-bind-parameters-13da38072c28a881.yaml",
     "source: qiskit/circuit/quantumcircuit.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.circuit.QuantumCircuit", "bind_parameters"),
             T("qiskit.circuit.quantumcircuit.QuantumCircuit", "bind_parameters")],
))

GATE_SHORTHANDS = ["cnot", "toffoli", "fredkin", "mct", "i"]
bcs.append(BC(
    "method_removal", "reference",
    "Deprecated duplicate QuantumCircuit gate-shorthand methods are removed in 1.0.0: cnot, toffoli, fredkin, "
    f"mct, i. Source: defined at {OLD} circuit/quantumcircuit.py (cnot:3756, toffoli:3830, fredkin:3535, mct:3932); "
    f"absent at {NEW}.",
    "Before: qc.cnot(0,1); qc.toffoli(0,1,2); qc.fredkin(0,1,2); qc.mct([0,1],2); qc.i(0)\n"
    "After:  qc.cx(0,1); qc.ccx(0,1,2); qc.cswap(0,1,2); qc.mcx([0,1],2); qc.id(0)",
    [NOTES + "remove-extensions-ce520ba419c93c58.yaml",
     "source: qiskit/circuit/quantumcircuit.py @ 0.45.2 vs 1.0.2"],
    targets=members("qiskit.circuit.QuantumCircuit", GATE_SHORTHANDS)
    + members("qiskit.circuit.quantumcircuit.QuantumCircuit", GATE_SHORTHANDS),
))

EXT_METHODS = ["squ", "diagonal", "hamiltonian", "iso", "isometry", "uc", "ucrx", "ucry", "ucrz"]
bcs.append(BC(
    "method_removal", "reference",
    "QuantumCircuit helper methods that came from the removed qiskit.extensions package are removed in 1.0.0: "
    "squ, diagonal, hamiltonian, iso, isometry, uc, ucrx, ucry, ucrz. Source: defined at "
    f"{OLD} circuit/quantumcircuit.py; absent at {NEW}.",
    "Before: qc.diagonal(...), qc.isometry(...), qc.ucry(...) and so on\n"
    "After:  qc.append(<matching class from qiskit.circuit.library>(...), qargs). The notes say the operations are "
    "still available as instructions but do not give the per-method class.",
    [NOTES + "remove-extensions-ce520ba419c93c58.yaml",
     "source: qiskit/circuit/quantumcircuit.py @ 0.45.2 vs 1.0.2"],
    targets=members("qiskit.circuit.QuantumCircuit", EXT_METHODS)
    + members("qiskit.circuit.quantumcircuit.QuantumCircuit", EXT_METHODS),
    flag=True,
    info="The per-method replacement class is not stated in the notes; confirm the matching qiskit.circuit.library "
         "class and its arguments at each call site (no migration guide in the clone).",
))

bcs.append(BC(
    "method_removal", "reference",
    f"QuantumCircuit.snapshot is removed in {NEW} with the qiskit.extensions Snapshot instruction. Source: def "
    f"snapshot at {OLD} circuit/quantumcircuit.py:4717; absent at {NEW}.",
    "Before: qc.snapshot('label', ...)\nAfter:  no Qiskit replacement; the note says Aer's save instructions supersede it.",
    [NOTES + "remove-extensions-ce520ba419c93c58.yaml",
     "source: qiskit/circuit/quantumcircuit.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.circuit.QuantumCircuit", "snapshot"),
             T("qiskit.circuit.quantumcircuit.QuantumCircuit", "snapshot")],
    flag=True,
    info="The replacement (Aer save instructions) lives in qiskit-aer, not in this clone; check the Aer API there.",
))

bcs.append(BC(
    None, "import",
    f"The qiskit.extensions package is removed in {NEW} (pending deprecation in 0.45, removed in 1.0). Source: "
    f"qiskit/extensions/ present at {OLD}, absent at {NEW}. Its gates moved to qiskit.circuit.library; "
    "SingleQubitUnitary, the extensions Snapshot and ExtensionError are removed.",
    "Before: from qiskit.extensions import UnitaryGate, Initialize, ...\n"
    "After:  from qiskit.circuit.library import UnitaryGate, Initialize, ...\n"
    "SingleQubitUnitary -> UnitaryGate; ExtensionError has no replacement.",
    [NOTES + "remove-extensions-ce520ba419c93c58.yaml",
     "source: qiskit/extensions/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.extensions")],
))

bcs.append(BC(
    "alias_removal", "reference",
    f"Importing Int1, Int2, BooleanExpression and classical_function from qiskit.circuit is disabled in {NEW}. Source: "
    f"{OLD} qiskit/circuit/__init__.py:418-426 (_DEPRECATED_NAMES) maps them to qiskit.circuit.classicalfunction; that "
    f"mapping is absent at {NEW}. The release note says BooleanFunction; the 0.45.2 source name is BooleanExpression.",
    "Before: from qiskit.circuit import classical_function, Int1\n"
    "After:  from qiskit.circuit.classicalfunction import classical_function\n"
    "        from qiskit.circuit.classicalfunction.types import Int1  (needs tweedledum)",
    [NOTES + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml",
     "source: qiskit/circuit/__init__.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"),
             T("qiskit.circuit.BooleanExpression"), T("qiskit.circuit.classical_function")],
))

bcs.append(BC(
    "method_removal", "reference",
    f"qiskit.converters.ast_to_dag is removed in {NEW} together with the legacy OpenQASM 2 parser it consumed. "
    f"Source: qiskit/converters/ast_to_dag.py:31 at {OLD}; absent at {NEW}.",
    "Before: dag = ast_to_dag(ast)\nAfter:  circuit = QuantumCircuit.from_qasm_str(text); dag = circuit_to_dag(circuit)",
    [NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",
     "source: qiskit/converters/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.converters.ast_to_dag")],
))

bcs.append(BC(
    None, "import",
    f"The legacy OpenQASM 2 parser package qiskit.qasm is removed in {NEW} (deprecated in 0.46). At {OLD} "
    "qiskit/qasm/ holds the parser (qasm.py, qasmparser.py, qasmlexer.py, node/, pygments/); at "
    f"{NEW} only the qasm/libs data directory remains.",
    "Before: from qiskit.qasm import ...\nAfter:  from qiskit import qasm2; qasm2.loads(text) / qasm2.load(path), "
    "or QuantumCircuit.from_qasm_str",
    [NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",
     "source: qiskit/qasm/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.qasm")],
))

bcs.append(BC(
    "field_removal", "reference",
    f"Bit.register and Bit.index are removed in {NEW} (deprecated in 0.25). A bit no longer knows its register. "
    f"Source: properties at {OLD} qiskit/circuit/bit.py:73 and :96; absent at {NEW}.",
    "Before: bit.register / bit.index\nAfter:  circuit.find_bit(bit)  (returns registers and index)",
    [NOTES + "fixes_10744-83e5f33f5db74a22.yaml",
     "source: qiskit/circuit/bit.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.circuit.Bit", "register"), T("qiskit.circuit.Bit", "index"),
             T("qiskit.circuit.Qubit", "register"), T("qiskit.circuit.Qubit", "index"),
             T("qiskit.circuit.Clbit", "register"), T("qiskit.circuit.Clbit", "index")],
))

bcs.append(BC(
    "field_removal", "reference",
    f"Register.name_format is removed in {NEW} (deprecated in 0.40). Source: class attribute at {OLD} "
    f"qiskit/circuit/register.py:56; absent at {NEW}. Register names are no longer restricted by a regex.",
    "Before: Register.name_format ...\nAfter:  delete the reference; there is no replacement.",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
     "source: qiskit/circuit/register.py @ 0.45.2 vs 1.0.2"],
    targets=members("qiskit.circuit.Register", ["name_format"])
    + members("qiskit.circuit.QuantumRegister", ["name_format"])
    + members("qiskit.circuit.ClassicalRegister", ["name_format"]),
))

bcs.append(BC(
    "field_removal", "reference",
    f"The data-only header and extension_lib attributes of QuantumCircuit are removed in {NEW} (deprecated in 0.45). "
    f"Source: @property header / extension_lib in class QuantumCircuit at {OLD} circuit/quantumcircuit.py:352-361; "
    f"absent at {NEW}.",
    "Before: QuantumCircuit.header / extension_lib\nAfter:  delete the reference; they were internal to the OpenQASM 2 exporter.",
    [NOTES + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml",
     "source: qiskit/circuit/quantumcircuit.py @ 0.45.2 vs 1.0.2"],
    targets=members("qiskit.circuit.QuantumCircuit", ["header", "extension_lib"]),
))

bcs.append(BC(
    None, "write",
    f"Setting QuantumCircuit.metadata to None now raises TypeError in {NEW} (the 0.45.2 warning says deprecated in 0.24; the rollup note says 0.43). Source: at {OLD} "
    "the setter maps None to {} with a DeprecationWarning (quantumcircuit.py:476-479); at "
    f"{NEW} it only accepts a dict (quantumcircuit.py:469-474).",
    "Before: qc.metadata = None\nAfter:  qc.metadata = {}",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
     "source: qiskit/circuit/quantumcircuit.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.circuit.QuantumCircuit", "metadata")],
))

bcs.append(BC(
    None, "write",
    f"Measure and Reset are singletons in {NEW}: setting label, duration, unit or condition on an instance raises "
    "TypeError (qiskit/circuit/singleton.py:310 __setattr__). Constructor keyword arguments label, duration and unit still "
    "work. The same applies to the other singleton instructions, which are not named here.",
    "Before: m = Measure(); m.label = 'x'; m.condition = (creg, 1)\n"
    "After:  m = Measure(label='x')   or   m = Measure().to_mutable(); m.label = 'x'\n"
    "        m.c_if(creg, 1)  for conditions",
    [NOTES + "singletonize-instructions-78723f68cd0ac03f.yaml",
     "source: qiskit/circuit/singleton.py, measure.py, reset.py @ 1.0.2"],
    targets=members("qiskit.circuit.Measure", ["label", "duration", "unit", "condition"])
    + members("qiskit.circuit.Reset", ["label", "duration", "unit", "condition"]),
))

bcs.append(BC(
    None, "call",
    "QuantumCircuit is limited to 2**32 qubits and 2**32 clbits per bit type, and 2**32 unique index sequences "
    f"per circuit, from {NEW} (bit interning). Source: release note only; the limit is not a signature change.",
    "No change needed for circuits below 2**32 bits.",
    [NOTES + "bit-interning-35da0aaa76aa7fc5.yaml"],
    targets=[T("qiskit.circuit.QuantumCircuit", "__init__")],
))

# ------------------------------------------------------------ quantum_info / synthesis / converters
bcs.append(BC(
    "class_removal", "reference",
    f"qiskit.quantum_info.synthesis is removed in {NEW} (deprecated in 0.46). OneQubitEulerDecomposer, "
    "TwoQubitBasisDecomposer and XXDecomposer moved to qiskit.synthesis. Source: qiskit/quantum_info/synthesis/ "
    f"at {OLD}; those names are exported from qiskit.synthesis at {NEW} (synthesis/__init__.py:171-175).",
    "Before: from qiskit.quantum_info import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer\n"
    "After:  from qiskit.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer",
    [NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml",
     "source: qiskit/quantum_info/synthesis/ @ 0.45.2; qiskit/synthesis/__init__.py @ 1.0.2"],
    targets=[T("qiskit.quantum_info.OneQubitEulerDecomposer"), T("qiskit.quantum_info.TwoQubitBasisDecomposer"),
             T("qiskit.quantum_info.XXDecomposer"), T("qiskit.quantum_info.synthesis")],
))

bcs.append(BC(
    "method_removal", "reference",
    f"decompose_clifford and decompose_cnotdihedral are removed in {NEW} (deprecated in 0.40). "
    f"two_qubit_cnot_decompose moved to qiskit.synthesis. Source: {OLD} quantum_info/synthesis/clifford_decompose.py:30 "
    f"and cnotdihedral_decompose.py:29; absent at {NEW}.",
    "Before: decompose_clifford(cliff); decompose_cnotdihedral(elem)\n"
    "After:  from qiskit.synthesis import synth_clifford_full, synth_cnotdihedral_full; "
    "synth_clifford_full(cliff); synth_cnotdihedral_full(elem)",
    [NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml",
     NOTES + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",
     "source: qiskit/quantum_info/synthesis/ @ 0.45.2; qiskit/synthesis/ @ 1.0.2"],
    targets=[T("qiskit.quantum_info.decompose_clifford"), T("qiskit.quantum_info.decompose_cnotdihedral"),
             T("qiskit.quantum_info.two_qubit_cnot_decompose"),
             T("qiskit.quantum_info.synthesis.clifford_decompose.decompose_clifford"),
             T("qiskit.quantum_info.synthesis.cnotdihedral_decompose.decompose_cnotdihedral")],
))

bcs.append(BC(
    "class_removal", "reference",
    f"The Unroller pass is removed in {NEW} (deprecated in 0.45). Source: class at {OLD} "
    "qiskit/transpiler/passes/basis/unroller.py:23, exported from qiskit.transpiler.passes; no Unroller in "
    f"qiskit/transpiler/passes at {NEW}.",
    "Before: PassManager([Unroller(basis_gates)])\n"
    "After:  from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib\n"
    "        PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])",
    [NOTES + "remove-deprecated-unroller-4693330708c681e0.yaml",
     "source: qiskit/transpiler/passes/basis/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller"),
             T("qiskit.transpiler.passes.basis.unroller.Unroller")],
))

bcs.append(BC(
    "class_removal", "reference",
    f"LinearFunctionsSynthesis is removed in {NEW} (deprecated in 0.40); it was a thin wrapper around HighLevelSynthesis. "
    f"Source: class at {OLD} qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py:24; absent at {NEW}.",
    "Before: LinearFunctionsSynthesis()\nAfter:  HighLevelSynthesis() (the class the old wrapper delegated to)",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
     "source: qiskit/transpiler/passes/synthesis/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.passes.LinearFunctionsSynthesis"),
             T("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"),
             T("qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis")],
))

bcs.append(BC(
    "class_removal", "reference",
    f"NoiseAdaptiveLayout and CrosstalkAdaptiveSchedule are removed in {NEW} (deprecated in 0.46). The layout_method "
    "plugin name 'noise_adaptive' is removed too (a string, so not locatable). Source: exported from "
    f"qiskit/transpiler/passes/__init__.py at {OLD}; absent at {NEW}.",
    "Before: NoiseAdaptiveLayout(...) as a layout pass; layout_method='noise_adaptive'\n"
    "After:  VF2Layout / VF2PostLayout (the notes say they largely supersede it); no Before->After pair in the notes.",
    [NOTES + "remove-old-noise-passes-7e157023a04f5f16.yaml",
     "source: qiskit/transpiler/passes/__init__.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.passes.NoiseAdaptiveLayout"),
             T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"),
             T("qiskit.transpiler.passes.layout.NoiseAdaptiveLayout")],
    flag=True,
    info="The notes say VF2Layout/VF2PostLayout largely supersede NoiseAdaptiveLayout but give no migration code; the "
         "fix depends on how the pass was configured at each call site.",
))

bcs.append(BC(
    None, "import",
    f"Import paths removed in {NEW}: qiskit.transpiler.synthesis (aqc, graysynth, cnot_synth; deprecated in 0.46), "
    "qiskit.transpiler.passes.scheduling.calibration_creators and qiskit.transpiler.passes.scheduling.rzx_templates "
    f"(deprecated shims at {OLD}). The modules are absent at {NEW}.",
    "Before: from qiskit.transpiler.synthesis import graysynth, cnot_synth\n"
    "After:  graysynth(cnots, angles, section_size) -> qiskit.synthesis.synth_cnot_phase_aam(cnots, angles, section_size);\n"
    "        cnot_synth(state, section_size) -> qiskit.synthesis.synth_cnot_count_full_pmh(state, section_size);\n"
    "        aqc -> qiskit.synthesis.unitary.aqc\n"
    "Before: from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder\n"
    "        from qiskit.transpiler.passes.scheduling.rzx_templates import rzx_templates\n"
    "After:  from qiskit.transpiler.passes import RZXCalibrationBuilder, rzx_templates",
    [NOTES + "remove-transpiler-synthesis-3efbd076905ed141.yaml",
     NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
     "source: qiskit/transpiler/synthesis/, qiskit/transpiler/passes/scheduling/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.synthesis"),
             T("qiskit.transpiler.passes.scheduling.calibration_creators"),
             T("qiskit.transpiler.passes.scheduling.rzx_templates")],
))

bcs.append(BC(
    None, "import",
    f"The module path qiskit.circuit.qpy_serialization is removed in {NEW} (deprecated in 0.40). Source: "
    f"circuit/qpy_serialization.py at {OLD}; absent at {NEW}.",
    "Before: from qiskit.circuit.qpy_serialization import dump, load\nAfter:  from qiskit.qpy import dump, load",
    [NOTES + "rollup-removals-ce8326ea90c0ad99.yaml",
     "source: qiskit/circuit/qpy_serialization.py @ 0.45.2"],
    targets=[T("qiskit.circuit.qpy_serialization")],
))

bcs.append(BC(
    "method_removal", "reference",
    f"get_vf2_call_limit is removed in {NEW} (deprecated since 0.25). Source: def get_vf2_call_limit at {OLD} "
    f"transpiler/preset_passmanagers/common.py:586; absent at {NEW}, which has get_vf2_limits.",
    "Before: get_vf2_call_limit(...)\nAfter:  get_vf2_limits(...)",
    [NOTES + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml",
     "source: qiskit/transpiler/preset_passmanagers/common.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
))

bcs.append(BC(
    "method_removal", "reference",
    f"The legacy pass-manager classes are removed in {NEW} (deprecated in 0.46): FlowController, FencedObject, "
    "FencedPropertySet, FencedDAGCircuit, RunningPassManager. Source: passmanager/flow_controllers.py:195 "
    f"(FlowController), transpiler/fencedobjs.py:19, transpiler/runningpassmanager.py:45 at {OLD}; the fencedobjs and "
    f"runningpassmanager modules are absent at {NEW}.",
    "No replacement is named. The pass-manager internals now live in qiskit.passmanager.",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml",
     "source: qiskit/transpiler/fencedobjs.py, runningpassmanager.py, passmanager/flow_controllers.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.passmanager.flow_controllers.FlowController"),
             T("qiskit.transpiler.fencedobjs.FencedObject"),
             T("qiskit.transpiler.fencedobjs.FencedPropertySet"),
             T("qiskit.transpiler.fencedobjs.FencedDAGCircuit"),
             T("qiskit.transpiler.runningpassmanager.RunningPassManager")],
    flag=True,
    info="The notes list the removed classes but name no replacement; the fix depends on what the client used them for.",
))

# ------------------------------------------------------------ transpiler: PassManager
bcs.append(BC(
    "method_removal", "reference",
    f"PassManager.passes and StagedPassManager.passes are removed in {NEW}; they returned a list of dicts that could not "
    f"express nested control flow. Source: def passes at {OLD} transpiler/passmanager.py:323; absent at {NEW}.",
    "Before: pm.passes()\nAfter:  pm.to_flow_controller().tasks",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml",
     "source: qiskit/transpiler/passmanager.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.PassManager", "passes"),
             T("qiskit.transpiler.StagedPassManager", "passes"),
             T("qiskit.transpiler.passmanager.PassManager", "passes")],
))

bcs.append(BC(
    "optional_param_removal", "call",
    f"The max_iteration argument is removed from PassManager.append and PassManager.replace in {NEW}; it is a "
    f"constructor argument only. Source: {OLD} transpiler/passmanager.py:115 and :173 accept max_iteration=None; "
    f"{NEW} transpiler/passmanager.py:99-112 do not. No argFilters: the argument may be passed positionally.",
    "Before: pm.append(pass_, max_iteration=10)\nAfter:  pm = PassManager(max_iteration=10); pm.append(pass_)",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml",
     "source: qiskit/transpiler/passmanager.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.PassManager", "append"), T("qiskit.transpiler.PassManager", "replace"),
             T("qiskit.transpiler.passmanager.PassManager", "append"),
             T("qiskit.transpiler.passmanager.PassManager", "replace")],
))

bcs.append(BC(
    "var_keyword_removal", "call",
    f"PassManager.append no longer accepts flow-controller keyword arguments (condition=, do_while=, through the "
    f"**flow_controller_conditions catch-all) in {NEW}. Source: {OLD} transpiler/passmanager.py:112-115 has "
    f"**flow_controller_conditions; {NEW} transpiler/passmanager.py:99-101 is append(self, passes). Any extra keyword now raises TypeError.",
    "Before: pm.append(my_pass, condition=cond, do_while=loop)\n"
    "After:  pm.append(ConditionalController(DoWhileController(my_pass, do_while=loop), condition=cond))",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml",
     "source: qiskit/transpiler/passmanager.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.PassManager", "append"),
             T("qiskit.transpiler.passmanager.PassManager", "append")],
))

bcs.append(BC(
    "method_removal", "reference",
    f"The append method of the built-in flow controllers is removed in {NEW}; the task pipeline is fixed at construction. "
    f"Source: def append in {OLD} passmanager/flow_controllers.py (lines 52, 108, 168); absent at {NEW}.",
    "Before: ctrl = ConditionalController(...); ctrl.append(task)\n"
    "After:  ConditionalController(task, condition=...)  (pass the tasks to the constructor)",
    [NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml",
     "source: qiskit/passmanager/flow_controllers.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.passmanager.ConditionalController", "append"),
             T("qiskit.passmanager.DoWhileController", "append"),
             T("qiskit.passmanager.FlowControllerLinear", "append"),
             T("qiskit.passmanager.flow_controllers.ConditionalController", "append"),
             T("qiskit.passmanager.flow_controllers.DoWhileController", "append"),
             T("qiskit.passmanager.flow_controllers.FlowControllerLinear", "append")],
))

bcs.append(BC(
    "default_value_change", "call",
    f"generate_preset_pass_manager: the default of approximation_degree changes from None to 1.0 in {NEW}, so the "
    f"implicit approximation (approximation_degree != 1.0) no longer happens. Source: {OLD} "
    f"transpiler/preset_passmanagers/__init__.py:86 (approximation_degree=None) vs {NEW} line 87 (=1.0). The parameter "
    "is at position 14 at both tags, so the omits filter is evidence-backed.",
    "Before: generate_preset_pass_manager(optimization_level=2, backend=b)\n"
    "After:  generate_preset_pass_manager(optimization_level=2, backend=b, approximation_degree=None)  # keep 0.45 behaviour",
    [NOTES + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml",
     "source: qiskit/transpiler/preset_passmanagers/__init__.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    arg={"omits": [{"name": "approximation_degree", "position": 14}]},
))

# ------------------------------------------------------------ primitives
bcs.append(BC(
    "base_class_removal", "subclass",
    f"PrimitiveJob no longer inherits JobV1 in {NEW}; it inherits the new BasePrimitiveJob. Source: {OLD} "
    "primitives/primitive_job.py:27 'class PrimitiveJob(JobV1, ...)'; "
    f"{NEW} primitive_job.py:25 'class PrimitiveJob(BasePrimitiveJob[...])'. Code that relies on isinstance(job, JobV1) "
    "or on JobV1 methods breaks.",
    "No Before->After in the notes.",
    [NOTES + "update-primitive-job-f5c9b31f68c3ec3d.yaml",
     "source: qiskit/primitives/primitive_job.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.primitives.PrimitiveJob")],
    flag=True,
    info="The notes say only that the base changed; which JobV1 behaviour a client relies on must be checked per call site.",
))

bcs.append(BC(
    "method_removal", "reference",
    f"PrimitiveJob.submit and PrimitiveJob.wait_for_final_state are removed in {NEW} (deprecated in 0.46). Source: def "
    f"submit at {OLD} primitives/primitive_job.py:44 (renamed _submit at {NEW}); wait_for_final_state came from JobV1 "
    "and is absent for PrimitiveJob at 1.0.2.",
    "No public replacement; the notes say these were never meant to be public.",
    [NOTES + "update-primitive-job-f5c9b31f68c3ec3d.yaml",
     "source: qiskit/primitives/primitive_job.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.primitives.PrimitiveJob", "submit"),
             T("qiskit.primitives.PrimitiveJob", "wait_for_final_state"),
             T("qiskit.primitives.primitive_job.PrimitiveJob", "submit"),
             T("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state")],
    flag=True,
    info="No public replacement is named. Use the BasePrimitiveJob API (result/status) and confirm at the call site.",
))

bcs.append(BC(
    None, "call",
    f"Estimator.run no longer supports a PauliList observable in {NEW}: init_observable raises QiskitError "
    f"'observable type not supported' for PauliList (qiskit/primitives/utils.py:64-67). At {OLD} the same path "
    "converted it with SparsePauliOp(observable). Calls that pass a PauliList now fail at run time.",
    "Before: estimator.run(circuits, pauli_list)\nAfter:  estimator.run(circuits, SparsePauliOp(pauli_list))",
    [NOTES + "dep-estimator-paulilist-ef2bb2865b66f012.yaml",
     "source: qiskit/primitives/utils.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.primitives.Estimator", "run"), T("qiskit.primitives.BackendEstimator", "run")],
))

bcs.append(BC(
    None, "call",
    f"FakeOpenPulse2Q's BackendProperties and PulseDefaults are updated for internal consistency and missing "
    f"instructions in {NEW}, so compiled circuits and results change. Source: release note only (model data, not a "
    "signature change).",
    "No Before->After in the note; the old data is said to remain reachable through 0.46 only.",
    [NOTES + "fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml"],
    targets=[T("qiskit.providers.fake_provider.FakeOpenPulse2Q", "__init__")],
    flag=True,
    info="The note gives no code for the old data; check each test that depends on FakeOpenPulse2Q results.",
))

# ------------------------------------------------------------ pulse
bcs.append(BC(
    "method_removal", "reference",
    f"ScheduleBlock.scoped_parameters and search_parameters are removed in {NEW} (issue #11654: the returned Parameters "
    f"did not assign correctly). Source: {OLD} pulse/schedule.py:1228 and :1626, inside class ScheduleBlock (line 819); "
    f"absent at {NEW}.",
    "Before: block.scoped_parameters() / block.search_parameters(regex)\n"
    "After:  block.parameters; iterate block.references and compare with each subroutine's .parameters",
    [NOTES + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml",
     "source: qiskit/pulse/schedule.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.pulse.ScheduleBlock", "scoped_parameters"),
             T("qiskit.pulse.ScheduleBlock", "search_parameters"),
             T("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters"),
             T("qiskit.pulse.schedule.ScheduleBlock", "search_parameters")],
))

BUILDER_REMOVED = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings",
                   "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]
bcs.append(BC(
    "method_removal", "reference",
    f"Circuit/gate commands and transpiler-settings helpers are removed from the pulse builder in {NEW} (deprecated in 0.46). "
    f"Source: def cx/u1/u2/u3/x/call_gate and the settings helpers in {OLD} pulse/builder.py (cx:2605, u1:2630, u2:2657, "
    f"u3:2684, x:2711); none in {NEW} pulse/builder.py.",
    "Before: with pulse.build(backend) as s: pulse.cx(0, 1); pulse.x(0)\n"
    "After:  schedule the transpiled circuit outside the builder, then\n"
    "        with pulse.build(backend) as s: pulse.call(schedule(circuit, backend))\n"
    "        single-gate schedules: backend.defaults().instruction_schedule_map.get('x', (0,)) or backend.target['x'][(0,)].calibration",
    [NOTES + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml",
     "source: qiskit/pulse/builder.py @ 0.45.2 vs 1.0.2"],
    targets=[T(f"qiskit.pulse.builder.{n}") for n in BUILDER_REMOVED],
))

bcs.append(BC(
    "optional_param_removal", "call",
    f"pulse.builder.build no longer accepts default_transpiler_settings and default_circuit_scheduler_settings in {NEW} "
    f"(deprecated in 0.46). Source: {OLD} pulse/builder.py keyword arguments are absent at {NEW}. No argFilters: the "
    "two keywords are each a separate trigger, and a keyword filter would require both.",
    "Before: pulse.build(backend, default_transpiler_settings=...)\nAfter:  pulse.build(backend)  (transpile outside the builder)",
    [NOTES + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml",
     "source: qiskit/pulse/builder.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.pulse.builder.build")],
))

bcs.append(BC(
    "class_removal", "reference",
    f"The Call pulse instruction is removed in {NEW} (deprecated in 0.45). Source: class at {OLD} "
    f"pulse/instructions/call.py:24; absent at {NEW}.",
    "The note says no alternative pulse instruction is provided.",
    [NOTES + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml",
     "source: qiskit/pulse/instructions/call.py @ 0.45.2"],
    targets=[T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.instructions.call")],
    flag=True,
    info="No alternative is provided; the fix depends on how the client used Call.",
))

bcs.append(BC(
    "class_removal", "reference",
    f"ParametricPulse and its parametric subclasses are removed in {NEW} (deprecated since 0.39). Source: "
    f"pulse/library/parametric_pulses.py at {OLD} (ParametricPulse at :54); the module is absent at {NEW}. The names "
    "Gaussian, GaussianSquare, Drag and Constant still exist in qiskit.pulse.library at 1.0.2 but as SymbolicPulse "
    "subclasses, so isinstance checks against ParametricPulse fail and constructors/fields differ.",
    "Before: from qiskit.pulse.library import ParametricPulse\nAfter:  SymbolicPulse (the base of the replacement classes)",
    [NOTES + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",
     "source: qiskit/pulse/library/parametric_pulses.py @ 0.45.2; qiskit/pulse/library/ @ 1.0.2"],
    targets=[T("qiskit.pulse.library.ParametricPulse"), T("qiskit.pulse.library.parametric_pulses")],
    flag=True,
    info="The notes say to use SymbolicPulse and check its documentation; the per-class constructor and field differences "
         "for Gaussian, GaussianSquare, Drag and Constant are not written out in the clone.",
))

DISCRETE = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv",
            "sech", "sech_deriv", "gaussian_square", "drag"]
bcs.append(BC(
    "method_removal", "reference",
    "The discrete pulse library (qiskit.pulse.library.discrete, functions returning Waveform) is removed in "
    f"{NEW} (deprecated in 0.46). Source: pulse/library/discrete.py at {OLD}; the module is absent at {NEW}, and "
    "pulse.library no longer exports these names (the continuous.py functions of the same names are not re-exported).",
    "Before: from qiskit.pulse.library import gaussian; gaussian(duration, amp, sigma)\n"
    "After:  the SymbolicPulse counterparts (Gaussian, GaussianSquare, Drag, Constant, ...)",
    [NOTES + "remove-discrete-pulse-library-d7aa098a528161df.yaml",
     "source: qiskit/pulse/library/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.pulse.library.discrete")] + [T(f"qiskit.pulse.library.{n}") for n in DISCRETE],
    flag=True,
    info="The note says each removed pulse has a SymbolicPulse counterpart and points to the Qiskit 0.46 release notes, "
         "which are not in this clone; the per-pulse argument mapping has to come from there.",
))

bcs.append(BC(
    None, "subclass",
    f"Custom SymbolicPulse subclasses are validated at construction in {NEW}: validate_parameters runs in __init__ "
    "unless the class attribute disable_validation is True (symbolic_pulses.py:399 default False; the check at :451 and "
    "parameter_manager.py:205). Subclasses that did not call validate_parameters can now raise. Library pulses already validated.",
    "To keep the old behaviour set disable_validation = True on the custom class. The release note says 'set it to False'; "
    "the docstring at symbolic_pulses.py:272 and the check at :451 say True disables validation, so the source is followed.",
    [NOTES + "symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml",
     "source: qiskit/pulse/library/symbolic_pulses.py @ 1.0.2"],
    targets=[T("qiskit.pulse.SymbolicPulse")],
))

bcs.append(BC(
    None, "import",
    f"Legacy pulse-drawing modules are removed in {NEW} (deprecated in 0.40): SchedStyle and PulseStyle (qcstyle), "
    "EventsOutputChannels, WaveformDrawer and ScheduleDrawer (matplotlib), interp1d and step_wise (interpolation). "
    f"Source: visualization/pulse/qcstyle.py, matplotlib.py and interpolation.py present at {OLD}, absent at {NEW}.",
    "Before: from qiskit.visualization.pulse.matplotlib import ScheduleDrawer\nAfter:  from qiskit.visualization import pulse_drawer",
    [NOTES + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml",
     "source: qiskit/visualization/pulse/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.visualization.pulse.qcstyle"), T("qiskit.visualization.pulse.matplotlib"),
             T("qiskit.visualization.pulse.interpolation")],
))

# ------------------------------------------------------------ visualization
bcs.append(BC(
    None, "import",
    f"The qiskit.visualization.qcstyle module is removed in {NEW} (deprecated since 0.39). Source: "
    f"visualization/qcstyle.py at {OLD} (re-exports circuit.qcstyle); absent at {NEW}.",
    "Before: from qiskit.visualization.qcstyle import DefaultStyle\nAfter:  from qiskit.visualization.circuit.qcstyle import DefaultStyle",
    [NOTES + "iqp-default-1.0-d9335e866ac8fdbc.yaml",
     "source: qiskit/visualization/qcstyle.py @ 0.45.2"],
    targets=[T("qiskit.visualization.qcstyle")],
))

bcs.append(BC(
    "method_removal", "reference",
    f"num_to_latex_ket and numbers_to_latex_terms are removed in {NEW} (removed in 0.40 per the note). Source: def "
    f"num_to_latex_ket at {OLD} visualization/state_visualization.py:1288; absent at {NEW}.",
    "No Qiskit replacement; the note points to sympy's nsimplify and latex.",
    [NOTES + "fix_11143-d32a262538873a9d.yaml",
     "source: qiskit/visualization/state_visualization.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.visualization.state_visualization.num_to_latex_ket"),
             T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    flag=True,
    info="The replacement is sympy functions, outside this library; the conversion must be written per call site.",
))

bcs.append(BC(
    "default_value_change", "call",
    f"The default circuit style for the matplotlib drawer changes to 'iqp' in {NEW}; drawings made without an explicit "
    f"style look different. This is not a parameter default: style=None in both signatures, but the style it resolves to "
    f"changes (source: visualization/circuit/qcstyle.py at {OLD} 'default' vs {NEW} default_style_dict 'iqp.json').",
    "Keep the old look by passing style explicitly. The old default name was 'default' at 0.45.2; confirm it still "
    "resolves at 1.0.2 before relying on it.",
    [NOTES + "iqp-default-1.0-d9335e866ac8fdbc.yaml",
     "source: qiskit/visualization/circuit/qcstyle.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.visualization.circuit_drawer"), T("qiskit.circuit.QuantumCircuit", "draw")],
    flag=True,
    info="The notes do not say how to restore the old default; check that a 'default' style exists at 1.0.2 before writing the fix.",
))

# ------------------------------------------------------------ execution, tools, algorithms, utils
bcs.append(BC(
    "method_removal", "reference",
    f"qiskit.execute is removed in {NEW} (deprecated in 0.46). Source: qiskit/execute_function.py at {OLD} (execute at :38); "
    f"module absent at {NEW}.",
    "Before: job = execute(circuit, backend)\n"
    "After:  new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)\n"
    "        or BackendSampler(backend).run(circuit) for primitives",
    [NOTES + "remove-execute-699e9aca1662c174.yaml",
     "source: qiskit/execute_function.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.execute"), T("qiskit.execute_function"), T("qiskit.execute_function.execute")],
))

bcs.append(BC(
    None, "import",
    f"The qiskit.tools package is removed in {NEW} (deprecated in 0.46): tools.visualization, tools.events, "
    "tools.progressbar, tools.jupyter (including qasm_widget), tools.monitor. parallel_map survives only as "
    f"qiskit.utils.parallel_map. Source: qiskit/tools/ present at {OLD}, absent at {NEW}.",
    "Before: from qiskit.tools import parallel_map; from qiskit.tools.visualization import plot_histogram\n"
    "After:  from qiskit.utils import parallel_map; from qiskit.visualization import plot_histogram\n"
    "        (events/progressbar -> tqdm; jupyter/monitor -> qiskit_ibm_provider)",
    [NOTES + "remove-tools-2d13fc5ec1f45336.yaml",
     NOTES + "remove-ibmq-4bb57a04991da9af.yaml",
     "source: qiskit/tools/ @ 0.45.2 vs 1.0.2; qiskit/utils/parallel.py @ 1.0.2"],
    targets=[T("qiskit.tools")],
))

bcs.append(BC(
    None, "import",
    f"qiskit.test is no longer a public module and is removed in {NEW}, with its qiskit.test.mock import path. Source: "
    f"qiskit/test/ present at {OLD}, absent at {NEW}.",
    "The note says no alternative is provided; each client needs its own test harness.",
    [NOTES + "remove-qiskit-test-8f3f43ed2a185f2f.yaml",
     "source: qiskit/test/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.test")],
    flag=True,
    info="Qiskit provides no replacement; each client use of qiskit.test or qiskit.test.mock needs its own replacement.",
))

bcs.append(BC(
    None, "import",
    f"qiskit.algorithms and qiskit.opflow are removed in {NEW} (both deprecated in 0.44). Algorithms moved to the "
    "standalone qiskit_algorithms package; opflow points to an external migration guide. Source: qiskit/algorithms/ and "
    f"qiskit/opflow/ present at {OLD}, absent at {NEW}.",
    "Before: from qiskit.algorithms import VQE\nAfter:  from qiskit_algorithms import VQE (qiskit-algorithms package)",
    [NOTES + "remove-qiskit-algorithms-a43541fe24b72208.yaml",
     NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml",
     "source: qiskit/algorithms/, qiskit/opflow/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.algorithms"), T("qiskit.opflow")],
    flag=True,
    info="The notes name qiskit_algorithms but give no per-class import map. The opflow guide (https://qisk.it/opflow_migration) "
         "is external and not in the clone.",
))

UTILS_MODULES = ["quantum_instance", "backend_utils", "mitigation", "measurement_error_mitigation", "run_circuits",
                 "arithmetic", "circuit_utils", "entangler_map", "name_unnamed_args", "validation", "algorithm_globals"]
UTILS_NAMES = ["QuantumInstance", "summarize_circuits", "get_entangler_map", "validate_entangler_map",
               "has_ibmq", "has_aer", "name_args", "algorithm_globals"]
bcs.append(BC(
    None, "reference",
    f"qiskit.utils loses its algorithm and execution helpers in {NEW}: QuantumInstance and the backend_utils, mitigation, "
    "measurement_error_mitigation and run_circuits modules (deprecated in 0.44), plus arithmetic, circuit_utils, "
    "entangler_map, name_unnamed_args, validation and algorithm_globals. Source: the names in utils/__init__.py __all__ "
    f"at {OLD} are absent at {NEW}; the {NEW} __all__ keeps LazyDependencyManager, LazyImportTester, "
    "LazySubprocessTester, the deprecate_* helpers, add_deprecation_to_docstring, local_hardware_info, is_main_process, "
    "apply_prefix and parallel_map.",
    "QuantumInstance -> primitives (Sampler / Estimator); algorithm_globals and the rest -> qiskit_algorithms.utils; "
    "parallel_map -> still qiskit.utils.parallel_map.",
    [NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml",
     NOTES + "remove-algorithm-utils-707648b69af439dc.yaml",
     "source: qiskit/utils/__init__.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.utils." + m) for m in UTILS_MODULES] + [T("qiskit.utils." + n) for n in UTILS_NAMES],
    flag=True,
    info="The QuantumInstance migration is in an external guide (https://qisk.it/qi_migration) not in the clone; the call-site "
         "rewrite depends on the algorithm used.",
))

# ------------------------------------------------------------ top-level aliases and providers
bcs.append(BC(
    "alias_removal", "reference",
    f"qiskit.Aer and the qiskit.providers.aer import path are removed in {NEW} (deprecated in 0.46). The hook that redirected "
    f"qiskit.providers.aer to qiskit_aer goes with qiskit/namespace.py (present at {OLD}, absent at {NEW}).",
    "Before: from qiskit import Aer; from qiskit.providers.aer import AerSimulator\n"
    "After:  from qiskit_aer import Aer; from qiskit_aer import AerSimulator",
    [NOTES + "remove-aer-hooks-1144714bbbdd0fe8.yaml",
     "source: qiskit/__init__.py, qiskit/namespace.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.Aer"), T("qiskit.providers.aer")],
))

bcs.append(BC(
    "alias_removal", "reference",
    f"qiskit.BasicAer and the qiskit.providers.basicaer module are removed in {NEW} (deprecated in 0.46), with "
    "BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy and StatevectorSimulatorPy. Source: "
    f"{OLD} qiskit/__init__.py:81 and providers/basicaer/; absent at {NEW}, which has providers/basic_provider/.",
    "Before: from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator')\n"
    "After:  from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator')\n"
    "        statevector -> qiskit.quantum_info.Statevector(qc); unitary -> qiskit.quantum_info.Operator(qc).data\n"
    "        (BasicProvider has no global instance; instantiate it)",
    [NOTES + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml",
     "source: qiskit/__init__.py, qiskit/providers/basicaer/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.BasicAer"), T("qiskit.providers.basicaer"),
             T("qiskit.providers.basicaer.BasicAerProvider"), T("qiskit.providers.basicaer.BasicAerJob"),
             T("qiskit.providers.basicaer.QasmSimulatorPy"), T("qiskit.providers.basicaer.UnitarySimulatorPy"),
             T("qiskit.providers.basicaer.StatevectorSimulatorPy")],
))

bcs.append(BC(
    "alias_removal", "reference",
    f"qiskit.IBMQ is removed in {NEW} (deprecated in 0.40). It lazily redirected to qiskit.providers.ibmq, which has been "
    f"retired. Source: IBMQWrapper / IBMQ at {OLD} qiskit/__init__.py:140-190; absent at {NEW}.",
    "Before: from qiskit import IBMQ\nAfter:  use the qiskit-ibm-provider package (its own namespace).",
    [NOTES + "remove-ibmq-4bb57a04991da9af.yaml",
     "source: qiskit/__init__.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.IBMQ")],
    flag=True,
    info="The replacement is the external qiskit-ibm-provider package and its migration guide, which are not in this clone.",
))

bcs.append(BC(
    "class_removal", "reference",
    f"The provider fake backends are removed from qiskit.providers.fake_provider in {NEW} (deprecated in 0.46); the note "
    "says they moved to qiskit-ibm-runtime. Source: fake_provider/fake_provider.py, and the snapshot backends in "
    f"fake_provider/backends/ at {OLD} ({len(REMOVED_SNAPSHOT_FAKES)} classes, listed as targets). Absent at {NEW}, where "
    "fake_provider/__init__.py exports FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, "
    "Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and GenericBackendV2.",
    "Before: from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke\n"
    "After:  pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke",
    [NOTES + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml",
     "source: qiskit/providers/fake_provider/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.providers.fake_provider.FakeProvider"),
             T("qiskit.providers.fake_provider.FakeProviderForBackendV2"),
             T("qiskit.providers.fake_provider.FakeProviderFactory"),
             T("qiskit.providers.fake_provider.fake_provider")]
    + [T(f"qiskit.providers.fake_provider.{n}") for n in REMOVED_SNAPSHOT_FAKES],
))

bcs.append(BC(
    "class_removal", "reference",
    f"The FakeBackendV2 test backends are removed in {NEW} (deprecated in 0.46); the note says GenericBackendV2 supersedes "
    f"them. Source: fake_provider/fake_backend_v2.py and fake_mumbai_v2.py at {OLD}; absent at {NEW}. A class named "
    f"FakeBackendV2 still exists in fake_provider/fake_backend.py at {NEW} but is no longer exported from "
    f"qiskit.providers.fake_provider, which is what the targets test.",
    "Before: from qiskit.providers.fake_provider import FakeBackend5QV2; backend = FakeBackend5QV2()\n"
    "After:  from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5)  "
    "# generic properties; results differ from FakeBackend5QV2",
    [NOTES + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml",
     "source: qiskit/providers/fake_provider/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.providers.fake_provider.FakeBackendV2"),
             T("qiskit.providers.fake_provider.FakeBackend5QV2"),
             T("qiskit.providers.fake_provider.FakeBackendV2LegacyQubitProps"),
             T("qiskit.providers.fake_provider.FakeBackendSimple"),
             T("qiskit.providers.fake_provider.FakeMumbaiFractionalCX"),
             T("qiskit.providers.fake_provider.fake_backend_v2")],
))

bcs.append(BC(
    "class_removal", "reference",
    f"ConfigurableFakeBackend (deprecated in 0.46), FakeQasmSimulator, FakeJob and FakeQobj are removed in {NEW}. Source: "
    f"utils/configurable_backend.py:34, fake_qasm_simulator.py, fake_job.py, fake_qobj.py at {OLD}; absent at {NEW}.",
    "The note gives 'a suitable FakeBackend' for ConfigurableFakeBackend; no replacement is named for the other three.",
    [NOTES + "remove-configfake-c009f3d28b4fa12b.yaml",
     NOTES + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml",
     "source: qiskit/providers/fake_provider/ @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.providers.fake_provider.ConfigurableFakeBackend"),
             T("qiskit.providers.fake_provider.FakeQasmSimulator"),
             T("qiskit.providers.fake_provider.FakeJob"),
             T("qiskit.providers.fake_provider.FakeQobj")],
    flag=True,
    info="No replacement is named for FakeQasmSimulator, FakeJob or FakeQobj; for ConfigurableFakeBackend the note only says "
         "'a suitable FakeBackend', so the choice depends on the client.",
))

bcs.append(BC(
    "method_removal", "reference",
    "The public convert_* methods of InstructionToQobjConverter and QobjToInstructionConverter are removed in "
    f"{NEW} (deprecated in 0.45); they are now protected and called from the single __call__ entry point. Source: "
    f"qobj/converters/pulse_instruction.py at {OLD} (lines 510-1069) vs {NEW} (_convert_* at :162-:857).",
    "Before: InstructionToQobjConverter(...).convert_play(shift, instr)\n"
    "After:  InstructionToQobjConverter(...)(shift, instr)   # __call__(shift, instruction)\n"
    "        QobjToInstructionConverter(...)(qobj_instruction)   # __call__(instruction)",
    [NOTES + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml",
     "source: qiskit/qobj/converters/pulse_instruction.py @ 0.45.2 vs 1.0.2"],
    targets=members("qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter",
                    ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency",
                     "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay",
                     "convert_play", "convert_snapshot"])
    + members("qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter",
              ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
               "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]),
))

# ------------------------------------------------------------ transpiler: Target, DAG, metadata, QPY
bcs.append(BC(
    "field_removal", "read",
    f"The deprecated Target.aquire_alignment property (misspelt name, deprecated in 0.43) is removed in {NEW}. Source: "
    f"property with getter and setter at {OLD} transpiler/target.py:1153-1164; {NEW} keeps the acquire_alignment "
    "attribute (transpiler/target.py:252, :315).",
    "Before: target.aquire_alignment\nAfter:  target.acquire_alignment",
    [NOTES + "deprecate_aquire_alignment-28f64480ed838328.yaml",
     "source: qiskit/transpiler/target.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.transpiler.Target", "aquire_alignment"),
             T("qiskit.transpiler.target.Target", "aquire_alignment")],
))

bcs.append(BC(
    None, "call",
    f"DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs or cargs in {NEW}. At "
    f"{OLD} None was converted to (); at {NEW} dagcircuit/dagcircuit.py:704 applies tuple(qargs) directly, so None raises TypeError.",
    "Before: dag.apply_operation_back(op, None, None)\nAfter:  dag.apply_operation_back(op, (), ())",
    [NOTES + "remove-dag-none-be220777dc246803.yaml",
     "source: qiskit/dagcircuit/dagcircuit.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back"),
             T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front"),
             T("qiskit.dagcircuit.dagcircuit.DAGCircuit", "apply_operation_back"),
             T("qiskit.dagcircuit.dagcircuit.DAGCircuit", "apply_operation_front")],
))

bcs.append(BC(
    None, "call",
    f"Behaviour change: qpy.dump writes QPY format version 11 by default in {NEW} (QPY_VERSION is 10 at {OLD}, "
    f"qiskit/qpy/common.py:23; 11 at {NEW}). Files written at version 11 are not expected to load in releases that only "
    "read QPY 10 (0.45.x). The version is not a parameter of dump, so no argFilters.",
    "No Before->After in the note. Write with a 0.45.x install if older readers must load the file.",
    [NOTES + "fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml",
     "source: qiskit/qpy/common.py @ 0.45.2 vs 1.0.2"],
    targets=[T("qiskit.qpy.dump")],
    flag=True,
    info="The clone shows the version constant changed; it does not show whether dump accepts a version argument at 1.0.2. Check qpy/interface.py per client.",
))

# Not emitted (not locatable): the timeline key link_interval_dt is a stylesheet dict entry, and the
# TwoQubitBasisDecomposer `target=` alias is only reachable through __call__ on an instance. See the report.

# ------------------------------------------------------------ environment records (not locatable)
bcs.append(BC(
    None, "environment",
    "psutil is removed as a dependency in " + NEW + " (requirements.txt at " + OLD + " lists psutil>=5; absent at "
    + NEW + "). parallel_map, transpile and PassManager.run pick their process count without psutil, so they may run "
    "more or fewer processes; num_processes, the QISKIT_NUM_PROCS environment variable and the user-config "
    "num_processes field set it explicitly.",
    "If the client relied on psutil being installed transitively, add it to its own requirements; set num_processes "
    "explicitly if the process count matters.",
    [NOTES + "psutil-dependancy-removed-bf5366f516d92378.yaml", "source: requirements.txt @ 0.45.2 vs 1.0.2"],
))

bcs.append(BC(
    None, "environment",
    f"symengine is a hard requirement on all platforms in {NEW} (symengine>=0.11, no platform marker). At {OLD} it was "
    "optional where no wheel existed (symengine>=0.9,!=0.10.0 with platform markers). Platforms without pre-built "
    "wheels (i686 Linux, 32-bit Windows, s390x Linux) must build symengine from source.",
    "Install symengine>=0.11 in the client environment; build from source where no wheel exists.",
    [NOTES + "platform-support-f7f693aaf5dec044.yaml", NOTES + "symengine_1-c907ed541eeb9a02.yaml",
     "source: requirements.txt @ 0.45.2 vs 1.0.2"],
))

bcs.append(BC(
    None, "environment",
    f"Dependency floors change in {NEW}: rustworkx>=0.14.0 (was >=0.13.0 at {OLD}); typing-extensions is unconditional "
    "(was only for python<3.11).",
    "Upgrade rustworkx to >=0.14.0 in the client environment.",
    [NOTES + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", "source: requirements.txt @ 0.45.2 vs 1.0.2"],
))

bcs.append(BC(
    None, "environment",
    f"Build and platform requirements change in {NEW}: minimum Rust is 1.70 (was 1.64); macOS minimum for wheels is 10.12; "
    "32-bit Linux and Windows drop to Tier 3 on Python < 3.10. Python version support is unchanged (requires-python >=3.8 "
    "at both tags).",
    "Build from source with Rust >= 1.70; expect no 32-bit wheels.",
    [NOTES + "bump-msrv-f1449061b057cac5.yaml", NOTES + "platform-support-f7f693aaf5dec044.yaml",
     "source: pyproject.toml @ 0.45.2 vs 1.0.2"],
))

# ------------------------------------------------------------ ids and output
for i, bc in enumerate(bcs):
    bc["Id"] = i
ordered = []
for bc in bcs:
    ordered.append({
        "Id": bc["Id"],
        "BC_description": bc["BC_description"],
        "Reference": bc["Reference"],
        "bc_type": bc["bc_type"],
        "Changed_object": bc["Changed_object"],
        "Adaptation_method": bc["Adaptation_method"],
        "RequireInfo": bc["RequireInfo"],
        "RequireInfoFlag": bc["RequireInfoFlag"],
    })

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": ordered}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(f"wrote {len(ordered)} breaking changes to {OUT}", file=sys.stderr)
