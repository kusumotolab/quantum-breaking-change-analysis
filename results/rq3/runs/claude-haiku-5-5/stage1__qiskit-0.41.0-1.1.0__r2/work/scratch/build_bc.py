"""Build bc_candidate_list.json and bc_final_list.json for qiskit 0.41.0 -> 1.1.0.

Candidate = every BC extracted from the release notes before source verification.
Final     = candidate minus the entries the source check refuted or could not
            locate (each one listed in verification_notes.md), Ids renumbered.
"""
import json
import os
import sys

WORK = sys.argv[1]

QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit",
      "qiskit.circuit.quantumcircuit.QuantumCircuit"]
PLS_GATES = [
    "C3SXGate", "C3XGate", "C4XGate", "CCXGate", "CCZGate", "CHGate", "CSGate",
    "CSXGate", "CSdgGate", "CSwapGate", "CXGate", "CYGate", "CZGate", "DCXGate",
    "ECRGate", "HGate", "IGate", "RC3XGate", "RCCXGate", "SGate", "SXGate",
    "SXdgGate", "SdgGate", "SwapGate", "TGate", "TdgGate", "XGate", "YGate",
    "ZGate", "iSwapGate",
]

entries = []


def add(bc_type, ctype, targets, desc, refs, adapt, flag=False, req="",
        argf=None, drop=None):
    """drop: None to keep, or the reason the source check refuted this entry."""
    co = {"type": ctype}
    if targets is not None:
        co["targets"] = targets
    if argf:
        co["argFilters"] = argf
    entries.append({
        "_drop": drop,
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": req if flag else "",
    })


def m(fqns, member=None):
    if member is None:
        return [{"fqn": f, "member": None} for f in fqns]
    return [{"fqn": f, "member": member, "uncertain": True} for f in fqns]


def mod(fqns):
    return [{"fqn": f, "member": None} for f in fqns]


def qc(member):
    return m(QC, member)


# ---------------------------------------------------------------- 1.0 removals
add("method_removal", "reference", mod(["qiskit.execute", "qiskit.execute_function.execute"]),
    "qiskit.execute (qiskit.execute_function.execute) removed in 1.0 (deprecated in 0.46). "
    "0.23.1 qiskit/__init__.py:96 imports it from qiskit.execute_function; execute_function.py:38 "
    "defines it. Neither exists at 1.1.0. Transpile and run are now separate steps.",
    ["releasenotes/notes/1.0/remove-execute-699e9aca1662c174.yaml",
     "src 0.23.1: qiskit/__init__.py:96, qiskit/execute_function.py:38",
     "src 1.1.0: qiskit/__init__.py __all__ has no execute; no qiskit/execute_function.py"],
    "Before: job = execute(circuit, backend)\nAfter: new_circuit = transpile(circuit, backend)\n"
    "job = backend.run(new_circuit)")

add("alias_removal", "reference", mod(["qiskit.BasicAer", "qiskit.providers.basicaer"]),
    "qiskit.BasicAer alias and the qiskit.providers.basicaer package removed in 1.0 (deprecated in "
    "0.46). 0.23.1 qiskit/__init__.py:90 imports BasicAer; providers/basicaer/__init__.py:73 sets "
    "BasicAer = BasicAerProvider(). Absent at 1.1.0; qiskit.providers.basic_provider replaces it.",
    ["releasenotes/notes/1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml",
     "src 0.23.1: qiskit/__init__.py:90, qiskit/providers/basicaer/__init__.py:73"],
    "Before: from qiskit import BasicAer; BasicAer.get_backend(...)\n"
    "After: from qiskit.providers.basic_provider import BasicProvider\n"
    "provider = BasicProvider(); backend = provider.get_backend(\"basic_simulator\")\n"
    "(the new provider has no global instance; QasmSimulatorPy -> BasicSimulator per the note table)")

add("alias_removal", "reference",
    mod(["qiskit.Aer", "qiskit.IBMQ", "qiskit.providers.aer"]),
    "qiskit.Aer and qiskit.IBMQ lazy aliases, and the qiskit.providers.aer import redirect, removed "
    "in 1.0 (deprecated in 0.46 and 0.40). 0.23.1 qiskit/__init__.py:57-58 installs the redirect and "
    "defines AerWrapper / IBMQWrapper; none of these exist at 1.1.0.",
    ["releasenotes/notes/1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml",
     "releasenotes/notes/1.0/remove-ibmq-4bb57a04991da9af.yaml",
     "src 0.23.1: qiskit/__init__.py:57-58, 106-150"],
    "Aer: from qiskit_aer import Aer (drop-in per the 1.0 note; qiskit.providers.aer -> qiskit_aer).\n"
    "IBMQ: migrate to qiskit-ibm-provider (migration guide linked in the 1.0 note).")

add("alias_removal", "reference", mod(["qiskit.__qiskit_version__"]),
    "qiskit.__qiskit_version__ removed in 1.0 (deprecated in 0.44). 0.23.1 qiskit/__init__.py:103 "
    "defines it from QiskitVersion; absent at 1.1.0.",
    ["releasenotes/notes/1.0/__qiskit_version__11305-bcf134513641462b.yaml",
     "src 0.23.1: qiskit/__init__.py:103"],
    "Before: qiskit.__qiskit_version__['qiskit-terra']\nAfter: qiskit.__version__")

add(None, "import", mod(["qiskit.namespace"]),
    "The qiskit.namespace hook removed in 1.0 (deprecated in 0.44). 0.23.1 qiskit/__init__.py imports "
    "namespace and exposes new_meta_path_finder; both gone at 1.1.0. Affects only packages that "
    "extend the qiskit.* or qiskit.providers.* namespaces.",
    ["releasenotes/notes/1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml",
     "src 0.23.1: qiskit/__init__.py:55"],
    "Ship the extension under its own top-level package name (1.0 note).")

add("class_removal", "reference",
    mod(["qiskit.quantum_info.OneQubitEulerDecomposer", "qiskit.quantum_info.TwoQubitBasisDecomposer",
         "qiskit.quantum_info.XXDecomposer"]),
    "OneQubitEulerDecomposer, TwoQubitBasisDecomposer and XXDecomposer are no longer exported from "
    "qiskit.quantum_info (removed in 1.0; the 1.0 note says they moved to qiskit.synthesis). The "
    "0.23.1 export list includes them; 1.1.0 qiskit.synthesis exports all three.",
    ["releasenotes/notes/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml",
     "src: quantum_info export diff 0.23.1 -> 1.1.0 (scratch/exports.py)"],
    "Before: from qiskit.quantum_info import TwoQubitBasisDecomposer\n"
    "After: from qiskit.synthesis import TwoQubitBasisDecomposer")

add("method_removal", "reference", mod(["qiskit.quantum_info.two_qubit_cnot_decompose"]),
    "two_qubit_cnot_decompose removed from qiskit.quantum_info in 1.0 and moved to qiskit.synthesis "
    "(1.0 note). Exported by 0.23.1 quantum_info; 1.1.0 qiskit.synthesis exports it.",
    ["releasenotes/notes/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml",
     "src: quantum_info export diff 0.23.1 -> 1.1.0"],
    "Before: from qiskit.quantum_info import two_qubit_cnot_decompose\n"
    "After: from qiskit.synthesis import two_qubit_cnot_decompose")

add(None, "import", mod(["qiskit.quantum_info.synthesis"]),
    "The qiskit.quantum_info.synthesis module removed in 1.0 (deprecated in 0.46). 0.23.1 has 17 "
    "files under it; none at 1.1.0. Moved: OneQubitEulerDecomposer -> qiskit.synthesis.one_qubit, "
    "TwoQubitBasisDecomposer / XXDecomposer / two_qubit_cnot_decompose -> qiskit.synthesis.two_qubits. "
    "cnot_rxx_decompose removed.",
    ["releasenotes/notes/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml",
     "src 0.23.1: qiskit/quantum_info/synthesis/ (17 files); absent at 1.1.0"],
    "Import the moved objects from qiskit.synthesis (see the 1.0 note for the list).")

add("method_removal", "reference",
    mod(["qiskit.quantum_info.decompose_clifford",
         "qiskit.quantum_info.synthesis.cnotdihedral_decompose.decompose_cnotdihedral"]),
    "decompose_clifford and decompose_cnotdihedral removed in 1.0 (deprecated in 0.46). 0.23.1 "
    "defines them in quantum_info/synthesis/clifford_decompose.py:24 and cnotdihedral_decompose.py:23; "
    "gone at 1.1.0.",
    ["releasenotes/notes/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml",
     "releasenotes/notes/1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",
     "src 0.23.1: quantum_info/synthesis/clifford_decompose.py:24, cnotdihedral_decompose.py:23"],
    "decompose_clifford(c) -> qiskit.synthesis.synth_clifford_full(c)\n"
    "decompose_cnotdihedral(e) -> qiskit.synthesis.synth_cnotdihedral_full(e)")

add("class_removal", "reference",
    mod(["qiskit.quantum_info.PauliTable", "qiskit.quantum_info.StabilizerTable",
         "qiskit.quantum_info.operators.PauliTable", "qiskit.quantum_info.operators.StabilizerTable"]),
    "PauliTable and StabilizerTable removed in 0.45 (deprecated in 0.43). 0.23.1 defines them in "
    "quantum_info/operators/symplectic/pauli_table.py:30 and stabilizer_table.py:26; gone at 1.1.0.",
    ["releasenotes/notes/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",
     "src 0.23.1: quantum_info/operators/symplectic/pauli_table.py:30, stabilizer_table.py:26"],
    "Use PauliList in place of PauliTable / StabilizerTable (0.45 note).",
    flag=True,
    req="The 0.45 note names PauliList but gives no constructor mapping; the call shapes differ and "
        "were not compared one by one.")

add("method_removal", "reference",
    mod(["qiskit.quantum_info.random_pauli_table", "qiskit.quantum_info.random_stabilizer_table"]),
    "random_pauli_table and random_stabilizer_table removed in 0.45 (deprecated in 0.43 / 0.39). "
    "0.23.1 defines both in quantum_info/operators/symplectic/random.py (lines 83 and 111); gone at "
    "1.1.0.",
    ["releasenotes/notes/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",
     "releasenotes/notes/0.45/remove_deprecated_code-in-0.22-128475199e6f3cc2.yaml",
     "src 0.23.1: quantum_info/operators/symplectic/random.py:83,111"],
    "Use random_pauli_list (0.45 note).",
    flag=True,
    req="The notes name random_pauli_list but do not compare its signature or return type with the "
        "removed functions (the removed ones returned tables).")

add(None, "import", mod(["qiskit.quantum_info.operators.pauli"]),
    "Importing from qiskit.quantum_info.operators.pauli is no longer allowed (removed in 0.45, after "
    "deprecation in 0.21). 0.23.1 has quantum_info/operators/pauli.py; absent at 1.1.0.",
    ["releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml",
     "src 0.23.1: quantum_info/operators/pauli.py"],
    "Before: from qiskit.quantum_info.operators.pauli import Pauli\n"
    "After: from qiskit.quantum_info import Pauli")

add("optional_param_removal", "call", m(["qiskit.quantum_info.Pauli"], "__init__"),
    "Pauli constructor arguments z, x (arrays) and label removed in 0.45 (deprecated in 0.17). 0.23.1 "
    "Pauli.__init__(data=None, x=None, *, z=None, label=None) (pauli.py:153); 1.1.0 "
    "Pauli.__init__(data=...) (pauli.py:162).",
    ["releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml",
     "src 0.23.1: quantum_info/operators/symplectic/pauli.py:153; 1.1.0: pauli.py:162"],
    "Before: Pauli(z=z, x=x) / Pauli(data, label=...)\n"
    "After: Pauli((z, x[, phase])) (a tuple), or Pauli(\"XYZ\") with the label passed positionally "
    "(0.45 note).")

add("optional_param_removal", "call", m(["qiskit.quantum_info.pauli_basis"]),
    "pauli_basis no longer accepts the pauli_list argument (removed in 0.45, deprecated in 0.39). "
    "0.23.1 signature pauli_basis(num_qubits, weight=False, pauli_list=None) "
    "(quantum_info/operators/symplectic/pauli_utils.py:20); 1.1.0 pauli_basis(num_qubits, weight=False) "
    "(pauli_utils.py:21).",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml",
     "src 0.23.1: pauli_utils.py:20; 1.1.0: pauli_utils.py:21"],
    "No replacement is stated in the notes.",
    flag=True,
    req="No migration in the notes. The client has to pick the wanted Paulis from the PauliList that "
        "pauli_basis returns; the intended use of pauli_list is not documented.")

add("class_removal", "reference", mod(["qiskit.qobj.Qobj"]),
    "The qiskit.qobj.Qobj class removed in 0.45 (deprecated in 0.19 / 0.33). 0.23.1 "
    "qiskit/qobj/__init__.py:81 defines it; absent at 1.1.0.",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml",
     "src 0.23.1: qiskit/qobj/__init__.py:81"],
    "Use qiskit.qobj.QasmQobj or qiskit.qobj.PulseQobj (0.45 note).")

add("optional_param_removal", "call",
    m(["qiskit.providers.models.PulseBackendConfiguration",
       "qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"], "control"),
    "PulseBackendConfiguration.control lost its channel argument (removed in 0.45; deprecated in 0.33). "
    "0.23.1 control(self, qubits=None, channel=None) (providers/models/backendconfiguration.py:834); "
    "1.1.0 control(self, qubits=None) (backendconfiguration.py:832).",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml",
     "src 0.23.1: backendconfiguration.py:834; 1.1.0: backendconfiguration.py:832"],
    "Use the qubits argument (0.45 note).")

add(None, "call", m(["qiskit.transpiler.InstructionDurations"], "get"),
    "InstructionDurations.get no longer accepts Qubit objects (or lists of them) for qubits; only "
    "integer indices. Deprecated in 0.33, removed in 0.45. 0.23.1 get(inst, qubits: Union[int, "
    "List[int], Qubit, List[Qubit]]) (transpiler/instruction_durations.py:161-164).",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml",
     "src 0.23.1: transpiler/instruction_durations.py:161"],
    "Pass integer physical-qubit indices instead of Qubit objects (0.45 note).",
    flag=True,
    req="Only calls that pass Qubit objects break; the 1.1.0 body was not traced for the rejection "
        "path. The schema cannot express 'argument is a Qubit', so this stays a plain call pattern.")

gate_targets = []
for name in PLS_GATES:
    for member in ["label", "duration", "unit", "condition"]:
        gate_targets.append({"fqn": f"qiskit.circuit.library.{name}", "member": member, "uncertain": True})
for cls in ["qiskit.circuit.measure.Measure", "qiskit.circuit.reset.Reset"]:
    for member in ["label", "duration", "unit", "condition"]:
        gate_targets.append({"fqn": cls, "member": member, "uncertain": True})
add(None, "write", gate_targets,
    "Standard singleton instructions are immutable from 0.45 (gates in the 0.45 note; Measure and Reset "
    "in 1.0). Setting label, duration, unit or condition on an instance raises: 1.1.0 singleton.py "
    "overrides __setattr__. 0.23.1 these were plain mutable Instruction/Gate subclasses "
    "(measure.py:21, reset.py:20). Also type(XGate()) is XGate no longer holds; isinstance still does.",
    ["releasenotes/notes/0.45/singletons-83782de8bd062cbc.yaml",
     "releasenotes/notes/1.0/singletonize-instructions-78723f68cd0ac03f.yaml",
     "src 1.1.0: qiskit/circuit/singleton.py:31; 0.23.1: circuit/measure.py:21"],
    "Before: g = XGate(); g.label = \"x\"\nAfter: g = XGate(label=\"x\") (label, duration and unit are "
    "accepted as constructor keywords), or g = XGate().to_mutable() and set the attribute on the copy. "
    "For condition use .c_if(...) on a mutable copy (0.45 note).")

add("method_removal", "reference",
    m(["qiskit.circuit.Instruction", "qiskit.circuit.QuantumRegister",
       "qiskit.circuit.ClassicalRegister"], "qasm"),
    "Instruction.qasm removed in 1.0 (deprecated in 0.45). The qasm() methods of QuantumRegister and "
    "ClassicalRegister removed in 1.0 (rollup-removals note). 0.23.1: circuit/instruction.py:450, "
    "classicalregister.py:66. None present in 1.1.0 circuit/*.py.",
    ["releasenotes/notes/1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml",
     "releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml",
     "src 0.23.1: circuit/instruction.py:450, circuit/classicalregister.py:66"],
    "Registers: no replacement needed (1.0 note). Instruction: place the instruction in a "
    "QuantumCircuit and call qiskit.qasm2.dumps(circuit) (1.0 note: use qasm2.dump with a complete "
    "QuantumCircuit).",
    flag=True,
    req="No replacement for exporting an isolated instruction is documented (0.25 deprecation note). "
        "Wrapping it in a QuantumCircuit is the agent's choice, not an upstream recipe.")

add("method_removal", "reference", qc("qasm"),
    "QuantumCircuit.qasm() removed in 1.0 (deprecated in 0.46). 0.23.1 quantumcircuit.py:1570 defines "
    "it; no def at 1.1.0.",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml",
     "releasenotes/notes/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",
     "src 0.23.1: circuit/quantumcircuit.py:1570"],
    "Before: qc.qasm()\nAfter: from qiskit import qasm2; qasm2.dumps(qc)")

add("method_removal", "reference",
    qc("cnot") + qc("toffoli") + qc("fredkin") + qc("mct") + qc("i"),
    "Duplicate gate methods removed in 1.0 (deprecated in 0.45): cnot, toffoli, fredkin, mct, i. "
    "0.23.1 quantumcircuit.py defines each; none at 1.1.0.",
    ["releasenotes/notes/1.0/remove-extensions-ce520ba419c93c58.yaml",
     "releasenotes/notes/0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml",
     "src 0.23.1: circuit/quantumcircuit.py"],
    "cnot -> cx, toffoli -> ccx, fredkin -> cswap, mct -> mcx, i -> id (0.45 note; the arguments "
    "are the same).")

add("method_removal", "reference", qc("bind_parameters"),
    "QuantumCircuit.bind_parameters removed in 1.0 (deprecated in 0.45). 0.23.1 defines it; absent "
    "at 1.1.0.",
    ["releasenotes/notes/1.0/remove-bind-parameters-13da38072c28a881.yaml",
     "releasenotes/notes/0.45/deprecate-bind-parameters-283c94069e8a9142.yaml",
     "src 0.23.1: circuit/quantumcircuit.py"],
    "Before: qc.bind_parameters(values)\nAfter: qc.assign_parameters(values) (drop-in per 1.0 note)")

add("method_removal", "reference",
    qc("snapshot") + qc("squ") + qc("diagonal") + qc("hamiltonian") + qc("isometry") + qc("iso")
    + qc("uc") + qc("ucrx") + qc("ucry") + qc("ucrz"),
    "Methods attached to QuantumCircuit by the qiskit.extensions package removed in 1.0: snapshot, "
    "squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. 0.23.1 attaches them at import "
    "time (extensions/quantum_initializer/isometry.py:627-628, diagonal.py:157, squ.py:204, uc.py:356, "
    "hamiltonian_gate.py:137; snapshot via extensions/simulator). None exist on QuantumCircuit at 1.1.0.",
    ["releasenotes/notes/1.0/remove-extensions-ce520ba419c93c58.yaml",
     "src 0.23.1: qiskit/extensions/** monkeypatches; absent at 1.1.0"],
    "The operations are still available by appending the instruction: DiagonalGate, HamiltonianGate, "
    "Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate and UnitaryGate are in "
    "qiskit.circuit.library (1.0 note). snapshot has no in-library replacement (Aer save instructions).",
    flag=True,
    req="The notes list the replacement classes but not each method's argument mapping, and give "
        "nothing for snapshot beyond the Aer save instructions. Check each signature before use.")

add("field_removal", "read", qc("header") + qc("extension_lib"),
    "QuantumCircuit.header and QuantumCircuit.extension_lib data attributes removed in 1.0 (deprecated "
    "in 0.45). They held OpenQASM 2 header text; 0.23.1 quantumcircuit.py uses them in the QASM "
    "exporter; absent at 1.1.0.",
    ["releasenotes/notes/1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml",
     "src 0.23.1: circuit/quantumcircuit.py:1653-1654"],
    "No replacement: they were exporter internals (1.0 note). Remove reads.")

add(None, "write", qc("metadata"),
    "QuantumCircuit.metadata can no longer be None (deprecated in 0.43, removed in 1.0). 0.23.1 setter "
    "accepts Optional[dict] (quantumcircuit.py:465); 1.1.0 setter is typed dict (quantumcircuit.py:1349).",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml",
     "releasenotes/notes/0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml",
     "src 0.23.1: circuit/quantumcircuit.py:465; 1.1.0: quantumcircuit.py:1349"],
    "Before: qc.metadata = None\nAfter: qc.metadata = {}")

add("field_removal", "read",
    m(["qiskit.circuit.Register", "qiskit.circuit.QuantumRegister",
       "qiskit.circuit.ClassicalRegister", "qiskit.circuit.AncillaRegister"], "name_format"),
    "Register.name_format removed in 1.0 (deprecated in 0.40). 0.23.1 register.py:48 defines "
    "name_format = _NameFormat(); absent at 1.1.0.",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml",
     "src 0.23.1: circuit/register.py:31-48"],
    "No replacement; register names are no longer restricted (1.0 note).")

add("field_removal", "read",
    m(["qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit"], "register")
    + m(["qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit"], "index"),
    "Bit.register and Bit.index properties removed in 1.0 (deprecated in 0.25). 0.23.1 bit.py:56 and "
    ":72 define them; absent at 1.1.0 (bits are only meaningful inside a circuit).",
    ["releasenotes/notes/1.0/fixes_10744-83e5f33f5db74a22.yaml",
     "src 0.23.1: circuit/bit.py:56, 72"],
    "Use QuantumCircuit.find_bit(bit) to get the registers and index inside a circuit (1.0 note).")

add("alias_removal", "reference",
    mod(["qiskit.circuit.Int1", "qiskit.circuit.Int2", "qiskit.circuit.BooleanFunction",
         "qiskit.circuit.classical_function"]),
    "Int1, Int2, BooleanFunction and classical_function can no longer be imported from qiskit.circuit "
    "(removed in 1.0). 0.23.1 circuit/__init__.py:345 maps them lazily to "
    "qiskit.circuit.classicalfunction.types; no such mapping at 1.1.0.",
    ["releasenotes/notes/1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml",
     "src 0.23.1: qiskit/circuit/__init__.py:345"],
    "Before: from qiskit.circuit import Int1\n"
    "After: from qiskit.circuit.classicalfunction import Int1 (needs the tweedledum package, 1.0 note)")

add(None, "import", mod(["qiskit.circuit.qpy_serialization"]),
    "qiskit.circuit.qpy_serialization module removed in 1.0 (deprecated in 0.40). 0.23.1 "
    "circuit/qpy_serialization.py exists; absent at 1.1.0.",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml",
     "src 0.23.1: qiskit/circuit/qpy_serialization.py"],
    "Before: from qiskit.circuit.qpy_serialization import ...\nAfter: from qiskit.qpy import ... (1.0 note)")

add(None, "import", mod(["qiskit.extensions"]),
    "qiskit.extensions module removed in 1.0 (pending deprecation 0.45, deprecated 0.46). 0.23.1 has 17 "
    "files under it; none at 1.1.0. Moved to qiskit.circuit.library: DiagonalGate, HamiltonianGate, "
    "Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate. Removed: "
    "SingleQubitUnitary, Snapshot, ExtensionError.",
    ["releasenotes/notes/1.0/remove-extensions-ce520ba419c93c58.yaml",
     "releasenotes/notes/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml",
     "src 0.23.1: qiskit/extensions/ (17 files); absent at 1.1.0; circuit.library exports moved classes"],
    "Before: from qiskit.extensions import UnitaryGate\nAfter: from qiskit.circuit.library import UnitaryGate")

add("field_removal", "read", m(["qiskit.circuit.library.IntegerComparator"], "num_ancilla_qubits"),
    "IntegerComparator.num_ancilla_qubits property removed in 1.0 (deprecated in 0.23). 0.23.1 "
    "integer_comparator.py:104 defines it; 1.1.0 IntegerComparator(BlueprintCircuit) does not, and the "
    "name survives only on FunctionalPauliRotations, which IntegerComparator does not inherit.",
    ["releasenotes/notes/1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",
     "src 0.23.1: circuit/library/arithmetic/integer_comparator.py:104; 1.1.0: integer_comparator.py:26"],
    "The note names IntegerComparator.num_ancilla as the replacement. Check that attribute exists "
    "before use; this name was not confirmed in the source.",
    flag=True,
    req="The 1.0 note says num_ancilla; the 1.1.0 property with that exact name was not located in the "
        "source. Confirm the replacement name.")

add("field_removal", "read",
    m(["qiskit.transpiler.Target"], "aquire_alignment"),
    "Target.aquire_alignment (misspelled attribute) removed in 1.0 (deprecated in 0.43). 0.23.1 "
    "transpiler/target.py:193 lists it; 1.1.0 uses acquire_alignment (target.py:236).",
    ["releasenotes/notes/0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml",
     "releasenotes/notes/1.0/deprecate_aquire_alignment-28f64480ed838328.yaml",
     "src 0.23.1: transpiler/target.py:193; 1.1.0: target.py:236"],
    "Before: target.aquire_alignment\nAfter: target.acquire_alignment (1.0 note)")

add("optional_param_removal", "call",
    m(["qiskit.transpiler.Target"], "__init__"),
    "Target constructor argument aquire_alignment removed in 1.0 (deprecated in 0.24). 0.23.1 "
    "target.py:208 takes aquire_alignment=1; 1.1.0 takes acquire_alignment=1 (target.py:252).",
    ["releasenotes/notes/0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml",
     "src 0.23.1: transpiler/target.py:208; 1.1.0: target.py:252"],
    "Before: Target(aquire_alignment=...)\nAfter: Target(acquire_alignment=...)")

add("method_removal", "reference", m(["qiskit.transpiler.CouplingMap"], "subgraph"),
    "CouplingMap.subgraph removed in 0.45 (deprecated in 0.20). 0.23.1 transpiler/coupling.py defines it; "
    "1.1.0 has reduce() and no subgraph.",
    ["releasenotes/notes/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml",
     "src 0.23.1: transpiler/coupling.py (subgraph); 1.1.0: coupling.py (reduce, no subgraph)"],
    "Before: cmap.subgraph(nodes)\nAfter: cmap.reduce(nodes) (0.45 note).")

add(None, "call", m(["qiskit.dagcircuit.DAGCircuit"], "apply_operation_back")
    + m(["qiskit.dagcircuit.DAGCircuit"], "apply_operation_front"),
    "DAGCircuit.apply_operation_back / apply_operation_front no longer accept None for qargs or cargs "
    "(None deprecated in 0.45, removed in 1.0). Both methods exist at 1.1.0 (dagcircuit.py).",
    ["releasenotes/notes/1.0/remove-dag-none-be220777dc246803.yaml",
     "releasenotes/notes/0.45/dag-deprecate-none-args-e6ef868148da275d.yaml"],
    "Before: dag.apply_operation_back(op, None, None)\nAfter: dag.apply_operation_back(op, (), ())")

add("class_removal", "reference",
    mod(["qiskit.transpiler.passes.Unroller", "qiskit.transpiler.passes.basis.Unroller"]),
    "Unroller transpiler pass removed in 1.0 (deprecated in 0.45). 0.23.1 transpiler/passes/basis/"
    "unroller.py:22 defines it and exports it through qiskit.transpiler.passes; absent at 1.1.0. "
    "translation_method='unroller' was also deprecated in 0.45.",
    ["releasenotes/notes/1.0/remove-deprecated-unroller-4693330708c681e0.yaml",
     "releasenotes/notes/0.45/deprecate-unroller-2081d35d6d83e7e9.yaml",
     "src 0.23.1: transpiler/passes/basis/unroller.py:22"],
    "Before: Unroller(basis_gates)\nAfter: PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), "
    "BasisTranslator(std_eqlib, basis_gates)]) with std_eqlib = StandardEquivalenceLibrary (1.0 note).")

add("class_removal", "reference",
    mod(["qiskit.transpiler.passes.NoiseAdaptiveLayout",
         "qiskit.transpiler.passes.layout.NoiseAdaptiveLayout"]),
    "NoiseAdaptiveLayout pass removed in 1.0 (deprecated in 0.46); the 'noise_adaptive' layout_method "
    "plugin removed too. 0.23.1 transpiler/passes/layout/noise_adaptive_layout.py:24.",
    ["releasenotes/notes/1.0/remove-old-noise-passes-7e157023a04f5f16.yaml",
     "src 0.23.1: transpiler/passes/layout/noise_adaptive_layout.py:24"],
    "The note says it is largely superseded by VF2Layout and VF2PostLayout.",
    flag=True,
    req="The note gives no direct mapping; the replacement depends on the noise model the client used.")

add("class_removal", "reference", mod(["qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"]),
    "CrosstalkAdaptiveSchedule pass removed in 1.0 (deprecated in 0.46). 0.23.1 transpiler/passes/"
    "optimization/crosstalk_adaptive_schedule.py:49 defines it; absent at 1.1.0.",
    ["releasenotes/notes/1.0/remove-old-noise-passes-7e157023a04f5f16.yaml",
     "src 0.23.1: transpiler/passes/optimization/crosstalk_adaptive_schedule.py:49"],
    "No replacement in the notes. The pass relied on custom BackendProperties fields that no backend "
    "sets; 0.46.x keeps the old code.",
    flag=True,
    req="No migration path is documented.")

add("class_removal", "reference", mod(["qiskit.transpiler.passes.LinearFunctionsSynthesis"]),
    "LinearFunctionsSynthesis pass removed in 1.0 (deprecated in 0.40). 0.23.1 "
    "transpiler/passes/synthesis/linear_functions_synthesis.py:25 defines it; absent at 1.1.0.",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml",
     "src 0.23.1: transpiler/passes/synthesis/linear_functions_synthesis.py:25"],
    "Use HighLevelSynthesis (1.0 note).")

add("class_removal", "reference",
    mod(["qiskit.transpiler.passes.CXDirection", "qiskit.transpiler.passes.CheckCXDirection",
         "qiskit.transpiler.passes.utils.CXDirection", "qiskit.transpiler.passes.utils.CheckCXDirection"]),
    "CXDirection and CheckCXDirection passes removed in 0.45 (deprecated in 0.37). 0.23.1 "
    "transpiler/passes/utils/cx_direction.py:19 and check_cx_direction.py:19; absent at 1.1.0.",
    ["releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",
     "src 0.23.1: transpiler/passes/utils/cx_direction.py:19, check_cx_direction.py:19"],
    "Use GateDirection and CheckGateDirection (0.45 note).")

add("class_removal", "reference", mod(["qiskit.transpiler.passes.BIPMapping"]),
    "BIPMapping routing pass removed in 0.45 (deprecated in 0.43). It moved to the external "
    "qiskit-bip-mapper plugin; the optional extra 'bip-mapper' removed. 0.23.1 exports it "
    "(transpiler/passes/routing).",
    ["releasenotes/notes/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml",
     "releasenotes/notes/0.24/deprecate-bip-mapping-f0025c4c724e1ec8.yaml",
     "src 0.23.1: qiskit.transpiler.passes exports BIPMapping"],
    "Install the qiskit-bip-mapper package and use it through transpile (0.45 note).")

add("class_removal", "reference",
    mod(["qiskit.transpiler.passes.ACGSynthesisPermutation",
         "qiskit.transpiler.passes.KMSSynthesisPermutation",
         "qiskit.transpiler.passes.BasicSynthesisPermutation"]),
    "The ACG, KMS and Basic permutation synthesis plugin classes are no longer exported from "
    "qiskit.transpiler.passes at 1.1.0 and no longer defined in the library. 0.23.1 defines them in "
    "transpiler/passes/synthesis/high_level_synthesis.py (lines 236, 176, 207).",
    ["releasenotes/notes/0.23/add-permutation-synthesis-plugins-9ab9409bc852f5de.yaml",
     "src 0.23.1: transpiler/passes/synthesis/high_level_synthesis.py:176,207,236"],
    "No removal note was found in the release notes; no migration is documented.",
    flag=True,
    req="Removal confirmed from source only; no release note explains it. Plugin-name strings used "
        "in HLS configurations were not checked.")

add("alias_removal", "reference", mod(["qiskit.transpiler.passes.CollectAndCollapse"]),
    "CollectAndCollapse is no longer re-exported from qiskit.transpiler.passes at 1.1.0 (no note). The "
    "class still exists in its module at 1.1.0. 0.23.1 exports it.",
    ["releasenotes/notes/0.23/add-collect-and-collapse-pass-d4411b682bd03294.yaml",
     "src 1.1.0: transpiler/passes/optimization/collect_and_collapse.py:23 (defined); not in passes exports"],
    "Before: from qiskit.transpiler.passes import CollectAndCollapse\n"
    "After: from qiskit.transpiler.passes.optimization.collect_and_collapse import CollectAndCollapse",
    flag=True,
    req="No release note explains the export removal; the module-path import was confirmed from source.")

add("alias_removal", "reference",
    mod(["qiskit.dagcircuit.BlockCollapser", "qiskit.dagcircuit.BlockCollector"]),
    "BlockCollapser and BlockCollector are no longer re-exported from qiskit.dagcircuit at 1.1.0 (no "
    "note). Both are still defined in dagcircuit/collect_blocks.py at 1.1.0. 0.23.1 exports them.",
    ["releasenotes/notes/0.23/add-collect-and-collapse-pass-d4411b682bd03294.yaml",
     "src 1.1.0: dagcircuit/collect_blocks.py:28, 324"],
    "Before: from qiskit.dagcircuit import BlockCollapser\n"
    "After: from qiskit.dagcircuit.collect_blocks import BlockCollapser",
    flag=True,
    req="No release note explains the export removal; the module-path import was confirmed from source.")

add("class_removal", "reference",
    mod(["qiskit.transpiler.FencedDAGCircuit", "qiskit.transpiler.FencedPropertySet"]),
    "FencedDAGCircuit and FencedPropertySet removed from qiskit.transpiler (fenced wrappers removed from "
    "the pass manager in 1.0; the 0.45 note says FencedObject is removed). 0.23.1 "
    "transpiler/fencedobjs.py:56,63.",
    ["releasenotes/notes/0.45/add-passmanager-module-3ae30cff52cb83f1.yaml",
     "releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml",
     "src 0.23.1: transpiler/fencedobjs.py:56,63"],
    "Pass the object itself; the wrapper protected nothing (0.45 note).")

add("class_removal", "reference", mod(["qiskit.transpiler.FlowController"]),
    "FlowController removed from qiskit.transpiler (passmanager redesign in 0.45 / 1.0). 0.23.1 "
    "transpiler/runningpassmanager.py:255 defines it and exports it.",
    ["releasenotes/notes/0.45/add-passmanager-module-3ae30cff52cb83f1.yaml",
     "releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml",
     "src 0.23.1: transpiler/runningpassmanager.py:255"],
    "Use the qiskit.passmanager controllers, passed to PassManager.append (1.0 note example: "
    "ConditionalController / DoWhileController).",
    flag=True,
    req="The notes do not map FlowController onto one replacement class.")

add(None, "import", mod(["qiskit.transpiler.synthesis"]),
    "qiskit.transpiler.synthesis module removed in 1.0 (deprecated in 0.46). 0.23.1 has 15 files under "
    "it; none at 1.1.0. Moved: transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc; graysynth -> "
    "qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh.",
    ["releasenotes/notes/1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml",
     "src 0.23.1: qiskit/transpiler/synthesis/ (15 files); absent at 1.1.0"],
    "Before: from qiskit.transpiler.synthesis import graysynth\n"
    "After: from qiskit.synthesis import synth_cnot_phase_aam (1.0 note lists each mapping)")

add(None, "import",
    mod(["qiskit.transpiler.passes.scheduling.calibration_creators",
         "qiskit.transpiler.passes.scheduling.rzx_templates"]),
    "The import paths qiskit.transpiler.passes.scheduling.calibration_creators and "
    "...scheduling.rzx_templates removed in 1.0. 0.23.1 has both modules; absent at 1.1.0.",
    ["releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml",
     "src 0.23.1: transpiler/passes/scheduling/calibration_creators.py, scheduling/rzx_templates.py"],
    "Before: from qiskit.transpiler.passes.scheduling.rzx_templates import rzx_templates\n"
    "After: from qiskit.transpiler.passes import rzx_templates, RZXCalibrationBuilder (1.0 note)")

add("optional_param_removal", "call",
    m(["qiskit.transpiler.passes.RZXCalibrationBuilder",
       "qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"], "__init__"),
    "RZXCalibrationBuilder qubit_channel_mapping argument removed in 0.45. 0.23.1 "
    "transpiler/passes/calibration/rzx_builder.py:64 accepts it and only warns that it is ignored; "
    "1.1.0 __init__(instruction_schedule_map, verbose, target) (rzx_builder.py:68-73) has no such "
    "argument.",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml",
     "src 0.23.1: transpiler/passes/calibration/rzx_builder.py:64, 85-87; 1.1.0: rzx_builder.py:68-73"],
    "Remove the qubit_channel_mapping argument; it was ignored in 0.23.1 too.")

add("method_removal", "reference", mod(["qiskit.converters.ast_to_dag"]),
    "qiskit.converters.ast_to_dag removed in 1.0 (deprecated in 0.46). It converted the legacy "
    "OpenQASM 2 parser's AST; that parser is gone. 0.23.1 exports it; absent at 1.1.0.",
    ["releasenotes/notes/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",
     "src 0.23.1: qiskit/converters exports ast_to_dag; absent at 1.1.0"],
    "Before: dag = ast_to_dag(ast)\nAfter: qc = QuantumCircuit.from_qasm_file(path) or from_qasm_str(text); "
    "dag = circuit_to_dag(qc) (1.0 note)")

add(None, "import", mod(["qiskit.qasm"]),
    "The legacy OpenQASM 2 parser in qiskit.qasm removed in 1.0 (deprecated in 0.46). 0.23.1 "
    "qiskit/qasm/__init__.py exports Qasm and QasmError; 1.1.0 keeps only the .inc library files.",
    ["releasenotes/notes/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",
     "src 0.23.1: qiskit/qasm/__init__.py; 1.1.0: qiskit/qasm/libs/ only"],
    "Use qiskit.qasm2.load / qiskit.qasm2.loads (1.0 note).")

add(None, "import", mod(["qiskit.scheduler.utils"]),
    "qiskit.scheduler.utils removed in 1.0 (deprecated in 0.20; the 0.45 note says the functions moved "
    "to qiskit.pulse.macros and qiskit.pulse.utils). 0.23.1 scheduler/utils.py exists; absent at 1.1.0.",
    ["releasenotes/notes/0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml",
     "releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",
     "src 0.23.1: qiskit/scheduler/utils.py"],
    "Before: from qiskit.scheduler.utils import measure_all\n"
    "After: from qiskit.pulse.macros import measure_all; format_meas_map from qiskit.pulse.utils (0.45 note)")

add("method_removal", "reference", mod(["qiskit.scheduler.measure", "qiskit.scheduler.measure_all"]),
    "scheduler measure and measure_all removed from qiskit.scheduler (0.45 note: moved to pulse). 0.23.1 "
    "exports both; 1.1.0 qiskit.scheduler does not.",
    ["releasenotes/notes/0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml",
     "src: scheduler export diff 0.23.1 -> 1.1.0"],
    "Use qiskit.pulse.macros.measure / measure_all (0.45 note).")

add(None, "import", mod(["qiskit.util"]),
    "The qiskit.util import location removed in 0.25 (deprecated since 0.17). 0.23.1 has qiskit/util.py; "
    "absent at 1.1.0.",
    ["releasenotes/notes/0.25/remove-util-3cd9eae2efc95176.yaml",
     "src 0.23.1: qiskit/util.py"],
    "Before: from qiskit.util import ...\nAfter: from qiskit.utils import ... (0.25 note)")

add(None, "import", mod(["qiskit.tools"]),
    "qiskit.tools removed in 1.0 (deprecated in 0.46). Covers qiskit.tools.parallel_map, "
    "qiskit.tools.jupyter, qiskit.tools.monitor, qiskit.tools.events, qiskit.tools.progressbar and "
    "qiskit.tools.visualization. 0.23.1 has 21 files under it; none at 1.1.0.",
    ["releasenotes/notes/1.0/remove-tools-2d13fc5ec1f45336.yaml",
     "releasenotes/notes/1.0/remove-ibmq-4bb57a04991da9af.yaml",
     "src 0.23.1: qiskit/tools/ (21 files); absent at 1.1.0"],
    "parallel_map -> qiskit.utils.parallel_map; visualization -> qiskit.visualization; "
    "jupyter widgets -> qiskit_ibm_provider.jupyter (1.0 notes).")

add(None, "import", mod(["qiskit.test"]),
    "qiskit.test removed from the public API in 1.0 (qiskit.test.mock, deprecated in 0.37, goes too). "
    "0.23.1 has 56 files under qiskit/test; none at 1.1.0.",
    ["releasenotes/notes/1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml",
     "releasenotes/notes/1.0/remove-ibmq-4bb57a04991da9af.yaml",
     "src 0.23.1: qiskit/test/ (56 files); absent at 1.1.0"],
    "No library replacement: the 1.0 note says the client must provide its own test harness.")

add(None, "import", mod(["qiskit.visualization.qcstyle"]),
    "qiskit.visualization.qcstyle removed in 1.0 (deprecated in 0.39). 0.23.1 has the module; absent at 1.1.0.",
    ["releasenotes/notes/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml",
     "src 0.23.1: qiskit/visualization/qcstyle.py"],
    "Before: from qiskit.visualization.qcstyle import ...\nAfter: from qiskit.visualization.circuit.qcstyle import ... (1.0 note)")

add("class_removal", "reference",
    mod(["qiskit.visualization.PulseStyle", "qiskit.visualization.SchedStyle"]),
    "PulseStyle and SchedStyle removed from qiskit.visualization in 1.0 (deprecated in 0.40). 0.23.1 "
    "exports them from qiskit.visualization.pulse; 1.1.0 does not.",
    ["releasenotes/notes/1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml",
     "src: visualization export diff 0.23.1 -> 1.1.0"],
    "Use qiskit.visualization.pulse_drawer (1.0 note).")

add(None, "import", mod(["qiskit.visualization.pulse"]),
    "qiskit.visualization.pulse module removed in 1.0 (deprecated in 0.40; its matplotlib drawers and "
    "interpolation helpers went with it). 0.23.1 has 4 files under it; absent at 1.1.0 (pulse_v2 is a "
    "different package).",
    ["releasenotes/notes/1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml",
     "src 0.23.1: qiskit/visualization/pulse/ (4 files); absent at 1.1.0"],
    "Use qiskit.visualization.pulse_drawer (1.0 note).")

add("method_removal", "reference",
    mod(["qiskit.visualization.cubic_spline", "qiskit.visualization.linear",
         "qiskit.visualization.step_wise"]),
    "cubic_spline, linear and step_wise removed from qiskit.visualization in 1.0 (they came with the "
    "removed pulse drawer). 0.23.1 exports them; 1.1.0 does not.",
    ["releasenotes/notes/1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml",
     "src: visualization export diff 0.23.1 -> 1.1.0"],
    "No replacement given.",
    flag=True,
    req="The 1.0 note lists the interpolation helpers only as part of the removed module, with no "
        "replacement.")

add("optional_param_removal", "call",
    m(["qiskit.visualization.plot_state_hinton", "qiskit.visualization.plot_bloch_multivector",
       "qiskit.visualization.plot_state_city", "qiskit.visualization.plot_state_paulivec",
       "qiskit.visualization.plot_state_qsphere"]),
    "The rho argument of the state plotting functions removed in 0.45 (replaced by state). 0.23.1 "
    "state_visualization.py:40 (hinton, keyword-only rho), :255 (bloch), :343 (city), :600 (paulivec), "
    ":772 (qsphere); 1.1.0 signatures drop rho.",
    ["releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",
     "src 0.23.1: visualization/state_visualization.py:40,255,343,600,772"],
    "Pass the state as the state argument instead of rho (0.45 note).")

add(None, "call", mod(["qiskit.visualization.plot_histogram"]),
    "plot_histogram no longer accepts QuasiDistribution, ProbDistribution or a distribution dict as data "
    "(deprecated in 0.39, removed in 1.0 per the note). 0.23.1 counts_visualization.py:129-138 handles "
    "these inputs with a deprecation warning. 1.1.0 still contains the detection helper "
    "(counts_visualization.py:48-56, 140-146), so the failure mode at 1.1.0 was not traced.",
    ["releasenotes/notes/1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml",
     "src 0.23.1: visualization/counts_visualization.py:129-138; 1.1.0: :48-56, :140-146"],
    "Use qiskit.visualization.plot_distribution for these inputs (1.0 note).",
    flag=True,
    req="The 1.0 note says the support was removed, but 1.1.0 still detects these inputs "
        "(counts_visualization.py:140-146). The actual 1.1.0 behaviour (error, or still plotting) "
        "was not traced, so confirm before relying on the note.")

add("method_removal", "reference", m(["qiskit.primitives.PrimitiveJob"], "submit"),
    "PrimitiveJob.submit removed in 1.0 (deprecated in 0.46; the 1.0 note says it was not intended to be "
    "public). 0.23.1 defines submit (primitives/primitive_job.py:39); absent at 1.1.0.",
    ["releasenotes/notes/1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml",
     "releasenotes/notes/0.24/primitive-job-submit-a7633872e2ae3c7b.yaml",
     "src 0.23.1: primitives/primitive_job.py:39"],
    "No replacement in the notes. Jobs run without an explicit submit.",
    flag=True,
    req="No migration is documented. The note's reason is that the call was an artifact of the old "
        "inheritance; whether any client needs a substitute is unknown.")

add(None, "call",
    m(["qiskit.primitives.Estimator"], "run") + m(["qiskit.primitives.BaseEstimator"], "run"),
    "Estimator.run no longer accepts a PauliList as the observable (1.0). Wrap it in SparsePauliOp first.",
    ["releasenotes/notes/1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml"],
    "Before: estimator.run(circuits, pauli_list)\nAfter: estimator.run(circuits, SparsePauliOp(pauli_list)) "
    "(1.0 note)")

add("class_removal", "reference", mod(["qiskit.utils.QuantumInstance",
                                        "qiskit.utils.quantum_instance.QuantumInstance"]),
    "QuantumInstance removed in 1.0 (deprecated in 0.44). 0.23.1 utils/quantum_instance.py:126 defines it "
    "and qiskit.utils exports it; absent at 1.1.0.",
    ["releasenotes/notes/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml",
     "releasenotes/notes/0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml",
     "src 0.23.1: utils/quantum_instance.py:126"],
    "Use primitives (Sampler / Estimator) instead, per the QuantumInstance migration guide the 1.0 note "
    "links; the notes give no code mapping.",
    flag=True,
    req="The migration guide is external (qisk.it/qi_migration) and not in the clone; the change is "
        "algorithm-level, so no in-repo Before -> After was found.")

add(None, "import",
    mod(["qiskit.utils.quantum_instance", "qiskit.utils.backend_utils", "qiskit.utils.mitigation",
         "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits",
         "qiskit.utils.algorithm_globals", "qiskit.utils.validation", "qiskit.utils.arithmetic",
         "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map",
         "qiskit.utils.name_unnamed_args"]),
    "Legacy modules under qiskit.utils removed in 1.0 (opflow/algorithms utilities; deprecated 0.44 and "
    "0.45 / 0.46). 0.23.1 has each file; absent at 1.1.0.",
    ["releasenotes/notes/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml",
     "releasenotes/notes/1.0/remove-algorithm-utils-707648b69af439dc.yaml",
     "src 0.23.1: utils/*.py; absent at 1.1.0"],
    "algorithm_globals and validation: qiskit_algorithms.utils (1.0 note). The rest have no in-library "
    "replacement (used only by removed algorithms / opflow).",
    flag=True,
    req="The algorithm utilities moved to qiskit_algorithms.utils; the remaining modules have no documented "
        "replacement.")

add("method_removal", "reference",
    mod(["qiskit.utils.get_entangler_map", "qiskit.utils.name_args", "qiskit.utils.summarize_circuits",
         "qiskit.utils.validate_entangler_map", "qiskit.utils.has_aer", "qiskit.utils.has_ibmq"]),
    "Helpers exported from qiskit.utils removed by 1.1.0 (removed along with the deprecated algorithms / "
    "opflow / backend utility modules). 0.23.1 exports them; 1.1.0 does not.",
    ["releasenotes/notes/1.0/remove-algorithm-utils-707648b69af439dc.yaml",
     "src: utils export diff 0.23.1 -> 1.1.0"],
    "No replacement given.",
    flag=True,
    req="No migration path is documented for these helpers.")

add(None, "import", mod(["qiskit.algorithms"]),
    "qiskit.algorithms module removed in 1.0 (deprecated in 0.44, moved to the qiskit-algorithms package). "
    "0.23.1 has 171 files under it; none at 1.1.0.",
    ["releasenotes/notes/1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml",
     "releasenotes/notes/0.25/deprecate-algorithms-7149dee2da586549.yaml",
     "src 0.23.1: qiskit/algorithms/ (171 files); absent at 1.1.0"],
    "Use the qiskit_algorithms package (qiskit-algorithms on PyPI), changing imports from "
    "qiskit.algorithms to qiskit_algorithms (0.25 note).")

add(None, "import", mod(["qiskit.opflow"]),
    "qiskit.opflow module removed in 1.0 (deprecated in 0.44). 0.23.1 has 72 files under it; none at 1.1.0.",
    ["releasenotes/notes/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml",
     "releasenotes/notes/0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml",
     "src 0.23.1: qiskit/opflow/ (72 files); absent at 1.1.0"],
    "The Opflow migration guide linked in the 1.0 note (qisk.it/opflow_migration) is external and not in "
    "the clone.",
    flag=True,
    req="The opflow migration is algorithm-level and the guide is external; no in-repo mapping was found.")

add("class_removal", "reference",
    mod(["qiskit.providers.fake_provider.FakeProvider", "qiskit.providers.fake_provider.FakeProviderFactory"]),
    "FakeProvider and FakeProviderFactory removed from qiskit.providers.fake_provider in 1.0 (deprecated "
    "in 0.46). The fake backends that were only reachable through FakeProvider (e.g. the 0.23.1 named "
    "backends) go with it. 0.23.1 exports FakeProvider from fake_provider/__init__.",
    ["releasenotes/notes/1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml",
     "src 0.23.1: fake_provider/fake_provider.py:142; 1.1.0: no FakeProvider"],
    "Before: from qiskit.providers.fake_provider import FakeProvider\n"
    "After: from qiskit_ibm_runtime.fake_provider import FakeProvider (the module moved to "
    "qiskit-ibm-runtime, 1.0 note)")

add("class_removal", "reference",
    mod(["qiskit.providers.fake_provider.FakeJob", "qiskit.providers.fake_provider.FakeQobj",
         "qiskit.providers.fake_provider.FakeQasmSimulator", "qiskit.providers.fake_provider.FakeMumbaiFractionalCX",
         "qiskit.providers.fake_provider.FakeProviderForBackendV2"]),
    "FakeJob, FakeQobj, FakeQasmSimulator, FakeProviderForBackendV2 (1.0 note) and FakeMumbaiFractionalCX "
    "(in the exports diff only) removed from qiskit.providers.fake_provider. 0.23.1 defines or exports "
    "them; 1.1.0 does not.",
    ["releasenotes/notes/1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml",
     "src: fake_provider export diff 0.23.1 -> 1.1.0"],
    "No replacement is given for these names beyond the qiskit-ibm-runtime fake provider.",
    flag=True,
    req="The 1.0 note moved the fake provider to qiskit-ibm-runtime; it does not say what replaces the "
        "individual job / qobj / qasm-simulator classes, or FakeMumbaiFractionalCX.")

add("class_removal", "reference",
    mod(["qiskit.providers.fake_provider.FakeBackendV2", "qiskit.providers.fake_provider.FakeBackend5QV2"]),
    "FakeBackendV2 and FakeBackend5QV2 removed in 1.0 (deprecated in 0.46). 0.23.1 exports both from "
    "fake_provider; absent at 1.1.0.",
    ["releasenotes/notes/1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml",
     "src 0.23.1: fake_provider/fake_backend_v2.py:38, __init__ exports"],
    "Before: from qiskit.providers.fake_provider import FakeBackend5QV2; backend = FakeBackend5QV2()\n"
    "After: from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5)\n"
    "(the 1.0 note warns that results differ from the fake backend's)")

add("class_removal", "reference", mod(["qiskit.providers.fake_provider.ConfigurableFakeBackend"]),
    "ConfigurableFakeBackend removed in 1.0 (deprecated in 0.46). 0.23.1 "
    "providers/fake_provider/utils/configurable_backend.py:34 defines it and fake_provider exports it.",
    ["releasenotes/notes/1.0/remove-configfake-c009f3d28b4fa12b.yaml",
     "src 0.23.1: fake_provider/utils/configurable_backend.py:34"],
    "The note says a suitable FakeBackend can be used.",
    flag=True,
    req="'A suitable FakeBackend' does not name a class; the replacement depends on the client's use.")


add("default_value_change", "call",
    m(["qiskit.providers.convert_to_target", "qiskit.providers.backend_compat.convert_to_target"]),
    "convert_to_target now defaults add_delay to True (was False) in 1.0. 0.23.1 "
    "providers/backend_compat.py:33-39 has add_delay: bool = False; 1.1.0 backend_compat.py:32-38 has "
    "add_delay: bool = True. Calls that rely on the default are affected.",
    ["releasenotes/notes/1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml",
     "src 0.23.1: providers/backend_compat.py:33-39; 1.1.0: backend_compat.py:32-38"],
    "Pass add_delay=False explicitly to keep the 0.23.1 behaviour.",
    argf={"omits": [{"name": "add_delay", "position": 4}]})

add("optional_param_addition", "call",
    m(["qiskit.providers.convert_to_target", "qiskit.providers.backend_compat.convert_to_target"]),
    "convert_to_target gained a filter_faulty argument in 1.0 (default True): faulty qubits and gates are "
    "removed by default. 1.1.0 backend_compat.py:37-38. 0.23.1 had no such argument.",
    ["releasenotes/notes/1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml",
     "src 1.1.0: providers/backend_compat.py:37-38"],
    "Pass filter_faulty=False to keep the previous behaviour.")

add("default_value_change", "call",
    qc("draw") + m(["qiskit.visualization.circuit_drawer"], None),
    "The default Matplotlib circuit style changed to iqp in 1.0 (0.23.1's default was the 'default' style "
    "from qcstyle.py:275-281). 1.1.0 documents \"iqp\" as default (circuit_visualization.py:101, 113). "
    "Calls that leave style at its default are affected when output is mpl.",
    ["releasenotes/notes/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml",
     "releasenotes/notes/0.45/change-mpl-default-55c19d84713f276c.yaml",
     "src 0.23.1: visualization/circuit/qcstyle.py:275; 1.1.0: circuit_visualization.py:101,113"],
    "Before: qc.draw(\"mpl\")\nAfter: qc.draw(\"mpl\", style=\"clifford\") keeps the old look "
    "(the 0.45 note says the old default is the clifford style).",
    argf={"omits": [{"name": "style", "position": 3}]})

add(None, "call", m(["qiskit.circuit.library.QuantumVolume"], "__init__"),
    "QuantumVolume circuits change for a fixed seed in 1.1 (random-number usage changed; internal unitary "
    "gates no longer carry a label). Only fixed-seed reproduction is affected.",
    ["releasenotes/notes/1.1/qv-perf-be76290f472e4777.yaml"],
    "Regenerate fixed-seed expectations from the new release, or compare results by distribution.",
    flag=True,
    req="Behaviour change taken from the 1.1 note; the constructor and random-number changes were not "
        "traced in source.")

add("var_keyword_removal", "call", m(["qiskit.transpiler.PassManager"], "append"),
    "PassManager.append no longer accepts **flow_controller_conditions (e.g. condition=, do_while=) "
    "(removed in 1.0, after deprecation in 0.45). 0.23.1 transpiler/passmanager.py:49-54 "
    "append(passes, max_iteration=None, **flow_controller_conditions); 1.1.0 passmanager.py:142 "
    "append(passes).",
    ["releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml",
     "releasenotes/notes/0.45/add-passmanager-module-3ae30cff52cb83f1.yaml",
     "src 0.23.1: transpiler/passmanager.py:49-54; 1.1.0: passmanager.py:142"],
    "Before: pm.append(my_pass, condition=cond, do_while=loop)\n"
    "After: pm.append(ConditionalController(DoWhileController(my_pass, do_while=loop), condition=cond)) "
    "(1.0 note)")

add("optional_param_removal", "call", m(["qiskit.transpiler.PassManager"], "append"),
    "PassManager.append no longer accepts max_iteration (0.23.1 signature included it; 1.1.0 "
    "append(passes) only). No replacement is documented.",
    ["src 0.23.1: transpiler/passmanager.py:49-54; 1.1.0: passmanager.py:142"],
    "No replacement in the notes; the do_while controller takes its own iteration settings.",
    flag=True,
    req="No migration path for max_iteration is documented.")


add(None, "call", mod(["qiskit.transpile", "qiskit.compiler.transpile"]),
    "transpile no longer broadcasts a list of values across a list of circuits for arguments other than "
    "the circuits (broadcasting removed in 0.25, after deprecation in 0.23). 0.23.1 "
    "compiler/transpiler.py:292 and the broadcast branch near :705; 1.1.0 keeps the list-of-circuits form "
    "(transpiler.py:298) and no matching branch at that place.",
    ["releasenotes/notes/0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml",
     "src 0.23.1: compiler/transpiler.py:292, 705; 1.1.0: transpiler.py:298"],
    "Before: transpile([qc]*n, coupling_map=[cm1, cm2, ...])\n"
    "After: [transpile(qc, coupling_map=cm) for cm in cmaps] (0.25 note)",
    flag=True,
    req="The 1.1.0 code path that rejected broadcast values was not traced; the removal is from the 0.25 note.")

add("method_removal", "reference",
    m(["qiskit.qobj.converters.InstructionToQobjConverter"], "convert_acquire")
    + m(["qiskit.qobj.converters.InstructionToQobjConverter"], "convert_bundled_acquires")
    + m(["qiskit.qobj.converters.InstructionToQobjConverter"], "convert_set_frequency")
    + m(["qiskit.qobj.converters.InstructionToQobjConverter"], "convert_shift_frequency")
    + m(["qiskit.qobj.converters.InstructionToQobjConverter"], "convert_set_phase")
    + m(["qiskit.qobj.converters.InstructionToQobjConverter"], "convert_shift_phase")
    + m(["qiskit.qobj.converters.InstructionToQobjConverter"], "convert_delay")
    + m(["qiskit.qobj.converters.InstructionToQobjConverter"], "convert_play")
    + m(["qiskit.qobj.converters.InstructionToQobjConverter"], "convert_snapshot")
    + m(["qiskit.qobj.converters.QobjToInstructionConverter"], "convert_acquire")
    + m(["qiskit.qobj.converters.QobjToInstructionConverter"], "convert_set_phase")
    + m(["qiskit.qobj.converters.QobjToInstructionConverter"], "convert_shift_phase")
    + m(["qiskit.qobj.converters.QobjToInstructionConverter"], "convert_set_frequency")
    + m(["qiskit.qobj.converters.QobjToInstructionConverter"], "convert_shift_frequency")
    + m(["qiskit.qobj.converters.QobjToInstructionConverter"], "convert_delay")
    + m(["qiskit.qobj.converters.QobjToInstructionConverter"], "bind_pulse")
    + m(["qiskit.qobj.converters.QobjToInstructionConverter"], "convert_parametric")
    + m(["qiskit.qobj.converters.QobjToInstructionConverter"], "convert_snapshot"),
    "The per-instruction convert_* methods of InstructionToQobjConverter and QobjToInstructionConverter "
    "removed in 1.0 (deprecated earlier). They were replaced by protected methods that the class call "
    "uses. 0.23.1 qobj/converters/pulse_instruction.py defines them (e.g. convert_play at :554); 1.1.0 has "
    "no public def of these names.",
    ["releasenotes/notes/1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml",
     "src 0.23.1: qobj/converters/pulse_instruction.py:96, 512, 554, 564; 1.1.0: :83, 497"],
    "Call the converter instance itself, which dispatches to the protected methods (1.0 note).")

add("method_removal", "reference",
    m(["qiskit.pulse.x", "qiskit.pulse.cx", "qiskit.pulse.u1", "qiskit.pulse.u2", "qiskit.pulse.u3",
       "qiskit.pulse.call_gate", "qiskit.pulse.transpiler_settings", "qiskit.pulse.circuit_scheduler_settings",
       "qiskit.pulse.active_transpiler_settings", "qiskit.pulse.active_circuit_scheduler_settings"]),
    "Pulse builder functions that injected circuits and gates into a pulse context removed in 1.0 "
    "(deprecated in 0.46). 0.23.1 exports them from qiskit.pulse (exports diff); 1.1.0 does not.",
    ["releasenotes/notes/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml",
     "src: pulse export diff 0.23.1 -> 1.1.0"],
    "Build a schedule from a transpiled circuit and insert it with pulse.call: "
    "sched = schedule(transpile(qc, backend), backend); with pulse.build(backend) as s: pulse.call(sched) "
    "(1.0 note example). No per-function mapping is given.",
    flag=True,
    req="The note gives one pattern for circuit-to-pulse embedding, not a mapping for each removed function.")

add("optional_param_removal", "call", m(["qiskit.pulse.build"]) + m(["qiskit.pulse.builder.build"]),
    "pulse.build no longer accepts default_transpiler_settings or default_circuit_scheduler_settings "
    "(1.0). 0.23.1 pulse/builder.py:559 has default_transpiler_settings; none in 1.1.0 pulse.",
    ["releasenotes/notes/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml",
     "src 0.23.1: pulse/builder.py:559"],
    "No replacement given; these settings only applied to circuits inside the builder.",
    flag=True,
    req="No migration in the notes.")

add("class_removal", "reference", mod(["qiskit.pulse.library.ParametricPulse", "qiskit.pulse.ParametricPulse"]),
    "ParametricPulse and subclasses removed in 1.0 (deprecated in 0.39). 0.23.1 "
    "pulse/library/parametric_pulses.py:54 defines it; qiskit.pulse exports it; absent at 1.1.0.",
    ["releasenotes/notes/1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",
     "src 0.23.1: pulse/library/parametric_pulses.py:54"],
    "Use SymbolicPulse (1.0 note).")

add(None, "import", mod(["qiskit.pulse.library.discrete"]),
    "The discrete pulse library (qiskit.pulse.library.discrete) removed in 1.0 (deprecated in 0.46). 0.23.1 "
    "has the module; absent at 1.1.0.",
    ["releasenotes/notes/1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml",
     "src 0.23.1: qiskit/pulse/library/discrete.py"],
    "Each removed pulse has a SymbolicPulse counterpart (1.0 note); the note points to the 0.46 release notes "
    "for the mapping.",
    flag=True,
    req="The 0.46 release notes (not in this clone) define the mapping; not read here.")

add("method_removal", "reference",
    m(["qiskit.pulse.library.constant", "qiskit.pulse.library.drag", "qiskit.pulse.library.gaussian",
       "qiskit.pulse.library.gaussian_deriv", "qiskit.pulse.library.gaussian_square",
       "qiskit.pulse.library.sawtooth", "qiskit.pulse.library.square", "qiskit.pulse.library.triangle",
       "qiskit.pulse.library.zero", "qiskit.pulse.library.cos", "qiskit.pulse.library.sin",
       "qiskit.pulse.library.sech", "qiskit.pulse.library.sech_deriv"]),
    "Discrete pulse functions removed from qiskit.pulse.library in 1.0 (deprecated in 0.46). 0.23.1 exports "
    "them; 1.1.0 exports the SymbolicPulse classes instead (e.g. Gaussian, Drag, Constant).",
    ["releasenotes/notes/1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml",
     "src: pulse.library export diff 0.23.1 -> 1.1.0"],
    "Use the SymbolicPulse counterpart (1.0 note). The note does not map each function.",
    flag=True,
    req="No per-function mapping is documented; the discrete functions and the SymbolicPulse classes are not "
        "drop-in equivalents by name.")

add("class_removal", "reference", mod(["qiskit.pulse.Call", "qiskit.pulse.instructions.Call"]),
    "The Call pulse instruction removed in 1.0 (deprecated in 0.25). 0.23.1 pulse/instructions/call.py:23 "
    "defines it; absent at 1.1.0.",
    ["releasenotes/notes/1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml",
     "releasenotes/notes/0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml",
     "src 0.23.1: pulse/instructions/call.py:23"],
    "Use the pulse builder function pulse.call inside a build context (0.25 note). The 1.0 note says no "
    "pulse-instruction replacement exists.")


add(None, "call", m(["qiskit.synthesis.SuzukiTrotter"], "__init__"),
    "SuzukiTrotter raises ValueError for odd orders (deprecation warning in 0.23.1, error in 1.1.0; the "
    "0.45 note says the same). 0.23.1 synthesis/evolution/suzuki_trotter.py:78 warns; 1.1.0 "
    "suzuki_trotter.py:79-83 raises. Only odd order values break; the filter cannot test the value.",
    ["releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",
     "releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",
     "src 0.23.1: synthesis/evolution/suzuki_trotter.py:78; 1.1.0: suzuki_trotter.py:79-83"],
    "Use an even order (Suzuki product formulae are only defined for even orders, per the 1.1.0 message).")

# ------------------------------------------------------------- environment
ENV = [
    ("Python 3.7 support dropped in 0.25 (deprecation warnings started in 0.23). "
     "Clients on Python 3.7 cannot install 0.25 or later.",
     ["releasenotes/notes/0.25/drop-python3.7-8689e1fa349a49df.yaml"],
     "Run on Python 3.8 or later (1.1.0 needs at least 3.8; the 1.1 note deprecates 3.8 for 1.3.0)."),
    ("symengine is a hard requirement on all platforms from 1.0 (min symengine 0.11). i686 Linux, "
     "32-bit Windows and s390x need to build symengine from source; 32-bit platforms are Tier 3 "
     "for Python < 3.10.",
     ["releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml",
      "releasenotes/notes/1.0/symengine_1-c907ed541eeb9a02.yaml"],
     "Install symengine >= 0.11 on platforms without wheels, or build it from source."),
    ("graphviz is required by plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout "
     "from 0.45.",
     ["releasenotes/notes/0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"],
     "Install graphviz (system package) for these visualization functions."),
    ("psutil dependency removed in 1.0; parallel_map / transpile choose their process count differently. "
     "Configure num_processes or QISKIT_NUM_PROCS if the old count matters.",
     ["releasenotes/notes/1.0/psutil-dependancy-removed-bf5366f516d92378.yaml"],
     "Use num_processes / QISKIT_NUM_PROCS if the process count matters."),
    ("rustworkx minimum raised: 0.13.0 from 0.25, 0.14.0 from 1.0.",
     ["releasenotes/notes/0.25/token-swapper-rustworkx-9e02c0ab67a59fe8.yaml",
      "releasenotes/notes/1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"],
     "Install rustworkx >= 0.14 when pinning dependencies."),
    ("Source builds need a newer Rust toolchain: 1.61 (0.24), 1.64 (0.45), 1.70 (1.0).",
     ["releasenotes/notes/0.24/bump-msrv-f6f2bd42b9636b5e.yaml",
      "releasenotes/notes/0.45/rust-1.64-add4a4a8e5ce9786.yaml",
      "releasenotes/notes/1.0/bump-msrv-f1449061b057cac5.yaml"],
     "Install Rust >= 1.70 to build from source."),
    ("macOS wheels need macOS 10.12 or later from 1.0 (earlier wheels for x86_64 covered 10.9).",
     ["releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml"],
     "Use macOS 10.12+ for the precompiled wheels."),
    ("Distribution rename: the Qiskit Terra distribution is now called qiskit (0.45 note). Metadata such as "
     "importlib.metadata.version('qiskit-terra') and qiskit.__qiskit_version__ no longer report qiskit-terra.",
     ["releasenotes/notes/0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml",
      "releasenotes/notes/0.25/qiskit_version-956916f7b8d7bbb9.yaml"],
     "Read the version from qiskit.__version__ and depend on the qiskit distribution."),
]
for desc, refs, adapt in ENV:
    entries.append({
        "_drop": None,
        "Reference": refs,
        "BC_description": desc,
        "bc_type": None,
        "Changed_object": {"type": "environment"},
        "Adaptation_method": adapt,
        "RequireInfoFlag": False,
        "RequireInfo": "",
    })


def clean(e):
    return {k: v for k, v in e.items() if not k.startswith("_")}


def finalize(items):
    out = []
    for i, e in enumerate(items):
        d = {"Id": i}
        d.update(clean(e))
        # schema order: Id, BC_description, Reference, bc_type, Changed_object, ...
        ordered = {"Id": i, "Reference": d["Reference"], "BC_description": d["BC_description"],
                   "bc_type": d["bc_type"], "Changed_object": d["Changed_object"],
                   "Adaptation_method": d["Adaptation_method"],
                   "RequireInfo": d["RequireInfo"], "RequireInfoFlag": d["RequireInfoFlag"]}
        out.append(ordered)
    return out


candidate = finalize(entries)
final = finalize([e for e in entries if e["_drop"] is None])

os.makedirs(WORK, exist_ok=True)
with open(os.path.join(WORK, "bc_candidate_list.json"), "w") as f:
    json.dump({"breaking_changes": candidate}, f, indent=2)
    f.write("\n")
with open(os.path.join(WORK, "bc_final_list.json"), "w") as f:
    json.dump({"breaking_changes": final}, f, indent=2)
    f.write("\n")

print("candidate", len(candidate), "final", len(final))
