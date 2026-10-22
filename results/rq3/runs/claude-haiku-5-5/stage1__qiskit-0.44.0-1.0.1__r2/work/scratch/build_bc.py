"""Builds work/bc_candidate_list.json for qiskit 0.25.0 (terra tag) -> 1.0.1.

Every entry cites a release note under releasenotes/notes/{0.45,1.0}/ (1.0.1 tree)
and a source location checked with symcheck.py at 0.25.0 and 1.0.1.
"""
import json, sys

OUT = sys.argv[1]
LIB = sys.argv[2]  # library clone path
NOTES = "releasenotes/notes/"
R = {
    "bd": NOTES + "1.0/remove-bind-parameters-13da38072c28a881.yaml",
}
BCS = []


def T(fqn, member=None, uncertain=False):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = bool(uncertain)  # required explicitly on member targets
    return t


def B(desc, bc_type, ctype, targets=None, adapt="", refs=(), req="", args=None):
    obj = {"type": ctype}
    if targets is not None:
        obj["targets"] = targets
    if args:
        obj["argFilters"] = args
    BCS.append({
        "Reference": list(refs),
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": obj,
        "Adaptation_method": adapt,
        "RequireInfoFlag": bool(req),
        "RequireInfo": req,
    })


def note(name, ver="1.0"):
    return f"releasenotes/notes/{ver}/{name} (tag 1.0.1)"


def src(path, tag="0.25.0"):
    return f"{tag}:{path}"


SHORT_GATES_LABEL = [
    "DCXGate", "ECRGate", "HGate", "IGate", "iSwapGate", "SGate", "SdgGate", "SwapGate",
    "SXGate", "SXdgGate", "TGate", "TdgGate", "XGate", "RCCXGate", "RC3XGate", "YGate",
    "ZGate", "CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate",
    "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate",
]

# ---------------------------------------------------------------- environment / packaging
B("qiskit 1.0 is a single distribution: `qiskit-terra` no longer exists and the code that "
  "used to live in it ships in `qiskit`. In-place upgrade from 0.44/terra 0.25 is not "
  "supported (\"You cannot upgrade in place to Qiskit 1.0\"); clients must build a new "
  "environment.",
  None, "environment",
  refs=[note("terra-nullius-7ef598626d8118c1.yaml"), "pyproject.toml@1.0.1 (single distribution)"],
  adapt="Create a fresh environment and install `qiskit==1.0.1`; the package to probe is `qiskit`.")

B("Runtime dependency declarations changed. In 1.0.1 `symengine>=0.11` is a hard requirement "
  "on every platform (0.25 pinned symengine only as an optional fallback `>=0.9,<0.10`), "
  "`rustworkx>=0.14.0` (was `>=0.13.0`), `numpy>=1.17,<2` is capped below NumPy 2, and "
  "`psutil` and `ply` are no longer dependencies.",
  None, "environment",
  refs=[note("platform-support-f7f693aaf5dec044.yaml"), note("symengine_1-c907ed541eeb9a02.yaml"),
        note("psutil-dependancy-removed-bf5366f516d92378.yaml"), note("add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"),
        "requirements.txt@0.25.0", "requirements.txt@1.0.1"],
  adapt="Let the client's dependency declarations admit symengine>=0.11, rustworkx>=0.14 and numpy<2; drop direct pins of psutil/ply if any.",
  req="psutil's removal also changes the default number of worker processes of parallel_map/transpile (no signature change); not locatable.")

B("Build and platform floors: building from source needs Rust >=1.70 (was 1.64 in 0.45); macOS "
  "wheels need macOS >=10.12; 32-bit Linux/Windows on Python <3.10 moved from Tier 2 to Tier 3 "
  "(symengine must be built from source there).",
  None, "environment",
  refs=[note("bump-msrv-f1449061b057cac5.yaml"), note("rust-1.64-add4a4a8e5ce9786.yaml", "0.45"),
        note("platform-support-f7f693aaf5dec044.yaml")],
  adapt="Only relevant when building from source or running on those platforms; check the client's CI matrix.")

B("Optional extras removed: `qiskit-terra[toqm]` (removed in 0.45) and the `bip-mapper` extra "
  "(removed in 0.45, its pass moved to the external `qiskit-bip-mapper` plugin). Clients that "
  "install these extras no longer get the packages they depend on.",
  None, "environment",
  refs=[note("remove-toqm-optional-extra-90e974b64ec4a3bd.yaml", "0.45"),
        note("remove-deprecated-bip-mapper-e1206c8f905502dd.yaml", "0.45")],
  adapt="Install the external plugin package directly (`qiskit-toqm`, `qiskit-bip-mapper`) where needed.")

B("`qiskit.visualization.plot_gate_map`, `plot_coupling_map`, `plot_error_map` and "
  "`plot_circuit_layout` now require the external graphviz package to be installed.",
  None, "environment",
  refs=[note("update-gate-map-visualizations-6ea907a0502fdc1a.yaml", "0.45")],
  adapt="Install graphviz (system package) in the environment before calling these plots.")

# ---------------------------------------------------------------- top-level namespace
B("`qiskit.BasicAer` alias was removed together with `qiskit.providers.basicaer`; the BasicAer "
  "backends were replaced by `qiskit.providers.basic_provider` and there is no global instance.",
  "alias_removal", "reference",
  targets=[T("qiskit.BasicAer")],
  adapt="Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')`\n"
        "After: `from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')` "
        "(statevector/unitary: `qiskit.quantum_info.Statevector` / `Operator`).",
  refs=[note("refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"), src("qiskit/__init__.py")])

B("Module `qiskit.providers.basicaer` removed (BasicAer simulators/provider/job).",
  None, "import",
  targets=[T("qiskit.providers.basicaer")],
  adapt="Before: `from qiskit.providers.basicaer import QasmSimulatorPy`\nAfter: `from qiskit.providers.basic_provider import BasicSimulator`.",
  refs=[note("refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"), src("qiskit/providers/basicaer/__init__.py")])

B("`qiskit.IBMQ` alias removed (deprecated 0.40). IBM provider access moved to the "
  "`qiskit-ibm-provider`/`qiskit-ibm-runtime` packages with their own namespaces.",
  "alias_removal", "reference",
  targets=[T("qiskit.IBMQ")],
  adapt="Use the `qiskit_ibm_provider` (or `qiskit_ibm_runtime`) package directly; no drop-in alias remains in qiskit.",
  refs=[note("remove-ibmq-4bb57a04991da9af.yaml"), src("qiskit/__init__.py")])

B("`qiskit.Aer` alias removed. In 0.25 it was a lazy wrapper around `qiskit_aer.Aer` installed "
  "through the namespace hook.",
  "alias_removal", "reference",
  targets=[T("qiskit.Aer")],
  adapt="Before: `from qiskit import Aer`\nAfter: `from qiskit_aer import Aer` (drop-in replacement per the note).",
  refs=[note("remove-aer-hooks-1144714bbbdd0fe8.yaml"), src("qiskit/__init__.py")])

B("Namespace extension by external packages removed; `qiskit.providers.aer` can no longer be imported from qiskit. In 0.25 it resolved at runtime through a meta-path finder registered in `qiskit/__init__.py` (not a static module).",
  None, "import",
  targets=[T("qiskit.providers.aer")],
  adapt="Before: `from qiskit.providers.aer import AerSimulator`\nAfter: `from qiskit_aer import AerSimulator`.",
  refs=[note("remove-aer-hooks-1144714bbbdd0fe8.yaml"), note("remove-namespace-hooks-995bdb7515a9fe35.yaml"),
        src("qiskit/__init__.py")])

B("`qiskit.__qiskit_version__` variable removed (deprecated 0.44); the package versions are on each package's `__version__`.",
  "alias_removal", "reference",
  targets=[T("qiskit.__qiskit_version__")],
  adapt="Before: `qiskit.__qiskit_version__['qiskit-terra']`\nAfter: `qiskit.__version__`.",
  refs=[note("__qiskit_version__11305-bcf134513641462b.yaml"), note("qiskit_terra_version-956916f7b8d7bbb9.yaml", "0.45")])

B("`qiskit.tools` package removed (its `parallel_map` moved to `qiskit.utils.parallel_map`; "
  "`qiskit.tools.jupyter`, `qiskit.tools.monitor`, `qiskit.tools.visualization` and "
  "`qiskit.tools.events` removed).",
  None, "import",
  targets=[T("qiskit.tools")],
  adapt="Before: `from qiskit.tools import parallel_map`\nAfter: `from qiskit.utils import parallel_map`.",
  refs=[note("remove-tools-2d13fc5ec1f45336.yaml"), src("qiskit/tools/__init__.py")])

B("`qiskit.test` is no longer public (including `qiskit.test.mock`, redirected to fake_provider since 0.37).",
  None, "import",
  targets=[T("qiskit.test")],
  adapt="Copy the needed helpers into the client's own test harness; no replacement is provided.",
  refs=[note("remove-qiskit-test-8f3f43ed2a185f2f.yaml"), note("remove-tools-2d13fc5ec1f45336.yaml")])

# ---------------------------------------------------------------- circuit
B("`IntegerComparator.num_ancilla_qubits` property removed (deprecated in 0.23).",
  "field_removal", "read",
  targets=[T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits", True),
           T("qiskit.circuit.library.arithmetic.IntegerComparator", "num_ancilla_qubits", True)],
  adapt="Before: `cmp.num_ancilla_qubits`\nAfter: `cmp.num_ancilla`.",
  refs=[note("5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"),
        src("qiskit/circuit/library/arithmetic/integer_comparator.py")])

B("`Bit.register` and `Bit.index` properties removed (deprecated in 0.25). Bits no longer know their register; "
  "the containing registers come from the circuit.",
  "field_removal", "read",
  targets=[T("qiskit.circuit.Bit", "register", True), T("qiskit.circuit.Bit", "index", True),
           T("qiskit.circuit.Qubit", "register", True), T("qiskit.circuit.Qubit", "index", True),
           T("qiskit.circuit.Clbit", "register", True), T("qiskit.circuit.Clbit", "index", True)],
  adapt="Before: `qubit.register`, `qubit.index`\nAfter: `circuit.find_bit(qubit).registers` and `circuit.find_bit(qubit).index`.",
  refs=[note("fixes_10744-83e5f33f5db74a22.yaml"), src("qiskit/circuit/bit.py")])

B("`QuantumCircuit.bind_parameters` removed (deprecated in 0.45); `assign_parameters` is the drop-in replacement.",
  "method_removal", "reference",
  targets=[T("qiskit.circuit.QuantumCircuit", "bind_parameters", True)],
  adapt="Before: `qc.bind_parameters(values)`\nAfter: `qc.assign_parameters(values)`.",
  refs=[R["bd"], note("deprecate-bind-parameters-283c94069e8a9142.yaml", "0.45"), src("qiskit/circuit/quantumcircuit.py")])

B("Deprecated duplicate gate methods on `QuantumCircuit` removed: `cnot`, `toffoli`, `fredkin`, `mct`, `i`.",
  "method_removal", "reference",
  targets=[T("qiskit.circuit.QuantumCircuit", m, True) for m in ["cnot", "toffoli", "fredkin", "mct", "i"]],
  adapt="Before: `qc.cnot(0,1); qc.toffoli(0,1,2); qc.fredkin(0,1,2); qc.mct([0,1],2); qc.i(0)`\n"
        "After: `qc.cx(0,1); qc.ccx(0,1,2); qc.cswap(0,1,2); qc.mcx([0,1],2); qc.id(0)`.",
  refs=[note("remove-extensions-ce520ba419c93c58.yaml"), note("deprecate-duplicates-a871f83bbbe1c96f.yaml", "0.45"),
        src("qiskit/circuit/quantumcircuit.py")])

B("`qiskit.extensions` module removed (pending deprecation in 0.45). Its gates moved to `qiskit.circuit.library` "
  "(DiagonalGate, Initialize, Isometry, UCGate and friends, UnitaryGate); `SingleQubitUnitary`, `Snapshot` and "
  "`ExtensionError` were removed.",
  None, "import",
  targets=[T("qiskit.extensions")],
  adapt="Before: `from qiskit.extensions import UnitaryGate, Initialize`\nAfter: `from qiskit.circuit.library import UnitaryGate, Initialize`.",
  refs=[note("remove-extensions-ce520ba419c93c58.yaml"), note("deprecate-extensions-d7ab3fca19962e2e.yaml", "0.45")])

B("`QuantumCircuit` methods of the extensions module removed: `snapshot`, `squ`, `diagonal`, `hamiltonian`, "
  "`isometry`, `iso`, `uc`, `ucrx`, `ucry`, `ucrz`.",
  "method_removal", "reference",
  targets=[T("qiskit.circuit.QuantumCircuit", m, True) for m in
           ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]],
  adapt="Append the library instruction instead, e.g. `qc.append(DiagonalGate(diag), qargs)` or `qc.append(UCRXGate(angles), qargs)` from `qiskit.circuit.library`. Snapshots: use Aer's save instructions.",
  refs=[note("remove-extensions-ce520ba419c93c58.yaml"), note("deprecate-extensions-d7ab3fca19962e2e.yaml", "0.45")])

B("`Instruction.qasm()` removed (deprecated 0.45).",
  "method_removal", "reference",
  targets=[T("qiskit.circuit.Instruction", "qasm", True)],
  adapt="Before: `instr.qasm()`\nAfter: build a circuit containing the instruction and call `qiskit.qasm2.dumps(qc)`.",
  refs=[note("deprecate-circuit-qasm-e5bbad027388e3f2.yaml"), src("qiskit/circuit/instruction.py")])

B("`QuantumCircuit.qasm()` removed (deprecated 0.46); the OpenQASM 2 exporter is `qiskit.qasm2`.",
  "method_removal", "reference",
  targets=[T("qiskit.circuit.QuantumCircuit", "qasm", True)],
  adapt="Before: `qc.qasm()`\nAfter: `from qiskit import qasm2; qasm2.dumps(qc)`.",
  refs=[note("remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"), src("qiskit/circuit/quantumcircuit.py")])

B("`QuantumRegister.qasm()` and `ClassicalRegister.qasm()` removed.",
  "method_removal", "reference",
  targets=[T("qiskit.circuit.QuantumRegister", "qasm"), T("qiskit.circuit.ClassicalRegister", "qasm")],
  adapt="Export the whole circuit with `qiskit.qasm2.dumps(qc)` instead of per-register strings.",
  refs=[note("rollup-removals-ce8326ea90c0ad99.yaml"), src("qiskit/circuit/quantumregister.py")])

B("`QuantumCircuit.header` and `QuantumCircuit.extension_lib` data attributes removed (deprecated 0.45).",
  "field_removal", "read",
  targets=[T("qiskit.circuit.QuantumCircuit", "header", True), T("qiskit.circuit.QuantumCircuit", "extension_lib", True)],
  adapt="No replacement; these were OpenQASM 2 exporter internals. Remove the reads.",
  refs=[note("remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"), note("qasm2-new-api-4e1e4803d6a5a175.yaml", "0.45")])

B("`Register.name_format` attribute removed (deprecated 0.40). Register names have no regex restriction any more.",
  "field_removal", "read",
  targets=[T("qiskit.circuit.Register", "name_format"), T("qiskit.circuit.QuantumRegister", "name_format"),
           T("qiskit.circuit.ClassicalRegister", "name_format")],
  adapt="Remove the reads; validate names in the client if the old regex mattered to it.",
  refs=[note("rollup-removals-ce8326ea90c0ad99.yaml"), src("qiskit/circuit/register.py")])

B("`QuantumCircuit.metadata` can no longer be set to `None` (deprecated 0.43); it must be a dict.",
  None, "write",
  targets=[T("qiskit.circuit.QuantumCircuit", "metadata")],
  adapt="Before: `qc.metadata = None`\nAfter: `qc.metadata = {}`.",
  refs=[note("rollup-removals-ce8326ea90c0ad99.yaml")])

singleton_targets = []
for cls in SHORT_GATES_LABEL:
    for m in ["label", "duration", "unit"]:
        singleton_targets.append(T(f"qiskit.circuit.library.{cls}", m))
for cls in ["Measure", "Reset"]:
    for m in ["label", "duration", "unit"]:
        singleton_targets.append(T(f"qiskit.circuit.{cls}", m))
B("Standard gates and `Measure`/`Reset` became singletons: `label`, `duration`, `unit` (and `condition`, "
  "`ctrl_state`) can no longer be assigned after construction; pass them as keyword arguments at construction, "
  "or use `to_mutable()` for a mutable copy.",
  None, "write",
  targets=singleton_targets,
  adapt="Before: `g = XGate(); g.label = 'x'`\nAfter: `g = XGate(label='x')` or `g = XGate().to_mutable(); g.label = 'x'`. Conditions: `g.c_if(...)`.",
  refs=[note("singletons-83782de8bd062cbc.yaml", "0.45"), note("singletonize-instructions-78723f68cd0ac03f.yaml")],
  req="Only the writes are located; the `condition` and `ctrl_state` setters are listed in the note but not added as targets. Confirm before relying on this list.")

B("`Gate.control()` may return a different (unitary-equivalent) definition since the Unroller is no longer used to build it.",
  None, "call",
  targets=[T("qiskit.circuit.Gate", "control")],
  adapt="No API change; code that compares or serializes the controlled-gate definition should be re-checked.",
  refs=[note("deprecate-unroller-2081d35d6d83e7e9.yaml", "0.45")],
  req="Behaviour-only change with no signature change; the call pattern matches every control() call.")

B("`Int1`, `Int2`, `BooleanFunction` and `classical_function` can no longer be imported from `qiskit.circuit`; they live in the `qiskit.circuit.classicalfunction` submodule (requires `tweedledum`).",
  "alias_removal", "import",
  targets=[T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"), T("qiskit.circuit.BooleanFunction"), T("qiskit.circuit.classical_function")],
  adapt="Before: `from qiskit.circuit import classical_function`\nAfter: `from qiskit.circuit.classicalfunction import classical_function`.",
  refs=[note("remove-cfun-toplevel-5d0d58bed83d57ed.yaml")])

B("`qiskit.circuit.qpy_serialization` module removed; QPY lives in `qiskit.qpy`.",
  None, "import",
  targets=[T("qiskit.circuit.qpy_serialization")],
  adapt="Before: `from qiskit.circuit.qpy_serialization import dump`\nAfter: `from qiskit.qpy import dump`.",
  refs=[note("rollup-removals-ce8326ea90c0ad99.yaml")])

B("`qpy.dump` no longer accepts the deprecated `circuits=` keyword (use `programs`; deprecated 0.21).",
  None, "call",
  targets=[T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
  adapt="Before: `qpy.dump(circuits=qc, file_obj=f)`\nAfter: `qpy.dump(programs=qc, file_obj=f)`.",
  refs=[note("removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "0.45")],
  args={"keywords": ["circuits"]})

B("QPY default format is now version 11 (`qpy.dump` emits it by default); files written by 1.0.1 cannot be read by older releases that lack version 11.",
  None, "call",
  targets=[T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
  adapt="Pin an older version in the writer if the reader is older, or dump with an explicit `version=` argument.",
  refs=[note("fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml")],
  req="Output-format change with no signature change.")

# ---------------------------------------------------------------- quantum_info
B("`PauliTable` and `StabilizerTable` classes removed (deprecated 0.43); use `PauliList` and `random_pauli_list`.",
  "class_removal", "reference",
  targets=[T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable")],
  adapt="Before: `PauliTable.from_labels(['XZ'])`\nAfter: `PauliList(['XZ'])`.",
  refs=[note("remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", "0.45"),
        src("qiskit/quantum_info/operators/symplectic/pauli_table.py")])

B("`random_pauli_table` and `random_stabilizer_table` removed (deprecated 0.39/0.43).",
  "method_removal", "reference",
  targets=[T("qiskit.quantum_info.random_pauli_table"), T("qiskit.quantum_info.random_stabilizer_table"),
           T("qiskit.quantum_info.random.random_stabilizer_table")],
  adapt="Before: `random_pauli_table(n)` / `random_stabilizer_table(n)`\nAfter: `random_pauli_list(n)` (`qiskit.quantum_info.random_pauli_list`).",
  refs=[note("remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", "0.45"),
        note("remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", "0.45"),
        src("qiskit/quantum_info/operators/symplectic/random.py")])

B("`pauli_basis` no longer accepts the `pauli_list` argument (deprecated 0.39).",
  "optional_param_removal", "call",
  targets=[T("qiskit.quantum_info.pauli_basis")],
  adapt="Before: `pauli_basis(n, pauli_list=pl)`\nAfter: select from `pauli_basis(n)` or build the list directly.",
  refs=[note("remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", "0.45"),
        src("qiskit/quantum_info/operators/symplectic/pauli_utils.py")])

B("`Pauli` constructor: the separate `x` and `z` arrays (positional `x`, keyword `z`) and the `label` keyword were removed (deprecated 0.17). Only `Pauli(data)` remains.",
  "optional_param_removal", "call",
  targets=[T("qiskit.quantum_info.Pauli", "__init__")],
  adapt="Before: `Pauli(z=z, x=x)` / `Pauli(label='XYZ')`\nAfter: `Pauli((z, x))` (tuple) / `Pauli('XYZ')` (positional label).",
  refs=[note("remove_8070-09b64e3a2aca1c2d.yaml", "0.45"), src("qiskit/quantum_info/operators/symplectic/pauli.py")])

B("Importing from `qiskit.quantum_info.operators.pauli` is no longer allowed (deprecated 0.21).",
  None, "import",
  targets=[T("qiskit.quantum_info.operators.pauli")],
  adapt="Before: `from qiskit.quantum_info.operators.pauli import Pauli`\nAfter: `from qiskit.quantum_info import Pauli`.",
  refs=[note("remove_8070-09b64e3a2aca1c2d.yaml", "0.45")])

B("`qiskit.quantum_info.synthesis` module removed (deprecated 0.46). Its classes moved to `qiskit.synthesis` "
  "(`OneQubitEulerDecomposer` -> `qiskit.synthesis.one_qubit`, `TwoQubitBasisDecomposer`/`XXDecomposer`/`two_qubit_cnot_decompose` -> `qiskit.synthesis.two_qubits`). "
  "`TwoQubitWeylDecomposition` is public in `qiskit.synthesis`.",
  None, "import",
  targets=[T("qiskit.quantum_info.synthesis")],
  adapt="Before: `from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer`\nAfter: `from qiskit.synthesis import OneQubitEulerDecomposer` (or `qiskit.synthesis.one_qubit`).",
  refs=[note("remove_qinfo_synthesis-1917c7ccfcc62180.yaml"), src("qiskit/quantum_info/synthesis/__init__.py")])

B("`decompose_clifford` (exported from `qiskit.quantum_info` in 0.25), `decompose_cnotdihedral` and `cnot_rxx_decompose` removed from the library (deprecated 0.40, the last two were never top-level exports).",
  "method_removal", "reference",
  targets=[T("qiskit.quantum_info.decompose_clifford"),
           T("qiskit.quantum_info.synthesis.clifford_decompose.decompose_clifford"),
           T("qiskit.quantum_info.synthesis.cnotdihedral_decompose.decompose_cnotdihedral"),
           T("qiskit.quantum_info.synthesis.ion_decompose.cnot_rxx_decompose")],
  adapt="Before: `decompose_clifford(cliff)`\nAfter: `qiskit.synthesis.synth_clifford_full(cliff)`; cnot-dihedral: `qiskit.synthesis.synth_cnotdihedral_full`.",
  refs=[note("deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"), note("remove_qinfo_synthesis-1917c7ccfcc62180.yaml")])

B("`process_fidelity`, `average_gate_fidelity`, `gate_error` and `diamond_norm` no longer coerce arbitrary inputs to the marked types (deprecated 0.25); inputs must already be the annotated types.",
  None, "call",
  targets=[T("qiskit.quantum_info.process_fidelity"), T("qiskit.quantum_info.average_gate_fidelity"),
           T("qiskit.quantum_info.gate_error"), T("qiskit.quantum_info.diamond_norm")],
  adapt="Wrap inputs in `Operator(...)` (or the annotated type) before calling.",
  refs=[note("rollup-removals-ce8326ea90c0ad99.yaml")],
  req="Input-type behaviour; the call pattern cannot tell which argument types are wrong.")

B("`Estimator.run` no longer accepts a `PauliList` as the observable; convert with `SparsePauliOp(pauli_list)` first.",
  None, "call",
  targets=[T("qiskit.primitives.Estimator", "run", False)],
  adapt="Before: `estimator.run(circuits, pauli_list)`\nAfter: `estimator.run(circuits, SparsePauliOp(pauli_list))`.",
  refs=[note("dep-estimator-paulilist-ef2bb2865b66f012.yaml")])

B("`Clifford.__getitem__` and `__setitem__` removed (deprecated 0.44); index the `tableau` attribute instead.",
  "method_removal", "reference",
  targets=[T("qiskit.quantum_info.Clifford", "__getitem__"), T("qiskit.quantum_info.Clifford", "__setitem__")],
  adapt="Before: `cliff[i]`, `cliff[i] = row`\nAfter: `cliff.tableau[i]`, `cliff.tableau[i] = row`.",
  refs=[note("deprecate_clifford_indexing-5e3500301a696bdc.yaml"), src("qiskit/quantum_info/operators/symplectic/clifford.py")],
  req="The AST locator sees explicit `.__getitem__`/`.__setitem__` calls only; subscript syntax (`cliff[i]`) on Clifford objects is not located. Repair must search for Clifford indexing by other means.")

# ---------------------------------------------------------------- transpiler
B("`CXDirection` and `CheckCXDirection` passes removed (deprecated 0.21); use the generic `GateDirection`/`CheckGateDirection`.",
  "class_removal", "reference",
  targets=[T("qiskit.transpiler.passes.CXDirection"), T("qiskit.transpiler.passes.CheckCXDirection"),
           T("qiskit.transpiler.passes.utils.CXDirection"), T("qiskit.transpiler.passes.utils.CheckCXDirection")],
  adapt="Before: `CXDirection(coupling_map)`\nAfter: `GateDirection(coupling_map)` (1.0.1 signature `GateDirection(coupling_map, target=None)`). GateDirection handles any 2-qubit gate, not only CX; re-check output circuits.",
  refs=[note("removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "0.45"), src("qiskit/transpiler/passes/utils/cx_direction.py")])

B("`Unroller` transpiler pass removed (deprecated 0.45); also `translation_method='unroller'` on `transpile` / `generate_preset_pass_manager` is gone.",
  "class_removal", "reference",
  targets=[T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller")],
  adapt="Before: `PassManager([Unroller(basis)])`\nAfter: `PassManager([UnrollCustomDefinitions(sel, basis_gates=basis), BasisTranslator(sel, target_basis=basis)])` (sel = SessionEquivalenceLibrary). Before: `transpile(qc, translation_method='unroller')`; After: `translation_method='translator'` (default).",
  refs=[note("remove-deprecated-unroller-4693330708c681e0.yaml"), note("deprecate-unroller-2081d35d6d83e7e9.yaml", "0.45")])

B("`BIPMapping` routing pass removed (deprecated 0.43); moved to the external `qiskit-bip-mapper` plugin.",
  "class_removal", "reference",
  targets=[T("qiskit.transpiler.passes.BIPMapping"), T("qiskit.transpiler.passes.routing.BIPMapping")],
  adapt="Install `qiskit-bip-mapper` and use the plugin through `transpile(..., routing_method='bip_mapper')`-style plugin selection, or switch routing method.",
  refs=[note("remove-deprecated-bip-mapper-e1206c8f905502dd.yaml", "0.45"), src("qiskit/transpiler/passes/routing/bip_mapping.py")])

B("`NoiseAdaptiveLayout` and `CrosstalkAdaptiveSchedule` passes removed (deprecated 0.46); the `noise_adaptive` layout plugin is gone.",
  "class_removal", "reference",
  targets=[T("qiskit.transpiler.passes.NoiseAdaptiveLayout"), T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")],
  adapt="Before: `NoiseAdaptiveLayout(backend_props)`\nAfter: `VF2Layout` / `VF2PostLayout` (noise-aware layout from backend properties); crosstalk scheduling has no replacement in 1.0.1 (use 0.46.x for a custom workflow).",
  refs=[note("remove-old-noise-passes-7e157023a04f5f16.yaml"), src("qiskit/transpiler/passes/layout/noise_adaptive_layout.py")])

B("`LinearFunctionsSynthesis` pass removed (deprecated 0.40); it was a thin wrapper around `HighLevelSynthesis`.",
  "class_removal", "reference",
  targets=[T("qiskit.transpiler.passes.LinearFunctionsSynthesis"), T("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis")],
  adapt="Before: `LinearFunctionsSynthesis()`\nAfter: `HighLevelSynthesis()` (the pass manager then runs the linear-function synthesis plugin).",
  refs=[note("rollup-removals-ce8326ea90c0ad99.yaml"), src("qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py")])

B("`qiskit.transpiler.synthesis` module removed (deprecated 0.46): `aqc` moved to `qiskit.synthesis.unitary.aqc`, `graysynth` -> `qiskit.synthesis.synth_cnot_phase_aam`, `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`.",
  None, "import",
  targets=[T("qiskit.transpiler.synthesis")],
  adapt="Before: `from qiskit.transpiler.synthesis import cnot_synth`\nAfter: `from qiskit.synthesis import synth_cnot_count_full_pmh`.",
  refs=[note("remove-transpiler-synthesis-3efbd076905ed141.yaml"), src("qiskit/transpiler/synthesis/__init__.py")])

B("Import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `...scheduling.rzx_templates` removed.",
  None, "import",
  targets=[T("qiskit.transpiler.passes.scheduling.calibration_creators"), T("qiskit.transpiler.passes.scheduling.rzx_templates")],
  adapt="Before: `from qiskit.transpiler.passes.scheduling.rzx_templates import rzx_templates`\nAfter: `from qiskit.transpiler.passes import rzx_templates, RZXCalibrationBuilder`.",
  refs=[note("rollup-removals-ce8326ea90c0ad99.yaml")])

B("`get_vf2_call_limit` removed (deprecated 0.25); use `get_vf2_limits`.",
  "method_removal", "reference",
  targets=[T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
  adapt="Before: `get_vf2_call_limit(...)`\nAfter: `get_vf2_limits(...)`.",
  refs=[note("deprecation-passmanager-0.25-95eb9b45b517370a.yaml"), src("qiskit/transpiler/preset_passmanagers/common.py")])

B("`Target.aquire_alignment` (misspelt) removed (deprecated 0.43); use `Target.acquire_alignment`.",
  "method_removal", "reference",
  targets=[T("qiskit.transpiler.Target", "aquire_alignment", True)],
  adapt="Before: `target.aquire_alignment(...)`\nAfter: `target.acquire_alignment(...)`.",
  refs=[note("deprecate_aquire_alignment-28f64480ed838328.yaml")])

B("`RZXCalibrationBuilder` no longer accepts `qubit_channel_mapping` (deprecated 0.39); pass a `Target` instead.",
  "optional_param_removal", "call",
  targets=[T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"),
           T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder", "__init__")],
  adapt="Before: `RZXCalibrationBuilder(instruction_schedule_map, qubit_channel_mapping)`\nAfter: `RZXCalibrationBuilder(target=backend.target)`.",
  refs=[note("remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml", "0.45"), src("qiskit/transpiler/passes/calibration/rzx_builder.py")])

B("`PassManager.append` and `PassManager.replace` no longer accept flow-controller keyword arguments (`condition=`, `do_while=`, the `**flow_controller_conditions` variadic) nor `max_iteration`.",
  "var_keyword_removal", "call",
  targets=[T("qiskit.transpiler.PassManager", "append", True), T("qiskit.transpiler.PassManager", "replace", True)],
  adapt="Before: `pm.append(task, condition=cond)`\nAfter: `pm.append(ConditionalController([task], condition=cond))` (build the controller explicitly; it is passed to `append` as one task).",
  refs=[note("upgrade-pass-manager-98aa64edde67b5bb.yaml"), note("add-passmanager-module-3ae30cff52cb83f1.yaml", "0.45"),
        src("qiskit/transpiler/passmanager.py")])

B("`PassManager.passes()` (list-of-dicts view of the pipeline) removed from `PassManager` and `StagedPassManager`.",
  "method_removal", "reference",
  targets=[T("qiskit.transpiler.PassManager", "passes", True), T("qiskit.transpiler.StagedPassManager", "passes", True)],
  adapt="Inspect the pass objects directly, or use the `PassManager` task list through its public API; the dict form cannot represent conditional branching.",
  refs=[note("upgrade-pass-manager-98aa64edde67b5bb.yaml")])


B("`qiskit.transpiler.fencedobjs` module removed (FencedObject, FencedPropertySet, FencedDAGCircuit; deprecated 0.46).",
  None, "import",
  targets=[T("qiskit.transpiler.fencedobjs")],
  adapt="Remove the wrapper; implement the no-mutation rule in the pass itself.",
  refs=[note("upgrade-pass-manager-98aa64edde67b5bb.yaml"), note("add-passmanager-module-3ae30cff52cb83f1.yaml", "0.45")])

B("Default `approximation_degree` of `generate_preset_pass_manager` changed from `None` (implicit approximation, not 1.0) to `1.0`, so circuits are no longer approximated implicitly.",
  "default_value_change", "call",
  targets=[T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
  adapt="Pass `approximation_degree=None` explicitly to keep the old approximating behaviour (or set the degree you want).",
  refs=[note("preset-pass-manager-approximation-degree-503198b1974adf79.yaml"), src("qiskit/transpiler/preset_passmanagers/__init__.py")],
  args={"omits": [{"name": "approximation_degree", "position": 14}]})

B("Preset pass managers no longer use `RemoveResetInZeroState`, so resets at the start of a circuit are kept.",
  None, "call",
  targets=[T("qiskit.compiler.transpile"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
  adapt="Circuits transpiled with 0.44 may have lost their initial resets; add or remove resets explicitly if output depends on it.",
  refs=[note("keep-initial-resets-a5f75cb16c8edb57.yaml", "0.45")],
  req="Behaviour change on every transpile call; no signature change to match on.")

B("Preset pass managers no longer insert barriers before final measurements in the output circuit.",
  None, "call",
  targets=[T("qiskit.compiler.transpile"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
  adapt="Add barriers explicitly where the output layout depends on them.",
  refs=[note("add-filter-op-nodes-aa024a0f1058e4b7.yaml")],
  req="Behaviour change on every transpile call; no signature change to match on.")

B("`convert_to_target` default changed: `add_delay` False -> True (delay instructions are now added).",
  "default_value_change", "call",
  targets=[T("qiskit.providers.backend_compat.convert_to_target")],
  adapt="Pass `add_delay=False` explicitly to keep the old behaviour.",
  refs=[note("Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"), src("qiskit/providers/backend_compat.py")],
  args={"omits": [{"name": "add_delay", "position": 4}]})

B("`convert_to_target` default changed: `filter_faulty` False -> True (faulty instructions are removed).",
  "default_value_change", "call",
  targets=[T("qiskit.providers.backend_compat.convert_to_target")],
  adapt="Pass `filter_faulty=False` explicitly to keep the old behaviour.",
  refs=[note("Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"), src("qiskit/providers/backend_compat.py")],
  args={"omits": [{"name": "filter_faulty", "position": 5}]})

B("`InstructionDurations.get` no longer accepts `Qubit` objects (or lists of them) for `qubits`; use integer indices (deprecated 0.33).",
  None, "call",
  targets=[T("qiskit.transpiler.InstructionDurations", "get")],
  adapt="Before: `durations.get('x', qubit)`\nAfter: `durations.get('x', circuit.find_bit(qubit).index)`.",
  refs=[note("remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", "0.45"), src("qiskit/transpiler/instruction_durations.py")])

B("`DAGCircuit.apply_operation_back` and `apply_operation_front` no longer accept `None` for `qargs`/`cargs`; pass `()`.",
  None, "call",
  targets=[T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", True),
           T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", True)],
  adapt="Before: `dag.apply_operation_back(op, None, None)`\nAfter: `dag.apply_operation_back(op, (), ())`.",
  refs=[note("remove-dag-none-be220777dc246803.yaml"), note("dag-deprecate-none-args-e6ef868148da275d.yaml", "0.45")])

B("`CouplingMap.subgraph` removed (deprecated 0.20); use `CouplingMap.reduce`.",
  "method_removal", "reference",
  targets=[T("qiskit.transpiler.CouplingMap", "subgraph", True)],
  adapt="Before: `cmap.subgraph(nodes)`\nAfter: `cmap.reduce(nodes)`.",
  refs=[note("removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", "0.45"), src("qiskit/transpiler/coupling.py")])

B("`TwoQubitBasisDecomposer` no longer accepts the `target=` keyword alias when called (deprecated 0.40); pass `unitary` positionally or as `unitary=`.",
  None, "call",
  targets=[T("qiskit.quantum_info.synthesis.two_qubit_decompose.TwoQubitBasisDecomposer", "__call__")],
  adapt="Before: `decomposer(target=u)`\nAfter: `decomposer(u)` or `decomposer(unitary=u)`.",
  refs=[note("rollup-removals-ce8326ea90c0ad99.yaml")],
  req="The `__call__` member is located only on receivers traced to the class; the decomposer is usually constructed locally. Confirm the 1.0.1 location of TwoQubitBasisDecomposer before relying on this pattern.")

B("`QCircuitImage` constructor no longer accepts `qregs`, `cregs`, `layout` and `global_phase` (deprecated 0.20).",
  "optional_param_removal", "call",
  targets=[T("qiskit.visualization.circuit.latex.QCircuitImage", "__init__")],
  adapt="Remove the keyword arguments; the register and layout information comes from the circuit.",
  refs=[note("removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", "0.45"), src("qiskit/visualization/circuit/latex.py")])

# ---------------------------------------------------------------- pulse
B("`qiskit.pulse.library.ParametricPulse` and its class hierarchy removed (deprecated 0.39); use `SymbolicPulse`.",
  "class_removal", "reference",
  targets=[T("qiskit.pulse.library.ParametricPulse"), T("qiskit.pulse.library.parametric_pulses.ParametricPulse")],
  adapt="Before: `class MyPulse(ParametricPulse)`\nAfter: `class MyPulse(SymbolicPulse)` (see SymbolicPulse docs). Gaussian/Drag/... keep their names as SymbolicPulse subclasses.",
  refs=[note("remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"), src("qiskit/pulse/library/parametric_pulses.py")])

B("`qiskit.pulse.instructions.Call` removed (deprecated 0.25); no alternative pulse instruction.",
  "class_removal", "reference",
  targets=[T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.instructions.call.Call")],
  adapt="Use a `pulse.call(schedule)` context instead.",
  refs=[note("deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"), src("qiskit/pulse/instructions/call.py")])

B("`ScheduleBlock.scoped_parameters` and `search_parameters` removed; use `ScheduleBlock.parameters` and walk `references`.",
  "method_removal", "reference",
  targets=[T("qiskit.pulse.ScheduleBlock", "scoped_parameters", True), T("qiskit.pulse.ScheduleBlock", "search_parameters", True),
           T("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters", True), T("qiskit.pulse.schedule.ScheduleBlock", "search_parameters", True)],
  adapt="Before: `block.scoped_parameters()`\nAfter: `block.parameters`; per-subroutine: iterate `block.references`.",
  refs=[note("remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"), src("qiskit/pulse/schedule.py")])

PULSE_BUILDER = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings",
                 "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]
B("Circuit/gate operations injected into the pulse builder context removed: `pulse.builder` functions "
  + ", ".join(PULSE_BUILDER) + " removed (deprecated 0.46).",
  "method_removal", "reference",
  targets=[T(f"qiskit.pulse.builder.{f}") for f in PULSE_BUILDER],
  adapt="Build the schedule in pulse terms, or schedule the circuit separately and `pulse.call(schedule)` it: `sched = schedule(qc, backend); with pulse.build(backend) as s: pulse.call(sched)`.",
  refs=[note("remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml")])

B("`pulse.builder.build` no longer accepts `default_transpiler_settings` or `default_circuit_scheduler_settings`.",
  "optional_param_removal", "call",
  targets=[T("qiskit.pulse.builder.build")],
  adapt="Remove the arguments; pass circuit-level settings to `transpile`/`schedule` instead.",
  refs=[note("remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml")])

B("`qiskit.pulse.library.discrete` module removed (deprecated 0.46); each pulse has a `SymbolicPulse` counterpart.",
  None, "import",
  targets=[T("qiskit.pulse.library.discrete")],
  adapt="Before: `from qiskit.pulse.library.discrete import gaussian`\nAfter: `from qiskit.pulse.library import Gaussian` (SymbolicPulse).",
  refs=[note("remove-discrete-pulse-library-d7aa098a528161df.yaml"), src("qiskit/pulse/library/__init__.py")])

CONVERTER_METHODS = {
    "InstructionToQobjConverter": ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency",
                                   "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"],
    "QobjToInstructionConverter": ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
                                   "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"],
}
B("Public per-instruction methods of `InstructionToQobjConverter` and `QobjToInstructionConverter` removed; the classes are called as functions.",
  "method_removal", "reference",
  targets=[T(f"qiskit.qobj.converters.pulse_instruction.{c}", m)
           for c, ms in CONVERTER_METHODS.items() for m in ms],
  adapt="Before: `InstructionToQobjConverter(...).convert_play(inst)`\nAfter: `InstructionToQobjConverter(...)(inst)` (single entry point).",
  refs=[note("remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"), src("qiskit/qobj/converters/pulse_instruction.py")])

B("`AlignmentKind.to_dict`, `AlignEquispaced.to_dict` and `AlignFunc.to_dict` removed (deprecated 0.21).",
  "method_removal", "reference",
  targets=[T("qiskit.pulse.transforms.AlignmentKind", "to_dict"), T("qiskit.pulse.transforms.AlignEquispaced", "to_dict"),
           T("qiskit.pulse.transforms.AlignFunc", "to_dict")],
  adapt="Serialize the alignment object with your own code; no replacement is provided.",
  refs=[note("removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "0.45"), src("qiskit/pulse/transforms/alignments.py")])

B("Visualization classes and functions removed from `qiskit.visualization.pulse` (deprecated 0.40): "
  "`SchedStyle`, `PulseStyle`, `EventsOutputChannels`, `WaveformDrawer`, `ScheduleDrawer`, `interp1d`, `step_wise`.",
  "class_removal", "reference",
  targets=[T("qiskit.visualization.pulse.qcstyle.SchedStyle"), T("qiskit.visualization.pulse.qcstyle.PulseStyle"),
           T("qiskit.visualization.pulse.matplotlib.EventsOutputChannels"), T("qiskit.visualization.pulse.matplotlib.WaveformDrawer"),
           T("qiskit.visualization.pulse.matplotlib.ScheduleDrawer"), T("qiskit.visualization.pulse.interpolation.interp1d"),
           T("qiskit.visualization.pulse.interpolation.step_wise")],
  adapt="Use `qiskit.visualization.pulse_drawer` / `pulse_v2` drawing API instead of the removed drawer classes.",
  refs=[note("remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"), src("qiskit/visualization/pulse/matplotlib.py")])

B("`qiskit.visualization.qcstyle` module removed (deprecated 0.39).",
  None, "import",
  targets=[T("qiskit.visualization.qcstyle")],
  adapt="Before: `from qiskit.visualization.qcstyle import DefaultStyle`\nAfter: `from qiskit.visualization.circuit.qcstyle import DefaultStyle`.",
  refs=[note("iqp-default-1.0-d9335e866ac8fdbc.yaml")])

B("`num_to_latex_ket` and `numbers_to_latex_terms` removed from `qiskit.visualization.state_visualization` (removed in 0.40 per note).",
  "method_removal", "reference",
  targets=[T("qiskit.visualization.state_visualization.num_to_latex_ket"),
           T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
  adapt="Use sympy `nsimplify` and `latex` for equivalent output.",
  refs=[note("fix_11143-d32a262538873a9d.yaml"), src("qiskit/visualization/state_visualization.py")])

STATE_PLOTS = ["plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"]
B("`rho` keyword argument removed from the state plotting functions (replaced by `state`, removed in 0.45).",
  "optional_param_removal", "call",
  targets=[T(f"qiskit.visualization.state_visualization.{f}") for f in STATE_PLOTS],
  adapt="Before: `plot_state_city(rho=state)`\nAfter: `plot_state_city(state)` (positional first argument).",
  refs=[note("remove_depreciated_0.15_code-ee5c7d343e310888.yaml", "0.45"), src("qiskit/visualization/state_visualization.py")])

B("`plot_histogram` no longer accepts `QuasiDistribution`, `ProbDistribution` or distribution dicts as `data` (deprecated 0.39).",
  None, "call",
  targets=[T("qiskit.visualization.plot_histogram")],
  adapt="Before: `plot_histogram(quasi_dist)`\nAfter: `plot_histogram(quasi_dist.nearest_probability_distribution().binary_probabilities())` or pass a counts dict.",
  refs=[note("remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml")],
  req="Argument-type change on every plot_histogram call; the call pattern cannot see the argument type.")

B("The default circuit drawing style changed to `\"iqp\"` (the old default is `\"clifford\"`, and `\"iqp\"` is the new `style=None` default).",
  "default_value_change", "call",
  targets=[T("qiskit.circuit.QuantumCircuit", "draw", True)],
  adapt="Pass `style=\"clifford\"` (or an explicit style) to keep the old look, e.g. `qc.draw('mpl', style='clifford')`.",
  refs=[note("change-mpl-default-55c19d84713f276c.yaml", "0.45"), note("iqp-default-1.0-d9335e866ac8fdbc.yaml"),
        src("qiskit/visualization/circuit/circuit_visualization.py", "1.0.1")],
  args={"omits": [{"name": "style", "position": 3}]})

# ---------------------------------------------------------------- execution, providers, primitives
B("`qiskit.execute` (`qiskit.execute_function.execute`) removed (deprecated 0.37 for its qobj arguments; the `qobj_id`/`qobj_header` keyword arguments were removed in 0.45).",
  "method_removal", "reference",
  targets=[T("qiskit.execute"), T("qiskit.execute_function.execute")],
  adapt="Before: `execute(qc, backend, shots=1024).result()`\nAfter: `backend.run(transpile(qc, backend), shots=1024).result()`.",
  refs=[note("remove-execute-699e9aca1662c174.yaml"), note("removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", "0.45"),
        src("qiskit/execute_function.py")])

FAKE_TOP = ["FakeJob", "FakeQobj", "FakeProviderFactory", "FakeProviderForBackendV2", "FakeProvider", "FakeQasmSimulator",
            "FakeBackendV2", "FakeBackend5QV2", "FakeMumbaiFractionalCX"]
KEEP_FAKE_1_0 = {"FakeBackend", "FakeQasmBackend", "FakePulseBackend", "FakeOpenPulse2Q", "FakeOpenPulse3Q", "Fake1Q",
                 "Fake5QV1", "Fake20QV1", "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1", "GenericBackendV2"}
import subprocess
_names = subprocess.run(["/usr/bin/python3", "-I", "work/scratch/listnames.py", sys.argv[2], "0.25.0",
                         "qiskit/providers/fake_provider/backends/__init__.py"],
                        capture_output=True, text=True, check=True).stdout.split()
FAKE_BACKEND_NAMES = sorted({n for n in _names if n.startswith("Fake") and "(" not in n and n not in KEEP_FAKE_1_0})
B("`qiskit.providers.fake_provider` classes removed (migrated to `qiskit-ibm-runtime`; `FakeProvider`, "
  "`FakeProviderForBackendV2`, `FakeProviderFactory`, `FakeQasmSimulator`, `FakeJob`, `FakeQobj`, `FakeBackendV2`, "
  "`FakeBackend5QV2`, `FakeMumbaiFractionalCX`, and every fake device backend in the `backends` package).",
  "class_removal", "reference",
  targets=[T(f"qiskit.providers.fake_provider.{n}") for n in FAKE_TOP + FAKE_BACKEND_NAMES],
  adapt="Before: `from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke`\nAfter: `pip install qiskit-ibm-runtime` and `from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke`; for generic test backends use `GenericBackendV2(num_qubits=5)`.",
  refs=[note("remove-fake-provider-and-backends-2fcf5256c772935f.yaml"), src("qiskit/providers/fake_provider/__init__.py")],
  req="Individual fake device backends are not all enumerated here (90 names in fake_provider/backends at 0.25.0); the repair must scan the client for every `Fake*` name imported from qiskit.providers.fake_provider.")

B("`ConfigurableFakeBackend` removed (deprecated 0.46); use a `FakeBackend` or `GenericBackendV2`.",
  "class_removal", "reference",
  targets=[T("qiskit.providers.fake_provider.ConfigurableFakeBackend"),
           T("qiskit.providers.fake_provider.utils.configurable_backend.ConfigurableFakeBackend")],
  adapt="Before: `ConfigurableFakeBackend(...)`\nAfter: `GenericBackendV2(num_qubits=...)` or a suitable `FakeBackend`.",
  refs=[note("remove-configfake-c009f3d28b4fa12b.yaml"), src("qiskit/providers/fake_provider/utils/configurable_backend.py")])

B("`PrimitiveJob.submit` and `PrimitiveJob.wait_for_final_state` removed (deprecated 0.46). At 0.25.0 PrimitiveJob derived from `JobV1`, which provided both; at 1.0.1 it derives from `BasePrimitiveJob`, which has neither.",
  "method_removal", "reference",
  targets=[T("qiskit.primitives.primitive_job.PrimitiveJob", "submit", True),
           T("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state", True)],
  adapt="Do not call `submit()`; the primitive runs on `run()`. Use `job.result()` (blocks until done) instead of `wait_for_final_state()`.",
  refs=[note("update-primitive-job-f5c9b31f68c3ec3d.yaml"), src("qiskit/primitives/primitive_job.py")])

B("`qiskit.qobj.Qobj` class removed (deprecated 0.33); use `QasmQobj` or `PulseQobj`.",
  "class_removal", "reference",
  targets=[T("qiskit.qobj.Qobj")],
  adapt="Before: `Qobj(...)`\nAfter: `QasmQobj(...)` or `PulseQobj(...)` depending on the payload.",
  refs=[note("remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", "0.45"), src("qiskit/qobj/__init__.py")])

B("`qiskit.qasm` legacy OpenQASM 2 parser module removed (deprecated 0.46); `qiskit.qasm2` is the replacement.",
  None, "import",
  targets=[T("qiskit.qasm")],
  adapt="Before: `from qiskit.qasm import Qasm` / `from qiskit import qasm`\nAfter: `from qiskit import qasm2` and `qasm2.loads(...)` / `qasm2.load(...)`.",
  refs=[note("remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"), src("qiskit/qasm/__init__.py")])

B("`qiskit.converters.ast_to_dag` removed (deprecated 0.46) together with the legacy parser AST.",
  "method_removal", "reference",
  targets=[T("qiskit.converters.ast_to_dag")],
  adapt="Use `qiskit.qasm2.loads` to get a `QuantumCircuit`, then `circuit_to_dag`.",
  refs=[note("remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"), src("qiskit/converters/ast_to_dag.py")])

B("Legacy execution utilities removed from `qiskit.utils`: `QuantumInstance` (class) and the modules `backend_utils`, `mitigation`, `measurement_error_mitigation`, `run_circuits` (deprecated 0.44).",
  "class_removal", "reference",
  targets=[T("qiskit.utils.QuantumInstance"), T("qiskit.utils.backend_utils"), T("qiskit.utils.mitigation"),
           T("qiskit.utils.measurement_error_mitigation"), T("qiskit.utils.run_circuits")],
  adapt="Use primitives: `from qiskit.primitives import Sampler, Estimator`.",
  refs=[note("remove-opflow-qi-utils-3debd943c65b17da.yaml"), "docs/migration_guides/qi_migration.rst (tag 1.0.1)"])

B("Circuit helper modules removed from `qiskit.utils` (deprecated 0.46): `arithmetic`, `circuit_utils`, `entangler_map`, `name_unnamed_args`.",
  None, "import",
  targets=[T("qiskit.utils.arithmetic"), T("qiskit.utils.circuit_utils"), T("qiskit.utils.entangler_map"), T("qiskit.utils.name_unnamed_args")],
  adapt="These helpers were used only by qiskit.algorithms/opflow; move any still needed utility into the client.",
  refs=[note("remove-algorithm-utils-707648b69af439dc.yaml")])

B("`qiskit.utils.validation` and `qiskit.utils.algorithm_globals` removed (deprecated 0.45); migrated to `qiskit_algorithms.utils`.",
  None, "import",
  targets=[T("qiskit.utils.validation"), T("qiskit.utils.algorithm_globals")],
  adapt="Before: `from qiskit.utils import algorithm_globals`\nAfter: `from qiskit_algorithms.utils import algorithm_globals` (package `qiskit-algorithms`).",
  refs=[note("remove-algorithm-utils-707648b69af439dc.yaml"), note("deprecate-algorithm-utils-6cdc5856015a7e65.yaml", "0.45")])


B("`qiskit.opflow` module removed (deprecated 0.44); see the Opflow migration guide.",
  None, "import",
  targets=[T("qiskit.opflow")],
  adapt="Migrate to `qiskit.quantum_info` operators and the primitives (`Estimator`); see docs/migration_guides/opflow_migration.rst at 1.0.1.",
  refs=[note("remove-opflow-qi-utils-3debd943c65b17da.yaml"), "docs/migration_guides/opflow_migration.rst (tag 1.0.1)"])

B("`qiskit.algorithms` module removed (deprecated 0.44); the algorithms moved to the standalone `qiskit-algorithms` package.",
  None, "import",
  targets=[T("qiskit.algorithms")],
  adapt="Before: `from qiskit.algorithms import VQE`\nAfter: `pip install qiskit-algorithms` and `from qiskit_algorithms import VQE`.",
  refs=[note("remove-qiskit-algorithms-a43541fe24b72208.yaml"), "docs/migration_guides/algorithms_migration.rst (tag 1.0.1)"])


# assign ids
out = []
for i, bc in enumerate(BCS):
    bc2 = {"Id": i}
    bc2.update({k: v for k, v in bc.items()})
    out.append(bc2)
json.dump({"breaking_changes": out}, open(OUT, "w"), indent=2)
print(len(out), "BCs written to", OUT)
