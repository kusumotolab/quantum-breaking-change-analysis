import json
R20 = "releasenotes/notes/2.0/"
bcs = []


def T(fqn, member=None, u=False):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(u)
    return d


def bc(desc, refs, bt, typ, targets=None, adapt="", req=False, info="", af=None):
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if af:
        co["argFilters"] = af
    if req and not info:
        raise SystemExit("need info")
    bcs.append({"Id": len(bcs), "Reference": refs, "BC_description": desc, "bc_type": bt,
                "Changed_object": co, "Adaptation_method": adapt, "RequireInfo": info,
                "RequireInfoFlag": req})


def mem(fqns, member, u=False):
    return [T(f, member, u) for f in fqns]


QC = ["qiskit.circuit.QuantumCircuit", "qiskit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
INS = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"]
DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
DEPN = ["qiskit.dagcircuit.DAGDependency", "qiskit.dagcircuit.dagdependency.DAGDependency"]
TGT = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
BV2 = ["qiskit.providers.BackendV2", "qiskit.providers.backend.BackendV2"]
GBV2 = ["qiskit.providers.fake_provider.GenericBackendV2", "qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"]
BSIM = ["qiskit.providers.basic_provider.BasicSimulator", "qiskit.providers.basic_provider.basic_simulator.BasicSimulator"]
SRC = R20 + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"
N14 = "releasenotes/notes/1.4/prepare-1.4.0-aee22d10333374c8.yaml (tag 1.4.x only)"

# ---- providers / BackendV1
bc("Qiskit 2.0.0 removed the BackendV1 class (deprecated in 1.2.0). `qiskit/providers/backend.py` no longer defines BackendV1 and `qiskit.providers` no longer exports it (absent in `git grep BackendV1 2.1.1 -- qiskit/providers/__init__.py`); subclassing it or importing it fails.",
   [SRC, "releasenotes/notes/1.2/backendv1-d0d0642ed38fed3c.yaml", "git diff 1.2.4 2.1.1 -- qiskit/providers/__init__.py"],
   "class_removal", "reference", [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1")],
   "Before: `class MyBackend(BackendV1): ...`  After: reimplement as a `BackendV2` subclass (expose a `target`, `max_circuits`, `_default_options()` and `run`). The deprecation note links the BackendV1->V2 guide (https://quantum.cloud.ibm.com/docs/migration-guides/qiskit-backendv1-to-v2); that page was not read.",
   True, "No concrete Before->After in the library sources; the rewrite depends on how the client's backend uses BackendV1 (configuration(), properties(), run signature). External migration guide not read.")
bc("Qiskit 2.0.0 removed the `qiskit.providers.models` package (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, Command, GateProperties, Nduv, UchannelLO, models.JobStatus), `qiskit.providers.backend_compat` (BackendV2Converter, convert_to_target) and the exceptions BackendPropertyError / BackendConfigurationError. `qiskit/providers/models` and `qiskit/providers/backend_compat.py` do not exist at 2.1.1 and the exception classes are gone from `qiskit/providers/exceptions.py`.",
   [SRC, N14, "releasenotes/notes/deprecate-backend-v1-followup-5b51d00ce512bd24.yaml (tag 1.4.x only)", "git ls-tree 2.1.1 qiskit/providers"],
   None, "reference",
   [T("qiskit.providers.models"), T("qiskit.providers.backend_compat"), T("qiskit.providers.BackendV2Converter"), T("qiskit.providers.convert_to_target"),
    T("qiskit.providers.exceptions.BackendPropertyError"), T("qiskit.providers.exceptions.BackendConfigurationError"),
    T("qiskit.providers.BackendPropertyError"), T("qiskit.providers.BackendConfigurationError")],
   "Read the same information from BackendV2/Target: `backend.configuration().n_qubits` -> `backend.num_qubits`; `.backend_name` -> `backend.name`; `.basis_gates` -> `backend.target.operation_names`; `.coupling_map` -> `backend.target.build_coupling_map()` (table in releasenotes/notes/1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml). `qiskit.providers.models.JobStatus` -> `qiskit.providers.JobStatus`. BackendProperties data -> `Target.add_instruction(..., properties)`. BackendV2Converter and convert_to_target have no replacement.")
bc("Qiskit 2.0.0 removed `qiskit.providers.Provider` and `ProviderV1` (deprecated 1.1.0); `qiskit/providers/provider.py` is gone at 2.1.1.",
   [R20 + "remove_provider_abc-87b611c223311a40.yaml", "git ls-tree 2.1.1 qiskit/providers"],
   "class_removal", "reference",
   [T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1"), T("qiskit.providers.provider")],
   "Before: `class MyProvider(ProviderV1): ...`  After: `class MyProvider: ...` and implement `get_backend(self, name=None, **kwargs)` yourself (example in the release note).")
bc("Qiskit 2.0.0 removed every BackendV1-based fake backend from `qiskit.providers.fake_provider` (FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and the `backends_v1` package). At 2.1.1 only `generic_backend_v2.py` and `utils/` remain.",
   [R20 + "remove-fake-v1-backends-b66bc47886702904.yaml", "git ls-tree 2.1.1 qiskit/providers/fake_provider/"],
   "class_removal", "reference",
   [T("qiskit.providers.fake_provider." + n) for n in
    ["FakeBackend", "FakePulseBackend", "FakeQasmBackend", "Fake1Q", "FakeOpenPulse2Q", "FakeOpenPulse3Q", "Fake5QV1", "Fake20QV1",
     "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1", "backends_v1", "fake_backend", "fake_1q", "fake_openpulse_2q",
     "fake_openpulse_3q", "fake_pulse_backend", "fake_qasm_backend"]],
   "Before: `Fake5QV1()`  After: `GenericBackendV2(num_qubits=5)` (from qiskit.providers.fake_provider); the release note names GenericBackendV2 as the replacement.")
bc("Qiskit 2.0.0 removed the `qiskit.qobj` package (Qobj, QasmQobj, PulseQobj and related headers/configs) and the `qiskit.assembler` package (assemble_circuits, disassemble, RunConfig), plus `qiskit.compiler.assemble` / `qiskit.assemble`. `MeasLevel` and `MeasReturnType` moved from `qiskit.qobj.utils` to `qiskit.result`.",
   [R20 + "remove-assemble-2d5d9cea4ca504f5.yaml", SRC, "git ls-tree 2.1.1 qiskit/qobj qiskit/assembler qiskit/compiler"],
   None, "reference",
   [T("qiskit.qobj"), T("qiskit.assembler"), T("qiskit.compiler.assemble"), T("qiskit.compiler.assembler"), T("qiskit.assemble")],
   "Before: `from qiskit import assemble; qobj = assemble(circuits)`  After: pass circuits straight to `backend.run(circuits)` or a V2 primitive; parameter binding -> `qc.assign_parameters(...)`. `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> `from qiskit.result import MeasLevel, MeasReturnType`.")
bc("`Instruction.assemble` was removed in 2.0.0 together with the assembler (absent from `qiskit/circuit/instruction.py` at 2.1.1).",
   [R20 + "remove-assemble-2d5d9cea4ca504f5.yaml"], "method_removal", "reference", mem(INS, "assemble", True),
   "No replacement: Qobj generation no longer exists; pass circuits directly to the backend or primitives.")
bc("`qiskit.result.mitigation` (LocalReadoutMitigator, CorrelatedReadoutMitigator and their utils) was removed in 2.0.0 (`qiskit/result/mitigation` absent at 2.1.1).",
   [R20 + "remove-result-mitigators-e9b97fb2f9349b1c.yaml"], "class_removal", "reference",
   [T("qiskit.result.mitigation"), T("qiskit.result.LocalReadoutMitigator"), T("qiskit.result.CorrelatedReadoutMitigator")],
   "No in-Qiskit alternative; the note says the functionality is superseded by the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).")
bc("`qiskit.result.Result.__init__` became keyword-only in 2.0.0. 1.2.4: `(self, backend_name, backend_version, qobj_id, job_id, success, results, date=None, ...)`; 2.1.1: `(self, *, backend_name=None, backend_version=None, job_id=None, success=None, results=None, ...)`; `qobj_id` is no longer a named parameter.",
   ["releasenotes/notes/deprecate-backend-v1-followup-5b51d00ce512bd24.yaml (tag 1.4.x only)", SRC, "git show {1.2.4,2.1.1}:qiskit/result/result.py"],
   None, "call", [T("qiskit.result.Result", "__init__"), T("qiskit.result.result.Result", "__init__")],
   "Before: `Result('name', 'v1', 'qid', 'jid', True, results)`  After: `Result(backend_name='name', backend_version='v1', job_id='jid', success=True, results=results)`.")
# ---- primitives
bc("Primitive V1 implementations and unversioned aliases were removed in 2.0.0: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler (files estimator.py, sampler.py, backend_estimator.py, backend_sampler.py absent at 2.1.1; `qiskit/primitives/__init__.py` exports only StatevectorEstimator/Sampler, BackendEstimatorV2/SamplerV2, BaseEstimatorV1/V2, BaseSamplerV1/V2). BaseEstimatorV1/BaseSamplerV1 remain.",
   [R20 + "remove-v1-primitive-impl-65ef9518013a1778.yaml", "git ls-tree 2.1.1 qiskit/primitives"],
   "class_removal", "reference",
   [T("qiskit.primitives." + n) for n in ["Estimator", "Sampler", "BackendEstimator", "BackendSampler", "BaseEstimator", "BaseSampler",
                                          "estimator", "sampler", "backend_estimator", "backend_sampler"]] +
   [T("qiskit.primitives.base.BaseEstimator"), T("qiskit.primitives.base.BaseSampler"),
    T("qiskit.primitives.base.base_estimator.BaseEstimator"), T("qiskit.primitives.base.base_sampler.BaseSampler")],
   "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2; BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (or BaseEstimatorV1/BaseSamplerV1 to keep the V1 interface). V2 primitives take PUBs `(circuit, observables, params)` and return PrimitiveResult, so this is not call-compatible.",
   True, "The V2 primitives have a different run() signature and result shape; the exact rewrite depends on client call sites. The release note only gives class-level replacements.")
bc("The helper functions `init_circuit`, `init_observable`, `final_measurement_mapping` in `qiskit/primitives/utils.py` were removed in 2.0.0 (defined at 1.2.4, absent at 2.1.1).",
   [R20 + "remove-v1-primitive-impl-65ef9518013a1778.yaml", "git grep 'def init_circuit' 1.2.4 / 2.1.1"],
   "method_removal", "reference",
   [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"), T("qiskit.primitives.utils.final_measurement_mapping")],
   "init_circuit(state) -> `QuantumCircuit.initialize(state)`; init_observable(obs) -> the `SparsePauliOp` constructor; final_measurement_mapping -> `QuantumCircuit.layout` + `SparsePauliOp.apply_layout`, or `mthree.utils.final_measurement_mapping`.")
bc("As a consequence of the BackendV1 removal, BackendSamplerV2 / BackendEstimatorV2, plot_gate_map, plot_error_map, plot_circuit_layout, transpile and generate_preset_pass_manager no longer accept a BackendV1 as `backend` (argument type change; fails at run time with an unsupported-type error).",
   [SRC], None, "call",
   [T("qiskit.primitives.BackendSamplerV2", "__init__"), T("qiskit.primitives.BackendEstimatorV2", "__init__"),
    T("qiskit.visualization.plot_gate_map"), T("qiskit.visualization.plot_error_map"), T("qiskit.visualization.plot_circuit_layout")],
   "Pass a BackendV2 instance as `backend`.")
bc("`BasicSimulator.configuration()` and `BasicSimulator.run_experiment()` were removed in 2.0.0 (absent from basic_simulator.py at 2.1.1).",
   [R20 + "remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"], "method_removal", "reference",
   mem(BSIM, "configuration", True) + mem(BSIM, "run_experiment", True),
   "Before: `backend.configuration().n_qubits`  After: `backend.num_qubits` / `backend.target` (mapping table in releasenotes/notes/1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml). `run_experiment(QasmQobjExperiment)` -> `backend.run(circuit)`.")
bc("BackendV2 pulse methods removed in 2.0.0: instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel (also on GenericBackendV2); all absent from `qiskit/providers/backend.py` at 2.1.1.",
   [R20 + "remove-pulse-eb43f66499092489.yaml", R20 + "remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],
   "method_removal", "reference",
   sum([mem(BV2 + GBV2, m, True) for m in ["instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"]], []),
   "No replacement: Pulse is removed from Qiskit 2.x.")
bc("`GenericBackendV2.__init__` dropped the `calibrate_instructions` and `pulse_channels` keyword arguments in 2.0.0 (1.2.4 signature has them, 2.1.1 does not; a `dt` keyword was added).",
   [R20 + "remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml", "git show {1.2.4,2.1.1}:qiskit/providers/fake_provider/generic_backend_v2.py"],
   "optional_param_removal", "call", [T(f, "__init__") for f in GBV2],
   "Before: `GenericBackendV2(5, calibrate_instructions=True, pulse_channels=False)`  After: `GenericBackendV2(5)`.")
# ---- pulse
bc("Qiskit Pulse was completely removed in 2.0.0: `qiskit.pulse`, `qiskit.scheduler`, `qiskit.visualization.pulse_v2`, `pulse_drawer`, `qiskit.compiler.schedule`/`sequence`, and QPY ScheduleBlock dump (`qiskit/pulse`, `qiskit/scheduler`, `qiskit/visualization/pulse_v2`, `qiskit/compiler/scheduler.py` absent at 2.1.1).",
   [R20 + "remove-pulse-eb43f66499092489.yaml", R20 + "remove-schedule-sequence-a6249577da8d1c86.yaml", R20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", R20 + "remove-pulse-qpy-07a96673c8f10e38.yaml", "git ls-tree 2.1.1 qiskit"],
   None, "reference",
   [T("qiskit.pulse"), T("qiskit.scheduler"), T("qiskit.visualization.pulse_v2"), T("qiskit.visualization.pulse_drawer"),
    T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence"), T("qiskit.compiler.scheduler"), T("qiskit.schedule"), T("qiskit.sequence")],
   "No replacement in Qiskit 2.x; the release note says pulse users must stay on Qiskit < 2.0.")
bc("Pulse-calibration members removed from circuits and DAGs in 2.0.0: `QuantumCircuit.calibrations`, `.has_calibration_for`, `.add_calibration`; `DAGCircuit.calibrations`, `.has_calibration_for`; `DAGDependency.calibrations` (absent at 2.1.1).",
   [R20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", "git show 2.1.1:qiskit/circuit/quantumcircuit.py"],
   "field_removal", "reference",
   mem(QC, "calibrations") + mem(QC, "has_calibration_for", True) + mem(QC, "add_calibration", True) +
   mem(DAG, "calibrations") + mem(DAG, "has_calibration_for", True) + mem(DEPN, "calibrations"),
   "No replacement (Pulse removed): delete the calibration usage or stay on Qiskit 1.x.")
bc("Target members removed in 2.0.0: `has_calibration`, `get_calibration`, `instruction_schedule_map`, `update_from_instruction_schedule_map` (pulse) and `target_to_backend_properties` (BackendProperties removed); `Target.calibration`-style attributes are gone from `qiskit/transpiler/target.py` at 2.1.1.",
   [R20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC, "git show {1.2.4,2.1.1}:qiskit/transpiler/target.py"],
   "method_removal", "reference",
   sum([mem(TGT, m, True) for m in ["has_calibration", "get_calibration", "instruction_schedule_map", "update_from_instruction_schedule_map", "target_to_backend_properties"]], []),
   "No replacement for the calibration methods; `target_to_backend_properties` has no replacement either (BackendProperties removed).")
bc("`InstructionProperties.__init__` no longer takes `calibration` (1.2.4: `(duration, error, calibration)`; 2.1.1: `(duration, error)`).",
   [R20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", "git show {1.2.4,2.1.1}:qiskit/transpiler/target.py"],
   "optional_param_removal", "call",
   [T("qiskit.transpiler.InstructionProperties", "__init__"), T("qiskit.transpiler.target.InstructionProperties", "__init__")],
   "Before: `InstructionProperties(duration=d, error=e, calibration=cal)`  After: `InstructionProperties(duration=d, error=e)`.")
bc("Pulse/calibration transpiler passes removed in 2.0.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates (`qiskit/transpiler/passes/calibration` absent at 2.1.1; not exported from passes/__init__.py).",
   [R20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", N14],
   "class_removal", "reference",
   [T("qiskit.transpiler.passes." + n) for n in ["PulseGates", "ValidatePulseGates", "RXCalibrationBuilder", "RZXCalibrationBuilder",
                                                  "RZXCalibrationBuilderNoEcho", "EchoRZXWeylDecomposition", "NormalizeRXAngle", "rzx_templates", "calibration"]] +
   [T("qiskit.transpiler.passes.scheduling.ValidatePulseGates"), T("qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates")],
   "No replacement (Pulse removed).")
# ---- Instruction data model
bc("Classical-condition/duration data model removed in 2.0.0: `Instruction.condition`, `Instruction.c_if`, `Instruction.condition_bits`, `Instruction.duration`, `Instruction.unit` (so also on Gate and all subclasses; the `duration`/`unit` constructor arguments went too), and `InstructionSet.c_if` (absent at 2.1.1).",
   [R20 + "remove-deadweight-5d68e3fa42fc19bd.yaml", "git show {1.2.4,2.1.1}:qiskit/circuit/instruction.py"],
   "method_removal", "reference",
   mem(INS, "c_if", True) + mem(INS, "condition_bits", True) + mem(INS, "condition") + mem(INS, "duration") + mem(INS, "unit") +
   mem(["qiskit.circuit.instructionset.InstructionSet", "qiskit.circuit.InstructionSet"], "c_if", True),
   "Before: `qc.x(0).c_if(creg, 1)`  After: `with qc.if_test((creg, 1)): qc.x(0)` (IfElseOp; example in the release note). Instruction durations: set `InstructionProperties.duration` (seconds) in the `Target`.")
bc("Removed transpiler passes in 2.0.0: ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures, ConvertConditionsToIfOps, CXCancellation, StochasticSwap (and its built-in `\"stochastic\"` routing plugin). Source files are absent at 2.1.1.",
   [R20 + "drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", R20 + "remove-deadweight-5d68e3fa42fc19bd.yaml", R20 + "remove_cxcancellation_11937-1d225c4331b7b4e2.yaml", R20 + "remove-stochastic-swap-88e2d6be4c0d5713.yaml"],
   "class_removal", "reference",
   [T("qiskit.transpiler.passes." + n) for n in ["ASAPSchedule", "ALAPSchedule", "DynamicalDecoupling", "AlignMeasures", "ConvertConditionsToIfOps", "CXCancellation", "StochasticSwap"]] +
   [T("qiskit.transpiler.passes.scheduling." + n) for n in ["ASAPSchedule", "ALAPSchedule", "DynamicalDecoupling", "AlignMeasures"]] +
   [T("qiskit.transpiler.passes.routing.StochasticSwap"), T("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"),
    T("qiskit.transpiler.passes.optimization.CXCancellation"), T("qiskit.transpiler.CXCancellation")],
   "ASAPSchedule -> ASAPScheduleAnalysis (+PadDelay); ALAPSchedule -> ALAPScheduleAnalysis (+PadDelay); DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule; `CXCancellation()` -> `InverseCancellation([CXGate()])`; StochasticSwap -> SabreSwap (`routing_method='stochastic'` -> `'sabre'`); ConvertConditionsToIfOps -> use IfElseOp directly.")
bc("PadDelay and PadDynamicalDecoupling now need a `target` or `durations` at construction (they previously read the removed Instruction.duration). `PadDelay.__init__` at 2.1.1 is `(fill_very_end=True, target=None, durations=None)` and BasePadding gained `durations`; without either the pass errors when run.",
   [R20 + "remove-deadweight-5d68e3fa42fc19bd.yaml", "git show {1.2.4,2.1.1}:qiskit/transpiler/passes/scheduling/padding/pad_delay.py"],
   None, "call",
   [T("qiskit.transpiler.passes.PadDelay", "__init__"), T("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__"),
    T("qiskit.transpiler.passes.scheduling.PadDelay", "__init__"), T("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling", "__init__")],
   "Before: `PadDelay()`  After: `PadDelay(target=backend.target)` or `PadDelay(durations=InstructionDurations(...))`.")
bc("The timeline drawer now requires `target` (2.0.0; 1.4 only warned). 2.1.1 `timeline.draw` has a new `target` parameter.",
   [R20 + "remove-deadweight-5d68e3fa42fc19bd.yaml", N14, "git show {1.2.4,2.1.1}:qiskit/visualization/timeline/interface.py"],
   None, "call",
   [T("qiskit.visualization.timeline_drawer"), T("qiskit.visualization.timeline.draw"), T("qiskit.visualization.timeline.interface.draw")],
   "Before: `timeline_drawer(circuit)`  After: `timeline_drawer(circuit, target=backend.target)`.", False, "",
   af={"omits": [{"name": "target", "position": None}]})
# ---- transpile
bc("`transpile()` and `generate_preset_pass_manager()` dropped `inst_map`, `backend_properties`, `instruction_durations`, `timing_constraints` in 2.0.0 (confirmed in both signatures); custom (non-Target) basis-gate names now raise ValueError. In `generate_preset_pass_manager` removing `inst_map` shifts positional parameters (`coupling_map` index 5 -> 4) and `optimization_level` gains default 2.",
   [R20 + "remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", R20 + "remove-backend-props-transpiler-64aa771784084313.yaml", R20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml",
    "git show {1.2.4,2.1.1}:qiskit/compiler/transpiler.py", "git show {1.2.4,2.1.1}:qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py"],
   "optional_param_removal", "call",
   [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"),
    T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
    T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager")],
   "Before: `transpile(qc, backend_properties=p, instruction_durations=d, timing_constraints=t)`  After: `target = Target.from_configuration(basis_gates=..., num_qubits=..., instruction_durations=d, timing_constraints=t)` then `transpile(qc, target=target)`. Custom basis gates: `Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, custom_name_mapping={'my_x': XGate()})`. `inst_map`: no replacement.")
bc("`Target.from_configuration` lost `inst_map` and `backend_properties` (2.0.0), shifting positions (`instruction_durations` index 6 -> 4).",
   [R20 + "remove-backend-props-transpiler-64aa771784084313.yaml", R20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", "git show {1.2.4,2.1.1}:qiskit/transpiler/target.py"],
   "optional_param_removal", "call", [T(f, "from_configuration") for f in TGT],
   "Before: `Target.from_configuration(basis, n, cmap, inst_map, props, durations)`  After: pass `instruction_durations=durations` by keyword and drop `inst_map`/`backend_properties`.")
bc("`PassManagerConfig.__init__` lost `inst_map` and `backend_properties` (2.0.0; confirmed in both signatures; `qubits_initially_zero` added). `generate_routing_passmanager` lost `backend_properties` (confirmed). Per the release notes DenseLayout(`backend_prop`), VF2Layout(`properties`), VF2PostLayout(`properties`, `coupling_map`), UnitarySynthesis(`backend_props`) and generate_translation_passmanager(`backend_properties`) also lost these in favour of `target`.",
   [R20 + "remove-backend-props-transpiler-64aa771784084313.yaml", "git show {1.2.4,2.1.1}:qiskit/transpiler/passmanager_config.py", "git show {1.2.4,2.1.1}:qiskit/transpiler/preset_passmanagers/common.py"],
   "optional_param_removal", "call",
   [T("qiskit.transpiler.PassManagerConfig", "__init__"), T("qiskit.transpiler.passmanager_config.PassManagerConfig", "__init__"),
    T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"), T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"),
    T("qiskit.transpiler.passes.DenseLayout", "__init__"), T("qiskit.transpiler.passes.VF2Layout", "__init__"),
    T("qiskit.transpiler.passes.VF2PostLayout", "__init__"), T("qiskit.transpiler.passes.UnitarySynthesis", "__init__")],
   "Drop `inst_map`/`backend_properties`/`backend_prop(s)`/`properties` and pass `target=` (Target carries errors/durations via `Target.add_instruction`).",
   True, "Signatures of DenseLayout, VF2Layout, VF2PostLayout, UnitarySynthesis and generate_translation_passmanager were not opened at both tags in this run; only the release note backs those entries.")
bc("Default of `seed_transpiler` in `generate_routing_passmanager` changed from None to -1 (2.0.0). In the 1.2.4 signature it sits at index 5 (`routing_pass, target, coupling_map, vf2_call_limit, backend_properties, seed_transpiler`).",
   [R20 + "vf2-order-3ef2b4ca5ebd0588.yaml", "git show {1.2.4,2.1.1}:qiskit/transpiler/preset_passmanagers/common.py"],
   "default_value_change", "call", [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
   "To keep old behaviour pass `seed_transpiler=None` explicitly.", False, "",
   af={"omits": [{"name": "seed_transpiler", "position": 5}]})
bc("Preset-stage behaviour changes in 2.0: the default routing/translation plugin names become `\"default\"` (aliases of \"sabre\"/\"translator\" in 2.0); the name `default` is reserved for the built-in plugin; translation plugins must respect gate directionality; `pre_optimization` stage is no longer populated. Behavioural, no single symbol.",
   [R20 + "default-routing-e63e1bf5a1a78891.yaml", R20 + "default-translation-stage-9d0335e354751af0.yaml", R20 + "translation-direction-40059e267f77e178.yaml"],
   None, "environment", None,
   "Set `routing_method='sabre'` / `translation_method='translator'` explicitly to keep old behaviour; add `GateDirection(coupling_map, target)` to custom translation plugins (example in the note).",
   True, "Configuration/behaviour change with no single API symbol to locate; recorded without a pattern.")
bc("`SolovayKitaev` transpiler pass: default `recursion_degree` changed from 3 (1.2.4) to 5 (2.1.1 signature); the SK basic-approximation file format changed from .npy to a Rust bincode format (2.1).",
   ["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml", "git show {1.2.4,2.1.1}:qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],
   "default_value_change", "call",
   [T("qiskit.transpiler.passes.SolovayKitaev", "__init__"), T("qiskit.transpiler.passes.synthesis.SolovayKitaev", "__init__"),
    T("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev", "__init__")],
   "To keep the previous result pass `recursion_degree=3` explicitly.", False, "",
   af={"omits": [{"name": "recursion_degree", "position": 0}]})
# ---- circuit
bc("`QuantumCircuit.cast`, `cls_instances`, `cls_prefix`, `cbit_argument_conversion`, `qbit_argument_conversion` were removed in 2.0.0 (deprecated 1.2; absent from quantumcircuit.py at 2.1.1).",
   [R20 + "remove-circuit-cruft-30740668cf2f04e0.yaml", "git show 2.1.1:qiskit/circuit/quantumcircuit.py"],
   "method_removal", "reference",
   mem(QC, "cast") + mem(QC, "cls_instances", True) + mem(QC, "cls_prefix", True) + mem(QC, "cbit_argument_conversion", True) + mem(QC, "qbit_argument_conversion", True),
   "No replacement provided (internal helpers).")
bc("`qiskit.circuit.add_control.add_control` was removed in 2.0.0 (`qiskit/circuit/add_control.py` absent at 2.1.1).",
   [R20 + "private-add_control-2367872c0f7136c4.yaml"], "method_removal", "reference", [T("qiskit.circuit.add_control")],
   "Before: `add_control(SomeGate(...), n)`  After: `SomeGate(...).control(n)`.")
bc("`qiskit.utils.deprecate_function` and `deprecate_arguments` were removed in 2.0.0 (`deprecate_func`, `deprecate_arg` remain).",
   [R20 + "deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml", "git show {1.2.4,2.1.1}:qiskit/utils/__init__.py"],
   "method_removal", "reference",
   [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments"),
    T("qiskit.utils.deprecation.deprecate_function"), T("qiskit.utils.deprecation.deprecate_arguments")],
   "`@deprecate_function(...)` -> `@deprecate_func(...)`; `@deprecate_arguments(...)` -> `@deprecate_arg(...)`.")
bc("The DAG node constructors no longer accept the `dag` keyword (1.2.4 `DAGOpNode(op, qargs=None, cargs=None, *, dag=None)`; 2.1.1 `(op, qargs=None, cargs=None)`).",
   [R20 + "removal_13022-13f237b337e3d5fb.yaml", "git show {1.2.4,2.1.1}:crates/circuit/src/dag_node.rs"],
   "optional_param_removal", "call",
   [T("qiskit.dagcircuit.DAGOpNode", "__init__"), T("qiskit.dagcircuit.DAGNode", "__init__"),
    T("qiskit.dagcircuit.DAGInNode", "__init__"), T("qiskit.dagcircuit.DAGOutNode", "__init__"), T("qiskit.dagcircuit.dagnode.DAGOpNode", "__init__")],
   "Remove the `dag=` argument (it was unused and ignored since 1.3).", False, "",
   af={"keywords": ["dag"]})
bc("`DAGOpNode.sort_key` / `DAGInNode.sort_key` / `DAGOutNode.sort_key` removed in 2.0.0 (1.2.4 `dag_node.rs` defines `sort_key`; 2.1.1 does not).",
   [R20 + "remove-deprecated-sort-key-8921c52db826c8ba.yaml", "git show {1.2.4,2.1.1}:crates/circuit/src/dag_node.rs"],
   "field_removal", "read",
   mem(["qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.DAGInNode", "qiskit.dagcircuit.DAGOutNode"], "sort_key", True),
   "Rebuild the key as in the release note: `str(node.wire)` for in/out nodes, else `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))`.")
bc("`DAGCircuit.control_flow_op_nodes()` now always returns a list (empty list instead of None) (2.0.0; Rust signature returns Vec).",
   [R20 + "control-flow-op-nodes-ceece8c398bd30ee.yaml", "git show 2.1.1:crates/circuit/src/dag_circuit.rs"],
   None, "call", mem(DAG, "control_flow_op_nodes", True),
   "Before: `if dag.control_flow_op_nodes() is None:`  After: `nodes = dag.control_flow_op_nodes(); if not nodes:`.")
bc("`BlueprintCircuit.copy_empty_like` returns a plain QuantumCircuit rather than a BlueprintCircuit (2.0.0, definition changed at 2.1.1 `blueprintcircuit.py:281`).",
   [R20 + "fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"], None, "call",
   mem(["qiskit.circuit.library.BlueprintCircuit", "qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"], "copy_empty_like", True),
   "Use `.copy()` if a BlueprintCircuit is needed; otherwise treat the result as a QuantumCircuit.")
bc("`Bit` and `Register` (and subclasses QuantumRegister, ClassicalRegister, Qubit, Clbit) can no longer be subclassed and the bare `Bit()` / `Register()` can no longer be instantiated (2.0.0); identity (`is`) comparisons are not guaranteed.",
   [R20 + "add-bit-register-rust-979dd113aefb3563.yaml", N14], None, "subclass",
   [T("qiskit.circuit.Bit"), T("qiskit.circuit.Register"), T("qiskit.circuit.QuantumRegister"), T("qiskit.circuit.ClassicalRegister"),
    T("qiskit.circuit.Qubit"), T("qiskit.circuit.Clbit")],
   "No code migration given in the release note.", True,
   "Release note only; the fix depends on why the client subclassed. Not checked in the Rust sources.")
bc("The `atomic_evolution` callable of ProductFormula / LieTrotter / SuzukiTrotter / QDrift changed signature in 2.0.0: old `Callable[[Pauli|SparsePauliOp, float], QuantumCircuit]`, new `Callable[[QuantumCircuit, Pauli|SparsePauliOp, float], None]` (appends to the passed circuit).",
   [R20 + "fixes_13858-2dacfc0431c1a6ea.yaml", N14], None, "call",
   [T("qiskit.synthesis.ProductFormula", "__init__"), T("qiskit.synthesis.LieTrotter", "__init__"),
    T("qiskit.synthesis.SuzukiTrotter", "__init__"), T("qiskit.synthesis.QDrift", "__init__")],
   "Before: `def evo(op, time): qc = QuantumCircuit(n); ...; return qc`  After: `def evo(qc, op, time): qc.append(...)` returning None.",
   False, "", af={"keywords": ["atomic_evolution"]})
bc("`QuantumCircuit.measure_active` names the created classical register `meas` instead of `measure` (2.0.0).",
   [R20 + "closes_12345-2356fd2d919e3f4a.yaml"], None, "call", mem(QC, "measure_active"),
   "Update lookups of the register name `'measure'` to `'meas'`.")
bc("The `idle_wires` parameter of the circuit drawers now defaults to `\"auto\"` (hides idle wires for circuits that have a layout) (2.0.0).",
   [R20 + "closes_12361-d3ea2c442a4a74a7.yaml"], "default_value_change", "call",
   [T("qiskit.visualization.circuit_drawer")],
   "Pass `idle_wires=True` to keep the old output for transpiled circuits.", False, "",
   af={"omits": [{"name": "idle_wires", "position": None}]})
bc("`qiskit.circuit.classicalfunction` (ClassicalFunction, classical_function, BooleanExpression) was removed in 2.0.0; `PhaseOracle` no longer accepts `synthesizer` and its `expression` must be a str.",
   [R20 + "remove_classical_function-7d9057bc5c77d268.yaml", R20 + "boolean_expression_update-39c19edbbe71ba0d.yaml", "git ls-tree 2.1.1 qiskit/circuit"],
   "class_removal", "reference",
   [T("qiskit.circuit.classicalfunction"), T("qiskit.circuit.classical_function"), T("qiskit.circuit.library.BooleanExpression")],
   "ClassicalFunction / BooleanExpression -> `PhaseOracleGate` / `BitFlipOracleGate` from `qiskit.circuit.library`.")
bc("QPY changes: `qpy.dump` default format version is 15 at 2.1.1 (12 at 1.2.4) and `QPY_COMPATIBILITY_VERSION` rose from 10 to 13, so `version<13` is rejected; ScheduleBlock dumping removed; `qpy.load` can raise MissingOptionalLibrary for old payloads needing symengine/sympy.",
   [R20 + "qpy-missing-symengine-ee8265348c992ef3.yaml", "releasenotes/notes/2.1/annotation-frameworkd-d9f86b90720359b5.yaml", "git show {1.2.4,2.1.1}:qiskit/qpy/common.py"],
   "default_value_change", "call", [T("qiskit.qpy.dump")],
   "Pass `version=13` to emit a payload loadable by Qiskit 1.3/1.4.x (older versions can no longer be produced).", False, "",
   af={"omits": [{"name": "version", "position": None}]})
bc("DAG/circuit data model: DAGCircuit returns fresh DAGNode objects, and `DAGOpNode.op` / `CircuitInstruction.operation` of standard gates and UnitaryGate are copies, so in-place mutation (`node.op = x`, `dag_node.op.params[0] = v`, `qc.data[0].operation.params[0] = v`) is no longer effective (1.2/1.3/2.0 notes).",
   ["releasenotes/notes/1.3/dag-oxide-60b3d7219cb21703.yaml", "releasenotes/notes/1.2/circuit-gates-rust-5c6ab6c58f7fd2c9.yaml", R20 + "unitary-gate-rs-e51f0928d053accd.yaml"],
   None, "write", mem(["qiskit.dagcircuit.DAGOpNode"], "op", True),
   "Before: `for n in dag.op_nodes(): n.op = new_op`  After: `dag.substitute_node(n, new_op)`; circuits: `qc.data[0] = qc.data[0].replace(operation=op)`.",
   True, "Silent behaviour change; only attribute writes through DAGOpNode.op are locatable. Mutations through qc.data[i].operation cannot be located reliably.")
bc("Library-circuit classes (QFT, TwoLocal, EfficientSU2, RealAmplitudes, ZZFeatureMap, QuantumVolume, MCMT, BlueprintCircuit, ...) are deprecated in 2.0/2.1 with removal in 3.0; they remain importable at 2.1.1, so nothing breaks within this range. Output differences (QuantumVolume seeds in 1.3, HalfAdderGate/ExcitationPreserving/standard gate definitions in 2.1, SK defaults) are silent.",
   ["releasenotes/notes/2.1/deprecate-library-circuits-4f8b234500f90d50.yaml", R20 + "followup_13150-5bd0c77248601e1a.yaml", "releasenotes/notes/1.3/add-qv-function-a8990e248d5e7e1a.yaml"],
   None, "environment", None,
   "Optional migration: `QFT(n)` -> `QFTGate(n)`; `TwoLocal` -> `n_local`; `EfficientSU2` -> `efficient_su2`; `QuantumVolume` -> `quantum_volume`.",
   True, "Deprecation only at 2.1.1 (still importable); not a locatable break. Not source-checked per class.")
bc("Environment requirements: Python >=3.9 (1.3); 64-bit platforms only (2.0); `symengine` no longer a dependency and `sympy` optional (2.1): `ParameterExpression.sympify`, `array_to_latex`, `Operator.draw('latex')`, `TemplateOptimization`, `SparsePauliOp.simplify` with parameters raise MissingOptionalLibraryError without sympy; `ParameterExpression.sympify()` now returns a sympy expression; `python-dateutil` no longer installed transitively.",
   [R20 + "64-bit-only-4132f330ec7804b3.yaml", R20 + "qpy-missing-symengine-ee8265348c992ef3.yaml", "releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml",
    "releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml", "releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"],
   None, "environment", None,
   "Install `sympy`, `symengine`, `python-dateutil` explicitly if the client uses them directly.",
   True, "Environment/dependency requirement: recorded, not locatable.")
json.dump({"breaking_changes": bcs}, open("work/bc_final_list.json", "w"), indent=1)
print(len(bcs))
