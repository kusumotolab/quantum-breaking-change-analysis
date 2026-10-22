"""Build bc_candidate_list.json (all candidates, with dropped ones recorded) and
bc_final_list.json (kept candidates, re-numbered). Scratch script; reads the
library clone only through git plumbing."""
import json
import os
import re
import subprocess

WORK = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(WORK), "library")
OLD, NEW = "0.23.1", "1.1.0"


def git(*args):
    return subprocess.run(["git", "-C", LIB, *args], capture_output=True, text=True, check=True).stdout


def defined_at(tag, name, kind="class"):
    out = subprocess.run(
        ["git", "-C", LIB, "grep", "-l", "-E", rf"^\s*{kind} {name}\b", tag, "--", "qiskit"],
        capture_output=True, text=True,
    )
    return bool(out.stdout.strip())


# Fake device backends: class names defined in the 0.23.1 `backends` package.
fake_names = sorted(set(re.findall(r"class (Fake\w+)\(", git("grep", "-h", "-E", r"^class Fake\w+\(", OLD, "--", "qiskit/providers/fake_provider/backends"))))
assert len(fake_names) > 50, len(fake_names)
for n in fake_names:
    assert defined_at(OLD, n) and not defined_at(NEW, n), n


def T(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        # `?` candidate: members on objects that often lose provenance; the precision pass
        # (locatorN.json) removes it from generic names. __init__ and dunders take no `?`.
        if uncertain is None:
            uncertain = not (member == "__init__" or member.startswith("__"))
        t["uncertain"] = bool(uncertain)
    return t


def CO(typ, targets, bc_type, desc, refs, adapt, flag=False, info="", filters=None, dropped=None):
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    rec = {
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info if flag else "",
    }
    if dropped:
        rec["_dropped_reason"] = dropped
    return rec


N = "releasenotes/notes/"
SRC_OLD = f"{OLD}:"
bcs = []
add = bcs.append

# ---------- Removed in 1.0 (or earlier) : names that no longer exist ----------
add(CO("reference", [T("qiskit.execute"), T("qiskit.execute_function")], "method_removal",
       "qiskit.execute (and the qiskit.execute_function module that defines it) was removed in 1.0. "
       "The release note says it was a wrapper around transpile() plus backend.run(). Verified: "
       f"{SRC_OLD}qiskit/__init__.py:96 imports execute; {NEW} qiskit/__init__.py has no execute and "
       f"{NEW} has no qiskit/execute_function.py.",
       [N + "1.0/remove-execute-699e9aca1662c174.yaml", N + "0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml"],
       "Before: `job = execute(circuit, backend)`\nAfter: `new_circuit = transpile(circuit, backend)`; `job = backend.run(new_circuit)`"))

add(CO("reference", [T("qiskit.BasicAer"), T("qiskit.providers.basicaer")], "alias_removal",
       "qiskit.BasicAer and the qiskit.providers.basicaer module were removed in 1.0. Verified: "
       f"{SRC_OLD}qiskit/__init__.py:90 imports BasicAer; {NEW} has no qiskit/providers/basicaer/ and no BasicAer name.",
       [N + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],
       "Before: `from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator')`\n"
       "After: `from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator')`; "
       "statevector: `from qiskit.quantum_info import Statevector; Statevector(qc)`"))

add(CO("reference", [T("qiskit.Aer"), T("qiskit.providers.aer")], "alias_removal",
       "qiskit.Aer lazy alias and the qiskit.providers.aer import redirect (0.23.1 namespace hook) were removed in 1.0. "
       f"Verified: {SRC_OLD}qiskit/__init__.py:57-199 defines the Aer wrapper and the redirect; {NEW} qiskit/__init__.py has neither.",
       [N + "1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml", N + "1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml"],
       "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator`\n"
       "After: `from qiskit_aer import Aer` (drop-in per the release note)",
       flag=True,
       info="The replacement package qiskit_aer is external to this clone; its Aer export was not verified here."))

add(CO("reference", [T("qiskit.IBMQ")], "alias_removal",
       "qiskit.IBMQ lazy alias was removed in 1.0 (qiskit-ibmq-provider retired). Verified: "
       f"{SRC_OLD}qiskit/__init__.py:149-199 defines IBMQWrapper; {NEW} qiskit/__init__.py has no IBMQ.",
       [N + "1.0/remove-ibmq-4bb57a04991da9af.yaml"],
       "Migrate to the qiskit-ibm-provider package (its migration guide is linked from the release note).",
       flag=True,
       info="The replacement lives in the external qiskit-ibm-provider package; not verified in this clone."))

add(CO("reference", [T("qiskit.__qiskit_version__")], "field_removal",
       "The qiskit.__qiskit_version__ dict was removed in 1.0 (deprecated since 0.44). Verified: "
       f"{SRC_OLD}qiskit/__init__.py:103 defines it; {NEW} qiskit/__init__.py has no such name.",
       [N + "1.0/__qiskit_version__11305-bcf134513641462b.yaml", N + "0.25/qiskit_version-956916f7b8d7bbb9.yaml"],
       "Before: `qiskit.__qiskit_version__['qiskit-terra']`\nAfter: `qiskit.__version__`", ))

add(CO("reference", [T("qiskit.util")], "alias_removal",
       "The qiskit.util import location was removed in 0.25 (deprecated since 0.17). Verified: "
       f"{SRC_OLD}qiskit/util.py exists; {NEW} has no qiskit/util.py.",
       [N + "0.25/remove-util-3cd9eae2efc95176.yaml"],
       "Before: `from qiskit.util import ...`\nAfter: `from qiskit.utils import ...`"))

add(CO("reference", [T("qiskit.test")], "alias_removal",
       "The qiskit.test package (including qiskit.test.mock) is no longer a public module in 1.0. Verified: "
       f"{SRC_OLD}qiskit/test/ has 56 files; {NEW} has no qiskit/test/.",
       [N + "1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml", N + "1.0/remove-tools-2d13fc5ec1f45336.yaml"],
       "No replacement is provided; clients must keep their own test helpers.",
       flag=True,
       info="The release note gives no replacement; the fix depends on which qiskit.test helpers the client used."))

add(CO("reference", [T("qiskit.tools")], "alias_removal",
       "The qiskit.tools package was removed in 1.0 (deprecated in 0.46). Only parallel_map has an in-repo replacement. "
       f"Verified: {SRC_OLD}qiskit/tools/ has 21 files; {NEW} has no qiskit/tools/. "
       "The 1.1.0 qiskit/__init__.py also raises ImportError if a stale qiskit-terra is detected via qiskit.tools.",
       [N + "1.0/remove-tools-2d13fc5ec1f45336.yaml", N + "1.0/remove-ibmq-4bb57a04991da9af.yaml"],
       "Before: `from qiskit.tools import parallel_map`\nAfter: `from qiskit.utils import parallel_map` (verified exported at 1.1.0).",
       flag=True,
       info="Only parallel_map has a verified in-repo replacement. qiskit.tools.jupyter/monitor/events have external or no replacement."))

add(CO("reference", [T("qiskit.qasm")], "alias_removal",
       "The legacy OpenQASM 2 parser package qiskit.qasm was removed in 1.0 (deprecated in 0.46). Verified: "
       f"{SRC_OLD}qiskit/qasm/ has the parser (qasm.py, qasmparser.py, ...); {NEW} qiskit/qasm/ holds only data files under libs/.",
       [N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],
       "Before: `from qiskit.qasm import ...` / legacy parse\nAfter: `QuantumCircuit.from_qasm_file(path)` or `qiskit.qasm2.load(path)` (qiskit.qasm2.load verified at 1.1.0)."))

add(CO("reference", [T("qiskit.converters.ast_to_dag")], "method_removal",
       "qiskit.converters.ast_to_dag was removed in 1.0 (deprecated in 0.46) together with the legacy parser. Verified: "
       f"{SRC_OLD}qiskit/converters/ast_to_dag.py exists; {NEW} has none.",
       [N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],
       "Before: `dag = ast_to_dag(ast)`\nAfter: `dag = circuit_to_dag(QuantumCircuit.from_qasm_str(text))` (circuit_to_dag verified at 1.1.0)."))

add(CO("reference", [T("qiskit.circuit.QuantumCircuit", "qasm")], "method_removal",
       "QuantumCircuit.qasm() was removed in 1.0 (deprecated in 0.46). Verified: "
       f"{SRC_OLD}qiskit/circuit/quantumcircuit.py defines qasm(); {NEW} does not.",
       [N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],
       "Before: `qc.qasm()`\nAfter: `qiskit.qasm2.dumps(qc)` (qasm2.dumps verified at 1.1.0)."))

add(CO("reference", [T("qiskit.circuit.Instruction", "qasm")], "method_removal",
       "Instruction.qasm (and all subclass overrides) was removed in 1.0 (deprecated in 0.25). Verified: "
       f"{SRC_OLD}qiskit/circuit/instruction.py defines qasm(); {NEW} does not.",
       [N + "0.25/deprecate-instruction-qasm-9380f721e7bdaf6b.yaml", N + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml"],
       "No replacement for an isolated instruction; export a complete circuit with qiskit.qasm2.dumps instead.",
       flag=True,
       info="The release notes say there is no replacement for an isolated instruction; the fix depends on whether the client needs the single-instruction string."))

add(CO("reference", [T("qiskit.circuit.QuantumRegister", "qasm"), T("qiskit.circuit.ClassicalRegister", "qasm")], "method_removal",
       "QuantumRegister.qasm() and ClassicalRegister.qasm() were removed in 1.0. Verified: "
       f"{SRC_OLD} defines qasm() on both register classes; {NEW} does not.",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
       "No replacement needed; export the whole circuit with qiskit.qasm2.dumps."))

add(CO("read", [T("qiskit.circuit.QuantumCircuit", "header"), T("qiskit.circuit.QuantumCircuit", "extension_lib")], "field_removal",
       "The class attributes QuantumCircuit.header and QuantumCircuit.extension_lib were removed in 1.0 "
       "(deprecated in 0.45). Verified: "
       f"{SRC_OLD}qiskit/circuit/quantumcircuit.py:222-223 defines both; {NEW} quantumcircuit.py has neither.",
       [N + "0.45/qasm2-new-api-4e1e4803d6a5a175.yaml", N + "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],
       "No alternative is provided (release note); remove the reads."))

add(CO("read", [T("qiskit.circuit.Register", "name_format")], "field_removal",
       "Register.name_format was removed in 1.0 (deprecated in 0.40); register names are no longer restricted by a regex. "
       f"Verified: {SRC_OLD}qiskit/circuit/register.py:48 defines name_format; {NEW} register.py does not.",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
       "No replacement needed; remove the reads."))

add(CO("reference", [T("qiskit.circuit.QuantumCircuit", m) for m in ["cnot", "toffoli", "fredkin", "mct", "i"]], "method_removal",
       "The duplicate QuantumCircuit gate methods cnot, toffoli, fredkin, mct and i were removed in 1.0 (deprecated in 0.45). "
       f"Verified: {SRC_OLD}qiskit/circuit/quantumcircuit.py defines each; {NEW} does not.",
       [N + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml", N + "1.0/remove-extensions-ce520ba419c93c58.yaml"],
       "Before: `qc.cnot(0,1)`, `qc.toffoli(...)`, `qc.fredkin(...)`, `qc.mct(...)`, `qc.i(0)`\n"
       "After: `qc.cx(0,1)`, `qc.ccx(...)`, `qc.cswap(...)`, `qc.mcx(...)`, `qc.id(0)`"))

add(CO("reference", [T("qiskit.circuit.QuantumCircuit", m) for m in ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]], "method_removal",
       "The extension-module circuit methods snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry and ucrz were removed "
       "in 1.0 (pending deprecation in 0.45). Verified: each is attached in 0.23.1 by qiskit/extensions/; none is defined in 1.1.0 qiskit/circuit.",
       [N + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml", N + "1.0/remove-extensions-ce520ba419c93c58.yaml"],
       "The release note says these can be done by appending the corresponding instruction to the circuit. "
       "The per-method instruction mapping is not given in the notes.",
       flag=True,
       info="Only the generic 'append the instruction' guidance is in the notes; per-method mapping (e.g. Isometry, UCGate) and Snapshot (Aer save instructions, external) need the client's usage."))

add(CO("reference", [T("qiskit.extensions")], "alias_removal",
       "The qiskit.extensions module was removed in 1.0 (pending deprecation in 0.45). Verified: "
       f"{SRC_OLD}qiskit/extensions/ has 17 files; {NEW} has none. Moved classes: UnitaryGate "
       f"(0.23.1 qiskit/extensions/unitary.py:36 -> {NEW} qiskit/circuit/library/generalized_gates/unitary.py:45, exported from qiskit.circuit.library).",
       [N + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml", N + "1.0/remove-extensions-ce520ba419c93c58.yaml"],
       "Before: `from qiskit.extensions import UnitaryGate`\nAfter: `from qiskit.circuit.library import UnitaryGate` "
       "(SingleQubitUnitary -> UnitaryGate, per the release note).",
       flag=True,
       info="Snapshot has no in-repo replacement (the note points to Aer save instructions, external). ExtensionError was removed with no replacement noted."))

add(CO("reference", [T("qiskit.circuit.QuantumCircuit", "bind_parameters")], "method_removal",
       "QuantumCircuit.bind_parameters was removed in 1.0 (deprecated in 0.45). Verified: "
       f"{SRC_OLD}qiskit/circuit/quantumcircuit.py defines it; {NEW} does not.",
       [N + "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml", N + "1.0/remove-bind-parameters-13da38072c28a881.yaml"],
       "Before: `qc.bind_parameters(values)`\nAfter: `qc.assign_parameters(values)` (drop-in per the release note; assign_parameters verified at 1.1.0)."))

add(CO("write", [T("qiskit.circuit.QuantumCircuit", "metadata")], None,
       "QuantumCircuit.metadata can no longer be set to None (deprecated in 0.43/0.24, rejected in 1.0). Verified: "
       f"{NEW} qiskit/circuit/quantumcircuit.py:1348-1353 setter raises TypeError for any non-dict.",
       [N + "0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml", N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
       "Before: `qc.metadata = None`\nAfter: `qc.metadata = {}`"))

add(CO("read", [T("qiskit.dagcircuit.DAGCircuit", "metadata")], None,
       "DAGCircuit.metadata defaults to {} instead of None (0.24). Verified: "
       f"{SRC_OLD}qiskit/dagcircuit/dagcircuit.py:63 sets None; {NEW} dagcircuit.py:82 sets {{}}.",
       [N + "0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml"],
       "Code that tests `dag.metadata is None` now sees an empty dict.",
       flag=True,
       info="No migration is given. Code that checks for None must be reviewed by hand; the locator matches reads, not the check's meaning."))

add(CO("read", [T("qiskit.circuit.Bit", "register"), T("qiskit.circuit.Bit", "index")], "field_removal",
       "Bit.register and Bit.index properties were removed in 1.0 (deprecated in 0.25). Verified: "
       f"{SRC_OLD}qiskit/circuit/bit.py:72 defines index; {NEW} qiskit/circuit/bit.py has neither property.",
       [N + "1.0/fixes_10744-83e5f33f5db74a22.yaml"],
       "Before: `qubit.register`, `qubit.index`\nAfter: `qc.find_bit(qubit)` returns the registers and index within the circuit (find_bit verified at 1.1.0)."))

add(CO("read", [T("qiskit.transpiler.Target", "aquire_alignment")], "field_removal",
       "The misspelled Target.aquire_alignment attribute was removed in 1.0 (deprecated in 0.24). Verified: "
       f"{SRC_OLD}qiskit/transpiler/target.py:267 sets it; {NEW} target.py only has acquire_alignment.",
       [N + "0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml", N + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml"],
       "Before: `target.aquire_alignment`\nAfter: `target.acquire_alignment`"))

add(CO("call", [T("qiskit.transpiler.Target", "__init__")], "optional_param_removal",
       "The misspelled Target constructor keyword aquire_alignment was removed (deprecated in 0.24). Verified: "
       f"{SRC_OLD}qiskit/transpiler/target.py:208 takes aquire_alignment=1; {NEW} target.py:252 takes acquire_alignment=1.",
       [N + "0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml"],
       "Before: `Target(aquire_alignment=16)`\nAfter: `Target(acquire_alignment=16)`",
       filters={"keywords": ["aquire_alignment"]}))

add(CO("call", [T("qiskit.primitives.PrimitiveJob", "submit"), T("qiskit.primitives.PrimitiveJob", "wait_for_final_state")], "method_removal",
       "PrimitiveJob.submit and PrimitiveJob.wait_for_final_state were removed in 1.0 (deprecated in 0.46). Verified: "
       f"{SRC_OLD}qiskit/primitives/primitive_job.py:39 defines submit; {NEW} qiskit/primitives/primitive_job.py defines neither.",
       [N + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml", N + "0.24/primitive-job-submit-a7633872e2ae3c7b.yaml"],
       "The release note says these were not intended to be public. No replacement is given.",
       flag=True,
       info="No replacement is documented; calls to submit() or wait_for_final_state() must be reviewed by hand."))

add(CO("subclass", [T("qiskit.primitives.PrimitiveJob")], "base_class_removal",
       "PrimitiveJob no longer inherits JobV1 (1.0); it now inherits BasePrimitiveJob. Verified: "
       f"{SRC_OLD}qiskit/primitives/primitive_job.py:22 is `class PrimitiveJob(JobV1)`; {NEW} primitive_job.py:25 is `class PrimitiveJob(BasePrimitiveJob[...])`.",
       [N + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml"],
       "Code that does isinstance(job, JobV1) or subclasses PrimitiveJob as a JobV1 must be reviewed. Use BasePrimitiveJob for the new base.",
       flag=True,
       info="isinstance() checks against JobV1 are not locatable by the subclass pattern; the agent must check them by hand. No migration guide is in the notes."))

add(CO("reference", [T("qiskit.pulse.ScheduleBlock", "scoped_parameters"), T("qiskit.pulse.ScheduleBlock", "search_parameters")], "method_removal",
       "ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters were removed in 1.0. Verified: "
       f"{SRC_OLD} defines both; {NEW} has neither.",
       [N + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"],
       "The release note says to use ScheduleBlock.parameters and iterate ScheduleBlock.references to tell which subroutine a parameter belongs to.",
       flag=True,
       info="The note says the removed methods returned partially linked Parameter objects that did not work for assignment; ScheduleBlock.parameters is not a one-to-one replacement."))

add(CO("reference", [T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable")], "class_removal",
       "The PauliTable and StabilizerTable classes were removed in 1.0 (deprecated in 0.24/0.43). Verified: "
       f"both are exported at {SRC_OLD}qiskit/quantum_info/__init__.py:32-33; {NEW} exports neither.",
       [N + "0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml", N + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml"],
       "The release note says to use PauliList.",
       flag=True,
       info="PauliList is not a drop-in for PauliTable (different internal representation and operations); the usage must be checked by hand."))

add(CO("reference", [T("qiskit.quantum_info.random_pauli_table"), T("qiskit.quantum_info.random_stabilizer_table")], "method_removal",
       "random_pauli_table and random_stabilizer_table were removed (0.45/1.0). Verified: "
       f"both are defined at {SRC_OLD}; {NEW} has no definition of either.",
       [N + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", N + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml"],
       "Before: `random_stabilizer_table(n)`\nAfter: `random_pauli_list(...)` (verified exported at 1.1.0). "
       "The release note names random_pauli_list for both.",
       flag=True,
       info="Return type differs (PauliTable/stabilizer table vs PauliList); the replacement is not a drop-in."))

add(CO("call", [T("qiskit.quantum_info.pauli_basis")], "optional_param_removal",
       "pauli_basis() no longer accepts the pauli_list argument (deprecated in 0.39, removed in 0.45/1.0). Verified: "
       f"{SRC_OLD}qiskit/quantum_info/operators/symplectic/pauli_utils.py:20 has pauli_list=None; {NEW} pauli_utils.py:21 has (num_qubits, weight).",
       [N + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],
       "No replacement is given in the notes.",
       flag=True,
       info="The release note gives no replacement for the pauli_list path; it was positional as well as a keyword, so no keyword filter is safe."))

add(CO("call", [T("qiskit.quantum_info.Pauli", "__init__")], "optional_param_removal",
       "The Pauli constructor arguments x, z (keyword-only) and label were removed in 0.45. Verified: "
       f"{SRC_OLD}qiskit/quantum_info/operators/symplectic/pauli.py:153 is __init__(data, x, *, z, label); {NEW} pauli.py:162 is __init__(data).",
       [N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml"],
       "Before: `Pauli(z=z_arr, x=x_arr)` / `Pauli(label='XYZ')`\nAfter: `Pauli((z_arr, x_arr))` / `Pauli('XYZ')` (per the release note)."))

add(CO("reference", [T("qiskit.quantum_info.operators.pauli")], "alias_removal",
       "Importing Pauli from qiskit.quantum_info.operators.pauli was removed in 0.45 (deprecated in 0.21). Verified: "
       f"{SRC_OLD}qiskit/quantum_info/operators/pauli.py exists; {NEW} has no such module.",
       [N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml"],
       "Before: `from qiskit.quantum_info.operators.pauli import Pauli`\nAfter: `from qiskit.quantum_info import Pauli`"))

add(CO("reference", [T("qiskit.quantum_info.synthesis"), T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitWeylDecomposition")], "alias_removal",
       "The qiskit.quantum_info.synthesis module was removed in 1.0 (deprecated in 0.46); its classes moved. Verified: "
       f"{SRC_OLD}qiskit/quantum_info/synthesis/ has 17 files; {NEW} has none. Moved: OneQubitEulerDecomposer -> "
       f"{NEW} qiskit/synthesis/one_qubit/one_qubit_decompose.py:72; TwoQubitBasisDecomposer, two_qubit_cnot_decompose and TwoQubitWeylDecomposition -> "
       f"qiskit/synthesis/two_qubit/two_qubit_decompose.py (verified; the note's 'two_qubits' spelling is wrong); XXDecomposer -> qiskit/synthesis/two_qubit/xx_decompose/decomposer.py:55.",
       [N + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml"],
       "Before: `from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer`\nAfter: `from qiskit.synthesis.one_qubit import OneQubitEulerDecomposer` "
       "(TwoQubitBasisDecomposer, TwoQubitWeylDecomposition, two_qubit_cnot_decompose and XXDecomposer: from qiskit.synthesis.two_qubit).",
       flag=True,
       info="TwoQubitBasisDecomposer.__call__ renamed its first parameter target -> unitary (1.0 note); keyword calls with target= break. Constructor signatures of the moved classes were not compared against 0.23.1."))

add(CO("reference", [T("qiskit.quantum_info.decompose_clifford"), T("qiskit.quantum_info.decompose_cnotdihedral")], "method_removal",
       "decompose_clifford and decompose_cnotdihedral were removed in 1.0 (deprecated in 0.40). Verified: "
       f"{SRC_OLD} defines them under qiskit/quantum_info/synthesis/; {NEW} provides synth_clifford_full and synth_cnotdihedral_full, with the same parameters "
       "(clifford, method=None) and (elem).",
       [N + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"],
       "Before: `decompose_clifford(cliff)` / `decompose_cnotdihedral(elem)`\nAfter: `synth_clifford_full(cliff)` / `synth_cnotdihedral_full(elem)` (qiskit.synthesis)."))

add(CO("reference", [T("qiskit.transpiler.synthesis")], "alias_removal",
       "The qiskit.transpiler.synthesis module was removed in 1.0; its functions moved to qiskit.synthesis. Verified: "
       f"{SRC_OLD}qiskit/transpiler/synthesis/ has 15 files; {NEW} has none. cnot_synth(state, section_size=2) -> synth_cnot_count_full_pmh(state, section_size=2) "
       f"(identical parameters); graysynth(cnots, angles, section_size=2) -> synth_cnot_phase_aam(cnots, angles, section_size=2) (identical parameters). "
       "AQC moved to qiskit.synthesis.unitary.aqc.",
       [N + "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml"],
       "Before: `from qiskit.transpiler.synthesis import cnot_synth`\nAfter: `from qiskit.synthesis import synth_cnot_count_full_pmh`; "
       "`from qiskit.transpiler.synthesis import graysynth` -> `from qiskit.synthesis import synth_cnot_phase_aam`; "
       "AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin."))

add(CO("reference", [T("qiskit.transpiler.passes.Unroller")], "class_removal",
       "The Unroller pass was removed in 1.0 (deprecated in 0.45). Verified: "
       f"{SRC_OLD} exports Unroller from qiskit/transpiler/passes/__init__.py:57; {NEW} has no Unroller (qiskit/transpiler/passes/basis/unroller.py absent).",
       [N + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml", N + "1.0/remove-deprecated-unroller-4693330708c681e0.yaml"],
       "Before: `PassManager([Unroller(basis_gates)])`\nAfter: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` "
       "with std_eqlib = StandardEquivalenceLibrary (verified at 1.1.0). The 1.0 note gives this example, which lacks a comma after UnrollCustomDefinitions(...)."))

add(CO("reference", [T("qiskit.transpiler.passes.LinearFunctionsSynthesis")], "class_removal",
       "The LinearFunctionsSynthesis pass was removed in 1.0 (deprecated in 0.40). Verified: "
       f"exported at {SRC_OLD}qiskit/transpiler/passes/__init__.py:145; absent at {NEW}.",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
       "The release note says to use HighLevelSynthesis (verified exported at 1.1.0).",
       flag=True,
       info="HighLevelSynthesis is named as the replacement but the constructor/semantics were not compared against LinearFunctionsSynthesis."))

add(CO("reference", [T("qiskit.transpiler.passes.NoiseAdaptiveLayout"), T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")], "class_removal",
       "NoiseAdaptiveLayout and CrosstalkAdaptiveSchedule passes were removed in 1.0 (deprecated in 0.46). Verified: "
       f"exported at {SRC_OLD}qiskit/transpiler/passes/__init__.py:29 and :87; absent at {NEW}.",
       [N + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml"],
       "NoiseAdaptiveLayout: the note says VF2Layout/VF2PostLayout largely supersede it. CrosstalkAdaptiveSchedule: no replacement given.",
       flag=True,
       info="VF2Layout is not a drop-in for NoiseAdaptiveLayout; CrosstalkAdaptiveSchedule has no replacement in the notes. The 0.46.x fallback suggested by the note is a pin-back and is not used here."))

add(CO("reference", [T("qiskit.transpiler.passes.CXDirection"), T("qiskit.transpiler.passes.CheckCXDirection")], "class_removal",
       "CXDirection and CheckCXDirection were removed in 0.45 (deprecated in 0.21). Verified: "
       f"{SRC_OLD}qiskit/transpiler/passes/utils/cx_direction.py:19 defines CXDirection(GateDirection); check_cx_direction.py:19 defines CheckCXDirection(CheckGateDirection); "
       f"{NEW} has gate_direction.py:43 GateDirection(coupling_map, target=None) and check_gate_direction.py:20 CheckGateDirection, both with the same constructor.",
       [N + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
       "Before: `CXDirection(coupling_map)` / `CheckCXDirection(coupling_map)`\nAfter: `GateDirection(coupling_map)` / `CheckGateDirection(coupling_map)`."))

add(CO("reference", [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")], "method_removal",
       "get_vf2_call_limit was removed in 1.0 (deprecated in 0.25). Verified: defined in "
       f"{SRC_OLD}qiskit/transpiler/preset_passmanagers/common.py; absent at {NEW}, which defines get_vf2_limits (common.py:617).",
       [N + "0.25/deprecate-get_vf2_call_limit-826e0f9212fb27b9.yaml", N + "1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml"],
       "The release note says get_vf2_limits replaces it.",
       flag=True,
       info="get_vf2_limits has a different signature and return value from get_vf2_call_limit; they were not compared."))

add(CO("reference", [T("qiskit.transpiler.passes.scheduling.rzx_templates")], "alias_removal",
       "The qiskit.transpiler.passes.scheduling.rzx_templates path was removed in 1.0. Verified: "
       f"{SRC_OLD}qiskit/transpiler/passes/scheduling/rzx_templates.py exists; {NEW} has none. "
       f"rzx_templates is exported from qiskit.transpiler.passes ({NEW} passes/__init__.py:273).",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
       "Before: `from qiskit.transpiler.passes.scheduling.rzx_templates import rzx_templates`\nAfter: `from qiskit.transpiler.passes import rzx_templates`"))

add(CO("reference", [T("qiskit.visualization.qcstyle")], "alias_removal",
       "The deprecated qiskit.visualization.qcstyle module was removed in 1.0 (deprecated in 0.39). Verified: "
       f"{SRC_OLD}qiskit/visualization/qcstyle.py exists; {NEW} has none; the replacement qiskit/visualization/circuit/qcstyle.py exists.",
       [N + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml"],
       "Before: `from qiskit.visualization.qcstyle import ...`\nAfter: `from qiskit.visualization.circuit.qcstyle import ...`"))

add(CO("reference", [T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.Call")], "class_removal",
       "The pulse Call instruction was removed in 1.0 (deprecated in 0.25). Verified: "
       f"exported at {SRC_OLD}qiskit/pulse/__init__.py:129; absent at {NEW}.",
       [N + "0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml", N + "1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"],
       "The 0.25 note says to use the pulse builder call() function; the 1.0 note says no alternative pulse instruction is provided.",
       flag=True,
       info="The two notes disagree on the replacement; the builder call() exists at 1.1.0 but the 1.0 note does not name it as a replacement."))

add(CO("reference", [T("qiskit.pulse.ParametricPulse"), T("qiskit.pulse.library.ParametricPulse")], "class_removal",
       "The ParametricPulse base class and its subclasses were removed in 1.0 (deprecated in 0.39). Verified: "
       f"exported at {SRC_OLD}qiskit/pulse/__init__.py:145; {NEW} qiskit/pulse/library/parametric_pulses.py is absent.",
       [N + "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"],
       "Before: isinstance(p, ParametricPulse)\nAfter: isinstance(p, SymbolicPulse) (per the release note)."))

add(CO("reference", [T("qiskit.pulse.library.discrete")], "alias_removal",
       "The discrete pulse library (qiskit.pulse.library.discrete) was removed in 1.0 (deprecated in 0.46). Verified: "
       f"{SRC_OLD}qiskit/pulse/library/discrete.py exists; {NEW} has none.",
       [N + "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml"],
       "Each removed pulse has a SymbolicPulse counterpart; the note refers to the 0.46 release notes, which are not in this clone.",
       flag=True,
       info="The 0.46 release notes that map each discrete pulse to its SymbolicPulse counterpart are not in this clone."))

add(CO("reference", [T("qiskit.pulse.builder.call_gate"), T("qiskit.pulse.builder.cx"), T("qiskit.pulse.builder.u1"),
                     T("qiskit.pulse.builder.u2"), T("qiskit.pulse.builder.u3"), T("qiskit.pulse.builder.x"),
                     T("qiskit.pulse.builder.active_transpiler_settings"), T("qiskit.pulse.builder.active_circuit_scheduler_settings"),
                     T("qiskit.pulse.builder.transpiler_settings"), T("qiskit.pulse.builder.circuit_scheduler_settings")], "method_removal",
       "The pulse builder functions that injected circuits and gates into a pulse context were removed in 1.0 (deprecated in 0.46). "
       f"Verified: {SRC_OLD}qiskit/pulse/builder.py defines call_gate (2531) and u3 and others; {NEW} builder.py defines only build and call among these.",
       [N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
       "The note gives the replacement pattern: build the schedule with schedule(qc, backend) and call it with pulse.call(sched); "
       "instruction schedules can be fetched with backend.defaults().instruction_schedule_map.get('x', (0,)).",
       flag=True,
       info="The note's pattern covers whole-circuit schedules, not a one-to-one replacement for each single-gate builder function (x, cx, u1...)."))

add(CO("call", [T("qiskit.pulse.builder.build")], "optional_param_removal",
       "pulse.builder.build no longer accepts default_transpiler_settings or default_circuit_scheduler_settings (1.0). Verified: "
       f"{SRC_OLD}qiskit/pulse/builder.py:559 has default_transpiler_settings; {NEW} builder.py has neither argument.",
       [N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],
       "Before: `pulse.build(backend, default_transpiler_settings=...)`\nAfter: transpile and schedule the circuit before entering pulse.build (per the release note)."))

add(CO("reference", [T("qiskit.visualization.pulse")], "alias_removal",
       "The whole qiskit.visualization.pulse package (SchedStyle, PulseStyle, the matplotlib drawers and interpolation helpers) was removed in 1.0 (deprecated in 0.40). Verified: "
       f"{SRC_OLD}qiskit/visualization/pulse/ has files including qcstyle.py (SchedStyle, PulseStyle) and interpolation.py (interp1d); {NEW} has no qiskit/visualization/pulse/.",
       [N + "1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"],
       "Before: pulse schedule drawing via the removed classes\nAfter: `qiskit.visualization.pulse_drawer` (per the release note)."))

add(CO("call", [T("qiskit.visualization.plot_state_hinton"), T("qiskit.visualization.plot_bloch_multivector"), T("qiskit.visualization.plot_state_city"),
                T("qiskit.visualization.plot_state_paulivec"), T("qiskit.visualization.plot_state_qsphere")], "optional_param_removal",
       "The keyword-only rho argument of the state-plot functions was removed in 0.45 (rho was renamed to the positional state argument). Verified: "
       f"{SRC_OLD}qiskit/visualization/state_visualization.py has `*, rho=None` in each of the five functions; {NEW} has `state` positionally and no rho.",
       [N + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],
       "Before: `plot_state_city(rho=state)`\nAfter: `plot_state_city(state=state)`",
       filters={"keywords": ["rho"]}))

add(CO("call", [T("qiskit.circuit.InstructionSet", "__init__")], "optional_param_removal",
       "The deprecated circuit_cregs argument of InstructionSet.__init__ was removed in 0.25 (deprecated in 0.19). Verified: "
       f"{SRC_OLD}qiskit/circuit/instructionset.py:95 has circuit_cregs=None; {NEW} has none.",
       [N + "0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml"],
       "Before: `InstructionSet(circuit_cregs=...)`\nAfter: `InstructionSet(resource_requester=callable)` (example in the release note)."))

add(CO("call", [T("qiskit.compiler.assemble"), T("qiskit.assemble")], "optional_param_removal",
       "assemble() no longer accepts max_credits (removed in 0.24; deprecated in 0.20). Verified: "
       f"{SRC_OLD}qiskit/compiler/assembler.py:56 has max_credits; {NEW} assemble() has none.",
       [N + "0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml"],
       "No alternative is needed (release note). Remove the max_credits argument."))

add(CO("reference", [T("qiskit.qobj.Qobj")], "class_removal",
       "The Qobj base class was removed in 0.45 (deprecated in 0.19). Verified: exported at "
       f"{SRC_OLD}qiskit/qobj/__init__.py:26; absent at {NEW}.",
       [N + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],
       "Before: `Qobj(...)`\nAfter: `QasmQobj(...)` or `PulseQobj(...)` (per the release note)."))

add(CO("call", [T("qiskit.providers.backend_compat.convert_to_target"), T("qiskit.providers.convert_to_target")], "default_value_change",
       "convert_to_target now defaults add_delay to True instead of False (1.0). Verified: "
       f"{SRC_OLD}qiskit/providers/backend_compat.py:33-38 has add_delay: bool = False at position 4; {NEW} backend_compat.py:32-38 has add_delay: bool = True.",
       [N + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],
       "To keep the 0.23.1 behaviour pass add_delay=False explicitly.",
       filters={"omits": [{"name": "add_delay", "position": 4}]}))

add(CO("call", [T("qiskit.providers.backend_compat.convert_to_target"), T("qiskit.providers.convert_to_target")], "optional_param_addition",
       "convert_to_target gained a filter_faulty parameter (default True) in 1.0; it removes faulty instructions by default. Verified: "
       f"absent in {SRC_OLD}qiskit/providers/backend_compat.py; present at {NEW} backend_compat.py:38.",
       [N + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],
       "To keep the 0.23.1 behaviour pass filter_faulty=False explicitly."))

add(CO("call", [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")], "default_value_change",
       "generate_preset_pass_manager no longer enables an implicit approximation_degree != 1.0 by default (1.0). Verified: "
       f"{SRC_OLD}qiskit/transpiler/preset_passmanagers/__init__.py has approximation_degree=None (position 14); {NEW} has approximation_degree=1.0 at the same position.",
       [N + "1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml"],
       "The release note says the old default could cause undue approximation. Passing approximation_degree=None explicitly may restore the old behaviour; this was not verified by tests.",
       flag=True,
       info="Equivalence of approximation_degree=None (old default) and the old implicit approximation was not tested in this clone.",
       filters={"omits": [{"name": "approximation_degree", "position": 14}]}))

add(CO("read", [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits"), T("qiskit.circuit.library.PolynomialPauliRotations", "num_ancilla_qubits")], None,
       "The deprecated num_ancilla_qubits property overrides were removed from IntegerComparator and PolynomialPauliRotations in 1.0 (deprecated in 0.16/0.23). "
       f"Verified: {SRC_OLD} overrides return self.num_ancillas (integer_comparator.py:104-111; polynomial_pauli_rotations.py:217-224). At {NEW} neither class defines it, so the attribute "
       "is inherited from FunctionalPauliRotations, which returns 0. The attribute still resolves but silently returns 0.",
       [N + "1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", N + "0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"],
       "Before: `ic.num_ancilla_qubits`\nAfter: `ic.num_ancillas` (the name the 0.23.1 deprecation message points to)."))

add(CO("reference", [T("qiskit.quantum_info.Clifford", "__getitem__"), T("qiskit.quantum_info.Clifford", "__setitem__")], "method_removal",
       "Clifford.__getitem__ and __setitem__ were removed in 1.0 (deprecated in 0.44). Verified: "
       f"defined at {SRC_OLD}qiskit/quantum_info/operators/symplectic/clifford.py:213-217; absent at {NEW}.",
       [N + "1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml"],
       "Before: `cliff[i]`\nAfter: index the `.tableau` attribute (per the release note)."))

add(CO("call", [T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitWeylDecomposition", "specialize")], None,
       "TwoQubitWeylDecomposition.specialize is deprecated and always raises NotImplementedError in 1.1. Verified: "
       f"defined in {NEW} at qiskit/synthesis/two_qubit/two_qubit_decompose.py (class at :131 is the same base).",
       [N + "1.1/rust-two-qubit-weyl-ec551f3f9c812124.yaml"],
       "The method has no replacement; remove the calls.",
       flag=True,
       info="No replacement is documented. The note says it always raised in 1.1; the replacement behaviour was not checked against callers."))

add(CO("reference", [T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitWeylIdEquiv"), T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitWeylSWAPEquiv"),
                     T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitWeylPartialSWAPEquiv"), T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitWeylPartialSWAPFlipEquiv"),
                     T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitWeylControlledEquiv"), T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitWeylMirrorControlledEquiv"),
                     T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitWeylfSimaabEquiv")], "class_removal",
       "The TwoQubitWeyl* subclasses were removed in 1.1: TwoQubitWeylDecomposition no longer self-specializes into them. Verified: "
       f"all seven are defined at {SRC_OLD}qiskit/quantum_info/synthesis/two_qubit_decompose.py (lines 451-752); {NEW} defines only the base class.",
       [N + "1.1/rust-two-qubit-weyl-ec551f3f9c812124.yaml"],
       "No migration given. Use isinstance on TwoQubitWeylDecomposition and the decomposition's fields instead of the subclass.",
       flag=True,
       info="The note says the subclass dispatch was internal; code that tests isinstance against a subclass must be checked by hand."))

add(CO("call", [T("qiskit.primitives.Estimator", "run")], None,
       "Estimator.run no longer accepts a PauliList as observable (1.0). Verified in the release note; the 1.1.0 primitive source was not checked for this path.",
       [N + "1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml"],
       "Before: `estimator.run(circ, pauli_list)`\nAfter: `estimator.run(circ, SparsePauliOp(pauli_list))` (per the release note).",
       flag=True,
       info="Argument-type rejection is not decidable by the locator; each Estimator.run call must be checked for PauliList observables."))

add(CO("call", [T("qiskit.compiler.transpile"), T("qiskit.transpile")], None,
       "transpile no longer broadcasts lists of argument values across a list of circuits (only the circuit list is accepted, 0.25). Verified in the release note; not derivable from the signature.",
       [N + "0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml"],
       "Before: `transpile([qc]*6, coupling_map=[cm1, cm2, ...])`\nAfter: `[transpile(qc, coupling_map=cm) for cm in cmaps]` (per the release note).",
       flag=True,
       info="The locator cannot tell whether an argument is a list-of-values; every transpile call must be checked by hand."))

add(CO("call", [T("qiskit.visualization.plot_histogram")], None,
       "plot_histogram no longer accepts QuasiDistribution, ProbDistribution or a distribution dict as data (1.0). Verified in the release note.",
       [N + "1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],
       "Before: `plot_histogram(quasi_dist)`\nAfter: `plot_distribution(quasi_dist)` (per the release note).",
       flag=True,
       info="The locator cannot see the type of data; only calls passing distribution objects break."))

add(CO("call", [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back"), T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front")], None,
       "DAGCircuit.apply_operation_back/front no longer accept None for qargs or cargs (1.0; deprecated in 0.45). Verified in the release note.",
       [N + "1.0/remove-dag-none-be220777dc246803.yaml", N + "0.45/dag-deprecate-none-args-e6ef868148da275d.yaml"],
       "Before: `dag.apply_operation_back(op, None, None)`\nAfter: `dag.apply_operation_back(op, (), ())`.",
       flag=True,
       info="Whether an argument is None cannot be decided from the signature; each call must be checked."))

add(CO("call", [T("qiskit.circuit.library.QuantumVolume")], None,
       "QuantumVolume's random-number usage changed (1.1); the same seed gives a different circuit. Verified in the release note.",
       [N + "1.1/qv-perf-be76290f472e4777.yaml"],
       "Seed-dependent outputs must be regenerated or the test expectations updated.",
       flag=True,
       info="Output-only change; not a signature change. Seeded tests comparing exact circuits are affected."))

add(CO("write", [T("qiskit.circuit.Instruction", "label"), T("qiskit.circuit.Instruction", "duration"), T("qiskit.circuit.Instruction", "unit")], None,
       "Setting label, duration or unit on standard singleton gates (and on Measure/Reset) after construction is now rejected (0.45/1.0). "
       f"Verified: the label setter exists at {NEW} qiskit/circuit/instruction.py:386-387 and the singleton/immutability logic is documented in the notes.",
       [N + "0.45/singletons-83782de8bd062cbc.yaml", N + "1.0/singletonize-instructions-78723f68cd0ac03f.yaml"],
       "Before: `g = XGate(); g.label = 'x'`\nAfter: `g = XGate(label='x')` (label/duration/unit can be keyword arguments at construction), or `g = XGate().to_mutable(); g.label = 'x'`.",
       flag=True,
       info="The locator matches only receivers it can trace to Instruction; gate subclasses and untraced receivers are not matched. The immutability is per-class and is not checked here."))

add(CO("call", [T("qiskit.providers.fake_provider.FakeProvider"), T("qiskit.providers.fake_provider.FakeProviderForBackendV2"), T("qiskit.providers.fake_provider.FakeProviderFactory")], "class_removal",
       "The fake provider classes FakeProvider, FakeProviderForBackendV2 and FakeProviderFactory were removed in 1.0 (deprecated in 0.46). Verified: "
       f"defined at {SRC_OLD}qiskit/providers/fake_provider/fake_provider.py; absent at {NEW}.",
       [N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml"],
       "The release note points to qiskit_ibm_runtime.fake_provider (external package).",
       flag=True,
       info="The replacement is in the external qiskit-ibm-runtime package; not verified in this clone."))

add(CO("call", [T("qiskit.providers.fake_provider.FakeBackendV2"), T("qiskit.providers.fake_provider.FakeBackend5QV2"), T("qiskit.providers.fake_provider.FakeBackendSimple"),
                T("qiskit.providers.fake_provider.FakeBackendV2LegacyQubitProps"), T("qiskit.providers.fake_provider.FakeQasmSimulator"),
                T("qiskit.providers.fake_provider.FakeJob"), T("qiskit.providers.fake_provider.FakeQobj"), T("qiskit.providers.fake_provider.ConfigurableFakeBackend")], "class_removal",
       "The V2 test backends (FakeBackendV2, FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps), FakeQasmSimulator, FakeJob, FakeQobj and ConfigurableFakeBackend were removed in 1.0. "
       f"Verified: all are defined at {SRC_OLD} and absent at {NEW}; GenericBackendV2 is exported at {NEW} fake_provider/__init__.py.",
       [N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", N + "1.0/remove-configfake-c009f3d28b4fa12b.yaml"],
       "Before: `FakeBackend5QV2()`\nAfter: `GenericBackendV2(num_qubits=5)` (per the release note). The note says GenericBackendV2 generates different results.",
       flag=True,
       info="GenericBackendV2 is named as the replacement but generates different results from the removed fakes; ConfigurableFakeBackend has only 'a suitable FakeBackend' as the replacement."))

add(CO("reference", [T("qiskit.providers.fake_provider")] + [T("qiskit.providers.fake_provider.backends")] + [T("qiskit.providers.fake_provider." + n) for n in fake_names], "class_removal",
       f"The named device fake backends in qiskit.providers.fake_provider.backends ({len(fake_names)} classes, V1 and V2) were removed in 1.0. "
       f"Verified: each class is defined at {SRC_OLD} and absent at {NEW}; the surviving fake_provider keeps only FakeBackend, FakeQasmBackend, FakePulseBackend, the 1Q/OpenPulse fakes, the backends_v1 fakes and GenericBackendV2.",
       [N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml"],
       "The release note points to qiskit_ibm_runtime.fake_provider (external). The generic replacement is GenericBackendV2 (produces different results).",
       flag=True,
       info="The replacement is external (qiskit-ibm-runtime). The target list is generated from the 0.23.1 backends package; it is not hand-typed."))

add(CO("reference", [T("qiskit.utils.QuantumInstance")], "class_removal",
       "qiskit.utils.QuantumInstance was removed in 1.0 (deprecated in 0.44). Verified: "
       f"{SRC_OLD}qiskit/utils/quantum_instance.py exists; {NEW} has none.",
       [N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"],
       "The release note points to the QuantumInstance migration guide (external, https://qisk.it/qi_migration) and to primitives.",
       flag=True,
       info="The migration guide is external; the Sampler/Estimator mapping depends on the client's algorithm use."))

add(CO("reference", [T("qiskit.utils.backend_utils"), T("qiskit.utils.mitigation"), T("qiskit.utils.measurement_error_mitigation"), T("qiskit.utils.run_circuits")], "alias_removal",
       "The legacy execution utility modules backend_utils, mitigation, measurement_error_mitigation and run_circuits were removed in 1.0. Verified: "
       f"each exists at {SRC_OLD} (qiskit/utils/mitigation/ is a package); none exists at {NEW}.",
       [N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"],
       "Use primitives (Sampler/Estimator) per the QuantumInstance migration guide (external).",
       flag=True,
       info="The primitive mapping depends on the client's use; the migration guide is not in this clone."))

add(CO("reference", [T("qiskit.utils.arithmetic"), T("qiskit.utils.circuit_utils"), T("qiskit.utils.entangler_map"), T("qiskit.utils.name_unnamed_args"),
                     T("qiskit.utils.validation"), T("qiskit.utils.algorithm_globals")], "alias_removal",
       "The algorithm utilities in qiskit.utils (arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals) were removed in 1.0. "
       f"Verified: each module exists at {SRC_OLD}; none exists at {NEW}. The release note says they moved to qiskit_algorithms.utils.",
       [N + "1.0/remove-algorithm-utils-707648b69af439dc.yaml", N + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml"],
       "The release note says to use qiskit_algorithms.utils (external package).",
       flag=True,
       info="The replacement is in the external qiskit-algorithms package, not verified in this clone."))

add(CO("reference", [T("qiskit.algorithms")], "alias_removal",
       "The qiskit.algorithms module was removed in 1.0 (deprecated in 0.44/0.25). Verified: "
       f"{SRC_OLD}qiskit/algorithms/ has 171 files; {NEW} has none.",
       [N + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", N + "0.25/deprecate-algorithms-7149dee2da586549.yaml"],
       "The primitive-based algorithms moved to the standalone qiskit_algorithms package (external), and the release note says to change the imports.",
       flag=True,
       info="The qiskit_algorithms package (external) was not verified in this clone; QuantumInstance-based algorithms have no replacement."))

add(CO("reference", [T("qiskit.opflow")], "alias_removal",
       "The qiskit.opflow module was removed in 1.0 (deprecated in 0.44). Verified: "
       f"{SRC_OLD}qiskit/opflow/ has 72 files; {NEW} has none.",
       [N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"],
       "The release note points to the Opflow migration guide (external, https://qisk.it/opflow_migration).",
       flag=True,
       info="The Opflow migration guide is external and not in this clone; the replacement depends on what the client computes."))

add(CO("reference", [T("qiskit.scheduler.utils")], "alias_removal",
       "The qiskit.scheduler.utils module was removed in 0.45 (deprecated in 0.20). Verified: "
       f"{SRC_OLD}qiskit/scheduler/utils.py exists; {NEW} has none. format_meas_map is at qiskit/pulse/utils.py:24; measure and measure_all are at qiskit/pulse/macros.py:29 and :209.",
       [N + "0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml", N + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],
       "Before: `from qiskit.scheduler.utils import format_meas_map, measure, measure_all`\nAfter: `from qiskit.pulse.utils import format_meas_map`; `from qiskit.pulse.macros import measure, measure_all`."))

add(CO("reference", [T("qiskit.circuit.qpy_serialization")], "alias_removal",
       "The qiskit.circuit.qpy_serialization module was removed in 1.0 (deprecated in 0.40). Verified: "
       f"{SRC_OLD}qiskit/circuit/qpy_serialization.py exists; {NEW} has none.",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
       "Before: `from qiskit.circuit import qpy_serialization`\nAfter: `from qiskit import qpy` (per the release note)."))

add(CO("reference", [T("qiskit.utils.deprecate_function")], "method_removal",
       "Release notes say the qiskit.utils.deprecation.deprecate_function decorator was removed in 0.45.",
       [N + "0.45/remove_deprecated_functionality-13b33f9dfa7d690a.yaml"],
       "", dropped="CONTRADICTED BY SOURCE: qiskit/utils/deprecation.py:279 still defines deprecate_function at 1.1.0 and qiskit/utils/__init__.py:63 still exports it. Not a removal; not listed."))

add(CO("reference", [T("qiskit.transpiler.passes.scheduling.calibration_creators")], "alias_removal",
       "Release note says the qiskit.transpiler.passes.scheduling.calibration_creators path was removed in 1.0.",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
       "", dropped="NOT IN RANGE: the path does not exist at 0.23.1 either (git ls-tree finds nothing), so a client on 0.23.1 cannot have imported it. Not listed."))

add(CO("reference", [T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitBasisDecomposer")], "required_param_removal",
       "TwoQubitBasisDecomposer.__call__ no longer accepts the keyword target= (renamed to unitary, 1.0).",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"],
       "", dropped="NOT LOCATABLE: the call is on an instance (decomposer(U, target=...)); the locator cannot resolve instance __call__ from the class. Recorded only in the moved-module BC's RequireInfo."))

add(CO("write", [T("qiskit.circuit.QuantumCircuit", "assign_parameters")], None,
       "assign_parameters binds int/float values directly into instructions instead of ParameterExpression (0.25).",
       [N + "0.25/circuit-assign-parameter-to-concrete-value-7cad75c97183257f.yaml"],
       "", dropped="NOT A SIGNATURE OR LOCATABLE CHANGE: an internal representation change visible only through isinstance checks on ParameterExpression values. Not listed."))

add(CO("reference", [T("qiskit.transpiler.CouplingMap")], None,
       "CouplingMap.__eq__ now compares edge lists and node labels (0.24).",
       [N + "0.24/coupling-map-eq-b0507b703d62a5f3.yaml"],
       "", dropped="NOT LOCATABLE: an operator (==) change; the AST locator does not match operators. Not listed."))

add(CO("reference", [T("qiskit.circuit.Gate")], None,
       "Standard gates are singletons, so `type(XGate()) is XGate` no longer holds (0.45).",
       [N + "0.45/singletons-83782de8bd062cbc.yaml"],
       "", dropped="NOT LOCATABLE: an identity-check pattern (`type(x) is C`), not a call or reference. Not listed; see the singleton write BC."))

# Output-only and deprecation-only items in range are not breaking changes; recorded here so the omission is explicit.
for desc, refs, why in [
    ("transpile output for seeded runs changed (Sabre tweaks, 0.24; optimization_level=2 rework, 1.1).",
     [N + "0.24/sabre-sort-rng-056f26f205e38bab.yaml", N + "1.1/optimization-level2-2c8c1488173aed31.yaml"],
     "OUTPUT-ONLY: changes the results for fixed seeds; no signature change and not locatable. Reported in the summary, not listed."),
    ("ALAPSchedule, ASAPSchedule, DynamicalDecoupling, AlignMeasures deprecated (1.1).",
     [N + "1.1/removed_deprecated_0.21-741d08a01a7ed527.yaml"],
     "DEPRECATION ONLY: still present at 1.1.0; not a break in range."),
    ("Provider and ProviderV1 base classes deprecated (1.1).",
     [N + "1.1/deprecate_providerV1-ba17d7b4639d1cc5.yaml"],
     "DEPRECATION ONLY in range (removal planned for 2.0)."),
    ("Python 3.8 support deprecated (1.1).",
     [N + "1.1/deprecate-3.8-a9db071fa3c85b1a.yaml"],
     "DEPRECATION ONLY in range (removal planned for 1.3)."),
    ("CXCancellation deprecated (1.1).",
     [N + "1.1/fixes_11212-d6de3c007ce6d697.yaml"],
     "DEPRECATION ONLY: still present at 1.1.0."),
    ("DataBin construction changed (1.1).",
     [N + "1.1/databin-construction-72ec041075410cb2.yaml"],
     "NOT A SIGNATURE CHANGE: make_data_bin's return type changed; rare in client code. Not listed."),
    ("Internal worker-class constructor args removed (TextDrawing, MatplotlibDrawer, 0.24/0.25).",
     [N + "0.24/circuit_visualization_args_removed-73399f362ab863b3.yaml", N + "0.25/remove-deprecated-mpl-drawer-9d6eaa40d5a86777.yaml"],
     "INTERNAL: release notes say clients are unlikely to use these worker classes. Not listed."),
    ("QPY format version and compatibility changes (0.25, 1.0, 1.1).",
     [N + "0.25/qpy-layout-927ab34f2b47f4aa.yaml", N + "1.1/storage-var-a00a33fcf9a71f3f.yaml"],
     "FILE-FORMAT ONLY: not a Python API break; affects only saved files. Not listed."),
]:
    add(CO("reference", None, None, desc, refs, "", dropped=why))

# ---------- Environment / packaging (not locatable) ----------
ENV = []
ENV.append(CO("environment", None, None,
    "The distribution was renamed from qiskit-terra (0.23.1 setup.py:56) to qiskit (1.1.0 pyproject.toml:6). "
    f"{NEW} qiskit/__init__.py:24-40 raises ImportError when qiskit-terra is installed alongside it. Dependency manifests must name qiskit, not qiskit-terra.",
    [N + "0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml", N + "1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml"],
    "Replace `qiskit-terra` pins with `qiskit>=1.1.0` in requirements, pyproject.toml, setup.py, setup.cfg, environment.yml; uninstall qiskit-terra in the environment."))
ENV.append(CO("environment", None, None,
    f"Python 3.7 is no longer supported (0.25; 0.23.1 setup.py:85 has python_requires >=3.7; {NEW} pyproject requires-python >=3.8).",
    [N + "0.25/drop-python3.7-8689e1fa349a49df.yaml"],
    "Client runtime must be Python >=3.8 (3.8 deprecated in 1.1, to be removed in 1.3)."))
ENV.append(CO("environment", None, None,
    f"psutil is no longer a Qiskit dependency (1.0). 0.23.1 requirements.txt lists psutil>=5; {NEW} requirements.txt does not.",
    [N + "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml"],
    "A client that imports psutil through Qiskit must declare psutil itself."))
ENV.append(CO("environment", None, None,
    f"rustworkx minimum version is now 0.14.0 (1.0; 0.13 in 0.25). 0.23.1 requirements.txt: rustworkx>=0.12.0; {NEW} requirements.txt: rustworkx>=0.14.0.",
    [N + "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", N + "0.25/token-swapper-rustworkx-9e02c0ab67a59fe8.yaml"],
    "Raise any rustworkx pin in the client's manifests to >=0.14.0."))
ENV.append(CO("environment", None, None,
    f"symengine is a hard requirement on all platforms, at >=0.11 (1.0). 0.23.1 required symengine>=0.9 only on some platforms; {NEW} requirements.txt: symengine>=0.11 unconditional.",
    [N + "1.0/platform-support-f7f693aaf5dec044.yaml", N + "1.0/symengine_1-c907ed541eeb9a02.yaml"],
    "Install symengine>=0.11; on i686 Linux, 32-bit Windows and s390x it must be built from source."))
ENV.append(CO("environment", None, None,
    "Plotting functions plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout need the external graphviz package (0.45).",
    [N + "0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"],
    "Install graphviz (the system package) if the client uses these plotting functions."))
ENV.append(CO("environment", None, None,
    "Minimum platform is now Windows 10 (1.1); macOS minimum is 10.12 (1.0); 32-bit Linux/Windows drop to Tier 3 (1.0). Binary wheels do not support older platforms.",
    [N + "1.1/prepare-1.1.0-732e167b70ab4d01.yaml", N + "1.0/platform-support-f7f693aaf5dec044.yaml"],
    "Check the client's target platforms; building from source is the only path on unsupported ones."))
ENV.append(CO("environment", None, None,
    f"Building Qiskit from source needs Rust 1.70 (1.0; 1.61 in 0.24, 1.64 in 0.45). {NEW} rust-toolchain.toml: channel 1.70.",
    [N + "1.0/bump-msrv-f1449061b057cac5.yaml", N + "0.45/rust-1.64-add4a4a8e5ce9786.yaml", N + "0.24/bump-msrv-f6f2bd42b9636b5e.yaml"],
    "Only relevant when building from source; the client's toolchain must be at least 1.70."))

bcs.extend(ENV)

# Every environment record has no targets; the schema lets environment omit targets.
kept = [b for b in bcs if "_dropped_reason" not in b]
dropped = [b for b in bcs if "_dropped_reason" in b and b["_dropped_reason"]]

for i, b in enumerate(bcs):
    b["_candidate_id"] = i

cand = {"breaking_changes": bcs}
final = []
for i, b in enumerate(kept):
    rec = {"Id": i}
    rec.update({k: v for k, v in b.items() if not k.startswith("_")})
    final.append(rec)
out_final = {"breaking_changes": final}

with open(os.path.join(WORK, "bc_candidate_list.json"), "w") as fh:
    json.dump(cand, fh, indent=2)
    fh.write("\n")
with open(os.path.join(WORK, "bc_final_list.json"), "w") as fh:
    json.dump(out_final, fh, indent=2)
    fh.write("\n")
print("candidates", len(bcs), "kept", len(kept), "dropped", len(dropped), "fake targets", len(fake_names))
