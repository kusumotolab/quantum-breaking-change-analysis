#!/usr/bin/env python3
"""Author the Qiskit 1.2.4 -> 2.1.1 breaking-change candidates and derive the final list.

Every entry was checked against the library clone (git show / git grep at both tags) and the
release notes under releasenotes/notes/. Entries in REJECTED stay in the candidate list, with
the reason in RequireInfo, and are dropped from the final list.
"""
import json
import sys
from pathlib import Path

WORK = Path(sys.argv[1])
REJECTED_NOTE = "Rejected at verification: "


def T(fqn, member=None, uncertain=False):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = uncertain
    return t


def bc(description, reference, bc_type, usage, targets, adaptation, flag=False, info="",
       arg_filters=None):
    co = {"type": usage, "targets": targets}
    if arg_filters:
        co["argFilters"] = arg_filters
    return {
        "BC_description": description,
        "Reference": reference,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adaptation,
        "RequireInfoFlag": flag,
        "RequireInfo": info,
    }


NOTES = "releasenotes/notes/"
REL = "2.0.0"
ENTRIES = []


def add(*args, **kwargs):
    ENTRIES.append(bc(*args, **kwargs))


# ---- providers -------------------------------------------------------------
add(
    "BackendV1 was removed in 2.0.0. It is absent from qiskit/providers/__init__.py and "
    "qiskit/providers/backend.py at 2.1.1, and was exported at 1.2.4. Clients that import or "
    "subclass it fail at import time. The 1.2.4 docs table in qiskit/providers/__init__.py "
    "(lines 679-735) gives the attribute-level BackendV1 -> BackendV2 mapping, but no class-level "
    "migration.",
    [f"{NOTES}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",
     "git 1.2.4:qiskit/providers/backend.py (class BackendV1); absent at 2.1.1"],
    "class_removal", "reference",
    [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1")],
    "Before: `from qiskit.providers import BackendV1` or `class MyBackend(BackendV1)`. "
    "After: `from qiskit.providers import BackendV2` and re-implement the backend on BackendV2. "
    "Attribute mapping from the 1.2.4 table: `backend.configuration().n_qubits` -> `backend.num_qubits`.",
    flag=True,
    info="The attribute mapping is documented, but a BackendV1 subclass has to be re-implemented "
         "on BackendV2; the sources give no mechanical class-level migration.")
add(
    "BackendV2Converter was removed in 2.0.0 with the BackendV1 model and the backend_compat module "
    "(qiskit/providers/backend_compat.py exists at 1.2.4 and is gone at 2.1.1).",
    [f"{NOTES}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],
    "class_removal", "reference",
    [T("qiskit.providers.BackendV2Converter"), T("qiskit.providers.backend_compat.BackendV2Converter")],
    "No replacement in the sources. The converter turned BackendV1 objects into BackendV2, and "
    "BackendV1 is removed too.",
    flag=True, info="No 2.x replacement is named; the converter's only input type is gone.")
add(
    "convert_to_target was removed in 2.0.0 with the BackendV1 model. It built a Target from "
    "BackendV1 components (BackendConfiguration, BackendProperties).",
    [f"{NOTES}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],
    "method_removal", "reference",
    [T("qiskit.providers.convert_to_target"), T("qiskit.providers.backend_compat.convert_to_target")],
    "No replacement in the sources; it converted removed BackendV1 inputs.",
    flag=True, info="No 2.x replacement is named.")
add(
    "The Provider and ProviderV1 abstract base classes were removed in 2.0.0 (deprecated since 1.1.0). "
    "Subclassing them, or importing them, fails at 2.1.1.",
    [f"{NOTES}2.0/remove_provider_abc-87b611c223311a40.yaml",
     "git 1.2.4:qiskit/providers/provider.py (classes); module absent at 2.1.1"],
    "class_removal", "reference",
    [T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1")],
    "Before: `class MyProvider(ProviderV1)`. After: drop the base class and keep a "
    "`get_backend(name=None, **kwargs)` method if callers use it (the note gives this pattern).")
add(
    "The qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, "
    "GateConfig, PulseDefaults, JobStatus, ...) was removed in 2.0.0 with the BackendV1 model. "
    "`from qiskit.providers.models import ...` fails at 2.1.1.",
    [f"{NOTES}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",
     "git 1.2.4 ls-tree qiskit/providers/models (6 files); absent at 2.1.1"],
    "alias_removal", "import",
    [T("qiskit.providers.models")],
    "No direct replacement. Backend data comes from BackendV2 attributes and backend.target "
    "(1.2.4 table in qiskit/providers/__init__.py).",
    flag=True, info="No model-level replacement is given in the sources.")

# ---- result / qobj / assembler / scheduler / pulse ----------------------------
add(
    "The qiskit.result.mitigation module (LocalReadoutMitigator, CorrelatedReadoutMitigator and "
    "their utils) was removed in 2.0.0, after its deprecation in 1.3. Imports from it fail at 2.1.1.",
    [f"{NOTES}2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml",
     f"{NOTES}1.3/deprecate-mitigation-f5f6ef3233b3d726.yaml",
     "git 1.2.4 ls-tree qiskit/result/mitigation (5 files); absent at 2.1.1"],
    "alias_removal", "import",
    [T("qiskit.result.mitigation")],
    "The note names the external mthree package (qiskit-addon-mthree) and says there is no path in Qiskit.",
    flag=True, info="The replacement is external to Qiskit; its API is not in the sources read.")
add(
    "LocalReadoutMitigator, CorrelatedReadoutMitigator and BaseReadoutMitigator were removed from "
    "qiskit.result in 2.0.0 (qiskit/result/__init__.py at 2.1.1 no longer exports them).",
    [f"{NOTES}2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml",
     "git 1.2.4:qiskit/result/__init__.py exports; absent at 2.1.1"],
    "class_removal", "reference",
    [T("qiskit.result.LocalReadoutMitigator"), T("qiskit.result.CorrelatedReadoutMitigator"),
     T("qiskit.result.BaseReadoutMitigator"),
     T("qiskit.result.mitigation.local_readout_mitigator.LocalReadoutMitigator"),
     T("qiskit.result.mitigation.correlated_readout_mitigator.CorrelatedReadoutMitigator"),
     T("qiskit.result.mitigation.base_readout_mitigator.BaseReadoutMitigator")],
    "No Qiskit replacement; the note points to mthree.",
    flag=True, info="No in-Qiskit replacement; mthree is external.")
add(
    "The qiskit.qobj package was removed in 2.0.0 with the Qobj data model (QasmQobj, PulseQobj, "
    "QobjHeader, ...). Imports fail at 2.1.1. MeasLevel and MeasReturnType moved to qiskit.result.",
    [f"{NOTES}2.0/remove-assemble-2d5d9cea4ca504f5.yaml",
     f"{NOTES}2.0/remove-circuit-cruft-30740668cf2f04e0.yaml",
     "git 1.2.4 ls-tree qiskit/qobj; absent at 2.1.1"],
    "alias_removal", "import",
    [T("qiskit.qobj")],
    "Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> After: "
    "`from qiskit.result import MeasLevel, MeasReturnType` (note remove-qobj). Other Qobj classes have "
    "no replacement; transpiled circuits go to backend.run or primitives directly.",
    flag=True, info="Only the MeasLevel/MeasReturnType move has an explicit mapping.")
add(
    "The qiskit.assembler package was removed in 2.0.0 after deprecation in 1.2 (assemble, "
    "assemble_circuits, assemble_schedules, disassemble, RunConfig). Imports fail at 2.1.1.",
    [f"{NOTES}2.0/remove-assemble-2d5d9cea4ca504f5.yaml",
     "git 1.2.4 ls-tree qiskit/assembler; absent at 2.1.1"],
    "alias_removal", "import",
    [T("qiskit.assembler")],
    "No Qiskit replacement for the Qobj step. The note says the transpilation and primitives pipeline "
    "takes circuits directly.",
    flag=True, info="The note removes the need for Qobj but does not map each removed name.")
add(
    "The qiskit.scheduler and qiskit.pulse packages were removed in 2.0.0 (Pulse removal, after its "
    "deprecation in 1.3). Imports from either package fail at 2.1.1.",
    [f"{NOTES}2.0/remove-pulse-eb43f66499092489.yaml",
     f"{NOTES}1.3/deprecate-pulse-package-07a621be1db7fa30.yaml",
     "git 1.2.4 ls-tree qiskit/pulse and qiskit/scheduler; absent at 2.1.1"],
    "alias_removal", "import",
    [T("qiskit.scheduler"), T("qiskit.pulse")],
    "No replacement in Qiskit 2.x. The note says pulse is only available in Qiskit versions before 2.0 "
    "and the Qiskit Dynamics migration is on hold.",
    flag=True, info="No in-Qiskit replacement is given for pulse or scheduling.")
add(
    "qiskit.compiler.assemble, qiskit.compiler.schedule and qiskit.compiler.sequence were removed in "
    "2.0.0 (qiskit/compiler/__init__.py at 1.2.4 imports them; at 2.1.1 it only imports transpile).",
    [f"{NOTES}2.0/remove-schedule-sequence-a6249577da8d1c86.yaml",
     f"{NOTES}2.0/remove-assemble-2d5d9cea4ca504f5.yaml",
     "git 1.2.4:qiskit/compiler/__init__.py; 2.1.1:qiskit/compiler/__init__.py"],
    "method_removal", "reference",
    [T("qiskit.compiler.assemble"), T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence")],
    "assemble: pass the transpiled circuit to backend.run (the note says the Qobj step is unnecessary). "
    "schedule and sequence: no alternative is named in the sources.",
    flag=True, info="schedule and sequence have no replacement in the sources.")

# ---- target / backend pulse surfaces ------------------------------------------
add(
    "Target pulse-calibration methods were removed in 2.0.0: has_calibration, get_calibration, "
    "instruction_schedule_map and update_from_instruction_schedule_map (qiskit/transpiler/target.py "
    "at 1.2.4; no matches at 2.1.1).",
    [f"{NOTES}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",
     "git 1.2.4:qiskit/transpiler/target.py (defs at lines 461, 626, 878, 899)"],
    "method_removal", "reference",
    [T("qiskit.transpiler.Target", "has_calibration", True),
     T("qiskit.transpiler.Target", "get_calibration", True),
     T("qiskit.transpiler.Target", "instruction_schedule_map", True),
     T("qiskit.transpiler.Target", "update_from_instruction_schedule_map", True),
     T("qiskit.transpiler.target.Target", "has_calibration", True),
     T("qiskit.transpiler.target.Target", "get_calibration", True),
     T("qiskit.transpiler.target.Target", "instruction_schedule_map", True),
     T("qiskit.transpiler.target.Target", "update_from_instruction_schedule_map", True)],
    "No replacement in the sources; calibrations are removed with pulse.",
    flag=True, info="No replacement is named for pulse calibrations.")
add(
    "target_to_backend_properties was removed from qiskit/transpiler/target.py in 2.0.0 (1.2.4 line 1456; "
    "absent at 2.1.1), along with BackendProperties.",
    [f"{NOTES}2.0/remove-backend-props-transpiler-64aa771784084313.yaml",
     "git 1.2.4:qiskit/transpiler/target.py:1456"],
    "method_removal", "reference",
    [T("qiskit.transpiler.target.target_to_backend_properties")],
    "No replacement in the sources.",
    flag=True, info="The note removes the BackendProperties path without naming a replacement function.")
add(
    "BackendV2 pulse accessors were removed in 2.0.0: drive_channel, measure_channel, acquire_channel, "
    "control_channel and instruction_schedule_map (qiskit/providers/backend.py at 1.2.4 lines 488-572; "
    "absent at 2.1.1).",
    [f"{NOTES}2.0/remove-pulse-eb43f66499092489.yaml",
     "git 1.2.4:qiskit/providers/backend.py (defs at lines 488, 527, 542, 557, 572)"],
    "method_removal", "reference",
    [T("qiskit.providers.BackendV2", "drive_channel", True),
     T("qiskit.providers.BackendV2", "measure_channel", True),
     T("qiskit.providers.BackendV2", "acquire_channel", True),
     T("qiskit.providers.BackendV2", "control_channel", True),
     T("qiskit.providers.BackendV2", "instruction_schedule_map", True),
     T("qiskit.providers.backend.BackendV2", "drive_channel", True),
     T("qiskit.providers.backend.BackendV2", "measure_channel", True),
     T("qiskit.providers.backend.BackendV2", "acquire_channel", True),
     T("qiskit.providers.backend.BackendV2", "control_channel", True),
     T("qiskit.providers.backend.BackendV2", "instruction_schedule_map", True)],
    "No replacement in the sources.",
    flag=True, info="No replacement is named for the pulse accessors.")
add(
    "BasicSimulator.configuration was removed in 2.0.0 (deprecated in 1.3). It returned a BackendV1 "
    "BackendConfiguration. Use BackendV2 attributes and backend.target instead.",
    [f"{NOTES}2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",
     f"{NOTES}1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml",
     "git 1.2.4:qiskit/providers/basic_provider/basic_simulator.py:215; absent at 2.1.1"],
    "method_removal", "reference",
    [T("qiskit.providers.basic_provider.BasicSimulator", "configuration", False),
     T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "configuration", False)],
    "Before: `backend.configuration().n_qubits` -> After: `backend.num_qubits`. "
    "`backend.configuration().basis_gates` -> `backend.target.operation_names` (includes non-gate "
    "instructions). `backend.configuration().coupling_map` -> `backend.target.build_coupling_map()` "
    "(1.3 deprecation note table; both names exist at 2.1.1).")
add(
    "BasicSimulator.run_experiment was removed in 2.0.0. It took a QasmQobjExperiment, and the Qobj "
    "classes were removed.",
    [f"{NOTES}2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",
     "git 1.2.4:qiskit/providers/basic_provider/basic_simulator.py:586; absent at 2.1.1"],
    "method_removal", "reference",
    [T("qiskit.providers.basic_provider.BasicSimulator", "run_experiment", False),
     T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "run_experiment", False)],
    "No replacement in the sources; the input type is removed.",
    flag=True, info="No replacement is named.")

# ---- transpiler: parameters ---------------------------------------------------
add(
    "transpile lost the keyword parameters inst_map, backend_properties, instruction_durations and "
    "timing_constraints in 2.0.0 (1.2.4 signature at compiler/transpiler.py lines 41-69; 2.1.1 lines 36-61). "
    "A call that passes any of them fails with TypeError.",
    [f"{NOTES}2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",
     f"{NOTES}2.0/remove-backend-props-transpiler-64aa771784084313.yaml",
     f"{NOTES}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",
     "git 1.2.4:qiskit/compiler/transpiler.py; 2.1.1:qiskit/compiler/transpiler.py"],
    "optional_param_removal", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile")],
    "instruction_durations and timing_constraints: Target.from_configuration(..., instruction_durations=..., "
    "timing_constraints=...) (note remove-deprecated-transpile-args). backend_properties: pass a target "
    "(note remove-backend-props). inst_map: no replacement named (pulse removed).",
    flag=True, info="inst_map has no replacement in the sources; backend_properties is mapped only indirectly.")
add(
    "generate_preset_pass_manager lost inst_map, instruction_durations, backend_properties and "
    "timing_constraints in 2.0.0 (1.2.4 signature at preset_passmanagers/generate_preset_pass_manager.py "
    "lines 38-46; 2.1.1 has none of them).",
    [f"{NOTES}2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",
     f"{NOTES}2.0/remove-backend-props-transpiler-64aa771784084313.yaml",
     "git 1.2.4 and 2.1.1:qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.generate_preset_pass_manager")],
    "Same mapping as transpile: pass a Target built with Target.from_configuration.",
    flag=True, info="inst_map has no replacement in the sources.")
add(
    "The layout and unitary-synthesis passes stopped accepting backend-property arguments in 2.0.0: "
    "DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(coupling_map, properties) and "
    "UnitarySynthesis(backend_props). Each now takes target instead (1.2.4 __init__ signatures at "
    "transpiler/passes/layout/*.py and synthesis/unitary_synthesis.py; 2.1.1 lacks the old names).",
    [f"{NOTES}2.0/remove-backend-props-transpiler-64aa771784084313.yaml",
     "git 1.2.4 and 2.1.1: transpiler/passes/layout/dense_layout.py, vf2_layout.py, vf2_post_layout.py, "
     "synthesis/unitary_synthesis.py"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.DenseLayout", "__init__", False),
     T("qiskit.transpiler.passes.VF2Layout", "__init__", False),
     T("qiskit.transpiler.passes.VF2PostLayout", "__init__", False),
     T("qiskit.transpiler.passes.UnitarySynthesis", "__init__", False)],
    "Before: `DenseLayout(coupling_map, backend_prop=props)` -> After: `DenseLayout(coupling_map, target=target)`. "
    "The same substitution applies to the other three passes (note remove-backend-props-transpiler).")
add(
    "generate_routing_passmanager lost the backend_properties parameter in 2.0.0 (1.2.4 positional index 4; "
    "2.1.1 signature at preset_passmanagers/common.py has no such parameter).",
    [f"{NOTES}2.0/remove-backend-props-transpiler-64aa771784084313.yaml",
     "git 1.2.4 and 2.1.1:qiskit/transpiler/preset_passmanagers/common.py:273 and :279"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
    "Pass target, which the function already takes, instead of backend_properties.")
add(
    "InstructionProperties lost its calibration argument in 2.0.0 (1.2.4 target.py line 76; the name no "
    "longer appears in 2.1.1 qiskit/transpiler/target.py).",
    [f"{NOTES}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",
     "git 1.2.4:qiskit/transpiler/target.py:76"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.InstructionProperties", "__init__", False),
     T("qiskit.transpiler.target.InstructionProperties", "__init__", False)],
    "No replacement in the sources; calibration is removed with pulse.",
    flag=True, info="No replacement is named.")

# ---- circuit: calibrations, helpers, instructions ----------------------------
add(
    "QuantumCircuit.calibrations (property with setter) was removed in 2.0.0 with pulse support. "
    "It is absent at 2.1.1 (1.2.4 quantumcircuit.py line 1324).",
    [f"{NOTES}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",
     "git 1.2.4:qiskit/circuit/quantumcircuit.py:1324,1333"],
    "field_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "calibrations", False)],
    "No replacement in the sources.", flag=True, info="No replacement is named.")
add(
    "QuantumCircuit.has_calibration_for and QuantumCircuit.add_calibration were removed in 2.0.0 "
    "(1.2.4 quantumcircuit.py lines 1342 and 6464; no matches at 2.1.1).",
    [f"{NOTES}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",
     "git 1.2.4:qiskit/circuit/quantumcircuit.py"],
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "has_calibration_for", False),
     T("qiskit.circuit.QuantumCircuit", "add_calibration", False)],
    "No replacement in the sources.", flag=True, info="No replacement is named.")
add(
    "Pulse-calibration transpiler passes were removed in 2.0.0: PulseGates, ValidatePulseGates, "
    "RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition "
    "and NormalizeRXAngle. Each is absent from qiskit.transpiler.passes at 2.1.1.",
    [f"{NOTES}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",
     "git 1.2.4:qiskit/transpiler/passes/__init__.py and the defining modules"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.PulseGates"), T("qiskit.transpiler.passes.ValidatePulseGates"),
     T("qiskit.transpiler.passes.RXCalibrationBuilder"), T("qiskit.transpiler.passes.RZXCalibrationBuilder"),
     T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"),
     T("qiskit.transpiler.passes.EchoRZXWeylDecomposition"),
     T("qiskit.transpiler.passes.NormalizeRXAngle"),
     T("qiskit.transpiler.passes.calibration.pulse_gate.PulseGates"),
     T("qiskit.transpiler.passes.calibration.rx_builder.RXCalibrationBuilder"),
     T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder"),
     T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilderNoEcho"),
     T("qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition.EchoRZXWeylDecomposition"),
     T("qiskit.transpiler.passes.optimization.normalize_rx_angle.NormalizeRXAngle")],
    "No replacement in the sources; these are pulse-level passes.",
    flag=True, info="No replacement is named.")
add(
    "ASAPSchedule and ALAPSchedule were removed in 2.0.0. The replacements ASAPScheduleAnalysis and "
    "ALAPScheduleAnalysis are analysis passes (BaseScheduler), but the removed classes were transformation "
    "passes (BaseSchedulerTransform at 1.2.4).",
    [f"{NOTES}2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",
     "git 1.2.4:qiskit/transpiler/passes/scheduling/alap.py:22, asap.py:22; 2.1.1 scheduling/alap.py:20"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ASAPSchedule"), T("qiskit.transpiler.passes.ALAPSchedule"),
     T("qiskit.transpiler.passes.scheduling.asap.ASAPSchedule"),
     T("qiskit.transpiler.passes.scheduling.alap.ALAPSchedule")],
    "The note names ALAPScheduleAnalysis / ASAPScheduleAnalysis. Their usage differs (analysis writes to the "
    "property set), so the call site must be rewritten.",
    flag=True, info="Replacement is an analysis pass, the removed class was a transformation pass; no "
                    "Before -> After is given in the sources.")
add(
    "DynamicalDecoupling and AlignMeasures were removed in 2.0.0. The replacements are "
    "PadDynamicalDecoupling (BasePadding) and ConstrainedReschedule (AnalysisPass); the removed classes "
    "were TransformationPasses at 1.2.4.",
    [f"{NOTES}2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",
     f"{NOTES}2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",
     "git 1.2.4:qiskit/transpiler/passes/scheduling/dynamical_decoupling.py:30, alignments/align_measures.py:32"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.DynamicalDecoupling"), T("qiskit.transpiler.passes.AlignMeasures"),
     T("qiskit.transpiler.passes.scheduling.dynamical_decoupling.DynamicalDecoupling"),
     T("qiskit.transpiler.passes.scheduling.alignments.align_measures.AlignMeasures")],
    "The note maps DynamicalDecoupling -> PadDynamicalDecoupling and AlignMeasures -> ConstrainedReschedule. "
    "Both replacements have a different pass type from the removed classes, so the call site must be checked.",
    flag=True, info="Replacement pass types differ from the removed ones; no call-site mapping is given.")
add(
    "StochasticSwap was removed in 2.0.0, along with the built-in routing stage name \"stochastic\" "
    "(1.2.4 transpiler/passes/routing/stochastic_swap.py; absent at 2.1.1).",
    [f"{NOTES}2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",
     f"{NOTES}1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml",
     "git 2.1.1:qiskit/transpiler/passes/__init__.py (no StochasticSwap); "
     "2.1.1:qiskit/transpiler/passes/routing/sabre_swap.py:81"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.StochasticSwap"),
     T("qiskit.transpiler.passes.routing.stochastic_swap.StochasticSwap")],
    "transpile: routing_method=\"stochastic\" -> routing_method=\"sabre\" (2.0 note). Pass level: "
    "SabreSwap(coupling_map, heuristic=\"basic\") at 2.1.1 (sabre_swap.py:81). The 1.3 note's example "
    "passes backend.target as the first argument, which does not match the 2.1.1 SabreSwap signature.",
    flag=True, info="The 1.3 note's SabreSwap(backend.target, \"basic\") example does not match the 2.1.1 "
                    "signature (coupling_map first). The pass-level mapping needs confirming.")
add(
    "ConvertConditionsToIfOps was removed in 2.0.0. It converted Instruction.condition, which no longer "
    "exists in the data model.",
    [f"{NOTES}2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",
     f"{NOTES}2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml",
     f"{NOTES}1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml",
     "git 1.2.4:qiskit/transpiler/passes/utils/convert_conditions_to_if_ops.py"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ConvertConditionsToIfOps"),
     T("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops.ConvertConditionsToIfOps")],
    "No pass replacement. The note says to use IfElseOp directly, e.g. `with qc.if_test((qc.clbits[0], True)): qc.x(0)`.",
    flag=True, info="No pass-level replacement is given.")
add(
    "CXCancellation was removed in 2.0.0. The note says it is equivalent to InverseCancellation([CXGate()]); "
    "2.1.1 InverseCancellation.__init__(gates_to_cancel) is at inverse_cancellation.py:31. The equivalence is "
    "the note's claim and was not re-proved here.",
    [f"{NOTES}2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",
     "git 1.2.4:qiskit/transpiler/passes/optimization/cx_cancellation.py; 2.1.1:inverse_cancellation.py:31"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.CXCancellation"),
     T("qiskit.transpiler.passes.optimization.cx_cancellation.CXCancellation")],
    "Before: `CXCancellation()` -> After: `InverseCancellation([CXGate()])` (2.0 note).")
add(
    "The V1 primitive implementations Estimator, Sampler, BackendEstimator and BackendSampler were removed "
    "in 2.0.0 (deprecated in 1.2). Imports fail at 2.1.1; their modules (estimator.py, sampler.py, "
    "backend_estimator.py, backend_sampler.py) are gone.",
    [f"{NOTES}2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml",
     "git 1.2.4:qiskit/primitives/{estimator,sampler,backend_estimator,backend_sampler}.py; absent at 2.1.1"],
    "class_removal", "reference",
    [T("qiskit.primitives.Estimator"), T("qiskit.primitives.estimator.Estimator"),
     T("qiskit.primitives.Sampler"), T("qiskit.primitives.sampler.Sampler"),
     T("qiskit.primitives.BackendEstimator"), T("qiskit.primitives.backend_estimator.BackendEstimator"),
     T("qiskit.primitives.BackendSampler"), T("qiskit.primitives.backend_sampler.BackendSampler")],
    "The note names StatevectorEstimator / StatevectorSampler and BackendEstimatorV2 / BackendSamplerV2 as "
    "the V2 equivalents. The V2 run() input and result shapes differ, and no call-site mapping is in the sources.",
    flag=True, info="The V2 replacements are named, but the call-site change from the V1 run() shape is not given.")
add(
    "The non-versioned aliases BaseEstimator and BaseSampler were removed from qiskit.primitives in 2.0.0. "
    "The explicitly versioned BaseEstimatorV1 and BaseSamplerV1 remain.",
    [f"{NOTES}2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml",
     "git 1.2.4:qiskit/primitives/base/base_estimator.py:191; 2.1.1:qiskit/primitives/base/base_estimator.py:96 (BaseEstimatorV1)"],
    "alias_removal", "reference",
    [T("qiskit.primitives.BaseEstimator"), T("qiskit.primitives.BaseSampler")],
    "Before: `from qiskit.primitives import BaseEstimator` -> After: `from qiskit.primitives import BaseEstimatorV1` "
    "(and BaseSamplerV1 for BaseSampler).")
add(
    "The primitives helper functions init_circuit, init_observable and final_measurement_mapping were removed "
    "in 2.0.0 (qiskit/primitives/utils.py at 1.2.4 lines 36, 58, 87; absent at 2.1.1).",
    [f"{NOTES}2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml",
     "git 1.2.4:qiskit/primitives/utils.py"],
    "method_removal", "reference",
    [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"),
     T("qiskit.primitives.utils.final_measurement_mapping")],
    "Per the note: init_circuit -> QuantumCircuit.initialize; init_observable -> the SparsePauliOp constructor; "
    "final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout (both exist at 2.1.1). "
    "Those are not drop-in equivalents (the note only names them), so each call site needs review.",
    flag=True, info="Replacements exist but are not drop-in; the call-site change is not given beyond the names.")
add(
    "Instruction.condition, Instruction.duration, Instruction.unit (and the same on Gate) were removed in 2.0.0. "
    "The attributes were deprecated in 1.3 and are absent from qiskit/circuit/instruction.py at 2.1.1.",
    [f"{NOTES}2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",
     f"{NOTES}2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",
     f"{NOTES}1.3/deprecate-unit-duration-48b76c957bac5691.yaml",
     "git 1.2.4:qiskit/circuit/instruction.py:163,344,354"],
    "field_removal", "reference",
    [T("qiskit.circuit.Instruction", "condition", False), T("qiskit.circuit.Instruction", "duration", False),
     T("qiskit.circuit.Instruction", "unit", False), T("qiskit.circuit.Gate", "condition", False),
     T("qiskit.circuit.Gate", "duration", False), T("qiskit.circuit.Gate", "unit", False)],
    "condition: use IfElseOp (see the c_if mapping below). duration: set InstructionProperties.duration on the "
    "backend Target (note remove-deadweight).")
add(
    "Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed in 2.0.0 (deprecated in 1.3). "
    "They are absent at 2.1.1 (1.2.4 instruction.py:502, :630; instructionset.py:108).",
    [f"{NOTES}2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",
     f"{NOTES}1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml",
     "git 1.2.4:qiskit/circuit/instruction.py, qiskit/circuit/instructionset.py"],
    "method_removal", "reference",
    [T("qiskit.circuit.Instruction", "c_if", False), T("qiskit.circuit.Instruction", "condition_bits", False),
     T("qiskit.circuit.InstructionSet", "c_if", False)],
    "Before: `qc.x(0).c_if(0, 1)` -> After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)` "
    "(the 1.3 note's example; the note writes `expected.if_test`, which is a typo for `qc.if_test`).")
add(
    "Internal QuantumCircuit helpers were removed in 2.0.0 after their deprecation in 1.2: cast, "
    "qbit_argument_conversion, cbit_argument_conversion, cls_instances and cls_prefix (1.2.4 "
    "quantumcircuit.py lines 1431, 1449, 2321, 2342, 2377).",
    [f"{NOTES}2.0/remove-circuit-cruft-30740668cf2f04e0.yaml",
     "git 1.2.4:qiskit/circuit/quantumcircuit.py"],
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "cast", False),
     T("qiskit.circuit.QuantumCircuit", "qbit_argument_conversion", False),
     T("qiskit.circuit.QuantumCircuit", "cbit_argument_conversion", False),
     T("qiskit.circuit.QuantumCircuit", "cls_instances", False),
     T("qiskit.circuit.QuantumCircuit", "cls_prefix", False)],
    "No replacement; the note says these were never public API.",
    flag=True, info="No replacement; the note says they were internal.")
add(
    "The public qiskit.circuit.add_control module was removed in 2.0.0. add_control was not public API but "
    "clients could import it (1.2.4 qiskit/circuit/add_control.py:26). At 2.1.1 the function survives only as a "
    "private module, qiskit/circuit/_add_control.py:50, so the public import path fails.",
    [f"{NOTES}2.0/private-add_control-2367872c0f7136c4.yaml",
     "git 1.2.4:qiskit/circuit/add_control.py:26; 2.1.1:qiskit/circuit/_add_control.py:50"],
    "alias_removal", "import",
    [T("qiskit.circuit.add_control")],
    "Before: `add_control(SomeGate(...), ...)` -> After: `SomeGate(...).control(...)` (Gate.control, gate.py:105 at 2.1.1).")
add(
    "The qiskit.circuit.classicalfunction package was removed in 2.0.0. It contained ClassicalFunction, "
    "the BooleanExpression wrapper and the compiler errors (1.2.4 qiskit/circuit/classicalfunction/*.py). "
    "It depended on tweedledum.",
    [f"{NOTES}2.0/remove_classical_function-7d9057bc5c77d268.yaml",
     f"{NOTES}2.0/boolean_expression_update-39c19edbbe71ba0d.yaml",
     "git 1.2.4 ls-tree qiskit/circuit/classicalfunction (8 files); absent at 2.1.1"],
    "alias_removal", "import",
    [T("qiskit.circuit.classicalfunction")],
    "The note names PhaseOracleGate and BitFlipOracleGate (both exist at 2.1.1) as the alternatives; they are "
    "gate-level, not drop-in.",
    flag=True, info="The alternatives are named, but the sources give no per-API mapping. BooleanExpression itself "
                    "still exists at 2.1.1 as qiskit.synthesis.boolean.BooleanExpression, so that import is not broken.")
add(
    "PhaseOracle lost its synthesizer parameter in 2.0.0 and now accepts only a string expression "
    "(1.2.4 phase_oracle.py:51-56 has expression: Union[str, ClassicalElement], synthesizer, var_order; "
    "2.1.1 phase_oracle.py:52-56 has expression: str, var_order).",
    [f"{NOTES}2.0/boolean_expression_update-39c19edbbe71ba0d.yaml",
     "git 1.2.4 and 2.1.1:qiskit/circuit/library/phase_oracle.py"],
    "optional_param_removal", "call",
    [T("qiskit.circuit.library.PhaseOracle", "__init__", False),
     T("qiskit.circuit.library.phase_oracle.PhaseOracle", "__init__", False)],
    "Before: `PhaseOracle(expr, synthesizer=f)` -> After: `PhaseOracle(expr)`. A custom synthesizer has no "
    "replacement in the sources.",
    flag=True, info="A custom synthesizer has no replacement in the sources.")
add(
    "GenericBackendV2 lost the calibrate_instructions keyword in 2.0.0 (keyword-only at 1.2.4 generic_backend_v2.py:528; "
    "absent at 2.1.1 generic_backend_v2.py:86-97). A call that passes it raises TypeError.",
    [f"{NOTES}2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml",
     "git 1.2.4 and 2.1.1:qiskit/providers/fake_provider/generic_backend_v2.py"],
    "optional_param_removal", "call",
    [T("qiskit.providers.fake_provider.GenericBackendV2", "__init__", False),
     T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", "__init__", False)],
    "No replacement; pulse support is removed from GenericBackendV2.",
    flag=True, info="No replacement is named.",
    arg_filters={"keywords": ["calibrate_instructions"]})
add(
    "GenericBackendV2 lost the pulse_channels keyword in 2.0.0 (keyword-only at 1.2.4 generic_backend_v2.py:531; "
    "absent at 2.1.1). A call that passes it raises TypeError.",
    [f"{NOTES}2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml",
     "git 1.2.4 and 2.1.1:qiskit/providers/fake_provider/generic_backend_v2.py"],
    "optional_param_removal", "call",
    [T("qiskit.providers.fake_provider.GenericBackendV2", "__init__", False),
     T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", "__init__", False)],
    "No replacement; pulse support is removed from GenericBackendV2.",
    flag=True, info="No replacement is named.",
    arg_filters={"keywords": ["pulse_channels"]})
add(
    "The fake backends based on BackendV1 were removed in 2.0.0: FakeBackend, FakeQasmBackend, "
    "FakePulseBackend, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, "
    "Fake27QPulseV1, Fake127QPulseV1. GenericBackendV2 remains (1.2.4 fake_provider/__init__.py vs 2.1.1).",
    [f"{NOTES}2.0/remove-fake-v1-backends-b66bc47886702904.yaml",
     "git 1.2.4:qiskit/providers/fake_provider/__init__.py; 2.1.1 __init__ exports only GenericBackendV2"],
    "class_removal", "reference",
    [T("qiskit.providers.fake_provider.FakeBackend"), T("qiskit.providers.fake_provider.FakeQasmBackend"),
     T("qiskit.providers.fake_provider.FakePulseBackend"), T("qiskit.providers.fake_provider.FakeOpenPulse2Q"),
     T("qiskit.providers.fake_provider.FakeOpenPulse3Q"), T("qiskit.providers.fake_provider.Fake1Q"),
     T("qiskit.providers.fake_provider.Fake5QV1"), T("qiskit.providers.fake_provider.Fake20QV1"),
     T("qiskit.providers.fake_provider.Fake7QPulseV1"), T("qiskit.providers.fake_provider.Fake27QPulseV1"),
     T("qiskit.providers.fake_provider.Fake127QPulseV1"),
     T("qiskit.providers.fake_provider.fake_backend.FakeBackend"),
     T("qiskit.providers.fake_provider.fake_qasm_backend.FakeQasmBackend"),
     T("qiskit.providers.fake_provider.fake_pulse_backend.FakePulseBackend"),
     T("qiskit.providers.fake_provider.fake_openpulse_2q.FakeOpenPulse2Q"),
     T("qiskit.providers.fake_provider.fake_openpulse_3q.FakeOpenPulse3Q"),
     T("qiskit.providers.fake_provider.fake_1q.Fake1Q")],
    "Before: a Fake*V1 backend in tests -> After: `GenericBackendV2(num_qubits=...)` (note remove-fake-v1-backends). "
    "The simulated behaviour and calibration data of the removed backends are not reproduced by GenericBackendV2.",
    flag=True, info="GenericBackendV2 is the named replacement, but there is no per-class mapping and the "
                    "backend data differs.")
add(
    "qiskit.utils.deprecate_function and qiskit.utils.deprecate_arguments were removed in 2.0.0 "
    "(1.2.4 utils/deprecation.py:208, :280; 2.1.1 utils/deprecation.py has only deprecate_func and deprecate_arg).",
    [f"{NOTES}2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml",
     "git 1.2.4 and 2.1.1:qiskit/utils/deprecation.py"],
    "method_removal", "reference",
    [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments"),
     T("qiskit.utils.deprecation.deprecate_function"), T("qiskit.utils.deprecation.deprecate_arguments")],
    "deprecate_function -> deprecate_func (note). deprecate_arguments -> deprecate_arg, which decorates one "
    "argument at a time and has a different signature.",
    flag=True, info="deprecate_arguments -> deprecate_arg changes the decorator's signature; not compared here.")

# ---- default-value changes and added keywords -------------------------------
add(
    "The default optimization level used by transpile when none is given changed from 1 to 2. At 1.2.4, "
    "compiler/transpiler.py:312-315 reads transpile_optimization_level with default 1; at 2.1.1 "
    "compiler/transpiler.py:251-254 uses default 2. The signature's optimization_level default None is unchanged.",
    [f"{NOTES}1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml",
     "git 1.2.4:qiskit/compiler/transpiler.py:312-315; 2.1.1:qiskit/compiler/transpiler.py:251-254"],
    "default_value_change", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile")],
    "Pass optimization_level=1 explicitly to keep the old behaviour. The note adds that level 1 gives a trivial "
    "layout, which level 2 does not reproduce unless layout_method=\"trivial\" or initial_layout is set.",
    arg_filters={"omits": [{"name": "optimization_level", "position": 16}]})
add(
    "transpile gained qubits_initially_zero (default True); the note is in the 1.3 release folder and the parameter is in the 2.1.1 signature. With the default, transpile assumes the qubits "
    "start in |0>, which changes results for circuits with ancillas that are not in |0>.",
    [f"{NOTES}1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml",
     "git 2.1.1:qiskit/compiler/transpiler.py:60"],
    "optional_param_addition", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile")],
    "Pass qubits_initially_zero=False when the circuit's qubits do not start in |0>.")
add(
    "SolovayKitaev's recursion_degree default changed from 3 to 5 (1.2.4 solovay_kitaev_synthesis.py:136 vs "
    "2.1.1:137). A keyword-only depth=12 was added. The 2.1.1 signature has no reps parameter, so the note's "
    "reps=5 claim is not in the source; only the recursion_degree change is confirmed.",
    [f"{NOTES}2.1/sk-rust-cfd5b85115e7e858.yaml",
     "git 1.2.4:qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py:134-138; "
     "2.1.1:qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py:135-142"],
    "default_value_change", "call",
    [T("qiskit.transpiler.passes.SolovayKitaev", "__init__", False),
     T("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev", "__init__", False)],
    "Pass recursion_degree=3 explicitly to keep the old depth of recursion.",
    arg_filters={"omits": [{"name": "recursion_degree", "position": 0}]})
add(
    "qpy.dump's default version changed from 12 (QPY_VERSION at 1.2.4) to 15 (2.1.1 common.py:26). The minimum version "
    "that dump can write is now QPY_COMPATIBILITY_VERSION = 13 (2.1.1 common.py:27), so versions below 13 raise.",
    [f"{NOTES}2.1/annotation-frameworkd-d9f86b90720359b5.yaml",
     f"{NOTES}2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",
     "git 1.2.4:qiskit/qpy/common.py:28-29; 2.1.1:qiskit/qpy/common.py:26-27; qiskit/qpy/interface.py:76,78"],
    "default_value_change", "call",
    [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
    "Pass version= explicitly. Values below 13 are not writable at 2.1.1.",
    arg_filters={"omits": [{"name": "version", "position": 4}]})
add(
    "qpy.dump's use_symengine default changed from True to False (1.2.4 interface.py:80; 2.1.1 interface.py:82). "
    "This is a source-only change, not in the release notes read.",
    ["git 1.2.4:qiskit/qpy/interface.py:76-82; 2.1.1:qiskit/qpy/interface.py:78-85"],
    "default_value_change", "call",
    [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
    "Pass use_symengine explicitly if the old payload encoding matters.",
    flag=True, info="The effect of use_symengine on payloads at QPY 13+ was not established from the sources read.",
    arg_filters={"omits": [{"name": "use_symengine", "position": 3}]})
add(
    "generate_routing_passmanager's seed_transpiler default changed from None to -1 in 2.0.0 "
    "(1.2.4 common.py:273-283: seed_transpiler at position 5; 2.1.1 common.py:279: position 4).",
    [f"{NOTES}2.0/vf2-order-3ef2b4ca5ebd0588.yaml",
     "git 1.2.4:qiskit/transpiler/preset_passmanagers/common.py:273; 2.1.1:common.py:279"],
    "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
    "Pass seed_transpiler=None explicitly to restore the old default (note vf2-order).",
    arg_filters={"omits": [{"name": "seed_transpiler", "position": 5}]})
add(
    "circuit_drawer and QuantumCircuit.draw changed idle_wires from True by default to \"auto\" in 2.0.0. "
    "With \"auto\", idle wires are hidden when the circuit has a layout (1.2.4 visualization/circuit/"
    "circuit_visualization.py:206,222; 2.1.1 lines 210,226-230).",
    [f"{NOTES}2.0/closes_12361-d3ea2c442a4a74a7.yaml",
     "git 1.2.4 and 2.1.1:qiskit/visualization/circuit/circuit_visualization.py"],
    None, "call",
    [T("qiskit.visualization.circuit_drawer"), T("qiskit.circuit.QuantumCircuit", "draw", False)],
    "Pass idle_wires=True explicitly to keep all wires shown (note closes_12361).",
    arg_filters={"omits": [{"name": "idle_wires"}]})
add(
    "QuantumCircuit.measure_active names the creg \"meas\" instead of \"measure\" in 2.0.0 (1.2.4 "
    "quantumcircuit.py:3907-3930 uses \"measure\"; 2.1.1 quantumcircuit.py:4340 uses \"meas\").",
    [f"{NOTES}2.0/closes_12345-2356fd2d919e3f4a.yaml",
     "git 1.2.4 and 2.1.1:qiskit/circuit/quantumcircuit.py measure_active"],
    None, "call",
    [T("qiskit.circuit.QuantumCircuit", "measure_active", False)],
    "Before: code that looks up the creg named \"measure\" -> After: use \"meas\".")
add(
    "BlueprintCircuit.copy_empty_like returns a plain QuantumCircuit in 2.0.0 (1.2.4 blueprintcircuit.py:265 "
    "inherits the blueprint type; 2.1.1 blueprintcircuit.py:281-298 returns QuantumCircuit). copy() still returns a BlueprintCircuit.",
    [f"{NOTES}2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml",
     "git 2.1.1:qiskit/circuit/library/blueprintcircuit.py:281-298"],
    None, "call",
    [T("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like", False)],
    "Use copy() where a BlueprintCircuit is needed.")
add(
    "DAGCircuit.control_flow_op_nodes always returns a list in 2.0.0 (empty list instead of None). "
    "2.1.1 crates/circuit/src/dag_circuit.rs:3242 returns Vec.",
    [f"{NOTES}2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml",
     "git 2.1.1:crates/circuit/src/dag_circuit.rs:3242"],
    None, "call",
    [T("qiskit.dagcircuit.DAGCircuit", "control_flow_op_nodes", False)],
    "Replace `is None` checks with a truthiness check (`if not nodes:`), which works on both versions (note snippet).")
add(
    "ParameterExpression.sympify returns a raw SymPy object in 2.1.1 (qiskit/circuit/parameterexpression.py:669, "
    "docstring 'Return symbolic expression as a raw Sympy object'). At 1.2.4 it preferred Symengine.",
    [f"{NOTES}2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",
     "git 1.2.4:qiskit/circuit/parameterexpression.py:542; 2.1.1:parameterexpression.py:669, parameter.py:185"],
    None, "call",
    [T("qiskit.circuit.ParameterExpression", "sympify", False), T("qiskit.circuit.Parameter", "sympify", False)],
    "Before: a Symengine object from sympify(). After: `symengine.sympify(expr.sympify())` (note snippet).")
add(
    "CircuitInstruction.params no longer contains the unitary matrix for a UnitaryGate (2.1.1 keeps it in "
    "CircuitInstruction.matrix, circuit_instruction.rs:214). The note's replacement names both accessors.",
    [f"{NOTES}2.0/unitary-gate-rs-e51f0928d053accd.yaml",
     "git 2.1.1:crates/circuit/src/circuit_instruction.rs:214"],
    None, "read",
    [T("qiskit.circuit.CircuitInstruction", "params", False)],
    "Before: `inst.params[0]` for a unitary -> After: `inst.matrix` or `inst.operation.params` (note).")
add(
    "DAGNode.sort_key was removed in 2.0.0. It was a public attribute of the Rust DAGNode at 1.2.4 "
    "(crates/circuit/src/dag_node.rs:72); 2.1.1 has no such attribute.",
    [f"{NOTES}2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml",
     "git 1.2.4:crates/circuit/src/dag_node.rs:72; 2.1.1: no sort_key on dag_node.rs"],
    "field_removal", "reference",
    [T("qiskit.dagcircuit.DAGNode", "sort_key", False), T("qiskit.dagcircuit.DAGOpNode", "sort_key", False)],
    "Recompute the key from the node as in the note's get_sort_key snippet.")
add(
    "DAGOpNode.op: assigning to the attribute no longer changes the DAG (1.3 note). At 2.1.1, set_op "
    "(crates/circuit/src/dag_node.rs:287) only updates the node's own instruction record.",
    [f"{NOTES}1.3/dag-oxide-60b3d7219cb21703.yaml",
     "git 2.1.1:crates/circuit/src/dag_node.rs:287"],
    None, "write",
    [T("qiskit.dagcircuit.DAGOpNode", "op", False)],
    "Before: `for node in dag.op_nodes(): node.op = new_op` -> After: `dag.substitute_node(node, new_op)` (note).")
add(
    "Result's constructor is keyword-only in 2.1.1 (qiskit/result/result.py:44-46 has `self, *,`; 1.2.4 took "
    "backend_name, backend_version, qobj_id, ... positionally). Positional calls raise TypeError.",
    [f"{NOTES}2.0/remove-assemble-2d5d9cea4ca504f5.yaml",
     "git 1.2.4:qiskit/result/result.py:44; 2.1.1:qiskit/result/result.py:44-46"],
    None, "call",
    [T("qiskit.result.Result", "__init__", False)],
    "Pass every argument as a keyword, e.g. Result(backend_name=..., ...) (note remove-assemble).")

# ---- environment --------------------------------------------------------------
add(
    "Qiskit 2.0 dropped 32-bit platforms: Linux i686 and 32-bit Windows. Qiskit 2.x needs a 64-bit platform.",
    [f"{NOTES}2.0/64-bit-only-4132f330ec7804b3.yaml"],
    None, "environment", [], "Run on a 64-bit platform or stay on Qiskit 1.x.")
add(
    "Minimum Python version is 3.9: pyproject.toml requires-python was >=3.8 at 1.2.4 and is >=3.9 at 2.1.1. "
    "The change came in 1.3 (3.8 dropped).",
    [f"{NOTES}1.3/py3.9-min-now-c9781484a0eb288e.yaml",
     "git 1.2.4:pyproject.toml:8 (>=3.8); 2.1.1:pyproject.toml:8 (>=3.9)"],
    None, "environment", [], "Use Python 3.9 or later.")
add(
    "sympy is no longer a required dependency (2.1.0). It is in the optional extras of 2.1.1 pyproject.toml, not in "
    "requirements.txt (1.2.4 requirements.txt had sympy>=1.3). The functions that need it raise MissingOptionalLibraryError "
    "when sympy is absent (ParameterExpression.sympify, array_to_latex, Operator.draw, TemplateOptimization, SparsePauliOp.simplify).",
    [f"{NOTES}2.1/no-sympy-19687d5ca814042c.yaml",
     "git 1.2.4:requirements.txt; 2.1.1:requirements.txt and pyproject.toml extras"],
    None, "environment", [], "Install sympy explicitly if those functions are used.")
add(
    "symengine is no longer a core dependency (2.1.0; 1.2.4 requirements.txt pinned symengine>=0.11,<0.14). It is still "
    "needed to load QPY v10-12 payloads that use symengine expressions, and qpy.load raises MissingOptionalLibrary otherwise.",
    [f"{NOTES}2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",
     f"{NOTES}2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",
     "git 1.2.4:requirements.txt; 2.1.1:requirements.txt"],
    None, "environment", [], "Install symengine (0.11 or 0.13) to load QPY v10-12 payloads that need it.")
add(
    "python-dateutil is no longer a dependency of Qiskit (2.1.0; 1.2.4 requirements.txt had python-dateutil>=2.8.0). "
    "Code that relied on it being installed transitively must install it itself.",
    [f"{NOTES}2.1/no-dateutil-ca2ca5f5a75fbb22.yaml",
     "git 1.2.4:requirements.txt; 2.1.1:requirements.txt"],
    None, "environment", [], "Add python-dateutil to the client's own dependencies if it is imported.")
add(
    "Python 3.9 support is deprecated from 2.1.0 and will be removed in Qiskit 2.3.0 (not yet in effect at 2.1.1).",
    [f"{NOTES}2.1/deprecate-3.9-b0c1d363a38cafbd.yaml"],
    None, "environment", [], "Plan a move to Python 3.10 or later before Qiskit 2.3.")
add(
    "Building Qiskit from source needs Rust 1.79 or later (2.0.0; was 1.70 in the 1.x series).",
    [f"{NOTES}2.0/bump-msrv-f655886d03b493f2.yaml"],
    None, "environment", [], "Use Rust 1.79 or later when building from source.")

# ---- candidates rejected at verification (kept here for the record) -----------
REJECTED = {}


def reject(description, reason, usage, targets, bc_type=None):
    REJECTED[len(ENTRIES)] = reason
    ENTRIES.append(bc(description, ["git 1.2.4 and 2.1.1 clones (source check; see RequireInfo)"],
                      bc_type, usage, targets, "No Before -> After: rejected at verification.",
                      flag=True, info=REJECTED_NOTE + reason))


reject(
    "Bit and Register can no longer be subclassed or instantiated directly in 2.0.0 (add-bit-register-rust note).",
    "source contradicts the note: crates/circuit/src/bit.rs:157 and :386/:643 still declare the pyclasses with "
    "`subclass` at 2.1.1, so subclassing is not removed by source.",
    "subclass", [T("qiskit.circuit.Bit"), T("qiskit.circuit.Register")])
reject(
    "BooleanExpression is said to be removed in 2.0.0 (boolean_expression_update note).",
    "the source still has qiskit/synthesis/boolean/boolean_expression.py and exports its BooleanExpression at 2.1.1; "
    "only the classicalfunction copy was removed (covered by the classicalfunction BC).",
    "import", [T("qiskit.synthesis.boolean.BooleanExpression")])
reject(
    "The timeline drawer requires a target argument in 2.0.0 (closes-note for timeline drawer).",
    "2.1.1 timeline/interface.py draw() has target: Optional[Target] = None, so it is optional by signature; the "
    "'requires' wording was not confirmed by reading the raise path.",
    "call", [T("qiskit.visualization.timeline.draw")])
reject(
    "PadDelay and PadDynamicalDecoupling require target or durations in 2.0.0 (remove-stretch note).",
    "the constructors at 1.2.4 and 2.1.1 have identical signatures (target and durations are both optional); the "
    "TranspilerError raises in base_padding.py are about scheduling order, not the constructor.",
    "call", [T("qiskit.transpiler.passes.PadDelay", "__init__", False)])
reject(
    "DAGNode.dag argument removal (removal_13022 note).",
    "the dag argument is not present at 1.2.4 (dagnode.py has no such parameter), so it was not removed within "
    "1.2.4 -> 2.1.1.",
    "call", [T("qiskit.dagcircuit.DAGOpNode", "__init__", False)])
reject(
    "qiskit.visualization.pulse_drawer was removed in 2.0.0 (pulse removal).",
    "no `def pulse_drawer` at 1.2.4 under qiskit/visualization (search returned nothing), so its 1.2.4 location was "
    "not established.",
    "reference", [T("qiskit.visualization.pulse_drawer")])

# ---- write candidates and final --------------------------------------------------
candidate = {"breaking_changes": []}
for i, entry in enumerate(ENTRIES):
    row = {"Id": i, "Reference": entry["Reference"], "BC_description": entry["BC_description"],
           "bc_type": entry["bc_type"], "Changed_object": entry["Changed_object"],
           "Adaptation_method": entry["Adaptation_method"], "RequireInfo": entry["RequireInfo"],
           "RequireInfoFlag": entry["RequireInfoFlag"]}
    candidate["breaking_changes"].append(row)

final_rows = []
for i, entry in enumerate(ENTRIES):
    if i in REJECTED:
        continue
    row = {"Id": len(final_rows), "Reference": entry["Reference"], "BC_description": entry["BC_description"],
           "bc_type": entry["bc_type"], "Changed_object": entry["Changed_object"],
           "Adaptation_method": entry["Adaptation_method"], "RequireInfo": entry["RequireInfo"],
           "RequireInfoFlag": entry["RequireInfoFlag"]}
    final_rows.append(row)

for name, obj in (("bc_candidate_list.json", candidate), ("bc_final_list.json", {"breaking_changes": final_rows})):
    with open(WORK / name, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
print(f"candidates={len(candidate['breaking_changes'])} rejected={len(REJECTED)} final={len(final_rows)}")
