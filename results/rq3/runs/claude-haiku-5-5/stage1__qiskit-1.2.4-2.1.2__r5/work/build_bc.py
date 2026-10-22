"""Compile verified breaking changes (BCs) for qiskit 1.2.4 -> 2.1.2 into bc_candidate_list.json.

Targets are expanded from api_snapshot.json (AST public-API snapshot of both tags), so every
fqn written here is checked to exist at the old tag. Removal evidence is checked against the
new tag. The explicit specs below carry the release-note adaptations; the catch-all pass covers
source-only removals that no spec names.
"""
import json, sys

snap = json.load(open("api_snapshot.json"))
OLD, NEW = snap["old"], snap["new"]
REFS = {
    "pulse": "releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml@2.1.2",
}

def resolve(mods, module, name, depth=0):
    if depth > 8 or module not in mods:
        return None
    entry = mods[module]["names"].get(name)
    if entry is None:
        return None
    if entry["kind"] == "reexport":
        rel, _, target = entry["from"].partition(":")
        if rel.startswith("."):
            dots = len(rel) - len(rel.lstrip("."))
            base = module.split(".")
            base = base[: len(base) - dots + 1] if dots else base
            sub = rel.lstrip(".")
            src = ".".join(base + ([sub] if sub else []))
        else:
            src = rel
        return resolve(mods, src, target, depth + 1) or ("reexport-unresolved", entry["from"])
    return (entry["kind"], module)

def split(fqn):
    module, _, name = fqn.rpartition(".")
    return module, name

def expand(fqn):
    """All public old paths of the same definition as fqn. Raises if fqn is not in the old tag."""
    if fqn in OLD:  # module target
        return [fqn]
    module, name = split(fqn)
    r = resolve(OLD, module, name)
    if r is None:
        MISSING.append(fqn)
        return []
    if r[0] == "reexport-unresolved":
        return [fqn]
    paths = []
    for m in sorted(OLD):
        if name in OLD[m]["names"] and resolve(OLD, m, name) == r:
            paths.append(f"{m}.{name}")
    return sorted(set(paths))

def gone_in_new(p):
    if p in NEW:
        return False
    module, name = split(p)
    return resolve(NEW, module, name) is None

def alive_in_new(name):
    """Public new paths that still expose this name (any definition)."""
    out = []
    for m in sorted(NEW):
        if name in NEW[m]["names"] and resolve(NEW, m, name) is not None:
            out.append(f"{m}.{name}")
    return out

def ref_targets(fqns, member=None, uncertain=False):
    out = []
    for f in fqns:
        for p in expand(f):
            if member is None:
                t = {"fqn": p, "member": None}
            else:
                t = {"fqn": p, "member": member, "uncertain": bool(uncertain)}
            out.append(t)
    return out

MEMBER_CHECK = []
def member_targets(classes, members):
    out = []
    for cls in classes:
        for p in expand(cls):
            module, name = split(p)
            r = resolve(OLD, module, name)
            if r is not None and r[0] != "reexport-unresolved":
                have = set(OLD[r[1]]["names"][name].get("members", {}))
                for m in members:
                    if m not in have:
                        MEMBER_CHECK.append((p, m))
            for m in members:
                out.append({"fqn": p, "member": m, "uncertain": False})
    return out

specs = []
MISSING = []
def add(**kw):
    specs.append(kw)

# ---------------------------------------------------------------- Pulse removal (2.0)
add(key="pulse_package", bc_type=None, type="reference",
    targets=[{"fqn": "qiskit.pulse", "member": None}, {"fqn": "qiskit.visualization.pulse_v2", "member": None}]
        + ref_targets(["qiskit.visualization.pulse_drawer", "qiskit.visualization.pulse_drawer_v2"]),
    desc="Qiskit Pulse package removed in 2.0: `qiskit.pulse` and pulse drawing "
         "(`qiskit.visualization.pulse_drawer`, `pulse_drawer_v2`) are gone. Source at 2.1.2 has no "
         "qiskit/pulse package and no such names. Introduced by Pulse removal in 2.0 (after its "
         "deprecation in 1.3).",
    adapt="No replacement inside Qiskit 2.1.2. The 2.0 release note says migration of Pulse to "
          "Qiskit Dynamics was put on hold; Pulse remains only in Qiskit releases before 2.0. Pulse "
          "code paths must be removed or reimplemented by the client.",
    refs=["releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml@2.1.2",
          "releasenotes/notes/1.3/deprecate-pulse-package-07a621be1db7fa30.yaml@1.3"],
    flag=False, req="")

add(key="pulse_methods", bc_type="method_removal", type="reference",
    targets=member_targets(["qiskit.circuit.quantumcircuit.QuantumCircuit"],
                           ["add_calibration", "has_calibration_for"])
        + member_targets(["qiskit.dagcircuit.DAGCircuit"], ["add_calibration", "has_calibration_for"])
        + member_targets(["qiskit.transpiler.target.Target"],
                         ["has_calibration", "get_calibration", "instruction_schedule_map",
                          "update_from_instruction_schedule_map"])
        + member_targets(["qiskit.providers.backend.BackendV2"],
                         ["acquire_channel", "control_channel", "drive_channel",
                          "instruction_schedule_map", "measure_channel"])
        + member_targets(["qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"],
                         ["acquire_channel", "control_channel", "drive_channel", "measure_channel"]),
    desc="Pulse-calibration methods removed in 2.0: QuantumCircuit/DAGCircuit add_calibration and "
         "has_calibration_for; Target has_calibration, get_calibration, instruction_schedule_map, "
         "update_from_instruction_schedule_map and target_to_backend_properties; BackendV2 and "
         "GenericBackendV2 channel methods (drive/measure/acquire/control). Source: attributes "
         "absent in the 2.1.2 class bodies (Python classes; DAGCircuit is Rust-backed in 2.1.2 and "
         "was not checked by snapshot).",
    adapt="No replacement; remove the calls (the 2.0 release note names no alternative).",
    refs=["releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.1.2",
          "releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml@2.1.2",
          "releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml@2.1.2"],
    flag=False, req="")

add(key="pulse_fields", bc_type="field_removal", type="reference",
    targets=member_targets(["qiskit.circuit.quantumcircuit.QuantumCircuit"], ["calibrations"])
        + member_targets(["qiskit.dagcircuit.DAGCircuit"], ["calibrations"])
        + member_targets(["qiskit.dagcircuit.dagdependency.DAGDependency"], ["calibrations"])
        + member_targets(["qiskit.transpiler.target.InstructionProperties"], ["calibration"]),
    desc="Pulse calibration attributes removed in 2.0: `calibrations` on QuantumCircuit, DAGCircuit "
         "and DAGDependency, and `InstructionProperties.calibration`. Source: absent in the 2.1.2 "
         "class bodies (DAGCircuit is Rust-backed and was not checked by snapshot).",
    adapt="No replacement; remove the uses (no alternative in the 2.0 release note).",
    refs=["releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.1.2"],
    flag=False, req="")

add(key="pulse_passes", bc_type="class_removal", type="reference",
    targets=ref_targets([
        "qiskit.transpiler.passes.PulseGates",
        "qiskit.transpiler.passes.ValidatePulseGates",
        "qiskit.transpiler.passes.RXCalibrationBuilder",
        "qiskit.transpiler.passes.RZXCalibrationBuilder",
        "qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho",
        "qiskit.transpiler.passes.EchoRZXWeylDecomposition",
        "qiskit.transpiler.passes.NormalizeRXAngle",
        "qiskit.transpiler.passes.calibration.base_builder.CalibrationBuilder",
        "qiskit.transpiler.passes.scheduling.base_scheduler.BaseSchedulerTransform",
        "qiskit.transpiler.passes.calibration.exceptions.CalibrationNotAvailable",
        "qiskit.transpiler.passes.calibration.rzx_templates.RZXTemplateMap",
        "qiskit.transpiler.passes.calibration.rzx_builder.CRCalType",
    ]),
    desc="Pulse-calibration transpiler passes removed in 2.0: PulseGates, ValidatePulseGates, "
         "RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, "
         "EchoRZXWeylDecomposition, NormalizeRXAngle, and the helper classes CalibrationBuilder, "
         "BaseSchedulerTransform, CalibrationNotAvailable, RZXTemplateMap, CRCalType.",
    adapt="No replacement; the passes only worked on pulse calibrations. Remove them from pass managers.",
    refs=["releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.1.2"],
    flag=False, req="")

add(key="pulse_functions", bc_type="method_removal", type="reference",
    targets=ref_targets([
        "qiskit.compiler.scheduler.schedule",
        "qiskit.compiler.sequencer.sequence",
        "qiskit.scheduler.schedule_circuit.schedule_circuit",
        "qiskit.scheduler.sequence.sequence",
        "qiskit.scheduler.methods.basic.as_soon_as_possible",
        "qiskit.scheduler.methods.basic.as_late_as_possible",
        "qiskit.scheduler.lowering.lower_gates",
        "qiskit.transpiler.passes.calibration.rzx_templates.rzx_templates",
    ]),
    desc="Pulse scheduling functions removed in 2.0: `qiskit.compiler.schedule` and `sequence`, "
         "the whole `qiskit.scheduler` package functions (schedule_circuit, sequence, "
         "as_soon_as_possible, as_late_as_possible, lower_gates) and `rzx_templates`. "
         "The `qiskit.schedule`/`qiskit.sequence` names at package top level also go (see the "
         "top-level alias check).",
    adapt="No replacement: the 2.0 release note says these relied on pulse and are removed with no "
          "proposed alternative.",
    refs=["releasenotes/notes/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml@2.1.2",
          "releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.1.2"],
    flag=False, req="")

add(key="scheduler_config", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.scheduler.config.ScheduleConfig"]),
    desc="`qiskit.scheduler.ScheduleConfig` removed in 2.0 with the pulse scheduler.",
    adapt="No replacement (pulse scheduler removed).",
    refs=["releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.1.2"],
    flag=False, req="")

add(key="pulse_internal_classes", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.providers.fake_provider.generic_backend_v2.PulseDefaults",
                         "qiskit.providers.fake_provider.generic_backend_v2.PulseLibraryItem",
                         "qiskit.providers.fake_provider.generic_backend_v2.PulseQobjInstruction",
                         "qiskit.qpy.type_keys.ScheduleAlignment", "qiskit.qpy.type_keys.ScheduleChannel",
                         "qiskit.qpy.type_keys.ScheduleInstruction"]),
    desc="Pulse-only classes that were visible from the module paths of GenericBackendV2 and the QPY type keys. They "
         "went with the Pulse removal in 2.0 (GenericBackendV2 pulse support; ScheduleBlock QPY serialization).",
    adapt="No replacement; the pulse data they described is gone.",
    refs=["releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml@2.1.2",
          "releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml@2.1.2"],
    flag=False, req="")

add(key="pulse_qpy_schedule", bc_type=None, type="call",
    targets=ref_targets(["qiskit.qpy.interface.dump", "qiskit.qpy.binary_io.schedules.write_schedule_block"]),
    desc="`qpy.dump` no longer serializes `ScheduleBlock` programs (raises `QpyError`); loading "
         "pulse-gate payloads now yields opaque custom instructions (2.0 note).",
    adapt="Do not pass `ScheduleBlock` objects to `qpy.dump`; there is no replacement.",
    refs=["releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml@2.1.2"],
    flag=False, req="")

add(key="generic_backend_pulse_args", bc_type="optional_param_removal", type="call",
    targets=ref_targets(["qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"], member="__init__"),
    desc="`GenericBackendV2` lost pulse support in 2.0: the `calibrate_instructions` and "
         "`pulse_channels` arguments are removed.",
    adapt="Drop `calibrate_instructions=` and `pulse_channels=` from `GenericBackendV2(...)`.",
    refs=["releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml@2.1.2"],
    flag=False, req="")

# ---------------------------------------------------------------- Assembler / Qobj (2.0)
add(key="assemble_functions", bc_type="method_removal", type="reference",
    targets=ref_targets([
        "qiskit.compiler.assembler.assemble",
        "qiskit.assembler.assemble_circuits.assemble_circuits",
        "qiskit.assembler.assemble_schedules.assemble_schedules",
        "qiskit.assembler.disassemble.disassemble",
    ]) + member_targets(["qiskit.circuit.instruction.Instruction"], ["assemble"])
        + member_targets(["qiskit.circuit.controlflow.builder.InstructionPlaceholder"], ["assemble"]),
    desc="`assemble` (and `qiskit.compiler.assemble`, `qiskit.assembler.assemble_circuits`, "
         "`assemble_schedules`, `disassemble`) and `Instruction.assemble` removed in 2.0 along with "
         "the Qobj workflow.",
    adapt="No direct replacement: the 2.0 release note says transpilation and the primitives "
          "pipeline take QuantumCircuit objects directly, so the Qobj step is dropped.",
    refs=["releasenotes/notes/2.0/remove-assemble-2d5d9cea4ca504f5.yaml@2.1.2"],
    flag=False, req="")

add(key="qobj_classes", bc_type="class_removal", type="reference",
    targets=[{"fqn": "qiskit.qobj", "member": None}]
        + ref_targets([
            "qiskit.assembler.run_config.RunConfig",
            "qiskit.qobj.qasm_qobj.QasmQobj", "qiskit.qobj.qasm_qobj.QasmQobjConfig",
            "qiskit.qobj.qasm_qobj.QasmQobjExperiment", "qiskit.qobj.qasm_qobj.QasmQobjExperimentConfig",
            "qiskit.qobj.qasm_qobj.QasmQobjExperimentHeader", "qiskit.qobj.qasm_qobj.QasmQobjInstruction",
            "qiskit.qobj.qasm_qobj.QasmExperimentCalibrations", "qiskit.qobj.qasm_qobj.GateCalibration",
            "qiskit.qobj.pulse_qobj.PulseQobj", "qiskit.qobj.pulse_qobj.PulseQobjConfig",
            "qiskit.qobj.pulse_qobj.PulseQobjExperiment", "qiskit.qobj.pulse_qobj.PulseQobjExperimentConfig",
            "qiskit.qobj.pulse_qobj.PulseQobjInstruction", "qiskit.qobj.pulse_qobj.PulseLibraryItem",
            "qiskit.qobj.pulse_qobj.QobjMeasurementOption",
            "qiskit.qobj.common.QobjHeader", "qiskit.qobj.common.QobjExperimentHeader",
            "qiskit.qobj.common.QobjDictField", "qiskit.qobj.utils.QobjType",
        ]),
    desc="The Qobj data model (`qiskit.qobj`, Qasm/Pulse Qobj classes, headers, converters) and "
         "`qiskit.assembler.RunConfig` removed in 2.0 after deprecation in 1.2.",
    adapt="No replacement: Qobj objects were only used by the BackendV1 workflow. Pass circuits to "
          "transpile() and to BackendV2 or primitives instead.",
    refs=["releasenotes/notes/2.0/remove-assemble-2d5d9cea4ca504f5.yaml@2.1.2",
          "releasenotes/notes/2.0/remove_provider_abc-87b611c223311a40.yaml@2.1.2",
          "releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml@2.1.2"],
    flag=False, req="")

add(key="meas_level_moved", bc_type="alias_removal", type="import",
    targets=ref_targets(["qiskit.qobj.utils.MeasLevel", "qiskit.qobj.utils.MeasReturnType"]),
    desc="`MeasLevel` and `MeasReturnType` left `qiskit.qobj.utils` (the qobj module was removed); they "
         "now live in `qiskit.result`.",
    adapt="Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType`\nAfter: "
          "`from qiskit.result import MeasLevel, MeasReturnType`",
    refs=["releasenotes/notes/2.0/remove-assemble-2d5d9cea4ca504f5.yaml@2.1.2",
          "releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.1.2"],
    flag=False, req="")

add(key="result_positional", bc_type="required_param_removal", type="call",
    targets=ref_targets(["qiskit.result.result.Result"], member="__init__"),
    desc="`Result.__init__` no longer accepts positional arguments (all keyword-only) and the "
         "`qobj_id` parameter is removed. Source: 1.2.4 `(self, backend_name, backend_version, "
         "qobj_id, job_id, success, results, ...)`; 2.1.2 `(self, *, backend_name=, ...)` with no "
         "`qobj_id`.",
    adapt="Before: `Result(name, version, qobj_id, job_id, True, results)`\nAfter: "
          "`Result(backend_name=name, backend_version=version, job_id=job_id, success=True, results=results)`",
    refs=["releasenotes/notes/2.0/remove-assemble-2d5d9cea4ca504f5.yaml@2.1.2"],
    flag=False, req="")

# ---------------------------------------------------------------- BackendV1 model (2.0)
add(key="backendv1_classes", bc_type="class_removal", type="reference",
    targets=[{"fqn": "qiskit.providers.models", "member": None}]
        + ref_targets([
            "qiskit.providers.backend.BackendV1",
            "qiskit.providers.backend_compat.BackendV2Converter",
            "qiskit.providers.exceptions.BackendConfigurationError",
            "qiskit.providers.exceptions.BackendPropertyError",
            "qiskit.providers.models.backendconfiguration.BackendConfiguration",
            "qiskit.providers.models.backendconfiguration.GateConfig",
            "qiskit.providers.models.backendconfiguration.PulseBackendConfiguration",
            "qiskit.providers.models.backendconfiguration.QasmBackendConfiguration",
            "qiskit.providers.models.backendconfiguration.UchannelLO",
            "qiskit.providers.models.backendproperties.BackendProperties",
            "qiskit.providers.models.backendproperties.GateProperties",
            "qiskit.providers.models.backendproperties.Nduv",
            "qiskit.providers.models.backendstatus.BackendStatus",
            "qiskit.providers.models.pulsedefaults.PulseDefaults",
            "qiskit.providers.models.pulsedefaults.Command",
            "qiskit.providers.models.pulsedefaults.Discriminator",
            "qiskit.providers.models.pulsedefaults.MeasurementKernel",
            "qiskit.providers.models.jobstatus.JobStatus",
        ]),
    desc="The BackendV1 model removed in 2.0 after deprecation in 1.2: `BackendV1`, "
         "`BackendV2Converter`, `qiskit.providers.models` (BackendConfiguration, BackendProperties, "
         "BackendStatus, GateConfig, pulse defaults, models.JobStatus), and "
         "`BackendConfigurationError`/`BackendPropertyError`. The public `qiskit.providers.JobStatus` "
         "is a different class and stays.",
    adapt="Before: `backend.configuration().n_qubits`, `backend.properties()` on a BackendV1 backend\n"
          "After: use a BackendV2 backend and read `backend.num_qubits`, `backend.target` etc. The 1.3 "
          "release note gives the attribute mapping: configuration().backend_name -> backend.name; "
          "n_qubits/num_qubits -> backend.num_qubits; basis_gates -> backend.target.operation_names; "
          "coupling_map -> backend.target.build_coupling_map().",
    refs=["releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml@2.1.2",
          "releasenotes/notes/1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml@1.3"],
    flag=False, req="")

add(key="backendv1_methods", bc_type="method_removal", type="reference",
    targets=ref_targets([
        "qiskit.providers.backend_compat.convert_to_target",
        "qiskit.providers.backend_compat.qubit_props_list_from_props",
        "qiskit.providers.fake_provider.utils.backend_converter.convert_to_target",
        "qiskit.providers.fake_provider.utils.backend_converter.qubit_props_from_props",
        "qiskit.providers.fake_provider.utils.json_decoder.decode_backend_configuration",
        "qiskit.providers.fake_provider.utils.json_decoder.decode_backend_properties",
        "qiskit.providers.fake_provider.utils.json_decoder.decode_pulse_defaults",
        "qiskit.transpiler.target.target_to_backend_properties",
    ]),
    desc="BackendV1 conversion helpers removed in 2.0 (`convert_to_target`, "
         "`qubit_props_list_from_props`, the fake-provider converter and JSON decoders).",
    adapt="No replacement function; BackendV2 backends expose their `.target` directly (per the "
          "BackendV1 removal note).",
    refs=["releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml@2.1.2"],
    flag=False, req="")

add(key="fake_v1_backends", bc_type="class_removal", type="reference",
    targets=ref_targets([
        "qiskit.providers.fake_provider.fake_backend.FakeBackend",
        "qiskit.providers.fake_provider.fake_pulse_backend.FakePulseBackend",
        "qiskit.providers.fake_provider.fake_qasm_backend.FakeQasmBackend",
        "qiskit.providers.fake_provider.fake_openpulse_2q.FakeOpenPulse2Q",
        "qiskit.providers.fake_provider.fake_openpulse_3q.FakeOpenPulse3Q",
        "qiskit.providers.fake_provider.fake_1q.Fake1Q",
        "qiskit.providers.fake_provider.backends_v1.fake_5q.fake_5q_v1.Fake5QV1",
        "qiskit.providers.fake_provider.backends_v1.fake_20q.fake_20q.Fake20QV1",
        "qiskit.providers.fake_provider.backends_v1.fake_7q_pulse.fake_7q_pulse_v1.Fake7QPulseV1",
        "qiskit.providers.fake_provider.backends_v1.fake_27q_pulse.fake_27q_pulse_v1.Fake27QPulseV1",
        "qiskit.providers.fake_provider.backends_v1.fake_127q_pulse.fake_127q_pulse_v1.Fake127QPulseV1",
    ]),
    desc="All BackendV1 fake backends removed in 2.0: FakeBackend, FakePulseBackend, FakeQasmBackend, "
         "FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1.",
    adapt="The 2.0 note says tests moved to `GenericBackendV2`, which builds a BackendV2 with a simulated "
          "run(). The release note does not give a per-class mapping, so the constructor arguments for each "
          "removed backend must be taken from its old definition.",
    refs=["releasenotes/notes/2.0/remove-fake-v1-backends-b66bc47886702904.yaml@2.1.2"],
    flag=True,
    req="No per-class migration is given. Each removed fake backend needs its own GenericBackendV2 "
        "equivalent (num_qubits, coupling_map, basis_gates) taken from the 1.2.4 class definition; "
        "this cannot be derived from the notes.")

add(key="basicsimulator_methods", bc_type="method_removal", type="reference",
    targets=member_targets(["qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],
                           ["configuration", "run_experiment"]),
    desc="`BasicSimulator.configuration` (deprecated in 1.3) and `run_experiment` (deprecated in 1.2) "
         "removed in 2.0. Source: absent from the 2.1.2 class body.",
    adapt="Before: `backend.configuration().n_qubits`\nAfter: `backend.num_qubits` (BackendV2 "
          "attributes; see the 1.3 mapping). `run_experiment` has no replacement: pass circuits to "
          "`backend.run()`.",
    refs=["releasenotes/notes/2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml@2.1.2",
          "releasenotes/notes/1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml@1.3"],
    flag=False, req="")

add(key="basicprovider_kwargs", bc_type="var_keyword_removal", type="call",
    targets=member_targets(["qiskit.providers.basic_provider.basic_provider.BasicProvider"], ["backends"]),
    desc="`BasicProvider.backends` no longer takes `**kwargs` (1.2.4: `(self, name=None, filters=None, "
         "**kwargs)`; 2.1.2: `(self, name=None, filters=None)`). Extra keyword arguments now raise.",
    adapt="Remove extra keyword arguments from `provider.backends(...)`; filter with `filters=` instead.",
    refs=["releasenotes/notes/2.0/remove_provider_abc-87b611c223311a40.yaml@2.1.2"],
    flag=False, req="")

add(key="provider_abcs", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.providers.provider.Provider", "qiskit.providers.provider.ProviderV1"]),
    desc="The provider abstract base classes `Provider` and `ProviderV1` removed in 2.0 (deprecated in 1.1). "
         "BasicProvider no longer inherits from ProviderV1 (source: bases changed).",
    adapt="Before: `class MyProvider(ProviderV1)` with `get_backend` from the base\n"
          "After: `class MyProvider:` (drop the base); keep `name`, `backends()`, and add "
          "`get_backend(name=None, **kwargs)` that raises if zero or several backends match, as the 2.0 "
          "note's example shows.",
    refs=["releasenotes/notes/2.0/remove_provider_abc-87b611c223311a40.yaml@2.1.2"],
    flag=False, req="")

add(key="backendv1_inputs", bc_type=None, type="call",
    targets=ref_targets(["qiskit.compiler.transpiler.transpile",
                         "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"])
        + member_targets(["qiskit.primitives.backend_estimator_v2.BackendEstimatorV2",
                          "qiskit.primitives.backend_sampler_v2.BackendSamplerV2"], ["__init__"]),
    desc="`transpile`, `generate_preset_pass_manager`, `BackendSamplerV2` and `BackendEstimatorV2` no "
         "longer accept a BackendV1 object as `backend`.",
    adapt="Pass a BackendV2 backend (or its `.target`) instead of a BackendV1 backend.",
    refs=["releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml@2.1.2"],
    flag=True,
    req="Only the type of the `backend` argument changes; the pattern cannot tell a BackendV1 "
        "object from a BackendV2 one. Each call site must be checked by hand.")

# ---------------------------------------------------------------- Primitives V1 (2.0)
add(key="primitives_v1_classes", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.primitives.estimator.Estimator", "qiskit.primitives.sampler.Sampler",
                         "qiskit.primitives.backend_estimator.BackendEstimator",
                         "qiskit.primitives.backend_sampler.BackendSampler"]),
    desc="Primitive V1 implementations removed in 2.0 (deprecated in 1.2): `Estimator`, `Sampler`, "
         "`BackendEstimator`, `BackendSampler`. The V1 interfaces (`BaseEstimatorV1`, `BaseSamplerV1`) and "
         "their result classes stay.",
    adapt="Before: `Estimator()`, `Sampler()`, `BackendEstimator(backend)`, `BackendSampler(backend)`\n"
          "After: `StatevectorEstimator()`, `StatevectorSampler()`, `BackendEstimatorV2(backend=...)`, "
          "`BackendSamplerV2(backend=...)` (the 2.0 note's V2 equivalents; all exist at 2.1.2).",
    refs=["releasenotes/notes/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml@2.1.2"],
    flag=True,
    req="The release note names the V2 equivalents, but the V2 primitives take PUB-based `run()` "
        "inputs and different option names. Call-site argument migration is not documented in the "
        "notes and must be checked against the V2 source per call.")

add(key="primitives_aliases", bc_type="alias_removal", type="import",
    targets=ref_targets(["qiskit.primitives.base.base_estimator.BaseEstimator",
                         "qiskit.primitives.base.base_sampler.BaseSampler"]),
    desc="Non-versioned aliases `BaseEstimator` and `BaseSampler` removed in 2.0 (they aliased "
         "BaseEstimatorV1/BaseSamplerV1).",
    adapt="Before: `from qiskit.primitives import BaseEstimator`\nAfter: "
          "`from qiskit.primitives import BaseEstimatorV1` (or BaseSamplerV1).",
    refs=["releasenotes/notes/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml@2.1.2"],
    flag=False, req="")

add(key="primitives_utils", bc_type="method_removal", type="reference",
    targets=ref_targets(["qiskit.primitives.utils.init_circuit", "qiskit.primitives.utils.init_observable",
                         "qiskit.primitives.utils.final_measurement_mapping"]),
    desc="Primitive V1 utility functions removed in 2.0: `init_circuit`, `init_observable`, "
         "`final_measurement_mapping`.",
    adapt="init_circuit -> `QuantumCircuit.initialize(...)`; init_observable -> the "
          "`SparsePauliOp` constructor; final_measurement_mapping -> `QuantumCircuit.layout` with "
          "`SparsePauliOp.apply_layout(...)`, or `mthree.utils.final_measurement_mapping` (all per the 2.0 note).",
    refs=["releasenotes/notes/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml@2.1.2"],
    flag=False, req="")

add(key="basepritive_class", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.primitives.base.base_primitive.BasePrimitive"]),
    desc="`BasePrimitive` is absent in 2.1.2; `BaseEstimatorV1` and `BaseSamplerV1` now derive from "
         "`BasePrimitiveV1` (source: bases changed). No release note names this removal.",
    adapt="No migration in the notes. If client code checks `isinstance(x, BasePrimitive)`, the source "
          "suggests `BasePrimitiveV1`, but that is not documented.",
    refs=["git:2.1.2:qiskit/primitives/base/base_primitive_v1.py"],
    flag=True,
    req="No release note documents this. The source shows the V1 bases now derive from BasePrimitiveV1; "
        "whether BasePrimitiveV1 is the intended replacement is not stated.")

# ---------------------------------------------------------------- Transpiler passes (2.0)
add(key="dynamical_decoupling", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.transpiler.passes.scheduling.dynamical_decoupling.DynamicalDecoupling"]),
    desc="`DynamicalDecoupling` removed in 2.0 (deprecated pass). Its constructor parameters are the same "
         "as those of `PadDynamicalDecoupling` at 2.1.2 (verified against both signatures).",
    adapt="Before: `DynamicalDecoupling(durations, dd_sequence, ...)`\nAfter: "
          "`PadDynamicalDecoupling(durations, dd_sequence, ...)`. The 2.0 note says it now needs `target` or "
          "`durations`; in source BasePadding returns None for a duration when neither is set "
          "(base_padding.py:80-81), and the behaviour then is not verified.",
    refs=["releasenotes/notes/2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml@2.1.2",
          "releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.1.2"],
    flag=False, req="")

add(key="scheduling_passes", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.transpiler.passes.scheduling.asap.ASAPSchedule",
                         "qiskit.transpiler.passes.scheduling.alap.ALAPSchedule",
                         "qiskit.transpiler.passes.scheduling.alignments.align_measures.AlignMeasures"]),
    desc="`ASAPSchedule`, `ALAPSchedule` and `AlignMeasures` removed in 2.0 (deprecated in 1.1/1.2). The 2.0 "
         "note names `ASAPScheduleAnalysis`, `ALAPScheduleAnalysis` and `ConstrainedReschedule` as the "
         "replacements.",
    adapt="Before: `PassManager([ASAPSchedule(durations)])`\nAfter: `PassManager([ASAPScheduleAnalysis(durations), "
          "PadDelay(durations=durations)])` (ALAP likewise; both analysis passes take `(durations=None, target=None)`, "
          "PadDelay takes `(fill_very_end=True, target=None, durations=None)`). AlignMeasures -> ConstrainedReschedule. The analysis passes "
          "write `node_start_time` to the property set (2.1.2 docstring), and the padding pass reads it "
          "(base_padding.py:36, 112).",
    refs=["releasenotes/notes/2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml@2.1.2",
          "releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.1.2"],
    flag=True,
    req="The note's words are 'replaced by' analysis passes, which are not drop-in: they return the DAG "
        "unchanged and write the schedule to the property set. The padding step that rebuilds a scheduled "
        "circuit is only inferred from base_padding.py, not from a migration guide. Confirm with the "
        "2.1.2 tests before writing the final Before -> After.")

add(key="cx_cancellation", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.transpiler.passes.optimization.cx_cancellation.CXCancellation"]),
    desc="`CXCancellation` removed in 2.0 (deprecated in favour of InverseCancellation).",
    adapt="Before: `CXCancellation()`\nAfter: `InverseCancellation([CXGate()])` (the 2.0 note states these are "
          "semantically equivalent; `InverseCancellation.__init__(gates_to_cancel)` at 2.1.2).",
    refs=["releasenotes/notes/2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml@2.1.2"],
    flag=False, req="")

add(key="convert_conditions", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.transpiler.passes.utils.convert_conditions_to_if_ops.ConvertConditionsToIfOps"]),
    desc="`ConvertConditionsToIfOps` removed in 2.0 (deprecated in 1.3), together with `Instruction.condition`.",
    adapt="Build the classical control with `IfElseOp` directly. Before: `qc.x(0).c_if(0, 1)`. After: "
          "`with qc.if_test((qc.clbits[0], True)):` then `qc.x(0)` (the 1.3 note's example).",
    refs=["releasenotes/notes/1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml@1.3",
          "releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.1.2"],
    flag=False, req="")

add(key="stochastic_swap", bc_type="class_removal", type="reference",
    targets=ref_targets(["qiskit.transpiler.passes.routing.stochastic_swap.StochasticSwap",
                         "qiskit.transpiler.preset_passmanagers.builtin_plugins.StochasticSwapPassManager"]),
    desc="`StochasticSwap` and the built-in 'stochastic' routing stage plugin (`StochasticSwapPassManager`) "
         "removed in 2.0 (deprecated in 1.3). The 2.1.2 builtin_plugins module has no such plugin.",
    adapt="Before: `transpile(qc, routing_method=\"stochastic\", layout_method=\"dense\", target=...)`\n"
          "After: `transpile(qc, routing_method=\"sabre\", layout_method=\"dense\", target=...)` (2.0 note). "
          "For a pass manager: `StochasticSwap(coupling, 20, 13)` -> `SabreSwap(coupling_map, heuristic=\"basic\")` "
          "(SabreSwap.__init__ at 2.1.2 takes `coupling_map, heuristic, seed, fake_run, trials`).",
    refs=["releasenotes/notes/2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml@2.1.2",
          "releasenotes/notes/1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml@1.3"],
    flag=False, req="")

add(key="routing_stochastic_value", bc_type=None, type="call",
    targets=ref_targets(["qiskit.compiler.transpiler.transpile",
                         "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]),
    argFilters={"keywords": ["routing_method"]},
    desc="The value `routing_method=\"stochastic\"` no longer selects a routing plugin (see the StochasticSwap "
         "removal). The filter is a superset: every call that sets routing_method is kept.",
    adapt="Use `routing_method=\"sabre\"` (2.0 note).",
    refs=["releasenotes/notes/2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml@2.1.2"],
    flag=False, req="")

for kw, stage in [
    ("inst_map", "pulse calibration map"),
    ("backend_properties", "BackendProperties object"),
    ("instruction_durations", "instruction durations argument"),
    ("timing_constraints", "timing constraints argument"),
]:
    note = {
        "inst_map": "Pulse-related; no replacement (removed with pulse).",
        "backend_properties": "Use `backend.target` (or a Target built with `Target.from_configuration`).",
        "instruction_durations": "Build a Target: `Target.from_configuration(..., instruction_durations=...)` and pass `target=`.",
        "timing_constraints": "Build a Target: `Target.from_configuration(..., timing_constraints=...)` and pass `target=`.",
    }[kw]
    add(key=f"transpile_kw_{kw}", bc_type="optional_param_removal", type="call",
        targets=ref_targets(["qiskit.compiler.transpiler.transpile",
                             "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]),
        argFilters={"keywords": [kw]},
        desc=f"`{kw}` (the {stage}) removed from `transpile` and `generate_preset_pass_manager` in 2.0 "
             "(deprecated in 1.3). The keyword filter catches keyword passing only.",
        adapt=f"Remove `{kw}=`. {note}",
        refs=["releasenotes/notes/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml@2.1.2",
              "releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.1.2"],
        flag=False, req="")

add(key="preset_helper_kwargs", bc_type="optional_param_removal", type="call",
    targets=ref_targets(["qiskit.transpiler.Target", "qiskit.transpiler.PassManagerConfig"], member="__init__")
        if False else
        ref_targets(["qiskit.transpiler.target.Target"], member="from_configuration")
        + ref_targets(["qiskit.transpiler.passmanager_config.PassManagerConfig"], member="__init__")
        + ref_targets(["qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager",
                       "qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"])
        + ref_targets(["qiskit.transpiler.preset_passmanagers.common.generate_scheduling"]),
    desc="Arguments removed from transpiler helpers in 2.0: `inst_map` and `backend_properties` on "
         "`Target.from_configuration` and `PassManagerConfig`; `backend_properties` on "
         "`generate_routing_passmanager`; `backend_props` on `generate_translation_passmanager`; `inst_map` "
         "(a positional parameter) on `generate_scheduling`.",
    adapt="Use a Target built with `Target.from_configuration(...)` or `backend.target`, and pass `target=`.",
    refs=["releasenotes/notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml@2.1.2",
          "releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml@2.1.2"],
    flag=False, req="")

add(key="build_average_error_map", bc_type="required_param_removal", type="call",
    targets=ref_targets(["qiskit.transpiler.passes.layout.vf2_utils.build_average_error_map"]),
    desc="`build_average_error_map(target, properties, coupling_map)` lost its `properties` parameter in 2.0 "
         "(VF2 passes take only a target). Source: 2.1.2 `(target, coupling_map)`.",
    adapt="Before: `build_average_error_map(target, properties, coupling_map)`\nAfter: "
          "`build_average_error_map(target, coupling_map)`.",
    refs=["releasenotes/notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml@2.1.2"],
    flag=False, req="")

add(key="routing_seed_default", bc_type="default_value_change", type="call",
    targets=ref_targets(["qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"]),
    argFilters={"omits": [{"name": "seed_transpiler", "position": 5}]},
    desc="`generate_routing_passmanager` default `seed_transpiler` changed from None to -1 in 2.0 "
         "(verified: 1.2.4 line 279 `seed_transpiler=None`; 2.1.2 line 284 `seed_transpiler=-1`). "
         "The seed now reaches VF2PostLayout. Position 5 is its place in the 1.2.4 signature.",
    adapt="Pass `seed_transpiler=None` explicitly to keep the old default.",
    refs=["releasenotes/notes/2.0/vf2-order-3ef2b4ca5ebd0588.yaml@2.1.2"],
    flag=False, req="")

add(key="solovay_kitaev_defaults", bc_type="default_value_change", type="call",
    targets=member_targets(["qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev"], ["__init__"]),
    argFilters={"omits": [{"name": "recursion_degree", "position": 0}]},
    desc="`SolovayKitaev` default `recursion_degree` changed from 3 to 5 in 2.1.2 (verified: 1.2.4 line 136, "
         "2.1.2 line 137). `depth` (12) and `basis_gates` were added as keyword-only arguments; those additions "
         "are not breaking.",
    adapt="Pass `recursion_degree=3` explicitly to keep the old precision.",
    refs=["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml@2.1.2"],
    flag=False, req="")

add(key="circuit_drawer_idle_wires", bc_type="default_value_change", type="call",
    targets=ref_targets(["qiskit.visualization.circuit.circuit_visualization.circuit_drawer"]),
    argFilters={"omits": [{"name": "idle_wires", "position": 10}]},
    desc="Drawers: the default for `idle_wires` changed from True to \"auto\" in 2.0 (verified: 1.2.4 "
         "`config.get(\"circuit_idle_wires\", True)`; 2.1.2 `config.get(\"circuit_idle_wires\", \"auto\")`). "
         "A laid-out circuit now hides idle wires.",
    adapt="Pass `idle_wires=True` to keep the old output.",
    refs=["releasenotes/notes/2.0/closes_12361-d3ea2c442a4a74a7.yaml@2.1.2"],
    flag=False, req="")

add(key="quantumcircuit_draw_idle_wires", bc_type="default_value_change", type="call",
    targets=member_targets(["qiskit.circuit.quantumcircuit.QuantumCircuit"], ["draw"]),
    argFilters={"omits": [{"name": "idle_wires", "position": 9}]},
    desc="`QuantumCircuit.draw` inherits the drawer default change: `idle_wires` default is now \"auto\" (2.0).",
    adapt="Pass `idle_wires=True` to keep the old output.",
    refs=["releasenotes/notes/2.0/closes_12361-d3ea2c442a4a74a7.yaml@2.1.2"],
    flag=False, req="")

add(key="qubits_initially_zero", bc_type="optional_param_addition", type="call",
    targets=ref_targets(["qiskit.compiler.transpiler.transpile",
                         "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]),
    argFilters={"omits": [{"name": "qubits_initially_zero", "position": None}]},
    desc="`qubits_initially_zero` added in 1.3 with default True: `transpile` and "
         "`generate_preset_pass_manager` now assume the qubits start in |0> (hls-with-ancillas note). "
         "Calls that do not pass it get the new assumption.",
    adapt="Pass `qubits_initially_zero=False` when the input qubits are not in |0>.",
    refs=["releasenotes/notes/1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml@1.3"],
    flag=False, req="")

add(key="timeline_target", bc_type="optional_param_addition", type="call",
    targets=ref_targets(["qiskit.visualization.timeline.interface.draw"]),
    argFilters={"omits": [{"name": "target", "position": 12}]},
    desc="The timeline drawer's new `target` parameter (default None) is required in practice: with None it "
         "raises VisualizationError (2.1.2 timeline/interface.py:379).",
    adapt="Pass `target=backend.target` to `draw(...)`.",
    refs=["releasenotes/notes/2.0/closes_12361-d3ea2c442a4a74a7.yaml@2.1.2"],
    flag=False, req="")

add(key="phase_oracle_synthesizer", bc_type="optional_param_removal", type="call",
    targets=member_targets(["qiskit.circuit.library.phase_oracle.PhaseOracle"], ["__init__"]),
    desc="`PhaseOracle.__init__` no longer accepts `synthesizer` (1.2.4: `(expression, synthesizer=, var_order=)`; "
         "2.1.2: `(expression, var_order=)`). `expression` must be a string.",
    adapt="Before: `PhaseOracle(expr, synthesizer=...)`\nAfter: `PhaseOracle(expr)`; or "
          "`PhaseOracleGate` / `BitFlipOracleGate` (2.0 note).",
    refs=["releasenotes/notes/2.0/boolean_expression_update-39c19edbbe71ba0d.yaml@2.1.2"],
    flag=False, req="")

add(key="classicalfunction_pkg", bc_type="class_removal", type="reference",
    targets=[{"fqn": "qiskit.circuit.classicalfunction", "member": None}]
        + ref_targets([
            "qiskit.circuit.classicalfunction.classicalfunction.ClassicalFunction",
            "qiskit.circuit.classicalfunction.boolean_expression.BooleanExpression",
            "qiskit.circuit.classicalfunction.classical_element.ClassicalElement",
            "qiskit.circuit.classicalfunction.classical_function_visitor.ClassicalFunctionVisitor",
            "qiskit.circuit.classicalfunction.exceptions.ClassicalFunctionCompilerError",
            "qiskit.circuit.classicalfunction.exceptions.ClassicalFunctionCompilerTypeError",
            "qiskit.circuit.classicalfunction.exceptions.ClassicalFunctionParseError",
        ]),
    desc="`qiskit.circuit.classicalfunction` removed in 2.0 (tweedledum-based): ClassicalFunction, the 1.2.4 "
         "BooleanExpression, ClassicalElement and the compiler exceptions. CAUTION: 2.1.2 has a different class "
         "also named `BooleanExpression` in `qiskit.synthesis.boolean`; match on the module path, not the name.",
    adapt="Before: `BooleanExpression.from_string(...)` / `ClassicalFunction` with `PhaseOracle`\nAfter: "
          "`PhaseOracleGate` or `BitFlipOracleGate` (both exist at 2.1.2), per the 2.0 notes.",
    refs=["releasenotes/notes/2.0/remove_classical_function-7d9057bc5c77d268.yaml@2.1.2",
          "releasenotes/notes/2.0/boolean_expression_update-39c19edbbe71ba0d.yaml@2.1.2"],
    flag=False, req="")

add(key="readout_mitigation", bc_type="class_removal", type="reference",
    targets=[{"fqn": "qiskit.result.mitigation", "member": None}]
        + ref_targets(["qiskit.result.mitigation.local_readout_mitigator.LocalReadoutMitigator",
                       "qiskit.result.mitigation.correlated_readout_mitigator.CorrelatedReadoutMitigator",
                       "qiskit.result.mitigation.base_readout_mitigator.BaseReadoutMitigator"]),
    desc="`qiskit.result.mitigation` removed in 2.0 (deprecated in 1.3): LocalReadoutMitigator, "
         "CorrelatedReadoutMitigator, BaseReadoutMitigator and the utils module.",
    adapt="No replacement inside Qiskit; the 1.3 and 2.0 notes point to the mthree package "
          "(https://github.com/Qiskit/qiskit-addon-mthree).",
    refs=["releasenotes/notes/2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml@2.1.2",
          "releasenotes/notes/1.3/deprecate-mitigation-f5f6ef3233b3d726.yaml@1.3"],
    flag=False, req="")

add(key="deprecate_helpers", bc_type="method_removal", type="reference",
    targets=ref_targets(["qiskit.utils.deprecation.deprecate_function", "qiskit.utils.deprecation.deprecate_arguments"]),
    desc="`deprecate_function` and `deprecate_arguments` decorators removed in 2.0 (deprecated since 0.24).",
    adapt="Before: `@deprecate_function(...)` / `@deprecate_arguments(...)`\nAfter: `@deprecate_func(...)` and "
          "`deprecate_arg(...)` in `qiskit.utils.deprecation` (2.0 note).",
    refs=["releasenotes/notes/2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml@2.1.2"],
    flag=False, req="")

add(key="classicalfunction_tweedledum", bc_type="method_removal", type="reference",
    targets=ref_targets(["qiskit.circuit.classicalfunction.utils.tweedledum2qiskit"]),
    desc="`tweedledum2qiskit` removed with the classicalfunction package (2.0).",
    adapt="No replacement; see the classicalfunction removal.",
    refs=["releasenotes/notes/2.0/remove_classical_function-7d9057bc5c77d268.yaml@2.1.2"],
    flag=False, req="")

# ---------------------------------------------------------------- Circuit / DAG (1.3, 2.0, 2.1)
add(key="c_if_methods", bc_type="method_removal", type="reference",
    targets=member_targets(["qiskit.circuit.instruction.Instruction"], ["c_if", "condition_bits"])
        + member_targets(["qiskit.circuit.instructionset.InstructionSet"], ["c_if"])
        + member_targets(["qiskit.circuit.barrier.Barrier"], ["c_if"])
        + member_targets(["qiskit.circuit.delay.Delay"], ["c_if"])
        + member_targets(["qiskit.circuit.store.Store"], ["c_if"])
        + member_targets(["qiskit.circuit.controlflow.if_else.IfElseOp"], ["c_if"])
        + member_targets(["qiskit.circuit.controlflow.if_else.IfElsePlaceholder"], ["c_if"])
        + member_targets(["qiskit.circuit.controlflow.switch_case.SwitchCaseOp"], ["c_if"])
        + member_targets(["qiskit.circuit.controlflow.while_loop.WhileLoopOp"], ["c_if"]),
    desc="`c_if` and `condition_bits` removed from Instruction and subclasses (deprecated in 1.3, removed in 2.0). "
         "Source: absent from the 2.1.2 class bodies.",
    adapt="Before: `qc.x(0).c_if(0, 1)`\nAfter: `with qc.if_test((qc.clbits[0], True)):` then `qc.x(0)` "
          "(the 1.3 note's example).",
    refs=["releasenotes/notes/1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml@1.3",
          "releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.1.2"],
    flag=False, req="")

add(key="condition_attr", bc_type="field_removal", type="reference",
    targets=member_targets(["qiskit.circuit.instruction.Instruction"], ["condition"]),
    desc="`Instruction.condition` attribute removed in 2.0 (deprecated in 1.3).",
    adapt="Use `IfElseOp` / `qc.if_test(...)` instead of setting or reading `condition`.",
    refs=["releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.1.2"],
    flag=False, req="")

add(key="duration_unit_attr", bc_type="field_removal", type="reference",
    targets=member_targets(["qiskit.circuit.instruction.Instruction"], ["duration", "unit"]),
    desc="`Instruction.duration` and `Instruction.unit` attributes removed in 2.0 (deprecated in 1.3). Source: absent "
         "from the 2.1.2 Instruction class body. `QuantumCircuit.duration` and `DAGCircuit.duration` remain (their "
         "deprecation was extended to 3.0).",
    adapt="Before: `Instruction(..., duration=d, unit='dt')` / `gate.duration`\nAfter: set durations on the backend "
          "Target (`InstructionProperties.duration`, in seconds) and read them from there.",
    refs=["releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.1.2",
          "releasenotes/notes/2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml@2.1.2"],
    flag=False, req="")

# constructor duration/unit: derive the target set from the snapshot (classes that lost the parameter)
def ctor_lost(param):
    classes = []
    for m in sorted(OLD):
        for n, e in OLD[m]["names"].items():
            if e.get("kind") != "class":
                continue
            om = e.get("members", {}).get("__init__")
            if not om or "sig" not in om:
                continue
            sig_o = om["sig"]
            if param not in sig_o["positional"] + sig_o["kwonly"]:
                continue
            ne = NEW.get(m, {}).get("names", {}).get(n)
            nm = ne.get("members", {}).get("__init__") if ne and ne.get("kind") == "class" else None
            if nm and "sig" in nm and param not in nm["sig"]["positional"] + nm["sig"]["kwonly"]:
                classes.append(f"{m}.{n}")
    return sorted(set(classes))

for param in ["duration", "unit"]:
    cls_list = ctor_lost(param)
    targets = []
    for c in cls_list:
        targets += member_targets([c], ["__init__"])
    add(key=f"ctor_{param}", bc_type="optional_param_removal", type="call", targets=targets,
        argFilters={"keywords": [param]},
        desc=f"`{param}` argument removed from Instruction/Gate constructors and their subclasses in 2.0 "
             f"(deprecated in 1.3). Targets are every class whose __init__ loses `{param}` in the snapshot diff "
             f"({len(cls_list)} classes). The keyword filter catches keyword passing only.",
        adapt="Remove `{p}=`. Set the duration/unit on the backend Target (`InstructionProperties.duration`) "
              "instead.".format(p=param),
        refs=["releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.1.2"],
        flag=False, req="")

add(key="quantumcircuit_helpers", bc_type="method_removal", type="reference",
    targets=member_targets(["qiskit.circuit.quantumcircuit.QuantumCircuit"],
                           ["cast", "cbit_argument_conversion", "cls_instances", "cls_prefix",
                            "qbit_argument_conversion"]),
    desc="Internal helpers `QuantumCircuit.cast`, `cbit_argument_conversion`, `cls_instances`, `cls_prefix`, "
         "`qbit_argument_conversion` removed in 2.0 (deprecated in 1.2).",
    adapt="No replacement (the 2.0 note says they were internal helpers never meant as public API).",
    refs=["releasenotes/notes/2.0/remove-circuit-cruft-30740668cf2f04e0.yaml@2.1.2"],
    flag=False, req="")

add(key="add_control", bc_type="method_removal", type="reference",
    targets=ref_targets(["qiskit.circuit.add_control.add_control"]),
    desc="`qiskit.circuit.add_control.add_control` removed in 2.0 (internal, with fragile preconditions).",
    adapt="Before: `add_control(SomeGate(...), ...)`\nAfter: `SomeGate(...).control(...)` (`Gate.control`), "
          "per the 2.0 note.",
    refs=["releasenotes/notes/2.0/private-add_control-2367872c0f7136c4.yaml@2.1.2"],
    flag=False, req="")

add(key="random_circuit_top", bc_type="alias_removal", type="import",
    targets=ref_targets(["qiskit.circuit.random_circuit", "qiskit.circuit.random_clifford_circuit"]),
    desc="`random_circuit` and `random_clifford_circuit` are no longer bound by `qiskit.circuit` (source: 1.2.4 "
         "exports them; 2.1.2 `qiskit/circuit/__init__.py` documents only `random.random_circuit`). No release note "
         "names this move.",
    adapt="Before: `from qiskit.circuit import random_circuit`\nAfter: `from qiskit.circuit.random import random_circuit` "
          "(also random_clifford_circuit, where 2.1.2 defines it).",
    refs=["git:2.1.2:qiskit/circuit/__init__.py", "git:1.2.4:qiskit/circuit/__init__.py"],
    flag=False, req="")

add(key="mcr_functions", bc_type="method_removal", type="reference",
    targets=ref_targets(["qiskit.circuit.library.standard_gates.multi_control_rotation_gates.mcrx",
                         "qiskit.circuit.library.standard_gates.multi_control_rotation_gates.mcry",
                         "qiskit.circuit.library.standard_gates.multi_control_rotation_gates.mcrz"]),
    desc="Module-level functions `mcrx`, `mcry`, `mcrz` (1.2.4 took a circuit as `self` and were attached as "
         "methods) removed from `standard_gates`. The `QuantumCircuit.mcrx/mcry/mcrz` methods remain at 2.1.2.",
    adapt="Before: `mcrx(qc, theta, controls, target)` (function form)\nAfter: `qc.mcrx(theta, controls, target)` "
          "(method form; same arguments in 2.1.2).",
    refs=["git:2.1.2:qiskit/circuit/quantumcircuit.py"],
    flag=False, req="")

add(key="bit_register_subclass", bc_type=None, type="subclass",
    targets=ref_targets(["qiskit.circuit.bit.Bit", "qiskit.circuit.register.Register"]),
    desc="`Bit` and `Register` (and subclasses) can no longer be subclassed (2.0 note). This was never supported; the "
         "change makes it fail.",
    adapt="Do not subclass Bit or Register. Use Qubit, Clbit, QuantumRegister or ClassicalRegister, or compose.",
    refs=["releasenotes/notes/2.0/add-bit-register-rust-979dd113aefb3563.yaml@2.1.2"],
    flag=False, req="")

add(key="bit_register_init", bc_type=None, type="call",
    targets=member_targets(["qiskit.circuit.bit.Bit", "qiskit.circuit.register.Register"], ["__init__"]),
    desc="Creating base `Bit()` or `Register()` instances is no longer possible (2.0 note); constructing them raises.",
    adapt="Instantiate Qubit / Clbit / QuantumRegister / ClassicalRegister instead.",
    refs=["releasenotes/notes/2.0/add-bit-register-rust-979dd113aefb3563.yaml@2.1.2"],
    flag=False, req="")

add(key="copy_empty_like", bc_type=None, type="call",
    targets=ref_targets(["qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"], member="copy_empty_like", uncertain=True),
    desc="`BlueprintCircuit.copy_empty_like` now returns a plain QuantumCircuit (2.1.2 signature `-> QuantumCircuit`, "
         "body `cpy = QuantumCircuit(...)`), not a BlueprintCircuit (2.0 note). `BlueprintCircuit.copy` still returns a "
         "BlueprintCircuit. `uncertain` lets receivers of subclasses (TwoLocal etc.) match.",
    adapt="No migration is documented. Code that calls BlueprintCircuit-only methods on the result of copy_empty_like must be changed.",
    refs=["releasenotes/notes/2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml@2.1.2"],
    flag=True,
    req="The release note gives no adaptation. Which callers depend on the BlueprintCircuit result is "
        "only visible per call site.")

add(key="measure_active_register", bc_type=None, type="call",
    targets=member_targets(["qiskit.circuit.quantumcircuit.QuantumCircuit"], ["measure_active"]),
    desc="`measure_active` creates its classical register named `meas` instead of `measure` (2.0 note; source at 2.1.2 "
         "uses \"meas\", 1.2.4 used \"measure\").",
    adapt="Code that looks up the register by the name 'measure' must use 'meas'.",
    refs=["releasenotes/notes/2.0/closes_12345-2356fd2d919e3f4a.yaml@2.1.2"],
    flag=False, req="")

add(key="control_flow_op_nodes", bc_type=None, type="call",
    targets=member_targets(["qiskit.dagcircuit.DAGCircuit"], ["control_flow_op_nodes"]),
    desc="`control_flow_op_nodes` always returns a list (2.0 note). Source: crates/circuit/src/dag_circuit.rs:3242 "
         "returns `Ok(vec![])` for the empty case.",
    adapt="Code that tested `is None` must test emptiness (`if not nodes:`), which works on both versions (the 2.0 note's snippet).",
    refs=["releasenotes/notes/2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml@2.1.2",
          "git:2.1.2:crates/circuit/src/dag_circuit.rs"],
    flag=False, req="")

add(key="dagopnode_op_write", bc_type=None, type="write",
    targets=member_targets(["qiskit.dagcircuit.DAGOpNode"], ["op"]),
    desc="Writing `node.op` on a DAGOpNode no longer changes the DAG: nodes returned from DAGCircuit are no longer shared "
         "references (1.3 note). The setter still exists (crates/circuit/src/dag_node.rs:287), so the write does not fail, "
         "it just does not update the DAG.",
    adapt="Before: `for node in dag.op_nodes(): node.op = new_op`\nAfter: `for node in dag.op_nodes(): dag.substitute_node(node, new_op)` "
          "(the 1.3 note's example).",
    refs=["releasenotes/notes/1.3/dag-oxide-60b3d7219cb21703.yaml@1.3",
          "git:2.1.2:crates/circuit/src/dag_node.rs"],
    flag=False, req="")

add(key="dagnode_dag_kwarg", bc_type="optional_param_removal", type="call",
    targets=member_targets(["qiskit.dagcircuit.DAGNode", "qiskit.dagcircuit.DAGOpNode",
                            "qiskit.dagcircuit.DAGInNode", "qiskit.dagcircuit.DAGOutNode"], ["__init__"]),
    argFilters={"keywords": ["dag"]},
    desc="The unused `dag=` keyword argument of DAGNode and its subclasses is removed in 2.0 (1.2.4: "
         "`crates/circuit/src/dag_node.rs` `signature = (op, qargs=None, cargs=None, *, dag=None)`; 2.1.2 has no `dag` argument).",
    adapt="Remove `dag=`; the argument was ignored since 1.3.",
    refs=["releasenotes/notes/2.0/removal_13022-13f237b337e3d5fb.yaml@2.1.2",
          "git:1.2.4:crates/circuit/src/dag_node.rs"],
    flag=False, req="")

add(key="dagnode_sort_key", bc_type="field_removal", type="reference",
    targets=member_targets(["qiskit.dagcircuit.DAGNode", "qiskit.dagcircuit.DAGOpNode",
                            "qiskit.dagcircuit.DAGInNode", "qiskit.dagcircuit.DAGOutNode"], ["sort_key"]),
    desc="`DAGNode.sort_key` removed in 2.0 (deprecated in 1.4; 1.2.4 has `pub sort_key` in dag_node.rs:72; no `sort_key` "
         "in 2.1.2 dag_node.rs). The DAGDepNode class keeps its own sort_key slot.",
    adapt="Reproduce the key with the note's helper: `get_sort_key(node)` built from `node.wire` for in/out nodes and "
          "from the bit indices of `node.qargs + node.cargs` otherwise.",
    refs=["releasenotes/notes/2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml@2.1.2",
          "git:1.2.4:crates/circuit/src/dag_node.rs"],
    flag=False, req="")

add(key="atomic_evolution", bc_type=None, type="call",
    targets=member_targets(["qiskit.synthesis.evolution.lie_trotter.LieTrotter",
                            "qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter",
                            "qiskit.synthesis.evolution.qdrift.QDrift"], ["__init__"]),
    argFilters={"keywords": ["atomic_evolution"]},
    desc="The `atomic_evolution` callable of ProductFormula (and LieTrotter, SuzukiTrotter, QDrift) has a new contract "
         "in 2.0: it receives an existing circuit and appends the evolution (2.1.2 signature "
         "`Callable[[QuantumCircuit, Pauli | SparsePauliOp, float], None]`). The 1.2.4 `(pauli, time) -> QuantumCircuit` "
         "form is no longer part of the type.",
    adapt="Before: `def evo(pauli, time): return circuit`\nAfter: `def evo(circuit, pauli, time): circuit.append(...)` "
          "(the 2.0 note's new contract).",
    refs=["releasenotes/notes/2.0/fixes_13858-2dacfc0431c1a6ea.yaml@2.1.2",
          "git:2.1.2:qiskit/synthesis/evolution/product_formula.py"],
    flag=False, req="")

add(key="qpy_default_version", bc_type="default_value_change", type="call",
    targets=ref_targets(["qiskit.qpy.interface.dump"]),
    argFilters={"omits": [{"name": "version", "position": 4}]},
    desc="`qpy.dump` default format version changed from 12 to 15 between the two tags (verified: 1.2.4 "
         "`qpy/common.py` QPY_VERSION = 12; 2.1.2 QPY_VERSION = 15). Payloads written with the default are not readable "
         "by releases before 2.1 (version 15 is new in 2.1). The 1.3 note moved the default to 13 first.",
    adapt="Pass `version=13` (or 14) when readers run Qiskit 1.3+; QPY < 13 cannot be written at 2.1.2 (see the next BC).",
    refs=["releasenotes/notes/2.1/annotation-frameworkd-d9f86b90720359b5.yaml@2.1.2",
          "releasenotes/notes/1.3/add-qpy-v13-3b22ae33045af6c1.yaml@1.3",
          "git:2.1.2:qiskit/qpy/common.py"],
    flag=False, req="")

add(key="qpy_min_version", bc_type=None, type="call",
    targets=ref_targets(["qiskit.qpy.interface.dump"]),
    argFilters={"keywords": ["version"]},
    desc="`qpy.dump` can no longer write QPY versions below 13 (`QPY_COMPATIBILITY_VERSION` 10 at 1.2.4 -> 13 at 2.1.2; "
         "2.0 note). The keyword filter covers every call that sets `version`.",
    adapt="Pass version 13 or higher, or keep the 1.2.4-era payloads on the older release.",
    refs=["releasenotes/notes/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml@2.1.2",
          "git:2.1.2:qiskit/qpy/common.py"],
    flag=False, req="")

add(key="pass_manager_property_set", bc_type=None, type="call",
    targets=member_targets(["qiskit.transpiler.passmanager.PassManager",
                            "qiskit.transpiler.passmanager.StagedPassManager"], ["run"]),
    argFilters={"keywords": ["property_set"]},
    desc="`property_set` is a reserved keyword of `run()` in 2.1.2 (keyword-only parameter, 2.0 note); it is no longer "
         "forwarded to subclass conversions.",
    adapt="Rename any custom keyword named `property_set` that was forwarded to a subclass.",
    refs=["releasenotes/notes/2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml@2.1.2"],
    flag=False, req="")

add(key="identity_threshold", bc_type=None, type="reference",
    targets=ref_targets(["qiskit.circuit.commutation_checker.CommutationChecker"]),
    desc="CommutationChecker now treats two gates as commuting when their average gate fidelity is above 1 - 1e-12 "
         "(2.0 note; the 2.0 note also names RemoveIdentityEquivalent, which was added after 1.2.4 and is not a break). "
         "Near-identity gates that were assumed to commute may now be treated differently; transpiled output can change.",
    adapt="No parameter restores the old threshold. Check tests that depend on near-identity gates.",
    refs=["releasenotes/notes/2.0/cc-gate-fidelity-bde7a01dc8c56e29.yaml@2.1.2"],
    flag=True,
    req="Behaviour-only change of a numeric threshold; no migration exists and no per-call pattern can detect it. "
        "The agent must decide per use whether the output difference matters.")

add(key="sympify_return", bc_type=None, type="call",
    targets=member_targets(["qiskit.circuit.parameterexpression.ParameterExpression"], ["sympify"]),
    desc="`ParameterExpression.sympify()` returns a sympy expression, not a symengine one (2.1 note; symengine is no "
         "longer a dependency). Source: 2.1.2 `def sympify(self)` at parameterexpression.py:669.",
    adapt="To get symengine, convert: `symengine.sympify(expr.sympify())` (the 2.1 note's suggestion).",
    refs=["releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml@2.1.2"],
    flag=False, req="")

add(key="coupling_map_with_backend", bc_type=None, type="call",
    targets=ref_targets(["qiskit.compiler.transpiler.transpile",
                         "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]),
    argFilters={"keywords": ["coupling_map"]},
    desc="transpile / generate_preset_pass_manager warn (UserWarning) when `coupling_map` is combined with `backend` or "
         "`basis_gates`, and raise ValueError when a 3+-qubit gate is present in that combination (2.0 note). The filter "
         "covers every call that passes coupling_map.",
    adapt="Build a single Target that combines the backend and the coupling constraints and pass `target=`.",
    refs=["releasenotes/notes/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml@2.1.2"],
    flag=False, req="")

add(key="custom_basis_gates", bc_type=None, type="call",
    targets=ref_targets(["qiskit.compiler.transpiler.transpile",
                         "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]),
    argFilters={"keywords": ["basis_gates"]},
    desc="Custom (non-standard) gates passed in `basis_gates` are no longer allowed: a ValueError is raised (2.0 note, "
         "after the 1.3 deprecation). The filter covers every call that passes basis_gates.",
    adapt="Before: `transpile(qc, basis_gates=[\"my_x\", \"cx\"])`\nAfter: build a Target with "
          "`Target.from_configuration(basis_gates=..., num_qubits=..., custom_name_mapping={\"my_x\": XGate()})` and pass `target=`.",
    refs=["releasenotes/notes/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml@2.1.2",
          "releasenotes/notes/1.3/deprecate-custom-basis-gates-transpile-e4b5893377f23acb.yaml@1.3"],
    flag=False, req="")

# ---------------------------------------------------------------- Environment (non-locatable)
add(key="env_python", bc_type=None, type="environment", targets=None,
    desc="Minimum Python: 1.2.4 requires >=3.8 (pyproject.toml); 2.1.2 requires >=3.9 (raised in 1.3). "
         "Python 3.9 support is deprecated from 2.3 (2.1 note).",
    adapt="Run on Python 3.9 or later.",
    refs=["releasenotes/notes/1.3/py3.9-min-now-c9781484a0eb288e.yaml@1.3",
          "releasenotes/notes/2.1/deprecate-3.9-b0c1d363a38cafbd.yaml@2.1.2",
          "git:2.1.2:pyproject.toml"],
    flag=False, req="")

add(key="env_platform", bc_type=None, type="environment", targets=None,
    desc="32-bit platforms: Linux i686 and 32-bit Windows are no longer supported from 2.0; no binaries are published.",
    adapt="Use a 64-bit platform.",
    refs=["releasenotes/notes/2.0/64-bit-only-4132f330ec7804b3.yaml@2.1.2"],
    flag=False, req="")

add(key="env_rust", bc_type=None, type="environment", targets=None,
    desc="Building from source needs Rust >= 1.79 (was 1.70): Cargo.toml rust-version at 2.1.2 is 1.79.",
    adapt="Install Rust 1.79 or later when building from source.",
    refs=["releasenotes/notes/2.0/bump-msrv-f655886d03b493f2.yaml@2.1.2", "git:2.1.2:Cargo.toml"],
    flag=False, req="")

add(key="env_dependencies", bc_type=None, type="environment", targets=None,
    desc="Dependencies changed: sympy is no longer required (optional; needed by sympify, TemplateOptimization, "
         "SparsePauliOp.simplify with parameters, array_to_latex, Operator.draw latex); symengine is removed from "
         "requirements (still needed to load QPY v10-12 payloads; use the new `qpy-compat` extra for old QPY formats); "
         "python-dateutil is removed. Source: requirements.txt diff 1.2.4 -> 2.1.2.",
    adapt="Install sympy, symengine, python-dateutil explicitly where the client uses them; use `qiskit[qpy-compat]` "
          "to load older QPY payloads.",
    refs=["releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml@2.1.2",
          "releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml@2.1.2",
          "releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml@2.1.2",
          "git:2.1.2:requirements.txt"],
    flag=False, req="")

# ---------------------------------------------------------------- Build the list
covered = set()
COVERED_PREFIXES = ("qiskit.pulse.", "qiskit.visualization.pulse_v2.", "qiskit.qobj.", "qiskit.providers.models.",
                    "qiskit.circuit.classicalfunction.", "qiskit.assembler.", "qiskit.result.mitigation.")
def excluded(p):
    return p.startswith(COVERED_PREFIXES) or p in ("qiskit.pulse", "qiskit.visualization.pulse_v2", "qiskit.qobj")
bcs = []
def build(spec, bid):
    targets = spec.get("targets") or []
    t = spec["type"]
    obj = {"type": t}
    if t != "environment":
        obj["targets"] = targets
        for x in targets:
            covered.add(x["fqn"])
    if "argFilters" in spec:
        obj["argFilters"] = spec["argFilters"]
    if t == "environment":
        pass
    return {
        "Id": bid,
        "BC_description": spec["desc"],
        "Reference": spec["refs"],
        "bc_type": spec["bc_type"],
        "Changed_object": obj,
        "Adaptation_method": spec["adapt"],
        "RequireInfoFlag": bool(spec["flag"]),
        "RequireInfo": spec["req"] if spec["flag"] else "",
    }

for spec in specs:
    bcs.append(build(spec, len(bcs)))

# ---------------------------------------------------------------- Catch-all: remaining removals in the source
removed_defs = {}
for m in sorted(OLD):
    for n, e in OLD[m]["names"].items():
        if e.get("kind") not in ("class", "function"):
            continue
        r = resolve(OLD, m, n)
        if r is None or r[0] == "reexport-unresolved":
            continue
        if resolve(NEW, m, n) is not None:
            continue
        removed_defs.setdefault(r, set()).add(f"{m}.{n}")

alias_group = {}
gone_group = {}
for r, paths in removed_defs.items():
    if any(p in covered or excluded(p) for p in paths):
        continue
    name = next(iter(paths)).rsplit(".", 1)[1]
    alive = alive_in_new(name)
    if alive:
        alias_group.setdefault(r, []).append((sorted(paths), alive))
    else:
        gone_group.setdefault(r, sorted(paths))

# alias: name still importable from the new package path
alias_targets, alias_desc, alias_adapt = [], [], []
for r, items in sorted(alias_group.items(), key=lambda kv: str(kv[0])):
    for paths, alive in items:
        for p in paths:
            if p in covered or excluded(p):
                continue
            alias_targets.append({"fqn": p, "member": None})
            covered.add(p)
        alias_desc.append(f"{paths[0].rsplit('.', 1)[1]}")
        alias_adapt.append(f"{paths[0].rsplit('.', 1)[1]}: import from {alive[0]}")
if alias_targets:
    bcs.append(build(dict(type="import", bc_type="alias_removal", targets=alias_targets,
        desc="Import paths removed in 2.1.2: these names are no longer bound at the old module path, but the same name "
             "is still public at a new location (so only imports from the old path break). Names: "
             + ", ".join(sorted(set(alias_desc)))[:4000] + ".",
        adapt="Import from the new location:\n" + "\n".join(sorted(set(alias_adapt)))[:6000],
        refs=["git:1.2.4..2.1.2 (module-level names removed; see api_diff.txt in work)"],
        flag=False, req=""), len(bcs)))

# catch-all: names with no public path left, grouped by kind; these are source-only (no release note)
for kind, bc_type, label in [("function", "method_removal", "functions"), ("class", "class_removal", "classes")]:
    targets = []
    names = []
    for r, paths in gone_group.items():
        if OLD[r[1]]["names"][paths[0].rsplit(".", 1)[1]].get("kind") != kind:
            continue
        for p in paths:
            if p in covered or excluded(p):
                continue
            targets.append({"fqn": p, "member": None})
            covered.add(p)
            names.append(p.rsplit(".", 1)[1])
    if targets:
        bcs.append(build(dict(type="reference", bc_type=bc_type, targets=targets,
            desc=f"Source-only removals ({label}) between 1.2.4 and 2.1.2 that no release note in the range "
                 f"names: " + ", ".join(sorted(set(names)))[:4000] + ". Found by the AST public-API diff "
                 "(api_snapshot.json) and not present at 2.1.2 under any public path.",
            adapt="No migration is documented for these names. The client must find its own replacement per call site.",
            refs=["work/api_diff.txt", "work/api_snapshot.json"],
            flag=True,
            req="Removed in source with no release note, migration guide or replacement identified in the range. "
                "Each use needs a per-call decision; no Before -> After can be given from the evidence."), len(bcs)))

if MISSING:
    print("MISSING OLD PATHS:", sorted(set(MISSING)))
    sys.exit(2)
print("member targets absent from old class body (review):", sorted(set(MEMBER_CHECK)))
json.dump({"breaking_changes": bcs}, open("bc_candidate_list.json", "w"), indent=1)
print("BCs:", len(bcs), "| flagged:", sum(1 for b in bcs if b["RequireInfoFlag"]))
print("targets:", sum(len(b["Changed_object"].get("targets", [])) for b in bcs))
