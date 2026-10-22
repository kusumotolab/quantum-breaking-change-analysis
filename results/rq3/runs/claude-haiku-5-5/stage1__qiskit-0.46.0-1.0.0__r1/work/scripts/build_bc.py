"""Write bc_candidate_list.json for qiskit 0.46.0 -> 1.0.0 (Stage 1 drafting helper).

Every BC below was checked against the library clone (see Reference). The
fake-provider name list is computed from the 0.46.0 and 1.0.0 exports with
exported_names.names_for, not typed by hand.

Usage: build_bc.py LIBRARY_REPO OUT_JSON
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exported_names import names_for  # noqa: E402

LIB, OUT = sys.argv[1], sys.argv[2]
OLD, NEW = "0.46.0", "1.0.0"
NOTES = "releasenotes/notes/1.0/"
BCS = []


def tgt(fqn, member=None, uncertain=False):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = bool(uncertain)  # transform_targets requires it on member targets
    return t


def grid(entry_points, members, uncertain=False):
    """Every entry point x member pair (member names reached through an object)."""
    return [tgt(ep, m, uncertain) for ep in entry_points for m in members]


def bc(bc_type, usage, targets, description, reference, adaptation, info="", omits=None, keywords=None):
    """Append one BC. `omits` / `keywords` become argFilters (call changes only)."""
    obj = {"type": usage, "targets": targets}
    arg_filters = {}
    if omits:
        arg_filters["omits"] = omits
    if keywords:
        arg_filters["keywords"] = keywords
    if arg_filters:
        obj["argFilters"] = arg_filters
    BCS.append({
        "BC_description": description,
        "Reference": reference,
        "bc_type": bc_type,
        "Changed_object": obj,
        "Adaptation_method": adaptation,
        "RequireInfoFlag": bool(info),
        "RequireInfo": info,
    })


QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit",
      "qiskit.circuit.quantumcircuit.QuantumCircuit"]
PM = ["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager"]
SPM = ["qiskit.transpiler.StagedPassManager", "qiskit.transpiler.passmanager.StagedPassManager"]
TGT = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
MEAS = ["qiskit.circuit.Measure", "qiskit.circuit.measure.Measure"]
RESET = ["qiskit.circuit.Reset", "qiskit.circuit.reset.Reset"]

# ---------------------------------------------------------------- top-level qiskit
bc("method_removal", "reference",
   [tgt("qiskit.execute"), tgt("qiskit.execute_function.execute")],
   f"`qiskit.execute` removed in 1.0.0 (deprecated in 0.45). {OLD}:qiskit/__init__.py imports "
   f"`execute` from `qiskit.execute_function`; {NEW} has no `qiskit/execute_function.py` and no "
   f"`execute` export. Release note {NOTES}remove-execute-699e9aca1662c174.yaml.",
   [f"{OLD}:qiskit/execute_function.py", f"{NEW}:qiskit/__init__.py", NOTES + "remove-execute-699e9aca1662c174.yaml"],
   "Before:\n    job = execute(circuit, backend)\nAfter:\n    new_circuit = transpile(circuit, backend)\n    job = backend.run(new_circuit)\n"
   "(Release note; or BackendSampler(backend).run(circuit) for the primitives form.)",
   "The note maps the bare call only. execute()'s keyword options (for example shots or "
   "transpile options) have no mapping in the sources; they must be split between transpile() "
   "and backend.run() by hand.")

bc("alias_removal", "reference", [tgt("qiskit.Aer")],
   f"`qiskit.Aer` lazy alias removed in 1.0.0 (deprecated in 0.46). {OLD}:qiskit/__init__.py "
   f"defines `Aer = AerWrapper()`; {NEW}:qiskit/__init__.py has no `Aer`. Release note "
   f"{NOTES}remove-aer-hooks-1144714bbbdd0fe8.yaml.",
   [f"{OLD}:qiskit/__init__.py", NOTES + "remove-aer-hooks-1144714bbbdd0fe8.yaml"],
   "Before:\n    from qiskit import Aer\nAfter:\n    from qiskit_aer import Aer  (release note: drop-in replacement)")

bc("alias_removal", "reference", [tgt("qiskit.IBMQ")],
   f"`qiskit.IBMQ` lazy alias removed in 1.0.0 (deprecated in 0.40). {OLD}:qiskit/__init__.py "
   f"defines `IBMQ = IBMQWrapper()`; absent at {NEW}. Release note {NOTES}remove-ibmq-4bb57a04991da9af.yaml.",
   [f"{OLD}:qiskit/__init__.py", NOTES + "remove-ibmq-4bb57a04991da9af.yaml"],
   "Before:\n    from qiskit import IBMQ\nAfter:\n    migrate to the qiskit-ibm-provider package (the release note's pointer; its import names are not in these sources)",
   "The note names a migration guide (qiskit-ibm-provider Migration_Guide_from_qiskit-ibmq-provider.ipynb) "
   "that was not fetched. No in-repo replacement exists, so the new provider's API is unverified here.")

bc("alias_removal", "reference", [tgt("qiskit.__qiskit_version__")],
   f"`qiskit.__qiskit_version__` removed in 1.0.0 (deprecated in 0.44). {OLD}:qiskit/__init__.py "
   f"sets `__qiskit_version__ = QiskitVersion()`; absent at {NEW}. Release note {NOTES}__qiskit_version__11305-bcf134513641462b.yaml.",
   [f"{OLD}:qiskit/__init__.py", NOTES + "__qiskit_version__11305-bcf134513641462b.yaml"],
   "Before:\n    qiskit.__qiskit_version__\nAfter:\n    qiskit.__version__")

bc(None, "import", [tgt("qiskit.providers.aer")],
   f"Import path `qiskit.providers.aer` no longer works in 1.0.0 (deprecated in 0.46). {OLD}:qiskit/__init__.py "
   f"installs a hook redirecting `qiskit.providers.aer*` to `qiskit_aer`; {NEW} has no such hook and no module. "
   f"Release note {NOTES}remove-aer-hooks-1144714bbbdd0fe8.yaml.",
   [f"{OLD}:qiskit/__init__.py", NOTES + "remove-aer-hooks-1144714bbbdd0fe8.yaml"],
   "Before:\n    from qiskit.providers.aer import AerSimulator\nAfter:\n    from qiskit_aer import AerSimulator")

bc(None, "reference", [tgt("qiskit.BasicAer"), tgt("qiskit.providers.basicaer")],
   f"`qiskit.BasicAer` and the `qiskit.providers.basicaer` package removed in 1.0.0 (deprecated in 0.46). "
   f"{OLD}: `qiskit/providers/basicaer/` (8 files) and the lazy `BasicAer` entry in qiskit/__init__.py; "
   f"{NEW}: neither. The replacement is `qiskit.providers.basic_provider` (BasicProvider, BasicProviderJob, "
   f"BasicSimulator), which has no global instance. Release note {NOTES}refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml.",
   [f"{OLD}:qiskit/providers/basicaer/", f"{NEW}:qiskit/providers/basic_provider/__init__.py",
    NOTES + "refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],
   "Before:\n    from qiskit import BasicAer\n    backend = BasicAer.get_backend('qasm_simulator')\n"
   "After:\n    from qiskit.providers.basic_provider import BasicProvider\n    backend = BasicProvider().get_backend('basic_simulator')\n"
   "Statevector: Statevector(qc) replaces the statevector_simulator job (returns a Statevector object, "
   "not the job result's ndarray). Unitary: Operator(qc).data replaces unitary_simulator. The note's examples "
   "give these paths.")

bc(None, "import", [tgt("qiskit.test")],
   f"`qiskit.test` is no longer a public module (removed in 1.0.0). {OLD} has 56 files under "
   f"`qiskit/test/` (including `qiskit.test.mock`); {NEW} has none. Release note {NOTES}remove-qiskit-test-8f3f43ed2a185f2f.yaml; "
   f"the `qiskit.test.mock` path (deprecated in 0.37) is removed too, {NOTES}remove-ibmq-4bb57a04991da9af.yaml.",
   [f"{OLD}:qiskit/test/", NOTES + "remove-qiskit-test-8f3f43ed2a185f2f.yaml"],
   "No replacement: the note says the module was never public. Copy the helpers you need into your own test harness.",
   "No replacement exists in the sources. The client needs its own test helpers; nothing is mapped here.")

bc(None, "import", [tgt("qiskit.tools")],
   f"The `qiskit.tools` package removed in 1.0.0 (deprecated in 0.46): tools.visualization, tools.events, "
   f"tools.progressbar, tools.jupyter, tools.monitor. {OLD}: 21 files under `qiskit/tools/`; {NEW}: none. "
   f"Release notes {NOTES}remove-tools-2d13fc5ec1f45336.yaml and {NOTES}remove-ibmq-4bb57a04991da9af.yaml.",
   [f"{OLD}:qiskit/tools/", NOTES + "remove-tools-2d13fc5ec1f45336.yaml", NOTES + "remove-ibmq-4bb57a04991da9af.yaml"],
   "Before: from qiskit.tools import parallel_map -> After: from qiskit.utils import parallel_map. "
   "from qiskit.tools.visualization import X -> from qiskit.visualization import X. "
   "qiskit.tools.jupyter -> qiskit_ibm_provider.jupyter (note).",
   "tools.monitor has no replacement in the sources. The events/progressbar replacement (tqdm) is only a "
   "suggestion in the note. tools.jupyter points to a separate package not in these sources.")

bc("method_removal", "reference", [tgt("qiskit.converters.ast_to_dag")],
   f"`qiskit.converters.ast_to_dag` removed in 1.0.0 (deprecated in 0.46), together with the legacy OpenQASM 2 "
   f"parser it fed. {OLD}:qiskit/converters/ast_to_dag.py; absent at {NEW}. Release note "
   f"{NOTES}remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml.",
   [f"{OLD}:qiskit/converters/ast_to_dag.py", NOTES + "remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],
   "Before:\n    dag = ast_to_dag(ast)\nAfter:\n    circ = QuantumCircuit.from_qasm_str(src)  (or from_qasm_file)\n"
   "    dag = circuit_to_dag(circ)")

bc(None, "import", [tgt("qiskit.qasm")],
   f"The legacy OpenQASM 2 parser modules under `qiskit.qasm` removed in 1.0.0 (deprecated in 0.46). {OLD}: 38 files "
   f"(qiskit/qasm/node/*.py and the parser); {NEW}: only qiskit/qasm/libs/*.inc data files. Release note "
   f"{NOTES}remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml.",
   [f"{OLD}:qiskit/qasm/", f"{NEW}:qiskit/qasm/libs/"],
   "Before:\n    from qiskit.qasm import Qasm  (legacy parser)\nAfter:\n    from qiskit import qasm2\n    qasm2.loads(src) or QuantumCircuit.from_qasm_str(src)",
   "qiskit/qasm still exists as a data-only directory at 1.0.0 (no Python modules), so a bare `import qiskit.qasm` "
   "may still resolve as a namespace package. The failure is at the names a client imports from it.")

# ---------------------------------------------------------------- circuit
bc("method_removal", "reference", [tgt(ep, "bind_parameters", True) for ep in QC],
   f"`QuantumCircuit.bind_parameters` removed in 1.0.0 (deprecated in 0.45). {OLD}:qiskit/circuit/quantumcircuit.py "
   f"defines it; absent at {NEW}. Release note {NOTES}remove-bind-parameters-13da38072c28a881.yaml.",
   [f"{OLD}:qiskit/circuit/quantumcircuit.py", NOTES + "remove-bind-parameters-13da38072c28a881.yaml"],
   "Before:\n    qc.bind_parameters(values)\nAfter:\n    qc.assign_parameters(values)  (release note: drop-in with all its defaults)")

qasm_targets = []
for ep in QC:
    qasm_targets.append(tgt(ep, "qasm", True))
for ep in ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"]:
    qasm_targets.append(tgt(ep, "qasm", True))
for ep in ["qiskit.circuit.QuantumRegister", "qiskit.circuit.quantumregister.QuantumRegister"]:
    qasm_targets.append(tgt(ep, "qasm", True))
for ep in ["qiskit.circuit.ClassicalRegister", "qiskit.circuit.classicalregister.ClassicalRegister"]:
    qasm_targets.append(tgt(ep, "qasm", True))
bc("method_removal", "reference", qasm_targets,
   f"`qasm()` methods removed in 1.0.0: QuantumCircuit.qasm (deprecated 0.46), Instruction.qasm (deprecated 0.45), "
   f"QuantumRegister.qasm and ClassicalRegister.qasm. {OLD}: each defined in quantumcircuit.py / instruction.py / "
   f"quantumregister.py / classicalregister.py; absent at {NEW}. Release notes {NOTES}deprecate-circuit-qasm-e5bbad027388e3f2.yaml "
   f"and {NOTES}rollup-removals-ce8326ea90c0ad99.yaml.",
   [f"{OLD}:qiskit/circuit/quantumcircuit.py", f"{OLD}:qiskit/circuit/instruction.py",
    f"{OLD}:qiskit/circuit/quantumregister.py", f"{OLD}:qiskit/circuit/classicalregister.py",
    NOTES + "deprecate-circuit-qasm-e5bbad027388e3f2.yaml", NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
   "Before:\n    qasm_text = qc.qasm()\nAfter:\n    from qiskit import qasm2\n    qasm_text = qasm2.dumps(qc)  (qasm2.dump for a file).\n"
   "Registers need no replacement (release note). Instruction.qasm: export a circuit that contains the instruction.")

bc("method_removal", "reference",
   grid(QC, ["cnot", "toffoli", "fredkin", "mct", "i"]),
   f"Deprecated duplicate QuantumCircuit methods removed in 1.0.0: cnot, toffoli, fredkin, mct, i. {OLD}:qiskit/circuit/"
   f"quantumcircuit.py defines them (cnot at line ~3777, i at ~2950); absent at {NEW}, where cx, ccx, cswap, mcx and id remain. "
   f"Release note {NOTES}rollup-removals-ce8326ea90c0ad99.yaml.",
   [f"{OLD}:qiskit/circuit/quantumcircuit.py", NOTES + "remove-extensions-ce520ba419c93c58.yaml"],
   "Before: qc.cnot(0, 1) / qc.toffoli(...) / qc.fredkin(...) / qc.mct(...) / qc.i(0)\n"
   "After:  qc.cx(0, 1) / qc.ccx(...) / qc.cswap(...) / qc.mcx(...) / qc.id(0)")

bc("method_removal", "reference",
   grid(QC, ["squ", "diagonal", "hamiltonian", "iso", "uc", "ucrx", "ucry", "ucrz", "snapshot"]),
   f"QuantumCircuit gate-builder methods removed in 1.0.0 (they came from the removed qiskit.extensions package): "
   f"snapshot, squ, diagonal, hamiltonian, iso, uc, ucrx, ucry, ucrz. {OLD}:qiskit/circuit/quantumcircuit.py defines them; "
   f"absent at {NEW}. QuantumCircuit.isometry is NOT in {OLD} (only iso), so it is not listed. Release note "
   f"{NOTES}remove-extensions-ce520ba419c93c58.yaml.",
   [f"{OLD}:qiskit/circuit/quantumcircuit.py", NOTES + "remove-extensions-ce520ba419c93c58.yaml"],
   "Before: qc.squ(U, q) / qc.diagonal(d, qs) / qc.hamiltonian(...) / qc.iso(...) / qc.uc(...) / qc.ucrx(...)\n"
   "After:  qc.append(UnitaryGate(U), [q]) / qc.append(DiagonalGate(d), qs) / qc.append(HamiltonianGate(...), ...) / "
   "qc.append(Isometry(...), ...) / qc.append(UCGate(...), ...) / qc.append(UCRXGate(...), ...) (classes in qiskit.circuit.library).",
   "snapshot has no library replacement: the note says Aer's save instructions supersede it. For the other methods "
   "the note gives only the class names; the argument mapping is not spelled out in the sources.")

bc("field_removal", "reference", grid(QC, ["header", "extension_lib"], True),
   f"QuantumCircuit class attributes `header` and `extension_lib` removed in 1.0.0 (deprecated in 0.45). {OLD}:"
   f"qiskit/circuit/quantumcircuit.py lines ~355 and ~367; absent at {NEW}. Release note "
   f"{NOTES}remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml.",
   [f"{OLD}:qiskit/circuit/quantumcircuit.py", NOTES + "remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],
   "Before: qc.header / qc.extension_lib\nAfter: no direct use; for OpenQASM 2 text call qasm2.dumps(qc).")

bc(None, "write", grid(QC, ["metadata"], True),
   f"QuantumCircuit.metadata setter no longer accepts None. {OLD}:qiskit/circuit/quantumcircuit.py:481 sets {{}} for None "
   f"with a deprecation warning; {NEW}:qiskit/circuit/quantumcircuit.py:469-474 raises TypeError for any non-dict. "
   f"Release note {NOTES}rollup-removals-ce8326ea90c0ad99.yaml (deprecated in 0.43).",
   [f"{OLD}:qiskit/circuit/quantumcircuit.py:481", f"{NEW}:qiskit/circuit/quantumcircuit.py:469",
    NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
   "Before: qc.metadata = None\nAfter:  qc.metadata = {}")

bc("field_removal", "reference",
   [tgt("qiskit.circuit.Register", "name_format", True), tgt("qiskit.circuit.QuantumRegister", "name_format", True),
    tgt("qiskit.circuit.ClassicalRegister", "name_format", True)],
   f"Register.name_format removed in 1.0.0 (deprecated in 0.40). {OLD}:qiskit/circuit/register.py:56 defines it "
   f"(`name_format = _NameFormat()`); absent at {NEW}. Release note {NOTES}rollup-removals-ce8326ea90c0ad99.yaml.",
   [f"{OLD}:qiskit/circuit/register.py", NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
   "Before: relying on Register.name_format's regex\nAfter:  remove the use; register names are no longer restricted "
   "(release note: the regex was [a-z][a-zA-Z0-9_]*).")

bc("field_removal", "reference",
   grid(["qiskit.circuit.Bit", "qiskit.circuit.bit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit"],
        ["register", "index"], True),
   f"Bit.register and Bit.index properties removed in 1.0.0 (deprecated in 0.25). {OLD}:qiskit/circuit/bit.py lines 62-98 "
   f"define them; absent at {NEW}. Qubit and Clbit inherit from Bit. Release note {NOTES}fixes_10744-83e5f33f5db74a22.yaml.",
   [f"{OLD}:qiskit/circuit/bit.py", NOTES + "fixes_10744-83e5f33f5db74a22.yaml"],
   "Before: bit.index / bit.register\nAfter:  circuit.find_bit(bit) returns the index and all containing registers (release note).")

bc("field_removal", "reference",
   grid(["qiskit.circuit.library.IntegerComparator", "qiskit.circuit.library.arithmetic.IntegerComparator",
         "qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator"], ["num_ancilla_qubits"], True),
   f"IntegerComparator.num_ancilla_qubits property removed in 1.0.0. {OLD}:qiskit/circuit/library/arithmetic/"
   f"integer_comparator.py:104 defines it as a deprecated alias of num_ancillas; absent at {NEW}. Release note "
   f"{NOTES}5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml names `num_ancilla`; the 0.46 source "
   f"message names `num_ancillas`, which is what this entry uses.",
   [f"{OLD}:qiskit/circuit/library/arithmetic/integer_comparator.py:104", NOTES + "5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"],
   "Before: cmp.num_ancilla_qubits\nAfter:  cmp.num_ancillas")

bc(None, "write",
   grid(MEAS + RESET, ["label", "duration", "unit", "condition"]),
   f"Measure and Reset are now singleton (immutable) instructions in 1.0.0: setting label, duration, unit or condition "
   f"raises. {NEW}:qiskit/circuit/singleton.py:310-313 __setattr__ rejects these; measure.py and reset.py set "
   f"_singleton_lookup_key. {OLD}: Measure/Reset were mutable. Release note {NOTES}singletonize-instructions-78723f68cd0ac03f.yaml.",
   [f"{NEW}:qiskit/circuit/singleton.py", f"{NEW}:qiskit/circuit/measure.py", NOTES + "singletonize-instructions-78723f68cd0ac03f.yaml"],
   "Before: m = Measure(); m.label = 'x'\nAfter:  m = Measure(label='x')  or  m = Measure().to_mutable(); m.label = 'x'. "
   "For conditions use .c_if(...) (release note).")

bc("alias_removal", "reference",
   [tgt("qiskit.circuit.Int1"), tgt("qiskit.circuit.Int2"), tgt("qiskit.circuit.classical_function"),
    tgt("qiskit.circuit.BooleanExpression")],
   f"Top-level names Int1, Int2, classical_function and BooleanExpression removed from `qiskit.circuit` in 1.0.0 "
   f"(lazy map in {OLD}:qiskit/circuit/__init__.py lines 424-427). Still importable from qiskit.circuit.classicalfunction. "
   f"Release note {NOTES}remove-cfun-toplevel-5d0d58bed83d57ed.yaml.",
   [f"{OLD}:qiskit/circuit/__init__.py:424", NOTES + "remove-cfun-toplevel-5d0d58bed83d57ed.yaml"],
   "Before: from qiskit.circuit import classical_function\nAfter:  from qiskit.circuit.classicalfunction import classical_function "
   "(needs the tweedledum package, per the note)")

bc(None, "import", [tgt("qiskit.circuit.qpy_serialization")],
   f"Module qiskit.circuit.qpy_serialization removed in 1.0.0 (deprecated in 0.40). {OLD}:qiskit/circuit/qpy_serialization.py "
   f"present; absent at {NEW}. Release note {NOTES}rollup-removals-ce8326ea90c0ad99.yaml.",
   [f"{OLD}:qiskit/circuit/qpy_serialization.py", NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
   "Before: from qiskit.circuit import qpy_serialization\nAfter:  from qiskit import qpy")

bc(None, "import", [tgt("qiskit.extensions")],
   f"Package qiskit.extensions removed in 1.0.0 (pending deprecation 0.45, deprecated 0.46). {OLD}: 6 files; {NEW}: none. "
   f"The operations moved to qiskit.circuit.library: DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, "
   f"UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate. SingleQubitUnitary, Snapshot and ExtensionError "
   f"were removed outright. Release note {NOTES}remove-extensions-ce520ba419c93c58.yaml.",
   [f"{OLD}:qiskit/extensions/", NOTES + "remove-extensions-ce520ba419c93c58.yaml"],
   "Before: from qiskit.extensions import UnitaryGate, Initialize, ...\nAfter:  from qiskit.circuit.library import UnitaryGate, "
   "Initialize, ... (SingleQubitUnitary -> UnitaryGate, per the note).",
   "Snapshot (no in-repo replacement; the note points to Aer's save instructions) and ExtensionError (removed without "
   "replacement) are not mapped here. The note spells HamiltonianGate as 'HamiltonianGateGate'; 1.0.0 exports "
   "HamiltonianGate. Verify each moved name before rewriting imports.")

# ---------------------------------------------------------------- quantum_info / synthesis
bc(None, "import", [tgt("qiskit.quantum_info.synthesis")],
   f"Module qiskit.quantum_info.synthesis removed in 1.0.0 (deprecated 0.46). {OLD}: 8 files; {NEW}: none. Classes "
   f"moved to qiskit.synthesis. Release note {NOTES}remove_qinfo_synthesis-1917c7ccfcc62180.yaml.",
   [f"{OLD}:qiskit/quantum_info/synthesis/__init__.py", NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml"],
   "Before: from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose\n"
   "After:  from qiskit.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose "
   "(all four are exported by qiskit.synthesis at 1.0.0)")

bc("alias_removal", "reference",
   [tgt("qiskit.quantum_info.OneQubitEulerDecomposer"), tgt("qiskit.quantum_info.TwoQubitBasisDecomposer"),
    tgt("qiskit.quantum_info.XXDecomposer"), tgt("qiskit.quantum_info.two_qubit_cnot_decompose")],
   f"Lazy names OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer and two_qubit_cnot_decompose removed from "
   f"qiskit.quantum_info in 1.0.0 ({OLD}:qiskit/quantum_info/__init__.py:161-164 map them to qiskit.synthesis). "
   f"Release note {NOTES}remove_qinfo_synthesis-1917c7ccfcc62180.yaml.",
   [f"{OLD}:qiskit/quantum_info/__init__.py:161", NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml"],
   "Before: from qiskit.quantum_info import TwoQubitBasisDecomposer\nAfter:  from qiskit.synthesis import TwoQubitBasisDecomposer")

bc("method_removal", "reference",
   [tgt("qiskit.quantum_info.synthesis.decompose_clifford"), tgt("qiskit.quantum_info.synthesis.decompose_cnotdihedral")],
   f"decompose_clifford and decompose_cnotdihedral removed in 1.0.0 (deprecated 0.40). {OLD}:qiskit/quantum_info/synthesis/"
   f"clifford_decompose.py and cnotdihedral_decompose.py define them (same parameters as the replacements); absent at {NEW}. "
   f"Release note {NOTES}deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml.",
   [f"{OLD}:qiskit/quantum_info/synthesis/clifford_decompose.py", f"{OLD}:qiskit/quantum_info/synthesis/cnotdihedral_decompose.py",
    f"{NEW}:qiskit/synthesis/clifford/clifford_decompose_full.py:24", f"{NEW}:qiskit/synthesis/cnotdihedral/cnotdihedral_decompose_full.py:25",
    NOTES + "deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"],
   "Before: decompose_clifford(cliff, method) / decompose_cnotdihedral(elem)\nAfter:  synth_clifford_full(cliff, method) / synth_cnotdihedral_full(elem) "
   "(from qiskit.synthesis; same parameters in 0.46 and 1.0.0).")

bc("method_removal", "reference", [tgt("qiskit.quantum_info.synthesis.ion_decompose.cnot_rxx_decompose")],
   f"cnot_rxx_decompose removed in 1.0.0 (deprecated in 0.46). {OLD}:qiskit/quantum_info/synthesis/ion_decompose.py defines it; "
   f"absent at {NEW}. Release note {NOTES}remove_qinfo_synthesis-1917c7ccfcc62180.yaml.",
   [f"{OLD}:qiskit/quantum_info/synthesis/ion_decompose.py", NOTES + "remove_qinfo_synthesis-1917c7ccfcc62180.yaml"],
   "No replacement is named in the sources.",
   "The sources name no replacement for cnot_rxx_decompose. Any call site needs a manual decision.")

bc("method_removal", "reference",
   [tgt("qiskit.transpiler.synthesis")],
   f"Module qiskit.transpiler.synthesis removed in 1.0.0 (deprecated 0.46): aqc, graysynth and cnot_synth moved to qiskit.synthesis; "
   f"AQCSynthesisPlugin moved to qiskit.transpiler.passes. {OLD}: 3 files; {NEW}: none. Release note "
   f"{NOTES}remove-transpiler-synthesis-3efbd076905ed141.yaml. The 0.46 wrappers cnot_synth and graysynth call the new functions "
   f"with the same arguments (transpiler/synthesis/graysynth.py lines 33-125).",
   [f"{OLD}:qiskit/transpiler/synthesis/graysynth.py", NOTES + "remove-transpiler-synthesis-3efbd076905ed141.yaml"],
   "Before: from qiskit.transpiler.synthesis import cnot_synth, graysynth, aqc\n"
   "After:  from qiskit.synthesis import synth_cnot_count_full_pmh, synth_cnot_phase_aam\n"
   "        from qiskit.synthesis.unitary import aqc\n"
   "cnot_synth(state, section_size) -> synth_cnot_count_full_pmh(state, section_size); "
   "graysynth(cnots, angles, section_size) -> synth_cnot_phase_aam(cnots, angles, section_size); "
   "AQCSynthesisPlugin -> from qiskit.transpiler.passes.synthesis import AQCSynthesisPlugin.")

bc(None, "import",
   [tgt("qiskit.transpiler.passes.scheduling.calibration_creators"), tgt("qiskit.transpiler.passes.scheduling.rzx_templates")],
   f"Import paths qiskit.transpiler.passes.scheduling.calibration_creators and .rzx_templates removed in 1.0.0. {OLD} has both "
   f"modules; {NEW} has neither. The names are exported from qiskit.transpiler.passes. Release note "
   f"{NOTES}rollup-removals-ce8326ea90c0ad99.yaml.",
   [f"{OLD}:qiskit/transpiler/passes/scheduling/calibration_creators.py", f"{OLD}:qiskit/transpiler/passes/scheduling/rzx_templates.py",
    NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
   "Before: from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder\n"
   "After:  from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, rzx_templates")

# ---------------------------------------------------------------- transpiler passes
bc("class_removal", "reference",
   [tgt("qiskit.transpiler.passes.Unroller"), tgt("qiskit.transpiler.passes.basis.Unroller"),
    tgt("qiskit.transpiler.passes.basis.unroller.Unroller")],
   f"Unroller pass removed in 1.0.0 (deprecated 0.45). {OLD}:qiskit/transpiler/passes/basis/unroller.py defines it; "
   f"absent at {NEW}. Release note {NOTES}remove-deprecated-unroller-4693330708c681e0.yaml.",
   [f"{OLD}:qiskit/transpiler/passes/basis/unroller.py", NOTES + "remove-deprecated-unroller-4693330708c681e0.yaml"],
   "Before: PassManager([Unroller(basis_gates)])\nAfter:  from qiskit.circuit.library.standard_gates.equivalence_library import "
   "StandardEquivalenceLibrary as std_eqlib\n        PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), "
   "BasisTranslator(std_eqlib, basis_gates)])  (the note's example; it is missing a comma after UnrollCustomDefinitions(...))")

bc("class_removal", "reference",
   [tgt("qiskit.transpiler.passes.LinearFunctionsSynthesis"), tgt("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis")],
   f"LinearFunctionsSynthesis pass removed in 1.0.0 (deprecated 0.40). {OLD}:qiskit/transpiler/passes/synthesis/"
   f"linear_functions_synthesis.py defines it; absent at {NEW}. Release note {NOTES}rollup-removals-ce8326ea90c0ad99.yaml.",
   [f"{OLD}:qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py", NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
   "Before: PassManager([LinearFunctionsSynthesis()])\nAfter:  PassManager([HighLevelSynthesis()]) (the note: the pass was a thin wrapper around HighLevelSynthesis)")

bc("class_removal", "reference",
   [tgt("qiskit.transpiler.passes.NoiseAdaptiveLayout"), tgt("qiskit.transpiler.passes.layout.NoiseAdaptiveLayout")],
   f"NoiseAdaptiveLayout pass removed in 1.0.0 (deprecated 0.46); the layout_method plugin 'noise_adaptive' goes with it. "
   f"{OLD}:qiskit/transpiler/passes/layout/noise_adaptive_layout.py defines it; absent at {NEW}. Release note "
   f"{NOTES}remove-old-noise-passes-7e157023a04f5f16.yaml.",
   [f"{OLD}:qiskit/transpiler/passes/layout/noise_adaptive_layout.py", NOTES + "remove-old-noise-passes-7e157023a04f5f16.yaml"],
   "Before: transpile(..., layout_method='noise_adaptive')\nAfter:  the note says VF2Layout / VF2PostLayout largely supersede it "
   "(they choose a layout from backend noise data).",
   "The note does not give a drop-in mapping. VF2 passes work differently, so the layout may change. The 'noise_adaptive' "
   "layout_method string is not located by a pattern.")

bc("class_removal", "reference",
   [tgt("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"), tgt("qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule")],
   f"CrosstalkAdaptiveSchedule pass removed in 1.0.0 (deprecated 0.46). {OLD}:qiskit/transpiler/passes/optimization/"
   f"crosstalk_adaptive_schedule.py defines it; absent at {NEW}. Release note {NOTES}remove-old-noise-passes-7e157023a04f5f16.yaml.",
   [f"{OLD}:qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py", NOTES + "remove-old-noise-passes-7e157023a04f5f16.yaml"],
   "No replacement. The note says the pass depended on BackendProperties fields that no backend sets; use qiskit 0.46.x if needed.",
   "No replacement exists in the sources. The note offers only the 0.46.x version.")

# ---------------------------------------------------------------- pass manager
bc("optional_param_removal", "call",
   grid(PM + SPM, ["append", "replace"], True),
   f"PassManager.append and .replace no longer accept max_iteration in 1.0.0. {OLD}:qiskit/transpiler/passmanager.py:114 and "
   f":176 (append(passes, max_iteration=None, **flow_controller_conditions)); {NEW}:qiskit/transpiler/passmanager.py:99 and "
   f":113 take passes only. StagedPassManager inherits them ({OLD}:506). Release note {NOTES}upgrade-pass-manager-98aa64edde67b5bb.yaml.",
   [f"{OLD}:qiskit/transpiler/passmanager.py:114", f"{NEW}:qiskit/transpiler/passmanager.py:99",
    NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
   "Before: pm.append(passes, max_iteration=N)\nAfter:  wrap the passes in an explicit controller: "
   "pm.append(DoWhileController(passes, do_while=cond)). DoWhileController has no max_iteration in 1.0.0.",
   "No direct replacement. The 1.0.0 DoWhileController takes (tasks, do_while, options) and has no iteration cap, so the "
   "loop-bound behaviour changes. Decide per call site.")

bc("var_keyword_removal", "call",
   grid(PM + SPM, ["append", "replace"], True),
   f"PassManager.append and .replace no longer accept flow-controller keywords (**flow_controller_conditions: condition=, do_while=) "
   f"in 1.0.0. {OLD}:qiskit/transpiler/passmanager.py:114/176 and :506/514 take **flow_controller_conditions; {NEW} has none. "
   f"Release note {NOTES}upgrade-pass-manager-98aa64edde67b5bb.yaml.",
   [f"{OLD}:qiskit/transpiler/passmanager.py:114", NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
   "Before: pm.append(my_pass, condition=cond_fn, do_while=loop_fn)\nAfter:  pm.append(ConditionalController(DoWhileController(my_pass, "
   "do_while=loop_fn), condition=cond_fn))  (the note's example; the controllers come from qiskit.passmanager)")

bc("method_removal", "reference", grid(PM + SPM, ["passes"], True),
   f"PassManager.passes() removed in 1.0.0 (the note writes 'passess'). {OLD}:qiskit/transpiler/passmanager.py:350 and :550 "
   f"return a list of {{pass: options}} dicts; {NEW} has no `passes` method on PassManager. Release note "
   f"{NOTES}upgrade-pass-manager-98aa64edde67b5bb.yaml.",
   [f"{OLD}:qiskit/transpiler/passmanager.py:350", NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
   "Before: pm.passes()\nAfter:  pm.to_flow_controller().tasks. This returns a tuple of task objects, not a list of dicts, so "
   "code that reads the dict keys must change too.")

bc("method_removal", "reference",
   [tgt("qiskit.passmanager.ConditionalController", "append", True), tgt("qiskit.passmanager.DoWhileController", "append", True),
    tgt("qiskit.passmanager.FlowControllerLinear", "append", True),
    tgt("qiskit.passmanager.flow_controllers.ConditionalController", "append", True),
    tgt("qiskit.passmanager.flow_controllers.DoWhileController", "append", True),
    tgt("qiskit.passmanager.flow_controllers.FlowControllerLinear", "append", True)],
   f"append methods of the built-in flow controllers removed in 1.0.0: ConditionalController.append, DoWhileController.append, "
   f"FlowControllerLinear.append. {OLD}:qiskit/passmanager/flow_controllers.py lines 53, 110, 171. The task pipeline is frozen at "
   f"construction. Release note {NOTES}upgrade-pass-manager-98aa64edde67b5bb.yaml.",
   [f"{OLD}:qiskit/passmanager/flow_controllers.py", f"{NEW}:qiskit/passmanager/flow_controllers.py", NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
   "Before: ctl = ConditionalController(cond); ctl.append(pass_)\nAfter:  ConditionalController(pass_, condition=cond) (pass the tasks to the constructor).")

bc("class_removal", "reference",
   [tgt("qiskit.passmanager.flow_controllers.FlowController"), tgt("qiskit.transpiler.fencedobjs.FencedObject"),
    tgt("qiskit.transpiler.fencedobjs.FencedPropertySet"), tgt("qiskit.transpiler.fencedobjs.FencedDAGCircuit"),
    tgt("qiskit.transpiler.runningpassmanager.RunningPassManager")],
   f"Legacy pass-manager classes removed in 1.0.0: FlowController, FencedObject, FencedPropertySet, FencedDAGCircuit, "
   f"RunningPassManager. {OLD}: qiskit/passmanager/flow_controllers.py (FlowController), qiskit/transpiler/fencedobjs.py, "
   f"qiskit/transpiler/runningpassmanager.py. Release note {NOTES}upgrade-pass-manager-98aa64edde67b5bb.yaml.",
   [f"{OLD}:qiskit/passmanager/flow_controllers.py", f"{OLD}:qiskit/transpiler/fencedobjs.py", f"{OLD}:qiskit/transpiler/runningpassmanager.py",
    NOTES + "upgrade-pass-manager-98aa64edde67b5bb.yaml"],
   "No replacement is named for these classes; use the concrete controllers (ConditionalController, DoWhileController, "
   "FlowControllerLinear) or PassManager.",
   "The sources name no replacement for these classes. Their use sites need a manual decision.")

bc(None, "call",
   [tgt("qiskit.transpiler.StagedPassManager", "append", True), tgt("qiskit.transpiler.passmanager.StagedPassManager", "append", True)],
   f"StagedPassManager.append raises NotImplementedError in 1.0.0. {OLD}:qiskit/transpiler/passmanager.py:506 accepts passes; "
   f"{NEW}:qiskit/transpiler/passmanager.py:353-357 raises NotImplementedError.",
   [f"{OLD}:qiskit/transpiler/passmanager.py:506", f"{NEW}:qiskit/transpiler/passmanager.py:353"],
   "No replacement is given in the sources. Set the stage attributes or build a PassManager instead.",
   "The sources give no replacement for appending to a StagedPassManager. The stage model's intended replacement is "
   "not documented here.")

bc("alias_removal", "reference", grid(TGT, ["aquire_alignment"], True),
   f"Target.aquire_alignment (misspelled alias property) removed in 1.0.0 (deprecated 0.24). {OLD}:qiskit/transpiler/target.py:1161-1173 "
   f"defines it; absent at {NEW}. The real attribute acquire_alignment remains. Release note {NOTES}deprecate_aquire_alignment-28f64480ed838328.yaml.",
   [f"{OLD}:qiskit/transpiler/target.py:1161", NOTES + "deprecate_aquire_alignment-28f64480ed838328.yaml"],
   "Before: target.aquire_alignment\nAfter:  target.acquire_alignment")

bc("method_removal", "reference",
   [tgt("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
   f"get_vf2_call_limit removed in 1.0.0 (deprecated 0.25). {OLD}:qiskit/transpiler/preset_passmanagers/common.py:604 returns "
   f"Optional[int]; {NEW} has get_vf2_limits (same arguments) returning a VF2Limits namedtuple (call_limit, max_trials). "
   f"Release note {NOTES}deprecation-passmanager-0.25-95eb9b45b517370a.yaml.",
   [f"{OLD}:qiskit/transpiler/preset_passmanagers/common.py:604", f"{NEW}:qiskit/transpiler/preset_passmanagers/common.py:608-611",
    NOTES + "deprecation-passmanager-0.25-95eb9b45b517370a.yaml"],
   "Before: limit = get_vf2_call_limit(optimization_level, layout_method, initial_layout)\n"
   "After:  limit = get_vf2_limits(optimization_level, layout_method, initial_layout).call_limit  (VF2Limits fields verified)")

bc(None, "call", [tgt("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", True), tgt("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", True),
                  tgt("qiskit.dagcircuit.dagcircuit.DAGCircuit", "apply_operation_back", True),
                  tgt("qiskit.dagcircuit.dagcircuit.DAGCircuit", "apply_operation_front", True)],
   f"DAGCircuit.apply_operation_back/front no longer accept None for qargs or cargs in 1.0.0. {OLD}:qiskit/dagcircuit/dagcircuit.py:660 and :713 "
   f"map None to () with a warning; {NEW}:qiskit/dagcircuit/dagcircuit.py has no None branch. Release note {NOTES}remove-dag-none-be220777dc246803.yaml.",
   [f"{OLD}:qiskit/dagcircuit/dagcircuit.py:660", NOTES + "remove-dag-none-be220777dc246803.yaml"],
   "Before: dag.apply_operation_back(op, None, None)\nAfter:  dag.apply_operation_back(op, (), ())")

# ---------------------------------------------------------------- pulse
bc("method_removal", "reference",
   grid(["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"], ["scoped_parameters", "search_parameters"], True),
   f"ScheduleBlock.scoped_parameters and search_parameters removed in 1.0.0. {OLD}:qiskit/pulse/schedule.py defines both; absent at {NEW}. "
   f"Release note {NOTES}remove-pulse-scoped-parameters-fa897399900f2ef2.yaml (issue #11654).",
   [f"{OLD}:qiskit/pulse/schedule.py", NOTES + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"],
   "Before: sb.scoped_parameters() / sb.search_parameters(...)\nAfter:  sb.parameters; to tell subroutines apart, iterate sb.references "
   "and compare each subreference's Schedule.parameters.",
   "The note's replacement lists all parameters, but it does not give the per-subroutine view that scoped_parameters "
   "offered. Code that needs that view must be rewritten by hand.")

pulse_builder = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings",
                 "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]
bc("method_removal", "reference",
   [tgt(f"qiskit.pulse.builder.{n}") for n in pulse_builder] + [tgt(f"qiskit.pulse.{n}") for n in pulse_builder
                                                              if n != "call_gate"],
   f"Circuit-level builder functions removed from qiskit.pulse.builder in 1.0.0: call_gate, cx, u1, u2, u3, x, "
   f"active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings. "
   f"{OLD}:qiskit/pulse/builder.py defines them and qiskit/pulse/__init__.py re-exports all but call_gate. Absent at {NEW}. "
   f"Release note {NOTES}remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml.",
   [f"{OLD}:qiskit/pulse/builder.py", f"{OLD}:qiskit/pulse/__init__.py:65", NOTES + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
   "Before: with pulse.build(backend): pulse.x(0)  /  pulse.cx(0, 1)\nAfter:  calibrate from the backend: "
   "pulse.call(backend.target['x'][(0,)].calibration); for circuits, schedule them first: "
   "sched = schedule(transpile(qc, backend), backend); with pulse.build(backend) as s: pulse.call(sched) (the note's example).")

bc(None, "call", [tgt("qiskit.pulse.builder.build"), tgt("qiskit.pulse.build")],
   f"pulse.builder.build no longer takes default_transpiler_settings or default_circuit_scheduler_settings in 1.0.0. "
   f"{OLD}:qiskit/pulse/builder.py:937 has them; {NEW}:qiskit/pulse/builder.py:774 does not. Release note "
   f"{NOTES}remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml.",
   [f"{OLD}:qiskit/pulse/builder.py:937", f"{NEW}:qiskit/pulse/builder.py:774", NOTES + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
   "Before: pulse.build(backend, default_transpiler_settings=...)\nAfter:  transpile and schedule the circuit before the builder context.",
   "The note says only that the arguments are removed; the sources give no argument-level replacement beyond the schedule example.")

bc("class_removal", "reference",
   [tgt("qiskit.pulse.Call"), tgt("qiskit.pulse.instructions.Call"), tgt("qiskit.pulse.instructions.call.Call")],
   f"qiskit.pulse.instructions.Call removed in 1.0.0 (deprecated 0.46). {OLD}:qiskit/pulse/instructions/call.py defines it and "
   f"qiskit/pulse/__init__.py re-exports it; absent at {NEW}. Release note {NOTES}deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml.",
   [f"{OLD}:qiskit/pulse/instructions/call.py", NOTES + "deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"],
   "No alternative pulse instruction is provided (release note). The builder function pulse.call(schedule) is a different API.",
   "The note gives no instruction-level replacement, so the call sites need a manual decision.")

bc("class_removal", "reference",
   [tgt("qiskit.pulse.library.ParametricPulse"), tgt("qiskit.pulse.library.parametric_pulses.ParametricPulse")],
   f"ParametricPulse and its subclasses removed in 1.0.0 (deprecated 0.39). {OLD}:qiskit/pulse/library/parametric_pulses.py defines "
   f"ParametricPulse, Gaussian, GaussianSquare, Drag, Constant as subclasses; the module is absent at {NEW}, and the names Gaussian, "
   f"GaussianSquare, Drag and Constant are re-exported as SymbolicPulse subclasses. Release note "
   f"{NOTES}remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml.",
   [f"{OLD}:qiskit/pulse/library/parametric_pulses.py", f"{NEW}:qiskit/pulse/library/__init__.py:78",
    NOTES + "remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"],
   "Before: class MyPulse(ParametricPulse)\nAfter:  class MyPulse(SymbolicPulse)  (qiskit.pulse.library.SymbolicPulse, per the note)",
   "Not a drop-in. SymbolicPulse validates parameters at construction and has its own parameter model; "
   "subclasses need reimplementing, not renaming.")

discrete = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv",
            "sech", "sech_deriv", "gaussian_square", "drag"]
bc("method_removal", "reference",
   [tgt(f"qiskit.pulse.library.{n}") for n in discrete] + [tgt("qiskit.pulse.library.discrete")],
   f"Discrete pulse library removed in 1.0.0 (deprecated 0.46): the functions {', '.join(discrete)} (exported by qiskit.pulse.library in "
   f"{OLD}:qiskit/pulse/library/__init__.py:100-113) and the module qiskit/pulse/library/discrete.py. Absent at {NEW}. Release note "
   f"{NOTES}remove-discrete-pulse-library-d7aa098a528161df.yaml.",
   [f"{OLD}:qiskit/pulse/library/discrete.py", f"{OLD}:qiskit/pulse/library/__init__.py:100", NOTES + "remove-discrete-pulse-library-d7aa098a528161df.yaml"],
   "Name-level mapping (inferred from 1.0.0 exports, not from the note): constant->Constant, square->Square, sawtooth->Sawtooth, "
   "triangle->Triangle, cos->Cos, sin->Sin, gaussian->Gaussian, gaussian_deriv->GaussianDeriv, sech->Sech, sech_deriv->SechDeriv, "
   "gaussian_square->GaussianSquare, drag->Drag (qiskit.pulse.library SymbolicPulse classes). The new objects are pulse objects, "
   "not Waveform samples.",
   "The note says each removed pulse 'has a SymbolicPulse counterpart' but gives no mapping or argument list. zero has no "
   "counterpart in 1.0.0. The return type changes from Waveform to a SymbolicPulse, so call sites that read samples must change.")

bc(None, "subclass", [tgt("qiskit.pulse.SymbolicPulse"), tgt("qiskit.pulse.library.SymbolicPulse")],
   f"SymbolicPulse validates parameters at construction in 1.0.0; custom subclasses that did not call validate_parameters "
   f"now trigger it. {NEW}:qiskit/pulse/library/symbolic_pulses.py:452 calls self.validate_parameters() unless "
   f"disable_validation (class attribute, line 399, default False). Release note {NOTES}symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml.",
   [f"{NEW}:qiskit/pulse/library/symbolic_pulses.py:399", f"{NEW}:qiskit/pulse/library/symbolic_pulses.py:452",
    NOTES + "symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml"],
   "Before: class MyPulse(SymbolicPulse): ...  (no validation at construction)\nAfter:  class MyPulse(SymbolicPulse): disable_validation = True  "
   "(restores the 0.46 behaviour for custom pulses). Note: the release note says setting it to False disables validation; the code "
   "does the opposite (True disables it), and the code was followed.")

# ---------------------------------------------------------------- visualization
bc(None, "reference",
   [tgt("qiskit.visualization.pulse"), tgt("qiskit.visualization.SchedStyle"), tgt("qiskit.visualization.PulseStyle"),
    tgt("qiskit.visualization.cubic_spline"), tgt("qiskit.visualization.linear"), tgt("qiskit.visualization.step_wise")],
   f"Legacy pulse visualisation removed in 1.0.0: the qiskit.visualization.pulse package (qcstyle, matplotlib, interpolation: "
   f"SchedStyle, PulseStyle, EventsOutputChannels, WaveformDrawer, ScheduleDrawer, interp1d, step_wise) and the names "
   f"SchedStyle, PulseStyle, cubic_spline, linear, step_wise exported from qiskit.visualization. {OLD} has them; absent at {NEW}. "
   f"Release note {NOTES}remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml.",
   [f"{OLD}:qiskit/visualization/pulse/", f"{OLD}:qiskit/visualization/__init__.py", NOTES + "remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"],
   "Before: from qiskit.visualization.pulse import ScheduleDrawer / SchedStyle\nAfter:  from qiskit.visualization import pulse_drawer (the note's replacement; "
   "pulse_drawer is exported at 1.0.0).",
   "The note gives only pulse_drawer as the replacement. cubic_spline, linear and step_wise have no replacement named in the sources.")

bc("method_removal", "reference",
   [tgt("qiskit.visualization.state_visualization.num_to_latex_ket"), tgt("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
   f"num_to_latex_ket and numbers_to_latex_terms removed in 1.0.0. {OLD}:qiskit/visualization/state_visualization.py defines both; "
   f"{NEW} does not. The release note says they were removed in Qiskit 0.40, but 0.46.0 still defines them, so the removal "
   f"falls in this range. Release note {NOTES}fix_11143-d32a262538873a9d.yaml.",
   [f"{OLD}:qiskit/visualization/state_visualization.py", NOTES + "fix_11143-d32a262538873a9d.yaml"],
   "The note suggests SymPy's nsimplify and latex for similar output. That is a third-party substitution, not a Qiskit API.",
   "No Qiskit replacement exists. The note points to SymPy functions, which are outside these sources.")

bc(None, "import", [tgt("qiskit.visualization.qcstyle")],
   f"Module qiskit.visualization.qcstyle removed in 1.0.0 (deprecated 0.39). {OLD}:qiskit/visualization/qcstyle.py present; absent at {NEW}. "
   f"Release note {NOTES}iqp-default-1.0-d9335e866ac8fdbc.yaml.",
   [f"{OLD}:qiskit/visualization/qcstyle.py", NOTES + "iqp-default-1.0-d9335e866ac8fdbc.yaml"],
   "Before: from qiskit.visualization.qcstyle import ...\nAfter:  from qiskit.visualization.circuit.qcstyle import ... (exists at 1.0.0)")

bc(None, "call", [tgt("qiskit.visualization.plot_histogram"), tgt("qiskit.visualization.counts_visualization.plot_histogram")],
   f"plot_histogram no longer redirects distribution data (QuasiDistribution, ProbDistribution, float-valued dicts) to "
   f"plot_distribution in 1.0.0. {OLD}:qiskit/visualization/counts_visualization.py:63 warns and redirects via @deprecate_arg; "
   f"{NEW}:qiskit/visualization/counts_visualization.py:48 keeps _is_deprecated_data_format but nothing calls it, so such data "
   f"is handled as counts. Release note {NOTES}remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml.",
   [f"{OLD}:qiskit/visualization/counts_visualization.py:63", f"{NEW}:qiskit/visualization/counts_visualization.py:48",
    NOTES + "remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],
   "Before: plot_histogram(prob_dist)\nAfter:  plot_distribution(prob_dist) (exported at 1.0.0).",
   "A call cannot be filtered on argument type statically, and no test here checks how a distribution-type dict is drawn "
   "at 1.0.0. Check each call's data argument by hand.")

bc(None, "call",
   [tgt("qiskit.visualization.circuit_drawer"), tgt("qiskit.circuit.QuantumCircuit", "draw", True),
    tgt("qiskit.circuit.quantumcircuit.QuantumCircuit", "draw", True)],
   f"Default circuit drawing style changed in 1.0.0: with style unset, the matplotlib drawer uses 'iqp' (the 0.46 'default' was mapped "
   f"to 'clifford'). {OLD}:qiskit/visualization/circuit/qcstyle.py:308 maps default->clifford; {NEW}:qiskit/visualization/circuit/"
   f"qcstyle.py:212 maps default->DefaultStyle (iqp). Only matplotlib output is affected. Release note "
   f"{NOTES}iqp-default-1.0-d9335e866ac8fdbc.yaml.",
   [f"{OLD}:qiskit/visualization/circuit/qcstyle.py:308", f"{NEW}:qiskit/visualization/circuit/qcstyle.py:212",
    NOTES + "iqp-default-1.0-d9335e866ac8fdbc.yaml"],
   "To keep the 0.46 look: pass style='clifford' (e.g. qc.draw(output='mpl', style='clifford')).",
   omits=[{"name": "style", "position": 3}])

bc(None, "write", [tgt("qiskit.visualization.timeline.stylesheet.QiskitTimelineStyle")],
   f"The 'link_interval_dt' stylesheet key was removed in 1.0.0 (upgrade_visualization). {OLD}:qiskit/visualization/timeline/"
   f"stylesheet.py:49 maps it to formatter.margin.link_interval_percent with a deprecation; {NEW} has no such mapping. "
   f"Release note {NOTES}rollup-removals-ce8326ea90c0ad99.yaml.",
   [f"{OLD}:qiskit/visualization/timeline/stylesheet.py:49", NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
   "Before: style key 'link_interval_dt'\nAfter:  'link_interval_percent' (the note's new name).",
   "The key is a string in a style dict, so no call pattern can locate it. The pattern below only finds QiskitTimelineStyle "
   "uses; search string literals for link_interval_dt by hand.")

# ---------------------------------------------------------------- primitives
bc(None, "call",
   [tgt("qiskit.primitives.BaseEstimator", "run", True), tgt("qiskit.primitives.Estimator", "run", True),
    tgt("qiskit.primitives.BackendEstimator", "run", True)],
   f"Estimator.run no longer accepts a PauliList as observables in 1.0.0. {OLD}:qiskit/primitives/base/base_estimator.py:159 "
   f"documents an implicit PauliList -> SparsePauliOp(coeffs=1) conversion; {NEW}:qiskit/primitives/containers/observables_array.py "
   f"coerce_observable accepts Pauli, str, Mapping and SparsePauliOp and raises TypeError for any other type. Release note "
   f"{NOTES}dep-estimator-paulilist-ef2bb2865b66f012.yaml.",
   [f"{OLD}:qiskit/primitives/base/base_estimator.py:159", f"{NEW}:qiskit/primitives/containers/observables_array.py:148-200",
    NOTES + "dep-estimator-paulilist-ef2bb2865b66f012.yaml"],
   "Before: est.run(circuits, pauli_list)\nAfter:  est.run(circuits, SparsePauliOp(pauli_list))")

bc("base_class_removal", "subclass", [tgt("qiskit.primitives.primitive_job.PrimitiveJob")],
   f"PrimitiveJob no longer inherits JobV1 in 1.0.0. {OLD}:qiskit/primitives/primitive_job.py:27 is `class PrimitiveJob(JobV1, Generic[T])`; "
   f"{NEW}:qiskit/primitives/primitive_job.py:25 is `class PrimitiveJob(BasePrimitiveJob[...])`. Release note "
   f"{NOTES}update-primitive-job-f5c9b31f68c3ec3d.yaml.",
   [f"{OLD}:qiskit/primitives/primitive_job.py:27", f"{NEW}:qiskit/primitives/primitive_job.py:25",
    NOTES + "update-primitive-job-f5c9b31f68c3ec3d.yaml"],
   "Use the BasePrimitiveJob interface (for example result() and status()) instead of JobV1 helpers.",
   "The sources do not list the JobV1 members that client code relied on. Check which ones a client calls before the "
   "base-class change is repaired.")

bc("method_removal", "reference",
   [tgt("qiskit.primitives.primitive_job.PrimitiveJob", "submit", True),
    tgt("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state", True)],
   f"PrimitiveJob.submit and PrimitiveJob.wait_for_final_state removed in 1.0.0 (deprecated 0.46). {OLD}:qiskit/primitives/primitive_job.py "
   f"defines both; absent at {NEW}. Release note {NOTES}update-primitive-job-f5c9b31f68c3ec3d.yaml says they were not intended to be public.",
   [f"{OLD}:qiskit/primitives/primitive_job.py", NOTES + "update-primitive-job-f5c9b31f68c3ec3d.yaml"],
   "No replacement is named in the sources.",
   "The note says these were never public. The sources give no replacement; client calls need a manual decision.")

# ---------------------------------------------------------------- qobj converters
conv_to = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency",
           "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]
conv_from = ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
             "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]
bc("method_removal", "reference",
   grid(["qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"], conv_to, True) +
   grid(["qiskit.qobj.converters.QobjToInstructionConverter", "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"], conv_from, True),
   f"Public per-instruction methods of InstructionToQobjConverter and QobjToInstructionConverter removed in 1.0.0 (deprecated 0.46): "
   f"{OLD}:qiskit/qobj/converters/pulse_instruction.py defines them; {NEW} has none, and the classes are called as functions "
   f"instead (__call__ at lines 124 and 544). Release note {NOTES}remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml.",
   [f"{OLD}:qiskit/qobj/converters/pulse_instruction.py", f"{NEW}:qiskit/qobj/converters/pulse_instruction.py:124",
    NOTES + "remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"],
   "Before: InstructionToQobjConverter.convert_play(shift, instruction)\nAfter:  InstructionToQobjConverter(...)(shift, instruction) "
   "(call the instance; QobjToInstructionConverter(...)(instruction) for the reverse).")

# ---------------------------------------------------------------- providers
bc(None, "call",
   [tgt("qiskit.providers.backend_compat.convert_to_target"), tgt("qiskit.providers.convert_to_target")],
   f"convert_to_target: add_delay default changed from False to True in 1.0.0. {OLD}:qiskit/providers/backend_compat.py:33-40 "
   f"(add_delay=False); {NEW}:qiskit/providers/backend_compat.py:32-40 (add_delay=True). Release note "
   f"{NOTES}Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml.",
   [f"{OLD}:qiskit/providers/backend_compat.py:33", f"{NEW}:qiskit/providers/backend_compat.py:32",
    NOTES + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],
   "To keep the 0.46 behaviour: pass add_delay=False explicitly.",
   omits=[{"name": "add_delay", "position": 4}])

bc(None, "call",
   [tgt("qiskit.providers.backend_compat.convert_to_target"), tgt("qiskit.providers.convert_to_target")],
   f"convert_to_target: filter_faulty default changed from False to True in 1.0.0. {OLD}:qiskit/providers/backend_compat.py:33-40 "
   f"(filter_faulty=False); {NEW}:qiskit/providers/backend_compat.py:32-40 (filter_faulty=True). Release note "
   f"{NOTES}Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml.",
   [f"{OLD}:qiskit/providers/backend_compat.py:33", f"{NEW}:qiskit/providers/backend_compat.py:32",
    NOTES + "Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],
   "To keep the 0.46 behaviour: pass filter_faulty=False explicitly.",
   omits=[{"name": "filter_faulty", "position": 5}])

bc(None, "call", [tgt("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
   f"generate_preset_pass_manager: approximation_degree default changed from None to 1.0 in 1.0.0. {OLD}:qiskit/transpiler/"
   f"preset_passmanagers/__init__.py:86 (None, which implicitly approximated for approximation_degree != 1.0) and {NEW}:"
   f"qiskit/transpiler/preset_passmanagers/__init__.py:87 (1.0). Release note {NOTES}preset-pass-manager-approximation-degree-503198b1974adf79.yaml.",
   [f"{OLD}:qiskit/transpiler/preset_passmanagers/__init__.py:86", f"{NEW}:qiskit/transpiler/preset_passmanagers/__init__.py:87",
    NOTES + "preset-pass-manager-approximation-degree-503198b1974adf79.yaml"],
   "Pass approximation_degree explicitly to choose the approximation; do not rely on the default.",
   "The sources do not show whether passing None in 1.0.0 reproduces the 0.46 default. Confirm before relying on it.",
   omits=[{"name": "approximation_degree", "position": 14}])

bc(None, "call", [tgt("qiskit.synthesis.TwoQubitBasisDecomposer", "__call__", False),
                  tgt("qiskit.synthesis.two_qubit.two_qubit_decompose.TwoQubitBasisDecomposer", "__call__", False)],
   f"TwoQubitBasisDecomposer.__call__ no longer accepts the keyword alias target= in 1.0.0. {OLD}:qiskit/synthesis/two_qubit/"
   f"two_qubit_decompose.py:~1088 has @deprecate_arg('target', new_alias='unitary'); {NEW}:qiskit/synthesis/two_qubit/"
   f"two_qubit_decompose.py:1148 takes unitary only. Release note {NOTES}rollup-removals-ce8326ea90c0ad99.yaml (deprecated 0.40).",
   [f"{OLD}:qiskit/synthesis/two_qubit/two_qubit_decompose.py:1088", f"{NEW}:qiskit/synthesis/two_qubit/two_qubit_decompose.py:1148",
    NOTES + "rollup-removals-ce8326ea90c0ad99.yaml"],
   "Before: decomposer(target=U)\nAfter:  decomposer(U)  or  decomposer(unitary=U)",
   "Calls through an instance (decomposer(...)) may not be matched by a __call__ member pattern; check by hand.",
   keywords=["target"])

bc("method_removal", "reference",
   [tgt("qiskit.quantum_info.Clifford", "__getitem__", False), tgt("qiskit.quantum_info.Clifford", "__setitem__", False),
    tgt("qiskit.quantum_info.operators.symplectic.clifford.Clifford", "__getitem__", False),
    tgt("qiskit.quantum_info.operators.symplectic.clifford.Clifford", "__setitem__", False)],
   f"Clifford indexing (__getitem__ and __setitem__) removed in 1.0.0 (deprecated 0.44). {OLD}:qiskit/quantum_info/operators/symplectic/"
   f"clifford.py:237 and :247 define them; {NEW} has neither. Release note {NOTES}deprecate_clifford_indexing-5e3500301a696bdc.yaml.",
   [f"{OLD}:qiskit/quantum_info/operators/symplectic/clifford.py:237", NOTES + "deprecate_clifford_indexing-5e3500301a696bdc.yaml"],
   "Before: cliff[i]  /  cliff[i] = x\nAfter:  cliff.tableau[i]  /  cliff.tableau[i] = x (the note: index or iterate through the tableau attribute).",
   "Subscript syntax is not a member call, so the __getitem__/__setitem__ patterns may not match real code. Search for "
   "subscripts on Clifford objects by hand.")

# ---------------------------------------------------------------- utils / removed packages
bc("class_removal", "reference",
   [tgt("qiskit.utils.QuantumInstance"), tgt("qiskit.utils.quantum_instance.QuantumInstance")],
   f"QuantumInstance removed in 1.0.0 (deprecated 0.44). {OLD}:qiskit/utils/quantum_instance.py defines it; absent at {NEW}. "
   f"Release note {NOTES}remove-opflow-qi-utils-3debd943c65b17da.yaml.",
   [f"{OLD}:qiskit/utils/quantum_instance.py", NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml"],
   "The note says the functionality is covered by primitives and links a QuantumInstance migration guide (qisk.it/qi_migration). No code mapping is given.",
   "The migration guide link was not fetched, and the sources give no code mapping from QuantumInstance to primitives.")

bc("method_removal", "reference",
   [tgt("qiskit.utils.get_entangler_map"), tgt("qiskit.utils.validate_entangler_map"), tgt("qiskit.utils.has_aer"),
    tgt("qiskit.utils.has_ibmq"), tgt("qiskit.utils.name_args"), tgt("qiskit.utils.summarize_circuits")],
   f"qiskit.utils helpers removed in 1.0.0: get_entangler_map, validate_entangler_map, has_aer, has_ibmq, name_args, "
   f"summarize_circuits. {OLD}:qiskit/utils/__init__.py exports them from entangler_map.py, backend_utils.py, name_unnamed_args.py "
   f"and circuit_utils.py; absent at {NEW}, which exports only parallel_map and the core utils. Release note "
   f"{NOTES}remove-algorithm-utils-707648b69af439dc.yaml.",
   [f"{OLD}:qiskit/utils/__init__.py", NOTES + "remove-algorithm-utils-707648b69af439dc.yaml"],
   "The note says these utilities moved to the qiskit_algorithms.utils package. It does not list which helper moved where.",
   "The migration target for these helpers is outside these sources (qiskit_algorithms), so it is unverified.")

bc("alias_removal", "reference",
   [tgt("qiskit.utils.algorithm_globals")],
   f"qiskit.utils.algorithm_globals removed in 1.0.0 (deprecated 0.45). {OLD}:qiskit/utils/algorithm_globals.py defines it; absent at {NEW}. "
   f"Release note {NOTES}remove-algorithm-utils-707648b69af439dc.yaml.",
   [f"{OLD}:qiskit/utils/algorithm_globals.py", NOTES + "remove-algorithm-utils-707648b69af439dc.yaml"],
   "The note says it moved to qiskit_algorithms.utils, which is outside these sources.",
   "The new location (qiskit_algorithms.utils.algorithm_globals) is not verified in these sources.")

bc(None, "import",
   [tgt(f"qiskit.utils.{m}") for m in ["arithmetic", "circuit_utils", "entangler_map", "name_unnamed_args", "validation",
                                       "quantum_instance", "backend_utils", "mitigation", "measurement_error_mitigation", "run_circuits"]],
   f"qiskit.utils modules removed in 1.0.0 (deprecated 0.45/0.46): arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, "
   f"quantum_instance, backend_utils, mitigation, measurement_error_mitigation, run_circuits. {OLD} has each; {NEW} has none. "
   f"Release notes {NOTES}remove-algorithm-utils-707648b69af439dc.yaml and {NOTES}remove-opflow-qi-utils-3debd943c65b17da.yaml.",
   [f"{OLD}:qiskit/utils/", NOTES + "remove-algorithm-utils-707648b69af439dc.yaml", NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml"],
   "Use qiskit_algorithms.utils for the algorithm helpers (the note) and primitives for execution (QuantumInstance replacement).",
   "The qiskit_algorithms package is outside these sources, so the per-module mapping is not verified.")

bc(None, "import", [tgt("qiskit.opflow")],
   f"qiskit.opflow module removed in 1.0.0 (deprecated 0.44). {OLD}: 72 files under qiskit/opflow/; {NEW}: none. Release note "
   f"{NOTES}remove-opflow-qi-utils-3debd943c65b17da.yaml, which links an Opflow migration guide (qisk.it/opflow_migration).",
   [f"{OLD}:qiskit/opflow/", NOTES + "remove-opflow-qi-utils-3debd943c65b17da.yaml"],
   "No in-repo replacement. The note refers to the Opflow migration guide, which was not fetched.",
   "The Opflow migration guide was not fetched, and the sources give no code mapping. Client use sites need a manual decision.")

bc(None, "import", [tgt("qiskit.algorithms")],
   f"qiskit.algorithms module removed in 1.0.0 (deprecated 0.44). {OLD}: 161 files under qiskit/algorithms/; {NEW}: none. The algorithms "
   f"moved to the standalone qiskit_algorithms package. Release note {NOTES}remove-qiskit-algorithms-a43541fe24b72208.yaml.",
   [f"{OLD}:qiskit/algorithms/", NOTES + "remove-qiskit-algorithms-a43541fe24b72208.yaml"],
   "Change the import root to qiskit_algorithms (the note's replacement package).",
   "qiskit_algorithms is outside these sources, so names and signatures there are not verified.")

# ---------------------------------------------------------------- environment / packaging
BCS.append({
    "BC_description": (f"Dependency floors raised in 1.0.0: symengine is now a hard requirement for all platforms (>= 0.11), and "
                       f"rustworkx >= 0.14.0 is required. sympy is no longer the fallback. {NEW}: release notes "
                       f"{NOTES}platform-support-f7f693aaf5dec044.yaml, {NOTES}symengine_1-c907ed541eeb9a02.yaml, "
                       f"{NOTES}add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml."),
    "Reference": [NOTES + "platform-support-f7f693aaf5dec044.yaml", NOTES + "symengine_1-c907ed541eeb9a02.yaml",
                  NOTES + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Install symengine>=0.11 and rustworkx>=0.14.0 in the environment; i686 Linux, 32-bit Windows and s390x need "
                         "a source build of symengine.",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})
BCS.append({
    "BC_description": (f"Build and platform floors changed in 1.0.0: minimum Rust for source builds is 1.70 (from 1.64); macOS wheels need "
                       f"macOS >= 10.12; 32-bit platforms (i686 Linux, 32-bit Windows) on Python < 3.10 moved from Tier 2 to Tier 3. "
                       f"Release notes {NOTES}bump-msrv-f1449061b057cac5.yaml and {NOTES}platform-support-f7f693aaf5dec044.yaml."),
    "Reference": [NOTES + "bump-msrv-f1449061b057cac5.yaml", NOTES + "platform-support-f7f693aaf5dec044.yaml"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Use Rust >= 1.70 for source builds, macOS >= 10.12 for the PyPI wheels, and a source build of symengine on "
                         "the Tier-3 platforms.",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})
BCS.append({
    "BC_description": (f"psutil is no longer a dependency in 1.0.0. parallel_map, transpile and PassManager.run choose the default "
                       f"number of processes differently, so a client may get more or fewer workers. Release note "
                       f"{NOTES}psutil-dependancy-removed-bf5366f516d92378.yaml."),
    "Reference": [NOTES + "psutil-dependancy-removed-bf5366f516d92378.yaml"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Set num_processes= on the calls, or QISKIT_NUM_PROCS / num_processes in the user configuration file.",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})
BCS.append({
    "BC_description": (f"Packaging change in 1.0.0: the qiskit-terra distribution is removed and the qiskit distribution is the code "
                       f"package. There is no pip upgrade path from qiskit-terra to qiskit, so an environment that has qiskit-terra "
                       f"installed must be rebuilt. Commit e91947e1b (Replace qiskit metapackage with qiskit-terra, #11271), "
                       f"in {OLD}..{NEW}."),
    "Reference": ["commit e91947e1b (Replace qiskit metapackage with qiskit-terra, #11271)", f"{NEW}:qiskit/__init__.py"],
    "bc_type": None,
    "Changed_object": {"type": "environment"},
    "Adaptation_method": "Start a new virtualenv and install qiskit==1.0.0; do not keep qiskit-terra installed alongside it.",
    "RequireInfoFlag": False,
    "RequireInfo": "",
})

# ---------------------------------------------------------------- fake provider (computed)
old_fp = names_for(LIB, OLD, "qiskit/providers/fake_provider/__init__.py") or set()
new_fp = names_for(LIB, NEW, "qiskit/providers/fake_provider/__init__.py") or set()
removed_fp = sorted(n for n in old_fp - new_fp if n[:1].isupper())
fp_targets = [tgt(f"qiskit.providers.fake_provider.{n}") for n in removed_fp]
fp_modules = ["backends", "fake_backend_v2", "fake_qasm_simulator", "fake_job", "fake_qobj", "fake_provider",
              "utils.configurable_backend", "fake_mumbai_v2"]
fp_targets += [tgt(f"qiskit.providers.fake_provider.{m}") for m in fp_modules]
bc("class_removal", "reference", fp_targets,
   f"Named fake backends, fake providers and fake jobs removed from qiskit.providers.fake_provider in 1.0.0 ({len(removed_fp)} exported "
   f"classes: FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeQasmSimulator, FakeJob, "
   f"FakeQobj, ConfigurableFakeBackend and the named V1/V2 backends such as FakeArmonk, FakeCambridgeAlternativeBasis). Modules backends, "
   f"fake_backend_v2, fake_qasm_simulator, fake_job, fake_qobj, fake_provider, utils.configurable_backend and fake_mumbai_v2 are removed "
   f"too. {OLD} exports them from qiskit/providers/fake_provider/__init__.py; {NEW} exports only FakeBackend, FakeQasmBackend, "
   f"FakePulseBackend, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake1Q, the V1 Fake5QV1/Fake20QV1/Fake7QPulseV1/Fake27QPulseV1/Fake127QPulseV1 "
   f"and GenericBackendV2. Release note {NOTES}remove-fake-provider-and-backends-2fcf5256c772935f.yaml.",
   [f"{OLD}:qiskit/providers/fake_provider/__init__.py", f"{NEW}:qiskit/providers/fake_provider/__init__.py",
    NOTES + "remove-fake-provider-and-backends-2fcf5256c772935f.yaml"],
   "Named backends: from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke (the note; it needs qiskit-ibm-runtime). "
   "Generic test backend: from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5) "
   "(the note's example; it generates different properties from FakeBackend5QV2).",
   "The named backends have no in-repo replacement. GenericBackendV2 gives different results (the note says so), so it is not a drop-in. "
   "The list of removed names is computed from the 0.46.0 and 1.0.0 exports (AST), not from the release note.")

# ---------------------------------------------------------------- write out
for i, b in enumerate(BCS):
    b["Id"] = i
ordered = [{"Id": b["Id"], "BC_description": b["BC_description"], "Reference": b["Reference"],
            "bc_type": b["bc_type"], "Changed_object": b["Changed_object"],
            "Adaptation_method": b["Adaptation_method"], "RequireInfoFlag": b["RequireInfoFlag"],
            "RequireInfo": b["RequireInfo"]} for b in BCS]
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": ordered}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(f"wrote {len(ordered)} BCs to {OUT}; fake-provider names: {len(removed_fp)}")
