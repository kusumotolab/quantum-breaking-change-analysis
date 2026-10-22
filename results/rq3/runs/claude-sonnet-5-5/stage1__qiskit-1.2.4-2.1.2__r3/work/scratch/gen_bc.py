import json, sys
N = "releasenotes/notes/"
bcs = []

def T(fqn, member=None, uncertain=False):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(uncertain)
    return d

def refs(*names, mods=()):
    out = []
    for m in mods:
        for n in names:
            out.append(T(f"{m}.{n}"))
    return out

def add(desc, ref, bc_type, typ, targets, adapt, flag=False, info="", filt=None, module=None):
    co = {"type": typ}
    if targets is not None:
        co["targets"] = targets
    if filt:
        co["argFilters"] = filt
    if module:
        co["moduleName"] = module
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfo": info if flag else "", "RequireInfoFlag": flag} if not (flag is False and info) else None)
    if flag is False:
        bcs[-1]["RequireInfo"] = ""

SRC = "Verified with git show/ls-tree between tags 1.2.4 and 2.1.2 in the library clone."

# 0 pulse package
add("Qiskit 2.0 removed the whole Qiskit Pulse package: `qiskit/pulse` is absent at 2.1.2 (present at 1.2.4), including pulse drawing (`qiskit.visualization.pulse_v2`, `qiskit.visualization.pulse_drawer`/`pulse_drawer_v2`, no longer bound in `qiskit/visualization/__init__.py`). Any import or use of `qiskit.pulse` (Schedule, ScheduleBlock, channels, builder, InstructionScheduleMap, ...) fails. " + SRC,
    [N+"2.0/remove-pulse-eb43f66499092489.yaml [upgrade]", "git ls-tree 1.2.4:qiskit/pulse vs 2.1.2:qiskit/pulse"],
    None, "reference",
    [T("qiskit.pulse"), T("qiskit.visualization.pulse_v2"), T("qiskit.visualization.pulse_drawer"), T("qiskit.visualization.pulse_drawer_v2")],
    "No replacement exists in Qiskit 2.x. The release note states pulse-level access is only available in Qiskit < 2.0 (migration to Qiskit Dynamics is on hold). Remove the pulse usage or keep the client on Qiskit 1.x.",
    True, "Upstream gives no migration path for pulse code; the fix depends on how the client used qiskit.pulse.")

# 1 schedule/sequence/scheduler
add("`qiskit.compiler.schedule`, `qiskit.compiler.sequence` (also re-exported as `qiskit.schedule` / `qiskit.sequence`) and the `qiskit.scheduler` package (`sequence`, `schedule_circuit`, `ScheduleConfig`) were removed in 2.0. Files `qiskit/compiler/scheduler.py`, `sequencer.py` and the `qiskit/scheduler` directory are absent at 2.1.2; `qiskit/__init__.py` at 2.1.2 imports only `transpile` from `qiskit.compiler`. " + SRC,
    [N+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml [upgrade]", N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade]"],
    "method_removal", "reference",
    [T("qiskit.schedule"), T("qiskit.sequence"), T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence"), T("qiskit.compiler.scheduler"), T("qiskit.compiler.sequencer"), T("qiskit.scheduler")],
    "No replacement; they relied on translating circuits to pulse schedules, which no longer exists.",
    True, "Upstream proposes no alternative.")

# 2 calibrations
qc = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
dag = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
tg = []
for c in qc:
    tg += [T(c, "calibrations"), T(c, "has_calibration_for", True), T(c, "add_calibration", True)]
for c in dag:
    tg += [T(c, "calibrations"), T(c, "has_calibration_for", True), T(c, "add_calibration", True)]
for c in ["qiskit.dagcircuit.DAGDependency", "qiskit.dagcircuit.dagdependency.DAGDependency"]:
    tg += [T(c, "calibrations")]
for c in ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]:
    tg += [T(c, m, u) for m, u in [("has_calibration", False), ("get_calibration", False), ("instruction_schedule_map", True), ("update_from_instruction_schedule_map", True), ("target_to_backend_properties", True)]]
for c in ["qiskit.providers.BackendV2", "qiskit.providers.backend.BackendV2"]:
    tg += [T(c, m, True) for m in ["instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"]]
for c in ["qiskit.transpiler.InstructionProperties", "qiskit.transpiler.target.InstructionProperties"]:
    tg += [T(c, "calibration")]
add("As part of the Pulse removal, calibration support was removed: `QuantumCircuit.calibrations` / `has_calibration_for` / `add_calibration`; `DAGCircuit.calibrations` / `has_calibration_for` / `add_calibration`; `DAGDependency.calibrations`; `Target.has_calibration` / `get_calibration` / `instruction_schedule_map` / `update_from_instruction_schedule_map` / `target_to_backend_properties`; `BackendV2.instruction_schedule_map`, `drive_channel`, `measure_channel`, `acquire_channel`, `control_channel`; `InstructionProperties.calibration` (constructor argument and property). Each member is absent from qiskit/circuit/quantumcircuit.py, qiskit/dagcircuit (python and rust), qiskit/transpiler/target.py and qiskit/providers/backend.py at 2.1.2 and present at 1.2.4. " + SRC,
    [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade]", N+"2.0/remove-pulse-eb43f66499092489.yaml [upgrade]"],
    "field_removal", "reference", tg,
    "No replacement; calibrations/pulse gates are gone. Per the release notes, durations and errors belong in the Target (`Target.add_instruction`, `InstructionProperties(duration=..., error=...)`).",
    True, "No upstream migration for calibration contents; depends on client usage. Member targets on untraced receivers are low-confidence.")

# 3 BackendV1 and models
bk = []
for n in ["BackendV1", "BackendV2Converter", "convert_to_target"]:
    bk.append(T(f"qiskit.providers.{n}"))
bk += [T("qiskit.providers.backend.BackendV1"), T("qiskit.providers.backend_compat"), T("qiskit.providers.models"),
       T("qiskit.providers.exceptions.BackendPropertyError"), T("qiskit.providers.exceptions.BackendConfigurationError"),
       T("qiskit.providers.BackendPropertyError"), T("qiskit.providers.BackendConfigurationError"),
       T("qiskit.providers.fake_provider.utils.backend_converter"), T("qiskit.providers.fake_provider.utils.json_decoder")]
add("`BackendV1` and the V1 ecosystem were removed in 2.0: `qiskit.providers.BackendV1`, `BackendV2Converter` and `convert_to_target` (module `qiskit/providers/backend_compat.py` deleted), the whole `qiskit.providers.models` package (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, Command, Nduv, JobStatus, ...), the exceptions `BackendPropertyError` / `BackendConfigurationError`, and the fake-provider converter utils. `BackendSamplerV2`, `BackendEstimatorV2`, `transpile`, `generate_preset_pass_manager`, `PassManagerConfig.from_backend`, `plot_gate_map`, `plot_error_map`, `plot_circuit_layout` no longer accept BackendV1 objects. " + SRC,
    [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade]", N+"1.2/backendv1-d0d0642ed38fed3c.yaml [deprecations]"],
    "class_removal", "reference", bk,
    "Port backends to `qiskit.providers.BackendV2` (guide https://qisk.it/backendV1-to-V2, cited in the 1.2 deprecation note), or build a `Target` directly; use primitives for execution. `qiskit.providers.models.JobStatus` -> `qiskit.providers.JobStatus`.",
    True, "The release note gives no one-to-one replacement for each removed model class; the fix depends on how the client used BackendConfiguration/BackendProperties (read from backend.target / BackendV2 attributes).")

# 4 Provider
add("The abstract base classes `Provider` and `ProviderV1` were removed (`qiskit/providers/provider.py` deleted; no longer imported in `qiskit/providers/__init__.py`). Subclassing them or importing them fails. " + SRC,
    [N+"2.0/remove_provider_abc-87b611c223311a40.yaml [upgrade]"], "class_removal", "reference",
    [T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1"), T("qiskit.providers.provider")],
    "Remove `ProviderV1`/`Provider` as base class of the provider implementation; optionally add a `get_backend(self, name=None, **kwargs)` method that calls `self.backends(name, **kwargs)` and raises `QiskitBackendNotFoundError` if zero or more than one match (example given in the release note).")

# 5 fake V1 backends
fk = [T(f"qiskit.providers.fake_provider.{n}") for n in ["FakeBackend", "FakePulseBackend", "FakeQasmBackend", "Fake1Q", "FakeOpenPulse2Q", "FakeOpenPulse3Q", "Fake5QV1", "Fake20QV1", "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1"]]
fk += [T(f"qiskit.providers.fake_provider.{m}") for m in ["fake_backend", "fake_qasm_backend", "fake_pulse_backend", "fake_openpulse_2q", "fake_openpulse_3q", "fake_1q", "backends_v1"]]
add("All BackendV1-based fake backends were removed from `qiskit.providers.fake_provider`: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. At 2.1.2 `qiskit/providers/fake_provider/__init__.py` only exports `GenericBackendV2`. " + SRC,
    [N+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml [upgrade]"], "class_removal", "reference", fk,
    "Use `qiskit.providers.fake_provider.GenericBackendV2(num_qubits=..., coupling_map=..., basis_gates=...)` as the BackendV2 replacement named by the release note; it is a different (generic, not device-specific) backend, so device-specific fakes need `qiskit-ibm-runtime` fake backends.",
    True, "The release note names GenericBackendV2 only as the in-repo test replacement; device-specific replacements are not documented in this repository.")

# 6 assemble
asm = [T("qiskit.assemble"), T("qiskit.compiler.assemble"), T("qiskit.compiler.assembler"), T("qiskit.assembler"),
       T("qiskit.circuit.Instruction", "assemble", True), T("qiskit.circuit.instruction.Instruction", "assemble", True)]
add("`assemble` and the `qiskit.assembler` package were removed: `qiskit.compiler.assemble` (also `qiskit.assemble`), `qiskit.assembler.assemble_circuits`, `assemble_schedules`, `disassemble`, `RunConfig`, and `Instruction.assemble`. `qiskit/compiler/assembler.py` and `qiskit/assembler/` are absent at 2.1.2. " + SRC,
    [N+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml [upgrade]", N+"1.2/ (assemble deprecation note, tag: deprecations)"],
    "method_removal", "reference", asm,
    "Pass circuits directly to `transpile` and the primitives / `backend.run`; for parameter binding use `QuantumCircuit.assign_parameters` (named in the 1.2 deprecation note). No replacement for building a Qobj.",
    True, "Upstream says Qobj generation is no longer needed; no one-to-one replacement.")

# 7 qobj
qb = [T("qiskit.qobj")]
add("The `qiskit.qobj` package was removed (QasmQobj, PulseQobj, QobjHeader, QobjExperimentHeader, QasmQobjInstruction, ..., PulseLibraryItem, GateCalibration, ...). `MeasLevel` and `MeasReturnType` moved from `qiskit.qobj.utils` to `qiskit.result` (`qiskit/result/models.py`; `class MeasLevel` confirmed at 2.1.2). `Result.__init__` no longer takes positional arguments and `qobj_id` is no longer a named parameter (signature at 2.1.2: `(self, *, backend_name=None, backend_version=None, job_id=None, success=None, results=None, ...)`; at 1.2.4 `(backend_name, backend_version, qobj_id, job_id, success, results, ...)`). " + SRC,
    [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade]", "git show 1.2.4:qiskit/result/result.py; git show 2.1.2:qiskit/result/result.py"],
    "class_removal", "reference", qb + [T("qiskit.qobj.utils")],
    "`from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> `from qiskit.result import MeasLevel, MeasReturnType`. Qobj classes have no replacement (use QPY or OpenQASM per the 1.2 deprecation note).",
    True, "Only MeasLevel/MeasReturnType have a documented new import path; Qobj classes have no replacement.")
add("`qiskit.result.Result` constructor: positional arguments are disabled (keyword-only) and the `qobj_id` parameter was removed (a `qobj_id=` kwarg now lands in metadata). Confirmed from the `__init__` signatures at both tags.",
    [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade]"], "required_param_removal", "call",
    [T("qiskit.result.Result", "__init__"), T("qiskit.result.result.Result", "__init__")],
    "Before: `Result(\"name\", \"1.0\", \"qobj-id\", \"job\", True, results)`; After: `Result(backend_name=\"name\", backend_version=\"1.0\", job_id=\"job\", success=True, results=results)` (keyword form stated in the release note).")

# 8 mitigation
add("The `qiskit.result.mitigation` module was removed, with `LocalReadoutMitigator`, `CorrelatedReadoutMitigator`, `BaseReadoutMitigator` and utils (`qiskit/result/mitigation` absent at 2.1.2; the mitigator classes were exported from `qiskit.result` at 1.2.4). " + SRC,
    [N+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml [upgrade]"], "class_removal", "reference",
    [T("qiskit.result.mitigation")] + [T(f"qiskit.result.{n}") for n in ["LocalReadoutMitigator", "CorrelatedReadoutMitigator", "BaseReadoutMitigator"]],
    "No alternative in Qiskit; the release note points to the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).",
    True, "No in-Qiskit replacement; mthree is a different API and the client-specific mapping is not documented here.")

# 9 primitives V1
pv = []
for n in ["Estimator", "Sampler", "BackendEstimator", "BackendSampler", "BaseEstimator", "BaseSampler"]:
    pv.append(T(f"qiskit.primitives.{n}"))
pv += [T("qiskit.primitives.base.BaseEstimator"), T("qiskit.primitives.base.BaseSampler"),
       T("qiskit.primitives.base.base_estimator.BaseEstimator"), T("qiskit.primitives.base.base_sampler.BaseSampler"),
       T("qiskit.primitives.estimator"), T("qiskit.primitives.sampler"), T("qiskit.primitives.backend_estimator"), T("qiskit.primitives.backend_sampler"),
       T("qiskit.primitives.base.base_primitive"), T("qiskit.primitives.base.estimator_result"), T("qiskit.primitives.base.sampler_result"), T("qiskit.primitives.base.base_result"), T("qiskit.primitives.base.validation")]
add("Primitives V1 implementations and unversioned aliases were removed: `qiskit.primitives.Estimator`, `Sampler`, `BackendEstimator`, `BackendSampler`, `BaseEstimator`, `BaseSampler` (`estimator.py`, `sampler.py`, `backend_estimator.py`, `backend_sampler.py` deleted; `qiskit/primitives/base/__init__.py` exports only the explicitly versioned `BaseEstimatorV1/V2`, `BaseSamplerV1/V2`). Internal V1 modules were renamed with `_v1` suffix (`base_primitive` -> `base_primitive_v1`, `estimator_result` -> `estimator_result_v1`, `sampler_result` -> `sampler_result_v1`, `base_result` -> `base_result_v1`, `validation` -> `validation_v1`); `EstimatorResult`/`SamplerResult` stay exported from `qiskit.primitives`. " + SRC,
    [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml [upgrade]", "git diff --name-status -M60 1.2.4 2.1.2 -- qiskit/primitives"],
    "class_removal", "reference", pv,
    "Estimator -> `StatevectorEstimator`, Sampler -> `StatevectorSampler`, BackendEstimator -> `BackendEstimatorV2`, BackendSampler -> `BackendSamplerV2`, BaseEstimator -> `BaseEstimatorV1` (or `BaseEstimatorV2`), BaseSampler -> `BaseSamplerV1` (or `BaseSamplerV2`). The V2 primitives use a different `run`/PUB interface (`estimator.run([(circuit, observable, params)])`, result `[0].data.evs`), so call sites need rewriting, not just renaming.",
    False)
add("Utility functions only used by the V1 primitives were removed from `qiskit.primitives.utils`: `init_circuit`, `init_observable`, `final_measurement_mapping` (no `def` at 2.1.2; defined at 1.2.4). " + SRC,
    [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml [upgrade]"], "method_removal", "reference",
    [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"), T("qiskit.primitives.utils.final_measurement_mapping")],
    "`init_circuit(state)` -> `QuantumCircuit.initialize(state)`; `init_observable(obs)` -> `SparsePauliOp(obs)`; `final_measurement_mapping` -> use `QuantumCircuit.layout` with `SparsePauliOp.apply_layout`, or `mthree.utils.final_measurement_mapping` (all from the release note).")

# 10 Instruction condition etc
ins = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.Gate", "qiskit.circuit.gate.Gate"]
tg = []
for c in ins:
    tg += [T(c, "c_if", True), T(c, "condition_bits", True), T(c, "condition"), T(c, "duration"), T(c, "unit")]
for c in ["qiskit.circuit.InstructionSet", "qiskit.circuit.instructionset.InstructionSet"]:
    tg += [T(c, "c_if", True)]
add("`Instruction.c_if`, `Instruction.condition`, `Instruction.condition_bits`, `InstructionSet.c_if`, `Instruction.duration` and `Instruction.unit` (including the `duration`/`unit` constructor arguments) were removed in 2.0 (absent from qiskit/circuit/instruction.py and instructionset.py at 2.1.2). Classical conditions are expressed with `IfElseOp`. `Delay.duration`/`Delay.unit` and `QuantumCircuit.duration`/`unit` are separate and unchanged. The `propagate_condition` argument of `DAGCircuit.substitute_node(_with_dag)` remains in the signature but is ignored and deprecated. " + SRC,
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade]"], "field_removal", "reference", tg,
    "Before: `qc.x(0).c_if(clbit_or_creg, 1)`; After: `with qc.if_test((clbit_or_creg, 1)): qc.x(0)` (release note example). For durations use the backend `Target` (`InstructionProperties.duration`, seconds) or `QuantumCircuit.estimate_duration(target)`.",
    False)
add("The transpiler pass `ConvertConditionsToIfOps` was removed (`qiskit/transpiler/passes/utils/convert_conditions_to_if_ops.py` deleted) because `Instruction.condition` no longer exists. " + SRC,
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade]"], "class_removal", "reference",
    [T("qiskit.transpiler.passes.ConvertConditionsToIfOps"), T("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"), T("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops")],
    "Use `IfElseOp` / `QuantumCircuit.if_test` directly instead of conditions.")
add("Internal helper methods of `QuantumCircuit` were removed: `cast`, `cls_instances`, `cls_prefix`, `cbit_argument_conversion`, `qbit_argument_conversion` (absent at 2.1.2). " + SRC,
    [N+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml [upgrade]"], "method_removal", "reference",
    [T(c, m, True) for c in qc for m in ["cast", "cls_instances", "cls_prefix", "cbit_argument_conversion", "qbit_argument_conversion"]],
    "No replacement is provided (internal helpers).", True, "Upstream provides no replacement.")

# transpile args
add("`transpile` and `generate_preset_pass_manager` lost the parameters `inst_map`, `backend_properties`, `instruction_durations` and `timing_constraints` (signatures compared at both tags). Positions shift: at 1.2.4 `transpile(circuits, backend, basis_gates, inst_map, coupling_map, backend_properties, initial_layout, ...)`, at 2.1.2 `transpile(circuits, backend, basis_gates, coupling_map, initial_layout, ...)`, so positional calls beyond `basis_gates` change meaning. Custom (non-standard) gates passed via `basis_gates` now raise ValueError, and passing `coupling_map`/`basis_gates` together with `backend` emits a UserWarning. `transpile` also gained `qubits_initially_zero=True`. " + SRC,
    [N+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml [upgrade]", N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml [upgrade]", N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade]"],
    "optional_param_removal", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"),
     T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
     T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager")],
    "Build a Target instead: `Target.from_configuration(basis_gates=[...], num_qubits=n, coupling_map=cm, instruction_durations=..., timing_constraints=..., custom_name_mapping={...})` and pass `target=` (release note examples). Drop `inst_map` and `backend_properties` entirely.",
    False)
add("Removed pulse/properties arguments of other transpiler entry points: `Target.from_configuration` lost `inst_map` and `backend_properties` (signature at 2.1.2: `basis_gates, num_qubits, coupling_map, instruction_durations, concurrent_measurements, dt, timing_constraints, custom_name_mapping`); `PassManagerConfig.__init__` lost `inst_map` and `backend_properties` (`instruction_durations`/`timing_constraints` remain); `generate_routing_passmanager` lost `backend_properties` and `generate_translation_passmanager` lost `backend_props` (both confirmed in preset_passmanagers/common.py). Positional calls shift. " + SRC,
    [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml [upgrade]", N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade]"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.Target", "from_configuration"), T("qiskit.transpiler.target.Target", "from_configuration"),
     T("qiskit.transpiler.PassManagerConfig", "__init__"), T("qiskit.transpiler.passmanager_config.PassManagerConfig", "__init__"),
     T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager"), T("qiskit.transpiler.preset_passmanagers.generate_translation_passmanager"),
     T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"), T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")],
    "Remove the argument; supply per-instruction durations and errors through `Target.add_instruction(...)` / `InstructionProperties` and pass the Target (release note).",
    False)
add("Pass constructors dropped backend-properties arguments in favour of `target`: `DenseLayout(coupling_map, backend_prop, target)` -> `(coupling_map, target)`; `VF2Layout` lost `properties`; `VF2PostLayout(target, coupling_map, properties, seed, ...)` -> `(target, seed, call_limit, time_limit, strict_direction, max_trials)` (lost `coupling_map` and `properties`); `UnitarySynthesis` lost `backend_props`. Positional use shifts later arguments. " + SRC,
    [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml [upgrade]"], "optional_param_removal", "call",
    [T(f"qiskit.transpiler.passes.{n}", "__init__") for n in ["DenseLayout", "VF2Layout", "VF2PostLayout", "UnitarySynthesis"]] +
    [T(f"qiskit.transpiler.passes.{m}.{n}", "__init__") for m, n in [("layout", "DenseLayout"), ("layout", "VF2Layout"), ("layout", "VF2PostLayout"), ("synthesis", "UnitarySynthesis")]],
    "Pass `target=Target(...)` (carrying coupling map and instruction properties) instead of `backend_prop`/`properties`/`backend_props`; for VF2PostLayout the coupling map comes from the target.")

# default opt level
add("Default change: `transpile` without `optimization_level` now uses level 2 instead of 1 (`config.get(\"transpile_optimization_level\", 1)` at 1.2.4 became `..., 2)` at 2.1.2 in qiskit/compiler/transpiler.py; user-config key unchanged). Level 2 does not implicitly use a trivial layout, so qubit mapping/outputs can change. In the old signature `optimization_level` is positional index 16 (circuits counted as 0). " + SRC,
    [N+"1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml", "git diff 1.2.4 2.1.2 -- qiskit/compiler/transpiler.py"],
    "default_value_change", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile")],
    "To keep the old behaviour pass `optimization_level=1` (and for a trivial layout also `layout_method=\"trivial\"` or `initial_layout`), or set `transpile_optimization_level = 1` in the user config file (release note).",
    False, filt={"omits": [{"name": "optimization_level", "position": 16}]})
add("Default change: `generate_routing_passmanager(..., seed_transpiler=None)` became `seed_transpiler=-1` (signature compared at both tags; old position 5 after `backend_properties` at 4). It only affects VF2PostLayout randomisation. " + SRC,
    [N+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml [upgrade]"], "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager"), T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    "Pass `seed_transpiler=None` explicitly to restore the previous behaviour (release note).",
    False, filt={"omits": [{"name": "seed_transpiler", "position": 5}]})
add("`SolovayKitaev` transpiler pass default `recursion_degree` changed from 3 (1.2.4 `recursion_degree: int = 3`) to 5 (2.1.2 `recursion_degree: int = 5`); output circuits are longer/more accurate. The release note also reports new defaults `depth=12`, `reps=5` and a new binary format for basic approximations (legacy .npy still loads). " + SRC,
    [N+"2.1/sk-rust-cfd5b85115e7e858.yaml [upgrade]", "git diff 1.2.4 2.1.2 -- qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],
    "default_value_change", "call",
    [T("qiskit.transpiler.passes.SolovayKitaev", "__init__"), T("qiskit.transpiler.passes.synthesis.SolovayKitaev", "__init__"),
     T("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev", "__init__")],
    "Pass `recursion_degree=3` to keep the previous default.",
    False, filt={"omits": [{"name": "recursion_degree", "position": 0}]})

# StochasticSwap
add("`StochasticSwap` and the built-in routing plugin `\"stochastic\"` were removed (`qiskit/transpiler/passes/routing/stochastic_swap.py` deleted; `StochasticSwapPassManager` replaced). Calls such as `transpile(..., routing_method=\"stochastic\")` now fail. " + SRC,
    [N+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml [upgrade]"], "class_removal", "reference",
    [T("qiskit.transpiler.passes.StochasticSwap"), T("qiskit.transpiler.passes.routing.StochasticSwap"), T("qiskit.transpiler.passes.routing.stochastic_swap")],
    "Before: `transpile(qc, routing_method=\"stochastic\", layout_method=\"dense\", ...)`; After: `routing_method=\"sabre\"` (release note keeps `layout_method=\"dense\"`). For a pass manager: `PassManager(StochasticSwap(coupling, 20, 13))` -> `PassManager(SabreSwap(backend.target, \"basic\"))` (from the 1.3 deprecation note). The string value \"stochastic\" is not locatable by the AST patterns.",
    False)

# transpiler passes removed
add("`CXCancellation` was removed (`qiskit/transpiler/passes/optimization/cx_cancellation.py` deleted). " + SRC,
    [N+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml [upgrade]"], "class_removal", "reference",
    [T("qiskit.transpiler.passes.CXCancellation"), T("qiskit.transpiler.passes.optimization.CXCancellation"), T("qiskit.transpiler.passes.optimization.cx_cancellation")],
    "`CXCancellation()` -> `InverseCancellation([CXGate()])` (fully equivalent per release note).")
add("The legacy scheduling passes `ASAPSchedule`, `ALAPSchedule`, `DynamicalDecoupling` and `AlignMeasures` were removed (alap.py, asap.py, base_scheduler.py, dynamical_decoupling.py, alignments/align_measures.py deleted; `qiskit/transpiler/passes/scheduling/__init__.py` no longer imports them). " + SRC,
    [N+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml [upgrade]", N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade]"], "class_removal", "reference",
    [T(f"qiskit.transpiler.passes.{n}") for n in ["ASAPSchedule", "ALAPSchedule", "DynamicalDecoupling", "AlignMeasures"]] +
    [T(f"qiskit.transpiler.passes.scheduling.{n}") for n in ["ASAPSchedule", "ALAPSchedule", "DynamicalDecoupling", "AlignMeasures", "base_scheduler", "asap", "alap", "dynamical_decoupling"]] +
    [T("qiskit.transpiler.passes.scheduling.alignments.AlignMeasures"), T("qiskit.transpiler.passes.scheduling.alignments.align_measures")],
    "ASAPSchedule -> `ASAPScheduleAnalysis` (+ `PadDelay`), ALAPSchedule -> `ALAPScheduleAnalysis` (+ `PadDelay`), DynamicalDecoupling -> `PadDynamicalDecoupling`, AlignMeasures -> `ConstrainedReschedule`. The Analysis passes only compute node start times; they must be followed by a padding pass (PadDelay/PadDynamicalDecoupling) to insert delays, and the padding passes now need `target=` or `durations=`.",
    False)
add("Pulse/calibration transpiler passes were removed: `PulseGates`, `ValidatePulseGates`, `RXCalibrationBuilder`, `RZXCalibrationBuilder`, `RZXCalibrationBuilderNoEcho`, `EchoRZXWeylDecomposition`, `NormalizeRXAngle`, and the function `rzx_templates` (`qiskit/transpiler/passes/calibration/` and the echo/normalize optimization modules are absent at 2.1.2). " + SRC,
    [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade]"], "class_removal", "reference",
    [T(f"qiskit.transpiler.passes.{n}") for n in ["PulseGates", "ValidatePulseGates", "RXCalibrationBuilder", "RZXCalibrationBuilder", "RZXCalibrationBuilderNoEcho", "EchoRZXWeylDecomposition", "NormalizeRXAngle", "rzx_templates"]] +
    [T("qiskit.transpiler.passes.calibration"), T("qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition"), T("qiskit.transpiler.passes.optimization.NormalizeRXAngle"),
     T("qiskit.transpiler.passes.scheduling.ValidatePulseGates"), T("qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates")],
    "No replacement; part of the Pulse removal.", True, "Upstream gives no replacement for these pulse passes.")
add("`PadDelay` and `PadDynamicalDecoupling` need either `target` or `durations` at construction now (`BasePadding.__init__(self, target=None, durations=None)` at 2.1.2; `get_duration` returns None without either). Previously durations came from the removed `Instruction.duration`. The timeline drawer (`qiskit.visualization.timeline_drawer` / `timeline.draw`) now requires `target=` (raises when `target is None`). " + SRC,
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade]", "git show 2.1.2:qiskit/visualization/timeline/interface.py (line 379)"], None, "call",
    [T("qiskit.transpiler.passes.PadDelay", "__init__"), T("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__"),
     T("qiskit.transpiler.passes.scheduling.PadDelay", "__init__"), T("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling", "__init__")],
    "Before: `PadDelay()`; After: `PadDelay(target=backend.target)` (or `durations=InstructionDurations(...)`). `PadDynamicalDecoupling(durations, dd_sequence, ...)` keeps its signature but needs `target` or `durations`.",
    False)
add("`timeline_drawer` / `qiskit.visualization.timeline.draw` now require the `target` argument (new keyword after `filename`, index 12; `ValueError`-style error when None, interface.py:379 at 2.1.2). " + SRC,
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade]"], "required_param_addition", "call",
    [T("qiskit.visualization.timeline_drawer"), T("qiskit.visualization.timeline.draw"), T("qiskit.visualization.timeline.interface.draw")],
    "Before: `timeline_drawer(circuit)`; After: `timeline_drawer(circuit, target=backend.target)`.",
    False, filt={"omits": [{"name": "target", "position": 12}]})

# classical function / boolean expression
add("`qiskit.circuit.classicalfunction` (`classical_function`, `ClassicalFunction`, `BooleanExpression`, `ClassicalElement`) was removed; the module needed tweedledum. `BooleanExpression` now lives in `qiskit.synthesis.boolean.boolean_expression` at 2.1.2 (confirmed `class BooleanExpression` there; not present at 1.2.4 under that path). " + SRC,
    [N+"2.0/remove_classical_function-7d9057bc5c77d268.yaml [upgrade]", N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml [upgrade]"],
    "class_removal", "reference",
    [T("qiskit.circuit.classicalfunction"), T("qiskit.circuit.classical_function")],
    "Use `PhaseOracleGate` / `BitFlipOracleGate` (from `qiskit.circuit.library`) to build circuits from boolean expressions (release note). Replacement signatures were not compared in detail.",
    True, "Replacement classes are named by upstream but argument-level mapping from `classical_function`/`ClassicalFunction` is not given.")
add("`PhaseOracle.__init__` was simplified: the `synthesizer` parameter was removed and `expression` must now be a `str` (signature `(expression, var_order=None)` at 2.1.2 vs `(expression, synthesizer=None, var_order=None)` at 1.2.4); the class no longer relies on tweedledum. " + SRC,
    [N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml [upgrade]"], "optional_param_removal", "call",
    [T("qiskit.circuit.library.PhaseOracle", "__init__"), T("qiskit.circuit.library.phase_oracle.PhaseOracle", "__init__")],
    "Pass only the expression string and optionally `var_order` (positional `var_order` was second-to-last: `PhaseOracle(expr, var_order=[...])`).")

# deprecation utils
add("`qiskit.utils.deprecate_function` and `deprecate_arguments` were removed (only `deprecate_func` and `deprecate_arg` remain in qiskit/utils/deprecation.py; also dropped from `qiskit/utils/__init__.py`). " + SRC,
    [N+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml [upgrade]"], "method_removal", "reference",
    [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments"), T("qiskit.utils.deprecation.deprecate_function"), T("qiskit.utils.deprecation.deprecate_arguments")],
    "`@deprecate_function` -> `@deprecate_func`; `@deprecate_arguments` -> `@deprecate_arg` (release note; the decorators' parameter names differ, so check each call).")
add("The internal module `qiskit.circuit.add_control` (function `add_control`) was removed (`qiskit/circuit/add_control.py` deleted; a private `_add_control.py` exists). " + SRC,
    [N+"2.0/private-add_control-2367872c0f7136c4.yaml [upgrade]"], "method_removal", "reference",
    [T("qiskit.circuit.add_control")],
    "Before: `add_control(SomeGate(...), num_ctrl_qubits, ...)`; After: `SomeGate(...).control(num_ctrl_qubits, ...)` (release note).")

# DAG
dn = []
for n in ["DAGNode", "DAGOpNode", "DAGInNode", "DAGOutNode"]:
    dn += [T(f"qiskit.dagcircuit.{n}", "sort_key"), T(f"qiskit.dagcircuit.dagnode.{n}", "sort_key")]
add("`DAGNode.sort_key` was removed (no `sort_key` in crates/circuit/src/dag_node.rs at 2.1.2; present at 1.2.4). " + SRC,
    [N+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml [upgrade]"], "field_removal", "reference", dn,
    "Reproduce it: `str(node.wire)` for DAGInNode/DAGOutNode, otherwise `\",\".join(f\"{dag.find_bit(q).index:04d}\" for q in itertools.chain(node.qargs, node.cargs))` (release note).")
add("The `dag` keyword of `DAGNode`, `DAGOpNode`, `DAGInNode`, `DAGOutNode` constructors was removed (`signature = (op, qargs=None, cargs=None, *, dag=None)` at 1.2.4, `(op, qargs=None, cargs=None)` at 2.1.2). " + SRC,
    [N+"2.0/removal_13022-13f237b337e3d5fb.yaml [upgrade]"], "optional_param_removal", "call",
    [T(f"qiskit.dagcircuit.{n}", "__init__") for n in ["DAGNode", "DAGOpNode", "DAGInNode", "DAGOutNode"]],
    "Drop the `dag=` argument; it was unused since 1.3.", False)
add("`DAGCircuit.control_flow_op_nodes()` now always returns a list (empty list) instead of `None` when there are no control-flow nodes (rust impl returns `vec![]` at 2.1.2). Code testing `is None` breaks. " + SRC,
    [N+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml [upgrade]"], None, "call",
    [T("qiskit.dagcircuit.DAGCircuit", "control_flow_op_nodes", True), T("qiskit.dagcircuit.dagcircuit.DAGCircuit", "control_flow_op_nodes", True)],
    "Before: `if dag.control_flow_op_nodes() is None:`; After: `if not dag.control_flow_op_nodes():` (release note).")

# basic simulator
add("`BasicSimulator.configuration()` and `BasicSimulator.run_experiment()` were removed (absent from basic_simulator.py at 2.1.2); the simulator can no longer simulate classical control flow based on `c_if`. " + SRC,
    [N+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml [upgrade]"], "method_removal", "reference",
    [T("qiskit.providers.basic_provider.BasicSimulator", "configuration", True), T("qiskit.providers.basic_provider.BasicSimulator", "run_experiment", True),
     T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "configuration", True), T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "run_experiment", True)],
    "Read configuration from the backend itself or `backend.target` (e.g. `backend.name`, `backend.num_qubits`, `backend.target.operation_names`, `backend.target.build_coupling_map()`), per the 1.3 deprecation note table. `run_experiment` has no replacement.",
    False)
add("`GenericBackendV2.__init__` lost the pulse options `calibrate_instructions` and `pulse_channels` and gained `dt` (keyword-only signature at 2.1.2: `num_qubits, basis_gates, *, coupling_map, control_flow, dtm, dt, seed, noise_info`; 1.2.4 had `calibrate_instructions` and `pulse_channels`). " + SRC,
    [N+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml [upgrade]"], "optional_param_removal", "call",
    [T("qiskit.providers.fake_provider.GenericBackendV2", "__init__"), T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", "__init__")],
    "Remove `calibrate_instructions=` and `pulse_channels=` from the call.", False)

# misc behaviours
add("`QuantumCircuit.measure_active()` now names the classical register it creates `meas` instead of `measure` (qiskit/quantumcircuit.py: `_create_creg(..., \"measure\")` at 1.2.4 vs `\"meas\"` at 2.1.2). Code or counts keyed on the register name changes. " + SRC,
    [N+"2.0/closes_12345-2356fd2d919e3f4a.yaml [upgrade]"], None, "call",
    [T(c, "measure_active", True) for c in qc],
    "Look up the register as `meas`, e.g. counts keys/`qc.cregs[...]` names.")
add("`idle_wires` default for the circuit drawers changed from `True` to `\"auto\"` (`circuit_drawer`, `QuantumCircuit.draw`; `config.get(\"circuit_idle_wires\", True)` -> `\"auto\"` in circuit_visualization.py): circuits with a `.layout` (e.g. transpiled) now hide idle wires. In the old signatures `idle_wires` is positional index 10 for `circuit_drawer` and 9 for `QuantumCircuit.draw` (self excluded). " + SRC,
    [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml [upgrade]"], "default_value_change", "call",
    [T("qiskit.visualization.circuit_drawer"), T("qiskit.visualization.circuit.circuit_drawer"), T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "Pass `idle_wires=True` explicitly to keep showing idle wires (release note).", False, filt={"omits": [{"name": "idle_wires", "position": 10}]})
add("Same `idle_wires` default change (`True` -> `\"auto\"`) for the method `QuantumCircuit.draw` (idle_wires is index 9 in the call as written, `self` excluded). " + SRC,
    [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml [upgrade]"], "default_value_change", "call",
    [T(c, "draw") for c in qc], "Pass `idle_wires=True` explicitly to keep showing idle wires.", False,
    filt={"omits": [{"name": "idle_wires", "position": 9}]})
add("QPY changes: `qpy.dump` default `version` moved from `QPY_VERSION = 12` (1.2.4) to 15 (2.1.2); `QPY_COMPATIBILITY_VERSION` rose from 10 to 13 so `dump(version=...)` below 13 is no longer possible; pulse `ScheduleBlock` can no longer be dumped or loaded; `qpy.load` of v10-12 payloads needs `symengine` installed and v<13 needs `sympy` (MissingOptionalLibraryError). Payloads written with default settings are no longer readable by Qiskit < 1.3 (v13) / < 2.1 (v15) readers. " + SRC,
    [N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml [upgrade]", N+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml [upgrade]", N+"2.1/annotation-frameworkd-d9f86b90720359b5.yaml [upgrade]", "git show 1.2.4:qiskit/qpy/common.py; git show 2.1.2:qiskit/qpy/common.py"],
    None, "call", [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump"), T("qiskit.qpy.load"), T("qiskit.qpy.interface.load")],
    "To write for older readers pass `version=` (13 or 14 for Qiskit 1.3/1.4/2.0 readers); `version<13` raises. Install `symengine` to read old v10-12 payloads.",
    False)
add("`ProductFormula` and subclasses (`LieTrotter`, `SuzukiTrotter`, `QDrift`): the `atomic_evolution` callable now has signature `(circuit, pauli_or_sparse_op, time) -> None` appending to an existing circuit (previously `(pauli, time) -> QuantumCircuit`); the 1.x compatibility conversion with a deprecation warning is gone in product_formula.py at 2.1.2. `LieTrotter`/`SuzukiTrotter` no longer wrap each term in a gate definition (`wrap=False` default). " + SRC,
    [N+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml [upgrade]", N+"1.3/product-formula-improvements-1bc40650151cf107.yaml [upgrade]"], None, "call",
    [T(f"qiskit.synthesis.{n}", "__init__") for n in ["ProductFormula", "LieTrotter", "SuzukiTrotter", "QDrift"]] +
    [T(f"qiskit.synthesis.evolution.{n}", "__init__") for n in ["ProductFormula", "LieTrotter", "SuzukiTrotter", "QDrift"]],
    "Rewrite the callable as `def atomic_evolution(circuit, pauli, time): circuit.append(PauliEvolutionGate(...), qubits)` style append (signature from the release note); to keep decomposition depth add `wrap=True` or one more `.decompose()`.",
    True, "The release note describes the new signature but gives no code for converting an existing callable.")

# module removals (internal-ish)
add("Several modules were deleted without a compatibility shim; importing the old module path fails while the public names are still available elsewhere: `qiskit.circuit.quantumregister`, `qiskit.circuit.classicalregister`, `qiskit.circuit.register`, `qiskit.circuit.bit` (Bit/Register/QuantumRegister/ClassicalRegister are now implemented in rust and exported from `qiskit.circuit`; `Bit`/`Register` base classes can no longer be instantiated per the release note), `qiskit.utils.multiprocessing` (`local_hardware_info`, `is_main_process` remain in `qiskit.utils`; `local_hardware_info` now in `qiskit/utils/parallel.py`), `qiskit.synthesis.two_qubit.weyl` (`weyl_coordinates` now rust-only), `qiskit.synthesis.discrete_basis.gate_sequence` and `commutator_decompose`, and `qiskit.circuit.library.standard_gates.multi_control_rotation_gates`. " + SRC + " Absence of any re-export of these module paths was checked with git grep over qiskit/ at 2.1.2.",
    [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml [upgrade]", "git diff --name-status -M60 1.2.4 2.1.2 -- 'qiskit/*.py'"],
    "alias_removal", "import",
    [T("qiskit.circuit.quantumregister"), T("qiskit.circuit.classicalregister"), T("qiskit.circuit.register"), T("qiskit.circuit.bit"),
     T("qiskit.utils.multiprocessing"), T("qiskit.synthesis.two_qubit.weyl"), T("qiskit.synthesis.discrete_basis.gate_sequence"),
     T("qiskit.synthesis.discrete_basis.commutator_decompose"), T("qiskit.circuit.library.standard_gates.multi_control_rotation_gates")],
    "`from qiskit.circuit.quantumregister import QuantumRegister` -> `from qiskit.circuit import QuantumRegister` (same for ClassicalRegister, Register, Bit); `from qiskit.utils.multiprocessing import local_hardware_info` -> `from qiskit.utils import local_hardware_info`. For weyl, gate_sequence, commutator_decompose and multi_control_rotation_gates the upstream sources do not name a replacement import path.",
    True, "Only the register/bit and utils.multiprocessing replacements are confirmed by source; for weyl/gate_sequence/commutator_decompose/multi_control_rotation_gates no public replacement was verified.")

# environment
add("Environment requirements changed: Python >= 3.9 (pyproject `requires-python` `>=3.8` at 1.2.4, `>=3.9` at 2.1.2); 32-bit platforms (i686 Linux, 32-bit Windows) are no longer supported; Rust MSRV is 1.79 for source builds. Dependencies: `python-dateutil` is no longer a dependency (listed in requirements.txt at 1.2.4), `psutil` was dropped (default process count of `parallel_map`/`transpile` may differ), `symengine` and `sympy` are no longer hard requirements (needed only for old QPY payloads, `ParameterExpression.sympify`, visualization such as `array_to_latex`, `TemplateOptimization`; `sympify` now returns a sympy expression). Python 3.9 support is deprecated (removal planned in 2.3). Verified from pyproject.toml / requirements.txt diffs between the tags and the release notes.",
    [N+"1.3/py3.9-min-now-c9781484a0eb288e.yaml [upgrade]", N+"2.0/64-bit-only-4132f330ec7804b3.yaml [upgrade]", N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml [upgrade]", N+"2.1/deprecate-3.9-b0c1d363a38cafbd.yaml [deprecations]", "pyproject.toml; requirements.txt"],
    None, "environment", None,
    "Run on 64-bit Python >= 3.9; add `python-dateutil`, `sympy` and `symengine` (<0.14) to the client's own requirements if it uses them directly or loads old QPY payloads.",
    False)

for b in bcs:
    assert b, "none"
json.dump({"breaking_changes": bcs}, open(sys.argv[1], "w"), indent=2, ensure_ascii=False)
print(len(bcs))
