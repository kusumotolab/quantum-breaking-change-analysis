import json
RN='releasenotes/notes/'
bcs=[]
def T(fqn,member=None,u=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(u)
    return d
def mem(classes,members,u=False):
    return [T(c,m,u) for c in classes for m in members]
def bc(desc,refs,typ,otype,targets,adapt,bt=None,flags=None,info="",filters=None,config=None):
    o={"type":otype}
    if targets is not None: o["targets"]=targets
    if filters: o["argFilters"]=filters
    if config: o["moduleName"]=config
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":refs,"bc_type":bt,"Changed_object":o,
      "Adaptation_method":adapt,"RequireInfoFlag":bool(info),"RequireInfo":info})
V='Verified: present at tag 1.2.4, absent at tag 2.1.1 (git show/ls-tree).'
# 0 assemble
bc("Qiskit 2.0 removed `assemble` and the assembler machinery: `qiskit.compiler.assemble`, the `qiskit.assembler` package (assemble_circuits, assemble_schedules, disassemble, RunConfig) and `Instruction.assemble` (also exposed as `qiskit.assemble`). "+V+" qiskit/compiler/assembler.py and qiskit/assembler/ are deleted; `def assemble` no longer exists in qiskit/circuit/instruction.py (only an unrelated builder method remains).",
 [RN+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml (upgrade_misc)"],"method_removal","reference",
 [T("qiskit.assemble"),T("qiskit.compiler.assemble"),T("qiskit.compiler.assembler"),T("qiskit.assembler"),T("qiskit.circuit.Instruction","assemble"),T("qiskit.circuit.instruction.Instruction","assemble")],
 "Before: `qobj = assemble(circuits); backend.run(qobj)` -> After: pass circuits directly to a BackendV2 `backend.run(circuits)` or to the primitives (`StatevectorSampler`/`BackendSamplerV2`). Source: the release note says Qobj is obsolete and the transpile+primitives pipeline handles circuits directly.",bt="method_removal")
# 1 schedule/sequence
bc("Qiskit 2.0 removed `qiskit.compiler.schedule` and `qiskit.compiler.sequence` (also exposed as `qiskit.schedule` and `qiskit.sequence`) and the `qiskit.scheduler` package (`schedule_circuit`, `sequence`, `ScheduleConfig`). Verified: qiskit/compiler/scheduler.py, sequencer.py and qiskit/scheduler/ exist at 1.2.4 and are deleted at 2.1.1.",
 [RN+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml",RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"method_removal","reference",
 [T("qiskit.schedule"),T("qiskit.sequence"),T("qiskit.compiler.schedule"),T("qiskit.compiler.sequence"),T("qiskit.compiler.scheduler"),T("qiskit.compiler.sequencer"),T("qiskit.scheduler")],
 "No replacement: the release note states they were removed 'with no proposed alternative' (circuit-to-pulse translation no longer exists).",bt="method_removal")
# 2 pulse
bc("Qiskit Pulse was completely removed in 2.0: the `qiskit.pulse` package, pulse drawing (`qiskit.visualization.pulse_drawer`, `qiskit.visualization.pulse_v2`), pulse-gate/ScheduleBlock QPY serialisation (loading a ScheduleBlock payload now raises QpyError), pulse-based fake backends and pulse support in GenericBackendV2. Verified: qiskit/pulse/__init__.py and qiskit/visualization/pulse_v2 are deleted at 2.1.1.",
 [RN+"2.0/remove-pulse-eb43f66499092489.yaml",RN+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml",RN+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],"package_removal_placeholder","reference",
 [T("qiskit.pulse"),T("qiskit.visualization.pulse_drawer"),T("qiskit.visualization.pulse_v2"),T("qiskit.visualization.pulse")],
 "No replacement in Qiskit; release note says users needing Pulse must stay on Qiskit < 2.0 (migration to Qiskit Dynamics is on hold).",bt="class_removal")
# 3 qobj
bc("Qiskit 2.0 removed the `qiskit.qobj` package (QasmQobj, PulseQobj and related classes, QobjHeader, ...). `MeasLevel` and `MeasReturnType` moved from `qiskit.qobj.utils` to `qiskit.result`. Verified: qiskit/qobj/__init__.py absent at 2.1.1; qiskit/result/__init__.py imports MeasLevel, MeasReturnType from .models.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)"],"class_removal","reference",
 [T("qiskit.qobj")],
 "Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> After: `from qiskit.result import MeasLevel, MeasReturnType`. Other Qobj classes have no replacement (BackendV2 takes circuits directly).",bt="class_removal")
# 4 BackendV1
bc("Qiskit 2.0 removed the BackendV1 model: `BackendV1`, `BackendV2Converter`, `convert_to_target`, and everything in `qiskit.providers.models` (BackendConfiguration, BackendProperties, BackendStatus, GateConfig, PulseDefaults, ...). `qiskit.providers.backend_compat` is deleted. BackendSamplerV2/BackendEstimatorV2 (signature `backend: BackendV2`), transpile, generate_preset_pass_manager, plot_gate_map/plot_error_map/plot_circuit_layout no longer accept BackendV1. Verified: `class BackendV1` and `class BackendV2Converter` absent at 2.1.1; qiskit/providers/models/ deleted.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"class_removal","reference",
 [T("qiskit.providers.BackendV1"),T("qiskit.providers.backend.BackendV1"),T("qiskit.providers.BackendV2Converter"),T("qiskit.providers.convert_to_target"),T("qiskit.providers.backend_compat"),T("qiskit.providers.models")],
 "Before: `class MyBackend(BackendV1)` -> After: implement `qiskit.providers.BackendV2` with a `Target` (`backend.target`) instead of BackendConfiguration/BackendProperties. Exact porting is client specific; the note only states BackendV2 supersedes BackendV1.",bt="class_removal",
 info="Release note gives no step-by-step BackendV1 -> BackendV2 port; the fix depends on how the client used BackendV1.")
# 5 Provider
bc("Qiskit 2.0 removed the abstract base classes `Provider` and `ProviderV1` (deprecated since 1.1.0). Verified: qiskit/providers/provider.py deleted at 2.1.1; `class Provider`/`ProviderV1` absent.",
 [RN+"2.0/remove_provider_abc-87b611c223311a40.yaml"],"class_removal","reference",
 [T("qiskit.providers.Provider"),T("qiskit.providers.ProviderV1"),T("qiskit.providers.provider")],
 "Remove ProviderV1 from the base classes of the provider; keep a `get_backend(self, name=None, **kwargs)` that calls `self.backends(name, **kwargs)` and raises QiskitBackendNotFoundError for 0 or >1 matches (example in the release note).",bt="class_removal")
# 6 primitives V1
bc("Qiskit 2.0 removed the V1 primitive implementations and unversioned aliases from `qiskit.primitives`: `Estimator`, `Sampler`, `BackendEstimator`, `BackendSampler`, `BaseEstimator` (alias of BaseEstimatorV1), `BaseSampler` (alias of BaseSamplerV1). `BaseEstimatorV1`/`BaseSamplerV1` remain. Verified: estimator.py, sampler.py, backend_estimator.py, backend_sampler.py deleted at 2.1.1; the qiskit/primitives/__init__.py no longer imports BaseEstimator/BaseSampler.",
 [RN+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],"class_removal","reference",
 [T(f"qiskit.primitives.{n}") for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler"]]+[T(f"qiskit.primitives.{m}") for m in ["estimator","sampler","backend_estimator","backend_sampler"]]+[T("qiskit.primitives.base.BaseEstimator"),T("qiskit.primitives.base.BaseSampler")],
 "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2 (mapping from the release note). The V2 run() takes PUBs (circuit, observables/params) and returns PrimitiveResult, a different call/return shape, so call sites must be rewritten.",bt="class_removal")
# 7 primitives utils
bc("Qiskit 2.0 removed `init_circuit`, `init_observable` and `final_measurement_mapping` from `qiskit.primitives.utils`. Verified: defined at 1.2.4 in qiskit/primitives/utils.py, absent at 2.1.1.",
 [RN+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],"method_removal","reference",
 [T(f"qiskit.primitives.utils.{n}") for n in ["init_circuit","init_observable","final_measurement_mapping"]],
 "init_circuit -> `QuantumCircuit.initialize`; init_observable -> `SparsePauliOp(...)` constructor; final_measurement_mapping -> `QuantumCircuit.layout` with `SparsePauliOp.apply_layout`, or `mthree.utils.final_measurement_mapping` (from the release note).",bt="method_removal")
# 8 mitigation
bc("Qiskit 2.0 removed the `qiskit.result.mitigation` module including `LocalReadoutMitigator` and `CorrelatedReadoutMitigator` (also exported from `qiskit.result`). Verified: qiskit/result/mitigation/ deleted at 2.1.1.",
 [RN+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"],"class_removal","reference",
 [T("qiskit.result.mitigation"),T("qiskit.result.LocalReadoutMitigator"),T("qiskit.result.CorrelatedReadoutMitigator")],
 "No Qiskit alternative; the release note points to the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).",bt="class_removal")
# 9 fake V1
names=["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1"]
bc("Qiskit 2.0 removed the BackendV1-based fake backends from `qiskit.providers.fake_provider`: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. Verified: fake_backend.py, fake_qasm_backend.py, fake_pulse_backend.py, fake_1q.py, fake_openpulse_*.py deleted at 2.1.1; `class Fake5QV1`-style names absent.",
 [RN+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml"],"class_removal","reference",
 [T(f"qiskit.providers.fake_provider.{n}") for n in names]+[T(f"qiskit.providers.fake_provider.{m}") for m in ["fake_backend","fake_qasm_backend","fake_pulse_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q","backends_v1"]],
 "Use `qiskit.providers.fake_provider.GenericBackendV2(num_qubits=..., coupling_map=...)` instead (release note); it is a BackendV2 and so differs from the V1 interface.",bt="class_removal")
# 10 pulse/calibration passes
pp=["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates"]
bc("Qiskit 2.0 removed the pulse/calibration transpiler passes: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and the rzx_templates() function (the note spells it 'NoramlizeRXAngle'; the real name is NormalizeRXAngle). Verified: qiskit/transpiler/passes/calibration/ and echo_rzx_weyl_decomposition.py, normalize_rx_angle.py deleted at 2.1.1.",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"class_removal","reference",
 [T(f"qiskit.transpiler.passes.{n}") for n in pp]+[T("qiskit.transpiler.passes.calibration"),T("qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition"),T("qiskit.transpiler.passes.optimization.NormalizeRXAngle"),T("qiskit.transpiler.passes.scheduling.ValidatePulseGates"),T("qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates")],
 "No replacement: removed with Pulse.",bt="class_removal")
# 11 other removed passes
bc("Qiskit 2.0 removed these transpiler passes: StochasticSwap (and the 'stochastic' routing plugin), CXCancellation, ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures, ConvertConditionsToIfOps. Verified: class definitions and their modules are absent at 2.1.1.",
 [RN+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",RN+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",RN+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"class_removal","reference",
 [T(f"qiskit.transpiler.passes.{n}") for n in ["StochasticSwap","CXCancellation","ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures","ConvertConditionsToIfOps"]]+[T(f"qiskit.transpiler.passes.{m}") for m in ["routing.StochasticSwap","routing.stochastic_swap","optimization.CXCancellation","optimization.cx_cancellation","scheduling.ASAPSchedule","scheduling.ALAPSchedule","scheduling.DynamicalDecoupling","scheduling.AlignMeasures","scheduling.alap","scheduling.asap","scheduling.dynamical_decoupling","scheduling.base_scheduler","scheduling.alignments.AlignMeasures","utils.ConvertConditionsToIfOps","utils.convert_conditions_to_if_ops"]],
 "StochasticSwap -> SabreSwap (`routing_method=\"stochastic\"` -> `\"sabre\"`); CXCancellation -> `InverseCancellation([CXGate()])`; ASAPSchedule/ALAPSchedule -> ASAPScheduleAnalysis/ALAPScheduleAnalysis + PadDelay; DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule; ConvertConditionsToIfOps -> use IfElseOp directly. (All from release notes.)",bt="class_removal")
# 12 Instruction condition/duration/unit
IG=["qiskit.circuit.Instruction","qiskit.circuit.Gate","qiskit.circuit.instruction.Instruction","qiskit.circuit.gate.Gate"]
bc("Qiskit 2.0 removed `c_if` and `condition_bits` from Instruction/Gate and `InstructionSet.c_if`. Verified: `def c_if`/`condition_bits` exist in qiskit/circuit at 1.2.4 and not at 2.1.1.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"method_removal","reference",
 mem(IG,["c_if","condition_bits"],True)+mem(["qiskit.circuit.InstructionSet","qiskit.circuit.instructionset.InstructionSet"],["c_if"],True),
 "Before: `qc.x(0).c_if(0, 1)` -> After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)` (IfElseOp; example from the release note).",bt="method_removal")
bc("Qiskit 2.0 removed the `condition`, `duration` and `unit` attributes of Instruction and Gate (instruction.py has properties for all three at 1.2.4, none at 2.1.1). Durations come from the BackendV2 Target (`InstructionProperties.duration`, seconds).",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"field_removal","read",
 mem(IG,["condition","duration","unit"]),
 "Before: `inst.duration = 160` -> After: set `target[name][qargs].duration` on a Target (seconds); `inst.condition` -> inspect IfElseOp / `if_test` blocks instead (release note).",bt="field_removal")
bc("Setting `condition`, `duration` or `unit` is no longer possible (attributes removed); see the read-side BC for the removal.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"field_removal","write",
 mem(IG,["condition","duration","unit"]),
 "Same as the read BC: use IfElseOp for conditions and Target instruction properties for durations.",bt="field_removal")
bc("`Instruction.__init__` lost the `duration` and `unit` parameters and `Gate.__init__` lost the same two trailing parameters (verified in signatures: 1.2.4 `(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None)` -> 2.1.1 `(..., params, label=None)`). Positional `label` moves from index 6 to 4, so positional callers are also affected. Subclass constructors that forward `duration`/`unit` to super().__init__ break too.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"optional_param_removal","call",
 [T("qiskit.circuit.Instruction","__init__"),T("qiskit.circuit.Gate","__init__")],
 "Drop the `duration=`/`unit=` arguments; keep durations in the Target.",bt="optional_param_removal")
# 13 calibrations
bc("As part of Pulse removal (2.0) these were removed: QuantumCircuit.calibrations, has_calibration_for, add_calibration; the same `calibrations`/`has_calibration_for` on DAGCircuit; `calibrations` on DAGDependency. Verified: no definition at 2.1.1 (python or crates).",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"field_removal","reference",
 mem(["qiskit.circuit.QuantumCircuit","qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.DAGDependency"],["calibrations","has_calibration_for"])+[T("qiskit.circuit.QuantumCircuit","add_calibration",True)],
 "No replacement: remove calibration use (Pulse is removed).",bt="field_removal")
bc("Pulse/calibration support removed from the transpiler Target API: `Target.has_calibration`, `get_calibration`, `instruction_schedule_map`, `update_from_instruction_schedule_map`, `target_to_backend_properties`; and the `calibration` attribute/constructor argument of `InstructionProperties`. Also removed from BackendV2: `instruction_schedule_map`, `drive_channel`, `measure_channel`, `acquire_channel`, `control_channel`.",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"2.0/remove-pulse-eb43f66499092489.yaml",RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"method_removal","reference",
 mem(["qiskit.transpiler.Target","qiskit.transpiler.target.Target"],["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"])+mem(["qiskit.transpiler.Target","qiskit.transpiler.target.Target"],["target_to_backend_properties"],True)+mem(["qiskit.providers.BackendV2","qiskit.providers.backend.BackendV2"],["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"])+[T("qiskit.transpiler.target.InstructionProperties","calibration")],
 "No replacement; read durations/errors from `target[name][qargs]` (InstructionProperties).",bt="method_removal")
# 14 QC internals
bc("Qiskit 2.0 removed internal QuantumCircuit helpers `cast`, `cbit_argument_conversion`, `cls_instances`, `cls_prefix`, `qbit_argument_conversion` (deprecated in 1.2). Verified: defined in quantumcircuit.py at 1.2.4, absent at 2.1.1.",
 [RN+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"],"method_removal","reference",
 mem(["qiskit.circuit.QuantumCircuit"],["cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion"]),
 "No replacement provided (never public API).",bt="method_removal")
# 15 add_control
bc("Qiskit 2.0 removed `qiskit.circuit.add_control` (module and function `add_control`). Verified: qiskit/circuit/add_control.py deleted at 2.1.1.",
 [RN+"2.0/private-add_control-2367872c0f7136c4.yaml"],"method_removal","reference",
 [T("qiskit.circuit.add_control")],
 "Before: `add_control(SomeGate(...), ...)` -> After: `SomeGate(...).control(...)` (Gate.control).",bt="method_removal")
# 16 deprecate_function
bc("Qiskit 2.0 removed `qiskit.utils.deprecate_function` and `deprecate_arguments`. Verified: defined in qiskit/utils/deprecation.py at 1.2.4, absent at 2.1.1.",
 [RN+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],"method_removal","reference",
 [T("qiskit.utils.deprecate_function"),T("qiskit.utils.deprecate_arguments"),T("qiskit.utils.deprecation.deprecate_function"),T("qiskit.utils.deprecation.deprecate_arguments")],
 "`@deprecate_function` -> `@deprecate_func`; `@deprecate_arguments` -> `@deprecate_arg` (qiskit.utils); the release note says they replace them, but argument names/signatures differ, so check qiskit/utils/deprecation.py.",bt="method_removal")
# 17 classical function
bc("Qiskit 2.0 removed `qiskit.circuit.classicalfunction` (ClassicalFunction, classical_function, BooleanExpression; tweedledum dependent). `BooleanExpression` survives only as `qiskit.synthesis.boolean.boolean_expression.BooleanExpression` (a different, non-circuit class). Verified: qiskit/circuit/classicalfunction/ deleted.",
 [RN+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],"class_removal","reference",
 [T("qiskit.circuit.classicalfunction"),T("qiskit.circuit.library.BooleanExpression"),T("qiskit.circuit.library.classicalfunction")],
 "Use `PhaseOracleGate` / `BitFlipOracleGate` (qiskit.circuit.library) to build circuits from boolean expressions (release note).",bt="class_removal",
 info="Exact mapping of ClassicalFunction/BooleanExpression usage to PhaseOracleGate/BitFlipOracleGate is client specific; not verified beyond the release note.")
# 18 PhaseOracle
bc("`PhaseOracle.__init__` was simplified: the `synthesizer` parameter was removed and `expression` can only be a str (1.2.4 `(expression: Union[str, ClassicalElement], synthesizer=None, var_order=None)` -> 2.1.1 `(expression: str, var_order=None)`). Positional second argument formerly `synthesizer` is now `var_order`.",
 [RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],"optional_param_removal","call",
 [T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
 "Drop `synthesizer=`; pass the boolean expression as a string. For ClassicalElement inputs see the classicalfunction BC.",bt="optional_param_removal")
# 19 transpile removed args
bc("`transpile` and `generate_preset_pass_manager` removed the arguments `inst_map`, `backend_properties`, `instruction_durations`, `timing_constraints` (verified in both signatures; 2.1.1 transpile has none of them). Custom basis gates via `basis_gates` not known to the backend now raise ValueError. Passing both backend and coupling_map/basis_gates warns.",
 [RN+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal","call",
 [T("qiskit.transpile"),T("qiskit.compiler.transpile"),T("qiskit.compiler.transpiler.transpile"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager")],
 "Build a Target: `Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=..., timing_constraints=..., custom_name_mapping=...)` and pass `target=` (release note). `inst_map`/`backend_properties` have no replacement; durations/errors go into the Target via `Target.add_instruction`.",bt="optional_param_removal")
# 20 PassManagerConfig
bc("`PassManagerConfig.__init__` removed `inst_map` and `backend_properties` (1.2.4 `(initial_layout, basis_gates, inst_map, coupling_map, ..., instruction_durations, backend_properties, ...)` -> 2.1.1 without them). Positional callers shift.",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__")],
 "Drop the arguments, pass a `target` instead.",bt="optional_param_removal")
# 21 Target.from_configuration
bc("`Target.from_configuration` removed `inst_map` and `backend_properties` (verified in signatures; positional order of later parameters shifts).",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.target.Target","from_configuration")],
 "Drop the arguments; add per-instruction durations/errors with `Target.add_instruction` or `instruction_durations=`.",bt="optional_param_removal")
# 22 layout passes
bc("Passes that only accepted BackendProperties now take a `target`: DenseLayout drops `backend_prop` (idx 1), VF2Layout drops `properties`, VF2PostLayout drops `properties` and `coupling_map` (1.2.4 `(target, coupling_map, properties, seed, ...)` -> 2.1.1 `(target, seed, ...)`, so a positional `seed` shifts), UnitarySynthesis drops `backend_props`. Verified in all four __init__ signatures.",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [T(f"qiskit.transpiler.passes.{c}","__init__") for c in ["DenseLayout","VF2Layout","VF2PostLayout","UnitarySynthesis"]]+[T(f"qiskit.transpiler.passes.layout.{c}","__init__") for c in ["DenseLayout","VF2Layout","VF2PostLayout"]]+[T("qiskit.transpiler.passes.synthesis.UnitarySynthesis","__init__")],
 "Pass `target=` (a Target holding errors/durations) instead of backend properties; do not pass `coupling_map` to VF2PostLayout.",bt="optional_param_removal")
# 23 routing passmanager default
bc("`generate_routing_passmanager` default for `seed_transpiler` changed from None to -1 and `backend_properties` was removed (verified: 1.2.4 `(routing_pass, target, coupling_map, vf2_call_limit, backend_properties, seed_transpiler=None, ...)`; 2.1.1 `(..., vf2_call_limit, seed_transpiler=-1, ...)`). Calls that rely on the default now behave differently; the default only matters when the argument is omitted. `generate_translation_passmanager` also dropped `backend_props`.",
 [RN+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml",RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"default_value_change","call",
 [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")],
 "To keep the old behaviour pass `seed_transpiler=None` explicitly; drop `backend_properties`/`backend_props`.",bt="default_value_change")
# 24 BasePassManager.run property_set
bc("The keyword `property_set` is now reserved in `BasePassManager.run` and can no longer be forwarded as a kwarg to the subclass's conversion method.",
 [RN+"2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml"],None,"call",
 [T("qiskit.passmanager.BasePassManager","run"),T("qiskit.passmanager.passmanager.BasePassManager","run")],
 "Rename any custom kwarg named `property_set` used with a custom BasePassManager subclass.",bt=None,
 filters={"keywords":["property_set"]})
# 25 Result
bc("`Result.__init__` became keyword-only and dropped `qobj_id` (1.2.4 `(self, backend_name, backend_version, qobj_id, job_id, success, results, ...)` -> 2.1.1 `(self, *, backend_name=None, backend_version=None, job_id=None, ...)`). `qobj_id` can still be passed as a generic kwarg that ends up in metadata.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)"],"param_reordering","call",
 [T("qiskit.result.Result","__init__"),T("qiskit.result.result.Result","__init__")],
 "Before: `Result('name','v',qid,'job',True,[])` -> After: `Result(backend_name='name', backend_version='v', job_id='job', success=True, results=[])`.",bt="required_param_removal")
# 26 DAGNode dag
DN=["DAGNode","DAGOpNode","DAGInNode","DAGOutNode"]
bc("The `dag` keyword argument of the DAGNode, DAGOpNode, DAGInNode and DAGOutNode constructors was removed (unused since 1.3, deprecated 1.4). Verified: crates/circuit/src/dag_node.rs signature `(op, qargs=None, cargs=None, *, dag=None)` at 1.2.4 vs `(op, qargs=None, cargs=None)` at 2.1.1.",
 [RN+"2.0/removal_13022-13f237b337e3d5fb.yaml"],"optional_param_removal","call",
 [T(f"qiskit.dagcircuit.{n}","__init__") for n in DN],
 "Drop the `dag=` argument.",bt="optional_param_removal",filters={"keywords":["dag"]})
bc("`DAGNode.sort_key` (deprecated 1.4) was removed from DAGNode and subclasses. Verified: `sort_key` references drop from 5 to 0 in qiskit/dagcircuit and crates at 2.1.1.",
 [RN+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml"],"field_removal","read",
 mem([f"qiskit.dagcircuit.{n}" for n in DN],["sort_key"]),
 "Reproduce it: `str(node.wire)` for in/out nodes, else `\",\".join(f\"{dag.find_bit(q).index:04d}\" for q in itertools.chain(node.qargs, node.cargs))` (release note).",bt="field_removal")
# 28 control_flow_op_nodes
bc("`DAGCircuit.control_flow_op_nodes()` now always returns a list; previously it returned None when there were no control-flow nodes. Verified at 2.1.1: Rust signature returns `PyResult<Vec<..>>`. The old None return is taken from the release note.",
 [RN+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"],None,"call",
 [T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes")],
 "Code testing `is None` should test emptiness: `nodes = dag.control_flow_op_nodes(); if not nodes: ...`.",bt=None)
# 29 blueprint
bc("`BlueprintCircuit.copy_empty_like` now returns a plain `QuantumCircuit` (same qubits/clbits/metadata) rather than a BlueprintCircuit. Verified at 2.1.1 (blueprintcircuit.py builds `QuantumCircuit(*self.qregs, *self.cregs, ...)`). `copy()` still returns a BlueprintCircuit.",
 [RN+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"],None,"call",
 [T("qiskit.circuit.library.BlueprintCircuit","copy_empty_like",True)],
 "Treat the result as a QuantumCircuit; use `.copy()` if a BlueprintCircuit is needed.",bt=None)
# 30 measure_active
bc("`QuantumCircuit.measure_active` now creates the classical register named `meas` instead of `measure`. Verified: 1.2.4 `_create_creg(..., \"measure\")` vs 2.1.1 `\"meas\"`.",
 [RN+"2.0/closes_12345-2356fd2d919e3f4a.yaml"],None,"call",
 [T("qiskit.circuit.QuantumCircuit","measure_active")],
 "Update code, counts keys or QASM that refer to register `measure` to use `meas`.",bt=None)
# 31 drawer idle wires
bc("Circuit drawers: `idle_wires` default became `\"auto\"` (hide idle wires when the circuit has a layout, else show). Verified in qiskit/visualization/circuit/circuit_visualization.py (`idle_wires: bool | str | None`, `default_idle_wires = config.get(\"circuit_idle_wires\", \"auto\")`). Only calls that omit idle_wires and draw a laid-out (transpiled) circuit change.",
 [RN+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],"default_value_change","call",
 [T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),T("qiskit.circuit.QuantumCircuit","draw")],
 "Pass `idle_wires=True` to keep showing all wires of a laid-out circuit.",bt="default_value_change",
 filters={"omits":[{"name":"idle_wires","position":None}]})
# 32 timeline
bc("`timeline_drawer` (`qiskit.visualization.timeline.draw`) gained a `target` argument that is now required because instructions no longer carry durations (2.1.1 interface.py documents `target` must be specified and checks `if target is None`). New signature places `target` after `filename` (index 12).",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"required_param_addition","call",
 [T("qiskit.visualization.timeline_drawer"),T("qiskit.visualization.timeline.draw"),T("qiskit.visualization.timeline.interface.draw")],
 "Before: `timeline_drawer(qc)` -> After: `timeline_drawer(qc, target=backend.target)`.",bt="default_value_change",
 filters={"omits":[{"name":"target","position":12}]})
# 33 PadDelay / PadDD
bc("`PadDelay` now requires `target` or `durations` (new `durations` parameter; BasePadding raises if neither is given because instructions no longer carry durations). Verified in 2.1.1 base_padding.py (`if not self.target and not self.durations: raise`).",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"required_param_addition","call",
 [T("qiskit.transpiler.passes.PadDelay","__init__"),T("qiskit.transpiler.passes.scheduling.PadDelay","__init__"),T("qiskit.transpiler.passes.scheduling.padding.PadDelay","__init__")],
 "Before: `PadDelay()` -> After: `PadDelay(target=backend.target)` or `PadDelay(durations=InstructionDurations(...))`.",bt="required_param_addition",
 filters={"omits":[{"name":"target","position":1},{"name":"durations","position":2}]})
bc("`PadDynamicalDecoupling` requires `target` or `durations` (BasePadding raises if neither is given). `durations` is index 0 and `target` index 7 in the client-written signature.",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"required_param_addition","call",
 [T("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__"),T("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","__init__"),T("qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling","__init__")],
 "Pass `target=backend.target` or `durations=InstructionDurations(...)`.",bt="required_param_addition",
 filters={"omits":[{"name":"target","position":7},{"name":"durations","position":0}]})
# 34 qpy.dump
bc("`qpy.dump` changed defaults and limits: `use_symengine` default True -> False; `version` default `QPY_VERSION` rose 12 -> 15 (payloads need Qiskit >= 2.1 unless `version=` is passed); `QPY_COMPATIBILITY_VERSION` rose 10 -> 13, so `version < 13` now raises. Verified in qiskit/qpy/common.py and interface.py at both tags. `qpy.load` of v10-12 payloads needs `symengine` (optional now) and other <13 payloads need `sympy`.",
 [RN+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",RN+"1.3/add-qpy-v13-3b22ae33045af6c1.yaml",RN+"1.3/storage-var-a00a33fcf9a71f3f.yaml",RN+"2.1/annotation-frameworkd-d9f86b90720359b5.yaml"],"default_value_change","call",
 [T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump"),T("qiskit.qpy.load"),T("qiskit.qpy.interface.load")],
 "To write files readable by older Qiskit pass `version=13` (or 14 for 2.0 readers); version<13 is no longer allowed. Install `symengine` (0.11.0 or 0.13.0) / `sympy` to load old payloads.",bt="default_value_change")
# 35 SK
bc("`SolovayKitaev` (transpiler pass) defaults changed: `recursion_degree` 3 -> 5 (verified 1.2.4 vs 2.1.1 signature) and a new `depth=12` keyword; basic-approximation files now use a new binary format (legacy .npy still loadable). Calls that omit `recursion_degree` get a different (higher precision) result.",
 [RN+"2.1/sk-rust-cfd5b85115e7e858.yaml"],"default_value_change","call",
 [T("qiskit.transpiler.passes.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev","__init__")],
 "Pass `recursion_degree=3` explicitly to keep the old precision.",bt="default_value_change",
 filters={"omits":[{"name":"recursion_degree","position":0}]},
 info="Release note says defaults rose to depth=12/reps=5; source shows recursion_degree 3->5 and depth=12 added. Equating 'reps' with 'recursion_degree' is inferred from the source, not stated by the note.")
# 36 ProductFormula
bc("`atomic_evolution` for `ProductFormula` (and `LieTrotter`, `SuzukiTrotter`, `QDrift`) now has the signature `(circuit, pauli, time) -> None` that appends to a circuit; the old `(pauli, time) -> QuantumCircuit` form is gone (1.2.4 annotation accepted both; 2.1.1 only the append form). LieTrotter/SuzukiTrotter also no longer wrap terms in gate definitions (add `wrap=True` or remove one `decompose()`).",
 [RN+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml",RN+"1.3/product-formula-improvements-1bc40650151cf107.yaml"],None,"call",
 [T(f"qiskit.synthesis.{c}","__init__") for c in ["ProductFormula","LieTrotter","SuzukiTrotter","QDrift"]],
 "Rewrite a custom `atomic_evolution(pauli, time)` as `atomic_evolution(circuit, pauli, time)` that appends gates to `circuit`.",bt=None)
# 37 sympify
bc("`ParameterExpression.sympify()` now returns a `sympy` expression (previously symengine) and raises MissingOptionalLibraryError when sympy is not installed. `ParameterExpression` is now Rust-based (2.1), so `sympy`/`symengine` internals are no longer exposed. Verified: sympify at 2.1.1 imports sympy and replays the expression.",
 [RN+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",RN+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml"],None,"call",
 [T("qiskit.circuit.ParameterExpression","sympify")],
 "To obtain a symengine expression use `symengine.sympify(expr.sympify())`; install sympy.",bt=None)
# 38 Bit/Register
bc("`Bit` and `Register` (and Qubit, Clbit, QuantumRegister, ClassicalRegister, ...) can no longer be subclassed, and the base `Bit`/`Register` classes can no longer be instantiated; `is` identity is no longer guaranteed. Verified: qiskit/circuit/bit.py, register.py, quantumregister.py and classicalregister.py are deleted; the classes are PyO3 types (crates/circuit/src/bit.rs).",
 [RN+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],"base_class_removal_placeholder","subclass",
 [T(f"qiskit.circuit.{n}") for n in ["Bit","Register","Qubit","Clbit","QuantumRegister","ClassicalRegister","AncillaRegister","AncillaQubit"]],
 "Compose with a Bit/Register instead of inheriting; compare with `==` not `is`.",bt=None)
# 39 translation plugin
bc("Translation-stage plugins (`PassManagerStagePlugin` subclasses) must now respect gate directionality in their output (the preset managers no longer add GateDirection fix-ups) and the preset pass managers no longer populate the `pre_optimization` stage.",
 [RN+"2.0/translation-direction-40059e267f77e178.yaml"],None,"subclass",
 [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
 "Append `GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)` to the custom translation pass manager (example from release note).",bt=None)
# 40 Basic simulator
bc("`BasicSimulator.configuration` and `BasicSimulator.run_experiment` were removed (BackendV1 workflow). BasicSimulator can also no longer simulate classical control flow written with `c_if`/`condition`. Verified: `def configuration`/`run_experiment` absent at 2.1.1.",
 [RN+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"method_removal","reference",
 [T("qiskit.providers.basic_provider.BasicSimulator","configuration"),T("qiskit.providers.basic_provider.BasicSimulator","run_experiment",True),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","configuration"),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","run_experiment",True)],
 "Read configuration items directly from the backend or `backend.target`.",bt="method_removal")
# 41 GenericBackendV2
bc("`GenericBackendV2.__init__` lost pulse-related arguments: `calibrate_instructions` (verified: present in 1.2.4, absent in 2.1.1) and pulse channel information.",
 [RN+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],"optional_param_removal","call",
 [T("qiskit.providers.fake_provider.GenericBackendV2","__init__"),T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2","__init__")],
 "Drop `calibrate_instructions=`.",bt="optional_param_removal",filters={"keywords":["calibrate_instructions"]})
# 42-45 undocumented
bc("UNDOCUMENTED in the release notes (found from the deleted-file list): `mcrx`, `mcry`, `mcrz` and the module `qiskit.circuit.library.standard_gates.multi_control_rotation_gates` were removed; `standard_gates/__init__.py` imported mcrx/mcry/mcrz at 1.2.4 and no longer does. The private helpers moved to `qiskit.synthesis.multi_controlled.multi_control_rotation_gates`. The QuantumCircuit methods `mcrx/mcry/mcrz` remain.",
 ["git diff --name-status 1.2.4 2.1.1 (D qiskit/circuit/library/standard_gates/multi_control_rotation_gates.py)"],"method_removal","reference",
 [T("qiskit.circuit.library.standard_gates.multi_control_rotation_gates"),T("qiskit.circuit.library.standard_gates.mcrx"),T("qiskit.circuit.library.standard_gates.mcry"),T("qiskit.circuit.library.standard_gates.mcrz")],
 "Use the `QuantumCircuit.mcrx/mcry/mcrz` methods. For private helpers (`_apply_cu`, `_mcsu2_real_diagonal`, ...) import from `qiskit.synthesis.multi_controlled.multi_control_rotation_gates`.",bt="method_removal",
 info="No release note or PR was read for this; the removal is confirmed from source only, and the QuantumCircuit-method replacement is inferred from source.")
bc("UNDOCUMENTED in the release notes: `qiskit.synthesis.two_qubit.weyl` (`weyl_coordinates`, `transform_to_magic_basis`) was deleted (commit 54fe09b21 'Remove duplicated weyl_coordinates python function (#13193)'); the function now lives only in the private `qiskit._accelerate.two_qubit_decompose`. Also `qiskit.synthesis.discrete_basis.gate_sequence` (GateSequence) and `commutator_decompose` modules were deleted (GateSequence is now a Rust class imported from `qiskit._accelerate.synthesis.discrete_basis`).",
 ["commit 54fe09b21 (#13193)","git diff --name-status 1.2.4 2.1.1"],"method_removal","reference",
 [T("qiskit.synthesis.two_qubit.weyl"),T("qiskit.synthesis.discrete_basis.gate_sequence"),T("qiskit.synthesis.discrete_basis.commutator_decompose")],
 "For weyl_coordinates the in-tree test imports `from qiskit._accelerate.two_qubit_decompose import weyl_coordinates` (private).",bt="method_removal",
 info="No official public replacement documented; whether GateSequence or commutator_decompose is intended to stay public after the Rust port was not established.")
bc("UNDOCUMENTED in the release notes: module `qiskit.utils.multiprocessing` was deleted; `local_hardware_info` and `is_main_process` remain exported from `qiskit.utils` and now come from `qiskit/utils/parallel.py` (commit cd2bd5244, #12412).",
 ["commit cd2bd5244 (#12412)","git diff --name-status 1.2.4 2.1.1"],"alias_removal","reference",
 [T("qiskit.utils.multiprocessing")],
 "Before: `from qiskit.utils.multiprocessing import local_hardware_info` -> After: `from qiskit.utils import local_hardware_info` (or qiskit.utils.parallel).",bt="alias_removal")
# environment
bc("Environment/runtime requirements changed: minimum Python raised to 3.9 in 1.3 (verified requires-python >=3.9 at 2.1.1); only 64-bit platforms are supported from 2.0; `symengine` and `python-dateutil` are no longer dependencies and `sympy` is optional in 2.1 (needed for ParameterExpression.sympify, array_to_latex/Operator.draw latex, TemplateOptimization, SparsePauliOp.simplify with parameters, and QPY < 13 loading, and symengine for QPY v10-12 loading); Rust MSRV is 1.79 when building from source.",
 [RN+"1.3/py3.9-min-now-c9781484a0eb288e.yaml",RN+"2.0/64-bit-only-4132f330ec7804b3.yaml",RN+"2.1/no-sympy-19687d5ca814042c.yaml",RN+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",RN+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",RN+"2.0/bump-msrv-f655886d03b493f2.yaml"],None,"environment",None,
 "Install `sympy`, `symengine` or `python-dateutil` explicitly in the client environment if they are used directly.",bt=None)
# behavioural, not locatable
bc("Behaviour changes with no signature change that were NOT turned into patterns (recorded only): QuantumVolume circuits differ for the same seed (1.3); PauliEvolutionGate/EvolvedOperatorAnsatz/PauliFeatureMap diagonalise Y with SX (1.3); BackendSamplerV2 no longer clears circuit metadata (1.3); transpile assumes qubits start in |0> (1.3); CommutationChecker/RemoveIdentityEquivalent use 1e-12 thresholds (2.0); UnitaryGate/DAGOpNode no longer share references (1.3/2.0); CircuitInstruction.params no longer holds the UnitaryGate matrix; standard-gate definitions, HalfAdderGate and ExcitationPreserving constructions changed (2.1); propagate_condition on DAGCircuit.substitute_node(_with_dag) is still accepted in 2.1.1 as a deprecated no-op (a DeprecationWarning, not a removal as the release note says). Results are equivalent or only differ numerically; locating them would flag unrelated calls.",
 [RN+"1.3/add-qv-function-a8990e248d5e7e1a.yaml",RN+"1.3/pauli-evo-plugins-612850146c3f7d49.yaml",RN+"1.3/backend-sampler-v2-level1-dc13af460cd38454.yaml",RN+"1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml",RN+"2.0/cc-gate-fidelity-bde7a01dc8c56e29.yaml",RN+"2.0/unitary-gate-rs-e51f0928d053accd.yaml",RN+"2.1/improve-standard-gate-definitions-1be3d27996cf15b6.yaml","crates/circuit/src/dag_circuit.rs @2.1.1 (propagate_condition warning)"],None,"environment",None,
 "No automatic adaptation; review manually if the client depends on exact circuit structure or seeded output.",bt=None,
 info="Recorded as non-locatable: these are numerically-equivalent or internal behaviour changes and were not individually source-verified beyond the notes (except propagate_condition, verified in source).")
# fix placeholders
for b in bcs:
    if b["bc_type"] in ("package_removal_placeholder","base_class_removal_placeholder"): b["bc_type"]=None
bcs[2]["bc_type"]="class_removal"
bcs[38]["bc_type"]=None
json.dump({"breaking_changes":bcs},open('/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.2.4-2.1.1__r2/work/bc_final_list.json','w'),indent=1)
print(len(bcs))
