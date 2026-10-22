# Builds work/bc_final_list.json for qiskit 0.25.0 -> 1.0.2 (terra tags behind qiskit 0.44.0 -> 1.0.2).
# Every entry was confirmed against the library clone; see the Reference / RequireInfo text of each entry.
import json, re, subprocess, sys

LIB = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-0.44.0-1.0.2__r4/library"
OUT = sys.argv[1]
OLD, NEW = "0.25.0", "1.0.2"

def git_show(tag, path):
    return subprocess.run(["git", "-C", LIB, "show", f"{tag}:{path}"], capture_output=True, text=True).stdout

# Fake-provider classes that exist at 0.25.0 and not at 1.0.2, restricted to names the package __init__ exported at 0.25.0.
old_classes, new_classes = set(), set()
for tag, bucket in ((OLD, old_classes), (NEW, new_classes)):
    files = subprocess.run(["git", "-C", LIB, "grep", "-hoE", r"^class [A-Za-z0-9_]+\b", tag, "--", "qiskit/providers"],
                           capture_output=True, text=True).stdout
    bucket.update(line.split()[-1] for line in files.splitlines())
fp_init_old = git_show(OLD, "qiskit/providers/fake_provider/__init__.py")
exported_old = set(re.findall(r"\b(Fake\w+|ConfigurableFakeBackend)\b", fp_init_old))
removed_fake = sorted(n for n in (exported_old & (old_classes - new_classes)))
assert "FakeBackendV2" not in removed_fake  # FakeBackendV2 still exists at 1.0.2 (fake_backend.py)

QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
QREG = ["qiskit.QuantumRegister", "qiskit.circuit.QuantumRegister", "qiskit.circuit.quantumregister.QuantumRegister"]
CREG = ["qiskit.ClassicalRegister", "qiskit.circuit.ClassicalRegister", "qiskit.circuit.classicalregister.ClassicalRegister"]
REG = ["qiskit.circuit.Register", "qiskit.circuit.register.Register"]
BIT = ["qiskit.circuit.Bit", "qiskit.circuit.bit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit"]
PM = ["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager"]
SPM = ["qiskit.transpiler.StagedPassManager", "qiskit.transpiler.passmanager.StagedPassManager"]
DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
INSTR = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"]

def members(eps, member, uncertain=False):
    out = []
    for ep in eps:
        out.append({"fqn": ep, "member": member, "uncertain": bool(uncertain)})
    return out

def mods(fqns):
    return [{"fqn": f, "member": None} for f in fqns]

def bc(desc, refs, bc_type, otype, targets=None, adapt="", flag=False, info="", argf=None):
    entry = {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": {"type": otype},
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info,
    }
    if targets is not None:
        entry["Changed_object"]["targets"] = targets
    if argf is not None:
        entry["Changed_object"]["argFilters"] = argf
    return entry

N = "releasenotes/notes/"
bcs = []

# ---- 1. Removed top-level names and modules (1.0 removals) ----
bcs.append(bc(
    "qiskit.execute (and the qiskit.execute_function module) was removed in 1.0 (release note: remove-execute). "
    "0.25.0: qiskit/__init__.py imports execute from qiskit.execute_function; qiskit/execute_function.py exists. "
    "1.0.2: qiskit/execute_function.py is absent and qiskit/__init__.py exports no execute.",
    [N + "1.0/remove-execute-699e9aca1662c174.yaml@1.0.2", "qiskit/execute_function.py@0.25.0 (absent at 1.0.2)"],
    "method_removal", "reference",
    mods(["qiskit.execute", "qiskit.execute_function"]),
    "Before: `from qiskit import execute`; `job = execute(circuit, backend)`. "
    "After: `from qiskit import transpile`; `new_circuit = transpile(circuit, backend)`; `job = backend.run(new_circuit)` "
    "(release note). Run options passed to execute move to backend.run.",
))
bcs.append(bc(
    "qiskit.BasicAer and the qiskit.providers.basicaer package were removed in 1.0 after deprecation in 0.46 "
    "(release note: refactor-basicaer-to-basicprovider). 0.25.0: qiskit/__init__.py:81 imports BasicAer from qiskit.providers.basicaer. "
    "1.0.2: qiskit/providers/basicaer is absent; qiskit/providers/basic_provider exists.",
    [N + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml@1.0.2", "qiskit/providers/basicaer@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "reference",
    mods(["qiskit.BasicAer", "qiskit.providers.basicaer"]),
    "Before: `from qiskit import BasicAer`; `BasicAer.get_backend('qasm_simulator')`. After: "
    "`from qiskit.providers.basic_provider import BasicProvider`; `backend = BasicProvider().get_backend('basic_simulator')`. "
    "For statevector and unitary results use `Statevector(qc)` and `Operator(qc).data` from qiskit.quantum_info (release-note examples). "
    "The new provider has no global instance; `from qiskit import BasicProvider` no longer works.",
))
bcs.append(bc(
    "qiskit.Aer and the qiskit.providers.aer import path were removed in 1.0 after deprecation in 0.46 (release note: remove-aer-hooks). "
    "0.25.0: qiskit/__init__.py installs a namespace hook that redirects qiskit.providers.aer to qiskit_aer and defines a lazy qiskit.Aer wrapper. "
    "1.0.2: qiskit/__init__.py has neither.",
    [N + "1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml@1.0.2", "qiskit/__init__.py@0.25.0 lines 48-51, 98-135"],
    "alias_removal", "reference",
    mods(["qiskit.Aer", "qiskit.providers.aer"]),
    "Before: `from qiskit import Aer` or `from qiskit.providers.aer import ...`. After: `from qiskit_aer import Aer` (the release note calls qiskit_aer.Aer a drop-in replacement).",
))
bcs.append(bc(
    "qiskit.IBMQ and the qiskit.providers.ibmq import path were removed in 1.0 after deprecation in 0.40 (release note: remove-ibmq). "
    "0.25.0: qiskit/__init__.py defines the lazy IBMQWrapper alias. 1.0.2: no IBMQ alias in qiskit/__init__.py.",
    [N + "1.0/remove-ibmq-4bb57a04991da9af.yaml@1.0.2", "qiskit/__init__.py@0.25.0 lines 140-175"],
    "alias_removal", "reference",
    mods(["qiskit.IBMQ", "qiskit.providers.ibmq"]),
    "The release note points to the qiskit-ibm-provider package and its migration guide. The replacement API is not in this clone, so the new import is not verified here.",
    True,
    "Replacement is an external package (qiskit-ibm-provider); its API and migration guide are not in the library clone.",
))
bcs.append(bc(
    "The deprecated qiskit.tools package was removed in 1.0 (release notes: remove-tools; remove-ibmq also lists qiskit.tools.jupyter and qiskit.tools.monitor).0.25.0: qiskit/tools/ exists. 1.0.2: qiskit/tools/ is absent. "
    "The note keeps qiskit.tools.parallel_map, now at qiskit.utils.parallel_map, and points qiskit.tools.visualization to qiskit.visualization.",
    [N + "1.0/remove-tools-2d13fc5ec1f45336.yaml@1.0.2", N + "1.0/remove-ibmq-4bb57a04991da9af.yaml@1.0.2", "qiskit/tools@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.tools"]),
    "Before: `from qiskit.tools import parallel_map` -> After: `from qiskit.utils import parallel_map` (qiskit/utils/parallel.py:104 at 1.0.2). "
    "Before: `from qiskit.tools.visualization import ...` -> After: `from qiskit.visualization import ...`. "
    "qiskit.tools.events / progressbar / jupyter / monitor have no in-Qiskit replacement in the note (tqdm is suggested for events; jupyter and monitor move to qiskit_ibm_provider).",
    True,
    "No replacement is stated for qiskit.tools.events, progressbar, jupyter and monitor; the fix depends on how the client used them.",
))
bcs.append(bc(
    "The qiskit.test package stopped being public and was removed in 1.0 (release note: remove-qiskit-test); its qiskit.test.mock redirect "
    "was removed too (release note: remove-ibmq). 0.25.0: qiskit/test/ exists. 1.0.2: qiskit/test/ is absent.",
    [N + "1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml@1.0.2", N + "1.0/remove-ibmq-4bb57a04991da9af.yaml@1.0.2", "qiskit/test@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.test"]),
    "No Qiskit replacement; the note says to include equivalent helpers in the client's own test harness.",
    True,
    "The release note gives no replacement. Which helpers the client used decides the fix.",
))
bcs.append(bc(
    "The qiskit.extensions module was removed in 1.0 after pending deprecation in 0.45 (release note: remove-extensions). Its gates moved "
    "to qiskit.circuit.library. The removed names are SingleQubitUnitary, Snapshot and ExtensionError. 0.25.0: qiskit/extensions/ exists "
    "with the classes at qiskit/extensions/quantum_initializer/squ.py, qiskit/extensions/simulator/snapshot.py and qiskit/extensions/exceptions.py. "
    "1.0.2: qiskit/extensions/ is absent. DiagonalGate, UCGate, UCRXGate, UCRYGate, UCRZGate, UCPauliRotGate, HamiltonianGate, Initialize, "
    "Isometry and UnitaryGate are exported by qiskit.circuit.library at 1.0.2.",
    [N + "1.0/remove-extensions-ce520ba419c93c58.yaml@1.0.2", N + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml@0.45 (pending deprecation)", "qiskit/extensions@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.extensions"]),
    "Before: `from qiskit.extensions import UnitaryGate` -> After: `from qiskit.circuit.library import UnitaryGate` (the moved classes are listed in the release note). "
    "SingleQubitUnitary has no verified same-signature replacement (its 0.25.0 signature is (unitary_matrix, qubit, mode, up_to_diagonal); the note suggests UnitaryGate, which has no mode argument). "
    "Snapshot has no Qiskit replacement (the note says it is superseded by Aer save instructions). ExtensionError is removed with no replacement in the note.",
    True,
    "SingleQubitUnitary and Snapshot have no verified equivalent; the note does not state a mapping for the mode/up_to_diagonal arguments.",
))
bcs.append(bc(
    "The legacy OpenQASM 2 parser package qiskit.qasm was removed in 1.0 after deprecation in 0.46 (release note: remove-legacy-qasm2-parser). "
    "0.25.0: qiskit/qasm/ has the parser package; 1.0.2: qiskit/qasm/ keeps only the qelib1.inc / stdgates.inc library files.",
    [N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml@1.0.2", "qiskit/qasm/__init__.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.qasm"]),
    "Before: `from qiskit.qasm import ...` (legacy parser) -> After: `from qiskit import qasm2` and `qiskit.qasm2.loads` / `qiskit.qasm2.load` (qiskit/qasm2/__init__.py:567, 606 at 1.0.2), or `QuantumCircuit.from_qasm_str` / `from_qasm_file`.",
))
bcs.append(bc(
    "qiskit.converters.ast_to_dag was removed in 1.0 after deprecation in 0.46 (release note: remove-legacy-qasm2-parser). 0.25.0: qiskit/converters/ast_to_dag.py exists; 1.0.2: absent.",
    [N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml@1.0.2", "qiskit/converters/ast_to_dag.py@0.25.0 (absent at 1.0.2)"],
    "method_removal", "reference",
    mods(["qiskit.converters.ast_to_dag"]),
    "Before: `ast_to_dag(ast)` -> After: `QuantumCircuit.from_qasm_str(src)` then `circuit_to_dag(circuit)` (qiskit/converters/circuit_to_dag.py at 1.0.2; both names confirmed in 1.0.2 source, as the release note states).",
))
bcs.append(bc(
    "The qiskit.circuit.qpy_serialization module was removed in 1.0 after deprecation in 0.40 (release note: rollup-removals). "
    "0.25.0: qiskit/circuit/qpy_serialization.py exists; 1.0.2: absent. QPY serialization is in qiskit.qpy.",
    [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.0.2", "qiskit/circuit/qpy_serialization.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.circuit.qpy_serialization"]),
    "Before: `from qiskit.circuit import qpy_serialization` / `qpy_serialization.dump` -> After: `from qiskit import qpy` and `qpy.dump` / `qpy.load` (qiskit/qpy/interface.py exports dump and load at 1.0.2).",
))
bcs.append(bc(
    "The qiskit.pulse.library.discrete module was removed in 1.0 after deprecation in 0.46 (release note: remove-discrete-pulse-library). "
    "0.25.0: qiskit/pulse/library/discrete.py exists; 1.0.2: absent.",
    [N + "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml@1.0.2", "qiskit/pulse/library/discrete.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.pulse.library.discrete"]),
    "The note says each removed pulse has a SymbolicPulse counterpart and points to the 0.46 release notes for the mapping, which are not in this clone.",
    True,
    "Per-pulse SymbolicPulse mapping is not in the clone; the note defers to the 0.46 release notes.",
))
bcs.append(bc(
    "The qiskit.visualization.qcstyle module was removed in 1.0 after deprecation in 0.39 (release note: iqp-default-1.0). "
    "0.25.0: qiskit/visualization/qcstyle.py exists; 1.0.2: absent, and qiskit/visualization/circuit/qcstyle.py exists.",
    [N + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml@1.0.2", "qiskit/visualization/qcstyle.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.visualization.qcstyle"]),
    "Before: `from qiskit.visualization.qcstyle import ...` -> After: `from qiskit.visualization.circuit.qcstyle import ...` (release note).",
))
bcs.append(bc(
    "The old pulse visualization module qiskit.visualization.pulse (SchedStyle, PulseStyle, matplotlib drawers, interpolation helpers) was removed "
    "in 1.0 after deprecation in 0.40 (release note: remove-deprecated-visualization-pulse). 0.25.0: qiskit/visualization/pulse/ exists; 1.0.2: "
    "absent, while qiskit/visualization/pulse_v2 remains.",
    [N + "1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml@1.0.2", "qiskit/visualization/pulse@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.visualization.pulse"]),
    "Before: `from qiskit.visualization.pulse import ...` -> After: `from qiskit.visualization import pulse_drawer` (release note; pulse_drawer is exported at 1.0.2).",
    True,
    "The note names the new interface but not a per-class mapping from the removed classes.",
))
bcs.append(bc(
    "The qiskit.scheduler.utils module was removed in 1.0 after deprecation in 0.20 (release notes: remove_0.15_qiskit_scheduler_utils, remove_depreciated_0.15_code). "
    "0.25.0: qiskit/scheduler/utils.py exists; 1.0.2: absent.",
    [N + "0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml@0.45", N + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml@0.45", "qiskit/scheduler/utils.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.scheduler.utils"]),
    "Before: `qiskit.scheduler.utils.format_meas_map` -> After: `qiskit.pulse.utils.format_meas_map`; `measure` -> `qiskit.pulse.macros.measure`; "
    "`measure_all` -> `qiskit.pulse.macros.measure_all` (all three confirmed in the 1.0.2 source).",
))
bcs.append(bc(
    "The qiskit.transpiler.synthesis module was removed in 1.0 after deprecation in 0.46 and its functions moved to qiskit.synthesis (release note: remove-transpiler-synthesis). "
    "0.25.0: qiskit/transpiler/synthesis/ has cnot_synth and graysynth (graysynth.py) and the aqc package. 1.0.2: the module is absent. "
    "Signatures checked: cnot_synth(state, section_size=2) -> synth_cnot_count_full_pmh(state, section_size=2); "
    "graysynth(cnots, angles, section_size=2) -> synth_cnot_phase_aam(cnots, angles, section_size=2). Both return a QuantumCircuit.",
    [N + "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml@1.0.2", "qiskit/transpiler/synthesis/graysynth.py@0.25.0", "qiskit/synthesis/linear/cnot_synth.py@1.0.2", "qiskit/synthesis/linear_phase/cnot_phase_synth.py@1.0.2"],
    "alias_removal", "import",
    mods(["qiskit.transpiler.synthesis"]),
    "Before: `from qiskit.transpiler.synthesis import cnot_synth` -> After: `from qiskit.synthesis import synth_cnot_count_full_pmh`. "
    "Before: `from qiskit.transpiler.synthesis import graysynth` -> After: `from qiskit.synthesis import synth_cnot_phase_aam`. "
    "AQC: `qiskit.transpiler.synthesis.aqc` -> `qiskit.synthesis.unitary.aqc`; the AQCSynthesisPlugin class moved to `qiskit.transpiler.passes.synthesis` (release note).",
))
bcs.append(bc(
    "The qiskit.quantum_info.synthesis module was removed in 1.0 after deprecation in 0.46 and its objects moved to qiskit.synthesis "
    "(release note: remove_qinfo_synthesis; deprecate-qinfo-synthesis). 0.25.0: qiskit/quantum_info/synthesis/ exists. 1.0.2: absent. "
    "qiskit.synthesis exports OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, "
    "synth_clifford_full and synth_cnotdihedral_full at 1.0.2. cnot_rxx_decompose has no replacement in the note.",
    [N + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml@1.0.2", N + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml@1.0.2", "qiskit/quantum_info/synthesis@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.quantum_info.synthesis"]),
    "Before: `from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer` -> After: `from qiskit.synthesis import OneQubitEulerDecomposer` "
    "(likewise TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). Before: decompose_clifford -> After: `from qiskit.synthesis import synth_clifford_full`. "
    "Before: decompose_cnotdihedral -> After: `synth_cnotdihedral_full`.",
    True,
    "cnot_rxx_decompose was removed with no replacement in the note; its use cannot be mapped from the sources.",
))

# ---- 2. quantum_info ----
bcs.append(bc(
    "qiskit.quantum_info.PauliTable, StabilizerTable and random_pauli_table were removed in 1.0 after deprecation in 0.43 (release note: remove-deprecated-in-quantum-info). "
    "0.25.0: exported from qiskit.quantum_info. 1.0.2: PauliTable and StabilizerTable are not exported; random_pauli_table is not defined.",
    [N + "1.0/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml@1.0.2 (note file is under 0.45/)", "qiskit/quantum_info/__init__.py@0.25.0"],
    "class_removal", "reference",
    [
        {"fqn": "qiskit.quantum_info.PauliTable", "member": None},
        {"fqn": "qiskit.quantum_info.StabilizerTable", "member": None},
        {"fqn": "qiskit.quantum_info.random_pauli_table", "member": None},
    ],
    "Before: `PauliTable` / `StabilizerTable` / `random_pauli_table` -> After: `PauliList` and `random_pauli_list` (release note; both exported at 1.0.2).",
))
bcs.append(bc(
    "qiskit.quantum_info.random_stabilizer_table was removed in 1.0 after deprecation in 0.39 (release note: remove-deprecated-code-in-0.22). "
    "0.25.0: exported from qiskit.quantum_info; 1.0.2: not defined.",
    [N + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml@0.45", "qiskit/quantum_info/random (0.25.0 export)"],
    "method_removal", "reference",
    mods(["qiskit.quantum_info.random_stabilizer_table"]),
    "Before: `random_stabilizer_table(...)` -> After: `random_pauli_list(...)` (release note; exported at 1.0.2).",
))
bcs.append(bc(
    "qiskit.quantum_info.decompose_clifford was removed in 1.0 after deprecation in 0.40 (release notes: rollup / deprecate-qinfo-synthesis). "
    "0.25.0: exported from qiskit.quantum_info; 1.0.2: not defined.",
    [N + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml@1.0.2", "qiskit/quantum_info/__init__.py@0.25.0"],
    "method_removal", "reference",
    mods(["qiskit.quantum_info.decompose_clifford"]),
    "Before: `decompose_clifford(cliff)` -> After: `from qiskit.synthesis import synth_clifford_full` and `synth_clifford_full(cliff)` (release note).",
))
bcs.append(bc(
    "pauli_basis no longer accepts the pauli_list argument (release note: remove-deprecated-code-in-0.22, deprecated in 0.39). "
    "0.25.0: pauli_basis(num_qubits, weight=False, pauli_list=None). 1.0.2: pauli_basis(num_qubits, weight=False). "
    "Only the pauli_list parameter was removed; num_qubits and weight are unchanged.",
    [N + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml@0.45", "qiskit/quantum_info/operators/symplectic/pauli_utils.py@0.25.0 and @1.0.2"],
    "optional_param_removal", "call",
    mods(["qiskit.quantum_info.pauli_basis"]),
    "The note gives no replacement for pauli_list. Calls must drop the argument; any subset selection has to be done on the returned PauliList.",
    True,
    "No replacement is stated for pauli_list.",
))
pauli_init = ["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.symplectic.Pauli", "qiskit.quantum_info.operators.symplectic.pauli.Pauli"]
bcs.append(bc(
    "Pauli(label=...): the label keyword of the Pauli initializer was removed in 1.0 after deprecation in 0.17 (release note: remove_8070). "
    "0.25.0: Pauli.__init__(self, data=None, x=None, z=None, *, label=None): x is positional-or-keyword, z and label are keyword-only; 1.0.2: Pauli.__init__(self, data=None).",
    [N + "1.0/remove_8070-09b64e3a2aca1c2d.yaml@1.0.2", "qiskit/quantum_info/operators/symplectic/pauli.py@0.25.0 and @1.0.2"],
    "optional_param_removal", "call",
    members(pauli_init, "__init__"),
    "Before: `Pauli(label='XYZ')` -> After: `Pauli('XYZ')` (label passed positionally; release note).",
    False, "",
    {"keywords": ["label"]},
))
bcs.append(bc(
    "Pauli(x=..., z=...): the separate x and z arrays of the Pauli initializer were removed in 1.0 after deprecation in 0.17 (release note: remove_8070). "
    "0.25.0: Pauli.__init__ has x positional-or-keyword and z keyword-only; 1.0.2: Pauli.__init__(self, data=None) only.",
    [N + "1.0/remove_8070-09b64e3a2aca1c2d.yaml@1.0.2", "qiskit/quantum_info/operators/symplectic/pauli.py@0.25.0 and @1.0.2"],
    "optional_param_removal", "call",
    members(pauli_init, "__init__"),
    "Before: `Pauli(z=z, x=x)` / `Pauli((z, x))` -> After: `Pauli((z, x[, phase]))` (tuple form, as the release note states).",
))

# ---- 3. visualization ----
state_fns = ["plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"]
state_eps = [f"qiskit.visualization.{f}" for f in state_fns] + [f"qiskit.visualization.state_visualization.{f}" for f in state_fns]
bcs.append(bc(
    "The rho keyword of the state plotting functions was removed in 1.0 (release note: remove_depreciated_0.15_code, deprecated in 0.15). "
    "0.25.0: plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec and plot_state_qsphere take a keyword-only rho argument. "
    "1.0.2: those signatures have no rho argument. Only keyword passing of rho is affected (rho was keyword-only).",
    [N + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml@0.45", "qiskit/visualization/state_visualization.py@0.25.0 and @1.0.2"],
    "optional_param_removal", "call",
    mods(state_eps),
    "Before: `plot_state_hinton(state, rho=rho)` -> After: `plot_state_hinton(state)` with the matrix passed as `state` (release note: rho was replaced by state).",
    False, "",
    {"keywords": ["rho"]},
))
bcs.append(bc(
    "qiskit.visualization.state_visualization.num_to_latex_ket and numbers_to_latex_terms were removed in 1.0 "
    "(release note: fix_11143, removed in 0.40). 0.25.0: defined in qiskit/visualization/state_visualization.py; 1.0.2: not defined.",
    [N + "1.0/fix_11143-d32a262538873a9d.yaml@1.0.2", "qiskit/visualization/state_visualization.py@0.25.0"],
    "method_removal", "reference",
    mods(["qiskit.visualization.state_visualization.num_to_latex_ket", "qiskit.visualization.state_visualization.numbers_to_latex_terms"]),
    "The note suggests SymPy's nsimplify and latex for similar functionality; it gives no direct mapping.",
    True,
    "No direct replacement; the note only suggests SymPy functions.",
))

# ---- 4. pulse ----
bcs.append(bc(
    "The pulse builder's circuit and gate injection functions were removed in 1.0 after deprecation in 0.46 "
    "(release note: remove_deprecated_legacy_pulse_builder_commands). 0.25.0: defined in qiskit/pulse/builder.py; 1.0.2: none of them is defined.",
    [N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml@1.0.2", "qiskit/pulse/builder.py@0.25.0"],
    "method_removal", "reference",
    mods(["qiskit.pulse.builder." + n for n in ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings",
                                             "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]]),
    "The release note's example: build schedules from a schedule context and call them with pulse.call(sched). Schedules for gates come from "
    "backend.target['x'][(0,)].calibration (BackendV2) or backend.defaults().instruction_schedule_map.get('x', (0,)) (BackendV1). "
    "A direct per-gate mapping for cx/u1/u2/u3 is not in the sources.",
    True,
    "The sources give only one example; per-gate replacements are not stated.",
))
bcs.append(bc(
    "The default_transpiler_settings and default_circuit_scheduler_settings arguments of pulse.build were removed in 1.0 "
    "(release note: remove_deprecated_legacy_pulse_builder_commands). 0.25.0: build(backend=None, schedule=None, name=None, default_alignment='left', "
    "default_transpiler_settings=None, default_circuit_scheduler_settings=None). 1.0.2: build(backend=None, schedule=None, name=None, default_alignment='left').",
    [N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml@1.0.2", "qiskit/pulse/builder.py@0.25.0 and @1.0.2"],
    "optional_param_removal", "call",
    mods(["qiskit.pulse.build", "qiskit.pulse.builder.build"]),
    "Drop the two arguments; circuit-level transpile/schedule settings are not configured inside pulse.build in 1.0.",
    True,
    "The note gives no per-argument replacement.",
))
bcs.append(bc(
    "The ParametricPulse base class was removed in 1.0 after deprecation in 0.39 (release note: remove-deprecated-parametric-pulses-class). "
    "0.25.0: qiskit/pulse/library/parametric_pulses.py:54 defines ParametricPulse; 1.0.2: not defined. Library pulses such as Gaussian stay as SymbolicPulse subclasses.",
    [N + "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml@1.0.2", "qiskit/pulse/library/parametric_pulses.py@0.25.0"],
    "class_removal", "reference",
    mods(["qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses.ParametricPulse"]),
    "The note says to use SymbolicPulse and see its docs; there is no per-subclass mapping in the sources.",
    True,
    "The note gives SymbolicPulse as the replacement but no per-class mapping; user subclasses of ParametricPulse need case-by-case handling.",
))
bcs.append(bc(
    "The pulse Call instruction was removed in 1.0 (release note: deprecate-pulse-instruction-call). It was deprecated in 0.25 (release note 0.25/deprecate-pulse-Call-instruction, "
    "which names pulse.builder.call). 0.25.0: qiskit/pulse/instructions/call.py and the qiskit.pulse.Call export exist; 1.0.2: both are absent, and pulse.builder.call exists.",
    [N + "1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml@1.0.2", N + "0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml@0.25",
     "qiskit/pulse/instructions/call.py@0.25.0 (absent at 1.0.2)", "qiskit/pulse/builder.py:1703 call@1.0.2"],
    "class_removal", "reference",
    mods(["qiskit.pulse.instructions.Call", "qiskit.pulse.instructions.call.Call", "qiskit.pulse.Call"]),
    "Before: `pulse.Call(subroutine, ...)` added to a schedule -> After: `pulse.call(target, name=None, value_dict=None, **kw_params)` inside an active `pulse.build()` context (the 0.25 deprecation note's replacement; signature checked at 1.0.2). "
    "The 1.0 note itself states no alternative instruction.",
    True,
    "The argument mapping from the removed Call class to builder.call is not verified against the old Call signature.",
))
bcs.append(bc(
    "ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0 (release note: remove-pulse-scoped-parameters). "
    "0.25.0: qiskit/pulse/schedule.py defines both on ScheduleBlock (lines 1228, 1626); 1.0.2: neither exists.",
    [N + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml@1.0.2", "qiskit/pulse/schedule.py@0.25.0"],
    "method_removal", "reference",
    members(["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"], "scoped_parameters", True) +
    members(["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"], "search_parameters", True),
    "Before: `block.scoped_parameters()` / `block.search_parameters(regex)` -> After: `block.parameters`, and iterate `block.references` and compare each subroutine's `.parameters` (release note).",
))
bcs.append(bc(
    "The legacy converter methods InstructionToQobjConverter and QobjToInstructionConverter were removed in 1.0 after deprecation "
    "(release note: remove-deprecated-funcs-in-qobj-converter). 0.25.0: the public convert_* and bind_pulse methods exist in "
    "qiskit/qobj/converters/pulse_instruction.py; 1.0.2: they are absent and both classes implement __call__ (lines 124 and 544).",
    [N + "1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml@1.0.2", "qiskit/qobj/converters/pulse_instruction.py@0.25.0 and @1.0.2"],
    "method_removal", "reference",
    [t for ep in ["qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"]
     for m in ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency",
               "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]
     for t in members([ep], m)] +
    [t for ep in ["qiskit.qobj.converters.QobjToInstructionConverter", "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"]
     for m in ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
               "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]
     for t in members([ep], m)],
    "Call the converter instance instead of the removed methods: the classes are used as functions (`InstructionToQobjConverter(...)(instruction)`, release note).",
))

# ---- 5. circuit: removed QuantumCircuit members, registers, bits ----
bcs.append(bc(
    "QuantumCircuit.cnot, toffoli, fredkin, mct and i were removed in 1.0 after deprecation in 0.45 (release note: deprecate-duplicates). "
    "0.25.0: defined in qiskit/circuit/quantumcircuit.py; 1.0.2: not defined.",
    [N + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml@0.45", N + "1.0/remove-extensions-ce520ba419c93c58.yaml@1.0.2", "qiskit/circuit/quantumcircuit.py@0.25.0"],
    "method_removal", "reference",
    members(QC, "cnot", True) + members(QC, "toffoli", True) + members(QC, "fredkin", True) + members(QC, "mct", True) + members(QC, "i", True),
    "Before: `qc.cnot(a, b)` -> `qc.cx(a, b)`; `qc.toffoli` -> `qc.ccx`; `qc.fredkin` -> `qc.cswap`; `qc.mct` -> `qc.mcx`; `qc.i` -> `qc.id` (release note; cx, ccx, cswap, mcx and id are defined at 1.0.2).",
))
bcs.append(bc(
    "QuantumCircuit.bind_parameters was removed in 1.0 after deprecation in 0.45 (release note: remove-bind-parameters). "
    "0.25.0: defined in qiskit/circuit/quantumcircuit.py:2892; 1.0.2: not defined.",
    [N + "1.0/remove-bind-parameters-13da38072c28a881.yaml@1.0.2", "qiskit/circuit/quantumcircuit.py@0.25.0"],
    "method_removal", "reference",
    members(QC, "bind_parameters", True),
    "Before: `qc.bind_parameters(values)` -> After: `qc.assign_parameters(values)` (the release note says it is a drop-in replacement with all its defaults).",
))
bcs.append(bc(
    "QuantumCircuit.qasm() was removed in 1.0 after deprecation in 0.46 (release note: rollup-removals). 0.25.0: defined at quantumcircuit.py:1601; 1.0.2: not defined.",
    [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.0.2", "qiskit/circuit/quantumcircuit.py@0.25.0"],
    "method_removal", "reference",
    members(QC, "qasm", True),
    "Before: `qc.qasm()` -> After: `from qiskit import qasm2`; `qasm2.dumps(qc)` (qiskit/qasm2/__init__.py exports dumps at 1.0.2).",
))
bcs.append(bc(
    "Instruction.qasm() was removed in 1.0 after deprecation in 0.45 (release note: deprecate-circuit-qasm). 0.25.0: defined at qiskit/circuit/instruction.py:459; 1.0.2: not defined.",
    [N + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml@1.0.2", "qiskit/circuit/instruction.py@0.25.0"],
    "method_removal", "reference",
    members(INSTR, "qasm", True),
    "Before: `instruction.qasm()` -> After: export the enclosing circuit: `qasm2.dumps(circuit)` (release note).",
    True,
    "The note exports a whole circuit; a per-instruction replacement is not stated, and subclass overrides are not all checked.",
))
bcs.append(bc(
    "QuantumRegister.qasm() and ClassicalRegister.qasm() were removed in 1.0 (release note: rollup-removals). 0.25.0: defined in quantumregister.py:69 and classicalregister.py:68; 1.0.2: not defined.",
    [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.0.2", "qiskit/circuit/quantumregister.py@0.25.0", "qiskit/circuit/classicalregister.py@0.25.0"],
    "method_removal", "reference",
    members(QREG, "qasm") + members(CREG, "qasm"),
    "The note says there is no replacement needed; to export OpenQASM 2, use `qasm2.dumps(circuit)` on the whole circuit.",
))
bcs.append(bc(
    "QuantumCircuit.header and QuantumCircuit.extension_lib data attributes were removed in 1.0 after deprecation in 0.45 (release notes: qasm2-new-api, remove-deprecated-quantumcircuit). "
    "0.25.0: class attributes at quantumcircuit.py:217-218; 1.0.2: not defined.",
    [N + "0.45/qasm2-new-api-4e1e4803d6a5a175.yaml@0.45", N + "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml@1.0.2", "qiskit/circuit/quantumcircuit.py@0.25.0"],
    "field_removal", "read",
    members(QC, "header", True) + members(QC, "extension_lib", True),
    "The note states no alternative; the OpenQASM 2 header is produced by qasm2.dumps.",
    True,
    "No replacement attribute; the fix depends on how the client read these.",
))
bcs.append(bc(
    "QuantumCircuit.metadata can no longer be set to None (release note: rollup-removals, deprecated in 0.43). The setter raises TypeError for any non-dict value at 1.0.2 "
    "(qiskit/circuit/quantumcircuit.py:469-474). 0.25.0: the setter also accepted None.",
    [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.0.2", "qiskit/circuit/quantumcircuit.py@1.0.2:469-474"],
    None, "write", members(QC, "metadata", True),
    "Before: `qc.metadata = None` to clear -> After: `qc.metadata = {}` (release note).",
))
gate_fns = [
    ("diagonal", "Before: `qc.diagonal(diag, qubit)` -> After: `qc.append(DiagonalGate(diag), qubit)` (0.25.0 body: `return self.append(DiagonalGate(diag), qubit)`; DiagonalGate(diag) at 1.0.2)."),
    ("hamiltonian", "Before: `qc.hamiltonian(operator, time, qubits, label=None)` -> After: `qc.append(HamiltonianGate(data=operator, time=time, label=label), qubits, [])` (0.25.0 body; HamiltonianGate(data, time, label=None) at 1.0.2)."),
    ("uc", "Before: `qc.uc(gate_list, q_controls, q_target, up_to_diagonal=False)` -> After: `qc.append(UCGate(gate_list, up_to_diagonal), [q_target] + q_controls)` (0.25.0 body; UCGate(gate_list, up_to_diagonal=False) at 1.0.2)."),
    ("ucrx", "Before: `qc.ucrx(angle_list, q_controls, q_target)` -> After: `qc.append(UCRXGate(angle_list), [q_target] + q_controls, [])` (0.25.0 body; UCRXGate(angle_list) at 1.0.2)."),
    ("ucry", "Before: `qc.ucry(angle_list, q_controls, q_target)` -> After: `qc.append(UCRYGate(angle_list), [q_target] + q_controls, [])` (0.25.0 body; UCRYGate at 1.0.2)."),
    ("ucrz", "Before: `qc.ucrz(angle_list, q_controls, q_target)` -> After: `qc.append(UCRZGate(angle_list), [q_target] + q_controls, [])` (0.25.0 body; UCRZGate at 1.0.2)."),
]
for name, adapt in gate_fns:
    bcs.append(bc(
        f"QuantumCircuit.{name} was removed in 1.0 after pending deprecation in 0.45 (release note: deprecate-extensions; remove-extensions). "
        f"0.25.0: attached to QuantumCircuit by qiskit/extensions/ ({name} defined there); 1.0.2: not defined.",
        [N + "1.0/remove-extensions-ce520ba419c93c58.yaml@1.0.2", N + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml@0.45"],
        "method_removal", "reference",
        members(QC, name, True),
        adapt,
    ))
bcs.append(bc(
    "QuantumCircuit.iso and QuantumCircuit.squ were removed in 1.0 (release note: remove-extensions, deprecate-extensions). "
    "0.25.0: attached by qiskit/extensions/quantum_initializer/isometry.py:626 and squ.py:204; 1.0.2: not defined. "
    "QuantumCircuit.isometry is not defined at 0.25.0, so the note's isometry name is not targeted.",
    [N + "1.0/remove-extensions-ce520ba419c93c58.yaml@1.0.2", "qiskit/extensions/quantum_initializer/isometry.py@0.25.0", "qiskit/extensions/quantum_initializer/squ.py@0.25.0"],
    "method_removal", "reference",
    members(QC, "iso", True) + members(QC, "squ", True),
    "iso: the 0.25.0 body appends Isometry(isometry, len(q_ancillas_zero), len(q_ancillas_dirty), epsilon=epsilon) on the listed qubits; Isometry(isometry, num_ancillas_zero, num_ancillas_dirty, epsilon=...) exists at 1.0.2 (the qubit ordering must be copied from the old call). "
    "squ: SingleQubitUnitary is gone; the note's mapping to UnitaryGate does not cover the old mode/up_to_diagonal arguments.",
    True,
    "The qubit-order mapping for iso and the mode/up_to_diagonal mapping for squ are not verified.",
))
bcs.append(bc(
    "QuantumCircuit.snapshot was removed in 1.0 (release note: deprecate-extensions, remove-extensions; the Snapshot class is removed). "
    "0.25.0: attached from qiskit/extensions/simulator/snapshot.py; 1.0.2: QuantumCircuit.snapshot is not defined. qiskit.pulse.instructions.Snapshot is a different class and remains.",
    [N + "1.0/remove-extensions-ce520ba419c93c58.yaml@1.0.2", "qiskit/extensions/simulator/snapshot.py@0.25.0"],
    "method_removal", "reference",
    members(QC, "snapshot", True),
    "The note says snapshots are superseded by Aer's save instructions; no Qiskit replacement is given.",
    True,
    "No Qiskit replacement; the note points to Aer save instructions.",
))
bcs.append(bc(
    "Register.name_format was removed in 1.0 after deprecation in 0.40 (release note: rollup-removals). "
    "Register names are no longer restricted by a regular expression (release note). 0.25.0: Register.name_format is defined (register.py:56); 1.0.2: not defined.",
    [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.0.2", "qiskit/circuit/register.py@0.25.0:56"],
    "field_removal", "read",
    members(REG, "name_format", True) + members(QREG, "name_format", True) + members(CREG, "name_format", True),
    "The note says register names are no longer restricted. Delete reads of name_format; no replacement attribute is needed.",
))
bcs.append(bc(
    "Bit.register and Bit.index properties were removed in 1.0 after deprecation in 0.25 (release note: fixes_10744). "
    "0.25.0: qiskit/circuit/bit.py:72 and :94 define them; 1.0.2: neither is defined in bit.py.",
    [N + "1.0/fixes_10744-83e5f33f5db74a22.yaml@1.0.2", "qiskit/circuit/bit.py@0.25.0:72,94 (absent at 1.0.2)"],
    "field_removal", "read",
    members(BIT, "register", True) + members(BIT, "index", True),
    "Before: `bit.register` / `bit.index` -> After: `qc.find_bit(bit)` returns the containing registers and the index (release note).",
))
bcs.append(bc(
    "The Int1 and classical_function names were removed from the top-level qiskit.circuit namespace in 1.0 (release note: remove-cfun-toplevel). "
    "0.25.0: exported from qiskit.circuit through the lazy-import map (qiskit/circuit/__init__.py lines 389-391); 1.0.2: not exported from qiskit.circuit. "
    "Both names are exported by qiskit.circuit.classicalfunction at 1.0.2.",
    [N + "1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml@1.0.2", "qiskit/circuit/__init__.py@0.25.0"],
    "alias_removal", "reference",
    mods(["qiskit.circuit.Int1", "qiskit.circuit.classical_function"]),
    "Before: `from qiskit.circuit import Int1, classical_function` -> After: `from qiskit.circuit.classicalfunction import Int1, classical_function` (requires the tweedledum package, per the note; both names exported at 1.0.2 from that module).",
))
bcs.append(bc(
    "qiskit.__qiskit_version__ was removed in 1.0 after deprecation in 0.44 (release note: __qiskit_version__11305). "
    "0.25.0: qiskit/__init__.py:94 defines it; 1.0.2: not defined (qiskit.__version__ remains).",
    [N + "1.0/__qiskit_version__11305-bcf134513641462b.yaml@1.0.2", "qiskit/__init__.py@0.25.0:94"],
    "alias_removal", "reference",
    mods(["qiskit.__qiskit_version__"]),
    "Before: `qiskit.__qiskit_version__` -> After: `qiskit.__version__` (release note).",
))
bcs.append(bc(
    "The qiskit.qobj.Qobj class was removed in 1.0 after deprecation in 0.33 (release note: remove-deprecated-code-in-0.19). "
    "0.25.0: defined in qiskit/qobj/__init__.py:81 as a subclass of QasmQobj; 1.0.2: not defined.",
    [N + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml@0.45", "qiskit/qobj/__init__.py@0.25.0:81"],
    "class_removal", "reference",
    mods(["qiskit.qobj.Qobj"]),
    "Before: `Qobj(...)` -> After: `QasmQobj(...)` or `PulseQobj(...)` (release note; both exported at 1.0.2).",
))

# ---- 6. transpiler / passmanager ----
bcs.append(bc(
    "PassManager.passes and StagedPassManager.passes were removed in 1.0 (release note: upgrade-pass-manager). 0.25.0: passes property at "
    "qiskit/transpiler/passmanager.py:322 and :526; 1.0.2: not defined on the transpiler pass managers.",
    [N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml@1.0.2", "qiskit/transpiler/passmanager.py@0.25.0:322,526"],
    "method_removal", "read",
    members(PM, "passes", True) + members(SPM, "passes", True),
    "Before: `pm.passes` -> After: `pm.to_flow_controller().tasks` (release note; FlowControllerLinear.tasks is set at 1.0.2 flow_controllers.py:40).",
))
bcs.append(bc(
    "PassManager.append and PassManager.replace no longer accept max_iteration (release note: upgrade-pass-manager). "
    "0.25.0: append(passes, max_iteration=None, **flow_controller_conditions) and replace(index, passes, max_iteration=None, ...) at transpiler/passmanager.py:52, 84. "
    "1.0.2: append(passes) and replace(index, passes) at transpiler/passmanager.py:99, 113.",
    [N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml@1.0.2", "qiskit/transpiler/passmanager.py@0.25.0:52,84 and @1.0.2:99,113"],
    "optional_param_removal", "call",
    members(PM, "append", True) + members(PM, "replace", True),
    "The note gives no replacement for max_iteration; the loop bound is not expressible through the 1.0 API as shown in the sources.",
    True,
    "No replacement for max_iteration is stated in the sources.",
))
bcs.append(bc(
    "PassManager.append and PassManager.replace no longer accept flow-controller keyword arguments such as condition= and do_while= (release note: upgrade-pass-manager). "
    "0.25.0: **flow_controller_conditions is accepted; 1.0.2: the parameter is absent.",
    [N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml@1.0.2", "qiskit/transpiler/passmanager.py@0.25.0:55-56 and @1.0.2:99-113"],
    "var_keyword_removal", "call",
    members(PM, "append", True) + members(PM, "replace", True),
    "Before: `pm.append(my_pass, condition=cond, do_while=loop)` -> After: `pm.append(ConditionalController(DoWhileController(my_pass, do_while=loop), condition=cond))` "
    "(release note; ConditionalController and DoWhileController are exported by qiskit.passmanager at 1.0.2), or pass the controller to the PassManager constructor.",
))
bcs.append(bc(
    "The flow controller and fenced-object modules qiskit.transpiler.runningpassmanager and qiskit.transpiler.fencedobjs were removed in 1.0 after deprecation in 0.46 "
    "(release note: upgrade-pass-manager). 0.25.0: they define RunningPassManager, FlowController, FlowControllerLinear, DoWhileController, ConditionalController, FencedObject, FencedPropertySet and FencedDAGCircuit. "
    "1.0.2: both files are absent; the flow controllers now live in qiskit.passmanager.flow_controllers.",
    [N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml@1.0.2", "qiskit/transpiler/runningpassmanager.py@0.25.0 (absent at 1.0.2)", "qiskit/transpiler/fencedobjs.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.transpiler.runningpassmanager", "qiskit.transpiler.fencedobjs"]),
    "Flow controllers: use qiskit.passmanager (FlowControllerLinear, DoWhileController, ConditionalController) and pass every task to the constructor, since append() on the controllers was removed (release note). "
    "FencedObject classes were removed with no replacement stated.",
    True,
    "No replacement for FencedObject / FencedPropertySet / FencedDAGCircuit in the sources.",
))
bcs.append(bc(
    "The BIPMapping routing pass was removed in 1.0 after deprecation in 0.43 (release note: remove-deprecated-bip-mapper). "
    "0.25.0: qiskit/transpiler/passes/routing/bip_mapping.py, exported from qiskit.transpiler.passes; 1.0.2: absent.",
    [N + "1.0/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml@1.0.2", "qiskit/transpiler/passes/routing/bip_mapping.py@0.25.0 (absent at 1.0.2)"],
    "class_removal", "reference",
    mods(["qiskit.transpiler.passes.BIPMapping", "qiskit.transpiler.passes.routing.BIPMapping"]),
    "The note says it is now an external plugin (qiskit-bip-mapper) that integrates with transpile; no in-tree replacement call is shown.",
    True,
    "External plugin; the sources give no in-tree replacement call.",
))
bcs.append(bc(
    "The Unroller transpiler pass was removed in 1.0 after deprecation in 0.45 (release note: remove-deprecated-unroller). 0.25.0: qiskit/transpiler/passes/basis/unroller.py:22; 1.0.2: not exported.",
    [N + "1.0/remove-deprecated-unroller-4693330708c681e0.yaml@1.0.2", N + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml@0.45", "qiskit/transpiler/passes/basis/unroller.py@0.25.0"],
    "class_removal", "reference",
    mods(["qiskit.transpiler.passes.Unroller", "qiskit.transpiler.passes.basis.Unroller"]),
    "Before: `Unroller(basis_gates)` -> After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` where std_eqlib is StandardEquivalenceLibrary (release note; both passes are exported at 1.0.2).",
))
bcs.append(bc(
    "The CXDirection and CheckCXDirection passes were removed in 1.0 after deprecation in 0.37 (release note: removed_deprecated_0.21). "
    "0.25.0: qiskit/transpiler/passes/utils/cx_direction.py and check_cx_direction.py define them as subclasses of GateDirection/CheckGateDirection; 1.0.2: not exported.",
    [N + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml@0.45", "qiskit/transpiler/passes/utils/cx_direction.py@0.25.0"],
    "class_removal", "reference",
    mods(["qiskit.transpiler.passes.CXDirection", "qiskit.transpiler.passes.CheckCXDirection"]),
    "Before: `CXDirection(coupling_map)` -> After: `GateDirection(coupling_map)`; `CheckCXDirection(coupling_map)` -> `CheckGateDirection(coupling_map)` "
    "(release note; both take (coupling_map, target=None) at 1.0.2).",
))
bcs.append(bc(
    "The LinearFunctionsSynthesis pass was removed in 1.0 after deprecation in 0.40 (release note: rollup-removals). "
    "0.25.0: qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py:24; 1.0.2: not exported.",
    [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.0.2", "qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py@0.25.0"],
    "class_removal", "reference",
    mods(["qiskit.transpiler.passes.LinearFunctionsSynthesis"]),
    "The note says the pass was a thin wrapper around HighLevelSynthesis, which should be used instead; the sources give no argument mapping.",
    True,
    "The note gives HighLevelSynthesis but no argument mapping.",
))
bcs.append(bc(
    "NoiseAdaptiveLayout and CrosstalkAdaptiveSchedule transpiler passes were removed in 1.0 after deprecation in 0.46 (release note: remove-old-noise-passes). "
    "0.25.0: qiskit/transpiler/passes/layout/noise_adaptive_layout.py and optimization/crosstalk_adaptive_schedule.py define them; 1.0.2: not exported.",
    [N + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml@1.0.2", "qiskit/transpiler/passes/layout/noise_adaptive_layout.py@0.25.0"],
    "class_removal", "reference",
    mods(["qiskit.transpiler.passes.NoiseAdaptiveLayout", "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"]),
    "The note says NoiseAdaptiveLayout is largely superseded by VF2Layout / VF2PostLayout and that CrosstalkAdaptiveSchedule has no replacement (no backend sets the properties it needs).",
    True,
    "The VF2 replacement is described as 'largely superseded', not as a drop-in; CrosstalkAdaptiveSchedule has no replacement.",
))
bcs.append(bc(
    "preset_passmanagers.common.get_vf2_call_limit was removed in 1.0 after deprecation in 0.25 (release note: deprecation-passmanager-0.25). "
    "0.25.0: defined in qiskit/transpiler/preset_passmanagers/common.py; 1.0.2: absent, get_vf2_limits is defined.",
    [N + "1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml@1.0.2", "qiskit/transpiler/preset_passmanagers/common.py@0.25.0"],
    "method_removal", "reference",
    mods(["qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"]),
    "Before: `get_vf2_call_limit(...)` -> After: `get_vf2_limits(...)` (release note; defined at 1.0.2 common.py).",
))
bcs.append(bc(
    "CouplingMap.subgraph was removed in 1.0 after deprecation in 0.20 (release note: removed_deprecation_0.20). "
    "0.25.0: defined at qiskit/transpiler/coupling.py:134; 1.0.2: not defined.",
    [N + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml@0.45", "qiskit/transpiler/coupling.py@0.25.0:134"],
    "method_removal", "reference",
    members(["qiskit.transpiler.CouplingMap", "qiskit.transpiler.coupling.CouplingMap"], "subgraph", True),
    "The note says reduce() can be used in place of subgraph. In 1.0.2 reduce(mapping, check_if_connected=True) takes a mapping, not a node list, so the call must be rewritten by hand.",
    True,
    "reduce() takes a mapping, not a node list; the note does not give an argument mapping.",
))
bcs.append(bc(
    "RZXCalibrationBuilder no longer accepts qubit_channel_mapping (release note: remove-deprecated-code-in-0.22.0, deprecated in 0.39). "
    "0.25.0: RZXCalibrationBuilder(instruction_schedule_map=None, qubit_channel_mapping=None, verbose=True, target=None); "
    "1.0.2: RZXCalibrationBuilder(instruction_schedule_map=None, verbose=True, target=None).",
    [N + "0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml@0.45", "qiskit/transpiler/passes/calibration/rzx_builder.py@0.25.0 and @1.0.2"],
    "optional_param_removal", "call",
    mods(["qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder"]),
    "Drop the qubit_channel_mapping argument. The note gives no replacement.",
    True,
    "No replacement stated for qubit_channel_mapping.",
))
bcs.append(bc(
    "The scheduling calibration_creators and rzx_templates import paths were removed in 1.0 (release note: rollup-removals). 0.25.0: qiskit/transpiler/passes/scheduling/calibration_creators.py exists; 1.0.2: both are absent.",
    [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.0.2", "qiskit/transpiler/passes/scheduling/calibration_creators.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates"]),
    "Before: `from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder` -> After: `from qiskit.transpiler.passes import RZXCalibrationBuilder`; "
    "`rzx_templates` is imported from qiskit.transpiler.passes (release note; RZXCalibrationBuilderNoEcho and rzx_templates are exported there at 1.0.2).",
))
bcs.append(bc(
    "PrimitiveJob.submit was removed in 1.0 after deprecation in 0.46 (release note: update-primitive-job). "
    "0.25.0: defined in qiskit/primitives/primitive_job.py:44; 1.0.2: not defined. PrimitiveJob now inherits BasePrimitiveJob. "
    "wait_for_final_state is not defined on PrimitiveJob at 0.25.0 (it comes from JobV1), so it is not listed.",
    [N + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml@1.0.2", "qiskit/primitives/primitive_job.py@0.25.0:44"],
    "method_removal", "reference",
    members(["qiskit.primitives.PrimitiveJob", "qiskit.primitives.primitive_job.PrimitiveJob"], "submit", True),
    "The note says submit was not meant to be public; the sources show no replacement call.",
    True,
    "No replacement stated; the note says the method was not public.",
))

# ---- 7. transpile defaults / DAG behaviour ----
bcs.append(bc(
    "providers.backend_compat.convert_to_target: default of add_delay changed from False to True in 1.0 (release note: Update_backend_model_up_conversion_logic). "
    "0.25.0: add_delay=False; 1.0.2: add_delay=True. The argument is the 5th positional parameter (index 4).",
    [N + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml@1.0.2", "qiskit/providers/backend_compat.py@0.25.0:33 and @1.0.2:32"],
    "default_value_change", "call",
    [{"fqn": "qiskit.providers.backend_compat.convert_to_target", "member": None}],
    "Keep the 0.25 behaviour by passing add_delay=False explicitly.",
    False, "",
    {"omits": [{"name": "add_delay", "position": 4}]},
))
bcs.append(bc(
    "providers.backend_compat.convert_to_target: default of filter_faulty changed from False to True in 1.0 (release note: Update_backend_model_up_conversion_logic). "
    "0.25.0: filter_faulty=False; 1.0.2: filter_faulty=True. The argument is the 6th positional parameter (index 5).",
    [N + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml@1.0.2", "qiskit/providers/backend_compat.py@0.25.0:33 and @1.0.2:32"],
    "default_value_change", "call",
    [{"fqn": "qiskit.providers.backend_compat.convert_to_target", "member": None}],
    "Keep the 0.25 behaviour by passing filter_faulty=False explicitly.",
    False, "",
    {"omits": [{"name": "filter_faulty", "position": 5}]},
))
bcs.append(bc(
    "generate_preset_pass_manager: the default of approximation_degree changed from None to 1.0 (release note: preset-pass-manager-approximation-degree). "
    "0.25.0: approximation_degree=None; 1.0.2: approximation_degree=1.0. The note says the implicit approximation no longer happens by default. "
    "The argument is the 15th parameter (index 14).",
    [N + "1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml@1.0.2", "qiskit/transpiler/preset_passmanagers/__init__.py@0.25.0:69 and @1.0.2:72"],
    "default_value_change", "call",
    mods(["qiskit.transpiler.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]),
    "Pass approximation_degree explicitly if the old implicit approximation was relied on. The old None meaning is not documented in the sources.",
    True,
    "The sources do not state the exact approximation the old None default produced.",
    {"omits": [{"name": "approximation_degree", "position": 14}]},
))
bcs.append(bc(
    "DAGCircuit.apply_operation_back and apply_operation_front reject None for qargs and cargs (release note: remove-dag-none; deprecated in 0.45 as dag-deprecate-none-args). "
    "0.25.0: qargs = tuple(qargs) if qargs is not None else () (dagcircuit.py:646 region); 1.0.2: that coercion is absent, so None is iterated.",
    [N + "1.0/remove-dag-none-be220777dc246803.yaml@1.0.2", N + "0.45/dag-deprecate-none-args-e6ef868148da275d.yaml@0.45", "qiskit/dagcircuit/dagcircuit.py@0.25.0:646 and @1.0.2:640"],
    None, "call",
    members(DAG, "apply_operation_back", True) + members(DAG, "apply_operation_front", True),
    "Before: `dag.apply_operation_back(op, None, None)` -> After: `dag.apply_operation_back(op, (), ())` (release note).",
))
bcs.append(bc(
    "The matplotlib circuit drawer's default style changed to 'iqp' in 1.0 (release note: iqp-default-1.0; change-mpl-default in 0.45 started the FutureWarning). "
    "0.25.0: default 'clifford' style; 1.0.2: circuit_visualization.py documents 'iqp' as the default. Calls that omit style= draw differently.",
    [N + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml@1.0.2", N + "0.45/change-mpl-default-55c19d84713f276c.yaml@0.45", "qiskit/visualization/circuit/circuit_visualization.py@1.0.2:101,113"],
    None, "call",
    members(QC, "draw"),
    "To keep the old look, pass style='clifford' (release note: the old default is available as the 'clifford' style). Calls that already set style= are not affected.",
    True,
    "Behaviour change without an argument; every draw call without style= is a candidate, so the list is broad and needs review.",
))

# ---- 8. removed or broken constructors ----
bcs.append(bc(
    "QCircuitImage's qregs, cregs, layout and global_phase constructor arguments were removed in 1.0 after deprecation in 0.20 (release note: removed_deprecation_0.20). "
    "0.25.0: __init__ has layout (position 7), global_phase (position 10), qregs (11), cregs (12); 1.0.2: those four are absent.",
    [N + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml@0.45", "qiskit/visualization/circuit/latex.py@0.25.0 and @1.0.2"],
    "optional_param_removal", "call",
    members(["qiskit.visualization.circuit.latex.QCircuitImage"], "__init__"),
    "Drop the removed arguments. The note gives no replacement.",
    True,
    "No replacement stated for these constructor arguments.",
))
bcs.append(bc(
    "InstructionDurations.get no longer accepts Qubit objects (or lists of them) for the qubit argument; integer indices are required (release note: remove-deprecated-code-in-0.19, deprecated in 0.33). "
    "Behaviour-only change; the signature is not changed.",
    [N + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml@0.45"],
    None, "call",
    members(["qiskit.transpiler.InstructionDurations", "qiskit.transpiler.instruction_durations.InstructionDurations"], "get"),
    "Before: `durations.get('x', qubit_obj)` -> After: `durations.get('x', index)` with the integer qubit index (release note).",
))
bcs.append(bc(
    "PulseBackendConfiguration.control no longer takes the channel argument (release note: remove-deprecated-code-in-0.19, deprecated in 0.33). "
    "0.25.0: control(qubits=None, channel=None); 1.0.2: control(qubits=None).",
    [N + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml@0.45", "qiskit/providers/models/backendconfiguration.py@0.25.0 and @1.0.2"],
    "optional_param_removal", "call",
    members(["qiskit.providers.models.PulseBackendConfiguration", "qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"], "control"),
    "Before: `config.control(channel=...)` -> After: pass the qubits argument (release note: use the qubits argument).",
))

# ---- 9. fake providers ----
bcs.append(bc(
    f"The fake-provider classes that were exported at 0.25.0 and removed by 1.0.2 were removed in 1.0 (release notes: remove-fake-provider-and-backends, remove-configfake; "
    f"deprecated in 0.46). The removed names include FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeQasmSimulator, FakeJob, FakeQobj, "
    f"FakeSherbrooke, FakeOurense, FakeNairobi, ConfigurableFakeBackend, FakeBackend5QV2 and FakeBackendSimple, plus the other {len(removed_fake)} names listed in targets "
    f"(enumerated from 0.25.0 __init__ exports minus 1.0.2 class definitions). 0.25.0: the classes are in qiskit/providers/fake_provider/. 1.0.2: they are absent. "
    f"FakeBackend, FakeBackendV2, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake1Q and the V1 fake classes that remain are not in this list.",
    [N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml@1.0.2", N + "1.0/remove-configfake-c009f3d28b4fa12b.yaml@1.0.2", "qiskit/providers/fake_provider/__init__.py@0.25.0"],
    "class_removal", "reference",
    mods([f"qiskit.providers.fake_provider.{n}" for n in removed_fake]) + mods(["qiskit.providers.fake_provider.backends"]),
    "The release note says to install qiskit-ibm-runtime and import from qiskit_ibm_runtime.fake_provider for the IBM fake backends. "
    "For the special-purpose fake backends, use GenericBackendV2(num_qubits=5) from qiskit.providers.fake_provider (signature checked at 1.0.2); the note says it will give different results.",
    True,
    "The IBM fake backends are provided by the external qiskit-ibm-runtime package, which is not in the clone; GenericBackendV2 gives different results from the removed fake backends.",
))
bcs.append(bc(
    "qiskit.providers.fake_provider.fake_backend_v2 was removed in 1.0 (release note: remove-fake-provider-and-backends, which lists FakeBackendV2, FakeBackendV2LegacyQubitProps, FakeBackend5QV2 and FakeBackendSimple). "
    "0.25.0: qiskit/providers/fake_provider/fake_backend_v2.py exists; 1.0.2: absent. FakeBackendV2 still exists at 1.0.2 in qiskit/providers/fake_provider/fake_backend.py, so only the module path is removed.",
    [N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml@1.0.2", "qiskit/providers/fake_provider/fake_backend_v2.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.providers.fake_provider.fake_backend_v2"]),
    "Before: `from qiskit.providers.fake_provider.fake_backend_v2 import FakeBackend5QV2` -> After: `from qiskit.providers.fake_provider import GenericBackendV2`; `backend = GenericBackendV2(num_qubits=5)` (release-note example; the note says results differ).",
))

# ---- 10. environment / packaging ----
bcs.append(bc(
    "The distribution was renamed: Qiskit 1.0 is one package named 'qiskit'; the metapackage and qiskit-terra are gone, and an in-place upgrade is not possible (release note: terra-nullius). "
    "0.25.0 setup.py: name='qiskit-terra'. 1.0.2 pyproject.toml: name='qiskit'.",
    [N + "1.0/terra-nullius-7ef598626d8118c1.yaml@1.0.2", "setup.py@0.25.0:60", "pyproject.toml@1.0.2:6"],
    None, "environment", None,
    "Replace qiskit-terra with qiskit in every manifest; build a new virtual environment and run pip install 'qiskit>=1.0' (release note).",
))
bcs.append(bc(
    "Dependency floors and caps raised in 1.0: rustworkx>=0.14.0 (was >=0.13.0); symengine>=0.11 is required on all platforms (was pinned <0.10 on x86_64/aarch64 in 0.25.0); numpy>=1.17,<2 (no cap at 0.25.0).",
    [N + "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml@1.0.2", N + "1.0/symengine_1-c907ed541eeb9a02.yaml@1.0.2", N + "1.0/platform-support-f7f693aaf5dec044.yaml@1.0.2", "requirements.txt@0.25.0 and @1.0.2"],
    None, "environment", None,
    "Declarations that pin rustworkx, symengine or numpy must admit these ranges; numpy 2 is excluded by the 1.0.2 requirements.txt.",
))
bcs.append(bc(
    "Qiskit 1.0 drops the qiskit-toqm extra (pip install qiskit-terra[toqm]) and requires the Rust toolchain 1.70 for source builds (raised from 1.64). "
    "The psutil dependency is removed; parallel_map process counts change unless num_processes or QISKIT_NUM_PROCS is set.",
    [N + "0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml@0.45", N + "1.0/bump-msrv-f1449061b057cac5.yaml@1.0.2", N + "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml@1.0.2", "setup.py@0.25.0 (toqm extra)", "pyproject.toml@1.0.2 (no toqm extra)"],
    None, "environment", None,
    "Drop any qiskit-terra[toqm] extra and install qiskit-toqm directly if needed. Pin a Rust toolchain of 1.70 or later for source builds.",
))
bcs.append(bc(
    "The gate-map visualizations (plot_gate_map, plot_coupling_map, plot_error_map, plot_circuit_layout) need graphviz installed in 1.0 (release note: update-gate-map-visualizations, 0.45). "
    "1.0.2: qiskit/visualization/gate_map.py uses graphviz.",
    [N + "0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml@0.45", "qiskit/visualization/gate_map.py@1.0.2"],
    None, "environment", None,
    "Install the graphviz system package and its Python binding as the note's graphviz link describes.",
))
bcs.append(bc(
    "The plugin name 'default' is reserved for the init, layout, optimization and scheduling stages (release note: default-reserved-plugin-name, 0.45). Client plugins with that name conflict with the built-in method.",
    [N + "0.45/default-reserved-plugin-name-3825c2000a579e38.yaml@0.45"],
    None, "environment", None,
    "Rename any client stage plugin named 'default'.",
))

# ---- 11. entries added after the first full build (each checked against both tags) ----
bcs.append(bc(
    "Target.aquire_alignment (the misspelled property) was removed in 1.0 after deprecation in 0.43 (release note: deprecate_aquire_alignment). "
    "0.25.0: transpiler/target.py:1147 defines aquire_alignment as an alias of acquire_alignment; 1.0.2: no aquire_alignment, and acquire_alignment is a plain attribute set in __init__ (target.py:315).",
    [N + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml@1.0.2", "qiskit/transpiler/target.py@0.25.0:1147-1157", "qiskit/transpiler/target.py@1.0.2:315"],
    "field_removal", "read",
    members(["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"], "aquire_alignment", True),
    "Before: `target.aquire_alignment` -> After: `target.acquire_alignment` (release note).",
))
bcs.append(bc(
    "The num_ancilla_qubits property of IntegerComparator and PolynomialPauliRotations was removed in 1.0 after deprecation in 0.23 "
    "(release notes: 5079_IntegerComparator_num_ancilla_qubits; num-ancilla-qubits-deprecation). 0.25.0: both properties return self.num_ancillas "
    "(integer_comparator.py:104-111; polynomial_pauli_rotations.py defines the same property); 1.0.2: neither class defines num_ancilla_qubits.",
    [N + "1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml@1.0.2", N + "0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml@0.45",
     "qiskit/circuit/library/arithmetic/integer_comparator.py@0.25.0 and @1.0.2"],
    "field_removal", "read",
    members(["qiskit.circuit.library.IntegerComparator", "qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator",
             "qiskit.circuit.library.PolynomialPauliRotations",
             "qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations"], "num_ancilla_qubits", True),
    "Before: `circuit.num_ancilla_qubits` -> After: `circuit.num_ancillas` (release notes; the 0.25.0 property returned num_ancillas).",
))
bcs.append(bc(
    "The qiskit.algorithms module was removed in 1.0 after deprecation in 0.44 (release note: remove-qiskit-algorithms). Its primitive-based algorithms moved to the standalone "
    "qiskit_algorithms package. 0.25.0: qiskit/algorithms/ exists; 1.0.2: absent.",
    [N + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml@1.0.2", "qiskit/algorithms@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.algorithms"]),
    "Use the standalone package: `from qiskit_algorithms import ...` (release note: on PyPI and GitHub). Its API is outside the clone, so the per-class mapping is not verified here.",
    True,
    "The replacement is the external qiskit_algorithms package, which is not in the library clone.",
))
bcs.append(bc(
    "The qiskit.opflow module was removed in 1.0 after deprecation in 0.44 (release note: remove-opflow-qi-utils). 0.25.0: qiskit/opflow/ exists; 1.0.2: absent. "
    "The note links an Opflow migration guide (qisk.it/opflow_migration) that is not in the 1.0.2 tree.",
    [N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml@1.0.2", "qiskit/opflow@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.opflow"]),
    "The note points to the Opflow migration guide for the per-class mapping; that guide is not in the clone, so no Before -> After is written here.",
    True,
    "Per-class mapping is in the external Opflow migration guide, which is not in the clone.",
))
bcs.append(bc(
    "Algorithm helper modules of qiskit.utils were removed in 1.0 after deprecation in 0.45 (release notes: remove-algorithm-utils; deprecate-algorithm-utils). Removed: "
    "qiskit.utils.arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation and algorithm_globals. 0.25.0: each file exists under qiskit/utils/; 1.0.2: absent.",
    [N + "1.0/remove-algorithm-utils-707648b69af439dc.yaml@1.0.2", N + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml@0.45",
     "qiskit/utils/validation.py@0.25.0 (absent at 1.0.2)", "qiskit/utils/algorithm_globals.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.utils.arithmetic", "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map", "qiskit.utils.name_unnamed_args",
          "qiskit.utils.validation", "qiskit.utils.algorithm_globals"]),
    "The note says the validation and algorithm_globals utilities are in qiskit_algorithms.utils, e.g. `from qiskit_algorithms.utils import algorithm_globals`. "
    "That package is external and its path is not verified in this clone.",
    True,
    "The replacement package is external; the path comes from the release note only.",
))
bcs.append(bc(
    "qiskit.utils.QuantumInstance and the execution helper modules were removed in 1.0 after deprecation in 0.44 (release note: remove-opflow-qi-utils). Removed: "
    "qiskit.utils.quantum_instance, backend_utils, mitigation, measurement_error_mitigation and run_circuits. 0.25.0: the files exist; 1.0.2: absent.",
    [N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml@1.0.2", "qiskit/utils/quantum_instance.py@0.25.0 (absent at 1.0.2)"],
    "alias_removal", "import",
    mods(["qiskit.utils.quantum_instance", "qiskit.utils.backend_utils", "qiskit.utils.mitigation",
          "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits"]),
    "The note says these are superseded by primitives (the QuantumInstance migration guide is linked from the note, not in the 1.0.2 tree). No class-by-class Before -> After is written.",
    True,
    "Per-class primitives mapping is not in the clone.",
))

for i, entry in enumerate(bcs):
    if entry is None:
        continue
    entry["Id"] = i
bcs = [e for e in bcs if e is not None]
for i, entry in enumerate(bcs):
    entry["Id"] = i
    # Assert the schema basics that transform_targets will enforce.
    assert entry["Changed_object"]["type"] in ("reference", "import", "call", "read", "write", "subclass", "config", "environment")
    if entry["Changed_object"]["type"] not in ("config", "environment"):
        assert entry["Changed_object"].get("targets"), entry["BC_description"][:60]
    if entry["RequireInfoFlag"]:
        assert entry["RequireInfo"], entry["BC_description"][:60]
with open(OUT, "w") as f:
    json.dump({"breaking_changes": bcs}, f, indent=2)
print(len(bcs), "breaking changes written to", OUT)
