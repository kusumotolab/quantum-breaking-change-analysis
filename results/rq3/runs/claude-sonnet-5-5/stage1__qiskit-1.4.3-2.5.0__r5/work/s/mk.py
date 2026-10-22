import json
RN="releasenotes/notes/"
bcs=[]
SPEC={"c_if","condition_bits","has_calibration_for","add_calibration","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion","instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel","sort_key","control_flow_op_nodes","measure_active","sympify","run_experiment","copy_empty_like","from_configuration"}
def T(fqn,member=None,**kw):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=member in SPEC
    d.update(kw); return d
def add(desc,ref,typ,otype,targets,adapt,req=None,filters=None,mods=None):
    co={"type":otype}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if mods: co["moduleName"]=mods
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":typ,"Changed_object":co,
     "Adaptation_method":adapt,"RequireInfo":req or "","RequireInfoFlag":bool(req)})
def mods(*names): return names
def P(base,names): return [T(f"{base}.{n}") for n in names]

# 0 assemble
add("Qiskit 2.0.0 removed `assemble` and the whole `qiskit.assembler` package (assemble_circuits, assemble_schedules, disassemble, RunConfig), `qiskit.compiler.assemble` and the `Instruction.assemble` method. `from qiskit import assemble` and `from qiskit.compiler import assemble` now fail. At 1.4.3 `qiskit/assembler/*` and `qiskit/compiler/assembler.py` exist; both are deleted at 2.5.0 and `qiskit/__init__.py` no longer imports `assemble`.",
 [RN+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml","git diff 1.4.3 2.5.0 -- qiskit/__init__.py qiskit/compiler/__init__.py"],"method_removal","reference",
 [T("qiskit.assemble"),T("qiskit.compiler.assemble"),T("qiskit.compiler.assembler"),T("qiskit.assembler"),T("qiskit.circuit.Instruction","assemble")],
 "Before: `qobj = assemble(circuits, backend)`; `backend.run(qobj)` -> After: pass the QuantumCircuit directly to a BackendV2 `backend.run(circuits)` or use the V2 primitives (`BackendSamplerV2`/`BackendEstimatorV2`). Qobj is gone. (Release note: transpilation and primitives handle circuits directly.)")
# 1 schedule/sequence
add("Qiskit 2.0.0 removed `qiskit.compiler.schedule` and `qiskit.compiler.sequence` (also exported as `qiskit.schedule`, `qiskit.sequence`) together with `qiskit.scheduler` and `qiskit.compiler.scheduler/sequencer` modules, as part of Pulse removal. Files deleted at 2.5.0, names dropped from `qiskit/__init__.py` and `qiskit/compiler/__init__.py`.",
 [RN+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml","git diff 1.4.3 2.5.0 -- qiskit/__init__.py qiskit/compiler/__init__.py"],"method_removal","reference",
 [T("qiskit.schedule"),T("qiskit.sequence"),T("qiskit.compiler.schedule"),T("qiskit.compiler.sequence"),T("qiskit.compiler.scheduler"),T("qiskit.compiler.sequencer"),T("qiskit.scheduler")],
 "No replacement is proposed upstream (release note: 'removed with no proposed alternative'). Pulse-level scheduling is not available in Qiskit >= 2.0; stay on Qiskit < 2.0 for it.",
 "No official migration exists; the fix depends on how the client used pulse scheduling.")
# 2 pulse
add("Qiskit Pulse was completely removed in 2.0.0: the `qiskit.pulse` package (37 files at 1.4.3, none at 2.5.0), pulse visualization (`qiskit.visualization.pulse_v2`, `pulse_drawer`, `pulse_drawer_v2` dropped from `qiskit.visualization`), pulse-calibration transpiler passes (`qiskit.transpiler.passes.calibration` package and `PulseGates`, `RZXCalibrationBuilder`, `RZXCalibrationBuilderNoEcho`, `RXCalibrationBuilder`, `ValidatePulseGates`, `EchoRZXWeylDecomposition`, `NormalizeRXAngle`, `rzx_templates`), `ScheduleBlock` QPY serialization (loading a ScheduleBlock payload now raises QpyError; dump no longer supports it), and `qiskit.utils.deprecate_pulse`.",
 [RN+"2.0/remove-pulse-eb43f66499092489.yaml",RN+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml","git diff --name-status 1.4.3 2.5.0 -- qiskit/pulse qiskit/visualization/pulse_v2 qiskit/transpiler/passes/calibration"],"class_removal","reference",
 [T("qiskit.pulse"),T("qiskit.visualization.pulse_v2"),T("qiskit.visualization.pulse_drawer"),T("qiskit.visualization.pulse_drawer_v2"),
  T("qiskit.transpiler.passes.calibration"),T("qiskit.transpiler.passes.PulseGates"),T("qiskit.transpiler.passes.RZXCalibrationBuilder"),
  T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"),T("qiskit.transpiler.passes.RXCalibrationBuilder"),T("qiskit.transpiler.passes.ValidatePulseGates"),
  T("qiskit.transpiler.passes.EchoRZXWeylDecomposition"),T("qiskit.transpiler.passes.NormalizeRXAngle"),T("qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition"),
  T("qiskit.transpiler.passes.optimization.normalize_rx_angle"),T("qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation"),T("qiskit.utils.deprecate_pulse")],
 "No replacement in Qiskit; the release note says Pulse users can keep using Qiskit versions prior to 2.0 (migration to Qiskit Dynamics was put on hold).",
 "No official migration exists; fix depends on how pulse functionality was used.")
# 3 calibrations
add("As part of Pulse removal (2.0.0) the `calibrations` property was removed from QuantumCircuit, DAGCircuit and DAGDependency; `has_calibration_for` was removed from QuantumCircuit and DAGCircuit, and `add_calibration` from QuantumCircuit. At 2.5.0 quantumcircuit.py defines none of them.",
 [RN+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"method_removal","reference",
 [T("qiskit.circuit.QuantumCircuit","calibrations"),T("qiskit.circuit.QuantumCircuit","has_calibration_for"),T("qiskit.circuit.QuantumCircuit","add_calibration"),
  T("qiskit.dagcircuit.DAGCircuit","calibrations"),T("qiskit.dagcircuit.DAGCircuit","has_calibration_for"),T("qiskit.dagcircuit.DAGDependency","calibrations")],
 "No replacement; custom pulse calibrations are unsupported in Qiskit >= 2.0. Remove uses.","No upstream migration; depends on client use of calibrations.")
# 4 QuantumCircuit cruft
add("QuantumCircuit methods `cast`, `cbit_argument_conversion`, `cls_instances`, `cls_prefix`, `qbit_argument_conversion` were removed in 2.0.0 (deprecated in 1.2). They were internal helpers; no replacement is provided. At 2.5.0 quantumcircuit.py does not define them.",
 [RN+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"],"method_removal","reference",
 [T("qiskit.circuit.QuantumCircuit",m) for m in ["cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion"]],
 "No replacement is provided upstream; stop calling these helpers.","No replacement provided upstream (release note).")
# 5 Instruction c_if etc
add("Qiskit 2.0.0 removed the legacy classical-condition and per-instruction timing API: `Instruction.c_if`, `Instruction.condition`, `Instruction.condition_bits`, `Instruction.duration`, `Instruction.unit` (also on Gate) and the `duration`/`unit` constructor arguments, and `InstructionSet.c_if`. `qiskit/circuit/instruction.py` at 2.5.0 defines none of these. `BasicSimulator` can no longer simulate classical control flow driven by c_if. (QuantumCircuit.duration/unit are still present: their removal was postponed to 3.0.)",
 [RN+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"method_removal","reference",
 [T("qiskit.circuit.Instruction","c_if"),T("qiskit.circuit.Instruction","condition"),T("qiskit.circuit.Instruction","condition_bits"),T("qiskit.circuit.Instruction","duration"),T("qiskit.circuit.Instruction","unit"),
  T("qiskit.circuit.Gate","c_if"),T("qiskit.circuit.Gate","condition"),T("qiskit.circuit.Gate","condition_bits"),T("qiskit.circuit.Gate","duration"),T("qiskit.circuit.Gate","unit"),
  T("qiskit.circuit.InstructionSet","c_if")],
 "Before: `qc.x(0).c_if(clbit, 1)` -> After: `with qc.if_test((clbit, True)): qc.x(0)` (IfElseOp; from the release note). For durations: set `Target` instruction durations (`InstructionProperties.duration`, seconds) instead of `Instruction.duration`/`unit`.",
 "Generic member names (condition, duration, unit) may also match unrelated objects; `Instruction(..., duration=/unit=)` constructor arguments are not covered by a pattern because the 2.5.0 constructor signature was not compared.")
# 6 BackendV1
add("The BackendV1 model was removed in 2.0.0: `qiskit.providers.BackendV1`, `BackendV2Converter`, `convert_to_target`, `BackendPropertyError`, `BackendConfigurationError`, `qiskit/providers/backend_compat.py`, and all of `qiskit.providers.models` (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, Nduv, GateProperties, ...; `models.JobStatus` superseded by `qiskit.providers.JobStatus`). BackendSamplerV2/BackendEstimatorV2 no longer accept BackendV1. Confirmed: names dropped from `qiskit/providers/__init__.py`, files deleted.",
 [RN+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"class_removal","reference",
 [T("qiskit.providers.BackendV1"),T("qiskit.providers.backend.BackendV1"),T("qiskit.providers.BackendV2Converter"),T("qiskit.providers.backend_compat"),
  T("qiskit.providers.convert_to_target"),T("qiskit.providers.BackendPropertyError"),T("qiskit.providers.BackendConfigurationError"),T("qiskit.providers.models")],
 "Port the backend to `qiskit.providers.BackendV2` (backend.target replaces configuration()/properties()); use `Target` for configuration data. Replace `qiskit.providers.models.JobStatus` with `qiskit.providers.JobStatus`.")
# 7 Provider
add("The abstract base classes `Provider` and `ProviderV1` (qiskit/providers/provider.py) were removed in 2.0.0 (deprecated 1.1). Implementations should drop the parent class; `get_backend` can be implemented manually. Subclassing or importing them now fails.",
 [RN+"2.0/remove_provider_abc-87b611c223311a40.yaml"],"class_removal","reference",
 [T("qiskit.providers.Provider"),T("qiskit.providers.ProviderV1"),T("qiskit.providers.provider")],
 "Before: `class MyProvider(ProviderV1): ...` -> After: `class MyProvider: ...` and add your own `get_backend(self, name=None, **kwargs)` that filters `self.backends(name, **kwargs)` and raises QiskitBackendNotFoundError on 0 or >1 matches.")
# 8 fake V1
add("All BackendV1-based fake backends were removed from `qiskit.providers.fake_provider` in 2.0.0: base classes FakeBackend, FakePulseBackend, FakeQasmBackend; Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q; Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. `fake_provider/__init__.py` at 2.5.0 has `__all__ = [\"GenericBackendV2\"]`; the module files are deleted.",
 [RN+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml"],"class_removal","reference",
 [T("qiskit.providers.fake_provider."+n) for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","fake_backend","fake_qasm_backend","fake_pulse_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q","backends_v1","utils"]],
 "Replace with `qiskit.providers.fake_provider.GenericBackendV2(num_qubits=..., ...)` (release note).",
 "Release note's replacement (GenericBackendV2) is a different, configurable backend; exact arguments depend on the replaced fake backend.")
# 9 primitives v1
add("Primitive V1 implementations and unversioned aliases were removed in 2.0.0: `Estimator`, `Sampler`, `BackendEstimator`, `BackendSampler`, `BaseEstimator` (alias of BaseEstimatorV1), `BaseSampler` (alias of BaseSamplerV1), plus utilities `qiskit.primitives.utils.init_circuit`, `init_observable`, `final_measurement_mapping`. BaseEstimatorV1/BaseSamplerV1 and result classes are kept (still defined at 2.5.0). Modules estimator.py, sampler.py, backend_estimator.py, backend_sampler.py deleted.",
 [RN+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml","git diff 1.4.3 2.5.0 -- qiskit/primitives/__init__.py"],"class_removal","reference",
 [T("qiskit.primitives."+n) for n in ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler","estimator","sampler","backend_estimator","backend_sampler","utils.init_circuit","utils.init_observable","utils.final_measurement_mapping"]]+[T("qiskit.primitives.base.base_estimator.BaseEstimator"),T("qiskit.primitives.base.base_sampler.BaseSampler")],
 "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2; init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp(...); final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout (or mthree.utils.final_measurement_mapping). V2 primitives take PUBs and return PrimitiveResult, a different interface.",
 "V2 primitives have a different call/result shape; porting depends on usage.")
# 10 backendv2 pulse methods
add("Pulse-related BackendV2 methods `instruction_schedule_map`, `drive_channel`, `measure_channel`, `acquire_channel`, `control_channel` were removed in 2.0.0; GenericBackendV2 no longer accepts `calibrate_instructions` or pulse channel info (`pulse_channels`). Source: backend.py at 2.5.0 defines none of the methods.",
 [RN+"2.0/remove-pulse-eb43f66499092489.yaml",RN+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],"method_removal","reference",
 [T("qiskit.providers.BackendV2",m) for m in ["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"]]+[T("qiskit.providers.fake_provider.GenericBackendV2","__init__")],
 "No replacement; pulse support was removed. Drop `calibrate_instructions=`/`pulse_channels=` arguments from GenericBackendV2.","No upstream migration for pulse users.")
# 11 BasicSimulator
add("`BasicSimulator.configuration()` and `BasicSimulator.run_experiment()` were removed in 2.0.0 (both defined in basic_simulator.py at 1.4.3, absent at 2.5.0).",
 [RN+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"],"method_removal","reference",
 [T("qiskit.providers.basic_provider.BasicSimulator","configuration"),T("qiskit.providers.basic_provider.BasicSimulator","run_experiment")],
 "Use the backend attributes or `backend.target` (e.g. `backend.target.num_qubits`) instead of `backend.configuration()`. `run_experiment` has no replacement (Qobj removed); call `backend.run(circuit)`.")
# 12 transpile args
add("Qiskit 2.0.0 removed from `transpile()` the arguments `backend_properties`, `inst_map`, `instruction_durations`, `timing_constraints` (signature compared at 1.4.3 and 2.5.0); `generate_preset_pass_manager` lost the same arguments, and custom `basis_gates` not in the target now raise ValueError. `PassManagerConfig` lost `inst_map` and `backend_properties`; `Target.from_configuration` lost `backend_properties` and `inst_map`; `generate_routing_passmanager` lost `backend_properties` and `generate_translation_passmanager` lost `backend_props`. (instruction_durations and timing_constraints remain on PassManagerConfig and Target.from_configuration.)",
 [RN+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [T("qiskit.transpile"),T("qiskit.compiler.transpile"),T("qiskit.compiler.transpiler.transpile"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
  T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),
  T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.generate_translation_passmanager"),
  T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.Target","from_configuration")],
 "Before: `transpile(qc, instruction_durations=d, timing_constraints=tc, backend_properties=p)` -> After: build `Target.from_configuration(..., instruction_durations=d, timing_constraints=tc)` (and add gate errors via `Target.add_instruction`) and pass `target=`; custom basis gates: `Target.from_configuration(basis_gates=[...], num_qubits=n, custom_name_mapping={...})`. (Release notes.)")
# 13 routing seed default
add("`generate_routing_passmanager` default `seed_transpiler` changed from `None` to `-1` in 2.0.0 (signatures at both tags). It only configures VF2PostLayout.",
 [RN+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml"],"default_value_change","call",
 [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
 "To keep old behaviour pass `seed_transpiler=None` explicitly.",
 filters={"omits":[{"name":"seed_transpiler","position":5}]},
 req=None)
# 14 pass signatures
add("Transpiler pass constructors lost BackendProperties arguments in 2.0.0: DenseLayout (`backend_prop`), VF2Layout (`properties`), VF2PostLayout (`properties` and `coupling_map`), UnitarySynthesis (`backend_props`). Signatures verified at both tags. Because VF2PostLayout removed two positional parameters, positional calls shift.",
 [RN+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [T("qiskit.transpiler.passes.DenseLayout","__init__"),T("qiskit.transpiler.passes.VF2Layout","__init__"),T("qiskit.transpiler.passes.VF2PostLayout","__init__"),T("qiskit.transpiler.passes.UnitarySynthesis","__init__"),
  T("qiskit.transpiler.passes.layout.dense_layout.DenseLayout","__init__"),T("qiskit.transpiler.passes.layout.vf2_layout.VF2Layout","__init__"),T("qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout","__init__"),T("qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis","__init__")],
 "Pass `target=` (a Target holding the properties) instead, e.g. `VF2PostLayout(target=target)`, `DenseLayout(coupling_map, target=target)`; VF2PostLayout no longer takes coupling_map.")
# 15 removed passes
add("Removed transpiler passes (2.0.0): `ASAPSchedule`, `ALAPSchedule`, `DynamicalDecoupling`, `AlignMeasures` (legacy scheduling), `StochasticSwap` (and routing_method=\"stochastic\" plugin), `CXCancellation`, `ConvertConditionsToIfOps`, and `qiskit.transpiler.passes.scheduling.base_scheduler.BaseSchedulerTransform`. Files deleted and names dropped from `qiskit/transpiler/passes/__init__.py`.",
 [RN+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",RN+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",RN+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"],"class_removal","reference",
 [T("qiskit.transpiler.passes."+n) for n in ["ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures","StochasticSwap","CXCancellation","ConvertConditionsToIfOps","scheduling.alap","scheduling.asap","scheduling.dynamical_decoupling","scheduling.alignments.align_measures","scheduling.base_scheduler","routing.stochastic_swap","optimization.cx_cancellation","utils.convert_conditions_to_if_ops"]],
 "ASAPSchedule -> ASAPScheduleAnalysis (+PadDelay); ALAPSchedule -> ALAPScheduleAnalysis; DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule; StochasticSwap / routing_method=\"stochastic\" -> SabreSwap / routing_method=\"sabre\"; CXCancellation() -> InverseCancellation([CXGate()]).",
 "ConvertConditionsToIfOps and BaseSchedulerTransform have no documented replacement (c_if removed). `routing_method=\"stochastic\"` string usage is not locatable.")
# 16 result mitigation
add("`qiskit.result.mitigation` (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator, utils) was removed in 2.0.0 and the names dropped from `qiskit.result`. No replacement in Qiskit.",
 [RN+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"],"class_removal","reference",
 [T("qiskit.result.mitigation"),T("qiskit.result.LocalReadoutMitigator"),T("qiskit.result.CorrelatedReadoutMitigator"),T("qiskit.result.BaseReadoutMitigator")],
 "Use the mthree package (qiskit-addon-mthree) for readout mitigation (release note names it as superseding functionality).")
# 17 classical function
add("`qiskit.circuit.classicalfunction` (ClassicalFunction, BooleanExpression, ClassicalElement, `classical_function` decorator, ...) was removed in 2.0.0; it depended on tweedledum. A different `BooleanExpression` now exists at `qiskit.synthesis.boolean.boolean_expression` (not the old class).",
 [RN+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],"class_removal","reference",
 [T("qiskit.circuit.classicalfunction")],
 "Use `PhaseOracleGate` / `BitFlipOracleGate` (qiskit.circuit.library) to build circuits from boolean expression strings (release note).",
 "Mapping from `@classical_function` Python-function syntax to the string-expression oracle gates is not spelled out upstream.")
# 18 PhaseOracle
add("`PhaseOracle.__init__` changed in 2.0.0: `synthesizer` parameter removed, `expression` must be a string (ClassicalElement is gone); 2nd positional parameter is now `var_order` (was `synthesizer`). Verified at both tags (`expression, synthesizer, var_order` -> `expression, var_order`). PhaseOracle is deprecated in 2.2 in favour of PhaseOracleGate.",
 [RN+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml","qiskit/circuit/library/phase_oracle.py@1.4.3,2.5.0"],"optional_param_removal","call",
 [T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
 "Drop `synthesizer=`; pass the expression as a str: `PhaseOracle(\"(x0 & x1 | ~x2) & x4\")`; pass var_order by keyword. Consider `PhaseOracleGate`.")
# 19 add_control
add("The internal function `qiskit.circuit.add_control.add_control` was removed in 2.0.0 (module renamed to private `qiskit/circuit/_add_control.py`).",
 [RN+"2.0/private-add_control-2367872c0f7136c4.yaml","git diff -M --name-status 1.4.3 2.5.0 -- qiskit/circuit"],"method_removal","reference",
 [T("qiskit.circuit.add_control")],
 "Before: `add_control(SomeGate(...), n, label, ctrl_state)` -> After: `SomeGate(...).control(n, label, ctrl_state)` (Gate.control).")
# 20 deprecate_function
add("`deprecate_function` and `deprecate_arguments` decorators were removed from `qiskit.utils` in 2.0.0 (deprecated since 0.24).",
 [RN+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml","git diff 1.4.3 2.5.0 -- qiskit/utils/__init__.py"],"method_removal","reference",
 [T("qiskit.utils.deprecate_function"),T("qiskit.utils.deprecate_arguments"),T("qiskit.utils.deprecation.deprecate_function"),T("qiskit.utils.deprecation.deprecate_arguments")],
 "`@deprecate_function` -> `@deprecate_func`; `@deprecate_arguments` -> `@deprecate_arg` (both in qiskit.utils; release note).")
# 21 utils multiprocessing
add("Module `qiskit/utils/multiprocessing.py` was deleted between 1.4.3 and 2.5.0; `local_hardware_info` and `is_main_process` are now exported from `qiskit.utils` via `qiskit/utils/parallel.py`. Importing from `qiskit.utils.multiprocessing` breaks. (Source-found; not in release notes. psutil was dropped in 1.0 so CPU info differs.)",
 ["git diff --name-status 1.4.3 2.5.0 -- qiskit/utils","qiskit/utils/__init__.py@2.5.0"],"alias_removal","reference",
 [T("qiskit.utils.multiprocessing")],
 "Before: `from qiskit.utils.multiprocessing import local_hardware_info` -> After: `from qiskit.utils import local_hardware_info`.")
# 22 DAGNode
add("`DAGNode.sort_key` was removed and the `dag` keyword argument of DAGNode subclass constructors (DAGOpNode, DAGInNode, DAGOutNode) was removed in 2.0.0. At 1.4.3 `DAGOpNode` has signature `(op, qargs=None, cargs=None, *, dag=None)`; at 2.5.0 `(op, qargs=None, cargs=None)`.",
 [RN+"2.0/removal_13022-13f237b337e3d5fb.yaml",RN+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml","crates/circuit/src/dag_node.rs@1.4.3,2.5.0"],"optional_param_removal","call",
 [T("qiskit.dagcircuit.DAGOpNode","__init__"),T("qiskit.dagcircuit.DAGInNode","__init__"),T("qiskit.dagcircuit.DAGOutNode","__init__"),T("qiskit.dagcircuit.DAGNode","__init__")],
 "Drop the `dag=` argument (it was ignored since 1.3). Replace `node.sort_key` using the helper in the release note: `str(node.wire)` for in/out nodes, else `\",\".join(f\"{dag.find_bit(q).index:04d}\" for q in itertools.chain(node.qargs, node.cargs))`.",
 filters={"keywords":["dag"]})
add("`DAGNode.sort_key` attribute removed in 2.0.0 (deprecated 1.4).",
 [RN+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml"],"field_removal","read",
 [T("qiskit.dagcircuit.DAGNode","sort_key"),T("qiskit.dagcircuit.DAGOpNode","sort_key"),T("qiskit.dagcircuit.DAGInNode","sort_key"),T("qiskit.dagcircuit.DAGOutNode","sort_key")],
 "Compute the key manually: `str(node.wire)` for DAGInNode/DAGOutNode, else `\",\".join(f\"{dag.find_bit(q).index:04d}\" for q in itertools.chain(node.qargs, node.cargs))` (release note).")
# 24 control_flow_op_nodes
add("`DAGCircuit.control_flow_op_nodes()` now always returns a list (empty list instead of `None`) in 2.0.0; Rust implementation returns `Vec`.",
 [RN+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"],None,"call",
 [T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes")],
 "Before: `if dag.control_flow_op_nodes() is None:` -> After: `nodes = dag.control_flow_op_nodes(); if not nodes:` (works on 1.x and 2.x).")
# 25 measure_active
add("`QuantumCircuit.measure_active` now creates a classical register named `meas` instead of `measure` (2.0.0).",
 [RN+"2.0/closes_12345-2356fd2d919e3f4a.yaml"],None,"call",
 [T("qiskit.circuit.QuantumCircuit","measure_active")],
 "Code that reads counts or refers to the register by the name `measure` must use `meas`.")
# 26 blueprint copy_empty_like
add("`BlueprintCircuit.copy_empty_like` returns a plain QuantumCircuit (same bits and metadata) rather than a BlueprintCircuit in 2.0.0; `copy` still returns a BlueprintCircuit.",
 [RN+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml","qiskit/circuit/library/blueprintcircuit.py@2.5.0"],None,"call",
 [T("qiskit.circuit.library.BlueprintCircuit","copy_empty_like")],
 "Do not rely on the result being a BlueprintCircuit; use `.copy()` when a blueprint is needed.")
# 27 Bit/Register
add("`Bit` and `Register` base classes can no longer be instantiated directly (2.0.0; now Rust-backed, doc says 'cannot be instantiated directly'), and are no longer guaranteed to be comparable with `is`. Release note also says they cannot be subclassed, but at 2.5.0 crates/circuit/src/bit.rs marks them `#[pyclass(subclass)]`, so the subclassing claim was NOT confirmed for the base classes.",
 [RN+"2.0/add-bit-register-rust-979dd113aefb3563.yaml","crates/circuit/src/bit.rs@2.5.0"],"method_removal","call",
 [T("qiskit.circuit.Bit","__init__"),T("qiskit.circuit.Register","__init__")],
 "Use Qubit/Clbit (QuantumRegister/ClassicalRegister) instead of the base classes; compare with `==` rather than `is`.",
 "Subclassing claim in the release note is contradicted by `subclass` in the pyclass attribute; real behaviour of subclassing Qubit/Clbit/registers was not tested (library not built). No pattern for subclassing is emitted.")
# 28 Gate.control annotated
gl="qiskit.circuit.library."
add("In 2.2.0 and 2.3.0 `control(..., annotated=True)` stopped returning an AnnotatedOperation for gates with a native controlled-gate class: XGate, CXGate, CCXGate, C3XGate, C4XGate, MCXGate (2.2); H, S, Sdg, U3, Y, Z, SX, RX, RY, RZ, Swap, CZ, CCZ, Phase, CPhase, MCPhase, U1, CU1, MCU1, MCMT (2.3) now return the explicit controlled gate. `QuantumCircuit.control` default `annotated` changed from `False` to `None` (signature verified; `None` behaves as `False`). Behaviour change behind an unchanged signature; not verified at the function body level.",
 [RN+"2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml",RN+"2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml"],None,"call",
 [T("qiskit.circuit.Gate","control"),T("qiskit.circuit.QuantumCircuit","control")]+[T(gl+n,"control") for n in ["XGate","CXGate","CCXGate","C3XGate","C4XGate","MCXGate","HGate","SGate","SdgGate","U3Gate","YGate","ZGate","SXGate","RXGate","RYGate","RZGate","SwapGate","CZGate","CCZGate","PhaseGate","CPhaseGate","MCPhaseGate","U1Gate","CU1Gate","MCU1Gate","MCMT"]],
 "Code that checks `isinstance(g.control(..., annotated=True), AnnotatedOperation)` must accept the native controlled gate class (e.g. MCXGate).",
 "Whether a given client call is affected depends on annotated=True being passed; no filter written (positional use possible). The note's 'MCMT' is listed as a gate in the note; class path used is qiskit.circuit.library.MCMT.")
# 29 qs_decomposition
add("`qs_decomposition` defaults `opt_a1` and `opt_a2` changed from `True` to `None` (auto-select) in 2.2.0; verified in qsd.py (`opt_a1: bool = True` -> `bool | None = None`). Circuits returned may differ (CX count). 2.5 deprecates non-Rust `decomposer_1q`/`decomposer_2q` callables.",
 [RN+"2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml",RN+"2.5/deprecation_15004-27fdb0281d08d502.yaml"],"default_value_change","call",
 [T("qiskit.synthesis.qs_decomposition"),T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
 "To keep the previous behaviour pass `opt_a1=True, opt_a2=True` explicitly.")
# 30 SolovayKitaev defaults
add("`SolovayKitaev` transpiler pass default `recursion_degree` changed from 3 to 5 (verified in solovay_kitaev_synthesis.py at both tags); the new `depth=12` keyword was added. Also, since 2.2 new basic-approximation files are written in a new binary format (legacy `.npy` still loadable) and 2.4 changed the format again so files saved with <=2.3 are incompatible with >=2.4.",
 [RN+"2.1/sk-rust-cfd5b85115e7e858.yaml",RN+"2.4/upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml","qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py@1.4.3,2.5.0"],"default_value_change","call",
 [T("qiskit.transpiler.passes.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev","__init__")],
 "To keep old behaviour pass `recursion_degree=3` explicitly. Regenerate stored basic-approximation files with the installed version.",
 filters={"omits":[{"name":"recursion_degree","position":0}]})
# 31 atomic_evolution
add("The `atomic_evolution` argument of ProductFormula (and QDrift, LieTrotter, SuzukiTrotter) has a new function signature in 2.0.0: instead of taking a Pauli operator and time and returning a circuit, the callable takes an existing circuit and appends the evolution (product_formula.py at 2.5.0 has `atomic_evolution` plus `atomic_evolution_sparse_observable`).",
 [RN+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml"],None,"call",
 [T("qiskit.synthesis.ProductFormula","__init__"),T("qiskit.synthesis.QDrift","__init__"),T("qiskit.synthesis.LieTrotter","__init__"),T("qiskit.synthesis.SuzukiTrotter","__init__")],
 "Before: `def evo(pauli, time): qc = QuantumCircuit(...); ...; return qc` -> After: `def evo(circuit, pauli, time): circuit.<append evolution of pauli for time>` (release note describes the new contract; no full code example upstream).",
 "Release note gives no Before/After code; the exact new callable signature (argument order) was not read from source.",
 filters={"keywords":["atomic_evolution"]})
# 32 translation plugin directionality
add("Plugins for the preset-compiler translation stage must now respect gate directionality in the Target (2.0.0): the preset pass managers no longer add the fix-up passes. The implicit `pre_optimization` stage is no longer populated; `generate_pre_op_passmanager` is deprecated.",
 [RN+"2.0/translation-direction-40059e267f77e178.yaml"],None,"subclass",
 [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
 "Append `GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)` to the PassManager returned by a custom translation plugin (release note example).")
# 33 idle_wires
add("Circuit drawers' `idle_wires` default changed from `True` to `\"auto\"` in 2.0.0: if the circuit has a layout, idle wires are hidden. Verified in circuit_visualization.py (`config.get(\"circuit_idle_wires\", True)` at 1.4.3 -> `\"auto\"` at 2.5.0).",
 [RN+"2.0/closes_12361-d3ea2c442a4a74a7.yaml","qiskit/visualization/circuit/circuit_visualization.py@1.4.3,2.5.0"],"default_value_change","call",
 [T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),T("qiskit.circuit.QuantumCircuit","draw")],
 "To keep showing all wires pass `idle_wires=True`.",
 filters={"omits":[{"name":"idle_wires","position":None}]})
# 34 sympify
add("`ParameterExpression.sympify` raises MissingOptionalLibraryError when sympy is not installed; sympy is no longer a required dependency (2.0 / 2.1).",
 [RN+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",RN+"2.1/no-sympy-19687d5ca814042c.yaml"],None,"call",
 [T("qiskit.circuit.ParameterExpression","sympify")],
 "Install `sympy` explicitly in the client environment.")
# 35 mcrx
add("`mcrx`, `mcry`, `mcrz` are no longer exported from `qiskit.circuit.library.standard_gates` and the module `multi_control_rotation_gates.py` was deleted (found by source diff; the removal of re-exports came with the unused-import lint commit 187c81054). `QuantumCircuit.mcrx/mcry/mcrz` methods remain (used by _add_control.py at 2.5.0).",
 ["git diff 1.4.3 2.5.0 -- qiskit/circuit/library/standard_gates/__init__.py","187c81054"],"alias_removal","reference",
 [T("qiskit.circuit.library.standard_gates.mcrx"),T("qiskit.circuit.library.standard_gates.mcry"),T("qiskit.circuit.library.standard_gates.mcrz"),T("qiskit.circuit.library.standard_gates.multi_control_rotation_gates")],
 "Use the QuantumCircuit methods `qc.mcrx(theta, controls, target)`, `qc.mcry`, `qc.mcrz`.",
 "Intent of the removal is not documented in release notes; replacement mapping inferred from the remaining QuantumCircuit methods in source.")
# 36 SolovayKitaev legacy: skip. env
add("Environment: Python >= 3.10 required (3.9 dropped in 2.3.0; requires-python '>=3.10' at 2.5.0 vs '>=3.9' at 1.4.3); NumPy >= 2.0 and SciPy >= 1.14 (2.5.0 requirements.txt vs numpy>=1.17,<3 / scipy>=1.5); 64-bit platform only (2.0); glibc >= 2.28 on Linux wheels (2.4); sympy, symengine and python-dateutil are no longer installed as dependencies (2.0/2.1) - symengine only needed for loading QPY formats 10-12, sympy only for sympify/visualization/TemplateOptimization.",
 [RN+"2.3/drop-python3.9-6aedf82b4aa9ad54.yaml",RN+"2.5/bump-numpy-1d0810023b17c90c.yaml",RN+"2.0/64-bit-only-4132f330ec7804b3.yaml",RN+"2.1/no-sympy-19687d5ca814042c.yaml",RN+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",RN+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml","pyproject.toml, requirements.txt @1.4.3,2.5.0"],None,"environment",None,
 "Upgrade the interpreter to >= 3.10 and NumPy to >= 2.0; add `sympy`, `symengine` (QPY<=12) or `python-dateutil` explicitly if the client uses them directly.")
for b in bcs: assert b["RequireInfo"] or not b["RequireInfoFlag"]
json.dump({"breaking_changes":bcs},open("../bc_final_list.json","w"),indent=2)
print(len(bcs))
