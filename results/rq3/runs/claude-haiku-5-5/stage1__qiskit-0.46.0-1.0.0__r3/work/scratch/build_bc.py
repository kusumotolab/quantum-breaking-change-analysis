"""Author work/bc_final_list.json for qiskit 0.46.0 -> 1.0.0 (Stage 1 mining).

Every entry was checked against the library clone (tags 0.46.0 and 1.0.0) before it
was written here. Evidence in the references: release-note files (tag 1.0.0) and
source paths (tag named in the reference). Member targets flagged `uncertain` are
the candidates for the precision pass (locator-language.md); the pass itself is
done in precision.py, not here.
"""
import json
import sys

REL = "releasenotes/notes/1.0/"


def note(name):
    return f"{REL}{name}@1.0.0"


def src(tag, path):
    return f"source:{tag}:{path}"


def T(fqn, member=None, uncertain=False):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = uncertain  # the transformer requires the flag on member targets
    return t


BCS = []


def add(refs, desc, bc_type, ctype, adapt, targets=None, argf=None, req=None):
    cobj = {"type": ctype}
    if targets is not None:
        cobj["targets"] = targets
    if argf is not None:
        cobj["argFilters"] = argf
    BCS.append({
        "Id": len(BCS),
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": cobj,
        "Adaptation_method": adapt,
        "RequireInfoFlag": bool(req),
        "RequireInfo": req or "",
    })


# ---------------------------------------------------------------- packaging / environment
add(
    [note("terra-nullius-7ef598626d8118c1.yaml"), src("1.0.0", "qiskit/__init__.py")],
    "Qiskit 1.0.0 removes the qiskit-terra metapackage; an existing install cannot be upgraded in place. "
    "Only the `qiskit` distribution is published; a dependency on `qiskit-terra` must become `qiskit`.",
    None, "environment",
    "Create a new virtual environment and install `qiskit>=1.0`; replace any `qiskit-terra` requirement with `qiskit`.",
)
add(
    [note("symengine_1-c907ed541eeb9a02.yaml"), note("platform-support-f7f693aaf5dec044.yaml"),
     src("0.46.0", "requirements.txt"), src("1.0.0", "requirements.txt")],
    "symengine is a hard requirement on every platform in 1.0.0 (0.46.0 made it conditional on platforms with wheels), "
    "with minimum version >=0.11. i686 Linux, 32-bit Windows and s390x must build symengine from source.",
    None, "environment",
    "Ensure the client's dependency set admits symengine>=0.11 on each platform it supports.",
)
add(
    [note("add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"), src("0.46.0", "requirements.txt"),
     src("1.0.0", "requirements.txt")],
    "Qiskit 1.0.0 requires rustworkx>=0.14.0 (0.46.0 allowed >=0.13.0).",
    None, "environment",
    "Raise the client's rustworkx floor to 0.14.0 where the client pins it.",
)
add(
    [note("psutil-dependancy-removed-bf5366f516d92378.yaml"), src("0.46.0", "requirements.txt")],
    "The psutil dependency is removed. The default number of processes used by parallel_map, transpile and "
    "PassManager.run changes; the new num_processes argument, the QISKIT_NUM_PROCS variable and the "
    "num_processes config field control it.",
    None, "environment",
    "If the client depended on psutil through Qiskit, install it directly; set num_processes where the old parallelism matters.",
)
add(
    [note("bump-msrv-f1449061b057cac5.yaml"), note("platform-support-f7f693aaf5dec044.yaml")],
    "Building Qiskit from source needs Rust 1.70 (was 1.64). PyPI macOS x86_64 wheels need macOS >=10.12. "
    "32-bit Linux and Windows on Python <3.10 drop from Tier 2 to Tier 3.",
    None, "environment",
    "Check the client's build and platform matrix against the new minimums.",
)

# ---------------------------------------------------------------- top-level qiskit namespace
add(
    [note("remove-aer-hooks-1144714bbbdd0fe8.yaml"), src("1.0.0", "qiskit/__init__.py")],
    "`qiskit.Aer` (lazy alias for qiskit_aer.Aer, deprecated in 0.46) is removed from the top-level package.",
    "alias_removal", "reference",
    "Before: `from qiskit import Aer`. After: `from qiskit_aer import Aer` (the release note calls it a drop-in replacement).",
    [T("qiskit.Aer")],
)
add(
    [note("remove-namespace-hooks-995bdb7515a9fe35.yaml"), note("remove-aer-hooks-1144714bbbdd0fe8.yaml"),
     src("1.0.0", "qiskit/__init__.py")],
    "Imports through the legacy namespace redirect `qiskit.providers.aer` stop working, and external packages can no "
    "longer extend the `qiskit` and `qiskit.providers` namespaces.",
    "alias_removal", "reference",
    "Before: `from qiskit.providers.aer import ...`. After: `from qiskit_aer import ...`. Namespace extensions must move to a standalone package name.",
    [T("qiskit.providers.aer")],
)
add(
    [note("remove-ibmq-4bb57a04991da9af.yaml"), src("0.46.0", "qiskit/__init__.py")],
    "`qiskit.IBMQ` (lazy alias for qiskit.providers.ibmq.IBMQ, deprecated in 0.40) is removed.",
    "alias_removal", "reference",
    "Before: `from qiskit import IBMQ`. After: use the qiskit-ibm-provider package (`qiskit_ibm_provider.IBMProvider`), as the old deprecation warning directed.",
    [T("qiskit.IBMQ")],
    req="The sources give only the pointer to qiskit_ibm_provider.IBMProvider; method-by-method equivalence is not verified. The qiskit-ibm-provider migration guide is external and was not fetched.",
)
add(
    [note("__qiskit_version__11305-bcf134513641462b.yaml"), src("0.46.0", "qiskit/__init__.py"),
     src("0.46.0", "qiskit/version.py")],
    "`qiskit.__qiskit_version__` and the `QiskitVersion` class are removed; the 0.46 top-level `__init__` built the former from the latter.",
    "alias_removal", "reference",
    "Before: `qiskit.__qiskit_version__`. After: `qiskit.__version__`.",
    [T("qiskit.__qiskit_version__"), T("qiskit.QiskitVersion"), T("qiskit.version.QiskitVersion")],
)
add(
    [note("remove-execute-699e9aca1662c174.yaml"), src("0.46.0", "qiskit/execute_function.py")],
    "`qiskit.execute` (the transpile-then-run wrapper) and the `qiskit.execute_function` module are removed.",
    "method_removal", "reference",
    "Before: `job = execute(circuit, backend)`. After: `new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)`, "
    "or `BackendSampler(backend).run(circuit)` for primitive-style use (both from the release note).",
    [T("qiskit.execute"), T("qiskit.execute_function")],
)
add(
    [note("refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"), src("0.46.0", "qiskit/__init__.py")],
    "`qiskit.BasicAer` and the `qiskit.providers.basicaer` package are removed; BasicAer's classes became "
    "`qiskit.providers.basic_provider` (BasicProvider, BasicProviderJob, BasicSimulator).",
    "alias_removal", "reference",
    "Before: `from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator')`. After: "
    "`from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator')`, "
    "or `BasicSimulator()`. Statevector and unitary runs: `qiskit.quantum_info.Statevector(qc)` and `Operator(qc).data` (release note).",
    [T("qiskit.BasicAer"), T("qiskit.providers.basicaer")],
)

# ---------------------------------------------------------------- circuit
add(
    [note("remove-bind-parameters-13da38072c28a881.yaml"), src("0.46.0", "qiskit/circuit/quantumcircuit.py")],
    "`QuantumCircuit.bind_parameters` is removed (deprecated in 0.45).",
    "method_removal", "reference",
    "Before: `qc.bind_parameters(values)`. After: `qc.assign_parameters(values)` (drop-in with its defaults, per the release note).",
    [T("qiskit.QuantumCircuit", "bind_parameters", True), T("qiskit.circuit.QuantumCircuit", "bind_parameters", True),
     T("qiskit.circuit.quantumcircuit.QuantumCircuit", "bind_parameters", True)],
)
add(
    [note("deprecate-circuit-qasm-e5bbad027388e3f2.yaml"), note("rollup-removals-ce8326ea90c0ad99.yaml"),
     src("0.46.0", "qiskit/circuit/quantumcircuit.py:1608")],
    "`QuantumCircuit.qasm()` is removed (deprecated in 0.46). It produced the OpenQASM 2 string.",
    "method_removal", "reference",
    "Before: `qc.qasm()`. After: `qiskit.qasm2.dumps(qc)` (or `qasm2.dump(qc, file)`).",
    [T("qiskit.QuantumCircuit", "qasm", True), T("qiskit.circuit.QuantumCircuit", "qasm", True),
     T("qiskit.circuit.quantumcircuit.QuantumCircuit", "qasm", True)],
)
add(
    [note("deprecate-circuit-qasm-e5bbad027388e3f2.yaml"), src("0.46.0", "qiskit/circuit/instruction.py:529")],
    "`Instruction.qasm` is removed, and so is the per-gate `qasm` override family (no `def qasm` left in qiskit/circuit). "
    "Export the whole circuit with qasm2 instead.",
    "method_removal", "reference",
    "Before: `inst.qasm()`. After: build a QuantumCircuit containing the instruction and call `qiskit.qasm2.dumps(qc)`.",
    [T("qiskit.circuit.Instruction", "qasm", True), T("qiskit.circuit.Gate", "qasm", True)],
)
add(
    [note("rollup-removals-ce8326ea90c0ad99.yaml"), src("0.46.0", "qiskit/circuit/quantumregister.py")],
    "`QuantumRegister.qasm()` and `ClassicalRegister.qasm()` are removed (internal to the legacy OpenQASM 2 exporter).",
    "method_removal", "reference",
    "No replacement is needed; export the circuit with `qiskit.qasm2.dumps`.",
    [T("qiskit.QuantumRegister", "qasm", True), T("qiskit.ClassicalRegister", "qasm", True),
     T("qiskit.circuit.QuantumRegister", "qasm", True), T("qiskit.circuit.ClassicalRegister", "qasm", True)],
)
add(
    [note("rollup-removals-ce8326ea90c0ad99.yaml"), note("remove-extensions-ce520ba419c93c58.yaml"),
     src("0.46.0", "qiskit/circuit/quantumcircuit.py:3552")],
    "The deprecated duplicate gate methods `QuantumCircuit.cnot`, `toffoli`, `fredkin`, `mct` and `i` are removed.",
    "method_removal", "reference",
    "Before: `qc.cnot / toffoli / fredkin / mct / i`. After: `qc.cx / ccx / cswap / mcx / id`.",
    [T("qiskit.QuantumCircuit", "cnot", True), T("qiskit.QuantumCircuit", "toffoli", True),
     T("qiskit.QuantumCircuit", "fredkin", True), T("qiskit.QuantumCircuit", "mct", True),
     T("qiskit.QuantumCircuit", "i", True), T("qiskit.circuit.QuantumCircuit", "cnot", True),
     T("qiskit.circuit.QuantumCircuit", "toffoli", True), T("qiskit.circuit.QuantumCircuit", "fredkin", True),
     T("qiskit.circuit.QuantumCircuit", "mct", True), T("qiskit.circuit.QuantumCircuit", "i", True)],
)
add(
    [note("remove-extensions-ce520ba419c93c58.yaml"), src("0.46.0", "qiskit/circuit/quantumcircuit.py:4293")],
    "The circuit builder methods `diagonal`, `iso`/`iso`, `hamiltonian`, `uc`, `ucrx`, `ucry`, `ucrz` and `squ` are removed "
    "from QuantumCircuit (the 0.46 bodies append DiagonalGate, Isometry, HamiltonianGate, UCGate, UCRXGate, UCRYGate, UCRZGate).",
    "method_removal", "reference",
    "Before: `qc.diagonal(diag, q)`, `qc.hamiltonian(op, t, qs)`, `qc.uc(gates, controls, target)`, `qc.ucrx(angles, controls, target)`. "
    "After: `qc.append(DiagonalGate(diag), [q])`, `qc.append(HamiltonianGate(data=op, time=t), qs)`, `qc.append(UCGate(gates, up_to_diagonal), [target] + controls)`, "
    "`qc.append(UCRXGate(angles), [target] + controls)` (the same pattern for ucry/ucrz). The mapping follows the removed bodies at 0.46.0.",
    [T("qiskit.QuantumCircuit", "diagonal", True), T("qiskit.QuantumCircuit", "iso", True),
     T("qiskit.QuantumCircuit", "hamiltonian", True), T("qiskit.QuantumCircuit", "uc", True),
     T("qiskit.QuantumCircuit", "ucrx", True), T("qiskit.QuantumCircuit", "ucry", True),
     T("qiskit.QuantumCircuit", "ucrz", True), T("qiskit.QuantumCircuit", "squ", True),
     T("qiskit.circuit.QuantumCircuit", "diagonal", True), T("qiskit.circuit.QuantumCircuit", "iso", True),
     T("qiskit.circuit.QuantumCircuit", "hamiltonian", True), T("qiskit.circuit.QuantumCircuit", "uc", True),
     T("qiskit.circuit.QuantumCircuit", "ucrx", True), T("qiskit.circuit.QuantumCircuit", "ucry", True),
     T("qiskit.circuit.QuantumCircuit", "ucrz", True), T("qiskit.circuit.QuantumCircuit", "squ", True)],
    req="`squ` has no mapping in the release note (it was written as SingleQubitUnitary -> UnitaryGate); the body was not traced further. Confirm each replacement before use.",
)
add(
    [note("rollup-removals-ce8326ea90c0ad99.yaml"), src("0.46.0", "qiskit/circuit/quantumcircuit.py:4749")],
    "`QuantumCircuit.snapshot` is removed. The snapshot instruction it created is part of the removed extensions package.",
    "method_removal", "reference",
    "No direct replacement stated in the Qiskit 1.0 sources; the release note points at Aer save instructions.",
    [T("qiskit.QuantumCircuit", "snapshot", True), T("qiskit.circuit.QuantumCircuit", "snapshot", True)],
    req="The release note (remove-extensions) only says Snapshot is 'superseded by Aer's save instructions'. No Before -> After is given; depends on how the client used snapshots.",
)
add(
    [note("remove-extensions-ce520ba419c93c58.yaml"), src("0.46.0", "qiskit/extensions/__init__.py"),
     src("0.46.0", "qiskit/extensions/quantum_initializer/squ.py")],
    "The `qiskit.extensions` package is removed: `SingleQubitUnitary`, the circuit-level `Snapshot` (the pulse `Snapshot` is unaffected), "
    "`ExtensionError`, the quantum_initializer and simulator subpackages. The library gates it re-exported live in `qiskit.circuit.library`.",
    "alias_removal", "reference",
    "Before: `from qiskit.extensions import UnitaryGate, SingleQubitUnitary, Initialize`. After: `from qiskit.circuit.library import UnitaryGate, Initialize`; "
    "SingleQubitUnitary becomes UnitaryGate (per the release note).",
    [T("qiskit.extensions")],
    req="Snapshot has no migration path in the release note; the pulse Snapshot (qiskit.pulse.Snapshot) still exists and is not affected.",
)
add(
    [note("fixes_10744-83e5f33f5db74a22.yaml"), src("0.46.0", "qiskit/circuit/bit.py:74"),
     src("1.0.0", "qiskit/circuit/quantumcircuit.py:73")],
    "`Bit.register` and `Bit.index` properties are removed (deprecated in 0.25). Qubits and clbits only live inside a circuit.",
    "field_removal", "reference",
    "Before: `q.register`, `q.index`. After: `qc.find_bit(q)` returns `BitLocations(index, registers)`, use `.index` and `.registers`.",
    [T("qiskit.circuit.Bit", "register", True), T("qiskit.circuit.Bit", "index", True),
     T("qiskit.circuit.Qubit", "register", True), T("qiskit.circuit.Qubit", "index", True),
     T("qiskit.circuit.Clbit", "register", True), T("qiskit.circuit.Clbit", "index", True)],
)
add(
    [note("deprecate-circuit-qasm-e5bbad027388e3f2.yaml"), src("0.46.0", "qiskit/circuit/register.py:56")],
    "`Register.name_format` (a deprecated regex-based attribute from 0.40) is removed; register names have no restriction any more.",
    "field_removal", "reference",
    "No replacement is needed. Remove any use of `name_format`.",
    [T("qiskit.circuit.Register", "name_format", True), T("qiskit.circuit.QuantumRegister", "name_format", True),
     T("qiskit.circuit.ClassicalRegister", "name_format", True)],
)
add(
    [note("remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"), src("0.46.0", "qiskit/circuit/quantumcircuit.py:355")],
    "The data-only `header` and `extension_lib` attributes of QuantumCircuit are removed (deprecated in 0.45); they served the OpenQASM 2 exporter.",
    "field_removal", "reference",
    "No replacement; the OpenQASM 2 header comes from `qiskit.qasm2.dumps`.",
    [T("qiskit.QuantumCircuit", "header", True), T("qiskit.QuantumCircuit", "extension_lib", True),
     T("qiskit.circuit.QuantumCircuit", "header", True), T("qiskit.circuit.QuantumCircuit", "extension_lib", True)],
)
add(
    [note("rollup-removals-ce8326ea90c0ad99.yaml"), src("0.46.0", "qiskit/circuit/quantumcircuit.py:484"),
     src("1.0.0", "qiskit/circuit/quantumcircuit.py:469")],
    "Setting `QuantumCircuit.metadata` to None is no longer allowed (deprecated in 0.24/0.43). The setter now raises TypeError for anything that is not a dict.",
    None, "write",
    "Before: `qc.metadata = None`. After: `qc.metadata = {}`.",
    [T("qiskit.QuantumCircuit", "metadata")],
)
add(
    [note("singletonize-instructions-78723f68cd0ac03f.yaml"), src("1.0.0", "qiskit/circuit/singleton.py")],
    "Standard Measure and Reset instances are immutable: setting label, duration, unit or condition raises unless those are passed as "
    "constructor keyword arguments. Mutation needs `to_mutable()`, and conditions use `c_if`.",
    None, "write",
    "Before: `m = Measure(); m.label = 'x'`. After: `Measure(label='x')`, or `m.to_mutable()` and then assign, or `c_if` for conditions.",
    [T("qiskit.circuit.Measure", "label", True), T("qiskit.circuit.Measure", "duration", True),
     T("qiskit.circuit.Measure", "unit", True), T("qiskit.circuit.Measure", "condition", True),
     T("qiskit.circuit.Reset", "label", True), T("qiskit.circuit.Reset", "duration", True),
     T("qiskit.circuit.Reset", "unit", True), T("qiskit.circuit.Reset", "condition", True)],
)
add(
    [note("5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"), src("0.46.0", "qiskit/circuit/library/arithmetic/integer_comparator.py:104")],
    "`IntegerComparator.num_ancilla_qubits` (deprecated since 0.16/0.23) is removed.",
    "field_removal", "reference",
    "Before: `cmp.num_ancilla_qubits`. After: `cmp.num_ancillas`.",
    [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits", True),
     T("qiskit.circuit.library.arithmetic.IntegerComparator", "num_ancilla_qubits", True),
     T("qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator", "num_ancilla_qubits", True)],
)
add(
    [note("remove-cfun-toplevel-5d0d58bed83d57ed.yaml"), src("0.46.0", "qiskit/circuit/__init__.py")],
    "The deprecated lazy top-level names `qiskit.circuit.Int1`, `Int2`, `BooleanExpression` and `classical_function` are removed.",
    "alias_removal", "reference",
    "Before: `from qiskit.circuit import Int1, classical_function`. After: import from `qiskit.circuit.classicalfunction` (requires tweedledum), "
    "using the module the 0.46 `__getattr__` mapped to (`Int1`/`Int2` from `.types`).",
    [T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"), T("qiskit.circuit.BooleanExpression"),
     T("qiskit.circuit.classical_function")],
)
add(
    [src("0.46.0", "qiskit/circuit/library/evolved_operator_ansatz.py"), src("1.0.0", "qiskit/circuit/library/n_local/evolved_operator_ansatz.py")],
    "The module path `qiskit.circuit.library.evolved_operator_ansatz` is removed; EvolvedOperatorAnsatz moved to `n_local`. The class is still exported from `qiskit.circuit.library`.",
    "alias_removal", "reference",
    "Before: `from qiskit.circuit.library.evolved_operator_ansatz import EvolvedOperatorAnsatz`. After: `from qiskit.circuit.library import EvolvedOperatorAnsatz`.",
    [T("qiskit.circuit.library.evolved_operator_ansatz")],
)
add(
    [note("rollup-removals-ce8326ea90c0ad99.yaml"), src("0.46.0", "qiskit/circuit/qpy_serialization.py")],
    "The module path `qiskit.circuit.qpy_serialization` is removed (deprecated in 0.40).",
    "alias_removal", "reference",
    "Before: `from qiskit.circuit import qpy_serialization`. After: `from qiskit import qpy`.",
    [T("qiskit.circuit.qpy_serialization")],
)

# ---------------------------------------------------------------- legacy QASM / tools / test
add(
    [note("remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"), src("0.46.0", "qiskit/qasm/__init__.py")],
    "The legacy OpenQASM 2 parser package `qiskit.qasm` (and its node/pygments modules) is removed.",
    "alias_removal", "reference",
    "Before: parse with `qiskit.qasm`. After: `qiskit.qasm2` (`qasm2.load` / `qasm2.loads`) or `QuantumCircuit.from_qasm_file` / `from_qasm_str`.",
    [T("qiskit.qasm")],
)
add(
    [note("remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"), src("0.46.0", "qiskit/converters/ast_to_dag.py")],
    "`qiskit.converters.ast_to_dag` is removed; it converted the legacy parser's AST to a DAG.",
    "method_removal", "reference",
    "Before: `ast_to_dag(ast)`. After: `circuit_to_dag(QuantumCircuit.from_qasm_str(text))`.",
    [T("qiskit.converters.ast_to_dag")],
)
add(
    [note("remove-qiskit-test-8f3f43ed2a185f2f.yaml"), note("remove-ibmq-4bb57a04991da9af.yaml"), src("0.46.0", "qiskit/test/__init__.py")],
    "`qiskit.test` is no longer a public module (no replacement; keep test helpers in the client's own harness). "
    "The `qiskit.test.mock` import path is also removed.",
    "alias_removal", "reference",
    "`qiskit.test` has no alternative. For `qiskit.test.mock`, import the fake backends from `qiskit.providers.fake_provider` (see the fake-provider entries).",
    [T("qiskit.test"), T("qiskit.test.mock")],
)
add(
    [note("remove-tools-2d13fc5ec1f45336.yaml"), src("0.46.0", "qiskit/tools/parallel.py")],
    "`qiskit.tools.parallel_map` is removed; the function is now `qiskit.utils.parallel_map`.",
    "alias_removal", "reference",
    "Before: `from qiskit.tools import parallel_map`. After: `from qiskit.utils import parallel_map`.",
    [T("qiskit.tools.parallel_map"), T("qiskit.tools.parallel")],
)
add(
    [note("remove-tools-2d13fc5ec1f45336.yaml"), src("0.46.0", "qiskit/tools/visualization.py")],
    "`qiskit.tools.visualization` is removed (a redirect to qiskit.visualization since 0.8).",
    "alias_removal", "reference",
    "Before: `from qiskit.tools.visualization import plot_histogram`. After: `from qiskit.visualization import plot_histogram`.",
    [T("qiskit.tools.visualization")],
)
add(
    [note("remove-tools-2d13fc5ec1f45336.yaml"), src("0.46.0", "qiskit/tools/events/__init__.py")],
    "`qiskit.tools.events` and `qiskit.tools.progressbar` are removed.",
    "alias_removal", "reference",
    "The release note says the functionality is better covered by dedicated packages such as tqdm; no Before -> After is given.",
    [T("qiskit.tools.events"), T("qiskit.tools.events.progressbar")],
    req="No migration code in the sources; the release note only names tqdm as a suitable package.",
)
add(
    [note("remove-tools-2d13fc5ec1f45336.yaml"), note("remove-ibmq-4bb57a04991da9af.yaml"),
     src("0.46.0", "qiskit/tools/__init__.py")],
    "The `qiskit.tools` package is removed as a whole (deprecated in 0.46). Only `parallel_map` survives, and it moved to `qiskit.utils`.",
    "alias_removal", "reference",
    "Each submodule has its own entry: parallel_map -> qiskit.utils, visualization -> qiskit.visualization, events/progressbar -> tqdm (per the release note), jupyter/monitor -> qiskit_ibm_provider.",
    [T("qiskit.tools")],
)
add(
    [note("remove-ibmq-4bb57a04991da9af.yaml"), src("0.46.0", "qiskit/tools/jupyter/__init__.py"),
     src("0.46.0", "qiskit/tools/monitor/__init__.py")],
    "`qiskit.tools.jupyter` (Jupyter magics and widgets) and `qiskit.tools.monitor` (job monitor for JobV1) are removed.",
    "alias_removal", "reference",
    "The release note points at `qiskit_ibm_provider.jupyter` for the Jupyter tools; the monitor has no stated replacement.",
    [T("qiskit.tools.jupyter"), T("qiskit.tools.monitor")],
    req="qiskit_ibm_provider is an external package not inspected here. The job monitor has no replacement in the sources.",
)

# ---------------------------------------------------------------- transpiler
add(
    [note("remove-deprecated-unroller-4693330708c681e0.yaml"), src("0.46.0", "qiskit/transpiler/passes/basis/unroller.py")],
    "The `Unroller` pass is removed (deprecated in 0.45).",
    "class_removal", "reference",
    "Before: `PassManager([Unroller(basis_gates)])`. After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` "
    "with `std_eqlib = StandardEquivalenceLibrary` (the release note's example, with the missing comma after the first pass added).",
    [T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller"),
     T("qiskit.transpiler.passes.basis.unroller.Unroller")],
)
add(
    [note("remove-old-noise-passes-7e157023a04f5f16.yaml"), src("0.46.0", "qiskit/transpiler/passes/layout/noise_adaptive_layout.py")],
    "The `NoiseAdaptiveLayout` pass is removed, with the `noise_adaptive` layout_method plugin.",
    "class_removal", "reference",
    "The release note says VF2Layout and VF2PostLayout largely supersede it, but gives no Before -> After.",
    [T("qiskit.transpiler.passes.NoiseAdaptiveLayout"), T("qiskit.transpiler.passes.layout.NoiseAdaptiveLayout"),
     T("qiskit.transpiler.passes.layout.noise_adaptive_layout.NoiseAdaptiveLayout")],
    req="No explicit migration; the fix depends on how the client used the pass. The `layout_method='noise_adaptive'` string is not AST-locatable.",
)
add(
    [note("remove-old-noise-passes-7e157023a04f5f16.yaml"), src("0.46.0", "qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py")],
    "The `CrosstalkAdaptiveSchedule` pass is removed (deprecated in 0.46). It depended on custom BackendProperties fields that no backend sets.",
    "class_removal", "reference",
    "No replacement in the sources. The release note says the code remains in Qiskit 0.46.x for custom workflows.",
    [T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"),
     T("qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule"),
     T("qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule.CrosstalkAdaptiveSchedule")],
    req="No replacement exists in the sources; the client needs a decision (drop the pass or stay on 0.46.x for that workflow).",
)
add(
    [note("rollup-removals-ce8326ea90c0ad99.yaml"), src("0.46.0", "qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py")],
    "The `LinearFunctionsSynthesis` pass is removed (deprecated in 0.40); it was a thin wrapper around HighLevelSynthesis.",
    "class_removal", "reference",
    "The release note says to use `HighLevelSynthesis`. No Before -> After code is given.",
    [T("qiskit.transpiler.passes.LinearFunctionsSynthesis"), T("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"),
     T("qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis")],
    req="The replacement's signature and the old pass's argument mapping were not compared; no Before -> After is given in the sources.",
)
add(
    [note("rollup-removals-ce8326ea90c0ad99.yaml"), src("0.46.0", "qiskit/transpiler/passes/scheduling/calibration_creators.py"),
     src("0.46.0", "qiskit/transpiler/passes/scheduling/rzx_templates.py")],
    "The module paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `...scheduling.rzx_templates` are removed.",
    "alias_removal", "reference",
    "Before: `from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder`. After: `from qiskit.transpiler.passes import RZXCalibrationBuilder` (and `rzx_templates` from `qiskit.transpiler.passes`).",
    [T("qiskit.transpiler.passes.scheduling.calibration_creators"), T("qiskit.transpiler.passes.scheduling.rzx_templates")],
)
add(
    [src("0.46.0", "qiskit/transpiler/propertyset.py"), src("1.0.0", "qiskit/passmanager/compilation_status.py")],
    "The module path `qiskit.transpiler.propertyset` is removed; PropertySet now lives in `qiskit.passmanager.compilation_status`. The name is still exported from `qiskit.transpiler`.",
    "alias_removal", "reference",
    "Before: `from qiskit.transpiler.propertyset import PropertySet`. After: `from qiskit.transpiler import PropertySet`.",
    [T("qiskit.transpiler.propertyset")],
)
add(
    [note("upgrade-pass-manager-98aa64edde67b5bb.yaml"), src("0.46.0", "qiskit/passmanager/flow_controllers.py")],
    "The `FlowController` base class is removed from `qiskit.transpiler`, `qiskit.passmanager` and `qiskit.passmanager.flow_controllers`.",
    "class_removal", "reference",
    "The release note gives no replacement class name for FlowController subclasses. Use the flow controllers that remain (FlowControllerLinear, ConditionalController, DoWhileController).",
    [T("qiskit.transpiler.FlowController"), T("qiskit.passmanager.FlowController"),
     T("qiskit.passmanager.flow_controllers.FlowController")],
    req="No stated replacement for code that subclasses or type-checks FlowController.",
)
add(
    [note("rollup-removals-ce8326ea90c0ad99.yaml"), note("upgrade-pass-manager-98aa64edde67b5bb.yaml"),
     src("0.46.0", "qiskit/transpiler/fencedobjs.py"), src("0.46.0", "qiskit/transpiler/runningpassmanager.py")],
    "The fenced-object helpers `FencedObject`, `FencedPropertySet`, `FencedDAGCircuit` and `RunningPassManager` are removed.",
    "class_removal", "reference",
    "The release note names no replacement.",
    [T("qiskit.transpiler.FencedPropertySet"), T("qiskit.transpiler.FencedDAGCircuit"),
     T("qiskit.transpiler.fencedobjs"), T("qiskit.transpiler.fencedobjs.FencedObject"),
     T("qiskit.transpiler.runningpassmanager.RunningPassManager")],
    req="No replacement is named in the sources. These were used to pass pipeline state in 0.46 and their replacement is not described.",
)
add(
    [note("upgrade-pass-manager-98aa64edde67b5bb.yaml"), src("0.46.0", "qiskit/transpiler/passmanager.py:350")],
    "`PassManager.passes()` and `StagedPassManager.passes()` (list of dicts) are removed; the pipeline is now read as flat tasks.",
    "method_removal", "reference",
    "Before: `pm.passes()`. After: `pm.to_flow_controller().tasks`.",
    [T("qiskit.transpiler.PassManager", "passes", True), T("qiskit.transpiler.passmanager.PassManager", "passes", True),
     T("qiskit.transpiler.StagedPassManager", "passes", True), T("qiskit.transpiler.passmanager.StagedPassManager", "passes", True)],
)
add(
    [note("upgrade-pass-manager-98aa64edde67b5bb.yaml"), src("0.46.0", "qiskit/transpiler/passmanager.py:114")],
    "`PassManager.append` and `StagedPassManager.append` no longer accept `**flow_controller_conditions` (the `condition=` and `do_while=` keywords, deprecated in 0.45).",
    "var_keyword_removal", "reference",
    "Before: `pm.append(p, condition=cond, do_while=dw)`. After: `pm.append(ConditionalController(DoWhileController(p, do_while=dw), condition=cond))` "
    "(or pass the controller in the PassManager constructor), as in the release note.",
    [T("qiskit.transpiler.PassManager", "append", True), T("qiskit.transpiler.passmanager.PassManager", "append", True),
     T("qiskit.transpiler.StagedPassManager", "append", True), T("qiskit.transpiler.passmanager.StagedPassManager", "append", True)],
)
add(
    [note("upgrade-pass-manager-98aa64edde67b5bb.yaml"), src("0.46.0", "qiskit/transpiler/passmanager.py:117")],
    "The `max_iteration` argument is removed from `PassManager.append` and `PassManager.replace`; it is set on the PassManager constructor.",
    "optional_param_removal", "reference",
    "Before: `pm.append(p, max_iteration=n)`. After: `PassManager(max_iteration=n)` in the constructor (the 1.0 signature takes `max_iteration` there).",
    [T("qiskit.transpiler.PassManager", "append", True), T("qiskit.transpiler.PassManager", "replace", True),
     T("qiskit.transpiler.passmanager.PassManager", "append", True), T("qiskit.transpiler.passmanager.PassManager", "replace", True),
     T("qiskit.transpiler.StagedPassManager", "append", True), T("qiskit.transpiler.StagedPassManager", "replace", True)],
)
add(
    [note("upgrade-pass-manager-98aa64edde67b5bb.yaml"), src("0.46.0", "qiskit/passmanager/flow_controllers.py:53")],
    "The `append` methods of ConditionalController, DoWhileController and FlowControllerLinear are removed; the task pipeline is frozen at construction.",
    "method_removal", "reference",
    "Before: `ctl = ConditionalController(); ctl.append(p)`. After: `ConditionalController(p, condition=cond)` (pass the tasks to the constructor).",
    [T("qiskit.passmanager.ConditionalController", "append", True), T("qiskit.passmanager.DoWhileController", "append", True),
     T("qiskit.passmanager.FlowControllerLinear", "append", True), T("qiskit.transpiler.ConditionalController", "append", True),
     T("qiskit.transpiler.DoWhileController", "append", True), T("qiskit.passmanager.flow_controllers.ConditionalController", "append", True),
     T("qiskit.passmanager.flow_controllers.DoWhileController", "append", True),
     T("qiskit.passmanager.flow_controllers.FlowControllerLinear", "append", True)],
)
add(
    [note("deprecation-passmanager-0.25-95eb9b45b517370a.yaml"), src("0.46.0", "qiskit/transpiler/preset_passmanagers/common.py")],
    "`qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` is removed (deprecated since 0.25).",
    "method_removal", "reference",
    "Before: `get_vf2_call_limit(...)`. After: `get_vf2_limits(...)` (from the same module).",
    [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
)
add(
    [note("deprecate_aquire_alignment-28f64480ed838328.yaml"), src("0.46.0", "qiskit/transpiler/target.py:1161")],
    "The deprecated `Target.aquire_alignment` (typo) property is removed.",
    "field_removal", "reference",
    "Before: `target.aquire_alignment`. After: `target.acquire_alignment`.",
    [T("qiskit.transpiler.Target", "aquire_alignment", True), T("qiskit.transpiler.target.Target", "aquire_alignment", True)],
)
add(
    [note("remove-dag-none-be220777dc246803.yaml"), src("0.46.0", "qiskit/dagcircuit/dagcircuit.py:660")],
    "`DAGCircuit.apply_operation_back` and `apply_operation_front` no longer accept None for qargs or cargs.",
    None, "call",
    "Before: `dag.apply_operation_back(op, None, None)`. After: pass the empty tuple `()`.",
    [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", True), T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", True)],
)
add(
    [note("preset-pass-manager-approximation-degree-503198b1974adf79.yaml"), src("0.46.0", "qiskit/transpiler/preset_passmanagers/__init__.py:86"),
     src("1.0.0", "qiskit/transpiler/preset_passmanagers/__init__.py:87")],
    "The default of `approximation_degree` in `generate_preset_pass_manager` changes from None (implicit approximation of near-identity gates) to 1.0 (exact).",
    "default_value_change", "call",
    "To keep the 0.46 approximation behaviour, pass `approximation_degree` explicitly.",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    argf={"omits": [{"name": "approximation_degree", "position": 14}]},
)
add(
    [note("Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"), src("0.46.0", "qiskit/providers/backend_compat.py:33"),
     src("1.0.0", "qiskit/providers/backend_compat.py:32")],
    "Defaults of `add_delay` and `filter_faulty` in `convert_to_target` change from False to True; the converted target now adds delay instructions and drops faulty ones.",
    "default_value_change", "call",
    "To keep the 0.46 behaviour, pass `add_delay=False, filter_faulty=False` explicitly.",
    [T("qiskit.providers.convert_to_target"), T("qiskit.providers.backend_compat.convert_to_target")],
)

# ---------------------------------------------------------------- pulse
add(
    [note("remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"), src("0.46.0", "qiskit/pulse/library/parametric_pulses.py:54"),
     src("1.0.0", "qiskit/pulse/library/symbolic_pulses.py:719")],
    "The `ParametricPulse` class is removed. The library pulses Gaussian, GaussianSquare, Drag and Constant keep their names but no longer inherit from it: they are "
    "SymbolicPulse-based in 1.0.0.",
    "class_removal", "reference",
    "Before: `isinstance(p, ParametricPulse)` or `class X(ParametricPulse)`. After: use `SymbolicPulse` (the release note), or test the concrete pulse classes.",
    [T("qiskit.pulse.ParametricPulse"), T("qiskit.pulse.library.ParametricPulse"),
     T("qiskit.pulse.library.parametric_pulses.ParametricPulse")],
    req="The release note says 'and all subclasses are removed', but Gaussian, GaussianSquare, Drag and Constant still exist in 1.0.0 with a different base. Subclassing them or relying on the old base is not verified here.",
)
add(
    [note("remove-discrete-pulse-library-d7aa098a528161df.yaml"), src("0.46.0", "qiskit/pulse/library/__init__.py")],
    "The discrete pulse functions are removed from `qiskit.pulse.library` (and the `discrete` module): constant, zero, square, sawtooth, triangle, cos, sin, gaussian, "
    "gaussian_deriv, sech, sech_deriv, gaussian_square and drag. Same-named functions remain only in `qiskit.pulse.library.continuous`.",
    "alias_removal", "reference",
    "The release note says each removed pulse has a SymbolicPulse counterpart (for example Gaussian, GaussianSquare, Drag, Constant). No per-function Before -> After is given.",
    [T("qiskit.pulse.library.discrete"), T("qiskit.pulse.library.constant"), T("qiskit.pulse.library.zero"),
     T("qiskit.pulse.library.square"), T("qiskit.pulse.library.sawtooth"), T("qiskit.pulse.library.triangle"),
     T("qiskit.pulse.library.cos"), T("qiskit.pulse.library.sin"), T("qiskit.pulse.library.gaussian"),
     T("qiskit.pulse.library.gaussian_deriv"), T("qiskit.pulse.library.sech"), T("qiskit.pulse.library.sech_deriv"),
     T("qiskit.pulse.library.gaussian_square"), T("qiskit.pulse.library.drag")],
    req="No explicit mapping for each discrete function. Stage 2 must decide per call site whether the SymbolicPulse counterpart or qiskit.pulse.library.continuous is the right replacement; the continuous versions are not verified as drop-in equivalents.",
)
add(
    [note("deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"), src("0.46.0", "qiskit/pulse/instructions/call.py")],
    "The pulse `Call` instruction (`qiskit.pulse.instructions.call.Call`, also exported as `qiskit.pulse.Call`) is removed.",
    "class_removal", "reference",
    "The release note says no alternative pulse instruction is provided.",
    [T("qiskit.pulse.Call"), T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.instructions.call.Call")],
    req="No replacement is provided by upstream; the client needs a decision on each use.",
)
add(
    [note("remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"), src("0.46.0", "qiskit/pulse/builder.py:1232")],
    "Pulse-builder helpers that injected circuits and gates into a pulse context are removed: `cx`, `u1`, `u2`, `u3`, `x`, `call_gate`, `transpiler_settings`, "
    "`active_transpiler_settings`, `circuit_scheduler_settings`, `active_circuit_scheduler_settings`.",
    "method_removal", "reference",
    "Build the schedule from a transpiled circuit: `sched = schedule(transpile(qc, backend), backend)`, then `with pulse.build(backend) as s: pulse.call(sched)` (the release note's example).",
    [T("qiskit.pulse.cx"), T("qiskit.pulse.u1"), T("qiskit.pulse.u2"), T("qiskit.pulse.u3"), T("qiskit.pulse.x"),
     T("qiskit.pulse.transpiler_settings"), T("qiskit.pulse.circuit_scheduler_settings"),
     T("qiskit.pulse.active_transpiler_settings"), T("qiskit.pulse.active_circuit_scheduler_settings"),
     T("qiskit.pulse.builder.cx"), T("qiskit.pulse.builder.u1"), T("qiskit.pulse.builder.u2"),
     T("qiskit.pulse.builder.u3"), T("qiskit.pulse.builder.x"), T("qiskit.pulse.builder.call_gate"),
     T("qiskit.pulse.builder.transpiler_settings"), T("qiskit.pulse.builder.circuit_scheduler_settings"),
     T("qiskit.pulse.builder.active_transpiler_settings"), T("qiskit.pulse.builder.active_circuit_scheduler_settings")],
)
add(
    [note("remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"), src("0.46.0", "qiskit/pulse/builder.py:509")],
    "The `default_transpiler_settings` and `default_circuit_scheduler_settings` arguments of `pulse.builder.build` are removed.",
    "optional_param_removal", "call",
    "Before: `pulse.build(backend, default_transpiler_settings=...)`. After: pass the circuit to `transpile`/`schedule` before `pulse.call` (see the builder entry above).",
    [T("qiskit.pulse.builder.build"), T("qiskit.pulse.build")],
)
add(
    [note("remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"), src("0.46.0", "qiskit/pulse/schedule.py")],
    "`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` are removed (their parameter objects did not assign correctly; issue #11654).",
    "method_removal", "reference",
    "Before: `sb.scoped_parameters()`. After: `sb.parameters`; to tell subroutines apart, iterate `sb.references` and compare each `Schedule.parameters`.",
    [T("qiskit.pulse.ScheduleBlock", "scoped_parameters", True), T("qiskit.pulse.ScheduleBlock", "search_parameters", True),
     T("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters", True), T("qiskit.pulse.schedule.ScheduleBlock", "search_parameters", True)],
)
add(
    [note("symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml"), src("1.0.0", "qiskit/pulse/library/symbolic_pulses.py:399"),
     src("1.0.0", "qiskit/pulse/library/symbolic_pulses.py:451")],
    "Custom SymbolicPulse subclasses are now validated when they are constructed (validation moved into __init__). The new class attribute `disable_validation` (default False) turns it off.",
    None, "subclass",
    "Set `disable_validation = True` on the custom subclass to skip validation (the source docstring says True disables it; the release note's 'False' is inconsistent with the code).",
    [T("qiskit.pulse.SymbolicPulse")],
)
add(
    [note("update-primitive-job-f5c9b31f68c3ec3d.yaml"), src("0.46.0", "qiskit/primitives/primitive_job.py:27"),
     src("1.0.0", "qiskit/primitives/primitive_job.py:25")],
    "`PrimitiveJob` no longer inherits from `JobV1`; it inherits the new abstract `BasePrimitiveJob`.",
    "base_class_removal", "subclass",
    "Code that relies on JobV1 behaviour of PrimitiveJob, or subclasses it, must be checked against BasePrimitiveJob.",
    [T("qiskit.primitives.PrimitiveJob")],
    req="The JobV1 methods that PrimitiveJob no longer provides are not enumerated in the release note; they need a source diff of the JobV1 base to list.",
)
add(
    [note("update-primitive-job-f5c9b31f68c3ec3d.yaml"), src("0.46.0", "qiskit/primitives/primitive_job.py")],
    "`PrimitiveJob.submit` and `PrimitiveJob.wait_for_final_state` are removed (deprecated in 0.46; they were legacy JobV1 plumbing, not intended as public).",
    "method_removal", "reference",
    "The release note names no replacement.",
    [T("qiskit.primitives.PrimitiveJob", "submit", True), T("qiskit.primitives.PrimitiveJob", "wait_for_final_state", True),
     T("qiskit.primitives.primitive_job.PrimitiveJob", "submit", True),
     T("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state", True)],
    req="No replacement is named in the sources.",
)
add(
    [note("dep-estimator-paulilist-ef2bb2865b66f012.yaml"), src("0.46.0", "qiskit/primitives/base/base_estimator.py:159"),
     src("1.0.0", "qiskit/primitives/base/base_estimator.py")],
    "Passing a PauliList as the observable to Estimator.run is no longer supported; the implicit conversion is gone.",
    None, "call",
    "Before: `estimator.run(circuit, pauli_list)`. After: `estimator.run(circuit, SparsePauliOp(pauli_list))`.",
    [T("qiskit.primitives.Estimator", "run", True), T("qiskit.primitives.BackendEstimator", "run", True),
     T("qiskit.primitives.estimator.Estimator", "run", True), T("qiskit.primitives.backend_estimator.BackendEstimator", "run", True)],
)

# ---------------------------------------------------------------- visualization
add(
    [note("remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"), note("remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"),
     src("0.46.0", "qiskit/visualization/pulse/qcstyle.py"), src("0.46.0", "qiskit/visualization/__init__.py")],
    "The matplotlib pulse-visualisation package `qiskit.visualization.pulse` and its exports are removed: `SchedStyle`, `PulseStyle`, `step_wise`, `linear`, `cubic_spline`.",
    "alias_removal", "reference",
    "Use `qiskit.visualization.pulse_drawer` for pulse visualisation (the release note's suggestion).",
    [T("qiskit.visualization.pulse"), T("qiskit.visualization.SchedStyle"), T("qiskit.visualization.PulseStyle"),
     T("qiskit.visualization.step_wise"), T("qiskit.visualization.linear"), T("qiskit.visualization.cubic_spline")],
    req="The release note gives pulse_drawer but no style mapping from SchedStyle or PulseStyle to pulse_drawer arguments.",
)
add(
    [note("iqp-default-1.0-d9335e866ac8fdbc.yaml"), src("0.46.0", "qiskit/visualization/qcstyle.py")],
    "The module path `qiskit.visualization.qcstyle` is removed (deprecated since 0.39).",
    "alias_removal", "reference",
    "Before: `from qiskit.visualization.qcstyle import ...`. After: `from qiskit.visualization.circuit.qcstyle import ...`.",
    [T("qiskit.visualization.qcstyle")],
)
add(
    [note("iqp-default-1.0-d9335e866ac8fdbc.yaml"), src("1.0.0", "qiskit/visualization/circuit/circuit_visualization.py:113")],
    "The default matplotlib circuit style changes to 'iqp' (matching the IBM Quantum Platform). Figures drawn with the default look different.",
    None, "environment",
    "Pass `style='default'` or another named style to keep the old look.",
)
add(
    [note("remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"), src("0.46.0", "qiskit/visualization/counts_visualization.py:72")],
    "`plot_histogram` no longer accepts QuasiDistribution, ProbDistribution or a distribution dict as `data` (deprecated since 0.39).",
    None, "call",
    "Before: `plot_histogram(quasi_dist)`. After: `plot_distribution(quasi_dist)`.",
    [T("qiskit.visualization.plot_histogram"), T("qiskit.visualization.counts_visualization.plot_histogram")],
)
add(
    [note("fix_11143-d32a262538873a9d.yaml"), src("0.46.0", "qiskit/visualization/state_visualization.py")],
    "`num_to_latex_ket` and `numbers_to_latex_terms` are removed from `qiskit.visualization.state_visualization` (removed from the public path since 0.40).",
    "alias_removal", "reference",
    "The release note points at Sympy's `nsimplify` and `latex` as similar functionality; no Before -> After is given.",
    [T("qiskit.visualization.state_visualization.num_to_latex_ket"),
     T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    req="Sympy functions are not a Qiskit API; the exact replacement is not verified.",
)
add(
    [note("remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"), src("0.46.0", "qiskit/visualization/timeline/stylesheet.py:49")],
    "The `link_interval_dt` key of QiskitTimelineStyle is removed; use `link_interval_percent`.",
    None, "environment",
    "Replace the key in any style dict: `link_interval_dt` becomes `link_interval_percent`. The key is a dict string, not an AST-visible name, so it is recorded only.",
)

# ---------------------------------------------------------------- utils
add(
    [note("remove-opflow-qi-utils-3debd943c65b17da.yaml"), src("0.46.0", "qiskit/utils/__init__.py"),
     src("0.46.0", "qiskit/utils/quantum_instance.py")],
    "`QuantumInstance` and the legacy execution utilities are removed: `qiskit.utils.QuantumInstance`, `has_ibmq`, `has_aer`, and the modules "
    "`backend_utils`, `mitigation`, `measurement_error_mitigation`, `run_circuits`.",
    "class_removal", "reference",
    "Use the primitives (Sampler / Estimator) in place of QuantumInstance (the release note's guidance). The QuantumInstance migration guide "
    "is linked from the release note.",
    [T("qiskit.utils.QuantumInstance"), T("qiskit.utils.quantum_instance.QuantumInstance"),
     T("qiskit.utils.has_ibmq"), T("qiskit.utils.has_aer"),
     T("qiskit.utils.backend_utils"), T("qiskit.utils.mitigation"), T("qiskit.utils.measurement_error_mitigation"),
     T("qiskit.utils.run_circuits")],
    req="The QuantumInstance migration guide could not be fetched (redirects to docs.quantum.ibm.com returned 404). Each client use of QuantumInstance needs a per-call mapping to the primitives.",
)
add(
    [note("remove-algorithm-utils-707648b69af439dc.yaml"), src("0.46.0", "qiskit/utils/__init__.py")],
    "The algorithm utilities in `qiskit.utils` are removed: `algorithm_globals`, `summarize_circuits`, `get_entangler_map`, `validate_entangler_map`, `name_args`, and the modules "
    "`arithmetic`, `circuit_utils`, `entangler_map`, `name_unnamed_args`, `validation`.",
    "method_removal", "reference",
    "The release note says these moved to the standalone `qiskit_algorithms.utils` package.",
    [T("qiskit.utils.algorithm_globals"), T("qiskit.utils.summarize_circuits"), T("qiskit.utils.get_entangler_map"),
     T("qiskit.utils.validate_entangler_map"), T("qiskit.utils.name_args"), T("qiskit.utils.arithmetic"),
     T("qiskit.utils.circuit_utils"), T("qiskit.utils.entangler_map"), T("qiskit.utils.name_unnamed_args"),
     T("qiskit.utils.validation")],
    req="The qiskit_algorithms package is external; the name mapping to qiskit_algorithms.utils is not verified here.",
)

# ---------------------------------------------------------------- algorithms / opflow / synthesis
add(
    [note("remove-qiskit-algorithms-a43541fe24b72208.yaml"), src("0.46.0", "qiskit/algorithms/__init__.py")],
    "The `qiskit.algorithms` package is removed (deprecated in 0.44). Its algorithms moved to the standalone `qiskit_algorithms` package.",
    "alias_removal", "reference",
    "Install `qiskit-algorithms` and import from `qiskit_algorithms`.",
    [T("qiskit.algorithms")],
    req="Module-by-module names in qiskit_algorithms are not verified here (the package is external).",
)
add(
    [note("remove-opflow-qi-utils-3debd943c65b17da.yaml"), src("0.46.0", "qiskit/opflow/__init__.py")],
    "The `qiskit.opflow` package is removed (deprecated in 0.44).",
    "alias_removal", "reference",
    "The release note links the Opflow migration guide. That guide's URL redirects, and every redirect target tried returned 404, so the mapping is not in these sources.",
    [T("qiskit.opflow")],
    req="The Opflow migration guide (qisk.it/opflow_migration) was not retrievable; each opflow use needs its own mapping.",
)
add(
    [note("remove_qinfo_synthesis-1917c7ccfcc62180.yaml"), note("deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"),
     src("0.46.0", "qiskit/quantum_info/synthesis/__init__.py"), src("1.0.0", "qiskit/synthesis/__init__.py")],
    "The `qiskit.quantum_info.synthesis` module is removed. Its decomposers moved to `qiskit.synthesis`: OneQubitEulerDecomposer (one_qubit), "
    "TwoQubitBasisDecomposer, XXDecomposer and two_qubit_cnot_decompose (two_qubit). decompose_clifford and decompose_cnotdihedral are removed (use synth_clifford_full and synth_cnotdihedral_full); cnot_rxx_decompose is removed with no replacement.",
    "alias_removal", "reference",
    "Before: `from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer`. After: `from qiskit.synthesis import OneQubitEulerDecomposer`; "
    "`decompose_clifford(c)` -> `synth_clifford_full(c)`; `decompose_cnotdihedral(c)` -> `synth_cnotdihedral_full(c)`.",
    [T("qiskit.quantum_info.synthesis"), T("qiskit.quantum_info.OneQubitEulerDecomposer"),
     T("qiskit.quantum_info.TwoQubitBasisDecomposer"), T("qiskit.quantum_info.XXDecomposer"),
     T("qiskit.quantum_info.two_qubit_cnot_decompose"), T("qiskit.quantum_info.synthesis.OneQubitEulerDecomposer"),
     T("qiskit.quantum_info.synthesis.TwoQubitBasisDecomposer"), T("qiskit.quantum_info.synthesis.XXDecomposer"),
     T("qiskit.quantum_info.synthesis.two_qubit_cnot_decompose"), T("qiskit.quantum_info.synthesis.decompose_clifford"),
     T("qiskit.quantum_info.synthesis.decompose_cnotdihedral"), T("qiskit.quantum_info.synthesis.cnot_rxx_decompose")],
    req="The release note writes the destination as `qiskit.synthesis.two_qubits`; the 1.0.0 source package is `qiskit.synthesis.two_qubit`, which is the path recorded here. cnot_rxx_decompose has no replacement.",
)
add(
    [note("rollup-removals-ce8326ea90c0ad99.yaml"), src("0.46.0", "qiskit/transpiler/synthesis/__init__.py"), src("1.0.0", "qiskit/synthesis/linear/cnot_synth.py")],
    "The `qiskit.transpiler.synthesis` module is removed; it had been deprecated in 0.46 with the following moves: aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> "
    "qiskit.transpiler.passes.synthesis), graysynth -> qiskit.synthesis.synth_cnot_phase_aam, cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh.",
    "alias_removal", "reference",
    "Before: `from qiskit.transpiler.synthesis import cnot_synth`. After: `from qiskit.synthesis import synth_cnot_count_full_pmh`; for AQC use `qiskit.synthesis.unitary.aqc`.",
    [T("qiskit.transpiler.synthesis")],
)

# ---------------------------------------------------------------- fake providers
BACKENDS90 = (
    "FakeAlmaden FakeAlmadenV2 FakeArmonk FakeArmonkV2 FakeAthens FakeAthensV2 FakeAuckland FakeBelem FakeBelemV2 "
    "FakeBoeblingen FakeBoeblingenV2 FakeBogota FakeBogotaV2 FakeBrooklyn FakeBrooklynV2 FakeBurlington FakeBurlingtonV2 "
    "FakeCairo FakeCairoV2 FakeCambridge FakeCambridgeAlternativeBasis FakeCambridgeV2 FakeCasablanca FakeCasablancaV2 "
    "FakeEssex FakeEssexV2 FakeGeneva FakeGuadalupe FakeGuadalupeV2 FakeHanoi FakeHanoiV2 FakeJakarta FakeJakartaV2 "
    "FakeJohannesburg FakeJohannesburgV2 FakeKolkata FakeKolkataV2 FakeLagos FakeLagosV2 FakeLima FakeLimaV2 FakeLondon "
    "FakeLondonV2 FakeManhattan FakeManhattanV2 FakeManila FakeManilaV2 FakeMelbourne FakeMelbourneV2 FakeMontreal "
    "FakeMontrealV2 FakeMumbai FakeMumbaiV2 FakeNairobi FakeNairobiV2 FakeOslo FakeOurense FakeOurenseV2 FakeParis "
    "FakeParisV2 FakePerth FakePoughkeepsie FakePoughkeepsieV2 FakePrague FakeQuito FakeQuitoV2 FakeRochester "
    "FakeRochesterV2 FakeRome FakeRomeV2 FakeRueschlikon FakeSantiago FakeSantiagoV2 FakeSherbrooke FakeSingapore "
    "FakeSingaporeV2 FakeSydney FakeSydneyV2 FakeTenerife FakeTokyo FakeToronto FakeTorontoV2 FakeValencia FakeValenciaV2 "
    "FakeVigo FakeVigoV2 FakeWashington FakeWashingtonV2 FakeYorktown FakeYorktownV2 FakeMumbaiFractionalCX"
).split()
add(
    [note("remove-fake-provider-and-backends-2fcf5256c772935f.yaml"), src("0.46.0", "qiskit/providers/fake_provider/backends/__init__.py"),
     src("0.46.0", "qiskit/providers/fake_provider/__init__.py")],
    "The per-device fake backends (the V1 and V2 `Fake<Device>` classes and the `fake_provider.backends` package) are removed. The 1.0.0 fake_provider keeps only "
    "FakeBackend, FakeQasmBackend, FakePulseBackend, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, FakeOpenPulse2Q, FakeOpenPulse3Q and GenericBackendV2.",
    "alias_removal", "reference",
    "Before: `from qiskit.providers.fake_provider import FakeLagosV2; backend = FakeLagosV2()`. After: `from qiskit_ibm_runtime.fake_provider import FakeLagosV2` "
    "(the release note's migration example; the package qiskit-ibm-runtime must be installed).",
    [T("qiskit.providers.fake_provider.backends")] + [T(f"qiskit.providers.fake_provider.{n}") for n in BACKENDS90],
    req="The qiskit_ibm_runtime package is external and was not inspected; the names are carried over from the release note's example.",
)
add(
    [note("remove-fake-provider-and-backends-2fcf5256c772935f.yaml"), src("0.46.0", "qiskit/providers/fake_provider/fake_provider.py"),
     src("0.46.0", "qiskit/providers/fake_provider/__init__.py")],
    "The fake provider classes `FakeProvider`, `FakeProviderForBackendV2`, `FakeProviderFactory` and the module `fake_provider.fake_provider` are removed.",
    "class_removal", "reference",
    "`FakeProvider` moves to `qiskit_ibm_runtime.fake_provider.FakeProvider` (release note). The other two have no replacement named.",
    [T("qiskit.providers.fake_provider.FakeProvider"), T("qiskit.providers.fake_provider.FakeProviderForBackendV2"),
     T("qiskit.providers.fake_provider.FakeProviderFactory"), T("qiskit.providers.fake_provider.fake_provider")],
    req="FakeProviderForBackendV2 and FakeProviderFactory have no replacement in the release note.",
)
add(
    [note("remove-fake-provider-and-backends-2fcf5256c772935f.yaml"), note("remove-configfake-c009f3d28b4fa12b.yaml"),
     src("0.46.0", "qiskit/providers/fake_provider/fake_qasm_simulator.py"), src("0.46.0", "qiskit/providers/fake_provider/utils/configurable_backend.py")],
    "`FakeQasmSimulator`, `FakeJob`, `FakeQobj` and `ConfigurableFakeBackend` are removed from fake_provider.",
    "class_removal", "reference",
    "`ConfigurableFakeBackend` (deprecated 0.46): the release note says use a suitable FakeBackend. Nothing else is named.",
    [T("qiskit.providers.fake_provider.FakeQasmSimulator"), T("qiskit.providers.fake_provider.FakeJob"),
     T("qiskit.providers.fake_provider.FakeQobj"), T("qiskit.providers.fake_provider.ConfigurableFakeBackend"),
     T("qiskit.providers.fake_provider.utils.configurable_backend")],
    req="No replacement for FakeQasmSimulator, FakeJob or FakeQobj in the sources; ConfigurableFakeBackend's suggested 'a suitable FakeBackend' is not specified further.",
)
add(
    [note("remove-fake-provider-and-backends-2fcf5256c772935f.yaml"), src("0.46.0", "qiskit/providers/fake_provider/fake_backend_v2.py:38"),
     src("1.0.0", "qiskit/providers/fake_provider/generic_backend_v2.py:90")],
    "The V2 test backends are removed: FakeBackendV2 (the export; the class still exists in fake_backend.py but is not exported), FakeBackend5QV2, FakeBackendSimple, "
    "FakeBackendV2LegacyQubitProps, and the modules `fake_backend_v2` and `fake_mumbai_v2`. The release note says they are superseded by GenericBackendV2.",
    "class_removal", "reference",
    "Before: `backend = FakeBackend5QV2()`. After: `backend = GenericBackendV2(num_qubits=5)` (generic properties; results differ from the fixed snapshot, per the release note).",
    [T("qiskit.providers.fake_provider.FakeBackendV2"), T("qiskit.providers.fake_provider.FakeBackend5QV2"),
     T("qiskit.providers.fake_provider.FakeBackendSimple"), T("qiskit.providers.fake_provider.FakeBackendV2LegacyQubitProps"),
     T("qiskit.providers.fake_provider.fake_backend_v2"), T("qiskit.providers.fake_provider.fake_mumbai_v2")],
)

# ---------------------------------------------------------------- qobj converters
add(
    [note("remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"), src("0.46.0", "qiskit/qobj/converters/pulse_instruction.py:92"),
     src("1.0.0", "qiskit/qobj/converters/pulse_instruction.py:124")],
    "Deprecated public converter methods are removed from InstructionToQobjConverter and QobjToInstructionConverter (the convert_* and bind_pulse methods). "
    "The release note says they are replaced by protected methods reached through the single entry point, i.e. calling the converter instance.",
    "method_removal", "reference",
    "Before: `conv.convert_play(instruction)`. After: `conv(instruction)` (both converters define `__call__` in 1.0.0).",
    [T("qiskit.qobj.converters.InstructionToQobjConverter", "convert_acquire", True),
     T("qiskit.qobj.converters.InstructionToQobjConverter", "convert_bundled_acquires", True),
     T("qiskit.qobj.converters.InstructionToQobjConverter", "convert_set_frequency", True),
     T("qiskit.qobj.converters.InstructionToQobjConverter", "convert_shift_frequency", True),
     T("qiskit.qobj.converters.InstructionToQobjConverter", "convert_set_phase", True),
     T("qiskit.qobj.converters.InstructionToQobjConverter", "convert_shift_phase", True),
     T("qiskit.qobj.converters.InstructionToQobjConverter", "convert_delay", True),
     T("qiskit.qobj.converters.InstructionToQobjConverter", "convert_play", True),
     T("qiskit.qobj.converters.InstructionToQobjConverter", "convert_snapshot", True),
     T("qiskit.qobj.converters.QobjToInstructionConverter", "convert_acquire", True),
     T("qiskit.qobj.converters.QobjToInstructionConverter", "convert_set_phase", True),
     T("qiskit.qobj.converters.QobjToInstructionConverter", "convert_shift_phase", True),
     T("qiskit.qobj.converters.QobjToInstructionConverter", "convert_set_frequency", True),
     T("qiskit.qobj.converters.QobjToInstructionConverter", "convert_shift_frequency", True),
     T("qiskit.qobj.converters.QobjToInstructionConverter", "convert_delay", True),
     T("qiskit.qobj.converters.QobjToInstructionConverter", "bind_pulse", True),
     T("qiskit.qobj.converters.QobjToInstructionConverter", "convert_parametric", True),
     T("qiskit.qobj.converters.QobjToInstructionConverter", "convert_snapshot", True)],
)

# ---------------------------------------------------------------- quantum_info
add(
    [note("deprecate_clifford_indexing-5e3500301a696bdc.yaml"), src("0.46.0", "qiskit/quantum_info/operators/symplectic/clifford.py:237")],
    "The deprecated `Clifford.__getitem__` and `__setitem__` (indexing into a Clifford) are removed.",
    "method_removal", "reference",
    "Before: `cliff[i]`. After: index or iterate over `cliff.tableau`.",
    [T("qiskit.quantum_info.Clifford", "__getitem__"), T("qiskit.quantum_info.Clifford", "__setitem__"),
     T("qiskit.quantum_info.operators.symplectic.clifford.Clifford", "__getitem__"),
     T("qiskit.quantum_info.operators.symplectic.clifford.Clifford", "__setitem__")],
    req="Subscript syntax (`cliff[i]`) is not a member reference, so the member pattern cannot see it; Stage 2 needs a text scan or manual review for subscripts.",
)

# ---------------------------------------------------------------- non-locatable behaviour records
add(
    [note("fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml"), src("1.0.0", "qiskit/providers/fake_provider/fake_openpulse_2q.py")],
    "The FakeOpenPulse2Q backend's BackendProperties and PulseDefaults model objects are updated to be consistent and to add missing instructions, "
    "so transpile results targeting this backend change.",
    None, "reference",
    "No code change is implied. Results that depend on FakeOpenPulse2Q's model data will differ.",
    [T("qiskit.providers.fake_provider.FakeOpenPulse2Q")],
)
add(
    [note("remove-aer-hooks-1144714bbbdd0fe8.yaml"), src("1.0.0", "qiskit/providers/fake_provider/fake_pulse_backend.py")],
    "Pulse jobs are no longer supported in fake backends, following the removal of the simulation support in Aer.",
    None, "call",
    "Pulse-level simulation needs another library (the release note suggests Qiskit Dynamics). Remove or move pulse-job uses.",
    [T("qiskit.providers.fake_provider.FakePulseBackend", "run", True), T("qiskit.providers.fake_provider.FakeOpenPulse2Q", "run", True),
     T("qiskit.providers.fake_provider.FakeOpenPulse3Q", "run", True)],
    req="The exact failure mode for a pulse job submitted to a fake backend was not traced in the 1.0.0 source.",
)
add(
    [note("fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml"), src("1.0.0", "qiskit/qpy/common.py")],
    "The default QPY format emitted by `qpy.dump` is now version 11. Files written with 1.0.0 are not readable by older Qiskit releases.",
    None, "call",
    "Where older readers must read the file, use the QPY version the reader supports (check the qpy.dump version argument in 1.0.0).",
    [T("qiskit.qpy.dump")],
    req="Whether qpy.dump takes a version argument in 1.0.0 was not checked against the signature; this affects consumers of the file more than the call site.",
)
add(
    [note("bit-interning-35da0aaa76aa7fc5.yaml")],
    "QuantumCircuit is limited to 2^32 qubits and 2^32 clbits, each counted separately, and to 2^32 unique index sequences per circuit.",
    None, "environment",
    "Only circuits beyond these sizes are affected. Recorded for completeness; not locatable.",
)

add(
    [note("aqc-faster-default-8d47c88fefd1b6f6.yaml"), src("1.0.0", "qiskit/transpiler/passes/synthesis/aqc_plugin.py")],
    "The AQC unitary-synthesis plugin now uses a faster objective-function evaluation by default. Synthesised circuits can differ from 0.46 output.",
    None, "environment",
    "Only needed if exact 0.46 output is required; the AQC plugin is selected by the string 'aqc' (unitary_synthesis_method), which the locator cannot see.",
)
add(
    [note("add-filter-op-nodes-aa024a0f1058e4b7.yaml")],
    "The preset pass managers (transpile and generate_preset_pass_manager) no longer insert barriers before final measurements in the output circuit.",
    None, "environment",
    "Tests or code that count barriers or compare transpiled circuits will see the difference. Not a call-site break, so it is recorded only.",
)
add(
    [note("qasm3-stable-switch-61a10036d1587778.yaml"), src("1.0.0", "qiskit/qasm3/__init__.py:79")],
    "The OpenQASM 3 exporter emits the stabilised switch syntax by default: no terminating `break`, and cases combined on one line. Output for circuits with switch statements changes.",
    None, "call",
    "To keep the pre-certification syntax, pass `experimental=qasm3.ExperimentalFeatures.SWITCH_CASE_V1` to dump/dumps (the release note's flag).",
    [T("qiskit.qasm3.dump"), T("qiskit.qasm3.dumps")],
)

if __name__ == "__main__":
    out = sys.argv[1]
    with open(out, "w", encoding="utf-8") as fh:
        json.dump({"breaking_changes": BCS}, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(f"wrote {len(BCS)} breaking changes to {out}")
