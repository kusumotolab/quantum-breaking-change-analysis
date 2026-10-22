import json, subprocess
L = "library"
files = subprocess.check_output(["git","-C",L,"ls-tree","-r","--name-only","1.0.2","releasenotes/notes/1.0"],text=True).split()
def note(prefix):
    m=[f for f in files if f.split("/")[-1].startswith(prefix)]
    assert len(m)==1,(prefix,m)
    return m[0]+" @1.0.2"
bcs=[]
import subprocess as sp
FAKE=sorted(set(open("/tmp/oldfake.txt").read().split())-set(open("/tmp/newfake.txt").read().split()))
UNC={"cnot","toffoli","fredkin","mct","i","snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz","bind_parameters","qasm","header","extension_lib","register","index","name_format","passes","append","replace","submit","wait_for_final_state","aquire_alignment","scoped_parameters","search_parameters","num_ancilla_qubits","__getitem__","__setitem__","apply_operation_back","apply_operation_front","draw","run","metadata"}
def T(fqn,member=None,unc=None):
    d={"fqn":fqn,"member":member}
    if member is not None:
        d["uncertain"]= (member in UNC) if unc is None else unc
        if member.startswith("convert_") or member in ("bind_pulse",): d["uncertain"]=True
    return d
def add(desc,refs,bct,typ,targets,adapt,flag=False,req="",filt=None,**kw):
    co={"type":typ}
    if targets: co["targets"]=targets
    if filt: co["argFilters"]=filt
    co.update(kw)
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":refs,"bc_type":bct,"Changed_object":co,
                "Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":req})
SRC="source check: present at tag 0.45.2, absent at tag 1.0.2 (git archive of both tags)"
# --- top-level names
add("Qiskit 1.0.0: `qiskit.execute` (qiskit.execute_function.execute) is removed; `qiskit.execute_function` module no longer exists. "+SRC+"; qiskit/__init__.py diff drops the import and `__all__` entry.",
    [note("remove-execute"),"qiskit/__init__.py diff 0.45.2..1.0.2"],"method_removal","reference",
    [T("qiskit.execute"),T("qiskit.execute_function"),T("qiskit.execute_function.execute")],
    "Before: `from qiskit import execute; job = execute(circuit, backend)`  After: `from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)` (or `BackendSampler(backend).run(circuit)` from qiskit.primitives).")
add("Qiskit 1.0.0: global `qiskit.BasicAer` and module `qiskit.providers.basicaer` are removed (replaced by qiskit.providers.basic_provider, no global instance). Source: module path gone at 1.0.2, `BasicAer` import removed from qiskit/__init__.py; BasicProvider/BasicSimulator exist at 1.0.2.",
    [note("refactor-basicaer-to-basicprovider")],"alias_removal","reference",
    [T("qiskit.BasicAer"),T("qiskit.providers.basicaer")],
    "Before: `from qiskit import BasicAer; b = BasicAer.get_backend('qasm_simulator')`  After: `from qiskit.providers.basic_provider import BasicProvider; b = BasicProvider().get_backend('basic_simulator')`; statevector_simulator -> `qiskit.quantum_info.Statevector(qc)`; unitary_simulator -> `qiskit.quantum_info.Operator(qc).data`. Class map: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.")
add("Qiskit 1.0.0: `qiskit.Aer` object and the `qiskit.providers.aer` import redirect (qiskit/namespace.py meta-path hook) are removed. Source: qiskit/namespace.py and AerWrapper deleted; `Aer` dropped from `__all__`.",
    [note("remove-aer-hooks"),note("remove-namespace-hooks")],"alias_removal","reference",
    [T("qiskit.Aer"),T("qiskit.providers.aer")],
    "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator`  After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (qiskit-aer must be installed).")
add("Qiskit 1.0.0: `qiskit.IBMQ` alias removed (qiskit.providers.ibmq no longer redirected). Source: IBMQWrapper deleted from qiskit/__init__.py.",
    [note("remove-ibmq")],"alias_removal","reference",[T("qiskit.IBMQ"),T("qiskit.providers.ibmq")],
    "Migrate to the qiskit-ibm-provider / qiskit-ibm-runtime package; the release note links the qiskit-ibm-provider migration guide (https://github.com/Qiskit/qiskit-ibm-provider/blob/stable/0.6/docs/tutorials/Migration_Guide_from_qiskit-ibmq-provider.ipynb). Exact replacement call depends on how IBMQ was used.",
    True,"Release note gives only the guide link, no concrete Before->After.")
add("Qiskit 1.0.0: `qiskit.__qiskit_version__` (QiskitVersion) removed; use `qiskit.__version__`. Source: `QiskitVersion` import and attribute removed from qiskit/__init__.py.",
    [note("__qiskit_version__")],"field_removal","reference",[T("qiskit.__qiskit_version__"),T("qiskit.version.QiskitVersion")],
    "Before: `qiskit.__qiskit_version__['qiskit']`  After: `qiskit.__version__`.")
# --- removed modules
add("Qiskit 1.0.0: `qiskit.algorithms` is removed (moved to the standalone `qiskit_algorithms` package). Source: package directory absent at 1.0.2.",
    [note("remove-qiskit-algorithms")],"alias_removal","reference",[T("qiskit.algorithms")],
    "Before: `from qiskit.algorithms import VQE`  After: `pip install qiskit-algorithms; from qiskit_algorithms import VQE` (same class names; the release note states functionality was migrated, the legacy QuantumInstance-based algorithms were not).")
add("Qiskit 1.0.0: `qiskit.opflow` removed and legacy execution utilities `qiskit.utils.QuantumInstance`, `qiskit.utils.backend_utils`, `mitigation`, `measurement_error_mitigation`, `run_circuits`, `quantum_instance` removed. Source: all module paths absent at 1.0.2.",
    [note("remove-opflow-qi-utils"),"https://qisk.it/opflow_migration","https://qisk.it/qi_migration"],"alias_removal","reference",
    [T("qiskit.opflow"),T("qiskit.utils.QuantumInstance"),T("qiskit.utils.quantum_instance"),T("qiskit.utils.backend_utils"),T("qiskit.utils.mitigation"),T("qiskit.utils.measurement_error_mitigation"),T("qiskit.utils.run_circuits")],
    "Replace with primitives (Sampler/Estimator) and qiskit.quantum_info operators per the Opflow and QuantumInstance migration guides linked in the note; no mechanical one-line rewrite.",
    True,"The migration guides (external qisk.it links) were not fetched; the per-usage mapping depends on how opflow/QuantumInstance was used.")
add("Qiskit 1.0.0: utility modules `qiskit.utils.arithmetic`, `circuit_utils`, `entangler_map`, `name_unnamed_args`, `validation`, `algorithm_globals` removed. Source: module files absent at 1.0.2.",
    [note("remove-algorithm-utils")],"alias_removal","reference",
    [T("qiskit.utils.arithmetic"),T("qiskit.utils.circuit_utils"),T("qiskit.utils.entangler_map"),T("qiskit.utils.name_unnamed_args"),T("qiskit.utils.validation"),T("qiskit.utils.algorithm_globals")],
    "For validation and algorithm_globals: `from qiskit_algorithms.utils import algorithm_globals` / `qiskit_algorithms.utils.validation`. For arithmetic/circuit_utils/entangler_map/name_unnamed_args no replacement is given.",
    True,"No replacement is documented for arithmetic, circuit_utils, entangler_map and name_unnamed_args.")
add("Qiskit 1.0.0: `qiskit.extensions` removed. Operations moved to qiskit.circuit.library (DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate, MCGupDiag); SingleQubitUnitary, Snapshot, ExtensionError removed outright. Source: package absent at 1.0.2.",
    [note("remove-extensions")],"alias_removal","reference",[T("qiskit.extensions")],
    "Before: `from qiskit.extensions import UnitaryGate, Initialize`  After: `from qiskit.circuit.library import UnitaryGate, Initialize` (same for the other moved classes); SingleQubitUnitary -> `UnitaryGate`; Snapshot has no replacement (use Aer save instructions).")
add("Qiskit 1.0.0: QuantumCircuit gate-method aliases removed: cnot, toffoli, fredkin, mct, i. Source: `def` present in quantumcircuit.py at 0.45.2, absent at 1.0.2.",
    [note("remove-extensions")],"method_removal","reference",
    [T("qiskit.circuit.QuantumCircuit","cnot"),T("qiskit.circuit.QuantumCircuit","toffoli"),T("qiskit.circuit.QuantumCircuit","fredkin"),T("qiskit.circuit.QuantumCircuit","mct"),T("qiskit.circuit.QuantumCircuit","i")],
    "`qc.cnot(a,b)`->`qc.cx(a,b)`; `qc.toffoli(...)`->`qc.ccx(...)`; `qc.fredkin(...)`->`qc.cswap(...)`; `qc.mct(...)`->`qc.mcx(...)`; `qc.i(q)`->`qc.id(q)`.")
add("Qiskit 1.0.0: QuantumCircuit methods snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz were provided by qiskit.extensions and are removed with it. Source: assigned onto QuantumCircuit by qiskit/extensions at 0.45.2 (e.g. `QuantumCircuit.isometry = QuantumCircuit.iso`), no definition at 1.0.2.",
    [note("remove-extensions")],"method_removal","reference",
    [T("qiskit.circuit.QuantumCircuit",m) for m in ["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"]],
    "Append the instruction explicitly, e.g. `qc.append(DiagonalGate(diag), qubits)`, `qc.append(UCGate(gates), qubits)`, `qc.append(Isometry(iso, 0, 0), qubits, [])` using classes from qiskit.circuit.library (the note states these operations can be done by appending the instruction).",
    True,"Release note gives no per-method argument mapping for the appended-instruction form; exact constructor arguments were not verified for each method.")
add("Qiskit 1.0.0: `QuantumCircuit.bind_parameters` removed; `assign_parameters` is the drop-in replacement. Source: def absent at 1.0.2.",
    [note("remove-bind-parameters")],"method_removal","reference",[T("qiskit.circuit.QuantumCircuit","bind_parameters")],
    "`qc.bind_parameters(values)` -> `qc.assign_parameters(values)`.")
add("Qiskit 1.0.0: `QuantumCircuit.qasm()`, `Instruction.qasm()`, `QuantumRegister.qasm()`, `ClassicalRegister.qasm()` removed; legacy `qiskit.qasm` parser package and `qiskit.converters.ast_to_dag` removed. Source: defs/paths absent at 1.0.2.",
    [note("remove-legacy-qasm2-parser"),note("deprecate-circuit-qasm"),note("rollup-removals")],"method_removal","reference",
    [T("qiskit.circuit.QuantumCircuit","qasm"),T("qiskit.circuit.Instruction","qasm"),T("qiskit.circuit.QuantumRegister","qasm"),T("qiskit.circuit.ClassicalRegister","qasm"),T("qiskit.qasm"),T("qiskit.converters.ast_to_dag"),T("qiskit.converters.ast_to_dag.ast_to_dag")],
    "Before: `s = qc.qasm()`  After: `from qiskit import qasm2; s = qasm2.dumps(qc)` (or `qasm2.dump(qc, path)`). Before: `ast_to_dag(...)` After: `circuit_to_dag(QuantumCircuit.from_qasm_str(s))`. Register/Instruction qasm(): no replacement needed (internal details).")
add("Qiskit 1.0.0: `QuantumCircuit.header` and `QuantumCircuit.extension_lib` attributes removed. Source: classproperty defs at quantumcircuit.py:352/361 in 0.45.2, absent in 1.0.2.",
    [note("remove-deprecated-quantumcircuit")],"field_removal","read",
    [T("qiskit.circuit.QuantumCircuit","header"),T("qiskit.circuit.QuantumCircuit","extension_lib")],
    "No replacement; these were internal details of the OpenQASM 2 exporter.")
add("Qiskit 1.0.0: `Bit.register` and `Bit.index` properties removed; use `QuantumCircuit.find_bit`. Source: defs absent in qiskit/circuit/bit.py at 1.0.2.",
    [note("fixes_10744")],"field_removal","read",
    [T("qiskit.circuit.Bit","register"),T("qiskit.circuit.Bit","index"),T("qiskit.circuit.Qubit","register"),T("qiskit.circuit.Qubit","index"),T("qiskit.circuit.Clbit","register"),T("qiskit.circuit.Clbit","index")],
    "Before: `qubit.index` / `qubit.register`  After: `loc = qc.find_bit(qubit); loc.index; loc.registers`.")
add("Qiskit 1.0.0: `Register.name_format` removed. Source: class attribute at register.py:56 in 0.45.2, absent at 1.0.2.",
    [note("rollup-removals")],"field_removal","reference",[T("qiskit.circuit.Register","name_format")],
    "No replacement; register names are unrestricted (previous regex was `[a-z][a-zA-Z0-9_]*`).")
add("Qiskit 1.0.0: top-level lazy imports `Int1`, `Int2`, `BooleanFunction`, `classical_function` from `qiskit.circuit` removed (lazy table in circuit/__init__.py at 0.45.2 has them; 1.0.2 has none).",
    [note("remove-cfun-toplevel")],"alias_removal","import",
    [T("qiskit.circuit.Int1"),T("qiskit.circuit.Int2"),T("qiskit.circuit.BooleanFunction"),T("qiskit.circuit.classical_function")],
    "Before: `from qiskit.circuit import classical_function, Int1`  After: `from qiskit.circuit.classicalfunction import classical_function` and `from qiskit.circuit.classicalfunction.types import Int1` (requires the `tweedledum` package).")
add("Qiskit 1.0.0: `qiskit.tools` removed entirely (jupyter, monitor, visualization, events/progressbar, parallel); `parallel_map` is available as `qiskit.utils.parallel_map`. Source: package absent at 1.0.2; `parallel_map` defined in qiskit/utils/parallel.py.",
    [note("remove-tools"),note("remove-ibmq")],"alias_removal","reference",
    [T("qiskit.tools"),T("qiskit.tools.jupyter"),T("qiskit.tools.monitor"),T("qiskit.tools.visualization"),T("qiskit.tools.events"),T("qiskit.tools.parallel_map"),T("qiskit.tools.parallel")],
    "`from qiskit.tools import parallel_map` -> `from qiskit.utils import parallel_map`; `qiskit.tools.visualization` -> `qiskit.visualization`; jupyter/monitor/events: no in-package replacement (qiskit_ibm_provider.jupyter or tqdm suggested).")
add("Qiskit 1.0.0: `qiskit.test` is no longer public (package removed, including `qiskit.test.mock`). Source: package absent at 1.0.2.",
    [note("remove-qiskit-test"),note("remove-ibmq")],"alias_removal","reference",[T("qiskit.test")],
    "No replacement; `qiskit.test.mock` imports -> `qiskit.providers.fake_provider` (note: fake backends themselves also left, see fake_provider BC).")
add("Qiskit 1.0.0: `qiskit.quantum_info.synthesis` removed. OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose moved to qiskit.synthesis; `cnot_rxx_decompose` removed; `decompose_clifford`->`synth_clifford_full`, `decompose_cnotdihedral`->`synth_cnotdihedral_full`. Source: package absent at 1.0.2; `qiskit.quantum_info.decompose_clifford` and `TwoQubitBasisDecomposer`/`two_qubit_cnot_decompose` not exported from quantum_info at 1.0.2 (OneQubitEulerDecomposer and XXDecomposer remain exported there).",
    [note("remove_qinfo_synthesis"),note("deprecate-qinfo-synthesis")],"alias_removal","reference",
    [T("qiskit.quantum_info.synthesis"),T("qiskit.quantum_info.decompose_clifford"),T("qiskit.quantum_info.TwoQubitBasisDecomposer"),T("qiskit.quantum_info.two_qubit_cnot_decompose")],
    "Before: `from qiskit.quantum_info.synthesis import TwoQubitBasisDecomposer`  After: `from qiskit.synthesis import TwoQubitBasisDecomposer` (also two_qubit_cnot_decompose); `decompose_clifford(c)` -> `qiskit.synthesis.synth_clifford_full(c)`.")
add("Qiskit 1.0.0: `qiskit.transpiler.synthesis` removed. aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin); graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh. Source: package absent at 1.0.2; replacements exist in qiskit/synthesis/__init__.py and transpiler/passes/synthesis/__init__.py.",
    [note("remove-transpiler-synthesis")],"alias_removal","reference",[T("qiskit.transpiler.synthesis")],
    "`from qiskit.transpiler.synthesis import graysynth` -> `from qiskit.synthesis import synth_cnot_phase_aam`; `cnot_synth` -> `synth_cnot_count_full_pmh`; `from qiskit.transpiler.synthesis.aqc import X` -> `from qiskit.synthesis.unitary.aqc import X`. Argument compatibility of the new functions was not checked.",
    True,"Replacement function signatures were not compared with the removed ones.")
add("Qiskit 1.0.0: `qiskit.visualization.qcstyle` module removed (use qiskit.visualization.circuit.qcstyle); `qiskit.visualization.pulse` legacy classes SchedStyle, PulseStyle, EventsOutputChannels, WaveformDrawer, ScheduleDrawer, interp1d, step_wise removed. Source: modules/classes absent at 1.0.2.",
    [note("iqp-default-1.0"),note("remove-deprecated-visualization-pulse")],"alias_removal","reference",
    [T("qiskit.visualization.qcstyle"),T("qiskit.visualization.pulse"),T("qiskit.visualization.pulse.SchedStyle"),T("qiskit.visualization.pulse.PulseStyle")],
    "`qiskit.visualization.qcstyle` -> `qiskit.visualization.circuit.qcstyle`; for pulse drawing use `qiskit.visualization.pulse_drawer`.")
add("Qiskit 1.0.0: `qiskit.visualization.state_visualization.num_to_latex_ket` and `numbers_to_latex_terms` removed. Source: defs absent at 1.0.2.",
    [note("fix_11143")],"method_removal","reference",
    [T("qiskit.visualization.state_visualization.num_to_latex_ket"),T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    "No in-package replacement; the note points to Sympy `nsimplify` and `latex`.")
add("Qiskit 1.0.0: `qiskit.circuit.qpy_serialization` module path removed (use qiskit.qpy); import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `rzx_templates` removed (import from qiskit.transpiler.passes). Source: module files absent at 1.0.2.",
    [note("rollup-removals")],"alias_removal","reference",
    [T("qiskit.circuit.qpy_serialization"),T("qiskit.transpiler.passes.scheduling.calibration_creators"),T("qiskit.transpiler.passes.scheduling.rzx_templates")],
    "`from qiskit.circuit.qpy_serialization import dump, load` -> `from qiskit.qpy import dump, load`; `...calibration_creators import RZXCalibrationBuilder` -> `from qiskit.transpiler.passes import RZXCalibrationBuilder`; `...rzx_templates import rzx_templates` -> `from qiskit.transpiler.passes import rzx_templates`.")
add("Qiskit 1.0.0: transpiler pass `Unroller` removed (in qiskit.transpiler.passes, .basis, .basis.unroller). Source: module qiskit/transpiler/passes/basis/unroller.py absent at 1.0.2.",
    [note("remove-deprecated-unroller")],"class_removal","reference",
    [T("qiskit.transpiler.passes.Unroller"),T("qiskit.transpiler.passes.basis.Unroller"),T("qiskit.transpiler.passes.basis.unroller")],
    "Before: `Unroller(basis_gates)`  After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib`.")
add("Qiskit 1.0.0: transpiler passes `NoiseAdaptiveLayout` and `CrosstalkAdaptiveSchedule` removed, along with the `layout_method='noise_adaptive'` plugin; `LinearFunctionsSynthesis` removed (use HighLevelSynthesis). Source: module files absent at 1.0.2.",
    [note("remove-old-noise-passes"),note("rollup-removals")],"class_removal","reference",
    [T("qiskit.transpiler.passes.NoiseAdaptiveLayout"),T("qiskit.transpiler.passes.layout.NoiseAdaptiveLayout"),T("qiskit.transpiler.passes.layout.noise_adaptive_layout"),
     T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"),T("qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule"),T("qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule"),
     T("qiskit.transpiler.passes.LinearFunctionsSynthesis"),T("qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis"),T("qiskit.transpiler.passes.synthesis.linear_functions_synthesis")],
    "NoiseAdaptiveLayout -> `VF2Layout`/`VF2PostLayout`; LinearFunctionsSynthesis -> `HighLevelSynthesis`; CrosstalkAdaptiveSchedule has no replacement (use Qiskit 0.46.x). Usage of `layout_method='noise_adaptive'` in transpile() is a string argument and is not located by these patterns.")
add("Qiskit 1.0.0: pass-manager legacy classes removed: `qiskit.passmanager.flow_controllers.FlowController`, `qiskit.transpiler.fencedobjs` (FencedObject, FencedPropertySet, FencedDAGCircuit), `qiskit.transpiler.runningpassmanager.RunningPassManager`; `PassManager.passes()`/`StagedPassManager.passes()` removed; `max_iteration` argument removed from PassManager.append/replace; `.append` of FlowControllerLinear/DoWhileController/ConditionalController removed; keyword sugar `pm.append(p, condition=..., do_while=...)` removed. Source: modules absent at 1.0.2; passmanager.py append/replace signatures at 1.0.2 are `(self, passes)` / `(self, index, passes)`; `def passes` absent.",
    [note("upgrade-pass-manager"),"qiskit/transpiler/passmanager.py diff"],"required_param_removal","reference",
    [T("qiskit.passmanager.flow_controllers.FlowController"),T("qiskit.passmanager.FlowController"),T("qiskit.transpiler.FlowController"),T("qiskit.transpiler.fencedobjs"),T("qiskit.transpiler.runningpassmanager"),
     T("qiskit.transpiler.PassManager","passes"),T("qiskit.transpiler.StagedPassManager","passes"),T("qiskit.transpiler.PassManager","append"),T("qiskit.transpiler.PassManager","replace"),
     T("qiskit.passmanager.FlowControllerLinear","append"),T("qiskit.passmanager.DoWhileController","append"),T("qiskit.passmanager.ConditionalController","append")],
    "Before: `pm.append(my_pass, condition=cond, do_while=dw)`  After: `from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond))`. `pm.passes()` -> `pm.to_flow_controller().tasks`. Drop the `max_iteration` argument. Pass all tasks to the flow controller constructor instead of `.append`.")
add("Qiskit 1.0.0: `qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` removed; use `get_vf2_limits`. Source: def absent at 1.0.2, get_vf2_limits present.",
    [note("deprecation-passmanager-0.25")],"method_removal","reference",
    [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],"`get_vf2_call_limit(...)` -> `get_vf2_limits(...)`; the new function returns a limits object (call-limit/max-trials pair), so check how the result was used.",True,"Return shape of get_vf2_limits vs removed function was not compared.")
add("Qiskit 1.0.0: `PrimitiveJob.submit` and `PrimitiveJob.wait_for_final_state` removed; PrimitiveJob now inherits BasePrimitiveJob instead of JobV1. Source: primitive_job.py at 1.0.2: `class PrimitiveJob(BasePrimitiveJob[ResultT, JobStatus])`, no `def submit`.",
    [note("update-primitive-job")],"method_removal","reference",
    [T("qiskit.primitives.PrimitiveJob","submit"),T("qiskit.primitives.PrimitiveJob","wait_for_final_state")],
    "Jobs returned by primitives are already submitted; drop `.submit()` calls. `wait_for_final_state` has no documented replacement (use `job.result()`).",True,"No documented replacement for wait_for_final_state.")
# provider stuff
add("Qiskit 1.0.0: legacy fake provider/backends removed from qiskit.providers.fake_provider (FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps, FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend, and every fake device in `.backends`); moved to qiskit_ibm_runtime.fake_provider. Source: all 90 `class Fake*` device classes under old backends/ are absent from the 1.0.2 tree and are listed as targets from the package root; modules fake_provider.py/fake_job.py/fake_qobj.py/fake_backend_v2.py/backends/ and `ConfigurableFakeBackend` absent at 1.0.2; GenericBackendV2 and FakeOpenPulse2Q still exist. Pulse jobs no longer supported in fake backends.",
    [note("remove-fake-provider-and-backends"),note("remove-configfake"),note("remove-aer-hooks")],"class_removal","reference",
    [T("qiskit.providers.fake_provider.FakeProvider"),T("qiskit.providers.fake_provider.FakeProviderForBackendV2"),T("qiskit.providers.fake_provider.FakeProviderFactory"),
     T("qiskit.providers.fake_provider.FakeBackendV2"),T("qiskit.providers.fake_provider.FakeBackend5QV2"),T("qiskit.providers.fake_provider.FakeBackendSimple"),T("qiskit.providers.fake_provider.FakeBackendV2LegacyQubitProps"),
     T("qiskit.providers.fake_provider.FakeQasmSimulator"),T("qiskit.providers.fake_provider.FakeJob"),T("qiskit.providers.fake_provider.FakeQobj"),T("qiskit.providers.fake_provider.ConfigurableFakeBackend"),
     *[T("qiskit.providers.fake_provider."+n) for n in FAKE if n not in ("FakeBackend5QV2","FakeBackendV2","FakeJob","FakeQobj","FakeQasmSimulator","ConfigurableFakeBackend","FakeProvider","FakeProviderForBackendV2","FakeProviderFactory")],
     T("qiskit.providers.fake_provider.backends"),T("qiskit.providers.fake_provider.fake_backend_v2"),T("qiskit.providers.fake_provider.fake_provider"),T("qiskit.providers.fake_provider.fake_job"),T("qiskit.providers.fake_provider.fake_qobj")],
    "Before: `from qiskit.providers.fake_provider import FakeSherbrooke`  After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke` (same for FakeProvider). `FakeBackend5QV2()` -> `GenericBackendV2(num_qubits=5)` (from qiskit.providers.fake_provider; results differ). `ConfigurableFakeBackend` -> a suitable `FakeBackend`.",
    False,"")
add("Qiskit 1.0.0: `qiskit.providers.models` / pulse converter methods removed: `InstructionToQobjConverter.convert_acquire/convert_bundled_acquires/convert_set_frequency/convert_shift_frequency/convert_set_phase/convert_shift_phase/convert_delay/convert_play/convert_snapshot` and `QobjToInstructionConverter.convert_acquire/convert_set_phase/convert_shift_phase/convert_set_frequency/convert_shift_frequency/convert_delay/bind_pulse/convert_parametric/convert_snapshot`; replaced by protected methods reached by calling the converter object. Source: public defs absent at 1.0.2 in qiskit/qobj/converters/pulse_instruction.py.",
    [note("remove-deprecated-funcs-in-qobj-converter")],"method_removal","reference",
    [T("qiskit.qobj.converters.InstructionToQobjConverter",m) for m in ["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot"]]+
    [T("qiskit.qobj.converters.QobjToInstructionConverter",m) for m in ["convert_acquire","convert_set_phase","convert_shift_phase","convert_set_frequency","convert_shift_frequency","convert_delay","bind_pulse","convert_parametric","convert_snapshot"]],
    "Call the converter instance directly: `converter(shift, instruction)` instead of `converter.convert_shift_phase(shift, instruction)`.",
    True,"Exact entry-point calling convention of the converters was not verified for each removed method.")
add("Qiskit 1.0.0: pulse removals: `qiskit.pulse.library.ParametricPulse` and subclasses and the `qiskit.pulse.library.discrete` module (use SymbolicPulse); `qiskit.pulse.instructions.Call`; `ScheduleBlock.scoped_parameters`/`search_parameters`; legacy pulse builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings and the `default_transpiler_settings`/`default_circuit_scheduler_settings` arguments of pulse.builder.build. Source: files/defs absent at 1.0.2.",
    [note("remove-deprecated-parametric-pulses-class"),note("remove-discrete-pulse-library"),note("deprecate-pulse-instruction-call"),note("remove-pulse-scoped-parameters"),note("remove_deprecated_legacy_pulse_builder_commands")],"class_removal","reference",
    [T("qiskit.pulse.library.ParametricPulse"),T("qiskit.pulse.ParametricPulse"),T("qiskit.pulse.library.discrete"),T("qiskit.pulse.instructions.Call"),T("qiskit.pulse.instructions.call.Call"),
     T("qiskit.pulse.ScheduleBlock","scoped_parameters"),T("qiskit.pulse.ScheduleBlock","search_parameters"),
     T("qiskit.pulse.builder.call_gate"),T("qiskit.pulse.builder.cx"),T("qiskit.pulse.builder.u1"),T("qiskit.pulse.builder.u2"),T("qiskit.pulse.builder.u3"),T("qiskit.pulse.builder.x"),
     T("qiskit.pulse.builder.active_transpiler_settings"),T("qiskit.pulse.builder.active_circuit_scheduler_settings"),T("qiskit.pulse.builder.transpiler_settings"),T("qiskit.pulse.builder.circuit_scheduler_settings")],
    "ParametricPulse subclasses -> `SymbolicPulse` counterparts (e.g. `Gaussian`); discrete pulses (`qiskit.pulse.library.discrete.gaussian`) -> `pulse.Gaussian(...)`. `ScheduleBlock.scoped_parameters()` -> iterate `ScheduleBlock.references` and compare `.parameters`. Builder: build the schedule from a transpiled circuit via `schedule(qc, backend)` and call it with `pulse.call(sched)`, or read `backend.target['x'][(0,)].calibration`.",
    True,"Discrete-library function names and the discrete-to-SymbolicPulse parameter mapping were not enumerated (note defers to the 0.46 release notes).")
add("Qiskit 1.0.0: removed `qiskit.providers.models.backendconfiguration.PulseBackendConfiguration.control(channel=...)` argument and `qiskit.qobj.Qobj`? (not verified); only the argument change recorded elsewhere. Placeholder dropped.",[],"method_removal","environment",None,"n/a") if False else None
# quantum_info / misc
add("Qiskit 1.0.0: `Target.aquire_alignment` removed; use `Target.acquire_alignment`. Source: misspelled def absent at 1.0.2, correct def present.",
    [note("deprecate_aquire_alignment")],"method_removal","reference",[T("qiskit.transpiler.Target","aquire_alignment")],
    "`target.aquire_alignment` -> `target.acquire_alignment`.")
add("Qiskit 1.0.0: `Clifford.__getitem__`/`__setitem__` removed; index via `Clifford.tableau`. Source: defs in clifford.py at 0.45.2, absent at 1.0.2. NOTE: subscript expressions `cliff[i]` are not name references, so a pattern on the dunder members will not fire on them; the BC is kept but cannot be reliably located.",
    [note("deprecate_clifford_indexing")],"method_removal","reference",
    [T("qiskit.quantum_info.Clifford","__getitem__"),T("qiskit.quantum_info.Clifford","__setitem__")],
    "`cliff[i]` -> `cliff.tableau[i]`.",True,"Subscript use sites cannot be matched by a member-name pattern; review Clifford variables manually.")
add("Qiskit 1.0.0: `IntegerComparator.num_ancilla_qubits` removed; use `num_ancillas`. Source: def at integer_comparator.py:104 in 0.45.2, absent at 1.0.2. (Same-named properties on other classes remain.)",
    [note("5079_IntegerComparator")],"field_removal","read",[T("qiskit.circuit.library.IntegerComparator","num_ancilla_qubits")],
    "`comp.num_ancilla_qubits` -> `comp.num_ancillas`.",True,"Note text mentions `num_ancilla` while the sibling note names `num_ancillas`; replacement property name was not verified in source.")
add("Qiskit 1.0.0: `DAGCircuit.apply_operation_back`/`apply_operation_front` no longer accept `None` for `qargs`/`cargs`; pass `()`. Note this is a behaviour change (None raises) with unchanged signature defaults `()`.",
    [note("remove-dag-none")],None,"call",[T("qiskit.dagcircuit.DAGCircuit","apply_operation_back"),T("qiskit.dagcircuit.DAGCircuit","apply_operation_front")],
    "`dag.apply_operation_back(op, None, None)` -> `dag.apply_operation_back(op, (), ())`.") 
bcs[-1]["bc_type"]=None
add("Qiskit 1.0.0: `qiskit.quantum_info.operators.pauli` import path no longer allowed -- NOT included (path already absent at 0.45.2).",[],None,"environment",None,"n/a") if False else None
add("Qiskit 1.0.0: `convert_to_target` defaults changed: `add_delay` False->True and `filter_faulty` False->True. Source: backend_compat.py signature at 0.45.2 `add_delay: bool = False, filter_faulty: bool = False`, at 1.0.2 both `True`. A call is affected if it relies on either default; no argFilter is written because `omits` filters combine conditions conjunctively and would hide calls that omit only one.",
    [note("Update_backend_model_up_conversion_logic"),"qiskit/providers/backend_compat.py diff"],"default_value_change","call",
    [T("qiskit.providers.backend_compat.convert_to_target"),T("qiskit.providers.convert_to_target")],
    "To keep old results pass `add_delay=False, filter_faulty=False` explicitly.")
add("Qiskit 1.0.0: `generate_preset_pass_manager` `approximation_degree` default changed from None to 1.0 (no implicit approximation). Source: preset_passmanagers/__init__.py signature at 0.45.2 `approximation_degree=None`, at 1.0.2 `approximation_degree=1.0`; position index 14 in both.",
    [note("preset-pass-manager-approximation-degree"),"https://github.com/Qiskit/qiskit/pull/8595"],"default_value_change","call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "To keep old behaviour pass `approximation_degree=None` explicitly; otherwise nothing to change.",
    filt={"omits":[{"name":"approximation_degree","position":14}]})
add("Qiskit 1.0.0: `qiskit.transpiler.passes.RemoveResetInZeroState`-style... (not included)",[],None,"environment",None,"n/a") if False else None
add("Qiskit 1.0.0: default matplotlib circuit drawer style changed to `iqp` (old default is available as `clifford`). Affects `QuantumCircuit.draw('mpl')` / `circuit_drawer(output='mpl')` calls that set no style; visual-only change.",
    [note("iqp-default-1.0")],None,"call",
    [T("qiskit.circuit.QuantumCircuit","draw"),T("qiskit.visualization.circuit_drawer")],
    "To keep the previous look pass `style='clifford'`.")
add("Qiskit 1.0.0 release note (dep-estimator-paulilist): using a PauliList as observable in Estimator.run is no longer supported; wrap with SparsePauliOp(pauli_list). NOT confirmed in source: PauliList handling in qiskit/primitives/*.py is identical between 0.45.2 and 1.0.2 in the files inspected (only backend_estimator internals reference it), so no locatable pattern is emitted.",
    [note("dep-estimator-paulilist")],None,"environment",None,
    "`est.run(circ, pauli_list)` -> `est.run(circ, SparsePauliOp(pauli_list))` (from the release note only).",
    True,"Source confirmation missing; the failing code path was not located. Locatable only by reviewing Estimator.run observables manually.")
add("Qiskit 1.0.0: `QuantumCircuit.metadata` can no longer be set to None (must be a dict). Source: metadata setter at 0.45.2 accepts None with a DeprecationWarning (quantumcircuit.py:476-483); at 1.0.2 it raises TypeError (Only a dictionary is accepted for circuit metadata).",
    [note("rollup-removals")],None,"write",[T("qiskit.circuit.QuantumCircuit","metadata")],
    "`qc.metadata = None` -> `qc.metadata = {}`.")
add("Qiskit 1.0.0: environment: the `qiskit` distribution replaces `qiskit-terra` (commit e91947e1b); importing qiskit 1.0 in an environment that still has `qiskit-terra` installed raises ImportError (qiskit/__init__.py). Dependencies at 1.0.2: rustworkx>=0.14.0, symengine>=0.11 required on all platforms, psutil dropped; python >=3.8.",
    ["commit e91947e1b","qiskit/__init__.py diff","requirements.txt diff",note("terra-nullius"),note("add-token-swapper-synthesis-plugin"),note("platform-support"),note("symengine_1"),note("psutil-dependancy-removed")],None,"environment",None,
    "Create a fresh virtual environment and uninstall `qiskit-terra` before installing qiskit 1.0.x; any dependency requiring `qiskit-terra` must be upgraded. Do not use QISKIT_SUPPRESS_1_0_IMPORT_ERROR as a fix.")
add("Qiskit 1.0.0: environment: `qiskit.utils.parallel_map` default process count may change since psutil was removed; `ParameterExpression`/`symengine` now mandatory; QPY dump emits format version 11 by default (qpy/common.py QPY_VERSION 10->11).",
    [note("psutil-dependancy-removed"),note("fix-qpy-custom-gates-name-conflict")],None,"environment",None,"Set `num_processes`/QISKIT_NUM_PROCS if a specific worker count is required; use `qpy.dump(..., version=10)` only if older readers need the file.",False,"")
json.dump({"breaking_changes":bcs},open("work/bc_final_list.json","w"),indent=2)
print(len(bcs))
