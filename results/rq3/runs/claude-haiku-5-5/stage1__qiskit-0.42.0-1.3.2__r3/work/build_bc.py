"""Build work/bc_final_list.json for qiskit 0.42.0 -> 1.3.2 (Stage 1).

Every entry was checked against the library clone (tags 0.23.2 and 1.3.2) and
the release notes named in its Reference. Entries marked RequireInfoFlag were
only partly confirmed; RequireInfo says what is missing.
"""
import json
import pathlib
import sys

WORK = pathlib.Path(sys.argv[1])
NOTES = (WORK / "all_notes_1.3.2.txt").read_text().split()


def note(prefix):
    """Path of a release note added since 0.23.2, found by basename prefix."""
    hits = [p for p in NOTES if p.rsplit("/", 1)[-1].startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f"note prefix {prefix!r} matched {hits}")
    return hits[0] + " (tag 1.3.2)"


def src(path, old=None, new=None):
    parts = []
    if old:
        parts.append(f"{path} @0.23.2 ({old})")
    if new:
        parts.append(f"{path} @1.3.2 ({new})")
    return "; ".join(parts) if parts else path


def m(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = bool(uncertain)
    return t


def co(kind, targets=None, **extra):
    d = {"type": kind}
    if targets is not None:
        d["targets"] = targets
    d.update(extra)
    return d


BCS = []


def add(bc_type, changed, description, adaptation, references,
        require=None):
    BCS.append({
        "Id": len(BCS),
        "Reference": references,
        "BC_description": description,
        "bc_type": bc_type,
        "Changed_object": changed,
        "Adaptation_method": adaptation,
        "RequireInfoFlag": require is not None,
        "RequireInfo": require or "",
    })


# ---------------------------------------------------------------- removed top-level API
add("method_removal",
    co("reference", [m("qiskit.execute"), m("qiskit.execute_function.execute")]),
    "qiskit.execute (and its module qiskit.execute_function) was removed in 1.0. At 0.23.2 "
    "qiskit/__init__.py imports execute from qiskit.execute_function; at 1.3.2 the top-level "
    "name and the module are gone.",
    "Before: job = execute(circuit, backend)\nAfter: new_circuit = transpile(circuit, backend); "
    "job = backend.run(new_circuit)  (or qiskit.primitives.BackendSampler(backend).run(circuit), "
    "per the release note).",
    [note("remove-execute-699e"),
     src("qiskit/__init__.py", "line 96 imports execute", "name absent"),
     src("qiskit/execute_function.py", "present", "file absent")])

add("alias_removal",
    co("reference", [m("qiskit.BasicAer"), m("qiskit.providers.basicaer")]),
    "qiskit.BasicAer and the qiskit.providers.basicaer package were removed (deprecated in 0.46). "
    "0.23.2 has qiskit/providers/basicaer; 1.3.2 has qiskit/providers/basic_provider instead.",
    "Before: from qiskit import BasicAer / from qiskit.providers.basicaer import ...\n"
    "After: from qiskit.providers.basic_provider import BasicProvider (instantiate it; no global "
    "instance). BasicAerProvider->BasicProvider, QasmSimulatorPy->BasicSimulator, "
    "UnitarySimulatorPy->quantum_info.Operator, StatevectorSimulatorPy->quantum_info.Statevector.",
    [note("refactor-basicaer-to-basicprovider"),
     src("qiskit/__init__.py", "line 90 imports BasicAer", "absent"),
     src("qiskit/providers/basic_provider", None, "BasicProvider, BasicSimulator classes present")])

add("alias_removal",
    co("reference", [m("qiskit.Aer")]),
    "qiskit.Aer (lazy alias for qiskit_aer.Aer, deprecated in 0.46) was removed.",
    "Before: from qiskit import Aer\nAfter: from qiskit_aer import Aer (drop-in per the release note).",
    [note("remove-aer-hooks"),
     src("qiskit/__init__.py", "AerWrapper / Aer defined", "absent")],
    require="The replacement lives in the external qiskit-aer package, which is not in this clone; "
            "its Aer export was not verified here.")

add("alias_removal",
    co("reference", [m("qiskit.IBMQ")]),
    "qiskit.IBMQ (lazy alias, deprecated in 0.40) was removed.",
    "Before: from qiskit import IBMQ\nAfter: migrate to the qiskit-ibm-provider package "
    "(external; the release note links its migration guide). No in-repo Before->After exists.",
    [note("remove-ibmq-4bb5"),
     src("qiskit/__init__.py", "IBMQ = IBMQWrapper()", "absent")],
    require="Replacement is an external package with its own namespace; no in-repo mapping. "
            "Repair depends on how the client uses IBMQ.")

add("alias_removal",
    co("import", [m("qiskit.test")]),
    "qiskit.test is no longer a public module (its import paths were removed; qiskit.test.mock "
    "was deprecated since 0.37 and removed in 1.0). Present at 0.23.2, absent at 1.3.2.",
    "No replacement in Qiskit. The release note says to keep equivalent helpers in the client's "
    "own test harness.",
    [note("remove-qiskit-test-8f3f"), note("remove-ibmq-4bb5"),
     src("qiskit/test", "present", "absent")],
    require="No in-repo replacement; the repair depends on what the client imports from qiskit.test.")

add("alias_removal",
    co("import", [m("qiskit.tools")]),
    "The qiskit.tools package was removed (deprecated in 0.46). Only parallel_map survived, now as "
    "qiskit.utils.parallel_map. qiskit.tools.visualization -> qiskit.visualization; "
    "qiskit.tools.jupyter, qiskit.tools.monitor and qiskit.tools.events have no in-repo replacement.",
    "Before: from qiskit.tools import parallel_map  /  from qiskit.tools.visualization import ...\n"
    "After: from qiskit.utils import parallel_map  /  from qiskit.visualization import ...",
    [note("remove-tools-2d13"), note("remove-ibmq-4bb5"),
     src("qiskit/tools", "present", "absent"),
     src("qiskit/utils/__init__.py", None, "exports parallel_map (line 73/87)")],
    require="The jupyter, monitor and events parts have no in-repo replacement (external "
            "qiskit-ibm-provider / tqdm per the release note).")

add("alias_removal",
    co("import", [m("qiskit.extensions")]),
    "The qiskit.extensions module was removed (1.0). Its operations moved to qiskit.circuit.library.",
    "Before: from qiskit.extensions import UnitaryGate, Initialize, ...\n"
    "After: from qiskit.circuit.library import UnitaryGate, Initialize, ... (names listed in the "
    "release note: DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, "
    "UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate). SingleQubitUnitary -> UnitaryGate; "
    "Snapshot has no replacement.",
    [note("remove-extensions-ce52"),
     src("qiskit/extensions/__init__.py", "present", "absent"),
     src("qiskit/circuit/library/__init__.py", None, "exports DiagonalGate, UnitaryGate")],
    require="Snapshot (Aer save instructions) has no in-repo replacement; the other mappings are "
            "from the release note and were not each re-read against the class signatures.")

add("method_removal",
    co("reference", [m("qiskit.circuit.QuantumCircuit", x, True) for x in
                     ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc",
                      "ucrx", "ucry", "ucrz"]]),
    "The QuantumCircuit methods attached by qiskit.extensions were removed: snapshot, squ, "
    "diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. At 0.23.2 they are set on "
    "QuantumCircuit in qiskit/extensions/...; at 1.3.2 none of them exist.",
    "Before: qc.isometry(...) / qc.diagonal(...) / qc.ucrx(...) ...\n"
    "After: qc.append(<library class>(...), qubits) with the class of the same name in "
    "qiskit.circuit.library (Isometry, DiagonalGate, UCRXGate, ...). qc.snapshot needs Aer save "
    "instructions (external).",
    [note("remove-extensions-ce52"),
     src("qiskit/extensions/quantum_initializer/isometry.py", "QuantumCircuit.iso / isometry = iso", "absent"),
     src("qiskit/extensions/simulator/snapshot.py", "QuantumCircuit.snapshot = snapshot", "absent")],
    require="Per-method argument mapping was not re-derived; snapshot has no in-repo replacement. "
            "Matches are receiver-traced only where the precision pass keeps '?'.")

add("method_removal",
    co("reference", [m("qiskit.circuit.QuantumCircuit", x, True) for x in
                     ["cnot", "toffoli", "fredkin", "mct", "i"]]),
    "Deprecated duplicate QuantumCircuit methods were removed: cnot, toffoli, fredkin, mct, i. "
    "All five are defs in qiskit/circuit/quantumcircuit.py at 0.23.2 and absent at 1.3.2.",
    "Before: qc.cnot(0, 1); qc.toffoli(0, 1, 2); qc.fredkin(0, 1, 2); qc.mct(...); qc.i(0)\n"
    "After: qc.cx(0, 1); qc.ccx(0, 1, 2); qc.cswap(0, 1, 2); qc.mcx(...); qc.id(0)",
    [note("remove-extensions-ce52"),
     src("qiskit/circuit/quantumcircuit.py", "def cnot/toffoli/fredkin/mct/i present", "absent")],
    require="The 'i' pattern is receiver-traced only (generic name); calls on untraced QuantumCircuit receivers are not reported.")

add("alias_removal",
    co("import", [m("qiskit.opflow")]),
    "The qiskit.opflow module was removed (deprecated in 0.44).",
    "No code mapping in the repo; the release note points to the Opflow Migration Guide "
    "(external).",
    [note("remove-opflow-qi-utils-3deb"), src("qiskit/opflow", "present", "absent")],
    require="Migration is to primitives per an external guide; no in-repo Before->After.")

add("alias_removal",
    co("import", [m("qiskit.algorithms")]),
    "The qiskit.algorithms module was removed (deprecated in 0.44); it moved to the standalone "
    "qiskit_algorithms package.",
    "Before: from qiskit.algorithms import ...\nAfter: from qiskit_algorithms import ... "
    "(external package).",
    [note("remove-qiskit-algorithms-a435"), src("qiskit/algorithms", "present", "absent")],
    require="Replacement is the external qiskit_algorithms package; its names were not checked here.")

add("alias_removal",
    co("import", [m("qiskit.utils.QuantumInstance"), m("qiskit.utils.backend_utils"),
                  m("qiskit.utils.mitigation"), m("qiskit.utils.measurement_error_mitigation"),
                  m("qiskit.utils.run_circuits")]),
    "QuantumInstance and the legacy execution utilities in qiskit.utils were removed (deprecated "
    "in 0.44). Verified absent at 1.3.2: quantum_instance.py, backend_utils.py, mitigation/, "
    "measurement_error_mitigation.py, run_circuits.py.",
    "No in-repo replacement; the release note says primitives supersede them.",
    [note("remove-opflow-qi-utils-3deb"),
     src("qiskit/utils/quantum_instance.py", "present", "absent")],
    require="Replacement is primitives (Estimator/Sampler) with the migration rewrite left to the client.")

add("alias_removal",
    co("import", [m("qiskit.utils.algorithm_globals"), m("qiskit.utils.arithmetic"),
                  m("qiskit.utils.circuit_utils"), m("qiskit.utils.entangler_map"),
                  m("qiskit.utils.validation")]),
    "The algorithm helper modules in qiskit.utils were removed: algorithm_globals, arithmetic, "
    "circuit_utils, entangler_map, validation (present at 0.23.2, absent at 1.3.2).",
    "Before: from qiskit.utils import algorithm_globals / arithmetic / ...\n"
    "After: from qiskit_algorithms.utils import ... (external qiskit_algorithms package).",
    [note("remove-algorithm-utils-7076"),
     src("qiskit/utils/algorithm_globals.py", "present", "absent")],
    require="Replacement lives in the external qiskit_algorithms package; not checked in this clone.")

add("alias_removal",
    co("import", [m("qiskit.util")]),
    "The qiskit.util import location was removed (deprecated since 0.17); use qiskit.utils.",
    "Before: from qiskit.util import ...\nAfter: from qiskit.utils import ...",
    [note("remove-util-3cd9"), src("qiskit/util.py", "present", "absent")])

add("alias_removal",
    co("import", [m("qiskit.scheduler.utils")]),
    "qiskit.scheduler.utils was removed; format_meas_map, measure and measure_all moved to "
    "qiskit.pulse.utils / qiskit.pulse.macros.",
    "Before: from qiskit.scheduler.utils import measure, measure_all, format_meas_map\n"
    "After: from qiskit.pulse.macros import measure, measure_all; from qiskit.pulse.utils import "
    "format_meas_map",
    [note("remove_0.15_qiskit_scheduler_utils-fab5"), note("remove_depreciated_0.15_code-ee5c"),
     src("qiskit/scheduler/utils.py", "present", "absent"),
     src("qiskit/pulse/utils.py", None, "def format_meas_map (line 24)")])

add("method_removal",
    co("reference", [m("qiskit.converters.ast_to_dag.ast_to_dag")]),
    "qiskit.converters.ast_to_dag (built on the removed legacy OpenQASM 2 parser) was removed in 1.0.",
    "Before: ast_to_dag(parsed_ast)\nAfter: QuantumCircuit.from_qasm_str / from_qasm_file, then "
    "qiskit.converters.circuit_to_dag(circuit).",
    [note("remove-legacy-qasm2-parser-53ad"), src("qiskit/converters/ast_to_dag.py", "present", "absent")])

add("class_removal",
    co("reference", [m("qiskit.qasm.Qasm"), m("qiskit.qasm.QasmError")]),
    "The legacy OpenQASM 2 parser exported from qiskit.qasm (Qasm, QasmError) was removed. "
    "qiskit/qasm now only holds the libs data directory.",
    "Before: from qiskit.qasm import Qasm\nAfter: from qiskit.qasm2 import load, loads (faster Rust "
    "parser; qiskit.qasm2 exists at 1.3.2).",
    [note("remove-legacy-qasm2-parser-53ad"),
     src("qiskit/qasm/__init__.py", "exports Qasm, QasmError", "only libs/ remains")])

add("method_removal",
    co("reference", [m("qiskit.circuit.QuantumCircuit", "qasm", True)]),
    "QuantumCircuit.qasm() (OpenQASM 2 string via the legacy exporter) was removed in 1.0.",
    "Before: qc.qasm()\nAfter: from qiskit import qasm2; qasm2.dumps(qc)",
    [note("remove-legacy-qasm2-parser-53ad"), src("qiskit/circuit/quantumcircuit.py", "def qasm present", "absent")])

add("method_removal",
    co("reference", [m("qiskit.circuit.Instruction", "qasm", True)]),
    "Instruction.qasm was removed (deprecated in 0.45).",
    "Before: instruction.qasm()\nAfter: qiskit.qasm2.dumps on a QuantumCircuit that contains the "
    "instruction.",
    [note("deprecate-circuit-qasm-e5bb"), src("qiskit/circuit/instruction.py", "def qasm present", "absent")])

add("method_removal",
    co("reference", [m("qiskit.circuit.QuantumRegister", "qasm"), m("qiskit.circuit.ClassicalRegister", "qasm")]),
    "QuantumRegister.qasm() and ClassicalRegister.qasm() were removed (1.0). They were internals of the "
    "legacy OpenQASM 2 exporter.",
    "Before: reg.qasm()\nAfter: export the whole circuit with qiskit.qasm2.dumps(qc).",
    [note("rollup-removals-ce83"),
     src("qiskit/circuit/quantumregister.py", "def qasm present", "absent"),
     src("qiskit/circuit/classicalregister.py", "def qasm present", "absent")])

add("field_removal",
    co("read", [m("qiskit.circuit.Register", "name_format"), m("qiskit.circuit.QuantumRegister", "name_format"),
                m("qiskit.circuit.ClassicalRegister", "name_format")]),
    "Register.name_format (deprecated in 0.40) was removed; register names are no longer restricted.",
    "Before: reading Register.name_format or relying on the name regex\nAfter: no replacement; drop the usage.",
    [note("rollup-removals-ce83"), src("qiskit/circuit/register.py", "name_format present", "absent")])

add("method_removal",
    co("reference", [m("qiskit.circuit.QuantumCircuit", "bind_parameters", True)]),
    "QuantumCircuit.bind_parameters was removed (deprecated in 0.45).",
    "Before: qc.bind_parameters(values)\nAfter: qc.assign_parameters(values) (drop-in with the same defaults).",
    [note("remove-bind-parameters-13da"), src("qiskit/circuit/quantumcircuit.py", "def bind_parameters at 0.23.2:2653", "absent")])

add("field_removal",
    co("read", [m("qiskit.circuit.QuantumCircuit", "header", True), m("qiskit.circuit.QuantumCircuit", "extension_lib", True)]),
    "QuantumCircuit.header and QuantumCircuit.extension_lib (OpenQASM 2 exporter data attributes, "
    "deprecated in 0.45) were removed.",
    "No replacement; the OpenQASM 2 text comes from qiskit.qasm2.dumps.",
    [note("remove-deprecated-quantumcircuit-a8c6"),
     src("qiskit/circuit/quantumcircuit.py", "class attrs header/extension_lib at 222-223", "absent")],
    require="The 'header' pattern is receiver-traced only (generic name); untraced receivers are not reported.")

add("field_removal",
    co("read", [m("qiskit.circuit.Bit", "register", True), m("qiskit.circuit.Bit", "index", True)]),
    "Bit.register and Bit.index (deprecated in 0.25) were removed; a bit no longer knows its "
    "registers or index outside a circuit.",
    "Before: bit.index / bit.register\nAfter: qc.find_bit(bit) returns BitLocations with the index "
    "and the containing registers.",
    [note("fixes_10744-83e5"), src("qiskit/circuit/bit.py", "register/index properties present", "absent"),
     src("qiskit/circuit/quantumcircuit.py", None, "def find_bit (line 3121)")],
    require="Receivers from qc.qubits/qc.clbits are not traced by the locator; the precision pass removes "
            "'?' for these generic names, so only receivers the resolver can trace are reported.")

add("method_removal",
    co("reference", [m("qiskit.quantum_info.Clifford", "__getitem__"), m("qiskit.quantum_info.Clifford", "__setitem__")]),
    "Clifford.__getitem__ and __setitem__ (deprecated in 0.44) were removed; indexing a Clifford "
    "no longer works.",
    "Before: cliff[i] / cliff[i] = ...\nAfter: index or iterate through the Clifford.tableau attribute.",
    [note("deprecate_clifford_indexing-5e35"),
     src("qiskit/quantum_info/operators/symplectic/clifford.py", "__getitem__/__setitem__ at 216-220", "absent")],
    require="Subscript syntax (cliff[i]) is not a member access, so the member pattern does not match it; "
            "search for Clifford subscripts manually.")

add("field_removal",
    co("read", [m("qiskit.transpiler.Target", "aquire_alignment")]),
    "Target.aquire_alignment (typo, deprecated in 0.43) was removed. The constructor argument of the same "
    "misspelt name is also gone; the correct name is acquire_alignment.",
    "Before: target.aquire_alignment / Target(aquire_alignment=...)\nAfter: target.acquire_alignment / "
    "Target(acquire_alignment=...)",
    [note("deprecate_aquire_alignment-28f6"),
     src("qiskit/transpiler/target.py", "aquire_alignment attr/kw at 198-272", "acquire_alignment at 278")])

add("field_removal",
    co("read", [m("qiskit.dagcircuit.DAGDepNode", "condition", True)]),
    "DAGDepNode.condition attribute (deprecated since 0.18) was removed.",
    "Before: node.condition\nAfter: node.op.condition when the node is an op node.",
    [note("6110-709f"), src("qiskit/dagcircuit/dagdepnode.py", "condition kw/attr at 0.23.2:54/71", "absent")],
    require="The 'condition' attribute pattern is receiver-traced only (generic name); nodes obtained from DAG methods are not reported.")

add("optional_param_removal",
    co("call", [m("qiskit.dagcircuit.DAGDepNode", "__init__", False)]),
    "The condition keyword/argument of the DAGDepNode constructor was removed; it sat between cargs and "
    "successors, so later positional arguments shift too.",
    "Before: DAGDepNode(type, op, name, qargs, cargs, condition, successors, ...)\nAfter: "
    "DAGDepNode(type, op, name, qargs, cargs, successors, ...) and attach the condition to op.",
    [note("6110-709f"), src("qiskit/dagcircuit/dagdepnode.py", "__init__ at 0.23.2:54", "__init__ at 1.3.2 has no condition")],
    require="The op-level replacement for the constructor argument is not stated in the release note; "
            "confirm how the client builds nodes.")

add("method_removal",
    co("reference", [m("qiskit.transpiler.CouplingMap", "subgraph", True)]),
    "CouplingMap.subgraph (deprecated in 0.20) was removed.",
    "Before: cmap.subgraph(nodes)\nAfter: cmap.reduce(mapping) (per the release note).",
    [note("removed_deprecation_0.20-17b0"), src("qiskit/transpiler/coupling.py", "subgraph at 119", "absent; reduce at 1.3.2:254")],
    require="reduce(mapping) takes a mapping, not a node list; the argument conversion is not given in the release note.")

add("optional_param_removal",
    co("call", [m("qiskit.quantum_info.Pauli", "__init__", False)]),
    "The Pauli constructor's x, z and label arguments (deprecated in 0.17) were removed; the constructor "
    "now takes only data.",
    "Before: Pauli(x=..., z=...) / Pauli(z, x) / Pauli(label=...)\nAfter: Pauli((z, x[, phase])) or "
    "Pauli('XYZ') (label passed positionally).",
    [note("remove_8070-09b6"), src("qiskit/quantum_info/operators/symplectic/pauli.py", "__init__(data, x, *, z, label)", "__init__(data)")])

add("optional_param_removal",
    co("call", [m("qiskit.quantum_info.pauli_basis")]),
    "pauli_basis no longer accepts pauli_list (deprecated in 0.39).",
    "Before: pauli_basis(n, weight, pauli_list=...)\nAfter: no official replacement in the release note.",
    [note("remove-deprecated-code-in-0.22-1284"), src("qiskit/quantum_info/operators/symplectic/pauli_utils.py", "pauli_list param at 0.23.2:20", "pauli_basis(num_qubits, weight)")],
    require="The release note gives no migration; the fix depends on how the client used pauli_list. "
            "Positional calls (pauli_list as the third argument) are also affected, so no argument filter is written.")

add("method_removal",
    co("reference", [m("qiskit.quantum_info.random"), m("qiskit.quantum_info.random.random_pauli_table"),
                     m("qiskit.quantum_info.random.random_stabilizer_table")]),
    "The random_pauli_table and random_stabilizer_table functions were removed, and so was the "
    "qiskit.quantum_info.random module that held them (deprecated in 0.39/0.43).",
    "Before: from qiskit.quantum_info.random import random_pauli_table / random_stabilizer_table\n"
    "After: from qiskit.quantum_info import random_pauli_list (exported at 1.3.2). The release note "
    "names qiskit.quantum_info.random.random_pauli_list, which is not the 1.3.2 path.",
    [note("remove-deprecated-code-in-0.22-1284"),
     src("qiskit/quantum_info/random.py", "present", "absent"),
     src("qiskit/quantum_info/__init__.py", None, "exports random_pauli_list (line 142)")])

add("class_removal",
    co("reference", [m("qiskit.quantum_info.PauliTable"), m("qiskit.quantum_info.StabilizerTable")]),
    "PauliTable and StabilizerTable were removed (deprecated in 0.43).",
    "Before: PauliTable(...) / StabilizerTable(...)\nAfter: PauliList(...) (and random_pauli_list for random tables).",
    [note("remove-deprecated-in-quantum-info-0f9b"), src("qiskit/quantum_info/__init__.py", "exports PauliTable/StabilizerTable", "absent")])

add("method_removal",
    co("reference", [m("qiskit.quantum_info.decompose_clifford"), m("qiskit.quantum_info.decompose_cnotdihedral")]),
    "decompose_clifford and decompose_cnotdihedral were removed from quantum_info (deprecated in 0.40).",
    "Before: decompose_clifford(cliff) / decompose_cnotdihedral(elem)\nAfter: qiskit.synthesis.synth_clifford_full(cliff) / "
    "qiskit.synthesis.synth_cnotdihedral_full(elem).",
    [note("deprecate-qinfo-synthesis-23ab"),
     src("qiskit/quantum_info/synthesis/clifford_decompose.py", "decompose_clifford at 0.23.2:24", "absent"),
     src("qiskit/synthesis/__init__.py", None, "exports synth_clifford_full, synth_cnotdihedral_full")])

add("alias_removal",
    co("import", [m("qiskit.quantum_info.synthesis")]),
    "The qiskit.quantum_info.synthesis module was removed (deprecated in 0.46). Decomposers moved to qiskit.synthesis.",
    "Before: from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer\n"
    "After: from qiskit.synthesis.one_qubit import OneQubitEulerDecomposer; from qiskit.synthesis.two_qubit import "
    "TwoQubitBasisDecomposer, XXDecomposer (the release note writes 'two_qubits'; the 1.3.2 directory is 'two_qubit').",
    [note("remove_qinfo_synthesis-1917"),
     src("qiskit/quantum_info/synthesis", "present", "absent"),
     src("qiskit/synthesis/two_qubit/two_qubit_decompose.py", None, "class TwoQubitBasisDecomposer")],
    require="two_qubit_cnot_decompose's new module was not checked; cnot_rxx_decompose was removed (deprecated before 1.3.2).")

add("alias_removal",
    co("import", [m("qiskit.transpiler.synthesis")]),
    "The qiskit.transpiler.synthesis module was removed (deprecated in 0.46). Its contents moved to qiskit.synthesis.",
    "Before: from qiskit.transpiler.synthesis import aqc, graysynth, cnot_synth\n"
    "After: qiskit.synthesis.unitary.aqc; qiskit.synthesis.synth_cnot_phase_aam (was graysynth); "
    "qiskit.synthesis.synth_cnot_count_full_pmh (was cnot_synth); AQCSynthesisPlugin at "
    "qiskit.transpiler.passes.synthesis.aqc_plugin.",
    [note("remove-transpiler-synthesis-3efb"),
     src("qiskit/transpiler/synthesis", "present", "absent"),
     src("qiskit/synthesis/linear_phase/cnot_phase_synth.py", None, "synth_cnot_phase_aam")])

add("alias_removal",
    co("import", [m("qiskit.visualization.qcstyle")]),
    "The deprecated qiskit.visualization.qcstyle module was removed.",
    "Before: from qiskit.visualization.qcstyle import ...\nAfter: from qiskit.visualization.circuit.qcstyle import ...",
    [note("iqp-default-1.0-d933"), src("qiskit/visualization/qcstyle.py", "present", "absent"),
     src("qiskit/visualization/circuit/qcstyle.py", None, "present")])

add("class_removal",
    co("reference", [m("qiskit.visualization.pulse.qcstyle.SchedStyle"), m("qiskit.visualization.pulse.qcstyle.PulseStyle")]),
    "The pulse-drawer style classes SchedStyle and PulseStyle (deprecated in 0.40) were removed, along with the old "
    "pulse matplotlib drawers.",
    "Before: SchedStyle / PulseStyle / ScheduleDrawer / WaveformDrawer ...\nAfter: qiskit.visualization.pulse_drawer "
    "(alias of the pulse_v2 draw function at 1.3.2).",
    [note("remove-deprecated-visualization-pulse-8adf"),
     src("qiskit/visualization/pulse/qcstyle.py", "class SchedStyle/PulseStyle at 30/173", "absent")],
    require="The release note also lists EventsOutputChannels, WaveformDrawer, ScheduleDrawer, interpolation.interp1d and "
            "step_wise; those were not re-checked at 0.23.2.")

add("alias_removal",
    co("import", [m("qiskit.pulse.library.discrete")]),
    "The discrete pulse library (qiskit.pulse.library.discrete) was removed (deprecated in 0.46).",
    "Before: from qiskit.pulse.library.discrete import ...\nAfter: the SymbolicPulse counterpart in qiskit.pulse.library "
    "(the release note points to the 0.46 notes for the mapping).",
    [note("remove-discrete-pulse-library-d7aa"), src("qiskit/pulse/library/discrete.py", "present", "absent")],
    require="Per-pulse mapping to SymbolicPulse classes is not in this repo's notes; not filled in.")

add("class_removal",
    co("reference", [m("qiskit.pulse.library.ParametricPulse"), m("qiskit.pulse.library.parametric_pulses")]),
    "ParametricPulse and its subclasses were removed (deprecated in 0.39); the parametric_pulses module went with them. "
    "Names such as Gaussian are still exported from qiskit.pulse.library, now as SymbolicPulse classes.",
    "Before: isinstance(pulse, ParametricPulse)\nAfter: isinstance(pulse, SymbolicPulse)",
    [note("remove-deprecated-parametric-pulses-class-667e"),
     src("qiskit/pulse/library/parametric_pulses.py", "class ParametricPulse at 54", "absent")])

add("class_removal",
    co("reference", [m("qiskit.pulse.instructions.Call"), m("qiskit.pulse.Call")]),
    "The pulse Call instruction (deprecated in 0.46) was removed.",
    "No alternative pulse instruction is provided (release note).",
    [note("deprecate-pulse-instruction-call-52dc"), src("qiskit/pulse/instructions/call.py", "class Call", "absent")],
    require="No in-repo replacement; the repair depends on how the client uses Call.")

add("method_removal",
    co("reference", [m("qiskit.pulse.builder.call_gate"), m("qiskit.pulse.builder.cx"), m("qiskit.pulse.builder.u1"),
                     m("qiskit.pulse.builder.u2"), m("qiskit.pulse.builder.u3"), m("qiskit.pulse.builder.x"),
                     m("qiskit.pulse.builder.active_transpiler_settings"), m("qiskit.pulse.builder.transpiler_settings")]),
    "The legacy builder helpers that inserted circuits and gates into a pulse context were removed (deprecated in 0.46).",
    "Before: inside pulse.build(backend): pulse.builder.x(0) / cx / u1 / call_gate ...\n"
    "After: build the circuit, compile with qiskit.schedule(qc, backend) and insert it with pulse.call(schedule); "
    "for single gates take the schedule from backend.defaults().instruction_schedule_map.get('x', (0,)).",
    [note("remove_deprecated_legacy_pulse_builder_commands-61b8"),
     src("qiskit/pulse/builder.py", "cx/u1/u2/u3/x/call_gate/active_transpiler_settings at 2584-2690", "absent")])

add("optional_param_removal",
    co("call", [m("qiskit.pulse.builder.build")]),
    "pulse.builder.build lost default_transpiler_settings and default_circuit_scheduler_settings (1.0).",
    "Before: build(backend, default_transpiler_settings=...)\nAfter: remove the arguments and pass the settings where the circuit is scheduled.",
    [note("remove_deprecated_legacy_pulse_builder_commands-61b8"),
     src("qiskit/pulse/builder.py", "build(..., default_transpiler_settings, default_circuit_scheduler_settings) at 0.23.2:962", "absent")])

add("method_removal",
    co("reference", [m("qiskit.pulse.ScheduleBlock", "scoped_parameters", True), m("qiskit.pulse.ScheduleBlock", "search_parameters", True)]),
    "ScheduleBlock.scoped_parameters and search_parameters were removed (1.0); they returned parameter objects that did not "
    "assign correctly.",
    "Before: block.scoped_parameters() / block.search_parameters(regex)\nAfter: block.parameters, and iterate block.references "
    "to tell which subroutine a parameter belongs to.",
    [note("remove-pulse-scoped-parameters-fa89"), src("qiskit/pulse/schedule.py", "scoped_parameters/search_parameters at 0.23.2:1228/1636", "absent")])

add("alias_removal",
    co("reference", [m("qiskit.__qiskit_version__")]),
    "qiskit.__qiskit_version__ was removed (deprecated in 0.44).",
    "Before: qiskit.__qiskit_version__\nAfter: qiskit.__version__.",
    [note("__qiskit_version__11305-bcf1"), src("qiskit/__init__.py", "__qiskit_version__ = QiskitVersion() line 103", "absent")])

add("field_removal",
    co("read", [m("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits")]),
    "IntegerComparator.num_ancilla_qubits (deprecated in 0.23) was removed. The subclass property is gone, and "
    "IntegerComparator does not inherit one.",
    "Before: comparator.num_ancilla_qubits\nAfter: the replacement attribute named in the 0.45 release note "
    "(IntegerComparator.num_ancilla).",
    [note("5079_IntegerComparator"), src("qiskit/circuit/library/arithmetic/integer_comparator.py", "property at 104", "absent")],
    require="The release note's replacement attribute 'num_ancilla' was not confirmed as a property on 1.3.2 IntegerComparator. "
            "PolynomialPauliRotations.num_ancilla_qubits was NOT included: it still resolves through FunctionalPauliRotations.")

add("class_removal",
    co("reference", [m("qiskit.providers.fake_provider." + n) for n in [
        "FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeBackendV2", "FakeQasmSimulator",
        "FakeJob", "FakeQobj", "FakeAlmaden", "FakeAlmadenV2", "FakeArmonk", "FakeArmonkV2", "FakeAthens",
        "FakeAthensV2", "FakeAuckland", "FakeBackend5QV2", "FakeBelem", "FakeBelemV2", "FakeBoeblingen",
        "FakeBoeblingenV2", "FakeBogota", "FakeBogotaV2", "FakeBrooklyn", "FakeBrooklynV2", "FakeBurlington",
        "FakeBurlingtonV2", "FakeCairo", "FakeCairoV2", "FakeCambridge", "FakeCambridgeV2", "FakeCasablanca",
        "FakeCasablancaV2", "FakeEssex", "FakeEssexV2", "FakeGeneva", "FakeGuadalupe", "FakeGuadalupeV2",
        "FakeHanoi", "FakeHanoiV2", "FakeJakarta", "FakeJakartaV2", "FakeJohannesburg", "FakeJohannesburgV2",
        "FakeKolkata", "FakeKolkataV2", "FakeLagos", "FakeLagosV2", "FakeLima", "FakeLimaV2", "FakeLondon",
        "FakeLondonV2", "FakeManhattan", "FakeManhattanV2", "FakeManila", "FakeManilaV2", "FakeMelbourne",
        "FakeMelbourneV2", "FakeMontreal", "FakeMontrealV2", "FakeMumbai", "FakeMumbaiFractionalCX",
        "FakeMumbaiV2", "FakeNairobi", "FakeNairobiV2", "FakeOslo", "FakeOurense", "FakeOurenseV2", "FakeParis",
        "FakeParisV2", "FakePerth", "FakePoughkeepsie", "FakePoughkeepsieV2", "FakePrague", "FakeQuito",
        "FakeQuitoV2", "FakeRochester", "FakeRochesterV2", "FakeRome", "FakeRomeV2", "FakeRueschlikon",
        "FakeRueschlikonV2", "FakeSantiago", "FakeSantiagoV2", "FakeSherbrooke", "FakeSingapore",
        "FakeSingaporeV2", "FakeSydney", "FakeSydneyV2", "FakeTenerife", "FakeTenerifeV2", "FakeTokyo",
        "FakeTokyoV2", "FakeToronto", "FakeTorontoV2", "FakeValencia", "FakeValenciaV2", "FakeVigo",
        "FakeVigoV2", "FakeWashington", "FakeWashingtonV2", "FakeYorktown", "FakeYorktownV2"]]),
    "The fake_provider backends and provider classes were removed (deprecated in 0.46): FakeProvider, the V2 "
    "backends, all named device fakes (FakeAthens, FakeSherbrooke, ...), FakeQasmSimulator, FakeJob, FakeQobj. "
    "FakeBackend, FakeOpenPulse2Q/3Q, FakePulseBackend, FakeQasmBackend, Fake*QPulse/Fake*QV1 and GenericBackendV2 remain.",
    "Before: from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke\n"
    "After: from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke (external package), or "
    "GenericBackendV2 / FakeBackend for in-repo test backends.",
    [note("remove-fake-provider-and-backends-2fcf"),
     src("qiskit/providers/fake_provider/backends", "present", "absent"),
     src("qiskit/providers/fake_provider/__init__.py", "exports list", "remaining exports listed")],
    require="The main replacement (qiskit_ibm_runtime.fake_provider) is external. Targets were enumerated from the "
            "0.23.2 export list minus the 1.3.2 export list; the 1.3.2 list was read from __init__.py, not a full import.")

add("class_removal",
    co("reference", [m("qiskit.providers.fake_provider.ConfigurableFakeBackend")]),
    "ConfigurableFakeBackend (deprecated in 0.46) was removed.",
    "Before: ConfigurableFakeBackend(...)\nAfter: a suitable FakeBackend (per the release note).",
    [note("remove-configfake-c009"), src("qiskit/providers/fake_provider/utils/configurable_backend.py", "class at line 34", "absent")],
    require="The release note gives no argument-level mapping; the configuration has to be rebuilt by the client.")

add("optional_param_removal",
    co("call", [m("qiskit.primitives.Estimator", "__init__", False), m("qiskit.primitives.estimator.Estimator", "__init__", False),
                m("qiskit.primitives.Sampler", "__init__", False), m("qiskit.primitives.sampler.Sampler", "__init__", False)]),
    "Estimator and Sampler no longer accept circuits, observables/parameters or parameters in the constructor; only "
    "options remains (0.24 release note: initialization with circuits removed). Estimator(circuits, observables, parameters, "
    "options) at 0.23.2 becomes Estimator(*, options) at 1.3.2.",
    "Before: est = Estimator(circuits=qc, observables=obs)\nAfter: est = Estimator(); "
    "job = est.run(circuits=qc, observables=obs) (run signature at 1.3.2: run(circuits, observables, parameter_values=None, **run_options)).",
    [note("delete-args-and-methods-in-primitives-d89d"),
     src("qiskit/primitives/estimator.py", "__init__(circuits, observables, parameters, options); class at 0.23.2:40", "__init__(*, options)"),
     src("qiskit/primitives/sampler.py", "__init__(circuits, parameters, options) at 0.23.2:55", "__init__(*, options) at 1.3.2:62")])

add("method_removal",
    co("reference", [m("qiskit.primitives.BaseEstimator", "__enter__", False), m("qiskit.primitives.BaseEstimator", "__exit__", False),
                     m("qiskit.primitives.BaseSampler", "__enter__", False), m("qiskit.primitives.BaseSampler", "__exit__", False)]),
    "The context-manager protocol of BaseEstimator and BaseSampler (deprecated in 0.22) was removed.",
    "Before: with Estimator() as est: job = est.run(...)\nAfter: est = Estimator(); job = est.run(...)",
    [note("delete-args-and-methods-in-primitives-d89d"),
     src("qiskit/primitives/base/base_estimator.py", "__enter__/__exit__ at 0.23.2:347/355", "absent")],
    require="The 'with' statement does not reach these members as attribute uses, so the member pattern cannot "
            "locate it. Search for 'with Estimator(' / 'with Sampler(' manually.")

add("base_class_removal",
    co("subclass", [m("qiskit.primitives.PrimitiveJob")]),
    "PrimitiveJob now inherits BasePrimitiveJob instead of JobV1, so JobV1 behaviour is no longer inherited.",
    "Before: isinstance(job, JobV1) / JobV1-only methods on a primitive job\nAfter: use BasePrimitiveJob; use the primitive job's own methods.",
    [note("update-primitive-job-f5c9"), src("qiskit/primitives/primitive_job.py", "class PrimitiveJob(JobV1) at 22", "class PrimitiveJob(BasePrimitiveJob) at 25")],
    require="Which JobV1 members the client uses is not enumerated; not every JobV1 member was checked against BasePrimitiveJob.")

add("optional_param_removal",
    co("call", [m("qiskit.circuit.InstructionSet", "__init__", False), m("qiskit.circuit.instructionset.InstructionSet", "__init__", False)]),
    "The deprecated circuit_cregs argument of InstructionSet (deprecated in 0.19) was removed; the constructor is keyword-only "
    "with resource_requester.",
    "Before: InstructionSet(circuit_cregs=cregs)\nAfter: InstructionSet(resource_requester=callable), as in the release note example.",
    [note("remove-deprecate-instructionset-circuit-cregs-9161"),
     src("qiskit/circuit/instructionset.py", "__init__(circuit_cregs=None, *, resource_requester) at 0.23.2:95", "__init__(*, resource_requester)")])

add("required_param_addition",
    co("call", [m("qiskit.visualization.circuit.matplotlib.MatplotlibDrawer", "__init__", False),
                m("qiskit.visualization.circuit.text.TextDrawing", "__init__", False)]),
    "The internal drawers MatplotlibDrawer and TextDrawing gained a required positional circuit argument after nodes; "
    "the layout/global_phase/qregs/cregs arguments were removed (0.24 and 0.25 notes).",
    "Before: MatplotlibDrawer(qubits, clbits, nodes, scale=...) / TextDrawing(qubits, clbits, nodes, ...)\n"
    "After: pass the circuit as the fourth positional argument: MatplotlibDrawer(qubits, clbits, nodes, circuit, scale=...).",
    [note("circuit_visualization_args_removed-73399"), note("remove-deprecated-mpl-drawer-9d6e"),
     src("qiskit/visualization/circuit/matplotlib.py", "__init__ at 0.23.2:67 (no circuit)", "__init__ at 1.3.2:95 (circuit after nodes)"),
     src("qiskit/visualization/circuit/text.py", "TextDrawing.__init__ at 0.23.2:? (no circuit)", "__init__ at 1.3.2:? (circuit after nodes)")],
    require="Internal worker classes (the notes say client code is unlikely to construct them); repair only where a client builds them.")

add("optional_param_removal",
    co("call", [m("qiskit.visualization.circuit.latex.QCircuitImage", "__init__", False)]),
    "QCircuitImage lost the layout and global_phase arguments (deprecated in 0.20) and gained with_layout / circuit.",
    "Before: QCircuitImage(..., layout=..., global_phase=...)\nAfter: drop those arguments.",
    [note("removed_deprecation_0.20-17b0"), src("qiskit/visualization/circuit/latex.py", "__init__ with layout/global_phase at 0.23.2:50", "__init__ at 1.3.2:52 without them")],
    require="Internal class; the replacement for global_phase is not stated in the release note.")

add("optional_param_removal",
    co("call", [m("qiskit.visualization.plot_state_hinton"), m("qiskit.visualization.plot_bloch_multivector"),
                m("qiskit.visualization.plot_state_city"), m("qiskit.visualization.plot_state_paulivec"),
                m("qiskit.visualization.plot_state_qsphere"),
                m("qiskit.visualization.state_visualization.plot_state_hinton"),
                m("qiskit.visualization.state_visualization.plot_bloch_multivector"),
                m("qiskit.visualization.state_visualization.plot_state_city"),
                m("qiskit.visualization.state_visualization.plot_state_paulivec"),
                m("qiskit.visualization.state_visualization.plot_state_qsphere")]),
    "The rho argument (replaced by state; deprecate_arguments({'rho': 'state'}) at 0.23.2) was removed from the state plotting functions "
    "plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec and plot_state_qsphere.",
    "Before: plot_state_city(rho=dm)\nAfter: plot_state_city(state=dm).",
    [note("remove_depreciated_0.15_code-ee5c"),
     src("qiskit/visualization/state_visualization.py", "@deprecate_arguments({'rho': 'state'}) and rho= at 0.23.2:38-41, 253-256, 341-352, 598-601, 769-780", "rho absent from all five signatures at 1.3.2")],
    require=None)

add("default_value_change",
    co("call", [m("qiskit.circuit.QuantumCircuit", "draw"), m("qiskit.visualization.circuit_drawer")],
       argFilters={"omits": [{"name": "style", "position": 3}]}),
    "The default Matplotlib circuit style changed to 'iqp' (1.0). Calls that do not pass style now render differently for the "
    "'mpl' output. Positional index 3 is style for both QuantumCircuit.draw (self not counted) and circuit_drawer.",
    "Before: qc.draw('mpl') (default style)\nAfter: qc.draw('mpl', style='clifford') to keep the previous default look "
    "(the release note names clifford as the old default).",
    [note("iqp-default-1.0-d933"), note("change-mpl-default-55c1"),
     src("qiskit/circuit/quantumcircuit.py", "draw(output, scale, filename, style, ...)", "same positions; style default 'iqp' in circuit_visualization")],
    require="The change only shows for output='mpl' (and latex if affected); output is not expressible in the filter, so every "
            "call without style is reported and the agent judges output.")

add("default_value_change",
    co("call", [m("qiskit.providers.backend_compat.convert_to_target")],
       argFilters={"omits": [{"name": "add_delay", "position": 4}]}),
    "convert_to_target's add_delay default changed from False to True: delay instructions are now added by default.",
    "Before: convert_to_target(config, props, defaults)\nAfter: convert_to_target(config, props, defaults, add_delay=False) to keep the old behaviour.",
    [note("Update_backend_model_up_conversion"), src("qiskit/providers/backend_compat.py", "add_delay: bool = False", "add_delay: bool = True")])

add(None,
    co("call", [m("qiskit.providers.backend_compat.convert_to_target")]),
    "convert_to_target gained filter_faulty (default True): faulty qubits and gates are now removed from the target by default.",
    "Before: convert_to_target(config, props, defaults)\nAfter: pass filter_faulty=False to keep faulty entries.",
    [note("Update_backend_model_up_conversion"), src("qiskit/providers/backend_compat.py", "no filter_faulty", "filter_faulty: bool = True")])

add("default_value_change",
    co("call", [m("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
       argFilters={"omits": [{"name": "approximation_degree", "position": 14}]}),
    "generate_preset_pass_manager's approximation_degree default changed from None to 1.0; the implicit approximation "
    "(approximation_degree != 1.0) is no longer used by default.",
    "Before: generate_preset_pass_manager(level, backend)\nAfter: pass approximation_degree explicitly where the old "
    "approximation was relied on.",
    [note("preset-pass-manager-approximation-degree-5031"),
     src("qiskit/transpiler/preset_passmanagers/__init__.py", "approximation_degree=None at 0.23.2:88", "approximation_degree=1.0 at 1.3.2 generate_preset_pass_manager.py:89")],
    require="The old implicit value (what None did internally) was not re-read from the 0.23.2 body; check it before relying on the replacement.")

add(None,
    co("call", [m("qiskit.compiler.transpile")]),
    "transpile no longer broadcasts list-valued arguments across a list of circuits (deprecated in 0.23, removed in 0.25). "
    "A list of circuits is still accepted; a list passed for another argument is no longer spread across them.",
    "Before: transpile([qc]*6, coupling_map=[cm1, cm2, ...])\nAfter: [transpile(qc, coupling_map=cm) for cm in cms].",
    [note("remove-transpile-broadcast-1dfd"), src("qiskit/compiler/transpiler.py", "isinstance(value, list) broadcast block at 0.23.2:705", "block absent")],
    require="Only calls that pass list-valued broadcast arguments are affected; the locator cannot filter on value type, so the agent judges each call.")

add(None,
    co("call", [m("qiskit.compiler.transpile")]),
    "transpile now assumes input qubits start in |0> (qubits_initially_zero=True by default). Circuits whose qubits are not "
    "zero-initialised can compile differently.",
    "Before: transpile(qc, ...)\nAfter: transpile(qc, ..., qubits_initially_zero=False) when the input state is not |0>.",
    [note("hls-with-ancillas-d6792"), src("qiskit/compiler/transpiler.py", None, "qubits_initially_zero: bool = True at 1.3.2:98")],
    require="Matches every transpile call; it changes output only for circuits that rely on the zero-initial state.")

add(None,
    co("write", [m("qiskit.circuit.QuantumCircuit", "metadata", False)]),
    "Setting QuantumCircuit.metadata to None now raises TypeError; only dict is accepted (deprecated in 0.43).",
    "Before: qc.metadata = None\nAfter: qc.metadata = {} to clear it.",
    [note("rollup-removals-ce83"), src("qiskit/circuit/quantumcircuit.py", "setter accepts None at 0.23.2:465", "setter raises for non-dict at 1.3.2:1402")])

add(None,
    co("read", [m("qiskit.circuit.QuantumCircuit", "metadata", False)]),
    "QuantumCircuit.metadata is always a dict; its default changed from None to {} (0.24). Code that tests for None now sees {}.",
    "Before: if qc.metadata is None: ...\nAfter: if not qc.metadata: ...",
    [note("circuit_metadata_always_dict-4901"), src("qiskit/circuit/quantumcircuit.py", "self._metadata = metadata (may be None) at 0.23.2:303", "self.metadata = {} if metadata is None at 1.3.2:1134")])

add(None,
    co("environment"),
    "CouplingMap.__eq__ now compares the edge sets of the underlying graphs; the old node-label comparison is gone "
    "(0.24 release note; 1.3.2 __eq__ at transpiler/coupling.py:473).",
    "Before: cm_a == cm_b\nAfter: compare explicitly, e.g. set(cm_a.graph.edge_list()) == set(cm_b.graph.edge_list()), "
    "matching the 1.3.2 implementation.",
    [note("coupling-map-eq-b0507"), src("qiskit/transpiler/coupling.py", None, "__eq__ at 1.3.2:473")],
    require="Operator dispatch of == is not matched by the locator. The 0.23.2 __eq__ body was not re-read, so the old "
            "comparison is taken from the release note.")

GATE_NAMES = [
    "XGate", "YGate", "ZGate", "HGate", "IGate", "SGate", "SdgGate", "TGate", "TdgGate", "SXGate",
    "SXdgGate", "SwapGate", "iSwapGate", "DCXGate", "ECRGate", "RCCXGate", "RC3XGate", "CHGate",
    "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate",
    "C4XGate", "CYGate", "CZGate",
]
CONTROLLED_NAMES = ["CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate",
                    "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate"]
GATE_FQNS = [f"qiskit.circuit.library.{g}" for g in GATE_NAMES] + [
    "qiskit.circuit.measure.Measure", "qiskit.circuit.reset.Reset"]
IMMUTABLE = ["label", "duration", "unit", "condition"]
add(None,
    co("write", [m(g, x, False) for g in GATE_FQNS for x in IMMUTABLE] +
       [m(f"qiskit.circuit.library.{g}", "ctrl_state", False) for g in CONTROLLED_NAMES]),
    "Standard-library gates (singletons, 0.45) and Measure/Reset (1.0) are immutable: setting label, duration, unit or condition "
    "after construction raises. Mutability comes from keyword arguments at construction or Instruction.to_mutable().",
    "Before: g = XGate(); g.label = 'x'\nAfter: g = XGate(label='x') (keyword at construction returns a mutable instance) "
    "or g = XGate().to_mutable(); g.label = 'x'. For condition use g.c_if(...) on a mutable copy.",
    [note("singletons-8378"), note("singletonize-instructions-7872"),
     src("qiskit/circuit/singleton.py", None, "generated subclass defines __setattr__ (line 311)"),
     src("qiskit/circuit/library/standard_gates/x.py", "XGate(label)", "XGate(label, *, duration, unit)"),
     src("qiskit/circuit/instruction.py", None, "to_mutable at line 168")],
    require=None)

add(None,
    co("environment"),
    "Standard-library singleton gates are shared instances: type(XGate()) is XGate is False (subclass instances), and "
    "identity checks on gate objects can fail.",
    "Before: type(gate) is XGate\nAfter: isinstance(gate, XGate); use Instruction.base_class if the base type is needed.",
    [note("singletons-8378"), src("qiskit/circuit/singleton.py", None, "SingletonGate design")],
    require="Non-locatable: an identity test is not a member access. Search for 'type(' checks on gates manually.")

add("method_removal",
    co("reference", [m("qiskit.transpiler.passes.Unroller"), m("qiskit.transpiler.passes.basis.Unroller")]),
    "The Unroller transpiler pass (deprecated in 0.45) was removed.",
    "Before: PassManager([Unroller(basis_gates)])\nAfter: PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), "
    "BasisTranslator(std_eqlib, basis_gates)]) with std_eqlib = qiskit.circuit.library.standard_gates.equivalence_library.StandardEquivalenceLibrary.",
    [note("remove-deprecated-unroller-4693"), src("qiskit/transpiler/passes/basis/unroller.py", "class Unroller at 0.23.2:22", "absent")])

add("class_removal",
    co("reference", [m("qiskit.transpiler.passes.CXDirection"), m("qiskit.transpiler.passes.CheckCXDirection")]),
    "The CXDirection and CheckCXDirection passes (deprecated in 0.37) were removed.",
    "Before: CXDirection() / CheckCXDirection()\nAfter: GateDirection() / CheckGateDirection() (the release note's replacements; both exported from qiskit.transpiler.passes).",
    [note("removed_deprecated_0.21-6c93"), src("qiskit/transpiler/passes/utils/cx_direction.py", "class CXDirection at 0.23.2", "absent from passes exports")])

add("class_removal",
    co("reference", [m("qiskit.transpiler.passes.NoiseAdaptiveLayout"), m("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")]),
    "NoiseAdaptiveLayout (layout_method 'noise_adaptive') and CrosstalkAdaptiveSchedule (deprecated in 0.46) were removed.",
    "Before: PassManager([NoiseAdaptiveLayout(backend_props)]) / layout_method='noise_adaptive'\nAfter: VF2Layout / VF2PostLayout (release note, noise-aware layouts). "
    "CrosstalkAdaptiveSchedule has no replacement; the release note says to use Qiskit 0.46.x.",
    [note("remove-old-noise-passes-7e15"),
     src("qiskit/transpiler/passes/layout/noise_adaptive_layout.py", "class at 0.23.2:24", "absent"),
     src("qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py", "class at 0.23.2:49", "absent")],
    require="The replacement for noise-adaptive layouts is a suggestion from the release note, not a checked mapping. "
            "CrosstalkAdaptiveSchedule has no in-repo replacement.")

add("class_removal",
    co("reference", [m("qiskit.transpiler.passes.BIPMapping")]),
    "The BIPMapping routing pass (deprecated in 0.43) was removed; it lives in the external qiskit-bip-mapper plugin.",
    "Before: BIPMapping(coupling_map)\nAfter: the qiskit-bip-mapper plugin package (external).",
    [note("remove-deprecated-bip-mapper-e120"), src("qiskit/transpiler/passes/routing/bip_mapping.py", "class at 0.23.2:31", "absent")],
    require="Replacement is an external plugin; its usage was not checked.")

add("class_removal",
    co("reference", [m("qiskit.transpiler.passes.LinearFunctionsSynthesis")]),
    "LinearFunctionsSynthesis (deprecated in 0.40) was removed; it was a thin wrapper around HighLevelSynthesis.",
    "Before: PassManager([LinearFunctionsSynthesis()])\nAfter: HighLevelSynthesis() (exported from qiskit.transpiler.passes).",
    [note("rollup-removals-ce83"), src("qiskit/transpiler/passes/__init__.py", "exports LinearFunctionsSynthesis at 0.23.2:2", "absent")],
    require="The release note gives only the replacement class; how the client's inputs map onto HighLevelSynthesis was not checked.")

add("alias_removal",
    co("import", [m("qiskit.transpiler.passes.scheduling.calibration_creators"), m("qiskit.transpiler.passes.scheduling.rzx_templates")]),
    "The import paths qiskit.transpiler.passes.scheduling.calibration_creators and ...scheduling.rzx_templates were removed (1.0).",
    "Before: from qiskit.transpiler.passes.scheduling.rzx_templates import rzx_templates\n"
    "After: from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, rzx_templates.",
    [note("rollup-removals-ce83"), src("qiskit/transpiler/passes/scheduling/rzx_templates.py", "present", "absent"),
     src("qiskit/transpiler/passes/__init__.py", None, "exports rzx_templates (line 279)")])

add("optional_param_removal",
    co("call", [m("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder", "__init__", False)]),
    "RZXCalibrationBuilder no longer accepts qubit_channel_mapping (deprecated in 0.39).",
    "Before: RZXCalibrationBuilder(..., qubit_channel_mapping=m)\nAfter: remove the argument; the release note gives no replacement.",
    [note("remove-deprecated-code-in-0.22.0-139f"), src("qiskit/transpiler/passes/calibration/rzx_builder.py", "qubit_channel_mapping at 0.23.2:64", "absent")],
    require="The release note gives no replacement for the mapping; the client's qubit-to-channel mapping must be moved elsewhere by hand.")

add("var_keyword_removal",
    co("call", [m("qiskit.transpiler.PassManager", "append", False), m("qiskit.transpiler.passmanager.PassManager", "append", False)]),
    "PassManager.append no longer takes max_iteration or the flow-controller keyword arguments (condition=, do_while=); the "
    "**flow_controller_conditions argument was removed.",
    "Before: pm.append(p, condition=cond, do_while=dw)\nAfter: pm.append(ConditionalController(DoWhileController(p, do_while=dw), condition=cond)) "
    "(ConditionalController and DoWhileController are exported from qiskit.passmanager).",
    [note("upgrade-pass-manager-98aa"), src("qiskit/transpiler/passmanager.py", "append(passes, max_iteration, **flow_controller_conditions)", "append(passes: Task | list[Task])")],
    require="Calls that pass only positional passes are unaffected; the locator reports every append call, the agent keeps only those using the removed arguments.")

add("optional_param_removal",
    co("call", [m("qiskit.compiler.assemble")]),
    "assemble no longer accepts max_credits (removed per the 0.24 release note).",
    "Before: assemble(..., max_credits=n)\nAfter: remove the argument; the release note says no alternative is needed.",
    [note("remove-execute_function-max_credits-8c82"), src("qiskit/assembler/run_config.py", "max_credits in RunConfig at 0.23.2:24-46", "absent at 1.3.2")],
    require="Matches every assemble call; only calls that pass max_credits are affected.")

add("method_removal",
    co("reference", [m("qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter", "convert_acquire", False),
                     m("qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter", "convert_bundled_acquires", False),
                     m("qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter", "convert_play", False),
                     m("qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter", "convert_snapshot", False),
                     m("qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter", "convert_acquire", False),
                     m("qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter", "bind_pulse", False),
                     m("qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter", "convert_parametric", False),
                     m("qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter", "convert_snapshot", False)]),
    "Deprecated per-instruction methods of the Qobj converters were removed (1.0). The converters are now called only through their entry point.",
    "Before: InstructionToQobjConverter().convert_play(shift, inst)\nAfter: call the converter object itself, e.g. InstructionToQobjConverter(...)(...).",
    [note("remove-deprecated-funcs-in-qobj-converter-4024"), src("qiskit/qobj/converters/pulse_instruction.py", "methods at 0.23.2:512-1033", "absent in 1.3.2")],
    require="The release note's entry-point call form was not checked against the 1.3.2 __call__ signature.")

add("class_removal",
    co("reference", [m("qiskit.qobj.Qobj")]),
    "The Qobj class (deprecated in 0.33) was removed. Use QasmQobj or PulseQobj.",
    "Before: Qobj(...)\nAfter: QasmQobj(...) or PulseQobj(...) (both exported from qiskit.qobj at 1.3.2).",
    [note("remove-deprecated-code-in-0.19-a97c"), src("qiskit/qobj/__init__.py", "class Qobj(QasmQobj) at 0.23.2:81", "absent")])

add("optional_param_removal",
    co("call", [m("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control", False)]),
    "PulseBackendConfiguration.control lost the channel argument (deprecated in 0.33).",
    "Before: config.control(qubits, channel=...)\nAfter: config.control(qubits).",
    [note("remove-deprecated-code-in-0.19-a97c"), src("qiskit/providers/models/backendconfiguration.py", "control(self, qubits, channel) at 0.23.2:834", "control(self, qubits) at 1.3.2:878")],
    require="Receivers usually come from backend.configuration() and are not traced; per-site review.")

add(None,
    co("call", [m("qiskit.visualization.plot_histogram")]),
    "plot_histogram no longer accepts distribution objects or dicts for data (deprecated in 0.39); use plot_distribution.",
    "Before: plot_histogram(quasi_dist)\nAfter: plot_distribution(quasi_dist).",
    [note("remove-visualization-code-deprecated-in-0.22-7bc9"), src("qiskit/visualization/counts_visualization.py", None, "plot_distribution export")],
    require="Only calls whose data argument is a distribution or dict are affected; the argument type is not checkable by the locator, and the new behaviour on dicts was not run.")

add(None,
    co("environment"),
    "Namespace extension hooks (qiskit.* and qiskit.providers.* extended by external packages) were removed (0.44 deprecation).",
    "Third-party packages must become standalone namespaces (per the release note).",
    [note("remove-namespace-hooks-995b"), src("qiskit/__init__.py", "pkgutil namespace hooks at 0.23.2", "absent")],
    require="Affects only third-party packages that extend the qiskit namespace; not locatable in client code.")

add(None,
    co("environment"),
    "Python support: qiskit 1.3.2 requires Python >= 3.9 (3.8 dropped in 1.3; 3.7 dropped in 0.25).",
    "Run the client on Python 3.9 or newer.",
    [note("py3.9-min-now-c978"), note("drop-python3.7-8689"), src("pyproject.toml", None, "requires-python = \">=3.9\"")])

add(None,
    co("environment"),
    "psutil is no longer a dependency of qiskit (dependency removed in 1.0).",
    "A client that relied on psutil through qiskit must declare psutil itself.",
    [note("psutil-dependancy-removed-bf53"), src("requirements.txt", "psutil>=5", "not listed")])

add(None,
    co("environment"),
    "Dependency floors moved: rustworkx >= 0.15.0 (was >= 0.12.0); symengine is now required on every platform, >= 0.11 and < 0.14 (was platform-conditional, >= 0.9).",
    "Upgrade rustworkx and symengine in the client's environment to satisfy the new floors.",
    [note("add-token-swapper-synthesis-plugin-4ed5"), note("platform-support-f7f6"), note("symengine_1-c907"),
     src("requirements.txt", "rustworkx>=0.12.0; symengine>=0.9 conditional", "rustworkx>=0.15.0; symengine>=0.11,<0.14")])

add(None,
    co("call", [m("qiskit.qpy.dump", None), m("qiskit.qpy.interface.dump", None)]),
    "qpy.dump writes format version 13 by default (QPY_VERSION = 13); older Qiskit releases cannot load those payloads.",
    "Before: qpy.dump(circuit, f)\nAfter: qpy.dump(circuit, f, version=<older version>) when the reader is an older Qiskit.",
    [note("add-qpy-v13-3b22"), src("qiskit/qpy/common.py", None, "QPY_VERSION = 13"),
     src("qiskit/qpy/interface.py", None, "dump(..., version=QPY_VERSION)")])

add("method_removal",
    co("reference", [m("qiskit.visualization.state_visualization.num_to_latex_ket"),
                     m("qiskit.visualization.state_visualization.numbers_to_latex_terms")]),
    "num_to_latex_ket and numbers_to_latex_terms were removed. The release note says they went in 0.40, but both are "
    "defined in qiskit/visualization/state_visualization.py at 0.23.2 and absent at 1.3.2.",
    "No in-repo replacement; the release note points to sympy's nsimplify and latex functions.",
    [note("fix_11143-d32a"), src("qiskit/visualization/state_visualization.py", "defs at 1271/1294", "absent")],
    require="Replacement is external (sympy); the formatting the client needs was not reproduced here.")

# -------------------------------------------------------- behaviour recorded from the notes only
add(None,
    co("environment"),
    "transpile output changes for the same input and seed: SABRE routing/layout were tuned (0.24), RemoveResetInZeroState is "
    "disabled in the preset pass managers (0.45), optimization level 2 was reworked (1.x), and faulty qubits are no longer "
    "remapped from backend properties (0.24).",
    "Re-check compiled circuits and fixed-seed expectations after the upgrade; for old outputs, compile with the old release "
    "and load the saved circuit with qpy.",
    [note("sabre-sort-rng-056f"), note("keep-initial-resets-a5f7"), note("optimization-level2-2c8c"),
     note("remove-faulty-qubits-support-0085")],
    require="Release-note evidence only: the transpiler source behaviour for these changes was not re-read at both tags. "
            "Not locatable as a code pattern.")

add(None,
    co("environment"),
    "QuantumVolume and the circuit-generation helpers produce different circuits for a fixed seed (random generation changed in 1.x).",
    "Re-generate expected circuits with the new release; keep old circuits as QPY files if they must be reproduced.",
    [note("qv-perf-be76"), note("add-qv-function-a899")],
    require="Release-note evidence only; the QuantumVolume body was not diffed at both tags.")

add(None,
    co("environment"),
    "Primitive and DAG behaviour changes noted for 1.x: Estimator.run no longer takes a PauliList as the observable; "
    "BackendSamplerV2 no longer clears circuit metadata before run; PrimitiveJob.submit no longer blocks (0.24); DAG nodes "
    "are returned as new objects, so mutating node.op does not change the DAG (1.3).",
    "Convert PauliList observables with SparsePauliOp(pauli_list) before Estimator.run; clear circuit.metadata explicitly if "
    "the wrapped backend relied on it; mutate the DAG with DAGCircuit.substitute_node.",
    [note("dep-estimator-paulilist-ef2b"), note("backend-sampler-v2-level1-dc13"), note("primitive-job-submit-a763"),
     note("dag-oxide-60b3")],
    require="Release-note evidence only; these are call-level behaviours not confirmed in source here, so no pattern is written.")

add(None,
    co("environment"),
    "Input and format behaviour changed in 1.x: Instruction, Gate.control definitions, QASM 3 export aliases (0.25), "
    "QuantumCircuit.from_qasm_* now use the Rust parser (0.25), assign_parameters binds float values into instructions (0.25), "
    "and fake backend names drop the _v2 suffix (0.24).",
    "Re-run the client's OpenQASM and parameter-binding tests after the upgrade; adjust isinstance checks on ParameterExpression.",
    [note("qasm2-new-api-4e1e"), note("circuit-assign-parameter-to-concrete-value-7cad"),
     note("rename-fake-backends-b08f"), note("qasm3-alias-refactor-3389")],
    require="Release-note evidence only; not confirmed in source and not locatable as a single member.")

# ---------------------------------------------------------------- write the list
out = WORK / "bc_final_list.json"
out.write_text(json.dumps({"breaking_changes": BCS}, indent=2, ensure_ascii=False) + "\n")
print(f"wrote {len(BCS)} breaking changes to {out}")
