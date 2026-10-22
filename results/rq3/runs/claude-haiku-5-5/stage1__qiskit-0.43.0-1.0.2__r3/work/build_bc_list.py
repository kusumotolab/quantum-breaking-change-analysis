#!/usr/bin/env python3
"""Author work_dir/bc_final_list.json for qiskit 0.43.0 (terra 0.24.0) -> 1.0.2.

Scratch helper. The breaking-change content is written here as data; every entry
was checked against the library clone (tags 0.24.0 and 1.0.2) before it was
included. Run with the skill's Python from work_dir:  python build_bc_list.py
"""
import json
from pathlib import Path

WORK = Path(__file__).resolve().parent
OLD, NEW = "0.24.0", "1.0.2"
N = "releasenotes/notes/"

# Fake backends/providers present at 0.24.0 and absent at 1.0.2 (class-name diff of
# qiskit/providers/fake_provider/**), exported from qiskit.providers.fake_provider at 0.24.0.
FAKE_SPECIAL = ["FakeBackend5QV2", "FakeBackendSimple", "FakeBackendV2LegacyQubitProps"]
FAKE_PROVIDER_GROUP = ["ConfigurableFakeBackend", "FakeJob", "FakeProvider",
                       "FakeProviderFactory", "FakeProviderForBackendV2",
                       "FakeQasmSimulator", "FakeQobj"]
FAKE_NAMED = """FakeAlmaden FakeAlmadenV2 FakeArmonk FakeArmonkV2 FakeAthens FakeAthensV2
FakeAuckland FakeBelem FakeBelemV2 FakeBoeblingen FakeBoeblingenV2 FakeBogota FakeBogotaV2
FakeBrooklyn FakeBrooklynV2 FakeBurlington FakeBurlingtonV2 FakeCairo FakeCairoV2 FakeCambridge
FakeCambridgeAlternativeBasis FakeCambridgeV2 FakeCasablanca FakeCasablancaV2 FakeEssex
FakeEssexV2 FakeGeneva FakeGuadalupe FakeGuadalupeV2 FakeHanoi FakeHanoiV2 FakeJakarta
FakeJakartaV2 FakeJohannesburg FakeJohannesburgV2 FakeKolkata FakeKolkataV2 FakeLagos FakeLagosV2
FakeLima FakeLimaV2 FakeLondon FakeLondonV2 FakeManhattan FakeManhattanV2 FakeManila FakeManilaV2
FakeMelbourne FakeMelbourneV2 FakeMontreal FakeMontrealV2 FakeMumbai FakeMumbaiFractionalCX
FakeMumbaiV2 FakeNairobi FakeNairobiV2 FakeOslo FakeOurense FakeOurenseV2 FakeParis FakeParisV2
FakePerth FakePoughkeepsie FakePoughkeepsieV2 FakePrague FakeQuito FakeQuitoV2 FakeRochester
FakeRochesterV2 FakeRome FakeRomeV2 FakeRueschlikon FakeSantiago FakeSantiagoV2 FakeSherbrooke
FakeSingapore FakeSingaporeV2 FakeSydney FakeSydneyV2 FakeTenerife FakeTokyo FakeToronto
FakeTorontoV2 FakeValencia FakeValenciaV2 FakeVigo FakeVigoV2 FakeWashington FakeWashingtonV2
FakeYorktown FakeYorktownV2""".split()

# Standard gates made singletons in 1.0 (release note singletons-83782de8bd062cbc.yaml).
# Both entry points, qiskit.circuit.library.X and qiskit.circuit.library.standard_gates.X, export them.
SINGLETON_GATES = """DCXGate ECRGate HGate IGate iSwapGate SGate SdgGate SwapGate SXGate SXdgGate TGate
TdgGate XGate RCCXGate RC3XGate YGate ZGate CHGate CSGate CSdgGate CSwapGate CSXGate CXGate
CCXGate C3SXGate C3XGate C4XGate CYGate CZGate""".split()
CONTROLLED_SINGLETONS = set("""CHGate CSGate CSdgGate CSwapGate CSXGate CXGate CCXGate C3SXGate
C3XGate C4XGate CYGate CZGate""".split())

PULSE_BUILDER_REMOVED = ["call_gate", "cx", "u1", "u2", "u3", "x",
                         "active_transpiler_settings", "active_circuit_scheduler_settings",
                         "transpiler_settings", "circuit_scheduler_settings"]

CONVERTER_METHODS = [
    ("InstructionToQobjConverter", ["convert_acquire", "convert_bundled_acquires",
                                    "convert_set_frequency", "convert_shift_frequency",
                                    "convert_set_phase", "convert_shift_phase", "convert_delay",
                                    "convert_play", "convert_snapshot"]),
    ("QobjToInstructionConverter", ["convert_acquire", "convert_set_phase", "convert_shift_phase",
                                    "convert_set_frequency", "convert_shift_frequency",
                                    "convert_delay", "bind_pulse", "convert_parametric",
                                    "convert_snapshot"]),
]


def T(fqn, member=None, uncertain=False):
    """A Changed_object target. Member targets always carry an explicit `uncertain`."""
    t = {"fqn": fqn}
    if member is not None:
        t["member"] = member
        t["uncertain"] = bool(uncertain)
    return t


def CO(kind, targets=None, arg_filters=None):
    co = {"type": kind}
    if targets is not None:
        co["targets"] = targets
    if arg_filters:
        co["argFilters"] = arg_filters
    return co


def KW(*names):
    return {"keywords": list(names)}


def OMIT(name, pos):
    return {"omits": [{"name": name, "position": pos}]}


def R(*refs):
    return list(refs)


BCS = []


def add(bc_type, co, desc, adapt, refs, flag=False, info=""):
    if bool(info.strip()) != flag:
        raise SystemExit(f"BC {len(BCS)}: RequireInfo must be set exactly when flagged")
    BCS.append({
        "Id": len(BCS),
        "Reference": refs,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info,
    })


QC = "qiskit.circuit.QuantumCircuit"

# ================================================================ top-level names
add("method_removal", CO("reference", [T("qiskit.execute"), T("qiskit.execute_function")]),
    f"`qiskit.execute` was removed. At {OLD}, `qiskit/__init__.py:96` re-exports it from "
    "`qiskit.execute_function`; neither name exists at 1.0.2.",
    "Before: `job = execute(circuit, backend)`\n"
    "After: `new_circuit = transpile(circuit, backend)`; `job = backend.run(new_circuit)`. "
    "Primitive form: `BackendSampler(backend).run(circuit)`.",
    R(N + "1.0/remove-execute-699e9aca1662c174.yaml", f"qiskit/__init__.py@{OLD}:96"))

add("alias_removal", CO("reference", [T("qiskit.BasicAer")]),
    f"`qiskit.BasicAer` is no longer bound by the `qiskit` module (bound at {OLD}, "
    "`qiskit/__init__.py:90`), following the removal of the basicaer provider.",
    "Before: `from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator')`\n"
    "After: `from qiskit.providers.basic_provider import BasicProvider; "
    "BasicProvider().get_backend('basic_simulator')`. Statevector: `Statevector(qc)`; "
    "unitary: `Operator(qc).data`.",
    R(N + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", f"qiskit/__init__.py@{OLD}:90"))

add(None, CO("import", [T("qiskit.providers.basicaer")]),
    f"The `qiskit.providers.basicaer` module (present at {OLD}) was removed, with BasicAerProvider, "
    "BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy and StatevectorSimulatorPy.",
    "Before: `from qiskit.providers.basicaer import QasmSimulatorPy`\n"
    "After: `from qiskit.providers.basic_provider import BasicSimulator`. BasicAerProvider -> "
    "BasicProvider; BasicAerJob -> BasicProviderJob; statevector/unitary simulators -> "
    "`Statevector` / `Operator` in `qiskit.quantum_info`.",
    R(N + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", f"qiskit/providers/basicaer/__init__.py@{OLD}"))

add("alias_removal", CO("reference", [T("qiskit.Aer")]),
    f"`qiskit.Aer` was a lazy alias at {OLD} (`qiskit/__init__.py:107`, the Aer wrapper) and is not "
    "bound at 1.0.2.",
    "Before: `from qiskit import Aer`\nAfter: `from qiskit_aer import Aer` (drop-in, per the release note).",
    R(N + "1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml", f"qiskit/__init__.py@{OLD}:107"))

add("alias_removal", CO("reference", [T("qiskit.IBMQ")]),
    f"`qiskit.IBMQ` was a lazy alias at {OLD} (`qiskit/__init__.py:149`) for "
    "`qiskit.providers.ibmq.IBMQ`; it is not bound at 1.0.2.",
    "Migrate to the `qiskit-ibm-provider` package (migration guide: "
    "https://github.com/Qiskit/qiskit-ibm-provider/blob/stable/0.6/docs/tutorials/Migration_Guide_from_qiskit-ibmq-provider.ipynb).",
    R(N + "1.0/remove-ibmq-4bb57a04991da9af.yaml", f"qiskit/__init__.py@{OLD}:149"),
    flag=True,
    info="The qiskit_ibm_provider call that replaces IBMQ is not in this repository and the external "
         "migration guide was not read; no Before -> After is confirmed.")

add(None, CO("import", [T("qiskit.providers.aer"), T("qiskit.providers.ibmq")]),
    "Importing `qiskit.providers.aer` and `qiskit.providers.ibmq` stops working. Neither path is in the "
    f"qiskit repository at {OLD} or {NEW}; they were provided by external packages that extended the "
    "`qiskit` and `qiskit.providers` namespaces, a hook removed in 1.0.",
    "Before: `from qiskit.providers.aer import AerSimulator`\nAfter: `from qiskit_aer import AerSimulator`. "
    "IBMQ users: `qiskit_ibm_provider`.",
    R(N + "1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml", N + "1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml"))

add("alias_removal", CO("reference", [T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"),
                                      T("qiskit.circuit.BooleanFunction"),
                                      T("qiskit.circuit.classical_function")]),
    f"`Int1`, `Int2`, `BooleanFunction` and `classical_function` can no longer be imported from "
    f"`qiskit.circuit` (lazily exported at {OLD}, `qiskit/circuit/__init__.py:358`).",
    "Before: `from qiskit.circuit import classical_function`\n"
    "After: `from qiskit.circuit.classicalfunction import classical_function` (needs `tweedledum`).",
    R(N + "1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml", f"qiskit/circuit/__init__.py@{OLD}:358"))

add(None, CO("reference", [T("qiskit.__qiskit_version__")]),
    f"`qiskit.__qiskit_version__` was removed (defined at {OLD}, `qiskit/__init__.py:103`).",
    "Use `qiskit.__version__`.",
    R(N + "1.0/__qiskit_version__11305-bcf134513641462b.yaml", f"qiskit/__init__.py@{OLD}:103"))

add(None, CO("import", [T("qiskit.util")]),
    f"The `qiskit.util` module (a shim present at {OLD}, `qiskit/util.py`) was removed.",
    "Before: `from qiskit.util import ...`\nAfter: `from qiskit.utils import ...`.",
    R(N + "0.25/remove-util-3cd9eae2efc95176.yaml", f"qiskit/util.py@{OLD}"))

add(None, CO("import", [T("qiskit.test")]),
    f"The `qiskit.test` package (present at {OLD}) is no longer public, including the `qiskit.test.mock` "
    "import path (deprecated in 0.37).",
    "No alternative is provided: keep equivalent helpers in your own test harness. For mock backends, "
    "use the remaining `qiskit.providers.fake_provider` classes or `GenericBackendV2`.",
    R(N + "1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml", N + "1.0/remove-ibmq-4bb57a04991da9af.yaml",
      f"qiskit/test/__init__.py@{OLD}"))

# ================================================================ packages removed
add(None, CO("import", [T("qiskit.algorithms")]),
    f"The `qiskit.algorithms` package (present at {OLD}) was removed; the primitive-based algorithms "
    "moved to the standalone `qiskit_algorithms` package.",
    "Before: `from qiskit.algorithms import VQE`\nAfter: install `qiskit-algorithms`, then "
    "`from qiskit_algorithms import VQE` (imports change from `qiskit.algorithms` to `qiskit_algorithms`).",
    R(N + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", N + "0.25/deprecate-algorithms-7149dee2da586549.yaml"))

add(None, CO("import", [T("qiskit.opflow")]),
    f"The `qiskit.opflow` package (present at {OLD}) was removed.",
    "The Opflow Migration Guide (https://qisk.it/opflow_migration) gives the mapping; a copy of the guide "
    f"is in the old tree at docs/migration_guides/opflow_migration.rst ({OLD}).",
    R(N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", f"docs/migration_guides/opflow_migration.rst@{OLD}"),
    flag=True,
    info="No Before -> After was taken from the guide for this stage; the replacement APIs are not "
         "confirmed from 1.0.2 source. The guide must be read to fill in the mapping.")

add(None, CO("import", [T("qiskit.extensions")]),
    f"The `qiskit.extensions` package (present at {OLD}) was removed.",
    "Before: `from qiskit.extensions import UnitaryGate, Isometry, Initialize, UCGate`\n"
    "After: the same names come from `qiskit.circuit.library` (UnitaryGate, Isometry, Initialize, UCGate, "
    "UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, DiagonalGate, HamiltonianGate). "
    "`SingleQubitUnitary` -> `UnitaryGate`; `Snapshot` -> Aer save instructions.",
    R(N + "1.0/remove-extensions-ce520ba419c93c58.yaml", N + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml"))

add(None, CO("import", [T("qiskit.tools")]),
    f"The `qiskit.tools` package (present at {OLD}) was removed: its visualization, events, progressbar, "
    "jupyter and monitor modules. `parallel_map` moved to `qiskit.utils`.",
    "Before: `from qiskit.tools.visualization import plot_histogram`\nAfter: `from qiskit.visualization import plot_histogram`. "
    "Before: `from qiskit.tools import parallel_map`\nAfter: `from qiskit.utils import parallel_map`. "
    "Progress bars: use `tqdm`. Jupyter widgets: `qiskit_ibm_provider.jupyter`.",
    R(N + "1.0/remove-tools-2d13fc5ec1f45336.yaml", N + "1.0/remove-ibmq-4bb57a04991da9af.yaml",
      f"qiskit/tools/__init__.py@{OLD}"))

add(None, CO("import", [T("qiskit.qasm")]),
    f"The legacy OpenQASM 2 parser package `qiskit.qasm` (present at {OLD}) was removed.",
    "Use `qiskit.qasm2` (`load`, `loads`, `dump`, `dumps`).",
    R(N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", f"qiskit/qasm/__init__.py@{OLD}"))

add("method_removal", CO("reference", [T("qiskit.converters.ast_to_dag")]),
    f"`qiskit.converters.ast_to_dag` was removed; it converted the legacy `qiskit.qasm` AST "
    f"(exported at {OLD}, `qiskit/converters/__init__.py:38`).",
    "Before: `dag = ast_to_dag(parsed)`\nAfter: `qc = QuantumCircuit.from_qasm_str(src)`; `dag = circuit_to_dag(qc)`.",
    R(N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", f"qiskit/converters/__init__.py@{OLD}:38"))

add(None, CO("import", [T("qiskit.providers.fake_provider.backends"),
                        T("qiskit.providers.fake_provider.fake_backend_v2"),
                        T("qiskit.providers.fake_provider.fake_qasm_simulator"),
                        T("qiskit.providers.fake_provider.fake_job"),
                        T("qiskit.providers.fake_provider.fake_qobj"),
                        T("qiskit.providers.fake_provider.fake_provider"),
                        T("qiskit.providers.fake_provider.fake_mumbai_v2"),
                        T("qiskit.providers.fake_provider.utils.configurable_backend")]),
    f"The fake-backend submodules present at {OLD} were removed: `backends`, `fake_backend_v2`, "
    "`fake_qasm_simulator`, `fake_job`, `fake_qobj`, `fake_provider`, `fake_mumbai_v2` and "
    "`utils.configurable_backend`. The `fake_provider` package itself stays (V1 base classes, "
    "`GenericBackendV2`).",
    "Import the IBM snapshot backends and providers from `qiskit_ibm_runtime.fake_provider`.",
    R(N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", f"qiskit/providers/fake_provider/__init__.py@{OLD}"))

add("class_removal", CO("reference", [T(f"qiskit.providers.fake_provider.{n}") for n in FAKE_NAMED]),
    f"The named IBM snapshot fake backends present at {OLD} in `qiskit.providers.fake_provider` (V1 classes such as "
    "FakeManila and V2 classes such as FakeManilaV2, and FakeMumbaiFractionalCX / FakeCambridgeAlternativeBasis) "
    f"were removed. {NEW} keeps only the V1 base classes, the V1 Fake5Q/Fake20Q/Fake7QPulse/Fake27QPulse/Fake127QPulse "
    "backends, and `GenericBackendV2`.",
    "Before: `from qiskit.providers.fake_provider import FakeManilaV2`\n"
    "After: `from qiskit_ibm_runtime.fake_provider import FakeManilaV2` (same class names, new package).",
    R(N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", f"qiskit/providers/fake_provider/__init__.py@{OLD}"))

add("class_removal", CO("reference", [T(f"qiskit.providers.fake_provider.{n}") for n in FAKE_SPECIAL + ["FakeBackendV2"]]),
    f"The special-purpose V2 test backends were removed: FakeBackend5QV2, FakeBackendSimple, "
    f"FakeBackendV2LegacyQubitProps and FakeBackendV2 (not re-exported by `fake_provider` at {NEW}; the class still "
    "exists in `fake_provider/fake_backend.py`).",
    "Before: `backend = FakeBackend5QV2()`\nAfter: `backend = GenericBackendV2(num_qubits=5)`. The release note "
    "says the generic backend produces different results.",
    R(N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", f"qiskit/providers/fake_provider/fake_backend_v2.py@{OLD}"),
    flag=True,
    info="The note gives a GenericBackendV2 mapping only for FakeBackend5QV2; FakeBackendSimple, "
         "FakeBackendV2LegacyQubitProps and FakeBackendV2 have no stated replacement.")

add("class_removal", CO("reference", [T(f"qiskit.providers.fake_provider.{n}") for n in FAKE_PROVIDER_GROUP]),
    "The fake providers and the job/qobj/simulator helpers were removed: FakeProvider, FakeProviderFactory, "
    "FakeProviderForBackendV2, FakeQasmSimulator, FakeJob, FakeQobj and ConfigurableFakeBackend.",
    "FakeProvider and its factories: `from qiskit_ibm_runtime.fake_provider import FakeProvider`. "
    "ConfigurableFakeBackend: 'a suitable FakeBackend can be used' (release note 1.0 remove-configfake).",
    R(N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", N + "1.0/remove-configfake-c009f3d28b4fa12b.yaml",
      f"qiskit/providers/fake_provider/__init__.py@{OLD}"),
    flag=True,
    info="No replacement is stated for FakeJob, FakeQobj or FakeQasmSimulator; ConfigurableFakeBackend's "
         "replacement is only 'a suitable FakeBackend'.")

add(None, CO("import", [T("qiskit.transpiler.synthesis")]),
    f"The `qiskit.transpiler.synthesis` package (present at {OLD}) was removed.",
    "`aqc` -> `qiskit.synthesis.unitary.aqc`; `AQCSynthesisPlugin` -> "
    "`qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin`; `graysynth` -> "
    "`qiskit.synthesis.synth_cnot_phase_aam`; `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`.",
    R(N + "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml", f"qiskit/transpiler/synthesis/__init__.py@{OLD}:16"))

add(None, CO("import", [T("qiskit.transpiler.runningpassmanager"), T("qiskit.transpiler.fencedobjs")]),
    f"The modules `qiskit.transpiler.runningpassmanager` (RunningPassManager, FlowControllerLinear, "
    f"DoWhileController, ConditionalController) and `qiskit.transpiler.fencedobjs` (FencedObject, "
    f"FencedPropertySet, FencedDAGCircuit) present at {OLD} were removed.",
    "Before: `from qiskit.transpiler.runningpassmanager import ConditionalController`\n"
    "After: `from qiskit.passmanager import ConditionalController`. No fenced-object replacement is needed.",
    R(N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", N + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml",
      f"qiskit/transpiler/runningpassmanager.py@{OLD}"))

add(None, CO("import", [T("qiskit.transpiler.passes.scheduling.rzx_templates")]),
    f"The module `qiskit.transpiler.passes.scheduling.rzx_templates` (present at {OLD}) was removed.",
    "Before: `from qiskit.transpiler.passes.scheduling.rzx_templates import rzx_templates`\n"
    "After: `from qiskit.transpiler.passes import rzx_templates`.",
    R(N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", f"qiskit/transpiler/passes/scheduling/rzx_templates.py@{OLD}"))

add(None, CO("import", [T("qiskit.circuit.qpy_serialization")]),
    f"The module `qiskit.circuit.qpy_serialization` (present at {OLD}) was removed.",
    "Use `qiskit.qpy` (`qiskit.qpy.dump`, `qiskit.qpy.load`).",
    R(N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", f"qiskit/circuit/qpy_serialization.py@{OLD}"))

add(None, CO("import", [T("qiskit.visualization.qcstyle")]),
    f"The module `qiskit.visualization.qcstyle` (present at {OLD}) was removed.",
    "Use `qiskit.visualization.circuit.qcstyle`.",
    R(N + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", f"qiskit/visualization/qcstyle.py@{OLD}"))

add(None, CO("import", [T("qiskit.visualization.pulse")]),
    f"The `qiskit.visualization.pulse` package (present at {OLD}) was removed: the pulse matplotlib "
    "drawers, the interpolation helpers and their style modules.",
    "Use `qiskit.visualization.pulse_drawer` for pulse visualization.",
    R(N + "1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", f"qiskit/visualization/pulse/__init__.py@{OLD}"))

add(None, CO("import", [T("qiskit.quantum_info.operators.pauli"),
                        T("qiskit.quantum_info.operators.symplectic.pauli_table"),
                        T("qiskit.quantum_info.operators.symplectic.stabilizer_table")]),
    f"Imports from `qiskit.quantum_info.operators.pauli`, `...symplectic.pauli_table` and "
    f"`...symplectic.stabilizer_table` stopped working (modules present at {OLD}).",
    "Before: `from qiskit.quantum_info.operators.pauli import Pauli`\nAfter: `from qiskit.quantum_info import Pauli`.",
    R(N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", N + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml"))

add(None, CO("import", [T("qiskit.scheduler.utils")]),
    f"The `qiskit.scheduler.utils` module (present at {OLD}) was removed.",
    "`format_meas_map` -> `qiskit.pulse.utils.format_meas_map`; `measure` -> `qiskit.pulse.macros.measure`; "
    "`measure_all` -> `qiskit.pulse.macros.measure_all`.",
    R(N + "0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml", f"qiskit/scheduler/utils.py@{OLD}"))

add(None, CO("import", [T("qiskit.utils.arithmetic"), T("qiskit.utils.circuit_utils"),
                        T("qiskit.utils.entangler_map"), T("qiskit.utils.name_unnamed_args"),
                        T("qiskit.utils.validation"), T("qiskit.utils.algorithm_globals"),
                        T("qiskit.utils.quantum_instance"), T("qiskit.utils.backend_utils"),
                        T("qiskit.utils.mitigation"), T("qiskit.utils.measurement_error_mitigation"),
                        T("qiskit.utils.run_circuits")]),
    f"The utility modules under `qiskit.utils` present at {OLD} were removed: arithmetic, circuit_utils, "
    "entangler_map, name_unnamed_args, validation, algorithm_globals, quantum_instance, backend_utils, "
    "mitigation, measurement_error_mitigation and run_circuits.",
    "Algorithm utilities: `qiskit_algorithms.utils`. QuantumInstance-based execution: the primitives "
    "(`qiskit.primitives.Sampler` / `Estimator`).",
    R(N + "1.0/remove-algorithm-utils-707648b69af439dc.yaml", N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"),
    flag=True,
    info="The QuantumInstance -> primitives mapping is only in the QuantumInstance migration guide "
         "(docs/migration_guides/qi_migration.rst at 0.24.0), which was not transcribed; the replacement "
         "call for each removed utility is not confirmed from 1.0.2 source.")

add("class_removal", CO("reference", [T("qiskit.utils.QuantumInstance")]),
    f"`qiskit.utils.QuantumInstance` (exported at {OLD}, `qiskit/utils/__init__.py:69`) was removed.",
    "Use `qiskit.primitives` (`Sampler`, `Estimator`) in place of QuantumInstance-based execution.",
    R(N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", f"qiskit/utils/quantum_instance.py@{OLD}"),
    flag=True,
    info="No single replacement call is confirmed from 1.0.2 source; see the QuantumInstance migration guide.")

# ================================================================ circuit
add("method_removal", CO("reference", [T(QC, "cnot", True), T(QC, "toffoli", True), T(QC, "fredkin", True),
                                       T(QC, "mct", True), T(QC, "i", True)]),
    f"Duplicate gate methods on `QuantumCircuit` were removed: `cnot`, `toffoli`, `fredkin`, `mct` and `i` "
    f"(defined at {OLD}, `quantumcircuit.py`; absent at {NEW}).",
    "Before: `qc.cnot(0, 1)`; `qc.toffoli(0, 1, 2)`; `qc.fredkin(0, 1, 2)`; `qc.mct([0, 1], 2)`; `qc.i(0)`\n"
    "After: `qc.cx(0, 1)`; `qc.ccx(0, 1, 2)`; `qc.cswap(0, 1, 2)`; `qc.mcx([0, 1], 2)`; `qc.id(0)`.",
    R(N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", N + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml"))

add("method_removal", CO("reference", [T(QC, "bind_parameters", True)]),
    f"`QuantumCircuit.bind_parameters` was removed (defined at {OLD}; absent at {NEW}).",
    "Before: `qc.bind_parameters(values)`\nAfter: `qc.assign_parameters(values)` (drop-in, same defaults).",
    R(N + "1.0/remove-bind-parameters-13da38072c28a881.yaml", N + "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml"))

add("method_removal", CO("reference", [T(QC, "qasm", True)]),
    f"`QuantumCircuit.qasm()` was removed (defined at {OLD}; absent at {NEW}).",
    "Before: `qc.qasm()`\nAfter: `qiskit.qasm2.dumps(qc)` (or `qiskit.qasm2.dump(qc, file)`).",
    R(N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"))

add("method_removal", CO("reference", [T("qiskit.circuit.Instruction", "qasm", True),
                                       T("qiskit.circuit.Gate", "qasm", True)]),
    f"`Instruction.qasm` and its subclass overrides were removed (defined at {OLD}, `instruction.py`; "
    "no `def qasm(` remains anywhere in the 1.0.2 tree).",
    "There is no per-instruction replacement: export the whole circuit with `qiskit.qasm2.dumps(qc)`.",
    R(N + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml"))

add("method_removal", CO("reference", [T("qiskit.circuit.QuantumRegister", "qasm", True),
                                       T("qiskit.circuit.ClassicalRegister", "qasm", True)]),
    f"`QuantumRegister.qasm()` and `ClassicalRegister.qasm()` were removed (both defined at {OLD}).",
    "No replacement is needed (internal detail of the legacy exporter); export the circuit with `qiskit.qasm2.dumps`.",
    R(N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml"))

add("method_removal", CO("reference", [T(QC, "snapshot", True)]),
    f"`QuantumCircuit.snapshot` was removed; at {OLD} it was attached by `qiskit/extensions/simulator/snapshot.py:109`.",
    "The release note says snapshots are superseded by Qiskit Aer's save instructions.",
    R(N + "1.0/remove-extensions-ce520ba419c93c58.yaml", f"qiskit/extensions/simulator/snapshot.py@{OLD}:109"),
    flag=True,
    info="The Aer save-instruction replacement is in qiskit-aer, outside this repository; not verified here.")

add("method_removal", CO("reference", [T(QC, "squ", True), T(QC, "diagonal", True), T(QC, "hamiltonian", True),
                                       T(QC, "isometry", True), T(QC, "iso", True), T(QC, "uc", True),
                                       T(QC, "ucrx", True), T(QC, "ucry", True), T(QC, "ucrz", True)]),
    f"The circuit methods attached by the `qiskit/extensions` modules at {OLD} were removed: `squ`, "
    "`diagonal`, `hamiltonian`, `isometry`, `iso`, `uc`, `ucrx`, `ucry`, `ucrz`.",
    "Append the instruction instead: `qc.append(UnitaryGate(U), [q])` (squ); `DiagonalGate` (diagonal); "
    "`HamiltonianGate` (hamiltonian); `Isometry` (isometry, iso); `UCGate` (uc); `UCRXGate`; `UCRYGate`; "
    "`UCRZGate`. All are in `qiskit.circuit.library`.",
    R(N + "1.0/remove-extensions-ce520ba419c93c58.yaml", N + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml"))

add("field_removal", CO("reference", [T("qiskit.circuit.Bit", "register", True), T("qiskit.circuit.Bit", "index", True),
                                      T("qiskit.circuit.Qubit", "register", True), T("qiskit.circuit.Qubit", "index", True),
                                      T("qiskit.circuit.Clbit", "register", True), T("qiskit.circuit.Clbit", "index", True)]),
    f"`Bit.register` and `Bit.index` were removed (both defined at {OLD}, `qiskit/circuit/bit.py`). Bits now "
    "live only in the context of a circuit.",
    "Before: `q.index` / `q.register`\nAfter: `qc.find_bit(q)`, which returns the containing registers and the index within the circuit.",
    R(N + "1.0/fixes_10744-83e5f33f5db74a22.yaml", f"qiskit/circuit/bit.py@{OLD}"))

add("field_removal", CO("reference", [T("qiskit.circuit.Register", "name_format", True),
                                      T("qiskit.circuit.QuantumRegister", "name_format", True),
                                      T("qiskit.circuit.ClassicalRegister", "name_format", True)]),
    f"`Register.name_format` was removed (defined at {OLD}, `qiskit/circuit/register.py:56`).",
    "No replacement: register names have no restriction any more (the old check was `[a-z][a-zA-Z0-9_]*`).",
    R(N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", f"qiskit/circuit/register.py@{OLD}:56"))

add("field_removal", CO("reference", [T(QC, "header", True), T(QC, "extension_lib", True)]),
    f"`QuantumCircuit.header` and `QuantumCircuit.extension_lib` were removed (class attributes at {OLD}, "
    "`quantumcircuit.py:230-231`).",
    "No replacement: the OpenQASM 2 exporter writes its own header.",
    R(N + "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", f"qiskit/circuit/quantumcircuit.py@{OLD}:230"))

add("field_removal", CO("reference", [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits", True)]),
    f"`IntegerComparator.num_ancilla_qubits` was removed (a property at {OLD}, "
    f"`integer_comparator.py:104`; the 1.0.2 class defines no replacement property).",
    "The release note names `IntegerComparator.num_ancilla` as the replacement; that name is not defined in "
    "the 1.0.2 source, so check the client's use before rewriting it.",
    R(N + "1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",
      f"qiskit/circuit/library/arithmetic/integer_comparator.py@{OLD}:104"),
    flag=True,
    info="Removal confirmed from source; the replacement named in the release note was not found at 1.0.2.")

add("base_class_removal", CO("subclass", [T("qiskit.primitives.primitive_job.PrimitiveJob")]),
    f"`PrimitiveJob` no longer inherits `JobV1`; it inherits the new abstract `BasePrimitiveJob` "
    f"(`PrimitiveJob(JobV1, Generic[T])` at {OLD}, `primitives/primitive_job.py:27`).",
    "Subclasses that depended on JobV1 members must be re-checked; no migration is given.",
    R(N + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml", f"qiskit/primitives/primitive_job.py@{OLD}:27"),
    flag=True,
    info="Which JobV1 members a client relies on is determined by the client's subclass, not by the library source.")

add("optional_param_removal", CO("call", [T("qiskit.circuit.InstructionSet", "__init__", False)]),
    f"`InstructionSet.__init__` no longer takes the positional `circuit_cregs` argument (deprecated in 0.19). "
    f"At {OLD} the signature is `(circuit_cregs=None, *, resource_requester=None)`; at 1.0.2 everything "
    "after `self` is keyword-only. No keyword filter can select the affected positional calls.",
    "Before: `InstructionSet(cregs)`\nAfter: `InstructionSet(resource_requester=my_requester(bits, regs))`.",
    R(N + "0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml", f"qiskit/circuit/instructionset.py@{OLD}:98"))

# ================================================================ quantum_info
add("class_removal", CO("reference", [T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable")]),
    f"`PauliTable` and `StabilizerTable` were removed (exported at {OLD}, `quantum_info/__init__.py:34`).",
    "Before: `PauliTable.from_labels(['XZ'])`\nAfter: `PauliList.from_labels(['XZ'])`.",
    R(N + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", f"qiskit/quantum_info/__init__.py@{OLD}:34"))

add("method_removal", CO("reference", [T("qiskit.quantum_info.random_pauli_table"),
                                       T("qiskit.quantum_info.random_stabilizer_table")]),
    f"`random_pauli_table` and `random_stabilizer_table` were removed (exported at {OLD}).",
    "Use `qiskit.quantum_info.random_pauli_list`.",
    R(N + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",
      N + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"))

add("method_removal", CO("reference", [T("qiskit.quantum_info.decompose_clifford"),
                                       T("qiskit.quantum_info.synthesis.clifford_decompose.decompose_clifford"),
                                       T("qiskit.quantum_info.synthesis.cnotdihedral_decompose.decompose_cnotdihedral")]),
    f"`decompose_clifford` and `decompose_cnotdihedral` were removed (defined at {OLD} under "
    "`quantum_info/synthesis/`).",
    "Before: `decompose_clifford(cliff)`\nAfter: `qiskit.synthesis.synth_clifford_full(cliff)`; "
    "`decompose_cnotdihedral` -> `qiskit.synthesis.synth_cnotdihedral_full`.",
    R(N + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"))

add("optional_param_removal", CO("call", [T("qiskit.quantum_info.pauli_basis")], KW("pauli_list")),
    f"The `pauli_list` keyword argument of `pauli_basis` was removed. At {OLD} it was deprecated and had no "
    "effect (`pauli_utils.py`: `del pauli_list`).",
    "Before: `pauli_basis(n, pauli_list=pl)`\nAfter: `pauli_basis(n)`.",
    R(N + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml",
      f"qiskit/quantum_info/operators/symplectic/pauli_utils.py@{OLD}:27"))

add("optional_param_removal", CO("call", [T("qiskit.quantum_info.Pauli", "__init__", False)], KW("label")),
    f"`Pauli(label=...)` no longer accepts the `label` keyword (`Pauli.__init__(data=None, x=None, *, z=None, "
    f"label=None)` at {OLD}; `Pauli.__init__(data=None)` at {NEW}).",
    "Before: `Pauli(label='XYZ')`\nAfter: `Pauli('XYZ')` (pass the label positionally).",
    R(N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", f"qiskit/quantum_info/operators/symplectic/pauli.py@{OLD}:153"))

add("optional_param_removal", CO("call", [T("qiskit.quantum_info.Pauli", "__init__", False)], KW("z")),
    f"`Pauli(z=...)` no longer accepts the `z` keyword argument (removed at {NEW}; keyword-only at {OLD}).",
    "Before: `Pauli(z=z_arr, x=x_arr)`\nAfter: `Pauli((z_arr, x_arr))` (tuple form, per the release note).",
    R(N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", f"qiskit/quantum_info/operators/symplectic/pauli.py@{OLD}:153"))

add("optional_param_removal", CO("call", [T("qiskit.quantum_info.Pauli", "__init__", False)],
                                 {"minArgs": 2, "maxArgs": 2}),
    f"`Pauli` no longer takes the second positional `x` argument (or `x=` keyword). In {NEW} the constructor "
    "takes one argument, so every call with two arguments fails. At 0.24.0 two arguments (data + x, or "
    "data + z, z being keyword-only) are the only valid two-argument forms, so [2,2] covers every call that passes x.",
    "Before: `Pauli(z_arr, x_arr)`\nAfter: `Pauli((z_arr, x_arr))` (tuple form, per the release note).",
    R(N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", f"qiskit/quantum_info/operators/symplectic/pauli.py@{OLD}:153"))

# ================================================================ transpiler / passes
add("class_removal", CO("reference", [T("qiskit.transpiler.passes.Unroller"), T("qiskit.transpiler.passes.basis.Unroller")]),
    f"The `Unroller` transpiler pass was removed (exported at {OLD} from `passes/basis/unroller.py`).",
    "Before: `PassManager([Unroller(basis_gates)])`\nAfter: `PassManager([UnrollCustomDefinitions(sel, basis_gates=basis_gates), "
    "BasisTranslator(sel, target_basis=basis_gates)])` with `sel` an EquivalenceLibrary "
    "(`StandardEquivalenceLibrary` for the standard gates).",
    R(N + "1.0/remove-deprecated-unroller-4693330708c681e0.yaml", N + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml",
      f"qiskit/transpiler/passes/basis/unroller.py@{OLD}"))

add("class_removal", CO("reference", [T("qiskit.transpiler.passes.CXDirection"), T("qiskit.transpiler.passes.utils.CXDirection")]),
    f"The `CXDirection` pass was removed (deprecated in 0.21; exported at {OLD}).",
    "Use `GateDirection`.",
    R(N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", N + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",
      f"qiskit/transpiler/passes/utils/cx_direction.py@{OLD}"))

add("class_removal", CO("reference", [T("qiskit.transpiler.passes.CheckCXDirection"),
                                      T("qiskit.transpiler.passes.utils.CheckCXDirection")]),
    f"The `CheckCXDirection` pass was removed (deprecated in 0.21; exported at {OLD}).",
    "Use `CheckGateDirection`.",
    R(N + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", f"qiskit/transpiler/passes/utils/check_cx_direction.py@{OLD}"))

add("class_removal", CO("reference", [T("qiskit.transpiler.passes.LinearFunctionsSynthesis"),
                                      T("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis")]),
    f"The `LinearFunctionsSynthesis` pass was removed (deprecated in 0.40; exported at {OLD}).",
    "Use `HighLevelSynthesis`.",
    R(N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", f"qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py@{OLD}"))

add("class_removal", CO("reference", [T("qiskit.transpiler.passes.BIPMapping"), T("qiskit.transpiler.passes.routing.BIPMapping")]),
    f"The deprecated `BIPMapping` routing pass was removed (exported at {OLD}, `passes/routing/bip_mapping.py`).",
    "It moved to the external plugin package `qiskit-bip-mapper` (https://github.com/qiskit-community/qiskit-bip-mapper); "
    "install it and use its routing plugin.",
    R(N + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml", f"qiskit/transpiler/passes/routing/bip_mapping.py@{OLD}"),
    flag=True,
    info="The plugin's routing-method name for transpile() is not stated in the release note or in this repository.")

add("class_removal", CO("reference", [T("qiskit.transpiler.passes.NoiseAdaptiveLayout"),
                                      T("qiskit.transpiler.passes.layout.NoiseAdaptiveLayout")]),
    f"The `NoiseAdaptiveLayout` pass was removed, with the `layout_method='noise_adaptive'` plugin "
    f"(exported at {OLD}).",
    "Use `VF2Layout` / `VF2PostLayout`, which set a layout from the backend's reported noise.",
    R(N + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", f"qiskit/transpiler/passes/layout/noise_adaptive_layout.py@{OLD}"),
    flag=True,
    info="The release note says VF2Layout/VF2PostLayout 'largely supersede' it; the exact layout_method "
         "mapping for a given client is not confirmed.")

add("class_removal", CO("reference", [T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"),
                                      T("qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule")]),
    f"The `CrosstalkAdaptiveSchedule` pass was removed (exported at {OLD}); it relied on BackendProperties "
    "fields no backend sets.",
    "No replacement. For a custom workflow, stay on the qiskit 0.46.x release that has the pass.",
    R(N + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", f"qiskit/transpiler/passes/optimization/crosstalk_adaptive_schedule.py@{OLD}"))

add("method_removal", CO("reference", [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")]),
    f"`get_vf2_call_limit` was removed (defined at {OLD} in `preset_passmanagers/common.py`).",
    "Use `qiskit.transpiler.preset_passmanagers.common.get_vf2_limits`.",
    R(N + "1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml", N + "0.25/deprecate-get_vf2_call_limit-826e0f9212fb27b9.yaml"))

add("method_removal", CO("reference", [T("qiskit.transpiler.PassManager", "passes", True),
                                       T("qiskit.transpiler.StagedPassManager", "passes", True)]),
    f"`PassManager.passes()` and `StagedPassManager.passes()` were removed (defined at {OLD}, "
    "`transpiler/passmanager.py:322,526`).",
    "Before: `pm.passes()`\nAfter: `pm.to_flow_controller().tasks` (the linearized task tuple).",
    R(N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", N + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"))

add("optional_param_removal", CO("call", [T("qiskit.transpiler.PassManager", "append", True),
                                          T("qiskit.transpiler.PassManager", "replace", True)], KW("condition")),
    f"The flow-control keyword `condition` of `PassManager.append` / `replace` was removed. At {OLD} the "
    "keyword was forwarded to the flow controllers; at 1.0.2 `append(passes)` takes no keywords.",
    "Before: `pm.append([task1, task2], condition=lambda x: x['value1'] > 10)`\n"
    "After: `pm.append(ConditionalController([task1, task2], condition=lambda x: x['value1'] > 10))`.",
    R(N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", N + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml",
      f"qiskit/transpiler/passmanager.py@{OLD}:52"))

add("optional_param_removal", CO("call", [T("qiskit.transpiler.PassManager", "append", True),
                                          T("qiskit.transpiler.PassManager", "replace", True)], KW("do_while")),
    f"The flow-control keyword `do_while` of `PassManager.append` / `replace` was removed (forwarded to flow "
    f"controllers at {OLD}; not accepted at 1.0.2).",
    "Before: `pm.append(task, do_while=cond)`\nAfter: `pm.append(DoWhileController(task, do_while=cond))`.",
    R(N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", f"qiskit/transpiler/passmanager.py@{OLD}:52"))

add("optional_param_removal", CO("call", [T("qiskit.transpiler.PassManager", "append", True),
                                          T("qiskit.transpiler.PassManager", "replace", True)], KW("max_iteration")),
    f"The `max_iteration` argument was removed from `PassManager.append` and `replace` (both at {OLD}). "
    "The filter catches the keyword form only; a positional second argument is not matched.",
    "Set loop bounds on an explicitly built controller (see the flow-controller migration in the release note).",
    R(N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"),
    flag=True,
    info="The replacement loop-bound control for the positional form is not confirmed from source; "
         "positional calls with a second argument are not matched by this pattern.")

add("class_removal", CO("reference", [T("qiskit.transpiler.runningpassmanager.RunningPassManager")]),
    f"`RunningPassManager` was removed (defined at {OLD}, `transpiler/runningpassmanager.py`).",
    "It is replaced by the stateless flow controller (`FlowControllerLinear`) in `qiskit.passmanager`; do not subclass it.",
    R(N + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml", N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"))

add("method_removal", CO("reference", [T("qiskit.transpiler.CouplingMap", "subgraph", True)]),
    f"`CouplingMap.subgraph` was removed (deprecated in 0.20; defined at {OLD}, `transpiler/coupling.py:128`).",
    "Use `CouplingMap.reduce(mapping)`.",
    R(N + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", f"qiskit/transpiler/coupling.py@{OLD}:128"))

add("method_removal", CO("reference", [T("qiskit.transpiler.Target", "aquire_alignment", True)]),
    f"`Target.aquire_alignment` (sic) was removed. It was deprecated in 0.43 and is defined at {OLD} "
    f"(`transpiler/target.py`). No `acquire_alignment` method exists on `Target` in the {NEW} source.",
    "The release note points to `Target.acquire_alignment`, which is absent at 1.0.2. The 1.0.2 alignment docs say "
    "the value is reported by `timing_constraints['acquire_alignment']` of the backend "
    f"(`transpiler/passes/scheduling/alignments/__init__.py:56`).",
    R(N + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml", f"qiskit/transpiler/target.py@{OLD}"),
    flag=True,
    info="The replacement method named in the release note is not present in the 1.0.2 source; the "
         "timing_constraints route is documented but its call-site change is not confirmed for a given client.")

# ================================================================ pulse
add("class_removal", CO("reference", [T("qiskit.pulse.library.ParametricPulse"), T("qiskit.pulse.ParametricPulse")]),
    f"The `ParametricPulse` class and its subclass hierarchy were removed (defined at {OLD}, "
    "`pulse/library/parametric_pulses.py`). `Gaussian`, `Drag` and the other pulse names still exist as "
    "SymbolicPulse subclasses, so `isinstance(p, ParametricPulse)` checks break.",
    "Before: `isinstance(p, ParametricPulse)`\nAfter: `isinstance(p, SymbolicPulse)`.",
    R(N + "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", f"qiskit/pulse/library/parametric_pulses.py@{OLD}:54"))

add("class_removal", CO("reference", [T("qiskit.pulse.instructions.Call"), T("qiskit.pulse.Call")]),
    f"The `Call` instruction was removed (defined at {OLD}, `pulse/instructions/call.py:23`).",
    "The 0.25 deprecation note names `pulse.builder.call` inside an active builder context. The 1.0 note says no "
    "alternative pulse instruction is provided, so the fix depends on how the client used `Call`.",
    R(N + "1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", N + "0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml",
      f"qiskit/pulse/instructions/call.py@{OLD}:23"),
    flag=True,
    info="The two release notes disagree on the replacement (builder call vs none); decide per client.")

add("method_removal", CO("reference", [T(f"qiskit.pulse.builder.{n}") for n in PULSE_BUILDER_REMOVED]),
    f"The pulse-builder functions that injected circuits and gates into the pulse context were removed "
    f"(defined at {OLD}, `pulse/builder.py`): {', '.join(PULSE_BUILDER_REMOVED)}.",
    "Build schedules from circuits explicitly: `sched = schedule(transpile(qc, backend), backend)`, then "
    "`with pulse.build(backend) as s: pulse.call(sched)`. Instruction schedules: "
    "`backend.defaults().instruction_schedule_map.get('x', (0,))` (V1) or `backend.target['x'][(0,)].calibration` (V2).",
    R(N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", f"qiskit/pulse/builder.py@{OLD}"))

add("optional_param_removal", CO("call", [T("qiskit.pulse.builder.build")], KW("default_transpiler_settings")),
    f"`pulse.builder.build` no longer accepts `default_transpiler_settings` (in the {OLD} signature, `builder.py`).",
    "Remove the argument and transpile the circuit before scheduling it (see the pulse-builder entry).",
    R(N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"))

add("optional_param_removal", CO("call", [T("qiskit.pulse.builder.build")], KW("default_circuit_scheduler_settings")),
    f"`pulse.builder.build` no longer accepts `default_circuit_scheduler_settings` (in the {OLD} signature).",
    "Remove the argument; schedule circuits explicitly with `qiskit.schedule` before calling `pulse.call`.",
    R(N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"))

add("method_removal", CO("reference", [T("qiskit.pulse.ScheduleBlock", "scoped_parameters", True),
                                       T("qiskit.pulse.ScheduleBlock", "search_parameters", True)]),
    f"`ScheduleBlock.scoped_parameters` and `search_parameters` were removed (defined at {OLD}, `pulse/schedule.py`).",
    "Use `ScheduleBlock.parameters`; to tell subroutines apart, iterate `ScheduleBlock.references` and compare with "
    "each subroutine's `.parameters`.",
    R(N + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"))

add("class_removal", CO("reference", [T("qiskit.visualization.SchedStyle"), T("qiskit.visualization.PulseStyle"),
                                      T("qiskit.visualization.pulse.qcstyle.SchedStyle"),
                                      T("qiskit.visualization.pulse.qcstyle.PulseStyle")]),
    f"`SchedStyle` and `PulseStyle` were removed (exported at {OLD} from `visualization/pulse/qcstyle.py`).",
    "Use `qiskit.visualization.pulse_drawer` with its style options.",
    R(N + "1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml", f"qiskit/visualization/__init__.py@{OLD}:292"))

add("method_removal", CO("reference", [T("qiskit.visualization.state_visualization.num_to_latex_ket"),
                                       T("qiskit.visualization.state_visualization.numbers_to_latex_terms")]),
    f"`num_to_latex_ket` and `numbers_to_latex_terms` were removed (defined at {OLD}, `state_visualization.py`).",
    "Use SymPy's `nsimplify` and `latex` functions.",
    R(N + "1.0/fix_11143-d32a262538873a9d.yaml", f"qiskit/visualization/state_visualization.py@{OLD}"))

# ================================================================ visualization / providers
add("optional_param_removal", CO("call", [T("qiskit.visualization.plot_state_hinton"),
                                          T("qiskit.visualization.plot_bloch_multivector"),
                                          T("qiskit.visualization.plot_state_city"),
                                          T("qiskit.visualization.plot_state_paulivec"),
                                          T("qiskit.visualization.plot_state_qsphere")], KW("rho")),
    f"The `rho` keyword argument of the state-plot functions was removed (keyword-only at {OLD}, "
    f"`state_visualization.py`). The state is passed through `state`.",
    "Before: `plot_state_hinton(rho=dm)`\nAfter: `plot_state_hinton(dm)`.",
    R(N + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml", f"qiskit/visualization/state_visualization.py@{OLD}:40"))

add("default_value_change", CO("call", [T("qiskit.providers.convert_to_target")], OMIT("add_delay", 4)),
    f"The default of `convert_to_target(add_delay=...)` changed from False ({OLD}) to True ({NEW}); the "
    "conversion now adds delay instructions. Only calls that rely on the default are affected.",
    "Pass `add_delay=False` explicitly to keep the old behaviour.",
    R(N + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml",
      f"qiskit/providers/backend_compat.py@{OLD}:33", f"qiskit/providers/backend_compat.py@{NEW}:32"))

add("default_value_change", CO("call", [T("qiskit.providers.convert_to_target")], OMIT("filter_faulty", 5)),
    f"The default of `convert_to_target(filter_faulty=...)` changed from False ({OLD}) to True ({NEW}); faulty "
    "instructions are now removed by default. Only calls that rely on the default are affected.",
    "Pass `filter_faulty=False` explicitly to keep the old behaviour.",
    R(N + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml",
      f"qiskit/providers/backend_compat.py@{OLD}:33", f"qiskit/providers/backend_compat.py@{NEW}:32"))

add("default_value_change", CO("call", [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
                               OMIT("approximation_degree", 14)),
    f"The default of `generate_preset_pass_manager(approximation_degree=...)` changed from None ({OLD}) to 1.0 "
    f"({NEW}, `preset_passmanagers/__init__.py:87`). The implicit approximation that the old default produced is no longer applied.",
    "Pass `approximation_degree=` explicitly to match the approximation you want.",
    R(N + "1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml",
      f"qiskit/transpiler/preset_passmanagers/__init__.py@{OLD}:73"))

add("default_value_change", CO("call", [T("qiskit.visualization.circuit_drawer"), T(QC, "draw", True)], OMIT("style", 3)),
    "The default matplotlib circuit style changed to `iqp` (the 0.24.0 default style name was `default`, `qcstyle.py:187`). Only "
    "`output='mpl'` drawing is affected; the filter also keeps text drawings that rely on the default, which is a superset.",
    "Pass `style='clifford'` explicitly to keep the previous look (the release note says it is the old default's equivalent).",
    R(N + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", N + "0.45/change-mpl-default-55c19d84713f276c.yaml",
      f"qiskit/visualization/circuit/circuit_visualization.py@{OLD}:46"))

add(None, CO("call", [T("qiskit.transpile")]),
    f"At optimization level 1, circuits with control flow now use the Sabre layout and swap passes instead of "
    f"DenseLayout and StochasticSwap ({OLD} behaviour). Calls to `transpile` are matched; the affected subset "
    "is the calls on circuits with control flow at level 1 (the default level).",
    "To keep the old behaviour, pass `layout_method='dense', routing_method='stochastic'` explicitly.",
    R(N + "0.25/sabre-ctrl-flow-o1-431cd25a19adbcdc.yaml"))

add(None, CO("call", [T("qiskit.transpile")]),
    "VF2 layout search is now capped (`max_trials` 2,500 / 25,000 / 250,000 for levels 1 / 2 / 3). Layouts "
    "found on large devices can differ from the previous full search.",
    "For the previous exhaustive search, run `VF2PostLayout` in strict mode with `max_trials=0` on the transpiled circuit.",
    R(N + "0.25/preset-pm-vf2-max-trials-958bb8a36fff472f.yaml"))

add(None, CO("call", [T("qiskit.transpile")]),
    "Passing lists of argument values to `transpile` (broadcasting coupling maps, basis gates and other "
    "arguments across circuits) is removed. Only the first positional argument may be a list of circuits.",
    "Before: `transpile([qc] * 6, coupling_map=cmaps)`\nAfter: `[transpile(qc, coupling_map=cm) for cm in cmaps]`, "
    "or `multiprocessing` / `qiskit.utils.parallel_map` for parallel runs.",
    R(N + "0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml"))

add(None, CO("call", [T("qiskit.transpile")]),
    "The preset pass managers no longer remove leading resets (`RemoveResetInZeroState` is disabled), so "
    "transpiled circuits can keep resets that the old pipeline dropped.",
    "No migration is given in the release note; check the client's expectations on the transpiled output.",
    R(N + "0.45/keep-initial-resets-a5f75cb16c8edb57.yaml"),
    flag=True,
    info="The release note states the behaviour change without a migration; whether it matters depends on the client's output expectations.")

add(None, CO("call", [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", True),
                      T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", True)]),
    f"`DAGCircuit.apply_operation_back` / `apply_operation_front` no longer accept `None` for `qargs` or `cargs` "
    f"(1.0.2 calls `tuple(qargs)`; {OLD} converted `None` to `()`).",
    "Pass `()` instead of `None`. Only calls that pass `None` are affected; the pattern cannot tell them apart.",
    R(N + "1.0/remove-dag-none-be220777dc246803.yaml", N + "0.45/dag-deprecate-none-args-e6ef868148da275d.yaml",
      f"qiskit/dagcircuit/dagcircuit.py@{OLD}:582"))

add(None, CO("call", [T("qiskit.visualization.timeline_drawer")]),
    "`timeline_drawer` on a circuit without scheduled start times (deprecated with a warning in 0.45) now "
    "schedules it internally with ALAP, and raises `VisualizationError` only when that scheduling fails "
    f"(unknown delays; `visualization/timeline/core.py:168-178` at {NEW}). The drawing therefore reflects an "
    "ALAP schedule that the client did not choose.",
    "Schedule explicitly before drawing, so the picture matches the client's own schedule: "
    "`scheduled = transpile(qc, optimization_level=0, scheduling_method='alap', instruction_durations=InstructionDurations())`.",
    R(N + "0.45/fix-timeline-draw-unscheduled-warning-873f7a24c6b51e2c.yaml", f"qiskit/visualization/timeline/core.py@{NEW}:168"))

add(None, CO("call", [T("qiskit.synthesis.SuzukiTrotter")]),
    f"`SuzukiTrotter` with an odd `order` now raises `ValueError` (a deprecation warning at {OLD}, via "
    f"`@deprecate_arg(predicate=order % 2 == 1)` in `synthesis/evolution/suzuki_trotter.py:57`). Calls with an "
    "odd order are the affected ones; the pattern matches every construction, so the odd value must be checked per call.",
    "Use an even order: Suzuki product formulae are symmetric and only defined for even orders.",
    R(N + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", f"qiskit/synthesis/evolution/suzuki_trotter.py@{OLD}:57",
      f"qiskit/synthesis/evolution/suzuki_trotter.py@{NEW}:79"))

add(None, CO("call", [T("qiskit.visualization.plot_histogram")]),
    "`plot_histogram` no longer accepts `QuasiDistribution`, `ProbDistribution` or distribution dicts as `data` "
    "(deprecated in 0.39).",
    "Use `plot_distribution` for those inputs.",
    R(N + "1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"))

add("optional_param_removal", CO("call", [T("qiskit.providers.models.PulseBackendConfiguration", "control", True)],
                                 KW("channel")),
    f"`PulseBackendConfiguration.control` no longer takes the `channel` argument (`control(qubits, channel)` at {OLD}, "
    f"`backendconfiguration.py:842`; `control(qubits)` at {NEW}, `:832`).",
    "No replacement is given in the release note: derive the control channel from `control(qubits)`.",
    R(N + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", f"qiskit/providers/models/backendconfiguration.py@{OLD}:842"),
    flag=True,
    info="The release note removes the argument without a replacement; how a client picked a channel must be checked.")

add("optional_param_removal", CO("call", [T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__", False),
                                          T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho", "__init__", False)],
                                 KW("qubit_channel_mapping")),
    f"`RZXCalibrationBuilder(qubit_channel_mapping=...)` was removed (deprecated in 0.39; present at {OLD}, "
    "`passes/calibration/rzx_builder.py:69`).",
    "No migration is given in the release note; the builder takes the backend instead of an explicit mapping.",
    R(N + "0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml", f"qiskit/transpiler/passes/calibration/rzx_builder.py@{OLD}:69"),
    flag=True,
    info="The release note gives no replacement and the 1.0.2 constructor was not read in detail.")

add("optional_param_removal", CO("call", [T("qiskit.qpy.dump")], KW("circuits")),
    f"`qiskit.qpy.dump(circuits=...)` was removed; the deprecated alias of `programs` at {OLD} (`qpy/interface.py:75`).",
    "Before: `qpy.dump(circuits=[qc], fd)`\nAfter: `qpy.dump([qc], fd)` (argument `programs`).",
    R(N + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", f"qiskit/qpy/interface.py@{OLD}:75"))

# ================================================================ gate and instruction singletons
GATE_LIB = []
for g in SINGLETON_GATES:
    for ep in (f"qiskit.circuit.library.{g}", f"qiskit.circuit.library.standard_gates.{g}"):
        GATE_LIB.append((ep, ["label", "duration", "unit", "condition"]
                         + (["ctrl_state"] if g in CONTROLLED_SINGLETONS else [])))
SINGLETON_TARGETS = [T(ep, m, False) for ep, members in GATE_LIB for m in members]
SINGLETON_TARGETS += [T(f"qiskit.circuit.{c}", m, False) for c in ("Measure", "Reset")
                      for m in ("label", "duration", "unit", "condition")]
add(None, CO("write", SINGLETON_TARGETS),
    f"The standard-library gates in the list and the `Measure`/`Reset` instructions became singletons "
    "(immutable instances shared between uses). Setting `label`, `duration`, `unit`, `condition` (and "
    "`ctrl_state` on controlled gates) on an instance raises, because `__setattr__` is overridden "
    f"(`singleton.py`). Also `type(XGate()) is XGate` is no longer true, so identity checks change. "
    f"At {OLD} these were ordinary mutable objects.",
    "Before: `g = XGate(); g.label = 'x'`\nAfter: `g = XGate(label='x')` (label, duration and unit are keyword arguments); "
    "`g.to_mutable()` for a mutable copy; `qc.append(...).c_if(...)` or `g.to_mutable()` for conditions; use "
    "`isinstance` rather than `type(...) is`.",
    R(N + "0.45/singletons-83782de8bd062cbc.yaml", N + "1.0/singletonize-instructions-78723f68cd0ac03f.yaml"))

# ================================================================ misc behaviour
add(None, CO("subclass", [T("qiskit.pulse.library.symbolic_pulses.SymbolicPulse")]),
    f"`SymbolicPulse` validates its parameters at instantiation (`validate_parameters` is called from `__init__`, "
    f"`symbolic_pulses.py:451`). At {OLD} custom symbolic pulses that did not call it were not validated; a subclass "
    "that never validated can now fail at construction.",
    "Set `disable_validation = True` as a class attribute on the subclass to skip validation.",
    R(N + "1.0/symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml", f"qiskit/pulse/library/symbolic_pulses.py@{OLD}:218"))

add("method_removal", CO("reference", [T("qiskit.qobj.Qobj")]),
    f"The `qiskit.qobj.Qobj` class was removed (defined at {OLD}, `qobj/__init__.py:81`).",
    "Use `QasmQobj` or `PulseQobj`.",
    R(N + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", f"qiskit/qobj/__init__.py@{OLD}:81"))

conv_targets = []
for cls, names in CONVERTER_METHODS:
    for m in names:
        conv_targets.append(T(f"qiskit.qobj.converters.{cls}", m, True))
add("method_removal", CO("reference", conv_targets),
    f"The public conversion methods of `InstructionToQobjConverter` and `QobjToInstructionConverter` were removed "
    f"(defined at {OLD}, `qobj/converters/pulse_instruction.py`). They are now protected and called implicitly "
    "from the single entry point.",
    "Before: `InstructionToQobjConverter(...).convert_play(...)`\nAfter: call the converter object itself, `converter(instruction)`.",
    R(N + "1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", f"qiskit/qobj/converters/pulse_instruction.py@{OLD}"))

# ================================================================ environment / platform
ENV = [
    ("Python 3.7 is no longer supported (dropped in 0.25). 1.0.2 declares `requires-python = \">=3.8\"`.",
     "Run on Python 3.8 or newer.",
     R(N + "0.25/drop-python3.7-8689e1fa349a49df.yaml", "pyproject.toml@1.0.2:8")),
    ("`symengine>=0.11` is a hard requirement on every platform (was optional, with `sympy` as fallback; "
     f"`symengine>=0.9,<0.10` at {OLD}). i686 Linux, 32-bit Windows and s390x need a source build.",
     "Install symengine >= 0.11; on the listed platforms build it from source.",
     R(N + "1.0/platform-support-f7f693aaf5dec044.yaml", N + "1.0/symengine_1-c907ed541eeb9a02.yaml",
       f"requirements.txt@{OLD}", "requirements.txt@1.0.2")),
    (f"`rustworkx>=0.14.0` is required (was `>=0.12.0` at {OLD}; 0.25 raised it to 0.13 for token swapper, 1.0 to 0.14).",
     "Upgrade rustworkx to 0.14 or newer.",
     R(N + "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", N + "0.25/token-swapper-rustworkx-9e02c0ab67a59fe8.yaml",
       "requirements.txt@1.0.2")),
    ("`numpy>=1.17,<2` is pinned in the 1.0.2 requirements (no upper bound at 0.24.0).",
     "Keep numpy below 2.0 or adapt the client to numpy 2.",
     R("requirements.txt@1.0.2", f"requirements.txt@{OLD}")),
    ("`psutil` is no longer a dependency. `parallel_map` and transpile now choose the number of processes "
     "differently; use `num_processes`, `QISKIT_NUM_PROCS`, or the user config `num_processes`.",
     "If the client depends on psutil through Qiskit, install psutil directly.",
     R(N + "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml", f"requirements.txt@{OLD}")),
    ("Building from source needs Rust 1.70 (raised from 1.64, the 0.45 minimum).",
     "Use Rust 1.70 or newer to build Qiskit from source.",
     R(N + "1.0/bump-msrv-f1449061b057cac5.yaml", N + "0.45/rust-1.64-add4a4a8e5ce9786.yaml")),
    ("`plot_gate_map`, `plot_coupling_map`, `plot_error_map` and `plot_circuit_layout` require the graphviz "
     "system package.",
     "Install graphviz (https://graphviz.org/download/).",
     R(N + "0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml")),
    ("The optional extras `toqm` and `bip-mapper` were removed (`pip install qiskit-terra[toqm]`, "
     "`[bip-mapper]`).",
     "Install `qiskit-toqm` or `qiskit-bip-mapper` directly.",
     R(N + "0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml", N + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml")),
    ("Platform support: 32-bit platforms (i686 Linux, 32-bit Windows) on Python below 3.10 moved to Tier 3; "
     "the macOS minimum for the published x86_64 wheels is 10.12.",
     "Build from source on 32-bit platforms; upgrade macOS to 10.12 or newer for the published wheels.",
     R(N + "1.0/platform-support-f7f693aaf5dec044.yaml")),
]
for desc, adapt, refs in ENV:
    add(None, CO("environment"), desc, adapt, refs)

# ================================================================ write
out = WORK / "bc_final_list.json"
out.write_text(json.dumps({"breaking_changes": BCS}, indent=2) + "\n")
print(f"wrote {len(BCS)} breaking changes to {out}")
