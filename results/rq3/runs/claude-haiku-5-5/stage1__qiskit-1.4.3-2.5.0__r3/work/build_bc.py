"""Build bc_final_list.json for qiskit 1.4.3 -> 2.5.0 (Stage 1 scratch script)."""

import json
import sys

OUT = sys.argv[1]

BCS = []


def T(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        # Member targets must state whether untraced receivers also match. Constructors and
        # classmethods called on the class name have no untraced receiver to speak of.
        if uncertain is None:
            uncertain = member not in ("__init__", "from_configuration")
        t["uncertain"] = bool(uncertain)
    return t


def add(ref, desc, bc_type, ctype, targets=None, filt=None, adapt="", req=None, info=""):
    obj = {"type": ctype}
    if targets is not None:
        obj["targets"] = targets
    if filt is not None:
        obj["argFilters"] = filt
    BCS.append(
        {
            "Id": len(BCS),
            "Reference": ref,
            "BC_description": desc,
            "bc_type": bc_type,
            "Changed_object": obj,
            "Adaptation_method": adapt,
            "RequireInfoFlag": bool(req),
            "RequireInfo": info if req else "",
        }
    )


N20 = "releasenotes/notes/2.0/"
N21 = "releasenotes/notes/2.1/"
N22 = "releasenotes/notes/2.2/"
N23 = "releasenotes/notes/2.3/"
N24 = "releasenotes/notes/2.4/"
N25 = "releasenotes/notes/2.5/"
SRC = "source: 1.4.3 tree present, 2.5.0 tree absent (git grep / git ls-tree)"

TRANSPILE = [
    T("qiskit.transpile"),
    T("qiskit.compiler.transpile"),
    T("qiskit.compiler.transpiler.transpile"),
]
GPM = [
    T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),
]

# 0 ---------------------------------------------------------------------------
add(
    [N20 + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", SRC,
     "qiskit/providers/backend.py@1.4.3:42 (BackendV1); qiskit/providers/backend_compat.py@1.4.3 (BackendV2Converter)"],
    "BackendV1 was removed in 2.0.0 after its 1.2.0 deprecation, together with BackendV2Converter and "
    "the backend_compat module. In 1.4.3 both are exported from qiskit.providers; in 2.5.0 qiskit/providers has no "
    "backend_compat.py and qiskit.providers.__init__ no longer names BackendV1. BackendSamplerV2 and "
    "BackendEstimatorV2, transpile() and generate_preset_pass_manager() no longer accept BackendV1 input.",
    "class_removal", "reference",
    [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1"),
     T("qiskit.providers.BackendV2Converter"), T("qiskit.providers.backend_compat.BackendV2Converter")],
    adapt="Before: class MyBackend(BackendV1) / BackendV2Converter(old_backend). After: implement "
          "qiskit.providers.BackendV2 (target, run, _default_options). The per-access mapping is in the 1.4.3 "
          "docs table 'Migrating from BackendV1 to BackendV2' (qiskit/providers/__init__.py). No "
          "BackendV2Converter replacement exists in 2.5.0.",
    req=True,
    info="The sources give no single before/after: the BackendV2 implementation depends on the provider's "
         "own backend class. The migration table was not transcribed; BackendV2Converter has no replacement.",
)

# 1 ---------------------------------------------------------------------------
add(
    [N20 + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", N20 + "remove-backend-props-transpiler-64aa771784084313.yaml", SRC,
     "qiskit/providers/models/*@1.4.3 (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, "
     "GateConfig, GateProperties, Command, Nduv, UchannelLO, QasmBackendConfiguration, PulseBackendConfiguration, "
     "JobStatus)"],
    "The qiskit.providers.models package (the BackendV1 data model: BackendConfiguration, BackendProperties, "
    "BackendStatus, PulseDefaults, GateConfig, GateProperties, Command, UchannelLO, Nduv and related classes) "
    "was removed in 2.0.0. Its directory has 6 files at 1.4.3 and none at 2.5.0.",
    None, "import", [T("qiskit.providers.models")],
    adapt="Before: from qiskit.providers.models import BackendProperties. After: no direct replacement. "
          "Per-instruction properties (gate errors, durations) go on a Target: Target.add_instruction(gate, "
          "{qargs: InstructionProperties(duration=..., error=...)}) and the Target is passed as target=.",
)

# 2 ---------------------------------------------------------------------------
add(
    [N20 + "remove_provider_abc-87b611c223311a40.yaml", SRC,
     "qiskit/providers/provider.py@1.4.3:21,42 (Provider, ProviderV1)"],
    "The abstract base classes Provider and ProviderV1 (deprecated since 1.1.0) were removed in 2.0.0. "
    "qiskit/providers/provider.py and the names in qiskit.providers are gone at 2.5.0.",
    "class_removal", "reference",
    [T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1"),
     T("qiskit.providers.provider.Provider"), T("qiskit.providers.provider.ProviderV1")],
    adapt="Before: class MyProvider(ProviderV1): ... After: class MyProvider: (drop the base). Keep a "
          "get_backend(name=None, **kwargs) method if callers use it; the release note gives an example that "
          "calls self.backends(name, **kwargs) and raises QiskitBackendNotFoundError when the match count is not 1.",
)

# 3 ---------------------------------------------------------------------------
add(
    [N20 + "remove-fake-v1-backends-b66bc47886702904.yaml", SRC,
     "qiskit/providers/fake_provider/__init__.py@1.4.3 (FakeBackend ... Fake127QPulseV1); backends_v1/ directory (24 files at 1.4.3)"],
    "All BackendV1-based fake backends were removed in 2.0.0: the base classes FakeBackend, FakeQasmBackend, "
    "FakePulseBackend; the special backends Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q; and the legacy "
    "Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. fake_provider at 2.5.0 exports only "
    "GenericBackendV2.",
    "class_removal", "reference",
    [T("qiskit.providers.fake_provider.FakeBackend"), T("qiskit.providers.fake_provider.FakeQasmBackend"),
     T("qiskit.providers.fake_provider.FakePulseBackend"), T("qiskit.providers.fake_provider.Fake1Q"),
     T("qiskit.providers.fake_provider.FakeOpenPulse2Q"), T("qiskit.providers.fake_provider.FakeOpenPulse3Q"),
     T("qiskit.providers.fake_provider.Fake5QV1"), T("qiskit.providers.fake_provider.Fake20QV1"),
     T("qiskit.providers.fake_provider.Fake7QPulseV1"), T("qiskit.providers.fake_provider.Fake27QPulseV1"),
     T("qiskit.providers.fake_provider.Fake127QPulseV1"),
     T("qiskit.providers.fake_provider.fake_backend.FakeBackend"),
     T("qiskit.providers.fake_provider.fake_qasm_backend.FakeQasmBackend"),
     T("qiskit.providers.fake_provider.fake_pulse_backend.FakePulseBackend"),
     T("qiskit.providers.fake_provider.backends_v1")],
    adapt="Before: from qiskit.providers.fake_provider import Fake5QV1; backend = Fake5QV1(). After: "
          "from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5, "
          "coupling_map=...). The release note says tests moved to GenericBackendV2 for simulated run().",
    req=True,
    info="GenericBackendV2 is a different constructor: it does not reproduce the recorded device data (conf/props "
         "JSON) of the removed fakes. No one-to-one mapping from a named fake to GenericBackendV2 arguments is in the sources.",
)

# 4 ---------------------------------------------------------------------------
add(
    [N20 + "remove-v1-primitive-impl-65ef9518013a1778.yaml", SRC,
     "qiskit/primitives/__init__.py@1.4.3:451-477 (Estimator, Sampler, BackendEstimator, BackendSampler); "
     "estimator.py, sampler.py, backend_estimator.py, backend_sampler.py absent at 2.5.0"],
    "The Primitive V1 implementations were removed in 2.0.0: Estimator, Sampler, BackendEstimator and "
    "BackendSampler (deprecated in 1.2). At 2.5.0 qiskit.primitives exports StatevectorEstimator, "
    "StatevectorSampler, BackendEstimatorV2 and BackendSamplerV2 in their place; the module files estimator.py, "
    "sampler.py, backend_estimator.py and backend_sampler.py are gone.",
    "class_removal", "reference",
    [T("qiskit.primitives.Estimator"), T("qiskit.primitives.Sampler"),
     T("qiskit.primitives.BackendEstimator"), T("qiskit.primitives.BackendSampler"),
     T("qiskit.primitives.estimator.Estimator"), T("qiskit.primitives.sampler.Sampler"),
     T("qiskit.primitives.backend_estimator.BackendEstimator"),
     T("qiskit.primitives.backend_sampler.BackendSampler")],
    adapt="Before: from qiskit.primitives import Estimator; est = Estimator(). After: from qiskit.primitives "
          "import StatevectorEstimator (Estimator), StatevectorSampler (Sampler), BackendEstimatorV2 "
          "(BackendEstimator), BackendSamplerV2 (BackendSampler), as the 2.0.0 note maps them.",
    req=True,
    info="The V2 primitives take PUBs and return a different result container; the release note calls them "
         "'V2 equivalents' but this is not a drop-in. The run/result code of each client must be rewritten.",
)

# 5 ---------------------------------------------------------------------------
add(
    [N20 + "remove-v1-primitive-impl-65ef9518013a1778.yaml", SRC,
     "qiskit/primitives/__init__.py@1.4.3:454,457 (BaseEstimator, BaseSampler); BaseEstimatorV1 and BaseSamplerV1 kept at 2.5.0"],
    "The non-versioned type aliases BaseEstimator and BaseSampler (aliases of BaseEstimatorV1 and BaseSamplerV1) "
    "were removed in 2.0.0. The versioned BaseEstimatorV1 and BaseSamplerV1 remain.",
    "alias_removal", "reference",
    [T("qiskit.primitives.BaseEstimator"), T("qiskit.primitives.BaseSampler")],
    adapt="Before: from qiskit.primitives import BaseEstimator. After: from qiskit.primitives import "
          "BaseEstimatorV1 (or BaseSamplerV1). Only type annotations and isinstance checks are affected.",
)

# 6 ---------------------------------------------------------------------------
add(
    [N20 + "remove-v1-primitive-impl-65ef9518013a1778.yaml", SRC,
     "qiskit/primitives/utils.py@1.4.3:36 (init_circuit), :58 (init_observable), :87 (final_measurement_mapping)"],
    "The utility functions init_circuit, init_observable and final_measurement_mapping, used only by the "
    "removed V1 primitives, were removed in 2.0.0. They are absent from the 2.5.0 tree.",
    "method_removal", "reference",
    [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"),
     T("qiskit.primitives.utils.final_measurement_mapping")],
    adapt="init_circuit(state) -> QuantumCircuit(...).initialize(state). init_observable(op) -> "
          "SparsePauliOp(op) constructor. final_measurement_mapping(circuit) -> QuantumCircuit.layout with "
          "SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping (release note).",
)

# 7 ---------------------------------------------------------------------------
add(
    [N20 + "remove-stochastic-swap-88e2d6be4c0d5713.yaml", SRC,
     "qiskit/transpiler/passes/routing/stochastic_swap.py@1.4.3:48 (StochasticSwap)"],
    "StochasticSwap, deprecated in 1.3.0, was removed in 2.0.0, together with the built-in routing stage plugin "
    "name 'stochastic'.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.StochasticSwap"), T("qiskit.transpiler.passes.routing.StochasticSwap"),
     T("qiskit.transpiler.passes.routing.stochastic_swap.StochasticSwap")],
    adapt="Before: transpile(qc, routing_method='stochastic', ...). After: transpile(qc, routing_method='sabre', ...) "
          "(the note's example; SabreSwap is the replacement).",
)

# 8 ---------------------------------------------------------------------------
add(
    [N20 + "remove_cxcancellation_11937-1d225c4331b7b4e2.yaml", SRC,
     "qiskit/transpiler/passes/optimization/cx_cancellation.py@1.4.3:20 (CXCancellation)"],
    "CXCancellation was removed in 2.0.0. It was deprecated in favour of InverseCancellation, which is "
    "semantically equivalent to InverseCancellation([CXGate()]).",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.CXCancellation"), T("qiskit.transpiler.passes.optimization.CXCancellation"),
     T("qiskit.transpiler.passes.optimization.cx_cancellation.CXCancellation")],
    adapt="Before: CXCancellation(). After: InverseCancellation([CXGate()]) (release note states equivalence).",
)

# 9 ---------------------------------------------------------------------------
add(
    [N20 + "drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", SRC,
     "qiskit/transpiler/passes/scheduling/asap.py@1.4.3:22, alap.py@1.4.3:22"],
    "The deprecated scheduling transpiler passes ASAPSchedule and ALAPSchedule were removed in 2.0.0. "
    "ASAPScheduleAnalysis and ALAPScheduleAnalysis are in the 2.5.0 tree.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ASAPSchedule"), T("qiskit.transpiler.passes.ALAPSchedule"),
     T("qiskit.transpiler.passes.scheduling.asap.ASAPSchedule"),
     T("qiskit.transpiler.passes.scheduling.alap.ALAPSchedule")],
    adapt="Before: ALAPSchedule(durations). After: ALAPScheduleAnalysis(durations) / ASAPScheduleAnalysis(durations) "
          "(release note 2.0.0, drop-legacy-scheduling-passes).",
    req=True,
    info="The replacements are analysis passes that write to the property set; the original transformation passes "
         "rescheduled the DAG directly. The 2.x pipeline that consumes the schedule was not checked.",
)

# 10 --------------------------------------------------------------------------
add(
    [N20 + "drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", SRC,
     "qiskit/transpiler/passes/scheduling/dynamical_decoupling.py@1.4.3:31 (DynamicalDecoupling)"],
    "The deprecated DynamicalDecoupling pass was removed in 2.0.0. Its replacement, PadDynamicalDecoupling, requires "
    "target= or durations= (see the pad-constructor entry).",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.DynamicalDecoupling"),
     T("qiskit.transpiler.passes.scheduling.DynamicalDecoupling"),
     T("qiskit.transpiler.passes.scheduling.dynamical_decoupling.DynamicalDecoupling")],
    adapt="Before: DynamicalDecoupling(durations, dd_sequence). After: PadDynamicalDecoupling(durations=..., "
          "dd_sequence=..., target=...) (release note names the pass).",
    req=True,
    info="The constructor arguments of the replacement were not compared with the removed pass.",
)

# 11 --------------------------------------------------------------------------
add(
    [N20 + "drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", SRC,
     "qiskit/transpiler/passes/scheduling/alignments/align_measures.py@1.4.3:32 (AlignMeasures)"],
    "The deprecated AlignMeasures pass (deprecated in 1.1.0) was removed in 2.0.0.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.AlignMeasures"), T("qiskit.transpiler.passes.scheduling.AlignMeasures"),
     T("qiskit.transpiler.passes.scheduling.alignments.align_measures.AlignMeasures")],
    adapt="Before: AlignMeasures(). After: ConstrainedReschedule(...), which the release note says performs the same "
          "function and also supports extra timing constraints.",
    req=True,
    info="Constructor arguments of ConstrainedReschedule were not compared with AlignMeasures.",
)

# 12 --------------------------------------------------------------------------
add(
    [N20 + "remove-deadweight-5d68e3fa42fc19bd.yaml", SRC,
     "qiskit/transpiler/passes/utils/convert_conditions_to_if_ops.py@1.4.3:28 (ConvertConditionsToIfOps)"],
    "ConvertConditionsToIfOps was removed in 2.0.0. It converted c_if conditions, which were removed from "
    "Instruction in the same release.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ConvertConditionsToIfOps"),
     T("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"),
     T("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops.ConvertConditionsToIfOps")],
    adapt="Before: qc.x(0).c_if(0, 1). After: with qc.if_test((qc.clbits[0], True)): qc.x(0) (the IfElseOp form "
          "from the 2.0.0 note).",
)

# 13 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC,
     "qiskit/transpiler/passes/calibration/ (8 files at 1.4.3, none at 2.5.0); qiskit/transpiler/passes/optimization/ "
     "EchoRZXWeylDecomposition and NormalizeRXAngle at 1.4.3 __init__"],
    "The pulse-calibration transpiler passes were removed in 2.0.0: PulseGates, ValidatePulseGates, "
    "RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition and "
    "NormalizeRXAngle (the release note spells it 'NoramlizeRXAngle').",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.PulseGates"), T("qiskit.transpiler.passes.ValidatePulseGates"),
     T("qiskit.transpiler.passes.RXCalibrationBuilder"), T("qiskit.transpiler.passes.RZXCalibrationBuilder"),
     T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"),
     T("qiskit.transpiler.passes.EchoRZXWeylDecomposition"), T("qiskit.transpiler.passes.NormalizeRXAngle")],
    req=True,
    info="No replacement in 2.x: the pulse calibration path was removed with qiskit.pulse. Clients must drop "
         "the passes or stay on a 1.x release.",
)

# 14 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC,
     "qiskit/transpiler/passes/__init__.py@1.4.3 (autofunction rzx_templates)"],
    "The rzx_templates() function (pulse-era RZX templates) was removed in 2.0.0 with the calibration passes.",
    "method_removal", "reference",
    [T("qiskit.transpiler.passes.rzx_templates")],
    req=True,
    info="No replacement in 2.x; see the calibration-passes entry.",
)

# 15 --------------------------------------------------------------------------
add(
    [N20 + "remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", N20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC,
     "qiskit/compiler/transpiler.py@1.4.3 transpile(); generate_preset_pass_manager() in 1.4.3 "
     "preset_passmanagers/generate_preset_pass_manager.py; Target.from_configuration and PassManagerConfig at 1.4.3"],
    "The inst_map argument (pulse InstructionScheduleMap) was removed from transpile(), generate_preset_pass_manager(), "
    "PassManagerConfig and Target.from_configuration in 2.0.0. At 2.5.0 none of those signatures accept inst_map.",
    "optional_param_removal", "call", TRANSPILE + GPM + [
        T("qiskit.transpiler.passmanager_config.PassManagerConfig", "__init__"),
        T("qiskit.transpiler.target.Target", "from_configuration"),
        T("qiskit.transpiler.Target", "from_configuration"),
    ],
    filt={"keywords": ["inst_map"]},
    adapt="Before: transpile(qc, backend=b, inst_map=m). After: drop inst_map and pass target=... . Pulse "
          "calibrations are gone in 2.x.",
    req=True,
    info="Positional passing of inst_map (position 3 in transpile at 1.4.3) is not matched by the keyword filter; "
         "the pulse data it carried has no replacement.",
)

# 16 --------------------------------------------------------------------------
add(
    [N20 + "remove-backend-props-transpiler-64aa771784084313.yaml", SRC,
     "transpile/generate_preset_pass_manager/PassManagerConfig/Target.from_configuration at 1.4.3 (backend_properties); "
     "generate_routing_passmanager at 1.4.3 common.py:294"],
    "The backend_properties argument (BackendV1 BackendProperties) was removed in 2.0.0 from transpile(), "
    "generate_preset_pass_manager(), generate_routing_passmanager(), PassManagerConfig and "
    "Target.from_configuration (release note 2.0.0). No 2.5.0 signature has it.",
    "optional_param_removal", "call",
    TRANSPILE + GPM + [
        T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
        T("qiskit.transpiler.passmanager_config.PassManagerConfig", "__init__"),
        T("qiskit.transpiler.target.Target", "from_configuration"),
    ],
    filt={"keywords": ["backend_properties"]},
    adapt="Before: transpile(qc, backend_properties=props). After: build a Target with the per-instruction "
          "errors and durations via Target.add_instruction(...) and pass target=target (the release note's advice).",
)

# 17 --------------------------------------------------------------------------
add(
    [N20 + "remove-backend-props-transpiler-64aa771784084313.yaml", SRC,
     "qiskit/transpiler/preset_passmanagers/common.py@1.4.3 generate_translation_passmanager(backend_props=None)"],
    "The backend_props argument of generate_translation_passmanager() (a BackendProperties object) was removed in 2.0.0.",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")],
    filt={"keywords": ["backend_props"]},
    adapt="Before: generate_translation_passmanager(target, backend_props=props). After: pass the Target only.",
)

# 18 --------------------------------------------------------------------------
add(
    [N20 + "remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", SRC,
     "transpile() and generate_preset_pass_manager() at 1.4.3 (instruction_durations); absent in 2.5.0 signatures"],
    "The instruction_durations argument was removed from transpile() and generate_preset_pass_manager() in 2.0.0 "
    "(deprecated in 1.3). It remains on Target.from_configuration and PassManagerConfig.",
    "optional_param_removal", "call", TRANSPILE + GPM,
    filt={"keywords": ["instruction_durations"]},
    adapt="Before: transpile(qc, backend, instruction_durations=d). After: Target.from_configuration(..., "
          "instruction_durations=d) and transpile(qc, target=target) (release note's example).",
)

# 19 --------------------------------------------------------------------------
add(
    [N20 + "remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", SRC,
     "transpile() and generate_preset_pass_manager() at 1.4.3 (timing_constraints); still on Target.from_configuration at 2.5.0"],
    "The timing_constraints argument was removed from transpile() and generate_preset_pass_manager() in 2.0.0. "
    "It remains on Target.from_configuration.",
    "optional_param_removal", "call", TRANSPILE + GPM,
    filt={"keywords": ["timing_constraints"]},
    adapt="Before: transpile(qc, backend, timing_constraints=tc). After: Target.from_configuration(..., "
          "timing_constraints=tc) and transpile(qc, target=target).",
)

# 20 --------------------------------------------------------------------------
add(
    [N20 + "remove-backend-props-transpiler-64aa771784084313.yaml", SRC,
     "qiskit/transpiler/passes/layout/dense_layout.py@1.4.3 __init__(coupling_map, backend_prop, target)"],
    "DenseLayout(backend_prop=...) was removed in 2.0.0; the pass takes only target.",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.DenseLayout", "__init__"),
     T("qiskit.transpiler.passes.layout.dense_layout.DenseLayout", "__init__")],
    adapt="Before: DenseLayout(coupling_map, backend_prop=props). After: DenseLayout(coupling_map, target=target).",
)

# 21 --------------------------------------------------------------------------
add(
    [N20 + "remove-backend-props-transpiler-64aa771784084313.yaml", SRC,
     "qiskit/transpiler/passes/layout/vf2_layout.py@1.4.3 __init__(..., properties, ...)"],
    "VF2Layout(properties=...) was removed in 2.0.0; the pass takes target.",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.VF2Layout", "__init__"),
     T("qiskit.transpiler.passes.layout.vf2_layout.VF2Layout", "__init__")],
    adapt="Before: VF2Layout(coupling_map, properties=props). After: VF2Layout(coupling_map, target=target).",
)

# 22 --------------------------------------------------------------------------
add(
    [N20 + "remove-backend-props-transpiler-64aa771784084313.yaml", SRC,
     "qiskit/transpiler/passes/layout/vf2_post_layout.py@1.4.3 __init__(target, coupling_map, properties, ...)"],
    "VF2PostLayout lost its properties and coupling_map arguments in 2.0.0; it takes only target.",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.VF2PostLayout", "__init__"),
     T("qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout", "__init__")],
    adapt="Before: VF2PostLayout(coupling_map=cm, properties=props). After: VF2PostLayout(target=target).",
)

# 23 --------------------------------------------------------------------------
add(
    [N20 + "remove-backend-props-transpiler-64aa771784084313.yaml", SRC,
     "qiskit/transpiler/passes/synthesis/unitary_synthesis.py@1.4.3 __init__(..., backend_props, ...)"],
    "UnitarySynthesis(backend_props=...) was removed in 2.0.0; the pass takes target.",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.UnitarySynthesis", "__init__"),
     T("qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis", "__init__")],
    adapt="Before: UnitarySynthesis(backend_props=props). After: UnitarySynthesis(target=target).",
)

# 24 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC,
     "qiskit/transpiler/target.py@1.4.3 InstructionProperties.__init__(calibration=...)"],
    "InstructionProperties(calibration=...) was removed: the calibration argument (pulse schedule) and the "
    "calibration attribute went away in 2.0.0. 2.5.0 target.py has no calibration reference.",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.target.InstructionProperties", "__init__")],
    req=True,
    info="No replacement; the argument carried pulse schedules.",
)

# 25 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml", SRC,
     "qiskit/providers/fake_provider/generic_backend_v2.py@1.4.3 __init__(calibrate_instructions, pulse_channels) keyword-only"],
    "GenericBackendV2 lost the pulse-only keyword-only arguments calibrate_instructions and pulse_channels in 2.0.0.",
    "optional_param_removal", "call",
    [T("qiskit.providers.fake_provider.GenericBackendV2", "__init__"),
     T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", "__init__")],
    adapt="Before: GenericBackendV2(n, calibrate_instructions=True, pulse_channels=True). After: drop both "
          "arguments (they were the pulse path; the release note lists calibrate_instructions and pulse channels).",
)

# 26 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-eb43f66499092489.yaml", SRC,
     "qiskit/providers/backend.py@1.4.3:490,535,551,567,583 (BackendV2 pulse accessors)"],
    "The pulse accessors instruction_schedule_map, drive_channel, measure_channel, acquire_channel and "
    "control_channel were removed from BackendV2 in 2.0.0. They are absent from qiskit/providers/backend.py at 2.5.0.",
    "method_removal", "reference",
    [T("qiskit.providers.BackendV2", "instruction_schedule_map"), T("qiskit.providers.BackendV2", "drive_channel"),
     T("qiskit.providers.BackendV2", "measure_channel"), T("qiskit.providers.BackendV2", "acquire_channel"),
     T("qiskit.providers.BackendV2", "control_channel"),
     T("qiskit.providers.backend.BackendV2", "instruction_schedule_map"),
     T("qiskit.providers.backend.BackendV2", "drive_channel"),
     T("qiskit.providers.backend.BackendV2", "measure_channel"),
     T("qiskit.providers.backend.BackendV2", "acquire_channel"),
     T("qiskit.providers.backend.BackendV2", "control_channel")],
    req=True,
    info="No replacement; these returned pulse channel and calibration data.",
)

# 27 --------------------------------------------------------------------------
add(
    [N20 + "remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml", SRC,
     "qiskit/providers/basic_provider/basic_simulator.py@1.4.3:224 (configuration), :608 (run_experiment); BasicSimulator at 2.5.0:70"],
    "BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed in 2.0.0. They belonged to the "
    "BackendV1 workflow. BasicSimulator remains and is a BackendV2.",
    "method_removal", "reference",
    [T("qiskit.providers.basic_provider.BasicSimulator", "configuration"),
     T("qiskit.providers.basic_provider.BasicSimulator", "run_experiment"),
     T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "configuration"),
     T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "run_experiment")],
    adapt="Before: backend.configuration(). After: read the same data from backend.target (the 2.0.0 note). "
          "run_experiment took a QasmQobjExperiment; use backend.run(circuits).",
)

# 28 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC,
     "qiskit/transpiler/target.py@1.4.3 Target.has_calibration/get_calibration/instruction_schedule_map/"
     "update_from_instruction_schedule_map/target_to_backend_properties (none at 2.5.0)"],
    "Pulse-related Target methods were removed in 2.0.0: has_calibration, get_calibration, "
    "instruction_schedule_map, update_from_instruction_schedule_map and target_to_backend_properties.",
    "method_removal", "reference",
    [T("qiskit.transpiler.Target", "has_calibration"), T("qiskit.transpiler.Target", "get_calibration"),
     T("qiskit.transpiler.Target", "instruction_schedule_map"),
     T("qiskit.transpiler.Target", "update_from_instruction_schedule_map"),
     T("qiskit.transpiler.Target", "target_to_backend_properties"),
     T("qiskit.transpiler.target.Target", "has_calibration"), T("qiskit.transpiler.target.Target", "get_calibration"),
     T("qiskit.transpiler.target.Target", "instruction_schedule_map"),
     T("qiskit.transpiler.target.Target", "update_from_instruction_schedule_map"),
     T("qiskit.transpiler.target.Target", "target_to_backend_properties")],
    req=True,
    info="No replacement for the pulse-calibration methods. target_to_backend_properties converted to the removed "
         "BackendProperties model, so it has no replacement either.",
)

# 29 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC,
     "qiskit/circuit/quantumcircuit.py@1.4.3:1333 (calibrations), :1365 (has_calibration_for), :6508 (add_calibration); "
     "dagcircuit/dagdependency.py@1.4.3 (12 calibration references, none at 2.5.0)"],
    "The QuantumCircuit.calibrations property was removed in 2.0.0, and so were the calibration properties of "
    "DAGCircuit and DAGDependency. The calibrations attribute is gone from QuantumCircuit, DAGCircuit and DAGDependency.",
    "field_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "calibrations"), T("qiskit.dagcircuit.DAGCircuit", "calibrations"),
     T("qiskit.dagcircuit.DAGDependency", "calibrations")],
    req=True,
    info="No replacement; calibrations carried pulse schedules.",
)

# 30 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC,
     "qiskit/circuit/quantumcircuit.py@1.4.3:1365 (has_calibration_for), :6508 (add_calibration); none at 2.5.0"],
    "QuantumCircuit.has_calibration_for and QuantumCircuit.add_calibration were removed in 2.0.0.",
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "has_calibration_for"), T("qiskit.circuit.QuantumCircuit", "add_calibration")],
    req=True,
    info="No replacement; pulse calibrations.",
)

# 31 --------------------------------------------------------------------------
add(
    [N20 + "remove-deadweight-5d68e3fa42fc19bd.yaml", SRC,
     "qiskit/circuit/instruction.py@1.4.3:188 (condition), :368 (duration), :379 (unit); none at 2.5.0"],
    "The deprecated Instruction and Gate attributes condition, duration and unit were removed in 2.0.0. "
    "QuantumCircuit.duration is still present in 2.5.0 (its removal was postponed to 3.0).",
    "field_removal", "reference",
    [T("qiskit.circuit.Instruction", "condition"), T("qiskit.circuit.Instruction", "duration"),
     T("qiskit.circuit.Instruction", "unit"), T("qiskit.circuit.Gate", "condition"),
     T("qiskit.circuit.Gate", "duration"), T("qiskit.circuit.Gate", "unit")],
    adapt="Before: qc.x(0).c_if(0, 1) / gate.condition / gate.duration. After: IfElseOp via if_test(...) for "
          "conditions; durations come from Target.instruction_durations or InstructionProperties.duration on the "
          "backend target, and QuantumCircuit.estimate_duration for circuit duration (release note 2.0.0).",
)

# 32 --------------------------------------------------------------------------
add(
    [N20 + "remove-deadweight-5d68e3fa42fc19bd.yaml", SRC,
     "qiskit/circuit/instruction.py@1.4.3:528 (c_if), :657 (condition_bits); instructionset.py@1.4.3:110; "
     "barrier.py@1.4.3:49; delay.py@1.4.3:51; no def c_if in qiskit/circuit at 2.5.0"],
    "The deprecated c_if() and condition_bits() methods were removed in 2.0.0, together with InstructionSet.c_if.",
    "method_removal", "reference",
    [T("qiskit.circuit.Instruction", "c_if"), T("qiskit.circuit.Instruction", "condition_bits"),
     T("qiskit.circuit.Gate", "c_if"), T("qiskit.circuit.InstructionSet", "c_if"),
     T("qiskit.circuit.Barrier", "c_if"), T("qiskit.circuit.Delay", "c_if")],
    adapt="Before: gate.c_if(clbit, 1). After: with qc.if_test((clbit, True)): qc.append(gate, ...) (the "
          "release note's example rewrites c_if as if_test blocks).",
)

# 33 --------------------------------------------------------------------------
add(
    [N20 + "remove-deprecated-sort-key-8921c52db826c8ba.yaml", SRC,
     "crates/circuit/src/dag_node.rs@1.4.3:167 (DAGNode.sort_key); no sort_key in dag_node.rs at 2.5.0 "
     "(DAGDepNode.sort_key in dagdepnode.py is unaffected)"],
    "The deprecated DAGNode.sort_key attribute (deprecated 1.4.0) was removed in 2.0.0 from the DAG node classes.",
    "field_removal", "reference",
    [T("qiskit.dagcircuit.DAGNode", "sort_key"), T("qiskit.dagcircuit.DAGOpNode", "sort_key"),
     T("qiskit.dagcircuit.DAGInNode", "sort_key"), T("qiskit.dagcircuit.DAGOutNode", "sort_key")],
    adapt="Before: node.sort_key. After: rebuild the key from the node, as the release note does: a str(node.wire) "
          "for in/out nodes and a comma-joined, zero-padded index of qargs+cargs for op nodes.",
)

# 34 --------------------------------------------------------------------------
add(
    [N20 + "removal_13022-13f237b337e3d5fb.yaml", SRC,
     "crates/circuit/src/dag_node.rs@1.4.3:120 signature (op, qargs, cargs, *, dag=None); absent at 2.5.0"],
    "The keyword-only dag argument of DAGOpNode was removed in 2.0.0 (deprecated 1.4, ignored since 1.3).",
    "optional_param_removal", "call",
    [T("qiskit.dagcircuit.DAGOpNode", "__init__"), T("qiskit.dagcircuit.dagnode.DAGOpNode", "__init__")],
    filt={"keywords": ["dag"]},
    adapt="Before: DAGOpNode(op, qargs, cargs, dag=dag). After: DAGOpNode(op, qargs, cargs) (the argument was unused).",
)

# 35 --------------------------------------------------------------------------
add(
    [N20 + "control-flow-op-nodes-ceece8c398bd30ee.yaml", SRC,
     "crates/circuit/src/dag_circuit.rs@1.4.3:3801 returns Option (None when empty); 2.5.0:3662 returns Vec"],
    "DAGCircuit.control_flow_op_nodes() now always returns a list, even if empty. Before 2.0.0 it returned None "
    "when there were no control-flow nodes and never an empty list.",
    None, "call", [T("qiskit.dagcircuit.DAGCircuit", "control_flow_op_nodes")],
    adapt="Before: nodes = dag.control_flow_op_nodes(); if nodes is None: ... After: if not nodes: ... (works on "
          "1.x and 2.x; the release note's example).",
)

# 36 --------------------------------------------------------------------------
add(
    [N20 + "fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml", SRC,
     "qiskit/circuit/library/blueprintcircuit.py@1.4.3:265 (copy_empty_like returns BlueprintCircuit) vs 2.5.0:281 (-> QuantumCircuit)"],
    "BlueprintCircuit.copy_empty_like() returns an empty QuantumCircuit (same qubits, clbits and metadata) instead of "
    "a BlueprintCircuit in 2.0.0. BlueprintCircuit.copy() still returns a BlueprintCircuit.",
    None, "call",
    [T("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like"),
     T("qiskit.circuit.library.blueprintcircuit.BlueprintCircuit", "copy_empty_like")],
    adapt="Where BlueprintCircuit methods are needed on the copy, call .copy() instead of .copy_empty_like(); "
          "otherwise the QuantumCircuit result is used as is (release note 2.0.0).",
)

# 37 --------------------------------------------------------------------------
add(
    [N20 + "closes_12345-2356fd2d919e3f4a.yaml", SRC,
     "qiskit/circuit/quantumcircuit.py@1.4.3:3941 creates register 'measure'; 2.5.0:4607 creates 'meas'"],
    "QuantumCircuit.measure_active() names its classical register 'meas' instead of 'measure' (2.0.0), to avoid an "
    "OpenQASM reserved word and to match measure_all().",
    None, "call", [T("qiskit.circuit.QuantumCircuit", "measure_active")],
    adapt="Before: qc.cregs[-1].name == 'measure' / cregs['measure']. After: use 'meas' (release note 2.0.0).",
)

# 38 --------------------------------------------------------------------------
add(
    [N20 + "remove-circuit-cruft-30740668cf2f04e0.yaml", SRC,
     "qiskit/circuit/quantumcircuit.py@1.4.3:2351 cast, :2372 qbit_argument_conversion, :2407 cbit_argument_conversion, :1460 cls_instances, :1478 cls_prefix"],
    "The QuantumCircuit internal helpers cast, qbit_argument_conversion, cbit_argument_conversion, cls_instances "
    "and cls_prefix were removed in 2.0.0 (deprecated in 1.2). The release note says they were never public API.",
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "cast"), T("qiskit.circuit.QuantumCircuit", "qbit_argument_conversion"),
     T("qiskit.circuit.QuantumCircuit", "cbit_argument_conversion"), T("qiskit.circuit.QuantumCircuit", "cls_instances"),
     T("qiskit.circuit.QuantumCircuit", "cls_prefix")],
    adapt="No replacement (the note says so). Use the public QuantumCircuit API.",
)

# 39 --------------------------------------------------------------------------
add(
    [N20 + "private-add_control-2367872c0f7136c4.yaml", SRC,
     "qiskit/circuit/add_control.py@1.4.3 (module); 2.5.0 has qiskit/circuit/_add_control.py only"],
    "The module qiskit.circuit.add_control and its add_control() function were removed in 2.0.0 (the release note "
    "calls it internal; the code moved to a private module).",
    None, "import", [T("qiskit.circuit.add_control")],
    adapt="Before: add_control(SomeGate(...), ...). After: SomeGate(...).control(...) (release note).",
)

# 40 --------------------------------------------------------------------------
add(
    [N20 + "remove-result-mitigators-e9b97fb2f9349b1c.yaml", SRC,
     "qiskit/result/__init__.py@1.4.3:57-73 (LocalReadoutMitigator, CorrelatedReadoutMitigator); result/mitigation/ absent at 2.5.0"],
    "The qiskit.result.mitigation module and its classes LocalReadoutMitigator and CorrelatedReadoutMitigator were "
    "removed in 2.0.0 (deprecated in 1.3).",
    "class_removal", "reference",
    [T("qiskit.result.LocalReadoutMitigator"), T("qiskit.result.CorrelatedReadoutMitigator"),
     T("qiskit.result.mitigation.local_readout_mitigator.LocalReadoutMitigator"),
     T("qiskit.result.mitigation.correlated_readout_mitigator.CorrelatedReadoutMitigator"),
     T("qiskit.result.mitigation")],
    req=True,
    info="The release note names the external qiskit-addon-mthree package as the only path. Its API was not checked "
         "here; the client's readout-mitigation calls must be rewritten against mthree.",
)

# 41 --------------------------------------------------------------------------
add(
    [N20 + "remove-assemble-2d5d9cea4ca504f5.yaml", SRC,
     "qiskit/__init__.py@1.4.3:131 (assemble exported); qiskit/compiler/__init__.py@1.4.3 (assemble); "
     "qiskit/assembler/ absent at 2.5.0"],
    "assemble() and the assembler module were removed in 2.0.0 (deprecated in 1.2). qiskit.assemble and "
    "qiskit.compiler.assemble no longer exist.",
    "alias_removal", "reference",
    [T("qiskit.assemble"), T("qiskit.compiler.assemble")],
    req=True,
    info="No direct replacement: assemble() produced Qobj for the BackendV1 workflow. The release note says the "
         "transpile and primitives pipeline takes circuits directly; the client's submission code must change.",
)

# 42 --------------------------------------------------------------------------
add(
    [N20 + "remove-assemble-2d5d9cea4ca504f5.yaml", N20 + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", SRC,
     "qiskit/qobj/ (8 files at 1.4.3), qiskit/assembler/ (5 files at 1.4.3), none at 2.5.0"],
    "The Qobj modules qiskit.qobj and qiskit.assembler were removed in 2.0.0 (Qobj classes deprecated in 1.2).",
    None, "import", [T("qiskit.qobj"), T("qiskit.assembler")],
    adapt="No replacement; Qobj was the BackendV1 payload. Remove Qobj construction and send circuits to "
          "backend.run / the primitives.",
)

# 43 --------------------------------------------------------------------------
add(
    [N20 + "remove-assemble-2d5d9cea4ca504f5.yaml", SRC,
     "qiskit/circuit/instruction.py@1.4.3:396 (assemble); none at 2.5.0"],
    "Instruction.assemble() was removed in 2.0.0 together with the assembler.",
    "method_removal", "reference",
    [T("qiskit.circuit.Instruction", "assemble"), T("qiskit.circuit.Gate", "assemble")],
    adapt="No replacement (the Qobj conversion is gone).",
)

# 44 --------------------------------------------------------------------------
add(
    [N20 + "remove-schedule-sequence-a6249577da8d1c86.yaml", N20 + "remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC,
     "qiskit/__init__.py@1.4.3:131 (schedule, sequence exported); qiskit/compiler/__init__.py@1.4.3:33 (sequence); qiskit/scheduler/ absent at 2.5.0"],
    "The pulse-based schedule() and sequence() functions were removed in 2.0.0: qiskit.schedule, qiskit.sequence, "
    "qiskit.compiler.schedule and qiskit.compiler.sequence. The qiskit.scheduler package (schedule_circuit, "
    "sequence, ScheduleConfig) was removed too.",
    "alias_removal", "reference",
    [T("qiskit.schedule"), T("qiskit.sequence"), T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence"),
     T("qiskit.scheduler")],
    req=True,
    info="No replacement: they compiled circuits to pulse schedules, which is removed.",
)

# 45 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-eb43f66499092489.yaml", SRC,
     "qiskit/pulse/ (37 files at 1.4.3, none at 2.5.0); qiskit/visualization/__init__.py@1.4.3:282 (pulse_drawer alias)"],
    "Qiskit Pulse was removed in 2.0.0 (deprecated in 1.3): the qiskit.pulse package, pulse drawing "
    "(qiskit.visualization.pulse_drawer), ScheduleBlock support and pulse-gate serialization in QPY (loading "
    "pulse payloads still load as opaque custom instructions; qpy.dump no longer serializes ScheduleBlock, and "
    "loading a ScheduleBlock payload raises QpyError).",
    None, "import", [T("qiskit.pulse")],
    req=True,
    info="No replacement inside Qiskit 2.x. The release note says Pulse migration to Dynamics is on hold; "
         "pulse users must stay on Qiskit 1.x or remove the pulse code.",
)

# 46 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-eb43f66499092489.yaml", SRC,
     "qiskit/visualization/__init__.py@1.4.3:282-294 (pulse_drawer = pulse_v2.draw); absent at 2.5.0"],
    "qiskit.visualization.pulse_drawer was removed in 2.0.0 with Qiskit Pulse.",
    "alias_removal", "reference",
    [T("qiskit.visualization.pulse_drawer"), T("qiskit.visualization.pulse_drawer_v2")],
    req=True,
    info="No replacement; pulse drawing was removed.",
)

# 47 --------------------------------------------------------------------------
add(
    [N20 + "remove_classical_function-7d9057bc5c77d268.yaml", SRC,
     "qiskit/circuit/classicalfunction/ (8 files at 1.4.3, none at 2.5.0); qiskit/synthesis/boolean/boolean_expression.py at 2.5.0"],
    "The qiskit.circuit.classicalfunction module (classical_function decorator, BooleanExpression, ClassicalElement) "
    "was removed in 2.0.0, because it depended on the tweedledum library. BooleanExpression lives in "
    "qiskit.synthesis.boolean.boolean_expression at 2.5.0.",
    "alias_removal", "reference",
    [T("qiskit.circuit.classicalfunction"), T("qiskit.circuit.classicalfunction.BooleanExpression"),
     T("qiskit.circuit.classicalfunction.classical_function")],
    adapt="BooleanExpression: from qiskit.synthesis.boolean.boolean_expression import BooleanExpression. "
          "classical_function -> PhaseOracleGate or BitFlipOracleGate (release note 2.0.0). Gate types differ from "
          "the decorator's output.",
    req=True,
    info="The classical_function decorator has no one-to-one replacement; the oracle gate choice depends on the client.",
)

# 48 --------------------------------------------------------------------------
add(
    [N20 + "boolean_expression_update-39c19edbbe71ba0d.yaml", SRC,
     "qiskit/circuit/library/phase_oracle.py@1.4.3:23 __init__(expression, synthesizer=None, var_order=None) vs 2.5.0:36-40 __init__(expression, var_order=None)"],
    "PhaseOracle no longer accepts the synthesizer argument (removed in 2.0.0). expression must be a string (ClassicalElement "
    "is no longer accepted). PhaseOracle itself is deprecated in 2.2.",
    "optional_param_removal", "call",
    [T("qiskit.circuit.library.PhaseOracle", "__init__"),
     T("qiskit.circuit.library.phase_oracle.PhaseOracle", "__init__")],
    adapt="Before: PhaseOracle(expr, synthesizer=f). After: PhaseOracle(expr_string) (the 2.0.0 note's example). "
          "PhaseOracleGate is the replacement.",
)

# 49 --------------------------------------------------------------------------
add(
    [N20 + "remove-circuit-cruft-30740668cf2f04e0.yaml", SRC,
     "qiskit/transpiler/passes/scheduling/padding/dynamical_decoupling.py@1.4.3:72 (PadDynamicalDecoupling.__init__)"],
    "PadDynamicalDecoupling must now be given either target or durations (2.0.0). Without them the pass cannot "
    "know instruction durations and fails. The signature is unchanged, so this is a runtime break.",
    None, "call",
    [T("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__"),
     T("qiskit.transpiler.passes.scheduling.padding.dynamical_decoupling.PadDynamicalDecoupling", "__init__")],
    adapt="Before: PadDynamicalDecoupling(dd_sequence=...) relied on duration attributes. After: pass "
          "target=... or durations=... (InstructionDurations).",
)

# 50 --------------------------------------------------------------------------
add(
    [N20 + "remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", SRC,
     "qiskit/compiler/transpiler.py: transpile() basis gate and backend/coupling_map checks (2.0.0)"],
    "transpile() and generate_preset_pass_manager() raise ValueError when the basis argument is used for custom "
    "basis gates, and warn (UserWarning) on backend plus coupling_map or basis_gates. A 3+-qubit gate with a custom "
    "coupling_map raises ValueError (2.0.0).",
    None, "call", TRANSPILE + GPM,
    adapt="Use a Target that combines the constraints (Target.from_configuration(..., custom_name_mapping=...)) "
          "instead of mixing backend, basis_gates and coupling_map (release note example).",
)

# 51 --------------------------------------------------------------------------
add(
    ["releasenotes/notes/unitary-synthesis-transpile-clifford-t-6fa8e5f7dd04028a.yaml", SRC,
     "release note 2.5.0 top-level (unitary-synthesis-transpile-clifford-t)"],
    "With a Clifford+T basis, transpile() no longer uses the unitary-synthesis plugins: it compiles to RZ and "
    "synthesizes those directly. unitary_synthesis_method and unitary_synthesis_plugin_config no longer affect "
    "Clifford+T synthesis in transpile() (2.5.0).",
    None, "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile")],
    adapt="Set accuracy with approximation_degree, or use generate_preset_clifford_t_pass_manager(rz_synthesis_config=...). "
          "Calls without a Clifford+T basis are unaffected.",
    req=True,
    info="Filter is not used because the affected calls are only those with a Clifford+T basis; the agent must judge them.",
)

# 52 --------------------------------------------------------------------------
add(
    [N22 + "improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml", SRC,
     "qiskit/synthesis/unitary/qsd.py: qs_decomposition(opt_a1: bool = True) at 1.4.3 vs (opt_a1: bool | None = None) at 2.5.0"],
    "The default of qs_decomposition's opt_a1 changed from True to None (2.2.0). None chooses the value from whether "
    "the input is controlled (release note). The argument is deprecated in 2.5.0.",
    "default_value_change", "call",
    [T("qiskit.synthesis.qs_decomposition"), T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
    filt={"omits": [{"name": "opt_a1", "position": 1}]},
    adapt="To keep the old behaviour pass opt_a1=True explicitly (the 2.2.0 note).",
    req=True,
    info="Source (qsd.py:157-158) sets opt_a1 when None, but the mapping from None to the old value for every input "
         "was not traced. Confirm before relying on the old result.",
)

# 53 --------------------------------------------------------------------------
add(
    [N22 + "improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml", SRC,
     "qiskit/synthesis/unitary/qsd.py: qs_decomposition(opt_a2: bool = True) at 1.4.3 vs (opt_a2: bool | None = None) at 2.5.0"],
    "The default of qs_decomposition's opt_a2 changed from True to None (2.2.0), the same as opt_a1.",
    "default_value_change", "call",
    [T("qiskit.synthesis.qs_decomposition"), T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
    filt={"omits": [{"name": "opt_a2", "position": 2}]},
    adapt="To keep the old behaviour pass opt_a2=True explicitly (the 2.2.0 note).",
    req=True,
    info="As for opt_a1: the None-to-value mapping was not traced for every input.",
)

# 54 --------------------------------------------------------------------------
add(
    [N21 + "sk-rust-cfd5b85115e7e858.yaml", SRC,
     "qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py@1.4.3:134 __init__(recursion_degree=3); 2.5.0:154 (recursion_degree=5, depth=12)"],
    "The default recursion_degree of SolovayKitaev increased from 3 to 5 in 2.1.0; the new keyword-only depth=12 "
    "was added (the release note calls the defaults depth=12 and reps=5).",
    "default_value_change", "call",
    [T("qiskit.transpiler.passes.SolovayKitaev", "__init__"),
     T("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev", "__init__")],
    filt={"omits": [{"name": "recursion_degree", "position": 0}]},
    adapt="To keep the old result pass recursion_degree=3 explicitly. Runtime and output change with the new default.",
)

# 55 --------------------------------------------------------------------------
add(
    [N21 + "sk-rust-cfd5b85115e7e858.yaml", N24 + "upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml",
     N23 + "deprecate-sk-legacy-format-7e2770aa302ce6d3.yaml", SRC,
     "qiskit/synthesis/discrete_basis/solovay_kitaev.py:118 load_basic_approximations, :178 save_basic_approximations at 2.5.0"],
    "The Solovay-Kitaev basic-approximation files changed format: the .npy format was replaced by a Rust serde/bincode "
    "format (2.1.0). The new format is upgraded again in 2.4.0, so files saved with Qiskit 2.3 or earlier do not load in "
    "2.4 or later. The legacy pickled-dict format is deprecated in 2.3.0.",
    None, "call",
    [T("qiskit.synthesis.discrete_basis.solovay_kitaev.SolovayKitaevDecomposition", "load_basic_approximations"),
     T("qiskit.synthesis.discrete_basis.solovay_kitaev.SolovayKitaevDecomposition", "save_basic_approximations")],
    adapt="Regenerate basic-approximation files with save_basic_approximations in the target Qiskit version. The "
          "release notes give no conversion tool.",
    req=True,
    info="Stored files and their format version must be checked by the client; no conversion path is given.",
)

# 56 --------------------------------------------------------------------------
add(
    [N20 + "fixes_13858-2dacfc0431c1a6ea.yaml", N24 + "upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml", SRC,
     "qiskit/synthesis/evolution/product_formula.py@1.4.3:65 atomic_evolution Callable[[Pauli, float], QuantumCircuit]; 2.5.0:52 Callable[[QuantumCircuit, Pauli|SparsePauliOp, float], None]"],
    "The atomic_evolution argument of ProductFormula (and LieTrotter, SuzukiTrotter, QDrift) changed signature in 2.0.0. "
    "A custom callable now receives an existing circuit and appends the evolution to it, instead of returning a "
    "circuit built from (Pauli, time). The 2.5.0 type accepts only the in-place form.",
    None, "call",
    [T("qiskit.synthesis.evolution.product_formula.ProductFormula", "__init__"),
     T("qiskit.synthesis.evolution.lie_trotter.LieTrotter", "__init__"),
     T("qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter", "__init__"),
     T("qiskit.synthesis.evolution.qdrift.QDrift", "__init__")],
    adapt="Before: def f(pauli, time): return circuit. After: def f(circuit, pauli, time): circuit.append(...) "
          "(the 2.0.0 note's new signature).",
)

# 57 --------------------------------------------------------------------------
add(
    [N20 + "cc-gate-fidelity-bde7a01dc8c56e29.yaml", SRC,
     "qiskit/circuit/commutation_checker.py@2.5.0:66 commute_nodes, :80 commute"],
    "CommutationChecker treats two gates as commuting when their average gate fidelity is above 1 - 1e-12 "
    "(was machine epsilon in 1.x), and gained an approximation_degree argument (2.0.0). Results near the threshold "
    "can differ.",
    None, "call",
    [T("qiskit.circuit.commutation_checker.CommutationChecker", "commute"),
     T("qiskit.circuit.commutation_checker.CommutationChecker", "commute_nodes")],
    req=True,
    info="No migration is given; the change alters results only for near-identity gates. Client code that pins "
         "exact output must be reviewed.",
)

# 58 --------------------------------------------------------------------------
add(
    [N21 + "excitation-preserving-xx-plus-yy-7c72028cd09f9d04.yaml", SRC,
     "qiskit/circuit/library/n_local/excitation_preserving.py@2.5.0:26 (excitation_preserving), :142 (ExcitationPreserving)"],
    "excitation_preserving() and ExcitationPreserving now use one XXPlusYYGate where they used an RXXGate followed by an "
    "RYYGate (2.1.0). The circuit structure and gate names change; the unitary does not.",
    None, "call",
    [T("qiskit.circuit.library.ExcitationPreserving", "__init__"),
     T("qiskit.circuit.library.excitation_preserving")],
    req=True,
    info="No migration given; affects only code that inspects gate names or counts. Fix depends on the client.",
)

# 59 --------------------------------------------------------------------------
add(
    [N20 + "remove-pulse-qpy-07a96673c8f10e38.yaml", N20 + "qpy-missing-symengine-ee8265348c992ef3.yaml", SRC,
     "qiskit/qpy/common.py@1.4.3:29 QPY_COMPATIBILITY_VERSION = 10; 2.5.0:27 = 13"],
    "The minimum QPY version that qpy.dump() can write was raised from 10 to 13 in 2.0.0. qpy.dump() can only write "
    "QPY v13 and v14, so a call that asks for version 10-12 now fails. QPY 13 remains loadable by Qiskit 1.3 and 1.4.",
    None, "call", [T("qiskit.qpy.dump")],
    adapt="Keep the version at 13 or higher, or write the payload with Qiskit 1.x if an older reader needs it.",
)

# 60 --------------------------------------------------------------------------
add(
    [N22 + "sparsepauliop-assign_parameters-dtype-c0fef1f957beb1b2.yaml", SRC,
     "release note 2.2.0 (sparsepauliop-assign_parameters-dtype)"],
    "SparsePauliOp.assign_parameters() sets the dtype of coeffs to complex when all parameters are bound to numeric "
    "values (2.2.0), so the result's dtype changes.",
    None, "call", [T("qiskit.quantum_info.SparsePauliOp", "assign_parameters")],
    adapt="Cast coeffs to the dtype the client expects, if it depends on the old real dtype.",
)

# 61 --------------------------------------------------------------------------
add(
    [N20 + "translation-direction-40059e267f77e178.yaml", SRC,
     "qiskit/transpiler/preset_passmanagers/plugin.py@2.5.0:176 (PassManagerStagePlugin)"],
    "Translation-stage plugins must now produce output that respects gate directionality on the Target. Before "
    "2.0.0 the preset pass managers added fix-up passes. The preset pass managers also no longer populate the "
    "implicit pre_optimization stage (2.0.0).",
    None, "subclass", [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
    adapt="Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to a custom translation "
          "stage (the release note's YourTranslationPlugin example).",
)

# 62 --------------------------------------------------------------------------
add(
    [N20 + "deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml", SRC,
     "qiskit/utils/deprecation.py@1.4.3:208 (deprecate_arguments), :280 (deprecate_function); qiskit/utils/__init__.py@1.4.3:61-83"],
    "Deprecated utility removed in 2.0.0: qiskit.utils.deprecate_function and qiskit.utils.deprecate_arguments "
    "decorators (deprecated since 0.24). Current equivalents are deprecate_func and deprecate_arg.",
    "method_removal", "reference",
    [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments"),
     T("qiskit.utils.deprecation.deprecate_function"), T("qiskit.utils.deprecation.deprecate_arguments")],
    adapt="Before: @deprecate_function(...). After: @deprecate_func(...); for arguments, @deprecate_arg(...) "
          "(release note 2.0.0 deprecate_arguments_and_deprecate_function).",
)

# 63 --------------------------------------------------------------------------
add(
    [N20 + "64-bit-only-4132f330ec7804b3.yaml", SRC,
     "release note only; not checkable in the source tree"],
    "Qiskit 2.0.0 no longer supports 32-bit platforms (Linux i686, 32-bit Windows); binaries are not published and "
    "source builds are not guaranteed.",
    None, "environment", req=True,
    info="Environment: a 64-bit platform is needed. Not checkable in source; from the release note only.",
)

# 64 --------------------------------------------------------------------------
add(
    [N23 + "drop-python3.9-6aedf82b4aa9ad54.yaml", N21 + "deprecate-3.9-b0c1d363a38cafbd.yaml", SRC,
     "pyproject.toml@1.4.3 requires-python >=3.9; pyproject.toml@2.5.0 requires-python >=3.10"],
    "The minimum supported Python is 3.10 (2.3.0), after deprecation warnings in 2.1.0 and the 3.9 end of life.",
    None, "environment", req=True,
    info="Environment: the client's Python must be 3.10 or newer. Checked in pyproject.toml at 2.5.0.",
)

# 65 --------------------------------------------------------------------------
add(
    [N25 + "bump-numpy-1d0810023b17c90c.yaml", SRC,
     "requirements.txt@2.5.0 numpy>=2.0,<3 (1.4.3: numpy>=1.17,<3)"],
    "The minimum NumPy is 2.0 (2.5.0), consistent with SPEC 0.",
    None, "environment", req=True,
    info="Environment: the client's NumPy must be 2.0 or newer. Checked in requirements.txt at 2.5.0.",
)

# 66 --------------------------------------------------------------------------
add(
    [N21 + "no-dateutil-ca2ca5f5a75fbb22.yaml", SRC,
     "requirements.txt@1.4.3 python-dateutil>=2.8.0; absent at 2.5.0"],
    "python-dateutil is no longer a dependency of Qiskit (2.1.0). Clients that relied on Qiskit to install it must "
    "install it themselves.",
    None, "environment", req=True,
    info="Environment: a direct dateutil import needs an explicit install.",
)

# 67 --------------------------------------------------------------------------
add(
    [N21 + "no-sympy-19687d5ca814042c.yaml", N21 + "parameter-expression-rs-6fddbb2556b7e1f7.yaml", SRC,
     "requirements.txt@1.4.3 sympy>=1.3; 2.5.0 pyproject.toml: sympy only in optional extras (lines 65, 247)"],
    "SymPy is no longer required (2.1.0). ParameterExpression.sympify(), array_to_latex and Operator.draw (latex), "
    "SparsePauliOp.simplify for parameterized coefficients, and TemplateOptimization raise MissingOptionalLibrary "
    "when sympy is not installed.",
    None, "environment", req=True,
    info="Environment: install sympy if any of these functions are used.",
)

# 68 --------------------------------------------------------------------------
add(
    [N21 + "parameter-expression-rs-6fddbb2556b7e1f7.yaml", N20 + "qpy-missing-symengine-ee8265348c992ef3.yaml", SRC,
     "requirements.txt@1.4.3 symengine>=0.11,<0.14; 2.5.0 pyproject.toml extras (symengine line 74); qiskit/qpy/common.py"],
    "symengine is no longer a required dependency (2.1.0). It is needed only to load QPY v10-v12 payloads, which "
    "embed symengine expressions. The optional qpy-compat extra installs the requirements for loading QPY below v13.",
    None, "environment", req=True,
    info="Environment: install qiskit[qpy-compat] (or symengine 0.11-0.13) to load QPY v10-v12.",
)

# 69 --------------------------------------------------------------------------
add(
    [N24 + "bump-manylinux-1e139c60ca73b7b4.yaml", SRC,
     "release note only (manylinux_2_28 build)"],
    "Qiskit's Linux wheels now use the manylinux_2_28 image, which requires glibc 2.28 or newer (2.4.0).",
    None, "environment", req=True,
    info="Environment: host glibc must be 2.28 or newer. From the release note; not checkable in source.",
)

# 70 --------------------------------------------------------------------------
add(
    [N20 + "vf2-order-3ef2b4ca5ebd0588.yaml", SRC,
     "qiskit/transpiler/preset_passmanagers/common.py@1.4.3:295 generate_routing_passmanager(seed_transpiler=None) vs "
     "2.5.0:295 (seed_transpiler=-1)"],
    "The default of generate_routing_passmanager's seed_transpiler changed from None to -1 in 2.0.0. The value "
    "only configures VF2PostLayout in the routing output, where randomization usually hurts. -1 means no randomization.",
    "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager"),
     T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    filt={"omits": [{"name": "seed_transpiler", "position": 5}]},
    adapt="To keep the old behaviour pass seed_transpiler=None explicitly (release note 2.0.0). Explicit seeds are unchanged.",
)

# 71 --------------------------------------------------------------------------
add(
    [N20 + "closes_12361-d3ea2c442a4a74a7.yaml", SRC,
     "qiskit/visualization/circuit/circuit_visualization.py@1.4.3:208 default_idle_wires = config.get('circuit_idle_wires', True) "
     "vs 2.5.0:231 default 'auto'"],
    "The default for idle_wires in circuit_drawer changed in 2.0.0 from showing all idle wires to 'auto': idle wires are "
    "hidden when the circuit has a layout and shown otherwise. The configured default (circuit_idle_wires) changed too.",
    "default_value_change", "call",
    [T("qiskit.visualization.circuit_drawer"),
     T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    filt={"omits": [{"name": "idle_wires", "position": 10}]},
    adapt="To keep the old output pass idle_wires=True explicitly (release note 2.0.0).",
)

# 72 --------------------------------------------------------------------------
add(
    [N20 + "closes_12361-d3ea2c442a4a74a7.yaml", SRC,
     "qiskit/circuit/quantumcircuit.py@1.4.3:3291 draw(idle_wires=None) default via config; 2.5.0:3890 'auto'"],
    "QuantumCircuit.draw() takes the same idle_wires default change as circuit_drawer in 2.0.0 ('auto').",
    "default_value_change", "call",
    [T("qiskit.circuit.QuantumCircuit", "draw", uncertain=True)],
    filt={"omits": [{"name": "idle_wires", "position": 9}]},
    adapt="To keep the old output pass idle_wires=True explicitly.",
)

# 73 --------------------------------------------------------------------------
add(
    [N20 + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", SRC,
     "qiskit/result/result.py@1.4.3:59 __init__(self, *args, date=None, ...); 2.5.0:44 __init__(self, *, backend_name=None, ...)"],
    "Result's constructor no longer accepts positional arguments (2.0.0): the *args parameter was removed and every "
    "argument is keyword-only. The qobj_id argument is no longer used in the construction of Result.",
    "var_positional_removal", "call",
    [T("qiskit.result.Result", "__init__"), T("qiskit.result.result.Result", "__init__")],
    adapt="Before: Result(name, ...) positional. After: Result(backend_name='name', ...) with keyword arguments; "
          "pass qobj_id as a generic keyword if it is still needed (it lands in metadata).",
)

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": BCS}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")

print(f"wrote {len(BCS)} breaking changes to {OUT}")
