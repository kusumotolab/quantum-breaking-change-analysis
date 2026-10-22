TR=["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"]
GP=["qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.generate_preset_pass_manager"]
# 46 singleton
G=["XGate","YGate","ZGate","HGate","IGate","SGate","SdgGate","TGate","TdgGate","SXGate","SXdgGate","SwapGate","iSwapGate","DCXGate","ECRGate","CXGate","CCXGate","CYGate","CZGate","CHGate","CSGate","CSdgGate","CSwapGate","CSXGate","C3SXGate","C3XGate","C4XGate","RCCXGate","RC3XGate"]
GE=[]
for g in G:
    GE+= ["qiskit.circuit.library."+g]
add("Since 0.45 the standard-library gates (X, Y, Z, H, I, S, Sdg, T, Tdg, SX, SXdg, Swap, iSwap, DCX, ECR, CX, CCX, CY, CZ, CH, CS, CSdg, CSwap, CSX, C3SX, C3X, C4X, RCCX, RC3X) are singletons: `label`, `condition`, `duration`, `unit` (and `ctrl_state` for controlled gates) can no longer be set after construction (a `TypeError` is raised; `qiskit/circuit/singleton.py` at 1.3.2 documents this), instances are shared between circuit operations, and `type(XGate()) is XGate` no longer holds. In 1.0 `Measure` and `Reset` became immutable singletons likewise.","write",
 members(GE+["qiskit.circuit.Measure","qiskit.circuit.Reset"],["label","duration","unit","condition"])+members([e for e in GE if "C" in e.split(".")[-1][:1] or e.endswith("CCXGate")],["ctrl_state"]),
 "Before: `g = XGate(); g.label = 'a'` -> After: `g = XGate(label='a')` or `g = XGate().to_mutable(); g.label = 'a'`; `g.condition = c` -> `g.c_if(reg, val)`; use `gate.base_class` / `isinstance` instead of `type(gate) is XGate`; use `Instruction.mutable` to check mutability.",
 [N+"0.45/singletons-83782de8bd062cbc.yaml",N+"1.0/singletonize-instructions-78723f68cd0ac03f.yaml (upgrade_circuits)"],None)
# 47 transpile broadcast
add("Passing lists of argument values to `transpile` (broadcasting each list entry to the corresponding circuit) was removed in 0.25 (deprecated in 0.23.0; the 0.23.2 docstring still documents the deprecated broadcast). Only the circuit list in the first positional argument is still accepted.","call",
 [T(x) for x in TR],
 "Before: `transpile([qc]*6, coupling_map=cmaps)` -> After: `[transpile(qc, coupling_map=cm) for cm in cmaps]` (optionally with `qiskit.utils.parallel_map`).",
 [N+"0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml"],None,True,"No evidence-backed argFilter: the break depends on an argument being a list of per-circuit values, which cannot be written as an arity/keyword/omits condition. Review every `transpile` call that passes a list for a non-circuit argument.")
# 48 faulty qubits
add("`transpile` no longer remaps qubits automatically when the `BackendV1` / `backend_properties` flags qubits or gates as faulty (0.24).","call",
 [T(x) for x in TR],
 "Filter the faulty qubits and gates out of `coupling_map` and `backend_properties` manually and remap the output; no code snippet is given in the note.",
 [N+"0.24/remove-faulty-qubits-support-00850f69185c365e.yaml (upgrade)"],None,True,"The note gives no replacement code; the fix depends on the backend and how the faulty-qubit information is used.")
# 49 qubits_initially_zero
add("`transpile` (and the high-level synthesis it runs) now assumes input qubits start in |0> (new parameter `qubits_initially_zero=True`, 1.3). At 0.23.2 `transpile` has no such parameter.","call",
 [T(x) for x in TR]+[T(x) for x in GP],
 "To keep the old assumption-free behaviour pass `qubits_initially_zero=False` to `transpile`.",
 [N+"1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml (upgrade_transpiler)"],"optional_param_addition")
# 50 generate_preset approx
add("The default `approximation_degree` of `generate_preset_pass_manager` changed from `None` to `1.0` (1.0): 0.23.2 `approximation_degree=None`, 1.3.2 `approximation_degree=1.0`.","call",
 [T(x) for x in GP],
 "Before: `generate_preset_pass_manager(3, backend)` (implicit approximation) -> After: pass `approximation_degree=None` explicitly to keep the old behaviour.",
 [N+"1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml (upgrade_transpiler)"],"default_value_change",
 argf={"omits":[{"name":"approximation_degree","position":14}]})
# 51 convert_to_target
add("Defaults of `convert_to_target` changed (1.0): `add_delay` False -> True, and a new `filter_faulty=True`. 0.23.2 `convert_to_target(configuration, properties, defaults, custom_name_mapping, add_delay=False)`; 1.3.2 adds `filter_faulty: bool = True` and `add_delay: bool = True`.","call",
 [T("qiskit.providers.backend_compat.convert_to_target"),T("qiskit.providers.fake_provider.utils.backend_converter.convert_to_target")],
 "To keep the previous result pass `add_delay=False, filter_faulty=False` explicitly.",
 [N+"1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml (upgrade_providers)"],"default_value_change",
 argf={"omits":[{"name":"add_delay","position":4}]})
# 52 DAGCircuit None
add("`DAGCircuit.apply_operation_back` / `apply_operation_front` no longer accept `None` for `qargs`/`cargs` (1.0): 0.23.2 normalised `None` to `()`; at 1.3.2 the methods are Rust-implemented and take slices.","call",
 members(["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"],["apply_operation_back","apply_operation_front"]),
 "Before: `dag.apply_operation_back(op, None, None)` -> After: `dag.apply_operation_back(op, (), ())`.",
 [N+"1.0/remove-dag-none-be220777dc246803.yaml (upgrade_transpiler)"],None,True,"The break only affects calls that pass None explicitly; no evidence-backed argFilter can express that.")
# 53 DAG node mutation
add("In 1.3 `DAGCircuit` returns freshly generated `DAGNode` objects: identity (`is`) is no longer preserved and mutating a returned `DAGOpNode` (`node.op = new_op`) no longer updates the DAG.","write",
 [T("qiskit.dagcircuit.DAGOpNode",m) for m in ("op","qargs","cargs")]+[T("qiskit.dagcircuit.dagnode.DAGOpNode",m) for m in ("op","qargs","cargs")],
 "Before: `for node in dag.op_nodes(): node.op = new_op` -> After: `for node in dag.op_nodes(): dag.substitute_node(node, new_op)` (or `substitute_node_with_dag`).",
 [N+"1.3/dag-oxide-60b3d7219cb21703.yaml (upgrade_transpiler)"],None)
# 54 PrimitiveJob
add("`PrimitiveJob` no longer inherits `JobV1` (1.0): 0.23.2 `class PrimitiveJob(JobV1)`, 1.3.2 `class PrimitiveJob(BasePrimitiveJob[ResultT, JobStatus])`; so `isinstance(job, JobV1)` and JobV1-only API no longer apply. Earlier (0.24) `submit()` also stopped blocking: `Sampler.run` / `Estimator.run` return before execution finishes.","reference",
 [T("qiskit.primitives.PrimitiveJob"),T("qiskit.primitives.primitive_job.PrimitiveJob")],
 "Use the `BasePrimitiveJob` interface (`result()`, `status()`, `cancel()`, `done()`, `running()`, ...); call `job.result()` to wait.",
 [N+"1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml (upgrade_primitives)",N+"0.24/primitive-job-submit-a7633872e2ae3c7b.yaml"],"base_class_removal")
# 55 classical function
add("`Int1`, `Int2`, `BooleanFunction`/`BooleanExpression`, `classical_function` can no longer be imported from `qiskit.circuit` (1.0; 0.23.2 lazy-import table lists them, 1.3.2 does not); they need the `tweedledum` package.","reference",
 mods("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.BooleanFunction","qiskit.circuit.BooleanExpression","qiskit.circuit.classical_function"),
 "Before: `from qiskit.circuit import classical_function` -> After: `from qiskit.circuit.classicalfunction import classical_function` (also `Int1`, `Int2` from `qiskit.circuit.classicalfunction.types`; requires `tweedledum`).",
 [N+"1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml (upgrade_circuits)"],"alias_removal")
# 56 QV
add("`QuantumVolume` produces different circuits for a fixed seed (random-number usage changed in 1.1 and again in 1.3), and its internal `UnitaryGate` labels `su4_<seed>` are no longer set (1.1).","call",
 [T("qiskit.circuit.library.QuantumVolume","__init__"),T("qiskit.circuit.library.quantum_volume.QuantumVolume","__init__")],
 "No code change; if exact circuits are required, generate them with the older Qiskit and save with `qpy.dump`; use `Gate.to_matrix()` instead of reading the `su4_*` label.",
 [N+"1.1/qv-perf-be76290f472e4777.yaml (upgrade_circuits)",N+"1.3/add-qv-function-a8990e248d5e7e1a.yaml (upgrade_circuits)"],None)
# 57 transpiler output changes
add("Results of `transpile` and preset pass managers change between releases even for fixed seeds: Sabre RNG/sort changes (0.24), Sabre layout/routing used by default at optimization levels 1 and 2 including control flow (0.25), bounded VF2 trials (0.25), `RemoveResetInZeroState` disabled in presets (0.45), reworked level 2 pipeline (1.1), `PauliEvolutionGate`/`EvolvedOperatorAnsatz`/`PauliFeatureMap` using sqrt(X) basis changes (1.3).","call",
 [T(x) for x in TR]+[T(x) for x in GP],
 "No code change possible; exact old output requires the old Qiskit with `qpy.dump`/`qpy.load`. Tests asserting exact transpiled circuits, gate counts or layouts must be updated.",
 [N+"0.24/sabre-sort-rng-056f26f205e38bab.yaml",N+"0.25/sabre-ctrl-flow-o1-431cd25a19adbcdc.yaml",N+"0.25/preset-pm-vf2-max-trials-958bb8a36fff472f.yaml",N+"0.45/keep-initial-resets-a5f75cb16c8edb57.yaml",N+"1.1/optimization-level2-2c8c1488173aed31.yaml (upgrade_transpiler)",N+"1.3/pauli-evo-plugins-612850146c3f7d49.yaml"],None,True,"Behavioural, nondeterministic-looking output changes: no precise affected-call condition or migration exists in the notes.")
# 58 assemble max_credits etc
add("`max_credits` was removed from `assemble` and from the Qobj configs `QasmQobjConfig`/`PulseQobjConfig` (0.24; 0.23.2 `assemble(..., max_credits=None, ...)`, `QasmQobjConfig(..., max_credits=None)`); absent at 1.3.2.","call",
 [T("qiskit.assemble"),T("qiskit.compiler.assemble"),T("qiskit.compiler.assembler.assemble"),T("qiskit.qobj.QasmQobjConfig","__init__"),T("qiskit.qobj.PulseQobjConfig","__init__"),T("qiskit.qobj.qasm_qobj.QasmQobjConfig","__init__"),T("qiskit.qobj.pulse_qobj.PulseQobjConfig","__init__")],
 "Drop the `max_credits` argument; no alternative is necessary.",
 [N+"0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml"],"optional_param_removal")
# 59 Qobj
add("The class `qiskit.qobj.Qobj` was removed (0.45; absent at 1.3.2).","reference",
 mods("qiskit.qobj.Qobj","qiskit.qobj.common.Qobj"),"Before: `Qobj(...)` -> After: `QasmQobj(...)` or `PulseQobj(...)`.",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"class_removal")
# 60 PulseBackendConfiguration.control
add("`PulseBackendConfiguration.control` no longer accepts `channel` (0.45; 0.23.2 `control(qubits=None, channel=None)`, 1.3.2 `control(qubits=None)`).","call",
 members(["qiskit.providers.models.PulseBackendConfiguration","qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"],["control"]),
 "Before: `config.control(channel=1)` -> After: `config.control(qubits=(0, 1))`.",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"optional_param_removal")
# 61 InstructionDurations.get
add("`InstructionDurations.get` no longer accepts `Qubit` objects for `qubits` (0.45; 0.23.2 `qubits: Union[int, List[int], Qubit, List[Qubit]]`, 1.3.2 `int | list[int]`).","call",
 members(["qiskit.transpiler.InstructionDurations","qiskit.transpiler.instruction_durations.InstructionDurations"],["get"]),
 "Pass integer qubit indices, e.g. `durations.get('cx', [0, 1])` instead of `durations.get('cx', [q0, q1])`.",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],None)
# 62 scheduler utils
add("`qiskit.scheduler.utils` (`format_meas_map`, `measure`, `measure_all`) was removed in 0.45 (absent at 1.3.2).","reference",
 mods("qiskit.scheduler.utils"),
 "Before: `from qiskit.scheduler.utils import measure` -> After: `from qiskit.pulse.macros import measure` (`measure_all` likewise; `format_meas_map` -> `qiskit.pulse.utils.format_meas_map`).",
 [N+"0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml",N+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],None)
# 63 get_vf2_call_limit
add("`qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit` was removed in 1.0 (0.23.2 `common.py` defines it; 1.3.2 defines `get_vf2_limits(optimization_level, layout_method, initial_layout)` instead).","reference",
 mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
 "Before: `get_vf2_call_limit(...)` -> After: `get_vf2_limits(optimization_level, layout_method, initial_layout)` returning a `VF2Limits` namedtuple (not a drop-in: the return shape differs).",
 [N+"1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml (upgrade_transpiler)"],"method_removal",True,"The old function's signature/return was not compared in detail; the replacement returns a VF2Limits namedtuple, so the migration depends on how the result was used.")
# 64 fidelity
add("`process_fidelity`, `average_gate_fidelity`, `gate_error`, `diamond_norm` no longer coerce arbitrary inputs to the marked types (removed in 1.0, deprecated 0.25).","call",
 [T("qiskit.quantum_info."+n) for n in ("process_fidelity","average_gate_fidelity","gate_error","diamond_norm")]+[T("qiskit.quantum_info.operators.measures."+n) for n in ("process_fidelity","average_gate_fidelity","gate_error","diamond_norm")],
 "Pass inputs already of the documented types (e.g. `Operator`/`Choi`/`SuperOp`/`Channel`) to each argument directly.",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml (upgrade_quantum_info)"],None)
# 65 SuzukiTrotter
add("`SuzukiTrotter(order=<odd number>)` raises `ValueError` instead of a deprecation warning (0.45; 1.3.2 `suzuki_trotter.py` raises `if order > 1 and order % 2 == 1`).","call",
 [T("qiskit.synthesis.SuzukiTrotter","__init__"),T("qiskit.synthesis.evolution.SuzukiTrotter","__init__"),T("qiskit.synthesis.evolution.suzuki_trotter.SuzukiTrotter","__init__")],
 "Use an even `order` (or 1).",
 [N+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],None)
# 66 InstructionSet
add("`InstructionSet.__init__` no longer accepts `circuit_cregs` (0.25; 0.23.2 `__init__(self, circuit_cregs=None, *, resource_requester=None)`, 1.3.2 keyword-only `resource_requester`).","call",
 [T("qiskit.circuit.InstructionSet","__init__"),T("qiskit.circuit.instructionset.InstructionSet","__init__")],
 "Pass a `resource_requester` callable keyword instead (see the example in the release note).",
 [N+"0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml"],"optional_param_removal")
# 67 Estimator observables? skipped. Metadata of Quasi etc skipped.
# 68 quantum_info.QuantumCircuit.from_qasm? skip
# environment BCs
add("Qiskit 1.3 requires Python >= 3.9 (was >= 3.8 up to 0.45/1.2; Python 3.7 was dropped in 0.25).","environment",None,
 "Run the client on Python 3.9 or newer.",[N+"1.3/py3.9-min-now-c9781484a0eb288e.yaml (upgrade)",N+"0.25/drop-python3.7-8689e1fa349a49df.yaml"],None)
add("Hard runtime dependencies changed: `symengine>=0.11` is now required on all platforms (1.0), `rustworkx>=0.14.0` (1.0), `psutil` was dropped (default `parallel_map` process count may change; set `QISKIT_NUM_PROCS` or `num_processes`), `tweedledum` is optional for `qiskit.circuit.classicalfunction`; `qiskit-aer` and `qiskit-ibmq-provider` are no longer installed with `qiskit` (they were pulled in by the 0.42.0 metapackage) and `qiskit.algorithms` needs `qiskit-algorithms`.","environment",None,
 "Install the needed packages explicitly (`qiskit-aer`, `qiskit-ibm-runtime`/`qiskit-ibm-provider`, `qiskit-algorithms`, `tweedledum`, `symengine>=0.11`) and let pip resolve `rustworkx>=0.14`.",
 [N+"1.0/platform-support-f7f693aaf5dec044.yaml (upgrade)",N+"1.0/symengine_1-c907ed541eeb9a02.yaml (upgrade)",N+"1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml (upgrade)",N+"1.0/psutil-dependancy-removed-bf5366f516d92378.yaml (upgrade)",N+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (upgrade_misc)"],None,True,"The 0.42.0 `qiskit` metapackage requirements (qiskit-aer, qiskit-ibmq-provider pins) are not part of the library clone (tag 0.23.2 is qiskit-terra), so the exact set of dropped transitive installs is inferred from the release notes only.")
add("Building Qiskit from source requires Rust >= 1.70 (MSRV raised from 1.56.1 in 0.23 through 1.61/1.64 to 1.70).","environment",None,
 "Install Rust >= 1.70 when building from the sdist.",[N+"1.0/bump-msrv-f1449061b057cac5.yaml (upgrade)",N+"0.45/rust-1.64-add4a4a8e5ce9786.yaml",N+"0.24/bump-msrv-f6f2bd42b9636b5e.yaml"],None)

json.dump({"breaking_changes":BCS},open("/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.42.0-1.3.2__r2/work/bc_final_list.json","w"),indent=1)
print(len(BCS))
