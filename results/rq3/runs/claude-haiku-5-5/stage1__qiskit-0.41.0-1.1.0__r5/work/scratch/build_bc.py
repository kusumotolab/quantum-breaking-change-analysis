"""Build bc_candidate_list.json for qiskit 0.23.1 -> 1.1.0 (Stage 1).

Every entry was checked against the library clone (git show / git grep at both tags)
and the release notes named in its Reference. Entries that the sources contradict
were dropped and are listed in GAPS below, not emitted.
"""
import json
import sys

WORK = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-0.41.0-1.1.0__r5/work"

OLD = "0.23.1 (d4e7144efa9c661817161f84553313bf39406fac)"
NEW = "1.1.0 (7d29dc1b33ab0229bc77ab773b8d2f7fd2589552)"


def tgt(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = bool(uncertain)
    return t


def bc(kind, bc_type, changed, targets, desc, adapt, refs, require=None, flag=False, arg_filters=None):
    obj = {"type": changed}
    if targets is not None:
        obj["targets"] = targets
    if arg_filters:
        obj["argFilters"] = arg_filters
    return {
        "Id": None,
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": obj,
        "Adaptation_method": adapt,
        "RequireInfoFlag": bool(flag),
        "RequireInfo": require or "",
    }


QC_ENTRY = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
PT_ENTRY = ["qiskit.quantum_info", "qiskit.quantum_info.operators", "qiskit.quantum_info.operators.symplectic"]
PAULI_ENTRY = ["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli", "qiskit.quantum_info.operators.symplectic.Pauli"]
PRIM_EST = ["qiskit.primitives.Estimator", "qiskit.primitives.estimator.Estimator"]
PRIM_SAMP = ["qiskit.primitives.Sampler", "qiskit.primitives.sampler.Sampler"]
PLOT_FNS = ["plot_state_hinton", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere", "plot_bloch_multivector"]
RZX = ["qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.calibration.RZXCalibrationBuilder",
       "qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder"]
RZX_NE = [n.replace("RZXCalibrationBuilder", "RZXCalibrationBuilderNoEcho") for n in RZX]

NOTE_REM = "releasenotes/notes/1.0/remove-execute-699e9aca1662c174.yaml"
ALL = []

# 0 execute
ALL.append(bc(
    "reference", "method_removal", "reference",
    [tgt("qiskit.execute"), tgt("qiskit.execute_function")],
    f"qiskit.execute / qiskit.execute_function.execute was removed. In {OLD} `qiskit/__init__.py` exports "
    f"`execute` from `qiskit.execute_function`; at {NEW} neither the name nor the module exists. The removed "
    "function also took `qobj_id`/`qobj_header` (deprecated in 0.21) and `max_credits`.",
    "Before: `from qiskit import execute\njob = execute(circuit, backend)`\n"
    "After: `from qiskit import transpile\nnew_circuit = transpile(circuit, backend)\njob = backend.run(new_circuit)`\n"
    "Alternative for backends without primitives: `from qiskit.primitives import BackendSampler; job = BackendSampler(backend).run(circuit)`.",
    [NOTE_REM, "releasenotes/notes/0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml",
     "releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",
     f"source: 0.23.1 qiskit/__init__.py, qiskit/execute_function.py; 1.1.0 qiskit/__init__.py (no execute), file absent"]))

# 1 BasicAer
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.BasicAer"), tgt("qiskit.providers.basicaer")],
    f"qiskit.BasicAer and the qiskit.providers.basicaer package were removed. Present at {OLD} "
    f"(`qiskit/__init__.py` line 90), absent at {NEW}. Replaced by qiskit.providers.basic_provider "
    "(BasicProvider has no global instance) and qiskit.quantum_info for the statevector/unitary simulators.",
    "Before: `from qiskit import BasicAer\nbackend = BasicAer.get_backend('qasm_simulator')`\n"
    "After: `from qiskit.providers.basic_provider import BasicProvider\nbackend = BasicProvider().get_backend('basic_simulator')`\n"
    "Statevector simulator: use `qiskit.quantum_info.Statevector`; unitary simulator: `qiskit.quantum_info.Operator` (per the table in the note).",
    ["releasenotes/notes/1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml",
     "source: 1.1.0 qiskit/providers/basic_provider exists; qiskit/providers/basicaer absent"]))

# 2 qiskit.algorithms
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.algorithms")],
    f"The qiskit.algorithms module was removed (deprecated in the 0.24 and 0.25 notes). Present at {OLD}, absent at {NEW}. "
    "The primitive-based algorithms moved to the standalone qiskit-algorithms package (import name qiskit_algorithms).",
    "Before: `from qiskit.algorithms import VQE`\nAfter: `pip install qiskit-algorithms` then `from qiskit_algorithms import VQE`. "
    "Algorithms that use QuantumInstance or opflow were not migrated and have no replacement in that package.",
    ["releasenotes/notes/0.25/deprecate-algorithms-7149dee2da586549.yaml",
     "releasenotes/notes/1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml",
     "source: 0.23.1 qiskit/algorithms/; 1.1.0 absent"],
    require="The package-level rename is explicit in the notes. Which QuantumInstance-based classes have no replacement must be checked per client usage; no per-class mapping is in this clone.",
    flag=True))

# 3 qiskit.opflow
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.opflow")],
    f"The qiskit.opflow module was removed (deprecated in 0.24, notes say 'see Opflow Migration'). Present at {OLD}, absent at {NEW}.",
    "No Before->After code is given in the clone. The notes point to the external migration guide https://qisk.it/opflow_migration.",
    ["releasenotes/notes/0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml",
     "source: 0.23.1 qiskit/opflow/; 1.1.0 absent"],
    require="No in-repo migration mapping; the external Opflow migration guide was not fetched in Stage 1. Each opflow usage needs a manual decision.",
    flag=True))

# 4 QuantumInstance
ALL.append(bc(
    "reference", "class_removal", "reference",
    [tgt("qiskit.utils.QuantumInstance"), tgt("qiskit.utils.quantum_instance")],
    f"qiskit.utils.QuantumInstance (module qiskit.utils.quantum_instance) was removed. Exported from qiskit.utils at {OLD}; "
    f"absent from qiskit.utils at {NEW}. Superseded by primitives (BaseSampler / BaseEstimator).",
    "Before: `QuantumInstance(backend)` passed to an algorithm or to run_circuits. "
    "After: use `qiskit.primitives.Sampler` / `Estimator` (or `BackendSampler(backend)` for backends without primitives) and pass them to the algorithm.",
    ["releasenotes/notes/0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml",
     "releasenotes/notes/1.0/remove-execute-699e9aca1662c174.yaml",
     "source: 0.23.1 qiskit/utils/__init__.py exports QuantumInstance; 1.1.0 qiskit/utils/__init__.py does not"],
    require="The notes say QuantumInstance is superseded by BaseSampler but give no call-site mapping. Options and run-config handling differ, so each use needs review.",
    flag=True))

# 5 qiskit.util
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.util")],
    f"The qiskit.util import location was removed (deprecated since 0.17). Present at {OLD} (qiskit/util.py), absent at {NEW}.",
    "Before: `from qiskit.util import ...`\nAfter: `from qiskit.utils import ...`",
    ["releasenotes/notes/0.25/remove-util-3cd9eae2efc95176.yaml",
     "source: 0.23.1 qiskit/util.py; 1.1.0 absent, qiskit/utils/ present"]))

# 6 qiskit.extensions moved gates
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.extensions")],
    f"The qiskit.extensions module was removed. Its gate and initializer classes moved to qiskit.circuit.library "
    f"(verified at {NEW}: UnitaryGate, Initialize, Isometry, UCGate, UCRXGate, UCRYGate, UCRZGate, UCPauliRotGate, "
    f"DiagonalGate, HamiltonianGate). Present under qiskit/extensions/ at {OLD}.",
    "Before: `from qiskit.extensions import UnitaryGate, Initialize, UCGate`\n"
    "After: `from qiskit.circuit.library import UnitaryGate, Initialize, UCGate`",
    ["releasenotes/notes/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml",
     "source: 0.23.1 qiskit/extensions/*; 1.1.0 qiskit/circuit/library/{generalized_gates,data_preparation}/ and qiskit/circuit/library/__init__.py exports"],
    require="Snapshot and SingleQubitUnitary were removed with the module and have no circuit-library replacement in this clone (the note says Snapshot is superseded by Aer save instructions, not verified here). MCGupDiag was listed as moved but its 1.1.0 path was not checked.",
    flag=True))

# 7 QuantumCircuit monkey-patched methods
QC_METHODS = ["snapshot", "squ", "diagonal", "hamiltonian", "iso", "isometry", "uc", "ucrx", "ucry", "ucrz"]
ALL.append(bc(
    "reference", "method_removal", "reference",
    [tgt(f"{e}", m, uncertain=True) for e in QC_ENTRY for m in QC_METHODS],
    f"QuantumCircuit methods added by qiskit.extensions at {OLD} were removed: snapshot, squ, diagonal, hamiltonian, iso, "
    f"isometry, uc, ucrx, ucry, ucrz (each set as `QuantumCircuit.<name> = ...` in qiskit/extensions/*). None exist at {NEW}.",
    "No migration is given in the clone. The gate classes are in qiskit.circuit.library (see the moved-gates entry); the call "
    "would become `qc.append(<GateClass>(...), qubits)`. Snapshot instructions moved to Aer save instructions (not checked here).",
    ["releasenotes/notes/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml",
     "source: 0.23.1 qiskit/extensions/*.py `QuantumCircuit.<name> =` lines; 1.1.0 no QuantumCircuit.<name> assignment"],
    require="No Before->After in the sources for these methods; the gate-class mapping per method is unconfirmed.",
    flag=True))

# 8 Unroller
ALL.append(bc(
    "reference", "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.Unroller"), tgt("qiskit.transpiler.passes.basis.Unroller"),
     tgt("qiskit.transpiler.passes.basis.unroller")],
    f"The Unroller transpiler pass was removed. Exported from qiskit.transpiler.passes at {OLD}; "
    f"qiskit/transpiler/passes/basis/unroller.py absent at {NEW}.",
    "Before: `PassManager([Unroller(['u1','u2','u3','cx'])])`\n"
    "After (from the note): `from qiskit.transpiler import PassManager\n"
    "from qiskit.transpiler.passes import UnrollCustomDefinitions, BasisTranslator\n"
    "from qiskit.circuit.equivalence_library import SessionEquivalenceLibrary as sel\n"
    "pm = PassManager([UnrollCustomDefinitions(sel, basis_gates=basis_gates), BasisTranslator(sel, target_basis=basis_gates)])`",
    ["releasenotes/notes/0.45/deprecate-unroller-2081d35d6d83e7e9.yaml",
     "source: 1.1.0 qiskit/transpiler/passes/__init__.py exports UnrollCustomDefinitions and BasisTranslator (signatures checked); Unroller absent"]))

# 9 CXDirection / CheckCXDirection
ALL.append(bc(
    "reference", "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.CXDirection"), tgt("qiskit.transpiler.passes.CheckCXDirection"),
     tgt("qiskit.transpiler.passes.utils.CXDirection"), tgt("qiskit.transpiler.passes.utils.CheckCXDirection")],
    f"CXDirection and CheckCXDirection transpiler passes were removed (deprecated in 0.37). Present at {OLD}, absent at {NEW}.",
    "Before: `CXDirection(coupling_map)` / `CheckCXDirection(coupling_map)`\n"
    "After: `GateDirection(coupling_map)` / `CheckGateDirection(coupling_map)` (same first argument; both accept `target=None` at 1.1.0).",
    ["releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",
     "source: 0.23.1 qiskit/transpiler/passes/utils/cx_direction.py; 1.1.0 gate_direction.py and check_gate_direction.py __init__(coupling_map, target=None)"]))

# 10 BIPMapping
ALL.append(bc(
    "reference", "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.BIPMapping"), tgt("qiskit.transpiler.passes.routing.BIPMapping")],
    f"The BIPMapping routing pass was removed (deprecated in 0.43/0.24). Present at {OLD}, absent at {NEW}. It moved to the external plugin package qiskit-bip-mapper.",
    "Before: `BIPMapping(coupling_map)` in a pass manager.\nAfter: install `qiskit-bip-mapper`; the note does not give the plugin selection call.",
    ["releasenotes/notes/0.24/deprecate-bip-mapping-f0025c4c724e1ec8.yaml",
     "releasenotes/notes/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml",
     "source: 0.23.1 qiskit/transpiler/passes/routing/bip_mapping.py; 1.1.0 absent"],
    require="The plugin selection mechanism and the plugin API are not in this clone; the replacement call is unconfirmed.",
    flag=True))

# 11 Pauli constructor
ALL.append(bc(
    "call", "optional_param_removal", "call",
    [tgt(e, "__init__") for e in PAULI_ENTRY],
    f"Pauli.__init__ lost the parameters x, z and label (removed as deprecated in 0.17). At {OLD} the signature is "
    "`(data=None, x=None, *, z=None, label=None)`; at {NEW} it is `(data=None)`. Calls passing x or z, or label=, fail.",
    "Before: `Pauli(label='XYZ')` / `Pauli(z=z, x=x)`\nAfter: `Pauli('XYZ')` / `Pauli((z, x[, phase]))`",
    ["releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml",
     "source: 0.23.1 qiskit/quantum_info/operators/symplectic/pauli.py:153; 1.1.0 pauli.py:162"]))

# 12 quantum_info.operators.pauli module
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.quantum_info.operators.pauli")],
    f"The import path qiskit.quantum_info.operators.pauli was removed (deprecated in 0.21). Present at {OLD} (operators/pauli.py), absent at {NEW}.",
    "Before: `from qiskit.quantum_info.operators.pauli import Pauli`\nAfter: `from qiskit.quantum_info import Pauli`",
    ["releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml",
     "source: 0.23.1 qiskit/quantum_info/operators/pauli.py; 1.1.0 absent"]))

# 13 PauliTable / StabilizerTable
ALL.append(bc(
    "reference", "class_removal", "reference",
    [tgt(f"{e}.{c}") for e in PT_ENTRY for c in ("PauliTable", "StabilizerTable")],
    f"PauliTable and StabilizerTable were removed (deprecated in 0.43/0.24). Exported from qiskit.quantum_info and its operators "
    f"sub-packages at {OLD}; absent at {NEW}.",
    "Before: `PauliTable.from_labels(...)` / `StabilizerTable`\nAfter: `PauliList.from_labels(...)` (per the notes, PauliList replaces both).",
    ["releasenotes/notes/0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml",
     "releasenotes/notes/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",
     "source: 0.23.1 qiskit/quantum_info/__init__.py:126; 1.1.0 qiskit/quantum_info/__init__.py exports PauliList only"],
    require="The notes name PauliList for both classes, but StabilizerTable is a boolean table without a 1:1 PauliList equivalent; check each use.",
    flag=True))

# 14 Clifford.table
ALL.append(bc(
    "reference", "field_removal", "reference",
    [tgt(f"{e}.Clifford", "table") for e in ["qiskit.quantum_info", "qiskit.quantum_info.operators", "qiskit.quantum_info.operators.symplectic"]],
    f"Clifford.table (property and setter) was removed (deprecated in 0.24). Present at {OLD} "
    f"(clifford.py:222); absent at {NEW}, where the boolean tableau is exposed as the `tableau` attribute. "
    "The old property returned a StabilizerTable object; `tableau` is the raw array.",
    "Before: `cliff.table.array` / `cliff.table.X`\nAfter: `cliff.tableau` (operate on the array directly)",
    ["releasenotes/notes/0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml",
     "source: 0.23.1 qiskit/quantum_info/operators/symplectic/clifford.py:222; 1.1.0 clifford.py:67 documents `tableau`"]))

# 15 random tables
ALL.append(bc(
    "reference", "method_removal", "reference",
    [tgt("qiskit.quantum_info.random_pauli_table"), tgt("qiskit.quantum_info.random_stabilizer_table"),
     tgt("qiskit.quantum_info.operators.symplectic.random.random_pauli_table"),
     tgt("qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table")],
    f"random_pauli_table and random_stabilizer_table were removed. Present at {OLD} (operators/symplectic/random.py), absent at {NEW}. "
    "random_pauli_list is still present.",
    "Before: `random_stabilizer_table(n, size)` / `random_pauli_table(n, size)`\n"
    "After: `random_pauli_list(n, size)`; the result is a PauliList, not a table, so downstream code must change too.",
    ["releasenotes/notes/0.22/deprecate-stabilizer-table-9efd08c7de1a5b4d.yaml",
     "releasenotes/notes/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",
     "releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml",
     "source: 0.23.1 operators/symplectic/random.py:83,111; 1.1.0 operators/symplectic/random.py:56 random_pauli_list"],
    require="Replacement return type differs (PauliList vs table); the downstream code must be checked per call site.",
    flag=True))

# 16 pauli_basis pauli_list
ALL.append(bc(
    "call", "optional_param_removal", "call",
    [tgt("qiskit.quantum_info.pauli_basis"), tgt("qiskit.quantum_info.operators.pauli_basis")],
    f"pauli_basis lost its `pauli_list` argument (removed; deprecated in 0.23). At {OLD} the signature is "
    "`pauli_basis(num_qubits, weight=False, pauli_list=None)`; at {NEW} it is `pauli_basis(num_qubits, weight=False)` and returns a PauliList.",
    "Before: `pauli_basis(n, pauli_list=True)`\nAfter: `pauli_basis(n)` (already a PauliList).",
    ["releasenotes/notes/0.23/fix-pauli-basis-dep-27c0a4506ad38d2c.yaml",
     "releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml",
     "source: 0.23.1 operators/symplectic/pauli_utils.py:20; 1.1.0 pauli_utils.py:21"]))

# 17 Qobj
ALL.append(bc(
    "reference", "class_removal", "reference",
    [tgt("qiskit.qobj.Qobj")],
    f"qiskit.qobj.Qobj was removed (deprecated in 0.19/0.33). Present at {OLD} (qiskit/qobj/__init__.py:81), absent at {NEW}.",
    "Before: `Qobj(...)`\nAfter: `QasmQobj(...)` or `PulseQobj(...)` depending on the payload.",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml",
     "source: 0.23.1 qiskit/qobj/__init__.py:81; 1.1.0 qiskit/qobj/__init__.py has no Qobj"]))

# 18 pulse.builder functions and settings
BUILDER = ["cx", "u1", "u2", "u3", "x", "call_gate", "active_transpiler_settings", "active_circuit_scheduler_settings",
           "transpiler_settings", "circuit_scheduler_settings"]
ALL.append(bc(
    "reference", "method_removal", "reference",
    [tgt(f"qiskit.pulse.builder.{n}") for n in BUILDER],
    f"Gate-level and settings helpers were removed from qiskit.pulse.builder (legacy circuit/gate injection, deprecated in 0.46). "
    f"Present at {OLD} (builder.py), absent at {NEW}: cx, u1, u2, u3, x, call_gate, active_transpiler_settings, "
    "active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings. Also removed: the "
    "`default_transpiler_settings` and `default_circuit_scheduler_settings` arguments of pulse.builder.build.",
    "Before: `with pulse.build(backend): pulse.x(0); pulse.cx(0,1)`\n"
    "After: build the circuit, transpile and schedule it, then insert the schedule:\n"
    "`qc = transpile(qc, backend); sched = schedule(qc, backend)`\n"
    "`with pulse.build(backend) as s: pulse.call(sched)`\n"
    "Schedules for single gates: `backend.defaults().instruction_schedule_map.get('x', (0,))`.",
    ["releasenotes/notes/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml",
     "source: 0.23.1 qiskit/pulse/builder.py:1189,1215,1500,1532,2531,2584,2609,2636,2663,2690; 1.1.0 builder.py has build and call only"],
    require="No per-gate 1:1 replacement in the notes beyond the call-a-schedule pattern; gate-by-gate mapping must be reviewed.",
    flag=True))

# 19 pulse.Call
ALL.append(bc(
    "reference", "class_removal", "reference",
    [tgt("qiskit.pulse.Call"), tgt("qiskit.pulse.instructions.Call"), tgt("qiskit.pulse.instructions.call")],
    f"The pulse Call instruction was removed (deprecated in 0.25). Exported from qiskit.pulse at {OLD} (qiskit/pulse/__init__.py:129); "
    f"qiskit/pulse/instructions/call.py absent at {NEW}.",
    "Before: `pulse.instructions.Call(schedule)` inside a builder\nAfter: `pulse.builder.call(schedule)` inside a pulse build context.",
    ["releasenotes/notes/0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml",
     "source: 0.23.1 qiskit/pulse/instructions/call.py; 1.1.0 absent, qiskit/pulse/__init__.py has no Call"]))

# 20 ScheduleBlock.scoped/search parameters
ALL.append(bc(
    "reference", "method_removal", "reference",
    [tgt(f"{e}.ScheduleBlock", m, uncertain=True) for e in ["qiskit.pulse", "qiskit.pulse.schedule"]
     for m in ("scoped_parameters", "search_parameters")],
    f"ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed. Present at {OLD} (pulse/schedule.py), absent at {NEW}.",
    "Before: `sb.scoped_parameters()` / `sb.search_parameters(regex)`\n"
    "After: `sb.parameters`; to tell subroutines apart, iterate `sb.references` and compare with each `Schedule.parameters`.",
    ["releasenotes/notes/1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml",
     "source: 0.23.1 qiskit/pulse/schedule.py:1228,1636 (class ScheduleBlock); 1.1.0 no definitions"]))

# 21 DAGDepNode.condition
ALL.append(bc(
    "reference", "field_removal", "reference",
    [tgt("qiskit.dagcircuit.DAGDepNode", "condition"), tgt("qiskit.dagcircuit.dagdepnode.DAGDepNode", "condition")],
    f"DAGDepNode.condition was removed (deprecated since 0.18). Defined at {OLD} (dagdepnode.py:103/117); no `condition` property at {NEW}.",
    "Before: `node.condition` on a DAGDepNode\nAfter: `node.op.condition` when the node is an operation node.",
    ["releasenotes/notes/0.24/6110-709f6fa891bdb26b.yaml",
     "source: 0.23.1 qiskit/dagcircuit/dagdepnode.py:103; 1.1.0 dagdepnode.py has no condition"]))

# 22 Target.aquire_alignment
ALL.append(bc(
    "reference", "field_removal", "reference",
    [tgt("qiskit.transpiler.Target", "aquire_alignment", uncertain=True),
     tgt("qiskit.transpiler.target.Target", "aquire_alignment", uncertain=True)],
    f"Target.aquire_alignment (misspelling) was removed; the correct attribute acquire_alignment is the only one at {NEW} "
    f"(target.py:236,252). Present at {OLD} (target.py, 4 occurrences). The constructor keyword `aquire_alignment` was removed too.",
    "Before: `Target(aquire_alignment=1)` / `target.aquire_alignment`\nAfter: `Target(acquire_alignment=1)` / `target.acquire_alignment`",
    ["releasenotes/notes/0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml",
     "source: 0.23.1 qiskit/transpiler/target.py; 1.1.0 qiskit/transpiler/target.py:236,252"]))

# 23 CouplingMap.subgraph
ALL.append(bc(
    "reference", "method_removal", "reference",
    [tgt("qiskit.transpiler.CouplingMap", "subgraph", uncertain=True),
     tgt("qiskit.transpiler.coupling.CouplingMap", "subgraph", uncertain=True)],
    f"CouplingMap.subgraph was removed (deprecated in 0.20). Present at {OLD} (coupling.py:119), absent at {NEW}.",
    "Before: `cmap.subgraph(nodelist)`\nAfter: `cmap.reduce(mapping)`. The argument is a mapping of reduced to device qubits, "
    "not a node list, so the call site must be rewritten.",
    ["releasenotes/notes/0.45/removed_deprecated_0.20-17b0ea6a3980eb4f.yaml",
     "source: 0.23.1 qiskit/transpiler/coupling.py:119; 1.1.0 coupling.py:254 reduce(mapping, check_if_connected=True)"],
    require="The argument semantics differ (node list vs mapping); the return value of reduce must be checked at each call site.",
    flag=True))

# 24 scheduler.utils
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.scheduler.utils")],
    f"qiskit.scheduler.utils was removed; format_meas_map, measure and measure_all moved earlier to qiskit.pulse. Present at {OLD}, absent at {NEW} "
    "(qiskit.scheduler itself remains).",
    "Before: `from qiskit.scheduler.utils import format_meas_map, measure, measure_all`\n"
    "After: `from qiskit.pulse.utils import format_meas_map` and `from qiskit.pulse.macros import measure, measure_all`",
    ["releasenotes/notes/0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml",
     "releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",
     "source: 0.23.1 qiskit/scheduler/utils.py; 1.1.0 qiskit/pulse/utils.py:24, qiskit/pulse/macros.py:29,209"]))

# 25 algorithm_globals / validation
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.utils.algorithm_globals"), tgt("qiskit.utils.validation")],
    f"qiskit.utils.algorithm_globals and qiskit.utils.validation were removed (algorithm utilities, deprecated in 0.45). "
    f"Exported from qiskit.utils at {OLD}; absent at {NEW}.",
    "Before: `from qiskit.utils import algorithm_globals`\nAfter: `from qiskit_algorithms.utils import algorithm_globals` (the note says the utilities moved to qiskit_algorithms.utils).",
    ["releasenotes/notes/0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml",
     "source: 0.23.1 qiskit/utils/__init__.py exports algorithm_globals; 1.1.0 qiskit/utils/algorithm_globals.py and validation.py absent"]))

# 26 qiskit.test
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.test")],
    f"The qiskit.test package was removed from the public package (it existed at {OLD}; absent at {NEW}). "
    "Mock backends were previously importable from qiskit.test.mock; that path was removed in 1.0.",
    "Before: `from qiskit.test.mock import FakeManila`\nAfter: `from qiskit.providers.fake_provider import FakeManila`. "
    "Other qiskit.test helpers have no replacement; the note says to keep your own test utilities.",
    ["releasenotes/notes/1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml",
     "releasenotes/notes/1.0/remove-ibmq-4bb57a04991da9af.yaml",
     "source: 0.23.1 qiskit/test/ present; 1.1.0 absent"],
    require="Non-mock helpers have no replacement per the note; which ones a client uses must be checked by hand.",
    flag=True))

# 27 __qiskit_version__
ALL.append(bc(
    "reference", "alias_removal", "reference",
    [tgt("qiskit.__qiskit_version__")],
    f"qiskit.__qiskit_version__ (deprecated in 0.25) was removed. Present at {OLD}; at {NEW} qiskit/__init__.py imports only `__version__`.",
    "Before: `qiskit.__qiskit_version__['qiskit-terra']`\nAfter: `qiskit.__version__`",
    ["releasenotes/notes/0.25/qiskit_version-956916f7b8d7bbb9.yaml",
     "source: 1.1.0 qiskit/__init__.py:104 `from .version import __version__`"]))

# 28 QuantumCircuit duplicate gate methods
DUP = ["cnot", "toffoli", "fredkin", "mct", "i"]
ALL.append(bc(
    "reference", "method_removal", "reference",
    [tgt(e, m, uncertain=(m not in ("i",))) for e in QC_ENTRY for m in DUP],
    f"QuantumCircuit duplicate gate methods were removed (deprecated in 0.45): cnot, toffoli, fredkin, mct, i. Defined at {OLD} "
    f"(quantumcircuit.py); absent at {NEW}.",
    "Before: `qc.cnot(0,1)`, `qc.toffoli(0,1,2)`, `qc.fredkin(0,1,2)`, `qc.mct([0,1],2)`, `qc.i(0)`\n"
    "After: `qc.cx(0,1)`, `qc.ccx(0,1,2)`, `qc.cswap(0,1,2)`, `qc.mcx([0,1],2)`, `qc.id(0)`",
    ["releasenotes/notes/0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml",
     "source: 0.23.1 quantumcircuit.py cnot/toffoli/fredkin/mct/i defs; 1.1.0 cx/ccx/cswap/mcx/id defs present, old names absent"]))

# 29 QuantumCircuit.bind_parameters
ALL.append(bc(
    "reference", "method_removal", "reference",
    [tgt(e, "bind_parameters", uncertain=True) for e in QC_ENTRY],
    f"QuantumCircuit.bind_parameters was removed (deprecated in 0.45). Defined at {OLD} (quantumcircuit.py); absent at {NEW}.",
    "Before: `qc.bind_parameters({theta: 0.5})`\nAfter: `qc.assign_parameters({theta: 0.5})` (the note says it can be replaced totally).",
    ["releasenotes/notes/0.45/deprecate-bind-parameters-283c94069e8a9142.yaml",
     "source: 0.23.1 quantumcircuit.py def bind_parameters; 1.1.0 quantumcircuit.py assign_parameters present, bind_parameters absent"]))

# 30 RunningPassManager
ALL.append(bc(
    "reference", "class_removal", "reference",
    [tgt("qiskit.transpiler.runningpassmanager.RunningPassManager")],
    f"RunningPassManager (transpiler/runningpassmanager.py) was removed. Defined at {OLD}; absent at {NEW}, where flow controllers live in "
    "qiskit.passmanager (FlowControllerLinear, ConditionalController, DoWhileController). The classmethods add_flow_controller, "
    "remove_flow_controller and controller_factory are absent at 1.1.0.",
    "No direct replacement class. The 0.45 note says controllers must be instantiated and passed to the pass manager, e.g. "
    "`pm.append(ConditionalController([task1, task2], condition=...))`.",
    ["releasenotes/notes/0.45/add-passmanager-module-3ae30cff52cb83f1.yaml",
     "source: 0.23.1 qiskit/transpiler/runningpassmanager.py:32,288,298,311; 1.1.0 class absent, qiskit/passmanager/flow_controllers.py"],
    require="Subclasses of RunningPassManager have no 1:1 replacement; per-client subclassing needs manual rework.",
    flag=True))

# 31 primitives constructor args
ALL.append(bc(
    "call", "optional_param_removal", "call",
    [tgt(e, "__init__") for e in PRIM_EST + PRIM_SAMP],
    f"Estimator and Sampler lost their constructor arguments circuits, observables and parameters (deprecated in 0.22, removed in 0.24). "
    f"At {OLD} the constructors accept them; at {NEW} they take only `*, options`.",
    "Before: `Estimator(circuits, observables, parameters)`\n"
    "After: `Estimator().run(circuits, observables, parameter_values).result()`. "
    "For Sampler: `Sampler().run(circuits, parameter_values).result()`. `run` does not take parameters; pass resolved values in parameter_values.",
    ["releasenotes/notes/0.24/delete-args-and-methods-in-primitives-d89d444ec0217ae6.yaml",
     "releasenotes/notes/0.22/primitive-run-5d1afab3655330a6.yaml",
     "source: 0.23.1 qiskit/primitives/estimator.py:56, sampler.py:55; 1.1.0 estimator.py:54, sampler.py:55 `__init__(self, *, options)`; 1.1.0 base_estimator.py:120 run(circuits, observables, parameter_values)"]))

# 32 primitives __call__
ALL.append(bc(
    "reference", "method_removal", "reference",
    [tgt(e, "__call__", uncertain=False) for e in ["qiskit.primitives.BaseEstimator", "qiskit.primitives.BaseSampler",
                                                   "qiskit.primitives.Estimator", "qiskit.primitives.Sampler"]],
    f"BaseEstimator.__call__ and BaseSampler.__call__ (primitive instances invoked directly, e.g. `estimator(circuits, observables)`) "
    f"were removed. Present at {OLD} (base_estimator.py:368, base_sampler.py:285); no __call__ in qiskit/primitives at {NEW}.",
    "Before: `estimator(circuits, observables, parameters)` / `sampler(circuits, parameters)`\n"
    "After: `estimator.run(circuits, observables, parameter_values).result()` / `sampler.run(circuits, parameter_values).result()`",
    ["releasenotes/notes/0.22/primitive-run-5d1afab3655330a6.yaml",
     "source: 0.23.1 qiskit/primitives/base/base_estimator.py:368, base_sampler.py:285; 1.1.0 no def __call__ in qiskit/primitives"],
    require="The pattern matches only explicit `.__call__` attributes. Implicit calls on a primitive instance (`est(...)`) are not attribute accesses and must be found by reading each primitive object's use.",
    flag=True))

# 33 assemble max_credits
ALL.append(bc(
    "call", "optional_param_removal", "call",
    [tgt("qiskit.assemble"), tgt("qiskit.compiler.assemble"), tgt("qiskit.compiler.assembler.assemble")],
    f"assemble lost the `max_credits` argument (deprecated; no effect for IBM backends). Present at {OLD} "
    f"(compiler/assembler.py:56); absent at {NEW}. assemble itself remains.",
    "Before: `assemble(exp, max_credits=10)`\nAfter: `assemble(exp)` (the note says no alternative is necessary).",
    ["releasenotes/notes/0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml",
     "source: 0.23.1 qiskit/compiler/assembler.py:56; 1.1.0 qiskit/compiler/assembler.py has no max_credits"]))

# 34 plot rho
ALL.append(bc(
    "call", "optional_param_removal", "call",
    [tgt(f"qiskit.visualization.{f}") for f in PLOT_FNS] +
    [tgt(f"qiskit.visualization.state_visualization.{f}") for f in PLOT_FNS],
    f"The `rho` keyword-only argument was removed from plot_state_hinton, plot_state_city, plot_state_paulivec, plot_state_qsphere and "
    f"plot_bloch_multivector (replaced by the `state` argument). At {OLD} each takes `*, rho=None`; at {NEW} none does.",
    "Before: `plot_state_hinton(rho=dm)`\nAfter: `plot_state_hinton(dm)` (or `state=dm`). Same for the other four functions.",
    ["releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",
     "source: 0.23.1 qiskit/visualization/state_visualization.py (rho keyword-only in all five); 1.1.0 signatures have no rho"],
    arg_filters={"keywords": ["rho"]}))

# 35 RZX builder qubit_channel_mapping
ALL.append(bc(
    "call", "optional_param_removal", "call",
    [tgt(e, "__init__") for e in RZX + RZX_NE],
    f"RZXCalibrationBuilder and RZXCalibrationBuilderNoEcho lost the `qubit_channel_mapping` argument (deprecated as unused in 0.22). "
    f"Present at {OLD} (rzx_builder.py:64); absent at {NEW}.",
    "Before: `RZXCalibrationBuilder(backend, qubit_channel_mapping=m)`\nAfter: `RZXCalibrationBuilder(backend)` (the argument had no effect).",
    ["releasenotes/notes/0.22/upgrade_rzx_builder_skip_direct_cx-d0beff9b2b86ab8d.yaml",
     "releasenotes/notes/0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml",
     "source: 0.23.1 qiskit/transpiler/passes/calibration/rzx_builder.py:64; 1.1.0 no qubit_channel_mapping"]))

# 36-39 environment
ALL.append(bc(
    "environment", None, "environment", None,
    f"Python 3.7 is no longer supported. {OLD} declares python_requires >=3.7 (setup.py); {NEW} declares requires-python >=3.8 (pyproject.toml). "
    "Clients on Python 3.7 cannot install 1.1.0. Python 3.8 support is deprecated in 1.1.0 and scheduled for removal in 1.3.0 (outside this range).",
    "Run the client on Python >= 3.8 (3.9+ recommended for the 1.3.0 removal).",
    ["releasenotes/notes/0.25/drop-python3.7-8689e1fa349a49df.yaml",
     "releasenotes/notes/1.1/deprecate-3.8-a9db071fa3c85b1a.yaml",
     "source: 0.23.1 setup.py python_requires; 1.1.0 pyproject.toml requires-python"]))

ALL.append(bc(
    "environment", None, "environment", None,
    f"Compiled-dependency floors changed. {NEW} requires symengine >= 0.11 as a hard requirement on every platform "
    f"(it was optional at {OLD} with sympy fallback) and rustworkx >= 0.14 (was >= 0.12.0). On i686, 32-bit Windows and s390x, symengine must be built from source.",
    "Install symengine>=0.11 and rustworkx>=0.14 in the client environment (or let pip resolve them through qiskit==1.1.0).",
    ["releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml",
     "releasenotes/notes/1.0/symengine_1-c907ed541eeb9a02.yaml",
     "releasenotes/notes/1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml",
     "source: 1.1.0 requirements.txt (rustworkx>=0.14.0, symengine>=0.11); 0.23.1 requirements.txt (rustworkx>=0.12.0, symengine>=0.9 conditional)"]))

ALL.append(bc(
    "environment", None, "environment", None,
    f"Visualization functions that draw DAG/gate-map graphs need Graphviz installed as a system binary: plot_gate_map, plot_coupling_map, "
    f"plot_error_map, plot_circuit_layout now depend on graphviz. At {NEW} gate_map.py and dag_visualization.py call rustworkx's graphviz_draw.",
    "Install the Graphviz system package (https://graphviz.org/download/) or avoid these plotting calls in the client environment.",
    ["releasenotes/notes/0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml",
     "source: 1.1.0 qiskit/visualization/gate_map.py and dag_visualization.py import graphviz_draw from rustworkx"]))

ALL.append(bc(
    "environment", None, "environment", None,
    f"Optional install extras were removed: the `toqm` extra and the `bip-mapper` extra (both present in {OLD} setup.py). "
    f"At {NEW} there is no such extra in pyproject.toml. Install qiskit-toqm or qiskit-bip-mapper directly if needed.",
    "Install the plugin package directly instead of `pip install qiskit[toqm]` or `qiskit[bip-mapper]`.",
    ["releasenotes/notes/0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml",
     "releasenotes/notes/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml",
     "source: 0.23.1 setup.py extras (toqm_requirements, bip-mapper); 1.1.0 pyproject.toml has no toqm/bip extras"]))

for i, b in enumerate(ALL):
    b["Id"] = i

out = {"breaking_changes": ALL}
json.dump(out, open(f"{WORK}/bc_candidate_list.json", "w"), indent=2)
print(len(ALL), "BCs written")
