# Builds work/bc_candidate_list.json and work/bc_final_list.json for qiskit 1.4.4 -> 2.2.0.
# Every BC below was checked against the library clone (git show / git grep at both tags).
import json, sys

WORK = sys.argv[1]
N = "releasenotes/notes/"

def T(fqn, member=None, uncertain=None):
    if member is None:
        return {"fqn": fqn}
    return {"fqn": fqn, "member": member, "uncertain": bool(uncertain)}

def bc(i, bc_type, ctype, targets, desc, ref, adapt, req, req_info="", arg=None):
    co = {"type": ctype}
    if ctype not in ("config", "environment"):
        co["targets"] = targets
    if arg is not None:
        co["argFilters"] = {"omits": [{"name": n, "position": p} for n, p in arg]}
    return {
        "Id": i,
        "Reference": ref,
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": req,
        "RequireInfo": req_info,
    }

NOREPL = "No replacement is given in the sources; the fix depends on how the client used it."
B = []
# ---- Pulse (removed in 2.0) ----
B.append(bc(0, "alias_removal", "import", [T("qiskit.pulse")],
    "Qiskit Pulse was removed in 2.0: the whole qiskit/pulse package is gone (deleted at 2.2.0, "
    "present at 1.4.4). Any import from qiskit.pulse, or from a submodule of it, now fails.",
    [N + "2.0/remove-pulse-eb43f66499092489.yaml (2.0.0)", "git 1.4.4..2.2.0: qiskit/pulse/* deleted"],
    "No migration in the sources. Pulse-level code has to be removed or moved to a Qiskit < 2.0 environment. "
    "The 2.0 note says Qiskit Dynamics migration was put on hold.",
    True, NOREPL))
B.append(bc(1, "method_removal", "reference",
    [T("qiskit.visualization.pulse_drawer"), T("qiskit.visualization.pulse_drawer_v2"), T("qiskit.visualization.pulse_v2")],
    "The pulse drawers qiskit.visualization.pulse_drawer and pulse_drawer_v2, and the pulse_v2 drawing package, "
    "were removed in 2.0 with Pulse. Names no longer exported from qiskit.visualization.",
    [N + "2.0/remove-pulse-eb43f66499092489.yaml (2.0.0)", "git 1.4.4..2.2.0: qiskit/visualization/pulse_v2/* deleted; qiskit/visualization/__init__.py no longer binds pulse_drawer, pulse_drawer_v2"],
    "No replacement in the sources.", True, NOREPL))
B.append(bc(2, "field_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "calibrations", False)],
    "QuantumCircuit.calibrations (property, getter and setter) was removed with Pulse in 2.0. "
    "The same removal covers DAGCircuit and DAGDependency.",
    [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "git 2.2.0: no def calibrations in qiskit/circuit/quantumcircuit.py"],
    "No replacement; calibrations must be dropped from the client.", True, NOREPL))
B.append(bc(3, "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "add_calibration", True), T("qiskit.circuit.QuantumCircuit", "has_calibration_for", True)],
    "QuantumCircuit.add_calibration and QuantumCircuit.has_calibration_for were removed in 2.0 (Pulse removal). "
    "Confirmed: 1.4.4 quantumcircuit.py defines both, 2.2.0 does not.",
    [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "git 1.4.4 quantumcircuit.py:1365,6511"],
    "No replacement; calibrations must be dropped from the client.", True, NOREPL))
B.append(bc(4, "method_removal", "reference",
    [T("qiskit.transpiler.Target", "has_calibration", True), T("qiskit.transpiler.Target", "get_calibration", True),
     T("qiskit.transpiler.Target", "update_from_instruction_schedule_map", True)],
    "Target.has_calibration, Target.get_calibration and Target.update_from_instruction_schedule_map were removed in 2.0 "
    "(calibration support in Target). Confirmed absent in 2.2.0 target.py.",
    [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "git 1.4.4 target.py:467,656,700"],
    "No replacement; calibrations must be dropped from the client.", True, NOREPL))
B.append(bc(5, "field_removal", "reference", [T("qiskit.transpiler.Target", "instruction_schedule_map", False)],
    "Target.instruction_schedule_map (decorated with deprecate_pulse_dependency in 1.4.4) was removed with Pulse in 2.0.",
    [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "git 1.4.4 target.py:625; absent at 2.2.0"],
    "No replacement; calibrations must be dropped from the client.", True, NOREPL))
B.append(bc(6, "method_removal", "reference", [T("qiskit.transpiler.target.target_to_backend_properties")],
    "The module-level function target_to_backend_properties (qiskit/transpiler/target.py) was removed with BackendV1 in 2.0. "
    "Note: the release note calls it a Target method; the 1.4.4 source defines it as a module function, so the entry point is the module name.",
    [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "git 1.4.4 target.py:1268; absent at 2.2.0"],
    "Build the backend data directly into a Target with Target.add_instruction (2.2.0 target.py:356).", True,
    "The note's 'method' wording does not match the source; the function is gone either way."))
B.append(bc(7, "optional_param_removal", "call", [T("qiskit.transpiler.InstructionProperties", "__init__", False), T("qiskit.transpiler.target.InstructionProperties", "__init__", False)],
    "InstructionProperties.__init__ lost its calibration argument (index 3 in 1.4.4) with Pulse in 2.0. "
    "Calls passing calibration=... now raise TypeError.",
    [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "git 1.4.4 target.py:92 vs 2.2.0 target.py:74"],
    "Remove the calibration= argument. Pulse calibrations have no replacement in the sources.", True, NOREPL))
B.append(bc(8, "optional_param_removal", "call", [T("qiskit.transpiler.Target", "from_configuration", False)],
    "Target.from_configuration no longer accepts inst_map (Pulse removal) or backend_properties (BackendV1 removal) in 2.0. "
    "instruction_durations and timing_constraints are still accepted by this method.",
    [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", N + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)", "git 1.4.4 target.py:1006 vs 2.2.0 target.py:779"],
    "backend_properties: build instruction errors and durations with Target.add_instruction(gate, {qargs: InstructionProperties(error=..., duration=...)}) "
    "(the note names this path). inst_map: no replacement in the sources.", True,
    "inst_map has no sourced replacement; the backend_properties mapping is the note's suggestion and not checked against a migrated client."))
B.append(bc(9, "optional_param_removal", "call",
    [T("qiskit.compiler.transpile"), T("qiskit.transpile"), T("qiskit.transpiler.generate_preset_pass_manager"),
     T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
    "transpile() and generate_preset_pass_manager() lost four keyword arguments in 2.0: inst_map and backend_properties (Pulse/BackendV1 removal) "
    "and instruction_durations and timing_constraints (deprecated since 1.3). Calls passing them raise TypeError. Positional indices after them shift.",
    [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", N + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)", N + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)", "git 1.4.4 compiler/transpiler.py:70 vs 2.2.0 :36; generate_preset_pass_manager.py:74 vs :40"],
    "instruction_durations / timing_constraints: Target.from_configuration(..., instruction_durations=..., timing_constraints=...) and pass target=. "
    "backend_properties: use backend= or target=. inst_map: no sourced replacement.", True,
    "The note gives the Target.from_configuration path for two of the four arguments; inst_map has no sourced replacement."))
B.append(bc(10, "optional_param_removal", "call", [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
    "generate_routing_passmanager lost backend_properties (index 4 in 1.4.4) in 2.0.",
    [N + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)", "git 1.4.4 common.py:289 vs 2.2.0 common.py:285"],
    "Pass the target argument instead; the note lists target as the replacement input for the passes.", True,
    "The note names the target input but the signature does not give a one-to-one mapping for this function."))
B.append(bc(11, "default_value_change", "call", [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
    "The default of generate_routing_passmanager's seed_transpiler changed from None to -1 in 2.0 (source: common.py:289 vs 285). "
    "Only calls that leave seed_transpiler out are affected. The seed only configures VF2PostLayout.",
    [N + "2.0/vf2-order-3ef2b4ca5ebd0588.yaml (2.0.0)", "git 1.4.4 common.py:295 seed_transpiler=None; 2.2.0 common.py:288 seed_transpiler=-1"],
    "To keep the old behaviour pass seed_transpiler=None explicitly.", False, "", arg=[("seed_transpiler", 5)]))
B.append(bc(12, "class_removal", "reference",
    [T("qiskit.transpiler.passes.ALAPSchedule"), T("qiskit.transpiler.passes.ASAPSchedule"),
     T("qiskit.transpiler.passes.DynamicalDecoupling"), T("qiskit.transpiler.passes.AlignMeasures")],
    "The deprecated scheduling passes ALAPSchedule, ASAPSchedule, DynamicalDecoupling and AlignMeasures were removed in 2.0 "
    "(deprecated since 1.1/1.3). They are no longer exported from qiskit.transpiler.passes.",
    [N + "2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml (2.0.0)", N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)", "git 1.4.4..2.2.0: transpiler/passes/scheduling/{alap,asap,dynamical_decoupling}.py, alignments/align_measures.py deleted"],
    "The note names replacements: ALAPSchedule -> ALAPScheduleAnalysis, ASAPSchedule -> ASAPScheduleAnalysis, "
    "DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule. These are not drop-in: the analysis passes need a property set and a target or durations; confirm per client.",
    True, "Replacements exist in 2.2.0 but their call shape differs from the removed passes; the mapping is the note's and was not checked against a migrated client."))
B.append(bc(13, "class_removal", "reference", [T("qiskit.transpiler.passes.StochasticSwap")],
    "The StochasticSwap routing pass and its 'stochastic' routing plugin were removed in 2.0 (deprecated in 1.3). Using routing_method='stochastic' now fails.",
    [N + "2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml (2.0.0)", "git 1.4.4..2.2.0: transpiler/passes/routing/stochastic_swap.py deleted"],
    "For transpile calls: routing_method='stochastic' -> routing_method='sabre' (the note's example). For direct StochasticSwap(...) use: the note recommends SabreSwap; the argument mapping is not in the sources.",
    True, "Direct StochasticSwap(...) constructor calls need a check against SabreSwap's signature; only the transpile example is sourced."))
B.append(bc(14, "class_removal", "reference", [T("qiskit.transpiler.passes.CXCancellation")],
    "The CXCancellation pass was removed in 2.0 (deprecated in 1.x). Importing or using it now fails.",
    [N + "2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml (2.0.0)", "git 1.4.4..2.2.0: transpiler/passes/optimization/cx_cancellation.py deleted"],
    "CXCancellation() -> InverseCancellation([CXGate()]); the note states they are semantically equivalent.", False, ""))
B.append(bc(15, "class_removal", "reference",
    [T("qiskit.transpiler.passes.PulseGates"), T("qiskit.transpiler.passes.ValidatePulseGates"), T("qiskit.transpiler.passes.RXCalibrationBuilder"),
     T("qiskit.transpiler.passes.RZXCalibrationBuilder"), T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"),
     T("qiskit.transpiler.passes.EchoRZXWeylDecomposition"), T("qiskit.transpiler.passes.NormalizeRXAngle"),
     T("qiskit.transpiler.passes.calibration")],
    "The pulse-calibration transpiler passes and the calibration package were removed in 2.0: PulseGates, ValidatePulseGates, "
    "RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition and NormalizeRXAngle "
    "(the note misspells NormalizeRXAngle). The rzx_templates helper went with them.",
    [N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "git 1.4.4..2.2.0: transpiler/passes/calibration/* and optimization/{echo_rzx_weyl_decomposition,normalize_rx_angle}.py deleted"],
    "No replacement in the sources.", True, NOREPL))
B.append(bc(16, "class_removal", "reference", [T("qiskit.transpiler.passes.ConvertConditionsToIfOps")],
    "The deprecated ConvertConditionsToIfOps pass was removed in 2.0 along with Instruction.condition, which it converted from.",
    [N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)", "git 1.4.4..2.2.0: transpiler/passes/utils/convert_conditions_to_if_ops.py deleted"],
    "The note says to use IfElseOp directly (e.g. with qc.if_test(...)); no drop-in pass.", True,
    "Only the IfElseOp direction is given; the per-circuit rewrite is left to the agent."))
B.append(bc(17, "method_removal", "reference",
    [T("qiskit.assemble"), T("qiskit.compiler.assemble"), T("qiskit.assembler")],
    "assemble and the qiskit.assembler package (assemble_circuits, assemble_schedules, disassemble, RunConfig) were removed in 2.0, "
    "together with the Qobj workflow they built.",
    [N + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml (2.0.0)", "git 1.4.4 qiskit/__init__.py binds assemble; 2.2.0 does not; qiskit/assembler/* deleted"],
    "The note says transpile and primitives take circuits directly, so the Qobj step is dropped. No API replacement.", True, NOREPL))
B.append(bc(18, "method_removal", "reference", [T("qiskit.circuit.Instruction", "assemble", False)],
    "Instruction.assemble was removed in 2.0 with the Qobj workflow.",
    [N + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml (2.0.0)", "git 1.4.4 instruction.py:396; absent at 2.2.0"],
    "Drop the call; no replacement.", True, NOREPL))
B.append(bc(19, "method_removal", "reference",
    [T("qiskit.schedule"), T("qiskit.sequence"), T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence"), T("qiskit.scheduler")],
    "schedule and sequence (top-level and in qiskit.compiler) and the qiskit.scheduler package were removed in 2.0 with Pulse.",
    [N + "2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (2.0.0)", N + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "git 1.4.4 qiskit/__init__.py and compiler/__init__.py bind schedule and sequence; 2.2.0 does not; qiskit/scheduler/* deleted"],
    "The note says there is no alternative.", True, NOREPL))
B.append(bc(20, "alias_removal", "import",
    [T("qiskit.qobj"), T("qiskit.providers.models"), T("qiskit.providers.provider"), T("qiskit.providers.backend_compat")],
    "The qiskit.qobj package, the qiskit.providers.models package (BackendConfiguration, BackendProperties, PulseDefaults, ...), "
    "qiskit.providers.provider and qiskit.providers.backend_compat were removed in 2.0 with the BackendV1 model. Imports from these modules fail.",
    [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", N + "2.0/remove-circuit-cruft-30740668cf2f04e0.yaml (2.0.0)", "git 1.4.4..2.2.0: qiskit/qobj/*, qiskit/providers/models/*, providers/provider.py, providers/backend_compat.py deleted"],
    "The note lists MeasLevel and MeasReturnType now importable from qiskit.result. No replacement for the rest.", True,
    "Only the MeasLevel/MeasReturnType move is sourced."))
B.append(bc(21, "class_removal", "reference",
    [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1"), T("qiskit.providers.BackendV2Converter"),
     T("qiskit.providers.BackendConfigurationError"), T("qiskit.providers.BackendPropertyError"),
     T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1")],
    "The BackendV1 model was removed in 2.0: BackendV1, BackendV2Converter, BackendConfigurationError, BackendPropertyError, Provider and ProviderV1. "
    "The Provider/ProviderV1 abstract base classes went at the same time.",
    [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", N + "2.0/remove_provider_abc-87b611c223311a40.yaml (2.0.0)", "git 1.4.4 providers/__init__.py and backend.py:42 vs 2.2.0 (absent)"],
    "Use BackendV2 (the note says it supersedes BackendV1). Not a drop-in: BackendV2 has a different interface, and Provider classes are no longer needed.", True,
    "BackendV2 is the stated successor, but the port from V1 code is not sourced."))
B.append(bc(22, "method_removal", "reference", [T("qiskit.providers.convert_to_target")],
    "convert_to_target (builds a Target from BackendV1 configuration and properties) was removed in 2.0.",
    [N + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "git 1.4.4 providers/__init__.py exports it; 2.2.0 does not"],
    "No direct replacement. Build the Target with Target.add_instruction.", True, NOREPL))
FAKES = ["FakeBackend", "FakeQasmBackend", "FakePulseBackend", "Fake1Q", "FakeOpenPulse2Q", "FakeOpenPulse3Q",
         "Fake5QV1", "Fake20QV1", "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1"]
B.append(bc(23, "class_removal", "reference",
    [T("qiskit.providers.fake_provider." + n) for n in FAKES] + [T("qiskit.providers.fake_provider.backends_v1")],
    "The V1 fake backend classes were removed from qiskit.providers.fake_provider in 2.0: the base classes FakeBackend, FakeQasmBackend, "
    "FakePulseBackend; FakeOpenPulse2Q, FakeOpenPulse3Q, Fake1Q; and the legacy fakes Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1.",
    [N + "2.0/remove-fake-v1-backends-b66bc47886702904.yaml (2.0.0)", "git 1.4.4 fake_provider/__init__.py:binds these names; 2.2.0 binds only GenericBackendV2 and the V2 fakes"],
    "The note's replacement is GenericBackendV2 for test backends. It builds a BackendV2 with a simulated run(), so behaviour and properties differ from the removed fakes.", True,
    "GenericBackendV2 is the sourced replacement but it is not a drop-in for the removed fakes' data."))
B.append(bc(24, "class_removal", "reference",
    [T("qiskit.primitives.Estimator"), T("qiskit.primitives.Sampler"), T("qiskit.primitives.BackendEstimator"),
     T("qiskit.primitives.BackendSampler"), T("qiskit.primitives.estimator"), T("qiskit.primitives.sampler"),
     T("qiskit.primitives.backend_estimator"), T("qiskit.primitives.backend_sampler")],
    "The Primitive V1 implementations Estimator, Sampler, BackendEstimator and BackendSampler were removed in 2.0. "
    "The explicitly versioned BaseEstimatorV1/BaseSamplerV1 remain.",
    [N + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)", "git 1.4.4 primitives/__init__.py binds these; 2.2.0 does not"],
    "The note names V2 replacements: Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2. "
    "V2 run() takes PUBs, so these are not drop-in.", True,
    "The V2 call shape and result shape differ from V1; the port is not sourced."))
B.append(bc(25, "alias_removal", "reference", [T("qiskit.primitives.BaseEstimator"), T("qiskit.primitives.BaseSampler")],
    "The non-versioned type aliases BaseEstimator and BaseSampler were removed in 2.0. Explicit BaseEstimatorV1 and BaseSamplerV1 remain.",
    [N + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)", "git 1.4.4 primitives/__init__.py binds BaseEstimator, BaseSampler; 2.2.0 primitives/base/__init__.py exports BaseEstimatorV1"],
    "BaseEstimator -> BaseEstimatorV1; BaseSampler -> BaseSamplerV1 (the note states they are aliases).", False, ""))
B.append(bc(26, "method_removal", "reference",
    [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"), T("qiskit.primitives.utils.final_measurement_mapping")],
    "The V1-only helpers init_circuit, init_observable and final_measurement_mapping were removed from qiskit/primitives/utils.py in 2.0.",
    [N + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)", "git 1.4.4 primitives/utils.py:36,58,87; absent at 2.2.0"],
    "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout, or mthree. "
    "Not drop-in: the helpers' return types and purpose differ from these.", True,
    "The note gives three replacements, but the return values differ; confirm per call site."))
B.append(bc(27, "class_removal", "reference",
    [T("qiskit.result.LocalReadoutMitigator"), T("qiskit.result.CorrelatedReadoutMitigator"), T("qiskit.result.BaseReadoutMitigator"), T("qiskit.result.mitigation")],
    "The qiskit.result.mitigation package (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator) was removed in 2.0 after deprecation in 1.3.",
    [N + "2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml (2.0.0)", "git 1.4.4 result/__init__.py binds them; 2.2.0 does not; result/mitigation/* deleted"],
    NOREPL, True, NOREPL))
B.append(bc(28, "method_removal", "reference",
    [T("qiskit.circuit.library.mcrx"), T("qiskit.circuit.library.mcry"), T("qiskit.circuit.library.mcrz"),
     T("qiskit.circuit.library.standard_gates.multi_control_rotation_gates")],
    "The multi-controlled rotation helpers mcrx, mcry and mcrz were removed from qiskit.circuit.library in 2.0 (module standard_gates.multi_control_rotation_gates deleted).",
    ["git 1.4.4 circuit/library/__init__.py and standard_gates/__init__.py bind mcrx, mcry, mcrz; 2.2.0 does not"],
    "No replacement in the sources.", True, NOREPL))
B.append(bc(29, "alias_removal", "import", [T("qiskit.circuit.classicalfunction")],
    "The classicalfunction package (classical_function, ClassicalFunction, BooleanExpression, ClassicalElement) was removed in 2.0 along with its tweedledum dependency.",
    [N + "2.0/remove_classical_function-7d9057bc5c77d268.yaml (2.0.0)", N + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml (2.0.0)", "git 1.4.4..2.2.0: circuit/classicalfunction/* deleted"],
    "The note points to PhaseOracle (now without tweedledum) and BitFlipOracleGate, and to PhaseOracleGate for 3.0. These are not drop-in: PhaseOracle now takes a string only.", True,
    "The note's replacement covers the phase oracle use case, not classical_function's other uses."))
B.append(bc(30, "alias_removal", "import",
    [T("qiskit.circuit.bit"), T("qiskit.circuit.quantumregister"), T("qiskit.circuit.classicalregister"), T("qiskit.circuit.register")],
    "The circuit submodules bit, quantumregister, classicalregister and register were removed in 2.0. The classes are now provided by the Rust extension, but "
    "the classes themselves (Bit, Qubit, Clbit, Register, QuantumRegister, ClassicalRegister, AncillaRegister) are still exported from qiskit.circuit, "
    "so only the module paths break.",
    ["git 1.4.4..2.2.0: circuit/bit.py, quantumregister.py, classicalregister.py, register.py deleted; 2.2.0 circuit/__init__.py re-exports the classes from _accelerate"],
    "from qiskit.circuit.quantumregister import QuantumRegister -> from qiskit.circuit import QuantumRegister (same for the other modules).", False, ""))
B.append(bc(31, "alias_removal", "import", [T("qiskit.circuit.add_control")],
    "The internal qiskit.circuit.add_control module (and its add_control function) was removed in 2.0; it moved to the private _add_control module. Not public API per the note.",
    [N + "2.0/private-add_control-2367872c0f7136c4.yaml (2.0.0)", "git 1.4.4 circuit/add_control.py renamed to _add_control.py at 2.2.0"],
    "add_control(SomeGate(...), ...) -> SomeGate(...).control(...) (Gate.control, per the note).", False, ""))
B.append(bc(32, "alias_removal", "import", [T("qiskit.utils.multiprocessing"), T("qiskit.utils.deprecate_pulse")],
    "The qiskit.utils.multiprocessing and qiskit.utils.deprecate_pulse modules were removed in 2.0. Their public names local_hardware_info and is_main_process are still exported from qiskit.utils.",
    ["git 1.4.4..2.2.0: qiskit/utils/multiprocessing.py and deprecate_pulse.py deleted; 2.2.0 qiskit/utils/__init__.py exports local_hardware_info, is_main_process"],
    "from qiskit.utils.multiprocessing import local_hardware_info -> from qiskit.utils import local_hardware_info.", False, ""))
B.append(bc(33, "method_removal", "reference", [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments")],
    "The deprecation decorators deprecate_function and deprecate_arguments were removed from qiskit.utils in 2.0 (deprecated since 0.24).",
    [N + "2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml (2.0.0)", "git 1.4.4 utils/deprecation.py:208,280 and utils/__init__.py export them; 2.2.0 has deprecate_func and deprecate_arg"],
    "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (the note's replacements; both exist in 2.2.0 utils/deprecation.py).", False, ""))
B.append(bc(34, "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "cast", False), T("qiskit.circuit.QuantumCircuit", "cbit_argument_conversion", True),
     T("qiskit.circuit.QuantumCircuit", "qbit_argument_conversion", True), T("qiskit.circuit.QuantumCircuit", "cls_instances", False),
     T("qiskit.circuit.QuantumCircuit", "cls_prefix", False)],
    "Five QuantumCircuit helper methods (cast, cbit_argument_conversion, qbit_argument_conversion, cls_instances, cls_prefix) were removed in 2.0 after deprecation in 1.2. The note calls them internal, but they are public names.",
    [N + "2.0/remove-circuit-cruft-30740668cf2f04e0.yaml (2.0.0)", "git 1.4.4 quantumcircuit.py:2351,2372,2407,1460,1478; absent at 2.2.0"],
    NOREPL, True, NOREPL))
B.append(bc(35, "field_removal", "reference",
    [T("qiskit.circuit.Instruction", "condition", False), T("qiskit.circuit.Instruction", "duration", False), T("qiskit.circuit.Instruction", "unit", False),
     T("qiskit.circuit.Gate", "condition", False), T("qiskit.circuit.Gate", "duration", False), T("qiskit.circuit.Gate", "unit", False)],
    "Instruction and Gate lost the deprecated properties condition, duration and unit in 2.0. Reads and writes now fail with AttributeError. Confirmed: none of the three is defined in 2.2.0 instruction.py.",
    [N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)", "git 1.4.4 instruction.py:186,368,379; absent at 2.2.0"],
    "Conditions: use IfElseOp (qc.if_test). Durations: set InstructionProperties.duration on the Target (the note's suggestion). No replacement for unit.", True,
    "The condition and unit paths have no fully sourced replacement; duration only through the Target."))
B.append(bc(36, "method_removal", "reference",
    [T("qiskit.circuit.Instruction", "c_if", True), T("qiskit.circuit.Instruction", "condition_bits", True),
     T("qiskit.circuit.Gate", "c_if", True), T("qiskit.circuit.InstructionSet", "c_if", True)],
    "Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if (the chained form qc.x(0).c_if(...)) were removed in 2.0 after deprecation in 1.3.",
    [N + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)", "git 1.4.4 instruction.py:528,657 and instructionset.py:110; absent at 2.2.0"],
    "qc.x(0).c_if(0, 1) -> with qc.if_test((qc.clbits[0], True)): qc.x(0) (the note's rewrite; QuantumCircuit.if_test exists at 2.2.0 quantumcircuit.py:7158).", False, ""))
B.append(bc(37, "default_value_change", "call", [T("qiskit.transpiler.passes.SolovayKitaev", "__init__", False)],
    "SolovayKitaev's recursion_degree default changed from 3 to 5 in 2.2.0 (the 2.1 note calls the defaults depth=12 and reps=5; the source parameter is recursion_degree, and depth=12 is a new keyword). "
    "Calls that leave recursion_degree out run a deeper search.",
    ["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml (2.1.0)", "git 1.4.4 transpiler/passes/synthesis/solovay_kitaev_synthesis.py:134 recursion_degree=3; 2.2.0 :135 recursion_degree=5"],
    "Pass recursion_degree=3 explicitly to keep the old default.", False, "", arg=[("recursion_degree", 0)]))
B.append(bc(38, "default_value_change", "call", [T("qiskit.qpy.dump")],
    "qpy.dump's use_symengine default changed from True to False in 2.2.0 (source: qpy/interface.py:86 vs :85). Calls that leave use_symengine out now serialise without symengine.",
    ["releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml (2.1.0)", "git 1.4.4 qpy/interface.py:86 use_symengine: bool = True; 2.2.0 :85 use_symengine: bool = False"],
    "Pass use_symengine=True explicitly to keep the old serialisation path. Loading still needs symengine for QPY formats 10-12.", False, "", arg=[("use_symengine", 3)]))
B.append(bc(39, "default_value_change", "call", [T("qiskit.qpy.dump")],
    "The default QPY format version written by qpy.dump changed from 13 to 16 in 2.2.0 (QPY_VERSION 13 -> 16 in qpy/common.py). Calls that leave version out write format 16, which older Qiskit releases cannot read.",
    ["releasenotes/notes/2.2/qpy-circuit-start-table-ac5d23c239bc4c68.yaml (2.2.0)", "git 1.4.4 qpy/common.py:28 QPY_VERSION = 13; 2.2.0 qpy/common.py:26 QPY_VERSION = 16"],
    "Pass version=13 (or another earlier version) explicitly to keep the old format.", False, "", arg=[("version", 4)]))
B.append(bc(40, "default_value_change", "call", [T("qiskit.synthesis.qs_decomposition")],
    "qs_decomposition's opt_a1 default changed from True to None in 2.2.0; None lets the function choose the value from whether the input is controlled. Calls that leave opt_a1 out may now produce a different CX count.",
    ["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml (2.2.0)", "git 1.4.4 synthesis/unitary/qsd.py opt_a1: bool = True; 2.2.0 opt_a1: bool | None = None"],
    "Pass opt_a1=True explicitly to keep the old behaviour.", False, "", arg=[("opt_a1", 1)]))
B.append(bc(41, "default_value_change", "call", [T("qiskit.synthesis.qs_decomposition")],
    "qs_decomposition's opt_a2 default changed from True to None in 2.2.0 (same change as opt_a1): calls that leave opt_a2 out may produce a different CX count.",
    ["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml (2.2.0)", "git 1.4.4 synthesis/unitary/qsd.py opt_a2: bool = True; 2.2.0 opt_a2: bool | None = None"],
    "Pass opt_a2=True explicitly to keep the old behaviour.", False, "", arg=[("opt_a2", 2)]))
B.append(bc(42, "null" if False else None, "call", [T("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like", True)],
    "BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit with the same qubits, clbits and metadata, not a BlueprintCircuit, and it no longer rebuilds the circuit (2.0). "
    "BlueprintCircuit.copy still returns a BlueprintCircuit. Source: 2.2.0 library/blueprintcircuit.py:281 returns QuantumCircuit.",
    [N + "2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml (2.0.0)", "git 2.2.0 qiskit/circuit/library/blueprintcircuit.py:281-300"],
    "If the client needs a BlueprintCircuit-typed copy, use .copy() and clear it; otherwise accept the QuantumCircuit. The sources do not give a one-line migration.", True,
    "The migration depends on whether the client relies on the returned type or on the rebuild."))
B.append(bc(43, None, "call", [T("qiskit.visualization.circuit_drawer")] if False else [T("qiskit.circuit.QuantumCircuit", "draw", False)],
    "The idle_wires default of QuantumCircuit.draw changed in 2.0: the signature still defaults to None, but the value it resolves to changed from True to 'auto' (config circuit_idle_wires default). "
    "With 'auto', wires with no operations are hidden once the circuit has a layout.",
    [N + "2.0/closes_12361-d3ea2c442a4a74a7.yaml (2.0.0)", "git 1.4.4 visualization/circuit/circuit_visualization.py:208 config default True; 2.2.0 :216 config default 'auto'"],
    "Pass idle_wires=True explicitly to show all wires as before.", False, "", arg=[("idle_wires", 9)]))
B.append(bc(44, None, "call", [T("qiskit.visualization.circuit_drawer")],
    "circuit_drawer's idle_wires default changed in 2.0 in the same way as QuantumCircuit.draw: None now resolves to 'auto' (hide idle wires on laid-out circuits).",
    [N + "2.0/closes_12361-d3ea2c442a4a74a7.yaml (2.0.0)", "git 1.4.4 visualization/circuit/circuit_visualization.py:208; 2.2.0 :216"],
    "Pass idle_wires=True explicitly to show all wires as before.", False, "", arg=[("idle_wires", 10)]))
for env_id, title, desc, ref in [
    (45, "python-dateutil", "python-dateutil is no longer a dependency of Qiskit (2.1). Clients that relied on Qiskit to install it must now install it themselves.",
     [N + "2.1/no-dateutil-ca2ca5f5a75fbb22.yaml (2.1.0)"]),
    (46, "sympy", "sympy is optional in 2.1 and no longer installed with Qiskit. TemplateOptimization, ParameterExpression.sympify, SparsePauliOp.simplify with parameterized coefficients and some visualisation raise MissingOptionalLibrary without it.",
     [N + "2.1/no-sympy-19687d5ca814042c.yaml (2.1.0)", "git 2.2.0 requirements.txt has no sympy (1.4.4 requirements.txt listed sympy>=1.3)"]),
    (47, "symengine", "symengine is no longer a required dependency in 2.1 (ParameterExpression is Rust-based). It is still needed to load QPY formats 10-12, and it is an optional extra in 2.2.0 pyproject.toml.",
     [N + "2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml (2.1.0)", "git 2.2.0 pyproject.toml:61 symengine>=0.11,<0.14 (optional extra)"]),
    (48, "32-bit platforms", "Qiskit 2.0 no longer supports Linux i686 or 32-bit Windows and publishes no 32-bit binaries; building from source on 32-bit is not guaranteed.",
     [N + "2.0/64-bit-only-4132f330ec7804b3.yaml (2.0.0)"]),
    (49, "Rust toolchain", "Minimum Rust for building Qiskit from source: 1.70 (1.x) -> 1.79 in 2.0 -> 1.85 in 2.2.0 (faer upgrade for Windows). Source builds with an older toolchain fail.",
     [N + "2.0/bump-msrv-f655886d03b493f2.yaml (2.0.0)", N + "2.2/bump-msrv-185-42b9306217cb816a.yaml (2.2.0)"]),
]:
    B.append(bc(env_id, None, "environment", [],
        "[Environment] " + desc, ref, "Install or provision the listed dependency or toolchain; no code change is required unless the client relies on the removed dependency.",
        False, ""))

# Stable ids 0..N-1, sequential as the schema requires.
assert [b["Id"] for b in B] == list(range(len(B))), "ids must be sequential"
doc = {"breaking_changes": B}
for name in ("bc_candidate_list.json", "bc_final_list.json"):
    with open(f"{WORK}/{name}", "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write("\n")
print("wrote", len(B), "breaking changes")
