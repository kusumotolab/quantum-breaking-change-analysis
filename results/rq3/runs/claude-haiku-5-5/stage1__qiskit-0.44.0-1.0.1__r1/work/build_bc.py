"""Build bc_final_list.json for qiskit 0.44.0 -> 1.0.1 (Stage 1 mining).

Every entry below was checked against the library clone at upstream_old_tag
(0.25.0) and upstream_new_tag (1.0.1); see mining_notes.md for the evidence and
for the candidates that were dropped. Run with `python -I` (reads work files).
"""
import json
import re
import sys

WORK = sys.argv[1]
OUT = sys.argv[2]

RN = "releasenotes/notes/"
QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
PM = ["qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager"]
SPM = ["qiskit.transpiler.StagedPassManager", "qiskit.transpiler.passmanager.StagedPassManager"]
CMAP = ["qiskit.transpiler.CouplingMap", "qiskit.transpiler.coupling.CouplingMap"]
TGT = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
TRANSPILE = ["qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"]
GPM = ["qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]
PAULI = ["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.symplectic.pauli.Pauli"]
INSTR = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"]
BIT = ["qiskit.circuit.Bit", "qiskit.circuit.bit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit"]
REG = ["qiskit.circuit.Register", "qiskit.circuit.register.Register"]
QREG = ["qiskit.circuit.QuantumRegister", "qiskit.circuit.quantumregister.QuantumRegister"]
CREG = ["qiskit.circuit.ClassicalRegister", "qiskit.circuit.classicalregister.ClassicalRegister"]
SCHED = ["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"]
ITD = ["qiskit.transpiler.InstructionDurations", "qiskit.transpiler.instruction_durations.InstructionDurations"]
PBC = ["qiskit.providers.models.PulseBackendConfiguration",
       "qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"]
TO_QOBJ = ["qiskit.qobj.converters.InstructionToQobjConverter",
           "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"]
FROM_QOBJ = ["qiskit.qobj.converters.QobjToInstructionConverter",
             "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"]
CTO = ["qiskit.providers.convert_to_target", "qiskit.providers.backend_compat.convert_to_target"]
GATE = ["qiskit.circuit.Gate", "qiskit.circuit.gate.Gate"]
SUZUKI = ["qiskit.synthesis.SuzukiTrotter", "qiskit.synthesis.evolution.SuzukiTrotter"]
PRIM_JOB = ["qiskit.primitives.primitive_job.PrimitiveJob"]
PULSE_PARAM = ["qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses.ParametricPulse",
               "qiskit.pulse.ParametricPulse"]
PULSE_CALL = ["qiskit.pulse.instructions.Call", "qiskit.pulse.instructions.call.Call", "qiskit.pulse.Call"]
PLOT_STATE = ["qiskit.visualization.plot_state_hinton", "qiskit.visualization.plot_bloch_multivector",
              "qiskit.visualization.plot_state_city", "qiskit.visualization.plot_state_paulivec",
              "qiskit.visualization.plot_state_qsphere"]
DRAW = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.visualization.circuit_drawer"]


def tg(entries, member=None, unc=False):
    out = []
    for e in entries:
        d = {"fqn": e}
        if member is not None:
            d["member"] = member
            d["uncertain"] = bool(unc)
        out.append(d)
    return out


def mod(entries):
    return tg(entries)


def bc(desc, refs, bc_type, otype, targets=None, adapt="", flag=False, req="", argf=None):
    co = {"type": otype}
    if targets is not None:
        co["targets"] = targets
    if argf is not None:
        co["argFilters"] = argf
    return {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": req,
    }


# --- fake provider names removed between the tags (computed from the source) ---
def exported_names(path):
    src = open(path, encoding="utf-8").read()
    out = []
    for m in re.finditer(r"^from \.[\w.]+ import ([^\n(]+)$", src, re.M):
        out += [n.strip() for n in m.group(1).split(",") if n.strip() and n.strip() != "*"]
    return out


old_fake = set(exported_names(WORK + "/old_fake_init.txt")) | set(exported_names(WORK + "/old_backends_init.txt"))
new_fake = set(exported_names(WORK + "/new_fake_init.txt"))
fake_removed = sorted(old_fake - new_fake - {"ConfigurableFakeBackend"})
FAKE_TOP = [f"qiskit.providers.fake_provider.{n}" for n in fake_removed]
FAKE_MODS = ["qiskit.providers.fake_provider.backends", "qiskit.providers.fake_provider.fake_provider",
             "qiskit.providers.fake_provider.fake_backend_v2", "qiskit.providers.fake_provider.fake_job",
             "qiskit.providers.fake_provider.fake_qobj", "qiskit.providers.fake_provider.fake_qasm_simulator"]

BCS = []
add = BCS.append

# ---------------- packages, modules and top-level names removed ----------------
add(bc(
    "The `qiskit.algorithms` package is removed in 1.0 (deprecated in 0.45). Its primitive-based "
    "algorithms moved to the standalone `qiskit_algorithms` package. Any `import qiskit.algorithms...` "
    "fails at 1.0.1. Verified: `qiskit/algorithms/` has 161 files at 0.25.0 and none at 1.0.1.",
    [RN + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml (1.0.1)",
     RN + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml (0.45)",
     "git 0.25.0 vs 1.0.1: qiskit/algorithms/"],
    "alias_removal", "reference", mod(["qiskit.algorithms"]),
    "Before: `from qiskit.algorithms import X`. After: `from qiskit_algorithms import X` (standalone package "
    "named in the 1.0 note). Per-name import paths are not in this repository; confirm each name in qiskit_algorithms.",
    True, "The 1.0 note names the package but no per-class mapping. Stage 2 must confirm each import in qiskit_algorithms."))

add(bc(
    "The `qiskit.opflow` package is removed in 1.0 (deprecated in 0.44). `qiskit/opflow/` has 72 files at 0.25.0 and "
    "none at 1.0.1.",
    [RN + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0.1)", "git 0.25.0 vs 1.0.1: qiskit/opflow/",
     "docs/migration_guides/opflow_migration.rst at 0.25.0 (https://qisk.it/opflow_migration)"],
    "alias_removal", "reference", mod(["qiskit.opflow"]),
    "Opflow is replaced by `qiskit.primitives` (Sampler/Estimator) and `qiskit.quantum_info` (e.g. "
    "`PauliSumOp` -> `SparsePauliOp`, `OperatorBase` -> `BaseOperator`). Per-class mapping is in the migration guide.",
    True, "No single before/after: the mapping depends on the opflow classes used (see opflow_migration.rst)."))

add(bc(
    "`qiskit.extensions` is removed in 1.0 (pending deprecation in 0.45). Its objects moved to `qiskit.circuit.library` "
    "(DiagonalGate, Initialize, Isometry, UnitaryGate, UCGate and others). `SingleQubitUnitary`, `Snapshot` and "
    "`ExtensionError` are removed. `qiskit/extensions/` has 17 files at 0.25.0 and none at 1.0.1.",
    [RN + "1.0/remove-extensions-ce520ba419c93c58.yaml (1.0.1)", RN + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml (0.45)",
     "git 0.25.0 vs 1.0.1: qiskit/extensions/"],
    "alias_removal", "reference", mod(["qiskit.extensions"]),
    "Before: `from qiskit.extensions import UnitaryGate`. After: `from qiskit.circuit.library import UnitaryGate`. "
    "`SingleQubitUnitary` -> `UnitaryGate`; `Snapshot` -> Aer save instructions.",
    False, ""))

circuit_methods_removed = ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]
targets = []
for m in circuit_methods_removed:
    targets += tg(QC, m)
add(bc(
    "The circuit methods added by `qiskit.extensions` at 0.25.0 (`QuantumCircuit.snapshot`, `squ`, `diagonal`, "
    "`hamiltonian`, `isometry`, `iso`, `uc`, `ucrx`, `ucry`, `ucrz`) are removed in 1.0. At 0.25.0 each is attached "
    "with `QuantumCircuit.<name> = <name>` in `qiskit/extensions/`; none is defined in 1.0.1.",
    [RN + "1.0/remove-extensions-ce520ba419c93c58.yaml (1.0.1)", RN + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml (0.45)",
     "git grep 'QuantumCircuit.<name> =' 0.25.0 -- qiskit/extensions"],
    "method_removal", "call", targets,
    "Append the instruction directly, e.g. `qc.append(DiagonalGate(...), qargs)` instead of `qc.diagonal(...)`; "
    "`snapshot` -> Qiskit Aer save instructions. The exact instruction per method is not written out in the sources.",
    True, "The notes say 'append the appropriate instruction' but do not map each method to its class; check per method."))

dup = ["cnot", "toffoli", "fredkin", "mct", "i"]
rep = {"cnot": "cx", "toffoli": "ccx", "fredkin": "cswap", "mct": "mcx", "i": "id"}
targets = []
for m in dup:
    targets += tg(QC, m)
add(bc(
    "Duplicate `QuantumCircuit` gate methods are removed in 1.0 (deprecated in 0.45): `cnot`, `toffoli`, `fredkin`, "
    "`mct`, `i`. The 0.25.0 `QuantumCircuit` defines all five; 1.0.1 defines none of them.",
    [RN + "1.0/remove-extensions-ce520ba419c93c58.yaml (1.0.1, rollup)", RN + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml (0.45)",
     "git grep 'def cnot(' 0.25.0 -- qiskit/circuit/quantumcircuit.py"],
    "method_removal", "call", targets,
    "Before: `qc.cnot(0, 1)`; `qc.toffoli(0, 1, 2)`; `qc.fredkin(0, 1, 2)`; `qc.mct([0, 1], 2)`; `qc.i(0)`. "
    "After: `qc.cx(0, 1)`; `qc.ccx(0, 1, 2)`; `qc.cswap(0, 1, 2)`; `qc.mcx([0, 1], 2)`; `qc.id(0)`.",
    False, ""))

add(bc(
    "`QuantumCircuit.bind_parameters` is removed in 1.0 (deprecated in 0.45). `assign_parameters` is the drop-in "
    "replacement with the same defaults. Verified: `def bind_parameters` in quantumcircuit.py at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/remove-bind-parameters-13da38072c28a881.yaml (1.0.1)", RN + "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml (0.45)"],
    "method_removal", "call", tg(QC, "bind_parameters"),
    "Before: `qc.bind_parameters(values)`. After: `qc.assign_parameters(values)`.", False, ""))

add(bc(
    "`QuantumCircuit.qasm()` is removed in 1.0 (deprecated in 0.46). OpenQASM 2 export is `qiskit.qasm2.dump` / "
    "`qasm2.dumps`. Verified: `def qasm` in quantumcircuit.py at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0.1)", RN + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml (1.0.1)",
     RN + "0.45/qasm2-new-api-4e1e4803d6a5a175.yaml (0.45)"],
    "method_removal", "call", tg(QC, "qasm"),
    "Before: `qc.qasm()`. After: `from qiskit import qasm2`; `qasm2.dumps(qc)`.", False, ""))

add(bc(
    "`Instruction.qasm` is removed in 1.0 (deprecated in 0.45). Export a circuit that contains the instruction with "
    "`qiskit.qasm2.dumps`. Verified: `def qasm` in circuit/instruction.py at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml (1.0.1)"],
    "method_removal", "call", tg(INSTR, "qasm", unc=True),
    "Before: `inst.qasm()`. After: build a `QuantumCircuit` containing `inst` and call `qasm2.dumps(qc)`.",
    True, "The sources give no per-instruction replacement; the sample above is the generic route from the note."))

add(bc(
    "`QuantumRegister.qasm()` and `ClassicalRegister.qasm()` are removed in 1.0 (they were internal to the legacy "
    "OpenQASM 2 exporter). Verified: `def qasm` in quantumregister.py and classicalregister.py at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.1, upgrade_qasm)"],
    "method_removal", "call", tg(QREG, "qasm") + tg(CREG, "qasm"),
    "No replacement for register-level output; export the whole circuit with `qasm2.dumps(qc)`.",
    True, "Sources say there is no replacement per register; the whole-circuit route is the only one named."))

add(bc(
    "`QuantumCircuit.header` and `QuantumCircuit.extension_lib` (class data attributes holding the OpenQASM 2 header and "
    "qelib1 include) are removed in 1.0 (deprecated in 0.45). Verified: class attributes at 0.25.0 "
    "(quantumcircuit.py:217-218); absent at 1.0.1.",
    [RN + "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml (1.0.1)", RN + "0.45/qasm2-new-api-4e1e4803d6a5a175.yaml (0.45)"],
    "field_removal", "read", tg(QC, "header") + tg(QC, "extension_lib"),
    "No alternative is provided; these were internal details of the OpenQASM 2 exporter. Remove the reads.",
    True, "The notes say no alternative exists; the fix depends on why the client read these attributes."))

add(bc(
    "`Bit.register` and `Bit.index` are removed in 1.0 (deprecated in 0.25). Qubits and clbits no longer carry their "
    "register or index; the position comes from the circuit. Verified: both `@property` definitions in circuit/bit.py "
    "at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/fixes_10744-83e5f33f5db74a22.yaml (1.0.1, upgrade_circuits)"],
    "field_removal", "read", tg(BIT, "register", unc=True) + tg(BIT, "index", unc=True),
    "Before: `q.index`, `q.register`. After: `loc = qc.find_bit(q)`; `loc.index`, `loc.registers` (BitLocations fields, verified).",
    True, "`register` and `index` are generic names, so their patterns carry no '?'. Qubits taken from `qc.qubits` are not traced "
          "by the locator; `.index` / `.register` on such qubits are only found where the receiver is traced to Bit/Qubit."))

add(bc(
    "`Register.name_format` is removed in 1.0 (deprecated in 0.40). Register names are no longer restricted by a regex. "
    "Verified: `name_format = _NameFormat()` at 0.25.0 (register.py:56); the name is absent at 1.0.1.",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.1, upgrade_circuits)"],
    "field_removal", "read", tg(REG, "name_format"),
    "No replacement. The old regex was `[a-z][a-zA-Z0-9_]*`; register names are no longer checked against it.",
    True, "No replacement is needed by the sources; whether the client depends on the name check must be judged in Stage 2."))

add(bc(
    "Setting `QuantumCircuit.metadata` to `None` is no longer allowed in 1.0 (deprecated in 0.43); the setter raises "
    "`TypeError` for anything that is not a dict. At 0.25.0 `None` was accepted with a warning and turned into `{}`. "
    "Verified: the 1.0.1 setter at quantumcircuit.py:469-473.",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.1, upgrade_circuits)"],
    None, "write", tg(QC, "metadata"),
    "Before: `qc.metadata = None`. After: `qc.metadata = {}`.", False, ""))

add(bc(
    "`qiskit.execute` (and `qiskit.execute_function.execute`) is removed in 1.0 (deprecated in 0.46). Verified: "
    "`def execute(` in qiskit/execute_function.py at 0.25.0; no `execute` in the 1.0.1 top-level `qiskit/__init__.py`.",
    [RN + "1.0/remove-execute-699e9aca1662c174.yaml (1.0.1)"],
    "method_removal", "reference", tg(["qiskit.execute", "qiskit.execute_function.execute"]),
    "Before: `job = execute(circuit, backend)`. After: `from qiskit import transpile`; `new_circuit = transpile(circuit, backend)`; "
    "`job = backend.run(new_circuit)`. Or `from qiskit.primitives import BackendSampler`; `sampler = BackendSampler(backend)`; "
    "`job = sampler.run(circuit)`.",
    False, ""))

add(bc(
    "`qiskit.BasicAer` and the `qiskit.providers.basicaer` package are removed in 1.0 (deprecated in 0.46). The new "
    "`qiskit.providers.basic_provider` has no global instance. Verified: `from qiskit.providers.basicaer import BasicAer` "
    "in 0.25.0 `qiskit/__init__.py`; `basicaer/` has 8 files at 0.25.0 and none at 1.0.1.",
    [RN + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml (1.0.1)", "git 0.25.0 vs 1.0.1: qiskit/providers/basicaer/"],
    "alias_removal", "reference", tg(["qiskit.BasicAer", "qiskit.providers.basicaer"]),
    "Statevector: `BasicAer.get_backend('statevector_simulator')` -> `Statevector(qc)`. Unitary: -> `Operator(qc).data`. "
    "QASM: `from qiskit.providers.basic_provider import BasicProvider`; `BasicProvider().get_backend('basic_simulator')`, "
    "or `BasicSimulator()` directly. (Examples from the 1.0 note.)",
    False, ""))

add(bc(
    "`qiskit.Aer` and the `qiskit.providers.aer` import path are removed in 1.0 (deprecated in 0.46). At 0.25.0 "
    "`qiskit/__init__.py` defines `Aer = AerWrapper()` and a namespace hook for `qiskit.providers.aer`. Packages that "
    "extended the `qiskit` and `qiskit.providers` namespaces are no longer supported (0.44 deprecation, 1.0 removal).",
    [RN + "1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (1.0.1)", RN + "1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml (1.0.1)"],
    "alias_removal", "reference", tg(["qiskit.Aer", "qiskit.providers.aer"]),
    "Before: `from qiskit import Aer` / `from qiskit.providers.aer import ...`. After: `from qiskit_aer import Aer` (drop-in).",
    False, ""))

add(bc(
    "`qiskit.IBMQ` and the `qiskit.providers.ibmq` import path are removed in 1.0 (deprecated in 0.40). The alias "
    "redirected to qiskit-ibmq-provider, which is retired. At 0.25.0 `qiskit/__init__.py` defines `IBMQ = IBMQWrapper()`.",
    [RN + "1.0/remove-ibmq-4bb57a04991da9af.yaml (1.0.1)"],
    "alias_removal", "reference", tg(["qiskit.IBMQ", "qiskit.providers.ibmq"]),
    "Use the `qiskit-ibm-provider` package (own namespace). The note links its migration guide, which was not read in this pass.",
    True, "No code-level mapping in this repository; the migration guide is external."))

add(bc(
    "`qiskit.__qiskit_version__` is removed in 1.0 (deprecated in 0.44). `qiskit.__version__` remains. Verified: "
    "`__qiskit_version__ = QiskitVersion()` in 0.25.0 `qiskit/__init__.py`; absent at 1.0.1.",
    [RN + "1.0/__qiskit_version__11305-bcf134513641462b.yaml (1.0.1)", RN + "0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml (0.45)"],
    "alias_removal", "reference", tg(["qiskit.__qiskit_version__"]),
    "Before: `qiskit.__qiskit_version__`. After: `qiskit.__version__`.", False, ""))

add(bc(
    "`qiskit.test` is no longer a public module in 1.0 (it included the `qiskit.test.mock` path, deprecated in 0.37 and "
    "removed in 1.0). Verified: `qiskit/test/` has 56 files at 0.25.0 and none at 1.0.1.",
    [RN + "1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml (1.0.1)", RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.1)",
     RN + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml (1.0.1)"],
    "alias_removal", "reference", mod(["qiskit.test"]),
    "No alternative is provided; the module was internal to Qiskit's tests. Move the needed helpers into the client's own test harness.",
    True, "The sources give no replacement; the fix depends on what the client used from qiskit.test."))

add(bc(
    "The `qiskit.tools` package is removed in 1.0 (deprecated in 0.46), except `parallel_map`, now in `qiskit.utils`. "
    "Removed: `qiskit.tools.visualization`, `qiskit.tools.events`, `qiskit.tools.jupyter`, `qiskit.tools.monitor`. "
    "Verified: `qiskit/tools/` has 21 files at 0.25.0 and none at 1.0.1.",
    [RN + "1.0/remove-tools-2d13fc5ec1f45336.yaml (1.0.1)", RN + "1.0/remove-ibmq-4bb57a04991da9af.yaml (1.0.1)"],
    "alias_removal", "reference", mod(["qiskit.tools"]),
    "Before: `from qiskit.tools import parallel_map`. After: `from qiskit.utils import parallel_map`. "
    "`qiskit.tools.visualization` -> `qiskit.visualization`. Jupyter/monitor -> `qiskit_ibm_provider.jupyter`.",
    True, "The jupyter and monitor modules have no in-tree replacement; events -> tqdm (per note). Confirm per use."))

add(bc(
    "`qiskit.visualization.qcstyle` is removed in 1.0 (deprecated in 0.39). Use `qiskit.visualization.circuit.qcstyle`. "
    "Verified: `qiskit/visualization/qcstyle.py` at 0.25.0, absent at 1.0.1; the new path exists.",
    [RN + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (1.0.1)"],
    "alias_removal", "reference", mod(["qiskit.visualization.qcstyle"]),
    "Before: `from qiskit.visualization.qcstyle import ...`. After: `from qiskit.visualization.circuit.qcstyle import ...`.",
    False, ""))

add(bc(
    "The `qiskit.visualization.pulse` package and its classes (`SchedStyle`, `PulseStyle`, the matplotlib drawers, "
    "`interpolation`) are removed in 1.0 (deprecated in 0.40). Use `qiskit.visualization.pulse_drawer`. "
    "Verified: `qiskit/visualization/pulse/` has 4 files at 0.25.0 and none at 1.0.1.",
    [RN + "1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml (1.0.1)"],
    "alias_removal", "reference", mod(["qiskit.visualization.pulse"]),
    "Before: `from qiskit.visualization.pulse import ...` (e.g. `SchedStyle`). After: `from qiskit.visualization import pulse_drawer`.",
    False, ""))

add(bc(
    "The `qiskit.providers.fake_provider` package loses its legacy fake backends and provider classes in 1.0 "
    "(deprecated in 0.46). Removed names include `FakeProvider`, `FakeProviderForBackendV2`, `FakeProviderFactory`, "
    "`FakeQasmSimulator`, `FakeJob`, `FakeQobj`, `FakeBackendV2`, `FakeBackend5QV2`, `FakeBackendSimple`, "
    "`FakeMumbaiFractionalCX` and every fake backend that 0.25.0 exported (`FakeAlmaden`, `FakeManila`, `FakeSherbrooke`, ...). "
    "Removed modules: fake_provider.py, fake_backend_v2.py, fake_job.py, fake_qobj.py, fake_qasm_simulator.py, backends/. "
    "The full name list was computed from the `from ... import` lines at both tags (work/build_bc.py). "
    "`FakeBackend`, `FakeQasmBackend`, `FakePulseBackend`, `FakeOpenPulse2Q/3Q`, `Fake1Q` and the `Fake*V1` backends remain.",
    [RN + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml (1.0.1)",
     "git ls-tree 0.25.0 vs 1.0.1: qiskit/providers/fake_provider/"],
    "class_removal", "reference", tg(FAKE_TOP) + mod(FAKE_MODS),
    "Migrate to `qiskit_ibm_runtime.fake_provider` (same names) per the note: `pip install qiskit-ibm-runtime`, then "
    "`from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke`. `FakeBackend5QV2` -> "
    "`from qiskit.providers.fake_provider import GenericBackendV2`; `backend = GenericBackendV2(num_qubits=5)` "
    "(generic properties; results differ).",
    False, ""))

add(bc(
    "`ConfigurableFakeBackend` is removed in 1.0 (deprecated in 0.46). Verified: exported from `fake_provider/__init__.py` "
    "at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/remove-configfake-c009f3d28b4fa12b.yaml (1.0.1)"],
    "class_removal", "reference", tg(["qiskit.providers.fake_provider.ConfigurableFakeBackend"]),
    "The note says 'a suitable FakeBackend can be used'; it gives no mapping, so no Before/After is written.",
    True, "The replacement is not specified in the sources. Stage 2 must choose per client use."))

add(bc(
    "The legacy OpenQASM 2 parser `qiskit.qasm` (python modules: `Qasm`, `QasmParser`, nodes) is removed in 1.0 "
    "(deprecated in 0.46). Only data files remain under `qiskit/qasm/libs`. Verified: 38 files at 0.25.0, 3 data "
    "files at 1.0.1.",
    [RN + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0.1)"],
    "alias_removal", "reference", mod(["qiskit.qasm"]),
    "The OpenQASM 2 parser is `qiskit.qasm2`: `qiskit.qasm2.load` / `loads` (verified exported at 1.0.1).",
    True, "The note names qiskit.qasm2 as the superseding module but gives no per-call mapping for the legacy Qasm class."))

add(bc(
    "`qiskit.converters.ast_to_dag` is removed in 1.0 (deprecated in 0.46). It converted the legacy parser's AST to a "
    "`DAGCircuit`. Verified: exported from `qiskit/converters/__init__.py` at 0.25.0; absent at 1.0.1.",
    [RN + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (1.0.1)"],
    "method_removal", "reference", tg(["qiskit.converters.ast_to_dag", "qiskit.converters.ast_to_dag.ast_to_dag"]),
    "Before: `dag = ast_to_dag(ast)`. After: `qc = QuantumCircuit.from_qasm_str(text)`; `dag = circuit_to_dag(qc)`.",
    False, ""))

add(bc(
    "The `qiskit.transpiler.synthesis` package is removed in 1.0 (deprecated in 0.46). Moves: `synthesis.aqc` -> "
    "`qiskit.synthesis.unitary.aqc`; `AQCSynthesisPlugin` -> `qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin`; "
    "`graysynth` -> `qiskit.synthesis.synth_cnot_phase_aam`; `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`. "
    "Verified: 15 files at 0.25.0, none at 1.0.1; the new functions exist at 1.0.1.",
    [RN + "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml (1.0.1)"],
    "alias_removal", "reference", mod(["qiskit.transpiler.synthesis"]),
    "Before: `from qiskit.transpiler.synthesis import cnot_synth`. After: `from qiskit.synthesis import synth_cnot_count_full_pmh`.",
    False, ""))

add(bc(
    "`qiskit.circuit.qpy_serialization` is removed in 1.0 (deprecated in 0.40). Use `qiskit.qpy`. Verified: "
    "`qiskit/circuit/qpy_serialization.py` at 0.25.0, absent at 1.0.1.",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.1, upgrade_qpy)"],
    "alias_removal", "reference", mod(["qiskit.circuit.qpy_serialization"]),
    "Before: `from qiskit.circuit.qpy_serialization import dump`. After: `from qiskit.qpy import dump`.", False, ""))

add(bc(
    "`qiskit.scheduler.utils` is removed in 1.0 (deprecated in 0.20). Its functions moved to `qiskit.pulse.utils` and "
    "`qiskit.pulse.macros`. Verified: `qiskit/scheduler/utils.py` at 0.25.0, absent at 1.0.1.",
    [RN + "0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml (0.45)",
     RN + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml (0.45)"],
    "alias_removal", "reference", mod(["qiskit.scheduler.utils"]),
    "Before: `from qiskit.scheduler.utils import measure_all`. After: `from qiskit.pulse.macros import measure_all`; "
    "`format_meas_map` -> `qiskit.pulse.utils.format_meas_map`.", False, ""))

add(bc(
    "Importing from `qiskit.quantum_info.operators.pauli` is no longer allowed (the 0.45 note: it was deprecated in 0.21). "
    "Import from `qiskit.quantum_info`. Verified: `qiskit/quantum_info/operators/pauli.py` at 0.25.0, absent at 1.0.1.",
    [RN + "0.45/remove_8070-09b64e3a2aca1c2d.yaml (0.45)"],
    "alias_removal", "reference", mod(["qiskit.quantum_info.operators.pauli"]),
    "Before: `from qiskit.quantum_info.operators.pauli import Pauli`. After: `from qiskit.quantum_info import Pauli`.",
    False, ""))

add(bc(
    "`qiskit.utils.algorithm_globals` and the `qiskit.utils.validation`, `arithmetic`, `circuit_utils`, `entangler_map` and "
    "`name_unnamed_args` modules are removed in 1.0 (deprecated in 0.45/0.46). `algorithm_globals` and `validation` moved "
    "to `qiskit_algorithms.utils`. Verified: each module at 0.25.0; none at 1.0.1.",
    [RN + "1.0/remove-algorithm-utils-707648b69af439dc.yaml (1.0.1)", RN + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml (0.45)"],
    "alias_removal", "reference",
    mod(["qiskit.utils.algorithm_globals", "qiskit.utils.validation", "qiskit.utils.arithmetic",
         "qiskit.utils.circuit_utils", "qiskit.utils.entangler_map", "qiskit.utils.name_unnamed_args"]),
    "`algorithm_globals`, `validation`: `from qiskit_algorithms.utils import algorithm_globals` (per the note). "
    "The other four have no replacement in the sources.",
    True, "No replacement is named for arithmetic, circuit_utils, entangler_map and name_unnamed_args."))

add(bc(
    "`qiskit.utils.QuantumInstance` is removed in 1.0 (deprecated in 0.44). It combined transpile and execute; primitives "
    "(Sampler/Estimator) and the transpiler replace it. Verified: `class QuantumInstance` in utils/quantum_instance.py at "
    "0.25.0; the module is absent at 1.0.1.",
    [RN + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0.1)",
     "docs/migration_guides/qi_migration.rst at 0.25.0 (https://qisk.it/qi_migration)"],
    "class_removal", "reference", tg(["qiskit.utils.QuantumInstance", "qiskit.utils.quantum_instance.QuantumInstance"]),
    "The QI migration guide maps the uses: `execute` -> `Sampler`/`Estimator` primitives (backend variants in "
    "qiskit_aer / qiskit_ibm_runtime); transpile -> `qiskit.transpiler`.",
    True, "The mapping depends on how the client used QuantumInstance; the guide is in the 0.25.0 tree only."))

add(bc(
    "The execution helper modules `qiskit.utils.backend_utils`, `qiskit.utils.mitigation`, "
    "`qiskit.utils.measurement_error_mitigation` and `qiskit.utils.run_circuits` are removed in 1.0 (deprecated in 0.44). "
    "Verified: each at 0.25.0; none at 1.0.1.",
    [RN + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml (1.0.1)"],
    "alias_removal", "reference",
    mod(["qiskit.utils.backend_utils", "qiskit.utils.mitigation", "qiskit.utils.measurement_error_mitigation",
         "qiskit.utils.run_circuits"]),
    "Use primitives for execution; see the QI migration guide for measurement-error mitigation.",
    True, "No per-module mapping in the sources."))

add(bc(
    "The `FencedObject`, `FencedPropertySet`, `FencedDAGCircuit`, `RunningPassManager` and `FlowController` classes of "
    "the old transpiler pass manager are removed in 1.0 (deprecated in 0.46). Verified: defined in "
    "transpiler/fencedobjs.py and transpiler/runningpassmanager.py at 0.25.0; both modules absent at 1.0.1.",
    [RN + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.1)"],
    "class_removal", "reference",
    tg(["qiskit.transpiler.fencedobjs.FencedObject", "qiskit.transpiler.fencedobjs.FencedPropertySet",
        "qiskit.transpiler.fencedobjs.FencedDAGCircuit", "qiskit.transpiler.runningpassmanager.RunningPassManager",
        "qiskit.transpiler.runningpassmanager.FlowController"]),
    "Subclassing `RunningPassManager` is no longer recommended; build the pipeline with `PassManager` and explicit "
    "controllers (`qiskit.passmanager`). No code mapping for the fenced classes.",
    True, "The sources give no per-class replacement for the fenced classes or FlowController."))

# ---------------- transpiler passes ----------------
add(bc(
    "The `Unroller` transpiler pass is removed in 1.0 (deprecated in 0.45). Use `BasisTranslator` with "
    "`UnrollCustomDefinitions`. Verified: `class Unroller` in transpiler/passes/basis/unroller.py at 0.25.0; absent at 1.0.1.",
    [RN + "1.0/remove-deprecated-unroller-4693330708c681e0.yaml (1.0.1)", RN + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml (0.45)"],
    "class_removal", "reference",
    tg(["qiskit.transpiler.passes.Unroller", "qiskit.transpiler.passes.basis.Unroller",
        "qiskit.transpiler.passes.basis.unroller.Unroller"]),
    "Before: `pm = PassManager(Unroller(basis_gates))`. After: `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib`; "
    "`pm = PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])`. "
    "(Example from the 1.0 note; the note's list is missing a comma, so write it with commas.)",
    False, ""))

add(bc(
    "The `NoiseAdaptiveLayout` transpiler pass is removed in 1.0 (deprecated in 0.46), with the `layout_method` plugin "
    "`\"noise_adaptive\"`. Verified: class at 0.25.0 (layout/noise_adaptive_layout.py); absent at 1.0.1; no "
    "`noise_adaptive` branch in the 1.0.1 preset pass managers.",
    [RN + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml (1.0.1)"],
    "class_removal", "reference",
    tg(["qiskit.transpiler.passes.NoiseAdaptiveLayout", "qiskit.transpiler.passes.layout.NoiseAdaptiveLayout"]),
    "The note says `VF2Layout` and `VF2PostLayout` supersede it (they set a layout from the backend's noise data). "
    "No code is given.",
    True, "No Before/After is given; the fix depends on the layout the client needed."))

add(bc(
    "The `BIPMapping` routing pass is removed in 1.0 (deprecated in 0.43). It moved to the external plugin package "
    "`qiskit-bip-mapper` (CPLEX dependency). Verified: transpiler/passes/routing/bip_mapping.py at 0.25.0; absent at 1.0.1.",
    [RN + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml (0.45)"],
    "class_removal", "reference", tg(["qiskit.transpiler.passes.BIPMapping", "qiskit.transpiler.passes.routing.BIPMapping"]),
    "Install `qiskit-bip-mapper` (https://github.com/qiskit-community/qiskit-bip-mapper). The plugin name and how to select "
    "it are not in this repository's sources.",
    True, "The plugin's selection syntax is external and was not read in this pass."))

add(bc(
    "The `CrosstalkAdaptiveSchedule` transpiler pass is removed in 1.0 (deprecated in 0.46). It depended on custom "
    "crosstalk properties that no backend set. Verified: class at 0.25.0 (optimization/crosstalk_adaptive_schedule.py); "
    "absent at 1.0.1.",
    [RN + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml (1.0.1)"],
    "class_removal", "reference",
    tg(["qiskit.transpiler.passes.CrosstalkAdaptiveSchedule", "qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule"]),
    "The note says use Qiskit 0.46.x if the pass is needed. No replacement.",
    True, "No replacement in 1.0; the pass cannot be used on any backend that does not set crosstalk properties."))

add(bc(
    "`LinearFunctionsSynthesis` is removed in 1.0 (deprecated in 0.40). It was a thin wrapper around `HighLevelSynthesis`. "
    "Verified: `class LinearFunctionsSynthesis` at 0.25.0; no class of that name at 1.0.1.",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.1)"],
    "class_removal", "reference",
    tg(["qiskit.transpiler.passes.LinearFunctionsSynthesis", "qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"]),
    "Use `HighLevelSynthesis` (named in the note). The constructor arguments of the replacement were not compared here.",
    True, "The note names the replacement but no argument mapping was checked."))

add(bc(
    "`CXDirection` is removed in 1.0 (deprecated in 0.21). `GateDirection` is the replacement. Verified: `class CXDirection(GateDirection)` "
    "with `__init__(self, coupling_map)` at 0.25.0; `GateDirection.__init__(self, coupling_map, target=None)` at 1.0.1.",
    [RN + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45)"],
    "class_removal", "reference", tg(["qiskit.transpiler.passes.CXDirection", "qiskit.transpiler.passes.utils.CXDirection",
                                      "qiskit.transpiler.passes.utils.cx_direction.CXDirection"]),
    "Before: `CXDirection(coupling_map)`. After: `GateDirection(coupling_map)` (same first argument; `target=` is new).",
    False, ""))

add(bc(
    "`CheckCXDirection` is removed in 1.0 (deprecated in 0.21). Use `CheckGateDirection`. Verified: `class CheckCXDirection` "
    "at 0.25.0; `CheckGateDirection.__init__(self, coupling_map, target=None)` at 1.0.1 has no default for `coupling_map`.",
    [RN + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45)"],
    "class_removal", "reference", tg(["qiskit.transpiler.passes.CheckCXDirection", "qiskit.transpiler.passes.utils.CheckCXDirection",
                                      "qiskit.transpiler.passes.utils.check_cx_direction.CheckCXDirection"]),
    "Before: `CheckCXDirection(coupling_map)`. After: `CheckGateDirection(coupling_map)`. A call with no arguments "
    "(`CheckCXDirection()`) no longer works because `coupling_map` is required.",
    True, "Check call sites that omit coupling_map."))

add(bc(
    "The `scheduling.calibration_creators` and `scheduling.rzx_templates` import paths are removed in 1.0. The modules existed at 0.25.0 (transpiler/passes/scheduling/calibration_creators.py and rzx_templates.py) and "
    "are absent at 1.0.1. The names moved to `qiskit.transpiler.passes`.",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.1, upgrade_transpiler)"],
    "alias_removal", "reference",
    mod(["qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates"]),
    "Before: `from qiskit.transpiler.passes.scheduling.rzx_templates import rzx_templates`. After: `from qiskit.transpiler.passes import rzx_templates` "
    "(likewise `RZXCalibrationBuilder`, `RZXCalibrationBuilderNoEcho`).",
    False, ""))

add(bc(
    "The `PassManager.passes` and `StagedPassManager.passes` properties (a list of dicts describing the passes) are removed "
    "in 1.0. Verified: defined in transpiler/passmanager.py at 0.25.0 (lines 322 and 526); absent at 1.0.1.",
    [RN + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.1)"],
    "field_removal", "read", tg(PM, "passes") + tg(SPM, "passes"),
    "Before: `pm.passes`. After: `pm.to_flow_controller().tasks` (tuple of the linearised tasks; verified `to_flow_controller` at 1.0.1).",
    False, ""))

add(bc(
    "`PassManager.append` and `PassManager.replace` no longer accept `max_iteration` in 1.0. The constructor keeps it. "
    "Verified: the 0.25.0 `append(self, passes, max_iteration=None, **flow_controller_conditions)` and `replace(..., max_iteration=None)`; "
    "the 1.0.1 signatures have no `max_iteration`.",
    [RN + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.1)"],
    "optional_param_removal", "call", tg(PM, "append") + tg(PM, "replace"),
    "Before: `pm.append(p, max_iteration=5)`. After: `PassManager(p, max_iteration=5)` (the constructor still takes it). "
    "The note does not mention this mapping; it is read from the 1.0.1 signature.",
    True, "Mapping from the constructor is read from the source, not from a migration note; confirm the client's use."))

add(bc(
    "`PassManager.append` no longer takes the flow-controller keyword arguments (`condition=`, `do_while=`, the "
    "`**flow_controller_conditions` parameter) in 1.0 (deprecated in 0.45). Flow controllers are instantiated and passed in. "
    "Verified: `**flow_controller_conditions: Any` at 0.25.0 (transpiler/passmanager.py:52-57); absent at 1.0.1.",
    [RN + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.1)", RN + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml (0.45)"],
    "var_keyword_removal", "call", tg(PM, "append"),
    "Before: `pm.append(p, condition=cond)`. After: `pm.append(ConditionalController(p, condition=cond))`. "
    "With `do_while`: `pm.append(ConditionalController(DoWhileController(p, do_while=dw), condition=cond))`. "
    "(Examples from the 1.0 note; controllers are in `qiskit.passmanager`.)",
    False, ""))

add(bc(
    "The `append` methods of the flow controllers are removed in 1.0 (deprecated in 0.45). The pipeline of a controller is "
    "fixed at construction. Verified: `def append` in `FlowControllerLinear`, `DoWhileController`, `ConditionalController` at "
    "0.25.0 (transpiler/runningpassmanager.py); none in passmanager/flow_controllers.py at 1.0.1.",
    [RN + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml (1.0.1)", RN + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml (0.45)"],
    "method_removal", "call",
    tg(["qiskit.transpiler.ConditionalController", "qiskit.transpiler.DoWhileController", "qiskit.transpiler.FlowControllerLinear",
        "qiskit.passmanager.ConditionalController", "qiskit.passmanager.DoWhileController", "qiskit.passmanager.FlowControllerLinear"],
       "append"),
    "Before: `cc = ConditionalController(...); cc.append(task)`. After: pass all tasks to the constructor: "
    "`ConditionalController([task1, task2], condition=cond)`.",
    False, ""))

# ---------------- circuit / DAG / register / Gate / data semantics ----------------
add(bc(
    "Passing `None` as `qargs` or `cargs` to `DAGCircuit.apply_operation_back` or `apply_operation_front` now raises in 1.0 "
    "(deprecated in 0.45). Verified: 1.0.1 does `qargs = tuple(qargs)` (dagcircuit.py:640-660), which fails on `None`; the "
    "0.25.0 default is `()`.",
    [RN + "1.0/remove-dag-none-be220777dc246803.yaml (1.0.1)", RN + "0.45/dag-deprecate-none-args-e6ef868148da275d.yaml (0.45)"],
    None, "call", tg(DAG, "apply_operation_back") + tg(DAG, "apply_operation_front"),
    "Before: `dag.apply_operation_back(op, None, None)`. After: `dag.apply_operation_back(op, (), ())`.",
    False, ""))

add(bc(
    "`Target.aquire_alignment` (sic) is removed in 1.0 (deprecated in 0.43). The release note names `Target.acquire_alignment` "
    "as the replacement, but no `acquire_alignment` member is defined on `Target` at 1.0.1 (checked: no `def`, attribute or "
    "export in transpiler/target.py). Verified: `aquire_alignment` defined at 0.25.0; absent at 1.0.1.",
    [RN + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml (1.0.1)"],
    "method_removal", "call", tg(TGT, "aquire_alignment"),
    "The note's replacement `Target.acquire_alignment` does not exist in the 1.0.1 source; no verified Before/After exists.",
    True, "Replacement contradicted by the source. Stage 2 must find what the client needs from Target alignment, if anything."))

add(bc(
    "`CouplingMap.subgraph` is removed in 1.0 (deprecated in 0.20). `reduce` replaces it. `reduce` now has "
    "`check_if_connected=True` by default and raises if the reduced map is disconnected. Verified: `def subgraph` at "
    "0.25.0 (coupling.py:134); absent at 1.0.1, where `reduce(self, mapping, check_if_connected=True)` exists.",
    [RN + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (0.45, released 1.0)", RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.1, upgrade_transpiler)"],
    "method_removal", "call", tg(CMAP, "subgraph"),
    "Before: `cmap.subgraph(nodes)`. After: `cmap.reduce(nodes)` (the note's named replacement). "
    "Pass `check_if_connected=False` to match `subgraph` on a disconnected set.",
    False, ""))

add(bc(
    "`get_vf2_call_limit` is removed in 1.0 (deprecated in 0.25.x). `get_vf2_limits` returns a `VF2Limits` namedtuple "
    "with `call_limit` and `max_trials` instead of an int. Verified: same parameters at 0.25.0 and 1.0.1 "
    "(preset_passmanagers/common.py).",
    [RN + "1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml (1.0.1)"],
    "method_removal", "call", tg(["qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"]),
    "Before: `limit = get_vf2_call_limit(optimization_level, layout_method, initial_layout)`. After: "
    "`limit = get_vf2_limits(optimization_level, layout_method, initial_layout).call_limit`.",
    False, ""))

add(bc(
    "`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` are removed in 1.0. They returned Parameter "
    "objects that did not assign correctly. Verified: `def scoped_parameters` (schedule.py:1228) and `def search_parameters` "
    "(schedule.py:1626) of `ScheduleBlock` at 0.25.0; absent at 1.0.1.",
    [RN + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml (1.0.1)"],
    "method_removal", "call", tg(SCHED, "scoped_parameters") + tg(SCHED, "search_parameters"),
    "Before: `sched.scoped_parameters()` / `sched.search_parameters(regex)`. After: `sched.parameters`; to tell subroutines "
    "apart, iterate `sched.references` and compare with each subreference's `parameters`.",
    False, ""))

add(bc(
    "`IntegerComparator.num_ancilla_qubits` is removed in 1.0 (deprecated in 0.23). Verified: property defined at 0.25.0 "
    "(integer_comparator.py:104); absent at 1.0.1 (IntegerComparator is a BlueprintCircuit, not a FunctionalPauliRotations subclass).",
    [RN + "1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml (1.0.1)"],
    "field_removal", "read", tg(["qiskit.circuit.library.IntegerComparator",
                                 "qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator"], "num_ancilla_qubits"),
    "The note says use `IntegerComparator.num_ancilla`. No attribute of that name is defined in the 1.0.1 source (checked "
    "integer_comparator.py); the replacement is unverified.",
    True, "Replacement name in the note not found in source; confirm which attribute gives the ancilla count."))

add(bc(
    "`Gate.control()` may return a different `ControlledGate.definition` from 0.25.0 (it no longer uses the removed "
    "`Unroller`), and a single-qubit `UnitaryGate` is now defined in terms of `UGate` instead of `U3Gate`. A behaviour change "
    "with no signature change. Source-checked only through the notes (the definitions are not compared line by line).",
    [RN + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml (0.45, upgrade)", RN + "0.45/unitary-u-not-u3-0a32c2d968f7890e.yaml (0.45)"],
    None, "call", tg(GATE, "control", unc=True),
    "No code change is named. The note suggests a `qpy` save/load round trip to pin the old definition.",
    True, "Definition output is not a signature; confirm against tests if the client depends on decomposition."))

add(bc(
    "Standard gates are singletons in 1.0 (0.45 change): `label`, `condition`, `duration`, `unit` and `ctrl_state` can no "
    "longer be set on an existing instance; `type(XGate()) is XGate` is no longer true (`isinstance` still works). "
    "`Measure` and `Reset` are immutable unless `label`/`duration`/`unit` are passed at construction (1.0). "
    "Verified in the 1.0.1 `Instruction.label` setter and `Instruction.to_mutable` (instruction.py).",
    [RN + "0.45/singletons-83782de8bd062cbc.yaml (0.45)", RN + "1.0/singletonize-instructions-78723f68cd0ac03f.yaml (1.0.1)"],
    None, "write", tg(INSTR, "label", unc=True) + tg(INSTR, "duration", unc=True) + tg(INSTR, "unit", unc=True)
    + tg(INSTR, "condition", unc=True),
    "Before: `g = XGate(); g.label = 'x'`. After: `g = XGate(label='x')`, or `g = XGate().to_mutable(); g.label = 'x'`. "
    "For conditions use `g.c_if(...)`.",
    True, "Writes on subclass instances may not be traced by the resolver, and `label`/`duration`/`unit`/`condition` are generic "
          "names, so their patterns carry no '?': writes on untraced receivers are not located. Type identity checks are not locatable."))

add(bc(
    "`QuantumCircuit.assign_parameters` now binds integer and float values directly into instruction parameters rather than "
    "wrapping them in a `ParameterExpression` (0.25.x patch note). Code that uses `isinstance(..., ParameterExpression)` on "
    "instruction parameters can take a different branch. The 0.25.x note's QPY version (8) is inconsistent with the 0.25.0 tag, "
    "which has QPY_VERSION 9; the behaviour note itself is kept.",
    [RN + "0.25/circuit-assign-parameter-to-concrete-value-7cad75c97183257f.yaml (0.25.x patch series)"],
    None, "call", tg(QC, "assign_parameters"),
    "Use `float(qc.data[i].operation.params[j])` to read values, and check `isinstance(p, ParameterExpression)` only where "
    "it matters. The note gives this as the way to read floats.",
    True, "Behaviour change, no signature change; the impact depends on the client's isinstance checks."))

add(bc(
    "`QuantumCircuit.draw('mpl')` / `circuit_drawer` default style changed in 1.0: the default is now `\"iqp\"` (was "
    "`\"iqx\"` in 0.25.0; 0.45 issues a FutureWarning). The old look is `style=\"clifford\"`.",
    [RN + "0.45/change-mpl-default-55c19d84713f276c.yaml (0.45)", RN + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml (1.0.1)"],
    "default_value_change", "call", tg(QC, "draw") + tg(["qiskit.visualization.circuit_drawer"]),
    "Pass `style='clifford'` to keep the 0.44 look, or `style='iqp'` to set it explicitly.",
    True, "Only calls with output='mpl' and no style argument change; the agent judges which calls those are."))

add(bc(
    "The `keep-initial-resets` change (0.45): the preset pass managers no longer remove resets that act on a qubit in the "
    "zero state (`RemoveResetInZeroState` is disabled). Circuits with leading resets come out differently after transpile.",
    [RN + "0.45/keep-initial-resets-a5f75cb16c8edb57.yaml (0.45)"],
    None, "call", tg(TRANSPILE, None) + tg(GPM, None),
    "Keep explicit resets where the circuit relies on them; there is no code change named in the note.",
    True, "Behaviour change affecting every transpile call; cannot be narrowed without the client's circuits."))

# ---------------- transpile and preset pass manager arguments ----------------
add(bc(
    "The `translation_method=\"unroller\"` plugin value is no longer implemented in 1.0 (deprecated in 0.45). The preset pass "
    "managers handle only `translator` and `synthesis`; the `unroller` branch of 0.25.0 "
    "(preset_passmanagers/common.py:410) is gone. Docstrings still list `unroller` (compiler/transpiler.py:143, plugin.py:74).",
    [RN + "0.45/default-reserved-plugin-name-3825c2000a579e38.yaml (0.45, plugin names)",
     RN + "0.45/remove-deprecated-unroller-4693330708c681e0.yaml (0.45)"],
    None, "call", tg(TRANSPILE, None, False),
    "Before: `transpile(qc, translation_method='unroller')`. After: drop the argument or use `translation_method='translator'`.",
    False, "",
    {"keywords": ["translation_method"]}))

add(bc(
    "The `layout_method=\"noise_adaptive\"` plugin is removed in 1.0 with `NoiseAdaptiveLayout`. Verified: the 0.25.0 "
    "preset pass manager branch `elif layout_method == \"noise_adaptive\"` (level0.py:90) is gone at 1.0.1.",
    [RN + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml (1.0.1)"],
    None, "call", tg(TRANSPILE, None, False) + tg(GPM, None),
    "Use `layout_method='vf2_layout'` / `VF2Layout`-based methods (named in the note); the mapping is not written out.",
    True, "The note names VF2Layout and VF2PostLayout but gives no per-call mapping.",
    {"keywords": ["layout_method"]}))

add(bc(
    "`approximation_degree` in `generate_preset_pass_manager` defaults to `1.0` in 1.0 (was `None` in 0.25.0). "
    "The implicit approximation of near-identity operations is disabled. Verified: default `None` at 0.25.0 "
    "(preset_passmanagers/__init__.py:84) and `approximation_degree=1.0` at 1.0.1 (line 87).",
    [RN + "1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml (1.0.1)"],
    "default_value_change", "call", tg(GPM, None),
    "No code given. Passing `approximation_degree` explicitly keeps the value chosen by the client.",
    True, "Explicit approximation values were not compared with the old implicit behaviour."))

add(bc(
    "`max_trials` for VF2 layout is limited in `level_1/2/3_pass_manager` in 1.0 (0.25.x patch note: 2,500 / 25,000 / "
    "250,000). Previously all layouts were scored. Results can change on large devices.",
    [RN + "0.25/preset-pm-vf2-max-trials-958bb8a36fff472f.yaml (0.25.x patch series)"],
    None, "call", tg(TRANSPILE, None) + tg(GPM, None),
    "To run the full search as before, run `VF2PostLayout` in strict mode with `max_trials=0` over the transpiled circuit "
    "(note's method).",
    True, "The note's method is not written as code; the client's layout needs must be checked."))

add(bc(
    "`convert_to_target` now adds delay instructions and removes faulty instructions by default in 1.0: `add_delay` and "
    "`filter_faulty` default to `True` (were `False` in 0.25.0). Verified in providers/backend_compat.py at both tags.",
    [RN + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (1.0.1)"],
    "default_value_change", "call", tg(CTO, "convert_to_target"),
    "Before: `convert_to_target(conf, props, defs)`. After: `convert_to_target(conf, props, defs, add_delay=False, filter_faulty=False)` "
    "to keep the 0.44 behaviour.",
    False, ""))

add(bc(
    "`InstructionDurations.get` no longer accepts `Qubit` objects (or a list of them) for `qubits` in 1.0 (deprecated in 0.33). "
    "Verified: `_is_deprecated_qubits_argument` in transpiler/instruction_durations.py at 0.25.0; not present at 1.0.1.",
    [RN + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (0.45, released 1.0)"],
    None, "call", tg(ITD, "get"),
    "Before: `durations.get('x', qc.qubits[0])`. After: `durations.get('x', 0)` (integer indices).",
    False, ""))

add(bc(
    "`SuzukiTrotter` with an odd `order` raises `ValueError` in 1.0; at 0.25.0 it issued a deprecation warning. "
    "Verified: `raise ValueError(... only defined for even orders)` in synthesis/evolution/suzuki_trotter.py at 1.0.1.",
    [RN + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml (0.45, parameter order)"],
    None, "call", tg(SUZUKI, "__init__"),
    "Before: `SuzukiTrotter(order=3)`. After: use an even order (e.g. `order=2` or `order=4`).",
    False, ""))

add(bc(
    "`qiskit.qpy.dump` writes QPY format version 11 by default in 1.0 (`QPY_VERSION` is 9 at the 0.25.0 tag and 11 at the "
    "1.0.1 tag). Files written by 1.0 need a reader that knows QPY 11. The 0.25.x note's version (8) disagrees with the 0.25.0 "
    "tag; the tag is treated as authoritative.",
    [RN + "1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml (1.0.1)", RN + "0.25/qpy-layout-927ab34f2b47f4aa.yaml (0.25.x patch series)"],
    None, "call", tg(["qiskit.qpy.dump", "qiskit.qpy.interface.dump"]),
    "No code change is named. Keep files that older readers must open in an older QPY version by writing them with a release that emits it.",
    True, "No migration in the sources; the fix depends on who reads the files."))

# ---------------- signature / argument removals ----------------
add(bc(
    "`pauli_basis` no longer accepts "
    "`pauli_list` in 1.0 (deprecated in 0.22). Verified: `pauli_basis(num_qubits, weight=False, pauli_list=None)` at 0.25.0; "
    "`pauli_basis(num_qubits, weight=False)` at 1.0.1.",
    [RN + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (0.45, released 1.0)"],
    "optional_param_removal", "call", tg(["qiskit.quantum_info.pauli_basis",
                                          "qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis"]),
    "No replacement in the note; the `pauli_list` basis has to be filtered by the client.",
    True, "No replacement named; the client's use of pauli_list must be reviewed."))

add(bc(
    "`Pauli.__init__` loses its `x` positional and its `z` and `label` keyword parameters in 1.0 (deprecated in 0.17). "
    "Verified: `__init__(self, data=None, x=None, *, z=None, label=None)` at 0.25.0; `__init__(self, data=None)` at 1.0.1.",
    [RN + "0.45/remove_8070-09b64e3a2aca1c2d.yaml (0.45)"],
    "optional_param_removal", "call", tg(PAULI, "__init__"),
    "Before: `Pauli(z=z, x=x)`. After: `Pauli((z, x))` (a tuple of arrays). Before: `Pauli(label='XYZ')`. After: `Pauli('XYZ')`.",
    False, ""))

add(bc(
    "`process_fidelity`, `average_gate_fidelity`, `gate_error` and `diamond_norm` no longer coerce arbitrary inputs to the "
    "marked types in 1.0 (deprecated in 0.25). Verified: the functions in quantum_info/operators/measures.py at both tags.",
    [RN + "1.0/rollup-removals-ce8326ea90c0ad99.yaml (1.0.1, upgrade_quantum_info)"],
    None, "call", tg(["qiskit.quantum_info.process_fidelity", "qiskit.quantum_info.average_gate_fidelity",
                      "qiskit.quantum_info.gate_error", "qiskit.quantum_info.diamond_norm"]),
    "Pass inputs of the marked types (`Operator`, `Channel`, ...) directly. The note gives no conversion call.",
    True, "Which conversion to use per input is not in the sources."))

add(bc(
    "`plot_state_hinton`, `plot_bloch_multivector`, `plot_state_city`, `plot_state_paulivec` and `plot_state_qsphere` "
    "no longer accept the `rho` keyword in 1.0 (deprecated in 0.15; `state` replaces it). Verified: keyword-only `rho=None` "
    "in each signature at 0.25.0; absent at 1.0.1.",
    [RN + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml (0.45)"],
    "optional_param_removal", "call", tg(PLOT_STATE, None),
    "Before: `plot_state_hinton(rho=dm)`. After: `plot_state_hinton(state=dm)`.",
    False, "", {"keywords": ["rho"]}))

add(bc(
    "`num_to_latex_ket` and `numbers_to_latex_terms` in `qiskit.visualization.state_visualization` are removed in 1.0 "
    "(removed in Qiskit 0.40 per the note, which is the upgrade-section wording). Verified: `def num_to_latex_ket` at 0.25.0; "
    "absent at 1.0.1.",
    [RN + "1.0/fix_11143-d32a262538873a9d.yaml (1.0.1)"],
    "method_removal", "call",
    tg(["qiskit.visualization.state_visualization.num_to_latex_ket",
        "qiskit.visualization.state_visualization.numbers_to_latex_terms"]),
    "The note says use SymPy's `nsimplify` and `latex` for similar output. No code is given.",
    True, "No verified mapping; the output format of the replacement differs."))

add(bc(
    "`RZXCalibrationBuilder` / `RZXCalibrationBuilderNoEcho` no longer accept `qubit_channel_mapping` in 1.0 (deprecated in 0.22). "
    "Verified: `@deprecate_arg(\"qubit_channel_mapping\")` in calibration/rzx_builder.py at 0.25.0; absent at 1.0.1.",
    [RN + "0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml (0.45, released 1.0)"],
    "optional_param_removal", "call",
    tg(["qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"], "__init__"),
    "No migration path is written in the note.",
    True, "The sources do not say how to replace the mapping."))

add(bc(
    "`PulseBackendConfiguration.control` no longer accepts `channel` in 1.0 (deprecated in 0.33); use `qubits`. "
    "Verified: `control(self, qubits=None, channel=None)` at 0.25.0; `control(self, qubits=None)` at 1.0.1.",
    [RN + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (0.45, released 1.0)"],
    "optional_param_removal", "call", tg(PBC, "control"),
    "Before: `config.control(channel=ch)`. After: `config.control(qubits=[q, ...])`.",
    False, ""))

add(bc(
    "The `qiskit.qobj.Qobj` class is removed in 1.0 (deprecated in 0.33). Use `QasmQobj` or `PulseQobj`. "
    "Verified: `class Qobj(QasmQobj)` at 0.25.0 (qobj/__init__.py:81); absent at 1.0.1.",
    [RN + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml (0.45, released 1.0)"],
    "class_removal", "reference", tg(["qiskit.qobj.Qobj"]),
    "Before: `Qobj(...)`. After: `QasmQobj(...)` for circuit payloads or `PulseQobj(...)` for pulse payloads.",
    False, ""))

add(bc(
    "`SymbolicPulse` subclasses now validate their parameters on initialisation in 1.0. A `disable_validation` class attribute "
    "turns this off. The note says `False` disables it, but the 1.0.1 docstring says setting it to `True` disables it; the "
    "class default is `False` (symbolic_pulses.py:399).",
    [RN + "1.0/symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml (1.0.1)"],
    None, "subclass", tg(["qiskit.pulse.SymbolicPulse", "qiskit.pulse.library.SymbolicPulse",
                          "qiskit.pulse.library.symbolic_pulses.SymbolicPulse"]),
    "Set `disable_validation = True` on a custom subclass to skip the validation (per the 1.0.1 docstring).",
    True, "The release note and the source docstring disagree on the value; the source is used here."))

add(bc(
    "The `psutil`-based CPU detection is gone in 1.0: `parallel_map` and functions that use it (transpile, PassManager.run) "
    "pick a different process count. `num_processes`, the `QISKIT_NUM_PROCS` variable and the config file override it.",
    [RN + "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml (1.0.1)"],
    None, "call", tg(TRANSPILE, None),
    "Set `num_processes` explicitly where the process count matters.",
    True, "Behaviour and performance only; no locatable API break."))

# ---------------- primitives ----------------
add(bc(
    "`PrimitiveJob` no longer inherits `JobV1` in 1.0; it inherits the new `BasePrimitiveJob`. Code that treats a primitive job "
    "as a `JobV1` (isinstance checks, `wait_for_final_state`, subclasses that override `JobV1` hooks) breaks. Verified: "
    "`class PrimitiveJob(JobV1, Generic[T])` at 0.25.0 (primitives/primitive_job.py:27); `class PrimitiveJob(BasePrimitiveJob[...])` at 1.0.1.",
    [RN + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml (1.0.1)"],
    "base_class_removal", "subclass", tg(PRIM_JOB),
    "Use `BasePrimitiveJob` for type checks and `PrimitiveJob.result()` / `status()` for the job state. The note does not give code.",
    True, "No code example in the note; the replacement for JobV1-only methods is not written out."))

add(bc(
    "`PrimitiveJob.submit` is removed in 1.0 (deprecated in 0.46; the note says it was never meant to be public). Verified: "
    "`def submit` in primitives/primitive_job.py at 0.25.0; absent at 1.0.1.",
    [RN + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml (1.0.1, deprecations_primitives)"],
    "method_removal", "call", tg(PRIM_JOB, "submit"),
    "No replacement is named. The note says the method was an accident of the old inheritance structure.",
    True, "No replacement in the sources; check whether the client calls submit() on jobs it created itself."))

# ---------------- classes and members removed from pulse ----------------
add(bc(
    "The `ParametricPulse` class and its subclasses (`qiskit.pulse.library.parametric_pulses`) are removed in 1.0 (deprecated "
    "in 0.39). Verified: module `parametric_pulses.py` at 0.25.0; absent at 1.0.1. The `ParametricPulse` name no longer "
    "resolves from `qiskit.pulse`.",
    [RN + "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml (1.0.1)"],
    "class_removal", "reference", tg(PULSE_PARAM),
    "Use `SymbolicPulse` (named in the note). The per-subclass mapping is not written out.",
    True, "No per-subclass mapping in the sources (e.g. Gaussian -> the SymbolicPulse equivalent)."))

add(bc(
    "The `Call` pulse instruction (`qiskit.pulse.instructions.Call`) is removed in 1.0 (deprecated in 0.25.x). Verified: "
    "`instructions/call.py` and `Call` export of `qiskit.pulse` at 0.25.0; absent at 1.0.1.",
    [RN + "1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml (1.0.1)"],
    "class_removal", "reference", tg(PULSE_CALL),
    "No alternative pulse instruction is provided. Build the schedule directly.",
    True, "The note says no alternative exists; the client's use of Call must be rebuilt by hand."))

add(bc(
    "The `qiskit.pulse.library.discrete` module (discrete pulse library) is removed in 1.0 (deprecated in 0.46). Every "
    "removed pulse has a `SymbolicPulse` counterpart. Verified: `discrete.py` at 0.25.0; absent at 1.0.1.",
    [RN + "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml (1.0.1)"],
    "alias_removal", "reference", mod(["qiskit.pulse.library.discrete"]),
    "The note points to the 0.46 release notes for the mapping, which are not in this repository.",
    True, "Per-pulse mapping is in the 0.46 release notes (not in this clone)."))

builder_fns = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings",
               "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]
targets = []
for f in builder_fns:
    targets += tg([f"qiskit.pulse.builder.{f}"])
add(bc(
    "Circuit and gate operations inside pulse builder contexts are removed in 1.0 (deprecated in 0.46): `pulse.builder.call_gate`, "
    "`cx`, `u1`, `u2`, `u3`, `x`, and the transpiler/scheduler settings helpers. `build()` loses `default_transpiler_settings` "
    "and `default_circuit_scheduler_settings`. Verified: each `def` in pulse/builder.py at 0.25.0; absent at 1.0.1.",
    [RN + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml (1.0.1)"],
    "method_removal", "reference", targets,
    "Schedule the circuit first: `sched = schedule(transpile(qc, backend), backend)`; then `with pulse.build(backend) as s: "
    "pulse.call(sched)`. Gate schedules: `backend.defaults().instruction_schedule_map.get('x', (0,))` (from the note).",
    False, ""))

conv_removed = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency",
                "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]
conv_removed_q = ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency",
                  "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]
targets = []
for m in conv_removed:
    targets += tg(TO_QOBJ, m)
for m in conv_removed_q:
    targets += tg(FROM_QOBJ, m)
add(bc(
    "The public `convert_*` methods of `InstructionToQobjConverter` and `QobjToInstructionConverter` are removed in 1.0 "
    "(deprecated in 0.46); they are protected now and called from the class's single entry point. Verified: `def convert_play` "
    "(public) at 0.25.0 (qobj/converters/pulse_instruction.py:558) and `_convert_play` only at 1.0.1; the same for the others.",
    [RN + "1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml (1.0.1)"],
    "method_removal", "call", targets,
    "Call the converter instance as a function instead of the named method (the note's wording). The call signature was "
    "not written out.",
    True, "The sources do not give the __call__ argument form for each removed method."))

add(bc(
    "`AlignmentKind.to_dict`, `AlignEquispaced.to_dict` and `AlignFunc.to_dict` are removed in 1.0 (deprecated in 0.21). "
    "Verified: `def to_dict` in pulse/transforms/alignments.py at 0.25.0 (lines 49, 334, 420); none at 1.0.1.",
    [RN + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml (0.45, released 1.0)"],
    "method_removal", "call",
    tg(["qiskit.pulse.transforms.AlignmentKind", "qiskit.pulse.transforms.alignments.AlignmentKind"], "to_dict")
    + tg(["qiskit.pulse.transforms.AlignEquispaced", "qiskit.pulse.transforms.alignments.AlignEquispaced"], "to_dict")
    + tg(["qiskit.pulse.transforms.AlignFunc", "qiskit.pulse.transforms.alignments.AlignFunc"], "to_dict"),
    "No replacement is named; serialize the object another way.",
    True, "No replacement in the sources."))

add(bc(
    "The top-level lazy names `Int1`, `Int2` and "
    "`classical_function` are no longer exported from `qiskit.circuit` in 1.0 (they need `qiskit.circuit.classicalfunction`, "
    "which needs `tweedledum`). Verified: lazy-export map entries at 0.25.0 (circuit/__init__.py:389-391); absent at 1.0.1.",
    [RN + "1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml (1.0.1)"],
    "alias_removal", "reference", tg(["qiskit.circuit.Int1", "qiskit.circuit.Int2", "qiskit.circuit.classical_function"]),
    "Before: `from qiskit.circuit import Int1`. After: `from qiskit.circuit.classicalfunction import Int1` (tweedledum required).",
    False, ""))

# ---------------- quantum_info ----------------
add(bc(
    "`PauliTable` and `StabilizerTable` are removed from `qiskit.quantum_info` in 1.0 (deprecated in 0.43). Use `PauliList`. "
    "Verified: `pauli_table.py`, `stabilizer_table.py` at 0.25.0; absent at 1.0.1; the names are no longer exported.",
    [RN + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml (0.45, released 1.0)"],
    "class_removal", "reference",
    tg(["qiskit.quantum_info.PauliTable", "qiskit.quantum_info.StabilizerTable",
        "qiskit.quantum_info.operators.symplectic.pauli_table.PauliTable",
        "qiskit.quantum_info.operators.symplectic.stabilizer_table.StabilizerTable"]),
    "Use `PauliList` (named in the note). The constructor and method mapping was not compared.",
    True, "The note names PauliList; the per-method mapping was not checked."))

add(bc(
    "`random_pauli_table` and `random_stabilizer_table` are removed from `qiskit.quantum_info` in 1.0. Use "
    "`random_pauli_list`. Verified: both defined in quantum_info/operators/symplectic/random.py at 0.25.0; absent at 1.0.1, "
    "where `random_pauli_list` exists.",
    [RN + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml (0.45, released 1.0)", RN + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml (0.45, released 1.0)"],
    "method_removal", "reference",
    tg(["qiskit.quantum_info.random_pauli_table", "qiskit.quantum_info.random_stabilizer_table",
        "qiskit.quantum_info.operators.symplectic.random.random_pauli_table",
        "qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table"]),
    "Before: `random_stabilizer_table(n, size, seed)`. After: `random_pauli_list(...)` (named in the note). Argument mapping "
    "was not compared.",
    True, "Return type differs (PauliList vs table); argument mapping not checked."))

add(bc(
    "`decompose_clifford` and `decompose_cnotdihedral` are removed in 1.0 (deprecated in 0.40). Use `synth_clifford_full` "
    "and `synth_cnotdihedral_full` in `qiskit.synthesis`. Verified: `decompose_clifford` at 0.25.0 in quantum_info/synthesis/"
    "clifford_decompose.py and exported from `qiskit.quantum_info`; absent at 1.0.1, where the synth functions exist.",
    [RN + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml (1.0.1)"],
    "method_removal", "reference",
    tg(["qiskit.quantum_info.decompose_clifford", "qiskit.quantum_info.decompose_cnotdihedral",
        "qiskit.quantum_info.synthesis.clifford_decompose.decompose_clifford",
        "qiskit.quantum_info.synthesis.cnotdihedral_decompose.decompose_cnotdihedral"]),
    "Before: `decompose_clifford(cliff)`. After: `from qiskit.synthesis import synth_clifford_full`; `synth_clifford_full(cliff)`. "
    "`decompose_cnotdihedral` -> `synth_cnotdihedral_full`.",
    False, ""))

# ---------------- environment ----------------
add(bc(
    "`symengine` is a hard requirement on every platform in 1.0 (was optional where wheels were missing). Minimum version "
    "`>=0.11` (0.25.0 pinned `symengine>=0.9,<0.10` on some platforms). i686 Linux, 32-bit Windows and s390x must build "
    "symengine from source.",
    [RN + "1.0/platform-support-f7f693aaf5dec044.yaml (1.0.1)", RN + "1.0/symengine_1-c907ed541eeb9a02.yaml (1.0.1)",
     "requirements.txt at 0.25.0 vs 1.0.1"],
    None, "environment", None,
    "Install a symengine wheel (>=0.11) or build from source on the unsupported platforms.",
    False, ""))

add(bc(
    "`rustworkx` minimum version is `0.14.0` in 1.0 (was `0.13.0`). Verified: requirements.txt at both tags.",
    [RN + "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml (1.0.1)", "requirements.txt at 0.25.0 vs 1.0.1"],
    None, "environment", None,
    "Upgrade rustworkx to >=0.14 in the client's environment.", False, ""))

add(bc(
    "`psutil` is no longer a dependency in 1.0 (it was `psutil>=5`). Client code that imported `psutil` only through qiskit "
    "must now install it itself.",
    [RN + "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml (1.0.1)", "requirements.txt at 0.25.0 vs 1.0.1"],
    None, "environment", None,
    "Add `psutil` to the client's own requirements if it is imported.", False, ""))

add(bc(
    "Platform support in 1.0: the minimum macOS for the wheels is 10.12 (was 10.9 for x86_64); i686 Linux and 32-bit Windows "
    "on Python < 3.10 are Tier 3. Source builds need Rust >= 1.70 (1.0 note; 0.45 said 1.64).",
    [RN + "1.0/platform-support-f7f693aaf5dec044.yaml (1.0.1)", RN + "1.0/bump-msrv-f1449061b057cac5.yaml (1.0.1)",
     RN + "0.45/rust-1.64-add4a4a8e5ce9786.yaml (0.45)"],
    None, "environment", None,
    "Use a macOS >= 10.12 wheel; build from source only with Rust >= 1.70.", False, ""))

add(bc(
    "The `plot_gate_map`, `plot_coupling_map`, `plot_error_map` and `plot_circuit_layout` visualizations need `graphviz` "
    "installed (0.45 change, carried into 1.0).",
    [RN + "0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml (0.45)"],
    None, "environment", None,
    "Install the graphviz system package (https://graphviz.org/download/).", False, ""))

add(bc(
    "The `toqm` setuptools extra (`pip install qiskit[toqm]`) is removed (0.45 change, in range). Verified: `toqm_requirements` "
    "in setup.py at 0.25.0; absent at 1.0.1.",
    [RN + "0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml (0.45)"],
    None, "environment", None,
    "Install `qiskit-toqm` directly if the TOQM plugin is needed.", False, ""))

# --- assign ids and write ---
for i, entry in enumerate(BCS):
    entry_out = {"Id": i}
    entry_out.update(entry)
    BCS[i] = entry_out

# Key order matches the schema's "required" list for readability.
ordered = []
for e in BCS:
    o = {"Id": e["Id"], "Reference": e["Reference"], "BC_description": e["BC_description"], "bc_type": e["bc_type"],
         "Changed_object": e["Changed_object"], "Adaptation_method": e["Adaptation_method"],
         "RequireInfo": e["RequireInfo"], "RequireInfoFlag": e["RequireInfoFlag"]}
    ordered.append(o)

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": ordered}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print("wrote", len(ordered), "entries; fake names removed:", len(fake_removed))
