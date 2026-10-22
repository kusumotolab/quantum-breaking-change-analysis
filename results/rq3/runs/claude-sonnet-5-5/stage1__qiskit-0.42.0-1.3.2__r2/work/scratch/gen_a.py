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
