"""Builds work/bc_final_list.json from the source-verified BC drafts (Stage 1 scratch)."""
import json
import os
import sys

WORK = sys.argv[1]
OLD, NEW = "0.25.0", "1.0.2"
OLD_SHA, NEW_SHA = "fa0491b87736f5244c0e604df71cfcd91683aa43", "30a22e483f458cca1943341af624ffeb02aca9d2"

QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
INSTR = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"]


def tgt(fqn, member=None, **kw):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        # every member may be reached through an untraced receiver; the precision pass decides per pattern
        t["uncertain"] = True
    t.update(kw)
    return t


def members(classes, names):
    return [tgt(c, m) for c in classes for m in names]


def funcs(names):
    return [tgt(n) for n in names]


def read_names(fname):
    with open(os.path.join(WORK, fname), encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip()]


bcs = []


def add(desc, refs, bc_type, ctype, targets, adaptation, require=None, arg_filters=None):
    bc = {
        "Id": len(bcs),
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": {"type": ctype},
        "Adaptation_method": adaptation,
        "RequireInfoFlag": require is not None,
        "RequireInfo": require or "",
    }
    if targets is not None:
        bc["Changed_object"]["targets"] = targets
    if arg_filters is not None:
        bc["Changed_object"]["argFilters"] = arg_filters
    bcs.append(bc)


# ---- Removed modules, aliases and top-level names -------------------------
add(
    "qiskit.algorithms was removed in 1.0 (deprecated in 0.45). Its primitive-based algorithms moved "
    f"to the standalone qiskit_algorithms package. Present at {OLD} (qiskit/algorithms/__init__.py), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml ({NEW})",
     f"{OLD}:docs/migration_guides/algorithms_migration.rst"],
    None, "reference", [tgt("qiskit.algorithms")],
    "from qiskit.algorithms import X  ->  from qiskit_algorithms import X (primitive-based algorithms; "
    "same class names per the release note). Legacy QuantumInstance-based algorithms have no verified replacement.",
    "qiskit_algorithms is not in the library clone: the per-class mapping and replacement signatures were not "
    "verified against source; the package move rests on the release note only.")

add(
    f"qiskit.opflow was removed in 1.0 (deprecated in 0.44). Present at {OLD} (qiskit/opflow), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml ({NEW})",
     f"{OLD}:docs/migration_guides/opflow_migration.rst"],
    None, "reference", [tgt("qiskit.opflow")],
    "PauliSumOp(SparsePauliOp(['IZI','IXX'], coeffs=[0.39,0.5]))  ->  SparsePauliOp(['IZI','IXX'], coeffs=[0.39,0.5]); "
    "Clifford(qc).to_operator()  ->  Operator(qc) (examples from opflow_migration.rst at 0.25.0).",
    "The guide maps only some opflow classes; opflow.gradients, evolutions and state functions have no verified mapping here.")

add(
    f"qiskit.utils.QuantumInstance was removed in 1.0 (deprecated in 0.44). Present at {OLD} "
    f"(qiskit/utils/quantum_instance.py, exported from qiskit/utils/__init__.py), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml ({NEW})",
     f"{OLD}:qiskit/utils/quantum_instance.py:127", f"{OLD}:docs/migration_guides/qi_migration.rst"],
    "class_removal", "reference",
    [tgt("qiskit.utils.QuantumInstance"), tgt("qiskit.utils.quantum_instance.QuantumInstance")],
    "QuantumInstance(backend).execute(circuit) for sampling -> Sampler().run(circuit, shots=N).result() "
    "(qiskit.primitives); expectation values -> Estimator().run(circuits, observables). Per qi_migration.rst.",
    "The replacement returns SamplerResult (quasi_dists) and EstimatorResult, not the QuantumInstance Result; "
    "callers that read Result.get_counts() must be rewritten.")

add(
    f"Legacy execution helpers were removed in 1.0: qiskit.utils.backend_utils, measurement_error_mitigation and "
    f"run_circuits (present at {OLD}, absent at {NEW}).",
    [f"releasenotes/notes/1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml ({NEW})"],
    None, "reference",
    [tgt("qiskit.utils.backend_utils"), tgt("qiskit.utils.measurement_error_mitigation"), tgt("qiskit.utils.run_circuits")],
    "Use qiskit.primitives Sampler/Estimator (qi_migration.rst at 0.25.0); mitigation is not provided by Qiskit core.",
    "No per-function replacement mapping is stated in the sources for these helpers.")

add(
    f"Algorithm utilities were removed from qiskit.utils in 1.0 (deprecated in 0.45/0.46): arithmetic, "
    f"circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals. Present at {OLD}, absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-algorithm-utils-707648b69af439dc.yaml ({NEW})",
     f"releasenotes/notes/0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml ({NEW})"],
    None, "reference",
    [tgt("qiskit.utils.arithmetic"), tgt("qiskit.utils.circuit_utils"), tgt("qiskit.utils.entangler_map"),
     tgt("qiskit.utils.name_unnamed_args"), tgt("qiskit.utils.validation"), tgt("qiskit.utils.algorithm_globals")],
    "from qiskit.utils import algorithm_globals / validation  ->  from qiskit_algorithms.utils import ... (external package, per the release note).",
    "The replacement package is not in the clone; its names were not verified against source.")

add(
    f"qiskit.execute (qiskit.execute_function.execute) was removed in 1.0. Present at {OLD} "
    f"(qiskit/__init__.py exports it; qiskit/execute_function.py:41), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-execute-699e9aca1662c174.yaml ({NEW})",
     f"{OLD}:qiskit/__init__.py:87"],
    "method_removal", "reference",
    [tgt("qiskit.execute"), tgt("qiskit.execute_function.execute")],
    "job = execute(circuit, backend)  ->  new_circuit = transpile(circuit, backend); job = backend.run(new_circuit) "
    "(note example; the same note suggests BackendSampler for primitives).")

add(
    f"qiskit.BasicAer and the qiskit.providers.basicaer package were removed in 1.0 (deprecated in 0.46). "
    f"Present at {OLD} (qiskit/__init__.py:81), absent at {NEW}; qiskit.providers.basic_provider replaces it.",
    [f"releasenotes/notes/1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml ({NEW})",
     f"{OLD}:qiskit/__init__.py:81"],
    "alias_removal", "reference",
    [tgt("qiskit.BasicAer"), tgt("qiskit.providers.basicaer")],
    "from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator')  ->  "
    "from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator'). "
    "statevector_simulator -> Statevector(qc); unitary_simulator -> Operator(qc).data.")

add(
    f"qiskit.Aer (the qiskit-aer namespace alias) was removed in 1.0 (deprecated in 0.46). Present at {OLD} "
    f"(qiskit/__init__.py:189), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml ({NEW})", f"{OLD}:qiskit/__init__.py:189"],
    "alias_removal", "reference", [tgt("qiskit.Aer")],
    "from qiskit import Aer  ->  from qiskit_aer import Aer (drop-in replacement per the release note).",
    "qiskit_aer is an external package not in the clone; the drop-in claim is from the release note only.")

add(
    f"qiskit.IBMQ (the qiskit-ibmq-provider alias) was removed in 1.0 (deprecated in 0.40). Present at {OLD} "
    f"(qiskit/__init__.py:190), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-ibmq-4bb57a04991da9af.yaml ({NEW})", f"{OLD}:qiskit/__init__.py:190"],
    "alias_removal", "reference", [tgt("qiskit.IBMQ")],
    "from qiskit import IBMQ  ->  from qiskit_ibm_provider import IBMProvider (per the linked migration guide).",
    "The replacement package (qiskit-ibm-provider) and its migration guide are external; not verified here.")

add(
    f"The qiskit.test package is no longer public and was removed in 1.0; qiskit.test.mock (which re-exported "
    f"fake backends) is gone too. Present at {OLD} (qiskit/test/mock), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml ({NEW})",
     f"releasenotes/notes/1.0/remove-ibmq-4bb57a04991da9af.yaml ({NEW})", f"{OLD}:qiskit/test/mock/__init__.py"],
    None, "reference", [tgt("qiskit.test"), tgt("qiskit.test.mock")],
    "from qiskit.test.mock import X  ->  from qiskit.providers.fake_provider import X for classes that remain; removed "
    "fake backends -> see the fake_provider BC. qiskit.test helpers have no replacement: keep them in your own test harness.",
    "Replacement for removed fake backends is external (qiskit_ibm_runtime) or GenericBackendV2; see fake_provider BC.")

add(
    f"The qiskit.tools package was removed in 1.0, except that parallel_map moved to qiskit.utils. Present at {OLD} "
    f"(qiskit/tools/parallel.py:105), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-tools-2d13fc5ec1f45336.yaml ({NEW})", f"{OLD}:qiskit/tools/parallel.py:105"],
    None, "reference", [tgt("qiskit.tools")],
    "from qiskit.tools import parallel_map  ->  from qiskit.utils import parallel_map (verified exported at 1.0.2). "
    "qiskit.tools.visualization -> qiskit.visualization; qiskit.tools.jupyter/monitor/events have no in-repo replacement.",
    None)

add(
    f"The qiskit.extensions module was removed in 1.0 (deprecated in 0.45/0.46). UnitaryGate, Initialize, "
    f"DiagonalGate, Isometry, UCGate etc. moved to qiskit.circuit.library; SingleQubitUnitary, Snapshot and "
    f"ExtensionError were removed. Present at {OLD} (qiskit/extensions/__init__.py), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-extensions-ce520ba419c93c58.yaml ({NEW})",
     f"releasenotes/notes/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml ({NEW})", f"{OLD}:qiskit/extensions/__init__.py:26"],
    None, "reference", [tgt("qiskit.extensions")],
    "from qiskit.extensions import UnitaryGate  ->  from qiskit.circuit.library import UnitaryGate "
    "(class present at 1.0.2 circuit/library/generalized_gates/unitary.py:43).",
    "Snapshot has no in-repo replacement (Aer save instructions are external); SingleQubitUnitary -> UnitaryGate per the note.")

# ---- QuantumCircuit members ----------------------------------------------
add(
    "The duplicate QuantumCircuit gate methods cnot, toffoli, fredkin, mct and i were removed in 1.0 (deprecated in 0.45). "
    f"Present at {OLD} (qiskit/circuit/quantumcircuit.py), absent at {NEW}.",
    [f"releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml ({NEW})",
     f"releasenotes/notes/1.0/remove-extensions-ce520ba419c93c58.yaml ({NEW})",
     f"releasenotes/notes/0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml ({NEW})"],
    "method_removal", "reference",
    members(QC, ["cnot", "toffoli", "fredkin", "mct", "i"]),
    "qc.cnot(c, t) -> qc.cx(c, t); qc.toffoli -> qc.ccx; qc.fredkin -> qc.cswap; qc.mct -> qc.mcx; qc.i -> qc.id.",
    None)

add(
    "Circuit methods that extensions attached to QuantumCircuit were removed in 1.0: snapshot, squ, diagonal, hamiltonian, "
    f"iso, isometry, uc, ucrx, ucry, ucrz. Present at {OLD} as QuantumCircuit.<name> = ... attachments in qiskit/extensions "
    f"(e.g. qiskit/extensions/quantum_initializer/squ.py:204), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-extensions-ce520ba419c93c58.yaml ({NEW})",
     f"releasenotes/notes/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml ({NEW})"],
    "method_removal", "reference",
    members(QC, ["snapshot", "squ", "diagonal", "hamiltonian", "iso", "isometry", "uc", "ucrx", "ucry", "ucrz"]),
    "The note says these can be done by appending the matching instruction from qiskit.circuit.library, e.g. "
    "qc.append(UCRXGate(...), qargs). snapshot -> Aer save instructions (external).",
    "Constructor arguments of the replacement instructions were not compared with the removed methods; snapshot has no "
    "in-repo replacement.")

add(
    f"QuantumCircuit.bind_parameters was removed in 1.0 (deprecated in 0.45). Present at {OLD}, absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-bind-parameters-13da38072c28a881.yaml ({NEW})",
     f"releasenotes/notes/0.45/deprecate-bind-parameters-283c94069e8a9142.yaml ({NEW})"],
    "method_removal", "reference", members(QC, ["bind_parameters"]),
    "qc.bind_parameters(values) -> qc.assign_parameters(values) (drop-in per the release note; assign_parameters present at 1.0.2).",
    None)

add(
    "QuantumCircuit.qasm() and Instruction.qasm() were removed in 1.0 (deprecated in 0.45). "
    f"Present at {OLD} (quantumcircuit.py, instruction.py), absent at {NEW}.",
    [f"releasenotes/notes/1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml ({NEW})",
     f"releasenotes/notes/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml ({NEW})"],
    "method_removal", "reference", members(QC, ["qasm"]) + members(INSTR, ["qasm"]),
    "qc.qasm() -> qiskit.qasm2.dumps(qc) (qasm2 present at 1.0.2 with dumps). Instruction.qasm() has no stated replacement.",
    "Instruction.qasm() has no documented replacement; export the enclosing circuit with qasm2.dumps instead.")

add(
    f"QuantumCircuit.header and QuantumCircuit.extension_lib class attributes were removed in 1.0 (deprecated in 0.45). "
    f"Present at {OLD} (quantumcircuit.py:217-218), absent at {NEW}.",
    [f"releasenotes/notes/0.45/qasm2-new-api-4e1e4803d6a5a175.yaml ({NEW})",
     f"releasenotes/notes/1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml ({NEW})", f"{OLD}:qiskit/circuit/quantumcircuit.py:217"],
    "field_removal", "read", members(QC, ["header", "extension_lib"]),
    "No alternative: these were internal OpenQASM 2 details; delete reads of them.", None)

add(
    f"Register.name_format was removed in 1.0 (deprecated in 0.40). Present at {OLD} (qiskit/circuit/register.py:56), absent at {NEW}. "
    "There is no restriction on register names any more.",
    [f"releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml ({NEW})", f"{OLD}:qiskit/circuit/register.py:56"],
    "field_removal", "read",
    [tgt("qiskit.circuit.register.Register", "name_format"),
     tgt("qiskit.circuit.quantumregister.QuantumRegister", "name_format"),
     tgt("qiskit.circuit.classicalregister.ClassicalRegister", "name_format")],
    "No replacement: register names are no longer restricted; delete uses of name_format.", None)

add(
    f"Bit.register and Bit.index properties were removed in 1.0 (deprecated in 0.25). Present at {OLD} "
    f"(qiskit/circuit/bit.py:72 and 94), absent at {NEW}; bits no longer know their register or index.",
    [f"releasenotes/notes/1.0/fixes_10744-83e5f33f5db74a22.yaml ({NEW})", f"{OLD}:qiskit/circuit/bit.py:72"],
    "field_removal", "read",
    [tgt("qiskit.circuit.bit.Bit", "register"), tgt("qiskit.circuit.bit.Bit", "index"),
     tgt("qiskit.circuit.quantumregister.Qubit", "register"), tgt("qiskit.circuit.quantumregister.Qubit", "index"),
     tgt("qiskit.circuit.classicalregister.Clbit", "register"), tgt("qiskit.circuit.classicalregister.Clbit", "index")],
    "qubit.index / qubit.register -> qc.find_bit(qubit).index and qc.find_bit(qubit).registers (QuantumCircuit.find_bit, present at 1.0.2).",
    "register and index are generic names: the locator matches only receivers it traces to a Bit class, so untraced "
    "uses such as circuit.qubits[i].index are not located and must be checked in Stage 2.")

# ---- Transpiler and synthesis --------------------------------------------
add(
    f"Target's deprecated keyword alias aquire_alignment was removed in 1.0 (deprecate_arg since 0.23). Present at {OLD} "
    f"(qiskit/transpiler/target.py:245), absent at {NEW}; the keyword acquire_alignment remains.",
    [f"releasenotes/notes/1.0/deprecate_aquire_alignment-28f64480ed838328.yaml ({NEW})", f"{OLD}:qiskit/transpiler/target.py:245"],
    "optional_param_removal", "call",
    [tgt("qiskit.transpiler.Target", "__init__"), tgt("qiskit.transpiler.target.Target", "__init__")],
    "Target(aquire_alignment=n) -> Target(acquire_alignment=n).",
    None, arg_filters={"keywords": ["aquire_alignment"]})

add(
    f"CouplingMap.subgraph was removed in 1.0 (deprecated in 0.20). Present at {OLD} (qiskit/transpiler/coupling.py:134), absent at {NEW}.",
    [f"releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml ({NEW})", f"releasenotes/notes/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml ({NEW})", f"{OLD}:qiskit/transpiler/coupling.py:134"],
    "method_removal", "reference",
    [tgt("qiskit.transpiler.CouplingMap", "subgraph"), tgt("qiskit.transpiler.coupling.CouplingMap", "subgraph")],
    "cm.subgraph(nodes) -> cm.reduce(nodes) (note).",
    "reduce() relabels the nodes 0..n-1 and checks connectivity (coupling.py:254); subgraph kept the original labels. "
    "The result numbering differs, so callers must be checked.")

add(
    f"PassManager.passes() was removed in 1.0 (deprecated in 0.46). Present at {OLD} (qiskit/transpiler/passmanager.py:322, 526), absent at {NEW}.",
    [f"releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml ({NEW})", f"{OLD}:qiskit/transpiler/passmanager.py:322"],
    "method_removal", "reference",
    [tgt("qiskit.transpiler.PassManager", "passes"), tgt("qiskit.transpiler.passmanager.PassManager", "passes"),
     tgt("qiskit.transpiler.passmanager.StagedPassManager", "passes")],
    "pm.passes() -> pm.to_flow_controller().tasks (to_flow_controller at 1.0.2 passmanager.py:399; tasks at flow_controllers.py:40).",
    "tasks is a tuple of Task objects, not a list of dicts keyed by pass name; code that reads the dict keys must be rewritten.")

add(
    f"PassManager.append and PassManager.replace lost the max_iteration argument and the **flow_controller_conditions "
    f"keywords (condition=, do_while=) in 1.0. Present at {OLD} (passmanager.py:52-57 and 84-90), absent at {NEW} "
    f"(append(passes) at 99; replace(index, passes) at 113).",
    [f"releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml ({NEW})", f"{OLD}:qiskit/transpiler/passmanager.py:52"],
    "optional_param_removal", "call",
    [tgt("qiskit.transpiler.PassManager", "append"), tgt("qiskit.transpiler.PassManager", "replace"),
     tgt("qiskit.transpiler.passmanager.PassManager", "append"), tgt("qiskit.transpiler.passmanager.PassManager", "replace")],
    "pm.append(p, condition=c, do_while=d)  ->  pm.append(ConditionalController(DoWhileController(p, do_while=d), condition=c)) "
    "with the controllers from qiskit.passmanager (note example).",
    "No argFilter: max_iteration can be given positionally or by keyword and the flow-controller keywords are open-ended, "
    "so every append/replace call is matched; Stage 2 must check which keywords are passed.")

add(
    f"CXDirection and CheckCXDirection were removed in 0.45/1.0 (deprecated in 0.37). Present at {OLD} "
    f"(passes/utils/cx_direction.py:19, check_cx_direction.py:19), absent at {NEW}.",
    [f"releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml ({NEW})", f"{OLD}:qiskit/transpiler/passes/utils/cx_direction.py:19"],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.CXDirection"), tgt("qiskit.transpiler.passes.CheckCXDirection"),
     tgt("qiskit.transpiler.passes.utils.cx_direction.CXDirection"),
     tgt("qiskit.transpiler.passes.utils.check_cx_direction.CheckCXDirection")],
    "CXDirection(...) -> GateDirection(...); CheckCXDirection -> CheckGateDirection (both exported at 1.0.2).",
    "Constructor arguments of GateDirection/CheckGateDirection were not compared with the removed classes.")

add(
    f"BIPMapping was removed in 0.45 (deprecated in 0.43) and moved to the external qiskit-bip-mapper plugin. Present at "
    f"{OLD} (routing/bip_mapping.py:34), absent at {NEW}.",
    [f"releasenotes/notes/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml ({NEW})", f"{OLD}:qiskit/transpiler/passes/routing/bip_mapping.py:34"],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.BIPMapping"), tgt("qiskit.transpiler.passes.routing.bip_mapping.BIPMapping")],
    "Use the external qiskit-bip-mapper plugin via transpile(routing_method='bip_mapper') per the release note's repository link.",
    "The plugin is external to the clone; its routing_method name and behaviour were not verified here.")

add(
    f"Unroller was removed in 1.0 (deprecated in 0.45). Present at {OLD} (passes/basis/unroller.py:22), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-deprecated-unroller-4693330708c681e0.yaml ({NEW})",
     f"releasenotes/notes/0.45/deprecate-unroller-2081d35d6d83e7e9.yaml ({NEW})", f"{OLD}:qiskit/transpiler/passes/basis/unroller.py:22"],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.Unroller"), tgt("qiskit.transpiler.passes.basis.unroller.Unroller")],
    "Unroller(basis_gates)  ->  PassManager([UnrollCustomDefinitions(eqlib, basis_gates), BasisTranslator(eqlib, basis_gates)]) "
    "with eqlib = qiskit.circuit.library.standard_gates.equivalence_library.StandardEquivalenceLibrary (note example).",
    None)

add(
    f"NoiseAdaptiveLayout and CrosstalkAdaptiveSchedule were removed in 1.0 (deprecated in 0.46), together with the "
    f"'noise_adaptive' layout plugin. Present at {OLD}, absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-old-noise-passes-7e157023a04f5f16.yaml ({NEW})",
     f"{OLD}:qiskit/transpiler/passes/layout/noise_adaptive_layout.py:25", f"{OLD}:qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py:50"],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.NoiseAdaptiveLayout"), tgt("qiskit.transpiler.passes.layout.noise_adaptive_layout.NoiseAdaptiveLayout"),
     tgt("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"),
     tgt("qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule.CrosstalkAdaptiveSchedule")],
    "NoiseAdaptiveLayout -> VF2Layout / VF2PostLayout (note; these select layouts from backend properties). "
    "CrosstalkAdaptiveSchedule has no stated replacement (it relied on custom BackendProperties fields no backend sets).",
    "VF2 is not a behaviour-equivalent substitute for NoiseAdaptiveLayout, and CrosstalkAdaptiveSchedule has no verified replacement.")

add(
    f"LinearFunctionsSynthesis was removed in 1.0 (deprecated in 0.40); it was a thin wrapper around HighLevelSynthesis. "
    f"Present at {OLD} (passes/synthesis/linear_functions_synthesis.py:24), absent at {NEW}: the file remains but no class.",
    [f"releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml ({NEW})", f"{OLD}:qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py:24"],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.LinearFunctionsSynthesis"),
     tgt("qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis")],
    "LinearFunctionsSynthesis -> HighLevelSynthesis (note). Pass-level usage differs and must be checked.",
    "HighLevelSynthesis is used through a different pass interface; the mapping of the old arguments was not compared.")

add(
    f"The qiskit.transpiler.synthesis module was removed in 1.0 (deprecated in 0.46). Present at {OLD}, absent at {NEW}: "
    "graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; aqc -> qiskit.synthesis.unitary.aqc.",
    [f"releasenotes/notes/1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml ({NEW})"],
    None, "reference", [tgt("qiskit.transpiler.synthesis")],
    "graysynth(...) -> synth_cnot_phase_aam(...); cnot_synth(...) -> synth_cnot_count_full_pmh(...) "
    "(both present at 1.0.2 qiskit/synthesis); aqc -> qiskit.synthesis.unitary.aqc.",
    "The replacement signatures were not compared with the old functions; check arguments in Stage 2.")

add(
    f"The qiskit.quantum_info.synthesis module was removed in 1.0 (deprecated in 0.46). Its classes moved to qiskit.synthesis; "
    f"decompose_clifford, decompose_cnotdihedral and cnot_rxx_decompose were removed. Present at {OLD}, absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml ({NEW})",
     f"releasenotes/notes/1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml ({NEW})"],
    None, "reference", [tgt("qiskit.quantum_info.synthesis")],
    "OneQubitEulerDecomposer -> qiskit.synthesis.OneQubitEulerDecomposer; TwoQubitBasisDecomposer, XXDecomposer, "
    "two_qubit_cnot_decompose -> qiskit.synthesis (exported at 1.0.2); decompose_clifford -> synth_clifford_full; "
    "decompose_cnotdihedral -> synth_cnotdihedral_full.",
    "cnot_rxx_decompose has no stated replacement.")

add(
    "The import paths qiskit.transpiler.passes.scheduling.calibration_creators and ...scheduling.rzx_templates were removed "
    f"in 1.0. Present at {OLD}, absent at {NEW}.",
    [f"releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml ({NEW})"],
    "alias_removal", "reference",
    [tgt("qiskit.transpiler.passes.scheduling.calibration_creators"), tgt("qiskit.transpiler.passes.scheduling.rzx_templates")],
    "from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder  ->  "
    "from qiskit.transpiler.passes import RZXCalibrationBuilder (exported at 1.0.2); rzx_templates likewise.",
    None)

add(
    f"The legacy OpenQASM 2 parser (qiskit.qasm, Python module with Qasm class) was removed in 1.0. Present at {OLD} "
    f"(qiskit/qasm/qasm.py:20), absent at {NEW}, where qiskit/qasm holds only .inc library files.",
    [f"releasenotes/notes/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml ({NEW})", f"{OLD}:qiskit/qasm/qasm.py:20"],
    "class_removal", "reference", [tgt("qiskit.qasm.Qasm"), tgt("qiskit.qasm.qasm.Qasm")],
    "Qasm parsing -> qiskit.qasm2.loads / qiskit.qasm2.load (qasm2 module at 1.0.2, faster and more correct per the note).",
    "The qasm2 parser may accept or reject different inputs than the removed one; the note does not list differences.")

add(
    f"qiskit.converters.ast_to_dag was removed in 1.0 (deprecated in 0.46). Present at {OLD} "
    f"(qiskit/converters/ast_to_dag.py), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml ({NEW})", f"{OLD}:qiskit/converters/ast_to_dag.py"],
    "method_removal", "reference", [tgt("qiskit.converters.ast_to_dag")],
    "ast_to_dag(ast) -> circuit_to_dag(QuantumCircuit.from_qasm_str(src)) (note).", None)

add(
    f"The qiskit.circuit.qpy_serialization module path was removed in 1.0 (deprecated in 0.40). Present at {OLD}, absent at {NEW}.",
    [f"releasenotes/notes/1.0/rollup-removals-ce8326ea90c0ad99.yaml ({NEW})"],
    "alias_removal", "reference", [tgt("qiskit.circuit.qpy_serialization")],
    "from qiskit.circuit.qpy_serialization import dump, load  ->  from qiskit.qpy import dump, load.", None)

add(
    f"The qiskit.visualization.qcstyle module path was removed in 1.0 (deprecated in 0.39). Present at {OLD} "
    f"(qiskit/visualization/qcstyle.py), absent at {NEW}.",
    [f"releasenotes/notes/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml ({NEW})"],
    "alias_removal", "reference", [tgt("qiskit.visualization.qcstyle")],
    "from qiskit.visualization.qcstyle import ...  ->  from qiskit.visualization.circuit.qcstyle import ... (present at 1.0.2).", None)

add(
    f"Int1, Int2, classical_function and BooleanExpression were lazily re-exported from qiskit.circuit at {OLD} "
    f"(qiskit/circuit/__init__.py:389-392, via qiskit.circuit.classicalfunction) and are not exported at {NEW}.",
    [f"releasenotes/notes/1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml ({NEW})"],
    "alias_removal", "reference",
    [tgt("qiskit.circuit.Int1"), tgt("qiskit.circuit.Int2"), tgt("qiskit.circuit.BooleanExpression"), tgt("qiskit.circuit.classical_function")],
    "from qiskit.circuit import Int1, BooleanExpression, classical_function  ->  from qiskit.circuit.classicalfunction import ... "
    "(requires the tweedledum package, per the note).", None)

add(
    f"qiskit.pulse.library.ParametricPulse and all its subclasses were removed in 1.0 (deprecated in 0.39). Present at {OLD} "
    f"(pulse/library/parametric_pulses.py:54), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml ({NEW})", f"{OLD}:qiskit/pulse/library/parametric_pulses.py:54"],
    "class_removal", "reference",
    [tgt("qiskit.pulse.ParametricPulse"), tgt("qiskit.pulse.library.ParametricPulse"),
     tgt("qiskit.pulse.library.parametric_pulses.ParametricPulse")],
    "Subclass or isinstance checks on ParametricPulse -> qiskit.pulse.SymbolicPulse (note).",
    "Only the note names SymbolicPulse as the replacement; per-pulse mappings and isinstance behaviour were not verified.")

add(
    f"The discrete pulse library (qiskit.pulse.library.discrete) was removed in 1.0 (deprecated in 0.46). Present at {OLD} "
    f"(pulse/library/discrete.py), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml ({NEW})", f"{OLD}:qiskit/pulse/library/discrete.py"],
    None, "reference", [tgt("qiskit.pulse.library.discrete")],
    "Use the SymbolicPulse counterpart of each removed pulse (note). The 0.46 release notes that list them are not in the clone.",
    "The per-pulse SymbolicPulse mapping is not in the clone and was not verified.")

add(
    f"qiskit.pulse.instructions.Call was removed in 1.0 (deprecated in 0.45). Present at {OLD} (pulse/instructions/call.py:24), absent at {NEW}.",
    [f"releasenotes/notes/1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml ({NEW})", f"{OLD}:qiskit/pulse/instructions/call.py:24"],
    "class_removal", "reference",
    [tgt("qiskit.pulse.Call"), tgt("qiskit.pulse.instructions.Call"), tgt("qiskit.pulse.instructions.call.Call")],
    "No pulse instruction replacement is provided (note); remove the usage.", None)

add(
    "Legacy circuit/gate functions in qiskit.pulse.builder were removed in 1.0: call_gate, cx, u1, u2, u3, x, "
    "transpiler_settings, active_transpiler_settings, circuit_scheduler_settings, active_circuit_scheduler_settings. "
    f"Present at {OLD} (pulse/builder.py:1200-2657), absent at {NEW}.",
    [f"releasenotes/notes/1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml ({NEW})", f"{OLD}:qiskit/pulse/builder.py:2605"],
    "method_removal", "reference",
    funcs(["qiskit.pulse.builder." + n for n in ["call_gate", "cx", "u1", "u2", "u3", "x", "transpiler_settings",
                                                  "active_transpiler_settings", "circuit_scheduler_settings",
                                                  "active_circuit_scheduler_settings"]]),
    "with pulse.build(backend): pulse.call(gate_circuit) -> sched = schedule(transpile(qc, backend), backend); "
    "with pulse.build(backend) as s: pulse.call(sched) (note example).",
    None)

add(
    f"ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0. Present at {OLD} "
    f"(pulse/schedule.py:1228, 1626), absent at {NEW}; ScheduleBlock.parameters is now a property.",
    [f"releasenotes/notes/1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml ({NEW})", f"{OLD}:qiskit/pulse/schedule.py:1228"],
    "method_removal", "reference",
    [tgt("qiskit.pulse.ScheduleBlock", "scoped_parameters"), tgt("qiskit.pulse.ScheduleBlock", "search_parameters"),
     tgt("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters"), tgt("qiskit.pulse.schedule.ScheduleBlock", "search_parameters")],
    "Use ScheduleBlock.parameters (a property returning a set) and iterate ScheduleBlock.references to see which subroutine uses a parameter (note; references present at 1.0.2 schedule.py:1180).",
    "parameters is a property that returns a set, not a method returning Parameter objects per subroutine; per-caller rewrite needed.")

# ---- Primitives ----------------------------------------------------------
add(
    f"PrimitiveJob now inherits BasePrimitiveJob instead of JobV1 (1.0). Present at {OLD} (primitives/primitive_job.py:27: "
    f"class PrimitiveJob(JobV1)), changed at {NEW} (primitive_job.py:25).",
    [f"releasenotes/notes/1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml ({NEW})", f"{OLD}:qiskit/primitives/primitive_job.py:27"],
    "base_class_removal", "subclass",
    [tgt("qiskit.primitives.primitive_job.PrimitiveJob")],
    "isinstance(job, JobV1) or subclasses relying on JobV1 members -> BasePrimitiveJob (abstract base at 1.0.2 primitives/base/base_primitive_job.py:26).",
    "Which JobV1 members client code depends on is not known from the library; each subclass must be checked.")

add(
    f"PrimitiveJob.submit and PrimitiveJob.wait_for_final_state were removed in 1.0 (deprecated in 0.46). Present at {OLD} "
    f"(primitives/primitive_job.py:44 submit), absent at {NEW}.",
    [f"releasenotes/notes/1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml ({NEW})", f"{OLD}:qiskit/primitives/primitive_job.py:44"],
    "method_removal", "reference",
    [tgt("qiskit.primitives.primitive_job.PrimitiveJob", "submit"),
     tgt("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state")],
    "Use job.result() and job.status() from BasePrimitiveJob (present at 1.0.2 base_primitive_job.py:44 and :49).",
    "The note says these were not intended to be public; wait_for_final_state has no documented equivalent, so its use needs a per-call rewrite.")

# ---- Qobj, quantum_info and pulse visualization --------------------------
add(
    f"qiskit.qobj.Qobj was removed in 1.0 (deprecated in 0.33/0.45). Present at {OLD} (qiskit/qobj/__init__.py:81), absent at {NEW}.",
    [f"releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml ({NEW})", f"{OLD}:qiskit/qobj/__init__.py:81"],
    "class_removal", "reference", [tgt("qiskit.qobj.Qobj")],
    "Qobj -> QasmQobj or PulseQobj (both present at 1.0.2 qiskit/qobj/qasm_qobj.py:543 and pulse_qobj.py:542).", None)

add(
    f"PauliTable, StabilizerTable, random_pauli_table and random_stabilizer_table were removed in 0.45 (deprecated in 0.43/0.39). "
    f"Present at {OLD} (quantum_info/operators/symplectic/), absent at {NEW}.",
    [f"releasenotes/notes/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml ({NEW})",
     f"releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml ({NEW})", f"{OLD}:qiskit/quantum_info/operators/symplectic/random.py:91"],
    "class_removal", "reference",
    [tgt("qiskit.quantum_info.PauliTable"), tgt("qiskit.quantum_info.StabilizerTable"),
     tgt("qiskit.quantum_info.operators.symplectic.pauli_table.PauliTable"),
     tgt("qiskit.quantum_info.operators.symplectic.stabilizer_table.StabilizerTable"),
     tgt("qiskit.quantum_info.operators.symplectic.random.random_pauli_table"),
     tgt("qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table")],
    "PauliTable / StabilizerTable -> PauliList; random_pauli_table -> random_pauli_list (note; random_pauli_list present at 1.0.2 - verify in Stage 2 if used).",
    "StabilizerTable has no direct PauliList equivalent; the note gives only the PauliList route.")

add(
    f"Pauli.__init__ lost its x, z and label arguments in 0.45 (deprecated in 0.17). Present at {OLD} "
    f"(quantum_info/operators/symplectic/pauli.py: __init__(data, x=None, *, z=None, label=None)); absent at {NEW} (__init__(data)).",
    [f"releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml ({NEW})", f"{OLD}:qiskit/quantum_info/operators/symplectic/pauli.py"],
    "optional_param_removal", "call",
    [tgt("qiskit.quantum_info.Pauli", "__init__"), tgt("qiskit.quantum_info.operators.symplectic.pauli.Pauli", "__init__")],
    "Pauli(z, x) -> Pauli((z, x)); Pauli(label='XYZ') -> Pauli('XYZ') (note).",
    "No argFilter: x (positional) and z/label (keyword) cannot be expressed as one condition, so every Pauli(...) construction is matched.")

add(
    f"The module qiskit.quantum_info.operators.pauli was removed in 0.45 (deprecated in 0.21). Present at {OLD}, absent at {NEW}.",
    [f"releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml ({NEW})", f"{OLD}:qiskit/quantum_info/operators/pauli.py"],
    "alias_removal", "import", [tgt("qiskit.quantum_info.operators.pauli")],
    "from qiskit.quantum_info.operators.pauli import Pauli  ->  from qiskit.quantum_info import Pauli.", None)

add(
    f"qiskit.quantum_info.pauli_basis lost its pauli_list argument in 0.45 (deprecated in 0.39). Present at {OLD} "
    f"(pauli_utils.py:28: pauli_basis(num_qubits, weight=False, pauli_list=None)), absent at {NEW} (pauli_utils.py:21).",
    [f"releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml ({NEW})", f"{OLD}:qiskit/quantum_info/operators/symplectic/pauli_utils.py:28"],
    "optional_param_removal", "call", [tgt("qiskit.quantum_info.pauli_basis")],
    "No replacement is stated: drop the pauli_list argument and filter the returned PauliList instead.",
    "The note gives no replacement and no mapping for pauli_list; the caller's intent must be checked.")

add(
    "The rho keyword of plot_state_hinton, plot_state_city, plot_state_paulivec, plot_state_qsphere and plot_bloch_multivector "
    f"was removed in 0.45 (it was an alias of state). Present at {OLD} (state_visualization.py:41, 263, 375, 627, 806), absent at {NEW}.",
    [f"releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml ({NEW})",
     f"{OLD}:qiskit/visualization/state_visualization.py:41"],
    "optional_param_removal", "call",
    [tgt("qiskit.visualization.plot_state_hinton"), tgt("qiskit.visualization.plot_state_city"),
     tgt("qiskit.visualization.plot_state_paulivec"), tgt("qiskit.visualization.plot_state_qsphere"),
     tgt("qiskit.visualization.plot_bloch_multivector"),
     tgt("qiskit.visualization.state_visualization.plot_state_hinton"),
     tgt("qiskit.visualization.state_visualization.plot_state_city"),
     tgt("qiskit.visualization.state_visualization.plot_state_paulivec"),
     tgt("qiskit.visualization.state_visualization.plot_state_qsphere"),
     tgt("qiskit.visualization.state_visualization.plot_bloch_multivector")],
    "plot_state_city(rho=rho) -> plot_state_city(state=rho) (state is the first parameter at both tags).",
    None, arg_filters={"keywords": ["rho"]})

add(
    f"RZXCalibrationBuilder's deprecated qubit_channel_mapping argument was removed in 1.0 (deprecate_arg since 0.22). "
    f"Present at {OLD} (passes/calibration/rzx_builder.py:68-72), absent at {NEW}.",
    [f"releasenotes/notes/0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml ({NEW})", f"{OLD}:qiskit/transpiler/passes/calibration/rzx_builder.py:68"],
    "optional_param_removal", "call",
    [tgt("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"),
     tgt("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder", "__init__")],
    "RZXCalibrationBuilder(..., qubit_channel_mapping=m) -> drop the keyword.",
    None, arg_filters={"keywords": ["qubit_channel_mapping"]})

add(
    f"PulseBackendConfiguration.control lost its channel argument in 0.45 (deprecated in 0.33). Present at {OLD} "
    f"(providers/models/backendconfiguration.py:842: control(qubits=None, channel=None)), absent at {NEW} (control(qubits=None)).",
    [f"releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml ({NEW})", f"{OLD}:qiskit/providers/models/backendconfiguration.py:842"],
    "optional_param_removal", "call",
    [tgt("qiskit.providers.models.PulseBackendConfiguration", "control"),
     tgt("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control")],
    "control(qubits, channel=c) -> control(qubits).", None, arg_filters={"keywords": ["channel"]})

add(
    f"The default of approximation_degree in generate_preset_pass_manager changed from None to 1.0 (1.0). "
    f"{OLD} signature: approximation_degree=None (preset_passmanagers/__init__.py:84); {NEW}: approximation_degree=1.0 (line 87). "
    "Callers that omit it no longer get the implicit approximation.",
    [f"releasenotes/notes/1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml ({NEW})",
     f"{OLD}:qiskit/transpiler/preset_passmanagers/__init__.py:84"],
    "default_value_change", "call",
    [tgt("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "Pass approximation_degree explicitly when the old implicit approximation is wanted; otherwise pass 1.0 to match the new default.",
    "The old None semantics were not traced through the pass managers, so the behaviour that the old default selected is unverified.",
    arg_filters={"omits": [{"name": "approximation_degree", "position": 14}]})

add(
    "The default matplotlib circuit style changed to 'iqp' (1.0; the 0.45 release warned of the change). The "
    f"{OLD} docstring says the 'default' style is used when no style is set (circuit_visualization.py:102); {NEW} says "
    "'iqp' (default) (circuit_visualization.py:101).",
    [f"releasenotes/notes/1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml ({NEW})",
     f"releasenotes/notes/0.45/change-mpl-default-55c19d84713f276c.yaml ({NEW})",
     f"{OLD}:qiskit/visualization/circuit/circuit_visualization.py:102"],
    "default_value_change", "call",
    [tgt("qiskit.QuantumCircuit", "draw"), tgt("qiskit.circuit.QuantumCircuit", "draw"),
     tgt("qiskit.circuit.quantumcircuit.QuantumCircuit", "draw"),
     tgt("qiskit.visualization.circuit_drawer"),
     tgt("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "qc.draw('mpl') / circuit_drawer(qc, output='mpl') -> pass style='clifford' to keep the old look (note) or style='iqp' to adopt it explicitly.",
    "The change only affects matplotlib output; the pattern cannot condition on output='mpl', so Stage 2 must check the output argument.",
    arg_filters={"omits": [{"name": "style", "position": 3}]})

add(
    "Setting label, duration or unit on an immutable singleton instruction raises TypeError (1.0). Standard gates such as XGate, "
    "HGate are singletons; Measure and Reset are immutable unless label/duration/unit are passed at construction (note). "
    f"At {NEW}, SingletonInstruction.__setattr__ raises (qiskit/circuit/singleton.py:311); at {OLD} there were no singletons.",
    [f"releasenotes/notes/0.45/singletons-83782de8bd062cbc.yaml ({NEW})", f"releasenotes/notes/1.0/singletonize-instructions-78723f68cd0ac03f.yaml ({NEW})",
     f"{NEW}:qiskit/circuit/singleton.py:311"],
    None, "write",
    [tgt("qiskit.circuit.Instruction", "label"), tgt("qiskit.circuit.Instruction", "duration"),
     tgt("qiskit.circuit.Instruction", "unit")],
    "gate.label = 'a' -> build the gate with the keyword (XGate(label='a')) or call gate.to_mutable() first and assign to that (note).",
    "The writes apply to singleton standard gates whose receivers are not traced to the Instruction class; Stage 2 must check gate receivers manually.")

# ---- Misc. removals of deprecated functions and attributes ---------------
add(
    f"get_vf2_call_limit was removed in 1.0 (deprecated in 0.25). Present at {OLD} (preset_passmanagers/common.py:552), absent at {NEW}.",
    [f"releasenotes/notes/1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml ({NEW})", f"{OLD}:qiskit/transpiler/preset_passmanagers/common.py:552"],
    "method_removal", "reference", [tgt("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
    "get_vf2_call_limit(...) -> get_vf2_limits(...) (note; present at 1.0.2 common.py:614).",
    "get_vf2_limits returns a VF2Limits object, not Optional[int] as get_vf2_call_limit did; the callers' use of the return value must be checked.")

add(
    f"num_to_latex_ket and numbers_to_latex_terms were removed from qiskit.visualization.state_visualization in 1.0 "
    f"(present at {OLD}:1302 and 1321, absent at {NEW}).",
    [f"releasenotes/notes/1.0/fix_11143-d32a262538873a9d.yaml ({NEW})", f"{OLD}:qiskit/visualization/state_visualization.py:1302"],
    "method_removal", "reference",
    [tgt("qiskit.visualization.state_visualization.num_to_latex_ket"),
     tgt("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    "Use sympy nsimplify and latex (note).", "The note suggests sympy but gives no per-call mapping; check each call site.")

add(
    f"The to_dict methods of AlignmentKind, AlignEquispaced and AlignFunc were removed in 1.0 (deprecated in 0.21). Present at "
    f"{OLD} (pulse/transforms/alignments.py:49, 334, 420), absent at {NEW}.",
    [f"releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml ({NEW})", f"{OLD}:qiskit/pulse/transforms/alignments.py:49"],
    "method_removal", "reference",
    [tgt("qiskit.pulse.transforms.alignments.AlignmentKind", "to_dict"),
     tgt("qiskit.pulse.transforms.alignments.AlignEquispaced", "to_dict"),
     tgt("qiskit.pulse.transforms.alignments.AlignFunc", "to_dict")],
    "No replacement is stated in the release note.",
    "No replacement is documented; each caller must be rewritten by hand.")

add(
    f"qiskit.scheduler.utils was removed in 1.0 (deprecated in 0.20; the 0.45 release note confirms the move). Present at {OLD} "
    f"(qiskit/scheduler/utils.py), absent at {NEW}; qiskit.scheduler keeps schedule_circuit.",
    [f"releasenotes/notes/0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml ({NEW})",
     f"releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml ({NEW})", f"{OLD}:qiskit/scheduler/utils.py"],
    "alias_removal", "reference", [tgt("qiskit.scheduler.utils")],
    "from qiskit.scheduler.utils import format_meas_map, measure, measure_all  ->  format_meas_map from qiskit.pulse.utils, "
    "measure and measure_all from qiskit.pulse.macros (present at 1.0.2).", None)

add(
    f"FencedObject, RunningPassManager, FlowController and the legacy flow controllers in transpiler/runningpassmanager.py were "
    f"removed in 1.0 (deprecated in 0.46). Present at {OLD} (runningpassmanager.py:32, 255, 340, 348, 366; fencedobjs.py:18), absent at {NEW}.",
    [f"releasenotes/notes/1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml ({NEW})", f"{OLD}:qiskit/transpiler/runningpassmanager.py:32"],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.runningpassmanager.RunningPassManager"), tgt("qiskit.transpiler.runningpassmanager.FlowController"),
     tgt("qiskit.transpiler.runningpassmanager.FlowControllerLinear"), tgt("qiskit.transpiler.runningpassmanager.DoWhileController"),
     tgt("qiskit.transpiler.runningpassmanager.ConditionalController"), tgt("qiskit.transpiler.fencedobjs.FencedObject")],
    "Use the controllers in qiskit.passmanager (FlowControllerLinear, ConditionalController, DoWhileController; present at 1.0.2 passmanager/flow_controllers.py).",
    "Subclassing RunningPassManager is not recommended (note) and the pipeline API differs; subclasses must be rewritten.")

# ---- Environment and packaging -------------------------------------------
add(
    "symengine is now a hard requirement on every platform, at version >= 0.11. At "
    f"{OLD} it was conditional on platform with symengine>=0.9,<0.10 (requirements.txt); at {NEW} requirements.txt has symengine>=0.11.",
    [f"releasenotes/notes/1.0/symengine_1-c907ed541eeb9a02.yaml ({NEW})", f"releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml ({NEW})",
     f"{NEW}:requirements.txt", f"{OLD}:requirements.txt"],
    None, "environment", None,
    "Install symengine>=0.11 in the client environment; on i686/32-bit Windows/s390x build symengine from source (note).", None)

add(
    f"rustworkx minimum version raised to 0.14.0 at {NEW} (requirements.txt: rustworkx>=0.14.0; {OLD}: rustworkx>=0.13.0).",
    [f"releasenotes/notes/1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml ({NEW})", f"{NEW}:requirements.txt", f"{OLD}:requirements.txt"],
    None, "environment", None,
    "Require rustworkx>=0.14.0 in the client's dependency declarations.", None)

add(
    f"numpy is pinned below 2 at {NEW} (requirements.txt: numpy>=1.17,<2); {OLD} had numpy>=1.17 with no upper bound.",
    [f"releasenotes/notes/0.45/numpy-2-pin-f600328f24fab6dd.yaml ({NEW})", f"{NEW}:requirements.txt", f"{OLD}:requirements.txt"],
    None, "environment", None,
    "Client environments that use numpy 2.x must pin numpy<2 to install this qiskit release.", None)

add(
    f"psutil was removed as a dependency in 1.0 ({OLD} requirements.txt: psutil>=5; absent at {NEW}). parallel_map and "
    "transpile/PassManager.run now choose a different default process count (num_processes / QISKIT_NUM_PROCS).",
    [f"releasenotes/notes/1.0/psutil-dependancy-removed-bf5366f516d92378.yaml ({NEW})", f"{OLD}:requirements.txt"],
    None, "environment", None,
    "Clients that imported psutil only through qiskit must declare it themselves; set num_processes or QISKIT_NUM_PROCS to pin parallelism.", None)

add(
    f"The optional extras bip-mapper and toqm were removed from packaging in 0.45 (setup.py extras at {OLD}); pyproject.toml at "
    f"{NEW} lists only qasm3-import, visualization, crosstalk-pass and csp-layout-pass.",
    [f"releasenotes/notes/0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml ({NEW})",
     f"releasenotes/notes/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml ({NEW})", f"{OLD}:setup.py:89"],
    None, "environment", None,
    "pip install qiskit[bip-mapper] / qiskit[toqm] no longer exist: install qiskit-bip-mapper or qiskit-toqm directly.", None)

add(
    "plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout now need the graphviz program installed "
    f"(they call rustworkx graphviz_draw at {NEW}, gate_map.py:20). {OLD} gate_map.py did not use graphviz.",
    [f"releasenotes/notes/0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml ({NEW})", f"{NEW}:qiskit/visualization/gate_map.py:20"],
    None, "environment", None,
    "Install the graphviz system package in the client environment.", None)

add(
    "Platform support changed in 1.0: macOS minimum 10.12; 32-bit Linux and Windows on Python < 3.10 moved to Tier 3 (must build from source).",
    [f"releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml ({NEW})"],
    None, "environment", None,
    "Check the client's supported platforms against the release note.",
    "Platform support is documented in the release note and external docs; it is not encoded in the source tree and was not verified.")

# ---- Fake providers and backends (enumerated from the source) ------------
gone_fakes = read_names("gone_fake_classes.txt")
gone_fake_modules = ["backends", "fake_backend_v2", "fake_provider", "fake_job", "fake_qobj", "fake_qasm_simulator", "fake_mumbai_v2"]
add(
    f"The fake backend and provider classes were removed from qiskit.providers.fake_provider in 1.0 (deprecated in 0.46): "
    f"{len(gone_fakes)} classes present at {OLD} are absent at {NEW}, together with the modules backends, fake_backend_v2, "
    f"fake_provider, fake_job, fake_qobj, fake_qasm_simulator and fake_mumbai_v2. Classes that remain at {NEW} (Fake1Q, "
    "FakeBackend, FakeBackendV2, FakeOpenPulse2Q/3Q, FakePulseBackend, FakeQasmBackend, backends_v1 classes) are not included.",
    [f"releasenotes/notes/1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml ({NEW})",
     f"releasenotes/notes/1.0/remove-configfake-c009f3d28b4fa12b.yaml ({NEW})", f"{OLD}:qiskit/providers/fake_provider/backends",
     f"{NEW}:qiskit/providers/fake_provider/__init__.py"],
    "class_removal", "reference",
    [tgt(f"qiskit.providers.fake_provider.{name}") for name in gone_fakes] +
    [tgt(f"qiskit.providers.fake_provider.{m}") for m in gone_fake_modules],
    "from qiskit.providers.fake_provider import FakeSherbrooke  ->  from qiskit_ibm_runtime.fake_provider import FakeSherbrooke "
    "(qiskit-ibm-runtime, per the note). Generic test backends: GenericBackendV2(num_qubits=N) (present at 1.0.2).",
    "The replacement package (qiskit-ibm-runtime) is external and its fake backends were not verified; GenericBackendV2 produces different results from the removed fakes (per the note).")


out = os.path.join(WORK, "bc_final_list.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": bcs}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(f"wrote {len(bcs)} BCs to {out}")
