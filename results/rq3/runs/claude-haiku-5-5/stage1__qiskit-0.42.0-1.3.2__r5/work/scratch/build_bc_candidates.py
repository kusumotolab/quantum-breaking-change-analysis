"""Author bc_candidate_list.json for qiskit 0.23.2 -> 1.3.2 (Stage 1).

Each BC below was checked against the library clone (git show / git grep at the
two tags) before it was written; the evidence is cited in its Reference list.
Target lists are generated from the verified entry points.
"""
import json
import sys

OUT = sys.argv[1]

NOTE = "releasenotes/notes/{}"  # reno notes exist in the 1.3.2 tree


def T(fqn, member=None, uncertain=None):
    t = {"fqn": fqn}
    if member is not None:
        t["member"] = member
        t["uncertain"] = bool(uncertain)
    return t


def members(entry_points, names, uncertain):
    return [T(ep, m, uncertain.get(m, False) if isinstance(uncertain, dict) else uncertain)
            for ep in entry_points for m in names]


QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit",
      "qiskit.circuit.quantumcircuit.QuantumCircuit"]
INSTR = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"]
CLIFFORD = ["qiskit.quantum_info.Clifford", "qiskit.quantum_info.operators.symplectic.Clifford",
            "qiskit.quantum_info.operators.symplectic.clifford.Clifford"]
PAULI = ["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli",
         "qiskit.quantum_info.operators.symplectic.Pauli",
         "qiskit.quantum_info.operators.symplectic.pauli.Pauli"]
PAULI_TABLE = ["qiskit.quantum_info.PauliTable", "qiskit.quantum_info.operators.PauliTable",
               "qiskit.quantum_info.operators.symplectic.PauliTable",
               "qiskit.quantum_info.operators.symplectic.pauli_table.PauliTable"]
STAB_TABLE = ["qiskit.quantum_info.StabilizerTable", "qiskit.quantum_info.operators.StabilizerTable",
              "qiskit.quantum_info.operators.symplectic.StabilizerTable",
              "qiskit.quantum_info.operators.symplectic.stabilizer_table.StabilizerTable"]
PAULI_BASIS = ["qiskit.quantum_info.pauli_basis",
               "qiskit.quantum_info.operators.symplectic.pauli_basis",
               "qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis"]
ESTIMATOR = ["qiskit.primitives.Estimator", "qiskit.primitives.estimator.Estimator"]
SAMPLER = ["qiskit.primitives.Sampler", "qiskit.primitives.sampler.Sampler"]
BASE_EST = ["qiskit.primitives.BaseEstimator", "qiskit.primitives.base.BaseEstimator",
            "qiskit.primitives.base.base_estimator.BaseEstimator"]
BASE_SAMP = ["qiskit.primitives.BaseSampler", "qiskit.primitives.base.BaseSampler",
             "qiskit.primitives.base.base_sampler.BaseSampler"]
TRANSPILE = ["qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"]
ASSEMBLE = ["qiskit.assemble", "qiskit.compiler.assemble", "qiskit.compiler.assembler.assemble"]
PPR = ["qiskit.circuit.library.PolynomialPauliRotations",
       "qiskit.circuit.library.arithmetic.PolynomialPauliRotations",
       "qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations"]
ICMP = ["qiskit.circuit.library.IntegerComparator",
        "qiskit.circuit.library.arithmetic.IntegerComparator",
        "qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator"]
INSTRSET = ["qiskit.circuit.InstructionSet", "qiskit.circuit.instructionset.InstructionSet"]
COUPLING = ["qiskit.transpiler.CouplingMap", "qiskit.transpiler.coupling.CouplingMap"]
TARGET = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
DAGDEP = ["qiskit.dagcircuit.DAGDepNode", "qiskit.dagcircuit.dagdepnode.DAGDepNode"]
SUZUKI = ["qiskit.synthesis.SuzukiTrotter", "qiskit.synthesis.evolution.SuzukiTrotter",
          "qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter"]
PULSE_BLOCK = ["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"]
PRESET_PM = ["qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]
PLOT = {
    "plot_state_hinton": ["qiskit.visualization.plot_state_hinton",
                          "qiskit.visualization.state_visualization.plot_state_hinton"],
    "plot_state_paulivec": ["qiskit.visualization.plot_state_paulivec",
                            "qiskit.visualization.state_visualization.plot_state_paulivec"],
    "plot_bloch_multivector": ["qiskit.visualization.plot_bloch_multivector",
                               "qiskit.visualization.state_visualization.plot_bloch_multivector"],
    "plot_state_city": ["qiskit.visualization.plot_state_city",
                        "qiskit.visualization.state_visualization.plot_state_city"],
    "plot_state_qsphere": ["qiskit.visualization.plot_state_qsphere",
                           "qiskit.visualization.state_visualization.plot_state_qsphere"],
}
PULSE_BUILDER_REMOVED = ["cx", "u1", "u2", "u3", "x", "call_gate", "active_transpiler_settings",
                         "transpiler_settings", "circuit_scheduler_settings"]
# The 29 standard-library gates the 0.45.0 singleton change made immutable.
SINGLETON_GATES = ["DCXGate", "ECRGate", "HGate", "IGate", "iSwapGate", "SGate", "SdgGate",
                   "SwapGate", "SXGate", "SXdgGate", "TGate", "TdgGate", "XGate", "RCCXGate",
                   "RC3XGate", "YGate", "ZGate", "CHGate", "CSGate", "CSdgGate", "CSwapGate",
                   "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate", "C4XGate", "CYGate",
                   "CZGate"]

BCS = []


def bc(desc, refs, bc_type, usage, targets=None, adaptation="", require=None,
       arg_filters=None, modname=None):
    co = {"type": usage}
    if targets is not None:
        co["targets"] = targets
    if arg_filters is not None:
        co["argFilters"] = arg_filters
    if modname is not None:
        co["moduleName"] = modname
    BCS.append({
        "Id": len(BCS),
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adaptation,
        "RequireInfoFlag": require is not None,
        "RequireInfo": require or "",
    })


def note(name):
    return NOTE.format(name)


# ---------------------------------------------------------------- package / module removals
bc("Package `qiskit.opflow` removed in 1.0.0 (deprecated in 0.24.0). Clients importing "
   "`qiskit.opflow` fail at import time. Source: `qiskit/opflow` exists at 0.23.2 and is "
   "absent at 1.3.2.",
   ["git commit 20839da71 'Remove deprecated opflow module, QuantumInstance and related utils (#11111)'",
    "releasenotes/notes/0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml (tag 1.3.2 tree)"],
   None, "import", [T("qiskit.opflow")],
   "No migration in this clone. The 0.24 note points to https://qisk.it/opflow_migration "
   "(primitives-based replacements).",
   "The Opflow to primitives mapping is per-use and is not in this clone; the replacement "
   "for each opflow class must be chosen by the client.")

bc("Package `qiskit.algorithms` removed in 1.0.0 (deprecated in 0.44/0.25). The primitive-based "
   "algorithms moved to the standalone `qiskit_algorithms` package. Absent at 1.3.2.",
   [note("1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml"),
    note("0.25/deprecate-algorithms-7149dee2da586549.yaml")],
   None, "import", [T("qiskit.algorithms")],
   "Before: `from qiskit.algorithms import X`. After: `from qiskit_algorithms import X` "
   "(0.25 note: update the imports from qiskit.algorithms to qiskit_algorithms).",
   "The names and signatures in qiskit_algorithms are not in this clone and were not "
   "checked. QuantumInstance/opflow-based algorithms were not migrated to that package.")

bc("Package `qiskit.extensions` removed in 1.0.0 (module deprecated in 0.45.0). Its gates "
   "moved to `qiskit.circuit.library`; `Snapshot` and `SingleQubitUnitary` had no replacement. "
   "Absent at 1.3.2.",
   [note("0.45/deprecate-extensions-d7ab3fca19962e2e.yaml"),
    "git commit 35d09364d 'Deprecate qiskit.extensions (#10725)'"],
   None, "import", [T("qiskit.extensions")],
   "Before: `from qiskit.extensions import UnitaryGate, Initialize, ...`. After: "
   "`from qiskit.circuit.library import UnitaryGate, Initialize, ...` for DiagonalGate, "
   "HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, "
   "UCRZGate, UnitaryGate (all exported by qiskit.circuit.library at 1.3.2).",
   "Snapshot and SingleQubitUnitary have no Qiskit replacement (the 0.45 note says Snapshot "
   "is superseded by Qiskit Aer save instructions); the client must choose.")

bc("Attributes of `QuantumCircuit` that `qiskit.extensions` attached at import time were "
   "removed in 1.0.0: `snapshot`, `squ`, `diagonal`, `hamiltonian`, `isometry`/`iso`, `uc`, "
   "`ucrx`, `ucry`, `ucrz`. At 0.23.2 each was set as `QuantumCircuit.<name> = ...` in "
   "qiskit/extensions; at 1.3.2 no such attribute is set and none is defined.",
   ["releasenotes/notes/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml",
    "source: qiskit/extensions/quantum_initializer/*.py and extensions/simulator/snapshot.py at 0.23.2"],
   "method_removal", "reference",
   members(QC, ["snapshot", "squ", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz",
                "diagonal"],
           {"snapshot": True, "squ": True, "hamiltonian": True, "isometry": True, "ucrx": True,
            "ucry": True, "ucrz": True, "uc": False, "iso": False, "diagonal": False}),
   "Before: `qc.diagonal(diag, qubits)` / `qc.isometry(...)` / `qc.ucrx(...)` etc. After: "
   "`qc.append(DiagonalGate(diag), qubits)`, `qc.append(Isometry(...), qubits)`, "
   "`qc.append(UCRXGate(...), ...)` using the class from qiskit.circuit.library (0.45 note lists "
   "the moved classes).",
   "Argument lists must be mapped per constructor and were not checked here. "
   "`snapshot` has no Qiskit replacement (Aer save instructions).")

bc("Package `qiskit.test` removed in 1.0.0 (including `qiskit.test.mock` fake backends and "
   "`QiskitTestCase`). Absent at 1.3.2.",
   ["git commit 6bcb17b2f 'Remove deprecated IBMQ dependent functionality (#11513)'",
    "source: qiskit/test/ at 0.23.2 vs absent at 1.3.2"],
   None, "import", [T("qiskit.test")],
   "qiskit.test.mock: import the backends from `qiskit.providers.fake_provider` (1.0 note). "
   "qiskit.test was never public and no alternative is provided (1.0 note); write your own harness.",
   None)

bc("Package `qiskit.tools` removed in 1.0.0 (including `qiskit.tools.parallel_map`, "
   "`qiskit.tools.monitor`, `qiskit.tools.jupyter`). Absent at 1.3.2.",
   ["git commit 6bcb17b2f 'Remove deprecated IBMQ dependent functionality (#11513)'",
    note("0.25/deprecate-circuit-library-jupyter-629f927e8dd5cc22.yaml"),
    "source: qiskit/tools/parallel.py at 0.23.2 defines parallel_map; qiskit/utils/__init__.py at 1.3.2 exports parallel_map"],
   None, "import", [T("qiskit.tools")],
   "Before: `from qiskit.tools.parallel import parallel_map` (or `from qiskit.tools import parallel_map`). "
   "After: `from qiskit.utils import parallel_map` (exported at 1.3.2).",
   "qiskit.tools.monitor was tied to the legacy qiskit-ibm-provider and has no replacement (1.0 note); "
   "qiskit.tools.jupyter moved to qiskit_ibm_provider.jupyter (1.0 note).")

bc("Module `qiskit.util` removed in 0.25.0 (deprecated since 0.17). Absent at 1.3.2.",
   ["git commit 5ee7ff24c 'Remove deprecated import location qiskit/util.py (#10088)'",
    note("0.25/remove-util-3cd9eae2efc95176.yaml")],
   None, "import", [T("qiskit.util")],
   "Before: `from qiskit.util import X`. After: `from qiskit.utils import X` (0.25 note).")

bc("Package `qiskit.qasm` (the legacy OpenQASM 2 parser) removed in 1.0.0. The OpenQASM 2 "
   "importer is `qiskit.qasm2`. Absent at 1.3.2.",
   ["git commit 2e640b2ba 'Remove legacy qasm2 parser (#11308)'",
    note("0.25/new-circuit-qasm2-methods-b1a06ee2859e2cce.yaml")],
   None, "import", [T("qiskit.qasm")],
   "Before: `QuantumCircuit.from_qasm_str(s)` / `from qiskit.qasm import ...`. After: "
   "`qiskit.qasm2.loads(s)` / `qiskit.qasm2.load(path)` (0.25 note: preferred way to access the "
   "OpenQASM 2 importer; the QuantumCircuit constructors keep their interface).",
   "Clients that used classes of the old qiskit.qasm package (for example Qasm) have no mapping "
   "in this clone.")

bc("Module `qiskit.providers.basicaer` removed in 1.0.0; the provider was renamed "
   "`BasicProvider` in `qiskit.providers.basic_provider` with a BackendV2 interface. "
   "`qiskit.BasicAer` is no longer bound at the top level.",
   ["git commit 377344481 'Rename BasicAer to BasicProvider and refactor interface to follow BackendV2 (#11422)'",
    note("0.45/h_basic_aer-3fc5e6776f0de9c1.yaml"),
    "source: qiskit/__init__.py at 0.23.2 imports BasicAer; absent at 1.3.2"],
   "alias_removal", "reference",
   [T("qiskit.BasicAer"), T("qiskit.providers.basicaer")],
   "Before: `from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')`. "
   "After: `from qiskit.providers.basic_provider import BasicProvider; "
   "backend = BasicProvider().get_backend('basic_simulator')` (BasicSimulator is named "
   "'basic_simulator' at 1.3.2; BasicProvider.get_backend(name) exists).",
   None)

bc("Module `qiskit.utils.quantum_instance` and class `QuantumInstance` removed in 1.0.0 "
   "(deprecated in 0.24.0). Absent at 1.3.2.",
   ["git commit 20839da71 'Remove deprecated opflow module, QuantumInstance and related utils (#11111)'",
    note("0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml")],
   "class_removal", "reference",
   [T("qiskit.utils.QuantumInstance"), T("qiskit.utils.quantum_instance.QuantumInstance")],
   "Before: `QuantumInstance(backend)` passed to an algorithm. After: a primitive such as "
   "`qiskit.primitives.Sampler()` / `Estimator()` (0.24 note: superseded by BaseSampler; "
   "migration guide at https://qisk.it/qi_migration).",
   "The mapping depends on the algorithm and on the client's use; no per-algorithm "
   "migration is in this clone.")

bc("`qiskit.utils.algorithm_globals` and the module `qiskit.utils.validation` removed in 1.0.0 "
   "(deprecated in 0.45.0). Absent at 1.3.2.",
   [note("0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml"),
    "git commit ba5a1a62f 'Remove alg_globals and validation (#11252)'"],
   "alias_removal", "reference",
   [T("qiskit.utils.algorithm_globals"), T("qiskit.utils.validation")],
   "Before: `from qiskit.utils import algorithm_globals`. After: `from qiskit_algorithms.utils import "
   "algorithm_globals` (0.45 note: the utilities are in the qiskit_algorithms package).",
   "The qiskit_algorithms utility API was not checked in this clone.")

bc("Modules of `qiskit.utils` removed in 1.0.0 with the opflow/QuantumInstance code: "
   "`backend_utils`, `measurement_error_mitigation`, `mitigation`, `run_circuits`, `arithmetic`, "
   "`entangler_map`, `name_unnamed_args`, `circuit_utils`. Absent at 1.3.2.",
   ["git commit 20839da71 'Remove deprecated opflow module, QuantumInstance and related utils (#11111)'",
    "git commit 7f809a9ff 'Remove leftover algorithm/opflow utils (#11324)'"],
   None, "import",
   [T("qiskit.utils.backend_utils"), T("qiskit.utils.measurement_error_mitigation"),
    T("qiskit.utils.mitigation"), T("qiskit.utils.run_circuits"), T("qiskit.utils.arithmetic"),
    T("qiskit.utils.entangler_map"), T("qiskit.utils.name_unnamed_args"),
    T("qiskit.utils.circuit_utils")],
   "No replacement in this clone.",
   "Each module's replacement (if any) was not checked; most belonged to opflow/QuantumInstance.")

bc("Modules `qiskit.quantum_info.synthesis` and `qiskit.transpiler.synthesis` removed in 1.0.0; "
   "their contents moved to `qiskit.synthesis`. Absent at 1.3.2.",
   ["git commit 8887f4436 'Deprecate qiskit/quantum_info/synthesis and move to qiskit/synthesis (#11460)'",
    "git commit 937ca5b31 'Deprecate qiskit/transpiler/synthesis and move to qiskit/synthesis (#11426)'",
    "source: qiskit/synthesis/__init__.py at 1.3.2 exports OneQubitEulerDecomposer, TwoQubitBasisDecomposer"],
   None, "import", [T("qiskit.quantum_info.synthesis"), T("qiskit.transpiler.synthesis")],
   "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer` (or from "
   "`qiskit.transpiler.synthesis`). After: `from qiskit.synthesis import OneQubitEulerDecomposer`.",
   "Only the moved names were checked for presence in qiskit.synthesis; the moved modules' "
   "other symbols were not compared one by one.")

bc("Modules `qiskit.transpiler.propertyset`, `qiskit.transpiler.fencedobjs` and "
   "`qiskit.transpiler.runningpassmanager` removed in 1.0.0. `PropertySet` is still exported from "
   "`qiskit.transpiler`. Absent at 1.3.2.",
   ["git commit b8d21aee1 'Legacy code removal in pass manager (#11448)'",
    note("0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"),
    "source: qiskit/transpiler/__init__.py at 1.3.2 imports PropertySet from qiskit.passmanager.compilation_status"],
   None, "import",
   [T("qiskit.transpiler.propertyset"), T("qiskit.transpiler.fencedobjs"),
    T("qiskit.transpiler.runningpassmanager")],
   "Before: `from qiskit.transpiler.propertyset import PropertySet`. After: `from qiskit.transpiler import PropertySet`.",
   "No replacement for FencedDAGCircuit/FencedPropertySet (see the next BC) is in this clone.")

bc("Names `FencedPropertySet` and `FencedDAGCircuit` no longer exported from `qiskit.transpiler` "
   "(removed in 1.0.0 with the fenced-object wrappers; 0.45 note: FencedObject removed).",
   ["git commit b8d21aee1 'Legacy code removal in pass manager (#11448)'",
    note("0.45/add-passmanager-module-3ae30cff52cb83f1.yaml")],
   "alias_removal", "reference",
   [T("qiskit.transpiler.FencedPropertySet"), T("qiskit.transpiler.FencedDAGCircuit")],
   "No replacement is documented in this clone. The 0.45 note says the wrappers cannot protect "
   "mutable state and are not needed.",
   "The client must remove the wrapper use; no official replacement was found.")

bc("Module `qiskit.converters.ast_to_dag` (function `ast_to_dag`) removed in 1.0.0. Absent at 1.3.2.",
   ["git commit 2e640b2ba 'Remove legacy qasm2 parser (#11308)'",
    "source: qiskit/converters/__init__.py at 0.23.2 exports ast_to_dag; not exported at 1.3.2"],
   "method_removal", "reference", [T("qiskit.converters.ast_to_dag", None)],
   "Before: `ast_to_dag(ast)`. After: parse with `QuantumCircuit.from_qasm_file` / `from_qasm_str`, then "
   "`circuit_to_dag(circuit)` (1.0 note).",
   None)

bc("Module `qiskit.circuit.qpy_serialization` (an alias that warned and forwarded to `qiskit.qpy`) "
   "removed in 1.0.0. Absent at 1.3.2.",
   ["git commit 4c410ed0b 'Effect final removals from Qiskit 1.0 (#11711)'",
    "source: qiskit/circuit/qpy_serialization.py at 0.23.2 warns 'Please import from qiskit.qpy instead'"],
   None, "import", [T("qiskit.circuit.qpy_serialization")],
   "Before: `from qiskit.circuit.qpy_serialization import dump, load`. After: `from qiskit.qpy import dump, load`.")

bc("Modules `qiskit.visualization.pulse` (deprecated code since 0.23) and `qiskit.visualization.qcstyle` "
   "removed in 1.0.0. Absent at 1.3.2.",
   ["git commit 8c7af8d6c 'removed the deprecated code since 0.23 (qiskit.visualization.pulse) (#11213)'",
    "git commit 073d49dee 'Make iqp the matplotlib default style (#11536)'"],
   None, "import", [T("qiskit.visualization.pulse"), T("qiskit.visualization.qcstyle")],
   "Pulse visualisation: use `qiskit.visualization.pulse_drawer` (1.0 note). QCStyle: use "
   "`qiskit.visualization.circuit.qcstyle` (1.0 note).",
   None)

bc("Module `qiskit.scheduler.utils` removed in 0.45.0. Its functions moved to `qiskit.pulse.utils` "
   "and `qiskit.pulse.macros`; the old location was deprecated since 0.20.0.",
   [note("0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml"),
    "git commit 682eccdc0 'Removed deprecated functions in qiskit.scheduler.utils (#10879)'"],
   None, "import", [T("qiskit.scheduler.utils")],
   "Before: `from qiskit.scheduler.utils import format_meas_map, measure, measure_all`. After: "
   "`from qiskit.pulse.utils import format_meas_map` and `from qiskit.pulse.macros import measure, measure_all` "
   "(all three exist at 1.3.2).")

bc("Module `qiskit.quantum_info.operators.pauli` removed (importing from it was disallowed from 0.45.0; "
   "the module is absent at 1.3.2).",
   [note("0.45/remove_8070-09b64e3a2aca1c2d.yaml")],
   None, "import", [T("qiskit.quantum_info.operators.pauli")],
   "Before: `from qiskit.quantum_info.operators.pauli import Pauli`. After: `from qiskit.quantum_info import Pauli`.")

bc("`qiskit.quantum_info` no longer exports the `PauliTable` and `StabilizerTable` classes; the "
   "classes were removed in 0.45.0 (deprecated in 0.24.0).",
   [note("0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml"),
    note("0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml")],
   "class_removal", "reference",
   [T(t) for t in PAULI_TABLE + STAB_TABLE],
   "Before: `PauliTable.from_labels([...])`. After: `PauliList.from_labels([...])` (0.45 note and "
   "0.24 note: use PauliList; PauliList is exported at 1.3.2).",
   "Behaviour of PauliList methods may differ from the table classes; each use must be checked.")

bc("Functions `random_pauli_table` and `random_stabilizer_table` removed in 0.45.0 "
   "(deprecated in 0.22/0.23). Absent at 1.3.2.",
   [note("0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml"),
    note("0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml")],
   "method_removal", "reference",
   [T("qiskit.quantum_info.random_pauli_table"), T("qiskit.quantum_info.random_stabilizer_table"),
    T("qiskit.quantum_info.operators.symplectic.random.random_pauli_table"),
    T("qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table")],
   "Before: `random_pauli_table(n, size, seed)`. After: `random_pauli_list(n, size, seed)` (0.45 note; "
   "exported by qiskit.quantum_info at 1.3.2).",
   "random_stabilizer_table has no direct replacement in the note; the note names random_pauli_list only.")

bc("Class `qiskit.qobj.Qobj` (the generic alias) removed in 0.45.0 (deprecated in 0.19/0.33). Absent at 1.3.2.",
   [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"),
    "source: qiskit/qobj/__init__.py at 0.23.2 defines class Qobj(QasmQobj); at 1.3.2 only QasmQobj and PulseQobj"],
   "class_removal", "reference", [T("qiskit.qobj.Qobj")],
   "Before: `Qobj(...)`. After: `QasmQobj(...)` or `PulseQobj(...)`, whichever matches the client's use (0.45 note).",
   "Which of the two the client needs depends on the qobj it builds.")

bc("Function `execute` (and the `qiskit.execute` name) removed in 1.0.0. The module "
   "`qiskit.execute_function` is absent at 1.3.2, and `qiskit/__init__.py` no longer exports `execute`.",
   ["git commit 1a027ac3a 'Remove execute() function (#11565)'",
    note("1.0/remove-execute-699e9aca1662c174.yaml"),
    note("0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"),
    "source: qiskit/__init__.py at 0.23.2 exports execute; not at 1.3.2"],
   "method_removal", "reference", [T("qiskit.execute"), T("qiskit.execute_function.execute")],
   "Before: `job = execute(circuit, backend, shots=1024)`. After: `job = backend.run(transpile(circuit, backend), shots=1024)` "
   "(the 0.45 note's migration example uses this form: transpile(qc, simulator) then simulator.run(transpiled, shots=1024)).",
   None)

bc("Keyword argument `max_credits` removed from `assemble` (and from `execute` and the Qobj configs) in 0.24.0. "
   "`assemble` still exists at 1.3.2 without the keyword.",
   [note("0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml"),
    "source: qiskit/compiler/assembler.py at 0.23.2 has max_credits; not at 1.3.2"],
   "optional_param_removal", "call", [T(t) for t in ASSEMBLE],
   "Before: `assemble(circuits, backend, max_credits=10)`. After: remove the keyword (no alternative; "
   "the credit system is not in use; 0.24 note).",
   None, {"keywords": ["max_credits"]})

# ---------------------------------------------------------------- class / method / function removals
bc("`QuantumCircuit.bind_parameters` removed in 1.0.0 (deprecated in 0.45.0). Its behaviour is "
   "covered by `assign_parameters`.",
   [note("0.45/deprecate-bind-parameters-283c94069e8a9142.yaml"),
    "source: qiskit/circuit/quantumcircuit.py defines bind_parameters at 0.23.2; not at 1.3.2"],
   "method_removal", "reference", members(QC, ["bind_parameters"], {"bind_parameters": True}),
   "Before: `qc.bind_parameters(values)`. After: `qc.assign_parameters(values)` (0.45 note: can be totally replaced by assign_parameters).",
   None)

bc("`QuantumCircuit` gate methods `cnot`, `toffoli`, `fredkin`, `mct` and `i` removed in 1.0.0 "
   "(deprecated in 0.45.0). Replacements are `cx`, `ccx`, `cswap`, `mcx` and `id`, all defined at 1.3.2.",
   [note("0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml"),
    "source: quantumcircuit.py defines cnot/toffoli/fredkin/mct/i at 0.23.2; cx/ccx/cswap/mcx/id at 1.3.2"],
   "method_removal", "reference",
   members(QC, ["cnot", "toffoli", "fredkin", "mct"], {"cnot": True, "toffoli": True, "fredkin": True, "mct": True})
   + members(QC, ["i"], False),
   "Before: `qc.cnot(0, 1)`, `qc.toffoli(0, 1, 2)`, `qc.fredkin(0, 1, 2)`, `qc.mct([0, 1], 2)`, `qc.i(0)`. "
   "After: `qc.cx(0, 1)`, `qc.ccx(0, 1, 2)`, `qc.cswap(0, 1, 2)`, `qc.mcx([0, 1], 2)`, `qc.id(0)` (0.45 note).",
   None)

bc("`QuantumCircuit.qasm()` removed in 1.0.0 with the legacy parser; OpenQASM 2 export is "
   "`qiskit.qasm2.dumps`. Instruction-level `qasm()` was removed too (deprecated in 0.25.0).",
   ["git commit 2e640b2ba 'Remove legacy qasm2 parser (#11308)'",
    note("0.25/deprecate-instruction-qasm-9380f721e7bdaf6b.yaml"),
    note("1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml"),
    note("1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"),
    "source: qiskit/qasm2/export.py at 1.3.2 defines dumps(circuit)"],
   "method_removal", "reference",
   members(QC, ["qasm"], False) + members(INSTR, ["qasm"], True),
   "Before: `qc.qasm()`. After: `from qiskit import qasm2; qasm2.dumps(qc)`. "
   "Instruction.qasm() has no replacement (0.25 note: no replacement for an isolated instruction).",
   "qasm2.dumps output and the old QuantumCircuit.qasm() output may differ in layout (header and gate definitions); "
   "compare if the client relies on exact text.")

bc("`Clifford.table` property removed in 0.45.0 (deprecated in 0.24.0; absent at 1.3.2). The data is in "
   "the `tableau` attribute.",
   [note("0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml"),
    "source: symplectic/clifford.py at 1.3.2 documents and sets self.tableau; no `table` attribute"],
   "field_removal", "reference", members(CLIFFORD, ["table"], False),
   "Before: `cliff.table`. After: `cliff.tableau` (0.24 note: operate directly from tableau).",
   None)

bc("Class `qiskit.quantum_info.PauliTable` / `StabilizerTable` replaced by `PauliList`; the name `pauli_table` "
   "module is absent at 1.3.2.",
   [note("0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml")],
   None, "import", [T("qiskit.quantum_info.operators.symplectic.pauli_table"),
                    T("qiskit.quantum_info.operators.symplectic.stabilizer_table")],
   "Before: `from qiskit.quantum_info.operators.symplectic.pauli_table import PauliTable`. After: `from qiskit.quantum_info import PauliList`.")

bc("`Pauli` constructor: keyword and positional arguments `x`, `z` and `label` removed in 0.45.0 "
   "(deprecated in 0.17). `Pauli` now takes only `data`.",
   [note("0.45/remove_8070-09b64e3a2aca1c2d.yaml"),
    "source: symplectic/pauli.py at 0.25.0 still has x=None, z=None, label=None; at 0.45.0 and 1.3.2 only data"],
   "optional_param_removal", "call", members(["qiskit.quantum_info.Pauli", "qiskit.quantum_info.operators.Pauli",
                                             "qiskit.quantum_info.operators.symplectic.Pauli",
                                             "qiskit.quantum_info.operators.symplectic.pauli.Pauli"],
                                            ["__init__"], False),
   "Before: `Pauli(z, x)` / `Pauli(label='XYZ')`. After: `Pauli((z, x[, phase]))` or `Pauli('XYZ')` "
   "(0.45 note: the label is passed positionally).",
   None)

bc("`pauli_basis` keyword argument `pauli_list` removed in 0.45.0 (deprecated in 0.23.0). "
   "`pauli_basis` always returns a `PauliList`.",
   [note("0.23/fix-pauli-basis-dep-27c0a4506ad38d2c.yaml"),
    note("0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"),
    "source: symplectic/pauli_utils.py at 0.23.2 has pauli_list=None; at 1.3.2 pauli_basis(num_qubits, weight=False)"],
   "optional_param_removal", "call", [T(t) for t in PAULI_BASIS],
   "Before: `pauli_basis(n, pauli_list=True)`. After: `pauli_basis(n)` (already a PauliList).",
   None, {"keywords": ["pauli_list"]})

bc("`InstructionSet` constructor: positional/keyword argument `circuit_cregs` removed in 0.25.0 "
   "(deprecated in 0.19). Use `resource_requester`, which is keyword-only.",
   [note("0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml"),
    "source: circuit/instructionset.py at 0.23.2 __init__(self, circuit_cregs=None, *, resource_requester=None); at 1.3.2 __init__(self, *, resource_requester=None)"],
   "optional_param_removal", "call", [T(t, "__init__", False) for t in INSTRSET],
   "Before: `InstructionSet(circuit_cregs, resource_requester=f)`. After: `InstructionSet(resource_requester=f)` "
   "(0.25 note: pass a callable to resource_requester).",
   None)

bc("`qiskit.transpiler.passes.Unroller` pass removed in 1.0.0 (deprecated in 0.45.0). Its role is covered by "
   "UnrollCustomDefinitions with BasisTranslator (both exported at 1.3.2).",
   [note("0.45/deprecate-unroller-2081d35d6d83e7e9.yaml"),
    "source: transpiler/passes/basis/unroller.py at 0.23.2; absent at 1.3.2; 'unroller' is not a registered translation plugin at 1.3.2"],
   "class_removal", "reference",
   [T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller"),
    T("qiskit.transpiler.passes.basis.unroller.Unroller")],
   "Before: `PassManager([Unroller(basis)])`. After (0.45 note): `PassManager([UnrollCustomDefinitions(sel, basis_gates=basis), "
   "BasisTranslator(sel, target_basis=basis)])` with `sel = SessionEquivalenceLibrary` from qiskit.circuit.equivalence_library.",
   None)

bc("`translation_method='unroller'` (the 'unroller' translation plugin) removed from `transpile` and "
   "`generate_preset_pass_manager` in 1.0.0 (deprecated in 0.45.0). The plugin is not registered at 1.3.2.",
   [note("0.45/deprecate-unroller-2081d35d6d83e7e9.yaml"),
    "source: transpiler/preset_passmanagers/builtin_plugins.py has no 'unroller' plugin at 1.3.2 (the docstrings still list it)"],
   None, "call",
   [T(t) for t in TRANSPILE + PRESET_PM],
   "Before: `transpile(qc, translation_method='unroller')`. After: omit the argument or use 'translator' "
   "(the default plugin at 1.3.2; the 0.45 note says 'translator' works similarly and supports more targets).",
   "Only calls that pass translation_method are affected; the keyword filter is a superset. The 'translator' "
   "plugin's output is not identical to 'unroller' (0.45 note).",
   {"keywords": ["translation_method"]})

bc("`CXDirection` and `CheckCXDirection` transpiler passes removed in 0.45.0 (deprecated in 0.37). "
   "Replacements are `GateDirection` and `CheckGateDirection`.",
   [note("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"),
    "source: transpiler/passes/utils/cx_direction.py and check_cx_direction.py at 0.23.2; GateDirection and CheckGateDirection exported at 1.3.2"],
   "class_removal", "reference",
   [T("qiskit.transpiler.passes.CXDirection"), T("qiskit.transpiler.passes.utils.CXDirection"),
    T("qiskit.transpiler.passes.utils.cx_direction.CXDirection"),
    T("qiskit.transpiler.passes.CheckCXDirection"), T("qiskit.transpiler.passes.utils.CheckCXDirection"),
    T("qiskit.transpiler.passes.utils.check_cx_direction.CheckCXDirection")],
   "Before: `CXDirection(coupling_map)` / `CheckCXDirection(...)`. After: `GateDirection(coupling_map)` / "
   "`CheckGateDirection(...)` (0.45 note: use the more generic GateDirection pass).",
   None)

bc("`qiskit.transpiler.passes.BIPMapping` routing pass removed in 0.45.0 (deprecated in 0.43.0). "
   "It moved to the external plugin package `qiskit-bip-mapper`.",
   [note("0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"),
    note("0.24/deprecate-bip-mapping-f0025c4c724e1ec8.yaml")],
   "class_removal", "reference",
   [T("qiskit.transpiler.passes.BIPMapping"), T("qiskit.transpiler.passes.routing.BIPMapping"),
    T("qiskit.transpiler.passes.routing.bip_mapping.BIPMapping")],
   "Before: `BIPMapping(...)`. After: install `qiskit-bip-mapper` and use its plugin (the 0.45 note gives the repository URL).",
   "The plugin's pass name, constructor and the transpile routing_method keyword used to select it were not "
   "checked in this clone; the migration code is not in the sources.")

bc("`CouplingMap.subgraph` method removed in 0.45.0 (deprecated in 0.20). `CouplingMap.reduce` replaces it.",
   [note("0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"),
    "source: transpiler/coupling.py at 0.25.3 has subgraph; absent at 0.45.0 and 1.3.2; reduce(mapping) defined at 1.3.2"],
   "method_removal", "reference", members(COUPLING, ["subgraph"], False),
   "Before: `cmap.subgraph(nodes)`. After: `cmap.reduce(nodes)` (0.45 note; reduce returns a CouplingMap at 1.3.2).",
   "The note only says reduce 'can be used in place of' subgraph. The argument order and the mapping direction of reduce "
   "should be checked against the old call before it is treated as a drop-in.")

bc("`Target` constructor keyword `aquire_alignment` (misspelling) removed in 1.0.0 (deprecated in 0.24.0); use `acquire_alignment`.",
   [note("0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml"),
    "source: transpiler/target.py at 1.3.2 has acquire_alignment only; at 0.23.2 has aquire_alignment"],
   "optional_param_removal", "call", members(TARGET, ["__init__"], False),
   "Before: `Target(aquire_alignment=16)`. After: `Target(acquire_alignment=16)`.",
   None, {"keywords": ["aquire_alignment"]})

bc("`Target.aquire_alignment` attribute removed in 1.0.0 (deprecated in 0.24.0); use `Target.acquire_alignment`.",
   [note("0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml"),
    "source: transpiler/target.py at 1.3.2 defines acquire_alignment; no aquire_alignment"],
   "field_removal", "reference", members(TARGET, ["aquire_alignment"], False),
   "Before: `target.aquire_alignment`. After: `target.acquire_alignment`.",
   None)

bc("`DAGDepNode.condition` attribute removed in 0.24.0 (deprecated since 0.18). Read the condition from "
   "`node.op.condition` for op nodes.",
   ["releasenotes/notes/0.24/6110-709f6fa891bdb26b.yaml",
    "source: dagcircuit/dagdepnode.py at 0.23.3 defines condition; absent at 1.3.2 (op property defined)"],
   "field_removal", "reference", members(DAGDEP, ["condition"], False),
   "Before: `node.condition`. After: `node.op.condition` (note; check that the node is an op node).",
   "The 0.24 note text is partly garbled (it names DAGDepNode and DAGDepNode.op.condition); the op-node "
   "form is confirmed by the op property at 1.3.2 only.")

bc("`PolynomialPauliRotations.num_ancilla_qubits` property removed (deprecated in 0.16, removed in 0.45.0). "
   "The class now inherits `FunctionalPauliRotations.num_ancilla_qubits`, which returns 0, so reads "
   "return 0 silently instead of the number of ancillas.",
   [note("0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"),
    "source: circuit/library/arithmetic/polynomial_pauli_rotations.py at 0.25.3 overrides num_ancilla_qubits "
    "(returns num_ancillas); at 1.3.2 no override; functional_pauli_rotations.py returns 0"],
   "field_removal", "read", members(PPR, ["num_ancilla_qubits"], True),
   "Before: `ppr.num_ancilla_qubits`. After: `ppr.num_ancillas` (note; the 0.23 deprecation message says the same).",
   None)

bc("`IntegerComparator.num_ancilla_qubits` property removed in 1.0.0 (deprecated in 0.16). Unlike "
   "PolynomialPauliRotations, IntegerComparator no longer inherits the name, so reads raise AttributeError. "
   "Also listed in the 1.0 release note for #5079.",
   [note("1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"),
    "source: circuit/library/arithmetic/integer_comparator.py at 0.23.2 defines the deprecated property; "
    "absent at 1.3.2 (class derives from BlueprintCircuit, which has no num_ancilla_qubits)"],
   "field_removal", "read", members(ICMP, ["num_ancilla_qubits"], True),
   "Before: `cmp.num_ancilla_qubits`. After: `cmp.num_ancillas` (a QuantumCircuit property at 1.3.2, "
   "quantumcircuit.py; the 1.0 note's `num_ancilla` is a typo).",
   None)

bc("`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` methods removed in 1.0.0. "
   "Use `ScheduleBlock.parameters`.",
   [note("1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml")],
   "method_removal", "reference", members(PULSE_BLOCK, ["scoped_parameters", "search_parameters"], True),
   "Before: `sb.scoped_parameters()` / `sb.search_parameters(...)`. After: `sb.parameters` (note; see issue #11654).",
   None)

# ---------------------------------------------------------------- signature / keyword removals
bc("`plot_state_hinton`, `plot_state_paulivec`, `plot_bloch_multivector`, `plot_state_city` and "
   "`plot_state_qsphere` no longer accept the keyword `rho` (removed in 0.45.0). The density matrix is passed as `state`.",
   [note("0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"),
    "source: visualization/state_visualization.py at 0.23.2 has rho=None (hinton signature); at 1.3.2 hinton has only state, title, figsize, ax_real, ax_imag, *, filename"],
   "optional_param_removal", "call",
   [T(t) for ps in PLOT.values() for t in ps],
   "Before: `plot_state_hinton(rho=dm)`. After: `plot_state_hinton(state=dm)` (the note says rho was replaced by state).",
   None, {"keywords": ["rho"]})

bc("`QuantumCircuit.metadata` no longer accepts `None`: the setter raises TypeError (the 0.24.0 deprecation "
   "became an error). The getter always returns a dict.",
   ["releasenotes/notes/0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml",
    note("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),
    "source: circuit/quantumcircuit.py at 0.23.3 setter accepts None; at 1.3.2 setter raises TypeError unless dict"],
   None, "write", members(QC, ["metadata"], False),
   "Before: `qc.metadata = None`. After: `qc.metadata = {}` (0.24 note: set an empty dict).",
   "Only writes of None break; the locator cannot see the assigned value, so each write needs a check.")

bc("`BaseEstimator.__call__` and `BaseSampler.__call__` removed in 0.24.0 (deprecated in 0.22). "
   "Calling the primitive object directly no longer runs it.",
   [note("0.22/primitive-run-5d1afab3655330a6.yaml"),
    "source: primitives/base/base_estimator.py and base_sampler.py define __call__ at 0.23.3; absent at 0.24.0 and 1.3.2"],
   "method_removal", "reference",
   members(BASE_EST, ["__call__"], False) + members(BASE_SAMP, ["__call__"], False),
   "Before: `result = estimator(circuits, observables, parameters)`. After: "
   "`result = estimator.run(circuits, observables, parameter_values).result()` (0.22 note).",
   "The locator matches `.__call__(` method calls only. A direct call on an instance (`estimator(...)`) is not a "
   "method reference and must be found by reading the code that holds the instance.")

bc("`Estimator` and `Sampler` constructors no longer accept `circuits`, `observables` or `parameters` (removed in "
   "0.24.0, deprecated in 0.22). Their only argument is now keyword-only `options`.",
   [note("0.22/primitive-run-5d1afab3655330a6.yaml"),
    "source: primitives/estimator.py at 0.23.3 __init__(circuits, observables, parameters, options); at 1.3.2 __init__(self, *, options=None); "
    "sampler.py at 0.23.3 __init__(circuits, parameters, options); at 1.3.2 keyword-only options"],
   "optional_param_removal", "call", members(ESTIMATOR + SAMPLER, ["__init__"], False),
   "Before: `Estimator(circuits=qc, observables=op)` / `Sampler(circuits=qc)`. After: `Estimator()` / `Sampler()`, and "
   "pass circuits and observables to `run()` (0.22 note).",
   "Positional arguments to these constructors also break (options is keyword-only); parameters are passed as "
   "`parameter_values` to run().")

bc("`transpile` no longer broadcasts list arguments across circuits (removed in 0.25.0). "
   "A list passed for a non-circuit argument is no longer expanded per circuit.",
   [note("0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml"),
    "source: compiler/transpiler.py at 0.24.2 broadcasts list arguments (isinstance(value, list) branch); absent at 0.25.0 and 1.3.2"],
   None, "call", [T(t) for t in TRANSPILE],
   "Before: `transpile([qc]*3, coupling_map=[cm1, cm2, cm3])`. After: `[transpile(qc, coupling_map=cm) for cm in cms]` (0.25 note).",
   "Matches every transpile call. Only calls that pass a list for an argument other than circuits are affected; "
   "the code must be read for each match.")

bc("`SuzukiTrotter` with an odd `order` (greater than 1) raises ValueError: the odd-order path was a warning before 0.45.0 "
   "and is an error at 1.3.2 (symmetric product formulae are defined for even orders).",
   [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"),
    "releasenotes/notes/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml",
    "source: synthesis/evolution/suzuki_trotter.py at 1.3.2: 'if order > 1 and order % 2 == 1: raise ValueError'"],
   None, "call", [T(t) for t in SUZUKI],
   "Before: `SuzukiTrotter(order=3)`. After: use an even order (`order=2` or `order=4`).",
   "The matched pattern covers every SuzukiTrotter construction; only odd orders above 1 raise. Choosing the even "
   "order changes the product formula, so results may differ.")

bc("`PulseBackendConfiguration.control` no longer accepts `channel` (removed in 0.45.0, deprecated in 0.33). "
   "`control` takes qubits only.",
   [note("0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"),
    "source: providers/models/backendconfiguration.py at 0.23.2 control(self, qubits=None, channel=None); at 1.3.2 control(self, qubits=None)"],
   "optional_param_removal", "call",
   [T("qiskit.providers.models.PulseBackendConfiguration", "control", False),
    T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control", False)],
   "Before: `config.control(channel=ch)`. After: `config.control(qubits=[...])` (use the `qubits` argument, per the 0.45 note).",
   None, {"keywords": ["channel"]})

bc("`qiskit.qpy.dump` / `qiskit.qpy.interface.dump` no longer accept `circuits` (removed in 0.45.0, deprecated in 0.37). "
   "The first argument is `programs`.",
   [note("0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"),
    "source: qpy/interface.py at 1.3.2: dump(programs, file_obj, ...)"],
   "required_param_removal", "call",
   [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
   "Before: `dump(circuits=qc, file_obj=f)`. After: `dump(qc, f)` or `dump(programs=qc, file_obj=f)` (0.45 note: use programs).",
   None, {"keywords": ["circuits"]})

bc("`pulse.builder.build` no longer accepts `default_transpiler_settings` / `default_circuit_scheduler_settings` "
   "(removed in 1.0.0 with the legacy circuit-in-pulse commands).",
   [note("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"),
    "source: pulse/builder.py at 0.23.2 has both arguments on build(); absent at 1.3.2"],
   "optional_param_removal", "call", [T("qiskit.pulse.builder.build")],
   "Before: `pulse.build(backend, default_transpiler_settings=...)`. After: build the schedule directly; "
   "circuit-to-schedule conversion is done with `schedule(circuit, backend)` and `pulse.call(schedule)` (note example).",
   "Matches every build() call; only calls that pass the removed keywords are affected. Keyword filters need "
   "one keyword at a time, so none is applied.")

bc("Pulse builder functions removed in 1.0.0: `cx`, `u1`, `u2`, `u3`, `x`, `call_gate`, "
   "`active_transpiler_settings`, `transpiler_settings`, `circuit_scheduler_settings`. Absent at 1.3.2.",
   [note("1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"),
    "source: pulse/builder.py at 0.23.2 defines these functions; none is defined at 1.3.2"],
   "method_removal", "reference",
   [T("qiskit.pulse.builder." + f) for f in PULSE_BUILDER_REMOVED],
   "Before: `with pulse.build(backend) as s: pulse.x(0)`. After: build the schedule from a transpiled circuit: "
   "`sched = schedule(qc, backend)` and `with pulse.build(backend) as s: pulse.call(sched)` (note example).",
   "Replacements for the individual pulse-level gate calls (for example `pulse.x`) need the client's own pulse "
   "definitions; the note gives only the circuit route.")

bc("`PauliEvolutionGate`, `PauliFeatureMap` and `EvolvedOperatorAnsatz` use the sqrt(X) basis change for the Y "
   "diagonalisation at 1.3.0 (previously HS or RX(-pi/2)), so the circuits they build differ from 1.2.x "
   "(unitary-equivalent).",
   [note("1.3/pauli-evo-plugins-612850146c3f7d49.yaml")],
   None, "call",
   [T("qiskit.circuit.library.PauliEvolutionGate"), T("qiskit.circuit.library.pauli_evolution.PauliEvolutionGate"),
    T("qiskit.circuit.library.PauliFeatureMap"),
    T("qiskit.circuit.library.data_preparation.pauli_feature_map.PauliFeatureMap"),
    T("qiskit.circuit.library.EvolvedOperatorAnsatz")],
   "To keep the old circuits, build them with Qiskit 1.2 and save with qpy.dump, or add a TransformationPass "
   "that rewrites the basis change (note).",
   "Behaviour change with an unchanged signature; the match covers constructions, not the circuit output. Only "
   "clients that compare circuit text, or depend on the gate list, are affected.")

bc("Gate singletons (1.3.2 `SingletonGate`): instances of the standard-library gates returned by the default "
   "constructor are immutable. Assigning `label`, `condition`, `duration` or `unit` on them raises TypeError "
   "(0.45.0 change; Measure and Reset gained the same restriction in 1.0.0). The 0.45 note also lists "
   "`ctrl_state` for controlled gates; it is not located here.",
   [note("0.45/singletons-83782de8bd062cbc.yaml"),
    "source: circuit/singleton.py at 1.3.2 raises TypeError 'This ... object is immutable' for attribute writes"],
   None, "write",
   members(["qiskit.circuit.library." + g for g in SINGLETON_GATES] +
           ["qiskit.circuit.library.standard_gates." + g for g in SINGLETON_GATES],
           ["label", "condition", "duration", "unit"], False) +
   members(["qiskit.circuit.Measure", "qiskit.circuit.measure.Measure", "qiskit.circuit.Reset",
            "qiskit.circuit.reset.Reset"], ["label", "condition", "duration", "unit"], False),
   "Before: `g = XGate(); g.label = 'x'`. After: `g = XGate(label='x')` (label, duration and unit can be passed to the "
   "constructor and a mutable instance is returned), or `g = XGate().to_mutable(); g.label = 'x'` (0.45 note).",
   "The write patterns match writes on receivers traced to these classes. Only writes on the default singleton "
   "instance break; `XGate(label=...)` returns a mutable copy. Identity checks such as `type(XGate()) is XGate` "
   "are also changed but cannot be located by a pattern (not recorded as a pattern).")

# ---------------------------------------------------------------- environment / packaging (not locatable)
bc("Python 3.7 is no longer supported from Qiskit Terra 0.25.0 (end of life; warnings began in 0.23).",
   [note("0.25/drop-python3.7-8689e1fa349a49df.yaml"),
    "source: setup.py at 0.23.2 python_requires>=3.7"],
   None, "environment", None, "Clients on Python 3.7 must upgrade Python before moving to Qiskit 0.25.0 or later.")

bc("Python 3.8 is no longer supported from Qiskit 1.3.0 (deprecated in 1.1.0). The 1.3.2 package "
   "requires Python >=3.9.",
   [note("1.1/deprecate-3.8-a9db071fa3c85b1a.yaml"),
    note("1.3/py3.9-min-now-c9781484a0eb288e.yaml"),
    "source: pyproject.toml at 1.3.2 requires-python = \">=3.9\""],
   None, "environment", None, "Clients on Python 3.8 must move to Python 3.9 or later.")

bc("`symengine` is now a hard requirement on all platforms (Qiskit 1.0.0), with version >=0.11,<0.14 at 1.3.2. "
   "Previously it was optional and required only on platforms with prebuilt wheels.",
   [note("1.0/platform-support-f7f693aaf5dec044.yaml"),
    note("1.0/symengine_1-c907ed541eeb9a02.yaml"),
    "source: requirements.txt at 1.3.2 (symengine>=0.11,<0.14); at 0.23.2 symengine>=0.9 only on some platforms"],
   None, "environment", None,
   "Users on i686 Linux, 32-bit Windows and s390x need a symengine build from source (1.0 note).")

bc("`rustworkx` minimum version raised: >=0.12.0 at 0.23.2, 0.13.0 at 0.25.0, 0.14.0 at 1.0.0, and >=0.15.0 at 1.3.2.",
   [note("0.25/token-swapper-rustworkx-9e02c0ab67a59fe8.yaml"),
    note("1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"),
    "source: requirements.txt at 0.23.2 (rustworkx>=0.12.0) and at 1.3.2 (rustworkx>=0.15.0)"],
   None, "environment", None,
   "Clients that pin rustworkx below 0.15 cannot install Qiskit 1.3.2 with the default resolver.")

bc("`psutil` is no longer a dependency of Qiskit (removed in 1.0.0). `parallel_map` and transpile now use a "
   "default process count without psutil.",
   [note("1.0/psutil-dependancy-removed-bf5366f516d92378.yaml"),
    "source: requirements.txt at 0.23.2 lists psutil>=5; not listed at 1.3.2"],
   None, "environment", None,
   "Clients that imported psutil only via Qiskit must declare it themselves. Parallel process counts change (note).")

bc("Optional extras `toqm` and `bip-mapper` were removed (0.45.0): `pip install qiskit[toqm]` and `qiskit[bip-mapper]` "
   "are no longer defined.",
   [note("0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml"),
    note("0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml")],
   None, "environment", None,
   "Install the plugin packages directly (qiskit-toqm, qiskit-bip-mapper) per the notes.")

bc("Visualization functions `plot_gate_map`, `plot_coupling_map`, `plot_error_map` and `plot_circuit_layout` "
   "now require the external Graphviz program (0.45.0).",
   [note("0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml")],
   None, "environment", None,
   "Install Graphviz (https://graphviz.org/download/) on the system where these functions run.")

# ---------------------------------------------------------------- added after the variant-key note pass
bc("Top-level alias `qiskit.__qiskit_version__` removed in 1.0.0 (deprecated in 0.44.0). Absent at 1.3.2.",
   [note("1.0/__qiskit_version__11305-bcf134513641462b.yaml"),
    "source: qiskit/__init__.py at 0.23.2 defines __qiskit_version__; absent at 1.3.2"],
   "alias_removal", "reference", [T("qiskit.__qiskit_version__")],
   "Before: `qiskit.__qiskit_version__['qiskit-terra']`. After: `qiskit.__version__` (1.0 note); the other "
   "packages have their own `__version__`.",
   None)

bc("Top-level aliases `qiskit.Aer` and `qiskit.IBMQ` removed in 1.0.0 (deprecated in 0.46.0 and 0.40.0). "
   "Absent at 1.3.2.",
   [note("1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml"),
    note("1.0/remove-ibmq-4bb57a04991da9af.yaml"),
    "source: qiskit/__init__.py at 0.23.2 installs lazy Aer/IBMQ hooks; absent at 1.3.2"],
   "alias_removal", "reference", [T("qiskit.Aer"), T("qiskit.IBMQ")],
   "Before: `from qiskit import Aer`. After: `from qiskit_aer import Aer`. Before: `qiskit.IBMQ`. After: "
   "`qiskit_ibm_provider` (migration guide linked in the 1.0 note).",
   "The IBMQ-to-qiskit-ibm-provider mapping is per call and was not checked.")

bc("Import path `qiskit.providers.aer` removed in 1.0.0 (deprecated in 0.46.0). Use `qiskit_aer`.",
   [note("1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml")],
   None, "import", [T("qiskit.providers.aer")],
   "Before: `from qiskit.providers.aer import AerSimulator`. After: `from qiskit_aer import AerSimulator` "
   "(drop-in per the 1.0 note).",
   None)

bc("Module `qiskit.pulse.library.discrete` (the discrete pulse library) removed in 1.0.0 (deprecated in 0.46.0).",
   [note("1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml"),
    "source: qiskit/pulse/library/discrete.py at 0.23.2; absent at 1.3.2"],
   None, "import", [T("qiskit.pulse.library.discrete")],
   "Before: discrete pulses from `qiskit.pulse.library.discrete`. After: the SymbolicPulse counterpart in "
   "`qiskit.pulse.library` (1.0 note).",
   "The specific counterpart for each removed discrete pulse was not enumerated in this clone.")

bc("Names `Int1`, `Int2`, `BooleanFunction` and `classical_function` can no longer be imported from "
   "`qiskit.circuit` (removed in 1.0.0; the import was deprecated in 0.22). They live in "
   "`qiskit.circuit.classicalfunction`, which needs `tweedledum`.",
   [note("1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml"),
    note("0.22/begin-tweedledum-removal-25bb68fc72804f00.yaml")],
   "alias_removal", "reference",
   [T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"), T("qiskit.circuit.BooleanFunction"),
    T("qiskit.circuit.classical_function")],
   "Before: `from qiskit.circuit import classical_function`. After: `from qiskit.circuit.classicalfunction import "
   "classical_function` (1.0 note).",
   None)

bc("Import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and "
   "`qiskit.transpiler.passes.scheduling.rzx_templates` removed in 1.0.0.",
   [note("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),
    "source: scheduling/calibration_creators.py and rzx_templates.py at 0.23.2; absent at 1.3.2"],
   None, "import",
   [T("qiskit.transpiler.passes.scheduling.calibration_creators"),
    T("qiskit.transpiler.passes.scheduling.rzx_templates")],
   "Before: `from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder`. After: "
   "`from qiskit.transpiler.passes import RZXCalibrationBuilder` (also `rzx_templates`; 1.0 note).",
   None)

bc("Functions `num_to_latex_ket` and `numbers_to_latex_terms` in `qiskit.visualization.state_visualization` "
   "are absent at 1.3.2. The 1.0 note dates their removal to 0.40, but both are still defined at 0.23.2, so the "
   "removal falls in the (0.23.2, 1.3.2] range.",
   [note("1.0/fix_11143-d32a262538873a9d.yaml"),
    "source: visualization/state_visualization.py at 0.23.2 defines both; absent at 1.3.2"],
   "method_removal", "reference",
   [T("qiskit.visualization.state_visualization.num_to_latex_ket"),
    T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
   "No Qiskit replacement; the 1.0 note suggests SymPy's `nsimplify` and `latex`.",
   "Only the note's suggestion is recorded; no equivalent output was checked.")

bc("Functions `decompose_clifford` and `decompose_cnotdihedral` removed in 1.0.0 (deprecated earlier). "
   "Absent at 1.3.2.",
   [note("1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"),
    note("1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml"),
    "source: decompose_clifford exported by qiskit/quantum_info/__init__.py at 0.23.2; cnotdihedral_decompose.py at 0.23.2"],
   "method_removal", "reference",
   [T("qiskit.quantum_info.decompose_clifford"),
    T("qiskit.quantum_info.synthesis.clifford_decompose.decompose_clifford"),
    T("qiskit.quantum_info.synthesis.cnotdihedral_decompose.decompose_cnotdihedral")],
   "Before: `decompose_clifford(cliff)`. After: `qiskit.synthesis.synth_clifford_full(cliff)`. "
   "Before: `decompose_cnotdihedral(elem)`. After: `qiskit.synthesis.synth_cnotdihedral_full(elem)` (1.0 note).",
   "The new functions' return types were not compared with the old ones.")

bc("Class `qiskit.pulse.instructions.Call` removed in 1.0.0 (deprecated in 0.25.0). Absent at 1.3.2.",
   [note("1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"),
    note("0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml"),
    "source: pulse/instructions/call.py at 0.23.2; absent at 1.3.2"],
   "class_removal", "reference",
   [T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.instructions.call.Call")],
   "Before: `Call(subroutine)`. After: `qiskit.pulse.builder.call(...)` within an active builder context "
   "(0.25 note).",
   None)

bc("Class `qiskit.pulse.library.ParametricPulse` removed in 1.0.0 with all its subclasses (deprecated in 0.39). "
   "Absent at 1.3.2.",
   [note("1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"),
    "source: qiskit/pulse/library/__init__.py at 0.23.2 exports ParametricPulse; not at 1.3.2"],
   "class_removal", "reference", [T("qiskit.pulse.library.ParametricPulse")],
   "Before: subclass `ParametricPulse`. After: subclass `qiskit.pulse.SymbolicPulse` (1.0 note).",
   "Client-defined ParametricPulse subclasses must be rewritten by hand; the note gives no per-class mapping.")

bc("Legacy fake providers and backends removed from `qiskit.providers.fake_provider` in 1.0.0 (deprecated in 0.46.0): "
   "`FakeProvider`, `FakeProviderForBackendV2`, `FakeProviderFactory`, `FakeQasmSimulator`, `FakeJob`, `FakeQobj`, "
   "`FakeBackendV2`, `FakeBackendV2LegacyQubitProps`, `FakeBackend5QV2`, `FakeBackendSimple`, and every fake "
   "backend in `fake_provider.backends` (for example FakeNairobi-style names via the provider). "
   "`ConfigurableFakeBackend` removed in 1.0.0 too.",
   [note("1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml"),
    note("1.0/remove-configfake-c009f3d28b4fa12b.yaml"),
    "source: qiskit/providers/fake_provider/__init__.py at 0.23.2 exports these names; absent at 1.3.2 "
    "(GenericBackendV2 exported at 1.3.2 per the note)"],
   "class_removal", "reference",
   [T("qiskit.providers.fake_provider." + n) for n in
    ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeQasmSimulator", "FakeJob",
     "FakeQobj", "FakeBackendV2", "FakeBackendV2LegacyQubitProps", "FakeBackend5QV2", "FakeBackendSimple",
     "ConfigurableFakeBackend"]],
   "Before: `from qiskit.providers.fake_provider import FakeProvider; FakeProvider().get_backend('fake_ourense')`. "
   "After: `from qiskit_ibm_runtime.fake_provider import FakeProvider` (1.0 note). For the test-only BackendV2 fakes: "
   "`from qiskit.providers.fake_provider import GenericBackendV2; GenericBackendV2(num_qubits=5)` "
   "(results differ, per the note).",
   "Named fake backends (for example FakeSherbrooke) were not enumerated: move them with the provider to "
   "qiskit_ibm_runtime. ConfigurableFakeBackend has no replacement in the note except 'a suitable FakeBackend'.")

bc("Method `PrimitiveJob.submit` and `PrimitiveJob.wait_for_final_state` removed in 1.0.0 (deprecated in 0.46.0). "
   "They were not intended to be public.",
   [note("1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml"),
    note("0.24/primitive-job-submit-a7633872e2ae3c7b.yaml"),
    "source: primitives/primitive_job.py at 0.23.2 defines submit; absent at 1.3.2"],
   "method_removal", "reference",
   [T("qiskit.primitives.primitive_job.PrimitiveJob", "submit", False),
    T("qiskit.primitives.primitive_job.PrimitiveJob", "wait_for_final_state", False)],
   "No replacement is needed: call `result()` or `status()` on the job (the note says they were not public).",
   None)

bc("Properties `Bit.register` and `Bit.index` removed in 1.0.0 (deprecated in 0.25). The bit's register and index "
   "are only defined inside a circuit now.",
   [note("1.0/fixes_10744-83e5f33f5db74a22.yaml"),
    "source: circuit/bit.py at 0.23.2 defines register and index properties; no such definitions at 1.3.2"],
   "field_removal", "reference",
   members(["qiskit.circuit.Qubit", "qiskit.circuit.Clbit", "qiskit.circuit.bit.Bit"], ["register", "index"], False),
   "Before: `qubit.register`, `qubit.index`. After: `circuit.find_bit(qubit)` returns the registers and index (1.0 note).",
   None)

bc("Attribute `Register.name_format` removed in 1.0.0 (deprecated in 0.40.0). Register names are no longer restricted.",
   [note("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),
    "source: circuit/register.py at 0.23.2 defines name_format (deprecated); absent at 1.3.2"],
   "field_removal", "reference",
   members(["qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister", "qiskit.circuit.register.Register"],
           ["name_format"], False),
   "No replacement: the regular expression `[a-z][a-zA-Z0-9_]*` is no longer enforced (1.0 note).",
   None)

bc("Methods `QuantumRegister.qasm()` and `ClassicalRegister.qasm()` removed in 1.0.0 (an internal detail of the "
   "legacy exporter).",
   [note("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),
    "source: circuit/quantumregister.py and classicalregister.py at 0.23.2 define qasm(); absent at 1.3.2"],
   "method_removal", "reference",
   members(["qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister"], ["qasm"], False),
   "Before: `reg.qasm()`. After: export the circuit with `qiskit.qasm2.dumps(circuit)` (1.0 note).",
   None)

bc("Data attributes `QuantumCircuit.header` and `QuantumCircuit.extension_lib` removed in 1.0.0 (deprecated in 0.45.0).",
   [note("1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"),
    "source: circuit/quantumcircuit.py at 0.23.2 defines header and extension_lib; absent at 1.3.2"],
   "field_removal", "reference", members(QC, ["header", "extension_lib"], False),
   "No replacement (internal OpenQASM 2 exporter details); use `qiskit.qasm2.dumps` for export (1.0 note).",
   None)

bc("Magic methods `Clifford.__getitem__` and `Clifford.__setitem__` removed in 1.0.0 (deprecated in 0.44.0).",
   [note("1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml"),
    "source: quantum_info/operators/symplectic/clifford.py at 0.23.2 defines both; absent at 1.3.2"],
   "method_removal", "reference", members(CLIFFORD, ["__getitem__", "__setitem__"], False),
   "Before: `cliff[i]` / `cliff[i] = ...`. After: index or iterate through `cliff.tableau` (1.0 note).",
   "Subscript syntax is not a method reference; the locator matches explicit `.__getitem__(` calls only. "
   "Stage 2 must search `Clifford` subscripts by reading the code.")

bc("Passes `NoiseAdaptiveLayout` and `CrosstalkAdaptiveSchedule` removed in 1.0.0 (deprecated in 0.46.0), together with "
   "the `layout_method='noise_adaptive'` plugin.",
   [note("1.0/remove-old-noise-passes-7e157023a04f5f16.yaml"),
    "source: transpiler/passes/__init__.py at 0.23.2 exports both; absent at 1.3.2"],
   "class_removal", "reference",
   [T("qiskit.transpiler.passes.NoiseAdaptiveLayout"), T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")],
   "Before: `transpile(qc, backend, layout_method='noise_adaptive')`. After: `VF2Layout` / `VF2PostLayout` "
   "(1.0 note: they set a layout from backend noise).",
   "The VF2 passes choose layouts differently; results can differ.")

bc("Pass `LinearFunctionsSynthesis` removed in 1.0.0 (deprecated in 0.40.0). It was a thin wrapper around `HighLevelSynthesis`.",
   [note("1.0/rollup-removals-ce8326ea90c0ad99.yaml"),
    "source: transpiler/passes/__init__.py at 0.23.2 exports LinearFunctionsSynthesis; absent at 1.3.2"],
   "class_removal", "reference", [T("qiskit.transpiler.passes.LinearFunctionsSynthesis")],
   "Before: `PassManager([LinearFunctionsSynthesis()])`. After: `HighLevelSynthesis()` (1.0 note).",
   None)

bc("`DAGCircuit.apply_operation_back` and `apply_operation_front` no longer accept `None` for `qargs` or `cargs` "
   "(removed in 1.0.0; the 0.45.0 deprecation is now an error).",
   [note("1.0/remove-dag-none-be220777dc246803.yaml"),
    note("0.45/dag-deprecate-none-args-e6ef868148da275d.yaml")],
   None, "call",
   [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", False),
    T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", False)],
   "Before: `dag.apply_operation_back(op, None, None)`. After: `dag.apply_operation_back(op, (), ())` (the empty tuple, 1.0 note).",
   "Only calls that pass None for qargs or cargs break; the locator cannot see the argument value.")

bc("`PassManager.append` and `replace` no longer accept the keyword arguments `condition`, `do_while` and "
   "`max_iteration` (removed in 1.0.0; the flow-controller sugar was deprecated in 0.45.0).",
   [note("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"),
    note("0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"),
    "source: transpiler/passmanager.py at 0.23.2 append(...) has max_iteration; at 1.3.2 append(self, passes) only"],
   "optional_param_removal", "call",
   [T("qiskit.transpiler.PassManager", "append", False), T("qiskit.transpiler.PassManager", "replace", False),
    T("qiskit.transpiler.passmanager.PassManager", "append", False),
    T("qiskit.transpiler.passmanager.PassManager", "replace", False)],
   "Before: `pm.append(task, condition=f, do_while=g)`. After: `pm.append(ConditionalController(DoWhileController(task, "
   "do_while=g), condition=f))`, built from qiskit.passmanager (1.0 note).",
   "Matches every append/replace call; only calls passing these keywords break. A keyword filter needs one keyword at a "
   "time, so none is applied.")

bc("`PassManager.passes()` (list of dictionaries) removed in 1.0.0; `PassManager.append` on flow controllers removed too. "
   "Replacement for passes(): `pm.to_flow_controller().tasks`.",
   [note("1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"),
    "source: transpiler/passmanager.py at 0.23.2 defines passes(); absent at 1.3.2"],
   "method_removal", "reference",
   [T("qiskit.transpiler.PassManager", "passes", False), T("qiskit.transpiler.passmanager.PassManager", "passes", False),
    T("qiskit.passmanager.ConditionalController", "append", False),
    T("qiskit.passmanager.DoWhileController", "append", False),
    T("qiskit.passmanager.FlowControllerLinear", "append", False),
    T("qiskit.passmanager.flow_controllers.ConditionalController", "append", False),
    T("qiskit.passmanager.flow_controllers.DoWhileController", "append", False),
    T("qiskit.passmanager.flow_controllers.FlowControllerLinear", "append", False)],
   "Before: `pm.passes()`. After: `pm.to_flow_controller().tasks` (1.0 note). Before: `controller.append(task)`. After: pass all "
   "tasks to the controller's constructor (1.0 note).",
   None)

bc("`Estimator.run` no longer accepts a `PauliList` as observables (1.0.0); convert first with `SparsePauliOp(pauli_list)`.",
   [note("1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml")],
   None, "call",
   [T("qiskit.primitives.Estimator", "run", False), T("qiskit.primitives.estimator.Estimator", "run", False),
    T("qiskit.primitives.BaseEstimator", "run", False)],
   "Before: `estimator.run(circuits, pauli_list)`. After: `estimator.run(circuits, SparsePauliOp(pauli_list))` (1.0 note).",
   "Only PauliList observables break; the locator cannot see the argument type.")

bc("Keyword-default change in `convert_to_target`: `add_delay` now defaults to True (was False), and `filter_faulty` "
   "is a new keyword that defaults to True (1.0.0).",
   [note("1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"),
    "source: providers/backend_compat.py at 0.23.2 convert_to_target(..., add_delay=False); at 1.3.2 "
    "convert_to_target(..., add_delay=True, filter_faulty=True)"],
   "default_value_change", "call",
   [T("qiskit.providers.convert_to_target"), T("qiskit.providers.backend_compat.convert_to_target")],
   "To keep the old behaviour, pass `add_delay=False` and `filter_faulty=False` explicitly.",
   "The omits filter matches calls that do not pass add_delay positionally or by keyword; filter_faulty has no "
   "filter here (new default, so every call to convert_to_target is affected).",
   {"omits": [{"name": "add_delay", "position": 4}]})

bc("Preset pass managers changed their output in 1.0 and 1.1: no barriers before final measurements (1.0), no implicit "
   "`approximation_degree != 1.0` in `generate_preset_pass_manager` (1.0), and a reworked optimization level 2 (1.1).",
   [note("1.0/add-filter-op-nodes-aa024a0f1058e4b7.yaml"),
    note("1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml"),
    note("1.1/optimization-level2-2c8c1488173aed31.yaml")],
   None, "call", [T(t) for t in TRANSPILE + PRESET_PM],
   "No code change is required. To keep the old output, pin the release and save circuits with `qpy.dump` (1.1 note).",
   "Output circuits change; the locator matches every transpile and generate_preset_pass_manager call. Only "
   "circuits whose output is compared are affected.")

bc("`transpile` assumes the input qubits start in |0> from 1.3.0 (argument `qubits_initially_zero=True`).",
   [note("1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml")],
   None, "call", [T(t) for t in TRANSPILE],
   "To keep the previous assumption-free behaviour, pass `qubits_initially_zero=False`.",
   "Matches every transpile call; the change only matters for high-level synthesis with ancillas.")

bc("QPY payloads change: `qpy.dump` emits format version 11 by default from 1.0.0 and version 13 from 1.3.0. Payloads "
   "need the same or a newer Qiskit to load.",
   [note("1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml"),
    note("1.3/add-qpy-v13-3b22ae33045af6c1.yaml")],
   None, "call",
   [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
   "Pass the `version` argument of qpy.dump to emit an older format (1.3 note).",
   "Matches every dump call; only payloads that an older Qiskit must read are affected.")

bc("`QuantumVolume` circuits differ for a fixed seed (1.1.0 changed its random-number usage and dropped the internal "
   "gate labels; 1.3.0 changed the generator again).",
   [note("1.1/qv-perf-be76290f472e4777.yaml"),
    note("1.3/add-qv-function-a8990e248d5e7e1a.yaml")],
   None, "call",
   [T("qiskit.circuit.library.QuantumVolume"), T("qiskit.circuit.library.quantum_volume.QuantumVolume")],
   "To reproduce an old circuit, build it with the old release and save it with qpy.dump (1.3 note). Otherwise compare "
   "the unitaries if the client relies on seed-level reproducibility.",
   "Matches every QuantumVolume construction; only seeded reproducibility is affected.")

bc("`plot_histogram` no longer accepts a `QuasiDistribution`, `ProbDistribution` or a distribution dictionary as "
   "`data` (removed in 1.0.0). Use `plot_distribution` for those inputs.",
   [note("1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"),
    "source: visualization/counts_visualization.py exports plot_histogram at 1.3.2"],
   None, "call",
   [T("qiskit.visualization.plot_histogram"), T("qiskit.visualization.counts_visualization.plot_histogram")],
   "Before: `plot_histogram({'00': 512, '11': 500})`. After: `plot_distribution({'00': 512, '11': 500})` (1.0 note).",
   "Only distribution-typed `data` breaks; counts dictionaries of the histogram kind are still valid.")

bc("`DAGOpNode.op` is no longer a shared reference to the DAG's data (1.2 and 1.3): assigning `node.op = ...` on a node "
   "returned by a DAG method is unsound and no longer supported. Use `DAGCircuit.substitute_node`.",
   [note("1.3/dag-oxide-60b3d7219cb21703.yaml")],
   None, "write",
   [T("qiskit.dagcircuit.DAGOpNode", "op", False)],
   "Before: `for node in dag.op_nodes(): node.op = new_op`. After: `for node in dag.op_nodes(): dag.substitute_node(node, new_op)` "
   "(1.3 note).",
   "Matches writes on receivers traced to DAGOpNode only; nodes from DAG methods are often untraced.")

bc("Top-level package `qiskit` metapackage removed in 1.0 (`qiskit-terra` is now the `qiskit` distribution): "
   "upgrading in place to 1.0 is not supported; a fresh virtual environment is required.",
   [note("1.0/terra-nullius-7ef598626d8118c1.yaml")],
   None, "environment", None,
   "Create a new virtual environment and run `pip install 'qiskit>=1.0'`; replace `qiskit-terra` dependencies with `qiskit` (1.0 note).")

bc("Namespace extension hooks for `qiskit` and `qiskit.providers` removed in 1.0 (deprecated 0.44). External packages "
   "that import `qiskit.x` as a namespace extension must use their own namespace.",
   [note("1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml"),
    note("0.25/deprecate-namespace-a2ac600f140755e2.yaml")],
   None, "environment", None,
   "Move the package to its own namespace (for example `mypkg.x` instead of `qiskit.x`), per the 1.0 note.")

# ---------------------------------------------------------------- write out
OUT_DOC = {"breaking_changes": BCS}
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(OUT_DOC, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(f"wrote {len(BCS)} BCs to {OUT}")
