"""Builds work/bc_final_list.json for qiskit 0.25.0 -> 1.0.2 (Stage 1).

Every entry was checked against the library clone (tags 0.25.0 and 1.0.2) and
the release-note files named in its Reference. Writing it as a script keeps the
generated target lists (singleton gates, entry points) exact.
"""
import json
import sys
from pathlib import Path

WORK = Path(sys.argv[1])
OUT = WORK / "bc_final_list.json"

NOTE = "releasenotes/notes/"
QC = ["qiskit.circuit.QuantumCircuit", "qiskit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
PAULI = ["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.symplectic.pauli.Pauli"]
TRANSPILE = ["qiskit.transpile", "qiskit.compiler.transpile",
             "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]

SINGLETON_CLASSES = [  # SingletonGate / SingletonControlledGate subclasses, verified at 1.0.2
    "C3SXGate", "C3XGate", "C4XGate", "CCXGate", "CCZGate", "CHGate", "CSGate", "CSXGate",
    "CSdgGate", "CSwapGate", "CXGate", "CYGate", "CZGate", "DCXGate", "ECRGate", "HGate",
    "IGate", "RC3XGate", "RCCXGate", "SGate", "SXGate", "SXdgGate", "SdgGate", "SwapGate",
    "TGate", "TdgGate", "XGate", "YGate", "ZGate", "iSwapGate",
]
SINGLETON_CONTROLLED = {"C3SXGate", "C3XGate", "C4XGate", "CCXGate", "CCZGate", "CHGate", "CSGate",
                        "CSXGate", "CSdgGate", "CSwapGate", "CXGate", "CYGate", "CZGate"}


def tgt(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = bool(uncertain)
    return t


def members(entries, names, uncertain=None):
    return [tgt(e, m, uncertain) for e in entries for m in names]


def bc(i, desc, refs, bc_type, ctype, targets=None, adapt="", require=None, arg_filters=None):
    obj = {"type": ctype}
    if targets is not None:
        obj["targets"] = targets
    if arg_filters:
        obj["argFilters"] = arg_filters
    return {
        "Id": i,
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": obj,
        "Adaptation_method": adapt,
        "RequireInfoFlag": require is not None,
        "RequireInfo": require or "",
    }


def note(folder_file):
    return NOTE + folder_file


SRC_OLD = "@0.25.0"
SRC_NEW = "@1.0.2"
SHA_OLD = "fa0491b87736f5244c0e604df71cfcd91683aa43"
SHA_NEW = "30a22e483f458cca1943341af624ffeb02aca9d2"

bcs = []
add = bcs.append

# ---- removed top-level names and packages ---------------------------------
add(bc(0,
       "qiskit.execute and qiskit.execute_function were removed. qiskit/__init__.py at 1.0.2 no longer "
       "imports execute, and qiskit/execute_function.py exists at 0.25.0 but not at 1.0.2. In 0.25.0 "
       "execute() is transpile() followed by backend.run(), so that is the direct replacement.",
       [note("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml") + " (tag 1.0.2)",
        "qiskit/__init__.py" + SRC_OLD + " line 87 (from qiskit.execute_function import execute)",
        "qiskit/execute_function.py" + SRC_OLD + " lines 304 and 358 (transpile, backend.run)"],
       "alias_removal", "reference",
       [tgt("qiskit.execute"), tgt("qiskit.execute_function")],
       "Before: `from qiskit import execute; job = execute(qc, backend, shots=1024)`\n"
       "After: `from qiskit import transpile; job = backend.run(transpile(qc, backend), shots=1024)`",
       "The 0.25.0 execute() body is the replacement shown, but the 1.0 backend's run() signature and "
       "options must be checked per backend (BackendV1.run(run_input, **options) at 1.0.2)."))

add(bc(1,
       "qiskit.BasicAer (top-level alias) and the qiskit.providers.basicaer package were removed. "
       "Present at 0.25.0 (qiskit/__init__.py line 81, qiskit/providers/basicaer/). Absent at 1.0.2; "
       "qiskit.providers.basic_provider exists there.",
       [note("0.45/h_basic_aer-3fc5e6776f0de9c1.yaml") + " (tag 1.0.2)",
        "qiskit/providers/basic_provider/" + SRC_NEW,
        "qiskit/__init__.py" + SRC_OLD + " line 81"],
       "alias_removal", "reference",
       [tgt("qiskit.BasicAer"), tgt("qiskit.providers.basicaer")],
       "Before: `from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator')`\n"
       "After: `from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator')`",
       "Backend name and basis-gate set differ from BasicAer; the replacement's basis set and option "
       "names must be checked against the client's use (the 0.45 note lists QasmSimulator's gate set changes)."))

add(bc(2,
       "qiskit.__qiskit_version__ was removed. It is defined at 0.25.0 (qiskit/__init__.py line 94) and "
       "no longer defined anywhere in qiskit/ at 1.0.2.",
       [note("0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml") + " (tag 1.0.2)",
        "qiskit/__init__.py" + SRC_OLD + " line 94"],
       "alias_removal", "reference", [tgt("qiskit.__qiskit_version__")],
       "Before: `qiskit.__qiskit_version__['qiskit-terra']`\n"
       "After: use `importlib.metadata.version('qiskit')` or `qiskit.__version__`.",
       "The note says the version table no longer includes qiskit-terra; it does not name a direct "
       "replacement. `qiskit.__version__` is set in qiskit/version.py at 1.0.2; confirm the client's use before adapting."))

add(bc(3,
       "qiskit.opflow was removed. The package exists at 0.25.0 and is absent at 1.0.2. The "
       "migration guide at 0.25.0 moves its operators to qiskit.quantum_info and its expectations and "
       "gradients to qiskit.primitives.",
       [note("0.45/deprecate-extensions-d7ab3fca19962e2e.yaml") + " (context)",
        "docs/migration_guides/opflow_migration.rst" + SRC_OLD + " (TL;DR and mapping table)",
        "docs/migration_guides/index.rst" + SRC_OLD],
       None, "reference", [tgt("qiskit.opflow")],
       "Operators: `PauliSumOp` -> `qiskit.quantum_info.SparsePauliOp`; `Pauli` operators -> `qiskit.quantum_info.Pauli`.\n"
       "Expectations: opflow `PauliExpectation`/`CircuitSampler` -> `qiskit.primitives.Estimator().run(circuits, observables)`.",
       "Per-class mappings are in the 0.25.0 guide and are not reproduced here; each usage must be mapped from that "
       "table (the TL;DR names the target modules but not every class)."))

add(bc(4,
       "qiskit.algorithms was removed. It is absent at 1.0.2 and present at 0.25.0; the 1.0 note says the "
       "primitive-based algorithms moved to the standalone package qiskit_algorithms.",
       [note("1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml") + " (tag 1.0.2)",
        "docs/migration_guides/algorithms_migration.rst" + SRC_OLD],
       None, "reference", [tgt("qiskit.algorithms")],
       "Before: `from qiskit.algorithms import VQE`\nAfter: `from qiskit_algorithms import VQE` (standalone package)",
       "qiskit_algorithms is not in the library clone, so its API and class names were not verified here. "
       "The 0.25.0 algorithms guide maps legacy algorithms to it, but the mapping must be checked against qiskit_algorithms itself."))

add(bc(5,
       "qiskit.utils.QuantumInstance was removed. It is exported from qiskit.utils at 0.25.0 and "
       "qiskit/utils/quantum_instance.py is absent at 1.0.2.",
       [note("0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml") + " (context)",
        "docs/migration_guides/qi_migration.rst" + SRC_OLD + " (table)",
        "qiskit/utils/__init__.py" + SRC_OLD + " line 62"],
       "class_removal", "reference",
       [tgt("qiskit.utils.QuantumInstance"), tgt("qiskit.utils.quantum_instance")],
       "QuantumInstance.execute -> qiskit.primitives.Sampler().run(...) or Estimator().run(...)\n"
       "QuantumInstance.transpile -> qiskit.compiler.transpile\n"
       "QuantumInstance.assemble -> qiskit.compiler.assemble",
       None))

add(bc(6,
       "qiskit.utils.algorithm_globals was removed from qiskit.utils. The name is exported at 0.25.0 "
       "(qiskit/utils/__init__.py line 82) and qiskit/utils/algorithm_globals.py is absent at 1.0.2.",
       [note("0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml") + " (tag 1.0.2)",
        "qiskit/utils/__init__.py" + SRC_NEW],
       "alias_removal", "reference", [tgt("qiskit.utils.algorithm_globals")],
       "Before: `from qiskit.utils import algorithm_globals`\n"
       "After: `from qiskit_algorithms.utils import algorithm_globals` (standalone package)",
       "The note names qiskit_algorithms.utils as the new home; that package is not in the clone and was not verified."))

add(bc(7,
       "qiskit.utils.validation was removed. It exists at 0.25.0 and is absent at 1.0.2.",
       [note("0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml") + " (tag 1.0.2)",
        "qiskit/utils/validation.py" + SRC_OLD],
       None, "reference", [tgt("qiskit.utils.validation")],
       "Before: `from qiskit.utils.validation import ...`\nAfter: `from qiskit_algorithms.utils import validation` (standalone package)",
       "No in-repo replacement; the destination package was not verified against the clone."))

add(bc(8,
       "The qiskit.tools package was removed (qiskit.tools.jupyter, qiskit.tools.monitor, "
       "qiskit.tools.events, qiskit.tools.parallel, qiskit.tools.visualization). It exists at 0.25.0 and "
       "is absent at 1.0.2. The 1.0.2 qiskit/__init__.py comment says qiskit.tools is absent in 1.0+.",
       [note("0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml") + " (context)",
        "qiskit/__init__.py" + SRC_NEW + " (comment on qiskit.tools)",
        "qiskit/tools/ tree" + SRC_OLD],
       None, "reference", [tgt("qiskit.tools")],
       "", "No replacement is named in the clone (the Jupyter/monitor helpers have no 1.0.2 counterpart here). "
           "Each use must be checked and moved to the package that now provides it, which is not in the clone."))

add(bc(9,
       "qiskit.test was removed. The package exists at 0.25.0 (test helpers such as QiskitTestCase) and is absent at 1.0.2.",
       ["qiskit/test/" + SRC_OLD + " (present)", "qiskit/ tree" + SRC_NEW + " (absent)"],
       None, "reference", [tgt("qiskit.test")],
       "", "No upgrade note in the release notes names the replacement; test helpers must be vendored or taken from the "
           "upstream test suite. Not verified in the clone."))

add(bc(10,
       "qiskit.extensions was removed. UnitaryGate, Initialize, Isometry, HamiltonianGate, DiagonalGate, "
       "UCGate, UCRXGate, UCRYGate, UCRZGate and MCGupDiag were moved to qiskit.circuit.library, and "
       "Snapshot/SingleQubitUnitary were deprecated. qiskit/extensions/ exists at 0.25.0 and is absent at 1.0.2.",
       [note("0.45/deprecate-extensions-d7ab3fca19962e2e.yaml") + " (tag 1.0.2)",
        "qiskit/circuit/library/__init__.py" + SRC_NEW + " (exports UnitaryGate, Initialize, Isometry, HamiltonianGate, DiagonalGate, UCGate, UCRXGate)"],
       "alias_removal", "reference", [tgt("qiskit.extensions")],
       "Before: `from qiskit.extensions import UnitaryGate, Initialize, Isometry`\n"
       "After: `from qiskit.circuit.library import UnitaryGate, Initialize, Isometry`",
       "Snapshot has no circuit.library equivalent (see the snapshot BC). ExtensionError was not confirmed "
       "at 1.0.2; the client must not rely on it."))

# ---- QuantumCircuit methods -------------------------------------------------
add(bc(11,
       "QuantumCircuit.snapshot was removed. At 0.25.0 it is attached by qiskit/extensions/simulator/snapshot.py "
       "(QuantumCircuit.snapshot = snapshot). No QuantumCircuit.snapshot exists at 1.0.2.",
       [note("0.45/deprecate-extensions-d7ab3fca19962e2e.yaml") + " (tag 1.0.2)",
        "qiskit/extensions/simulator/snapshot.py" + SRC_OLD + " line 109"],
       "method_removal", "call", members(QC, ["snapshot"], uncertain=True),
       "Before: `qc.snapshot('label')`\nAfter: no in-repo replacement; the note says Snapshot was superseded by Qiskit Aer save instructions (external).",
       "Qiskit Aer save instructions are outside the library clone; the migration cannot be confirmed here."))

add(bc(12,
       "QuantumCircuit methods attached by qiskit/extensions were removed: squ, diagonal, hamiltonian, "
       "isometry, iso, uc, ucrx, ucry and ucrz. Each is assigned at 0.25.0 (e.g. QuantumCircuit.diagonal = diagonal) and none is defined at 1.0.2.",
       [note("0.45/deprecate-extensions-d7ab3fca19962e2e.yaml") + " (tag 1.0.2)",
        note("0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml") + " (context)",
        "qiskit/extensions/quantum_initializer/" + "squ.py, diagonal.py, isometry.py, uc.py" + SRC_OLD],
       "method_removal", "call",
       members(QC, ["squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"], uncertain=True),
       "Before: `qc.isometry(matrix, qubits)` (and the same for diagonal, hamiltonian, uc, ucrx, ucry, ucrz, squ)\n"
       "After: `qc.append(Isometry(matrix), qubits)` (and DiagonalGate, HamiltonianGate, UCGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate)",
       "The note lists the classes that replace these methods but not the argument mapping per method. The class "
       "constructor arguments must be checked against the 0.25.0 method body before adapting each call. "
       "squ is named in the note as the one covered by UnitaryGate."))

add(bc(13,
       "QuantumCircuit.bind_parameters was removed. It exists at 0.25.0 (quantumcircuit.py) and is absent at 1.0.2. "
       "The 0.45 note says it was deprecated and can be replaced by assign_parameters.",
       [note("0.45/deprecate-bind-parameters-283c94069e8a9142.yaml") + " (tag 1.0.2)",
        "qiskit/circuit/quantumcircuit.py" + SRC_OLD + " (def bind_parameters)"],
       "method_removal", "call", members(QC, ["bind_parameters"], uncertain=True),
       "Before: `qc.bind_parameters(values)`\nAfter: `qc.assign_parameters(values)`",
       None))

add(bc(14,
       "QuantumCircuit gate aliases were removed: cnot, toffoli, fredkin, mct and i. They exist at 0.25.0 "
       "(quantumcircuit.py) and are absent at 1.0.2, where cx, ccx, cswap, mcx and id exist.",
       [note("0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml") + " (tag 1.0.2)",
        "qiskit/circuit/quantumcircuit.py" + SRC_NEW + " (def cx, ccx, cswap, mcx, id)"],
       "method_removal", "call", members(QC, ["cnot", "toffoli", "fredkin", "mct", "i"], uncertain=True),
       "Before: `qc.cnot(0, 1)`, `qc.toffoli(0,1,2)`, `qc.fredkin(0,1,2)`, `qc.mct([0,1],2)`, `qc.i(0)`\n"
       "After: `qc.cx(0, 1)`, `qc.ccx(0,1,2)`, `qc.cswap(0,1,2)`, `qc.mcx([0,1],2)`, `qc.id(0)`",
       None))

add(bc(15,
       "QuantumCircuit.header and QuantumCircuit.extension_lib were removed. At 0.25.0 they are class "
       "attributes (header = 'OPENQASM 2.0;', extension_lib = 'include \"qelib1.inc\";'). Neither exists at 1.0.2.",
       [note("0.45/qasm2-new-api-4e1e4803d6a5a175.yaml") + " (tag 1.0.2)",
        "qiskit/circuit/quantumcircuit.py" + SRC_OLD + " lines 217-218"],
       "field_removal", "read", members(QC, ["header", "extension_lib"]),
       "", "The note states no alternative is provided; these were internal. Clients reading them must drop the reads."))

# ---- quantum_info -----------------------------------------------------------
add(bc(16,
       "Pauli constructor arguments were removed: the separate symplectic arrays x and z (positional "
       "Pauli(z, x)), the keyword z and the keyword label. At 0.25.0 the signature is "
       "__init__(data, x=None, *, z=None, label=None); at 1.0.2 it is __init__(data) only.",
       [note("0.45/remove_8070-09b64e3a2aca1c2d.yaml") + " (tag 1.0.2)",
        "qiskit/quantum_info/operators/symplectic/pauli.py" + SRC_OLD + " line 159",
        "qiskit/quantum_info/operators/symplectic/pauli.py" + SRC_NEW + " line 161"],
       "optional_param_removal", "call", [tgt(f, "__init__") for f in PAULI],
       "Before: `Pauli(z, x)`, `Pauli(z=z, x=x)`, `Pauli(label='XYZ')`\n"
       "After: `Pauli((z, x))`, `Pauli((z, x))`, `Pauli('XYZ')`",
       None))

add(bc(17,
       "The module path qiskit.quantum_info.operators.pauli was removed. qiskit/quantum_info/operators/pauli.py "
       "exists at 0.25.0 and is absent at 1.0.2. Pauli is still exported from qiskit.quantum_info.",
       [note("0.45/remove_8070-09b64e3a2aca1c2d.yaml") + " (tag 1.0.2)",
        "qiskit/quantum_info/operators/pauli.py" + SRC_OLD],
       None, "reference", [tgt("qiskit.quantum_info.operators.pauli")],
       "Before: `from qiskit.quantum_info.operators.pauli import Pauli`\nAfter: `from qiskit.quantum_info import Pauli`",
       None))

add(bc(18,
       "PauliTable and StabilizerTable were removed, together with their modules (symplectic/pauli_table.py "
       "and stabilizer_table.py). Both are exported from qiskit.quantum_info at 0.25.0.",
       [note("0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml") + " (tag 1.0.2)",
        "qiskit/quantum_info/__init__.py" + SRC_OLD + " lines 135-138"],
       "class_removal", "reference",
       [tgt("qiskit.quantum_info.PauliTable"), tgt("qiskit.quantum_info.StabilizerTable"),
        tgt("qiskit.quantum_info.operators.symplectic.pauli_table"),
        tgt("qiskit.quantum_info.operators.symplectic.stabilizer_table")],
       "Before: `PauliTable`, `StabilizerTable`\nAfter: `PauliList` (qiskit.quantum_info)",
       "The note names PauliList as the replacement. PauliTable and StabilizerTable have different "
       "methods and return types, so each use needs manual adaptation."))

add(bc(19,
       "random_pauli_table and random_stabilizer_table were removed from qiskit.quantum_info (and their "
       "module, symplectic/random.py, keeps random_pauli_list). Both exist at 0.25.0; only random_pauli_list is defined at 1.0.2.",
       [note("0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml") + " (tag 1.0.2)",
        note("0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml") + " (random_stabilizer_table)",
        "qiskit/quantum_info/operators/symplectic/random.py" + SRC_OLD + " lines 91, 120"],
       "method_removal", "reference",
       [tgt("qiskit.quantum_info.random_pauli_table"), tgt("qiskit.quantum_info.random_stabilizer_table"),
        tgt("qiskit.quantum_info.operators.symplectic.random.random_pauli_table"),
        tgt("qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table")],
       "Before: `random_pauli_table(n)`, `random_stabilizer_table(n)`\nAfter: `random_pauli_list(n)`",
       "random_pauli_list returns a PauliList, not a table; the note does not say the return values are interchangeable. Check each use."))

add(bc(20,
       "The pauli_list argument of pauli_basis was removed. At 0.25.0 pauli_basis(num_qubits, weight=False, "
       "pauli_list=None); at 1.0.2 pauli_basis(num_qubits, weight=False).",
       [note("0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml") + " (tag 1.0.2)",
        "qiskit/quantum_info/operators/symplectic/pauli_utils.py" + SRC_OLD + " line 28",
        "qiskit/quantum_info/operators/symplectic/pauli_utils.py" + SRC_NEW + " line 21"],
       "optional_param_removal", "call",
       [tgt("qiskit.quantum_info.pauli_basis"), tgt("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis")],
       "", "The note gives no replacement for pauli_list. Filtering the basis must be done by the client after the call."))

# ---- transpiler ------------------------------------------------------------
add(bc(21,
       "The BIPMapping routing pass was removed. It is exported from qiskit.transpiler.passes at 0.25.0 "
       "(via .routing) and qiskit/transpiler/passes/routing/bip_mapping.py is absent at 1.0.2. The 0.45 note says it "
       "moved to the external plugin qiskit-bip-mapper.",
       [note("0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml") + " (tag 1.0.2)",
        "qiskit/transpiler/passes/__init__.py" + SRC_OLD + " line 202"],
       "class_removal", "reference",
       [tgt("qiskit.transpiler.passes.BIPMapping"), tgt("qiskit.transpiler.passes.routing.bip_mapping")],
       "Before: `from qiskit.transpiler.passes import BIPMapping`\nAfter: install qiskit-bip-mapper and use it as a transpiler routing plugin (per the note's link)",
       "The plugin's API and how transpile() selects it were not verified in the clone."))

add(bc(22,
       "The passes CXDirection and CheckCXDirection were removed. Both exist at 0.25.0 "
       "(transpiler/passes/utils/cx_direction.py and check_cx_direction.py) and are absent at 1.0.2.",
       [note("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml") + " (tag 1.0.2)",
        "qiskit/transpiler/passes/utils/cx_direction.py" + SRC_OLD,
        "qiskit/transpiler/passes/__init__.py" + SRC_NEW + " (GateDirection, CheckGateDirection exported)"],
       "class_removal", "reference",
       [tgt("qiskit.transpiler.passes.CXDirection"), tgt("qiskit.transpiler.passes.CheckCXDirection"),
        tgt("qiskit.transpiler.passes.utils.cx_direction"), tgt("qiskit.transpiler.passes.utils.check_cx_direction")],
       "Before: `CXDirection(coupling_map)`, `CheckCXDirection(coupling_map)`\n"
       "After: `GateDirection(coupling_map)`, `CheckGateDirection(coupling_map)`",
       None))

add(bc(23,
       "The Unroller transpiler pass was removed. It is exported from qiskit.transpiler.passes at 0.25.0 "
       "and qiskit/transpiler/passes/basis/unroller.py is absent at 1.0.2. The 0.45 note gives BasisTranslator plus "
       "UnrollCustomDefinitions as the replacement.",
       [note("0.45/deprecate-unroller-2081d35d6d83e7e9.yaml") + " (tag 1.0.2)",
        "qiskit/transpiler/passes/__init__.py" + SRC_NEW + " (BasisTranslator, UnrollCustomDefinitions)"],
       "class_removal", "reference",
       [tgt("qiskit.transpiler.passes.Unroller"), tgt("qiskit.transpiler.passes.basis.unroller")],
       "Before: `PassManager([Unroller(basis)])`\n"
       "After: `PassManager([UnrollCustomDefinitions(sel, basis_gates=basis), BasisTranslator(sel, target_basis=basis)])` "
       "with `sel = qiskit.circuit.equivalence_library.SessionEquivalenceLibrary`",
       None))

add(bc(24,
       "The translation_method value 'unroller' is no longer a built-in in the preset pass managers. At 0.25.0 "
       "the string 'unroller' appears in preset_passmanagers; at 1.0.2 no 'unroller' string exists there, and "
       "the default translation method is 'translator'.",
       [note("0.45/deprecate-unroller-2081d35d6d83e7e9.yaml") + " (tag 1.0.2)",
        "qiskit/transpiler/preset_passmanagers/builtin_plugins.py" + SRC_NEW + " (method='translator', default 'translator')"],
       None, "call", [tgt(f) for f in TRANSPILE],
       "Before: `transpile(qc, backend, translation_method='unroller')`\n"
       "After: `transpile(qc, backend, translation_method='translator')` (the default)",
       "The value check was not traced into the plugin code; the no-filter form matches every transpile call, "
       "so each must be checked for translation_method='unroller'."))

add(bc(25,
       "The preset pass managers for optimization levels 1-3 no longer run RemoveResetInZeroState. At 0.25.0 "
       "they call generate_pre_op_passmanager(remove_reset_in_zero=True); at 1.0.2 they pass False. Initial "
       "resets are kept, so circuit output can differ from 0.25.0.",
       [note("0.45/keep-initial-resets-a5f75cb16c8edb57.yaml") + " (tag 1.0.2)",
        "qiskit/transpiler/preset_passmanagers/level1.py" + SRC_OLD + " lines 235-238",
        "qiskit/transpiler/preset_passmanagers/level1.py" + SRC_NEW + " line 88"],
       None, "call", [tgt(f) for f in TRANSPILE],
       "", "The behaviour change is on every transpile call at levels 1-3, so no filter is written. To keep the old "
           "output, add RemoveResetInZeroState to a custom PassManager; the client must decide per call site."))

add(bc(26,
       "DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs or cargs. "
       "At 0.25.0 None was replaced by () (qargs = tuple(qargs) if qargs is not None else ()); at 1.0.2 "
       "tuple(None) raises TypeError.",
       [note("0.45/dag-deprecate-none-args-e6ef868148da275d.yaml") + " (tag 1.0.2)",
        "qiskit/dagcircuit/dagcircuit.py" + SRC_OLD + " lines 660-661",
        "qiskit/dagcircuit/dagcircuit.py" + SRC_NEW + " lines 659-660"],
       None, "call",
       members(DAG, ["apply_operation_back", "apply_operation_front"], uncertain=True),
       "Before: `dag.apply_operation_back(op, None, None)`\nAfter: `dag.apply_operation_back(op, (), ())`",
       None))

add(bc(27,
       "qiskit.scheduler.utils was removed. format_meas_map, measure and measure_all were moved "
       "to qiskit.pulse.utils and qiskit.pulse.macros. qiskit/scheduler/utils.py exists at 0.25.0 and is absent at 1.0.2.",
       [note("0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml") + " (tag 1.0.2)",
        note("0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml") + " (context)",
        "qiskit/pulse/macros.py" + SRC_NEW + " (measure, measure_all)",
        "qiskit/pulse/utils.py" + SRC_NEW + " (format_meas_map)"],
       "method_removal", "reference", [tgt("qiskit.scheduler.utils")],
       "Before: `from qiskit.scheduler.utils import measure, measure_all, format_meas_map`\n"
       "After: `from qiskit.pulse.macros import measure, measure_all`; `from qiskit.pulse.utils import format_meas_map`",
       None))

add(bc(28,
       "The rho argument (keyword-only) was removed from plot_state_hinton, plot_bloch_multivector, plot_state_city, "
       "plot_state_paulivec and plot_state_qsphere. At 0.25.0 each has `*, rho=None`; at 1.0.2 the rho parameter is "
       "gone, so passing rho= raises TypeError.",
       [note("0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml") + " (tag 1.0.2)",
        "qiskit/visualization/state_visualization.py" + SRC_OLD + " (keyword-only rho=None in each signature)"],
       "optional_param_removal", "call",
       [tgt(f"qiskit.visualization.{f}") for f in
        ["plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"]],
       "Before: `plot_state_hinton(rho=dm)`\nAfter: `plot_state_hinton(state=dm)`",
       None, arg_filters={"keywords": ["rho"]}))

add(bc(29,
       "Standard-library singleton gates are immutable. At 1.0.2 SingletonGate/SingletonControlledGate "
       "instances raise TypeError on attribute assignment (singleton.py __setattr__), so label, duration, "
       "unit (and ctrl_state for controlled gates) can no longer be set after construction. At 0.25.0 "
       "these were settable. type(XGate()) is XGate is also no longer True; that use is not locatable "
       "and is covered only by this note.",
       [note("0.45/singletons-83782de8bd062cbc.yaml") + " (tag 1.0.2)",
        "qiskit/circuit/singleton.py" + SRC_NEW + " (_SingletonBase __setattr__ raises TypeError)",
        "qiskit/circuit/library/standard_gates/x.py" + SRC_NEW + " (class XGate(SingletonGate))"],
       None, "write",
       [t for c in SINGLETON_CLASSES for t in
        (members([f"qiskit.circuit.library.{c}", f"qiskit.circuit.library.standard_gates.{c}"],
                 ["label", "duration", "unit"])
         + (members([f"qiskit.circuit.library.{c}", f"qiskit.circuit.library.standard_gates.{c}"],
                    ["ctrl_state"]) if c in SINGLETON_CONTROLLED else []))],
       "Before: `g = XGate(); g.label = 'x'`\nAfter: `g = XGate(label='x')`, or `g = XGate().to_mutable(); g.label = 'x'`",
       None))

add(bc(30,
       "InstructionDurations.get no longer accepts Qubit objects for qubits (only int or list[int]). At 0.25.0 "
       "_is_deprecated_qubits_argument accepted Qubit and list[Qubit]; that check is absent at 1.0.2.",
       [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml") + " (tag 1.0.2)",
        "qiskit/transpiler/instruction_durations.py" + SRC_OLD + " lines 19-28",
        "qiskit/transpiler/instruction_durations.py" + SRC_NEW + " line 168"],
       None, "call",
       [tgt("qiskit.transpiler.InstructionDurations", "get"),
        tgt("qiskit.transpiler.instruction_durations.InstructionDurations", "get")],
       "Before: `durations.get('x', [Qubit])`\nAfter: `durations.get('x', [0])` (integer qubit indices)",
       None))

add(bc(31,
       "PulseBackendConfiguration.control no longer accepts the channel argument. At 0.25.0 "
       "control(qubits=None, channel=None); at 1.0.2 control(qubits=None).",
       [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml") + " (tag 1.0.2)",
        "qiskit/providers/models/backendconfiguration.py" + SRC_OLD + " line 842",
        "qiskit/providers/models/backendconfiguration.py" + SRC_NEW + " line 832"],
       "optional_param_removal", "call",
       [tgt("qiskit.providers.models.PulseBackendConfiguration", "control"),
        tgt("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control")],
       "Before: `config.control(channel=0)`\nAfter: `config.control(qubits=[0])`",
       None))

add(bc(32,
       "CouplingMap.subgraph was removed. It exists at 0.25.0 (coupling.py line 134) and is absent at 1.0.2, "
       "where only reduce(mapping, check_if_connected=True) is defined.",
       [note("0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml") + " (tag 1.0.2)",
        "qiskit/transpiler/coupling.py" + SRC_OLD + " line 134",
        "qiskit/transpiler/coupling.py" + SRC_NEW + " line 254"],
       "method_removal", "call",
       [tgt("qiskit.transpiler.CouplingMap", "subgraph"), tgt("qiskit.transpiler.coupling.CouplingMap", "subgraph")],
       "Before: `cmap.subgraph(nodes)`\nAfter: `cmap.reduce(nodes)`",
       None))

add(bc(33,
       "The to_dict method was removed from AlignmentKind, AlignEquispaced and AlignFunc (pulse transforms). "
       "Each has to_dict at 0.25.0 (alignments.py lines 49, 334, 420) and none at 1.0.2.",
       [note("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml") + " (tag 1.0.2)",
        "qiskit/pulse/transforms/alignments.py" + SRC_OLD + " lines 49, 334, 420"],
       "method_removal", "call",
       [t for c in ["AlignmentKind", "AlignEquispaced", "AlignFunc"] for t in
        (tgt(f"qiskit.pulse.transforms.{c}", "to_dict"), tgt(f"qiskit.pulse.transforms.alignments.{c}", "to_dict"))],
       "", "The note names no replacement; serialization of alignment objects must be rebuilt by the client. Not verified."))

add(bc(34,
       "ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed. Both exist at 0.25.0 "
       "(pulse/schedule.py) and are absent at 1.0.2.",
       [note("1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml") + " (tag 1.0.2)",
        "qiskit/pulse/schedule.py" + SRC_OLD],
       "method_removal", "call",
       [t for e in ["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"]
        for t in (tgt(e, "scoped_parameters"), tgt(e, "search_parameters"))],
       "Before: `block.scoped_parameters()` / `block.search_parameters(name)`\n"
       "After: `block.parameters`; iterate `block.references` and compare with each subroutine's `.parameters`",
       None))

add(bc(35,
       "Legacy circuit-injecting pulse builder functions were removed from qiskit.pulse.builder: call_gate, cx, u1, "
       "u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings and "
       "circuit_scheduler_settings. All exist at 0.25.0 (pulse/builder.py) and none at 1.0.2.",
       [note("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml") + " (tag 1.0.2)",
        "qiskit/pulse/builder.py" + SRC_OLD + " lines 1200-2711",
        "qiskit/pulse/builder.py" + SRC_NEW + " (no such def)"],
       "method_removal", "reference",
       [tgt("qiskit.pulse.builder." + f) for f in
        ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings",
         "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]],
       "Before: `with pulse.build(backend): pulse.cx(0, 1)`\n"
       "After: build the schedule from pulse instructions; to reuse a circuit, schedule it with `qiskit.schedule(qc, backend)` and `pulse.call(sched)`",
       None))

add(bc(36,
       "pulse.builder.build no longer accepts default_transpiler_settings or default_circuit_scheduler_settings. "
       "At 0.25.0 build(...) takes both; at 1.0.2 the signature has neither.",
       [note("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml") + " (tag 1.0.2)",
        "qiskit/pulse/builder.py" + SRC_OLD + " line 945"],
       "optional_param_removal", "call",
       [tgt("qiskit.pulse.builder.build"), tgt("qiskit.pulse.build")],
       "Before: `pulse.build(backend, default_transpiler_settings={...})`\nAfter: remove the argument",
       None))

add(bc(37,
       "SuzukiTrotter with an odd order no longer warns; it raises ValueError. At 0.25.0 the constructor applies a "
       "deprecate_arg predicate (order % 2 == 1) and warns; at 1.0.2 it raises.",
       [note("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml") + " (context)",
        "qiskit/synthesis/evolution/suzuki_trotter.py" + SRC_OLD + " lines 53-64",
        "qiskit/synthesis/evolution/suzuki_trotter.py" + SRC_NEW + " lines 79-83"],
       None, "call",
       [tgt("qiskit.synthesis.SuzukiTrotter", "__init__"), tgt("qiskit.synthesis.evolution.SuzukiTrotter", "__init__")],
       "Before: `SuzukiTrotter(order=3)`\nAfter: `SuzukiTrotter(order=2)` (or any even order)",
       None))

add(bc(38,
       "Gate.control() may now produce a different definition: it no longer uses the Unroller pass. The "
       "result is unitary-equivalent to the previous one but not identical, so code that inspects the "
       "definition can change behaviour.",
       [note("0.45/deprecate-unroller-2081d35d6d83e7e9.yaml") + " (tag 1.0.2)"],
       None, "call", [tgt("qiskit.circuit.Gate", "control"), tgt("qiskit.circuit.gate.Gate", "control")],
       "",
       "No source-level change to Gate.control's signature was confirmed. The impact is only on code that depends on the "
       "exact definition; the client must decide per call site."))

add(bc(39,
       "timeline_drawer raises VisualizationError for a circuit that is not scheduled. At 0.25.0 it only warned "
       "(DeprecationWarning, timeline/core.py line 157); at 1.0.2 it raises (line 174).",
       [note("0.45/fix-timeline-draw-unscheduled-warning-873f7a24c6b51e2c.yaml") + " (tag 1.0.2)",
        "qiskit/visualization/timeline/core.py" + SRC_OLD + " line 157",
        "qiskit/visualization/timeline/core.py" + SRC_NEW + " line 174"],
       None, "call", [tgt("qiskit.visualization.timeline_drawer")],
       "Before: `timeline_drawer(unscheduled_qc)`\n"
       "After: `qc = transpile(qc, scheduling_method='alap', instruction_durations=...)` or use ALAPScheduleAnalysis / ASAPScheduleAnalysis",
       None))

add(bc(40,
       "The default matplotlib style for QuantumCircuit.draw(output='mpl') changed from 'iqx' to 'iqp'; a "
       "FutureWarning is issued when style is not given. The old look is available as style='clifford'.",
       [note("0.45/change-mpl-default-55c19d84713f276c.yaml") + " (tag 1.0.2)",
        "qiskit/circuit/quantumcircuit.py" + SRC_NEW + " line 1660 (style=None, positional index 3)",
        "qiskit/visualization/circuit/circuit_visualization.py" + SRC_NEW + " lines 101, 113"],
       None, "call", members(QC, ["draw"]),
       "Before: `qc.draw('mpl')` (style 'iqx')\nAfter: `qc.draw('mpl', style='clifford')` to keep the old look, or `style='iqp'`",
       None, arg_filters={"omits": [{"name": "style", "position": 3}]}))

# ---- primitives and qobj ---------------------------------------------------
add(bc(41,
       "PrimitiveJob.submit was removed. It is a method of PrimitiveJob at 0.25.0 (primitive_job.py line 44) and "
       "is absent at 1.0.2. The 1.0 note says it was not meant to be public.",
       [note("1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml") + " (tag 1.0.2; deprecations_primitives section)",
        "qiskit/primitives/primitive_job.py" + SRC_OLD + " line 44"],
       "method_removal", "call",
       [tgt("qiskit.primitives.PrimitiveJob", "submit"), tgt("qiskit.primitives.primitive_job.PrimitiveJob", "submit")],
       "", "The note gives no replacement; the client's call to submit() must be checked against the 1.0.2 PrimitiveJob lifecycle."))

add(bc(42,
       "The Qobj class was removed from qiskit.qobj. Present at 0.25.0 (the base of QasmQobj and PulseQobj); "
       "at 1.0.2 qiskit/qobj/__init__.py documents only QasmQobj and PulseQobj.",
       [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml") + " (tag 1.0.2)",
        "qiskit/qobj/__init__.py" + SRC_NEW],
       "class_removal", "reference", [tgt("qiskit.qobj.Qobj")],
       "Before: `from qiskit.qobj import Qobj`\nAfter: `from qiskit.qobj import QasmQobj` or `PulseQobj`",
       None))

add(bc(43,
       "qiskit/transpiler/fencedobjs.py (FencedObject) was removed. The 0.45 note says FencedObject is no longer "
       "used in the pass manager framework. The module exists at 0.25.0 and is absent at 1.0.2.",
       [note("0.45/add-passmanager-module-3ae30cff52cb83f1.yaml") + " (tag 1.0.2)",
        "qiskit/transpiler/fencedobjs.py" + SRC_OLD],
       "class_removal", "reference",
       [tgt("qiskit.transpiler.fencedobjs"), tgt("qiskit.transpiler.fencedobjs.FencedObject")],
       "", "The note removes the wrapper but gives no replacement; client code using FencedObject must drop it."))

# ---- environment and dependency BCs (not locatable) -------------------------
add(bc(44,
       "psutil is no longer a dependency of qiskit. requirements.txt at 0.25.0 lists psutil>=5 and 1.0.2 does not. "
       "parallel_map (and transpile, PassManager.run) now choose the number of processes differently. The "
       "num_processes argument and QISKIT_NUM_PROCS are the new controls.",
       [note("1.0/psutil-dependancy-removed-bf5366f516d92378.yaml") + " (tag 1.0.2)",
        "requirements.txt" + SRC_OLD + " (psutil>=5)", "requirements.txt" + SRC_NEW + " (no psutil)"],
       None, "environment", None,
       "", None))

add(bc(45,
       "symengine is now a hard requirement on all platforms (requirements.txt at 1.0.2: symengine>=0.11; at 0.25.0 "
       "it was pinned symengine>=0.9,<0.10 on some platforms and optional elsewhere). i686 Linux, 32-bit Windows "
       "and s390x must build symengine from source; Rust MSRV is 1.70 for building from source; macOS >= 10.12 for wheels.",
       [note("1.0/symengine_1-c907ed541eeb9a02.yaml") + " (tag 1.0.2)",
        note("1.0/platform-support-f7f693aaf5dec044.yaml") + " (tag 1.0.2)",
        note("1.0/bump-msrv-f1449061b057cac5.yaml") + " (tag 1.0.2)",
        "requirements.txt" + SRC_NEW],
       None, "environment", None,
       "", None))

add(bc(46,
       "Dependency floors and pins changed: rustworkx>=0.14.0 (was >=0.13.0) and numpy>=1.17,<2 (new upper bound). "
       "A client environment with numpy 2.x or rustworkx 0.13 will not install the 1.0.2 release.",
       [note("1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml") + " (tag 1.0.2)",
        "requirements.txt" + SRC_OLD + " (rustworkx>=0.13.0, numpy>=1.17)",
        "requirements.txt" + SRC_NEW + " (rustworkx>=0.14.0, numpy>=1.17,<2)"],
       None, "environment", None,
       "", None))

add(bc(47,
       "Qiskit 1.0.x raises ImportError at import time when the qiskit-terra distribution is installed "
       "alongside it and a pre-1.0 qiskit/tools package is found. The check is in qiskit/__init__.py; "
       "QISKIT_SUPPRESS_1_0_IMPORT_ERROR=1 suppresses it.",
       ["qiskit/__init__.py" + SRC_NEW + " lines 1-35 (import guard)"],
       None, "environment", None,
       "", None))

add(bc(48,
       "plot_gate_map, plot_coupling_map, plot_error_map, and plot_circuit_layout now need graphviz installed; "
       "graphviz is an additional external requirement beyond the optional dependencies these functions had before.",
       [note("0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml") + " (tag 1.0.2)",
        "qiskit/visualization/gate_map.py" + SRC_NEW + " (imports graphviz)"],
       None, "environment", None,
       "", None))

out = {"breaking_changes": bcs}
OUT.write_text(json.dumps(out, indent=2) + "\n")
print(f"wrote {len(bcs)} breaking changes to {OUT}")
