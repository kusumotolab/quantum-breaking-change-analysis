import json
import json
BCS=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def add(desc,typ,targets,adapt,refs,bct=None,flag=False,req="",argf=None):
    co={"type":typ}
    if targets: co["targets"]=targets
    if argf: co["argFilters"]=argf
    BCS.append({"Id":len(BCS),"Reference":refs,"BC_description":desc,"bc_type":bct,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfo":req if flag else "","RequireInfoFlag":flag}) if not (flag and not req) else (_ for _ in ()).throw(ValueError("req"))
N="releasenotes/notes/"
def members(classes,names,unc=False):
    return [T(c,m,unc) for c in classes for m in names]
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
def mods(*m): return [T(x) for x in m]

# 0
add("`qiskit.util` was removed in Qiskit 0.25 (deprecated since Terra 0.17); `qiskit/util.py` exists at 0.23.2 and is absent at 1.3.2.","reference",mods("qiskit.util"),
 "Before: `from qiskit.util import local_hardware_info` -> After: `from qiskit.utils import local_hardware_info` (note remove-util: use `qiskit.utils`).",
 [N+"0.25/remove-util-3cd9eae2efc95176.yaml (upgrade)"],"alias_removal")
# 1 execute
add("`qiskit.execute` (alias of `qiskit.execute_function.execute`) and the module `qiskit.execute_function` were removed in Qiskit 1.0. `qiskit/execute_function.py` is gone at 1.3.2 and `qiskit/__init__.py` no longer imports `execute`.","reference",
 mods("qiskit.execute","qiskit.execute_function","qiskit.execute_function.execute"),
 "Before: `job = execute(circuit, backend)` -> After: `from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)`; or `BackendSampler(backend).run(circuit)` (note remove-execute). The `max_credits`, `qobj_id`, `qobj_header` arguments went away earlier and need no replacement.",
 [N+"1.0/remove-execute-699e9aca1662c174.yaml (upgrade_misc)",N+"0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml",N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"method_removal")
# 2 BasicAer
add("`qiskit.BasicAer` and the package `qiskit.providers.basicaer` were removed in Qiskit 1.0 (`qiskit/providers/basicaer` is gone, `qiskit/providers/basic_provider` is new).","reference",
 mods("qiskit.BasicAer","qiskit.providers.basicaer"),
 "Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')` -> After: `from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')` (or `BasicSimulator()`). Statevector simulator -> `qiskit.quantum_info.Statevector(qc)`; unitary simulator -> `qiskit.quantum_info.Operator(qc).data`. Class mapping: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.",
 [N+"1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml (upgrade_providers)"],None)
# 3 Aer
add("`qiskit.Aer` and importing from `qiskit.providers.aer` stopped working in Qiskit 1.0 (namespace extension hooks removed; `qiskit/__init__.py` has no `Aer`).","reference",
 mods("qiskit.Aer","qiskit.providers.aer"),
 "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator` -> After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (drop-in replacement per note; requires the `qiskit-aer` package to be installed separately).",
 [N+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (upgrade_misc)",N+"1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml (upgrade_misc)"],None)
# 4 IBMQ
add("`qiskit.IBMQ` (lazy alias to `qiskit.providers.ibmq.IBMQ`) was removed in Qiskit 1.0; `qiskit/__init__.py` at 1.3.2 defines no `IBMQ`.","reference",
 mods("qiskit.IBMQ","qiskit.providers.ibmq"),
 "Migrate to the `qiskit-ibm-provider` (or `qiskit-ibm-runtime`) package; the note points to the qiskit-ibm-provider migration guide, which is not mirrored here.",
 [N+"1.0/remove-ibmq-4bb57a04991da9af.yaml (upgrade_misc)"],None,True,"No concrete Before->After in the note beyond a link to an external migration guide that was not fetched; the fix depends on how IBMQ was used (accounts, backends).")
# 5 version
add("`qiskit.__qiskit_version__` and the `QiskitVersion` class were removed in Qiskit 1.0 (`qiskit/version.py` at 1.3.2 only defines `__version__`; `qiskit/__init__.py` no longer sets `__qiskit_version__`).","reference",
 mods("qiskit.__qiskit_version__","qiskit.QiskitVersion","qiskit.version.QiskitVersion"),
 "Before: `qiskit.__qiskit_version__['qiskit']` -> After: `qiskit.__version__`; other packages expose their own `__version__`.",
 [N+"1.0/__qiskit_version__11305-bcf134513641462b.yaml (upgrade_misc)",N+"0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml"],None)
# 6 algorithms
add("The `qiskit.algorithms` package (including optimizers such as `L_BFGS_B`, HHL, Shor factorizers) was removed in Qiskit 1.0; the code lives in the separate `qiskit_algorithms` package.","reference",
 mods("qiskit.algorithms"),
 "Before: `from qiskit.algorithms import VQE` / `from qiskit.algorithms.optimizers import COBYLA` -> After: `pip install qiskit-algorithms`; `from qiskit_algorithms import VQE` / `from qiskit_algorithms.optimizers import COBYLA` (note remove-qiskit-algorithms: primitive-based algorithms migrated to `qiskit_algorithms`). Algorithms built on `QuantumInstance` must also move to primitives.",
 [N+"1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml (upgrade)",N+"0.24/remove-deprecated-factorizers-linear-solvers-4631870129749624.yaml"],None,True,"The qiskit_algorithms API is not part of this repository, so the per-class mapping (names and signatures) is not verified from source.")
# 7 opflow
add("The `qiskit.opflow` package was removed in Qiskit 1.0 (deprecated since 0.44).","reference",mods("qiskit.opflow"),
 "Follow the Opflow Migration Guide (https://qisk.it/opflow_migration): use `qiskit.quantum_info` operators and primitives instead.",
 [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (upgrade_algorithms)"],None,True,"The note only links to an external migration guide; no concrete per-API Before->After is given in the repository.")
# 8 quantum instance
add("`qiskit.utils.QuantumInstance` and the legacy execution-utility modules `qiskit.utils.backend_utils`, `mitigation`, `measurement_error_mitigation`, `run_circuits` were removed in Qiskit 1.0 (files absent at 1.3.2).","reference",
 mods("qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits"),
 "Replace `QuantumInstance` with primitives (`qiskit.primitives.Sampler`/`Estimator`, `BackendSampler`/`BackendEstimator`); see the QuantumInstance Migration Guide https://qisk.it/qi_migration.",
 [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (upgrade_algorithms)"],None,True,"The note defers to an external migration guide; no concrete Before->After in the repository.")
# 9 algorithm utils
add("Algorithm-related helpers in `qiskit.utils` were removed in Qiskit 1.0: `arithmetic`, `circuit_utils`, `entangler_map`, `name_unnamed_args`, `validation` modules and `algorithm_globals` (files absent at 1.3.2; `qiskit.utils.__init__` no longer exports `algorithm_globals`).","reference",
 mods("qiskit.utils.algorithm_globals","qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation"),
 "Use the migrated copies in the `qiskit_algorithms.utils` package (e.g. `from qiskit_algorithms.utils import algorithm_globals`), per the note.",
 [N+"1.0/remove-algorithm-utils-707648b69af439dc.yaml (upgrade_algorithms)"],None)
# 10 extensions
add("The `qiskit.extensions` package was removed in Qiskit 1.0 (absent at 1.3.2). Its gates and instructions live in `qiskit.circuit.library`; `SingleQubitUnitary`, `Snapshot` (extension) and `ExtensionError` were dropped.","reference",
 mods("qiskit.extensions"),
 "Before: `from qiskit.extensions import UnitaryGate, Initialize` -> After: `from qiskit.circuit.library import UnitaryGate, Initialize` (also DiagonalGate, HamiltonianGate, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, MCGupDiag). `SingleQubitUnitary` -> `UnitaryGate`; `Snapshot` has no replacement in Qiskit (use Aer save instructions).",
 [N+"1.0/remove-extensions-ce520ba419c93c58.yaml (upgrade_circuits)"],None)
# 11 duplicated QC methods
add("Duplicated `QuantumCircuit` gate methods `cnot`, `toffoli`, `fredkin`, `mct`, `i` were removed in Qiskit 1.0 (defined at 0.23.2, no `def` at 1.3.2).","reference",
 members(QC,["cnot","toffoli","fredkin","mct"],True)+members(QC,["i"],False),
 "Before: `qc.cnot(0,1)` -> `qc.cx(0,1)`; `qc.toffoli(0,1,2)` -> `qc.ccx(0,1,2)`; `qc.fredkin(0,1,2)` -> `qc.cswap(0,1,2)`; `qc.mct(c,t)` -> `qc.mcx(c,t)`; `qc.i(q)` -> `qc.id(q)`.",
 [N+"1.0/remove-extensions-ce520ba419c93c58.yaml (upgrade_circuits, second item)"],"method_removal")
# 12 extension QC methods
add("`QuantumCircuit` methods that were attached by `qiskit.extensions` (`snapshot`, `squ`, `diagonal`, `hamiltonian`, `isometry`, `iso`, `uc`, `ucrx`, `ucry`, `ucrz`) were removed in Qiskit 1.0 together with the extensions package.","reference",
 members(QC,["snapshot","squ","hamiltonian","isometry","ucrx","ucry","ucrz","diagonal"],True)+members(QC,["iso","uc"],False),
 "Append the corresponding instruction instead, e.g. Before: `qc.hamiltonian(op, time, qubits)` -> After: `from qiskit.circuit.library import HamiltonianGate; qc.append(HamiltonianGate(op, time), qubits)`; `qc.isometry(iso, q, [])` -> `qc.append(Isometry(iso, 0, 0), q)`; `qc.diagonal(d, q)` -> `qc.append(DiagonalGate(d), q)`; `qc.uc(...)` -> `UCGate`; `qc.ucrx/ucry/ucrz` -> `UCRXGate/UCRYGate/UCRZGate`; `qc.squ` -> `UnitaryGate`. `qc.snapshot` has no replacement.",
 [N+"1.0/remove-extensions-ce520ba419c93c58.yaml (upgrade_circuits)"],"method_removal",True,"The note says only that these operations can be performed by appending the instruction; constructor argument orders of the replacement gates were not diffed per method.")
# 13 bind_parameters
add("`QuantumCircuit.bind_parameters` was removed in Qiskit 1.0 (deprecated in 0.45).","reference",members(QC,["bind_parameters"],True),
 "Before: `qc.bind_parameters({theta: 1.0})` -> After: `qc.assign_parameters({theta: 1.0})` (drop-in with defaults; note remove-bind-parameters).",
 [N+"1.0/remove-bind-parameters-13da38072c28a881.yaml (upgrade_circuits)"],"method_removal")
# 14 qasm()
add("OpenQASM 2 export methods `QuantumCircuit.qasm`, `Instruction.qasm`, `QuantumRegister.qasm`, `ClassicalRegister.qasm` were removed in Qiskit 1.0 (the legacy exporter was dropped).","reference",
 members(QC,["qasm"],True)+members(["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"],["qasm"],True)+members(["qiskit.QuantumRegister","qiskit.circuit.QuantumRegister","qiskit.circuit.quantumregister.QuantumRegister","qiskit.ClassicalRegister","qiskit.circuit.ClassicalRegister","qiskit.circuit.classicalregister.ClassicalRegister"],["qasm"],True),
 "Before: `qc.qasm()` -> After: `from qiskit import qasm2; qasm2.dumps(qc)` (or `qasm2.dump(qc, file)`). Registers' and instructions' `qasm()` have no replacement; export the whole circuit instead. For pygments-formatted output use the `openqasm-pygments` package.",
 [N+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (upgrade_circuits)",N+"1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_qasm)"],"method_removal")
# 15 qasm module
add("The legacy OpenQASM 2 parser package `qiskit.qasm` (Python code) and `qiskit.converters.ast_to_dag` were removed in Qiskit 1.0; only `.inc` library files remain under `qiskit/qasm`. `qiskit.qasm.pygments` and `qiskit.tools.jupyter.library.qasm_widget` also went away.","reference",
 mods("qiskit.qasm","qiskit.converters.ast_to_dag","qiskit.converters.ast_to_dag.ast_to_dag"),
 "Before: `from qiskit.qasm import Qasm; ast = Qasm(data=s).parse(); dag = ast_to_dag(ast)` -> After: `qc = QuantumCircuit.from_qasm_str(s)` (or `qiskit.qasm2.loads(s)`), then `dag = circuit_to_dag(qc)`.",
 [N+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (upgrade_qasm)"],None)
# 16 metadata
add("`QuantumCircuit.metadata` now always returns a dict and can only be set to a dict (setting `None` raises TypeError); default was `None`. At 0.23.2 the setter accepts `None`, at 1.3.2 `if not isinstance(metadata, dict): raise TypeError`. Introduced in 0.24 and finalised in 1.0 (rollup removals).","reference",
 members(QC,["metadata"]),
 "Before: `qc.metadata = None` / `if qc.metadata is None:` -> After: `qc.metadata = {}` / `if not qc.metadata:`.",
 [N+"0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_circuits)"],None)
# 17 DAG metadata
add("The default value of `metadata` on `DAGCircuit` and `DAGDependency` changed from `None` to `{}` (0.24). Verified: 0.23.2 `self.metadata = None`; 1.3.2 `DAGDependency.metadata = {}` and Rust `DAGCircuit` initialises a dict.","read",
 [T("qiskit.dagcircuit.DAGCircuit","metadata"),T("qiskit.dagcircuit.DAGDependency","metadata")],
 "Before: `if dag.metadata is None:` -> After: `if not dag.metadata:`.",
 [N+"0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml"],"attribute_type_change")
# 18 DAGDepNode.condition
add("The deprecated `condition` constructor keyword and attribute of `DAGDepNode` were removed (0.24). At 0.23.2 `__init__` has `condition=None`; at 1.3.2 it does not.","reference",
 [T("qiskit.dagcircuit.DAGDepNode","condition"),T("qiskit.dagcircuit.DAGDepNode","__init__"),T("qiskit.dagcircuit.dagdepnode.DAGDepNode","condition"),T("qiskit.dagcircuit.dagdepnode.DAGDepNode","__init__")],
 "Before: `node.condition` -> After: `node.op.condition` (for op nodes); drop the `condition=` argument when constructing.",
 [N+"0.24/6110-709f6fa891bdb26b.yaml (upgrade)"],"optional_param_removal")
# 19 ancilla props
add("`IntegerComparator.num_ancilla_qubits` and `PolynomialPauliRotations.num_ancilla_qubits` were removed (note 1.0 / 0.45); the properties exist at 0.23.2 and not at 1.3.2.","reference",
 [T("qiskit.circuit.library.IntegerComparator","num_ancilla_qubits"),T("qiskit.circuit.library.arithmetic.IntegerComparator","num_ancilla_qubits"),T("qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator","num_ancilla_qubits"),
  T("qiskit.circuit.library.PolynomialPauliRotations","num_ancilla_qubits"),T("qiskit.circuit.library.arithmetic.PolynomialPauliRotations","num_ancilla_qubits"),T("qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations","num_ancilla_qubits")],
 "Before: `circ.num_ancilla_qubits` -> After: `circ.num_ancillas`.",
 [N+"1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml (upgrade_circuits)",N+"0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"],"field_removal")
# 20 Bit.register/index
BITS=["qiskit.circuit.Bit","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.AncillaQubit","qiskit.circuit.bit.Bit","qiskit.circuit.quantumregister.Qubit","qiskit.circuit.classicalregister.Clbit"]
add("`Bit.register` and `Bit.index` (and thus `Qubit`/`Clbit`/`AncillaQubit` ones) were removed in Qiskit 1.0; defined at 0.23.2 `qiskit/circuit/bit.py`, absent at 1.3.2.","reference",
 members(BITS,["register","index"]),
 "Before: `qubit.index` / `qubit.register` -> After: `qc.find_bit(qubit).index` and `qc.find_bit(qubit).registers` (list of (register, index) pairs).",
 [N+"1.0/fixes_10744-83e5f33f5db74a22.yaml (upgrade_circuits)"],"field_removal")
# 21 name_format
add("`Register.name_format` was removed in Qiskit 1.0 (present at 0.23.2 `qiskit/circuit/register.py`, absent at 1.3.2).","reference",
 members(["qiskit.circuit.Register","qiskit.circuit.register.Register","qiskit.QuantumRegister","qiskit.ClassicalRegister","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister"],["name_format"]),
 "No replacement needed: there is no register-name restriction any more (the old regex was `[a-z][a-zA-Z0-9_]*`).",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_circuits)"],"field_removal")
# 22 Target.aquire_alignment
add("`Target.aquire_alignment` (misspelled attribute / constructor keyword) was removed in Qiskit 1.0; 0.23.2 `Target.__init__` takes `aquire_alignment`, 1.3.2 takes `acquire_alignment`.","reference",
 [T("qiskit.transpiler.Target","aquire_alignment"),T("qiskit.transpiler.Target","__init__"),T("qiskit.transpiler.target.Target","aquire_alignment"),T("qiskit.transpiler.target.Target","__init__")],
 "Before: `Target(aquire_alignment=16)` / `target.aquire_alignment` -> After: `Target(acquire_alignment=16)` / `target.acquire_alignment`.",
 [N+"1.0/deprecate_aquire_alignment-28f64480ed838328.yaml (upgrade_transpiler)"],"field_removal")
# 23 Clifford indexing
add("`Clifford.__getitem__` / `__setitem__` (indexing of a Clifford) were removed in Qiskit 1.0 (defined at 0.23.2, absent at 1.3.2).","reference",
 [T("qiskit.quantum_info.Clifford","__getitem__"),T("qiskit.quantum_info.Clifford","__setitem__"),T("qiskit.quantum_info.operators.symplectic.clifford.Clifford","__getitem__"),T("qiskit.quantum_info.operators.symplectic.clifford.Clifford","__setitem__")],
 "Before: `cliff[i]` -> After: `cliff.tableau[i]` (index or iterate through `Clifford.tableau`).",
 [N+"1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml (upgrade_quantum_info)"],"method_removal",True,"Subscript expressions (`cliff[i]`) may not be matched by a member pattern; review every use of Clifford objects by hand.")
# 24 ScheduleBlock
add("`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` were removed in Qiskit 1.0 (defined at 0.23.2 `qiskit/pulse/schedule.py`, absent at 1.3.2).","reference",
 members(["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"],["scoped_parameters","search_parameters"]),
 "Use `ScheduleBlock.parameters`, and iterate `ScheduleBlock.references` comparing against the sub-reference `.parameters` when needing to know which subroutine uses a parameter.",
 [N+"1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml (upgrade)","https://github.com/Qiskit/qiskit/issues/11654"],"method_removal")
# 25 subgraph
add("`CouplingMap.subgraph` was removed (0.45); present at 0.23.2 `coupling.py`, absent at 1.3.2 where `CouplingMap.reduce` exists.","reference",
 members(["qiskit.transpiler.CouplingMap","qiskit.transpiler.coupling.CouplingMap"],["subgraph"]),
 "Before: `cmap.subgraph(nodes)` -> After: `cmap.reduce(nodes)` (note: reduce(mapping, check_if_connected=True) also has a different signature).",
 [N+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],"method_removal")
# 26 Pauli ctor
add("`Pauli.__init__` no longer accepts the separate `x`/`z` arrays or the `label` keyword (removed in 0.45); 0.23.2 signature `(data=None, x=None, *, z=None, label=None)`, 1.3.2 `(data=None)`.","call",
 [T("qiskit.quantum_info.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.pauli.Pauli","__init__"),T("qiskit.quantum_info.operators.Pauli","__init__")],
 "Before: `Pauli(z, x)` / `Pauli(label='XYZ')` -> After: `Pauli((z, x))` (optionally `(z, x, phase)`) / `Pauli('XYZ')`.",
 [N+"0.45/remove_8070-09b64e3a2aca1c2d.yaml"],"optional_param_removal")
# 27 operators.pauli module
add("Importing from `qiskit.quantum_info.operators.pauli` is no longer possible (removed 0.45; file absent at 1.3.2).","import",
 mods("qiskit.quantum_info.operators.pauli"),"Before: `from qiskit.quantum_info.operators.pauli import Pauli` -> After: `from qiskit.quantum_info import Pauli`.",
 [N+"0.45/remove_8070-09b64e3a2aca1c2d.yaml"],None)
# 28 tables
add("`PauliTable`, `StabilizerTable`, `random_pauli_table`, `random_stabilizer_table` were removed in 0.45 (files absent at 1.3.2).","reference",
 mods("qiskit.quantum_info.PauliTable","qiskit.quantum_info.StabilizerTable","qiskit.quantum_info.random_pauli_table","qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table","qiskit.quantum_info.operators.symplectic.random.random_pauli_table","qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table","qiskit.quantum_info.operators.symplectic.PauliTable","qiskit.quantum_info.operators.symplectic.StabilizerTable","qiskit.quantum_info.operators.PauliTable","qiskit.quantum_info.operators.StabilizerTable"),
 "Before: `PauliTable.from_labels(..)` -> After: `PauliList(..)`; `random_pauli_table(n)` -> `random_pauli_list(n)`; `StabilizerTable` -> `PauliList`/`StabilizerState`; `random_stabilizer_table` -> `random_pauli_list`.",
 [N+"0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",N+"0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],None,True,"The notes name PauliList/random_pauli_list as the replacements but StabilizerTable -> ? is not spelled out; the exact conversion depends on usage.")
# 29 pauli_basis
add("`pauli_basis` no longer accepts `pauli_list` (removed 0.45; 0.23.2 `pauli_basis(num_qubits, weight=False, pauli_list=None)`; always returns a PauliList).","call",
 mods("qiskit.quantum_info.pauli_basis","qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis","qiskit.quantum_info.operators.symplectic.pauli_basis","qiskit.quantum_info.operators.pauli_basis"),
 "Before: `pauli_basis(n, pauli_list=True)` -> After: `pauli_basis(n)` (PauliList is the only return type).",
 [N+"0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],"optional_param_removal")
# 30 quantum_info.synthesis
add("The package `qiskit.quantum_info.synthesis` and its re-exports from `qiskit.quantum_info` were removed in Qiskit 1.0 (absent at 1.3.2; `qiskit.quantum_info.__init__` no longer exports them). `OneQubitEulerDecomposer`, `TwoQubitBasisDecomposer`, `XXDecomposer`, `two_qubit_cnot_decompose` moved to `qiskit.synthesis`; `decompose_clifford`, `decompose_cnotdihedral` were replaced; `cnot_rxx_decompose` was dropped. The internal `TwoQubitWeyl*Equiv` subclasses of that module are gone as well (TwoQubitWeylDecomposition no longer specialises into subclasses since 1.1), and the `target=` call alias of `TwoQubitBasisDecomposer.__call__` was removed (new name `unitary`).","reference",
 mods("qiskit.quantum_info.synthesis","qiskit.quantum_info.OneQubitEulerDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer","qiskit.quantum_info.XXDecomposer","qiskit.quantum_info.two_qubit_cnot_decompose","qiskit.quantum_info.decompose_clifford","qiskit.quantum_info.decompose_cnotdihedral","qiskit.quantum_info.operators.symplectic.clifford_circuits.decompose_clifford"),
 "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose` -> After: `from qiskit.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose`; `decompose_clifford(c)` -> `qiskit.synthesis.synth_clifford_full(c)`; `decompose_cnotdihedral(e)` -> `qiskit.synthesis.synth_cnotdihedral_full(e)`; `decomposer(target=u)` -> `decomposer(u)` / `decomposer(unitary=u)`.",
 [N+"1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml (upgrade_quantum_info)",N+"1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler)",N+"1.1/rust-two-qubit-weyl-ec551f3f9c812124.yaml"],"alias_removal")
# 31 transpiler.synthesis
add("The module `qiskit.transpiler.synthesis` was removed in Qiskit 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.transpiler.synthesis"),
 "`qiskit.transpiler.synthesis.aqc` -> `qiskit.synthesis.unitary.aqc` (except `AQCSynthesisPlugin` -> `qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin`); `graysynth` -> `qiskit.synthesis.synth_cnot_phase_aam`; `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`.",
 [N+"1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml (upgrade_transpiler)"],None)
# 32 Unroller
add("The `Unroller` transpiler pass was removed in Qiskit 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.transpiler.passes.Unroller","qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller"),
 "Before: `Unroller(basis_gates)` -> After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib` (arguments differ: both new passes need an EquivalenceLibrary).",
 [N+"1.0/remove-deprecated-unroller-4693330708c681e0.yaml (upgrade_transpiler)"],"class_removal")
# 33 CXDirection
add("`CXDirection` and `CheckCXDirection` transpiler passes were removed in 0.45 (absent at 1.3.2).","reference",
 mods("qiskit.transpiler.passes.CXDirection","qiskit.transpiler.passes.CheckCXDirection","qiskit.transpiler.passes.utils.CXDirection","qiskit.transpiler.passes.utils.CheckCXDirection","qiskit.transpiler.passes.utils.cx_direction","qiskit.transpiler.passes.utils.check_cx_direction"),
 "Before: `CXDirection(coupling_map)` / `CheckCXDirection(coupling_map)` -> After: `GateDirection(coupling_map)` / `CheckGateDirection(coupling_map)`.",
 [N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"class_removal")
# 34 other passes
add("Transpiler passes `NoiseAdaptiveLayout` (and the layout_method plugin `\"noise_adaptive\"`), `CrosstalkAdaptiveSchedule`, `BIPMapping`, and `LinearFunctionsSynthesis` were removed (BIPMapping in 0.45, others in 1.0); none exist at 1.3.2.","reference",
 mods("qiskit.transpiler.passes.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule","qiskit.transpiler.passes.BIPMapping","qiskit.transpiler.passes.routing.BIPMapping","qiskit.transpiler.passes.routing.bip_mapping","qiskit.transpiler.passes.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"),
 "`LinearFunctionsSynthesis(basis)` -> `HighLevelSynthesis` (thin wrapper before). `NoiseAdaptiveLayout` -> `VF2Layout` / `VF2PostLayout`; `BIPMapping` -> external package `qiskit-bip-mapper`. `CrosstalkAdaptiveSchedule` has no replacement (use Qiskit 0.46.x).",
 [N+"1.0/remove-old-noise-passes-7e157023a04f5f16.yaml (upgrade_transpiler)",N+"0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler)"],"class_removal")
# 35 import paths
add("Import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `qiskit.transpiler.passes.scheduling.rzx_templates` were removed in 1.0.","import",
 mods("qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"),
 "Import `RZXCalibrationBuilder`, `RZXCalibrationBuilderNoEcho` and `rzx_templates` directly from `qiskit.transpiler.passes`.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler)"],"alias_removal")
# 36 RZX
add("`RZXCalibrationBuilder` no longer accepts `qubit_channel_mapping` (removed 0.45). 0.23.2 `__init__(instruction_schedule_map, qubit_channel_mapping, verbose, target)`; 1.3.2 `(instruction_schedule_map, verbose, target)`.","call",
 [T("qiskit.transpiler.passes.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","__init__"),T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.calibration.RZXCalibrationBuilderNoEcho","__init__"),T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilderNoEcho","__init__")],
 "Remove the `qubit_channel_mapping` argument (the note gives no replacement); note that a positional second argument now binds `verbose`.",
 [N+"0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"],"optional_param_removal")
# 37 PassManager.append/replace
PM=["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager"]
add("The keyword sugar on `PassManager.append`/`replace` (`condition=`, `do_while=`, `max_iteration=`, other flow-controller kwargs) was removed in Qiskit 1.0; the 1.3.2 signatures are `append(passes)` and `replace(index, passes)`.","call",
 members(PM+["qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"],["append","replace"]),
 "Before: `pm.append(my_pass, condition=cond, do_while=dw)` -> After: `from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))`. `max_iteration` has no replacement argument.",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler)"],"optional_param_removal",True,"No evidence-backed argFilter: the break only affects calls passing condition/do_while/max_iteration (keyword or positional max_iteration), which a single filter cannot express; the agent must check each call at repair time.")
# 38 passes()
add("`PassManager.passes` and `StagedPassManager.passes` (list-of-dict description of passes) were removed in 1.0.","reference",
 members(PM+["qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"],["passes"],False),
 "Before: `pm.passes()` -> After: `pm.to_flow_controller().tasks` (tuple of linearised base tasks).",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler)"],"method_removal")
# 39 flow controllers
add("`FlowController`, `FencedObject`/`FencedPropertySet`/`FencedDAGCircuit`, `RunningPassManager` and the `.append` method of `ConditionalController`/`DoWhileController`/`FlowControllerLinear` were removed (1.0; flow controllers' iteration since 0.45); `fencedobjs.py` and `runningpassmanager.py` are absent at 1.3.2 and `FlowController` is no longer defined in `qiskit/passmanager/flow_controllers.py`.","reference",
 mods("qiskit.passmanager.flow_controllers.FlowController","qiskit.passmanager.FlowController","qiskit.transpiler.fencedobjs","qiskit.transpiler.runningpassmanager")+
 members(["qiskit.passmanager.ConditionalController","qiskit.passmanager.DoWhileController","qiskit.passmanager.FlowControllerLinear","qiskit.passmanager.flow_controllers.ConditionalController","qiskit.passmanager.flow_controllers.DoWhileController","qiskit.passmanager.flow_controllers.FlowControllerLinear"],["append"],False),
 "Pass the task pipeline when instantiating the controller (`ConditionalController(passes, condition=...)`, `PassManager(controller)`); `RunningPassManager` -> `PassManager.to_flow_controller()`; Fenced objects have no replacement (they were unused protection wrappers).",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (upgrade_transpiler)",N+"0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"],"class_removal")
# 40 tools
add("The `qiskit.tools` package (incl. `jupyter`, `monitor`, `events`/`progressbar`, `visualization`, `parallel_map`) was removed in 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.tools"),
 "Before: `from qiskit.tools import parallel_map` -> After: `from qiskit.utils import parallel_map`; `qiskit.tools.visualization` -> `qiskit.visualization`; `qiskit.tools.jupyter`/`monitor` -> `qiskit_ibm_provider.jupyter` / no equivalent in Qiskit; `progressbar` -> e.g. `tqdm`.",
 [N+"1.0/remove-tools-2d13fc5ec1f45336.yaml (upgrade_misc)",N+"1.0/remove-ibmq-4bb57a04991da9af.yaml (upgrade_misc)"],None)
# 41 test
add("`qiskit.test` (including `qiskit.test.mock`, `QiskitTestCase`) is no longer a public module and was removed in 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.test"),"No replacement is provided; copy any needed test helpers into the client's own test harness. `qiskit.test.mock` imports -> `qiskit.providers.fake_provider` (moved to `qiskit_ibm_runtime.fake_provider`, see the fake provider BC).",
 [N+"1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml (upgrade_misc)",N+"1.0/remove-ibmq-4bb57a04991da9af.yaml (upgrade_misc)"],None)
# 42 fake provider
FP="qiskit.providers.fake_provider."
fake_names="""FakeAlmaden FakeAlmadenV2 FakeArmonk FakeArmonkV2 FakeAthens FakeAthensV2 FakeAuckland FakeBelem FakeBelemV2 FakeBoeblingen FakeBoeblingenV2 FakeBogota FakeBogotaV2 FakeBrooklyn FakeBrooklynV2 FakeBurlington FakeBurlingtonV2 FakeCairo FakeCairoV2 FakeCambridge FakeCambridgeAlternativeBasis FakeCambridgeV2 FakeCasablanca FakeCasablancaV2 FakeEssex FakeEssexV2 FakeGeneva FakeGuadalupe FakeGuadalupeV2 FakeHanoi FakeHanoiV2 FakeJakarta FakeJakartaV2 FakeJohannesburg FakeJohannesburgV2 FakeKolkata FakeKolkataV2 FakeLagos FakeLagosV2 FakeLima FakeLimaV2 FakeLondon FakeLondonV2 FakeManhattan FakeManhattanV2 FakeManila FakeManilaV2 FakeMelbourne FakeMelbourneV2 FakeMontreal FakeMontrealV2 FakeMumbai FakeMumbaiV2 FakeNairobi FakeNairobiV2 FakeOslo FakeOurense FakeOurenseV2 FakeParis FakeParisV2 FakePerth FakePoughkeepsie FakePoughkeepsieV2 FakePrague FakeQuito FakeQuitoV2 FakeRochester FakeRochesterV2 FakeRome FakeRomeV2 FakeRueschlikon FakeSantiago FakeSantiagoV2 FakeSherbrooke FakeSingapore FakeSingaporeV2 FakeSydney FakeSydneyV2 FakeTenerife FakeTokyo FakeToronto FakeTorontoV2 FakeValencia FakeValenciaV2 FakeVigo FakeVigoV2 FakeWashington FakeWashingtonV2 FakeYorktown FakeYorktownV2""".split()
extra="FakeProvider FakeProviderFactory FakeProviderForBackendV2 FakeBackendV2 FakeBackend5QV2 FakeBackendV2LegacyQubitProps FakeBackendSimple FakeQasmSimulator FakeJob FakeQobj FakeMumbaiFractionalCX ConfigurableFakeBackend".split()
add("Most of `qiskit.providers.fake_provider` was removed in Qiskit 1.0 and migrated to `qiskit_ibm_runtime.fake_provider`: `FakeProvider*`, every named fake backend (`FakeVigo`, `FakeSherbrooke`, ... and their `V2` variants, the `backends` package), `FakeBackendV2`, `FakeBackend5QV2`, `FakeBackendSimple`, `FakeQasmSimulator`, `FakeJob`, `FakeQobj`, `ConfigurableFakeBackend`. At 1.3.2 the package only exports FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and GenericBackendV2.","reference",
 mods(FP+"backends",FP+"fake_provider",FP+"fake_backend_v2",FP+"fake_job",FP+"fake_qobj",FP+"fake_qasm_simulator",FP+"fake_mumbai_v2",FP+"utils.configurable_backend")+[T(FP+n) for n in fake_names+extra],
 "Before: `from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke` -> After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke`. `FakeBackend5QV2()` -> `GenericBackendV2(num_qubits=5)` (generates generic properties, results differ).",
 [N+"1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml (upgrade_providers)",N+"1.0/remove-configfake-c009f3d28b4fa12b.yaml (upgrade_providers)",N+"0.24/rename-fake-backends-b08f8a66bc19088b.yaml"],None,True,"Whether every individual fake backend name exists in qiskit_ibm_runtime.fake_provider cannot be verified from this repository; the note states the import path replacement generally. Pulse simulation with fake backends is no longer supported.")
# 43 pulse
PL="qiskit.pulse.library."
add("Removed in Qiskit 1.0 from `qiskit.pulse`: the discrete pulse library (`qiskit.pulse.library.discrete` and the lowercase functions `constant`, `zero`, `square`, `sawtooth`, `triangle`, `cos`, `sin`, `gaussian`, `gaussian_deriv`, `sech`, `sech_deriv`, `gaussian_square`, `drag`), `ParametricPulse`, and the `Call` instruction; all absent at 1.3.2.","reference",
 mods(PL+"discrete",PL+"parametric_pulses",PL+"ParametricPulse","qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call","qiskit.pulse.Call")+[T(PL+n) for n in "constant zero square sawtooth triangle cos sin gaussian gaussian_deriv sech sech_deriv gaussian_square drag".split()],
 "Discrete pulses -> the `SymbolicPulse` counterpart (e.g. `gaussian(...)` waveform -> `pulse.Gaussian(duration, amp, sigma)`); `ParametricPulse` -> `SymbolicPulse`; `Call` has no replacement (call a `ScheduleBlock` via `pulse.call`, which creates a `Reference`).",
 [N+"1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml (upgrade_pulse)",N+"1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml (upgrade_pulse)",N+"1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml (upgrade_pulse)"],None,True,"The note for discrete pulses defers to the 0.46 release notes for the per-function SymbolicPulse mapping; not mirrored in this repository.")
PB="qiskit.pulse.builder."
add("Pulse builder functions that inject circuits/gates were removed in 1.0: `call_gate`, `cx`, `u1`, `u2`, `u3`, `x`, `active_transpiler_settings`, `active_circuit_scheduler_settings`, `transpiler_settings`, `circuit_scheduler_settings`; the `default_transpiler_settings` and `default_circuit_scheduler_settings` arguments of `pulse.build` were removed too (old `build` had them; 1.3.2 `build(backend, schedule, name, default_alignment)`).","reference",
 [T(PB+n) for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()]+[T("qiskit.pulse."+n) for n in "call_gate cx u1 u2 u3 x active_transpiler_settings active_circuit_scheduler_settings transpiler_settings circuit_scheduler_settings".split()]+[T("qiskit.pulse.builder.build"),T("qiskit.pulse.build")],
 "Build the schedule from a full schedule context: `sched = schedule(qc, backend)` or `backend.defaults().instruction_schedule_map.get('x', (0,))` / `backend.target['x'][(0,)].calibration`, then `with pulse.build(backend) as s: pulse.call(sched)`.",
 [N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (upgrade)"],None)
add("`to_dict` of `AlignmentKind`, `AlignEquispaced` and `AlignFunc`, the public conversion methods of `InstructionToQobjConverter`/`QobjToInstructionConverter` (`convert_acquire`, `convert_bundled_acquires`, `convert_set_frequency`, ..., `bind_pulse`, `convert_parametric`, `convert_snapshot`) were removed (0.45 / 1.0).","reference",
 members(["qiskit.pulse.transforms.AlignmentKind","qiskit.pulse.transforms.AlignEquispaced","qiskit.pulse.transforms.AlignFunc","qiskit.pulse.transforms.alignments.AlignmentKind","qiskit.pulse.transforms.alignments.AlignEquispaced","qiskit.pulse.transforms.alignments.AlignFunc"],["to_dict"])+
 members(["qiskit.qobj.converters.InstructionToQobjConverter","qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"],"convert_acquire convert_bundled_acquires convert_set_frequency convert_shift_frequency convert_set_phase convert_shift_phase convert_delay convert_play convert_snapshot".split())+
 members(["qiskit.qobj.converters.QobjToInstructionConverter","qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"],"convert_acquire convert_set_phase convert_shift_phase convert_set_frequency convert_shift_frequency convert_delay bind_pulse convert_parametric convert_snapshot".split()),
 "Call the converter instance as a function (`converter(shift, instruction)`) instead of the removed per-type public methods; `to_dict` has no replacement.",
 [N+"1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml (upgrade_pulse)",N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"method_removal")
# 44 visualization
VZ="qiskit.visualization."
add("`rho` argument of `plot_state_hinton`, `plot_bloch_multivector`, `plot_state_city`, `plot_state_paulivec`, `plot_state_qsphere` was removed (0.45); the argument is now `state` (e.g. 1.3.2 `plot_state_hinton(state, title='', ...)`).","call",
 [T(VZ+n) for n in "plot_state_hinton plot_bloch_multivector plot_state_city plot_state_paulivec plot_state_qsphere".split()]+[T(VZ+"state_visualization."+n) for n in "plot_state_hinton plot_bloch_multivector plot_state_city plot_state_paulivec plot_state_qsphere".split()],
 "Before: `plot_state_city(rho=state)` -> After: `plot_state_city(state=state)` (or pass it positionally).",
 [N+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],"optional_param_removal",argf={"keywords":["rho"]})
add("Removed from `qiskit.visualization` in 0.45/1.0: `qiskit.visualization.qcstyle`, the legacy pulse drawer (`qiskit.visualization.pulse`, `SchedStyle`, `PulseStyle`, `interp1d`, `step_wise`, `linear`, `cubic_spline`), `state_visualization.num_to_latex_ket`, `numbers_to_latex_terms`, and the `QiskitTimelineStyle` key `link_interval_dt`.","reference",
 mods(VZ+"qcstyle",VZ+"pulse",VZ+"PulseStyle",VZ+"SchedStyle",VZ+"step_wise",VZ+"linear",VZ+"cubic_spline",VZ+"interpolation",VZ+"state_visualization.num_to_latex_ket",VZ+"state_visualization.numbers_to_latex_terms"),
 "`qiskit.visualization.qcstyle` -> `qiskit.visualization.circuit.qcstyle`; legacy pulse drawer -> `qiskit.visualization.pulse_drawer`; `num_to_latex_ket`/`numbers_to_latex_terms` -> Sympy `nsimplify` and `latex`; timeline style key `link_interval_dt` -> `link_interval_percent`.",
 [N+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (upgrade_visualization)",N+"1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml (upgrade_visualization)",N+"1.0/fix_11143-d32a262538873a9d.yaml (upgrade_visualization)",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_visualization)"],None)
add("`plot_histogram` no longer accepts a `QuasiDistribution`, `ProbDistribution` or distribution dict via `data` (removed 1.0; 1.3.2 signature `plot_histogram(data, figsize, color, number_to_keep, sort, target_string, legend, bar_labels, title, ax, filename)`).","call",
 [T(VZ+"plot_histogram"),T(VZ+"counts_visualization.plot_histogram")],
 "Before: `plot_histogram(prob_distribution)` -> After: `plot_distribution(prob_distribution)` (from `qiskit.visualization`).",
 [N+"1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml (upgrade_visualization)"],None)
add("`plot_gate_map`, `plot_coupling_map`, `plot_error_map` and `plot_circuit_layout` now require the external `graphviz` binaries to be installed (0.45).","call",
 [T(VZ+n) for n in "plot_gate_map plot_coupling_map plot_error_map plot_circuit_layout".split()],
 "Install graphviz (https://graphviz.org/download/) in the runtime environment.",
 [N+"0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"],None)
# 45 qpy
add("The module `qiskit.circuit.qpy_serialization` was removed in 1.0 (absent at 1.3.2).","reference",
 mods("qiskit.circuit.qpy_serialization"),
 "Before: `from qiskit.circuit.qpy_serialization import dump, load` -> After: `from qiskit import qpy; qpy.dump(...)`, `qpy.load(...)`.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_qpy)"],None)
add("The `circuits` keyword alias of `qpy.dump` was removed (0.45): 0.23.2 has `@deprecate_arguments({\"circuits\": \"programs\"}) def dump(programs, file_obj, metadata_serializer)`, 1.3.2 has no such alias.","call",
 [T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
 "Before: `qpy.dump(circuits=qc, file_obj=f)` -> After: `qpy.dump(programs=qc, file_obj=f)`.",
 [N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"optional_param_removal",argf={"keywords":["circuits"]})
add("The default QPY format version emitted by `qpy.dump` increased from 8 (0.25) through 11 (1.0) to 13 (1.3.0); payloads written with defaults at 1.3.2 can only be loaded by Qiskit >= 1.3.0. 0.23.2 `dump` has no `version` argument; 1.3.2 has `version=common.QPY_VERSION`.","call",
 [T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
 "If another reader runs an older Qiskit, pass `version=<older QPY version>` to `qpy.dump` (see the qpy_compatibility table).",
 [N+"1.3/add-qpy-v13-3b22ae33045af6c1.yaml (upgrade_qpy)",N+"1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml (upgrade_qpy)",N+"0.25/qpy-layout-927ab34f2b47f4aa.yaml"],None)
TR=["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"]
GP=["qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.generate_preset_pass_manager"]
# 46 singleton
G=["XGate","YGate","ZGate","HGate","IGate","SGate","SdgGate","TGate","TdgGate","SXGate","SXdgGate","SwapGate","iSwapGate","DCXGate","ECRGate","CXGate","CCXGate","CYGate","CZGate","CHGate","CSGate","CSdgGate","CSwapGate","CSXGate","C3SXGate","C3XGate","C4XGate","RCCXGate","RC3XGate"]
GE=[]
for g in G:
    GE+= ["qiskit.circuit.library."+g]
add("Since 0.45 the standard-library gates (X, Y, Z, H, I, S, Sdg, T, Tdg, SX, SXdg, Swap, iSwap, DCX, ECR, CX, CCX, CY, CZ, CH, CS, CSdg, CSwap, CSX, C3SX, C3X, C4X, RCCX, RC3X) are singletons: `label`, `condition`, `duration`, `unit` (and `ctrl_state` for controlled gates) can no longer be set after construction (a `TypeError` is raised; `qiskit/circuit/singleton.py` at 1.3.2 documents this), instances are shared between circuit operations, and `type(XGate()) is XGate` no longer holds. In 1.0 `Measure` and `Reset` became immutable singletons likewise.","write",
 members(GE+["qiskit.circuit.Measure","qiskit.circuit.Reset"],["label","duration","unit","condition"])+members([e for e in GE if "C" in e.split(".")[-1][:1] or e.endswith("CCXGate")],["ctrl_state"]),
 "Before: `g = XGate(); g.label = 'a'` -> After: `g = XGate(label='a')` or `g = XGate().to_mutable(); g.label = 'a'`; `g.condition = c` -> `g.c_if(reg, val)`; use `gate.base_class` / `isinstance` instead of `type(gate) is XGate`; use `Instruction.mutable` to check mutability.",
 [N+"0.45/singletons-83782de8bd062cbc.yaml",N+"1.0/singletonize-instructions-78723f68cd0ac03f.yaml (upgrade_circuits)"],None)
# 47 transpile broadcast
add("Passing lists of argument values to `transpile` (broadcasting each list entry to the corresponding circuit) was removed in 0.25 (deprecated in 0.23.0; the 0.23.2 docstring still documents the deprecated broadcast). Only the circuit list in the first positional argument is still accepted.","call",
 [T(x) for x in TR],
 "Before: `transpile([qc]*6, coupling_map=cmaps)` -> After: `[transpile(qc, coupling_map=cm) for cm in cmaps]` (optionally with `qiskit.utils.parallel_map`).",
 [N+"0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml"],None,True,"No evidence-backed argFilter: the break depends on an argument being a list of per-circuit values, which cannot be written as an arity/keyword/omits condition. Review every `transpile` call that passes a list for a non-circuit argument.")
# 48 faulty qubits
add("`transpile` no longer remaps qubits automatically when the `BackendV1` / `backend_properties` flags qubits or gates as faulty (0.24).","call",
 [T(x) for x in TR],
 "Filter the faulty qubits and gates out of `coupling_map` and `backend_properties` manually and remap the output; no code snippet is given in the note.",
 [N+"0.24/remove-faulty-qubits-support-00850f69185c365e.yaml (upgrade)"],None,True,"The note gives no replacement code; the fix depends on the backend and how the faulty-qubit information is used.")
# 49 qubits_initially_zero
add("`transpile` (and the high-level synthesis it runs) now assumes input qubits start in |0> (new parameter `qubits_initially_zero=True`, 1.3). At 0.23.2 `transpile` has no such parameter.","call",
 [T(x) for x in TR]+[T(x) for x in GP],
 "To keep the old assumption-free behaviour pass `qubits_initially_zero=False` to `transpile`.",
 [N+"1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml (upgrade_transpiler)"],"optional_param_addition")
# 50 generate_preset approx
add("The default `approximation_degree` of `generate_preset_pass_manager` changed from `None` to `1.0` (1.0): 0.23.2 `approximation_degree=None`, 1.3.2 `approximation_degree=1.0`.","call",
 [T(x) for x in GP],
 "Before: `generate_preset_pass_manager(3, backend)` (implicit approximation) -> After: pass `approximation_degree=None` explicitly to keep the old behaviour.",
 [N+"1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml (upgrade_transpiler)"],"default_value_change",
 argf={"omits":[{"name":"approximation_degree","position":14}]})
# 51 convert_to_target
add("Defaults of `convert_to_target` changed (1.0): `add_delay` False -> True, and a new `filter_faulty=True`. 0.23.2 `convert_to_target(configuration, properties, defaults, custom_name_mapping, add_delay=False)`; 1.3.2 adds `filter_faulty: bool = True` and `add_delay: bool = True`.","call",
 [T("qiskit.providers.backend_compat.convert_to_target"),T("qiskit.providers.fake_provider.utils.backend_converter.convert_to_target")],
 "To keep the previous result pass `add_delay=False, filter_faulty=False` explicitly.",
 [N+"1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (upgrade_providers)"],"default_value_change",
 argf={"omits":[{"name":"add_delay","position":4}]})
# 52 DAGCircuit None
add("`DAGCircuit.apply_operation_back` / `apply_operation_front` no longer accept `None` for `qargs`/`cargs` (1.0): 0.23.2 normalised `None` to `()`; at 1.3.2 the methods are Rust-implemented and take slices.","call",
 members(["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"],["apply_operation_back","apply_operation_front"]),
 "Before: `dag.apply_operation_back(op, None, None)` -> After: `dag.apply_operation_back(op, (), ())`.",
 [N+"1.0/remove-dag-none-be220777dc246803.yaml (upgrade_transpiler)"],None,True,"The break only affects calls that pass None explicitly; no evidence-backed argFilter can express that.")
# 53 DAG node mutation
add("In 1.3 `DAGCircuit` returns freshly generated `DAGNode` objects: identity (`is`) is no longer preserved and mutating a returned `DAGOpNode` (`node.op = new_op`) no longer updates the DAG.","write",
 [T("qiskit.dagcircuit.DAGOpNode",m) for m in ("op","qargs","cargs")]+[T("qiskit.dagcircuit.dagnode.DAGOpNode",m) for m in ("op","qargs","cargs")],
 "Before: `for node in dag.op_nodes(): node.op = new_op` -> After: `for node in dag.op_nodes(): dag.substitute_node(node, new_op)` (or `substitute_node_with_dag`).",
 [N+"1.3/dag-oxide-60b3d7219cb21703.yaml (upgrade_transpiler)"],None)
# 54 PrimitiveJob
add("`PrimitiveJob` no longer inherits `JobV1` (1.0): 0.23.2 `class PrimitiveJob(JobV1)`, 1.3.2 `class PrimitiveJob(BasePrimitiveJob[ResultT, JobStatus])`; so `isinstance(job, JobV1)` and JobV1-only API no longer apply. Earlier (0.24) `submit()` also stopped blocking: `Sampler.run` / `Estimator.run` return before execution finishes.","reference",
 [T("qiskit.primitives.PrimitiveJob"),T("qiskit.primitives.primitive_job.PrimitiveJob")],
 "Use the `BasePrimitiveJob` interface (`result()`, `status()`, `cancel()`, `done()`, `running()`, ...); call `job.result()` to wait.",
 [N+"1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml (upgrade_primitives)",N+"0.24/primitive-job-submit-a7633872e2ae3c7b.yaml"],"base_class_removal")
# 55 classical function
add("`Int1`, `Int2`, `BooleanFunction`/`BooleanExpression`, `classical_function` can no longer be imported from `qiskit.circuit` (1.0; 0.23.2 lazy-import table lists them, 1.3.2 does not); they need the `tweedledum` package.","reference",
 mods("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.BooleanFunction","qiskit.circuit.BooleanExpression","qiskit.circuit.classical_function"),
 "Before: `from qiskit.circuit import classical_function` -> After: `from qiskit.circuit.classicalfunction import classical_function` (also `Int1`, `Int2` from `qiskit.circuit.classicalfunction.types`; requires `tweedledum`).",
 [N+"1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml (upgrade_circuits)"],"alias_removal")
# 56 QV
add("`QuantumVolume` produces different circuits for a fixed seed (random-number usage changed in 1.1 and again in 1.3), and its internal `UnitaryGate` labels `su4_<seed>` are no longer set (1.1).","call",
 [T("qiskit.circuit.library.QuantumVolume","__init__"),T("qiskit.circuit.library.quantum_volume.QuantumVolume","__init__")],
 "No code change; if exact circuits are required, generate them with the older Qiskit and save with `qpy.dump`; use `Gate.to_matrix()` instead of reading the `su4_*` label.",
 [N+"1.1/qv-perf-be76290f472e4777.yaml (upgrade_circuits)",N+"1.3/add-qv-function-a8990e248d5e7e1a.yaml (upgrade_circuits)"],None)
# 57 transpiler output changes
add("Results of `transpile` and preset pass managers change between releases even for fixed seeds: Sabre RNG/sort changes (0.24), Sabre layout/routing used by default at optimization levels 1 and 2 including control flow (0.25), bounded VF2 trials (0.25), `RemoveResetInZeroState` disabled in presets (0.45), reworked level 2 pipeline (1.1), `PauliEvolutionGate`/`EvolvedOperatorAnsatz`/`PauliFeatureMap` using sqrt(X) basis changes (1.3).","call",
 [T(x) for x in TR]+[T(x) for x in GP],
 "No code change possible; exact old output requires the old Qiskit with `qpy.dump`/`qpy.load`. Tests asserting exact transpiled circuits, gate counts or layouts must be updated.",
 [N+"0.24/sabre-sort-rng-056f26f205e38bab.yaml",N+"0.25/sabre-ctrl-flow-o1-431cd25a19adbcdc.yaml",N+"0.25/preset-pm-vf2-max-trials-958bb8a36fff472f.yaml",N+"0.45/keep-initial-resets-a5f75cb16c8edb57.yaml",N+"1.1/optimization-level2-2c8c1488173aed31.yaml (upgrade_transpiler)",N+"1.3/pauli-evo-plugins-612850146c3f7d49.yaml"],None,True,"Behavioural, nondeterministic-looking output changes: no precise affected-call condition or migration exists in the notes.")
# 58 assemble max_credits etc
add("`max_credits` was removed from `assemble` and from the Qobj configs `QasmQobjConfig`/`PulseQobjConfig` (0.24; 0.23.2 `assemble(..., max_credits=None, ...)`, `QasmQobjConfig(..., max_credits=None)`); absent at 1.3.2.","call",
 [T("qiskit.assemble"),T("qiskit.compiler.assemble"),T("qiskit.compiler.assembler.assemble"),T("qiskit.qobj.QasmQobjConfig","__init__"),T("qiskit.qobj.PulseQobjConfig","__init__"),T("qiskit.qobj.qasm_qobj.QasmQobjConfig","__init__"),T("qiskit.qobj.pulse_qobj.PulseQobjConfig","__init__")],
 "Drop the `max_credits` argument; no alternative is necessary.",
 [N+"0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml"],"optional_param_removal")
# 59 Qobj
add("The class `qiskit.qobj.Qobj` was removed (0.45; absent at 1.3.2).","reference",
 mods("qiskit.qobj.Qobj","qiskit.qobj.common.Qobj"),"Before: `Qobj(...)` -> After: `QasmQobj(...)` or `PulseQobj(...)`.",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"class_removal")
# 60 PulseBackendConfiguration.control
add("`PulseBackendConfiguration.control` no longer accepts `channel` (0.45; 0.23.2 `control(qubits=None, channel=None)`, 1.3.2 `control(qubits=None)`).","call",
 members(["qiskit.providers.models.PulseBackendConfiguration","qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"],["control"]),
 "Before: `config.control(channel=1)` -> After: `config.control(qubits=(0, 1))`.",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"optional_param_removal")
# 61 InstructionDurations.get
add("`InstructionDurations.get` no longer accepts `Qubit` objects for `qubits` (0.45; 0.23.2 `qubits: Union[int, List[int], Qubit, List[Qubit]]`, 1.3.2 `int | list[int]`).","call",
 members(["qiskit.transpiler.InstructionDurations","qiskit.transpiler.instruction_durations.InstructionDurations"],["get"]),
 "Pass integer qubit indices, e.g. `durations.get('cx', [0, 1])` instead of `durations.get('cx', [q0, q1])`.",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],None)
# 62 scheduler utils
add("`qiskit.scheduler.utils` (`format_meas_map`, `measure`, `measure_all`) was removed in 0.45 (absent at 1.3.2).","reference",
 mods("qiskit.scheduler.utils"),
 "Before: `from qiskit.scheduler.utils import measure` -> After: `from qiskit.pulse.macros import measure` (`measure_all` likewise; `format_meas_map` -> `qiskit.pulse.utils.format_meas_map`).",
 [N+"0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml",N+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],None)
# 63 get_vf2_call_limit
add("`qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` was removed in 1.0 (0.23.2 `common.py` defines it; 1.3.2 defines `get_vf2_limits(optimization_level, layout_method, initial_layout)` instead).","reference",
 mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
 "Before: `get_vf2_call_limit(...)` -> After: `get_vf2_limits(optimization_level, layout_method, initial_layout)` returning a `VF2Limits` namedtuple (not a drop-in: the return shape differs).",
 [N+"1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml (upgrade_transpiler)"],"method_removal",True,"The old function's signature/return was not compared in detail; the replacement returns a VF2Limits namedtuple, so the migration depends on how the result was used.")
# 64 fidelity
add("`process_fidelity`, `average_gate_fidelity`, `gate_error`, `diamond_norm` no longer coerce arbitrary inputs to the marked types (removed in 1.0, deprecated 0.25).","call",
 [T("qiskit.quantum_info."+n) for n in ("process_fidelity","average_gate_fidelity","gate_error","diamond_norm")]+[T("qiskit.quantum_info.operators.measures."+n) for n in ("process_fidelity","average_gate_fidelity","gate_error","diamond_norm")],
 "Pass inputs already of the documented types (e.g. `Operator`/`Choi`/`SuperOp`/`Channel`) to each argument directly.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_quantum_info)"],None)
# 65 SuzukiTrotter
add("`SuzukiTrotter(order=<odd number>)` raises `ValueError` instead of a deprecation warning (0.45; 1.3.2 `suzuki_trotter.py` raises `if order > 1 and order % 2 == 1`).","call",
 [T("qiskit.synthesis.SuzukiTrotter","__init__"),T("qiskit.synthesis.evolution.SuzukiTrotter","__init__"),T("qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter","__init__")],
 "Use an even `order` (or 1).",
 [N+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],None)
# 66 InstructionSet
add("`InstructionSet.__init__` no longer accepts `circuit_cregs` (0.25; 0.23.2 `__init__(self, circuit_cregs=None, *, resource_requester=None)`, 1.3.2 keyword-only `resource_requester`).","call",
 [T("qiskit.circuit.InstructionSet","__init__"),T("qiskit.circuit.instructionset.InstructionSet","__init__")],
 "Pass a `resource_requester` callable keyword instead (see the example in the release note).",
 [N+"0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml"],"optional_param_removal")
# 67 Estimator observables? skipped. Metadata of Quasi etc skipped.
# 68 quantum_info.QuantumCircuit.from_qasm? skip
# environment BCs
add("Qiskit 1.3 requires Python >= 3.9 (was >= 3.8 up to 0.45/1.2; Python 3.7 was dropped in 0.25).","environment",None,
 "Run the client on Python 3.9 or newer.",[N+"1.3/py3.9-min-now-c9781484a0eb288e.yaml (upgrade)",N+"0.25/drop-python3.7-8689e1fa349a49df.yaml"],None)
add("Hard runtime dependencies changed: `symengine>=0.11` is now required on all platforms (1.0), `rustworkx>=0.14.0` (1.0), `psutil` was dropped (default `parallel_map` process count may change; set `QISKIT_NUM_PROCS` or `num_processes`), `tweedledum` is optional for `qiskit.circuit.classicalfunction`; `qiskit-aer` and `qiskit-ibmq-provider` are no longer installed with `qiskit` (they were pulled in by the 0.42.0 metapackage) and `qiskit.algorithms` needs `qiskit-algorithms`.","environment",None,
 "Install the needed packages explicitly (`qiskit-aer`, `qiskit-ibm-runtime`/`qiskit-ibm-provider`, `qiskit-algorithms`, `tweedledum`, `symengine>=0.11`) and let pip resolve `rustworkx>=0.14`.",
 [N+"1.0/platform-support-f7f693aaf5dec044.yaml (upgrade)",N+"1.0/symengine_1-c907ed541eeb9a02.yaml (upgrade)",N+"1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml (upgrade)",N+"1.0/psutil-dependancy-removed-bf5366f516d92378.yaml (upgrade)",N+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (upgrade_misc)"],None,True,"The 0.42.0 `qiskit` metapackage requirements (qiskit-aer, qiskit-ibmq-provider pins) are not part of the library clone (tag 0.23.2 is qiskit-terra), so the exact set of dropped transitive installs is inferred from the release notes only.")
add("Building Qiskit from source requires Rust >= 1.70 (MSRV raised from 1.56.1 in 0.23 through 1.61/1.64 to 1.70).","environment",None,
 "Install Rust >= 1.70 when building from the sdist.",[N+"1.0/bump-msrv-f1449061b057cac5.yaml (upgrade)",N+"0.45/rust-1.64-add4a4a8e5ce9786.yaml",N+"0.24/bump-msrv-f6f2bd42b9636b5e.yaml"],None)

json.dump({"breaking_changes":BCS},open("/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.42.0-1.3.2__r2/work/bc_final_list.json","w"),indent=1)
print(len(BCS))
