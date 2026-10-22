"""Author bc_final_list.json for qiskit 0.44.0 -> 1.0.1 (Stage 1 scratch).

Run only after build_bc.py has passed every source assertion. Target lists for
removed fake backends and for singleton gates are generated from the verified
snapshot (work/scratch/diff/removed.txt) and checked against the tags here.
usage: make_bc.py <library_repo> <work_dir>
"""
import json
import os
import re
import subprocess
import sys

REPO, WORK = sys.argv[1], sys.argv[2]
OLD, NEW = "0.25.0", "1.0.1"
SNAP = os.path.join(WORK, "scratch", "diff")


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True).stdout


def src(tag, path):
    return git("show", f"{tag}:{path}")


def word_in(tag, path, name):
    return bool(re.search(rf"\b{re.escape(name)}\b", src(tag, path)))


def T(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        # transform_targets requires an explicit value on member targets
        t["uncertain"] = bool(uncertain)
    return t


def members_of(fqns, names, uncertain=None):
    return [T(f, m, uncertain) for f in fqns for m in names]


def bc(i, refs, desc, bc_type, ctype, targets=None, argf=None, adapt="", flag=False, req=""):
    co = {"type": ctype}
    if targets is not None:
        co["targets"] = targets
    if argf is not None:
        co["argFilters"] = argf
    return {
        "Id": i,
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": req,
    }


ENV_ADAPT = "Recorded only (not locatable). The client owner must check its build and runtime environment against this requirement."
N45 = "releasenotes/notes/0.45/"
N10 = "releasenotes/notes/1.0/"
N25 = "releasenotes/notes/0.25/"
EVID = f"source {OLD} vs {NEW} (git tree in library clone)"

# ---- verified target generation -------------------------------------------------
removed = [l.rstrip("\n").split("\t") for l in open(os.path.join(SNAP, "removed.txt"))]
fake_targets = []
fake_names = []
for name, kind, _sig in removed:
    if kind != "class" or not name.startswith("qiskit.providers.fake_provider."):
        continue
    simple = name.rsplit(".", 1)[1]
    still = git("grep", "-l", "-w", simple, NEW, "--", "qiskit").strip()
    if still:
        print("fake name still present at 1.0.1, not a removal:", simple)
        continue
    fake_names.append(simple)
    fake_targets.append(T(name))
    if word_in(OLD, "qiskit/providers/fake_provider/__init__.py", simple) or word_in(
        OLD, "qiskit/providers/fake_provider/backends/__init__.py", simple
    ):
        fake_targets.append(T(f"qiskit.providers.fake_provider.{simple}"))
print(f"fake backend classes removed: {len(fake_names)}")

GATES = {  # defining module -> classes (verified at 1.0.1 by grep, see build log)
    "dcx": ["DCXGate"], "ecr": ["ECRGate"], "h": ["HGate", "CHGate"], "i": ["IGate"],
    "iswap": ["iSwapGate"], "s": ["SGate", "SdgGate", "CSGate", "CSdgGate"],
    "swap": ["SwapGate", "CSwapGate"], "sx": ["SXGate", "SXdgGate", "CSXGate"],
    "t": ["TGate", "TdgGate"], "x": ["XGate", "CXGate", "CCXGate", "RCCXGate", "C3SXGate", "C3XGate", "RC3XGate", "C4XGate"],
    "y": ["YGate", "CYGate"], "z": ["ZGate", "CZGate", "CCZGate"],
}
CONTROLLED = {"CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate", "CCZGate"}
gate_targets = []
gate_names = []
for mod, classes in GATES.items():
    for c in classes:
        assert word_in(NEW, "qiskit/circuit/library/__init__.py", c), c
        assert word_in(OLD, f"qiskit/circuit/library/standard_gates/{mod}.py", c), (mod, c)
        gate_names.append(c)
        mem = ["label", "condition", "duration", "unit"] + (["ctrl_state"] if c in CONTROLLED else [])
        for m in mem:
            gate_targets.append(T(f"qiskit.circuit.library.{c}", m))
            gate_targets.append(T(f"qiskit.circuit.library.standard_gates.{mod}.{c}", m))
print(f"singleton gate classes: {len(gate_names)}, targets: {len(gate_targets)}")

QCM = "qiskit.circuit.QuantumCircuit"
DRAW = "qiskit.visualization.state_visualization"
bcs = []

# ---- A. top-level names and whole packages no longer importable ----------------
bcs.append(bc(0,
    ["releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "releasenotes/notes/0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml", EVID],
    "qiskit.execute (qiskit/execute_function.py) is removed. At 0.25.0 qiskit/__init__.py binds it with 'from qiskit.execute_function import execute'; at 1.0.1 neither the name nor the module exists. The 0.45 note already removed the qobj_id/qobj_header arguments.",
    "alias_removal", "reference",
    [T("qiskit.execute"), T("qiskit.execute_function.execute")],
    adapt="Before: job = execute(qc, backend, shots=1024).result() / After: from qiskit import transpile; job = backend.run(transpile(qc, backend), shots=1024); counts = job.result().get_counts(). The After pattern is the one the 0.45 note migrates to ('transpile(...)' then 'simulator.run(...)').",
    flag=True,
    req="backend.run() takes transpiled circuits directly on BackendV2; for BackendV1 backends the call may need assemble() first. Which form applies depends on the client's backend type, which the library clone cannot show."))

bcs.append(bc(1,
    ["releasenotes/notes/0.45/h_basic_aer-3fc5e6776f0de9c1.yaml", "source 0.25.0:qiskit/__init__.py (BasicAer import); 1.0.1:qiskit/providers/basic_provider/__init__.py (docstring: BasicProvider().get_backend('basic_simulator'))", EVID],
    "qiskit.BasicAer and the qiskit.providers.basicaer package are removed. At 1.0.1 qiskit/providers/basicaer does not exist; its replacement is qiskit/providers/basic_provider (BasicProvider, BasicSimulator).",
    "alias_removal", "reference",
    [T("qiskit.BasicAer"), T("qiskit.providers.basicaer")],
    adapt="Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator') / After: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator'). The 1.0.1 docstring of qiskit/providers/basic_provider/__init__.py shows this import and backend name.",
    flag=True,
    req="The clone shows only BasicSimulator under BasicProvider. The mapping of the old qasm_simulator / statevector_simulator / unitary_simulator names onto BasicSimulator options is not documented here."))

bcs.append(bc(2,
    ["source 0.25.0:qiskit/__init__.py (AerWrapper, IBMQWrapper, Aer = AerWrapper(), IBMQ = IBMQWrapper())", EVID],
    "qiskit.Aer and qiskit.IBMQ entry points are removed. At 0.25.0 they were lazy wrappers that warned and pointed to qiskit-aer and qiskit-ibmq-provider; at 1.0.1 qiskit/__init__.py binds neither.",
    "alias_removal", "reference",
    [T("qiskit.Aer"), T("qiskit.IBMQ"), T("qiskit.AerWrapper"), T("qiskit.IBMQWrapper")],
    adapt="For IBMQ, the 0.25.0 warning text says to replace 'qiskit.IBMQ' with the qiskit_ibm_provider package ('pip install qiskit_ibm_provider'). For Aer, use the qiskit-aer package directly. Neither external package is in the clone.",
    flag=True,
    req="The replacement packages are outside this clone. The exact import names used by the client depend on the client's provider code."))

bcs.append(bc(3,
    [N45 + "deprecate-extensions-d7ab3fca19962e2e.yaml", EVID],
    "The qiskit.extensions package is removed. Its gate classes moved to qiskit.circuit.library (DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate); the 0.45 note lists the move. Snapshot-confirmed relocations: MCGupDiag -> qiskit.circuit.library.generalized_gates.mcg_up_to_diagonal. Snapshot-confirmed removals with no replacement in the clone: ExtensionError, Snapshot, SingleQubitUnitary, the qiskit.extensions.quantum_initializer squ/iso helpers.",
    "alias_removal", "import",
    [T("qiskit.extensions")],
    adapt="Before: from qiskit.extensions import UnitaryGate, Initialize / After: from qiskit.circuit.library import UnitaryGate, Initialize. The note maps the moved classes to qiskit.circuit.library; SingleQubitUnitary -> UnitaryGate (note). Snapshot/ExtensionError have no mapping in the clone.",
    flag=True,
    req="No replacement is documented for Snapshot (the note says Qiskit Aer save instructions supersede it), ExtensionError, or the module-level qiskit.extensions.quantum_initializer helpers. MCGupDiag is not exported by qiskit.circuit.library at 1.0.1."))

bcs.append(bc(4,
    [N45 + "deprecate-extensions-d7ab3fca19962e2e.yaml", "source 0.25.0:qiskit/extensions/*.py (QuantumCircuit.<name> = <fn> assignments)", EVID],
    "The QuantumCircuit methods attached by qiskit.extensions are removed: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. At 0.25.0 each is assigned to QuantumCircuit from an extensions module; at 1.0.1 no definition or assignment exists.",
    "method_removal", "call",
    [T(QCM, m, True) for m in ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]],
    adapt="Before: qc.diagonal(diag, q) / After: qc.append(DiagonalGate(diag), [q]). Same pattern for hamiltonian -> HamiltonianGate, isometry/iso -> Isometry, uc -> UCGate, ucrx/ucry/ucrz -> UCRXGate/UCRYGate/UCRZGate, squ -> UnitaryGate (note: 'SingleQubitUnitary, instead use UnitaryGate'). snapshot has no circuit method replacement in the clone (the note says use Qiskit Aer save instructions).",
    flag=True,
    req="The argument translation from the removed methods to the class constructors is not documented in the clone. snapshot has no in-clone replacement."))

bcs.append(bc(5,
    [N45 + "deprecate-bind-parameters-283c94069e8a9142.yaml", EVID],
    "QuantumCircuit.bind_parameters is removed. It was deprecated in 0.45 with the note that assign_parameters replaces it completely. At 0.25.0 it is defined in qiskit/circuit/quantumcircuit.py; at 1.0.1 it is absent.",
    "method_removal", "call",
    [T(QCM, "bind_parameters", True)],
    adapt="Before: qc.bind_parameters(values) / After: qc.assign_parameters(values)",
    flag=False))

bcs.append(bc(6,
    [N45 + "deprecate-duplicates-a871f83bbbe1c96f.yaml", EVID],
    "The duplicate gate-builder methods on QuantumCircuit are removed: cnot, toffoli, fredkin, mct and i. The 0.45 note deprecated them in favour of cx, ccx, cswap, mcx and id. At 0.25.0 all five are defined; at 1.0.1 none is, while cx, ccx, cswap, mcx and id are.",
    "method_removal", "call",
    [T(QCM, m, True) for m in ["cnot", "toffoli", "fredkin", "mct", "i"]],
    adapt="Before: qc.cnot(0, 1); qc.toffoli(0, 1, 2); qc.fredkin(0, 1, 2); qc.mct([0, 1], 2); qc.i(0) / After: qc.cx(0, 1); qc.ccx(0, 1, 2); qc.cswap(0, 1, 2); qc.mcx([0, 1], 2); qc.id(0)",
    flag=False))

bcs.append(bc(7,
    [N45 + "qasm2-new-api-4e1e4803d6a5a175.yaml", "source 0.25.0:qiskit/circuit/quantumcircuit.py:218 (extension_lib), header", EVID],
    "The class attributes QuantumCircuit.header and QuantumCircuit.extension_lib are removed. The 0.45 note deprecated them (OpenQASM 2.0 header and qelib1 include strings) and said no alternative will be provided. At 1.0.1 neither name appears in quantumcircuit.py.",
    "field_removal", "read",
    [T(QCM, "header", True), T(QCM, "extension_lib", True)],
    adapt="No replacement is documented. The client should not read these attributes; if it needs the header text, it has to write it itself.",
    flag=True,
    req="The note states no alternative is provided, so the client code that reads these attributes needs a decision made by its owner."))

bcs.append(bc(8,
    [N45 + "remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", EVID],
    "qiskit.quantum_info.PauliTable and qiskit.quantum_info.StabilizerTable are removed (with their modules qiskit/quantum_info/operators/symplectic/pauli_table.py and stabilizer_table.py). At 0.25.0 both are exported at top level; at 1.0.1 they are not.",
    "class_removal", "reference",
    [T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable"),
     T("qiskit.quantum_info.operators.symplectic.pauli_table.PauliTable"),
     T("qiskit.quantum_info.operators.symplectic.stabilizer_table.StabilizerTable")],
    adapt="Before: PauliTable.from_labels(['XZ', 'IY']) / After: PauliList(['XZ', 'IY']). The note says 'Instead, you should use PauliList and random_pauli_list.'",
    flag=True,
    req="The note maps both classes to PauliList. StabilizerTable stores boolean tableaux, and whether PauliList covers its uses in the client is not checked in the clone."))

bcs.append(bc(9,
    [N45 + "remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", N45 + "remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", EVID],
    "random_pauli_table and random_stabilizer_table are removed from qiskit.quantum_info. The 0.45 notes name random_pauli_list as the replacement for random_pauli_table; the note does not give a replacement for random_stabilizer_table.",
    "method_removal", "reference",
    [T("qiskit.quantum_info.random_pauli_table"), T("qiskit.quantum_info.random_stabilizer_table"),
     T("qiskit.quantum_info.operators.symplectic.random.random_pauli_table"),
     T("qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table")],
    adapt="Before: random_pauli_table(num_qubits, size, seed) / After: random_pauli_list(num_qubits, size, seed) (1.0.1 signature random_pauli_list(num_qubits, size=1, seed=None, phase=True); the leading positional arguments match).",
    flag=True,
    req="No replacement for random_stabilizer_table is documented in the clone. The return type changes from a table object to a PauliList."))

bcs.append(bc(10,
    [N45 + "remove_8070-09b64e3a2aca1c2d.yaml", EVID],
    "The Pauli constructor arguments x, z and label are removed: the initializer at 0.25.0 is Pauli(data=None, x=None, *, z=None, label=None), while at 1.0.1 it is Pauli(data). The note also says separate z/x arrays are no longer accepted.",
    "optional_param_removal", "call",
    [T("qiskit.quantum_info.Pauli", "__init__"), T("qiskit.quantum_info.operators.symplectic.pauli.Pauli", "__init__")],
    adapt="Before: Pauli(z=z, x=x) / After: Pauli((z, x)) (the note: 'Use a tuple instead, such as Pauli((z, x[, phase]))'). Before: Pauli(label='XYZ') / After: Pauli('XYZ') (the note: 'Pass the label positionally').",
    flag=False))

bcs.append(bc(11,
    [N45 + "remove_8070-09b64e3a2aca1c2d.yaml", EVID],
    "Importing from qiskit.quantum_info.operators.pauli is no longer allowed; that module (qiskit/quantum_info/operators/pauli.py) is gone at 1.0.1.",
    "alias_removal", "import",
    [T("qiskit.quantum_info.operators.pauli")],
    adapt="Before: from qiskit.quantum_info.operators.pauli import Pauli / After: from qiskit.quantum_info import Pauli (the note: 'Import directly from qiskit.quantum_info instead').",
    flag=False))

bcs.append(bc(12,
    [N45 + "remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", EVID],
    "pauli_basis no longer accepts the pauli_list argument. At 0.25.0 pauli_basis(num_qubits, weight=False, pauli_list=None); at 1.0.1 it is pauli_basis(num_qubits, weight=False). The note says the argument was deprecated in 0.39.",
    "optional_param_removal", "call",
    [T("qiskit.quantum_info.pauli_basis"), T("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis")],
    adapt="No replacement is documented in the clone. Calls passing pauli_list must be rewritten by the client owner.",
    flag=True,
    req="The clone gives no migration for pauli_list. Positional use of the third argument is not covered by a keyword filter."))

bcs.append(bc(13,
    [N45 + "remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml", N45 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", EVID],
    "qiskit.transpiler.passes.CXDirection and CheckCXDirection are removed; they were deprecated and replaced by the more generic GateDirection and CheckGateDirection passes (0.45 note). At 0.25.0 both are exported from qiskit.transpiler.passes; at 1.0.1 only the replacements are.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.CXDirection"), T("qiskit.transpiler.passes.CheckCXDirection"),
     T("qiskit.transpiler.passes.utils.cx_direction.CXDirection"), T("qiskit.transpiler.passes.utils.check_cx_direction.CheckCXDirection")],
    adapt="Before: pm.append(CXDirection(coupling_map)) / After: pm.append(GateDirection(coupling_map)); Before: CheckCXDirection(coupling_map) / After: CheckGateDirection(coupling_map). Both replacements are exported at 1.0.1 (qiskit/transpiler/passes/__init__.py).",
    flag=False))

bcs.append(bc(14,
    [N45 + "remove-deprecated-bip-mapper-e1206c8f905502dd.yaml", EVID],
    "The routing pass BIPMapping is removed (deprecated in Qiskit 0.43 per the note) and the optional extra 'bip-mapper' is removed. The note says the pass is now an external plugin, qiskit-bip-mapper. At 1.0.1 qiskit/transpiler/passes/routing/bip_mapping.py is gone.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.BIPMapping"), T("qiskit.transpiler.passes.routing.bip_mapping.BIPMapping")],
    adapt="Install the external package qiskit-bip-mapper (https://github.com/qiskit-community/qiskit-bip-mapper) and use it through the transpiler plugin mechanism. The clone does not show the plugin name to pass to transpile().",
    flag=True,
    req="The plugin name and call shape are in the external repository, not in this clone."))

bcs.append(bc(15,
    [N45 + "deprecate-unroller-2081d35d6d83e7e9.yaml", EVID],
    "The Unroller transpiler pass is removed. It was deprecated in 0.45 in favour of BasisTranslator. At 0.25.0 it is exported from qiskit.transpiler.passes and defined in qiskit/transpiler/passes/basis/unroller.py; at 1.0.1 neither exists.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.unroller.Unroller")],
    adapt="Before: pm = PassManager([Unroller(basis_gates)]) / After (the 0.45 note's replacement): pm = PassManager([UnrollCustomDefinitions(SessionEquivalenceLibrary, basis_gates=basis_gates), BasisTranslator(SessionEquivalenceLibrary, target_basis=basis_gates)]). All four names exist at 1.0.1.",
    flag=False))

bcs.append(bc(16,
    [N45 + "deprecate-unroller-2081d35d6d83e7e9.yaml", "source 0.25.0 and 1.0.1: qiskit/compiler/transpiler.py docstring still lists 'unroller'; no registered plugin of that name in qiskit/transpiler", EVID],
    "transpile(translation_method='unroller') (and the same value for generate_preset_pass_manager) no longer works: the 'unroller' translation plugin is removed. The 1.0.1 docstring at qiskit/compiler/transpiler.py still lists 'unroller', but no plugin registers that name.",
    None, "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    argf={"keywords": ["translation_method"]},
    adapt="Before: transpile(qc, backend, translation_method='unroller') / After: transpile(qc, backend) (the default translation method, 'translator') or translation_method='translator'.",
    flag=True,
    req="Only calls that pass translation_method with the value 'unroller' break. The filter narrows to calls that pass the keyword; the value is not checked by the locator, so reviewers must read each hit."))

bcs.append(bc(17,
    [N45 + "add-passmanager-module-3ae30cff52cb83f1.yaml", EVID],
    "The module qiskit.transpiler.runningpassmanager is removed. Its flow controllers moved to qiskit.passmanager.flow_controllers (exported from qiskit.passmanager at 1.0.1). RunningPassManager itself has no replacement in the clone; the 0.45 note says it becomes an alias and subclassing it is no longer recommended.",
    "alias_removal", "import",
    [T("qiskit.transpiler.runningpassmanager")],
    adapt="Before: from qiskit.transpiler.runningpassmanager import FlowControllerLinear, ConditionalController, DoWhileController / After: from qiskit.passmanager import FlowControllerLinear, ConditionalController, DoWhileController.",
    flag=True,
    req="RunningPassManager and FlowController have no replacement class in the clone."))

bcs.append(bc(18,
    [N45 + "add-passmanager-module-3ae30cff52cb83f1.yaml", "source 0.25.0 and 1.0.1: qiskit/transpiler/passmanager.py", EVID],
    "PassManager.append and PassManager.replace no longer accept max_iteration or the keyword flow-controller arguments (**flow_controller_conditions). At 1.0.1 their signatures are append(passes) and replace(index, passes). StagedPassManager.append and replace now raise NotImplementedError.",
    "var_keyword_removal", "call",
    [T("qiskit.transpiler.PassManager", "append"), T("qiskit.transpiler.PassManager", "replace"),
     T("qiskit.transpiler.passmanager.PassManager", "append"), T("qiskit.transpiler.passmanager.PassManager", "replace"),
     T("qiskit.transpiler.StagedPassManager", "append"), T("qiskit.transpiler.StagedPassManager", "replace")],
    adapt="Before: pm.append([t1, t2], condition=cond) / After (the 0.45 note): pm.append(ConditionalController([t1, t2], condition=cond)). The DoWhileController(tasks, do_while) signature at 1.0.1 has no max_iteration argument.",
    flag=True,
    req="The max_iteration keyword has no 1:1 replacement in the clone. The client's loop bound must be re-expressed by its owner. StagedPassManager append/replace are not supported at all at 1.0.1."))

bcs.append(bc(19,
    [N45 + "add-passmanager-module-3ae30cff52cb83f1.yaml", EVID],
    "The modules qiskit.transpiler.propertyset and qiskit.transpiler.fencedobjs are removed. PropertySet moved to qiskit.passmanager.compilation_status; the FencedObject family was removed with no replacement (the note says protection is the pass author's responsibility).",
    "alias_removal", "import",
    [T("qiskit.transpiler.propertyset"), T("qiskit.transpiler.fencedobjs")],
    adapt="Before: from qiskit.transpiler.propertyset import PropertySet / After: from qiskit.passmanager.compilation_status import PropertySet.",
    flag=True,
    req="FencedObject, FencedDAGCircuit and FencedPropertySet have no replacement; the note says the wrappers are dropped."))

bcs.append(bc(20,
    [EVID, "source 0.25.0 qiskit/transpiler/synthesis/aqc/*, qiskit/transpiler/synthesis/graysynth.py; 1.0.1 qiskit/synthesis/unitary/aqc/*"],
    "The package qiskit.transpiler.synthesis is removed. AQC (AQC, ApproximateCircuit, CNOTUnitCircuit, ...) moved to qiskit.synthesis.unitary.aqc (snapshot). The graysynth functions (cnot_synth, graysynth) are removed and not re-exported by qiskit.synthesis.",
    "alias_removal", "import",
    [T("qiskit.transpiler.synthesis")],
    adapt="AQC: Before: from qiskit.transpiler.synthesis.aqc.aqc import AQC / After: from qiskit.synthesis.unitary.aqc.aqc import AQC (file exists at 1.0.1). graysynth has no replacement in the clone.",
    flag=True,
    req="graysynth (cnot_synth, graysynth): no replacement in the clone."))

bcs.append(bc(21,
    [EVID, "source 0.25.0 qiskit/quantum_info/synthesis/*; 1.0.1 qiskit/synthesis/{one_qubit,two_qubit,unitary}/*"],
    "The package qiskit.quantum_info.synthesis is removed. Its decomposers and helpers moved to qiskit.synthesis (for example qiskit/synthesis/two_qubit/two_qubit_decompose.py, one_qubit/one_qubit_decompose.py, unitary/qsd.py); Quaternion moved to qiskit.quantum_info.quaternion.",
    "alias_removal", "import",
    [T("qiskit.quantum_info.synthesis")],
    adapt="Before: from qiskit.quantum_info.synthesis.two_qubit_decompose import TwoQubitBasisDecomposer / After: from qiskit.synthesis import TwoQubitBasisDecomposer (exported by qiskit/synthesis/__init__.py at 1.0.1). Likewise OneQubitEulerDecomposer and XXDecomposer.",
    flag=False))

bcs.append(bc(22,
    [EVID, "source 0.25.0:qiskit/quantum_info/__init__.py (OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer exports)"],
    "OneQubitEulerDecomposer, TwoQubitBasisDecomposer and XXDecomposer are no longer exported from qiskit.quantum_info. At 0.25.0 they are; at 1.0.1 they are exported from qiskit.synthesis only.",
    "class_removal", "reference",
    [T("qiskit.quantum_info.OneQubitEulerDecomposer"), T("qiskit.quantum_info.TwoQubitBasisDecomposer"), T("qiskit.quantum_info.XXDecomposer")],
    adapt="Before: from qiskit.quantum_info import TwoQubitBasisDecomposer / After: from qiskit.synthesis import TwoQubitBasisDecomposer.",
    flag=False))

bcs.append(bc(23,
    [N10 + "psutil-dependancy-removed-bf5366f516d92378.yaml", EVID],
    "The qiskit.tools package is removed at 1.0.1. The parallel helpers moved to qiskit.utils.parallel (parallel_map, get_platform_parallel_default); the jupyter, monitor and events subpackages are gone.",
    "alias_removal", "import",
    [T("qiskit.tools")],
    adapt="Before: from qiskit.tools.parallel import parallel_map / After: from qiskit.utils.parallel import parallel_map (the 1.0 psutil note also says parallel_map gains num_processes).",
    flag=True,
    req="The jupyter, monitor (job_monitor, backend_monitor, backend_overview) and events APIs have no in-clone replacement."))

bcs.append(bc(24,
    [EVID, "source 0.25.0:qiskit/test/mock; 1.0.1 qiskit/providers/fake_provider/__init__.py"],
    "The qiskit.test package (its mock backends) is removed at 1.0.1. The fake backends now live in qiskit.providers.fake_provider.",
    "alias_removal", "import",
    [T("qiskit.test")],
    adapt="Use qiskit.providers.fake_provider. The 1.0.1 docstring of that package shows GenericBackendV2 as the V2 simulated backend and lists the remaining V1 fake backends.",
    flag=True,
    req="Which 1.0.1 fake backend replaces a given qiskit.test mock is not mapped in the clone."))

bcs.append(bc(25,
    [EVID, "snapshot work/scratch/diff/removed.txt (class entries under qiskit.providers.fake_provider.*)"],
    f"The named fake backend classes are removed from qiskit.providers.fake_provider ({len(fake_names)} classes, for example FakeAlmaden, FakeBelem, FakeProvider, FakeBackendV2LegacyQubitProps, FakeQasmSimulator). At 1.0.1 these names are not defined anywhere in qiskit/. The V1 base classes FakeBackend, FakeQasmBackend and FakePulseBackend and FakeBackendV2 remain.",
    "class_removal", "reference",
    fake_targets,
    adapt="Use GenericBackendV2 (exported at 1.0.1) for simulated V2 backends, or the remaining V1 fakes listed in fake_provider/__init__.py.",
    flag=True,
    req="The clone has no per-backend migration; the replacement depends on what each fake backend was used for."))

bcs.append(bc(26,
    [EVID, "source 0.25.0:qiskit/qasm/*.py, qiskit/converters/ast_to_dag.py; 1.0.1 qiskit/qasm has no .py files"],
    "The OpenQASM 2 parser package qiskit.qasm (Qasm, QasmParser, QasmLexer, the qiskit.qasm.node tree, the pygments lexer) and qiskit.converters.ast_to_dag are removed. At 1.0.1 qiskit/qasm contains only library data files.",
    "alias_removal", "reference",
    [T("qiskit.qasm"), T("qiskit.converters.ast_to_dag")],
    adapt="Parsing: qiskit.qasm2.loads / qiskit.qasm2.load (1.0.1, qiskit/qasm2/__init__.py) and qiskit.qasm3.loads (qiskit/qasm3/__init__.py) replace the parsers. The qiskit.qasm node tree has no replacement.",
    flag=True,
    req="The node tree and ast_to_dag have no in-clone one-to-one replacement."))

bcs.append(bc(27,
    [N10 + "remove-qiskit-algorithms-a43541fe24b72208.yaml", EVID],
    "The qiskit.algorithms module is removed (deprecated in 0.44 per the note). Its primitive-based algorithms moved to the standalone qiskit_algorithms package.",
    "alias_removal", "import",
    [T("qiskit.algorithms")],
    adapt="Before: from qiskit.algorithms import VQE / After: from qiskit_algorithms import VQE (qiskit-community/qiskit-algorithms). Name-by-name mapping is not in the clone.",
    flag=True,
    req="qiskit_algorithms is an external package. The clone cannot confirm which names it exports."))

bcs.append(bc(28,
    ["source 0.25.0:qiskit/opflow/__init__.py (deprecated since 0.24.0, migration link https://qisk.it/opflow_migration)", EVID],
    "The qiskit.opflow package is removed. It was deprecated as of 0.24.0 and at 1.0.1 qiskit/opflow is gone.",
    "alias_removal", "import",
    [T("qiskit.opflow")],
    adapt="No in-clone migration. The 0.25.0 deprecation text points to https://qisk.it/opflow_migration, which redirects to a migration page that could not be retrieved while building this list.",
    flag=True,
    req="The opflow migration guide was not fetched (redirect chain ended in a 404 at the time of the attempt). Each opflow use needs its replacement from the guide."))

bcs.append(bc(29,
    [N10 + "remove-qiskit-algorithms-a43541fe24b72208.yaml", N45 + "deprecate-algorithm-utils-6cdc5856015a7e65.yaml", EVID],
    "The algorithm utilities qiskit.utils.algorithm_globals and qiskit.utils.validation are removed. The 0.45 note deprecated them and says they belong to qiskit_algorithms.utils now.",
    "alias_removal", "import",
    [T("qiskit.utils.algorithm_globals"), T("qiskit.utils.validation")],
    adapt="Before: from qiskit.utils.validation import validate_min / After: from qiskit_algorithms.utils import validate_min (the note: 'import the relevant utilities in algorithm_globals and validation from qiskit_algorithms.utils'). Legacy functionality was not migrated.",
    flag=False))

bcs.append(bc(30,
    [EVID, "source 0.25.0 vs 1.0.1: qiskit/utils/{quantum_instance,run_circuits,backend_utils,mitigation,measurement_error_mitigation,entangler_map,arithmetic,name_unnamed_args,circuit_utils}.py"],
    "The qiskit.utils legacy modules are removed: quantum_instance (QuantumInstance), run_circuits, backend_utils, mitigation, measurement_error_mitigation, entangler_map, arithmetic, name_unnamed_args and circuit_utils. Each is absent at 1.0.1 and present at 0.25.0.",
    "alias_removal", "import",
    [T(f"qiskit.utils.{m}") for m in ["quantum_instance", "run_circuits", "backend_utils", "mitigation", "measurement_error_mitigation", "entangler_map", "arithmetic", "name_unnamed_args", "circuit_utils"]],
    adapt="No migration in the clone. QuantumInstance and run_circuits were used with the legacy algorithm stack; the primitives (Sampler/Estimator) are the 1.0 route, which the clone does not map for these helpers.",
    flag=True,
    req="No in-clone replacement for these helpers."))

bcs.append(bc(31,
    [N45 + "remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml", N45 + "remove_depreciated_0.15_code-ee5c7d343e310888.yaml", EVID],
    "The qiskit.scheduler.utils module is removed. Its functions moved to qiskit.pulse.utils.format_meas_map and qiskit.pulse.macros.measure / measure_all (the note gives the mapping).",
    "alias_removal", "import",
    [T("qiskit.scheduler.utils")],
    adapt="Before: from qiskit.scheduler.utils import measure_all / After: from qiskit.pulse.macros import measure_all.",
    flag=False))

bcs.append(bc(32,
    [N45 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", EVID],
    "qiskit.qobj.Qobj is removed (deprecated in 0.33 per the note). Use QasmQobj or PulseQobj.",
    "class_removal", "reference",
    [T("qiskit.qobj.Qobj")],
    adapt="Before: Qobj(...) / After: QasmQobj(...) or PulseQobj(...), according to the payload.",
    flag=False))

bcs.append(bc(33,
    [N45 + "removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", N45 + "remove_depreciated_0.15_code-ee5c7d343e310888.yaml", "source 0.25.0:qiskit/__init__.py; 1.0.1:qiskit/__init__.py (no __qiskit_version__, no QiskitVersion)", EVID],
    "qiskit.__qiskit_version__ and qiskit.version.QiskitVersion are removed. At 0.25.0 __qiskit_version__ is a QiskitVersion instance; at 1.0.1 neither exists. The 0.45 note says the version table no longer includes qiskit-terra (the project is now Qiskit).",
    "alias_removal", "reference",
    [T("qiskit.__qiskit_version__"), T("qiskit.version.QiskitVersion")],
    adapt="Before: qiskit.__qiskit_version__['qiskit-terra'] / After: qiskit.__version__ (defined at 1.0.1 in qiskit/__init__.py).",
    flag=True,
    req="The dictionary keys of the old QiskitVersion object have no one-to-one mapping in the clone."))

bcs.append(bc(34,
    [N45 + "remove_depreciated_0.15_code-ee5c7d343e310888.yaml", EVID],
    "The rho argument is removed from plot_bloch_multivector, plot_state_city, plot_state_hinton, plot_state_paulivec and plot_state_qsphere. In all five it is keyword-only at 0.25.0 and absent at 1.0.1; the note says it was replaced by state.",
    "optional_param_removal", "call",
    [T("qiskit.visualization.plot_bloch_multivector"), T("qiskit.visualization.plot_state_city"), T("qiskit.visualization.plot_state_hinton"),
     T("qiskit.visualization.plot_state_paulivec"), T("qiskit.visualization.plot_state_qsphere"),
     T(f"{DRAW}.plot_bloch_multivector"), T(f"{DRAW}.plot_state_city"), T(f"{DRAW}.plot_state_hinton"),
     T(f"{DRAW}.plot_state_paulivec"), T(f"{DRAW}.plot_state_qsphere")],
    argf={"keywords": ["rho"]},
    adapt="Before: plot_state_city(rho=rho) / After: plot_state_city(state=rho) (the note: 'That argument was replaced by state').",
    flag=False))

bcs.append(bc(35,
    [N45 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", N45 + "removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", EVID],
    "The constructor arguments qregs, cregs, layout and global_phase are removed from qiskit.visualization.circuit.latex.QCircuitImage (deprecated in 0.20 per the note). At 1.0.1 the class still exists, without those arguments.",
    "optional_param_removal", "call",
    [T("qiskit.visualization.circuit.latex.QCircuitImage", "__init__")],
    adapt="Drop the four arguments from the call. The note gives no replacement.",
    flag=True,
    req="The four arguments had no replacement in the note; any value they carried must be handled by the client owner."))

bcs.append(bc(36,
    [N10 + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", EVID],
    "Legacy circuit-in-pulse helpers are removed from qiskit.pulse.builder and from the qiskit.pulse package re-exports: x, cx, u1, u2, u3, call_gate, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings and circuit_scheduler_settings. All are defined at 0.25.0 and absent at 1.0.1 (the 0.25.0 qiskit/pulse/__init__.py re-exports the first nine).",
    "method_removal", "reference",
    [T(f"qiskit.pulse.{n}") for n in ["x", "cx", "u1", "u2", "u3", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]]
    + [T(f"qiskit.pulse.builder.{n}") for n in ["x", "cx", "u1", "u2", "u3", "call_gate", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]],
    adapt="Build the schedule from a scheduled circuit: Before: with pulse.build(backend) as s: pulse.x(0) (or a circuit-in-pulse call) / After: sched = schedule(transpile(qc, backend), backend); with pulse.build(backend) as s: pulse.call(sched). For direct gate calibrations: backend.defaults().instruction_schedule_map.get('x', (0,)) or backend.target['x'][(0,)].calibration (the note's examples).",
    flag=False))

bcs.append(bc(37,
    [N10 + "remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", EVID],
    "pulse.build no longer accepts default_transpiler_settings and default_circuit_scheduler_settings. At 0.25.0 build(...) takes both; at 1.0.1 it does not.",
    "optional_param_removal", "call",
    [T("qiskit.pulse.build"), T("qiskit.pulse.builder.build")],
    adapt="Remove the two arguments and transpile/schedule the circuit before entering the pulse context (see the note's example).",
    flag=True,
    req="The note gives the migration example but not a per-call rewrite; the client's transpile options have to be moved by its owner."))

bcs.append(bc(38,
    [N10 + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", EVID],
    "ScheduleBlock.scoped_parameters is removed (it was a property at 0.25.0 and is absent at 1.0.1). The note says it returned Parameter objects that did not assign correctly.",
    "field_removal", "read",
    [T("qiskit.pulse.ScheduleBlock", "scoped_parameters", True), T("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters", True)],
    adapt="Before: block.scoped_parameters / After: block.parameters, plus iteration over block.references and each subroutine's .parameters (the note's guidance).",
    flag=False))

bcs.append(bc(39,
    [N10 + "remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", EVID],
    "ScheduleBlock.search_parameters(regex) is removed. It exists at 0.25.0 (qiskit/pulse/schedule.py) and is absent at 1.0.1, and the note says use ScheduleBlock.parameters instead.",
    "method_removal", "call",
    [T("qiskit.pulse.ScheduleBlock", "search_parameters", True), T("qiskit.pulse.schedule.ScheduleBlock", "search_parameters", True)],
    adapt="Before: block.search_parameters('amp') / After: [p for p in block.parameters if re.search('amp', p.name)]. The regex semantics are the client's to reproduce.",
    flag=True,
    req="The note names parameters as the replacement but does not give a regex equivalent; the mapping is the client's decision."))

bcs.append(bc(40,
    [N45 + "change-mpl-default-55c19d84713f276c.yaml", "source 1.0.1 qiskit/circuit/quantumcircuit.py:draw(style=None) and qiskit/visualization/circuit/circuit_visualization.py docstring: default style 'iqp'", EVID],
    "The default style of the matplotlib circuit drawer changes to 'iqp' (previously 'iqx'). The 0.45 note says the old default is available as the 'clifford' style. At 1.0.1 the draw() docstring names 'iqp' as the default.",
    "default_value_change", "call",
    [T(QCM, "draw")],
    argf={"omits": [{"name": "style", "position": 3}]},
    adapt="To keep the old look: Before: qc.draw('mpl') / After: qc.draw('mpl', style='clifford') (the note: 'The old default is available as the clifford style'). Set style explicitly to silence the change either way.",
    flag=False))

bcs.append(bc(41,
    [N45 + "deprecate-unroller-2081d35d6d83e7e9.yaml", EVID],
    "Gate.control() builds its ControlledGate definition differently from 0.25.0 (the note says it no longer uses the Unroller). The definition is unitary-equivalent but not necessarily identical.",
    None, "call",
    [T("qiskit.circuit.Gate", "control")],
    adapt="No code change required for unitary-equivalence. Code that compares or serializes the .definition of a controlled gate must not assume the old text; the note says a previous release saved with qpy.dump can be used to get the exact old definition.",
    flag=True,
    req="The clone does not show whether the client compares definitions."))

bcs.append(bc(42,
    [N45 + "unitary-u-not-u3-0a32c2d968f7890e.yaml", EVID],
    "The definition of UnitaryGate for single-qubit unitaries is now expressed with UGate instead of U3Gate (0.45 note).",
    None, "reference",
    [T("qiskit.circuit.library.UnitaryGate"), T("qiskit.circuit.library.generalized_gates.unitary.UnitaryGate")],
    adapt="No code change required. Code that inspects the .definition of a single-qubit UnitaryGate and expects a U3Gate must be updated.",
    flag=True,
    req="The clone does not show whether the client inspects the definition."))

bcs.append(bc(43,
    [N45 + "dag-deprecate-none-args-e6ef868148da275d.yaml", "source 1.0.1 qiskit/dagcircuit/dagcircuit.py: apply_operation_back/front call tuple(qargs) and tuple(cargs) with no None handling", EVID],
    "DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs or cargs. The 0.45 note deprecated None (it is not in the typing docs); at 1.0.1 the body does tuple(qargs), which fails on None.",
    None, "call",
    [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", True), T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", True),
     T("qiskit.dagcircuit.dagcircuit.DAGCircuit", "apply_operation_back", True), T("qiskit.dagcircuit.dagcircuit.DAGCircuit", "apply_operation_front", True)],
    adapt="Before: dag.apply_operation_back(op, None, None) / After: dag.apply_operation_back(op, (), ()) (the note: 'simply pass () rather than None').",
    flag=False))

bcs.append(bc(44,
    [N45 + "singletons-83782de8bd062cbc.yaml", "source 1.0.1 qiskit/circuit/singleton.py (__setattr__ raises TypeError 'This ... object is immutable')", EVID],
    f"The {len(gate_names)} standard gates built on SingletonGate/SingletonControlledGate are immutable instances at 1.0.1. Setting label, condition, duration, unit (and ctrl_state on controlled gates) after construction raises TypeError. The 0.45 note lists the affected gates; shared instances mean the same object may appear in several circuits.",
    None, "write",
    gate_targets,
    adapt="Before: g = XGate(); g.label = 'x' / After: g = XGate(label='x') (label, duration and unit are accepted as constructor keywords). To change an existing instance: m = g.to_mutable(); m.label = 'x'. For condition use g.c_if(...) (the note's advice).",
    flag=False))

bcs.append(bc(45,
    [N45 + "removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", EVID],
    "CouplingMap.subgraph is removed (deprecated in 0.20 per the note; the note names reduce() as the replacement). At 0.25.0 it is defined in qiskit/transpiler/coupling.py; at 1.0.1 it is absent.",
    "method_removal", "call",
    [T("qiskit.transpiler.CouplingMap", "subgraph", True), T("qiskit.transpiler.coupling.CouplingMap", "subgraph", True)],
    adapt="Before: cmap.subgraph(nodes) / After: cmap.reduce(nodes) (the note's replacement).",
    flag=False))

bcs.append(bc(46,
    [N45 + "removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", "source 1.0.1 qiskit/synthesis/evolution/suzuki_trotter.py: 'if order % 2 == 1' raises ValueError", EVID],
    "SuzukiTrotter now raises ValueError for odd orders. The 0.45 note changed this from a deprecation warning to an exception, since the formulae are only defined for even orders.",
    None, "call",
    [T("qiskit.synthesis.SuzukiTrotter", "__init__"), T("qiskit.synthesis.evolution.SuzukiTrotter", "__init__")],
    adapt="Use an even order: Before: SuzukiTrotter(order=3) / After: SuzukiTrotter(order=2) or the next even order.",
    flag=False))

bcs.append(bc(47,
    [N45 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", "source 1.0.1 qiskit/transpiler/instruction_durations.py: get(qubits: int | list[int])", EVID],
    "InstructionDurations.get no longer accepts Qubit objects (or a list of them) as the qubits argument; integer indices are required. The 0.45 note says this was deprecated in 0.33.",
    None, "call",
    [T("qiskit.transpiler.InstructionDurations", "get", True), T("qiskit.transpiler.instruction_durations.InstructionDurations", "get", True)],
    adapt="Before: durations.get('x', [qc.qubits[0]]) / After: durations.get('x', [qc.find_bit(qc.qubits[0]).index]) or simply durations.get('x', [0]).",
    flag=False))

bcs.append(bc(48,
    [N45 + "remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", EVID],
    "PulseBackendConfiguration.control no longer accepts the channel argument (deprecated in 0.33 per the note); it takes qubits only.",
    "optional_param_removal", "call",
    [T("qiskit.providers.models.PulseBackendConfiguration", "control"), T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control")],
    adapt="Before: config.control(channel=ch) / After: config.control(qubits=qubits) (the note: 'Instead use the qubits argument').",
    flag=False))

bcs.append(bc(49,
    [N45 + "remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", N45 + "remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml", EVID],
    "RZXCalibrationBuilder no longer accepts qubit_channel_mapping (deprecated in 0.39 per the 0.45 note). At 0.25.0 it is accepted; at 1.0.1 it is not.",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"), T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder", "__init__")],
    adapt="Drop the qubit_channel_mapping argument. The note gives no replacement.",
    flag=True,
    req="The clone gives no replacement for qubit_channel_mapping; the client owner must decide what the mapping encoded."))

bcs.append(bc(50,
    [EVID, "source 0.25.0:qiskit/transpiler/passes/__init__.py (LinearFunctionsSynthesis export); 1.0.1 has LinearFunctionsToPermutations only"],
    "LinearFunctionsSynthesis is removed from qiskit.transpiler.passes and from qiskit/transpiler/passes/synthesis at 1.0.1. The clone has no release note for this removal.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.LinearFunctionsSynthesis"), T("qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis")],
    adapt="No migration in the clone. The 1.0.1 package exports LinearFunctionsToPermutations from the same module, and the high-level-synthesis plugin key 'linear' is listed in high_level_synthesis.py; neither is confirmed as the replacement.",
    flag=True,
    req="No release note or migration guide for this removal in the clone; the replacement is not confirmed."))

bcs.append(bc(51,
    [N25 + "deprecate-get_vf2_call_limit-826e0f9212fb27b9.yaml", "source 0.25.0:qiskit/transpiler/preset_passmanagers/common.py:552 (@deprecate_func since 0.25.0)", EVID],
    "get_vf2_call_limit is removed from qiskit.transpiler.preset_passmanagers.common. It was deprecated since 0.25.0 in favour of get_vf2_limits, which returns (call_limit, max_trials).",
    "method_removal", "reference",
    [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
    adapt="Before: call_limit = get_vf2_call_limit(optimization_level, ...) / After: call_limit, max_trials = get_vf2_limits(optimization_level, ...) (its deprecation message names this function).",
    flag=True,
    req="get_vf2_limits returns a tuple. Callers that used the int result must unpack it."))

bcs.append(bc(52,
    [N45 + "keep-initial-resets-a5f75cb16c8edb57.yaml", "source 0.25.0:qiskit/transpiler/preset_passmanagers/level3.py:214 vs 1.0.1 (RemoveResetInZeroState absent from level3.py)", EVID],
    "The preset pass managers no longer include RemoveResetInZeroState at optimization level 3. At 0.25.0 level3.py appends it to the init stage; at 1.0.1 level3.py no longer references it, and generate_pre_op_passmanager adds it only when remove_reset_in_zero=True. transpile output for circuits that start with resets changes as a result.",
    None, "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile")],
    adapt="To keep the old behaviour: remove the leading resets explicitly or run a pass manager that includes RemoveResetInZeroState.",
    flag=True,
    req="Affects only transpile output; the locator cannot tell whether a given circuit starts with resets, so every transpile call is a candidate."))

bcs.append(bc(53,
    [N25 + "qpy-layout-927ab34f2b47f4aa.yaml", "source 0.25.0 qiskit/qpy/common.py: QPY_VERSION = 9; 1.0.1: QPY_VERSION = 11", EVID],
    "The QPY format written by qiskit.qpy.dump moves from version 9 (0.25.0) to version 11 (1.0.1). Files written by 1.0.1 are not readable by older releases. The 0.25 note that describes version 8 predates the old tag and is not a change in range.",
    None, "environment", adapt=ENV_ADAPT, flag=False))

bcs.append(bc(54,
    [N45 + "rust-1.64-add4a4a8e5ce9786.yaml", N10 + "bump-msrv-f1449061b057cac5.yaml"],
    "Building Qiskit from source needs a Rust toolchain of at least 1.70 at 1.0 (raised from 1.61, then 1.64 in the 0.45 note).",
    None, "environment", adapt=ENV_ADAPT, flag=False))

bcs.append(bc(55,
    [N10 + "platform-support-f7f693aaf5dec044.yaml", N10 + "symengine_1-c907ed541eeb9a02.yaml"],
    "symengine is a hard requirement on all platforms at 1.0 (minimum >= 0.11). Platforms without pre-compiled symengine packages (i686 Linux, 32-bit Windows, s390x Linux) must build it from source. The 32-bit platforms drop to Tier 3 on Python < 3.10, and the minimum macOS version for binary wheels is 10.12.",
    None, "environment", adapt=ENV_ADAPT, flag=False))

bcs.append(bc(56,
    [N10 + "add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"],
    "Qiskit 1.0 requires rustworkx 0.14.0 or later.",
    None, "environment", adapt=ENV_ADAPT, flag=False))

bcs.append(bc(57,
    [N10 + "psutil-dependancy-removed-bf5366f516d92378.yaml"],
    "The psutil dependency is removed. parallel_map, transpile and PassManager.run choose their process count differently, so behaviour under parallelism can change. The new num_processes argument, the QISKIT_NUM_PROCS environment variable and the num_processes config field control it.",
    None, "environment", adapt=ENV_ADAPT, flag=False))

bcs.append(bc(58,
    [N45 + "update-gate-map-visualizations-6ea907a0502fdc1a.yaml"],
    "plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout now require the external graphviz package to be installed.",
    None, "environment", adapt=ENV_ADAPT, flag=False))

bcs.append(bc(59,
    [N45 + "remove-toqm-optional-extra-90e974b64ec4a3bd.yaml", N45 + "remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"],
    "The optional pip extras 'toqm' and 'bip-mapper' are removed. Install the plugins directly (qiskit-toqm, qiskit-bip-mapper).",
    None, "environment", adapt=ENV_ADAPT, flag=False))

bcs.append(bc(60,
    [N45 + "default-reserved-plugin-name-3825c2000a579e38.yaml"],
    "The plugin name 'default' is reserved for the init, layout, optimization and scheduling stages. A client plugin registered under that name for one of these stages now conflicts with the built-in default method.",
    None, "environment", adapt=ENV_ADAPT, flag=False))

out = os.path.join(WORK, "bc_final_list.json")
with open(out, "w") as f:
    json.dump({"breaking_changes": bcs}, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(f"wrote {out}: {len(bcs)} breaking changes")
