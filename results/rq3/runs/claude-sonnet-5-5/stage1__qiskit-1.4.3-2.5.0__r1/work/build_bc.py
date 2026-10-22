import json
BCS = []


def bc(desc, ref, typ, ctype, targets=None, adapt="", req=False, reqinfo="", argf=None):
    co = {"type": ctype}
    if targets is not None:
        co["targets"] = [
            ({"fqn": f, "member": m, "uncertain": bool(u)} if m is not None else {"fqn": f, "member": None}) for (f, m, u) in targets
        ]
    if argf:
        co["argFilters"] = argf
    BCS.append({"Id": len(BCS), "Reference": ref, "BC_description": desc, "bc_type": typ,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfoFlag": req, "RequireInfo": reqinfo})


def T(*fqns):
    return [(f, None, False) for f in fqns]


def M(fqns, members, unc=False):
    return [(f, m, unc) for f in fqns for m in members]


QC = ["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit", "qiskit.QuantumCircuit"]
DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
INS = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"]
GATE = ["qiskit.circuit.Gate", "qiskit.circuit.gate.Gate"]
TARGET = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
BV2 = ["qiskit.providers.BackendV2", "qiskit.providers.backend.BackendV2"]
TR = ["qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"]
GPM = ["qiskit.transpiler.generate_preset_pass_manager",
       "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager",
       "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]
RN = "releasenotes/notes/"

# ---- Pulse
bc("Qiskit 2.0.0 removed Qiskit Pulse entirely (deprecated in 1.3): the qiskit.pulse package, pulse visualization (qiskit.visualization.pulse_drawer, pulse_drawer_v2, pulse_v2), qiskit.scheduler (sequence/schedule_circuit/ScheduleConfig). Verified: qiskit/pulse, qiskit/scheduler and qiskit/visualization/pulse_v2 exist at 1.4.3 and are absent at 2.5.0; pulse_drawer and pulse_drawer_v2 are no longer exported from qiskit.visualization.",
   [RN + "2.0/remove-pulse-eb43f66499092489.yaml [upgrade]", RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_misc]",
    "git diff --name-status 1.4.3 2.5.0 -- qiskit/pulse qiskit/scheduler qiskit/visualization/pulse_v2"],
   "alias_removal", "reference",
   T("qiskit.pulse", "qiskit.scheduler", "qiskit.visualization.pulse_v2", "qiskit.visualization.pulse_drawer",
     "qiskit.visualization.pulse_drawer_v2"),
   "No replacement in Qiskit 2.x. Before: `from qiskit import pulse; with pulse.build(backend) as s: ...` After: pulse-level control is not available; the release note says to stay on Qiskit < 2.0 if Pulse is required.")
bc("qiskit.compiler.schedule and qiskit.compiler.sequence (and the top-level qiskit.schedule / qiskit.sequence) were removed in 2.0.0 (deprecated 1.3). They translated circuits to pulse schedules. Verified: qiskit/compiler/scheduler.py and sequencer.py are deleted, and 'schedule', 'sequence' are no longer exported from qiskit/__init__.py or qiskit/compiler/__init__.py.",
   [RN + "2.0/remove-schedule-sequence-a6249577da8d1c86.yaml"], "method_removal", "reference",
   T("qiskit.compiler.schedule", "qiskit.compiler.sequence", "qiskit.schedule", "qiskit.sequence",
     "qiskit.compiler.scheduler", "qiskit.compiler.sequencer"),
   "Removed with no proposed alternative (release note). The client must drop the pulse-schedule lowering.")
bc("Calibration (pulse) support was removed from circuits and DAGs in 2.0.0: QuantumCircuit.calibrations, add_calibration and has_calibration_for; DAGCircuit.calibrations/has_calibration_for; DAGDependency.calibrations. Verified absent in qiskit/circuit/quantumcircuit.py, crates/circuit/src/dag_circuit.rs and qiskit/dagcircuit/dagdependency.py at 2.5.0 (present at 1.4.3).",
   [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_circuits]"], "field_removal", "reference",
   M(QC, ["calibrations", "add_calibration", "has_calibration_for"], True)
   + M(DAG, ["calibrations", "has_calibration_for"], True)
   + M(["qiskit.dagcircuit.DAGDependency", "qiskit.dagcircuit.dagdependency.DAGDependency"], ["calibrations"], True),
   "No replacement: custom pulse calibrations no longer exist. Remove the use; gate durations come from Target (`InstructionProperties.duration`).")
bc("Pulse-calibration API was removed from the transpiler Target in 2.0.0: Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, target_to_backend_properties, and the `calibration` constructor argument / property of InstructionProperties. Verified absent from qiskit/transpiler/target.py at 2.5.0.",
   [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]",
    RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler]"], "method_removal", "reference",
   M(TARGET, ["has_calibration", "get_calibration", "instruction_schedule_map",
              "update_from_instruction_schedule_map", "target_to_backend_properties"], True)
   + M(["qiskit.transpiler.InstructionProperties", "qiskit.transpiler.target.InstructionProperties"], ["calibration"], True),
   "Remove the calls. Instruction durations/errors are set through `Target.add_instruction(..., properties)` / `InstructionProperties(duration=..., error=...)`.")
bc("BackendV2 pulse helpers were removed in 2.0.0: BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel. Verified in qiskit/providers/backend.py (present 1.4.3, absent 2.5.0).",
   [RN + "2.0/remove-pulse-eb43f66499092489.yaml [upgrade_providers]"], "method_removal", "reference",
   M(BV2, ["instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"], True),
   "No replacement; remove the pulse-channel queries.")
bc("GenericBackendV2.__init__ no longer accepts pulse arguments (`calibrate_instructions`, pulse channel info); the 2.5.0 signature is (num_qubits, basis_gates=None, *, coupling_map, control_flow, dtm, dt, seed, noise_info), so everything after basis_gates is keyword-only. Verified in qiskit/providers/fake_provider/generic_backend_v2.py at both tags (1.4.3 has `calibrate_instructions` under @deprecate_pulse_arg).",
   [RN + "2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"], "optional_param_removal", "call",
   [("qiskit.providers.fake_provider.GenericBackendV2", "__init__", False),
    ("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", "__init__", False)],
   "Before: GenericBackendV2(5, calibrate_instructions=True) After: GenericBackendV2(5). Pass coupling_map etc. by keyword.")
bc("The transpiler's calibration passes were removed in 2.0.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and the rzx_templates() function (module qiskit.transpiler.passes.calibration). Verified deleted at 2.5.0.",
   [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"], "class_removal", "reference",
   T("qiskit.transpiler.passes.calibration", "qiskit.transpiler.passes.PulseGates",
     "qiskit.transpiler.passes.ValidatePulseGates", "qiskit.transpiler.passes.RXCalibrationBuilder",
     "qiskit.transpiler.passes.RZXCalibrationBuilder", "qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho",
     "qiskit.transpiler.passes.EchoRZXWeylDecomposition", "qiskit.transpiler.passes.NormalizeRXAngle",
     "qiskit.transpiler.passes.rzx_templates", "qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition",
     "qiskit.transpiler.passes.optimization.NormalizeRXAngle", "qiskit.transpiler.passes.scheduling.ValidatePulseGates",
     "qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates"),
   "No replacement; pulse-gate calibration building no longer exists.")
bc("The `inst_map` argument was removed from transpile(), generate_preset_pass_manager(), Target.from_configuration() and PassManagerConfig (2.0.0). Verified: 1.4.3 transpile signature (circuits, backend, basis_gates, inst_map, coupling_map, backend_properties, ...) vs 2.5.0 (circuits, backend, basis_gates, coupling_map, ...).",
   [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"], "optional_param_removal", "call",
   T(*TR) + T(*GPM)
   + [("qiskit.transpiler.Target", "from_configuration", False), ("qiskit.transpiler.target.Target", "from_configuration", False),
      ("qiskit.transpiler.PassManagerConfig", "__init__", False),
      ("qiskit.transpiler.passmanager_config.PassManagerConfig", "__init__", False)],
   "Remove `inst_map=...`; durations/errors belong in the Target.")

# ---- BackendV1
bc("The BackendV1 model was removed in 2.0.0 (deprecated 1.2): BackendV1, BackendV2Converter, convert_to_target, BackendPropertyError, BackendConfigurationError, and every class in qiskit/providers/models (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, Command, GateProperties, Nduv, UchannelLO, PulseQobjDef, models.JobStatus). Verified: qiskit/providers/backend_compat.py and providers/models/ are deleted; BackendV1 is absent from qiskit/providers/backend.py at 2.5.0.",
   [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_providers]"], "class_removal", "reference",
   T("qiskit.providers.BackendV1", "qiskit.providers.backend.BackendV1", "qiskit.providers.BackendV2Converter",
     "qiskit.providers.backend_compat", "qiskit.providers.convert_to_target", "qiskit.providers.BackendPropertyError",
     "qiskit.providers.BackendConfigurationError", "qiskit.providers.models",
     "qiskit.providers.exceptions.BackendPropertyError", "qiskit.providers.exceptions.BackendConfigurationError"),
   "Migrate to BackendV2: Before `class MyBackend(BackendV1)` After `class MyBackend(BackendV2)` implementing `target`, `max_circuits`, `_default_options`, `run`. `BackendV2Converter(backend_v1)` has no replacement; build a Target (e.g. Target.from_configuration) instead. For removed `models` classes read the values from backend.target / backend attributes (release note).")
bc("The legacy fake V1 backends and base classes were removed from qiskit.providers.fake_provider in 2.0.0: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (plus fake_provider.utils and backends_v1). At 2.5.0 the package only has GenericBackendV2. Verified with git ls-tree.",
   [RN + "2.0/remove-fake-v1-backends-b66bc47886702904.yaml"], "class_removal", "reference",
   [(f"qiskit.providers.fake_provider.{n}", None, False) for n in
    ["FakeBackend", "FakePulseBackend", "FakeQasmBackend", "Fake1Q", "FakeOpenPulse2Q", "FakeOpenPulse3Q", "Fake5QV1",
     "Fake20QV1", "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1", "backends_v1", "fake_backend",
     "fake_qasm_backend", "fake_pulse_backend", "utils"]],
   "Before: `from qiskit.providers.fake_provider import Fake5QV1` After: `from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5)` (the release note names GenericBackendV2 as the replacement; it simulates generic, not device-specific, noise).")
bc("The abstract provider classes Provider and ProviderV1 (qiskit.providers.provider) were removed in 2.0.0 (deprecated 1.1). Verified: qiskit/providers/provider.py deleted.",
   [RN + "2.0/remove_provider_abc-87b611c223311a40.yaml"], "class_removal", "reference",
   T("qiskit.providers.Provider", "qiskit.providers.ProviderV1", "qiskit.providers.provider"),
   "Remove ProviderV1/Provider as the parent class and implement `get_backend` yourself (release note example): `def get_backend(self, name=None, **kwargs): backends = self.backends(name, **kwargs); ...`.")
bc("The Qobj structures and the qiskit.qobj package were removed in 2.0.0 (deprecated 1.2): QobjExperimentHeader, QobjHeader, QasmQobj*, PulseQobj*, QobjMeasurementOption, PulseLibraryItem, GateCalibration, converters. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result. Verified qiskit/qobj is deleted and qiskit/result/models.py defines MeasLevel.",
   [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"], "class_removal", "reference",
   T("qiskit.qobj"),
   "Qobj has no replacement (use circuits/primitives directly). `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> `from qiskit.result import MeasLevel, MeasReturnType`.")
bc("assemble and the assembler package were removed in 2.0.0 (deprecated 1.2): qiskit.compiler.assemble (and top-level qiskit.assemble), qiskit.assembler.assemble_circuits, assemble_schedules, disassemble, RunConfig, and the Instruction.assemble method. Verified: qiskit/assembler, qiskit/compiler/assembler.py deleted; Instruction.assemble absent at 2.5.0.",
   [RN + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml"], "method_removal", "reference",
   T("qiskit.assemble", "qiskit.compiler.assemble", "qiskit.compiler.assembler", "qiskit.assembler")
   + M(INS, ["assemble"], True),
   "For parameter binding use `QuantumCircuit.assign_parameters` (the 1.2 deprecation note); there is no Qobj replacement (submit circuits via primitives / QPY / OpenQASM).")
bc("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed in 2.0.0; BasicSimulator can also no longer simulate classical control flow expressed with c_if/condition. Verified in qiskit/providers/basic_provider/basic_simulator.py.",
   [RN + "2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",
    RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_providers]"], "method_removal", "reference",
   M(["qiskit.providers.basic_provider.BasicSimulator", "qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],
     ["configuration", "run_experiment"], True),
   "Use `backend.target` (and backend attributes) instead of `backend.configuration()`; no replacement for run_experiment.")
bc("The BackendProperties object is no longer accepted by the transpiler: `backend_properties` removed from transpile(), PassManagerConfig, generate_preset_pass_manager(), generate_routing_passmanager(), generate_translation_passmanager() (`backend_props`), Target.from_configuration(); DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props) now take only a target (2.0.0). Verified against the 1.4.3 vs 2.5.0 signatures (DenseLayout(coupling_map, backend_prop, target) -> (coupling_map, target); VF2PostLayout(target, coupling_map, properties, seed, ...) -> (target, seed, ...), so positional callers shift too).",
   [RN + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml"], "optional_param_removal", "call",
   T(*TR) + T(*GPM)
   + [(f, "__init__", False) for f in ["qiskit.transpiler.PassManagerConfig", "qiskit.transpiler.passes.DenseLayout",
                                       "qiskit.transpiler.passes.VF2Layout", "qiskit.transpiler.passes.VF2PostLayout",
                                       "qiskit.transpiler.passes.UnitarySynthesis"]]
   + [("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager", None, False),
      ("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager", None, False),
      ("qiskit.transpiler.Target", "from_configuration", False)],
   "Remove `backend_properties=`/`properties=`/`backend_props=`; put gate errors/durations into a Target via `Target.add_instruction(...)` and pass `target=`. Positional callers of VF2PostLayout/DenseLayout must switch to keywords.")
bc("transpile() and generate_preset_pass_manager() no longer accept BackendV1 backends (2.0.0); plot_gate_map, plot_error_map, plot_circuit_layout, BackendSamplerV2 and BackendEstimatorV2 no longer accept BackendV1 either. Consequence of the BackendV1 removal.",
   [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler/upgrade_primitives/upgrade_visualization]"],
   None, "call",
   T(*TR) + T(*GPM)
   + T("qiskit.visualization.plot_gate_map", "qiskit.visualization.plot_error_map", "qiskit.visualization.plot_circuit_layout",
       "qiskit.primitives.BackendSamplerV2", "qiskit.primitives.BackendEstimatorV2"),
   "Pass a BackendV2 backend (or a Target). There is no automatic converter anymore.", True,
   "Only affects clients passing a BackendV1 instance; the locator cannot see the backend type at the call site, so every call matches. Decide by tracing where the backend comes from.")
bc("qiskit.result.Result.__init__ no longer accepts positional arguments (everything is keyword-only) and `qobj_id` is no longer used (it lands in metadata as a generic kwarg). Verified: 1.4.3 `__init__(self, *args, date=None, ...)` vs 2.5.0 `__init__(self, *, backend_name=None, ...)`.",
   [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"], "var_positional_removal", "call",
   [("qiskit.result.Result", "__init__", False), ("qiskit.result.result.Result", "__init__", False)],
   "Before: Result('name', '1.0', 'qobj_id', 'job_id', True, results) After: Result(backend_name='name', backend_version='1.0', job_id='job_id', success=True, results=results).")
bc("qiskit.result.mitigation was removed in 2.0.0 (deprecated 1.3): LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utilities. Verified: qiskit/result/mitigation deleted and the names are not exported from qiskit.result.",
   [RN + "2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"], "class_removal", "reference",
   T("qiskit.result.mitigation", "qiskit.result.LocalReadoutMitigator", "qiskit.result.CorrelatedReadoutMitigator",
     "qiskit.result.BaseReadoutMitigator"),
   "No Qiskit alternative; the release note points to the mthree package (qiskit-addon-mthree).")

# ---- primitives
bc("V1 primitive implementations and aliases were removed in 2.0.0 (deprecated 1.2): qiskit.primitives.Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler, and the utility functions init_circuit, init_observable, final_measurement_mapping (qiskit.primitives.utils). BaseEstimatorV1/BaseSamplerV1 remain. Verified: class definitions are gone at 2.5.0.",
   [RN + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"], "class_removal", "reference",
   T("qiskit.primitives.Estimator", "qiskit.primitives.Sampler", "qiskit.primitives.BackendEstimator",
     "qiskit.primitives.BackendSampler", "qiskit.primitives.BaseEstimator", "qiskit.primitives.BaseSampler",
     "qiskit.primitives.estimator", "qiskit.primitives.sampler", "qiskit.primitives.backend_estimator",
     "qiskit.primitives.backend_sampler", "qiskit.primitives.base.BaseEstimator", "qiskit.primitives.base.BaseSampler",
     "qiskit.primitives.base.base_estimator.BaseEstimator", "qiskit.primitives.base.base_sampler.BaseSampler",
     "qiskit.primitives.utils.init_circuit", "qiskit.primitives.utils.init_observable",
     "qiskit.primitives.utils.final_measurement_mapping"),
   "Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2 (V2 interface: run takes PUBs `[(circuit, observables, params)]`, results are PrimitiveResult/PubResult, not EstimatorResult/SamplerResult). init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp(...); final_measurement_mapping -> mthree.utils.final_measurement_mapping.")

# ---- circuit data model
bc("Instruction.condition, c_if(), condition_bits and InstructionSet.c_if were removed in 2.0.0 (deprecated 1.3). Verified in qiskit/circuit/instruction.py and instructionset.py. Classical conditioning must use control flow (IfElseOp / `with qc.if_test(...)`).",
   [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"], "method_removal", "reference",
   M(INS + GATE + ["qiskit.circuit.InstructionSet", "qiskit.circuit.instructionset.InstructionSet"], ["c_if", "condition_bits"], True)
   + M(INS + GATE, ["condition"], False),
   "Before: `qc.x(0).c_if(clbit, 1)` After: `with qc.if_test((clbit, True)): qc.x(0)` (release note example).")
bc("Instruction/Gate `duration` and `unit` constructor arguments were removed in 2.0.0 (deprecated 1.3). 1.4.3 `Instruction.__init__(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None)` became `(name, num_qubits, num_clbits, params, label=None)` and `Gate.__init__(name, num_qubits, params, label=None, duration=None, unit='dt')` lost duration/unit; a positional `label` on Instruction moves from index 6 to 4. Verified in qiskit/circuit/instruction.py and gate.py.",
   [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"], "optional_param_removal", "call",
   [(f, "__init__", False) for f in INS + GATE],
   "Remove duration/unit; set durations in the Target (`InstructionProperties.duration`, seconds).")
bc("Reading or writing the Instruction.duration / Instruction.unit attributes (and Gate's) no longer works (removed 2.0.0). QuantumCircuit.duration stays deprecated until 3.0.",
   [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]",
    RN + "2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml"], "field_removal", "reference",
   M(INS + GATE, ["duration", "unit"], False),
   "Use Target durations, or `QuantumCircuit.estimate_duration(target)` for circuit durations.")
bc("QuantumCircuit.cast, cls_instances, cls_prefix, cbit_argument_conversion and qbit_argument_conversion were removed in 2.0.0 (deprecated 1.2). Verified absent in qiskit/circuit/quantumcircuit.py at 2.5.0.",
   [RN + "2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"], "method_removal", "reference",
   M(QC, ["cast", "cls_instances", "cls_prefix", "cbit_argument_conversion", "qbit_argument_conversion"], True),
   "No replacement (internal helpers).")
bc("The deprecated `dag` argument of DAGNode/DAGOpNode/DAGInNode/DAGOutNode constructors was removed in 2.0.0, and DAGNode.sort_key was removed. Verified in crates/circuit/src/dag_node.rs (1.4.3 py_new `(op, qargs=None, cargs=None, *, dag=None)` and a sort_key getter; both gone at 2.5.0).",
   [RN + "2.0/removal_13022-13f237b337e3d5fb.yaml", RN + "2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml"],
   "optional_param_removal", "reference",
   T("qiskit.dagcircuit.DAGNode", "qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.DAGInNode", "qiskit.dagcircuit.DAGOutNode"),
   "Drop `dag=`; for sort_key use the release-note snippet `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))` (str(node.wire) for in/out nodes).")
bc("DAGCircuit.control_flow_op_nodes() now always returns a list; previously it returned None when the DAG had no control-flow ops. Verified: 1.4.3 returns `PyResult<Option<Vec<..>>>` with Ok(None); 2.5.0 `PyResult<Vec<..>>`. Code testing `is None` breaks.",
   [RN + "2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"], None, "call",
   M(DAG, ["control_flow_op_nodes"], True),
   "Before: `if dag.control_flow_op_nodes() is None:` After: `if not dag.control_flow_op_nodes():`.")
bc("QuantumCircuit.measure_active now names the created classical register `meas` instead of `measure`. Verified in qiskit/circuit/quantumcircuit.py (2.5.0 `_create_creg(len(qubits_to_measure), \"meas\")`).",
   [RN + "2.0/closes_12345-2356fd2d919e3f4a.yaml"], None, "call",
   M(QC, ["measure_active"], True),
   "Look the register up as `meas` (counts keys / `circuit.cregs[0].name`) instead of `measure`.")
bc("Bit and Register (and subclasses) can no longer be subclassed or instantiated directly (they are now Rust classes), and are no longer guaranteed comparable with `is` (2.0.0). Verified: qiskit/circuit/bit.py and register.py deleted; crates/circuit/src/bit.rs.",
   [RN + "2.0/add-bit-register-rust-979dd113aefb3563.yaml"], "base_class_removal", "subclass",
   T("qiskit.circuit.Bit", "qiskit.circuit.Register", "qiskit.circuit.bit.Bit", "qiskit.circuit.register.Register"),
   "Do not subclass/instantiate Bit/Register; use Qubit/Clbit/QuantumRegister/ClassicalRegister, and compare with `==` not `is`.")
bc("qiskit.circuit.add_control (the module and function add_control) was removed from the public path in 2.0.0 (a private qiskit/circuit/_add_control.py remains). Verified: qiskit/circuit/add_control.py absent at 2.5.0.",
   [RN + "2.0/private-add_control-2367872c0f7136c4.yaml"], "alias_removal", "reference",
   T("qiskit.circuit.add_control"),
   "Before: `add_control(SomeGate(...), ...)` After: `SomeGate(...).control(...)` (Gate.control).")
bc("The qiskit.circuit.classicalfunction module (ClassicalFunction, classical_function, ClassicalElement, BooleanExpression) was removed in 2.0.0; BooleanExpression now lives in qiskit.synthesis.boolean. PhaseOracle no longer accepts `synthesizer`, and `expression` must be a str or BooleanExpression. Verified in qiskit/circuit/library/phase_oracle.py (1.4.3 `(expression, synthesizer=None, var_order=None)` vs 2.5.0 `(expression, var_order=None)`).",
   [RN + "2.0/remove_classical_function-7d9057bc5c77d268.yaml", RN + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],
   "class_removal", "reference",
   T("qiskit.circuit.classicalfunction")
   + [("qiskit.circuit.library.PhaseOracle", "__init__", False), ("qiskit.circuit.library.phase_oracle.PhaseOracle", "__init__", False)],
   "Use PhaseOracleGate / BitFlipOracleGate (qiskit.circuit.library) for boolean-expression oracles; drop `synthesizer=`. They are Gate classes, not QuantumCircuit subclasses.")
bc("Module qiskit.circuit.library.standard_gates.multi_control_rotation_gates (functions mcrx, mcry, mcrz) was removed and the names are no longer exported from qiskit.circuit.library.standard_gates. The implementation moved to qiskit/synthesis/multi_controlled/multi_control_rotation_gates.py and backs QuantumCircuit.mcrx/mcry/mcrz. Not in the release notes; verified by the deleted file in `git diff --name-status` and by `git grep`.",
   ["git diff --name-status 1.4.3 2.5.0 -- qiskit/circuit/library/standard_gates/multi_control_rotation_gates.py",
    "qiskit/circuit/quantumcircuit.py:5341 (2.5.0)"], "alias_removal", "reference",
   T("qiskit.circuit.library.standard_gates.mcrx", "qiskit.circuit.library.standard_gates.mcry",
     "qiskit.circuit.library.standard_gates.mcrz", "qiskit.circuit.library.standard_gates.multi_control_rotation_gates"),
   "Use `QuantumCircuit.mcrx/mcry/mcrz`.", True,
   "Signature of the moved functions in qiskit.synthesis.multi_controlled.multi_control_rotation_gates was not compared with the old ones, so no direct-import migration is given.")
bc("The module qiskit.utils.multiprocessing was removed; `local_hardware_info` and `is_main_process` remain importable from qiskit.utils (now defined in qiskit/utils/parallel.py). Importing from qiskit.utils.multiprocessing fails. Not in the release notes found; verified from `git diff --name-status` and qiskit/utils/__init__.py at 2.5.0.",
   ["git diff --name-status 1.4.3 2.5.0 -- qiskit/utils/multiprocessing.py", "qiskit/utils/__init__.py (2.5.0)"],
   "alias_removal", "reference",
   T("qiskit.utils.multiprocessing"),
   "Before: `from qiskit.utils.multiprocessing import local_hardware_info` After: `from qiskit.utils import local_hardware_info`.")
bc("The deprecated decorators qiskit.utils.deprecate_function and deprecate_arguments were removed in 2.0.0. Verified absent from qiskit/utils/deprecation.py and qiskit.utils.",
   [RN + "2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"], "method_removal", "reference",
   T("qiskit.utils.deprecate_function", "qiskit.utils.deprecate_arguments", "qiskit.utils.deprecation.deprecate_function",
     "qiskit.utils.deprecation.deprecate_arguments"),
   "`@deprecate_function` -> `@deprecate_func`; `@deprecate_arguments` -> `@deprecate_arg` (qiskit.utils).")
bc("BlueprintCircuit.copy_empty_like now returns an empty plain QuantumCircuit (same qubits/clbits/metadata) instead of a BlueprintCircuit (2.0.0, issue #13535).",
   [RN + "2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml", "https://github.com/Qiskit/qiskit/issues/13535"], None, "call",
   [("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like", True),
    ("qiskit.circuit.library.blueprintcircuit.BlueprintCircuit", "copy_empty_like", True)],
   "If the BlueprintCircuit type is needed use `copy()` (still returns a BlueprintCircuit).")

# ---- transpiler
bc("The legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures were removed in 2.0.0. Verified: files deleted at 2.5.0.",
   [RN + "2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],
   "class_removal", "reference",
   T(*[f"qiskit.transpiler.passes.{n}" for n in ["ASAPSchedule", "ALAPSchedule", "DynamicalDecoupling", "AlignMeasures"]]
     + [f"qiskit.transpiler.passes.scheduling.{n}" for n in ["ASAPSchedule", "ALAPSchedule", "DynamicalDecoupling", "AlignMeasures"]]
     + ["qiskit.transpiler.passes.scheduling.alignments.AlignMeasures", "qiskit.transpiler.passes.scheduling.asap",
        "qiskit.transpiler.passes.scheduling.alap", "qiskit.transpiler.passes.scheduling.dynamical_decoupling",
        "qiskit.transpiler.passes.scheduling.base_scheduler"]),
   "ASAPSchedule -> ASAPScheduleAnalysis, ALAPSchedule -> ALAPScheduleAnalysis (both followed by PadDelay to insert delays), DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule (release note). They need a Target or InstructionDurations.")
bc("PadDelay and PadDynamicalDecoupling must now be given a `target` or `durations`, otherwise they raise (2.0.0) because instruction.duration was removed. Verified in qiskit/transpiler/passes/scheduling/padding/base_padding.py (`if not self.target and not self.durations`).",
   [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"], None, "call",
   [("qiskit.transpiler.passes.PadDelay", "__init__", False), ("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__", False)],
   "Before: PadDelay() After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)).")
bc("ConvertConditionsToIfOps, CXCancellation and StochasticSwap were removed in 2.0.0, and so was the built-in routing plugin name \"stochastic\" (routing_method='stochastic'). Verified: files deleted at 2.5.0.",
   [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", RN + "2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",
    RN + "2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml"], "class_removal", "reference",
   T("qiskit.transpiler.passes.ConvertConditionsToIfOps", "qiskit.transpiler.passes.CXCancellation",
     "qiskit.transpiler.passes.StochasticSwap", "qiskit.transpiler.passes.utils.ConvertConditionsToIfOps",
     "qiskit.transpiler.passes.optimization.CXCancellation", "qiskit.transpiler.passes.routing.StochasticSwap",
     "qiskit.transpiler.passes.routing.stochastic_swap", "qiskit.transpiler.passes.optimization.cx_cancellation"),
   "CXCancellation() -> InverseCancellation([CXGate()]); StochasticSwap -> SabreSwap (`routing_method='sabre'`); ConvertConditionsToIfOps -> use IfElseOp directly. A string routing_method='stochastic' is not visible to the locator.")
bc("transpile() and generate_preset_pass_manager() no longer accept `instruction_durations` (removed 2.0.0; deprecated 1.3). Verified in both signatures.",
   [RN + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml"], "optional_param_removal", "call",
   T(*TR) + T(*GPM),
   "Before: transpile(qc, instruction_durations=d) After: build `Target.from_configuration(basis_gates=..., num_qubits=..., instruction_durations=d)` and pass `target=`.",
   argf={"keywords": ["instruction_durations"]})
bc("transpile() and generate_preset_pass_manager() no longer accept `timing_constraints` (removed 2.0.0; deprecated 1.3). Verified in both signatures.",
   [RN + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml"], "optional_param_removal", "call",
   T(*TR) + T(*GPM),
   "Before: transpile(qc, timing_constraints=tc) After: `Target.from_configuration(..., timing_constraints=tc)` passed as `target=`.",
   argf={"keywords": ["timing_constraints"]})
bc("Positional-argument shift in transpile(): 1.4.3 `transpile(circuits, backend, basis_gates, inst_map, coupling_map, backend_properties, initial_layout, ..., instruction_durations, dt, ...)` became 2.5.0 `transpile(circuits, backend, basis_gates, coupling_map, initial_layout, ...)`, so any positional argument from index 3 on is mis-bound. Verified from the two signatures.",
   ["qiskit/compiler/transpiler.py (1.4.3 vs 2.5.0)"], "param_reordering", "call",
   T(*TR), "Pass everything after `basis_gates` by keyword.", argf={"minArgs": 4, "maxArgs": 40})
bc("Positional-argument shift in generate_preset_pass_manager(): 1.4.3 `(optimization_level, backend, target, basis_gates, inst_map, coupling_map, instruction_durations, backend_properties, timing_constraints, initial_layout, ...)` became 2.5.0 `(optimization_level, backend, target, basis_gates, coupling_map, initial_layout, ...)`. Verified from both signatures.",
   ["qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py (1.4.3 vs 2.5.0)"], "param_reordering", "call",
   T(*GPM), "Pass everything after `basis_gates` by keyword.", argf={"minArgs": 5, "maxArgs": 40})
bc("Custom basis gates in the `basis_gates` argument of transpile()/generate_preset_pass_manager() raise ValueError in 2.0.0; passing `coupling_map`/`basis_gates` together with a `backend` emits a UserWarning; gates of >= 3 qubits with a custom coupling_map raise ValueError. Behaviour behind unchanged argument names.",
   [RN + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml"], None, "call",
   T(*TR) + T(*GPM),
   "Create a Target with a custom name mapping: `Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, custom_name_mapping={'my_x': XGate()})` and pass `target=`.", True,
   "The ValueError/UserWarning conditions come from the release note only; the corresponding checks were not located in qiskit/transpiler source. Review call sites manually.")
bc("generate_routing_passmanager: `backend_properties` removed and the default of `seed_transpiler` changed from None to -1 (2.0.0). Verified in qiskit/transpiler/preset_passmanagers/common.py (1.4.3 `(routing_pass, target, coupling_map=None, vf2_call_limit=None, backend_properties=None, seed_transpiler=None, ...)`, 2.5.0 `(..., vf2_call_limit=None, seed_transpiler=-1, ...)`).",
   [RN + "2.0/vf2-order-3ef2b4ca5ebd0588.yaml"], "default_value_change", "call",
   T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager",
     "qiskit.transpiler.preset_passmanagers.generate_routing_passmanager"),
   "To keep the old behaviour pass `seed_transpiler=None` explicitly.",
   argf={"omits": [{"name": "seed_transpiler", "position": 5}]})
bc("Preset-pass-manager plugin contract changed in 2.0.0: translation-stage plugins must respect gate directionality of the Target (the preset managers no longer add the fix-up passes), the implicit `pre_optimization` stage is no longer populated, and the plugin names `default` (routing and translation) are reserved for the built-in plugins; the default routing_method/translation_method are now \"default\" (an alias of sabre/translator in 2.0). Verified in qiskit/transpiler/preset_passmanagers/builtin_plugins.py.",
   [RN + "2.0/translation-direction-40059e267f77e178.yaml", RN + "2.0/default-routing-e63e1bf5a1a78891.yaml",
    RN + "2.0/default-translation-stage-9d0335e354751af0.yaml"], None, "subclass",
   T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"),
   "Add `GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)` to the translation plugin's PassManager (release-note example); set routing_method='sabre' / translation_method='translator' explicitly to pin behaviour.")
bc("SolovayKitaev changes: the default recursion_degree of SolovayKitaev/SolovayKitaevSynthesis is 5 instead of 3 and a `depth=12` keyword was added (2.1); the basic-approximation serialization changed from .npy to a Rust bincode format in 2.1 and again in 2.4 (files saved with <= 2.3 cannot be loaded by >= 2.4); the pass no longer raises on single-qubit ops without to_matrix (2.0). Verified recursion_degree defaults in solovay_kitaev_synthesis.py (3 at 1.4.3, 5 at 2.5.0) and the new keyword-only signature.",
   [RN + "2.1/sk-rust-cfd5b85115e7e858.yaml", RN + "2.0/sk-ignore-unsupported-ops-8d7d5f6fca255ffb.yaml",
    RN + "2.4/upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml"], "default_value_change", "call",
   [("qiskit.transpiler.passes.SolovayKitaev", "__init__", False), ("qiskit.transpiler.passes.SolovayKitaevSynthesis", "__init__", False),
    ("qiskit.synthesis.SolovayKitaevDecomposition", "__init__", False),
    ("qiskit.synthesis.SolovayKitaevDecomposition", "load_basic_approximations", False)],
   "Pass `recursion_degree=3` to keep the old precision; regenerate saved basic-approximation files with Qiskit >= 2.4 via `SolovayKitaevDecomposition.save_basic_approximations`.")
bc("qs_decomposition defaults changed in 2.2: opt_a1 and opt_a2 are now None (chosen automatically) instead of True. Verified in qiskit/synthesis/unitary/qsd.py (1.4.3 `opt_a1: bool = True, opt_a2: bool = True`; 2.5.0 `bool | None = None`). Setting them explicitly is deprecated in 2.5.",
   [RN + "2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml", RN + "2.5/deprecation_15004-27fdb0281d08d502.yaml"],
   "default_value_change", "call",
   T("qiskit.synthesis.qs_decomposition", "qiskit.synthesis.unitary.qsd.qs_decomposition"),
   "To keep the previous behaviour pass `opt_a1=True, opt_a2=True` (these arguments are deprecated in 2.5).",
   argf={"omits": [{"name": "opt_a1", "position": 1}, {"name": "opt_a2", "position": 2}]})
bc("ProductFormula (and LieTrotter, SuzukiTrotter, QDrift) `atomic_evolution` callables must have the signature (circuit, operator, time) -> None; the old (operator, time) -> QuantumCircuit form (deprecated 1.4) is not accepted in 2.0.0. Verified in qiskit/synthesis/evolution/product_formula.py (the 1.4.3 deprecate_arg wrapper accepting 2-parameter callables is gone).",
   [RN + "2.0/fixes_13858-2dacfc0431c1a6ea.yaml"], None, "call",
   [(f, "__init__", False) for f in ["qiskit.synthesis.ProductFormula", "qiskit.synthesis.LieTrotter", "qiskit.synthesis.SuzukiTrotter",
                                     "qiskit.synthesis.QDrift", "qiskit.synthesis.evolution.ProductFormula",
                                     "qiskit.synthesis.evolution.LieTrotter", "qiskit.synthesis.evolution.SuzukiTrotter",
                                     "qiskit.synthesis.evolution.QDrift"]],
   "Before: `def evo(op, time): qc = QuantumCircuit(n); ...; return qc` After: `def evo(qc, op, time): <append the evolution of op for time to qc>` (modify the passed circuit, return None).")

# ---- visualization
bc("Circuit drawers: the default of `idle_wires` is now \"auto\" (hides idle wires when the circuit has a .layout) instead of True (2.0.0). Verified in qiskit/visualization/circuit/circuit_visualization.py (`default_idle_wires = config.get(\"circuit_idle_wires\", \"auto\")`). Only calls that do not pass idle_wires are affected.",
   [RN + "2.0/closes_12361-d3ea2c442a4a74a7.yaml"], "default_value_change", "call",
   T("qiskit.visualization.circuit_drawer", "qiskit.visualization.circuit.circuit_visualization.circuit_drawer")
   + M(QC, ["draw"], True),
   "To keep the old output pass `idle_wires=True`.",
   argf={"omits": [{"name": "idle_wires", "position": None}]})
bc("The timeline drawer now requires the `target` argument (2.0.0) because instructions no longer carry durations. Release note; the 2.5.0 interface lists `target` in qiskit/visualization/timeline/interface.py draw().",
   [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_visualization]"], "required_param_addition", "call",
   T("qiskit.visualization.timeline_drawer", "qiskit.visualization.timeline.draw", "qiskit.visualization.timeline.interface.draw"),
   "Before: timeline_drawer(scheduled_circuit) After: timeline_drawer(scheduled_circuit, target=backend.target).",
   argf={"omits": [{"name": "target", "position": None}]})

# ---- qpy / env
bc("qpy.dump can no longer emit QPY versions < 13 (QPY_COMPATIBILITY_VERSION 10 -> 13) and the default QPY_VERSION is 17 at 2.5.0 (13 at 1.4.3), so payloads written with the default are not readable by Qiskit versions that predate that format; ScheduleBlock serialization was removed; qpy.load can raise MissingOptionalLibrary for v10-12 payloads when symengine is missing (or sympy for < v13). Verified in qiskit/qpy/common.py.",
   [RN + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", RN + "2.0/remove-pulse-qpy-07a96673c8f10e38.yaml",
    RN + "2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml", "qiskit/qpy/common.py"], "default_value_change", "call",
   T("qiskit.qpy.dump", "qiskit.qpy.load", "qiskit.qpy.interface.dump", "qiskit.qpy.interface.load"),
   "Pass `version=13` (or the lowest version your consumers support, >= 13) to dump; install `symengine` (0.11.0 or 0.13.0) to load v10-12 payloads.")
bc("Dependencies changed: sympy is optional since 2.1 (ParameterExpression.sympify, SparsePauliOp.simplify with parameterized coefficients, TemplateOptimization, array_to_latex and Operator.draw('latex') raise MissingOptionalLibrary without it); symengine is no longer installed (replaced by an internal Rust engine, still needed for loading QPY v10-12); python-dateutil and psutil are no longer installed.",
   [RN + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", RN + "2.1/no-sympy-19687d5ca814042c.yaml",
    RN + "2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml", RN + "2.1/no-dateutil-ca2ca5f5a75fbb22.yaml"],
   None, "environment", None,
   "Add `sympy` (and `symengine` for old QPY, `python-dateutil` if used directly) to the client's own dependencies.")
bc("Runtime requirements: Python >= 3.10 (3.9 dropped in 2.3), NumPy >= 2.0 (2.5), rustworkx >= 0.15, 64-bit platforms only (2.0), manylinux_2_28 wheels / glibc >= 2.28 (2.4).",
   [RN + "2.3/drop-python3.9-6aedf82b4aa9ad54.yaml", RN + "2.5/bump-numpy-1d0810023b17c90c.yaml",
    RN + "2.0/64-bit-only-4132f330ec7804b3.yaml", RN + "2.4/bump-manylinux-1e139c60ca73b7b4.yaml"],
   None, "environment", None,
   "Run on Python >= 3.10 with NumPy >= 2.0.")
bc("Behaviour changes behind unchanged signatures, recorded but not locatable: Gate.control/XGate.control etc. with annotated=True return native controlled-gate classes instead of AnnotatedOperation (2.2/2.3); HalfAdderGate and ModularAdderGate definitions changed (2.1/2.2; old behaviour via adder_qft_d00); ExcitationPreserving uses XXPlusYYGate (2.1); UnitaryGate.control uses qs_decomposition (2.1); CircuitInstruction.params of a UnitaryGate no longer holds the matrix (2.0); control-flow ops, UnitaryGate and standard gates stored in a circuit are copies, not shared references (2.0-2.3); standard-gate definition circuits have name None (2.3); SparsePauliOp.assign_parameters returns complex coeffs when fully bound (2.2); CommutationChecker / RemoveIdentityEquivalent use a 1e-12 tolerance (2.0); CSPLayout results differ for a fixed seed (2.4); the OpenQASM 3 exporter emits a typed for-loop variable (2.4).",
   [RN + "2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml", RN + "2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml",
    RN + "2.1/add-new-half-adder-6532be58252b2a86.yaml", RN + "2.2/VanRentergem_modular_adder-957957b56b8e57fb.yaml",
    RN + "2.0/unitary-gate-rs-e51f0928d053accd.yaml", RN + "2.3/control-flow-rs-639506776f571c86.yaml",
    RN + "2.3/clib-definition-noname-75d0daf1355f4038.yaml", RN + "2.2/sparsepauliop-assign_parameters-dtype-c0fef1f957beb1b2.yaml",
    RN + "2.0/cc-gate-fidelity-bde7a01dc8c56e29.yaml", RN + "2.4/csplayout-seed-change-907ae581a22ed14a.yaml",
    RN + "2.4/fix_qasm3_export_for_loop-23429092276a53fa.yaml"],
   None, "environment", None,
   "Case by case; none has a mechanical Before -> After. Re-check tests that assert exact gate lists, definitions, seeds or exported text.", True,
   "Aggregated behaviour changes taken from release notes; not individually verified against source here and not expressible as a pattern.")

json.dump({"breaking_changes": BCS}, open("/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.4.3-2.5.0__r1/work/bc_final_list.json", "w"), indent=1)
print(len(BCS))
