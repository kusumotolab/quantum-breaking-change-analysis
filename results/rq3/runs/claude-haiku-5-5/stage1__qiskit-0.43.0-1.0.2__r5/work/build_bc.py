"""Author bc_final_list.json for qiskit 0.43.0 -> 1.0.2 (Stage 1 scratch script).

Every entry below was checked against the library clone: the symbol exists at
the old tag (0.24.0, a259fd80) and is absent, or changed, at the new tag
(1.0.2, 30a22e48). Entries that could not be confirmed are NOT emitted; they are
listed in stage1_notes.md instead.
"""
import json
import sys

OUT = sys.argv[1]

NOTES = "releasenotes/notes/"
GUIDE = "https://quantum.cloud.ibm.com/docs/en/guides/qiskit-1.0-features (external IBM 1.0 feature-changes guide)"
SRC = "library git 0.24.0(a259fd80)->1.0.2(30a22e48)"


def tgt(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        # The transformer requires an explicit value on every member target.
        t["uncertain"] = bool(uncertain)
    return t


QC = ["qiskit.circuit.QuantumCircuit", "qiskit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]


def qc_members(names, uncertain=True):
    return [tgt(fqn, m, uncertain) for m in names for fqn in QC]


def bc(bc_type, ctype, targets, desc, refs, adapt, flag=False, req="", argf=None):
    co = {"type": ctype, "targets": targets}
    if argf:
        co["argFilters"] = argf
    return {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": req if flag else "",
    }


SINGLETON_GATES = [
    "C3SXGate", "C3XGate", "C4XGate", "CCXGate", "CCZGate", "CHGate", "CSGate", "CSXGate",
    "CSdgGate", "CSwapGate", "CXGate", "CYGate", "CZGate", "DCXGate", "ECRGate", "HGate",
    "IGate", "RC3XGate", "RCCXGate", "SGate", "SXGate", "SXdgGate", "SdgGate", "SwapGate",
    "TGate", "TdgGate", "XGate", "YGate", "ZGate", "iSwapGate",
]

FAKE_PROVIDER_CLASSES = [
    "FakeProvider", "FakeProviderFactory", "FakeProviderForBackendV2",
]
FAKE_TEST_HELPERS = [
    "ConfigurableFakeBackend", "FakeBackend5QV2", "FakeBackendSimple",
    "FakeBackendV2LegacyQubitProps", "FakeMumbaiFractionalCX", "FakeQasmSimulator",
    "FakeJob", "FakeQobj",
]
# Named device/fake backends present at 0.24.0 and absent at 1.0.2 (generated from
# `git grep "^class Fake" <tag> -- qiskit/providers/fake_provider`, set difference).
_fake_all = [l.strip() for l in open(sys.argv[2]) if l.strip()]
FAKE_NAMED = [n for n in _fake_all if n not in FAKE_PROVIDER_CLASSES + FAKE_TEST_HELPERS]

bcs = []

# ---- Top-level package names -------------------------------------------------
bcs.append(bc(
    "method_removal", "reference",
    [tgt("qiskit.execute"), tgt("qiskit.execute_function")],
    "qiskit.execute() and the qiskit.execute_function module were removed in 1.0. "
    f"Source ({SRC}): qiskit/execute_function.py exists at 0.24.0 and not at 1.0.2; "
    "qiskit/__init__.py exports `execute` at 0.24.0 and not at 1.0.2. Deprecated in 0.46 "
    "(IBM migration docs). Removal also dropped execute's qobj_id/qobj_header arguments "
    "(releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml).",
    [f"{SRC}: qiskit/execute_function.py, qiskit/__init__.py",
     GUIDE,
     NOTES + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
    "Before: job = execute(qc, backend, shots=1024)\nAfter: job = backend.run(transpile(qc, backend), shots=1024)  "
    "(transpile-then-run per the IBM 1.0 guide; shots is a backend.run keyword)",
    flag=False,
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.Aer")],
    "The top-level `qiskit.Aer` lazy wrapper was removed in 1.0. Source: qiskit/__init__.py at 0.24.0 "
    "defines `Aer = AerWrapper()`; at 1.0.2 the name is not exported.",
    [f"{SRC}: qiskit/__init__.py", GUIDE],
    "Before: from qiskit import Aer\nAfter: from qiskit_aer import Aer  (qiskit-aer is a separate package)",
))

bcs.append(bc(
    "alias_removal", "reference",
    [tgt("qiskit.BasicAer"), tgt("qiskit.providers.basicaer")],
    "qiskit.BasicAer and the qiskit.providers.basicaer package were removed in 1.0 and replaced by "
    "qiskit.providers.basic_provider (BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, "
    "QasmSimulatorPy->BasicSimulator, UnitarySimulatorPy and StatevectorSimulatorPy removed). Source: "
    "qiskit/providers/basicaer exists at 0.24.0 and not at 1.0.2; qiskit/providers/basic_provider exists at 1.0.2.",
    [f"{SRC}: qiskit/providers/basicaer, qiskit/providers/basic_provider", GUIDE],
    "Before: from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator')\n"
    "After: from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator')",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.__qiskit_version__")],
    "The dict `qiskit.__qiskit_version__` (deprecated in 0.25, when Qiskit became a single package) was removed. "
    f"Source: defined in qiskit/__init__.py at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/__init__.py", NOTES + "0.25/qiskit_version-956916f7b8d7bbb9.yaml"],
    "Before: qiskit.__qiskit_version__['qiskit-terra']\nAfter: qiskit.__version__ (a standard string)",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.tools")],
    "The qiskit.tools package was removed in 1.0 (all of qiskit.tools.*). Source: qiskit/tools exists at 0.24.0, "
    "not at 1.0.2. The IBM guide maps some submodules; jupyter, monitor and events have no replacement.",
    [f"{SRC}: qiskit/tools", GUIDE, NOTES + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],
    "Before: from qiskit.tools.visualization import plot_histogram  /  from qiskit.tools.parallel import parallel_map\n"
    "After: from qiskit.visualization import plot_histogram  /  from qiskit.utils import parallel_map "
    "(qiskit.utils.parallel_map verified at 1.0.2)",
    flag=True,
    req="qiskit.tools.jupyter, qiskit.tools.monitor and qiskit.tools.events/progressbar have no replacement in "
        "the guide (jupyter/monitor were tied to qiskit-ibmq-provider; the guide suggests tqdm for progressbar). "
        "Mapping per submodule not re-verified against new-tag source.",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.extensions")],
    "The qiskit.extensions package was removed in 1.0. Its gate classes moved to qiskit.circuit.library "
    "(UnitaryGate, Isometry, Initialize, DiagonalGate, HamiltonianGate, UCGate, UCPauliRotGate, UCRXGate, "
    "UCRYGate, UCRZGate, MCGupDiag); SingleQubitUnitary and Snapshot were removed, and ExtensionError was removed. "
    f"Source: qiskit/extensions exists at 0.24.0, not at 1.0.2; the moved classes are exported by "
    "qiskit/circuit/library/__init__.py at 1.0.2.",
    [f"{SRC}: qiskit/extensions, qiskit/circuit/library/__init__.py",
     NOTES + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml", GUIDE],
    "Before: from qiskit.extensions import UnitaryGate\nAfter: from qiskit.circuit.library import UnitaryGate",
    flag=True,
    req="Moved names have a drop-in path. SingleQubitUnitary -> UnitaryGate (0.45 deprecation note); Snapshot -> "
        "qiskit-aer save instructions (external, not verifiable here); ExtensionError has no mapping in the "
        "sources. Client code must be checked per name.",
))

# ---- QuantumCircuit ----------------------------------------------------------
bcs.append(bc(
    "method_removal", "reference",
    qc_members(["cnot", "toffoli", "fredkin", "mct", "i"]),
    "The QuantumCircuit gate-name aliases cnot, toffoli, fredkin, mct and i (deprecated in 0.45) were removed. "
    f"Source: defined in qiskit/circuit/quantumcircuit.py at 0.24.0; no def at 1.0.2, while cx, ccx, cswap, mcx and "
    "id are defined there.",
    [f"{SRC}: qiskit/circuit/quantumcircuit.py", NOTES + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml", GUIDE],
    "Before: qc.cnot(0,1); qc.toffoli(0,1,2); qc.fredkin(0,1,2); qc.mct([0,1],2); qc.i(0)\n"
    "After: qc.cx(0,1); qc.ccx(0,1,2); qc.cswap(0,1,2); qc.mcx([0,1],2); qc.id(0)",
))

bcs.append(bc(
    "method_removal", "reference", qc_members(["bind_parameters"]),
    "QuantumCircuit.bind_parameters was removed in 1.0 (deprecated in 0.45). Source: def at 0.24.0; absent at 1.0.2, "
    "where assign_parameters remains.",
    [f"{SRC}: qiskit/circuit/quantumcircuit.py", NOTES + "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml", GUIDE],
    "Before: qc.bind_parameters({theta: 0.5})\nAfter: qc.assign_parameters({theta: 0.5})",
))

bcs.append(bc(
    "method_removal", "reference", qc_members(["qasm"]),
    "QuantumCircuit.qasm() was removed in 1.0. Source: def at 0.24.0; absent at 1.0.2. Replaced by the qasm2 "
    "module, which is defined at 1.0.2 (qasm2.dumps / qasm2.dump).",
    [f"{SRC}: qiskit/circuit/quantumcircuit.py, qiskit/qasm2/__init__.py", GUIDE],
    "Before: s = qc.qasm()\nAfter: from qiskit import qasm2; s = qasm2.dumps(qc)",
))

bcs.append(bc(
    "method_removal", "reference", [tgt("qiskit.circuit.Instruction", "qasm", True),
                                    tgt("qiskit.circuit.instruction.Instruction", "qasm", True)],
    "Instruction.qasm() (and the overrides in subclasses) was removed in 1.0 (deprecated in 0.25). Source: "
    "qiskit/circuit/instruction.py defines `def qasm` at 0.24.0; no such def in qiskit/circuit at 1.0.2.",
    [f"{SRC}: qiskit/circuit/instruction.py", NOTES + "0.25/deprecate-instruction-qasm-9380f721e7bdaf6b.yaml"],
    "No per-instruction replacement is given in the sources. Export the containing circuit with "
    "qiskit.qasm2.dumps(circuit) instead.",
    flag=True,
    req="The 0.25 note states there is no replacement for OpenQASM 2 of an isolated instruction; the fix depends on "
        "how the client used it.",
))

bcs.append(bc(
    "method_removal", "reference",
    qc_members(["snapshot"]),
    "QuantumCircuit.snapshot was removed in 1.0. It was attached by qiskit/extensions/simulator/snapshot.py at "
    "0.24.0 (`QuantumCircuit.snapshot = snapshot`); absent at 1.0.2.",
    [f"{SRC}: qiskit/extensions/simulator/snapshot.py", GUIDE],
    "Replaced by qiskit-aer save instructions (external package; not verifiable in this clone).",
    flag=True,
    req="Aer save-instruction mapping is outside this library clone; not verified.",
))

bcs.append(bc(
    "method_removal", "reference", qc_members(["squ"]),
    "QuantumCircuit.squ (single-qubit unitary) was removed in 1.0. It was attached by "
    "qiskit/extensions/quantum_initializer/squ.py at 0.24.0; absent at 1.0.2, where QuantumCircuit.unitary exists.",
    [f"{SRC}: qiskit/extensions/quantum_initializer/squ.py, qiskit/circuit/quantumcircuit.py", GUIDE],
    "Before: qc.squ(U, 0)\nAfter: qc.unitary(U, [0])  (the IBM guide names unitary as the replacement; "
    "signature and semantics not compared in this pass)",
    flag=True,
    req="The guide names QuantumCircuit.unitary as the replacement; argument order and semantics were not compared "
        "against the 0.24.0 squ.",
))

bcs.append(bc(
    "method_removal", "reference",
    qc_members(["diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]),
    "The QuantumCircuit state-preparation and unitary-construction helpers diagonal, hamiltonian, isometry, iso, uc, "
    "ucrx, ucry and ucrz were removed in 1.0. They were attached by qiskit/extensions/* at 0.24.0 (for example "
    "`QuantumCircuit.diagonal = diagonal` in quantum_initializer/diagonal.py); absent at 1.0.2. The replacement "
    "gate classes are defined at 1.0.2 in qiskit/circuit/library.",
    [f"{SRC}: qiskit/extensions/quantum_initializer/*.py, qiskit/circuit/library/__init__.py", GUIDE],
    "Before: qc.diagonal(diag, qubits)\nAfter: qc.append(DiagonalGate(diag), qubits)  (the IBM guide's example: "
    "qc.append(DiagonalGate([1, -1, -1, 1]), [0, 1]); same pattern for Isometry (iso, isometry), HamiltonianGate, UCGate, "
    "UCRXGate, UCRYGate, UCRZGate)",
))

# ---- Pulse ------------------------------------------------------------------
bcs.append(bc(
    "method_removal", "reference",
    [tgt("qiskit.pulse.builder." + n) for n in [
        "call_gate", "cx", "u1", "u2", "u3", "x",
        "active_transpiler_settings", "active_circuit_scheduler_settings",
        "transpiler_settings", "circuit_scheduler_settings"]],
    "The legacy pulse-builder functions that injected circuit gates into a pulse context were removed in 1.0 "
    "(deprecated in 0.46). Source: each `def` is in qiskit/pulse/builder.py at 0.24.0; none at 1.0.2. "
    "pulse.builder.call is kept.",
    [f"{SRC}: qiskit/pulse/builder.py", NOTES + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
    "Schedules are built as pulse contexts; call an existing schedule with pulse.call(schedule). Schedules come from "
    "schedule(qc, backend) or backend.target['x'][(0,)].calibration (example in the 1.0 note).",
    flag=True,
    req="Per-gate builder calls (x, cx, u1...) have no direct 1.0 equivalent in the sources; the migration depends on "
        "what the client schedules.",
))

bcs.append(bc(
    "optional_param_removal", "call",
    [tgt("qiskit.pulse.builder.build")],
    "pulse.builder.build lost its `default_transpiler_settings` and `default_circuit_scheduler_settings` arguments in "
    "1.0. Source: both appear in the def at 0.24.0 (qiskit/pulse/builder.py); absent at 1.0.2.",
    [f"{SRC}: qiskit/pulse/builder.py", NOTES + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
    "Remove the two keyword arguments; no replacement is given in the sources.",
    flag=True,
    req="No replacement for the removed arguments is documented.",
))

bcs.append(bc(
    "method_removal", "reference",
    [tgt("qiskit.pulse.library.discrete")] + [tgt("qiskit.pulse.library." + n) for n in [
        "constant", "zero", "square", "sawtooth", "triangle", "cos", "sin",
        "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]],
    "The functional pulse-shape API in qiskit.pulse.library (constant, zero, square, sawtooth, triangle, cos, sin, "
    "gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag) was removed in 1.0. Source: "
    "qiskit/pulse/library/discrete.py exists at 0.24.0 and is absent at 1.0.2; the lower-case names are imported "
    "from it at 0.24.0. Class-based pulses (Gaussian, Drag, ...) remain.",
    [f"{SRC}: qiskit/pulse/library/discrete.py, qiskit/pulse/library/__init__.py", GUIDE],
    "Use the symbolic pulse classes (for example qiskit.pulse.library.Gaussian) and call get_waveform() on them "
    "(get_waveform is defined in qiskit/pulse/library/symbolic_pulses.py at 1.0.2).",
    flag=True,
    req="The guide says 'use SymbolicPulse + get_waveform()' without a per-function mapping; parameter mapping for "
        "each function was not verified.",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.pulse.library.parametric_pulses")],
    "The qiskit.pulse.library.parametric_pulses module was removed in 1.0, with ParametricPulse and the "
    "parametric Constant/Drag/Gaussian/GaussianSquare classes. Source: parametric_pulses.py exists at 0.24.0 and not at "
    "1.0.2; symbolic_pulses.py exists at 1.0.2.",
    [f"{SRC}: qiskit/pulse/library/parametric_pulses.py, qiskit/pulse/library/symbolic_pulses.py", GUIDE],
    "Before: from qiskit.pulse.library.parametric_pulses import Gaussian\n"
    "After: from qiskit.pulse.library.symbolic_pulses import Gaussian  (ParametricPulse -> qiskit.pulse.SymbolicPulse)",
))

bcs.append(bc(
    "method_removal", "reference",
    [tgt("qiskit.pulse.ScheduleBlock", "scoped_parameters", True), tgt("qiskit.pulse.ScheduleBlock", "search_parameters", True),
     tgt("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters", True), tgt("qiskit.pulse.schedule.ScheduleBlock", "search_parameters", True)],
    "ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0 (they returned partially "
    "linked Parameter objects that did not assign correctly). Source: both defined at 0.24.0 (qiskit/pulse/schedule.py); "
    "absent at 1.0.2, where ScheduleBlock.parameters exists.",
    [f"{SRC}: qiskit/pulse/schedule.py", NOTES + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"],
    "Before: block.scoped_parameters() / block.search_parameters(name)\nAfter: block.parameters "
    "(iterate block.references to tell which subroutine a parameter belongs to)",
))

bcs.append(bc(
    "optional_param_removal", "call",
    [tgt("qiskit.visualization." + n) for n in [
        "plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"]],
    "The `rho` keyword argument of the state plotting functions (plot_state_hinton, plot_bloch_multivector, "
    "plot_state_city, plot_state_paulivec, plot_state_qsphere) was removed; the 0.45 release notes say the "
    "deprecated 0.15-era `rho` argument is removed and replaced by `state`. Source: each def carries `rho=None` at "
    "0.24.0; no `rho` in those defs at 1.0.2.",
    [f"{SRC}: qiskit/visualization/state_visualization.py",
     NOTES + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],
    "Before: plot_state_city(rho=dm)\nAfter: plot_state_city(state)  (the state argument replaces rho, per the 0.45 note)",
))

# ---- Quantum info -----------------------------------------------------------
bcs.append(bc(
    "class_removal", "reference",
    [tgt("qiskit.quantum_info.PauliTable"), tgt("qiskit.quantum_info.StabilizerTable")],
    "qiskit.quantum_info.PauliTable and StabilizerTable were removed in 1.0 (deprecated in 0.43). Source: exported by "
    "qiskit/quantum_info/__init__.py at 0.24.0; absent at 1.0.2. The pauli_table module is also gone.",
    [f"{SRC}: qiskit/quantum_info/__init__.py, qiskit/quantum_info/operators/symplectic/pauli_table.py",
     NOTES + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml"],
    "Before: a PauliTable / StabilizerTable object\nAfter: a PauliList (the 0.45 note names PauliList as the replacement)",
))

bcs.append(bc(
    "method_removal", "reference",
    [tgt("qiskit.quantum_info.random_pauli_table"), tgt("qiskit.quantum_info.random_stabilizer_table")],
    "The functions random_pauli_table and random_stabilizer_table were removed in 1.0 (deprecated in 0.43). Source: "
    "exported by qiskit/quantum_info/__init__.py at 0.24.0; absent at 1.0.2, where random_pauli_list is exported.",
    [f"{SRC}: qiskit/quantum_info/__init__.py", NOTES + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",
     NOTES + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],
    "Before: random_pauli_table(2, ...) / random_stabilizer_table(2, ...)\nAfter: random_pauli_list(2, ...) "
    "(the 0.45 note names random_pauli_list)",
    flag=True,
    req="The note names random_pauli_list as the replacement; argument-by-argument equivalence was not compared.",
))

bcs.append(bc(
    "optional_param_removal", "call",
    [tgt("qiskit.quantum_info.pauli_basis"), tgt("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis")],
    "pauli_basis lost its `pauli_list` argument in 1.0 (deprecated in 0.39, with Terra 0.22). Source: `def pauli_basis(num_qubits, "
    "weight=False, pauli_list=None)` at 0.24.0; `def pauli_basis(num_qubits: int, weight: bool = False)` at 1.0.2.",
    [f"{SRC}: qiskit/quantum_info/operators/symplectic/pauli_utils.py",
     NOTES + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],
    "Remove the pauli_list argument.",
    flag=True,
    req="No replacement is given for pauli_list in the sources; the client's use of it must be read.",
))

bcs.append(bc(
    "optional_param_removal", "call",
    [tgt("qiskit.quantum_info.Pauli", "__init__"),
     tgt("qiskit.quantum_info.operators.symplectic.Pauli", "__init__"),
     tgt("qiskit.quantum_info.operators.symplectic.pauli.Pauli", "__init__")],
    "Pauli.__init__ lost the keyword/positional arguments `x`, `z` (separate arrays) and `label` in 1.0 (deprecated in "
    "0.17). Source: `def __init__(self, data=None, x=None, *, z=None, label=None)` at 0.24.0; "
    "`def __init__(self, data=None)` at 1.0.2.",
    [f"{SRC}: qiskit/quantum_info/operators/symplectic/pauli.py",
     NOTES + "0.45/remove_8070-09b64e3a2aca1c2d.yaml"],
    "Before: Pauli(z=z, x=x)  /  Pauli(label='XYZ')\nAfter: Pauli((z, x))  /  Pauli('XYZ')  "
    "(tuple form and positional label, per the 0.45 note)",
))

bcs.append(bc(
    "method_removal", "reference",
    [tgt("qiskit.transpiler.CouplingMap", "subgraph", True), tgt("qiskit.transpiler.coupling.CouplingMap", "subgraph", True)],
    "CouplingMap.subgraph was removed in 1.0 (deprecated in 0.20). Source: `def subgraph` in qiskit/transpiler/coupling.py "
    "at 0.24.0; no such def at 1.0.2.",
    [f"{SRC}: qiskit/transpiler/coupling.py", NOTES + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],
    "Before: cmap.subgraph(nodes)\nAfter: cmap.reduce(nodes)  (the 0.45 note names reduce)",
))

bcs.append(bc(
    "method_removal", "reference",
    [tgt("qiskit.converters.ast_to_dag")],
    "qiskit.converters.ast_to_dag was removed in 1.0. Source: qiskit/converters/ast_to_dag.py at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/converters/ast_to_dag.py", GUIDE],
    "Before: dag = ast_to_dag(ast)\nAfter: dag = circuit_to_dag(qiskit.qasm2.load('myfile.qasm'))",
))

# ---- Legacy qasm, utils, algorithms, opflow, test --------------------------
bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.qasm")],
    "The legacy OpenQASM parser package qiskit.qasm (class Qasm, the qelib/ast nodes) was removed in 1.0; only data "
    "files remain under qiskit/qasm/libs at 1.0.2. Source: qiskit/qasm/__init__.py and qiskit/qasm/node/ exist at "
    "0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/qasm", GUIDE],
    "Before: from qiskit.qasm import Qasm\nAfter: from qiskit import qasm2; qasm2.load(file) / qasm2.loads(text)",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.util")],
    "The `qiskit.util` package (deprecated since 0.17) was removed in 1.0. Source: qiskit/util.py at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/util.py", NOTES + "0.25/remove-util-3cd9eae2efc95176.yaml"],
    "Before: from qiskit.util import ...\nAfter: from qiskit.utils import ...",
))

bcs.append(bc(
    "class_removal", "reference", [tgt("qiskit.utils.QuantumInstance"), tgt("qiskit.utils.quantum_instance.QuantumInstance")],
    "qiskit.utils.QuantumInstance (and its module) was removed in 1.0 together with the algorithms and opflow code "
    "that used it. Source: exported by qiskit/utils/__init__.py at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/utils/__init__.py, qiskit/utils/quantum_instance.py", GUIDE],
    "No replacement in Qiskit 1.0. Algorithms that used QuantumInstance must move to primitives (qiskit_algorithms, "
    "see the algorithms entry).",
    flag=True,
    req="The sources give no direct QuantumInstance replacement; the 0.25/0.45 migration guides point to primitives.",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.utils.algorithm_globals")],
    "qiskit.utils.algorithm_globals was removed in 1.0 (its utilities were deprecated in 0.45 per the 0.45 note). Source: "
    "exported by qiskit/utils/__init__.py at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/utils/__init__.py", NOTES + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml"],
    "Before: from qiskit.utils import algorithm_globals\nAfter: from qiskit_algorithms.utils import algorithm_globals",
))

bcs.append(bc(
    "alias_removal", "reference",
    [tgt("qiskit.utils.arithmetic"), tgt("qiskit.utils.circuit_utils"), tgt("qiskit.utils.entangler_map"),
     tgt("qiskit.utils.name_unnamed_args")],
    "The helper modules qiskit.utils.arithmetic, circuit_utils, entangler_map and name_unnamed_args were removed in 1.0. "
    "Source: each exists at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/utils/", GUIDE],
    "No replacement in the sources.",
    flag=True,
    req="The guide lists these as removed without a replacement.",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.algorithms")],
    "The qiskit.algorithms module was removed in 1.0 (deprecated in 0.44). Its primitive-based algorithms moved to the "
    "standalone qiskit-algorithms package. Source: qiskit/algorithms exists at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/algorithms", NOTES + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml",
     NOTES + "0.25/deprecate-algorithms-7149dee2da586549.yaml"],
    "Before: from qiskit.algorithms import VQE\nAfter: pip install qiskit-algorithms; from qiskit_algorithms import VQE",
    flag=True,
    req="QuantumInstance-based algorithms and opflow-based code are not in qiskit-algorithms (0.25 note); those need "
        "migration to primitives, not a rename.",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.opflow")],
    "The qiskit.opflow module was removed in 1.0 (deprecated before 1.0; the 1.0 removal is in the 1.0 release notes "
    "and the IBM guide). Source: qiskit/opflow exists at 0.24.0; "
    "absent at 1.0.2.",
    [f"{SRC}: qiskit/opflow", NOTES + "0.25/deprecate-algorithms-7149dee2da586549.yaml"],
    "No replacement module in qiskit 1.0.",
    flag=True,
    req="The 0.24.0 clone has docs/migration_guides/opflow_migration.rst; its mapping was not mined in this pass, so "
        "the Before->After is not given here.",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.test")],
    "The qiskit.test package was removed from the public API in 1.0. Source: qiskit/test exists at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/test", GUIDE],
    "Write the test harness in the client; no replacement module.",
    flag=True,
    req="The guide says to write your own test harness; no replacement module is given.",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.visualization.qcstyle")],
    "The module qiskit.visualization.qcstyle was removed in 1.0. Source: qiskit/visualization/qcstyle.py at 0.24.0; "
    "absent at 1.0.2 (the style lives in qiskit/visualization/circuit/qcstyle.py).",
    [f"{SRC}: qiskit/visualization/qcstyle.py, qiskit/visualization/circuit/qcstyle.py", GUIDE],
    "Before: from qiskit.visualization.qcstyle import ...\nAfter: from qiskit.visualization.circuit.qcstyle import ...",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.scheduler.utils")],
    "The deprecated qiskit.scheduler.utils module (format_meas_map, measure, measure_all) was removed in 1.0. Source: "
    "qiskit/scheduler/utils.py at 0.24.0 defines deprecated wrappers around qiskit.pulse.utils and qiskit.pulse.macros; "
    "the file is absent at 1.0.2.",
    [f"{SRC}: qiskit/scheduler/utils.py", NOTES + "0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml"],
    "Before: from qiskit.scheduler.utils import measure_all\nAfter: from qiskit.pulse.macros import measure_all  "
    "(format_meas_map -> qiskit.pulse.utils.format_meas_map)",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.transpiler.synthesis")],
    "The qiskit.transpiler.synthesis package was removed in 1.0 and its synthesis routines moved to qiskit.synthesis. "
    "Source: qiskit/transpiler/synthesis exists at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/transpiler/synthesis", GUIDE],
    "AQC: from qiskit.synthesis.unitary.aqc import AQC (verified at 1.0.2). The guide's graysynth and cnot_synth mappings "
    "(qiskit.synthesis.synth_cnot_phase_aam and synth_cnot_count_full_pmh) were checked: synth_cnot_count_full_pmh is "
    "imported from qiskit.synthesis.linear at 1.0.2; synth_cnot_phase_aam was not found in the clone.",
    flag=True,
    req="graysynth -> synth_cnot_phase_aam could not be found in the 1.0.2 clone; treat that mapping as unconfirmed.",
))

bcs.append(bc(
    "alias_removal", "reference", [tgt("qiskit.quantum_info.synthesis")],
    "The qiskit.quantum_info.synthesis package was removed in 1.0 and moved to qiskit.synthesis. Source: "
    "qiskit/quantum_info/synthesis exists at 0.24.0; absent at 1.0.2 (quantum_info now has no synthesis subpackage).",
    [f"{SRC}: qiskit/quantum_info/synthesis, qiskit/quantum_info/__init__.py", GUIDE],
    "Before: from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, two_qubit_cnot_decompose\n"
    "After: from qiskit.synthesis.one_qubit import OneQubitEulerDecomposer; from qiskit.synthesis.two_qubit import "
    "TwoQubitBasisDecomposer, two_qubit_cnot_decompose  (Quaternion: from qiskit.quantum_info import Quaternion)",
    flag=True,
    req="XXDecomposer is not exported by qiskit.synthesis.two_qubit at 1.0.2 (not found in its __init__), so its "
        "new location is unconfirmed.",
))

bcs.append(bc(
    "method_removal", "reference", [tgt("qiskit.transpiler.passes.Unroller"), tgt("qiskit.transpiler.passes.basis.unroller.Unroller")],
    "The Unroller transpiler pass was removed in 1.0 (deprecated in 0.45, which also deprecated the 'unroller' "
    "translation_method). Source: qiskit/transpiler/passes/basis/unroller.py at 0.24.0; absent at 1.0.2, and no "
    "\"unroller\" translation_method at 1.0.2.",
    [f"{SRC}: qiskit/transpiler/passes/basis/unroller.py", NOTES + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml"],
    "Before: PassManager([Unroller(basis_gates)])\nAfter: PassManager([UnrollCustomDefinitions(sel, basis_gates=...), "
    "BasisTranslator(sel, target_basis=...)]) with sel = qiskit.circuit.equivalence_library.SessionEquivalenceLibrary "
    "(the 0.45 note's code; all names verified at 1.0.2). translation_method='unroller' -> 'translator'.",
))

bcs.append(bc(
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.CXDirection"), tgt("qiskit.transpiler.passes.CheckCXDirection"),
     tgt("qiskit.transpiler.passes.utils.cx_direction.CXDirection"), tgt("qiskit.transpiler.passes.utils.check_cx_direction.CheckCXDirection")],
    "The transpiler passes CXDirection and CheckCXDirection were removed in 1.0 (deprecated in 0.37). Source: defined at "
    "0.24.0 under passes/utils/cx_direction.py and check_cx_direction.py; absent at 1.0.2.",
    [f"{SRC}: qiskit/transpiler/passes/utils/cx_direction.py, check_cx_direction.py",
     NOTES + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
    "Before: CXDirection(coupling_map) / CheckCXDirection(coupling_map)\nAfter: GateDirection(coupling_map) / "
    "CheckGateDirection(coupling_map)  (both exported by qiskit.transpiler.passes at 1.0.2)",
))

bcs.append(bc(
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.BIPMapping"), tgt("qiskit.transpiler.passes.routing.bip_mapping.BIPMapping")],
    "The BIPMapping routing pass was removed in 1.0 (deprecated in 0.43) and became the external qiskit-bip-mapper "
    "plugin; the bip-mapper optional extra was also removed. Source: qiskit/transpiler/passes/routing/bip_mapping.py at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/transpiler/passes/routing/bip_mapping.py", NOTES + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"],
    "Install the qiskit-bip-mapper plugin package (https://github.com/qiskit-community/qiskit-bip-mapper) and use it "
    "through transpile.",
    flag=True,
    req="The plugin's method name for transpile is not given in the sources read.",
))

bcs.append(bc(
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.NoiseAdaptiveLayout"), tgt("qiskit.transpiler.passes.layout.noise_adaptive_layout.NoiseAdaptiveLayout")],
    "The NoiseAdaptiveLayout pass (and the 'noise_adaptive' layout stage plugin) was removed in 1.0. Source: "
    "qiskit/transpiler/passes/layout/noise_adaptive_layout.py at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/transpiler/passes/layout/noise_adaptive_layout.py", GUIDE],
    "Use VF2Layout / VF2PostLayout (both exported by qiskit.transpiler.passes at 1.0.2).",
    flag=True,
    req="The replacement is named by the guide but works differently (VF2 is subgraph isomorphism, not noise-aware "
        "scoring); not a drop-in.",
))

bcs.append(bc(
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"),
     tgt("qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule.CrosstalkAdaptiveSchedule")],
    "The CrosstalkAdaptiveSchedule pass was removed in 1.0. Source: qiskit/transpiler/passes/optimization/"
    "crosstalk_adaptive_schedule.py at 0.24.0; not exported by qiskit.transpiler.passes at 1.0.2.",
    [f"{SRC}: qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py", GUIDE],
    "No replacement is given.",
    flag=True,
    req="The guide gives no replacement for CrosstalkAdaptiveSchedule.",
))

bcs.append(bc(
    "optional_param_removal", "call",
    [tgt("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder", "__init__"),
     tgt("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"),
     tgt("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho", "__init__")],
    "RZXCalibrationBuilder lost the `qubit_channel_mapping` argument in 1.0 (deprecated in 0.39). Source: 0.24.0 "
    "rzx_builder.py contains qubit_channel_mapping; no python file at 1.0.2 contains it.",
    [f"{SRC}: qiskit/transpiler/passes/calibration/rzx_builder.py",
     NOTES + "0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"],
    "Remove the qubit_channel_mapping argument.",
    flag=True,
    req="The 0.45 note gives no replacement for the argument; its semantics are not re-derived here.",
))

bcs.append(bc(
    "class_removal", "reference",
    [tgt("qiskit.qobj.Qobj")],
    "qiskit.qobj.Qobj was removed in 1.0 (deprecated in 0.33). Source: `class Qobj(QasmQobj)` in qiskit/qobj/__init__.py "
    "at 0.24.0; no such class at 1.0.2. QasmQobj is still exported.",
    [f"{SRC}: qiskit/qobj/__init__.py", NOTES + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],
    "Before: Qobj(...)\nAfter: QasmQobj(...) or PulseQobj(...)",
))

bcs.append(bc(
    "optional_param_removal", "call",
    [tgt("qiskit.circuit.InstructionSet", "__init__"), tgt("qiskit.circuit.instructionset.InstructionSet", "__init__")],
    "InstructionSet.__init__ lost the `circuit_cregs` argument in 1.0 (deprecated in 0.19). Source: 0.24.0 signature "
    "`__init__(self, circuit_cregs=None, *, resource_requester=None)`; 1.0.2 signature `__init__(self, *, resource_requester=None)`.",
    [f"{SRC}: qiskit/circuit/instructionset.py", NOTES + "0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml"],
    "Before: InstructionSet(circuit_cregs=cregs)\nAfter: InstructionSet(resource_requester=requester)  (the 0.25 note's example)",
))

bcs.append(bc(
    "method_removal", "reference",
    [tgt("qiskit.transpiler.instruction_durations.InstructionDurations", "get")],
    "InstructionDurations.get no longer accepts qiskit.circuit.Qubit objects (or lists of them) for `qubits`; only integer "
    "indices remain (deprecated in 0.33). Source: 0.24.0 `get(..., qubits: Union[int, List[int], Qubit, List[Qubit]])` "
    "with a deprecation warning for Qubit; 1.0.2 `get(..., qubits: int | list[int], ...)` with no Qubit handling in the body.",
    [f"{SRC}: qiskit/transpiler/instruction_durations.py",
     NOTES + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],
    "Use an integer qubit index instead of a Qubit object (the 0.45 note: 'Instead, use an integer for the qubit indices.')",
))

# ---- Behaviour: singleton gates ---------------------------------------------
bcs.append(bc(
    None, "write",
    [tgt("qiskit.circuit.library." + g, m) for g in SINGLETON_GATES for m in ["label", "condition", "duration", "unit"]],
    "Standard-library gates became singletons in 0.45 and are immutable: setting label, condition, duration or unit "
    "on a singleton instance raises TypeError (\"This 'XGate' object is immutable\") at 1.0.2. Source: "
    "qiskit/circuit/singleton.py defines `__setattr__` for singleton instances that raises TypeError; "
    "qiskit/circuit/singleton.py at 1.0.2 defines to_mutable(); the 0.24.0 gates are plain mutable classes. "
    "Gate classes listed are the SingletonGate subclasses under qiskit/circuit/library at 1.0.2.",
    [f"{SRC}: qiskit/circuit/singleton.py, qiskit/circuit/library/standard_gates/*.py",
     NOTES + "0.45/singletons-83782de8bd062cbc.yaml"],
    "Before: g = XGate(); g.label = 'x'\nAfter: g = XGate(label='x')  or  g = XGate().to_mutable(); g.label = 'x'",
))

# ---- Fake providers and backends --------------------------------------------
bcs.append(bc(
    "class_removal", "reference",
    [tgt("qiskit.providers.fake_provider." + n) for n in FAKE_PROVIDER_CLASSES],
    "FakeProvider, FakeProviderFactory and FakeProviderForBackendV2 were removed from qiskit.providers.fake_provider in 1.0. "
    f"Source: class definitions present at 0.24.0 under qiskit/providers/fake_provider; absent from qiskit/providers/fake_provider at 1.0.2.",
    [f"{SRC}: qiskit/providers/fake_provider", GUIDE],
    "Moved to qiskit_ibm_runtime.fake_provider per the IBM guide (requires qiskit-ibm-runtime>=0.17.1).",
    flag=True,
    req="The new location is in qiskit-ibm-runtime, outside this clone; not verified here.",
))

bcs.append(bc(
    "class_removal", "reference",
    [tgt("qiskit.providers.fake_provider." + n) for n in FAKE_NAMED]
    + [tgt("qiskit.providers.fake_provider.backends", None)],
    "The named fake device backends (for example FakeVigo, FakeMontreal, FakeSherbrooke and their V2 variants) and the "
    "qiskit.providers.fake_provider.backends package were removed from qiskit 1.0. Source: the classes exist at 0.24.0 "
    f"under qiskit/providers/fake_provider/backends and are absent at 1.0.2 (the 1.0.2 package still has backends_v1, "
    "FakeBackend, FakeBackendV2, FakeOpenPulse2Q/3Q, fake_1q, the pulse/qasm fake base classes and GenericBackendV2).",
    [f"{SRC}: qiskit/providers/fake_provider", GUIDE],
    "Moved to qiskit_ibm_runtime.fake_provider per the IBM guide, or use GenericBackendV2 from "
    "qiskit.providers.fake_provider for a generic V2 backend.",
    flag=True,
    req="New location is outside this clone; GenericBackendV2 is not a drop-in (different properties).",
))

bcs.append(bc(
    "class_removal", "reference",
    [tgt("qiskit.providers.fake_provider." + n) for n in FAKE_TEST_HELPERS],
    "The testing fake backends and helpers (FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps, "
    "ConfigurableFakeBackend, FakeMumbaiFractionalCX, FakeQasmSimulator, FakeJob, FakeQobj) were removed in 1.0. "
    "Source: present at 0.24.0; absent at 1.0.2.",
    [f"{SRC}: qiskit/providers/fake_provider", GUIDE],
    "Use GenericBackendV2(num_qubits=5) from qiskit.providers.fake_provider (the IBM guide). The guide notes the "
    "properties are not identical to the removed backend.",
    flag=True,
    req="GenericBackendV2 is not identical to FakeBackend5QV2 and the other helpers; the client's expectations must be checked.",
))

# ---- Packaging / environment ------------------------------------------------
bcs.append(bc(
    None, "environment", [],
    "The distribution changed from qiskit-terra (core, pulled in by the qiskit 0.x metapackage) to a single `qiskit` "
    "package in 1.0. In-place upgrade is not possible; a new virtual environment is needed. Source: setup.py name "
    "'qiskit-terra' at 0.24.0; pyproject.toml name 'qiskit' at 1.0.2.",
    [f"{SRC}: setup.py, pyproject.toml", NOTES + "1.0/terra-nullius-7ef598626d8118c1.yaml"],
    "Create a new venv and pip install 'qiskit>=1.0'; replace qiskit-terra dependencies with qiskit.",
    flag=False,
    req="Not locatable in code; recorded for the dependency-declaration step.",
))

bcs.append(bc(
    None, "environment", [],
    "The minimum Python version is raised: 0.24.0 setup.py declares python_requires>=3.7, while 1.0.2 pyproject.toml "
    "declares requires-python>=3.8 (3.7 support was dropped in 0.25).",
    [f"{SRC}: setup.py, pyproject.toml", NOTES + "0.25/drop-python3.7-8689e1fa349a49df.yaml"],
    "Run the client on Python >=3.8 (within the new environment).",
    flag=False,
    req="Not locatable in code.",
))

bcs.append(bc(
    None, "environment", [],
    "symengine is now a hard requirement on all platforms (>=0.11 at 1.0.2), and rustworkx must be >=0.14. 32-bit "
    "Linux/Windows lose Tier 2 support for Python <3.10 and need a source build of symengine. Source: requirements.txt "
    "(symengine>=0.11, rustworkx>=0.14.0) at 1.0.2.",
    [f"{SRC}: requirements.txt", NOTES + "1.0/platform-support-f7f693aaf5dec044.yaml",
     NOTES + "1.0/symengine_1-c907ed541eeb9a02.yaml", NOTES + "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"],
    "Ensure symengine>=0.11 and rustworkx>=0.14 are installable in the new environment.",
    flag=False,
    req="Not locatable in code.",
))

bcs.append(bc(
    None, "environment", [],
    "The plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout functions need the graphviz package "
    "installed (the rustworkx graphviz_draw backend). Source: qiskit/visualization/gate_map.py at 1.0.2 imports "
    "graphviz_draw from rustworkx.",
    [f"{SRC}: qiskit/visualization/gate_map.py", NOTES + "0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"],
    "Install graphviz (https://graphviz.org/download/) when these plotting functions are used.",
    flag=False,
    req="Not locatable in code.",
))

# ---- Write -------------------------------------------------------------------
out = {"breaking_changes": []}
for i, b in enumerate(bcs):
    rec = {"Id": i}
    rec["BC_description"] = b["BC_description"]
    rec["Reference"] = b["Reference"]
    rec["bc_type"] = b["bc_type"]
    rec["Changed_object"] = b["Changed_object"]
    rec["Adaptation_method"] = b["Adaptation_method"]
    rec["RequireInfoFlag"] = bool(b["RequireInfoFlag"])
    rec["RequireInfo"] = b["RequireInfo"]
    out["breaking_changes"].append(rec)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(f"wrote {len(out['breaking_changes'])} BCs to {OUT}")
