import json, re, subprocess, sys

LIB = "/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.1__r3/library"
WORK = "/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.1__r3/work"
OLD, NEW = "0.25.0", "1.0.1"

notes = {}
for l in open(WORK + "/scratch/notes2.txt"):
    if l.startswith("====="):
        p = l[6:].strip()
        notes[p.split("/")[-1]] = p


def N(prefix, sect=None):
    hits = [p for k, p in notes.items() if k.startswith(prefix)]
    assert len(hits) == 1, (prefix, hits)
    return hits[0] + (f" ({sect})" if sect else "")


def git(*a):
    return subprocess.run(["git", "-C", LIB, *a], capture_output=True, text=True).stdout


def T(fqn, member=None, unc=None):
    d = {"fqn": fqn, "member": member}
    if unc is not None:
        d["uncertain"] = unc
    return d


def M(entries, names, unc=False):
    return [T(e, n, unc) for e in entries for n in names]


def R(*fqns):
    return [T(f) for f in fqns]


bcs = []


def bc(desc, bct, ctype, targets, adapt, refs, flt=None, flag=False, req="", mods=None):
    co = {"type": ctype}
    if targets is not None:
        co["targets"] = targets
    if flt:
        co["argFilters"] = flt
    bcs.append({
        "Id": len(bcs),
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bct,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfo": req,
        "RequireInfoFlag": flag,
    })


QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
INSTR = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"]
QREG = ["qiskit.QuantumRegister", "qiskit.circuit.QuantumRegister", "qiskit.circuit.quantumregister.QuantumRegister"]
CREG = ["qiskit.ClassicalRegister", "qiskit.circuit.ClassicalRegister", "qiskit.circuit.classicalregister.ClassicalRegister"]
PM = ["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager"]
SPM = ["qiskit.transpiler.StagedPassManager", "qiskit.transpiler.passmanager.StagedPassManager"]
DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]

# ---------------------------------------------------------------- top level
bc("Qiskit 1.0 removed `qiskit.execute_function.execute` and the top-level `qiskit.execute` alias (deprecated in 0.46). "
   "Before this (0.25.0) `qiskit/execute_function.py` existed and `qiskit/__init__.py` did `from qiskit.execute_function import execute`; at 1.0.1 the file is gone. "
   "The `qobj_id`/`qobj_header` arguments had already been removed in 0.45.",
   "method_removal", "reference", R("qiskit.execute", "qiskit.execute_function"),
   "Before: `from qiskit import execute; job = execute(circuit, backend)`  After: `from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)`; "
   "alternatively `from qiskit.primitives import BackendSampler; job = BackendSampler(backend).run(circuit)` (note: a Sampler job returns a SamplerResult, not a backend Result).",
   [N("remove-execute", "upgrade_misc"), N("removed_deprecated_0.21", "upgrade")])

bc("`qiskit.BasicAer` and the `qiskit.providers.basicaer` package were removed in 1.0 (deprecated in 0.46); `qiskit/providers/basicaer` is absent at 1.0.1 and `qiskit/__init__.py` no longer imports BasicAer. "
   "Replacement names: BasicAerProvider -> BasicProvider, BasicAerJob -> BasicProviderJob, QasmSimulatorPy -> BasicSimulator (module `qiskit.providers.basic_provider`); "
   "UnitarySimulatorPy / StatevectorSimulatorPy have no backend replacement (use quantum_info.Operator / Statevector).",
   None, "reference", R("qiskit.BasicAer", "qiskit.providers.basicaer"),
   "Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')`  After: `from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')` (or `BasicSimulator()` directly). "
   "Statevector: `from qiskit.quantum_info import Statevector; Statevector(qc)`; unitary: `from qiskit.quantum_info import Operator; Operator(qc).data`.",
   [N("refactor-basicaer-to-basicprovider", "upgrade_providers")])

bc("`qiskit.Aer` (lazy Aer wrapper in `qiskit/__init__.py`) and imports from `qiskit.providers.aer` were removed in 1.0 (deprecated in 0.46). The names are no longer bound at 1.0.1 (`qiskit/__init__.py` has no Aer).",
   "alias_removal", "reference", R("qiskit.Aer", "qiskit.providers.aer"),
   "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator`  After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (the qiskit-aer package is a separate distribution that must be installed).",
   [N("remove-aer-hooks", "upgrade_misc")])

bc("`qiskit.IBMQ` (lazy alias to `qiskit.providers.ibmq.IBMQ`) was removed in 1.0 (deprecated in 0.40). It is not bound at 1.0.1.",
   "alias_removal", "reference", R("qiskit.IBMQ", "qiskit.providers.ibmq"),
   "Migrate to the `qiskit-ibm-provider` package (see the migration guide linked in the release note); no drop-in code replacement is given in the note.",
   [N("remove-ibmq", "upgrade_misc")],
   flag=True, req="The note points to an external migration guide notebook (qiskit-ibm-provider) that was not fetched; no Before/After code was verified.")

bc("`qiskit.__qiskit_version__` (and `qiskit.version.__qiskit_version__`) was removed in 1.0 (deprecated in 0.44); absent in `qiskit/version.py` at 1.0.1.",
   "field_removal", "reference", R("qiskit.__qiskit_version__", "qiskit.version.__qiskit_version__"),
   "Before: `qiskit.__qiskit_version__`  After: `qiskit.__version__`.",
   [N("__qiskit_version__11305", "upgrade_misc")])

bc("The `qiskit.algorithms` module was removed in 1.0 (deprecated in 0.44); primitive-based algorithms live in the standalone `qiskit_algorithms` package. `qiskit/algorithms` is absent at 1.0.1.",
   None, "reference", R("qiskit.algorithms"),
   "Replace `qiskit.algorithms` imports by `qiskit_algorithms` (pip install qiskit-algorithms). Legacy QuantumInstance-based algorithms were not migrated.",
   [N("remove-qiskit-algorithms", "upgrade_algorithms")],
   flag=True, req="Class/function-level name mapping between qiskit.algorithms and qiskit_algorithms is not given in the notes (qiskit_algorithms was not inspected); for QuantumInstance-based algorithms no migration exists.")

bc("The `qiskit.opflow` module was removed in 1.0 (deprecated in 0.44). `qiskit/opflow` is absent at 1.0.1.",
   None, "reference", R("qiskit.opflow"),
   "Follow the Opflow migration guide (https://qisk.it/opflow_migration); the replacement depends on how opflow was used (mostly quantum_info.SparsePauliOp / Operator and primitives).",
   [N("remove-opflow-qi-utils", "upgrade_algorithms"), "docs/migration_guides/opflow_migration.rst (at tag 0.25.0; removed in 1.0.1)"],
   flag=True, req="No single mechanical Before/After: the opflow migration guide is an extensive per-class table which was not transcribed here.")

bc("`qiskit.utils.QuantumInstance` and the modules `qiskit.utils.backend_utils`, `qiskit.utils.mitigation`, `qiskit.utils.measurement_error_mitigation`, `qiskit.utils.run_circuits` were removed in 1.0 (deprecated in 0.44). "
   "`qiskit.utils.has_aer` / `has_ibmq` (from backend_utils) are gone with them. All paths are absent at 1.0.1.",
   "class_removal", "reference",
   R("qiskit.utils.QuantumInstance", "qiskit.utils.quantum_instance", "qiskit.utils.backend_utils", "qiskit.utils.mitigation",
     "qiskit.utils.measurement_error_mitigation", "qiskit.utils.run_circuits", "qiskit.utils.has_aer", "qiskit.utils.has_ibmq"),
   "Replace QuantumInstance with primitives (Sampler/Estimator, e.g. `BackendSampler(backend)`), see https://qisk.it/qi_migration.",
   [N("remove-opflow-qi-utils", "upgrade_algorithms"), "docs/migration_guides/qi_migration.rst (at tag 0.25.0; removed in 1.0.1)"],
   flag=True, req="The QuantumInstance migration guide gives per-use-case recipes; no single Before/After applies and it was not transcribed.")

bc("Algorithm-only utilities in `qiskit.utils` were removed in 1.0: `qiskit.utils.arithmetic`, `circuit_utils` (summarize_circuits), `entangler_map` (get_entangler_map, validate_entangler_map), `name_unnamed_args` (name_args), "
   "`validation`, and `algorithm_globals`. In 0.25.0 `qiskit/utils/__init__.py` exported summarize_circuits, get_entangler_map, validate_entangler_map, name_args and algorithm_globals; none exist at 1.0.1.",
   "method_removal", "reference",
   R("qiskit.utils.arithmetic", "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map", "qiskit.utils.name_unnamed_args", "qiskit.utils.validation",
     "qiskit.utils.algorithm_globals", "qiskit.utils.summarize_circuits", "qiskit.utils.get_entangler_map", "qiskit.utils.validate_entangler_map", "qiskit.utils.name_args"),
   "Before: `from qiskit.utils import algorithm_globals` / `qiskit.utils.validation`  After: `from qiskit_algorithms.utils import algorithm_globals` / `qiskit_algorithms.utils.validation` (qiskit_algorithms package). No replacement is documented for arithmetic, circuit_utils, entangler_map, name_unnamed_args.",
   [N("remove-algorithm-utils", "upgrade_algorithms"), N("deprecate-algorithm-utils", "deprecations")],
   flag=True, req="Notes give a replacement only for validation and algorithm_globals (qiskit_algorithms.utils); none for arithmetic/circuit_utils/entangler_map/name_unnamed_args.")

bc("The `qiskit.tools` package was removed in 1.0 (deprecated in 0.46): `qiskit.tools.jupyter` (incl. `%qiskit_version_table`, `qasm_widget`), `qiskit.tools.monitor`, `qiskit.tools.visualization`, `qiskit.tools.events` / `progressbar`, and `qiskit.tools.parallel_map`.",
   None, "reference", R("qiskit.tools"),
   "`qiskit.tools.visualization` -> `qiskit.visualization`; `qiskit.tools.parallel_map` -> `qiskit.utils.parallel_map`; progress bars -> e.g. tqdm; jupyter/monitor tools have no replacement in qiskit (qiskit_ibm_provider.jupyter offers similar functionality).",
   [N("remove-tools", "upgrade_misc"), N("remove-ibmq", "upgrade_misc"), N("remove-legacy-qasm2-parser", "upgrade_misc")])

bc("`qiskit.test` is no longer a public module (removed from the package in 1.0, including `qiskit.test.mock`, which had already been a deprecated redirect to fake_provider). `qiskit/test` is absent at 1.0.1.",
   None, "reference", R("qiskit.test"),
   "No alternative is provided; copy needed test helpers into the client's own harness. For `qiskit.test.mock` imports use `qiskit.providers.fake_provider` (or qiskit_ibm_runtime.fake_provider).",
   [N("remove-qiskit-test", "upgrade_misc"), N("remove-ibmq", "upgrade_misc")])

bc("The `qiskit.extensions` module was removed in 1.0 (pending deprecation in 0.45, deprecated in 0.46). Gates moved to `qiskit.circuit.library`: DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate. "
   "Removed outright: SingleQubitUnitary, Snapshot, ExtensionError. `qiskit/extensions` is absent at 1.0.1.",
   None, "reference", R("qiskit.extensions"),
   "Before: `from qiskit.extensions import UnitaryGate` / `from qiskit.extensions.quantum_initializer import isometry` / `from qiskit.extensions import Initialize`  After: `from qiskit.circuit.library import UnitaryGate, Initialize, Isometry, DiagonalGate, HamiltonianGate, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate`; SingleQubitUnitary -> `UnitaryGate`; Snapshot -> Aer save instructions; ExtensionError has no replacement.",
   [N("remove-extensions", "upgrade_circuits"), N("deprecate-extensions", "deprecations")])

bc("`QuantumCircuit` helper methods tied to `qiskit.extensions` were removed in 1.0: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz (all absent from `quantum_info`-era `quantumcircuit.py` at 1.0.1).",
   "method_removal", "reference",
   M(QC, ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"], True),
   "Append the instruction instead, e.g. Before: `qc.ucrx(angles, q_controls, q_target)`  After: `from qiskit.circuit.library import UCRXGate; qc.append(UCRXGate(angles), [q_target] + q_controls)`. "
   "Similarly `qc.isometry(iso, q_input, q_ancillas_for_output)` -> `qc.append(Isometry(iso, num_ancillas_zero, num_ancillas_dirty), ...)`, `qc.hamiltonian(...)` -> `qc.append(HamiltonianGate(...), qubits)`, `qc.diagonal(d, q)` -> `qc.append(DiagonalGate(d), q)`.",
   [N("remove-extensions", "upgrade_circuits")],
   flag=True, req="The note only says the operations can still be performed by appending the instruction; exact argument orders of the Before->After forms above were not verified against the gate constructors for every method.")

bc("Duplicate gate methods on `QuantumCircuit` were removed in 1.0 (deprecated in 0.45): cnot, toffoli, fredkin, mct, i. None are defined at 1.0.1.",
   "method_removal", "reference", M(QC, ["cnot", "toffoli", "fredkin", "mct", "i"], True),
   "Before: `qc.cnot(0,1)`  After: `qc.cx(0,1)`; `toffoli` -> `ccx`; `fredkin` -> `cswap`; `mct` -> `mcx`; `i` -> `id`.",
   [N("remove-extensions", "upgrade_circuits"), N("deprecate-duplicates", "deprecations")])

bc("`QuantumCircuit.bind_parameters` was removed in 1.0 (deprecated in 0.45); no `def bind_parameters` in the source at 1.0.1.",
   "method_removal", "reference", M(QC, ["bind_parameters"], True),
   "Before: `qc.bind_parameters(values)`  After: `qc.assign_parameters(values)` (drop-in with its defaults; note assign_parameters returns a new circuit unless inplace=True, as bind_parameters did).",
   [N("remove-bind-parameters", "upgrade_circuits")])

bc("The OpenQASM 2 `qasm()` methods were removed in 1.0 (deprecated in 0.46): `QuantumCircuit.qasm`, `Instruction.qasm`, `BlueprintCircuit.qasm`, and `QuantumRegister.qasm` / `ClassicalRegister.qasm`. No `def qasm(` exists under `qiskit/` at 1.0.1.",
   "method_removal", "reference",
   M(QC + INSTR + ["qiskit.circuit.library.BlueprintCircuit", "qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"] + QREG + CREG, ["qasm"], True),
   "Before: `qc.qasm()`  After: `from qiskit import qasm2; qasm2.dumps(qc)` (or `qasm2.dump(qc, path)`); pygments-formatted output: use the `openqasm-pygments` package. `Instruction.qasm()` / register `.qasm()` have no replacement (export a complete circuit with qasm2).",
   [N("remove-legacy-qasm2-parser", "upgrade_circuits"), N("deprecate-circuit-qasm", "upgrade_circuits"), N("rollup-removals", "upgrade_qasm")])

bc("The `QuantumCircuit.header` and `QuantumCircuit.extension_lib` class data attributes were removed in 1.0 (deprecated in 0.45); `extension_lib` has no occurrence under `qiskit/` at 1.0.1.",
   "field_removal", "read", M(QC, ["header", "extension_lib"], True),
   "No replacement; these were internal details of the legacy OpenQASM 2 exporter. Use `qiskit.qasm2.dumps`.",
   [N("remove-deprecated-quantumcircuit", "upgrade_circuits"), N("qasm2-new-api", "deprecations")])

bc("The legacy OpenQASM 2 parser package `qiskit.qasm` (python code) was removed in 1.0 (deprecated in 0.46); only `qiskit/qasm/libs/*.inc` data files remain at 1.0.1. "
   "`qiskit.converters.ast_to_dag` was removed with it (also absent at 1.0.1).",
   None, "reference", R("qiskit.qasm", "qiskit.converters.ast_to_dag"),
   "Before: `from qiskit.qasm import Qasm; ast = Qasm(data=s).parse(); dag = ast_to_dag(ast)`  After: `qc = QuantumCircuit.from_qasm_str(s)` (or `from_qasm_file`, or `qiskit.qasm2.loads/load`), then `from qiskit.converters import circuit_to_dag; dag = circuit_to_dag(qc)`.",
   [N("remove-legacy-qasm2-parser", "upgrade_qasm")])

bc("The module `qiskit.circuit.qpy_serialization` was removed in 1.0 (deprecated in 0.40); absent at 1.0.1.",
   None, "reference", R("qiskit.circuit.qpy_serialization"),
   "Before: `from qiskit.circuit.qpy_serialization import dump, load`  After: `from qiskit.qpy import dump, load`.",
   [N("rollup-removals", "upgrade_qpy")])

bc("`Int1`, `Int2`, `BooleanFunction` and `classical_function` are no longer importable from `qiskit.circuit` in 1.0 (0.25.0 resolved them lazily through a `qiskit/circuit/__init__.py` mapping; 1.0.1 has no such mapping).",
   "alias_removal", "reference",
   R("qiskit.circuit.Int1", "qiskit.circuit.Int2", "qiskit.circuit.BooleanFunction", "qiskit.circuit.classical_function"),
   "Before: `from qiskit.circuit import classical_function, Int1`  After: `from qiskit.circuit.classicalfunction import classical_function, BooleanFunction; from qiskit.circuit.classicalfunction.types import Int1, Int2` (requires the `tweedledum` package).",
   [N("remove-cfun-toplevel", "upgrade_circuits")])

bc("`Bit.register` and `Bit.index` (also on Qubit/Clbit/AncillaQubit) were removed in 1.0 (deprecated in 0.25); `qiskit/circuit/bit.py` at 1.0.1 defines neither.",
   "field_removal", "read",
   M(["qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit", "qiskit.circuit.AncillaQubit", "qiskit.circuit.bit.Bit",
      "qiskit.circuit.quantumregister.Qubit", "qiskit.circuit.classicalregister.Clbit"], ["register", "index"], True),
   "Before: `qubit.register`, `qubit.index`  After: `qc.find_bit(qubit)` which returns a `BitLocations(index, registers)` named tuple (index in the circuit; registers = [(register, index_in_register), ...]).",
   [N("fixes_10744", "upgrade_circuits")])

bc("`Register.name_format` was removed in 1.0 (deprecated in 0.40); `qiskit/circuit/register.py` at 1.0.1 has no `name_format`. There is no restriction on register names any more.",
   "field_removal", "read",
   M(["qiskit.circuit.Register", "qiskit.circuit.register.Register"] + QREG + CREG, ["name_format"], True),
   "Remove usage; the old regular expression was `[a-z][a-zA-Z0-9_]*` and any name is now accepted.",
   [N("rollup-removals", "upgrade_circuits")])

bc("Setting `QuantumCircuit.metadata = None` is no longer allowed in 1.0 (deprecated in 0.43). In 0.25.0 the setter was typed `dict | None`; at 1.0.1 it is `dict`.",
   "attribute_type_change", "write", M(QC, ["metadata"], True),
   "Before: `qc.metadata = None`  After: `qc.metadata = {}`.",
   [N("rollup-removals", "upgrade_circuits")])

bc("`IntegerComparator.num_ancilla_qubits` and `PolynomialPauliRotations.num_ancilla_qubits` were removed in 1.0 (deprecated in 0.23); at 1.0.1 `integer_comparator.py` and `polynomial_pauli_rotations.py` define no such property (other classes keep their own `num_ancilla_qubits`).",
   "field_removal", "read",
   M(["qiskit.circuit.library.IntegerComparator", "qiskit.circuit.library.arithmetic.IntegerComparator", "qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator",
      "qiskit.circuit.library.PolynomialPauliRotations", "qiskit.circuit.library.arithmetic.PolynomialPauliRotations",
      "qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations"], ["num_ancilla_qubits"], False),
   "Before: `comparator.num_ancilla_qubits`  After: `comparator.num_ancillas` (the generic `QuantumCircuit.num_ancillas` property, present at 1.0.1; the PolynomialPauliRotations note names the same `num_ancillas`).",
   [N("5079_IntegerComparator", "upgrade_circuits"), N("num-ancilla-qubits-deprecation", "upgrade")],
   flag=True, req="The IntegerComparator note names the replacement `IntegerComparator.num_ancilla`, but 1.0.1 `integer_comparator.py` defines no such property; `num_ancillas` (QuantumCircuit.num_ancillas, source-confirmed) is proposed instead but is not stated by the IntegerComparator note.")

bc("The gates listed in the 0.45 singleton change (DCX, ECR, H, I, iSwap, S, Sdg, Swap, SX, SXdg, T, Tdg, X, RCCX, RC3X, Y, Z, CH, CS, CSdg, CSwap, CSX, CX, CCX, C3SX, C3X, C4X, CY, CZ) became immutable singletons: "
   "assigning `label`, `condition`, `duration`, `unit` (and `ctrl_state` for controlled gates) after construction raises; `type(XGate()) is XGate` no longer holds (use isinstance / `Instruction.base_class`).",
   None, "write",
   M([f"qiskit.circuit.library.{g}" for g in
      ["DCXGate", "ECRGate", "HGate", "IGate", "iSwapGate", "SGate", "SdgGate", "SwapGate", "SXGate", "SXdgGate", "TGate", "TdgGate", "XGate", "RCCXGate", "RC3XGate",
       "YGate", "ZGate", "CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate"]],
     ["label", "condition", "duration", "unit"], False),
   "Before: `g = XGate(); g.label = 'a'`  After: `g = XGate(label='a')` (label/duration/unit as constructor kwargs return a mutable instance), or `g = XGate().to_mutable(); g.label = 'a'`; use `g.c_if(...)` for conditions.",
   [N("singletons", "upgrade")],
   flag=True, req="Only the entry point `qiskit.circuit.library.<Gate>` is listed; gates imported from `qiskit.circuit.library.standard_gates.<module>` or reached from circuit data (`qc.data[i].operation.label = ...`) cannot be traced by name, and reading `type(x) is XGate` is not locatable.")

bc("`Measure` and `Reset` became immutable singletons in 1.0: setting `label`, `duration`, `unit`, `condition` on an instance raises unless the instance was created with those kwargs or via `to_mutable()`.",
   None, "write",
   M(["qiskit.circuit.Measure", "qiskit.circuit.measure.Measure", "qiskit.circuit.Reset", "qiskit.circuit.reset.Reset"],
     ["label", "condition", "duration", "unit"], False),
   "Before: `m = Measure(); m.label = 'x'`  After: `m = Measure(label='x')` or `m = Measure().to_mutable(); m.label = 'x'`; use `c_if` for conditions.",
   [N("singletonize-instructions", "upgrade_circuits")],
   flag=True, req="Instances obtained from circuit data (e.g. `qc.measure(0,0); qc.data[-1].operation.label = ...`) are not traceable by the locator.")

# ---------------------------------------------------------------- transpiler / passmanager
bc("`PassManager.passes()` and `StagedPassManager.passes()` were removed in 1.0 (`def passes` exists in 0.25.0 `passmanager.py`, not at 1.0.1).",
   "method_removal", "call", M(PM + SPM, ["passes"], True),
   "Before: `pm.passes()`  After: `pm.to_flow_controller().tasks` (tuple of the linearised task instances; different shape from the old list of dicts).",
   [N("upgrade-pass-manager", "upgrade_transpiler")])

bc("`PassManager.append` and `PassManager.replace` lost the `max_iteration` argument and the `**flow_controller_conditions` keyword sugar (`condition=`, `do_while=`, ...) in 1.0. At 1.0.1 the signatures are `append(self, passes)` and `replace(self, index, passes)`. "
   "`max_iteration` remains on the `PassManager` constructor.",
   "var_keyword_removal", "call", M(PM + SPM, ["append", "replace"], True),
   "Before: `pm.append(my_pass, condition=cond, do_while=dw)`  After: `from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))`. `max_iteration`: pass it to `PassManager(max_iteration=...)`.",
   [N("upgrade-pass-manager", "upgrade_transpiler"), N("add-passmanager-module", "deprecations")])

bc("Legacy pass-manager classes were removed in 1.0: `qiskit.transpiler.runningpassmanager` (RunningPassManager, FlowController, ...), `qiskit.transpiler.fencedobjs` (FencedObject, FencedPropertySet, FencedDAGCircuit), `qiskit.passmanager.flow_controllers.FlowController`. "
   "`qiskit/transpiler/runningpassmanager.py` and `fencedobjs.py` are absent at 1.0.1; `qiskit.transpiler.FlowController` is no longer exported (ConditionalController and DoWhileController are re-exported from `qiskit.passmanager`).",
   "class_removal", "reference",
   R("qiskit.transpiler.runningpassmanager", "qiskit.transpiler.fencedobjs", "qiskit.transpiler.FlowController",
     "qiskit.passmanager.flow_controllers.FlowController", "qiskit.passmanager.FlowController"),
   "Instantiate controllers explicitly (`qiskit.passmanager.ConditionalController`, `DoWhileController`, `FlowControllerLinear`) and run them through `PassManager`; there is no FencedObject replacement (passes simply receive the real objects).",
   [N("upgrade-pass-manager", "upgrade_transpiler"), N("add-passmanager-module", "upgrade")])

bc("The `append` method of the built-in flow controllers was removed in 1.0: `ConditionalController.append`, `DoWhileController.append`, `FlowControllerLinear.append`. The task list is frozen at construction.",
   "method_removal", "call",
   M(["qiskit.passmanager.ConditionalController", "qiskit.passmanager.DoWhileController", "qiskit.passmanager.FlowControllerLinear",
      "qiskit.transpiler.ConditionalController", "qiskit.transpiler.DoWhileController",
      "qiskit.passmanager.flow_controllers.ConditionalController", "qiskit.passmanager.flow_controllers.DoWhileController",
      "qiskit.passmanager.flow_controllers.FlowControllerLinear"], ["append"], False),
   "Pass all tasks to the controller constructor: `ConditionalController([p1, p2], condition=cond)`.",
   [N("upgrade-pass-manager", "upgrade_transpiler"), N("add-passmanager-module", "deprecations")])

bc("`DAGCircuit.apply_operation_back` / `apply_operation_front` no longer accept `None` for `qargs` / `cargs` in 1.0 (deprecated in 0.45).",
   None, "call", M(DAG, ["apply_operation_back", "apply_operation_front"], True),
   "Before: `dag.apply_operation_back(op, qargs=None, cargs=None)`  After: pass `()` instead of `None` (or omit the arguments).",
   [N("remove-dag-none", "upgrade_transpiler")])

bc("The `Unroller` transpiler pass was removed in 1.0 (deprecated in 0.45); `qiskit/transpiler/passes/basis/unroller.py` is absent at 1.0.1. The `translation_method=\"unroller\"` plugin value was removed with it.",
   "class_removal", "reference",
   R("qiskit.transpiler.passes.Unroller", "qiskit.transpiler.passes.basis.Unroller", "qiskit.transpiler.passes.basis.unroller"),
   "Before: `Unroller(basis_gates)`  After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib`; note the new passes take an EquivalenceLibrary as first argument. For `transpile(..., translation_method='unroller')` use the default `'translator'`.",
   [N("remove-deprecated-unroller", "upgrade_transpiler"), N("deprecate-unroller", "deprecations")])

bc("`CXDirection` and `CheckCXDirection` transpiler passes were removed in 0.45 (they existed in 0.25.0 `qiskit/transpiler/passes/utils/`).",
   "class_removal", "reference",
   R("qiskit.transpiler.passes.CXDirection", "qiskit.transpiler.passes.CheckCXDirection", "qiskit.transpiler.passes.utils.CXDirection",
     "qiskit.transpiler.passes.utils.CheckCXDirection", "qiskit.transpiler.passes.utils.cx_direction", "qiskit.transpiler.passes.utils.check_cx_direction"),
   "Before: `CXDirection(coupling_map)` / `CheckCXDirection(coupling_map)`  After: `GateDirection(coupling_map)` / `CheckGateDirection(coupling_map)`.",
   [N("removed_deprecated_0.21", "upgrade")])

bc("`NoiseAdaptiveLayout` and `CrosstalkAdaptiveSchedule` were removed in 1.0 (deprecated in 0.46); the `layout_method=\"noise_adaptive\"` plugin value was removed with the layout pass.",
   "class_removal", "reference",
   R("qiskit.transpiler.passes.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.noise_adaptive_layout",
     "qiskit.transpiler.passes.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule",
     "qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule"),
   "NoiseAdaptiveLayout: use `VF2Layout` / `VF2PostLayout` (they set a layout from backend noise data). CrosstalkAdaptiveSchedule: no replacement; the 0.46.x version can be copied if needed.",
   [N("remove-old-noise-passes", "upgrade_transpiler")])

bc("`BIPMapping` was removed in 0.45 (deprecated in 0.43) and replaced by the external `qiskit-bip-mapper` plugin package; the `bip-mapper` extra was removed.",
   "class_removal", "reference",
   R("qiskit.transpiler.passes.BIPMapping", "qiskit.transpiler.passes.routing.BIPMapping", "qiskit.transpiler.passes.routing.bip_mapping"),
   "Install `qiskit-bip-mapper` and select it as a `routing_method` plugin in `transpile` (https://github.com/qiskit-community/qiskit-bip-mapper).",
   [N("remove-deprecated-bip-mapper", "upgrade")],
   flag=True, req="How the plugin is selected (routing_method name) is not stated in the note and the plugin package was not inspected.")

bc("`LinearFunctionsSynthesis` pass was removed in 1.0 (deprecated in 0.40).",
   "class_removal", "reference",
   R("qiskit.transpiler.passes.LinearFunctionsSynthesis", "qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis",
     "qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis"),
   "Use `HighLevelSynthesis` (`qiskit.transpiler.passes.HighLevelSynthesis`) instead.",
   [N("rollup-removals", "upgrade_transpiler")])

bc("The import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `qiskit.transpiler.passes.scheduling.rzx_templates` were removed in 1.0.",
   None, "reference",
   R("qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates"),
   "Before: `from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder`  After: `from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, rzx_templates`.",
   [N("rollup-removals", "upgrade_transpiler")])

bc("`RZXCalibrationBuilder` lost the deprecated `qubit_channel_mapping` argument in 0.45 (0.25.0 `rzx_builder.py` has it, deprecated, and deletes it; 1.0.1 has none).",
   "optional_param_removal", "call",
   M(["qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.calibration.RZXCalibrationBuilder",
      "qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder"], ["__init__"], False),
   "Remove the argument; it had no effect.",
   [N("remove-deprecated-code-in-0.22.0", "upgrade")],
   flt={"keywords": ["qubit_channel_mapping"]})

bc("The module `qiskit.transpiler.synthesis` was removed in 1.0 (deprecated in 0.46); `qiskit/transpiler/synthesis` is absent at 1.0.1.",
   None, "reference", R("qiskit.transpiler.synthesis"),
   "`qiskit.transpiler.synthesis.aqc` -> `qiskit.synthesis.unitary.aqc` (AQCSynthesisPlugin -> `qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin`); `graysynth` -> `qiskit.synthesis.synth_cnot_phase_aam`; `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`.",
   [N("remove-transpiler-synthesis", "upgrade_transpiler")])

bc("`Target.aquire_alignment` (misspelt) was removed in 1.0 (deprecated in 0.43).",
   "method_removal", "call", M(["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"], ["aquire_alignment"], True),
   "Before: `target.aquire_alignment`  After: `target.acquire_alignment`.",
   [N("deprecate_aquire_alignment", "upgrade_transpiler")])

bc("`qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` was removed in 1.0.",
   "method_removal", "reference", R("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
   "Before: `get_vf2_call_limit(...)`  After: `get_vf2_limits(...)` from the same module (return shape not verified).",
   [N("deprecation-passmanager-0.25", "upgrade_transpiler")],
   flag=True, req="Signature/return of `get_vf2_limits` vs `get_vf2_call_limit` was not compared in the source.")

bc("In 1.0 the default of `approximation_degree` in `generate_preset_pass_manager` changed from `None` to `1.0` (no approximation), matching `transpile`. 0.25.0 signature `approximation_degree=None`, 1.0.1 `approximation_degree=1.0`; the parameter is at 0-based position 14.",
   "default_value_change", "call",
   R("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
   "To keep the old behaviour pass `approximation_degree=None` explicitly; otherwise no change is needed (the new default is the intended one).",
   [N("preset-pass-manager-approximation-degree", "upgrade_transpiler")],
   flt={"omits": [{"name": "approximation_degree", "position": 14}]})
# duplicate target dedup
bcs[-1]["Changed_object"]["targets"] = R("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")

# ---------------------------------------------------------------- providers
bc("`convert_to_target` changed the default of `add_delay` from `False` to `True` in 1.0 (position 4 in the signature as written by a caller).",
   "default_value_change", "call",
   R("qiskit.providers.backend_compat.convert_to_target", "qiskit.providers.convert_to_target"),
   "To keep the old behaviour pass `add_delay=False` explicitly.",
   [N("Update_backend_model_up_conversion_logic", "upgrade_providers")],
   flt={"omits": [{"name": "add_delay", "position": 4}]})

bc("`convert_to_target` changed the default of `filter_faulty` from `False` to `True` in 1.0 (position 5).",
   "default_value_change", "call",
   R("qiskit.providers.backend_compat.convert_to_target", "qiskit.providers.convert_to_target"),
   "To keep the old behaviour pass `filter_faulty=False` explicitly.",
   [N("Update_backend_model_up_conversion_logic", "upgrade_providers")],
   flt={"omits": [{"name": "filter_faulty", "position": 5}]})

# fake provider names
old_fakes = sorted(set(re.findall(r"\b(Fake[A-Za-z0-9_]+)", git("show", f"{OLD}:qiskit/providers/fake_provider/backends/__init__.py"))))
fp = "qiskit.providers.fake_provider"
fake_names = old_fakes + ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeBackendV2", "FakeBackend5QV2", "FakeBackendSimple",
                          "FakeBackendV2LegacyQubitProps", "FakeQasmSimulator", "FakeJob", "FakeQobj", "FakeMumbaiFractionalCX"]
fake_targets = [T(f"{fp}.{n}") for n in sorted(set(fake_names))]
fake_targets += R(f"{fp}.backends", f"{fp}.fake_backend_v2", f"{fp}.fake_provider", f"{fp}.fake_job", f"{fp}.fake_qobj",
                  f"{fp}.fake_qasm_simulator", f"{fp}.fake_mumbai_v2", f"{fp}.fake_backends")
bc("In 1.0 the legacy fake backends and fake provider machinery were removed from `qiskit.providers.fake_provider` (deprecated in 0.46): FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2 / FakeBackend5QV2 / FakeBackendSimple / FakeBackendV2LegacyQubitProps, FakeQasmSimulator, FakeJob, FakeQobj, and every per-device fake backend (FakeVigo, FakeAthensV2, ...). "
   "At 1.0.1 the package only exports FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and GenericBackendV2. Pulse jobs are no longer supported by fake backends.",
   "class_removal", "reference", fake_targets,
   "Before: `from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke`  After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke`. "
   "Special test backends: `FakeBackend5QV2()` -> `GenericBackendV2(num_qubits=5)` (generic properties; results differ).",
   [N("remove-fake-provider-and-backends", "upgrade_providers"), N("remove-aer-hooks", "upgrade_misc")])

bc("`ConfigurableFakeBackend` was removed in 1.0 (deprecated in 0.46); `fake_provider/utils/configurable_backend.py` is absent at 1.0.1.",
   "class_removal", "reference",
   R(f"{fp}.ConfigurableFakeBackend", f"{fp}.utils.configurable_backend", f"{fp}.utils.configurable_backend.ConfigurableFakeBackend"),
   "Use a suitable `FakeBackend` (or `GenericBackendV2`, which takes basis gates, coupling map, etc.).",
   [N("remove-configfake", "upgrade_providers")],
   flag=True, req="The note says only 'a suitable FakeBackend can be used'; no mapping of ConfigurableFakeBackend constructor arguments is given.")

bc("`PulseBackendConfiguration.control()` lost its `channel` argument in 0.45 (0.25.0 signature `control(self, qubits=None, channel=None)`, 1.0.1 `control(self, qubits=None)`).",
   "optional_param_removal", "call",
   M(["qiskit.providers.models.PulseBackendConfiguration", "qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"], ["control"], False),
   "Before: `config.control(channel=0)`  After: `config.control(qubits=(0, 1))`.",
   [N("remove-deprecated-code-in-0.19", "upgrade")],
   flt={"keywords": ["channel"]})

bc("`qiskit.qobj.Qobj` was removed in 0.45 (deprecated in 0.33); 1.0.1 `qiskit/qobj/__init__.py` has no `Qobj` class.",
   "class_removal", "reference", R("qiskit.qobj.Qobj"),
   "Use `qiskit.qobj.QasmQobj` or `qiskit.qobj.PulseQobj`.",
   [N("remove-deprecated-code-in-0.19", "upgrade")])

# ---------------------------------------------------------------- primitives
bc("`PrimitiveJob.submit` and `PrimitiveJob.wait_for_final_state` were removed in 1.0 (deprecated in 0.46).",
   "method_removal", "call", M(["qiskit.primitives.PrimitiveJob", "qiskit.primitives.primitive_job.PrimitiveJob"], ["submit", "wait_for_final_state"], True),
   "Remove calls; jobs from `Sampler.run` / `Estimator.run` are already submitted, use `job.result()`.",
   [N("update-primitive-job", "deprecations_primitives")])

bc("`PrimitiveJob` no longer inherits from `JobV1`: in 0.25.0 `class PrimitiveJob(JobV1, Generic[T])`; at 1.0.1 `class PrimitiveJob(BasePrimitiveJob[ResultT, JobStatus])` (new abstract class `BasePrimitiveJob`). `isinstance(job, JobV1)` checks and JobV1-only members no longer apply.",
   "base_class_removal", "reference",
   R("qiskit.primitives.PrimitiveJob", "qiskit.primitives.primitive_job.PrimitiveJob"),
   "Use `qiskit.primitives.BasePrimitiveJob` for type checks (`status()`, `result()`, `cancel()` remain).",
   [N("update-primitive-job", "upgrade_primitives")],
   flag=True, req="Which JobV1 members clients actually rely on is client specific; only the base-class change is documented.")

bc("Passing a `PauliList` as an observable to `Estimator.run` is no longer supported in 1.0: `init_observable` in `qiskit/primitives/utils.py` now raises `QiskitError('observable type not supported')` for `PauliList` (0.25.0 had no such check).",
   None, "call",
   M(["qiskit.primitives.Estimator", "qiskit.primitives.BackendEstimator", "qiskit.primitives.BaseEstimator"], ["run"], False),
   "Before: `estimator.run(circuits, pauli_list)`  After: `estimator.run(circuits, SparsePauliOp(pauli_list))`.",
   [N("dep-estimator-paulilist", "upgrade_quantum_info")],
   flag=True, req="Only calls whose observable argument is a PauliList are affected; the argument type cannot be filtered by the locator.")

# ---------------------------------------------------------------- quantum_info
QI = "qiskit.quantum_info"
bc("`qiskit.quantum_info.PauliTable`, `StabilizerTable`, `random_pauli_table` and `random_stabilizer_table` were removed in 0.45 (deprecated in 0.43/0.22). None are exported at 1.0.1.",
   "class_removal", "reference",
   R(f"{QI}.PauliTable", f"{QI}.StabilizerTable", f"{QI}.random_pauli_table", f"{QI}.random_stabilizer_table",
     f"{QI}.operators.PauliTable", f"{QI}.operators.StabilizerTable",
     f"{QI}.operators.symplectic.PauliTable", f"{QI}.operators.symplectic.StabilizerTable",
     f"{QI}.operators.symplectic.pauli_table", f"{QI}.operators.symplectic.stabilizer_table",
     f"{QI}.operators.symplectic.random.random_pauli_table", f"{QI}.operators.symplectic.random.random_stabilizer_table"),
   "PauliTable -> `PauliList`; StabilizerTable -> `PauliList`/`StabilizerState`-style `PauliList`; `random_pauli_table` -> `random_pauli_list`; `random_stabilizer_table` -> `random_pauli_list`.",
   [N("remove-deprecated-in-quantum-info", "upgrade"), N("remove-deprecated-code-in-0.22-", "upgrade")])

bc("`Pauli.__init__` lost the `x` (second positional), `z` and `label` arguments in 0.45. 0.25.0: `__init__(self, data=None, x=None, *, z=None, label=None)`; 1.0.1: `__init__(self, data=None)`.",
   "optional_param_removal", "call",
   R(f"{QI}.Pauli", f"{QI}.operators.Pauli", f"{QI}.operators.symplectic.Pauli", f"{QI}.operators.symplectic.pauli.Pauli"),
   "Before: `Pauli(z=z, x=x)` / `Pauli(z, x)` / `Pauli(label='XYZ')`  After: `Pauli((z, x))` or `Pauli((z, x, phase))` / `Pauli('XYZ')`.",
   [N("remove_8070", "upgrade")])
bcs[-1]["Changed_object"]["targets"] = M([f"{QI}.Pauli", f"{QI}.operators.Pauli", f"{QI}.operators.symplectic.Pauli", f"{QI}.operators.symplectic.pauli.Pauli"], ["__init__"], False)

bc("Importing from `qiskit.quantum_info.operators.pauli` is no longer possible in 0.45 (`qiskit/quantum_info/operators/pauli.py` absent at 1.0.1).",
   None, "reference", R(f"{QI}.operators.pauli"),
   "Import `Pauli` from `qiskit.quantum_info`.",
   [N("remove_8070", "upgrade")])

bc("`pauli_basis` lost its `pauli_list` argument in 0.45 (0.25.0 `pauli_basis(num_qubits, weight=False, pauli_list=None)`, 1.0.1 `pauli_basis(num_qubits, weight=False)`).",
   "optional_param_removal", "call",
   R(f"{QI}.pauli_basis", f"{QI}.operators.pauli_basis", f"{QI}.operators.symplectic.pauli_utils.pauli_basis"),
   "Stop passing `pauli_list` (the argument only toggled a deprecated return type).",
   [N("remove-deprecated-code-in-0.22-", "upgrade")])

bc("`Clifford.__getitem__` / `Clifford.__setitem__` were removed in 1.0 (deprecated in 0.44); 1.0.1 `clifford.py` defines neither. Indexing a Clifford object is not visible to a name-based locator, so the locator reports every use of the class.",
   "method_removal", "reference", R(f"{QI}.Clifford", f"{QI}.operators.symplectic.Clifford", f"{QI}.operators.symplectic.clifford.Clifford"),
   "Before: `cliff[i]`  After: index or iterate over `cliff.tableau`.",
   [N("deprecate_clifford_indexing", "upgrade_quantum_info")])

bc("The module `qiskit.quantum_info.synthesis` was removed in 1.0 (deprecated in 0.46), and its names are no longer exported from `qiskit.quantum_info` (1.0.1 `quantum_info/__init__.py` exports none of them). Moved: OneQubitEulerDecomposer -> `qiskit.synthesis.one_qubit`; TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose -> `qiskit.synthesis.two_qubits`. Removed: cnot_rxx_decompose, decompose_clifford, decompose_cnotdihedral.",
   None, "reference",
   R(f"{QI}.synthesis", f"{QI}.OneQubitEulerDecomposer", f"{QI}.TwoQubitBasisDecomposer", f"{QI}.XXDecomposer", f"{QI}.two_qubit_cnot_decompose",
     f"{QI}.cnot_rxx_decompose", f"{QI}.decompose_clifford", f"{QI}.decompose_cnotdihedral"),
   "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer, TwoQubitBasisDecomposer`  After: `from qiskit.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose`; `decompose_clifford` -> `qiskit.synthesis.synth_clifford_full`; `decompose_cnotdihedral` -> `qiskit.synthesis.synth_cnotdihedral_full`; `cnot_rxx_decompose` has no replacement named in the note.",
   [N("remove_qinfo_synthesis", "upgrade_quantum_info"), N("deprecate-qinfo-synthesis", "upgrade_synthesis")],
   flag=True, req="No replacement is named for `cnot_rxx_decompose` (removed after deprecation in 0.46). The new import path `qiskit.synthesis.<Name>` was confirmed in `qiskit/synthesis/__init__.py` at 1.0.1.")

bc("Calling a `TwoQubitBasisDecomposer` instance with the `target` keyword was removed in 1.0 (deprecated in 0.40). 0.25.0 had `@deprecate_arg('target', new_alias='unitary')` on `__call__`; 1.0.1 `__call__(self, unitary, basis_fidelity=None, approximate=True, *, _num_basis_uses=None)`.",
   "optional_param_removal", "reference",
   R("qiskit.synthesis.TwoQubitBasisDecomposer", "qiskit.synthesis.two_qubit.TwoQubitBasisDecomposer",
     "qiskit.synthesis.two_qubit.two_qubit_decompose.TwoQubitBasisDecomposer", f"{QI}.TwoQubitBasisDecomposer"),
   "Before: `decomposer(target=U)`  After: `decomposer(U)` or `decomposer(unitary=U)`.",
   [N("rollup-removals", "upgrade_transpiler")])

bc("`process_fidelity`, `average_gate_fidelity`, `gate_error` and `diamond_norm` no longer coerce arbitrary inputs (e.g. numpy arrays or lists) in 1.0: 0.25.0 `_input_formatter` warned and wrapped the input, 1.0.1 raises `TypeError('invalid type supplied to ...')`.",
   None, "call",
   R(f"{QI}.process_fidelity", f"{QI}.average_gate_fidelity", f"{QI}.gate_error", f"{QI}.diamond_norm",
     f"{QI}.operators.measures.process_fidelity", f"{QI}.operators.measures.average_gate_fidelity",
     f"{QI}.operators.measures.gate_error", f"{QI}.operators.measures.diamond_norm"),
   "Before: `process_fidelity(np_array, target)`  After: wrap inputs yourself, e.g. `process_fidelity(Operator(np_array), Operator(target))`.",
   [N("rollup-removals", "upgrade_quantum_info")],
   flag=True, req="Only calls passing raw arrays/lists are affected; the argument type cannot be filtered by the locator.")

bc("`InstructionDurations.get` no longer accepts `Qubit` objects (or lists of them) for `qubits` in 0.45 (deprecated in 0.33); 1.0.1 documents only `int | list[int]`.",
   None, "call", M(["qiskit.transpiler.InstructionDurations", "qiskit.transpiler.instruction_durations.InstructionDurations"], ["get"], False),
   "Before: `durations.get('cx', [q0, q1])` with Qubit objects  After: pass integer indices, e.g. `durations.get('cx', [0, 1])` or `qc.find_bit(q).index`.",
   [N("remove-deprecated-code-in-0.19", "upgrade")],
   flag=True, req="Only calls passing Qubit objects are affected; the argument type cannot be filtered.")

# ---------------------------------------------------------------- synthesis / evolution
bc("`SuzukiTrotter(order=<odd>)` now raises `ValueError` ('order must be even') in 0.45; 0.25.0 only issued a deprecation warning for odd orders.",
   None, "call",
   M(["qiskit.synthesis.SuzukiTrotter", "qiskit.synthesis.evolution.SuzukiTrotter", "qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter"], ["__init__"], False),
   "Use an even `order`.",
   [N("removed_deprecation_0.20", "upgrade")],
   flag=True, req="Only odd literal values of `order` are affected; value-dependent breaks cannot be filtered.")

# ---------------------------------------------------------------- pulse
PL = "qiskit.pulse.library"
bc("The discrete pulse library (`qiskit.pulse.library.discrete`: functions constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag) was removed in 1.0 (deprecated in 0.46); `discrete.py` is absent at 1.0.1 and `qiskit.pulse.library` no longer exports them.",
   "method_removal", "reference",
   R(f"{PL}.discrete") + [T(f"{PL}.{n}") for n in ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]],
   "Use the `SymbolicPulse` counterparts, e.g. Before: `gaussian(duration=160, amp=0.1, sigma=40)`  After: `Gaussian(duration=160, amp=0.1, sigma=40)`.",
   [N("remove-discrete-pulse-library", "upgrade_pulse")],
   flag=True, req="The note defers argument-level details to the 0.46 release notes (not in this tag range's removal note); the class counterpart names were not individually verified.")

bc("`qiskit.pulse.library.ParametricPulse` and `qiskit.pulse.library.parametric_pulses` (and the old subclasses defined there) were removed in 0.45/1.0 (deprecated in 0.39). `parametric_pulses.py` is absent at 1.0.1.",
   "class_removal", "reference",
   R(f"{PL}.ParametricPulse", "qiskit.pulse.ParametricPulse", f"{PL}.parametric_pulses"),
   "Use `SymbolicPulse` (`qiskit.pulse.library.SymbolicPulse`) and the symbolic pulse classes (Gaussian, Drag, ...).",
   [N("remove-deprecated-parametric-pulses-class", "upgrade_pulse")])

bc("The pulse instruction `Call` (`qiskit.pulse.instructions.Call`) was removed in 1.0; `qiskit/pulse/instructions/call.py` is absent at 1.0.1.",
   "class_removal", "reference",
   R("qiskit.pulse.instructions.Call", "qiskit.pulse.Call", "qiskit.pulse.instructions.call"),
   "No alternative instruction is provided.",
   [N("deprecate-pulse-instruction-call", "upgrade_pulse")])

PB = ["qiskit.pulse.builder", "qiskit.pulse"]
bc("Legacy gate/circuit injection into the pulse builder was removed in 1.0: `call_gate`, `cx`, `u1`, `u2`, `u3`, `x`, `active_transpiler_settings`, `active_circuit_scheduler_settings`, `transpiler_settings`, `circuit_scheduler_settings` in `qiskit.pulse.builder` (and re-exports in `qiskit.pulse`).",
   "method_removal", "reference",
   [T(f"{p}.{n}") for p in PB for n in ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]],
   "Build full schedules instead: obtain schedules via `backend.defaults().instruction_schedule_map.get('x', (0,))` (BackendV1) or `backend.target['x'][(0,)].calibration` (BackendV2), or `schedule(transpile(qc, backend), backend)`, and `pulse.call(sched)` them.",
   [N("remove_deprecated_legacy_pulse_builder_commands", "upgrade")])

bc("The `default_transpiler_settings` argument of `pulse.builder.build` was removed in 1.0 (1.0.1 signature: backend, schedule, name, default_alignment).",
   "optional_param_removal", "call", R("qiskit.pulse.builder.build", "qiskit.pulse.build"),
   "Remove the argument; schedule construction no longer involves transpiler settings.",
   [N("remove_deprecated_legacy_pulse_builder_commands", "upgrade")],
   flt={"keywords": ["default_transpiler_settings"]})

bc("The `default_circuit_scheduler_settings` argument of `pulse.builder.build` was removed in 1.0.",
   "optional_param_removal", "call", R("qiskit.pulse.builder.build", "qiskit.pulse.build"),
   "Remove the argument.",
   [N("remove_deprecated_legacy_pulse_builder_commands", "upgrade")],
   flt={"keywords": ["default_circuit_scheduler_settings"]})

bc("`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` were removed in 1.0 (`def` present at 0.25.0 `schedule.py`, absent at 1.0.1).",
   "method_removal", "call", M(["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"], ["scoped_parameters", "search_parameters"], True),
   "Use `ScheduleBlock.parameters` and iterate `ScheduleBlock.references`, comparing against `Schedule.parameters` of the sub-references.",
   [N("remove-pulse-scoped-parameters", "upgrade_pulse")])

I2Q = ["qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"]
Q2I = ["qiskit.qobj.converters.QobjToInstructionConverter", "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"]
bc("Public `convert_*` methods of `InstructionToQobjConverter` and `QobjToInstructionConverter` were removed in 1.0 (replaced by protected `_convert_*` called through `__call__`). Listed in the note: InstructionToQobjConverter.{convert_acquire, convert_bundled_acquires, convert_set_frequency, convert_shift_frequency, convert_set_phase, convert_shift_phase, convert_delay, convert_play, convert_snapshot}; QobjToInstructionConverter.{convert_acquire, convert_set_phase, convert_shift_phase, convert_set_frequency, convert_shift_frequency, convert_delay, bind_pulse, convert_parametric, convert_snapshot}.",
   "method_removal", "call",
   M(I2Q, ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"], True)
   + M(Q2I, ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"], True),
   "Call the converter instance directly: Before: `converter.convert_play(shift, instruction)`  After: `converter(shift, instruction)` (InstructionToQobjConverter) / `converter(qobj_instruction)` (QobjToInstructionConverter).",
   [N("remove-deprecated-funcs-in-qobj-converter", "upgrade_pulse")])

bc("`qiskit.scheduler.utils` was removed in 0.45 (`format_meas_map`, `measure`, `measure_all`; deprecated since 0.15). `qiskit/scheduler/utils.py` is absent at 1.0.1.",
   "method_removal", "reference", R("qiskit.scheduler.utils"),
   "`format_meas_map` -> `qiskit.pulse.utils.format_meas_map`; `measure` -> `qiskit.pulse.macros.measure`; `measure_all` -> `qiskit.pulse.macros.measure_all`.",
   [N("remove_0.15_qiskit_scheduler_utils", "upgrade"), N("remove_depreciated_0.15_code", "upgrade")])

bc("`SymbolicPulse.validate_parameters` is now called in `SymbolicPulse.__init__` in 1.0 (new class attribute `disable_validation`, default False); custom symbolic pulses that did not call it will now be validated at construction and may raise.",
   None, "subclass",
   R("qiskit.pulse.SymbolicPulse", "qiskit.pulse.library.SymbolicPulse", "qiskit.pulse.library.symbolic_pulses.SymbolicPulse",
     "qiskit.pulse.ScalableSymbolicPulse", "qiskit.pulse.library.ScalableSymbolicPulse", "qiskit.pulse.library.symbolic_pulses.ScalableSymbolicPulse"),
   "Ensure `validate_parameters` accepts the pulse's parameters, or set the class attribute `disable_validation = True` on the subclass to skip it.",
   [N("symbolic-pulse-disable-validation", "upgrade_pulse")],
   flag=True, req="Release note text says 'setting disable_validation to False' while the 1.0.1 source (`disable_validation = False` default, validation skipped when True) shows True disables it; the source was followed.")

# ---------------------------------------------------------------- visualization
VZ = "qiskit.visualization"
bc("The `rho` keyword was removed from `plot_state_hinton`, `plot_bloch_multivector`, `plot_state_city`, `plot_state_paulivec`, `plot_state_qsphere` in 0.45 (deprecated since 0.15; 0.25.0 had keyword-only `rho=None` + `@deprecate_arg('rho', new_alias='state')`; absent at 1.0.1).",
   "optional_param_removal", "call",
   [T(f"{p}.{n}") for p in [VZ, f"{VZ}.state_visualization"] for n in ["plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"]],
   "Before: `plot_state_city(rho=state)`  After: `plot_state_city(state)` (or `state=state`).",
   [N("remove_depreciated_0.15_code", "upgrade")],
   flt={"keywords": ["rho"]})

bc("`qiskit.visualization.state_visualization.num_to_latex_ket` and `numbers_to_latex_terms` were removed (0.25.0 defined them, 1.0.1 does not).",
   "method_removal", "reference",
   R(f"{VZ}.state_visualization.num_to_latex_ket", f"{VZ}.state_visualization.numbers_to_latex_terms"),
   "Use Sympy's `nsimplify` and `latex` functions for similar functionality.",
   [N("fix_11143", "upgrade_visualization")])

bc("The module `qiskit.visualization.qcstyle` was removed in 1.0 (deprecated in 0.39).",
   None, "reference", R(f"{VZ}.qcstyle"),
   "Before: `from qiskit.visualization.qcstyle import ...`  After: `from qiskit.visualization.circuit.qcstyle import ...`.",
   [N("iqp-default-1.0", "upgrade_visualization")])

bc("The default Matplotlib circuit drawer style changed in 1.0 from the `\"clifford\"`-like old default to `\"iqp\"` (warned in 0.45). Calls to `QuantumCircuit.draw(...)` / `circuit_drawer(...)` with `output=\"mpl\"` that do not pass `style` render differently.",
   "default_value_change", "call",
   M(QC, ["draw"], False) + R(f"{VZ}.circuit_drawer", f"{VZ}.circuit.circuit_visualization.circuit_drawer"),
   "To keep the old look pass `style=\"clifford\"`; to silence the 0.45 FutureWarning and adopt the new look pass `style=\"iqp\"`.",
   [N("iqp-default-1.0", "upgrade_visualization"), N("change-mpl-default", "upgrade")],
   flt={"omits": [{"name": "style", "position": 3}]},
   flag=True, req="The break only applies when output='mpl' (the locator also reports text/latex draws); the default argument value in the signature stayed `style=None`, the change is inside the drawer; the old default name 'clifford' is from the 0.45 note.")
# QuantumCircuit.draw: first param is `output`, style is also position 3 (output, scale, filename, style)

bc("Several classes/functions of `qiskit.visualization.pulse` were removed in 1.0 (deprecated in 0.40): SchedStyle, PulseStyle (also exported from `qiskit.visualization`), matplotlib.EventsOutputChannels, WaveformDrawer, ScheduleDrawer, interpolation.interp1d, interpolation.step_wise.",
   "class_removal", "reference",
   R(f"{VZ}.SchedStyle", f"{VZ}.PulseStyle", f"{VZ}.pulse.qcstyle", f"{VZ}.pulse.matplotlib", f"{VZ}.pulse.interpolation"),
   "Use `qiskit.visualization.pulse_drawer` (pulse_v2 based) for pulse visualization.",
   [N("remove-deprecated-visualization-pulse", "upgrade_visualization")])

bc("The `link_interval_dt` key of the timeline drawer style (`QiskitTimelineStyle`) was removed in 1.0 (0.25.0 kept a `_deprecated_keys = {'link_interval_dt': 'link_interval_percent'}` mapping; 1.0.1 has no occurrence). This is a string key in a style dict, so only `QiskitTimelineStyle` use can be located.",
   "field_removal", "reference",
   R(f"{VZ}.timeline.stylesheet.QiskitTimelineStyle", f"{VZ}.timeline.QiskitTimelineStyle"),
   "Before: `style={'formatter.link.interval_dt': ...}`/`link_interval_dt`  After: `link_interval_percent`.",
   [N("rollup-removals", "upgrade_visualization")],
   flag=True, req="The exact old/new style key strings (full dotted `formatter.*` form) were not verified; the note only names `link_interval_dt` -> `link_interval_percent`. A style-dict key is not locatable by name.")

# ---------------------------------------------------------------- non-locatable / unconfirmed records
bc("Environment: Qiskit 1.0 requires `symengine>=0.11` on every platform (previously optional/fallback to sympy, pinned `<0.10`), `rustworkx>=0.14.0` (was 0.13.0), `numpy>=1.17,<2` and `typing-extensions` unconditionally; `psutil` and `ply` are no longer dependencies (requirements.txt diff 0.25.0..1.0.1). Building from source needs Rust >= 1.70.",
   None, "environment", None,
   "Install compatible versions (symengine>=0.11, rustworkx>=0.14, numpy<2); on i686 / 32-bit Windows / s390x symengine must be built from source.",
   [N("platform-support", "upgrade"), N("symengine_1", "upgrade"), N("add-token-swapper-synthesis-plugin", "upgrade"), N("bump-msrv", "upgrade"), "requirements.txt diff 0.25.0..1.0.1"])

bc("Environment/behaviour: with `psutil` removed in 1.0 the default number of processes used by `parallel_map` (and therefore `transpile` / `PassManager.run`) may differ from earlier releases; `num_processes` arguments, `QISKIT_NUM_PROCS` or the user config can set it.",
   None, "environment", None,
   "Set `QISKIT_NUM_PROCS` or the `num_processes` argument if a specific parallelism is needed.",
   [N("psutil-dependancy-removed", "upgrade")])

bc("Environment: `plot_coupling_map` (1.0.1 `gate_map.py` has `@_optionals.HAS_GRAPHVIZ.require_in_call`, absent at 0.25.0) and, per the 0.45 note, `plot_gate_map`, `plot_error_map`, `plot_circuit_layout` now require the Graphviz system package.",
   None, "environment", None,
   "Install Graphviz (https://graphviz.org/download/) and the `pydot`/`graphviz` Python support the optional check requires.",
   [N("update-gate-map-visualizations", "upgrade"), "qiskit/visualization/gate_map.py@1.0.1"],
   flag=True, req="Only `plot_coupling_map` was confirmed in source; the other three functions rely on the release note.")

bc("Behaviour: the QPY format emitted by `qpy.dump` advanced from version 9 (`QPY_VERSION = 9` at 0.25.0) to 11 (1.0.1); older Qiskit releases cannot load QPY files written by 1.0.",
   None, "environment", None,
   "Pin `version=` in `qpy.dump(..., version=N)` when files must be readable by older Qiskit.",
   [N("qpy-layout", "upgrade"), N("fix-qpy-custom-gates-name-conflict", "upgrade_qpy"), "qiskit/qpy/common.py QPY_VERSION 9 -> 11; qiskit/qpy/interface.py dump(version=...)"])

bc("Behaviour: preset pass managers changed outputs in ways not tied to a signature: RemoveResetInZeroState is no longer used (0.45), `VF2Layout`/`VF2PostLayout` trial limits in levels 1-3 (0.25.x), `UnitaryGate` single-qubit definitions use `UGate`, and `Gate.control()` definitions may differ. `transpile` results are not bit-identical to 0.25.",
   None, "environment", None,
   "Re-validate transpiled outputs; no code change is prescribed by the notes.",
   [N("keep-initial-resets", "upgrade"), N("preset-pm-vf2-max-trials", "upgrade"), N("unitary-u-not-u3", "upgrade"), N("deprecate-unroller", "upgrade")],
   flag=True, req="These are behavioural notes without a stated API trigger; they are not locatable.")

bc("Behaviour (unconfirmed): the 1.0 note states that passing `QuasiDistribution`, `ProbDistribution` or distribution dicts of floats to `plot_histogram(data)` was removed. In 1.0.1 `counts_visualization.py` still defines `_is_deprecated_data_format` but no call site that raises was found, so the actual new behaviour was not confirmed.",
   None, "environment", None,
   "Use `plot_distribution` for quasi/probability distributions (per the release note).",
   [N("remove-visualization-code-deprecated-in-0.22", "upgrade_visualization")],
   flag=True, req="Source confirmation missing: no raising branch found in 1.0.1 `plot_histogram`; kept as non-locatable record.")

bc("Behaviour: external packages can no longer extend the `qiskit` and `qiskit.providers` namespaces (namespace hooks removed in 1.0, deprecated in 0.44); third-party packages whose modules live under `qiskit.*` / `qiskit.providers.*` (e.g. `qiskit.providers.ibmq`, `qiskit.providers.aer`) are not importable through Qiskit anymore.",
   None, "environment", None,
   "Package maintainers should use a standalone top-level namespace (e.g. `qiskit_aer`, `qiskit_ibm_provider`).",
   [N("remove-namespace-hooks", "upgrade_misc")])

bc("Environment: the 0.25.0 `QuasiDistribution.__repr__` rounding (`__ndigits__`, 0.45), the 2^32 qubit/clbit limit of `QuantumCircuit` (bit interning, 1.0) and the reserved plugin name `default` for the init/layout/optimization/scheduling stages (0.45) are behavioural limits with no removable API.",
   None, "environment", None,
   "Rename any custom stage plugin called `default`; no other action.",
   [N("decimals_for_sampler", "upgrade"), N("bit-interning", "upgrade_circuits"), N("default-reserved-plugin-name", "upgrade")])

json.dump({"breaking_changes": bcs}, open(WORK + "/bc_final_list.json", "w"), indent=2)
print(len(bcs), "BCs")
