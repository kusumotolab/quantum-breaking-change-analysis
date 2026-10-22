import json, os, sys

WORK = sys.argv[1]
SCRATCH = os.path.join(WORK, "scratch")
NOTES = "releasenotes/notes/"

def read_names(path):
    return [l.strip() for l in open(path) if l.strip()]

fake_old = set(read_names(os.path.join(SCRATCH, "fake_old.txt")))
fake_new = set(read_names(os.path.join(SCRATCH, "fake_new.txt")))
fake_removed = sorted(fake_old - fake_new)
fake_core = ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory",
             "FakeQasmSimulator", "FakeJob", "FakeQobj", "FakeBackendV2", "FakeBackend5QV2"]
# Listed in the 0.23.2 __init__ docstring but not defined anywhere in that tree: not targets.
NOT_DEFINED_AT_OLD = {"FakeRueschlikonV2", "FakeTenerifeV2", "FakeTokyoV2"}
fake_devices = [n for n in fake_removed if n not in fake_core and n not in NOT_DEFINED_AT_OLD]
assert set(fake_core) <= set(fake_removed), set(fake_core) - set(fake_removed)

bcs = []

def T(fqn, member=None, uncertain=False):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(uncertain)
    return d

def add(bc_type, ctype, desc, refs, adapt, targets=None, req=False, req_info="", arg_filters=None):
    co = {"type": ctype}
    if ctype not in ("config", "environment"):
        co["targets"] = targets
    if arg_filters:
        co["argFilters"] = arg_filters
    bcs.append({
        "Id": len(bcs),
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": req,
        "RequireInfo": req_info if req else "",
    })

SRC_OLD = "source 0.23.2:"
SRC_NEW = "absent at 1.3.2"

# ---- Removed packages and modules -------------------------------------------
add("method_removal", "reference",
    "qiskit.execute (and its module qiskit.execute_function) was removed in Qiskit 1.0 (release 1.0.0). "
    "Present at 0.23.2 (qiskit/__init__.py exports it; qiskit/execute_function.py:38 defines it); "
    "absent at 1.3.2.",
    [NOTES + "1.0/remove-execute-699e9aca1662c174.yaml", SRC_OLD + "qiskit/execute_function.py:38", SRC_NEW],
    "Before: `from qiskit import execute; job = execute(circuit, backend)`. "
    "After (from the 1.0 note): `from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)`. "
    "The note also names qiskit.primitives.Sampler / BackendSampler as the primitive-based alternative.",
    [T("qiskit.execute"), T("qiskit.execute_function")])

add("alias_removal", "reference",
    "qiskit.BasicAer and the module qiskit.providers.basicaer were removed in 1.0 (deprecated in 0.46). "
    "0.23.2 qiskit/__init__.py:90 imports BasicAer; qiskit/providers/basicaer/ exists; neither exists at 1.3.2. "
    "Replacement module qiskit.providers.basic_provider exists at 1.3.2 (BasicProvider, BasicSimulator).",
    [NOTES + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", SRC_OLD + "qiskit/__init__.py:90", SRC_NEW],
    "Before: `from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator')`. "
    "After: `from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator')`. "
    "Before: statevector via BasicAer 'statevector_simulator' -> After: `Statevector(qc)` (qiskit.quantum_info). "
    "Before: 'unitary_simulator' -> After: `Operator(qc).data`. The new provider has no global instance.",
    [T("qiskit.BasicAer"), T("qiskit.providers.basicaer")])

add("alias_removal", "reference",
    "qiskit.Aer, qiskit.IBMQ were removed (1.0; deprecated in 0.46 and 0.40). 0.23.2 qiskit/__init__.py defines the "
    "lazy AerWrapper and the IBMQ alias; neither is exported at 1.3.2. The 1.0 note lists qiskit.providers.aer as "
    "removed too, but no qiskit/providers/aer path exists at 0.23.2, so that name is not used as a target.",
    [NOTES + "1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml", NOTES + "1.0/remove-ibmq-4bb57a04991da9af.yaml",
     SRC_OLD + "qiskit/__init__.py (AerWrapper)", SRC_NEW],
    "Aer: `from qiskit_aer import Aer` (drop-in per the 1.0 note). IBMQ: migrate to qiskit-ibm-provider, per the 1.0 note.",
    [T("qiskit.Aer"), T("qiskit.IBMQ")])

add("alias_removal", "reference",
    "qiskit.__qiskit_version__ was removed in 1.0 (deprecated 0.25). 0.23.2 qiskit/__init__.py:103 defines it; "
    "1.3.2 __init__ does not. qiskit.__version__ remains.",
    [NOTES + "1.0/__qiskit_version__11305-bcf134513641462b.yaml", SRC_OLD + "qiskit/__init__.py:103", SRC_NEW],
    "Before: `qiskit.__qiskit_version__['qiskit-terra']`. After: `qiskit.__version__`.",
    [T("qiskit.__qiskit_version__")])

add("alias_removal", "reference",
    "The module qiskit.opflow was removed in 1.0 (deprecated 0.24/0.45).",
    [NOTES + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", SRC_OLD + " (qiskit/opflow/, 72 files)", SRC_NEW],
    "The note points to primitives (qiskit.primitives Estimator/Sampler) as the superseding API. "
    "No line-by-line Before->After is given in the release notes.",
    [T("qiskit.opflow")], req=True,
    req_info="No official per-call migration in the repo's notes; the opflow->primitives mapping depends on how each "
             "client uses opflow operators. Migration guide (qisk.it/opflow_migration) was not reachable from this run.")

add("alias_removal", "reference",
    "The module qiskit.algorithms was removed in 1.0 (deprecated 0.44/0.45). The algorithms moved to the standalone "
    "package qiskit_algorithms (PyPI/GitHub, qiskit-community/qiskit-algorithms). 0.23.2 has 171 files under "
    "qiskit/algorithms; none exist at 1.3.2.",
    [NOTES + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", NOTES + "0.25/deprecate-algorithms-7149dee2da586549.yaml",
     SRC_OLD + " (qiskit/algorithms/)", SRC_NEW],
    "Before: `from qiskit.algorithms import ...`. After: `pip install qiskit-algorithms` and `from qiskit_algorithms import ...`. "
    "Quantum-instance-based and opflow-based algorithms were not migrated (per the 0.25 note).",
    [T("qiskit.algorithms")], req=True,
    req_info="Package names are confirmed by the notes; signature and behaviour parity of each qiskit_algorithms class "
             "with the 0.23.2 version was not checked (the package is not in the library clone).")

add("class_removal", "reference",
    "qiskit.utils.QuantumInstance was removed in 1.0 (deprecated 0.24). 0.23.2 qiskit/utils/__init__.py exports it; "
    "1.3.2 utils does not.",
    [NOTES + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", SRC_OLD + " qiskit/utils/quantum_instance.py", SRC_NEW],
    "The note says QuantumInstance-based execution is superseded by primitives: use qiskit.primitives.Sampler / BackendSampler.",
    [T("qiskit.utils.QuantumInstance")], req=True,
    req_info="The notes name the replacement family (primitives) but give no per-call Before->After mapping for QuantumInstance usage.")

add("method_removal", "reference",
    "qiskit.utils.run_circuits (and find_regs_by_name) were removed in 1.0 with QuantumInstance.",
    [NOTES + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", SRC_OLD + " qiskit/utils/run_circuits.py", SRC_NEW],
    "Use primitives (qiskit.primitives) as the 1.0 note says; no per-call mapping is given.",
    [T("qiskit.utils.run_circuits")], req=True,
    req_info="No per-call replacement in the notes.")

add("alias_removal", "reference",
    "Algorithm utilities were removed from qiskit.utils in 1.0: algorithm_globals, validation, arithmetic, "
    "circuit_utils, entangler_map, name_unnamed_args (deprecated 0.45/0.46). Present at 0.23.2; absent at 1.3.2.",
    [NOTES + "1.0/remove-algorithm-utils-707648b69af439dc.yaml", NOTES + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml",
     SRC_OLD, SRC_NEW],
    "The 1.0 note says these utilities moved to qiskit_algorithms.utils (for algorithm_globals and validation).",
    [T("qiskit.utils.algorithm_globals"), T("qiskit.utils.validation"), T("qiskit.utils.arithmetic"),
     T("qiskit.utils.circuit_utils"), T("qiskit.utils.entangler_map"), T("qiskit.utils.name_unnamed_args")])

add("alias_removal", "reference",
    "The module qiskit.extensions was removed in 1.0 (pending deprecation 0.45, deprecated 0.46). 0.23.2 has 17 files "
    "under qiskit/extensions; none at 1.3.2. Its circuit-level objects moved to qiskit.circuit.library.",
    [NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml", NOTES + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml",
     SRC_OLD + " (qiskit/extensions/)", SRC_NEW],
    "Moved to qiskit.circuit.library (per the 1.0 note): DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, "
    "UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate. Append these instructions with qc.append(...).",
    [T("qiskit.extensions")], req=True,
    req_info="SingleQubitUnitary and Snapshot have no Qiskit replacement (Snapshot is superseded by Aer save instructions); "
             "the per-object argument mapping was not checked against the 0.23.2 signatures.")

add("alias_removal", "reference",
    "The module qiskit.util was removed in 1.0 (deprecated 0.17; removed in the 0.25 cycle note).",
    [NOTES + "0.25/remove-util-3cd9eae2efc95176.yaml", SRC_OLD + " qiskit/util.py", SRC_NEW],
    "Before: `from qiskit.util import ...`. After: `from qiskit.utils import ...`.",
    [T("qiskit.util")])

add("alias_removal", "reference",
    "The package qiskit.tools was removed in 1.0 (deprecated 0.46): visualization, events/progressbar, jupyter, monitor "
    "and the rest. qiskit.tools.parallel_map moved to qiskit.utils.parallel_map.",
    [NOTES + "1.0/remove-tools-2d13fc5ec1f45336.yaml", NOTES + "1.0/remove-ibmq-4bb57a04991da9af.yaml", SRC_OLD + " (21 files)", SRC_NEW],
    "Before: `from qiskit.tools.parallel_map import parallel_map`. After: `from qiskit.utils import parallel_map` "
    "(defined at qiskit/utils/parallel.py:121 at 1.3.2). Other qiskit.tools.* imports: use the replacement named in the note, or drop them.",
    [T("qiskit.tools")])

add("alias_removal", "reference",
    "The module qiskit.test was removed from the public API in 1.0; the qiskit.test.mock import path was removed "
    "(deprecated 0.37). 0.23.2 has 56 files under qiskit/test; none at 1.3.2.",
    [NOTES + "1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml", NOTES + "1.0/remove-ibmq-4bb57a04991da9af.yaml", SRC_OLD + " (qiskit/test/)", SRC_NEW],
    "The 1.0 note says mock backends moved to qiskit.providers.fake_provider. At 1.3.2 most of those names are gone too "
    "(see the fake_provider entries); for them use qiskit_ibm_runtime.fake_provider or GenericBackendV2.",
    [T("qiskit.test")])

add("alias_removal", "reference",
    "The module qiskit.visualization.qcstyle was removed in 1.0 (per the iqp-default 1.0 note).",
    [NOTES + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", SRC_OLD + " qiskit/visualization/qcstyle.py", SRC_NEW],
    "No replacement module is named in the notes; select the drawing style through the style= argument of the drawer.",
    [T("qiskit.visualization.qcstyle")], req=True,
    req_info="No import-level replacement is named in the notes; the exact style-object mapping was not checked.")

add("alias_removal", "reference",
    "The module path qiskit.circuit.qpy_serialization was removed in 1.0 (deprecated 0.40). 0.23.2 has "
    "qiskit/circuit/qpy_serialization.py; at 1.3.2 QPY lives in qiskit.qpy.",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", SRC_OLD + " qiskit/circuit/qpy_serialization.py", SRC_NEW],
    "Before: `from qiskit.circuit.qpy_serialization import dump, load`. After: `from qiskit.qpy import dump, load`.",
    [T("qiskit.circuit.qpy_serialization")])

# ---- Circuit ------------------------------------------------------------------
add("method_removal", "reference",
    "QuantumCircuit duplicate gate methods cnot, toffoli, fredkin, mct and i were removed in 1.0 (deprecated 0.45). "
    "Defined at 0.23.2 (quantumcircuit.py / extensions); absent at 1.3.2.",
    [NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml", NOTES + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml", SRC_OLD, SRC_NEW],
    "Before: qc.cnot(0, 1); qc.toffoli(0, 1, 2); qc.fredkin(0, 1, 2); qc.mct(...); qc.i(0). "
    "After: qc.cx(0, 1); qc.ccx(0, 1, 2); qc.cswap(0, 1, 2); qc.mcx(...); qc.id(0).",
    [T("qiskit.circuit.QuantumCircuit", m) for m in ["cnot", "toffoli", "fredkin", "mct", "i"]])

add("method_removal", "reference",
    "QuantumCircuit extension methods were removed in 1.0 (deprecated 0.45): snapshot, squ, diagonal, hamiltonian, "
    "iso, uc, ucrx, ucry, ucrz. Verified: each is defined at 0.23.2 (qiskit/extensions) and absent from "
    "QuantumCircuit at 1.3.2.",
    [NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml", SRC_OLD + " (qiskit/extensions/*)", SRC_NEW],
    "The note: the operations are still available by appending the instruction. Snapshot has no Qiskit replacement "
    "(Aer save instructions). Other methods: qc.append(<instruction class from qiskit.circuit.library>, qargs).",
    [T("qiskit.circuit.QuantumCircuit", "snapshot"), T("qiskit.circuit.QuantumCircuit", "squ"),
     T("qiskit.circuit.QuantumCircuit", "diagonal"), T("qiskit.circuit.QuantumCircuit", "hamiltonian"),
     T("qiskit.circuit.QuantumCircuit", "iso", True), T("qiskit.circuit.QuantumCircuit", "uc", True),
     T("qiskit.circuit.QuantumCircuit", "ucrx", True), T("qiskit.circuit.QuantumCircuit", "ucry", True),
     T("qiskit.circuit.QuantumCircuit", "ucrz", True)], req=True,
    req_info="Per-method argument mapping onto the library instruction classes is not in the notes; read each 0.23.2 "
             "method body before rewriting. snapshot has no Qiskit replacement.")

add("method_removal", "reference",
    "Instruction.qasm and Gate.qasm (OpenQASM 2 string of a single instruction) were removed in 1.0 (deprecated 0.45).",
    [NOTES + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml", NOTES + "0.25/deprecate-instruction-qasm-9380f721e7bdaf6b.yaml",
     SRC_OLD + " qiskit/circuit/instruction.py:450", SRC_NEW],
    "The 0.25 note says there is no replacement for generating an OpenQASM 2 string for an isolated instruction. "
    "A possible workaround (not stated in the notes): build a one-instruction QuantumCircuit and call qiskit.qasm2.dumps.",
    [T("qiskit.circuit.Instruction", "qasm", True), T("qiskit.circuit.Gate", "qasm", True)], req=True,
    req_info="No official replacement; the workaround above is unverified for the client's use.")

add("method_removal", "reference",
    "QuantumCircuit.qasm() (and QuantumRegister.qasm / ClassicalRegister.qasm) were removed in 1.0 (deprecated 0.46). "
    "The 0.23.2 method is defined in quantumcircuit.py; absent at 1.3.2.",
    [NOTES + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml",
     SRC_OLD, SRC_NEW],
    "Before: `qc.qasm()`. After: `from qiskit import qasm2; qasm2.dumps(qc)` (or qasm2.dump to a file), per the 1.0 note. "
    "The pygments output needs the openqasm-pygments package.",
    [T("qiskit.circuit.QuantumCircuit", "qasm"), T("qiskit.circuit.QuantumRegister", "qasm"),
     T("qiskit.circuit.ClassicalRegister", "qasm")])

add("method_removal", "reference",
    "QuantumCircuit.bind_parameters was removed in 1.0 (deprecated 0.45).",
    [NOTES + "1.0/remove-bind-parameters-13da38072c28a881.yaml", NOTES + "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml",
     SRC_OLD + " quantumcircuit.py", SRC_NEW],
    "Before: qc.bind_parameters(values). After: qc.assign_parameters(values) (drop-in per the 1.0 note).",
    [T("qiskit.circuit.QuantumCircuit", "bind_parameters", True)])

add(None, "write",
    "QuantumCircuit.metadata: setting None was removed in 1.0 (deprecated 0.43). The setter now accepts only a dict and "
    "raises TypeError otherwise (1.3.2 quantumcircuit.py:1402-1406). The default is now {} instead of None (0.24 note).",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", NOTES + "0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml",
     SRC_OLD + " quantumcircuit.py:465", "1.3.2 quantumcircuit.py:1402"],
    "Before: qc.metadata = None (or `if qc.metadata is None`). After: qc.metadata = {} ; test emptiness with `if not qc.metadata`.",
    [T("qiskit.circuit.QuantumCircuit", "metadata")])

add("field_removal", "read",
    "Bit.register and Bit.index properties were removed in 1.0 (deprecated 0.25). They are absent from qiskit/circuit/bit.py "
    "at 1.3.2; the same names are gone from Qubit and Clbit, which inherit from Bit.",
    [NOTES + "1.0/fixes_10744-83e5f33f5db74a22.yaml", SRC_OLD + " qiskit/circuit/bit.py:56,72", SRC_NEW],
    "Before: bit.register / bit.index. After: qc.find_bit(bit) returns the index and the containing registers (per the 1.0 note).",
    [T("qiskit.circuit.Bit", "register"), T("qiskit.circuit.Bit", "index"),
     T("qiskit.circuit.Qubit", "register"), T("qiskit.circuit.Qubit", "index"),
     T("qiskit.circuit.Clbit", "register"), T("qiskit.circuit.Clbit", "index")])

add("field_removal", "read",
    "Register.name_format was removed in 1.0 (deprecated 0.40). There is no register-name restriction any more.",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", SRC_OLD + " qiskit/circuit/register.py", SRC_NEW],
    "No replacement is needed; delete the reference. Register names are no longer checked against a regular expression.",
    [T("qiskit.circuit.Register", "name_format"), T("qiskit.circuit.QuantumRegister", "name_format"),
     T("qiskit.circuit.ClassicalRegister", "name_format")])

add("field_removal", "read",
    "QuantumCircuit.header and QuantumCircuit.extension_lib data attributes were removed in 1.0 (deprecated 0.45).",
    [NOTES + "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", SRC_OLD + " quantumcircuit.py:223 (extension_lib)", SRC_NEW],
    "No replacement; they were internal details of the OpenQASM 2 exporter.",
    [T("qiskit.circuit.QuantumCircuit", "extension_lib"), T("qiskit.circuit.QuantumCircuit", "header")])

add("optional_param_removal", "call",
    "InstructionSet.__init__ lost its circuit_cregs argument in 0.25 (deprecated 0.19). 0.23.2 signature: "
    "__init__(self, circuit_cregs=None, *, resource_requester=None) at qiskit/circuit/instructionset.py:95; at 1.3.2 "
    "only resource_requester remains.",
    [NOTES + "0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml", SRC_OLD + " instructionset.py:95", "1.3.2 instructionset.py"],
    "Before: InstructionSet(circuit_cregs=...) or manual construction with a cregs list. After: InstructionSet(resource_requester=my_requester(bits, registers)) "
    "(example in the 0.25 note).",
    [T("qiskit.circuit.InstructionSet", "__init__")])

add("method_removal", "reference",
    "The instruction-level setters of standard gates changed in 0.45: standard gates now use singleton instances, and "
    "label, duration, unit (and ctrl_state on controlled gates) can no longer be set after construction. Setting them raises "
    "(singleton.py overrides __setattr__ for immutable instances at 1.3.2). Pass the values to the constructor or call to_mutable().",
    [NOTES + "0.45/singletons-83782de8bd062cbc.yaml", "1.3.2 qiskit/circuit/singleton.py:31", "1.3.2 qiskit/circuit/instruction.py:160,168"],
    "Before: g = XGate(); g.label = 'x'. After: g = XGate(label='x') (label, duration and unit are constructor keywords), or m = g.to_mutable(); m.label = 'x'.",
    [T("qiskit.circuit.Instruction", "label"), T("qiskit.circuit.Gate", "label"),
     T("qiskit.circuit.Gate", "duration"), T("qiskit.circuit.Gate", "unit")], req=True,
    req_info="The write-blocking is confirmed for the singleton subclasses (XGate and others); the locator matches only receivers "
             "traced to Gate/Instruction, so constructor-created standard gates may need an explicit per-class enumeration.")

# ---- Circuit library ----------------------------------------------------------
add("field_removal", "read",
    "IntegerComparator.num_ancilla_qubits was removed in 1.0 (deprecated 0.16). 0.23.2 defines the property at "
    "integer_comparator.py:104; at 1.3.2 it no longer exists and IntegerComparator does not inherit it.",
    [NOTES + "1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", SRC_OLD + " integer_comparator.py:104", SRC_NEW],
    "Before: circ.num_ancilla_qubits. After: circ.num_ancillas.",
    [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits")])

add(None, "read",
    "PolynomialPauliRotations.num_ancilla_qubits silently changed value: the removed 0.23.2 override returned num_ancillas "
    "(polynomial_pauli_rotations.py:217); PolynomialPauliRotations now inherits FunctionalPauliRotations.num_ancilla_qubits, "
    "which returns 0 (functional_pauli_rotations.py:108-116 at 1.3.2). Removed in 0.45 per the note; the attribute still resolves.",
    [NOTES + "0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml", SRC_OLD + " polynomial_pauli_rotations.py:217",
     "1.3.2 functional_pauli_rotations.py:108"],
    "Before: pprc.num_ancilla_qubits. After: pprc.num_ancillas (the note's recommendation).",
    [T("qiskit.circuit.library.PolynomialPauliRotations", "num_ancilla_qubits")])

# ---- Transpiler ---------------------------------------------------------------
add("optional_param_removal", "call",
    "PassManager.append and PassManager.replace lost the max_iteration argument in 1.0. 0.23.2 signature: "
    "append(passes, max_iteration=None, **flow_controller_conditions) at transpiler/passmanager.py:49; "
    "1.3.2 append takes only `passes`.",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", SRC_OLD + " transpiler/passmanager.py:49,81", "1.3.2 transpiler/passmanager.py (append)"],
    "Before: pm.append(p, max_iteration=5). After: build the loop with a flow controller, e.g. DoWhileController(...), and append that (per the 1.0 note).",
    [T("qiskit.transpiler.PassManager", "append"), T("qiskit.transpiler.PassManager", "replace")])

add("var_keyword_removal", "call",
    "PassManager.append no longer accepts flow-controller keyword arguments (condition=, do_while=, ...): the **flow_controller_conditions "
    "var-keyword was removed in 1.0 (deprecated in 0.45 with FlowController.append).",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", NOTES + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml",
     SRC_OLD + " transpiler/passmanager.py:49-52", "1.3.2 transpiler/passmanager.py append(passes)"],
    "Before: pm.append(my_pass, condition=cond, do_while=dw). After: pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)) "
    "(example in the 1.0 note), or pass the controller to the PassManager constructor.",
    [T("qiskit.transpiler.PassManager", "append")])

add("method_removal", "reference",
    "PassManager.passes (the list-of-dict pipeline view) was removed in 1.0 (deprecated 0.46). Defined at 0.23.2 "
    "transpiler/passmanager.py:313 (PassManager) and :517 (StagedPassManager); absent at 1.3.2.",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", SRC_OLD + " transpiler/passmanager.py:313,517", SRC_NEW],
    "Before: pm.passes(). After: pm.to_flow_controller().tasks (the note; to_flow_controller is inherited from BasePassManager at 1.3.2).",
    [T("qiskit.transpiler.PassManager", "passes"), T("qiskit.transpiler.StagedPassManager", "passes")])

add("class_removal", "reference",
    "The Unroller transpiler pass was removed in 1.0 (deprecated 0.45). Exported at 0.23.2 from qiskit.transpiler.passes; absent at 1.3.2.",
    [NOTES + "1.0/remove-deprecated-unroller-4693330708c681e0.yaml", NOTES + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml",
     SRC_OLD + " transpiler/passes/__init__.py", SRC_NEW],
    "Before: PassManager([Unroller(basis)]). After (from the 0.45 note): "
    "PassManager([UnrollCustomDefinitions(sel, basis_gates=basis), BasisTranslator(sel, target_basis=basis)]) with "
    "sel = qiskit.circuit.equivalence_library.SessionEquivalenceLibrary.",
    [T("qiskit.transpiler.passes.Unroller")])

add("class_removal", "reference",
    "CXDirection and CheckCXDirection transpiler passes were removed in 1.0 (deprecated in 0.37 / Terra 0.21). Exported at 0.23.2; absent at 1.3.2.",
    [NOTES + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", SRC_OLD + " transpiler/passes/__init__.py", SRC_NEW],
    "Before: CXDirection(coupling_map). After: GateDirection(coupling_map). Before: CheckCXDirection. After: CheckGateDirection "
    "(both names verified to exist at 1.3.2 in qiskit/transpiler/passes).",
    [T("qiskit.transpiler.passes.CXDirection"), T("qiskit.transpiler.passes.CheckCXDirection")])

add("class_removal", "reference",
    "The NoiseAdaptiveLayout transpiler pass was removed in 1.0 (deprecated 0.46); the 'noise_adaptive' layout_method plugin went with it.",
    [NOTES + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", SRC_OLD + " transpiler/passes/__init__.py", SRC_NEW],
    "The note: largely superseded by VF2Layout and VF2PostLayout, which set a layout from reported backend noise. Not a one-to-one replacement.",
    [T("qiskit.transpiler.passes.NoiseAdaptiveLayout")], req=True,
    req_info="The note gives no argument-level mapping; VF2Layout/VF2PostLayout are the named replacements but the client's noise model "
             "usage must be checked.")

add("class_removal", "reference",
    "The CrosstalkAdaptiveSchedule transpiler pass was removed in 1.0 (deprecated 0.46). It depended on BackendProperties fields no backend sets.",
    [NOTES + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", SRC_OLD + " transpiler/passes/__init__.py", SRC_NEW],
    "The note: use the version in Qiskit 0.46.x if the pass is required for a custom workflow. No in-tree replacement.",
    [T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")], req=True,
    req_info="No in-tree replacement; the note says to pin 0.46.x for this pass, which conflicts with the target version.")

add("class_removal", "reference",
    "The LinearFunctionsSynthesis transpiler pass was removed in 1.0 (deprecated 0.40).",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", SRC_OLD + " transpiler/passes/__init__.py", SRC_NEW],
    "The note: use HighLevelSynthesis, which the pass was a thin wrapper around.",
    [T("qiskit.transpiler.passes.LinearFunctionsSynthesis")], req=True,
    req_info="The note names HighLevelSynthesis but gives no argument-level mapping from the pass to HighLevelSynthesis.")

add("class_removal", "reference",
    "The BIPMapping routing pass was removed in 1.0 (deprecated 0.43/0.24). It moved to the external plugin package qiskit-bip-mapper.",
    [NOTES + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml", NOTES + "0.24/deprecate-bip-mapping-f0025c4c724e1ec8.yaml",
     SRC_OLD + " transpiler/passes/__init__.py", SRC_NEW],
    "Install qiskit-bip-mapper and use the plugin route (per the 0.24 note). The cplex/docplex 'bip-mapper' extra was also removed.",
    [T("qiskit.transpiler.passes.BIPMapping")], req=True,
    req_info="Plugin invocation details live in the external package, which is not in the library clone.")

add("method_removal", "reference",
    "qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit was removed in 1.0 (deprecated 0.25).",
    [NOTES + "1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml", NOTES + "0.25/deprecate-get_vf2_call_limit-826e0f9212fb27b9.yaml",
     SRC_OLD + " preset_passmanagers/common.py", SRC_NEW],
    "The 0.25 note says its functionality was replaced and extended by a function in the same module. 1.3.2 defines "
    "get_vf2_limits at preset_passmanagers/common.py:626; the notes do not name the replacement.",
    [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")], req=True,
    req_info="The replacement is not named in the notes; get_vf2_limits (common.py:626) is the only candidate in that module and its "
             "signature was not compared with the removed function.")

add("alias_removal", "reference",
    "The module qiskit.transpiler.synthesis was removed in 1.0 (deprecated 0.46). Its objects moved to qiskit.synthesis.",
    [NOTES + "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml", SRC_OLD + " (15 files)", SRC_NEW],
    "Per the 1.0 note: qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc; graysynth -> qiskit.synthesis.synth_cnot_phase_aam; "
    "cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin. "
    "The new names exist at 1.3.2.",
    [T("qiskit.transpiler.synthesis")])

add("class_removal", "reference",
    "The qiskit.transpiler.runningpassmanager.RunningPassManager class and the fenced-object wrappers (FencedObject, "
    "FencedPropertySet, FencedDAGCircuit in qiskit.transpiler.fencedobjs) were removed in 1.0 (deprecated 0.46).",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", SRC_OLD + " transpiler/runningpassmanager.py, fencedobjs.py", SRC_NEW],
    "The 1.0 note: subclassing RunningPassManager is no longer supported; use the pass manager's flow controllers (BasePassManager/BaseController).",
    [T("qiskit.transpiler.runningpassmanager.RunningPassManager"), T("qiskit.transpiler.fencedobjs.FencedObject"),
     T("qiskit.transpiler.fencedobjs.FencedPropertySet"), T("qiskit.transpiler.fencedobjs.FencedDAGCircuit")])

add("method_removal", "reference",
    "CouplingMap.subgraph was removed in 1.0 (deprecated 0.20 cycle, removed in the 0.45 note). Defined at 0.23.2 transpiler/coupling.py; absent at 1.3.2.",
    [NOTES + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", SRC_OLD + " transpiler/coupling.py", SRC_NEW],
    "Before: cmap.subgraph(nodes). After: cmap.reduce(nodes) (the note's replacement; reduce exists at 1.3.2).",
    [T("qiskit.transpiler.CouplingMap", "subgraph")])

add("optional_param_removal", "call",
    "RZXCalibrationBuilder lost its qubit_channel_mapping argument in 0.45 (deprecated 0.39). Present at 0.23.2 "
    "(transpiler/passes/calibration/rzx_builder.py, 4 hits); absent at 1.3.2.",
    [NOTES + "0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml", SRC_OLD + " rzx_builder.py", SRC_NEW],
    "The note gives no replacement argument.",
    [T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__")], req=True,
    req_info="No replacement is named in the notes for qubit_channel_mapping.")

# ---- Dag ----------------------------------------------------------------------
add("field_removal", "read",
    "DAGDepNode.condition was removed in 1.0 (deprecated 0.18). Defined at 0.23.2 dagdepnode.py:103; absent at 1.3.2.",
    [NOTES + "0.24/6110-709f6fa891bdb26b.yaml", SRC_OLD + " qiskit/dagcircuit/dagdepnode.py:103", SRC_NEW],
    "Before: node.condition. After: node.op.condition for op nodes (the 0.24 note).",
    [T("qiskit.dagcircuit.DAGDepNode", "condition")])

# ---- Quantum info ------------------------------------------------------------
add("alias_removal", "reference",
    "The module qiskit.quantum_info.synthesis was removed in 1.0 (deprecated 0.46). Its objects moved to qiskit.synthesis.",
    [NOTES + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml", SRC_OLD + " (17 files)", SRC_NEW],
    "Per the 1.0 note: OneQubitEulerDecomposer -> qiskit.synthesis.one_qubit; TwoQubitBasisDecomposer, XXDecomposer -> the two-qubit "
    "synthesis package (the note writes qiskit.synthesis.two_qubits, but the 1.3.2 directory is qiskit/synthesis/two_qubit/); "
    "decompose_clifford -> synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full.",
    [T("qiskit.quantum_info.synthesis")], req=True,
    req_info="The note's two_qubit_cnot_decompose move could not be confirmed (no such def at 1.3.2), and the note's module path "
             "(two_qubits) differs from the directory name at 1.3.2 (two_qubit). cnot_rxx_decompose was removed with no replacement.")

add("class_removal", "reference",
    "quantum_info.PauliTable and quantum_info.StabilizerTable were removed in 1.0 (deprecated 0.43/0.24). Exported at 0.23.2; absent at 1.3.2.",
    [NOTES + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", NOTES + "0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml",
     SRC_OLD + " quantum_info/__init__.py", SRC_NEW],
    "Before: PauliTable / StabilizerTable. After: PauliList (the 0.24 and 0.45 notes).",
    [T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable")])

add("method_removal", "reference",
    "quantum_info.random_pauli_table and quantum_info.random_stabilizer_table were removed (deprecated 0.43 / 0.39). Exported at 0.23.2; absent at 1.3.2.",
    [NOTES + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", NOTES + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml",
     SRC_OLD + " quantum_info/__init__.py", SRC_NEW],
    "Before: random_pauli_table(...) / random_stabilizer_table(...). After: random_pauli_list(...) (qiskit/quantum_info/operators/symplectic/random.py; exported at 1.3.2).",
    [T("qiskit.quantum_info.random_pauli_table"), T("qiskit.quantum_info.random_stabilizer_table")])

add("optional_param_removal", "call",
    "quantum_info.pauli_basis lost its pauli_list argument (deprecated 0.22, removed in 0.45). 0.23.2 signature: "
    "pauli_basis(num_qubits, weight=False, pauli_list=None); 1.3.2: pauli_basis(num_qubits, weight=False).",
    [NOTES + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", SRC_OLD + " pauli_utils.py:20", "1.3.2 pauli_utils.py:21"],
    "The note gives no replacement for pauli_list.",
    [T("qiskit.quantum_info.pauli_basis")], req=True,
    req_info="No replacement is given; the pauli_list semantics must be taken from the 0.23.2 body before rewriting the call.")

add("class_removal", "reference",
    "qiskit.qobj.Qobj was removed in 1.0 (deprecated 0.33/0.19 cycle). Defined at 0.23.2 (qiskit/qobj); absent at 1.3.2.",
    [NOTES + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", SRC_OLD + " qiskit/qobj/", SRC_NEW],
    "Before: Qobj(...). After: qiskit.qobj.QasmQobj or qiskit.qobj.PulseQobj (the 0.45 note).",
    [T("qiskit.qobj.Qobj")])

add("alias_removal", "reference",
    "The legacy OpenQASM 2 parser module qiskit.qasm was removed in 1.0 (deprecated 0.46). 0.23.2 qiskit/qasm/ has 38 files; "
    "1.3.2 keeps only qiskit/qasm/libs/*.inc.",
    [NOTES + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", SRC_OLD + " qiskit/qasm/", "1.3.2 qiskit/qasm/libs/ only"],
    "Before: from qiskit.qasm import Qasm. After: parse OpenQASM 2 with QuantumCircuit.from_qasm_file / from_qasm_str or qiskit.qasm2.load / loads.",
    [T("qiskit.qasm.Qasm")])

add("method_removal", "reference",
    "qiskit.converters.ast_to_dag was removed in 1.0 (deprecated 0.46): it converted the legacy qiskit.qasm AST to a DAG. "
    "Defined at 0.23.2 qiskit/converters/ast_to_dag.py; absent at 1.3.2.",
    [NOTES + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", SRC_OLD + " qiskit/converters/ast_to_dag.py", SRC_NEW],
    "Before: ast_to_dag(ast). After: QuantumCircuit.from_qasm_file / from_qasm_str, then circuit_to_dag(qc) (the 1.0 note).",
    [T("qiskit.converters.ast_to_dag")])

# Clifford.__getitem__/__setitem__ (1.0) is left out: subscript access produces no call or attribute node the locator can match.

# ---- Pulse ---------------------------------------------------------------------
add("class_removal", "reference",
    "qiskit.pulse.library.ParametricPulse and all its subclasses were removed in 1.0 (deprecated 0.39). "
    "The 0.23.2 module qiskit/pulse/library/parametric_pulses.py is absent at 1.3.2.",
    [NOTES + "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", SRC_OLD + " pulse/library/parametric_pulses.py:54", SRC_NEW],
    "Use SymbolicPulse (the 1.0 note).",
    [T("qiskit.pulse.library.ParametricPulse")])

add("alias_removal", "reference",
    "The discrete pulse library qiskit.pulse.library.discrete was removed in 1.0 (deprecated 0.46). 0.23.2 has "
    "qiskit/pulse/library/discrete.py; absent at 1.3.2.",
    [NOTES + "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml", SRC_OLD + " pulse/library/discrete.py", SRC_NEW],
    "Each removed pulse has a SymbolicPulse counterpart (1.0 note). Consult the 0.46 notes for the exact mapping.",
    [T("qiskit.pulse.library.discrete")], req=True,
    req_info="The 0.46 release notes that map each discrete pulse to its SymbolicPulse counterpart are not in this clone; "
             "names that were re-exported from qiskit.pulse.library (e.g. square) now resolve to other objects and were not enumerated.")

add("class_removal", "reference",
    "The pulse Call instruction was removed in 1.0 (deprecated 0.25). Defined at 0.23.2 pulse/instructions/call.py; absent at 1.3.2.",
    [NOTES + "1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", NOTES + "0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml",
     SRC_OLD, SRC_NEW],
    "Before: Call(schedule). After: within a builder context, pulse.builder.call(schedule) (the 0.25 note).",
    [T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.Call")])

add("method_removal", "reference",
    "Legacy circuit-injecting pulse builder functions were removed in 1.0 (deprecated 0.46): cx, u1, u2, u3, x, call_gate, "
    "active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings "
    "(pulse/builder.py at 0.23.2; none exist at 1.3.2).",
    [NOTES + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", SRC_OLD + " pulse/builder.py", SRC_NEW],
    "Build circuits into a schedule outside the builder: qc = transpile(qc, backend); sched = schedule(qc, backend); "
    "then `with pulse.build(backend) as s: pulse.call(sched)` (example in the 1.0 note).",
    [T("qiskit.pulse.builder." + n) for n in ["cx", "u1", "u2", "u3", "x", "call_gate",
                                              "active_transpiler_settings", "active_circuit_scheduler_settings",
                                              "transpiler_settings", "circuit_scheduler_settings"]])

add("optional_param_removal", "call",
    "pulse.builder.build lost its default_transpiler_settings and default_circuit_scheduler_settings arguments in 1.0 "
    "(0.23.2 builder.py:559 signature; removed with the legacy circuit-injection commands).",
    [NOTES + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", SRC_OLD + " pulse/builder.py:559"],
    "Remove the arguments; set transpiler/scheduler settings on the circuit side with transpile/schedule instead (the 1.0 note).",
    [T("qiskit.pulse.builder.build")])

add("method_removal", "reference",
    "ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0 (issue #11654). Defined at 0.23.2 "
    "pulse/schedule.py; absent at 1.3.2.",
    [NOTES + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", SRC_OLD + " pulse/schedule.py", SRC_NEW],
    "Before: sched.scoped_parameters() / search_parameters(). After: sched.parameters, and iterate sched.references with each "
    "subroutine's .parameters (the 1.0 note).",
    [T("qiskit.pulse.ScheduleBlock", "scoped_parameters", True), T("qiskit.pulse.ScheduleBlock", "search_parameters", True)])

# ---- Primitives ---------------------------------------------------------------
add("method_removal", "reference",
    "PrimitiveJob.submit was removed in 1.0 (deprecated 0.46); it was not meant to be public. Defined at 0.23.2 "
    "primitives/primitive_job.py:39; absent at 1.3.2.",
    [NOTES + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml", NOTES + "0.24/primitive-job-submit-a7633872e2ae3c7b.yaml",
     SRC_OLD + " primitives/primitive_job.py:39", SRC_NEW],
    "The 1.0 note gives no call replacement; from 0.24 the job starts on run() and does not block until result(). Remove the call.",
    [T("qiskit.primitives.primitive_job.PrimitiveJob", "submit")], req=True,
    req_info="The notes say only that the method is gone. Confirm that job.result() is enough in the client's flow.")

# ---- Visualization -------------------------------------------------------------
add("optional_param_removal", "call",
    "The rho keyword of the state plotting functions was removed in 0.45 (deprecated in 0.15 with rho -> state). "
    "0.23.2 accepted rho= (deprecate_arguments); at 1.3.2 none of the five functions accepts rho.",
    [NOTES + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml", SRC_OLD + " visualization/state_visualization.py:38-41", "1.3.2 state_visualization.py:40,189,258,366,619,793"],
    "Before: plot_state_hinton(rho=...). After: pass the same object as state= (the 0.15 note's replacement).",
    [T("qiskit.visualization.plot_state_hinton"), T("qiskit.visualization.plot_bloch_multivector"),
     T("qiskit.visualization.plot_state_city"), T("qiskit.visualization.plot_state_paulivec"),
     T("qiskit.visualization.plot_state_qsphere")])

# ---- Providers ----------------------------------------------------------------
add("class_removal", "reference",
    "The fake-provider entry points FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeQasmSimulator, FakeJob, FakeQobj, "
    "FakeBackendV2, FakeBackend5QV2 were removed in 1.0 (deprecated 0.46). The fake_provider module moved to qiskit-ibm-runtime. "
    "At 1.3.2 fake_provider keeps FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, GenericBackendV2 and Fake5QV1/Fake20QV1/... (see the device entry).",
    [NOTES + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml",
     SRC_OLD + " providers/fake_provider/__init__.py (exported names)", SRC_NEW],
    "Before: from qiskit.providers.fake_provider import FakeProvider, FakeBackend5QV2. "
    "After: from qiskit_ibm_runtime.fake_provider import FakeProvider (new package); for the 5-qubit test backend: "
    "from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5) (generates different results, per the note).",
    [T("qiskit.providers.fake_provider." + n) for n in fake_core])

add("class_removal", "reference",
    "The device fake backends (FakeAthens, FakeBelem, FakeSherbrooke, ... V1 and V2 variants, %d names) were removed from "
    "qiskit.providers.fake_provider in 1.0 (deprecated 0.46). Enumerated from the 0.23.2 __init__ export list and absent from the 1.3.2 "
    "export list. Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 are new names at 1.3.2 and are NOT replacements of the removed device classes." % len(fake_devices),
    [NOTES + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml",
     SRC_OLD + " providers/fake_provider/__init__.py", SRC_NEW],
    "Before: from qiskit.providers.fake_provider import FakeSherbrooke; backend = FakeSherbrooke(). "
    "After: from qiskit_ibm_runtime.fake_provider import FakeSherbrooke (the note's migration example).",
    [T("qiskit.providers.fake_provider." + n) for n in fake_devices], req=True,
    req_info="The replacement lives in qiskit-ibm-runtime, which is not in this clone; the device-specific behaviour of the new package was not checked.")

add("default_value_change", "call",
    "convert_to_target default changed in 1.0: add_delay defaults to True (was False), and a new filter_faulty (default True) "
    "removes faulty instructions. Calls that do not pass add_delay now get delay instructions; this is silent. "
    "0.23.2 signature: (configuration, properties=None, defaults=None, custom_name_mapping=None, add_delay=False) — add_delay is position 4.",
    [NOTES + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", SRC_OLD + " providers/backend_compat.py:33-38", "1.3.2 providers/backend_compat.py:35-41"],
    "Pass add_delay=False and filter_faulty=False explicitly to keep the 0.23.2 behaviour.",
    [T("qiskit.providers.backend_compat.convert_to_target"), T("qiskit.providers.convert_to_target")],
    arg_filters={"omits": [{"name": "add_delay", "position": 4}]})

# ---- Transpile behaviour -------------------------------------------------------
add(None, "call",
    "transpile no longer broadcasts list arguments: passing lists of values for arguments other than the first positional circuit list "
    "(e.g. coupling_map=[cm1, cm2], initial_layout=[...] per circuit) was removed in 0.25 (deprecated 0.23). 0.23.2 compiler/transpiler.py "
    "has 18 list-type checks, including per-circuit argument broadcasting (lines ~705-727); 1.3.2 has 5 and no broadcast loop.",
    [NOTES + "0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml", SRC_OLD + " compiler/transpiler.py:705-727", "1.3.2 compiler/transpiler.py"],
    "Before: transpile([qc] * 6, coupling_map=cmaps). After: [transpile(qc, coupling_map=cm) for cm in cmaps] "
    "(the 0.25 note's example), or parallel_map from qiskit.utils.",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile")])

add(None, "call",
    "transpile no longer remaps qubits away from faulty qubits/gates in backend_properties (0.24). The 0.23.2 code path remapped "
    "via faulty flags (compiler/transpiler.py has 70 'faulty' references); 1.3.2 compiler/transpiler.py has none.",
    [NOTES + "0.24/remove-faulty-qubits-support-00850f69185c365e.yaml", SRC_OLD + " compiler/transpiler.py (faulty)", "1.3.2 compiler/transpiler.py (no 'faulty')"],
    "Filter faulty qubits and gates from coupling_map and backend_properties yourself, transpile, then map the output back (the 0.24 note).",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile")])

# ---- Environment ---------------------------------------------------------------
add(None, "environment",
    "Python version: 1.3.2 requires Python >=3.9 (pyproject requires-python). 0.23.2 accepted >=3.7 (setup.py). "
    "Python 3.7 was dropped in 0.25 and 3.8 in 1.3 (notes).",
    ["1.3.2 pyproject.toml:8", SRC_OLD + " setup.py:85", NOTES + "1.3/py3.9-min-now-c9781484a0eb288e.yaml",
     NOTES + "0.25/drop-python3.7-8689e1fa349a49df.yaml", NOTES + "1.1/deprecate-3.8-a9db071fa3c85b1a.yaml"], 
    "Run the client on Python >=3.9 before upgrading.")

add(None, "environment",
    "Packaging: the qiskit-terra metapackage was removed in 1.0. You cannot upgrade in place; a fresh environment with "
    "`pip install 'qiskit>=1.0'` is required, and dependencies on qiskit-terra must become dependencies on qiskit.",
    [NOTES + "1.0/terra-nullius-7ef598626d8118c1.yaml", "1.3.2 pyproject.toml:6 (name = \"qiskit\")"],
    "Create a new virtual environment and install qiskit; change qiskit-terra requirements to qiskit (1.0 note).")

add(None, "environment",
    "Runtime dependencies: symengine is now a hard requirement on every platform (>=0.11,<0.14); psutil was removed; "
    "rustworkx >=0.15.0 is required (0.23.2 required >=0.12.0 and symengine only on some platforms). parallel_map's default process count changed as a result of psutil's removal.",
    ["1.3.2 requirements.txt", SRC_OLD + " requirements.txt", NOTES + "1.0/platform-support-f7f693aaf5dec044.yaml",
     NOTES + "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml", NOTES + "1.0/symengine_1-c907ed541eeb9a02.yaml"],
    "Install the new requirement set; on platforms without wheels (i686, 32-bit Windows, s390x) build symengine from source (1.0 note).")

add(None, "environment",
    "Build from source requires Rust 1.70 (rust-toolchain.toml channel 1.70 at 1.3.2; 1.61 at 0.24, 1.64 at 0.45). Precompiled "
    "macOS wheels need macOS >= 10.12.",
    ["1.3.2 rust-toolchain.toml", NOTES + "1.0/bump-msrv-f1449061b057cac5.yaml", NOTES + "0.45/rust-1.64-add4a4a8e5ce9786.yaml",
     NOTES + "1.0/platform-support-f7f693aaf5dec044.yaml"],
    "Install a Rust toolchain >=1.70 when building from source; on macOS use >=10.12.")

out = {"breaking_changes": bcs}
with open(os.path.join(WORK, "bc_final_list.json"), "w") as f:
    json.dump(out, f, indent=2)
print("wrote", len(bcs), "BCs; fake_removed", len(fake_removed), "core", len(fake_core), "devices", len(fake_devices))
