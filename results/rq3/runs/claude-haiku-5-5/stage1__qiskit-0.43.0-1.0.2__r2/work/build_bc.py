"""Write bc_final_list.json for qiskit 0.43.0 (terra 0.24.0) -> 1.0.2.

Every entry was checked against the library clone at both tags (see the
Reference and BC_description fields). Scratch script; output goes to work_dir.
Run with the tools interpreter in isolated mode: python -I build_bc.py
"""
import json
import os
import subprocess
import sys

WORK = os.path.dirname(os.path.abspath(__file__))
REPO = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-0.43.0-1.0.2__r2/library"
OLD, NEW = "0.24.0", "1.0.2"
NOTES = "releasenotes/notes/"


def git(tag, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{tag}:{path}"],
                          capture_output=True, text=True).stdout


def exported(tag, init_path, name):
    """True when the package __init__ at tag mentions name."""
    return name in git(tag, init_path)


def T(fqn, member=None, uncertain=None):
    """A target. Member targets carry `uncertain`; module/class targets do not."""
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = bool(uncertain)
    return t


def bc(bc_type, usage, targets, desc, adapt, refs, req=None, filters=None):
    co = {"type": usage}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    return {
        "bc_type": bc_type,
        "Reference": refs,
        "BC_description": desc,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": bool(req),
        "RequireInfo": req or "",
    }


SINGLETON_GATES = [
    "DCXGate", "ECRGate", "HGate", "IGate", "iSwapGate", "SGate", "SdgGate", "SwapGate",
    "SXGate", "SXdgGate", "TGate", "TdgGate", "XGate", "RCCXGate", "RC3XGate", "YGate",
    "ZGate", "CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate",
    "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate",
]
FAKE_NAMES_REMOVED = [
    "FakeAlmaden", "FakeAlmadenV2", "FakeArmonk", "FakeArmonkV2", "FakeAthens", "FakeAthensV2",
    "FakeAuckland", "FakeBackend5QV2", "FakeBackendV2", "FakeBelem", "FakeBelemV2", "FakeBoeblingen",
    "FakeBoeblingenV2", "FakeBogota", "FakeBogotaV2", "FakeBrooklyn", "FakeBrooklynV2", "FakeBurlington",
    "FakeBurlingtonV2", "FakeCairo", "FakeCairoV2", "FakeCambridge", "FakeCambridgeV2", "FakeCasablanca",
    "FakeCasablancaV2", "FakeEssex", "FakeEssexV2", "FakeGeneva", "FakeGuadalupe", "FakeGuadalupeV2",
    "FakeHanoi", "FakeHanoiV2", "FakeJakarta", "FakeJakartaV2", "FakeJob", "FakeJohannesburg",
    "FakeJohannesburgV2", "FakeKolkata", "FakeKolkataV2", "FakeLagos", "FakeLagosV2", "FakeLima",
    "FakeLimaV2", "FakeLondon", "FakeLondonV2", "FakeManhattan", "FakeManhattanV2", "FakeManila",
    "FakeManilaV2", "FakeMelbourne", "FakeMelbourneV2", "FakeMontreal", "FakeMontrealV2", "FakeMumbai",
    "FakeMumbaiFractionalCX", "FakeMumbaiV2", "FakeNairobi", "FakeNairobiV2", "FakeOslo", "FakeOurense",
    "FakeOurenseV2", "FakeParis", "FakeParisV2", "FakePerth", "FakePoughkeepsie", "FakePoughkeepsieV2",
    "FakePrague", "FakeProvider", "FakeProviderFactory", "FakeProviderForBackendV2", "FakeQasmSimulator",
    "FakeQobj", "FakeQuito", "FakeQuitoV2", "FakeRochester", "FakeRochesterV2", "FakeRome", "FakeRomeV2",
    "FakeRueschlikon", "FakeRueschlikonV2", "FakeSantiago", "FakeSantiagoV2", "FakeSherbrooke",
    "FakeSingapore", "FakeSingaporeV2", "FakeSydney", "FakeSydneyV2", "FakeTenerife", "FakeTenerifeV2",
    "FakeTokyo", "FakeTokyoV2", "FakeToronto", "FakeTorontoV2", "FakeValencia", "FakeValenciaV2",
    "FakeVigo", "FakeVigoV2", "FakeWashington", "FakeWashingtonV2", "FakeYorktown", "FakeYorktownV2",
]
DISCRETE_NAMES = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian",
                  "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]
CONVERTER_OUT = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency",
                 "convert_shift_frequency", "convert_set_phase", "convert_shift_phase",
                 "convert_delay", "convert_play", "convert_snapshot"]
CONVERTER_IN = ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
                "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric",
                "convert_snapshot"]

bcs = []

# ---- circuit, bits and OpenQASM -------------------------------------------------
bcs.append(bc("field_removal", "reference", [
    T("qiskit.circuit.Bit", "register", False), T("qiskit.circuit.Bit", "index", False),
    T("qiskit.circuit.Qubit", "register", False), T("qiskit.circuit.Qubit", "index", False),
    T("qiskit.circuit.Clbit", "register", False), T("qiskit.circuit.Clbit", "index", False),
],
    "Bit.register and Bit.index properties were removed in 1.0 (deprecated in 0.25). Verified: defined "
    "at 0.24.0 qiskit/circuit/bit.py:62,87; absent at 1.0.2. Qubit and Clbit inherit them.",
    "Before: q.index / q.register. After: qc.find_bit(q) returns BitLocations(index, registers) "
    "(qiskit/circuit/quantumcircuit.py:73 at 1.0.2); the shape differs (registers is a list of pairs, not a register).",
    [NOTES + "1.0/fixes_10744-83e5f33f5db74a22.yaml", "0.24.0:qiskit/circuit/bit.py:62", "0.24.0:qiskit/circuit/bit.py:87"]))

bcs.append(bc("field_removal", "reference", [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits", False)],
    "IntegerComparator.num_ancilla_qubits property removed (deprecated in 0.23). Verified: property at 0.24.0 "
    "qiskit/circuit/library/arithmetic/integer_comparator.py:104; absent at 1.0.2.",
    "Before: cmp.num_ancilla_qubits. After: cmp.num_ancillas (QuantumCircuit.num_ancillas property, "
    "qiskit/circuit/quantumcircuit.py:1930 at 1.0.2).",
    [NOTES + "1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "0.24.0:qiskit/circuit/library/arithmetic/integer_comparator.py:104"]))

bcs.append(bc(None, "reference", [T("qiskit.__qiskit_version__")],
    "The module variable qiskit.__qiskit_version__ was removed (deprecated in 0.44). Verified: defined at 0.24.0 "
    "qiskit/__init__.py:103; absent at 1.0.2.",
    "Before: qiskit.__qiskit_version__. After: qiskit.__version__ (a string).",
    [NOTES + "1.0/__qiskit_version__11305-bcf134513641462b.yaml", "0.24.0:qiskit/__init__.py:103"]))

bcs.append(bc("method_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "bind_parameters", True)],
    "QuantumCircuit.bind_parameters removed (deprecated in 0.45). Verified: def at 0.24.0 "
    "qiskit/circuit/quantumcircuit.py:2742 (values@0); absent at 1.0.2 while assign_parameters exists.",
    "Before: qc.bind_parameters(values). After: qc.assign_parameters(values) (upstream note: drop-in with its defaults; "
    "assign_parameters also takes flat_input and strict keyword-only arguments at 1.0.2).",
    [NOTES + "1.0/remove-bind-parameters-13da38072c28a881.yaml", "0.24.0:qiskit/circuit/quantumcircuit.py:2742"]))

bcs.append(bc("method_removal", "reference", [T("qiskit.circuit.Instruction", "qasm", True)],
    "Instruction.qasm removed (deprecated in 0.25) and every subclass override with it. Verified: def qasm at "
    "0.24.0 qiskit/circuit/instruction.py:449; absent at 1.0.2. Overrides on subclasses are not enumerated here.",
    "Before: instr.qasm(). After: export the whole circuit with qiskit.qasm2.dumps(circuit) (QuantumCircuit-level).",
    [NOTES + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml", NOTES + "0.25/deprecate-instruction-qasm-9380f721e7bdaf6b.yaml",
     "0.24.0:qiskit/circuit/instruction.py:449"],
    req="Subclass overrides of Instruction.qasm (e.g. on gates) are removed too, but the source list of those overrides was not enumerated; the pattern covers only calls resolved to Instruction."))

bcs.append(bc("method_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "qasm", True)],
    "QuantumCircuit.qasm() removed (deprecated in 0.46). Verified: def qasm at 0.24.0 qiskit/circuit/quantumcircuit.py; "
    "absent at 1.0.2.",
    "Before: qc.qasm(). After: qiskit.qasm2.dumps(qc) (note: for pygments output use the openqasm-pygments package).",
    [NOTES + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "0.24.0:qiskit/circuit/quantumcircuit.py"]))

bcs.append(bc("method_removal", "reference", [T("qiskit.circuit.QuantumRegister", "qasm", True),
                                              T("qiskit.circuit.ClassicalRegister", "qasm", True)],
    "QuantumRegister.qasm() and ClassicalRegister.qasm() removed. Verified: defs at 0.24.0 "
    "qiskit/circuit/quantumregister.py:67 and classicalregister.py:67; absent at 1.0.2.",
    "Before: reg.qasm(). After: qiskit.qasm2.dumps(circuit) for the whole circuit (no per-register replacement is given).",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", "0.24.0:qiskit/circuit/quantumregister.py:67"]))

bcs.append(bc("field_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "header", False),
                                             T("qiskit.circuit.QuantumCircuit", "extension_lib", True)],
    "QuantumCircuit.header and QuantumCircuit.extension_lib class attributes removed (deprecated in 0.45). Verified: "
    "0.24.0 qiskit/circuit/quantumcircuit.py:230-231; absent at 1.0.2.",
    "No replacement (upstream: internal details of the OpenQASM 2 exporter). Delete the reads.",
    [NOTES + "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", NOTES + "0.45/qasm2-new-api-4e1e4803d6a5a175.yaml",
     "0.24.0:qiskit/circuit/quantumcircuit.py:230"]))

bcs.append(bc("field_removal", "reference", [T("qiskit.circuit.Register", "name_format", False),
                                             T("qiskit.circuit.QuantumRegister", "name_format", False),
                                             T("qiskit.circuit.ClassicalRegister", "name_format", False)],
    "Register.name_format removed (deprecated in 0.40). Verified: 0.24.0 qiskit/circuit/register.py:56 defines it; absent at 1.0.2.",
    "No replacement: register names are no longer restricted by name_format (upstream note). Delete the reference.",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", "0.24.0:qiskit/circuit/register.py:56"]))

bcs.append(bc("method_removal", "reference", [
    T("qiskit.circuit.QuantumCircuit", "cnot", True), T("qiskit.circuit.QuantumCircuit", "toffoli", True),
    T("qiskit.circuit.QuantumCircuit", "fredkin", True), T("qiskit.circuit.QuantumCircuit", "mct", True),
    T("qiskit.circuit.QuantumCircuit", "i", False),
],
    "Duplicate QuantumCircuit gate methods removed (deprecated in 0.45): cnot, toffoli, fredkin, mct, i. Verified: defs "
    "at 0.24.0 qiskit/circuit/quantumcircuit.py; absent at 1.0.2, which keeps id().",
    "Before: qc.cnot / toffoli / fredkin / mct / i. After: qc.cx / ccx / cswap / mcx / id (all present at 1.0.2).",
    [NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml", NOTES + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml",
     "0.24.0:qiskit/circuit/quantumcircuit.py"]))

bcs.append(bc("method_removal", "reference", [
    T("qiskit.circuit.QuantumCircuit", "diagonal", False), T("qiskit.circuit.QuantumCircuit", "hamiltonian", True),
    T("qiskit.circuit.QuantumCircuit", "isometry", True), T("qiskit.circuit.QuantumCircuit", "iso", True),
    T("qiskit.circuit.QuantumCircuit", "uc", False), T("qiskit.circuit.QuantumCircuit", "ucrx", True),
    T("qiskit.circuit.QuantumCircuit", "ucry", True), T("qiskit.circuit.QuantumCircuit", "ucrz", True),
],
    "QuantumCircuit methods monkey-patched from qiskit.extensions were removed with the module: diagonal, hamiltonian, "
    "isometry, iso, uc, ucrx, ucry, ucrz. Verified: defined at 0.24.0 under qiskit/extensions/ (quantum_initializer/, "
    "hamiltonian_gate.py); absent at 1.0.2.",
    "Append the instruction instead, e.g. qc.append(DiagonalGate(diag), [qubit]) with the classes in qiskit.circuit.library "
    "(verified present at 1.0.2). The argument mapping of each method is not spelled out in the sources.",
    [NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml", NOTES + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml",
     "0.24.0:qiskit/extensions/quantum_initializer/diagonal.py:115"],
    req="The argument mapping from each removed method to its library class constructor is not confirmed from the sources; the release note lists only the class names."))

bcs.append(bc("method_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "snapshot", True),
                                              T("qiskit.circuit.QuantumCircuit", "squ", True)],
    "QuantumCircuit.snapshot and QuantumCircuit.squ removed with qiskit.extensions. Verified: 0.24.0 "
    "qiskit/extensions/simulator/snapshot.py:67 and quantum_initializer/squ.py:161; absent at 1.0.2.",
    "snapshot: the note points to Qiskit Aer save instructions (an external package; not in these sources). "
    "squ: the note names UnitaryGate as the replacement for SingleQubitUnitary; the squ argument mapping is not given.",
    [NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml", NOTES + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml"],
    req="No Terra-side replacement for snapshot in these sources (Aer save instructions are external), and the squ argument mapping is not confirmed."))

bcs.append(bc(None, "import", [T("qiskit.extensions")],
    "The qiskit.extensions module was removed (deprecated in 0.45/0.46): DiagonalGate, HamiltonianGate, Initialize, Isometry, "
    "UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate moved to qiskit.circuit.library. SingleQubitUnitary, "
    "Snapshot and ExtensionError are removed. Verified: qiskit/extensions present at 0.24.0 (17 files), absent at 1.0.2.",
    "Before: from qiskit.extensions import UnitaryGate. After: from qiskit.circuit.library import UnitaryGate (the 10 "
    "library classes are present at 1.0.2). SingleQubitUnitary -> UnitaryGate (upstream note).",
    [NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml", "0.24.0:qiskit/extensions/exceptions.py:19"]))

bcs.append(bc(None, "import", [T("qiskit.transpiler.synthesis")],
    "The qiskit.transpiler.synthesis module was removed (deprecated in 0.46). aqc moved to qiskit.synthesis.unitary.aqc, "
    "graysynth to qiskit.synthesis.synth_cnot_phase_aam and cnot_synth to qiskit.synthesis.synth_cnot_count_full_pmh "
    "(the last two verified present at 1.0.2). Verified: directory present at 0.24.0 (15 files), absent at 1.0.2.",
    "Before: from qiskit.transpiler.synthesis import cnot_synth. After: from qiskit.synthesis import synth_cnot_count_full_pmh "
    "(the note gives the rename map; the signatures were not compared).",
    [NOTES + "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml"],
    req="The signatures of the moved functions were not compared between the two tags."))

bcs.append(bc(None, "import", [T("qiskit.quantum_info.synthesis")],
    "The qiskit.quantum_info.synthesis module was removed (deprecated in 0.46). OneQubitEulerDecomposer moved to "
    "qiskit.synthesis.one_qubit; TwoQubitBasisDecomposer, XXDecomposer and two_qubit_cnot_decompose to qiskit.synthesis.two_qubits. "
    "Verified: the module (18 files) is at 0.24.0 and absent at 1.0.2.",
    "Before: from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer. After: from qiskit.synthesis.one_qubit import "
    "OneQubitEulerDecomposer (verified export).",
    [NOTES + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml"],
    req="The package-level export names for TwoQubitBasisDecomposer, XXDecomposer and two_qubit_cnot_decompose in qiskit.synthesis.two_qubits were not confirmed (the __init__ does not name them)."))

bcs.append(bc("class_removal", "reference", [T("qiskit.quantum_info.OneQubitEulerDecomposer")],
    "qiskit.quantum_info.OneQubitEulerDecomposer removed from the package top level. Verified: exported at 0.24.0 "
    "qiskit/quantum_info/__init__.py; absent at 1.0.2.",
    "Before: from qiskit.quantum_info import OneQubitEulerDecomposer. After: from qiskit.synthesis.one_qubit import OneQubitEulerDecomposer.",
    [NOTES + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml", "0.24.0:qiskit/quantum_info/__init__.py"]))

bcs.append(bc("method_removal", "reference", [T("qiskit.quantum_info.decompose_clifford"),
                                              T("qiskit.quantum_info.synthesis.cnotdihedral_decompose.decompose_cnotdihedral")],
    "decompose_clifford and decompose_cnotdihedral removed (deprecated in 0.40). Verified at 0.24.0: decompose_clifford is exported from "
    "qiskit.quantum_info; decompose_cnotdihedral is not exported there and is defined in qiskit/quantum_info/synthesis/cnotdihedral_decompose.py. "
    "Both are absent at 1.0.2. synth_clifford_full(clifford, method=None) and synth_cnotdihedral_full(elem) have the same "
    "parameters at 1.0.2 (qiskit/synthesis/clifford/clifford_decompose_full.py:24, cnotdihedral_decompose_full.py:25).",
    "Before: decompose_clifford(c, method) / decompose_cnotdihedral(e). After: synth_clifford_full(c, method) / synth_cnotdihedral_full(e), from qiskit.synthesis.",
    [NOTES + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", NOTES + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml",
     "0.24.0:qiskit/quantum_info/synthesis/clifford_decompose.py:27"]))

bcs.append(bc("class_removal", "reference", [T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable")],
    "qiskit.quantum_info.PauliTable and StabilizerTable removed (deprecated in 0.43). Verified: exported at 0.24.0; absent at 1.0.2.",
    "Before: PauliTable / StabilizerTable. After: PauliList (upstream note).",
    [NOTES + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml"]))

bcs.append(bc("method_removal", "reference", [T("qiskit.quantum_info.random_pauli_table"),
                                              T("qiskit.quantum_info.random_stabilizer_table")],
    "random_pauli_table and random_stabilizer_table removed (deprecated in 0.43/0.39). Verified: exported at 0.24.0 "
    "(operators/symplectic/random.py:83,110); absent at 1.0.2.",
    "Before: random_pauli_table(n) / random_stabilizer_table(n). After: random_pauli_list from qiskit.quantum_info (upstream note).",
    [NOTES + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", NOTES + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"]))

bcs.append(bc("optional_param_removal", "call", [T("qiskit.quantum_info.Pauli", "__init__", False)],
    "Pauli.__init__ keyword-only argument z removed. Verified: 0.24.0 signature Pauli.__init__(data=None, x=None, *, z=None, label=None) "
    "(qiskit/quantum_info/operators/symplectic/pauli.py:153); 1.0.2 is __init__(data=None).",
    "Before: Pauli(z=..., x=...). After: Pauli((z, x[, phase])) (tuple form, upstream note).",
    [NOTES + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", "0.24.0:qiskit/quantum_info/operators/symplectic/pauli.py:153"],
    filters={"keywords": ["z"]}))

bcs.append(bc("optional_param_removal", "call", [T("qiskit.quantum_info.Pauli", "__init__", False)],
    "Pauli.__init__ keyword-only argument label removed. Verified: 0.24.0 pauli.py:153 (label is keyword-only); absent at 1.0.2.",
    "Before: Pauli(label='XYZ'). After: Pauli('XYZ') (the label is passed positionally, upstream note).",
    [NOTES + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", "0.24.0:qiskit/quantum_info/operators/symplectic/pauli.py:153"],
    filters={"keywords": ["label"]}))

bcs.append(bc("optional_param_removal", "call", [T("qiskit.quantum_info.Pauli", "__init__", False)],
    "Pauli.__init__ positional-or-keyword parameter x removed (second positional argument). Verified: 0.24.0 Pauli.__init__ "
    "parameter x@1; 1.0.2 takes only data. Every call passing a second argument or x= is affected; no argFilters are written "
    "because x is positional-or-keyword.",
    "Before: Pauli(data, x). After: Pauli((z, x[, phase])) (upstream note).",
    [NOTES + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", "0.24.0:qiskit/quantum_info/operators/symplectic/pauli.py:153"]))

bcs.append(bc("optional_param_removal", "call", [T("qiskit.quantum_info.pauli_basis", None),
                                                 T("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis", None)],
    "pauli_basis no longer accepts pauli_list (deprecated in 0.22). Verified: 0.24.0 pauli_utils.py:27 "
    "pauli_basis(num_qubits, weight=False, pauli_list=None); 1.0.2 pauli_utils.py:21 pauli_basis(num_qubits, weight=False).",
    "Before: pauli_basis(n, weight, pauli_list=...). After: the pauli_list argument is removed; the note gives no replacement.",
    [NOTES + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", "0.24.0:qiskit/quantum_info/operators/symplectic/pauli_utils.py:27"],
    req="The note says only 'does not accept pauli_list'; no migration is given, so the replacement for pauli_list-based calls is unknown."))

# ---- transpiler, passes and layouts ---------------------------------------------
bcs.append(bc("method_removal", "reference", [T("qiskit.transpiler.Target", "aquire_alignment", True)],
    "Target.aquire_alignment property removed (deprecated in 0.23). Verified: property at 0.24.0 qiskit/transpiler/target.py:1134; "
    "absent at 1.0.2 (acquire_alignment remains).",
    "Before: target.aquire_alignment. After: target.acquire_alignment.",
    [NOTES + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml", "0.24.0:qiskit/transpiler/target.py:1134"]))

bcs.append(bc("optional_param_removal", "call", [T("qiskit.transpiler.Target", "__init__", False)],
    "Target.__init__ keyword alias aquire_alignment removed. Verified: 0.24.0 target.py:245 deprecate_arguments maps "
    "aquire_alignment to acquire_alignment; 1.0.2 has only acquire_alignment. Positional use is unaffected.",
    "Before: Target(aquire_alignment=1). After: Target(acquire_alignment=1).",
    [NOTES + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml", "0.24.0:qiskit/transpiler/target.py:245"],
    filters={"keywords": ["aquire_alignment"]}))

bcs.append(bc("method_removal", "reference", [T("qiskit.transpiler.PassManager", "passes", False),
                                              T("qiskit.transpiler.StagedPassManager", "passes", False)],
    "PassManager.passes and StagedPassManager.passes removed (they returned a list of dicts). Verified: 0.24.0 transpiler/passmanager.py "
    "defines passes on both classes; absent at 1.0.2.",
    "Before: pm.passes(). After: pm.to_flow_controller().tasks (upstream note; to_flow_controller is present at 1.0.2).",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.24.0:qiskit/transpiler/passmanager.py"]))

bcs.append(bc("optional_param_removal", "call", [T("qiskit.transpiler.PassManager", "append", False),
                                                 T("qiskit.transpiler.StagedPassManager", "append", False)],
    "PassManager.append no longer accepts max_iteration (removed in 1.0). Verified: 0.24.0 transpiler/passmanager.py append(passes, "
    "max_iteration=None, **flow_controller_conditions); 1.0.2 append(passes) only. Positional use is also affected.",
    "Before: pm.append(p, max_iteration=n). After: set the limit on the PassManager constructor (1.0.2 __init__ keeps max_iteration) "
    "or pass the task through an explicit controller.",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", "0.24.0:qiskit/transpiler/passmanager.py:52"],
    req="The mapping of the append-level max_iteration onto the constructor-level max_iteration is not stated in the sources."))

bcs.append(bc("var_keyword_removal", "call", [T("qiskit.transpiler.PassManager", "append", False),
                                              T("qiskit.transpiler.StagedPassManager", "append", False)],
    "PassManager.append no longer accepts flow-controller keyword conditions (**flow_controller_conditions: condition=, do_while=). "
    "Verified: 0.24.0 append takes **flow_controller_conditions; 1.0.2 append takes only passes.",
    "Before: pm.append(p, condition=f, do_while=g). After: pm.append(ConditionalController(DoWhileController(p, do_while=g), condition=f)) "
    "with the controllers from qiskit.passmanager (verified present at 1.0.2).",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", NOTES + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"]))

bcs.append(bc(None, "import", [T("qiskit.transpiler.runningpassmanager"), T("qiskit.transpiler.fencedobjs")],
    "The legacy pass-manager modules qiskit.transpiler.runningpassmanager (RunningPassManager, FlowController, FlowControllerLinear) "
    "and qiskit.transpiler.fencedobjs (FencedObject, FencedPropertySet, FencedDAGCircuit) were removed. Verified: both modules "
    "present at 0.24.0; absent at 1.0.2. FlowControllerLinear now lives in qiskit/passmanager/flow_controllers.py.",
    "Before: from qiskit.transpiler.runningpassmanager import FlowControllerLinear. After: from qiskit.passmanager.flow_controllers "
    "import FlowControllerLinear (path verified at 1.0.2).",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", NOTES + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml",
     "0.24.0:qiskit/transpiler/runningpassmanager.py:255"],
    req="The constructor and iteration semantics of the flow controllers changed (not iterable; task pipeline frozen at construction); the source comparison of FlowControllerLinear was not done."))

bcs.append(bc("class_removal", "reference", [T("qiskit.transpiler.passes.NoiseAdaptiveLayout")],
    "NoiseAdaptiveLayout pass removed (deprecated in 0.46), along with the layout_method plugin 'noise_adaptive'. Verified: exported at "
    "0.24.0 qiskit/transpiler/passes/__init__.py; absent at 1.0.2.",
    "Upstream: VF2Layout and VF2PostLayout largely supersede it. They are not drop-in replacements: they choose a layout from backend "
    "noise data, and the result differs.",
    [NOTES + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", "0.24.0:qiskit/transpiler/passes/layout/noise_adaptive_layout.py"],
    req="Only 'largely superseded by VF2Layout / VF2PostLayout' is stated upstream; no before/after mapping for NoiseAdaptiveLayout exists in the sources."))

bcs.append(bc("class_removal", "reference", [T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")],
    "CrosstalkAdaptiveSchedule pass removed (deprecated in 0.46). Verified: exported at 0.24.0; absent at 1.0.2. Upstream: its "
    "backend properties are no longer set by any backend, so the pass was unusable.",
    "No replacement in 1.0 (upstream: use the version in Qiskit 0.46.x for a custom workflow).",
    [NOTES + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", "0.24.0:qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py"],
    req="No migration exists in 1.0; the fix depends on whether the client needs crosstalk-aware scheduling."))

bcs.append(bc("class_removal", "reference", [T("qiskit.transpiler.passes.LinearFunctionsSynthesis")],
    "LinearFunctionsSynthesis pass removed (deprecated in 0.40). Verified: exported at 0.24.0 transpiler/passes/__init__.py; absent at 1.0.2.",
    "Before: LinearFunctionsSynthesis pass. After: HighLevelSynthesis (upstream note: a thin wrapper around it).",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", "0.24.0:qiskit/transpiler/passes/__init__.py"]))

bcs.append(bc("class_removal", "reference", [T("qiskit.transpiler.passes.BIPMapping"), T("qiskit.transpiler.passes.routing.BIPMapping")],
    "BIPMapping routing pass removed (deprecated in 0.43); it is now an external plugin package. Verified: exported at 0.24.0 "
    "(transpiler/passes/routing/__init__.py); absent at 1.0.2.",
    "Upstream: install qiskit-bip-mapper (external). The plugin name and the transpile() call form are not given in these sources.",
    [NOTES + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml", "0.24.0:qiskit/transpiler/passes/routing/bip_mapping.py"],
    req="The routing_method name and call form of the external qiskit-bip-mapper plugin are not in these sources."))

bcs.append(bc("class_removal", "reference", [T("qiskit.transpiler.passes.Unroller")],
    "Unroller transpiler pass removed (deprecated in 0.45), together with translation_method='unroller'. Verified: exported at 0.24.0; "
    "absent at 1.0.2.",
    "Before: PassManager([Unroller(basis)]). After: PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]) "
    "with StandardEquivalenceLibrary from qiskit.circuit.library.standard_gates.equivalence_library (upstream note; both passes present at 1.0.2).",
    [NOTES + "1.0/remove-deprecated-unroller-4693330708c681e0.yaml", NOTES + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml",
     "0.24.0:qiskit/transpiler/passes/basis/unroller.py"]))

bcs.append(bc("class_removal", "reference", [T("qiskit.transpiler.passes.CXDirection"), T("qiskit.transpiler.passes.CheckCXDirection")],
    "CXDirection and CheckCXDirection passes removed (deprecated in 0.21). Verified: exported at 0.24.0; absent at 1.0.2.",
    "Before: CXDirection / CheckCXDirection. After: GateDirection / CheckGateDirection (exported at 1.0.2).",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", NOTES + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"]))

bcs.append(bc("optional_param_removal", "call", [T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder", "__init__", False),
                                                 T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__", False)],
    "RZXCalibrationBuilder.__init__ parameter qubit_channel_mapping removed. Verified: 0.24.0 signature (instruction_schedule_map=None, "
    "qubit_channel_mapping=None, verbose=True, target=None); 1.0.2 is (instruction_schedule_map=None, verbose=True, target=None). "
    "Positional arguments after the first shift: the old 2nd positional was qubit_channel_mapping, now verbose.",
    "Before: RZXCalibrationBuilder(ism, mapping, ...). After: drop qubit_channel_mapping (ignored since 0.24) and pass the rest by keyword.",
    [NOTES + "1.0/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", NOTES + "0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml",
     "0.24.0:qiskit/transpiler/passes/calibration/rzx_builder.py:69"]))

bcs.append(bc(None, "import", [T("qiskit.transpiler.passes.scheduling.calibration_creators"),
                               T("qiskit.transpiler.passes.scheduling.rzx_templates")],
    "Import paths qiskit.transpiler.passes.scheduling.calibration_creators and ...scheduling.rzx_templates removed. Verified: present "
    "at 0.24.0; absent at 1.0.2.",
    "Before: from qiskit.transpiler.passes.scheduling.rzx_templates import rzx_templates. After: from qiskit.transpiler.passes import "
    "rzx_templates (and RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho directly from qiskit.transpiler.passes).",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"]))

bcs.append(bc("method_removal", "reference", [T("qiskit.transpiler.CouplingMap", "subgraph", False)],
    "CouplingMap.subgraph removed (deprecated in 0.20). Verified: defined at 0.24.0 qiskit/transpiler/coupling.py; absent at 1.0.2.",
    "Upstream: CouplingMap.reduce can be used in place of subgraph. reduce(mapping, check_if_connected=True) exists at 1.0.2 "
    "(coupling.py); its return value was not compared with subgraph.",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", NOTES + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],
    req="Upstream says only that reduce can be used in place of subgraph; the return value and the check_if_connected default were not compared."))

bcs.append(bc("method_removal", "reference", [T("qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter", m, True) for m in CONVERTER_OUT]
              + [T("qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter", m, True) for m in CONVERTER_IN],
    "Deprecated public converter methods removed from InstructionToQobjConverter and QobjToInstructionConverter (in 1.0). Verified: "
    "defined at 0.24.0 qiskit/qobj/converters/pulse_instruction.py (e.g. convert_set_frequency at 527 and 999); absent at 1.0.2.",
    "Before: converter.convert_play(instr). After: call the converter itself as a function (converter(instr)); the methods are now "
    "protected and reached through that single entry point (upstream note).",
    [NOTES + "1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "0.24.0:qiskit/qobj/converters/pulse_instruction.py:527"]))

# ---- pulse --------------------------------------------------------------------
bcs.append(bc("method_removal", "reference", [T("qiskit.pulse.ScheduleBlock", "scoped_parameters", True),
                                              T("qiskit.pulse.ScheduleBlock", "search_parameters", True)],
    "ScheduleBlock.scoped_parameters and search_parameters removed. Verified: defined at 0.24.0 qiskit/pulse/schedule.py; absent at 1.0.2 "
    "(ScheduleBlock.parameters remains).",
    "Before: block.scoped_parameters() / search_parameters(). After: block.parameters, and iterate block.references to tell subroutines apart (upstream note).",
    [NOTES + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"]))

bcs.append(bc("method_removal", "reference",
              [T("qiskit.pulse.builder." + n) for n in ["cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings"]],
    "Circuit-injecting pulse builder commands removed (deprecated in 0.46): cx, u1, u2, u3, x, active_transpiler_settings, "
    "active_circuit_scheduler_settings. Verified: 0.24.0 qiskit/pulse/builder.py defines them; absent at 1.0.2. The methods call_gate, "
    "transpiler_settings and circuit_scheduler_settings of the builder class and the default_*_settings arguments of build() are removed too "
    "(the builder class is private; not located by a pattern).",
    "Build circuits with transpile() / schedule() first, then pulse.call(schedule) inside pulse.build(backend) (upstream example).",
    [NOTES + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "0.24.0:qiskit/pulse/builder.py:2584"]))

bcs.append(bc("class_removal", "reference", [T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.Call")],
    "The pulse Call instruction removed (deprecated in 0.25). Verified: defined at 0.24.0 qiskit/pulse/instructions/call.py:23; "
    "absent at 1.0.2.",
    "Before: pulse.instructions.Call(...). After: pulse.builder.call(...) inside a builder context (0.25 deprecation note; the builder "
    "function is present at 1.0.2). The 1.0 note says there is no alternative pulse instruction.",
    [NOTES + "1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", NOTES + "0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml"]))

bcs.append(bc("class_removal", "reference", [T("qiskit.pulse.library.ParametricPulse")],
    "The ParametricPulse class and its subclasses were removed (deprecated in 0.39). Verified: defined at 0.24.0 "
    "qiskit/pulse/library/parametric_pulses.py:54 and exported by qiskit.pulse.library; absent at 1.0.2.",
    "Before: isinstance(p, ParametricPulse) / class X(ParametricPulse). After: SymbolicPulse (upstream note).",
    [NOTES + "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", "0.24.0:qiskit/pulse/library/parametric_pulses.py:54"],
    req="The mapping of each old ParametricPulse subclass to its SymbolicPulse counterpart is not given beyond 'use SymbolicPulse'."))

bcs.append(bc(None, "import", [T("qiskit.pulse.library.discrete")],
    "The discrete pulse library module qiskit.pulse.library.discrete was removed (deprecated in 0.46). Verified: present at 0.24.0; absent at 1.0.2.",
    "Upstream: each removed pulse has a SymbolicPulse counterpart (see the 0.46 release notes, which are not in this clone's notes directory).",
    [NOTES + "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml", "0.24.0:qiskit/pulse/library/discrete.py"],
    req="The per-function SymbolicPulse counterparts are not listed in the sources here."))

bcs.append(bc("method_removal", "reference", [T("qiskit.pulse.library." + n) for n in DISCRETE_NAMES],
    "Top-level pulse library functions that came from the discrete module are no longer exported from qiskit.pulse.library: "
    "constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag. "
    "Verified: 0.24.0 library/__init__.py re-exports them from .discrete (line 98); the 1.0.2 library/__init__.py does not. "
    "continuous.py at 1.0.2 holds functions with the same names but different signatures and return types (ndarray, not Waveform).",
    "Use the SymbolicPulse classes (upstream note); the continuous.py functions are not drop-in: constant(times, amp) replaces constant(duration, amp, name).",
    [NOTES + "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml", "0.24.0:qiskit/pulse/library/__init__.py:98"],
    req="Per-function replacement mapping (SymbolicPulse class and arguments) is not given in the sources; the names that resolve to continuous.py at 1.0.2 change signature and return type, and that comparison was not completed for each name."))

bcs.append(bc(None, "import", [T("qiskit.visualization.pulse")],
    "The qiskit.visualization.pulse module was removed (deprecated in 0.40): SchedStyle, PulseStyle, the matplotlib drawers "
    "(EventsOutputChannels, WaveformDrawer, ScheduleDrawer) and interpolation helpers. Verified: present at 0.24.0; absent at 1.0.2.",
    "Before: qiskit.visualization.pulse drawers. After: qiskit.visualization.pulse_drawer (exported at 1.0.2 from pulse_v2).",
    [NOTES + "1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", "0.24.0:qiskit/visualization/pulse"]))

bcs.append(bc("method_removal", "reference", [T("qiskit.pulse.transforms.AlignmentKind", "to_dict", False),
                                              T("qiskit.pulse.transforms.AlignEquispaced", "to_dict", False),
                                              T("qiskit.pulse.transforms.AlignFunc", "to_dict", False)],
    "to_dict methods of the AlignmentKind, AlignEquispaced and AlignFunc alignment classes removed (deprecated in 0.37). Verified: "
    "defined at 0.24.0 qiskit/pulse/transforms/alignments.py; absent at 1.0.2.",
    "No replacement given in the sources (upstream lists only the removal).",
    [NOTES + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "0.24.0:qiskit/pulse/transforms/alignments.py"],
    req="No replacement is named for to_dict; the migration depends on how the client serializes alignments."))

# ---- visualization and quantum info helpers -----------------------------------------
bcs.append(bc(None, "import", [T("qiskit.visualization.qcstyle")],
    "The qiskit.visualization.qcstyle module was removed (deprecated in 0.39). Verified: qiskit/visualization/qcstyle.py at 0.24.0; "
    "absent at 1.0.2 (qiskit/visualization/circuit/qcstyle.py remains).",
    "Before: from qiskit.visualization.qcstyle import ... . After: from qiskit.visualization.circuit.qcstyle import ... (upstream note).",
    [NOTES + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", "0.24.0:qiskit/visualization/qcstyle.py"]))

bcs.append(bc("method_removal", "reference", [T("qiskit.visualization.state_visualization.num_to_latex_ket"),
                                              T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    "num_to_latex_ket and numbers_to_latex_terms removed from qiskit.visualization.state_visualization. Verified: defined at 0.24.0; absent at 1.0.2.",
    "No Qiskit replacement; the note suggests sympy nsimplify and latex.",
    [NOTES + "1.0/fix_11143-d32a262538873a9d.yaml", "0.24.0:qiskit/visualization/state_visualization.py"],
    req="Only a third-party suggestion (sympy) is given; no equivalent Qiskit function exists, so the fix depends on the client's use."))

PLOT_RHO = ["plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"]
rho_targets = [T("qiskit.visualization.state_visualization." + n) for n in PLOT_RHO]
for n in PLOT_RHO:
    if exported(OLD, "qiskit/visualization/__init__.py", n) and exported(NEW, "qiskit/visualization/__init__.py", n):
        rho_targets.append(T("qiskit.visualization." + n))
bcs.append(bc("optional_param_removal", "call", rho_targets,
    "The rho keyword argument of the state plotting functions was removed (deprecated in 0.15.1). Verified: 0.24.0 signatures have rho as a "
    "keyword-only argument (state_visualization.py); 1.0.2 has no rho. Only keyword calls are affected, so keywords:rho is exact.",
    "Before: plot_state_hinton(rho=dm). After: plot_state_hinton(state) (the rho argument is mapped to state; upstream).",
    [NOTES + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml", "0.24.0:qiskit/visualization/state_visualization.py:40"],
    filters={"keywords": ["rho"]}))

bcs.append(bc(None, "call", [T("qiskit.visualization.plot_histogram")],
    "plot_histogram no longer accepts QuasiDistribution, ProbDistribution or a distribution dict as data (deprecated in 0.39). "
    "Verified: plot_histogram is exported at both tags; the removed input types cannot be told apart from the call site.",
    "Before: plot_histogram(quasi_dist). After: plot_distribution(quasi_dist) (upstream note; plot_distribution present at 1.0.2).",
    [NOTES + "1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],
    req="Only calls that pass a distribution object or dict as data are affected; the locator cannot decide the argument type, so every plot_histogram call is matched."))

bcs.append(bc("optional_param_removal", "call", [T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control", True)],
    "PulseBackendConfiguration.control no longer accepts channel (removed in 1.0; deprecated in 0.33). Verified: 0.24.0 control(qubits=None, channel=None) "
    "at backendconfiguration.py:842; 1.0.2 control(qubits=None).",
    "Before: control(qubits, channel=c). After: control(qubits), then select by channel index.",
    [NOTES + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", "0.24.0:qiskit/providers/models/backendconfiguration.py:842"],
    req="No replacement is given upstream; selecting the channel from the control(qubits) result is inferred, not stated in the sources."))

bcs.append(bc("default_value_change", "call", [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", None),
                                               T("qiskit.transpiler.generate_preset_pass_manager", None)],
    "generate_preset_pass_manager: the default of approximation_degree changed from None (approximate by default) to 1.0 (no implicit approximation). "
    "Verified: 0.24.0 transpiler/preset_passmanagers/__init__.py:88 approximation_degree=None; 1.0.2 approximation_degree=1.0 at line 87.",
    "Pass approximation_degree explicitly where approximation is wanted (upstream note; the transpile() default is 1.0 in both tags).",
    [NOTES + "1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml", "0.24.0:qiskit/transpiler/preset_passmanagers/__init__.py:88"],
    filters={"omits": [{"name": "approximation_degree", "position": 14}]}))

bcs.append(bc("default_value_change", "call", [T("qiskit.providers.backend_compat.convert_to_target", None)],
    "convert_to_target: default of add_delay changed from False to True. Verified: 0.24.0 providers/backend_compat.py add_delay=False; 1.0.2 add_delay=True.",
    "Pass add_delay explicitly to keep the old behaviour (upstream note).",
    [NOTES + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "0.24.0:qiskit/providers/backend_compat.py:33"],
    filters={"omits": [{"name": "add_delay", "position": 4}]}))

bcs.append(bc("default_value_change", "call", [T("qiskit.providers.backend_compat.convert_to_target", None)],
    "convert_to_target: default of filter_faulty changed from False to True. Verified: 0.24.0 backend_compat.py filter_faulty=False; 1.0.2 filter_faulty=True.",
    "Pass filter_faulty explicitly to keep the old behaviour (upstream note).",
    [NOTES + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", "0.24.0:qiskit/providers/backend_compat.py:33"],
    filters={"omits": [{"name": "filter_faulty", "position": 5}]}))

bcs.append(bc(None, "call", [T("qiskit.circuit.QuantumCircuit", "draw", False)],
    "The default matplotlib circuit style changed to 'iqp' (1.0). Verified: draw(style=...) signature is unchanged at both tags (style@3); the "
    "default now comes from the configured style. Calls that omit style and use output='mpl' change appearance.",
    "Pass style explicitly ('clifford' is the old default; upstream note).",
    [NOTES + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", NOTES + "0.45/change-mpl-default-55c19d84713f276c.yaml"],
    filters={"omits": [{"name": "style", "position": 3}]}))

bcs.append(bc(None, "call", [T("qiskit.transpile")],
    "transpile no longer broadcasts argument lists over circuits (removed in 0.25; deprecated in 0.23). Verified: transpile signature keeps "
    "the circuits list; the broadcasting code path is gone at 1.0.2.",
    "Before: transpile([qc]*6, coupling_map=[cm1, cm2, ...]). After: [transpile(qc, coupling_map=cm) for cm in cmaps] (upstream example).",
    [NOTES + "0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml"],
    req="Only calls that pass a list for a non-circuit argument are affected; argument types are not visible to the locator, so every transpile call is matched."))

bcs.append(bc(None, "call", [T("qiskit.circuit.QuantumCircuit", "assign_parameters", False)],
    "QuantumCircuit.assign_parameters binds integer and float values as plain floats into instruction parameters, not wrapped "
    "ParameterExpression (0.25). Verified: the signature is compatible at both tags; the change is in what gets bound.",
    "Code that uses isinstance(p, ParameterExpression) on bound instruction params should check float instead (upstream note).",
    [NOTES + "0.25/circuit-assign-parameter-to-concrete-value-7cad75c97183257f.yaml"],
    req="Only code that type-checks bound instruction parameters is affected; the locator cannot decide that, so every assign_parameters call is matched."))

bcs.append(bc(None, "call", [T("qiskit.quantum_info.process_fidelity"), T("qiskit.quantum_info.average_gate_fidelity"),
                             T("qiskit.quantum_info.gate_error"), T("qiskit.quantum_info.diamond_norm")],
    "process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to their documented types "
    "(1.0; deprecated in 0.25). Verified: all four exported at both tags.",
    "Pass Operator/Channel/Choi-compatible objects of the documented types (upstream note).",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
    req="Only calls passing inputs outside the documented types are affected; the argument types are not visible to the locator."))

bcs.append(bc(None, "call", [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", False),
                             T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", False)],
    "DAGCircuit.apply_operation_back / apply_operation_front no longer accept None for qargs or cargs (deprecated in 0.45). Verified: 0.24.0 "
    "signatures take qargs=() and cargs=(); 1.0.2 keeps the defaults and rejects None.",
    "Before: dag.apply_operation_back(op, None, None). After: dag.apply_operation_back(op, (), ()) (upstream note).",
    [NOTES + "1.0/remove-dag-none-be220777dc246803.yaml", NOTES + "0.45/dag-deprecate-none-args-e6ef868148da275d.yaml",
     "0.24.0:qiskit/dagcircuit/dagcircuit.py:568"]))

bcs.append(bc(None, "write", [T("qiskit.circuit.QuantumCircuit", "metadata", False)],
    "QuantumCircuit.metadata can no longer be set to None (the setter type changed from dict | None to dict; deprecated in 0.43). "
    "Verified: 0.24.0 quantumcircuit.py:490 accepts dict | None; 1.0.2 quantumcircuit.py:470 takes dict.",
    "Before: qc.metadata = None. After: qc.metadata = {}.",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", "0.24.0:qiskit/circuit/quantumcircuit.py:490"]))

# ---- primitives, utils, algorithms, providers -----------------------------------------
bcs.append(bc("method_removal", "reference", [T("qiskit.primitives.PrimitiveJob", "submit", False)],
    "PrimitiveJob.submit removed (deprecated in 0.46). Verified: defined at 0.24.0 qiskit/primitives/primitive_job.py:44; absent at 1.0.2. "
    "wait_for_final_state (named in the note) did not exist at 0.24.0, so it is not counted here.",
    "No public replacement; upstream says these were never intended to be public.",
    [NOTES + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml", "0.24.0:qiskit/primitives/primitive_job.py:44"],
    req="No replacement in the sources; the client's use of submit decides the fix."))

bcs.append(bc("class_removal", "reference", [T("qiskit.utils.QuantumInstance")],
    "QuantumInstance removed (deprecated in 0.44), with its execution helpers. Verified: exported at 0.24.0 qiskit/utils/__init__.py; absent at 1.0.2.",
    "Upstream: migrate to primitives (Sampler / Estimator); the QuantumInstance migration guide (https://qisk.it/qi_migration) is external.",
    [NOTES + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", "0.24.0:qiskit/utils/__init__.py"],
    req="The external migration guide was not fetched; the per-algorithm migration is not in these sources."))

bcs.append(bc(None, "import", [T("qiskit.utils.backend_utils"), T("qiskit.utils.measurement_error_mitigation"), T("qiskit.utils.run_circuits")],
    "The qiskit.utils modules backend_utils, measurement_error_mitigation and run_circuits were removed (deprecated in 0.44). Verified: present at 0.24.0; absent at 1.0.2.",
    "Use primitives (upstream note: functionality superseded by primitives).",
    [NOTES + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"],
    req="The per-module mapping to primitives is not given; the QuantumInstance migration guide is external."))

bcs.append(bc(None, "import", [T("qiskit.utils.arithmetic"), T("qiskit.utils.circuit_utils"), T("qiskit.utils.entangler_map"),
                               T("qiskit.utils.name_unnamed_args"), T("qiskit.utils.validation"), T("qiskit.utils.algorithm_globals")],
    "Algorithm utilities removed from qiskit.utils (deprecated in 0.45/0.46): arithmetic, circuit_utils, entangler_map, name_unnamed_args, "
    "validation and algorithm_globals. Verified: each present at 0.24.0; absent at 1.0.2.",
    "Before: from qiskit.utils.algorithm_globals import algorithm_globals. After: from qiskit_algorithms.utils import algorithm_globals (upstream note).",
    [NOTES + "1.0/remove-algorithm-utils-707648b69af439dc.yaml", NOTES + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml"]))

bcs.append(bc(None, "import", [T("qiskit.algorithms")],
    "The qiskit.algorithms module was removed (deprecated in 0.44/0.45). Verified: present at 0.24.0 (156 files); absent at 1.0.2. The primitive-based "
    "algorithms are in the standalone qiskit_algorithms package; QuantumInstance-based algorithms are not included there.",
    "Before: from qiskit.algorithms import VQE. After: from qiskit_algorithms import VQE (upstream note: update the requirements and imports).",
    [NOTES + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", NOTES + "0.25/deprecate-algorithms-7149dee2da586549.yaml"],
    req="QuantumInstance-based algorithms have no entry in qiskit_algorithms; their migration guide (https://qisk.it/algo_migration) is external and was not fetched."))

bcs.append(bc(None, "import", [T("qiskit.opflow")],
    "The qiskit.opflow module was removed (deprecated in 0.44). Verified: present at 0.24.0 (72 files); absent at 1.0.2.",
    "Upstream points to the Opflow migration guide (https://qisk.it/opflow_migration), which is external.",
    [NOTES + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", "0.24.0:qiskit/opflow"],
    req="The Opflow migration guide is external and was not fetched; the replacement per operator class is not in these sources."))

bcs.append(bc(None, "import", [T("qiskit.scheduler.utils")],
    "The qiskit.scheduler.utils module was removed (moved in 0.20, removed in 1.0). Verified: qiskit/scheduler/utils.py at 0.24.0; absent at 1.0.2.",
    "Before: qiskit.scheduler.utils.measure. After: qiskit.pulse.macros.measure; format_meas_map is in qiskit.pulse.utils; measure_all in qiskit.pulse.macros (upstream note; present at 1.0.2).",
    [NOTES + "0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml", NOTES + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",
     "0.24.0:qiskit/scheduler/utils.py"]))

bcs.append(bc(None, "import", [T("qiskit.quantum_info.operators.pauli")],
    "Importing from qiskit.quantum_info.operators.pauli was removed (deprecated in 0.21). Verified: qiskit/quantum_info/operators/pauli.py at 0.24.0; absent at 1.0.2.",
    "Before: from qiskit.quantum_info.operators.pauli import Pauli. After: from qiskit.quantum_info import Pauli (upstream note).",
    [NOTES + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", "0.24.0:qiskit/quantum_info/operators/pauli.py"]))

bcs.append(bc(None, "import", [T("qiskit.qasm")],
    "The legacy OpenQASM 2 parser in qiskit.qasm was removed (deprecated in 0.46). Verified: qiskit/qasm holds the parser at 0.24.0 (38 files); "
    "at 1.0.2 only the .inc library files remain.",
    "Before: qiskit.qasm parser. After: qiskit.qasm2 (load / loads, faster and more correct; upstream note).",
    [NOTES + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"]))

bcs.append(bc("method_removal", "reference", [T("qiskit.converters.ast_to_dag")],
    "qiskit.converters.ast_to_dag removed (deprecated in 0.46) with the legacy parser. Verified: 0.24.0 qiskit/converters/ast_to_dag.py; absent at 1.0.2.",
    "Before: ast_to_dag(ast). After: QuantumCircuit.from_qasm_str / from_qasm_file, then circuit_to_dag (upstream note).",
    [NOTES + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "0.24.0:qiskit/converters/ast_to_dag.py"]))

bcs.append(bc("class_removal", "reference", [T("qiskit.qobj.Qobj")],
    "qiskit.qobj.Qobj removed (deprecated in 0.33). Verified: exported at 0.24.0 qiskit/qobj/__init__.py; absent at 1.0.2.",
    "Before: Qobj(...). After: QasmQobj or PulseQobj (both exported at 1.0.2; upstream note).",
    [NOTES + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", "0.24.0:qiskit/qobj/__init__.py"]))

bcs.append(bc("alias_removal", "reference", [T("qiskit.BasicAer")],
    "qiskit.BasicAer removed (deprecated in 0.46). Verified: qiskit/__init__.py 0.24.0 imports BasicAer from qiskit.providers.basicaer; "
    "absent at 1.0.2.",
    "Before: from qiskit import BasicAer. After: from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator'). "
    "Statevector / Operator replace the statevector and unitary simulators (upstream table and examples).",
    [NOTES + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", "0.24.0:qiskit/__init__.py:90"]))

bcs.append(bc(None, "import", [T("qiskit.providers.basicaer")],
    "The qiskit.providers.basicaer module was removed (deprecated in 0.46). Verified: present at 0.24.0 (8 files); absent at 1.0.2 "
    "(qiskit.providers.basic_provider present).",
    "Before: qiskit.providers.basicaer.BasicAerProvider. After: qiskit.providers.basic_provider.BasicProvider (upstream table).",
    [NOTES + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", "0.24.0:qiskit/providers/basicaer/__init__.py"]))

bcs.append(bc("alias_removal", "reference", [T("qiskit.Aer")],
    "qiskit.Aer removed (deprecated in 0.46). Verified: qiskit/__init__.py at 0.24.0 defines an AerWrapper for Aer; absent at 1.0.2.",
    "Before: from qiskit import Aer. After: from qiskit_aer import Aer (drop-in, upstream note).",
    [NOTES + "1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml", "0.24.0:qiskit/__init__.py:106"]))

bcs.append(bc("alias_removal", "reference", [T("qiskit.IBMQ")],
    "qiskit.IBMQ alias removed (deprecated in 0.40). Verified: qiskit/__init__.py at 0.24.0 defines IBMQWrapper; absent at 1.0.2.",
    "Before: from qiskit import IBMQ. After: the qiskit-ibm-provider package (upstream migration guide, external).",
    [NOTES + "1.0/remove-ibmq-4bb57a04991da9af.yaml", "0.24.0:qiskit/__init__.py:149"],
    req="The replacement provider package and its migration guide are external and were not fetched."))

bcs.append(bc(None, "import", [T("qiskit.tools")],
    "The qiskit.tools package was removed (deprecated in 0.46): tools.visualization, tools.jupyter, tools.monitor, tools.events, "
    "tools.progressbar, and the magics. Verified: 21 files at 0.24.0; absent at 1.0.2.",
    "parallel_map: from qiskit.utils import parallel_map (present at 1.0.2). tools.visualization: qiskit.visualization. "
    "Jupyter widgets: qiskit_ibm_provider.jupyter (external).",
    [NOTES + "1.0/remove-tools-2d13fc5ec1f45336.yaml", NOTES + "1.0/remove-ibmq-4bb57a04991da9af.yaml"],
    req="Jupyter widgets map to an external package; tools.events and tools.progressbar have no Qiskit replacement (upstream suggests tqdm)."))

bcs.append(bc(None, "import", [T("qiskit.test")],
    "The qiskit.test module is no longer public (removed in 1.0). Verified: 56 files at 0.24.0; absent at 1.0.2. Includes QiskitTestCase.",
    "No replacement; upstream says to put equivalent helpers in the client's own test harness.",
    [NOTES + "1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml", "0.24.0:qiskit/test"]))

bcs.append(bc(None, "import", [T("qiskit.circuit.qpy_serialization")],
    "The qiskit.circuit.qpy_serialization module was removed (deprecated in 0.40). Verified: qiskit/circuit/qpy_serialization.py at 0.24.0; absent at 1.0.2.",
    "Before: from qiskit.circuit.qpy_serialization import dump. After: from qiskit.qpy import dump (upstream note).",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", "0.24.0:qiskit/circuit/qpy_serialization.py"]))

bcs.append(bc("alias_removal", "reference", [T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"),
                                             T("qiskit.circuit.classical_function")],
    "Int1, Int2 and classical_function are no longer importable from qiskit.circuit. Verified: exported at 0.24.0 "
    "(lazy map in qiskit/circuit/__init__.py:358-360); absent at 1.0.2. (BooleanFunction is not a top-level name at 0.24.0 and is not counted.)",
    "Before: from qiskit.circuit import classical_function. After: from qiskit.circuit.classicalfunction import classical_function "
    "(requires the tweedledum package; upstream note).",
    [NOTES + "1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml", "0.24.0:qiskit/circuit/__init__.py:358"]))

bcs.append(bc("class_removal", "reference", [T("qiskit.providers.fake_provider." + n) for n in FAKE_NAMES_REMOVED if n not in ("FakeBackend5QV2", "FakeBackendV2")]
              + [T("qiskit.providers.fake_provider.FakeBackend5QV2"), T("qiskit.providers.fake_provider.FakeBackendV2")],
    "The fake backends and the fake provider classes were removed from qiskit.providers.fake_provider (deprecated in 0.46): FakeProvider, "
    "FakeProviderFactory, FakeProviderForBackendV2, FakeQasmSimulator, FakeJob, FakeQobj, FakeBackendV2, FakeBackend5QV2 and the device "
    "backends (FakeAlmaden ... FakeYorktownV2). Verified: 0.24.0 fake_provider/__init__.py exports them; 1.0.2 exports only Fake1Q, "
    "FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake5QV1, Fake7QPulseV1, Fake20QV1, Fake27QPulseV1, Fake127QPulseV1 "
    "and GenericBackendV2.",
    "Device fakes: from qiskit_ibm_runtime.fake_provider import ... (same class names per the upstream example). FakeBackend5QV2: "
    "GenericBackendV2(num_qubits=5) (upstream; results differ).",
    [NOTES + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", "0.24.0:qiskit/providers/fake_provider/__init__.py"],
    req="The availability of each device class under qiskit_ibm_runtime.fake_provider was not checked (the note gives one example); "
        "submodule import paths (fake_provider.backends.*) were not enumerated."))

bcs.append(bc("class_removal", "reference", [T("qiskit.providers.fake_provider.ConfigurableFakeBackend")],
    "ConfigurableFakeBackend removed (deprecated in 0.46). Verified: exported at 0.24.0 fake_provider/__init__.py:225; absent at 1.0.2.",
    "Upstream: use a suitable FakeBackend (the note is not more specific).",
    [NOTES + "1.0/remove-configfake-c009f3d28b4fa12b.yaml", "0.24.0:qiskit/providers/fake_provider/__init__.py:225"],
    req="The upstream note names no concrete replacement class or argument mapping."))


# ---- singleton gates: write to label / condition / duration / unit ------------------
SINGLE_TARGETS = []
for g in SINGLETON_GATES:
    for m in ["label", "condition", "duration", "unit"]:
        SINGLE_TARGETS.append(T("qiskit.circuit.library." + g, m, False))
for c in ["Measure", "Reset"]:
    for m in ["label", "condition", "duration", "unit"]:
        SINGLE_TARGETS.append(T("qiskit.circuit." + c, m, False))
bcs.append(bc(None, "write", SINGLE_TARGETS,
    "Standard singleton instructions are immutable at 1.0: setting label, condition, duration or unit on a shared instance raises TypeError "
    "(Instruction.__setattr__ in qiskit/circuit/singleton.py raises at 1.0.2). The 0.24.0 classes allowed it. Measure and Reset are "
    "immutable unless label/duration/unit are given at construction (upstream note). Verified: singleton.py contains the raising "
    "__setattr__; the standard gate classes are SingletonGate subclasses at 1.0.2.",
    "Before: g = HGate(); g.label = 'x'. After: pass label=, duration=, unit= at construction, or g = HGate().to_mutable() and set attributes on the copy (upstream note); use c_if for condition.",
    [NOTES + "1.0/singletonize-instructions-78723f68cd0ac03f.yaml", NOTES + "0.45/singletons-83782de8bd062cbc.yaml",
     "1.0.2:qiskit/circuit/singleton.py"]))

# ---- environment --------------------------------------------------------------
bcs.append(bc(None, "environment", None,
    "Python version: qiskit 1.0 requires Python >=3.8 (pyproject.toml requires-python at 1.0.2); 0.24.0 setup.py allowed >=3.7. "
    "Python 3.7 support was dropped in 0.25 (release note).",
    "Run the client on Python 3.8 or newer before moving to 1.0.",
    [NOTES + "0.25/drop-python3.7-8689e1fa349a49df.yaml", "1.0.2:pyproject.toml:8", "0.24.0:setup.py:89"]))

bcs.append(bc(None, "environment", None,
    "Platform support (1.0): symengine is a hard requirement (>=0.11), so i686 Linux, 32-bit Windows and s390x need a source build of symengine; "
    "32-bit platforms are Tier 3 for Python < 3.10; macOS minimum is 10.12.",
    "Install a symengine build for the platform, or move to a supported 64-bit platform.",
    [NOTES + "1.0/platform-support-f7f693aaf5dec044.yaml", NOTES + "1.0/symengine_1-c907ed541eeb9a02.yaml", "1.0.2:requirements.txt:9"]))

bcs.append(bc(None, "environment", None,
    "The psutil dependency was removed (1.0). parallel_map and the functions that use it (transpile, PassManager.run) choose a different "
    "default process count; set num_processes, QISKIT_NUM_PROCS or num_processes in the user config to control it.",
    "Set num_processes explicitly where the old process count mattered; drop psutil from the client's requirements if it was only transitive.",
    [NOTES + "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml", "0.24.0:requirements.txt"]))

bcs.append(bc(None, "environment", None,
    "Minimum rustworkx: 0.13 from 0.25 and 0.14 from 1.0 (requirements.txt at 1.0.2 says rustworkx>=0.14.0; 0.24.0 requirements said >=0.12.0).",
    "Upgrade rustworkx to 0.14 or newer in the client environment.",
    [NOTES + "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", NOTES + "0.25/token-swapper-rustworkx-9e02c0ab67a59fe8.yaml",
     "1.0.2:requirements.txt:1"]))

bcs.append(bc(None, "environment", None,
    "The optional 'toqm' setuptools extra (pip install qiskit-terra[toqm]) was removed (0.45). Verified: setup.py at 0.24.0 defines toqm_requirements "
    "and the toqm extra; 1.0.2 setup.py has neither.",
    "Install qiskit-toqm directly if the TOQM transpiler plugin is needed.",
    [NOTES + "0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml", "0.24.0:setup.py:57"]))

bcs.append(bc(None, "environment", None,
    "plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout need the graphviz package installed (0.45). The sources give "
    "no pip requirement for it in 1.0.2 manifests; it is an external dependency.",
    "Install graphviz (system package and Python bindings as the client requires) before calling these functions.",
    [NOTES + "0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"]))

# ---- write -----------------------------------------------------------------------
bcs = [b for b in bcs if b]
out = {"breaking_changes": []}
for i, b in enumerate(bcs):
    b = dict(b)
    out["breaking_changes"].append({"Id": i, **b})
path = os.path.join(WORK, "bc_final_list.json")
with open(path, "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(f"wrote {len(bcs)} BCs to {path}")
