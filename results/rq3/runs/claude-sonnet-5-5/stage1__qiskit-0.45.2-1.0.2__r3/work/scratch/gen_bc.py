import json, sys
out = sys.argv[1]
BCS = []
N = "releasenotes/notes/1.0/"
def add(desc, typ, targets, adapt, refs, bc_type=None, filt=None, info=None):
    d = {
        "Id": len(BCS),
        "Reference": refs,
        "BC_description": desc + " (introduced in Qiskit 1.0.0; confirmed absent/changed at tag 1.0.2 versus 0.45.2 in the library clone.)",
        "bc_type": bc_type,
        "Changed_object": {"type": typ},
        "Adaptation_method": adapt,
        "RequireInfo": info or "",
        "RequireInfoFlag": bool(info),
    }
    if targets:
        d["Changed_object"]["targets"] = targets
    if filt:
        d["Changed_object"]["argFilters"] = filt
    BCS.append(d)

def T(*fqns): return [{"fqn": f, "member": None} for f in fqns]
def M(fqns, members, unc=True):
    r = []
    for f in fqns:
        for m in members:
            e = {"fqn": f, "member": m}
            e["uncertain"] = bool(unc)
            r.append(e)
    return r

QC = ["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit", "qiskit.QuantumCircuit"]

add("The `qiskit.algorithms` module was removed (deprecated since 0.44). The primitive-based algorithms live in the standalone `qiskit_algorithms` package.",
    "reference", T("qiskit.algorithms"),
    "Before: `from qiskit.algorithms import VQE` -> After: `pip install qiskit-algorithms` and `from qiskit_algorithms import VQE`.",
    [N+"remove-qiskit-algorithms-a43541fe24b72208.yaml (upgrade)"])
add("The `qiskit.opflow` module was removed (deprecated since 0.44). Migration instructions are in the external Opflow Migration Guide.",
    "reference", T("qiskit.opflow"),
    "No single drop-in replacement; the release note points to the Opflow Migration Guide (https://qisk.it/opflow_migration), which was not fetched. Typical replacement is qiskit.quantum_info operators (SparsePauliOp, Pauli, Statevector) with primitives.",
    [N+"remove-opflow-qi-utils-3debd943c65b17da.yaml (upgrade)", "https://qisk.it/opflow_migration"],
    info="Migration guide is external and was not read; the fix depends on how opflow was used.")
add("The `qiskit.extensions` module was removed (UnitaryGate, Initialize, Isometry, UCGate, DiagonalGate, HamiltonianGate, UCRXGate/UCRYGate/UCRZGate, UCPauliRotGate, MCGupDiag, SingleQubitUnitary, Snapshot, ExtensionError). The gates are available in `qiskit.circuit.library`; SingleQubitUnitary, Snapshot and ExtensionError have no equivalent except SingleQubitUnitary -> UnitaryGate.",
    "reference", T("qiskit.extensions"),
    "Before: `from qiskit.extensions import UnitaryGate` -> After: `from qiskit.circuit.library import UnitaryGate` (same for Initialize, Isometry, UCGate, DiagonalGate, HamiltonianGate, UCRXGate, UCRYGate, UCRZGate, UCPauliRotGate). `SingleQubitUnitary(u)` -> `UnitaryGate(u)`. `Snapshot` -> Aer save instructions. `ExtensionError` has no replacement. `MCGupDiag` is at qiskit.circuit.library.generalized_gates.mcg_up_diag.",
    [N+"remove-extensions-ce520ba419c93c58.yaml (upgrade_circuits)", "git show 1.0.2:qiskit/extensions -> absent"])
add("QuantumCircuit methods that were thin wrappers over the removed `qiskit.extensions` gates were removed: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. (`QuantumCircuit.isometry` was attached from qiskit.extensions at 0.45.2; no def exists at 1.0.2.)",
    "reference", M(QC, ["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"]),
    "Append the instruction explicitly, e.g. Before: `qc.ucrx(angles, q_controls, q_target)` -> After: `from qiskit.circuit.library import UCRXGate; qc.append(UCRXGate(angles), [q_target] + q_controls)` (argument order must be checked per gate); `qc.diagonal(d, qubits)` -> `qc.append(DiagonalGate(d), qubits)`; `qc.hamiltonian(op, time, qubits)` -> `qc.append(HamiltonianGate(op, time), qubits)`; `qc.isometry(...)`/`qc.iso(...)` -> `qc.append(Isometry(...), qubits)`; `qc.uc(...)` -> `qc.append(UCGate(...), qubits)`; `qc.squ(u, q)` -> `qc.unitary(u, q)`.",
    [N+"remove-extensions-ce520ba419c93c58.yaml (upgrade_circuits)"],
    bc_type="method_removal",
    info="The release note only says the operations can be performed by appending the instruction; exact per-gate qubit ordering was not derived.")
add("Deprecated duplicated QuantumCircuit methods were removed: cnot, toffoli, fredkin, mct, i.",
    "reference", M(QC, ["cnot","toffoli","fredkin","mct","i"]),
    "Before: `qc.cnot(0,1)` -> After: `qc.cx(0,1)`; `qc.toffoli(...)` -> `qc.ccx(...)`; `qc.fredkin(...)` -> `qc.cswap(...)`; `qc.mct(...)` -> `qc.mcx(...)`; `qc.i(q)` -> `qc.id(q)`.",
    [N+"remove-extensions-ce520ba419c93c58.yaml (upgrade_circuits)"], bc_type="method_removal")
add("`QuantumCircuit.bind_parameters` was removed (deprecated in 0.45).",
    "reference", M(QC, ["bind_parameters"]),
    "Before: `qc.bind_parameters(values)` -> After: `qc.assign_parameters(values)` (drop-in with defaults; note assign_parameters has `inplace=False` by default, as did bind_parameters).",
    [N+"remove-bind-parameters-13da38072c28a881.yaml (upgrade_circuits)"], bc_type="method_removal")
add("The OpenQASM 2 string exporters `QuantumCircuit.qasm()`, `Instruction.qasm()`, `QuantumRegister.qasm()`/`ClassicalRegister.qasm()` (Register.qasm) were removed.",
    "reference", M(QC + ["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister","qiskit.circuit.register.Register"], ["qasm"]),
    "Before: `qc.qasm()` -> After: `from qiskit import qasm2; qasm2.dumps(qc)` (or `qasm2.dump(qc, file)`). For pygments-formatted output use the `openqasm-pygments` package. `Instruction.qasm()` / `Register.qasm()` have no replacement; export the whole QuantumCircuit instead.",
    [N+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", N+"deprecate-circuit-qasm-e5bbad027388e3f2.yaml", N+"rollup-removals-ce8326ea90c0ad99.yaml (upgrade_qasm)"], bc_type="method_removal")
add("The data attributes `QuantumCircuit.header` and `QuantumCircuit.extension_lib` were removed (internal details of the old OpenQASM 2 exporter).",
    "read", M(QC, ["header","extension_lib"]),
    "No replacement; use `qiskit.qasm2.dumps(qc)` to export OpenQASM 2.",
    [N+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml (upgrade_circuits)"], bc_type="field_removal")
add("`qiskit.execute_function` and `qiskit.execute` were removed (deprecated in 0.46).",
    "reference", T("qiskit.execute","qiskit.execute_function","qiskit.execute_function.execute"),
    "Before: `job = execute(circuit, backend)` -> After: `from qiskit import transpile; job = backend.run(transpile(circuit, backend))`; or use `qiskit.primitives.BackendSampler(backend).run(circuit)`. Pass transpile options to transpile() and run options to backend.run().",
    [N+"remove-execute-699e9aca1662c174.yaml (upgrade_misc)"], bc_type="method_removal")
add("`qiskit.BasicAer` and the `qiskit.providers.basicaer` module (BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy) were removed; `qiskit.providers.basic_provider` replaces them.",
    "reference", T("qiskit.BasicAer","qiskit.providers.basicaer"),
    "Before: `from qiskit import BasicAer; b = BasicAer.get_backend('qasm_simulator')` -> After: `from qiskit.providers.basic_provider import BasicProvider; b = BasicProvider().get_backend('basic_simulator')` (or `BasicSimulator()`). Statevector simulator -> `qiskit.quantum_info.Statevector(qc)`; unitary simulator -> `qiskit.quantum_info.Operator(qc).data`. BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.",
    [N+"refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml (upgrade_providers)"], bc_type="class_removal")
add("`qiskit.Aer` and the import path `qiskit.providers.aer` were removed.",
    "reference", T("qiskit.Aer","qiskit.providers.aer"),
    "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator` -> After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (requires `pip install qiskit-aer`). Pulse jobs are no longer supported in fake backends.",
    [N+"remove-aer-hooks-1144714bbbdd0fe8.yaml (upgrade_misc)"], bc_type="class_removal")
add("`qiskit.IBMQ` was removed.",
    "reference", T("qiskit.IBMQ"),
    "Migrate to the `qiskit-ibm-provider` package (`from qiskit_ibm_provider import IBMProvider`); see the linked migration guide in the release note.",
    [N+"remove-ibmq-4bb57a04991da9af.yaml (upgrade_misc)"], bc_type="field_removal",
    info="Replacement is in an external migration guide that was not read.")
add("The `qiskit.tools` package was removed (`qiskit.tools.jupyter`, `qiskit.tools.monitor`, `qiskit.tools.events`/`progressbar`, `qiskit.tools.visualization`, `qiskit.tools.parallel_map`).",
    "reference", T("qiskit.tools"),
    "`qiskit.tools.parallel_map` -> `qiskit.utils.parallel_map`; `qiskit.tools.visualization` -> `qiskit.visualization`; `progressbar`/`events` -> use e.g. `tqdm`; jupyter/monitor -> `qiskit_ibm_provider.jupyter` / no replacement.",
    [N+"remove-tools-2d13fc5ec1f45336.yaml", N+"remove-ibmq-4bb57a04991da9af.yaml", N+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml (upgrade_misc: qasm_widget)"], bc_type=None)
add("`qiskit.test` was removed from the public API (including `qiskit.test.mock`, `QiskitTestCase`).",
    "reference", T("qiskit.test"),
    "No alternative provided; for mock backends use `qiskit.providers.fake_provider` (or qiskit_ibm_runtime.fake_provider). Clients needing a test harness should define their own base class.",
    [N+"remove-qiskit-test-8f3f43ed2a185f2f.yaml", N+"remove-ibmq-4bb57a04991da9af.yaml"])
add("`qiskit.__qiskit_version__` was removed.",
    "reference", T("qiskit.__qiskit_version__"),
    "Before: `qiskit.__qiskit_version__` -> After: `qiskit.__version__`.",
    [N+"__qiskit_version__11305-bcf134513641462b.yaml (upgrade_misc)"], bc_type="field_removal")

# fake provider
FP = "qiskit.providers.fake_provider"
backs = [l.strip() for l in open(sys.argv[2]) if l.strip()]
fp_names = ["FakeProvider","FakeProviderForBackendV2","FakeProviderFactory","FakeBackendV2","FakeBackend5QV2","FakeQasmSimulator","FakeJob","FakeQobj","FakeMumbaiFractionalCX","ConfigurableFakeBackend"]
tg = T(*[f"{FP}.{n}" for n in fp_names + backs])
tg += T(f"{FP}.backends", f"{FP}.fake_provider", f"{FP}.fake_backend_v2", f"{FP}.fake_qasm_simulator", f"{FP}.fake_job", f"{FP}.fake_qobj", f"{FP}.fake_mumbai_v2", f"{FP}.utils.configurable_backend")
add("The provider-specific fake backends and helpers in `qiskit.providers.fake_provider` were removed: FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2/FakeBackend5QV2/FakeBackendV2LegacyQubitProps/FakeBackendSimple, FakeQasmSimulator, FakeJob, FakeQobj, FakeMumbaiFractionalCX, ConfigurableFakeBackend and all 90 named system backends (FakeAlmaden ... FakeYorktownV2, FakeSherbrooke, ...). Retained: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2.",
    "reference", tg,
    "Before: `from qiskit.providers.fake_provider import FakeSherbrooke` -> After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke` (also FakeProvider and the V2 backends). `FakeBackend5QV2()` -> `GenericBackendV2(num_qubits=5)` (generic properties, results differ). ConfigurableFakeBackend -> a suitable FakeBackend / GenericBackendV2.",
    [N+"remove-fake-provider-and-backends-2fcf5256c772935f.yaml", N+"remove-configfake-c009f3d28b4fa12b.yaml", "commit 84f0d9bf7", "commit 0139103ff", "git show 0.45.2:qiskit/providers/fake_provider/backends/__init__.py (90 names)"], bc_type="class_removal",
    info="FakeBackendV2LegacyQubitProps and FakeBackendSimple are named in the notes but were not found as separate entries in the 0.45.2 package __init__; they are covered via the fake_backend_v2 module target.")
add("The `BackendProperties`/`PulseDefaults` models used by `FakeOpenPulse2Q` were changed (made internally consistent, added instructions); results of compiling to this backend can differ.",
    "call", [{"fqn": f"{FP}.FakeOpenPulse2Q", "member": "__init__", "uncertain": False}, {"fqn": f"{FP}.fake_openpulse_2q.FakeOpenPulse2Q", "member": "__init__", "uncertain": False}],
    "If the previous model objects were relied on as a compile target, transpile with Qiskit 0.46 and serialize via qpy.dump, then load in 1.0.",
    [N+"fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml (upgrade_providers)"], info="Behavioural change of data model; no concrete code migration given.")
add("Default values of `add_delay` and `filter_faulty` changed from False to True in `convert_to_target` and `BackendV2Converter.__init__`: delay instructions are now added and faulty qubits/instructions filtered by default.",
    "call", [{"fqn":"qiskit.providers.convert_to_target","member":None},{"fqn":"qiskit.providers.backend_compat.convert_to_target","member":None},
             {"fqn":"qiskit.providers.BackendV2Converter","member":"__init__","uncertain":False},{"fqn":"qiskit.providers.backend_compat.BackendV2Converter","member":"__init__","uncertain":False}],
    "To keep old behaviour pass `add_delay=False, filter_faulty=False` explicitly.",
    [N+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (upgrade_providers)", "git diff 0.45.2 1.0.2 -- qiskit/providers/backend_compat.py"], bc_type="default_value_change")
add("The default of `approximation_degree` in `generate_preset_pass_manager` changed from `None` to `1.0` (no implicit approximation).",
    "call", [{"fqn":"qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","member":None}],
    "To keep the old implicit approximation pass `approximation_degree=None` explicitly (old default); otherwise nothing to change.",
    [N+"preset-pass-manager-approximation-degree-503198b1974adf79.yaml", "qiskit/transpiler/preset_passmanagers/__init__.py: approximation_degree=None -> 1.0", "https://github.com/Qiskit/qiskit/pull/8595"],
    bc_type="default_value_change", filt={"omits":[{"name":"approximation_degree","position":14}]})
add("`IntegerComparator.num_ancilla_qubits` was removed.",
    "read", M(["qiskit.circuit.library.IntegerComparator","qiskit.circuit.library.arithmetic.IntegerComparator","qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator"], ["num_ancilla_qubits"]),
    "Before: `comp.num_ancilla_qubits` -> After: `comp.num_ancilla`.",
    [N+"5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"], bc_type="field_removal")
add("`Bit.register` and `Bit.index` (also on Qubit/Clbit) were removed.",
    "read", M(["qiskit.circuit.Bit","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.AncillaQubit","qiskit.circuit.bit.Bit"], ["register","index"]),
    "Before: `qubit.index`, `qubit.register` -> After: `loc = circuit.find_bit(qubit)`; `loc.index` is the index in the circuit, `loc.registers` is a list of `(register, index)` pairs.",
    [N+"fixes_10744-83e5f33f5db74a22.yaml"], bc_type="field_removal")
add("`Clifford.__getitem__` / `__setitem__` (indexing a Clifford) were removed.",
    "reference", T("qiskit.quantum_info.Clifford","qiskit.quantum_info.operators.symplectic.Clifford","qiskit.quantum_info.operators.symplectic.clifford.Clifford"),
    "Before: `cliff[i]` -> After: `cliff.tableau[i]` (index or iterate through the `Clifford.tableau` attribute). The locator cannot match subscripts, so every use of the class is reported; the repair step must pick those that index a Clifford.",
    [N+"deprecate_clifford_indexing-5e3500301a696bdc.yaml"], bc_type="method_removal")
add("`Target.aquire_alignment` (misspelled) was removed.",
    "reference", M(["qiskit.transpiler.Target","qiskit.transpiler.target.Target"], ["aquire_alignment"]),
    "Before: `target.aquire_alignment` -> After: `target.acquire_alignment`.",
    [N+"deprecate_aquire_alignment-28f64480ed838328.yaml"], bc_type="field_removal")
add("`qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` was removed.",
    "reference", T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
    "Before: `get_vf2_call_limit(...)` -> After: `get_vf2_limits(...)` from the same module (a different function with signature get_vf2_limits(optimization_level, layout_method, initial_layout); the return shape was not compared).",
    [N+"deprecation-passmanager-0.25-95eb9b45b517370a.yaml"], bc_type="method_removal",
    info="Return shape of get_vf2_limits not compared against get_vf2_call_limit in this pass.")
add("`DAGCircuit.apply_operation_back/front` no longer accept `None` for `qargs` or `cargs`; pass `()`.",
    "call", M(["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"], ["apply_operation_back","apply_operation_front"]),
    "Before: `dag.apply_operation_back(op, None, None)` -> After: `dag.apply_operation_back(op, (), ())`.",
    [N+"remove-dag-none-be220777dc246803.yaml", "git diff 0.45.2 1.0.2 -- qiskit/dagcircuit/dagcircuit.py"])
PM = ["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"]
add("`PassManager.append/replace` lost the `max_iteration` argument and the `**flow_controller_conditions` keyword sugar (e.g. `condition=`, `do_while=`); explicit flow controllers are required.",
    "call", M(PM, ["append","replace"]),
    "Before: `pm.append(p, condition=cond, do_while=dw)` -> After: `from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(p, do_while=dw), condition=cond))`. `max_iteration` can be set in the PassManager constructor.",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml", "git diff 0.45.2 1.0.2 -- qiskit/transpiler/passmanager.py"])
add("`PassManager.passes()` / `StagedPassManager.passes()` were removed.",
    "reference", M(PM, ["passes"]),
    "Before: `pm.passes()` -> After: `pm.to_flow_controller().tasks` (a tuple of tasks; different shape from the old list of dicts).",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml"], bc_type="method_removal")
FC = "qiskit.passmanager.flow_controllers"
add("The `append` methods of the built-in flow controllers were removed and the legacy classes `qiskit.passmanager.flow_controllers.FlowController`, `qiskit.transpiler.fencedobjs` (FencedObject, FencedPropertySet, FencedDAGCircuit) and `qiskit.transpiler.runningpassmanager.RunningPassManager` were removed.",
    "reference", M([f"{FC}.ConditionalController",f"{FC}.DoWhileController",f"{FC}.FlowControllerLinear","qiskit.passmanager.ConditionalController","qiskit.passmanager.DoWhileController"], ["append"])
      + T(f"{FC}.FlowController","qiskit.transpiler.fencedobjs","qiskit.transpiler.runningpassmanager"),
    "Pass the full task list when constructing the controller: `ConditionalController([p1, p2], condition=c)` instead of creating it empty and calling `.append`. FlowController -> use ConditionalController/DoWhileController/FlowControllerLinear; fenced objects and RunningPassManager have no replacement.",
    [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml"], bc_type="class_removal")
add("`ScheduleBlock.scoped_parameters` and `ScheduleBlock.search_parameters` were removed.",
    "reference", M(["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"], ["scoped_parameters","search_parameters"]),
    "Use `ScheduleBlock.parameters`, and iterate `ScheduleBlock.references` comparing against the `parameters` of sub-references to tell which subroutine uses a parameter.",
    [N+"remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "https://github.com/Qiskit/qiskit/issues/11654"], bc_type="method_removal")
add("`PrimitiveJob.submit` was removed (and `wait_for_final_state`, inherited from JobV1); `PrimitiveJob` now inherits `BasePrimitiveJob` instead of `JobV1`.",
    "reference", M(["qiskit.primitives.PrimitiveJob","qiskit.primitives.primitive_job.PrimitiveJob"], ["submit","wait_for_final_state"]),
    "Do not call `job.submit()`; primitive `run()` already submits. Use `job.result()`/`job.status()`. Do not rely on JobV1 methods.",
    [N+"update-primitive-job-f5c9b31f68c3ec3d.yaml", "git show 1.0.2:qiskit/primitives/primitive_job.py (only _submit)"], bc_type="method_removal")
add("`BasePrimitiveResult` was renamed to private `_BasePrimitiveResult`, and its `decompose`, `experiments` and `num_experiments` helpers (inherited by `SamplerResult`/`EstimatorResult`) were removed.",
    "reference", T("qiskit.primitives.base.base_result.BasePrimitiveResult")
      + M(["qiskit.primitives.SamplerResult","qiskit.primitives.EstimatorResult","qiskit.primitives.base.sampler_result.SamplerResult","qiskit.primitives.base.estimator_result.EstimatorResult"], ["decompose","experiments","num_experiments"], unc=False),
    "Before: `class R(BasePrimitiveResult)` / `result.experiments` -> After: define a dataclass/own base class; iterate `result.metadata`, `result.quasi_dists` / `result.values` directly.",
    ["commit 6141d74b3 (#11576), #11054", "git show 1.0.2:qiskit/primitives/base/base_result.py"], bc_type="class_removal",
    info="No release note in the 1.0 range (0.45/0.46 notes were stripped, #11840); migration for decompose/experiments derived only from source, not an upstream guide.")
add("The V1 primitive base-class properties `circuits`, `observables`, `parameters` (BaseEstimator) and `circuits`, `parameters` (BaseSampler) were removed.",
    "read", M(["qiskit.primitives.BaseEstimator","qiskit.primitives.Estimator","qiskit.primitives.BackendEstimator","qiskit.primitives.BaseSampler","qiskit.primitives.Sampler","qiskit.primitives.BackendSampler"], ["circuits","observables","parameters"], unc=False),
    "Keep the circuits/observables you pass to `run()` yourself; the primitives no longer expose them.",
    ["commit 6141d74b3 (#11576)", "git diff 0.45.2 1.0.2 -- qiskit/primitives/base/base_estimator.py base_sampler.py"], bc_type="field_removal",
    info="Not mentioned in 1.0 release notes; derived from the source diff only.")
add("Passing a `PauliList` as an observable to `Estimator.run` is no longer supported.",
    "call", M(["qiskit.primitives.Estimator","qiskit.primitives.BackendEstimator","qiskit.primitives.BaseEstimator"], ["run"], unc=False),
    "Before: `estimator.run(circ, pauli_list)` -> After: `estimator.run(circ, SparsePauliOp(pauli_list))`.",
    [N+"dep-estimator-paulilist-ef2bb2865b66f012.yaml"])
add("`qiskit.pulse.library.ParametricPulse` and its module `parametric_pulses` were removed.",
    "reference", T("qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses"),
    "Use `qiskit.pulse.library.SymbolicPulse` (or `ScalableSymbolicPulse`).",
    [N+"remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml"], bc_type="class_removal")
dn = ["constant","zero","square","sawtooth","triangle","cos","sin","gaussian","gaussian_deriv","sech","sech_deriv","gaussian_square","drag"]
add("The discrete pulse library (`qiskit.pulse.library.discrete` and the lowercase functions constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag exported from `qiskit.pulse.library`) was removed.",
    "reference", T("qiskit.pulse.library.discrete", *[f"qiskit.pulse.library.{n}" for n in dn]),
    "Use the SymbolicPulse counterpart, e.g. Before: `gaussian(duration, amp, sigma)` -> After: `Gaussian(duration, amp, sigma)` (class names are CamelCase: Constant, Square, Sawtooth, Triangle, Cos, Sin, Gaussian, GaussianDeriv, Sech, SechDeriv, GaussianSquare, Drag). The old functions returned Waveform; call `.get_waveform()` on the new pulse if a Waveform is needed.",
    [N+"remove-discrete-pulse-library-d7aa098a528161df.yaml"], bc_type="method_removal",
    info="Release note defers to 0.46 notes for the per-pulse mapping; the CamelCase mapping and Waveform conversion were not verified from an upstream guide here.")
add("`qiskit.pulse.instructions.Call` (also `qiskit.pulse.Call`) was removed.",
    "reference", T("qiskit.pulse.Call","qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call"),
    "No alternative pulse instruction is provided.",
    [N+"deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"], bc_type="class_removal")
PB = ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]
add("Pulse-builder functions that injected circuits/gates into the pulse context were removed: call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings; `pulse.call` no longer accepts QuantumCircuit/Gate.",
    "reference", T(*[f"qiskit.pulse.builder.{n}" for n in PB], *[f"qiskit.pulse.{n}" for n in PB]),
    "Build a schedule first and call that: `sched = backend.defaults().instruction_schedule_map.get('x', (0,))` (V1) or `backend.target['x'][(0,)].calibration` (V2), then `with pulse.build(backend): pulse.call(sched)`.",
    [N+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"], bc_type="method_removal")
for kw in ("default_transpiler_settings","default_circuit_scheduler_settings"):
    add(f"The `{kw}` keyword of `pulse.builder.build` was removed.",
        "call", T("qiskit.pulse.build","qiskit.pulse.builder.build"),
        f"Drop the `{kw}` argument; there is no replacement (circuit scheduling inside pulse builder was removed).",
        [N+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"], bc_type="optional_param_removal", filt={"keywords":[kw]})
conv = ["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot"]
conv2 = ["convert_acquire","convert_set_phase","convert_shift_phase","convert_set_frequency","convert_shift_frequency","convert_delay","bind_pulse","convert_parametric","convert_snapshot"]
P = "qiskit.qobj.converters.pulse_instruction."
add("Public converter methods were removed from `InstructionToQobjConverter` (convert_acquire, convert_bundled_acquires, convert_set_frequency, convert_shift_frequency, convert_set_phase, convert_shift_phase, convert_delay, convert_play, convert_snapshot) and `QobjToInstructionConverter` (convert_acquire, convert_set_phase, convert_shift_phase, convert_set_frequency, convert_shift_frequency, convert_delay, bind_pulse, convert_parametric, convert_snapshot).",
    "reference", M([P+"InstructionToQobjConverter","qiskit.qobj.InstructionToQobjConverter","qiskit.qobj.converters.InstructionToQobjConverter"], conv)
      + M([P+"QobjToInstructionConverter","qiskit.qobj.QobjToInstructionConverter","qiskit.qobj.converters.QobjToInstructionConverter"], conv2),
    "Call the converter instance itself like a function (`converter(shift, instruction)`), which dispatches to protected methods.",
    [N+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"], bc_type="method_removal")
add("The `qiskit.visualization.pulse` package (SchedStyle, PulseStyle, matplotlib.EventsOutputChannels/WaveformDrawer/ScheduleDrawer, interpolation.interp1d/step_wise) was removed.",
    "reference", T("qiskit.visualization.pulse"),
    "Use `qiskit.visualization.pulse_drawer` (backed by `pulse_v2`).",
    [N+"remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"], bc_type=None)
add("The module `qiskit.visualization.qcstyle` was removed.",
    "reference", T("qiskit.visualization.qcstyle"),
    "Before: `from qiskit.visualization.qcstyle import DefaultStyle` -> After: `from qiskit.visualization.circuit.qcstyle import DefaultStyle`.",
    [N+"iqp-default-1.0-d9335e866ac8fdbc.yaml (upgrade_visualization)"])
add("`num_to_latex_ket` and `numbers_to_latex_terms` were removed from `qiskit.visualization.state_visualization`.",
    "reference", T("qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
    "No Qiskit replacement; use Sympy `nsimplify` and `latex`.",
    [N+"fix_11143-d32a262538873a9d.yaml"], bc_type="method_removal")
add("`plot_histogram` no longer accepts a `QuasiDistribution`, `ProbDistribution` or distribution dictionary in `data` (the quasi-distribution support was removed).",
    "call", T("qiskit.visualization.plot_histogram","qiskit.visualization.counts_visualization.plot_histogram"),
    "Before: `plot_histogram(quasi_dist)` -> After: `plot_distribution(quasi_dist)` (`from qiskit.visualization import plot_distribution`). Plain counts dicts still work with plot_histogram.",
    [N+"remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"], info="Argument-dependent (type of data); no argument filter can express it, so every call is reported.")
add("Default matplotlib circuit style changed to `iqp` (previously the `default` style): calls that do not pass `style` render differently with output='mpl'.",
    "call", T("qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),
    "To keep the old look pass `style='clifford'` (the 0.45.2 source says the old default is the current 'clifford' style and that 'iqp' is the new default); otherwise no change needed.",
    [N+"iqp-default-1.0-d9335e866ac8fdbc.yaml", "git diff 0.45.2 1.0.2 -- qiskit/visualization/circuit/qcstyle.py (default_style_dict iqp.json)"],
    filt={"omits":[{"name":"style","position":3}]}, info="Only affects output='mpl'; the output argument is not part of the filter, so text/latex calls are reported too.")
add("Default matplotlib circuit style changed to `iqp` for `QuantumCircuit.draw` (style omitted).",
    "call", M(QC, ["draw"], unc=True),
    "Pass an explicit `style=` to keep a given look.",
    [N+"iqp-default-1.0-d9335e866ac8fdbc.yaml"], filt={"omits":[{"name":"style","position":3}]}, info="Same caveat as the circuit_drawer BC.")
add("The `link_interval_dt` style key of `QiskitTimelineStyle` was removed; use `link_interval_percent`.",
    "reference", T("qiskit.visualization.timeline.stylesheet.QiskitTimelineStyle"),
    "Before: `{'formatter.margin.link_interval_dt': 30}` -> After: `{'formatter.margin.link_interval_percent': 0.01}` (units changed: percent of the canvas).",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml (upgrade_visualization)", "git show 0.45.2:qiskit/visualization/timeline/stylesheet.py (_deprecated_keys)"],
    info="Key usage is a dict string, which the locator cannot match; every use of the style class is reported.")

# utils
U = "qiskit.utils"
um = ["arithmetic","circuit_utils","entangler_map","name_unnamed_args","validation","algorithm_globals","quantum_instance","backend_utils","mitigation","measurement_error_mitigation","run_circuits"]
un = ["QuantumInstance","algorithm_globals","summarize_circuits","get_entangler_map","validate_entangler_map","has_ibmq","has_aer","name_args"]
add("Algorithm/opflow-era utilities in `qiskit.utils` were removed: the modules arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals, quantum_instance, backend_utils, mitigation, measurement_error_mitigation, run_circuits, and the names QuantumInstance, algorithm_globals, summarize_circuits, get_entangler_map, validate_entangler_map, has_ibmq, has_aer, name_args.",
    "reference", T(*[f"{U}.{n}" for n in um + un]),
    "`QuantumInstance` -> primitives (see https://qisk.it/qi_migration); `algorithm_globals` and `qiskit.utils.validation` -> `qiskit_algorithms.utils`; others have no replacement (internal to algorithms/opflow).",
    [N+"remove-algorithm-utils-707648b69af439dc.yaml", N+"remove-opflow-qi-utils-3debd943c65b17da.yaml", "git show 0.45.2:qiskit/utils/__init__.py"], bc_type="class_removal",
    info="QuantumInstance migration guide is external and was not read.")
add("`qiskit.transpiler.synthesis` was removed (aqc, graysynth, cnot_synth).",
    "reference", T("qiskit.transpiler.synthesis"),
    "`qiskit.transpiler.synthesis.aqc` -> `qiskit.synthesis.unitary.aqc` (AQCSynthesisPlugin -> `qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin`); `graysynth` -> `qiskit.synthesis.synth_cnot_phase_aam`; `cnot_synth` -> `qiskit.synthesis.synth_cnot_count_full_pmh`.",
    [N+"remove-transpiler-synthesis-3efbd076905ed141.yaml"])
qs = ["OneQubitEulerDecomposer","TwoQubitBasisDecomposer","XXDecomposer","two_qubit_cnot_decompose","decompose_clifford","decompose_cnotdihedral","cnot_rxx_decompose"]
add("`qiskit.quantum_info.synthesis` was removed, and OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, decompose_clifford were no longer exported from `qiskit.quantum_info`; decompose_cnotdihedral and cnot_rxx_decompose were deleted.",
    "reference", T("qiskit.quantum_info.synthesis", *[f"qiskit.quantum_info.{n}" for n in qs]),
    "`from qiskit.quantum_info import OneQubitEulerDecomposer` -> `from qiskit.synthesis import OneQubitEulerDecomposer` (same for TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose; TwoQubitWeylDecomposition now public there). `decompose_clifford` -> `qiskit.synthesis.synth_clifford_full`; `decompose_cnotdihedral` -> `qiskit.synthesis.synth_cnotdihedral_full`. `cnot_rxx_decompose` has no replacement.",
    [N+"remove_qinfo_synthesis-1917c7ccfcc62180.yaml", N+"deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"], bc_type="alias_removal")
add("The deprecated `target` keyword alias when calling `TwoQubitBasisDecomposer` instances as functions was removed; use the first positional argument or `unitary=`.",
    "reference", T("qiskit.synthesis.TwoQubitBasisDecomposer","qiskit.synthesis.two_qubit.two_qubit_decompose.TwoQubitBasisDecomposer"),
    "Before: `decomposer(target=mat)` -> After: `decomposer(mat)` or `decomposer(unitary=mat)`.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml (upgrade_transpiler)"], bc_type="optional_param_removal",
    info="Locator reports every use of the class: calls on an instance with `target=` cannot be matched directly.")
add("The `Unroller` transpiler pass was removed.",
    "reference", T("qiskit.transpiler.passes.Unroller","qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller"),
    "Before: `Unroller(basis_gates)` -> After: `PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)])` with `std_eqlib = StandardEquivalenceLibrary` from `qiskit.circuit.library.standard_gates.equivalence_library`.",
    [N+"remove-deprecated-unroller-4693330708c681e0.yaml"], bc_type="class_removal")
add("The `NoiseAdaptiveLayout` and `CrosstalkAdaptiveSchedule` passes (and the `\"noise_adaptive\"` layout_method plugin) were removed.",
    "reference", T("qiskit.transpiler.passes.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.NoiseAdaptiveLayout","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule"),
    "Use `VF2Layout` / `VF2PostLayout` instead of NoiseAdaptiveLayout. CrosstalkAdaptiveSchedule has no replacement (use Qiskit 0.46.x). `transpile(layout_method='noise_adaptive')` must be changed too (string value not locatable).",
    [N+"remove-old-noise-passes-7e157023a04f5f16.yaml"], bc_type="class_removal")
add("`LinearFunctionsSynthesis` was removed.",
    "reference", T("qiskit.transpiler.passes.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.LinearFunctionsSynthesis","qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis"),
    "Use `HighLevelSynthesis` instead.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml"], bc_type="class_removal")
add("The import paths `qiskit.transpiler.passes.scheduling.calibration_creators` and `qiskit.transpiler.passes.scheduling.rzx_templates` were removed.",
    "reference", T("qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"),
    "Import `RZXCalibrationBuilder`, `RZXCalibrationBuilderNoEcho` and `rzx_templates` from `qiskit.transpiler.passes`.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml"], bc_type="alias_removal")
add("`qiskit.converters.ast_to_dag` and the legacy OpenQASM 2 parser package `qiskit.qasm` (Qasm, node classes, ...) were removed.",
    "reference", T("qiskit.qasm","qiskit.converters.ast_to_dag","qiskit.converters.ast_to_dag.ast_to_dag"),
    "Parse with `QuantumCircuit.from_qasm_file(path)` / `QuantumCircuit.from_qasm_str(s)` (or `qiskit.qasm2.load/loads`), then `circuit_to_dag(qc)` if a DAG is needed.",
    [N+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "git ls-tree 1.0.2 qiskit/qasm (only .inc files remain)"], bc_type="class_removal")
add("The module `qiskit.circuit.qpy_serialization` was removed.",
    "reference", T("qiskit.circuit.qpy_serialization"),
    "Use `qiskit.qpy` (`from qiskit import qpy; qpy.dump/load`).",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml (upgrade_qpy)"], bc_type="alias_removal")
add("Importing `Int1`, `Int2`, `classical_function` (and `BooleanExpression`, exposed through the same lazy hook at 0.45.2) from `qiskit.circuit` no longer works.",
    "reference", T("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.classical_function","qiskit.circuit.BooleanExpression"),
    "Import from `qiskit.circuit.classicalfunction` (requires `tweedledum`): `from qiskit.circuit.classicalfunction import classical_function`; `from qiskit.circuit.classicalfunction.types import Int1, Int2`.",
    [N+"remove-cfun-toplevel-5d0d58bed83d57ed.yaml", "git show 0.45.2:qiskit/circuit/__init__.py (_DEPRECATED_NAMES)"], bc_type="alias_removal",
    info="Release note also names `BooleanFunction`, which is not present in qiskit/circuit at 0.45.2; it was left out of the targets.")
add("Setting `QuantumCircuit.metadata = None` is no longer allowed; `Register.name_format` was removed.",
    "write", M(QC, ["metadata"], unc=False) + M(["qiskit.circuit.Register","qiskit.circuit.register.Register","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister"], ["name_format"], unc=False),
    "Before: `qc.metadata = None` -> After: `qc.metadata = {}`. `Register.name_format` has no replacement (any register name is accepted; the old pattern was `[a-z][a-zA-Z0-9_]*`).",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml (upgrade_circuits)"], info="The locator reports every write of `metadata`; only `= None` assignments are affected. name_format reads are not covered by a write pattern.")
add("`process_fidelity`, `average_gate_fidelity`, `gate_error` and `diamond_norm` no longer coerce arbitrary inputs to the expected types.",
    "call", T(*[f"qiskit.quantum_info.{n}" for n in ["process_fidelity","average_gate_fidelity","gate_error","diamond_norm"]],
              *[f"qiskit.quantum_info.operators.measures.{n}" for n in ["process_fidelity","average_gate_fidelity","gate_error","diamond_norm"]]),
    "Pass inputs already converted to the annotated types (e.g. `Operator`, `QuantumChannel`, `Choi`) instead of arrays/circuits.",
    [N+"rollup-removals-ce8326ea90c0ad99.yaml (upgrade_quantum_info)"])
add("QPY: the default format version written by `qpy.dump` is now version 11, which older Qiskit releases cannot read.",
    "call", T("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
    "To write for older readers pass the `version=` argument (`version: int = QPY_VERSION` in the 1.0.2 signature; QPY_VERSION 10 -> 11 in qiskit/qpy/common.py).",
    [N+"fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", N+"add-qpy-version-flag-6bb1756e671fde55.yaml (not re-read)"],
    info="")
add("`Measure` and `Reset` became immutable singleton instructions: setting `label`, `duration`, `unit` or `condition` on an instance raises; use `to_mutable()` / `c_if()`.",
    "write", M(["qiskit.circuit.Measure","qiskit.circuit.measure.Measure","qiskit.circuit.Reset","qiskit.circuit.reset.Reset"], ["label","duration","unit","condition"], unc=False),
    "Before: `m = Measure(); m.label = 'x'` -> After: `m = Measure().to_mutable(); m.label = 'x'` (or pass `label=` to the constructor); `condition` -> `inst.c_if(...)`.",
    [N+"singletonize-instructions-78723f68cd0ac03f.yaml", "git show 0.45.2:qiskit/circuit/measure.py (Instruction) vs 1.0.2 (SingletonInstruction)"])
add("`SymbolicPulse.validate_parameters` is now called from `SymbolicPulse.__init__`, so custom symbolic pulses that did not call it are now validated.",
    "subclass", T("qiskit.pulse.SymbolicPulse","qiskit.pulse.library.SymbolicPulse","qiskit.pulse.library.symbolic_pulses.SymbolicPulse"),
    "Make sure custom subclasses pass validation or set the class attribute `disable_validation = True` (source at 1.0.2 skips validation when `disable_validation` is true; the release note text says False, which is a typo).",
    [N+"symbolic-pulse-disable-validation-19cd8506b3a839b6.yaml"], info="")
add("The OpenQASM 3 exporter now emits the stabilised `switch` syntax by default.",
    "call", T("qiskit.qasm3.dump","qiskit.qasm3.dumps","qiskit.qasm3.Exporter"),
    "To keep the old syntax pass `experimental=qasm3.ExperimentalFeatures.SWITCH_CASE_V1`.",
    [N+"qasm3-stable-switch-61a10036d1587778.yaml"])
# environment
add("Packaging: from 1.0 the `qiskit` distribution contains the core code, `qiskit-terra` is no longer published, and in-place `pip install -U` from 0.46 is unsupported; create a new virtualenv. Extensions of the `qiskit` and `qiskit.providers` namespaces by external packages no longer work.",
    "environment", None,
    "Create a new virtual environment and `pip install 'qiskit>=1.0'`; replace `qiskit-terra` dependencies with `qiskit`; packages extending the qiskit namespace must use their own namespace.",
    [N+"terra-nullius-7ef598626d8118c1.yaml (critical)", N+"remove-namespace-hooks-995bdb7515a9fe35.yaml", N+"prepare-1.0-e13b9b8273055775.yaml"])
add("New runtime requirements: `symengine>=0.11` is a hard requirement on all platforms (sympy is no longer a fallback), `rustworkx>=0.14.0`, `psutil` no longer a dependency (default parallel process count changes; use `num_processes` / QISKIT_NUM_PROCS), the `toqm` extra was removed, circuits are limited to 2**32 qubits/clbits.",
    "environment", None,
    "Install symengine and rustworkx>=0.14 in the environment; set `num_processes`/`QISKIT_NUM_PROCS` if the parallel process count matters.",
    [N+"platform-support-f7f693aaf5dec044.yaml", N+"symengine_1-c907ed541eeb9a02.yaml", N+"add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", N+"psutil-dependancy-removed-bf5366f516d92378.yaml", N+"bit-interning-35da0aaa76aa7fc5.yaml", "releasenotes/notes/0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml"])
json.dump({"breaking_changes": BCS}, open(out, "w"), indent=2)
print(len(BCS))
