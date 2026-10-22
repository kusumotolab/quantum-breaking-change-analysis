"""Author the qiskit 0.23.2 -> 1.3.2 breaking-change candidate list.

Run with: python -I build_bc.py
Writes bc_candidate_list.json and bc_final_list.json into WORK_DIR.
Every entry below was checked against the library clone at both tags
(see the Reference fields); the fake_provider and gate-class target lists
are generated from the verified name lists in scratch/.
"""
import json
import os

WORK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH = os.path.join(WORK_DIR, "scratch")

NOTES = "releasenotes/notes"


def T(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        # Every member target carries the flag (the transformer requires it). Untraced
        # receivers are a candidate for every member except constructors; the precision
        # pass in locatorN decides which of them keep the '?'.
        if uncertain is None:
            uncertain = member != "__init__"
        t["uncertain"] = uncertain
    return t


def CO(kind, targets, argFilters=None):
    co = {"type": kind}
    if kind not in ("config", "environment"):
        co["targets"] = targets
    if argFilters:
        co["argFilters"] = argFilters
    return co


def read_names(path):
    with open(os.path.join(SCRATCH, path), encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip()]


GATES = [
    "DCXGate", "ECRGate", "HGate", "IGate", "iSwapGate", "SGate", "SdgGate",
    "SwapGate", "SXGate", "SXdgGate", "TGate", "TdgGate", "XGate", "RCCXGate",
    "RC3XGate", "YGate", "ZGate", "CHGate", "CSGate", "CSdgGate", "CSwapGate",
    "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate", "C4XGate", "CYGate",
    "CZGate",
]
SINGLETON_MEMBERS = ["label", "duration", "unit", "condition"]

entries = []


def add(description, bc_type, changed, adaptation, refs, require_flag=False, require_info=""):
    entries.append({
        "Id": len(entries),
        "BC_description": description,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": changed,
        "Adaptation_method": adaptation,
        "RequireInfoFlag": require_flag,
        "RequireInfo": require_info,
    })


# ---- Removed top-level APIs and modules ------------------------------------

add(
    "qiskit.execute (re-exported from qiskit.execute_function) was removed in 1.0. "
    "At 0.23.2 qiskit/__init__.py imports execute and qiskit/execute_function.py exists; "
    "at 1.3.2 neither exists.",
    "method_removal",
    CO("reference", [T("qiskit.execute"), T("qiskit.execute_function")]),
    "Before: from qiskit import execute; job = execute(circuit, backend) "
    "After: from qiskit import transpile; new_circuit = transpile(circuit, backend); "
    "job = backend.run(new_circuit)",
    [f"{NOTES}/1.0/remove-execute-699e9aca1662c174.yaml (1.0)",
     "qiskit/__init__.py @0.23.2 imports execute; absent @1.3.2",
     "qiskit/execute_function.py @0.23.2; absent @1.3.2"],
)

add(
    "qiskit.BasicAer and the qiskit.providers.basicaer module were removed in 1.0 "
    "(deprecated in 0.46). Replaced by qiskit.providers.basic_provider and quantum_info.",
    "alias_removal",
    CO("reference", [T("qiskit.BasicAer"), T("qiskit.providers.basicaer")]),
    "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator') "
    "After: from qiskit.providers.basic_provider import BasicSimulator; backend = BasicSimulator(). "
    "Before: BasicAer.get_backend('statevector_simulator') ... get_statevector() "
    "After: from qiskit.quantum_info import Statevector; Statevector(qc). "
    "Before: BasicAer.get_backend('unitary_simulator') "
    "After: from qiskit.quantum_info import Operator; Operator(qc).data",
    [f"{NOTES}/1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml (1.0)",
     "qiskit/__init__.py:90 @0.23.2 imports BasicAer",
     "qiskit/providers/basicaer/__init__.py @0.23.2; absent @1.3.2"],
)

add(
    "qiskit.Aer (the AerWrapper in qiskit/__init__.py at 0.23.2) was removed in 1.0 "
    "following its 0.46 deprecation; qiskit-aer provides the drop-in replacement.",
    "alias_removal",
    CO("reference", [T("qiskit.Aer")]),
    "Before: from qiskit import Aer "
    "After: from qiskit_aer import Aer",
    [f"{NOTES}/1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (1.0)",
     "qiskit/__init__.py:106 AerWrapper @0.23.2; no Aer name in qiskit/__init__.py @1.3.2"],
)

add(
    "The qiskit.test module was removed in 1.0 (no longer public). It held QiskitTestCase "
    "and the qiskit.test.mock import path; no replacement is provided.",
    "alias_removal",
    CO("reference", [T("qiskit.test")]),
    "Before: from qiskit.test import QiskitTestCase; from qiskit.test.mock import FakeBackend "
    "After: no Qiskit replacement for QiskitTestCase (keep the helpers in the client's own test "
    "harness); for mock backends use qiskit.providers.fake_provider.GenericBackendV2",
    [f"{NOTES}/1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml (1.0)",
     "qiskit/test/__init__.py @0.23.2; absent @1.3.2"],
)

add(
    "The qiskit.tools package was removed in 1.0 (deprecated in 0.46). Only "
    "tools.parallel_map survives, moved to qiskit.utils.parallel_map; tools.visualization, "
    "tools.jupyter, tools.monitor and tools.events were removed.",
    "alias_removal",
    CO("reference", [T("qiskit.tools")]),
    "Before: from qiskit.tools import parallel_map; from qiskit.tools.visualization import ... "
    "After: from qiskit.utils import parallel_map; from qiskit.visualization import ...; "
    "jupyter/monitor widgets: qiskit_ibm_provider",
    [f"{NOTES}/1.0/remove-tools-2d13fc5ec1f45336.yaml (1.0)",
     "qiskit/tools/__init__.py @0.23.2; absent @1.3.2",
     "qiskit/utils/parallel.py:121 parallel_map @1.3.2"],
)

add(
    "The qiskit.extensions module was removed in 1.0 after its 0.46 deprecation. The "
    "operations it held (UnitaryGate, Initialize, Isometry, UCGate, ...) are in qiskit.circuit.library.",
    "alias_removal",
    CO("reference", [T("qiskit.extensions")]),
    "Before: from qiskit.extensions import UnitaryGate, Initialize, Isometry "
    "After: from qiskit.circuit.library import UnitaryGate, Initialize, Isometry",
    [f"{NOTES}/1.0/remove-extensions-ce520ba419c93c58.yaml (1.0)",
     "qiskit/extensions/__init__.py @0.23.2; absent @1.3.2"],
)

add(
    "Five deprecated duplicate QuantumCircuit methods were removed in 1.0: cnot, toffoli, "
    "fredkin, mct and i.",
    "method_removal",
    CO("reference", [T("qiskit.circuit.QuantumCircuit", m) for m in
                     ["cnot", "toffoli", "fredkin", "mct", "i"]]),
    "Before: qc.cnot(0, 1); qc.toffoli(0, 1, 2); qc.fredkin(0, 1, 2); qc.mct([0, 1], 2); qc.i(0) "
    "After: qc.cx(0, 1); qc.ccx(0, 1, 2); qc.cswap(0, 1, 2); qc.mcx([0, 1], 2); qc.id(0)",
    [f"{NOTES}/1.0/remove-extensions-ce520ba419c93c58.yaml (1.0)",
     "circuit/quantumcircuit.py @0.23.2 defines cnot/toffoli/fredkin/mct/i; none @1.3.2"],
)

add(
    "Ten QuantumCircuit methods attached by qiskit.extensions were removed in 1.0: snapshot, squ, "
    "diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. They are no longer attributes of "
    "QuantumCircuit at 1.3.2.",
    "method_removal",
    CO("reference", [T("qiskit.circuit.QuantumCircuit", m) for m in
                     ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso",
                      "uc", "ucrx", "ucry", "ucrz"]]),
    "Before: qc.isometry(vec, 0, 1) / qc.ucrx(angles, [0], 1) "
    "After: qc.append(Isometry(vec, 2, 0), ...) / qc.append(UCRXGate(angles), [0, 1]) "
    "(append the qiskit.circuit.library instruction; snapshot -> Aer save instructions)",
    [f"{NOTES}/1.0/remove-extensions-ce520ba419c93c58.yaml (1.0)",
     "extensions/quantum_initializer/*.py and extensions/*.py @0.23.2 define the methods; "
     "no QuantumCircuit attribute with these names @1.3.2"],
)

add(
    "QuantumCircuit.bind_parameters was removed in 1.0 after its 0.45 deprecation.",
    "method_removal",
    CO("reference", [T("qiskit.circuit.QuantumCircuit", "bind_parameters")]),
    "Before: qc.bind_parameters(values) After: qc.assign_parameters(values)",
    [f"{NOTES}/1.0/remove-bind-parameters-13da38072c28a881.yaml (1.0)",
     "circuit/quantumcircuit.py @0.23.2 defines bind_parameters; none @1.3.2"],
)

add(
    "The OpenQASM 2 .qasm() methods were removed in 1.0: QuantumCircuit.qasm, Instruction.qasm, "
    "and QuantumRegister.qasm / ClassicalRegister.qasm (internal exporter helpers).",
    "method_removal",
    CO("reference", [T("qiskit.circuit.QuantumCircuit", "qasm"),
                     T("qiskit.circuit.Instruction", "qasm"),
                     T("qiskit.circuit.QuantumRegister", "qasm"),
                     T("qiskit.circuit.ClassicalRegister", "qasm")]),
    "Before: qc.qasm() After: from qiskit import qasm2; qasm2.dumps(qc)",
    [f"{NOTES}/1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml (1.0)",
     f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0)",
     "circuit/instruction.py:450, quantumregister.py:66, classicalregister.py:66 @0.23.2; "
     "removed @1.3.2"],
)

add(
    "Register.name_format was removed in 1.0 (deprecated 0.40). Register names are no longer "
    "restricted by a regular expression.",
    "field_removal",
    CO("read", [T("qiskit.circuit.register.Register", "name_format"),
                T("qiskit.circuit.QuantumRegister", "name_format"),
                T("qiskit.circuit.ClassicalRegister", "name_format")]),
    "Before: QuantumRegister.name_format.validate(...) After: remove the access; no replacement needed",
    [f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0)",
     "circuit/register.py:48 name_format @0.23.2; absent @1.3.2"],
)

add(
    "Bit.register and Bit.index properties were removed in 1.0 (deprecated 0.25). Bits no longer "
    "know their registers; the location is found through the circuit.",
    "field_removal",
    CO("read", [T("qiskit.circuit.Qubit", "register"), T("qiskit.circuit.Qubit", "index"),
                T("qiskit.circuit.Clbit", "register"), T("qiskit.circuit.Clbit", "index"),
                T("qiskit.circuit.bit.Bit", "register"), T("qiskit.circuit.bit.Bit", "index")]),
    "Before: qubit.register / qubit.index After: loc = qc.find_bit(qubit); loc.registers / loc.index",
    [f"{NOTES}/1.0/fixes_10744-83e5f33f5db74a22.yaml (1.0)",
     "circuit/bit.py:56,72 @0.23.2; no register/index property in circuit/bit.py @1.3.2; "
     "QuantumCircuit.find_bit circuit/quantumcircuit.py:3121 @1.3.2"],
)

add(
    "QuantumCircuit.header and QuantumCircuit.extension_lib data attributes were removed in 1.0 "
    "(deprecated 0.45); they were internal to the OpenQASM 2 exporter.",
    "field_removal",
    CO("read", [T("qiskit.circuit.QuantumCircuit", "header"),
                T("qiskit.circuit.QuantumCircuit", "extension_lib")]),
    "Before: qc.header / qc.extension_lib After: no replacement; use qiskit.qasm2.dumps(qc)",
    [f"{NOTES}/1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml (1.0)",
     "circuit/quantumcircuit.py:1653 self.header @0.23.2; no self.header/extension_lib @1.3.2"],
)

add(
    "IntegerComparator.num_ancilla_qubits property was removed in 1.0 (deprecated 0.23). "
    "The class no longer defines or inherits it.",
    "field_removal",
    CO("read", [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits"),
                T("qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator",
                  "num_ancilla_qubits")]),
    "Before: cmp.num_ancilla_qubits After: cmp.num_ancillas (name per the release note; "
    "the property was not located in the 1.3.2 source)",
    [f"{NOTES}/1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml (1.0)",
     "circuit/library/arithmetic/integer_comparator.py:104 @0.23.2; not defined in the class or "
     "BlueprintCircuit @1.3.2"],
    require_flag=True,
    require_info="Replacement attribute name taken from the release note ('num_ancilla'); "
                 "confirm the exact name on IntegerComparator at 1.3.2.",
)

add(
    "DAGDepNode.condition property was removed in 0.24 (deprecated 0.18). It was read and "
    "written for op nodes.",
    "field_removal",
    CO("read", [T("qiskit.dagcircuit.DAGDepNode", "condition"),
                T("qiskit.dagcircuit.dagdepnode.DAGDepNode", "condition")]),
    "Before: node.condition After: node.op.condition for DAGDepNode op nodes",
    [f"{NOTES}/0.24/6110-709f6fa891bdb26b.yaml (0.24)",
     "dagcircuit/dagdepnode.py:103,117 condition property @0.23.2; no def condition @1.3.2"],
)

add(
    "CouplingMap.subgraph was removed in 0.45 (deprecated 0.20); CouplingMap.reduce replaces it.",
    "method_removal",
    CO("reference", [T("qiskit.transpiler.CouplingMap", "subgraph"),
                     T("qiskit.transpiler.coupling.CouplingMap", "subgraph")]),
    "Before: cmap.subgraph(nodes) After: cmap.reduce(nodes)",
    [f"{NOTES}/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (0.45)",
     "transpiler/coupling.py @0.23.2 defines subgraph; no subgraph @1.3.2; "
     "reduce @1.3.2 coupling.py:254"],
)

add(
    "PauliTable and StabilizerTable classes were removed in 0.45 (deprecated 0.43). "
    "PauliList replaces PauliTable; the note gives no replacement for StabilizerTable.",
    "class_removal",
    CO("reference", [T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable"),
                     T("qiskit.quantum_info.operators.PauliTable"),
                     T("qiskit.quantum_info.operators.StabilizerTable"),
                     T("qiskit.quantum_info.operators.symplectic.PauliTable"),
                     T("qiskit.quantum_info.operators.symplectic.StabilizerTable")]),
    "Before: PauliTable.from_labels(labels) After: PauliList.from_labels(labels) "
    "(StabilizerTable: no replacement given in the release note)",
    [f"{NOTES}/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml (0.45)",
     "quantum_info/__init__.py:126 exports PauliTable/StabilizerTable @0.23.2; absent @1.3.2"],
    require_flag=True,
    require_info="No replacement for StabilizerTable is given in the sources; the fix depends on "
                 "how the client used it.",
)

add(
    "random_pauli_table and random_stabilizer_table were removed in 0.45 (deprecated 0.22/0.23).",
    "method_removal",
    CO("reference", [T("qiskit.quantum_info.random_pauli_table"),
                     T("qiskit.quantum_info.random_stabilizer_table")]),
    "Before: random_pauli_table(n, size) After: random_pauli_list(n, size)",
    [f"{NOTES}/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (0.45)",
     f"{NOTES}/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml (0.45)",
     "quantum_info/operators/symplectic/random.py:83,111 @0.23.2; absent @1.3.2"],
)

add(
    "pauli_basis no longer accepts the pauli_list argument (removed in 0.45); it returns a "
    "PauliList.",
    "optional_param_removal",
    CO("call", [T("qiskit.quantum_info.pauli_basis")]),
    "Before: pauli_basis(n, pauli_list=True) After: pauli_basis(n)",
    [f"{NOTES}/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (0.45)",
     "quantum_info/operators/symplectic/pauli_utils.py:20 @0.23.2 pauli_basis(num_qubits, weight, "
     "pauli_list); @1.3.2 pauli_basis(num_qubits, weight)"],
)

add(
    "Pauli.__init__ lost its x, z and label arguments (removed in 0.45). The 1.3.2 signature is "
    "Pauli(data).",
    "optional_param_removal",
    CO("call", [T("qiskit.quantum_info.Pauli", "__init__"),
                T("qiskit.quantum_info.operators.Pauli", "__init__"),
                T("qiskit.quantum_info.operators.symplectic.Pauli", "__init__")]),
    "Before: Pauli(z, x) / Pauli(label='XYZ') After: Pauli((z, x)) / Pauli('XYZ')",
    [f"{NOTES}/0.45/remove_8070-09b64e3a2aca1c2d.yaml (0.45)",
     "quantum_info/operators/symplectic/pauli.py:153 __init__(data, x, *, z, label) @0.23.2; "
     "__init__(data) @1.3.2:164"],
)

add(
    "Importing from qiskit.quantum_info.operators.pauli was disallowed in 0.45 (deprecated 0.21); "
    "import from qiskit.quantum_info.",
    "alias_removal",
    CO("reference", [T("qiskit.quantum_info.operators.pauli")]),
    "Before: from qiskit.quantum_info.operators.pauli import Pauli "
    "After: from qiskit.quantum_info import Pauli",
    [f"{NOTES}/0.45/remove_8070-09b64e3a2aca1c2d.yaml (0.45)",
     "quantum_info/operators/pauli.py @0.23.2; absent @1.3.2"],
)

PLOT_STATE = ["plot_state_hinton", "plot_bloch_multivector", "plot_state_city",
              "plot_state_paulivec", "plot_state_qsphere"]
add(
    "The rho argument of the five plot_state_* / plot_bloch_multivector visualizations was removed "
    "in 0.45; state replaces it. In 0.23.2 rho was a keyword-only argument of each function.",
    "optional_param_removal",
    CO("call", [T(f"qiskit.visualization.{f}") for f in PLOT_STATE],
       argFilters={"keywords": ["rho"]}),
    "Before: plot_state_hinton(rho=dm) After: plot_state_hinton(dm) (state argument)",
    [f"{NOTES}/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml (0.45)",
     "visualization/state_visualization.py @0.23.2: rho=None keyword-only in each signature; "
     "no rho parameter @1.3.2"],
)

add(
    "qiskit.scheduler.utils was removed in 0.45 (deprecated 0.20). format_meas_map, measure and "
    "measure_all moved to qiskit.pulse.",
    "alias_removal",
    CO("reference", [T("qiskit.scheduler.utils")]),
    "Before: from qiskit.scheduler.utils import measure_all "
    "After: from qiskit.pulse.macros import measure_all (measure: qiskit.pulse.macros.measure; "
    "format_meas_map: qiskit.pulse.utils.format_meas_map)",
    [f"{NOTES}/0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml (0.45)",
     "scheduler/utils.py @0.23.2; absent @1.3.2 (scheduler/__init__ keeps schedule_circuit)",
     "pulse/macros.py:29,214 and pulse/utils.py:24 @1.3.2"],
)

add(
    "The qiskit.util package was removed in 0.25 (deprecated 0.17); qiskit.utils replaces it.",
    "alias_removal",
    CO("reference", [T("qiskit.util")]),
    "Before: from qiskit.util import ... After: from qiskit.utils import ...",
    [f"{NOTES}/0.25/remove-util-3cd9eae2efc95176.yaml (0.25)",
     "qiskit/util.py @0.23.2; absent @1.3.2"],
)

add(
    "The legacy quantum-execution utilities of qiskit.utils were removed in 1.0 (deprecated 0.44/0.46): "
    "QuantumInstance and the modules quantum_instance, backend_utils, mitigation, "
    "measurement_error_mitigation and run_circuits.",
    "alias_removal",
    CO("reference", [T("qiskit.utils.QuantumInstance"), T("qiskit.utils.quantum_instance"),
                     T("qiskit.utils.backend_utils"), T("qiskit.utils.mitigation"),
                     T("qiskit.utils.measurement_error_mitigation"),
                     T("qiskit.utils.run_circuits")]),
    "Before: QuantumInstance(backend) with execute-style runs After: primitives "
    "(qiskit.primitives.Sampler / Estimator, or BackendSampler(backend)); migration guide "
    "https://qisk.it/qi_migration",
    [f"{NOTES}/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0)",
     "utils/quantum_instance.py, backend_utils.py, mitigation/, measurement_error_mitigation.py, "
     "run_circuits.py @0.23.2; absent @1.3.2"],
)

add(
    "Algorithm utilities in qiskit.utils were removed in 1.0: arithmetic, circuit_utils, "
    "entangler_map, name_unnamed_args, validation and algorithm_globals (moved to qiskit_algorithms).",
    "alias_removal",
    CO("reference", [T("qiskit.utils.arithmetic"), T("qiskit.utils.circuit_utils"),
                     T("qiskit.utils.entangler_map"), T("qiskit.utils.name_unnamed_args"),
                     T("qiskit.utils.validation"), T("qiskit.utils.algorithm_globals")]),
    "Before: from qiskit.utils import algorithm_globals After: from qiskit_algorithms.utils import "
    "algorithm_globals (qiskit_algorithms package)",
    [f"{NOTES}/1.0/remove-algorithm-utils-707648b69af439dc.yaml (1.0)",
     "utils/arithmetic.py, circuit_utils.py, entangler_map.py, name_unnamed_args.py, validation.py, "
     "algorithm_globals.py @0.23.2; absent @1.3.2"],
)

add(
    "The qiskit.algorithms module was removed in 1.0 (deprecated 0.44). Its primitive-based "
    "algorithms are in the standalone qiskit_algorithms package.",
    "alias_removal",
    CO("reference", [T("qiskit.algorithms")]),
    "Before: from qiskit.algorithms import VQE After: from qiskit_algorithms import VQE "
    "(qiskit-algorithms package)",
    [f"{NOTES}/1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml (1.0)",
     "algorithms/__init__.py @0.23.2; absent @1.3.2"],
)

add(
    "The qiskit.opflow module was removed in 1.0 (deprecated 0.44). The release note links an "
    "Opflow migration guide.",
    "alias_removal",
    CO("reference", [T("qiskit.opflow")]),
    "Opflow classes -> primitives per the Opflow migration guide (https://qisk.it/opflow_migration)",
    [f"{NOTES}/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0)",
     "opflow/__init__.py @0.23.2; absent @1.3.2"],
    require_flag=True,
    require_info="The per-class mapping lives in the linked Opflow migration guide, which was not "
                 "fetched here; the adaptation depends on which Opflow classes the client uses.",
)

add(
    "qiskit.quantum_info.synthesis was removed in 1.0 (deprecated 0.46). Its decomposers moved to "
    "qiskit.synthesis; decompose_clifford and decompose_cnotdihedral were removed earlier.",
    "alias_removal",
    CO("reference", [T("qiskit.quantum_info.synthesis")]),
    "Before: from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer "
    "After: from qiskit.synthesis.one_qubit import OneQubitEulerDecomposer "
    "(TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose: qiskit.synthesis.two_qubit)",
    [f"{NOTES}/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml (1.0)",
     "quantum_info/synthesis/__init__.py @0.23.2; absent @1.3.2; synthesis/one_qubit and "
     "synthesis/two_qubit @1.3.2"],
)

add(
    "quantum_info.decompose_clifford was removed in 1.0 (deprecated 0.40); synth_clifford_full replaces it.",
    "method_removal",
    CO("reference", [T("qiskit.quantum_info.decompose_clifford")]),
    "Before: decompose_clifford(cliff) After: from qiskit.synthesis import synth_clifford_full; "
    "synth_clifford_full(cliff)",
    [f"{NOTES}/1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml (1.0)",
     "quantum_info/__init__.py:121,162 export decompose_clifford @0.23.2; not exported @1.3.2"],
)

add(
    "qiskit.transpiler.synthesis was removed in 1.0 (deprecated 0.46): aqc moved to "
    "qiskit.synthesis.unitary.aqc, graysynth to synth_cnot_phase_aam and cnot_synth to "
    "synth_cnot_count_full_pmh.",
    "alias_removal",
    CO("reference", [T("qiskit.transpiler.synthesis")]),
    "Before: from qiskit.transpiler.synthesis.graysynth import cnot_synth "
    "After: from qiskit.synthesis import synth_cnot_count_full_pmh",
    [f"{NOTES}/1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml (1.0)",
     "transpiler/synthesis/graysynth.py:27 cnot_synth @0.23.2; absent @1.3.2; "
     "synthesis/linear/cnot_synth.py:27, synthesis/linear_phase/cnot_phase_synth.py:27 @1.3.2"],
)

add(
    "The legacy OpenQASM 2 parser package qiskit.qasm was removed in 1.0 (deprecated 0.46) in favour "
    "of qiskit.qasm2. Only data files remain under qiskit/qasm at 1.3.2.",
    "alias_removal",
    CO("reference", [T("qiskit.qasm")]),
    "Before: from qiskit.qasm import Qasm; Qasm(filename=p).parse() "
    "After: from qiskit import qasm2; qasm2.load(p) (or QuantumCircuit.from_qasm_file(p))",
    [f"{NOTES}/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0)",
     "qiskit/qasm/__init__.py (exports Qasm, QasmError) @0.23.2; no __init__.py @1.3.2 "
     "(qiskit/qasm/libs data only)"],
)

add(
    "qiskit.converters.ast_to_dag was removed in 1.0 with the legacy OpenQASM 2 parser.",
    "method_removal",
    CO("reference", [T("qiskit.converters.ast_to_dag")]),
    "Before: ast_to_dag(ast) After: circuit_to_dag(QuantumCircuit.from_qasm_str(src))",
    [f"{NOTES}/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0)",
     "converters/ast_to_dag.py @0.23.2; absent @1.3.2"],
)

add(
    "qiskit.circuit.qpy_serialization was removed in 1.0 (deprecated 0.40); qiskit.qpy is the module.",
    "alias_removal",
    CO("reference", [T("qiskit.circuit.qpy_serialization")]),
    "Before: from qiskit.circuit.qpy_serialization import dump "
    "After: from qiskit.qpy import dump",
    [f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0)",
     "circuit/qpy_serialization.py @0.23.2; absent @1.3.2"],
)

add(
    "qiskit.visualization.qcstyle was removed in 1.0 (deprecated 0.39); "
    "qiskit.visualization.circuit.qcstyle replaces it.",
    "alias_removal",
    CO("reference", [T("qiskit.visualization.qcstyle")]),
    "Before: from qiskit.visualization.qcstyle import ... "
    "After: from qiskit.visualization.circuit.qcstyle import ...",
    [f"{NOTES}/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (1.0)",
     "visualization/qcstyle.py @0.23.2; absent @1.3.2"],
)

add(
    "The transpiler.passes.scheduling.calibration_creators and rzx_templates import paths were "
    "removed in 1.0; the passes and rzx_templates are importable from qiskit.transpiler.passes.",
    "alias_removal",
    CO("reference", [T("qiskit.transpiler.passes.scheduling.calibration_creators"),
                     T("qiskit.transpiler.passes.scheduling.rzx_templates")]),
    "Before: from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder "
    "After: from qiskit.transpiler.passes import RZXCalibrationBuilder",
    [f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0)",
     "transpiler/passes/scheduling/calibration_creators.py, rzx_templates.py @0.23.2; absent @1.3.2"],
)

add(
    "The Unroller transpiler pass was removed in 1.0 (deprecated 0.45).",
    "class_removal",
    CO("reference", [T("qiskit.transpiler.passes.Unroller"),
                     T("qiskit.transpiler.passes.basis.Unroller")]),
    "Before: PassManager([Unroller(basis_gates)]) After: PassManager([UnrollCustomDefinitions("
    "std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) with "
    "std_eqlib = qiskit.circuit.library.standard_gates.equivalence_library.StandardEquivalenceLibrary",
    [f"{NOTES}/1.0/remove-deprecated-unroller-4693330708c681e0.yaml (1.0)",
     "transpiler/passes/basis/unroller.py @0.23.2; absent @1.3.2"],
)

add(
    "The LinearFunctionsSynthesis pass was removed in 1.0 (deprecated 0.40); it wrapped HighLevelSynthesis.",
    "class_removal",
    CO("reference", [T("qiskit.transpiler.passes.LinearFunctionsSynthesis"),
                     T("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis")]),
    "Before: PassManager([LinearFunctionsSynthesis()]) After: PassManager([HighLevelSynthesis()])",
    [f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0)",
     "transpiler/passes/synthesis/linear_functions_synthesis.py @0.23.2; not exported @1.3.2"],
)

add(
    "The CXDirection and CheckCXDirection passes were removed in 0.45 (deprecated 0.37).",
    "class_removal",
    CO("reference", [T("qiskit.transpiler.passes.CXDirection"),
                     T("qiskit.transpiler.passes.CheckCXDirection"),
                     T("qiskit.transpiler.passes.utils.CXDirection"),
                     T("qiskit.transpiler.passes.utils.CheckCXDirection")]),
    "Before: CXDirection(coupling_map) After: GateDirection(coupling_map); "
    "CheckCXDirection -> CheckGateDirection",
    [f"{NOTES}/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45)",
     "transpiler/passes/utils/cx_direction.py, check_cx_direction.py @0.23.2; "
     "gate_direction.py, check_gate_direction.py @1.3.2"],
)

add(
    "The BIPMapping routing pass was removed in 0.45 (deprecated 0.43); it moved to the external "
    "qiskit-bip-mapper plugin.",
    "class_removal",
    CO("reference", [T("qiskit.transpiler.passes.BIPMapping"),
                     T("qiskit.transpiler.passes.routing.BIPMapping")]),
    "Before: BIPMapping(coupling_map) After: install qiskit-bip-mapper and use its plugin "
    "via transpile(..., routing_method='bip_mapper')",
    [f"{NOTES}/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml (0.45)",
     "transpiler/passes/routing/bip_mapping.py @0.23.2 (exported via passes/__init__.py:212); "
     "absent @1.3.2"],
)

add(
    "qiskit.pulse ParametricPulse and its base class were removed in 1.0 (deprecated 0.39); "
    "SymbolicPulse replaces them.",
    "class_removal",
    CO("reference", [T("qiskit.pulse.ParametricPulse"), T("qiskit.pulse.library.ParametricPulse")]),
    "Before: class MyPulse(ParametricPulse) After: class MyPulse(SymbolicPulse)",
    [f"{NOTES}/1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml (1.0)",
     "pulse/library/parametric_pulses.py @0.23.2; absent @1.3.2"],
)

add(
    "The pulse Call instruction was removed in 1.0 (deprecated 0.45); no alternative is provided.",
    "class_removal",
    CO("reference", [T("qiskit.pulse.Call"), T("qiskit.pulse.instructions.Call")]),
    "Before: pulse.call(...) / Call(...) instructions. After: no replacement instruction; "
    "build the schedule with pulse.call(schedule) on a Schedule object",
    [f"{NOTES}/1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml (1.0)",
     "pulse/instructions/call.py @0.23.2 (exported pulse/__init__.py:129); absent @1.3.2"],
)

add(
    "The discrete pulse library qiskit.pulse.library.discrete was removed in 1.0 (deprecated 0.46); "
    "every pulse has a SymbolicPulse counterpart.",
    "alias_removal",
    CO("reference", [T("qiskit.pulse.library.discrete")]),
    "Before: from qiskit.pulse.library.discrete import gaussian After: use the SymbolicPulse "
    "counterpart (see the 0.46 release notes)",
    [f"{NOTES}/1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml (1.0)",
     "pulse/library/discrete.py @0.23.2; absent @1.3.2"],
)

PULSE_BUILDER = ["cx", "u1", "u2", "u3", "x", "call_gate", "active_transpiler_settings",
                 "active_circuit_scheduler_settings", "transpiler_settings",
                 "circuit_scheduler_settings"]
add(
    "Circuit and gate helpers in pulse.builder were removed in 1.0 (deprecated 0.46): cx, u1, u2, "
    "u3, x, call_gate, and the transpiler/scheduler settings helpers. Circuits and gates can no "
    "longer be injected into a pulse builder context.",
    "method_removal",
    CO("reference", [T(f"qiskit.pulse.builder.{m}") for m in PULSE_BUILDER]),
    "Before: with pulse.build(backend) as s: pulse.builder.cx(0, 1) "
    "After: sched = schedule(qc_transpiled, backend); with pulse.build(backend) as s: "
    "pulse.call(sched); or backend.target['x'][(0,)].calibration",
    [f"{NOTES}/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (1.0)",
     "pulse/builder.py @0.23.2 (module-level defs at lines 1189-2690); none @1.3.2"],
)

add(
    "pulse.builder.build lost its default_transpiler_settings and default_circuit_scheduler_settings "
    "arguments in 1.0.",
    "optional_param_removal",
    CO("call", [T("qiskit.pulse.builder.build")]),
    "Before: pulse.build(backend, default_transpiler_settings=...) After: transpile/schedule the "
    "circuit explicitly and pass the Schedule to pulse.call",
    [f"{NOTES}/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (1.0)",
     "pulse/builder.py:559-560 @0.23.2; not in build @1.3.2"],
)

add(
    "ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0. "
    "Their Parameter objects did not propagate assignments correctly.",
    "method_removal",
    CO("reference", [T("qiskit.pulse.ScheduleBlock", "scoped_parameters"),
                     T("qiskit.pulse.ScheduleBlock", "search_parameters"),
                     T("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters"),
                     T("qiskit.pulse.schedule.ScheduleBlock", "search_parameters")]),
    "Before: block.scoped_parameters() After: block.parameters, and iterate block.references for "
    "per-subroutine parameters",
    [f"{NOTES}/1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml (1.0)",
     "pulse/schedule.py:1228 scoped_parameters, :1636 search_parameters @0.23.2; none @1.3.2"],
)

add(
    "The pulse visualization classes SchedStyle, PulseStyle, EventsOutputChannels, WaveformDrawer "
    "and ScheduleDrawer were removed in 1.0 (deprecated 0.40).",
    "class_removal",
    CO("reference", [T("qiskit.visualization.pulse.qcstyle.SchedStyle"),
                     T("qiskit.visualization.pulse.qcstyle.PulseStyle"),
                     T("qiskit.visualization.pulse.matplotlib.EventsOutputChannels"),
                     T("qiskit.visualization.pulse.matplotlib.WaveformDrawer"),
                     T("qiskit.visualization.pulse.matplotlib.ScheduleDrawer")]),
    "Before: WaveformDrawer(...) / ScheduleDrawer(...) After: qiskit.visualization.pulse_drawer(...)",
    [f"{NOTES}/1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml (1.0)",
     "visualization/pulse/matplotlib.py:50,284,384 and pulse/qcstyle.py:30,173 @0.23.2; "
     "absent @1.3.2"],
)

add(
    "The visualization.pulse.interpolation module (interp1d, step_wise) was removed in 1.0.",
    "alias_removal",
    CO("reference", [T("qiskit.visualization.pulse.interpolation")]),
    "Before: from qiskit.visualization.pulse.interpolation import step_wise "
    "After: use qiskit.visualization.pulse_drawer",
    [f"{NOTES}/1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml (1.0)",
     "visualization/pulse/interpolation.py @0.23.2; absent @1.3.2"],
)

add(
    "The runningpassmanager and fencedobjs modules were removed in 1.0 (deprecated 0.46) with the "
    "old pass-manager machinery (RunningPassManager, FencedObject, FencedPropertySet, FencedDAGCircuit).",
    "alias_removal",
    CO("reference", [T("qiskit.transpiler.runningpassmanager"), T("qiskit.transpiler.fencedobjs")]),
    "Before: from qiskit.transpiler.runningpassmanager import RunningPassManager "
    "After: subclass a pass manager via qiskit.passmanager (BasePassManager, FlowControllerLinear)",
    [f"{NOTES}/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0)",
     "transpiler/runningpassmanager.py, transpiler/fencedobjs.py @0.23.2; absent @1.3.2"],
)

add(
    "PassManager.append and PassManager.replace lost their max_iteration argument in 1.0. The "
    "keyword sugar pm.append(pass, condition=..., do_while=...) was also removed in favour of explicit "
    "flow controllers.",
    "optional_param_removal",
    CO("call", [T("qiskit.transpiler.PassManager", "append"),
                T("qiskit.transpiler.PassManager", "replace")]),
    "Before: pm.append(p, max_iteration=10) / pm.append(p, condition=cb) "
    "After: pm.append(DoWhileController(p, do_while=cb)) / pm.append(ConditionalController(p, condition=cb))",
    [f"{NOTES}/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0)",
     "transpiler/passmanager.py:49 append(max_iteration=None) @0.23.2"],
)

# ---- Removed fake backends ---------------------------------------------------

FAKE_REMOVED = read_names("fake_provider_removed.txt")
add(
    "The fake backend and provider classes in qiskit.providers.fake_provider were removed in 1.0 "
    "(deprecated 0.46). They moved to qiskit-ibm-runtime. Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, "
    "FakeBackend, FakePulseBackend, FakeQasmBackend and the Fake*V1 backends remain.",
    "class_removal",
    CO("reference", [T(f"qiskit.providers.fake_provider.{n}") for n in FAKE_REMOVED]),
    "Before: from qiskit.providers.fake_provider import FakeProvider; "
    "FakeProvider().get_backend('fake_ourense') "
    "After: from qiskit_ibm_runtime.fake_provider import FakeProvider (same call). "
    "Before: FakeBackend5QV2() After: GenericBackendV2(num_qubits=5) "
    "(generic properties; results differ, per the release note)",
    [f"{NOTES}/1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml (1.0)",
     f"{NOTES}/1.0/remove-configfake-c009f3d28b4fa12b.yaml (1.0)",
     "providers/fake_provider/__init__.py exports @0.23.2 vs @1.3.2 (name diff, "
     f"{len(FAKE_REMOVED)} names)"],
)

# ---- Keyword / argument removals with source-verified signatures ----------------

add(
    "compiler.assemble (and qiskit.assemble) lost the max_credits argument in 0.24; the option had "
    "no effect.",
    "optional_param_removal",
    CO("call", [T("qiskit.assemble"), T("qiskit.compiler.assemble")]),
    "Before: assemble(circuits, backend, max_credits=10) After: assemble(circuits, backend)",
    [f"{NOTES}/0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml (0.24)",
     "compiler/assembler.py:56 max_credits @0.23.2; not in the signature @1.3.2"],
)

add(
    "InstructionSet lost its circuit_cregs constructor argument in 0.25 (deprecated 0.19). "
    "Callers pass resource_requester instead.",
    "optional_param_removal",
    CO("call", [T("qiskit.circuit.InstructionSet", "__init__")]),
    "Before: InstructionSet(circuit_cregs=cregs) After: InstructionSet(resource_requester=callable)",
    [f"{NOTES}/0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml (0.25)",
     "circuit/instructionset.py:95 __init__(circuit_cregs, *, resource_requester) @0.23.2; "
     "__init__(*, resource_requester) @1.3.2"],
)

add(
    "qpy.dump no longer accepts the deprecated circuits= keyword (an alias of programs, deprecated "
    "in 0.37 and removed in 0.45).",
    None,
    CO("call", [T("qiskit.qpy.dump")], argFilters={"keywords": ["circuits"]}),
    "Before: qpy.dump(circuits=qc, file_obj=f) After: qpy.dump(programs=qc, file_obj=f)",
    [f"{NOTES}/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45)",
     "qpy/interface.py:75 @deprecate_arguments({'circuits': 'programs'}) @0.23.2; no alias @1.3.2"],
)

add(
    "qpy.dump gained a version argument (default 13 at 1.3.2) and the default payload format moved "
    "from QPY 6 at 0.23.2 through 8 (0.25), 11 (1.0) and 13 (1.3). Payloads without an explicit "
    "version cannot be read by older Qiskit releases.",
    "optional_param_addition",
    CO("call", [T("qiskit.qpy.dump")], argFilters={"omits": [{"name": "version", "position": 4}]}),
    "Before: qpy.dump(qc, f) After: qpy.dump(qc, f, version=<format your older readers accept>)",
    [f"{NOTES}/1.3/add-qpy-v13-3b22ae33045af6c1.yaml (1.3)",
     f"{NOTES}/1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml (1.0)",
     f"{NOTES}/0.25/qpy-layout-927ab34f2b47f4aa.yaml (0.25)",
     "qpy/interface.py:82 dump(programs, file_obj, metadata_serializer, use_symengine, version) "
     "@1.3.2; no version argument @0.23.2"],
)

add(
    "convert_to_target changed the default of add_delay from False to True in 1.0, so calls that "
    "omit it now add delay instructions to the target.",
    "default_value_change",
    CO("call", [T("qiskit.providers.backend_compat.convert_to_target")],
       argFilters={"omits": [{"name": "add_delay", "position": 4}]}),
    "Before: convert_to_target(config, props, defaults) After: convert_to_target(config, props, "
    "defaults, add_delay=False)",
    [f"{NOTES}/1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (1.0)",
     "providers/backend_compat.py:33 add_delay: bool = False @0.23.2; add_delay: bool = True @1.3.2:35"],
)

add(
    "convert_to_target gained filter_faulty (default True) in 1.0 and now removes faulty "
    "instructions and qubits by default.",
    "optional_param_addition",
    CO("call", [T("qiskit.providers.backend_compat.convert_to_target")]),
    "Before: convert_to_target(config, props, defaults) After: convert_to_target(config, props, "
    "defaults, filter_faulty=False)",
    [f"{NOTES}/1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (1.0)",
     "providers/backend_compat.py:35-41 filter_faulty: bool = True @1.3.2; absent @0.23.2"],
)

add(
    "transpile no longer broadcasts list-valued arguments over a list of circuits (removed in 0.25). "
    "Only the circuits argument may be a list; other arguments must be single values.",
    None,
    CO("call", [T("qiskit.transpile"), T("qiskit.compiler.transpile")]),
    "Before: transpile([qc] * 6, coupling_map=cmaps) "
    "After: [transpile(qc, coupling_map=cm) for cm in cmaps]",
    [f"{NOTES}/0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml (0.25)",
     "compiler/transpiler.py:326 arg_circuits_list only for circuits @1.3.2"],
    require_flag=True,
    require_info="The pattern cannot tell whether a non-circuit argument is a list; review each "
                 "transpile call that passes a list.",
)

add(
    "The default matplotlib circuit style changed: 'iqp' is the default in 1.3.2 (was the 'default' "
    "style at 0.23.2; the 0.45 release note names 'clifford' as the old default). Output differs for "
    "output='mpl' drawings that do not set a style.",
    None,
    CO("call", [T("qiskit.visualization.circuit_drawer"), T("qiskit.circuit.QuantumCircuit", "draw")]),
    "Before: qc.draw('mpl') After: qc.draw('mpl', style='clifford') to keep the previous look",
    [f"{NOTES}/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (1.0)",
     f"{NOTES}/0.45/change-mpl-default-55c19d84713f276c.yaml (0.45)",
     "visualization/circuit/circuit_visualization.py:102,114 docstrings @1.3.2 ('iqp' default); "
     "@0.23.2 documents 'default' style"],
    require_flag=True,
    require_info="Affects only matplotlib output with no explicit style; a user config file can "
                 "override the default. Decide per call.",
)

add(
    "QuantumCircuit.metadata no longer accepts None (0.24 made it always a dict; 1.0 removed the "
    "None setter path). Assigning None raises TypeError.",
    None,
    CO("write", [T("qiskit.circuit.QuantumCircuit", "metadata")]),
    "Before: qc.metadata = None After: qc.metadata = {}",
    [f"{NOTES}/0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml (0.24)",
     f"{NOTES}/1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0)",
     "circuit/quantumcircuit.py:464-469 accepts None @0.23.2; :1401-1405 raises TypeError @1.3.2"],
)

SINGLETON_TARGETS = [T(f"qiskit.circuit.library.{g}", m) for g in GATES for m in SINGLETON_MEMBERS]
SINGLETON_TARGETS += [T(f"qiskit.circuit.{c}", m) for c in ("Measure", "Reset")
                      for m in SINGLETON_MEMBERS]
add(
    "Standard-library gates are now singletons (0.45 for 29 gates, 1.0 for Measure and Reset). "
    "label, duration, unit and condition can no longer be set on the shared instance; setting them "
    "raises TypeError. Gates given these values at construction are mutable instances.",
    None,
    CO("write", SINGLETON_TARGETS),
    "Before: g = XGate(); g.label = 'x' After: g = XGate(label='x') or g = XGate().to_mutable(); "
    "g.label = 'x'. For condition: use g.c_if(...) on a mutable copy",
    [f"{NOTES}/0.45/singletons-83782de8bd062cbc.yaml (0.45)",
     f"{NOTES}/1.0/singletonize-instructions-78723f68cd0ac03f.yaml (1.0)",
     "circuit/singleton.py:31,72-73 (immutable singletons raise TypeError) @1.3.2",
     "circuit/instruction.py:423-432 label setter @1.3.2"],
)

# ---- Environment / dependency changes (not locatable) ----------------------

add(
    "Python 3.9 is the minimum supported version from 1.3 (3.8 dropped); 3.7 was dropped in 0.25.",
    None,
    CO("environment", []),
    "Upgrade the interpreter to Python >= 3.9 before installing qiskit 1.3.2",
    ["pyproject.toml:8 requires-python >=3.9 @1.3.2",
     f"{NOTES}/1.3/py3.9-min-now-c9781484a0eb288e.yaml (1.3)",
     f"{NOTES}/0.25/drop-python3.7-8689e1fa349a49df.yaml (0.25)",
     "setup.py python_requires >=3.7 @0.23.2"],
)

add(
    "symengine is a hard requirement at 1.3.2 (symengine>=0.11,<0.14, with no platform marker), "
    "and 1.0 removed the sympy fallback. 32-bit and s390x platforms must build symengine from source.",
    None,
    CO("environment", []),
    "Install symengine>=0.11,<0.14; on platforms without wheels, build symengine from source",
    [f"{NOTES}/1.0/platform-support-f7f693aaf5dec044.yaml (1.0)",
     f"{NOTES}/1.0/symengine_1-c907ed541eeb9a02.yaml (1.0)",
     "requirements.txt @1.3.2 (symengine>=0.11,<0.14); requirements.txt @0.23.2 "
     "(symengine>=0.9 with platform markers)"],
)

add(
    "rustworkx minimum rose from 0.12.0 (0.23.2) to 0.13.0 (0.25), 0.14.0 (1.0) and 0.15.0 (1.3.2).",
    None,
    CO("environment", []),
    "Install rustworkx>=0.15.0",
    [f"{NOTES}/0.25/token-swapper-rustworkx-9e02c0ab67a59fe8.yaml (0.25)",
     f"{NOTES}/1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml (1.0)",
     "requirements.txt @1.3.2 (rustworkx>=0.15.0); requirements.txt @0.23.2 (rustworkx>=0.12.0)"],
)

add(
    "psutil is no longer a dependency (removed in 1.0). parallel_map picks its process count "
    "differently; set num_processes or QISKIT_NUM_PROCS to keep the old count.",
    None,
    CO("environment", []),
    "No install action; set QISKIT_NUM_PROCS or pass num_processes to transpile/parallel_map if the "
    "process count matters",
    [f"{NOTES}/1.0/psutil-dependancy-removed-bf5366f516d92378.yaml (1.0)",
     "requirements.txt @0.23.2 psutil>=5; no psutil @1.3.2"],
)

add(
    "The gate-map, coupling-map, error-map and circuit-layout plotting functions require graphviz "
    "(added in 0.45) on top of their existing optional dependencies.",
    None,
    CO("environment", []),
    "Install graphviz (system package) for plot_gate_map, plot_coupling_map, plot_error_map and "
    "plot_circuit_layout",
    [f"{NOTES}/0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml (0.45)",
     "visualization/gate_map.py:954 @_optionals.HAS_GRAPHVIZ.require_in_call @1.3.2"],
)


# ---- Write -------------------------------------------------------------------

def write(path, items):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"breaking_changes": items}, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


if __name__ == "__main__":
    write(os.path.join(WORK_DIR, "bc_candidate_list.json"), entries)
    # Each entry was checked against both tags while it was written, so the refined
    # list is the candidate list; entries that still lack evidence carry RequireInfoFlag.
    write(os.path.join(WORK_DIR, "bc_final_list.json"), entries)
    print(len(entries), "entries")
