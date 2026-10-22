import json, sys
bcs = []
RN = "releasenotes/notes/1.0/"
def T(fqn, member=None, uncertain=False):
    d = {"fqn": fqn, "member": member}
    if member is not None: d["uncertain"] = bool(uncertain)
    return d
def add(desc, ref, bc_type, ctype, targets=None, adapt="", flag=False, req="", filters=None, moduleName=None):
    co = {"type": ctype}
    if targets is not None: co["targets"] = targets
    if filters: co["argFilters"] = filters
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt, "RequireInfo": req, "RequireInfoFlag": flag})
def mods(*names): return [T(n) for n in names]
SRC = "source: present at tag 0.25.0, absent at tag 1.0.2 (git show/ls-tree)"

add("Qiskit 1.0.0 removes `qiskit.execute_function.execute` and the top-level `qiskit.execute` (deprecated in 0.46). Verified: qiskit/execute_function.py exists at 0.25.0 and is gone at 1.0.2; `from qiskit.execute_function import execute` is dropped from qiskit/__init__.py.",
    [RN+"remove-execute-699e9aca1662c174.yaml", SRC], "method_removal", "reference",
    mods("qiskit.execute", "qiskit.execute_function"),
    "Before: job = execute(circuit, backend, shots=1024)\nAfter: new_circuit = transpile(circuit, backend); job = backend.run(new_circuit, shots=1024)  (or BackendSampler(backend).run(circuit)). Source: remove-execute note.")
add("Qiskit 1.0.0 removes the `qiskit.Aer` lazy wrapper and the `qiskit.providers.aer` import hook. Verified: AerWrapper/Aer and the QiskitElementImport meta-path finder for `qiskit.providers.aer` are deleted from qiskit/__init__.py between the tags.",
    [RN+"remove-aer-hooks-1144714bbbdd0fe8.yaml", "qiskit/__init__.py diff 0.25.0..1.0.2"], "alias_removal", "reference",
    mods("qiskit.Aer", "qiskit.providers.aer"),
    "Before: from qiskit import Aer; backend = Aer.get_backend('aer_simulator')\nAfter: from qiskit_aer import Aer (drop-in), or from qiskit_aer import AerSimulator. `from qiskit.providers.aer import X` -> `from qiskit_aer import X`. Requires installing qiskit-aer separately.")
add("Qiskit 1.0.0 removes the `qiskit.IBMQ` alias (deprecated since 0.40). Verified: IBMQWrapper/IBMQ removed from qiskit/__init__.py.",
    [RN+"remove-ibmq-4bb57a04991da9af.yaml", "qiskit/__init__.py diff"], "alias_removal", "reference",
    mods("qiskit.IBMQ"),
    "Migrate to the qiskit-ibm-provider (or qiskit-ibm-runtime) package, per the migration guide linked in the note. The note gives no one-line replacement; it depends on how IBMQ was used.",
    True, "The note points to an external migration notebook (qiskit-ibmq-provider -> qiskit-ibm-provider) and was not fetched; the Before->After depends on the client's usage.")
add("Qiskit 1.0.0 removes `qiskit.BasicAer` and the `qiskit.providers.basicaer` module (deprecated in 0.46), replaced by `qiskit.providers.basic_provider` (BasicProvider, BasicSimulator, BasicProviderJob) and quantum_info Statevector/Operator. Verified: qiskit/providers/basicaer absent at 1.0.2; qiskit/providers/basic_provider present with the named classes.",
    [RN+"refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", SRC], "alias_removal", "reference",
    mods("qiskit.BasicAer", "qiskit.providers.basicaer"),
    "Before: backend = BasicAer.get_backend('qasm_simulator')\nAfter: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')  (or BasicSimulator()). statevector_simulator -> Statevector(qc); unitary_simulator -> Operator(qc).data. Source: migration table in the note.")
add("Qiskit 1.0.0 removes `qiskit.__qiskit_version__` and `qiskit.version.QiskitVersion`. Verified: removed from qiskit/__init__.py and qiskit/version.py.",
    [RN+"__qiskit_version__11305-bcf134513641462b.yaml"], "alias_removal", "reference",
    mods("qiskit.__qiskit_version__", "qiskit.version.QiskitVersion"),
    "Before: qiskit.__qiskit_version__['qiskit']\nAfter: qiskit.__version__")
add("Qiskit 1.0.0 removes the `qiskit.algorithms` and `qiskit.opflow` modules (deprecated in 0.44 / terra 0.24). Algorithms live in the standalone `qiskit_algorithms` package. Verified: both trees exist at 0.25.0, absent at 1.0.2.",
    [RN+"remove-qiskit-algorithms-a43541fe24b72208.yaml", RN+"remove-opflow-qi-utils-3debd943c65b17da.yaml", SRC], "null", "reference",
    mods("qiskit.algorithms", "qiskit.opflow"),
    "Algorithms: replace `from qiskit.algorithms import X` with `from qiskit_algorithms import X` (pip install qiskit-algorithms). opflow: no drop-in; see the Opflow Migration Guide (https://qisk.it/opflow_migration), not fetched.",
    True, "opflow has no drop-in replacement; the migration guide URL was not fetched, so Before->After for opflow is missing. qiskit_algorithms API equivalence was not checked against its own source.")
bcs[-1]["bc_type"] = None
add("Qiskit 1.0.0 removes legacy execution utilities from qiskit.utils: QuantumInstance, backend_utils (has_aer, has_ibmq...), mitigation, measurement_error_mitigation, run_circuits, quantum_instance, plus algorithm helpers (arithmetic, circuit_utils/summarize_circuits, entangler_map, name_unnamed_args, validation, algorithm_globals). Verified: each file is a blob at 0.25.0 and absent at 1.0.2, and the names are gone from qiskit/utils/__init__.py.",
    [RN+"remove-opflow-qi-utils-3debd943c65b17da.yaml", RN+"remove-algorithm-utils-707648b69af439dc.yaml", SRC], "null", "reference",
    mods(*(["qiskit.utils."+n for n in ["QuantumInstance","quantum_instance","backend_utils","mitigation","measurement_error_mitigation","run_circuits","algorithm_globals","validation","arithmetic","circuit_utils","entangler_map","name_unnamed_args","get_entangler_map","validate_entangler_map","name_args","summarize_circuits","has_aer","has_ibmq"]])),
    "algorithm_globals / validation utils: `from qiskit_algorithms.utils import algorithm_globals, validate_min` (per note). QuantumInstance: use primitives (Sampler/Estimator); see https://qisk.it/qi_migration (not fetched).",
    True, "No concrete migration for QuantumInstance, backend_utils, arithmetic, circuit_utils, entangler_map, name_unnamed_args; the QuantumInstance guide URL was not fetched.")
bcs[-1]["bc_type"] = None
add("Qiskit 1.0.0 removes the `qiskit.extensions` module (deprecated in 0.45/0.46). DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate are importable from qiskit.circuit.library; SingleQubitUnitary, Snapshot and ExtensionError are removed outright. Verified: qiskit/extensions absent at 1.0.2; classes present in qiskit/circuit/library/** at 1.0.2.",
    [RN+"remove-extensions-ce520ba419c93c58.yaml", RN+"../0.45/deprecate-extensions-d7ab3fca19962e2e.yaml", SRC], None, "reference",
    mods("qiskit.extensions"),
    "Before: from qiskit.extensions import UnitaryGate\nAfter: from qiskit.circuit.library import UnitaryGate (same for the other classes listed). SingleQubitUnitary -> UnitaryGate; Snapshot -> Aer save instructions; ExtensionError has no replacement.")
add("Qiskit 1.0.0 removes the QuantumCircuit methods that were attached by qiskit.extensions: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. Verified: methods defined in qiskit/extensions at 0.25.0, module gone at 1.0.2, no definition in quantumcircuit.py.",
    [RN+"remove-extensions-ce520ba419c93c58.yaml"], "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", m, True) for m in ["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"]],
    "Append the equivalent instruction instead, e.g. qc.append(DiagonalGate(diag), qubits) or qc.append(UnitaryGate(u), qubits) (classes from qiskit.circuit.library). The note says only 'append the appropriate instruction'.",
    True, "The note does not give per-method Before->After; constructor arguments of each library class vs. the removed method signature were not compared.")
add("Qiskit 1.0.0 removes duplicate QuantumCircuit gate methods deprecated in 0.45: cnot, toffoli, fredkin, mct, i. Verified: def cnot/toffoli/fredkin/mct/i present in quantumcircuit.py at 0.25.0, absent at 1.0.2; cx/ccx/cswap/mcx/id exist.",
    [RN+"remove-extensions-ce520ba419c93c58.yaml", "releasenotes/notes/0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml"], "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", m, True) for m in ["cnot","toffoli","fredkin","mct","i"]],
    "qc.cnot -> qc.cx; qc.toffoli -> qc.ccx; qc.fredkin -> qc.cswap; qc.mct -> qc.mcx; qc.i -> qc.id (same arguments).")
add("Qiskit 1.0.0 removes `QuantumCircuit.bind_parameters` (deprecated 0.45). Verified: def bind_parameters absent at 1.0.2.",
    [RN+"remove-bind-parameters-13da38072c28a881.yaml"], "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "bind_parameters", True)],
    "Before: qc.bind_parameters(values)\nAfter: qc.assign_parameters(values)  (drop-in with defaults, per note).")
add("Qiskit 1.0.0 removes `QuantumCircuit.qasm()`, `Instruction.qasm()` and the `qasm()` methods of QuantumRegister/ClassicalRegister. Verified: def qasm present at 0.25.0 in quantumcircuit.py, instruction.py, quantumregister.py, classicalregister.py; none left under qiskit/ at 1.0.2.",
    [RN+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", RN+"deprecate-circuit-qasm-e5bbad027388e3f2.yaml", RN+"rollup-removals-ce8326ea90c0ad99.yaml"], "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit","qasm",True), T("qiskit.circuit.Instruction","qasm"), T("qiskit.circuit.QuantumRegister","qasm"), T("qiskit.circuit.ClassicalRegister","qasm")],
    "Before: s = qc.qasm()\nAfter: from qiskit import qasm2; s = qasm2.dumps(qc)  (qasm2.dump(qc, file) for files). pygments-formatted output: use the openqasm-pygments package. Register/Instruction.qasm have no replacement.")
add("Qiskit 1.0.0 removes the QuantumCircuit data attributes `header` and `extension_lib`. Verified: self.header / extension_lib assignments in quantumcircuit.py at 0.25.0, absent at 1.0.2.",
    [RN+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"], "field_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit","header",True), T("qiskit.circuit.QuantumCircuit","extension_lib",True)],
    "No replacement; these were internals of the OpenQASM 2 exporter.")
add("Qiskit 1.0.0 removes the legacy OpenQASM 2 parser module `qiskit.qasm` (Qasm, QasmError, pygments helpers) and `qiskit.converters.ast_to_dag`. Verified: qiskit/qasm contains only .inc libs at 1.0.2 (no python modules); ast_to_dag.py gone.",
    [RN+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"], None, "reference",
    mods("qiskit.qasm", "qiskit.converters.ast_to_dag"),
    "Before: qc = QuantumCircuit.from_qasm_file(path) via Qasm(...).parse(); dag = ast_to_dag(ast)\nAfter: qc = QuantumCircuit.from_qasm_file(path) or QuantumCircuit.from_qasm_str(s) (or qiskit.qasm2.load/loads); dag = circuit_to_dag(qc). Source: note.")
add("Qiskit 1.0.0 removes `Bit.register` and `Bit.index` (and thus on Qubit/Clbit). Verified: def register / def index in qiskit/circuit/bit.py at 0.25.0, gone at 1.0.2.",
    [RN+"fixes_10744-83e5f33f5db74a22.yaml"], "field_removal", "read",
    [T(f"qiskit.circuit.{c}", m, True) for c in ["Bit","Qubit","Clbit"] for m in ["register","index"]],
    "Before: qubit.register, qubit.index\nAfter: loc = qc.find_bit(qubit); loc.registers (list of (register, index)), loc.index.")
add("Qiskit 1.0.0 removes `Register.name_format`. Verified: name_format in qiskit/circuit/register.py at 0.25.0, absent at 1.0.2.",
    [RN+"rollup-removals-ce8326ea90c0ad99.yaml"], "field_removal", "read",
    [T(f"qiskit.circuit.{c}","name_format",True) for c in ["Register","QuantumRegister","ClassicalRegister"]],
    "No replacement; there is no restriction on register names (the regex was [a-z][a-zA-Z0-9_]*).")
add("Qiskit 1.0.0: setting `QuantumCircuit.metadata = None` is no longer allowed. Verified: the 0.25.0 setter coerced None to {}; the 1.0.2 setter raises TypeError for any non-dict.",
    [RN+"rollup-removals-ce8326ea90c0ad99.yaml", "qiskit/circuit/quantumcircuit.py metadata setter at both tags"], None, "write",
    [T("qiskit.circuit.QuantumCircuit","metadata")],
    "Before: qc.metadata = None\nAfter: qc.metadata = {}")
add("Qiskit 1.0.0 removes `IntegerComparator.num_ancilla_qubits` and `PolynomialPauliRotations.num_ancilla_qubits`. Verified: removed from integer_comparator.py and polynomial_pauli_rotations.py; QuantumCircuit.num_ancillas exists at 1.0.2. (The release notes name `num_ancilla` for IntegerComparator, which does not exist in the source; the source-confirmed replacement is the inherited `num_ancillas` property.)",
    [RN+"5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", "releasenotes/notes/0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"], "field_removal", "read",
    [T("qiskit.circuit.library.IntegerComparator","num_ancilla_qubits"), T("qiskit.circuit.library.PolynomialPauliRotations","num_ancilla_qubits")],
    "Before: obj.num_ancilla_qubits\nAfter: obj.num_ancillas (QuantumCircuit.num_ancillas, quantumcircuit.py:1930).")
add("Qiskit 1.0.0: DAGCircuit.apply_operation_back/front no longer accept None for qargs/cargs (defaults are now ()). Verified: signature at 1.0.2 is `apply_operation_back(self, op, qargs=(), cargs=(), *, check=True)`.",
    [RN+"remove-dag-none-be220777dc246803.yaml", "releasenotes/notes/0.45/dag-deprecate-none-args-e6ef868148da275d.yaml"], None, "call",
    [T("qiskit.dagcircuit.DAGCircuit","apply_operation_back"), T("qiskit.dagcircuit.DAGCircuit","apply_operation_front")],
    "Before: dag.apply_operation_back(op, None, None)\nAfter: dag.apply_operation_back(op, (), ())")
add("Qiskit 1.0.0 removes `Target.aquire_alignment` (misspelled; deprecated 0.43). Verified: absent at 1.0.2, `acquire_alignment` exists.",
    [RN+"deprecate_aquire_alignment-28f64480ed838328.yaml"], "method_removal", "reference",
    [T("qiskit.transpiler.Target","aquire_alignment")],
    "Before: target.aquire_alignment\nAfter: target.acquire_alignment")
add("Qiskit 1.0.0 removes `qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit`. Verified: absent at 1.0.2; get_vf2_limits exists in common.py.",
    [RN+"deprecation-passmanager-0.25-95eb9b45b517370a.yaml"], "method_removal", "reference",
    mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
    "Use qiskit.transpiler.preset_passmanagers.common.get_vf2_limits (note names it; its signature/return differ - check source before replacing).", True,
    "get_vf2_limits has a different signature/return (it returns a pair of limits); no Before->After example upstream.")
add("Qiskit 0.45/1.0 remove quantum_info PauliTable, StabilizerTable, random_pauli_table, random_stabilizer_table. Verified: pauli_table.py / stabilizer_table.py gone; names gone from quantum_info/__init__.py and symplectic/__init__.py.",
    ["releasenotes/notes/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", "releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"], "class_removal", "reference",
    mods(*[p+n for p in ["qiskit.quantum_info.","qiskit.quantum_info.operators.symplectic."] for n in ["PauliTable","StabilizerTable","random_pauli_table","random_stabilizer_table"]],
         "qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table"),
    "PauliTable -> PauliList; StabilizerTable -> PauliList (note: 'use PauliList'); random_pauli_table -> random_pauli_list; random_stabilizer_table -> random_pauli_list.")
add("Qiskit 1.0.0 removes the `qiskit.quantum_info.synthesis` module; OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose are no longer exported from qiskit.quantum_info; decompose_clifford, decompose_cnotdihedral, cnot_rxx_decompose are removed. Verified: tree absent at 1.0.2; names absent from quantum_info/__init__.py.",
    [RN+"remove_qinfo_synthesis-1917c7ccfcc62180.yaml", RN+"deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"], None, "reference",
    mods("qiskit.quantum_info.synthesis", *["qiskit.quantum_info."+n for n in ["OneQubitEulerDecomposer","TwoQubitBasisDecomposer","XXDecomposer","two_qubit_cnot_decompose","decompose_clifford","decompose_cnotdihedral","cnot_rxx_decompose"]]),
    "Import OneQubitEulerDecomposer from qiskit.synthesis (one_qubit), TwoQubitBasisDecomposer / XXDecomposer / two_qubit_cnot_decompose from qiskit.synthesis (two_qubits); decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full (both exist at 1.0.2). cnot_rxx_decompose has no replacement.",
    True, "Whether each class is re-exported at the top of qiskit.synthesis was not verified (note names qiskit.synthesis.one_qubit / two_qubits submodules).")
add("`qiskit.quantum_info.pauli_basis` lost its `pauli_list` parameter (removed in 0.45). Verified: 0.25.0 `pauli_basis(num_qubits, weight=False, pauli_list=None)`, 1.0.2 `pauli_basis(num_qubits, weight=False)`.",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"], "optional_param_removal", "call",
    mods("qiskit.quantum_info.pauli_basis","qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis"),
    "Drop the pauli_list argument; use PauliList-based construction (the note gives no replacement code).", True,
    "Release note states the removal only; no migration example.")
for key, flt, what in [("kw_label", {"keywords":["label"]}, "the `label` keyword"), ("kw_z", {"keywords":["z"]}, "the `z` keyword"), ("pos_x", {"minArgs":2,"maxArgs":3}, "a second positional (x) argument")]:
    add(f"`Pauli(...)` constructor no longer accepts {what} (removed in 0.45; deprecated since 0.17). Verified: 0.25.0 `__init__(self, data=None, x=None, *, z=None, label=None)`; 1.0.2 `__init__(self, data=None)`.",
        ["releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml", "qiskit/quantum_info/operators/symplectic/pauli.py both tags"], "optional_param_removal", "call",
        [T("qiskit.quantum_info.Pauli","__init__"), T("qiskit.quantum_info.operators.symplectic.pauli.Pauli","__init__")],
        "Before: Pauli(z=z, x=x) / Pauli(label='XYZ') / Pauli(z, x)\nAfter: Pauli((z, x[, phase])) / Pauli('XYZ'). Source: note.", filters=flt)
add("Qiskit 0.45 removes `qiskit.quantum_info.operators.pauli` import path. Verified: operators/pauli.py absent at 1.0.2.",
    ["releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml"], None, "reference",
    mods("qiskit.quantum_info.operators.pauli"),
    "Before: from qiskit.quantum_info.operators.pauli import Pauli\nAfter: from qiskit.quantum_info import Pauli")
add("Qiskit 0.45 removes the `channel` parameter of `PulseBackendConfiguration.control` and `qubit_channel_mapping` of `RZXCalibrationBuilder.__init__`; `InstructionDurations.get` no longer accepts Qubit objects. Verified in signatures at both tags.",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", "releasenotes/notes/0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"], "optional_param_removal", "call",
    [T("qiskit.providers.models.PulseBackendConfiguration","control"), T("qiskit.transpiler.passes.RZXCalibrationBuilder","__init__"), T("qiskit.transpiler.InstructionDurations","get")],
    "PulseBackendConfiguration.control(qubits) without channel; RZXCalibrationBuilder(instruction_schedule_map, verbose, target) without qubit_channel_mapping; InstructionDurations.get(inst, [int,...]) with integer qubit indices instead of Qubit objects (e.g. circuit.find_bit(q).index). Source: notes.")
add("Qiskit 0.45 removes the `rho` keyword of plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec, plot_state_qsphere (replaced by `state`). Verified: `rho=None` present at 0.25.0, absent at 1.0.2.",
    ["releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"], "optional_param_removal", "call",
    [T(f"qiskit.visualization.{n}") for n in ["plot_state_hinton","plot_bloch_multivector","plot_state_city","plot_state_paulivec","plot_state_qsphere"]] +
    [T(f"qiskit.visualization.state_visualization.{n}") for n in ["plot_state_hinton","plot_bloch_multivector","plot_state_city","plot_state_paulivec","plot_state_qsphere"]],
    "Before: plot_state_city(rho=dm)\nAfter: plot_state_city(state=dm) (or positionally).", filters={"keywords":["rho"]})
add("Qiskit 0.45 removes the `circuits` keyword alias of `qiskit.qpy.dump` (use `programs`). Verified: `@deprecate_arg('circuits', new_alias='programs')` at 0.25.0, removed in 1.0.2.",
    ["releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"], "optional_param_removal", "call",
    mods("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
    "Before: qpy.dump(circuits=qc, file_obj=f)\nAfter: qpy.dump(programs=qc, file_obj=f)", filters={"keywords":["circuits"]})
add("Qiskit 1.0 raises the default QPY format emitted by `qpy.dump` (8 in 0.25 -> 11 in 1.0.x), so files written by 1.0 may not load in older Qiskit. Verified: QPY_VERSION in qiskit/qpy/common.py differs between tags.",
    [RN+"fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", "releasenotes/notes/0.25/qpy-layout-927ab34f2b47f4aa.yaml"], None, "call",
    mods("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
    "If files must stay readable by older Qiskit, pass `version=<n>` to qpy.dump (parameter exists at 1.0.2).")
add("Qiskit 0.45 removes the pass classes CXDirection and CheckCXDirection. Verified: files cx_direction.py/check_cx_direction.py gone; names gone from passes/__init__.py.",
    ["releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"], "class_removal", "reference",
    mods("qiskit.transpiler.passes.CXDirection","qiskit.transpiler.passes.CheckCXDirection","qiskit.transpiler.passes.utils.cx_direction","qiskit.transpiler.passes.utils.check_cx_direction"),
    "CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection (same module qiskit.transpiler.passes).")
add("Qiskit 1.0 removes transpiler passes Unroller, BIPMapping, NoiseAdaptiveLayout, CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis. Verified: source files absent at 1.0.2 and names gone from passes/__init__.py.",
    [RN+"remove-deprecated-unroller-4693330708c681e0.yaml", RN+"remove-old-noise-passes-7e157023a04f5f16.yaml", RN+"rollup-removals-ce8326ea90c0ad99.yaml", "releasenotes/notes/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"], "class_removal", "reference",
    mods(*[f"qiskit.transpiler.passes.{n}" for n in ["Unroller","BIPMapping","NoiseAdaptiveLayout","CrosstalkAdaptiveSchedule","LinearFunctionsSynthesis"]],
         "qiskit.transpiler.passes.basis.unroller","qiskit.transpiler.passes.routing.bip_mapping","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule","qiskit.transpiler.passes.synthesis.linear_functions_synthesis"),
    "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) (note example). LinearFunctionsSynthesis -> HighLevelSynthesis. BIPMapping -> external qiskit-bip-mapper plugin. NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout (also layout_method='noise_adaptive' plugin removed). CrosstalkAdaptiveSchedule: no replacement (use 0.46.x).",
    True, "Replacements for NoiseAdaptiveLayout/CrosstalkAdaptiveSchedule/BIPMapping are not drop-in; the note gives no Before->After code for them.")
add("Qiskit 1.0 removes `qiskit.qobj.Qobj` (0.45; use QasmQobj/PulseQobj). Verified: `class Qobj(QasmQobj)` in qobj/__init__.py at 0.25.0, absent at 1.0.2.",
    ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], "class_removal", "reference",
    mods("qiskit.qobj.Qobj"),
    "Before: Qobj(...)\nAfter: QasmQobj(...) or PulseQobj(...) depending on payload.")
add("Qiskit 0.45 removes `qiskit.scheduler.utils` (format_meas_map, measure, measure_all); also dropped from qiskit.scheduler. Verified: scheduler/utils.py gone; names gone from scheduler/__init__.py.",
    ["releasenotes/notes/0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml", "releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"], None, "reference",
    mods("qiskit.scheduler.utils","qiskit.scheduler.measure","qiskit.scheduler.measure_all"),
    "format_meas_map -> qiskit.pulse.utils.format_meas_map; measure -> qiskit.pulse.macros.measure; measure_all -> qiskit.pulse.macros.measure_all.")
add("Qiskit 1.0 removes the pass manager legacy classes FlowController, FencedObject/FencedPropertySet/FencedDAGCircuit, RunningPassManager (modules transpiler.runningpassmanager / fencedobjs) following 0.46 deprecation. Verified: both files absent at 1.0.2; FlowController gone from transpiler/__init__.py.",
    [RN+"upgrade-pass-manager-98aa64edde67b5bb.yaml", SRC], "class_removal", "reference",
    mods("qiskit.transpiler.runningpassmanager","qiskit.transpiler.fencedobjs","qiskit.transpiler.FlowController","qiskit.transpiler.FencedDAGCircuit","qiskit.transpiler.FencedPropertySet","qiskit.passmanager.flow_controllers.FlowController"),
    "Use the new controllers qiskit.passmanager.ConditionalController / DoWhileController / FlowControllerLinear; no Fenced replacement (fenced objects are removed without substitute).",
    True, "The note gives no replacement for RunningPassManager/FencedObject subclassing.")
add("Qiskit 1.0 removes the `condition=`/`do_while=` flow-controller keyword sugar and `max_iteration` argument of PassManager.append/replace. Verified: 1.0.2 `append(self, passes)`; 0.25.0 `append(self, passes, max_iteration=None, **flow_controller_conditions)`.",
    [RN+"upgrade-pass-manager-98aa64edde67b5bb.yaml"], "var_keyword_removal", "call",
    [T("qiskit.transpiler.PassManager","append"), T("qiskit.transpiler.PassManager","replace"), T("qiskit.transpiler.passmanager.PassManager","append"), T("qiskit.transpiler.passmanager.PassManager","replace")],
    "Before: pm.append(my_pass, condition=cond, do_while=dw)\nAfter: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)). max_iteration: set it in the constructor PassManager(max_iteration=...).")
add("Qiskit 1.0 removes `PassManager.passes()` and `StagedPassManager.passes()`. Verified: no def passes in transpiler/passmanager.py at 1.0.2 (to_flow_controller exists).",
    [RN+"upgrade-pass-manager-98aa64edde67b5bb.yaml"], "method_removal", "reference",
    [T("qiskit.transpiler.PassManager","passes"), T("qiskit.transpiler.StagedPassManager","passes")],
    "Before: pm.passes()\nAfter: pm.to_flow_controller().tasks (returns tuple of tasks, not a list of dicts).")
add("Qiskit 1.0 removes `append` from ConditionalController, DoWhileController, FlowControllerLinear; the pipeline must be passed at construction. Verified: classes moved to qiskit/passmanager/flow_controllers.py with no append.",
    [RN+"upgrade-pass-manager-98aa64edde67b5bb.yaml"], "method_removal", "reference",
    [T(f"qiskit.passmanager.flow_controllers.{c}","append") for c in ["ConditionalController","DoWhileController","FlowControllerLinear"]] +
    [T(f"qiskit.transpiler.runningpassmanager.{c}","append") for c in ["ConditionalController","DoWhileController","FlowControllerLinear"]],
    "Pass all tasks to the controller constructor, e.g. DoWhileController([p1, p2], do_while=cond).")
add("Qiskit 1.0 removes `PrimitiveJob.submit` / `wait_for_final_state` and PrimitiveJob no longer inherits JobV1 (now BasePrimitiveJob). Verified: primitive_job.py at 1.0.2 `class PrimitiveJob(BasePrimitiveJob[...])` without the methods.",
    [RN+"update-primitive-job-f5c9b31f68c3ec3d.yaml"], "method_removal", "reference",
    [T("qiskit.primitives.PrimitiveJob","submit"), T("qiskit.primitives.PrimitiveJob","wait_for_final_state")],
    "Do not call submit() (jobs are submitted on construction by the primitive's run()); no replacement for wait_for_final_state - use job.result().")
add("Qiskit 1.0 removes the Qiskit Pulse legacy builder functions (call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings) and the `default_transpiler_settings`/`default_circuit_scheduler_settings` arguments of pulse.build; also qiskit.pulse.instructions.Call. Verified: names gone from pulse/__init__.py and pulse/builder.py.",
    [RN+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", RN+"deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"], "method_removal", "reference",
    [T(f"qiskit.pulse.{n}") for n in ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings","Call"]] +
    [T(f"qiskit.pulse.builder.{n}") for n in ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]] +
    [T("qiskit.pulse.instructions.Call")],
    "Build full schedules and call them: sched = schedule(qc, backend) or backend.target['x'][(0,)].calibration; `with pulse.build(backend) as s: pulse.call(sched)`. Call instruction: no alternative.")
add("pulse.build() no longer accepts `default_transpiler_settings` / `default_circuit_scheduler_settings`. Verified in note and builder.py.",
    [RN+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"], "optional_param_removal", "call",
    mods("qiskit.pulse.build","qiskit.pulse.builder.build"),
    "Remove the argument.", filters={"keywords":["default_transpiler_settings"]})
add("pulse.build() no longer accepts `default_circuit_scheduler_settings`. Verified in note and builder.py.",
    [RN+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"], "optional_param_removal", "call",
    mods("qiskit.pulse.build","qiskit.pulse.builder.build"),
    "Remove the argument.", filters={"keywords":["default_circuit_scheduler_settings"]})
add("Qiskit 1.0 removes `ParametricPulse` (the subclasses Gaussian/Drag/... are now SymbolicPulse) and the discrete pulse library functions (constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag). Verified: discrete.py and parametric_pulses.py absent at 1.0.2; names gone from pulse/library/__init__.py.",
    [RN+"remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", RN+"remove-discrete-pulse-library-d7aa098a528161df.yaml"], "class_removal", "reference",
    mods("qiskit.pulse.ParametricPulse","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses","qiskit.pulse.library.discrete",
         *[f"qiskit.pulse.library.{n}" for n in ["constant","zero","square","sawtooth","triangle","cos","sin","gaussian","gaussian_deriv","sech","sech_deriv","gaussian_square","drag"]]),
    "ParametricPulse -> SymbolicPulse. Discrete functions -> the SymbolicPulse counterparts (e.g. gaussian(...) -> Gaussian(...)); the note defers the exact mapping to the 0.46 release notes.",
    True, "The 0.46 release notes that hold the discrete->SymbolicPulse mapping are not in the library clone; the per-function mapping and the sampling (midpoint) semantics were not verified.")
add("Qiskit 1.0 removes ScheduleBlock.scoped_parameters and search_parameters. Verified: absent from pulse/schedule.py at 1.0.2.",
    [RN+"remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"], "method_removal", "reference",
    [T("qiskit.pulse.ScheduleBlock","scoped_parameters"), T("qiskit.pulse.ScheduleBlock","search_parameters")],
    "Use ScheduleBlock.parameters, and iterate ScheduleBlock.references comparing sub-schedule parameters (per note).")
conv = ["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot","bind_pulse","convert_parametric"]
add("Qiskit 1.0 removes the public per-instruction methods of InstructionToQobjConverter and QobjToInstructionConverter (replaced by protected ones, called through the converter's __call__). Verified: none of these defs exist in qobj/converters/pulse_instruction.py at 1.0.2.",
    [RN+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"], "method_removal", "reference",
    [T(f"qiskit.qobj.converters.{c}", m) for c in ["InstructionToQobjConverter","QobjToInstructionConverter"] for m in conv],
    "Call the converter instance directly: converter(shift, instruction) instead of converter.convert_play(shift, instruction).")
add("Qiskit 1.0 removes the qiskit.visualization.pulse legacy classes (SchedStyle, PulseStyle, matplotlib drawers, interpolation functions), qiskit.visualization.qcstyle, and state_visualization.num_to_latex_ket / numbers_to_latex_terms. Verified: visualization/pulse tree and qcstyle.py absent; names gone from visualization/__init__.py.",
    [RN+"remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", RN+"iqp-default-1.0-d9335e866ac8fdbc.yaml", RN+"fix_11143-d32a262538873a9d.yaml"], None, "reference",
    mods("qiskit.visualization.pulse","qiskit.visualization.qcstyle","qiskit.visualization.SchedStyle","qiskit.visualization.PulseStyle","qiskit.visualization.cubic_spline","qiskit.visualization.linear","qiskit.visualization.step_wise",
         "qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
    "Pulse drawing: use qiskit.visualization.pulse_drawer (pulse_v2). qcstyle -> qiskit.visualization.circuit.qcstyle. latex helpers: use sympy nsimplify/latex.", True,
    "No upstream mapping for each removed pulse-visualization symbol beyond 'use pulse_drawer'.")
add("Qiskit 1.0 removes `CouplingMap.subgraph` (use reduce). Verified: subgraph defined at 0.25.0 coupling.py, absent at 1.0.2.",
    ["releasenotes/notes/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"], "method_removal", "reference",
    [T("qiskit.transpiler.CouplingMap","subgraph",True)],
    "Before: cm.subgraph(nodes)\nAfter: cm.reduce(mapping) (note: reduce takes a mapping and has a different signature/semantics).", True,
    "Note says reduce 'can be used in place'; subgraph(nodelist) vs reduce(mapping) differ and no example exists.")
add("Qiskit 1.0 removes qiskit.tools (jupyter, monitor, events/progressbar, visualization) and qiskit.test (including qiskit.test.mock). Verified: both trees absent at 1.0.2. qiskit.tools.parallel_map is now qiskit.utils.parallel_map.",
    [RN+"remove-tools-2d13fc5ec1f45336.yaml", RN+"remove-ibmq-4bb57a04991da9af.yaml", RN+"remove-qiskit-test-8f3f43ed2a185f2f.yaml"], None, "reference",
    mods("qiskit.tools","qiskit.test"),
    "from qiskit.tools import parallel_map -> from qiskit.utils import parallel_map; qiskit.tools.visualization -> qiskit.visualization; qiskit.test.mock -> qiskit.providers.fake_provider (itself reduced, see fake_provider BC). jupyter/monitor/progressbar have no replacement in Qiskit.",
    True, "No replacement for qiskit.tools.jupyter, monitor, events/progressbar (note suggests tqdm / qiskit_ibm_provider.jupyter); qiskit.test has none.")
add("Qiskit 1.0 moves/removes modules: qiskit.transpiler.synthesis (aqc, graysynth, cnot_synth), qiskit.circuit.qpy_serialization, transpiler.passes.scheduling.calibration_creators and rzx_templates. Verified: all absent at 1.0.2.",
    [RN+"remove-transpiler-synthesis-3efbd076905ed141.yaml", RN+"rollup-removals-ce8326ea90c0ad99.yaml", SRC], None, "reference",
    mods("qiskit.transpiler.synthesis","qiskit.circuit.qpy_serialization","qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"),
    "transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin); graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; qpy_serialization -> qiskit.qpy; RZXCalibrationBuilder(NoEcho) and rzx_templates -> qiskit.transpiler.passes.")
add("Qiskit 1.0 removes qiskit.circuit top-level lazy names Int1, Int2, BooleanFunction, classical_function (need tweedledum). Verified: _DEPRECATED_NAMES/__getattr__ in circuit/__init__.py removed.",
    [RN+"remove-cfun-toplevel-5d0d58bed83d57ed.yaml"], "alias_removal", "reference",
    mods("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.BooleanFunction","qiskit.circuit.classical_function"),
    "Import from qiskit.circuit.classicalfunction (and .types for Int1/Int2); requires tweedledum.")
add("Qiskit 1.0 removes the qiskit.providers.fake_provider backends and helpers (moved to qiskit_ibm_runtime.fake_provider): FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2/FakeBackend5QV2, FakeJob, FakeQobj, FakeQasmSimulator, ConfigurableFakeBackend, and every FakeXxx / FakeXxxV2 device backend. Fake1Q/FakeOpenPulse*/Fake5QV1/Fake7QPulseV1... remain. Verified: backends/ tree and modules fake_provider.py, fake_job.py, fake_qobj.py, fake_qasm_simulator.py, fake_backend_v2.py absent at 1.0.2; names absent from __init__.py.",
    [RN+"remove-fake-provider-and-backends-2fcf5256c772935f.yaml", RN+"remove-configfake-c009f3d28b4fa12b.yaml", SRC], "class_removal", "reference",
    None, "", True, "")
FAKE = open(sys.argv[1]).read().split()
bcs[-1]["Changed_object"]["targets"] = mods(*(["qiskit.providers.fake_provider."+n for n in FAKE] +
    ["qiskit.providers.fake_provider.backends","qiskit.providers.fake_provider.fake_provider","qiskit.providers.fake_provider.fake_job","qiskit.providers.fake_provider.fake_qobj","qiskit.providers.fake_provider.fake_qasm_simulator","qiskit.providers.fake_provider.fake_backend_v2"]))
bcs[-1]["Adaptation_method"] = "Before: from qiskit.providers.fake_provider import FakeSherbrooke\nAfter: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke. FakeBackend5QV2 / FakeBackendV2 -> GenericBackendV2(num_qubits=5) (qiskit.providers.fake_provider). Source: note."
bcs[-1]["RequireInfo"] = "qiskit_ibm_runtime's fake backends were not inspected (outside the library clone); the note says the names match but device data/signatures may differ. GenericBackendV2 is not a drop-in for each device."
add("Qiskit 1.0 changes the defaults of `add_delay` and `filter_faulty` in convert_to_target to True. Verified: backend_compat.py 0.25.0 `add_delay=False`, 1.0.2 `add_delay=True` (same for filter_faulty).",
    [RN+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"], "default_value_change", "call",
    mods("qiskit.providers.convert_to_target","qiskit.providers.backend_compat.convert_to_target"),
    "To keep old behaviour pass add_delay=False, filter_faulty=False explicitly.", filters={"omits":[{"name":"add_delay","position":4}]})
add("Qiskit 1.0 changes the default of `filter_faulty` in convert_to_target to True (see add_delay BC). Verified at both tags.",
    [RN+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"], "default_value_change", "call",
    mods("qiskit.providers.convert_to_target","qiskit.providers.backend_compat.convert_to_target"),
    "To keep old behaviour pass filter_faulty=False explicitly.", filters={"omits":[{"name":"filter_faulty","position":5}]})
add("Qiskit 1.0 changes the default `approximation_degree` of generate_preset_pass_manager from None to 1.0 (no implicit approximation). Verified: `approximation_degree=None` at 0.25.0, `=1.0` at 1.0.2 (index 14 in the signature).",
    [RN+"preset-pass-manager-approximation-degree-503198b1974adf79.yaml"], "default_value_change", "call",
    mods("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
    "To keep the old behaviour pass approximation_degree=None explicitly.", filters={"omits":[{"name":"approximation_degree","position":14}]})
add("Qiskit 1.0 changes the default matplotlib circuit drawer style to 'iqp' (previously 'iqx'; old look is 'clifford'). Verified: iqp-default note; the 0.45 note introduced the FutureWarning. Output differs silently for output='mpl' callers.",
    [RN+"iqp-default-1.0-d9335e866ac8fdbc.yaml", "releasenotes/notes/0.45/change-mpl-default-55c19d84713f276c.yaml"], "default_value_change", "call",
    [T("qiskit.visualization.circuit_drawer"), T("qiskit.circuit.QuantumCircuit","draw")],
    "To keep the old look pass style='clifford'. (Only matters for output='mpl' / default mpl drawers.)",
    False, "")
singles = ["DCXGate","ECRGate","HGate","IGate","iSwapGate","SGate","SdgGate","SwapGate","SXGate","SXdgGate","TGate","TdgGate","XGate","RCCXGate","RC3XGate","YGate","ZGate","CHGate","CSGate","CSdgGate","CSwapGate","CSXGate","CXGate","CCXGate","C3SXGate","C3XGate","C4XGate","CYGate","CZGate"]
tg = []
for g in singles:
    for pre in ["qiskit.circuit.library.", "qiskit.circuit.library.standard_gates."]:
        for m in ["label","duration","unit","condition"]:
            tg.append(T(pre+g, m))
for g in ["Measure","Reset"]:
    for m in ["label","duration","unit","condition"]:
        tg.append(T("qiskit.circuit."+g, m))
add("Qiskit 0.45/1.0: standard gates (X, H, CX, CCX, ...) and Measure/Reset are singleton instances; assigning label, duration, unit, condition (ctrl_state for controlled) after construction raises TypeError. Verified: qiskit/circuit/singleton.py raises TypeError on mutation; XGate/CXGate/Measure/Reset subclass the singleton bases at 1.0.2.",
    ["releasenotes/notes/0.45/singletons-83782de8bd062cbc.yaml", RN+"singletonize-instructions-78723f68cd0ac03f.yaml", "qiskit/circuit/singleton.py"], None, "write", tg,
    "Before: g = XGate(); g.label = 'x'\nAfter: XGate(label='x') or g = XGate().to_mutable(); g.label = 'x'. Condition: gate.c_if(creg, val).")
add("Qiskit 1.0 environment/packaging changes: the `qiskit` distribution is now the full package (the old qiskit-terra metapackage layout is gone; in-place upgrade from <1.0 is unsupported and importing raises ImportError if qiskit-terra is co-installed); rustworkx>=0.14, symengine>=0.11 (hard requirement), psutil dropped, numpy<2 pin. Verified: requirements.txt at both tags; qiskit/__init__.py import guard at 1.0.2.",
    [RN+"terra-nullius-7ef598626d8118c1.yaml", RN+"platform-support-f7f693aaf5dec044.yaml", RN+"psutil-dependancy-removed-bf5366f516d92378.yaml", RN+"symengine_1-c907ed541eeb9a02.yaml", "requirements.txt both tags"], None, "environment", None,
    "Create a fresh virtual environment and `pip install 'qiskit>=1.0'`; change dependencies on qiskit-terra to qiskit. Source: terra-nullius note.")
add("Undocumented in release notes but source-confirmed: `qiskit.dagcircuit` no longer exports BlockCollapser, BlockCollector, BlockSplitter (the classes still exist in qiskit/dagcircuit/collect_blocks.py at 1.0.2). Verified: `from .collect_blocks import ...` line removed from dagcircuit/__init__.py; no release note found.",
    ["qiskit/dagcircuit/__init__.py diff 0.25.0..1.0.2"], "alias_removal", "reference",
    mods("qiskit.dagcircuit.BlockCollapser","qiskit.dagcircuit.BlockCollector","qiskit.dagcircuit.BlockSplitter"),
    "Before: from qiskit.dagcircuit import BlockCollector\nAfter: from qiskit.dagcircuit.collect_blocks import BlockCollector (class exists at 1.0.2).", True,
    "No upstream note or PR statement was found for this; the replacement import path is derived from source only.")
json.dump({"breaking_changes": bcs}, open(sys.argv[2], "w"), indent=2)
print(len(bcs), "BCs")
