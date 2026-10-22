import json
N="releasenotes/notes/1.3/"
def t(fqn,member=None,**k):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=True
    d.update(k); return d
bcs=[]
def add(desc,ref,bt,typ,targets,adapt,flag=False,info="",filters=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bt,"Changed_object":co,"Adaptation_method":adapt,"RequireInfo":info,"RequireInfoFlag":flag})
add("qiskit.qpy.dump now emits QPY format version 13 by default (QPY_VERSION 12 -> 13 in qiskit/qpy/common.py, 1.3.0). Payloads written without an explicit version can only be loaded by Qiskit >= 1.3.0.",[N+"add-qpy-v13-3b22ae33045af6c1.yaml","qiskit/qpy/common.py QPY_VERSION"],None,"call",[t("qiskit.qpy.dump"),t("qiskit.qpy.interface.dump")],
 "Before: qpy.dump(qc, f)  After (if older Qiskit must read it): qpy.dump(qc, f, version=12)",
 filters={"omits":[{"name":"version","position":2}]})
add("QuantumVolume circuits generated for a given seed differ from 1.2 (new internal RNG; 1.3.0).",[N+"add-qv-function-a8990e248d5e7e1a.yaml"],None,"call",[t("qiskit.circuit.library.QuantumVolume"),t("qiskit.circuit.library.quantum_volume.QuantumVolume")],
 "To reproduce 1.2 circuits, generate them with Qiskit 1.2 (flatten=True), export with qpy.dump and load with 1.3 (release note).")
add("BackendSamplerV2 no longer clears circuit metadata before calling backend.run() (source: backend_sampler_v2.py now passes clear_metadata=False; 1.3.0).",[N+"backend-sampler-v2-level1-dc13af460cd38454.yaml","qiskit/primitives/backend_sampler_v2.py"],None,"reference",[t("qiskit.primitives.BackendSamplerV2"),t("qiskit.primitives.backend_sampler_v2.BackendSamplerV2")],
 "Before: sampler.run([qc]) After (to keep old behaviour): qc.metadata.clear() before sampler.run([qc])")
add("DAGNode/DAGOpNode objects returned from DAGCircuit methods are no longer shared references (DAGCircuit moved to Rust in 1.3.0); identity checks (`is`) on nodes fail and in-place mutation of a node (e.g. node.op = new_op) no longer updates the DAG.",[N+"dag-oxide-60b3d7219cb21703.yaml"],None,"write",[t("qiskit.dagcircuit.DAGOpNode","op",uncertain=True),t("qiskit.dagcircuit.dagnode.DAGOpNode","op",uncertain=True),t("qiskit.dagcircuit.DAGOpNode","qargs",uncertain=True),t("qiskit.dagcircuit.DAGOpNode","cargs",uncertain=True)],
 "Before: for node in dag.op_nodes(): node.op = new_op  After: for node in dag.op_nodes(): dag.substitute_node(node, new_op)",
 flag=True,info="Release note lists only node.op mutation explicitly; other attribute writes and `is` identity comparisons on DAGNode cannot be enumerated into exact targets.")
add("transpile() now assumes qubits are initially |0> (new parameter qubits_initially_zero=True, absent in 1.2.4; consumed by HighLevelSynthesis), which can change synthesized output (1.3.0).",[N+"hls-with-ancillas-d6792b41dfcf4aac.yaml","qiskit/compiler/transpiler.py","qiskit/transpiler/passes/synthesis/high_level_synthesis.py"],None,"call",[t("qiskit.compiler.transpile"),t("qiskit.compiler.transpiler.transpile"),t("qiskit.transpile")],
 "Before: transpile(qc, ...)  After (to keep the old assumption): transpile(qc, ..., qubits_initially_zero=False)",
 filters={"omits":[{"name":"qubits_initially_zero","position":None}]})
add("PauliEvolutionGate, EvolvedOperatorAnsatz and PauliFeatureMap now diagonalize Pauli-Y with SXGate instead of H S / RX(-pi/2); resulting circuits differ (1.3.0).",[N+"pauli-evo-plugins-612850146c3f7d49.yaml"],None,"reference",[t("qiskit.circuit.library.PauliEvolutionGate"),t("qiskit.circuit.library.EvolvedOperatorAnsatz"),t("qiskit.circuit.library.PauliFeatureMap"),t("qiskit.circuit.library.evolved_operator_ansatz.EvolvedOperatorAnsatz"),t("qiskit.circuit.library.n_local.pauli_feature_map.PauliFeatureMap"),t("qiskit.circuit.library.pauli_evolution.PauliEvolutionGate")],
 "Build circuits with Qiskit 1.2 and export with qpy.dump, or write a custom TransformationPass for the desired basis change (release note).")
add("Minimum supported Python raised from 3.8 to 3.9 (1.3.0).",[N+"py3.9-min-now-c9781484a0eb288e.yaml"],None,"environment",None,"Run under Python >= 3.9.")
add("qiskit.pulse package and related pulse features are deprecated (DeprecationWarning since 1.3; removal planned in 2.0). Includes qiskit.pulse, qiskit.scheduler, qiskit.compiler.schedule/sequence, qiskit.assembler.assemble_schedules and ScheduleBlock in qpy.dump.",[N+"deprecate-pulse-package-07a621be1db7fa30.yaml","qiskit/utils/deprecate_pulse.py"],None,"reference",
 [t("qiskit.pulse"),t("qiskit.scheduler"),t("qiskit.compiler.schedule"),t("qiskit.compiler.sequence"),t("qiskit.compiler.scheduler.schedule"),t("qiskit.compiler.scheduler.sequence"),t("qiskit.assembler.assemble_schedules"),t("qiskit.assembler.assemble_schedules.assemble_schedules")],
 "No in-library replacement; the release note says pulse moves to Qiskit Dynamics (https://github.com/qiskit-community/qiskit-dynamics).",
 flag=True,info="Release note gives no concrete code migration; only the destination repository.")
add("Pulse-related circuit/DAG calibration APIs deprecated in 1.3: QuantumCircuit.calibrations, has_calibration_for, add_calibration; DAGCircuit.calibrations/has_calibration_for/add_calibration; DAGDependency.calibrations.",[N+"deprecate-pulse-package-07a621be1db7fa30.yaml","qiskit/circuit/quantumcircuit.py (deprecate_pulse_dependency)"],None,"reference",
 [t("qiskit.circuit.QuantumCircuit","calibrations"),t("qiskit.circuit.QuantumCircuit","has_calibration_for"),t("qiskit.circuit.QuantumCircuit","add_calibration"),t("qiskit.dagcircuit.DAGCircuit","calibrations"),t("qiskit.dagcircuit.DAGCircuit","has_calibration_for"),t("qiskit.dagcircuit.DAGCircuit","add_calibration"),t("qiskit.dagcircuit.DAGDependency","calibrations")],
 "No replacement given; calibrations are part of the deprecated pulse feature set.",flag=True,info="No migration given upstream for custom calibration support.")
add("Pulse-related Target / transpiler APIs deprecated in 1.3: Target.update_from_instruction_schedule_map, has_calibration, get_calibration, instruction_schedule_map; passes PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, EchoRZXWeylDecomposition; InstructionProperties calibration arg.",[N+"deprecate-pulse-package-07a621be1db7fa30.yaml","qiskit/transpiler/target.py"],None,"reference",
 [t("qiskit.transpiler.Target","update_from_instruction_schedule_map"),t("qiskit.transpiler.Target","has_calibration"),t("qiskit.transpiler.Target","get_calibration"),t("qiskit.transpiler.Target","instruction_schedule_map"),
  t("qiskit.transpiler.passes.PulseGates"),t("qiskit.transpiler.passes.ValidatePulseGates"),t("qiskit.transpiler.passes.RXCalibrationBuilder"),t("qiskit.transpiler.passes.RZXCalibrationBuilder"),t("qiskit.transpiler.passes.EchoRZXWeylDecomposition"),
  t("qiskit.transpiler.passes.calibration.PulseGates"),t("qiskit.transpiler.passes.calibration.RXCalibrationBuilder"),t("qiskit.transpiler.passes.calibration.RZXCalibrationBuilder"),t("qiskit.transpiler.passes.scheduling.ValidatePulseGates"),t("qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition")],
 "No replacement given; part of the deprecated pulse feature set.",flag=True,info="No migration given upstream.")
add("Pulse-related BackendV2 APIs deprecated in 1.3: instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel (also on BackendV2Converter and GenericBackendV2); BackendV2 __init__ args pulse_channels/calibrate_instructions.",[N+"deprecate-pulse-package-07a621be1db7fa30.yaml","qiskit/providers/backend.py"],None,"reference",
 [t("qiskit.providers.BackendV2",m) for m in ("instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel")]+
 [t("qiskit.providers.BackendV2Converter",m) for m in ("drive_channel","measure_channel","acquire_channel","control_channel")]+
 [t("qiskit.providers.fake_provider.GenericBackendV2",m) for m in ("drive_channel","measure_channel","acquire_channel","control_channel")],
 "No replacement given; part of the deprecated pulse feature set.",flag=True,info="No migration given upstream.")
add("The inst_map argument of generate_preset_pass_manager, Target.from_configuration, PassManagerConfig and generate_scheduling is deprecated in 1.3 (pulse deprecation).",[N+"deprecate-pulse-package-07a621be1db7fa30.yaml"],None,"call",
 [t("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),t("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),t("qiskit.transpiler.Target","from_configuration"),t("qiskit.transpiler.PassManagerConfig","__init__"),t("qiskit.transpiler.preset_passmanagers.common.generate_scheduling")],
 "Stop passing inst_map; no replacement given upstream.",flag=True,info="Argument filter not applied: positional position of inst_map in each signature was not verified for all targets.")
add("StochasticSwap is deprecated (1.3), superseded by SabreSwap; transpile routing_method='stochastic' is affected.",[N+"deprecate-StochasticSwap-451f46b273602b7b.yaml","qiskit/transpiler/passes/routing/stochastic_swap.py"],"class_removal","reference",
 [t("qiskit.transpiler.passes.StochasticSwap"),t("qiskit.transpiler.passes.routing.StochasticSwap"),t("qiskit.transpiler.passes.routing.stochastic_swap.StochasticSwap")],
 "Before: PassManager(StochasticSwap(coupling, 20, 13))  After: PassManager(SabreSwap(backend.target, 'basic')); transpile(routing_method='stochastic') -> routing_method='sabre', layout_method='sabre'.")
add("BasicSimulator.configuration() is deprecated (BackendV1 model; removal in 2.0).",[N+"deprecate-basic-simulator-configuration-9d782925196993e9.yaml"],None,"reference",
 [t("qiskit.providers.basic_provider.BasicSimulator","configuration"),t("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","configuration")],
 "Before: backend.configuration().n_qubits  After: backend.num_qubits; basis_gates -> backend.target.operation_names; coupling_map -> backend.target.build_coupling_map(); backend_name -> backend.name.")
add("Instruction.condition, Instruction.c_if and ConvertConditionsToIfOps are deprecated (1.3; removal in 2.0), replaced by IfElseOp.",[N+"deprecate-condition_c_if-9548e5522814fe9c.yaml","qiskit/circuit/instruction.py"],None,"reference",
 [t("qiskit.circuit.Instruction","c_if"),t("qiskit.circuit.Instruction","condition"),t("qiskit.circuit.Instruction","condition_bits"),t("qiskit.transpiler.passes.ConvertConditionsToIfOps"),t("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps")],
 "Before: qc.x(0).c_if(0, 1)  After: with qc.if_test((qc.clbits[0], True)): qc.x(0)",
 )
add("Providing custom gates via basis_gates in transpile() and generate_preset_pass_manager() is deprecated (1.3; removal in 2.0).",[N+"deprecate-custom-basis-gates-transpile-e4b5893377f23acb.yaml"],None,"call",
 [t("qiskit.compiler.transpile"),t("qiskit.compiler.transpiler.transpile"),t("qiskit.transpile"),t("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),t("qiskit.transpiler.generate_preset_pass_manager")],
 "Before: transpile(qc, basis_gates=['my_x','cx'])  After: target = Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=2, custom_name_mapping={'my_x': XGate()}); transpile(qc, target=target)",
 flag=True,info="Only non-standard gate names are affected; whether a call passes custom gate names is not decidable from arguments, so no filter.")
add("transpile() and generate_preset_pass_manager() arguments instruction_durations, timing_constraints and backend_properties are deprecated (1.3; removal in 2.0) in favour of a Target (source: deprecate_arg decorators in compiler/transpiler.py).",[N+"fixes_13306-f9883a733491a72f.yaml","qiskit/compiler/transpiler.py"],None,"call",
 [t("qiskit.compiler.transpile"),t("qiskit.compiler.transpiler.transpile"),t("qiskit.transpile")],
 "Before: transpile(qc, instruction_durations=d)  After: target = Target.from_configuration(..., instruction_durations=d); transpile(qc, target=target)")
add("PassManagerConfig.from_backend will stop supporting BackendV1 input in a future release (no earlier than 2.0); BackendV1 is deprecated.",[N+"followup_12629-8bfcf1a3d4e6cabf.yaml"],None,"call",
 [t("qiskit.transpiler.PassManagerConfig","from_backend")],"Pass a BackendV2 instance.")
add("QuantumCircuit.unit/duration, DAGCircuit.unit/duration, Instruction.unit/duration (and the unit/duration constructor arguments of Instruction subclasses) are deprecated (1.3; removal in 2.0).",[N+"deprecate-unit-duration-48b76c957bac5691.yaml"],None,"reference",
 [t("qiskit.circuit.QuantumCircuit","unit"),t("qiskit.circuit.QuantumCircuit","duration"),t("qiskit.dagcircuit.DAGCircuit","unit"),t("qiskit.dagcircuit.DAGCircuit","duration"),t("qiskit.circuit.Instruction","unit"),t("qiskit.circuit.Instruction","duration")],
 "To customise gate durations mutate InstructionProperties.duration in a Target (seconds).")
add("qiskit.result.mitigation module deprecated (1.3; removal in 2.0): LocalReadoutMitigator, CorrelatedReadoutMitigator and utility functions.",[N+"deprecate-mitigation-f5f6ef3233b3d726.yaml","qiskit/result/mitigation/"],None,"reference",
 [t("qiskit.result.mitigation"),t("qiskit.result.LocalReadoutMitigator"),t("qiskit.result.CorrelatedReadoutMitigator")],
 "Functionality superseded by the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).",flag=True,info="Release note gives no Before->After mapping.")
add("MCMT is pending-deprecated in 1.3 (use MCMTGate), as are MCMTVChain; MCXGrayCode, MCXRecursive and MCXVChain are deprecated (use MCXGate and let HighLevelSynthesis choose, or the synth_mcx_* functions).",["qiskit/circuit/library/generalized_gates/mcmt.py","qiskit/circuit/library/standard_gates/x.py",N+"mcmt-gate-a201d516f05c7d56.yaml",N+"add-mcx-plugins-85e5b248692a36db.yaml"],None,"reference",
 [t("qiskit.circuit.library.MCMT"),t("qiskit.circuit.library.MCMTVChain"),t("qiskit.circuit.library.generalized_gates.MCMT"),t("qiskit.circuit.library.generalized_gates.mcmt.MCMT"),t("qiskit.circuit.library.generalized_gates.mcmt.MCMTVChain"),
  t("qiskit.circuit.library.MCXGrayCode"),t("qiskit.circuit.library.MCXRecursive"),t("qiskit.circuit.library.MCXVChain"),t("qiskit.circuit.library.standard_gates.MCXGrayCode"),t("qiskit.circuit.library.standard_gates.MCXRecursive"),t("qiskit.circuit.library.standard_gates.MCXVChain"),t("qiskit.circuit.library.standard_gates.x.MCXGrayCode"),t("qiskit.circuit.library.standard_gates.x.MCXRecursive"),t("qiskit.circuit.library.standard_gates.x.MCXVChain")],
 "Before: MCMT(HGate(), 3, 2)  After: MCMTGate(HGate(), 3, 2); MCXGrayCode(n) -> MCXGate(n) (or synth_mcx_gray_code); MCXRecursive(n) -> synth_mcx_1_clean_b95; MCXVChain(n) -> synth_mcx_n_clean_m15 / synth_mcx_n_dirty_i15 (per the deprecation messages in x.py).",
 flag=True,info="MCMT vs MCMTVChain deprecation text read in mcmt.py; exact old->new equivalence of each MCX class depends on the ancilla count the client used.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
print(len(bcs))
