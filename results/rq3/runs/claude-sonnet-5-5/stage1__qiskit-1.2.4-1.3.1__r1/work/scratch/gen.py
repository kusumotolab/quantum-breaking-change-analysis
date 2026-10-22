import json
N="releasenotes/notes/1.3/"
def t(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=unc
    return d
bcs=[]
def add(desc,ref,bt,typ,targets,adapt,req=False,reqinfo="",argf=None,mod=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if argf: co["argFilters"]=argf
    if mod: co["moduleName"]=mod
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bt,"Changed_object":co,"Adaptation_method":adapt,"RequireInfo":reqinfo,"RequireInfoFlag":req})

add("Qiskit 1.3.0: qpy.dump now emits QPY format version 13 by default (QPY_VERSION 12 -> 13 in qiskit/qpy/common.py; dump's `version` default is common.QPY_VERSION). Payloads written without an explicit version can only be loaded by Qiskit 1.3.0 or later.",
 [N+"add-qpy-v13-3b22ae33045af6c1.yaml (upgrade_qpy)","qiskit/qpy/common.py @1.2.4 vs @1.3.1"],"default_value_change","call",
 [t("qiskit.qpy.dump"),t("qiskit.qpy.interface.dump")],
 "Before: qpy.dump(circuits, fptr)  After (when the payload must load in Qiskit < 1.3): qpy.dump(circuits, fptr, version=12)",
 argf={"omits":[{"name":"version","position":4}]})
add("Qiskit 1.3.0: QuantumVolume generates different unitary matrices and permutations for a given seed than 1.2 because a new internal random number generator is used. Same seed no longer reproduces the same circuit (signature of QuantumVolume.__init__ is unchanged).",
 [N+"add-qv-function-a8990e248d5e7e1a.yaml (upgrade_circuits)"],None,"call",
 [t("qiskit.circuit.library.QuantumVolume","__init__"),t("qiskit.circuit.library.quantum_volume.QuantumVolume","__init__")],
 "No code change restores old output. Per the release note: generate the circuit with Qiskit 1.2 (flatten=True), export with qpy.dump, and load it with qpy.load in 1.3.")
add("Qiskit 1.3.0: BackendSamplerV2 no longer clears circuit metadata before passing circuits to the wrapped BackendV2.run (1.3.1 passes clear_metadata=False to the internal circuit bit-array/preparation). Clients relying on cleared metadata see it on the circuits the backend receives.",
 [N+"backend-sampler-v2-level1-dc13af460cd38454.yaml (upgrade_primitives)","qiskit/primitives/backend_sampler_v2.py @1.3.1 (clear_metadata=False)"],None,"reference",
 [t("qiskit.primitives.BackendSamplerV2"),t("qiskit.primitives.backend_sampler_v2.BackendSamplerV2")],
 "Before: sampler.run([circuit])  After: circuit.metadata.clear(); sampler.run([circuit])  (only if the old clearing behaviour is needed)")
add("Qiskit 1.3.0: DAGCircuit was ported to Rust. DAGNode/DAGOpNode/DAGInNode/DAGOutNode objects returned from DAGCircuit methods are no longer shared references to the DAG's data: each call creates a new Python instance (equal by ==, not identical), so in-place mutation such as `node.op = new_op` no longer modifies the DAG.",
 [N+"dag-oxide-60b3d7219cb21703.yaml (upgrade_transpiler)","crates/circuit/src/dag_circuit.rs, dag_node.rs @1.3.1"],None,"write",
 [t("qiskit.dagcircuit.DAGOpNode","op",True),t("qiskit.dagcircuit.dagnode.DAGOpNode","op",True),
  t("qiskit.dagcircuit.DAGOpNode","qargs",True),t("qiskit.dagcircuit.dagnode.DAGOpNode","qargs",True),
  t("qiskit.dagcircuit.DAGOpNode","cargs",True),t("qiskit.dagcircuit.dagnode.DAGOpNode","cargs",True)],
 "Before: for node in dag.op_nodes(): node.op = new_op  After: for node in dag.op_nodes(): dag.substitute_node(node, new_op)  (or DAGCircuit.substitute_node_with_dag)")
add("Qiskit 1.3.0: DAGCircuit private Python attributes were removed in the Rust port: _multi_graph, _op_names, _qubit_indices, _clbit_indices, _vars_info, _vars_by_type, _key_cache, _global_phase, _calibrations. They exist in 1.2.4 dagcircuit.py and appear in neither dagcircuit.py nor dag_circuit.rs at 1.3.1. Clients (custom passes) reaching into them break.",
 ["qiskit/dagcircuit/dagcircuit.py @1.2.4 vs crates/circuit/src/dag_circuit.rs @1.3.1","releasenotes/notes/1.3/dag-oxide-60b3d7219cb21703.yaml"],"field_removal","reference",
 [t(f,m) for m in ["_multi_graph","_op_names","_qubit_indices","_clbit_indices","_vars_info","_vars_by_type","_key_cache","_global_phase","_calibrations"] for f in ["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]],
 "No official migration (private API). Use the public DAGCircuit API (e.g. dag.op_nodes(), dag.topological_op_nodes(), dag.find_bit(), dag.global_phase).",
 True,"No upstream migration for private attributes; the fix depends on how the client used them.")
add("Qiskit 1.3.0: DAGCircuit private helper methods removed in the Rust port: _add_var, _add_wire, _check_wires, _decrement_op, _increment_op, _is_wire_idle, _remove_idle_wire. Present in 1.2.4 dagcircuit.py, absent in 1.3.1 python and rust sources.",
 ["qiskit/dagcircuit/dagcircuit.py @1.2.4 vs @1.3.1, crates/circuit/src/dag_circuit.rs"],"method_removal","reference",
 [t(f,m) for m in ["_add_var","_add_wire","_check_wires","_decrement_op","_increment_op","_is_wire_idle","_remove_idle_wire"] for f in ["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"]],
 "No official migration (private API). Use the public DAGCircuit API (add_qubits/add_clbits/add_input_var/add_declared_var, remove_op_node, etc.).",
 True,"No upstream migration for private methods; the fix depends on how the client used them.")
add("Qiskit 1.3.0: transpile() now assumes qubits start in |0> (new parameter qubits_initially_zero=True, absent in 1.2.4), enabling optimisations in high-level synthesis that are wrong for circuits run on non-zero initial states. Behaviour of calls that do not pass it changes.",
 [N+"hls-with-ancillas-d6792b41dfcf4aac.yaml (upgrade_transpiler)","qiskit/compiler/transpiler.py @1.3.1 line 98"],None,"call",
 [t("qiskit.transpile"),t("qiskit.compiler.transpile"),t("qiskit.compiler.transpiler.transpile")],
 "Before: transpile(qc, ...)  After (if qubits may be non-zero initially): transpile(qc, ..., qubits_initially_zero=False)",
 argf={"omits":[{"name":"qubits_initially_zero","position":None}]})
add("Qiskit 1.3.0: PauliEvolutionGate, EvolvedOperatorAnsatz and PauliFeatureMap now diagonalise the Pauli-Y operator with sqrt(X) (SXGate/SXdgGate) instead of H S or RX(-pi/2); generated circuits (gates, decompositions) differ from 1.2.",
 [N+"pauli-evo-plugins-612850146c3f7d49.yaml (upgrade)"],None,"reference",
 [t("qiskit.circuit.library.PauliEvolutionGate"),t("qiskit.circuit.library.EvolvedOperatorAnsatz"),t("qiskit.circuit.library.PauliFeatureMap")],
 "Per the release note: build circuits with Qiskit 1.2 and export via qpy.dump, or write a custom TransformationPass that translates SX back to the desired basis-change gates. No code snippet is given upstream.",
 True,"Upstream gives no concrete Before/After code; fix depends on whether the client depends on the exact gate decomposition.")
add("Qiskit 1.3.0: private module qiskit.synthesis.two_qubit.weyl (functions transform_to_magic_basis, weyl_coordinates) was deleted (PR #13193). weyl_coordinates now exists only as a Rust function; transform_to_magic_basis has no replacement.",
 ["git commit 54fe09b21 (#13193)","qiskit/synthesis/two_qubit/weyl.py @1.2.4 (deleted @1.3.1)","crates/accelerate/src/two_qubit_decompose.rs @1.3.1 line 2416"],"alias_removal","reference",
 [t("qiskit.synthesis.two_qubit.weyl")],
 "Before: from qiskit.synthesis.two_qubit.weyl import weyl_coordinates  After: from qiskit._accelerate.two_qubit_decompose import weyl_coordinates  (private extension module, per PR #13193; transform_to_magic_basis has no replacement)")
add("Qiskit 1.3.0: modules qiskit.circuit.library.data_preparation.z_feature_map and zz_feature_map were renamed to _z_feature_map / _zz_feature_map. The old module paths no longer exist at 1.3.1 (no shim); ZFeatureMap and ZZFeatureMap remain importable from qiskit.circuit.library.data_preparation and qiskit.circuit.library.",
 ["git diff --name-status 1.2.4 1.3.1 (R091/R088)","qiskit/circuit/library/data_preparation/__init__.py @1.3.1"],"alias_removal","import",
 [t("qiskit.circuit.library.data_preparation.z_feature_map"),t("qiskit.circuit.library.data_preparation.zz_feature_map")],
 "Before: from qiskit.circuit.library.data_preparation.z_feature_map import ZFeatureMap  After: from qiskit.circuit.library import ZFeatureMap")
add("Qiskit 1.3.0: BasisTranslator internals moved to Rust. qiskit.transpiler.passes.basis.basis_translator no longer defines StopIfBasisRewritable, BasisSearchVisitor, _basis_search, _compose_transforms, _get_example_gates (none defined at 1.3.1). Imports of these names fail.",
 ["git commits f3bac5a04 (#13237), 4e573f36f (#12811)","qiskit/transpiler/passes/basis/basis_translator.py @1.2.4 vs @1.3.1"],"alias_removal","reference",
 [t("qiskit.transpiler.passes.basis.basis_translator."+n) for n in ["StopIfBasisRewritable","BasisSearchVisitor","_basis_search","_compose_transforms","_get_example_gates"]],
 "No official migration (internal helpers). Use BasisTranslator via PassManager; the search logic now lives in qiskit._accelerate.basis.",
 True,"Upstream gives no replacement for the removed internal helpers.")
add("Qiskit 1.3.0: minimum supported Python raised from 3.8 to 3.9 (requires-python >=3.8 -> >=3.9 in pyproject.toml).",
 [N+"py3.9-min-now-c9781484a0eb288e.yaml (upgrade)","pyproject.toml @1.2.4 vs @1.3.1"],None,"environment",None,
 "Run on Python >= 3.9.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
