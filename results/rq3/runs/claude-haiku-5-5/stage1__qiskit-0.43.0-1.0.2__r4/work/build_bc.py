"""Build bc_candidate_list.json (all candidates) and bc_final_list.json (verified only).

Every entry was checked against the library clone at 0.24.0 (old tag) and 1.0.2 (new tag);
entries marked keep=False failed verification and are left out of the final list.
"""
import json
import sys
from pathlib import Path

WORK = Path(sys.argv[1])
REL = "https://quantum.cloud.ibm.com/docs/en/api/qiskit/release-notes/1.0 (1.0.0 upgrade notes; read via summarising fetch)"
N = "releasenotes/notes/"

def T(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if uncertain is not None:
        t["uncertain"] = uncertain
    return t

def CO(type_, targets=None, arg=None, module=None):
    co = {"type": type_}
    if targets is not None:
        co["targets"] = targets
    if arg is not None:
        co["argFilters"] = arg
    if module is not None:
        co["moduleName"] = module
    return co

E = []  # (keep, dict)

def add(keep, desc, refs, bc_type, co, adapt, req, req_info=""):
    E.append((keep, {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": req,
        "RequireInfo": req_info,
    }))

# 0 execute ------------------------------------------------------------------
add(True,
    "qiskit.execute (defined in qiskit/execute_function.py, re-exported from qiskit/__init__) is removed in 1.0.0. "
    "Confirmed: present at 0.24.0; at 1.0.2 qiskit/execute_function.py is absent and qiskit/__init__.py no longer exports execute.",
    ["qiskit/execute_function.py@0.24.0:41", "qiskit/__init__.py@0.24.0:96", REL],
    "method_removal",
    CO("reference", [T("qiskit.execute"), T("qiskit.execute_function.execute")]),
    "Before: job = execute(qc, backend, shots=1024)\nAfter: qc_t = transpile(qc, backend); job = backend.run(qc_t, shots=1024)\n"
    "(the 1.0 guide also names qiskit.primitives.BackendSampler as an alternative).",
    False)

# 1 BasicAer -----------------------------------------------------------------
add(True,
    "qiskit.BasicAer and the qiskit.providers.basicaer package are removed in 1.0.0. Confirmed: qiskit/providers/basicaer/ exists at 0.24.0 "
    "and is absent at 1.0.2; qiskit/__init__.py at 0.24.0 exports BasicAer (line 90), and at 1.0.2 it does not.",
    ["qiskit/__init__.py@0.24.0:90", "qiskit/providers/basicaer/__init__.py@0.24.0", "qiskit/providers/basic_provider/basic_provider.py@1.0.2", REL],
    "alias_removal",
    CO("reference", [T("qiskit.BasicAer"), T("qiskit.providers.basicaer")]),
    "Before: from qiskit import BasicAer\nAfter: from qiskit.providers.basic_provider import BasicSimulator (BasicProvider also exported there at 1.0.2). "
    "Statevector/unitary runs: use qiskit.quantum_info.Statevector / Operator (1.0 guide).",
    True,
    "The guide names basic_provider as the replacement; BasicSimulator's run interface vs. the old QasmSimulator backend was not compared, so the call-site change is not verified.")

# 2 Aer / IBMQ ----------------------------------------------------------------
add(True,
    "qiskit.Aer and qiskit.IBMQ lazy entry points (AerWrapper/IBMQWrapper in qiskit/__init__.py at 0.24.0) are removed in 1.0.0. "
    "Confirmed absent from qiskit/__init__.py at 1.0.2.",
    ["qiskit/__init__.py@0.24.0:75-212", REL],
    "alias_removal",
    CO("reference", [T("qiskit.Aer"), T("qiskit.IBMQ")]),
    "Aer -> the qiskit-aer package (import from qiskit_aer). IBMQ -> the qiskit-ibm-provider package (1.0 guide).",
    True,
    "The replacement packages are outside this library clone; their import names and API were not verified here.")

# 3 algorithms -----------------------------------------------------------------
add(True,
    "The qiskit.algorithms package is removed in 1.0.0 (deprecated in 0.25/0.44). Confirmed: qiskit/algorithms/ exists at 0.24.0 and is absent at 1.0.2.",
    ["qiskit/algorithms@0.24.0", N + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", N + "0.25/deprecate-algorithms-7149dee2da586549.yaml", REL],
    "alias_removal",
    CO("reference", [T("qiskit.algorithms")]),
    "Install qiskit-algorithms and import the primitive-based algorithms from qiskit_algorithms (release note). Legacy QuantumInstance/opflow-based algorithms were not migrated.",
    True,
    "Per-class mapping from qiskit.algorithms to qiskit_algorithms names was not checked; the package is outside the clone.")

# 4 opflow ---------------------------------------------------------------------
add(True,
    "The qiskit.opflow package is removed by 1.0.2. Confirmed: qiskit/opflow/ exists at 0.24.0 and is absent at 1.0.2. "
    "The 0.25 deprecation note says opflow was not moved to qiskit-algorithms.",
    ["qiskit/opflow@0.24.0", N + "0.25/deprecate-algorithms-7149dee2da586549.yaml"],
    "alias_removal",
    CO("reference", [T("qiskit.opflow")]),
    "No migration path found in the sources (the 0.25 note says opflow is not in qiskit-algorithms).",
    True,
    "No removal note for opflow was found in releasenotes/ at 1.0.2; the removal is evidenced by the source tree only. Fix depends on how the client uses opflow.")

# 5 extensions -----------------------------------------------------------------
add(True,
    "The qiskit.extensions package is removed in 1.0.0 (pending deprecation in 0.45). Its gates moved to qiskit.circuit.library "
    "(UnitaryGate, UCGate, Isometry, ...). Confirmed: qiskit/extensions/ exists at 0.24.0 and is absent at 1.0.2; UnitaryGate is exported from qiskit.circuit.library at 1.0.2.",
    ["qiskit/extensions@0.24.0", "qiskit/circuit/library/__init__.py@1.0.2:521", N + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml", REL],
    "alias_removal",
    CO("reference", [T("qiskit.extensions")]),
    "Before: from qiskit.extensions import UnitaryGate\nAfter: from qiskit.circuit.library import UnitaryGate\n"
    "SingleQubitUnitary -> UnitaryGate (0.45 note).",
    True,
    "Snapshot and ExtensionError (qiskit.extensions) have no in-library replacement: Snapshot is superseded by Aer save instructions; ExtensionError has no replacement.")

# 6 util -----------------------------------------------------------------------
add(True,
    "The qiskit.util module is removed in 0.25 (so it is also absent in 1.0.2). Confirmed: qiskit/util.py exists at 0.24.0 and is absent at 1.0.2; qiskit/utils/ remains.",
    ["qiskit/util.py@0.24.0", N + "0.25/remove-util-3cd9eae2efc95176.yaml"],
    "alias_removal",
    CO("reference", [T("qiskit.util")]),
    "Before: from qiskit.util import ...\nAfter: from qiskit.utils import ... (same names, new location, per the 0.25 note).",
    False)

# 7 tools / test -----------------------------------------------------------------
add(True,
    "The qiskit.tools and qiskit.test packages are removed in 1.0.0. Confirmed: both directories exist at 0.24.0 and are absent at 1.0.2. "
    "qiskit.tools.parallel_map moved to qiskit.utils (parallel_map exported there at 1.0.2).",
    ["qiskit/tools/__init__.py@0.24.0:48", "qiskit/utils/__init__.py@1.0.2:73", REL],
    "alias_removal",
    CO("reference", [T("qiskit.tools"), T("qiskit.test")]),
    "parallel_map: Before: from qiskit.tools import parallel_map\nAfter: from qiskit.utils import parallel_map. "
    "Other qiskit.tools items (events, progressbar, monitor, jupyter) have no replacement in the guide; qiskit.test.mock -> qiskit.providers.fake_provider.",
    True,
    "Only parallel_map has a verified replacement. The remaining qiskit.tools/qiskit.test uses need the client's own review; the 1.0 guide suggests tqdm for progressbar.")

# 8 quantum_info.operators.pauli ---------------------------------------------------
add(True,
    "The module qiskit.quantum_info.operators.pauli is removed (imports must use qiskit.quantum_info). Confirmed: qiskit/quantum_info/operators/pauli.py exists at 0.24.0 and is absent at 1.0.2 (only symplectic/pauli.py remains).",
    ["qiskit/quantum_info/operators/pauli.py@0.24.0", N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml"],
    "alias_removal",
    CO("reference", [T("qiskit.quantum_info.operators.pauli")]),
    "Before: from qiskit.quantum_info.operators.pauli import Pauli\nAfter: from qiskit.quantum_info import Pauli",
    False)

# 9 synthesis modules -----------------------------------------------------------------
add(True,
    "qiskit.quantum_info.synthesis and qiskit.transpiler.synthesis are removed; the synthesis routines live in qiskit.synthesis. "
    "Confirmed: both packages exist at 0.24.0 (18 and 15 files) and are absent at 1.0.2. The replacement functions synth_clifford_full, "
    "synth_cnotdihedral_full, synth_cnot_count_full_pmh and synth_cnot_phase_aam exist at 1.0.2.",
    ["qiskit/quantum_info/synthesis@0.24.0", "qiskit/transpiler/synthesis@0.24.0",
     "qiskit/synthesis/clifford/clifford_decompose_full.py@1.0.2:24", "qiskit/synthesis/linear_phase/cnot_phase_synth.py@1.0.2:27", REL],
    "alias_removal",
    CO("reference", [T("qiskit.quantum_info.synthesis"), T("qiskit.transpiler.synthesis")]),
    "decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full; "
    "cnot_synth -> synth_cnot_count_full_pmh; graysynth -> synth_cnot_phase_aam (1.0 guide).",
    True,
    "The old function names and their signatures/return types at 0.24.0 were not compared with the new ones; the mapping is from the guide only.")

# 10 qpy_serialization -------------------------------------------------------------
add(True,
    "qiskit.circuit.qpy_serialization is removed; QPY lives in qiskit.qpy. Confirmed: qiskit/circuit/qpy_serialization.py exists at 0.24.0 and is absent at 1.0.2; qiskit/qpy/__init__.py exports dump and load at 1.0.2. "
    "The default QPY version is now 11 (1.0 guide).",
    ["qiskit/circuit/qpy_serialization.py@0.24.0", "qiskit/qpy/__init__.py@1.0.2", REL],
    "alias_removal",
    CO("reference", [T("qiskit.circuit.qpy_serialization")]),
    "Before: from qiskit.circuit.qpy_serialization import dump, load\nAfter: from qiskit.qpy import dump, load",
    False)

# 11 visualization.qcstyle ------------------------------------------------------------
add(True,
    "The module qiskit.visualization.qcstyle is moved to qiskit.visualization.circuit.qcstyle. Confirmed: qiskit/visualization/qcstyle.py exists at 0.24.0 and is absent at 1.0.2; DefaultStyle is defined at qiskit/visualization/circuit/qcstyle.py at 1.0.2.",
    ["qiskit/visualization/qcstyle.py@0.24.0", "qiskit/visualization/circuit/qcstyle.py@1.0.2", REL],
    "alias_removal",
    CO("reference", [T("qiskit.visualization.qcstyle")]),
    "Before: from qiskit.visualization.qcstyle import DefaultStyle\nAfter: from qiskit.visualization.circuit.qcstyle import DefaultStyle",
    False)

# 12 calibration_creators --------------------------------------------------------------
add(True,
    "The module qiskit.transpiler.passes.scheduling.calibration_creators is removed; its names are exported from qiskit.transpiler.passes (1.0 guide). "
    "Confirmed: the module exists at 0.24.0 and no calibration_creators module exists under transpiler/passes/scheduling at 1.0.2.",
    ["qiskit/transpiler/passes/scheduling/calibration_creators.py@0.24.0", REL],
    "alias_removal",
    CO("reference", [T("qiskit.transpiler.passes.scheduling.calibration_creators")]),
    "Before: from qiskit.transpiler.passes.scheduling.calibration_creators import <name>\nAfter: from qiskit.transpiler.passes import <name> (the guide's mapping).",
    True,
    "The individual names moved were not enumerated and their export at 1.0.2 was not checked.")

# 13 runningpassmanager ---------------------------------------------------------------
add(True,
    "The module qiskit.transpiler.runningpassmanager is removed; FlowControllerLinear, DoWhileController and ConditionalController moved to qiskit.passmanager.flow_controllers "
    "and are now BaseController subclasses. Confirmed: runningpassmanager.py exists at 0.24.0 (classes at lines 340-366) and is absent at 1.0.2; the classes at 1.0.2 are in qiskit/passmanager/flow_controllers.py.",
    ["qiskit/transpiler/runningpassmanager.py@0.24.0:340-366", "qiskit/passmanager/flow_controllers.py@1.0.2", N + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"],
    "alias_removal",
    CO("reference", [T("qiskit.transpiler.runningpassmanager")]),
    "Before: from qiskit.transpiler.runningpassmanager import ConditionalController\nAfter: from qiskit.passmanager.flow_controllers import ConditionalController",
    True,
    "Controllers are no longer iterable outside flow-controller execution (0.45 note); this changes client code that iterates them and is not checked here.")

# 14 PassManager.passes ----------------------------------------------------------------
add(True,
    "PassManager.passes is removed from qiskit.transpiler.PassManager. Confirmed: the passes property exists at 0.24.0 (qiskit/transpiler/passmanager.py:322) and no def passes exists under qiskit/transpiler at 1.0.2. "
    "The 1.0 guide says StagedPassManager.passes is removed too.",
    ["qiskit/transpiler/passmanager.py@0.24.0:322", "qiskit/transpiler/passmanager.py@1.0.2:399", REL],
    "field_removal",
    CO("read", [T("qiskit.transpiler.PassManager", "passes", True)]),
    "Before: pm.passes\nAfter: pm.to_flow_controller().tasks (1.0 guide; to_flow_controller exists at 1.0.2, tasks is the attribute on the flow controller).",
    False)

# 15 PassManager.append condition= -------------------------------------------------------
add(True,
    "PassManager.append no longer accepts flow-controller keyword arguments: the condition= keyword is removed (the **flow_controller_conditions catch-all at 0.24.0 is gone at 1.0.2). "
    "Confirmed: 0.24.0 signature append(passes, max_iteration, **flow_controller_conditions); 1.0.2 signature append(passes) only.",
    ["qiskit/transpiler/passmanager.py@0.24.0 (append)", "qiskit/transpiler/passmanager.py@1.0.2 (append)", N + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml", REL],
    "var_keyword_removal",
    CO("call", [T("qiskit.transpiler.PassManager", "append", False)], {"keywords": ["condition"]}),
    "Before: pm.append([t1, t2], condition=f)\nAfter: pm.append(ConditionalController([t1, t2], condition=f)) (0.45 note).",
    False)

# 16 PassManager.append do_while= ---------------------------------------------------------
add(True,
    "PassManager.append no longer accepts the do_while= keyword (removed with the **flow_controller_conditions catch-all). Confirmed by the same signatures as the previous entry.",
    ["qiskit/transpiler/passmanager.py@0.24.0 (append)", "qiskit/transpiler/passmanager.py@1.0.2 (append)", N + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml", REL],
    "var_keyword_removal",
    CO("call", [T("qiskit.transpiler.PassManager", "append", False)], {"keywords": ["do_while"]}),
    "Before: pm.append([t1, t2], do_while=f)\nAfter: pm.append(DoWhileController([t1, t2], do_while=f)) (0.45 note).",
    False)

# 17 PassManager.append max_iteration ---------------------------------------------------------
add(True,
    "The positional max_iteration parameter of PassManager.append is removed. Confirmed: present at 0.24.0 (second positional), absent at 1.0.2.",
    ["qiskit/transpiler/passmanager.py@0.24.0 (append)", "qiskit/transpiler/passmanager.py@1.0.2 (append)", REL],
    "optional_param_removal",
    CO("call", [T("qiskit.transpiler.PassManager", "append", False)]),
    "No replacement is stated in the sources; the guide lists max_iteration with no successor.",
    True,
    "No migration in the sources. Calls that pass max_iteration positionally or by keyword need the client's review; the locator matches all append calls because the position is not filtered.")

# 18 generate_preset_pass_manager approximation_degree default ------------------------
add(True,
    "The default of approximation_degree in generate_preset_pass_manager changes from None (0.24.0) to 1.0 (1.0.2). Confirmed from both signatures; the 1.0 guide says the preset pass manager no longer implicitly uses approximation_degree != 1.0. "
    "Only calls that do not pass approximation_degree are affected (position 14, after self-less signature).",
    ["qiskit/transpiler/preset_passmanagers/__init__.py@0.24.0:88", "qiskit/transpiler/preset_passmanagers/__init__.py@1.0.2:87", REL],
    "default_value_change",
    CO("call", [T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
       {"omits": [{"name": "approximation_degree", "position": 14}]}),
    "Before: generate_preset_pass_manager(optimization_level=2, backend=b)\nAfter: pass approximation_degree explicitly with the value the client needs (for example 1.0 for exact synthesis).",
    True,
    "The right approximation_degree value depends on the client's intent; the sources do not say which value the old implicit behaviour corresponds to.")

# 19 QuantumCircuit.draw default style -----------------------------------------------
add(True,
    "The default matplotlib style changes: with style unset, 0.24.0 used the 'default' style (qcstyle load_style) and 1.0.2 uses 'iqp' (docstring: \"iqp\" (default)). "
    "Signature unchanged (style=None); this is a behaviour change. Only output='mpl' is affected. The 0.45 note: default now warns and the old default is the 'clifford' style.",
    ["qiskit/visualization/circuit/qcstyle.py@0.24.0:268-280", "qiskit/visualization/circuit/qcstyle.py@1.0.2:164-230", N + "0.45/change-mpl-default-55c19d84713f276c.yaml", REL],
    None,
    CO("call", [T("qiskit.circuit.QuantumCircuit", "draw", False)], {"omits": [{"name": "style", "position": 3}]}),
    "Before: qc.draw('mpl')\nAfter: qc.draw('mpl', style=...) with the style the client needs; the 0.45 note names 'clifford' as the old default.",
    True,
    "The 0.24.0 default was 'default' in load_style, but the 0.45 note maps the old default to 'clifford'; that equivalence was not checked against the 0.24.0 rendering.")

# 20 bind_parameters ----------------------------------------------------------------
add(True,
    "QuantumCircuit.bind_parameters is removed. Confirmed: defined at 0.24.0 (positional values) and absent at 1.0.2. assign_parameters at 1.0.2 takes the same positional argument (parameters).",
    ["qiskit/circuit/quantumcircuit.py@0.24.0 (bind_parameters)", "qiskit/circuit/quantumcircuit.py@1.0.2 (assign_parameters)", N + "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml", REL],
    "method_removal",
    CO("reference", [T("qiskit.circuit.QuantumCircuit", "bind_parameters", True)]),
    "Before: qc.bind_parameters(values)\nAfter: qc.assign_parameters(values)",
    False)

# 21 gate-alias methods -----------------------------------------------------------------
add(True,
    "QuantumCircuit.cnot, toffoli, fredkin, mct and i are removed; the gate-name methods are cx, ccx, cswap, mcx and id. Confirmed: all five defined at 0.24.0 and absent at 1.0.2; cx, ccx, cswap, mcx and id are defined at 1.0.2.",
    ["qiskit/circuit/quantumcircuit.py@0.24.0", "qiskit/circuit/quantumcircuit.py@1.0.2:3668", N + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml", REL],
    "method_removal",
    CO("reference", [T("qiskit.circuit.QuantumCircuit", "cnot", True), T("qiskit.circuit.QuantumCircuit", "toffoli", True),
                     T("qiskit.circuit.QuantumCircuit", "fredkin", True), T("qiskit.circuit.QuantumCircuit", "mct", True),
                     T("qiskit.circuit.QuantumCircuit", "i", False)]),
    "Before: qc.cnot(0, 1); qc.toffoli(0, 1, 2); qc.fredkin(0, 1, 2); qc.mct([0, 1], 2); qc.i(0)\nAfter: qc.cx(0, 1); qc.ccx(0, 1, 2); qc.cswap(0, 1, 2); qc.mcx([0, 1], 2); qc.id(0)",
    False)

# 22 extension-attached QuantumCircuit methods -----------------------------------------
add(True,
    "The QuantumCircuit methods attached by qiskit.extensions are removed: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. "
    "Confirmed: each is defined in qiskit/extensions/ at 0.24.0 (for example squ.py:161, snapshot.py:67, ucrx.py:42, isometry.py:562) and no QuantumCircuit attachment exists at 1.0.2.",
    ["qiskit/extensions/quantum_initializer/squ.py@0.24.0:161", "qiskit/extensions/simulator/snapshot.py@0.24.0:67", "qiskit/extensions/quantum_initializer/ucrx.py@0.24.0:42",
     "qiskit/extensions/quantum_initializer/isometry.py@0.24.0:562", "qiskit/extensions/quantum_initializer/diagonal.py@0.24.0:115", "qiskit/extensions/hamiltonian_gate.py@0.24.0:133", REL],
    "method_removal",
    CO("reference", [T("qiskit.circuit.QuantumCircuit", m, False) for m in
                     ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]]),
    "The guide says to append the instruction directly (qc.append(...)); no per-method Before -> After is given. snapshot -> Aer save instructions (external).",
    True,
    "Per-method replacements were not found in the sources; each method needs the matching instruction class (for example UnitaryGate, Isometry) chosen by the client author.")

# 23 Instruction.qasm ---------------------------------------------------------------------
add(True,
    "Instruction.qasm (and the overriding qasm methods) is removed. Confirmed: defined at 0.24.0 (instruction.py:449) and absent at 1.0.2.",
    ["qiskit/circuit/instruction.py@0.24.0:449", N + "0.25/deprecate-instruction-qasm-9380f721e7bdaf6b.yaml", REL],
    "method_removal",
    CO("reference", [T("qiskit.circuit.Instruction", "qasm", True)]),
    "The 1.0 guide maps Instruction.qasm to qiskit.qasm2.dump. The 0.25 note says there is no replacement for an isolated instruction.",
    True,
    "The guide mapping and the 0.25 note conflict for isolated instructions; the correct form (for example dumping a circuit that wraps the instruction) is not confirmed.")

# 24 Quantum/ClassicalRegister.qasm ---------------------------------------------------------
add(True,
    "QuantumRegister.qasm() and ClassicalRegister.qasm() are removed. Confirmed: defined at 0.24.0 (quantumregister.py:67, classicalregister.py:67) and absent at 1.0.2.",
    ["qiskit/circuit/quantumregister.py@0.24.0:67", "qiskit/circuit/classicalregister.py@0.24.0:67", REL],
    "method_removal",
    CO("reference", [T("qiskit.circuit.QuantumRegister", "qasm", False), T("qiskit.circuit.ClassicalRegister", "qasm", False)]),
    "The guide maps them to qiskit.qasm2.dump / qiskit.qasm2.dumps (both exported at 1.0.2). The mapping for a bare register is not spelled out.",
    True,
    "No per-register Before -> After is given; the client needs to dump the circuit that owns the register.")

# 25 QuantumCircuit.qasm ---------------------------------------------------------------------
add(True,
    "QuantumCircuit.qasm is removed. Confirmed: defined at 0.24.0 (quantumcircuit.py) and absent at 1.0.2. The 1.0 guide's tooling note cites QuantumCircuit.qasm as a removed method.",
    ["qiskit/circuit/quantumcircuit.py@0.24.0 (qasm)", REL],
    "method_removal",
    CO("reference", [T("qiskit.circuit.QuantumCircuit", "qasm", True)]),
    "Likely: qiskit.qasm2.dumps(qc) (exported at 1.0.2) - not stated in the sources for this method.",
    True,
    "The sources do not state the replacement for QuantumCircuit.qasm; the qasm2.dumps mapping is unconfirmed.")

# 26 Bit.register / Bit.index ----------------------------------------------------------------
add(True,
    "Bit.register and Bit.index are removed. Confirmed: both defined on Bit at 0.24.0 (bit.py:62, 87) and absent at 1.0.2.",
    ["qiskit/circuit/bit.py@0.24.0:62-87", N + "0.45/qasm2-new-api-4e1e4803d6a5a175.yaml", REL],
    "field_removal",
    CO("read", [T("qiskit.circuit.Bit", "register", False), T("qiskit.circuit.Bit", "index", False)]),
    "The 1.0 guide points to QuantumCircuit.find_bit(bit) (exists at 1.0.2).",
    True,
    "find_bit returns a different structure from bit.register/index; the field mapping was not verified. Receivers are not traced (uncertain=false), so calls on untraced bits are missed.")

# 27 QuantumCircuit.header / extension_lib ----------------------------------------------------
add(True,
    "QuantumCircuit.header and QuantumCircuit.extension_lib are removed (they held the OpenQASM 2 header and qelib1.inc strings). Confirmed: present at 0.24.0 and absent at 1.0.2.",
    ["qiskit/circuit/quantumcircuit.py@0.24.0", N + "0.45/qasm2-new-api-4e1e4803d6a5a175.yaml", REL],
    "field_removal",
    CO("read", [T("qiskit.circuit.QuantumCircuit", "header", True), T("qiskit.circuit.QuantumCircuit", "extension_lib", True)]),
    "No replacement (internal details, per the 0.45 note).",
    True,
    "No replacement; the client must stop reading these attributes.")

# 28 Pauli __init__ parameters ----------------------------------------------------------------
add(True,
    "Pauli.__init__ loses the x positional parameter and the z and label keyword parameters (1.0.2 signature: data only). Confirmed from both signatures: 0.24.0 (data, x, *, z, label) and 1.0.2 (data). "
    "Deprecated since 0.17, removed in 0.45 per the note.",
    ["qiskit/quantum_info/operators/symplectic/pauli.py@0.24.0:153", "qiskit/quantum_info/operators/symplectic/pauli.py@1.0.2:161", N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml"],
    "optional_param_removal",
    CO("call", [T("qiskit.quantum_info.Pauli", "__init__", False)]),
    "Before: Pauli(z=z_arr, x=x_arr) / Pauli(label='XYZ') (keyword form)\nAfter: Pauli((z_arr, x_arr)) / Pauli('XYZ') (0.45 note).",
    False)

# 29 PauliTable / StabilizerTable ----------------------------------------------------------
add(True,
    "PauliTable and StabilizerTable are removed from qiskit.quantum_info. Confirmed: exported at 0.24.0 (qiskit/quantum_info/__init__.py) and absent at 1.0.2.",
    ["qiskit/quantum_info/__init__.py@0.24.0:34-35", N + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", REL],
    "class_removal",
    CO("reference", [T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable")]),
    "Before: PauliTable(...) / StabilizerTable(...)\nAfter: PauliList(...) (0.45 note).",
    False)

# 30 random_pauli_table / random_stabilizer_table -------------------------------------------
add(True,
    "random_pauli_table and random_stabilizer_table are removed from qiskit.quantum_info; random_pauli_list is the replacement. Confirmed: both defined at 0.24.0 (random.py:83, 110) and absent at 1.0.2; random_pauli_list is exported at 1.0.2.",
    ["qiskit/quantum_info/operators/symplectic/random.py@0.24.0:83,110", "qiskit/quantum_info/__init__.py@1.0.2", N + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", REL],
    "method_removal",
    CO("reference", [T("qiskit.quantum_info.random_pauli_table"), T("qiskit.quantum_info.random_stabilizer_table")]),
    "Before: random_pauli_table(n) / random_stabilizer_table(n)\nAfter: random_pauli_list(n) (0.45 note).",
    True,
    "random_pauli_list returns a PauliList, not the removed table types; the client's use of the result needs checking.")

# 31 get_vf2_call_limit ------------------------------------------------------------------
add(True,
    "get_vf2_call_limit (qiskit.transpiler.preset_passmanagers.common) is removed; get_vf2_limits replaces it. Confirmed: defined at 0.24.0 (common.py:549) and absent at 1.0.2; get_vf2_limits is defined there with the same three parameters (optimization_level, layout_method, initial_layout).",
    ["qiskit/transpiler/preset_passmanagers/common.py@0.24.0:549", "qiskit/transpiler/preset_passmanagers/common.py@1.0.2", N + "0.25/deprecate-get_vf2_call_limit-826e0f9212fb27b9.yaml", REL],
    "method_removal",
    CO("reference", [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")]),
    "Before: get_vf2_call_limit(optimization_level, layout_method, initial_layout)\nAfter: get_vf2_limits(optimization_level, layout_method, initial_layout)",
    True,
    "Parameters match, but the return type was not compared; the 0.25 note says the replacement is extended, so the result handling needs checking.")

# 32 Target.aquire_alignment -------------------------------------------------------------
add(True,
    "Target.aquire_alignment (a misspelt alias, deprecated in 0.23) is removed; use Target.acquire_alignment. Confirmed: aquire_alignment defined at 0.24.0 (target.py:1134) and absent at 1.0.2; acquire_alignment is in target.py at 1.0.2.",
    ["qiskit/transpiler/target.py@0.24.0:1134", "qiskit/transpiler/target.py@1.0.2", REL],
    "method_removal",
    CO("reference", [T("qiskit.transpiler.Target", "aquire_alignment", True)]),
    "Before: target.aquire_alignment\nAfter: target.acquire_alignment",
    False)

# 33 PolynomialPauliRotations.num_ancilla_qubits ---------------------------------------
add(True,
    "PolynomialPauliRotations.num_ancilla_qubits (a deprecated property) is removed; num_ancillas replaces it. Confirmed: defined at 0.24.0 (polynomial_pauli_rotations.py:228) and absent at 1.0.2; num_ancillas is defined on QuantumCircuit at 1.0.2 (quantumcircuit.py:1930).",
    ["qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py@0.24.0:228", "qiskit/circuit/quantumcircuit.py@1.0.2:1930", N + "0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml", REL],
    "field_removal",
    CO("read", [T("qiskit.circuit.library.PolynomialPauliRotations", "num_ancilla_qubits", False)]),
    "Before: rot.num_ancilla_qubits\nAfter: rot.num_ancillas (0.45 note).",
    False)

# 34 ParametricPulse ---------------------------------------------------------------------
add(True,
    "The class ParametricPulse (and with it the parametric-pulse base) is removed from qiskit.pulse.library; SymbolicPulse replaces it. Confirmed: defined at 0.24.0 (parametric_pulses.py:54), exported from qiskit.pulse.library, and absent at 1.0.2.",
    ["qiskit/pulse/library/parametric_pulses.py@0.24.0:54", "qiskit/pulse/library/__init__.py@0.24.0", REL],
    "class_removal",
    CO("reference", [T("qiskit.pulse.library.ParametricPulse")]),
    "Subclasses of ParametricPulse should inherit SymbolicPulse instead (1.0 guide).",
    True,
    "SymbolicPulse is not a drop-in base class; constructor and attribute differences were not compared.")

# 35 pulse.instructions.Call ----------------------------------------------------------------
add(True,
    "The Call instruction (qiskit.pulse.instructions.Call, deprecated in 0.25) is removed. Confirmed: defined at 0.24.0 (call.py:23) and exported from qiskit.pulse; absent at 1.0.2.",
    ["qiskit/pulse/instructions/call.py@0.24.0:23", N + "0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml", REL],
    "class_removal",
    CO("reference", [T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.Call")]),
    "Before: Call(schedule)\nAfter: inside a pulse.build context, pulse.call(schedule) (0.25 note names pulse.builder.call).",
    False)

# 36 ScheduleBlock.scoped_parameters ---------------------------------------------------------
add(True,
    "ScheduleBlock.scoped_parameters is removed. Confirmed: defined at 0.24.0 (schedule.py:1228); absent at 1.0.2.",
    ["qiskit/pulse/schedule.py@0.24.0:1228", N + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", REL],
    "method_removal",
    CO("read", [T("qiskit.pulse.ScheduleBlock", "scoped_parameters", True)]),
    "Before: block.scoped_parameters\nAfter: block.parameters (1.0 note); to tell subroutines apart, iterate block.references and compare each subroutine's parameters.",
    False)

# 37 ScheduleBlock.search_parameters ----------------------------------------------------------
add(True,
    "ScheduleBlock.search_parameters is removed. Confirmed: defined at 0.24.0 (schedule.py:1636); absent at 1.0.2.",
    ["qiskit/pulse/schedule.py@0.24.0:1636", N + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", REL],
    "method_removal",
    CO("reference", [T("qiskit.pulse.ScheduleBlock", "search_parameters", True)]),
    "The 1.0 note gives: iterate block.references and compare subroutine parameters. No direct replacement method.",
    True,
    "No single replacement method; the regex-based search has no equivalent in the sources.")

# 38 pulse.builder gate functions ------------------------------------------------------------
add(True,
    "The pulse builder functions that injected circuit gates into a pulse context are removed: call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings. "
    "Confirmed: each is a module-level def in qiskit/pulse/builder.py at 0.24.0 and absent at 1.0.2.",
    ["qiskit/pulse/builder.py@0.24.0", N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", REL],
    "method_removal",
    CO("reference", [T("qiskit.pulse.builder." + f) for f in
                     ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings",
                      "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]]),
    "Build the schedule directly in the builder; for an already-compiled schedule use pulse.call(sched); for backend calibrations use backend.target['x'][(0,)].calibration (1.0 note).",
    True,
    "The note gives no replacement for the gate-level functions (x, cx, u1...) themselves; the client needs its own schedule definitions.")

# 39 build(default_transpiler_settings=) -------------------------------------------------------
add(True,
    "The keyword default_transpiler_settings is removed from pulse.builder.build. Confirmed: in the 0.24.0 signature, absent at 1.0.2 (build signature is backend, schedule, name, default_alignment).",
    ["qiskit/pulse/builder.py@0.24.0 (build)", "qiskit/pulse/builder.py@1.0.2 (build)", N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", REL],
    "optional_param_removal",
    CO("call", [T("qiskit.pulse.builder.build")], {"keywords": ["default_transpiler_settings"]}),
    "Remove the keyword argument; the transpile step is no longer part of the pulse builder (1.0 note).",
    True,
    "No replacement is stated in the sources for passing transpiler settings to build.")

# 40 build(default_circuit_scheduler_settings=) ------------------------------------------------
add(True,
    "The keyword default_circuit_scheduler_settings is removed from pulse.builder.build. Confirmed: in the 0.24.0 signature, absent at 1.0.2.",
    ["qiskit/pulse/builder.py@0.24.0 (build)", "qiskit/pulse/builder.py@1.0.2 (build)", N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", REL],
    "optional_param_removal",
    CO("call", [T("qiskit.pulse.builder.build")], {"keywords": ["default_circuit_scheduler_settings"]}),
    "Remove the keyword argument (1.0 note).",
    True,
    "No replacement is stated in the sources.")

# 41 transpiler Unroller ----------------------------------------------------------------------
add(True,
    "The Unroller transpiler pass is removed from qiskit.transpiler.passes (deprecated in 0.45). Confirmed: class Unroller at 0.24.0 (basis/unroller.py:22), exported from transpiler.passes at 0.24.0, absent at 1.0.2.",
    ["qiskit/transpiler/passes/basis/unroller.py@0.24.0:22", N + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml", REL],
    "class_removal",
    CO("reference", [T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.unroller.Unroller")]),
    "Before: PassManager([Unroller(basis)])\nAfter: PassManager([UnrollCustomDefinitions(sel, basis_gates=basis), BasisTranslator(sel, target_basis=basis)]) with sel = SessionEquivalenceLibrary (0.45 note; all three names exist at 1.0.2).",
    False)

# 42 NoiseAdaptiveLayout ----------------------------------------------------------------------
add(True,
    "The NoiseAdaptiveLayout pass (and the noise_adaptive layout plugin) is removed. Confirmed: class at 0.24.0 (layout/noise_adaptive_layout.py:25), exported from transpiler.passes, absent at 1.0.2.",
    ["qiskit/transpiler/passes/layout/noise_adaptive_layout.py@0.24.0:25", REL],
    "class_removal",
    CO("reference", [T("qiskit.transpiler.passes.NoiseAdaptiveLayout")]),
    "The guide names VF2Layout / VF2PostLayout as replacements.",
    True,
    "VF2 layouts are not noise-adaptive; the guide's mapping is not a drop-in and the behaviour change was not checked.")

# 43 CrosstalkAdaptiveSchedule ---------------------------------------------------------------
add(True,
    "The CrosstalkAdaptiveSchedule pass is removed. Confirmed: class at 0.24.0 (optimization/crosstalk_adaptive_schedule.py:50), exported from transpiler.passes, absent at 1.0.2.",
    ["qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py@0.24.0:50", REL],
    "class_removal",
    CO("reference", [T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")]),
    "No replacement; the guide says to use 0.46.x for it.",
    True,
    "No replacement in 1.0.2; the client needs a decision on dropping the pass.")

# 44 LinearFunctionsSynthesis -----------------------------------------------------------------
add(True,
    "The LinearFunctionsSynthesis pass is removed in favour of HighLevelSynthesis. Confirmed: class at 0.24.0 (synthesis/linear_functions_synthesis.py:25), exported from transpiler.passes, absent at 1.0.2; HighLevelSynthesis exists at 1.0.2.",
    ["qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py@0.24.0:25", "qiskit/transpiler/passes/synthesis/high_level_synthesis.py@1.0.2", REL],
    "class_removal",
    CO("reference", [T("qiskit.transpiler.passes.LinearFunctionsSynthesis")]),
    "Before: PassManager([LinearFunctionsSynthesis()])\nAfter: HighLevelSynthesis (1.0 guide); exact configuration not given.",
    True,
    "HighLevelSynthesis is a different pass with a plugin model; the configuration mapping was not checked.")

# 45 legacy fake providers ------------------------------------------------------------------------
add(True,
    "The legacy fake-provider classes FakeProvider and FakeQasmSimulator are removed from qiskit.providers.fake_provider (FakeJob and FakeQobj also removed). Confirmed: exported at 0.24.0 (FakeProvider, FakeQasmSimulator); absent at 1.0.2.",
    ["qiskit/providers/fake_provider/__init__.py@0.24.0:93,218", REL],
    "class_removal",
    CO("reference", [T("qiskit.providers.fake_provider.FakeProvider"), T("qiskit.providers.fake_provider.FakeQasmSimulator")]),
    "The 1.0 guide points to qiskit_ibm_runtime.fake_provider for these fakes.",
    True,
    "The replacement package is outside the library clone; FakeJob and FakeQobj were not confirmed as exports.")

# 46 ConfigurableFakeBackend ----------------------------------------------------------------------
add(True,
    "ConfigurableFakeBackend is removed from qiskit.providers.fake_provider. Confirmed: exported at 0.24.0 (__init__.py:253) and absent at 1.0.2.",
    ["qiskit/providers/fake_provider/__init__.py@0.24.0:253", REL],
    "class_removal",
    CO("reference", [T("qiskit.providers.fake_provider.ConfigurableFakeBackend")]),
    "The 1.0 guide names FakeBackend as the replacement.",
    True,
    "FakeBackend is not a configurable fake; the client must rebuild its test backend from FakeBackend's constructor, which was not compared.")

# 47 FakeBackendV2 family exports -----------------------------------------------------------------
add(True,
    "FakeBackendV2 (and the other FakeBackend*V2 fakes) is no longer exported from qiskit.providers.fake_provider; GenericBackendV2 replaces them. Confirmed: FakeBackendV2 is exported at 0.24.0 (__init__.py:222, from fake_backend_v2.py) and not exported at 1.0.2, where GenericBackendV2 is exported. "
    "The class FakeBackendV2 still exists in fake_backend.py at 1.0.2, but not as a public export.",
    ["qiskit/providers/fake_provider/__init__.py@0.24.0:222,249", "qiskit/providers/fake_provider/__init__.py@1.0.2:105", REL],
    "alias_removal",
    CO("reference", [T("qiskit.providers.fake_provider.FakeBackendV2")]),
    "Before: from qiskit.providers.fake_provider import FakeBackendV2\nAfter: from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5) (1.0 guide).",
    True,
    "GenericBackendV2 is not a drop-in for FakeBackendV2 (the fake's data source changes). FakeBackend5QV2 and FakeBackendSimple were not individually verified in the clone.")

# 48 PrimitiveJob base class --------------------------------------------------------------------
add(True,
    "PrimitiveJob now inherits from BasePrimitiveJob instead of JobV1. Confirmed from source: class PrimitiveJob(JobV1, Generic[T]) at 0.24.0 (primitive_job.py:27) and class PrimitiveJob(BasePrimitiveJob[...]) at 1.0.2 (primitive_job.py:25).",
    ["qiskit/primitives/primitive_job.py@0.24.0:27", "qiskit/primitives/primitive_job.py@1.0.2:25", REL],
    "base_class_removal",
    CO("subclass", [T("qiskit.primitives.primitive_job.PrimitiveJob")]),
    "No Before -> After in the sources; subclasses that rely on JobV1 methods need the BasePrimitiveJob interface instead.",
    True,
    "The sources do not give the migration for subclasses; the JobV1 methods the client depends on were not enumerated.")

# 49 transpile list-broadcast -------------------------------------------------------------------
add(True,
    "transpile no longer broadcasts lists of argument values: only the first positional argument may be a list of circuits; other argument lists are removed (deprecated in 0.23, removed in 0.25).",
    [N + "0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml", REL],
    None,
    CO("call", [T("qiskit.transpile")]),
    "Before: transpile([qc] * 6, coupling_map=[cm1, cm2, ...])\nAfter: [transpile(qc, coupling_map=cm) for cm in cmaps] (0.25 note).",
    True,
    "The locator cannot tell list-valued arguments at the call site, so every transpile call is matched; the agent must check the argument types.")

# 50 Python version (environment) ---------------------------------------------------------------
add(True,
    "Python 3.7 support is dropped in 0.25; 1.0.2 requires Python >= 3.8 (pyproject.toml requires-python). Confirmed: 0.24.0 setup.py python_requires >=3.7; 1.0.2 pyproject.toml requires-python >=3.8.",
    [N + "0.25/drop-python3.7-8689e1fa349a49df.yaml", "setup.py@0.24.0:89", "pyproject.toml@1.0.2:8", REL],
    None,
    CO("environment"),
    "Upgrade the interpreter to Python 3.8 or later before installing.",
    False)

# 51 distribution rename (environment) ----------------------------------------------------------
add(True,
    "The distribution is published as qiskit, not qiskit-terra; pip install -U does not upgrade a qiskit-terra install (use a fresh environment). Confirmed: 0.24.0 setup.py name=\"qiskit-terra\"; 1.0.2 pyproject.toml name=\"qiskit\".",
    ["setup.py@0.24.0:60", "pyproject.toml@1.0.2:6", REL],
    None,
    CO("environment"),
    "pip install qiskit in a fresh virtual environment; drop qiskit-terra from requirements.",
    False)

# --- dropped after verification: could not confirm from source -----------------------------
add(False,
    "Candidate: TwoQubitBasisDecomposer 'target' keyword renamed to 'unitary' (release-note summary). Not confirmed: the 0.24.0 __call__ already takes 'unitary' and the class location moved, so the keyword change was not located.",
    [REL], "method_removal",
    CO("reference", [T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitBasisDecomposer", "__call__", False)]),
    "", True, "Dropped: keyword change not confirmed in source.")

add(False,
    "Candidate: setters of Gate.label/duration/unit on singleton standard gates raise after instantiation (1.0 release note). Not confirmed in the source: the singleton behaviour was not inspected.",
    ["releasenotes/notes/0.45/singletons-83782de8bd062cbc.yaml"], "null" and None,
    CO("write", [T("qiskit.circuit.Gate", "label", True)]),
    "", True, "Dropped: singleton setter behaviour not verified; a Gate-level target would not match subclass instances reliably.")

add(False,
    "Candidate: Clifford.__getitem__ / __setitem__ removed (0.24.0 has them, 1.0.2 defines no such methods; the replacement is Clifford.tableau). Verified removal, but subscript access is not expressible by the locator patterns (kinds: ref/import/call/read/write/subclass on named members).",
    [N + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", REL], None,
    CO("reference", [T("qiskit.quantum_info.Clifford", "__getitem__", True)]),
    "", True, "Dropped: not locatable with the pattern language.")

keep = [d for k, d in E if k]
cand = [d for _, d in E]
for lst, name in ((cand, "bc_candidate_list.json"), ([dict(d, Id=i) for i, d in enumerate(keep)], "bc_final_list.json")):
    if name == "bc_final_list.json":
        for i, d in enumerate(lst):
            d["Id"] = i
        out = {"breaking_changes": lst}
    else:
        for i, d in enumerate(lst):
            d["Id"] = i
        out = {"breaking_changes": lst}
    (WORK / name).write_text(json.dumps(out, indent=2) + "\n")
    print(name, len(lst))
