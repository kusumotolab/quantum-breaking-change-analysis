import json
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def add(desc,ref,bct,otype,targets=None,adapt="",req=False,reqinfo="",filters=None,modules=None):
    co={"type":otype}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if modules: co["moduleName"]=modules
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bct,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfoFlag":req,"RequireInfo":reqinfo if req else ""})
N1="releasenotes/notes/1.0/"; N45="releasenotes/notes/0.45/"; N24="releasenotes/notes/0.24/"; N25="releasenotes/notes/0.25/"; N11="releasenotes/notes/1.1/"
def mods(*ms): return [T(m) for m in ms]
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
def members(classes,ms,unc=()):
    return [T(c,m,m in unc) for c in classes for m in ms]

add("Removed in 1.0: qiskit.execute_function.execute (also exported as qiskit.execute). Present at 0.23.1 (qiskit/execute_function.py, `from qiskit.execute_function import execute` in qiskit/__init__.py), absent at 1.1.0.",
 [N1+"remove-execute-699e9aca1662c174.yaml"],"method_removal","reference",mods("qiskit.execute","qiskit.execute_function"),
 "Before: `from qiskit import execute; job = execute(circuit, backend)`. After: `from qiskit import transpile; job = backend.run(transpile(circuit, backend))` (pass transpile options to transpile() and run options to backend.run()).")
add("Removed in 1.0: the BasicAer provider, qiskit.BasicAer and the module qiskit.providers.basicaer. Replaced by qiskit.providers.basic_provider (BasicProvider, BasicSimulator) and qiskit.quantum_info. Module gone at 1.1.0, qiskit.providers.basic_provider present.",
 [N1+"refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],"alias_removal","reference",mods("qiskit.BasicAer","qiskit.providers.basicaer"),
 "See the equivalence table in the release note. Typical: `from qiskit import BasicAer; BasicAer.get_backend('qasm_simulator')` -> `from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator')`; statevector_simulator/unitary_simulator -> qiskit.quantum_info Statevector / Operator.",
 True,"The note's full BasicAer->basic_provider equivalence table was only partly read; confirm each backend/method mapping against the note before editing.")
add("Removed in 1.0: qiskit.Aer and the import path qiskit.providers.aer (namespace extension hooks removed). qiskit.Aer was an AerWrapper in qiskit/__init__.py at 0.23.1; absent at 1.1.0.",
 [N1+"remove-aer-hooks-1144714bbbdd0fe8.yaml",N1+"remove-namespace-hooks-995bdb7515a9fe35.yaml"],"alias_removal","reference",mods("qiskit.Aer","qiskit.providers.aer"),
 "Before: `from qiskit import Aer` / `from qiskit.providers.aer import AerSimulator`. After: `from qiskit_aer import Aer` / `from qiskit_aer import AerSimulator` (requires the qiskit-aer package).")
add("Removed in 1.0: qiskit.IBMQ alias (lazy redirect to qiskit.providers.ibmq.IBMQ). Gone from qiskit/__init__.py at 1.1.0.",
 [N1+"remove-ibmq-4bb57a04991da9af.yaml"],"alias_removal","reference",mods("qiskit.IBMQ"),
 "Migrate to the qiskit-ibm-provider (or qiskit-ibm-runtime) package, e.g. `from qiskit_ibm_provider import IBMProvider`; see the migration guide linked in the release note.",
 True,"The note only points to an external migration guide; the exact replacement depends on how IBMQ was used (account loading, backends, jobs).")
add("Removed in 1.0: qiskit.__qiskit_version__ (QiskitVersion). Use qiskit.__version__.",
 [N1+"__qiskit_version__11305-bcf134513641462b.yaml",N45+"qiskit_terra_version-956916f7b8d7bbb9.yaml"],"field_removal","reference",mods("qiskit.__qiskit_version__"),
 "Before: `qiskit.__qiskit_version__['qiskit']`. After: `qiskit.__version__`.")
add("Removed in 1.0: the whole qiskit.tools package (qiskit.tools.jupyter, qiskit.tools.monitor, qiskit.tools.visualization, qiskit.tools.events, qiskit.tools.progressbar, and the top-level re-exports such as parallel_map). Package gone at 1.1.0; parallel_map now lives in qiskit.utils.parallel_map.",
 [N1+"remove-tools-2d13fc5ec1f45336.yaml",N1+"remove-ibmq-4bb57a04991da9af.yaml"],"alias_removal","reference",mods("qiskit.tools"),
 "qiskit.tools.visualization -> qiskit.visualization; qiskit.tools.parallel_map -> qiskit.utils.parallel_map; qiskit.tools.events/progressbar -> use e.g. tqdm; jupyter/monitor -> qiskit_ibm_provider equivalents (no in-repo replacement).",
 True,"Replacement for qiskit.tools.jupyter and qiskit.tools.monitor is only named as 'similar functionality in qiskit_ibm_provider'; not verified here.")
add("qiskit.test is no longer a public module (removed in 1.0, including qiskit.test.mock and QiskitTestCase). Gone at 1.1.0.",
 [N1+"remove-qiskit-test-8f3f43ed2a185f2f.yaml"],"alias_removal","reference",mods("qiskit.test"),
 "No alternative provided; copy any needed test helpers into the client's own test harness. qiskit.test.mock imports should become qiskit_ibm_runtime.fake_provider or qiskit.providers.fake_provider.GenericBackendV2.",
 True,"No official migration for QiskitTestCase; fix depends on usage.")
add("Removed in 1.0: the qiskit.opflow module (deprecated in 0.44). Gone at 1.1.0.",
 [N1+"remove-opflow-qi-utils-3debd943c65b17da.yaml"],"alias_removal","reference",mods("qiskit.opflow"),
 "Follow the Opflow Migration Guide (https://qisk.it/opflow_migration): operators -> qiskit.quantum_info (SparsePauliOp, Pauli, Statevector), expectation via primitives.",
 True,"The mapping is in an external guide that was not fetched; opflow usage maps to different APIs per class.")
add("Removed in 1.0: the qiskit.algorithms module (moved to the standalone qiskit-algorithms package, import name qiskit_algorithms). Gone at 1.1.0 (also removed earlier in 0.24: qiskit.algorithms.factorizers, qiskit.algorithms.linear_solvers).",
 [N1+"remove-qiskit-algorithms-a43541fe24b72208.yaml",N24+"remove-deprecated-factorizers-linear-solvers-4631870129749624.yaml"],"alias_removal","reference",mods("qiskit.algorithms"),
 "Before: `from qiskit.algorithms import VQE`. After: `pip install qiskit-algorithms; from qiskit_algorithms import VQE`. HHL/Shor were not migrated.",
 True,"Class-level compatibility of qiskit_algorithms (which expects primitives, not QuantumInstance) was not checked.")
add("Removed in 1.0: qiskit.utils.QuantumInstance and the legacy utility modules/functions qiskit.utils.backend_utils (has_aer, has_ibmq), mitigation, measurement_error_mitigation, arithmetic, circuit_utils (summarize_circuits), entangler_map (get_entangler_map, validate_entangler_map), name_unnamed_args (name_args), validation, and algorithm_globals. All present at 0.23.1 (imported in qiskit/utils/__init__.py), absent at 1.1.0.",
 [N1+"remove-opflow-qi-utils-3debd943c65b17da.yaml",N1+"remove-algorithm-utils-707648b69af439dc.yaml"],"alias_removal","reference",
 mods("qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals","qiskit.utils.summarize_circuits","qiskit.utils.get_entangler_map","qiskit.utils.validate_entangler_map","qiskit.utils.has_ibmq","qiskit.utils.has_aer","qiskit.utils.name_args"),
 "QuantumInstance -> primitives (qiskit.primitives.Sampler/Estimator) or backend.run; algorithm utilities -> qiskit_algorithms.utils (algorithm_globals, validation, arithmetic, etc.).",
 True,"No replacement is given for summarize_circuits, get_entangler_map, name_args outside the algorithms package; QuantumInstance migration depends on usage.")
add("Removed in 0.25: the qiskit.util import location (deprecated since 0.17). Use qiskit.utils.",
 [N25+"remove-util-3cd9eae2efc95176.yaml"],"alias_removal","reference",mods("qiskit.util"),
 "Before: `from qiskit.util import X`. After: `from qiskit.utils import X`.")
add("Removed in 1.0: qiskit.extensions (DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCRXGate/UCRYGate/UCRZGate, UCPauliRotGate, UnitaryGate, SingleQubitUnitary, Snapshot, ExtensionError, ...). Module gone at 1.1.0. Most gates are available from qiskit.circuit.library.",
 [N1+"remove-extensions-ce520ba419c93c58.yaml"],"alias_removal","reference",mods("qiskit.extensions"),
 "Before: `from qiskit.extensions import UnitaryGate, Initialize`. After: `from qiskit.circuit.library import UnitaryGate, Initialize` (SingleQubitUnitary -> UnitaryGate; Snapshot has no replacement, use Aer save instructions).")
EXT=["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"]
add("Removed in 1.0 with qiskit.extensions: the QuantumCircuit methods snapshot, squ, diagonal, hamiltonian, isometry/iso, uc, ucrx, ucry, ucrz. At 0.23.1 they were attached in qiskit/extensions/* (e.g. `QuantumCircuit.uc = uc`); absent at 1.1.0.",
 [N1+"remove-extensions-ce520ba419c93c58.yaml"],"method_removal","reference",members(QC,EXT,("squ","hamiltonian","isometry","ucrx","ucry","ucrz")),
 "Append the gate explicitly, e.g. `qc.append(UCGate(gates), qubits)`, `qc.append(Isometry(iso, 0, 0), qubits)`, `qc.append(HamiltonianGate(H, t), qubits)` (classes from qiskit.circuit.library).")
add("Removed in 1.0: deprecated duplicated QuantumCircuit methods cnot, toffoli, fredkin, mct, i (confirmed present at 0.23.1, absent at 1.1.0).",
 [N1+"remove-extensions-ce520ba419c93c58.yaml"],"method_removal","reference",members(QC,["cnot","toffoli","fredkin","mct","i"],("cnot","toffoli","fredkin","mct")),
 "cnot -> cx, toffoli -> ccx, fredkin -> cswap, mct -> mcx, i -> id.")
add("Removed in 1.0: QuantumCircuit.bind_parameters (deprecated in 0.45). Present at 0.23.1 (quantumcircuit.py), absent at 1.1.0.",
 [N1+"remove-bind-parameters-13da38072c28a881.yaml"],"method_removal","reference",members(QC,["bind_parameters"],("bind_parameters",)),
 "Before: `qc.bind_parameters(values)`. After: `qc.assign_parameters(values)` (drop-in with defaults).")
add("Removed in 1.0: the qasm() methods of QuantumCircuit, Instruction, QuantumRegister and ClassicalRegister (the legacy OpenQASM 2 exporter). Present at 0.23.1, absent at 1.1.0.",
 [N1+"deprecate-circuit-qasm-e5bbad027388e3f2.yaml","releasenotes/notes/1.0 (upgrade_qasm note for register qasm)"],"method_removal","reference",
 members(QC+["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister","qiskit.QuantumRegister","qiskit.ClassicalRegister"],["qasm"],("qasm",)),
 "Before: `qc.qasm()`. After: `from qiskit import qasm2; qasm2.dumps(qc)` (or qasm2.dump(qc, file)). Registers/Instruction have no replacement, use qasm2 on the complete circuit.")
add("Removed in 1.0: the QuantumCircuit attributes `header` and `extension_lib` (internal OpenQASM 2 exporter data, deprecated in 0.45).",
 [N1+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],"field_removal","read",members(QC,["header","extension_lib"]),
 "No replacement needed; use qiskit.qasm2.dump/dumps for export.")
add("Removed in 1.0: Bit.register and Bit.index properties (deprecated 0.25). Present at 0.23.1 (qiskit/circuit/bit.py), absent at 1.1.0.",
 [N1+"fixes_10744-83e5f33f5db74a22.yaml"],"field_removal","read",members(["qiskit.circuit.Bit","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.bit.Bit","qiskit.circuit.quantumregister.Qubit","qiskit.circuit.classicalregister.Clbit"],["register","index"]),
 "Before: `qubit.index`, `qubit.register`. After: `loc = circuit.find_bit(qubit); loc.index; loc.registers` (QuantumCircuit.find_bit).")
add("Removed in 1.0: Register.name_format (deprecated 0.40). Present at 0.23.1 in qiskit/circuit/register.py, absent at 1.1.0.",
 [N1+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml","releasenotes/notes/1.0 (upgrade_circuits note, name_format)"],"field_removal","read",members(["qiskit.circuit.Register","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister","qiskit.QuantumRegister","qiskit.ClassicalRegister"],["name_format"]),
 "No restriction on register names exists now; the former pattern was `[a-z][a-zA-Z0-9_]*`. Drop uses of name_format.")
add("In 1.0 QuantumCircuit.metadata can no longer be set to None (deprecated 0.43); at 0.24 the attribute always returns a dict (default {} instead of None). Verified: quantumcircuit.py setter typed Optional[dict] at 0.23.1 and `self.metadata = {} if metadata is None else metadata` at 1.1.0.",
 [N24+"circuit_metadata_always_dict-49015896dfa49d33.yaml","releasenotes/notes/1.0 (upgrade_circuits metadata note)"],None,"write",members(QC,["metadata"]),
 "Before: `qc.metadata = None`. After: `qc.metadata = {}`.")
add("At 0.24 QuantumCircuit.metadata always returns a dict (previously None by default); code testing `qc.metadata is None` changes behaviour. DAGCircuit and DAGDependency metadata default changed from None to {}.",
 [N24+"circuit_metadata_always_dict-49015896dfa49d33.yaml"],None,"read",members(QC+["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.DAGDependency"],["metadata"]),
 "Before: `if qc.metadata is None:`. After: `if not qc.metadata:`.")
add("Removed in 1.0: IntegerComparator.num_ancilla_qubits (use num_ancilla); 0.45 removed PolynomialPauliRotations.num_ancilla_qubits (use num_ancillas). Both confirmed absent at 1.1.0.",
 [N1+"5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",N45+"num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"],"field_removal","read",
 [T("qiskit.circuit.library.IntegerComparator","num_ancilla_qubits"),T("qiskit.circuit.library.arithmetic.IntegerComparator","num_ancilla_qubits"),T("qiskit.circuit.library.PolynomialPauliRotations","num_ancilla_qubits"),T("qiskit.circuit.library.arithmetic.PolynomialPauliRotations","num_ancilla_qubits")],
 "IntegerComparator.num_ancilla_qubits -> IntegerComparator.num_ancilla; PolynomialPauliRotations.num_ancilla_qubits -> PolynomialPauliRotations.num_ancillas.")
add("Default values of convert_to_target changed in 1.0: add_delay False->True and a new filter_faulty=True is added (old signature at 0.23.1 had only add_delay=False). Calls relying on defaults now add delays and drop faulty qubits/gates.",
 [N1+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],"default_value_change","call",[T("qiskit.providers.backend_compat.convert_to_target")],
 "Pass `add_delay=False, filter_faulty=False` to keep the previous behaviour.")
add("Default of approximation_degree in generate_preset_pass_manager changed from None to 1.0 in 1.0 (verified in preset_passmanagers/__init__.py: `approximation_degree=None` at 0.23.1, `=1.0` at 1.1.0).",
 [N1+"preset-pass-manager-approximation-degree-503198b1974adf79.yaml"],"default_value_change","call",
 [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.generate_preset_pass_manager")],
 "To keep the old behaviour pass `approximation_degree=None`.",
 filters={"omits":[{"name":"approximation_degree"}]})
add("In 1.0 PassManager.append/replace no longer accept max_iteration or the flow-controller keyword sugar (condition=, do_while=, ...). At 0.23.1 signature was (passes, max_iteration=None, **flow_controller_conditions); at 1.1.0 (passes) only.",
 [N1+"upgrade-pass-manager-98aa64edde67b5bb.yaml"],"var_keyword_removal","call",
 [T("qiskit.transpiler.PassManager","append"),T("qiskit.transpiler.PassManager","replace"),T("qiskit.transpiler.passmanager.PassManager","append"),T("qiskit.transpiler.passmanager.PassManager","replace")],
 "Before: `pm.append(p, condition=cond, do_while=dw)`. After: `from qiskit.passmanager.flow_controllers import ConditionalController, DoWhileController; pm.append(ConditionalController(p, condition=cond))` (explicit flow controllers).",
 True,"Exact flow-controller class names/signatures at 1.1.0 not individually verified; the note itself shows only the removed syntax in the portion read.")
add("Removed in 1.0: module qiskit.transpiler.synthesis (aqc moved to qiskit.synthesis.unitary.aqc, AQCSynthesisPlugin to qiskit.transpiler.passes.synthesis, graysynth -> qiskit.synthesis.synth_cnot_phase_aam, cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh). Module gone at 1.1.0.",
 [N1+"remove-transpiler-synthesis-3efbd076905ed141.yaml"],"alias_removal","reference",mods("qiskit.transpiler.synthesis"),
 "Before: `from qiskit.transpiler.synthesis import graysynth, cnot_synth`. After: `from qiskit.synthesis import synth_cnot_phase_aam, synth_cnot_count_full_pmh` (argument names are not guaranteed identical, check signatures).",
 True,"Signature equivalence of the replacement functions was not verified.")
add("Removed in 1.0: qiskit.quantum_info.synthesis and the quantum_info exports OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, cnot_rxx_decompose, decompose_clifford, decompose_cnotdihedral (moved to qiskit.synthesis; verified absent from qiskit/quantum_info/__init__.py at 1.1.0). Also the `target` keyword of calling a TwoQubitBasisDecomposer instance was renamed to `unitary` (old __call__(self, target, ...), new __call__(self, unitary, ...)); instance calls cannot be located statically.",
 [N1+"remove_qinfo_synthesis-1917c7ccfcc62180.yaml",N1+"deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",N1+"rollup-removals-ce8326ea90c0ad99.yaml"],"alias_removal","reference",
 mods("qiskit.quantum_info.synthesis")+[T("qiskit.quantum_info."+n) for n in ["OneQubitEulerDecomposer","TwoQubitBasisDecomposer","XXDecomposer","two_qubit_cnot_decompose","decompose_clifford","decompose_cnotdihedral"]],
 "Before: `from qiskit.quantum_info import OneQubitEulerDecomposer`. After: `from qiskit.synthesis import OneQubitEulerDecomposer` (same for TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose); decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full; if calling `decomposer(target=U)` use `decomposer(U)`/`unitary=U`.")
add("Removed in 1.0: Clifford.__getitem__/__setitem__ (indexing a Clifford; deprecated 0.44). Confirmed absent at 1.1.0. Subscript use cannot be located by the pattern language.",
 [N1+"deprecate_clifford_indexing-5e3500301a696bdc.yaml"],"method_removal","environment",None,
 "Before: `cliff[i]`. After: index or iterate `cliff.tableau`.",True,"Subscript expressions on Clifford instances are not locatable; review manually.")
add("Removed in 1.0: ParametricPulse base class (qiskit.pulse.library.ParametricPulse, qiskit.pulse.ParametricPulse), the discrete pulse library qiskit.pulse.library.discrete and its functions constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag.",
 [N1+"remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",N1+"remove-discrete-pulse-library-d7aa098a528161df.yaml"],"alias_removal","reference",
 mods("qiskit.pulse.ParametricPulse","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses","qiskit.pulse.library.discrete")+[T("qiskit.pulse.library."+n) for n in ["constant","zero","square","sawtooth","triangle","cos","sin","gaussian","gaussian_deriv","sech","sech_deriv","gaussian_square","drag"]],
 "ParametricPulse -> SymbolicPulse; discrete functions -> the corresponding SymbolicPulse classes (Gaussian, Drag, Constant, ... in qiskit.pulse.library), e.g. `gaussian(duration, amp, sigma)` -> `Gaussian(duration, amp, sigma)` (a Waveform is obtained via `.get_waveform()`).",
 True,"Per-function argument mapping to the SymbolicPulse classes was not verified; the note defers to the 0.46 release notes.")
add("Removed in 1.0: qiskit.pulse.instructions.Call (qiskit.pulse.Call). No replacement.",
 [N1+"deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"],"class_removal","reference",mods("qiskit.pulse.Call","qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call"),
 "No alternative is provided.",True,"Upstream gives no alternative.")
add("Removed in 1.0: pulse builder functions that inject circuits/gates into pulse context: call_gate, cx, u1, u2, u3, x (qiskit.pulse.builder.* and qiskit.pulse.*), plus builder transpiler/circuit-scheduler settings (active_transpiler_settings, active_circuit_scheduler_settings, circuit_scheduler_settings, transpiler_settings). Passing circuits/gates to pulse.builder.call is also removed.",
 [N1+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"method_removal","reference",
 [T(m+"."+n) for m in ["qiskit.pulse","qiskit.pulse.builder"] for n in ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","circuit_scheduler_settings","transpiler_settings"]],
 "Build the schedule from pulse instructions directly (e.g. pulse.play, pulse.call with a Schedule/ScheduleBlock); no one-to-one gate replacement.",
 True,"Release note gives no per-function replacement.")
add("Removed in 1.0: ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters (confirmed absent in qiskit/pulse/schedule.py at 1.1.0).",
 [N1+"remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"],"method_removal","reference",
 members(["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"],["scoped_parameters","search_parameters"],("scoped_parameters","search_parameters")),
 "Use ScheduleBlock.parameters and iterate ScheduleBlock.references, comparing to subreference .parameters.")
CV=["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot","bind_pulse","convert_parametric"]
add("Removed in 1.0: public convert_* methods (and bind_pulse, convert_parametric) of InstructionToQobjConverter and QobjToInstructionConverter; replaced by protected methods reached through calling the converter instance. Confirmed absent from qiskit/qobj/converters/pulse_instruction.py at 1.1.0.",
 [N1+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"],"method_removal","reference",
 members(["qiskit.qobj.converters.InstructionToQobjConverter","qiskit.qobj.converters.QobjToInstructionConverter","qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter","qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"],CV),
 "Call the converter instance directly: `converter(shift, instruction)` instead of `converter.convert_<x>(...)`.",
 True,"Exact call signature of the converter's __call__ not verified for each instruction kind.")
add("Removed in 1.0: qiskit.qobj.Qobj class (deprecated 0.33). Use QasmQobj or PulseQobj. Confirmed removed from qiskit/qobj/__init__.py.",
 [N45+"remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"class_removal","reference",mods("qiskit.qobj.Qobj","qiskit.qobj.qobj.Qobj"),
 "Replace `Qobj` with `QasmQobj` or `PulseQobj` as appropriate.")
add("Removed in 1.0: modules qiskit.visualization.pulse (SchedStyle, PulseStyle, matplotlib drawers, interpolation helpers) and qiskit.visualization.qcstyle, and the exports PulseStyle, SchedStyle, cubic_spline, linear, step_wise from qiskit.visualization. Confirmed absent at 1.1.0.",
 [N1+"remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml",N1+"iqp-default-1.0-d9335e866ac8fdbc.yaml"],"alias_removal","reference",
 mods("qiskit.visualization.pulse","qiskit.visualization.qcstyle","qiskit.visualization.PulseStyle","qiskit.visualization.SchedStyle","qiskit.visualization.cubic_spline","qiskit.visualization.linear","qiskit.visualization.step_wise"),
 "qcstyle -> qiskit.visualization.circuit.qcstyle; pulse drawer -> qiskit.visualization.pulse_drawer.")
add("Removed in 1.0: qiskit.visualization.state_visualization.num_to_latex_ket and numbers_to_latex_terms (only the private _numbers_to_latex_terms remains at 1.1.0).",
 [N1+"fix_11143-d32a262538873a9d.yaml"],"method_removal","reference",mods("qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
 "Use sympy (nsimplify, latex) for similar functionality.",True,"No drop-in replacement upstream.")
add("QiskitTimelineStyle key link_interval_dt was removed in 1.0; use link_interval_percent. Confirmed absent in qiskit/visualization at 1.1.0 (present at 0.23.1).",
 ["releasenotes/notes/1.0 (upgrade_visualization note)"],"field_removal","environment",None,
 "Rename the style key `link_interval_dt` to `link_interval_percent`.",True,"A dict key in a style mapping is not locatable by AST; search for the string 'link_interval_dt'.")
add("Removed in 1.0: the `rho` keyword argument of plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec, plot_state_qsphere (use `state`); removed at 0.45. plot_bloch_multivector had `*, rho=None` at 0.23.1 and no rho at 1.1.0.",
 [N45+"remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],"optional_param_removal","call",
 [T("qiskit.visualization."+n) for n in ["plot_state_hinton","plot_bloch_multivector","plot_state_city","plot_state_paulivec","plot_state_qsphere"]],
 "Before: `plot_state_city(rho=state)`. After: `plot_state_city(state)`.",
 filters={"keywords":["rho"]})
add("Removed in 0.45/1.0: qiskit.scheduler.utils (format_meas_map, measure, measure_all moved to qiskit.pulse.utils / qiskit.pulse.macros). Module absent at 1.1.0.",
 [N45+"remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml"],"alias_removal","reference",mods("qiskit.scheduler.utils"),
 "format_meas_map -> qiskit.pulse.utils.format_meas_map; measure/measure_all -> qiskit.pulse.macros.measure/measure_all.")
add("Removed in 1.0: qiskit.visualization.circuit.text.TextDrawing and MatplotlibDrawer constructor arguments layout, global_phase, qregs, cregs (and QCircuitImage's qregs, cregs, layout, global_phase at 0.45). Internal worker classes.",
 [N24+"circuit_visualization_args_removed-73399f362ab863b3.yaml",N25+"remove-deprecated-mpl-drawer-9d6eaa40d5a86777.yaml",N45+"removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],"optional_param_removal","call",
 [T("qiskit.visualization.circuit.text.TextDrawing","__init__"),T("qiskit.visualization.circuit.matplotlib.MatplotlibDrawer","__init__"),T("qiskit.visualization.circuit.latex.QCircuitImage","__init__")],
 "Stop passing layout/global_phase/qregs/cregs; they are inferred from the circuit.")
add("Removed in 1.0: support for passing QuasiDistribution/ProbDistribution/dict-of-distribution data to plot_histogram (use plot_distribution). NOT confirmed from source: qiskit/visualization/counts_visualization.py at 1.1.0 still references QuasiDistribution/ProbDistribution in plot_histogram.",
 [N1+"remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],None,"environment",None,
 "Use plot_distribution for distributions.",True,"Release note claims removal but 1.1.0 source still contains the dispatch; not locatable and unconfirmed.")
add("Removed in 1.0 (qiskit.providers.fake_provider): FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend, FakeMumbaiFractionalCX and every fake device backend (V1 and V2 classes such as FakeVigo, FakeVigoV2, FakeSherbrooke). Verified: the 90 `Fake*` names of qiskit/providers/fake_provider/backends/__init__.py at 0.23.1 are all absent from fake_provider/__init__.py at 1.1.0; modules backends, fake_backend_v2, fake_provider, fake_job, fake_qobj, fake_qasm_simulator, fake_mumbai_v2 are gone. Kept at 1.1.0: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1/20QV1/7QPulseV1/27QPulseV1/127QPulseV1, GenericBackendV2.",
 [N1+"remove-fake-provider-and-backends-2fcf5256c772935f.yaml",N1+"remove-configfake-c009f3d28b4fa12b.yaml",N1+"remove-aer-hooks-1144714bbbdd0fe8.yaml"],"class_removal","reference",
 [T("qiskit.providers.fake_provider."+n) for n in sorted(set(open("fake_old.txt").read().split())-set(open("fake_new.txt").read().split()))]+
 [T("qiskit.providers.fake_provider."+n) for n in ["FakeProvider","FakeProviderForBackendV2","FakeProviderFactory","FakeBackendV2","FakeBackend5QV2","FakeQasmSimulator","FakeJob","FakeQobj","ConfigurableFakeBackend","FakeMumbaiFractionalCX"] if n not in set(open("fake_old.txt").read().split())]+
 mods("qiskit.providers.fake_provider.backends","qiskit.providers.fake_provider.fake_backend_v2","qiskit.providers.fake_provider.fake_provider","qiskit.providers.fake_provider.fake_job","qiskit.providers.fake_provider.fake_qobj","qiskit.providers.fake_provider.fake_qasm_simulator","qiskit.providers.fake_provider.fake_mumbai_v2"),
 "Before: `from qiskit.providers.fake_provider import FakeSherbrooke`. After: `pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke` (also FakeProvider); test-only backends -> `qiskit.providers.fake_provider.GenericBackendV2(num_qubits=...)`. Pulse jobs are no longer supported in fake backends.",
 True,"GenericBackendV2 is not a drop-in for every removed special-purpose backend (FakeBackendV2, FakeBackend5QV2); ConfigurableFakeBackend suggestion in the note is 'a suitable FakeBackend'.")
add("Removed in 1.0: transpiler passes Unroller (qiskit.transpiler.passes.Unroller), NoiseAdaptiveLayout (and layout_method plugin 'noise_adaptive'), CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, BIPMapping (0.45), CXDirection (0.45). Confirmed absent from qiskit/transpiler/passes at 1.1.0.",
 [N1+"remove-deprecated-unroller-4693330708c681e0.yaml",N1+"remove-old-noise-passes-7e157023a04f5f16.yaml",N1+"rollup-removals-ce8326ea90c0ad99.yaml",N45+"remove-deprecated-bip-mapper-e1206c8f905502dd.yaml",N45+"removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"class_removal","reference",
 [T(m+"."+n) for n,ms in [("Unroller",["qiskit.transpiler.passes","qiskit.transpiler.passes.basis"]),("NoiseAdaptiveLayout",["qiskit.transpiler.passes","qiskit.transpiler.passes.layout"]),("CrosstalkAdaptiveSchedule",["qiskit.transpiler.passes","qiskit.transpiler.passes.optimization"]),("LinearFunctionsSynthesis",["qiskit.transpiler.passes","qiskit.transpiler.passes.synthesis"]),("BIPMapping",["qiskit.transpiler.passes","qiskit.transpiler.passes.routing"]),("CXDirection",["qiskit.transpiler.passes","qiskit.transpiler.passes.utils"])] for m in ms]+
 mods("qiskit.transpiler.passes.basis.unroller","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule","qiskit.transpiler.passes.synthesis.linear_functions_synthesis","qiskit.transpiler.passes.routing.bip_mapping","qiskit.transpiler.passes.routing.algorithms.bip_model","qiskit.transpiler.passes.utils.cx_direction"),
 "Unroller(basis) -> BasisTranslator(StandardEquivalenceLibrary, basis) + UnrollCustomDefinitions(StandardEquivalenceLibrary, basis); LinearFunctionsSynthesis -> HighLevelSynthesis; CXDirection -> GateDirection; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout; BIPMapping -> qiskit-bip-mapper plugin; CrosstalkAdaptiveSchedule has no replacement.",
 True,"CrosstalkAdaptiveSchedule has no replacement; BasisTranslator/UnrollCustomDefinitions take an EquivalenceLibrary and differ from Unroller.")
add("Removed in 1.0: modules qiskit.transpiler.passes.scheduling.calibration_creators (RZXCalibrationBuilder(NoEcho) now in qiskit.transpiler.passes) and qiskit.transpiler.passes.scheduling.rzx_templates (rzx_templates now in qiskit.transpiler.passes); 0.45 removed the qubit_channel_mapping argument of RZXCalibrationBuilder. Confirmed absent at 1.1.0.",
 [N1+"rollup-removals-ce8326ea90c0ad99.yaml",N45+"remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"],"alias_removal","reference",
 mods("qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"),
 "Before: `from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder`. After: `from qiskit.transpiler.passes import RZXCalibrationBuilder` (rzx_templates likewise).")
add("Removed in 1.0 from qiskit.transpiler.preset_passmanagers.common: get_vf2_call_limit (use get_vf2_limits). Confirmed absent at 1.1.0.",
 [N1+"deprecation-passmanager-0.25-95eb9b45b517370a.yaml"],"method_removal","reference",mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
 "Use `get_vf2_limits` from the same module.")
add("Removed in 1.0 (confirmed in source, no release note read): qiskit.transpiler.FlowController, FencedDAGCircuit, FencedPropertySet (module qiskit/transpiler/fencedobjs.py gone; FlowController gone from runningpassmanager), and CheckCXDirection (qiskit/transpiler/passes/utils/check_cx_direction.py gone).",
 ["git diff 0.23.1..1.1.0 qiskit/transpiler/__init__.py, passes/__init__.py, fencedobjs.py"],"class_removal","reference",
 mods("qiskit.transpiler.FlowController","qiskit.transpiler.FencedDAGCircuit","qiskit.transpiler.FencedPropertySet","qiskit.transpiler.fencedobjs","qiskit.transpiler.runningpassmanager.FlowController","qiskit.transpiler.passes.CheckCXDirection","qiskit.transpiler.passes.utils.check_cx_direction"),
 "FlowController -> qiskit.passmanager.flow_controllers; CheckCXDirection -> CheckGateDirection.",
 True,"Not described in the release notes read; mapping inferred from source names only (FlowController replacement, CheckGateDirection exists at 1.1.0).")
add("Removed in 0.24: DAGDepNode.condition and the DAGDepNode `condition` constructor kwarg (deprecated 0.18). Confirmed: no condition attribute in dagdepnode.py at 1.1.0.",
 [N24+"6110-709f6fa891bdb26b.yaml"],"field_removal","read",[T("qiskit.dagcircuit.DAGDepNode","condition"),T("qiskit.dagcircuit.dagdepnode.DAGDepNode","condition")],
 "Use `node.op.condition` when the node type is 'op'.")
add("In 1.0 DAGCircuit.apply_operation_back/front no longer accept None for qargs/cargs (signature typed Iterable with default () at 1.1.0).",
 [N1+"remove-dag-none-be220777dc246803.yaml"],None,"call",
 [T("qiskit.dagcircuit.DAGCircuit",m,True) for m in ["apply_operation_back","apply_operation_front"]]+[T("qiskit.dagcircuit.dagcircuit.DAGCircuit",m,True) for m in ["apply_operation_back","apply_operation_front"]],
 "Before: `dag.apply_operation_back(op, qargs=None)`. After: pass `()` for an empty argument.")
add("Removed in 0.25 (deprecated 0.19): the circuit_cregs argument of the InstructionSet constructor. Confirmed absent at 1.1.0.",
 [N25+"remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml"],"optional_param_removal","call",[T("qiskit.circuit.InstructionSet","__init__"),T("qiskit.circuit.instructionset.InstructionSet","__init__")],
 "Pass a callable via the `resource_requester` keyword instead.",filters={"keywords":["circuit_cregs"]})
add("Removed in 0.24: the max_credits argument of execute, assemble and the Qobj config classes (QasmQobjConfig, PulseQobjConfig). Confirmed absent from qiskit/compiler/assembler.py and qiskit/qobj at 1.1.0. 0.45 also removed the qobj_id and qobj_header arguments of execute.",
 [N24+"remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml",N45+"removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"optional_param_removal","call",
 [T("qiskit.assemble"),T("qiskit.compiler.assemble"),T("qiskit.compiler.assembler.assemble"),T("qiskit.qobj.QasmQobjConfig","__init__"),T("qiskit.qobj.PulseQobjConfig","__init__")],
 "Drop the `max_credits=` argument; no alternative is necessary.",filters={"keywords":["max_credits"]})
add("Removed in 0.25 (deprecated 0.23): broadcasting lists of argument values (e.g. a list of coupling_map/basis_gates/optimization_level) over a list of circuits in transpile(). A list of circuits as first argument is still supported. Behavioural; the break depends on list-valued arguments, which cannot be located statically.",
 [N25+"remove-transpile-broadcast-1dfde28d508efa0d.yaml"],None,"call",[T("qiskit.transpile"),T("qiskit.compiler.transpile")],
 "Transpile each circuit separately with its own arguments: `[transpile(c, backend=b) for c, b in zip(circuits, backends)]`.")
add("Removed in 0.45: Pauli constructor `label` keyword (pass the label positionally) and `z` / `x` as separate arrays (use `Pauli((z, x[, phase]))`). At 0.23.1 signature was (data=None, x=None, *, z=None, label=None); at 1.1.0 (data=None).",
 [N45+"remove_8070-09b64e3a2aca1c2d.yaml"],"optional_param_removal","call",[T("qiskit.quantum_info.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.Pauli","__init__")],
 "Before: `Pauli(label='XYZ')` / `Pauli(z=z, x=x)`. After: `Pauli('XYZ')` / `Pauli((z, x))`.",filters={"keywords":["label"]})
add("Removed in 0.45: Pauli constructor `z` keyword (use Pauli((z, x))). See the label BC for the full signature change.",
 [N45+"remove_8070-09b64e3a2aca1c2d.yaml"],"optional_param_removal","call",[T("qiskit.quantum_info.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.Pauli","__init__")],
 "Before: `Pauli(z=z, x=x)`. After: `Pauli((z, x))`.",filters={"keywords":["z"]})
add("Removed in 0.45: Pauli constructor `x` argument (second positional or keyword; use Pauli((z, x))).",
 [N45+"remove_8070-09b64e3a2aca1c2d.yaml"],"optional_param_removal","call",[T("qiskit.quantum_info.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.Pauli","__init__")],
 "Before: `Pauli(data, x=x)`. After: `Pauli((z, x))`.",filters={"keywords":["x"]})
add("Removed in 0.45: PauliTable, StabilizerTable, random_pauli_table, random_stabilizer_table (qiskit.quantum_info), and the pauli_list argument of pauli_basis. Confirmed absent at 1.1.0.",
 [N45+"remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",N45+"remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],"class_removal","reference",
 mods(*["qiskit.quantum_info."+n for n in ["PauliTable","StabilizerTable","random_pauli_table","random_stabilizer_table"]]),
 "PauliTable -> PauliList, StabilizerTable -> StabilizerState/PauliList, random_pauli_table -> random_pauli_list.",
 True,"No replacement is named for StabilizerTable and random_stabilizer_table in the notes read.")
add("Removed in 0.45: the pauli_list argument of qiskit.quantum_info.pauli_basis (signature at 0.23.1 (num_qubits, weight=False, pauli_list=None); at 1.1.0 (num_qubits, weight=False)).",
 [N45+"remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],"optional_param_removal","call",[T("qiskit.quantum_info.pauli_basis")],
 "Drop the `pauli_list` argument.",filters={"keywords":["pauli_list"]})
add("Removed in 0.45: CouplingMap.subgraph (use reduce) and the channel argument of PulseBackendConfiguration.control (removed in qiskit/providers/models/backendconfiguration.py by 1.1.0).",
 [N45+"removed_deprecation_0.20-17b0ea6a3980eb4f.yaml",N45+"remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"method_removal","reference",
 [T("qiskit.transpiler.CouplingMap","subgraph",True),T("qiskit.transpiler.coupling.CouplingMap","subgraph",True)],
 "Replace `cmap.subgraph(nodes)` with `cmap.reduce(nodes)`; `PulseBackendConfiguration.control(qubits, channel=...)` -> drop the channel argument.",
 True,"Semantics of reduce() vs subgraph() (returns a CouplingMap vs a graph) not verified; the PulseBackendConfiguration.control channel argument was not made a pattern.")
add("In 0.24 CouplingMap.__eq__ compares edge lists of the underlying graphs (note suggests `is` for identity). Behaviour change on `==`, not locatable.",
 [N24+"coupling-map-eq-b0507b703d62a5f3.yaml"],None,"environment",None,
 "Use `is` for object identity checks.",True,"Operator use is not locatable by pattern.")
add("In 0.45 InstructionDurations.get no longer accepts Qubit objects for `qubits` (pass integer indices). Confirmed: Qubit handling removed from instruction_durations.py (6 -> 1 references).",
 [N45+"remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],None,"call",[T("qiskit.transpiler.InstructionDurations","get",True),T("qiskit.transpiler.instruction_durations.InstructionDurations","get",True)],
 "Pass `circuit.find_bit(q).index` ints instead of Qubit objects.")
add("In 1.0 (0.45 singletons) standard gates and Measure/Reset are immutable shared singleton instances: setting label, duration, unit, condition (and ctrl_state on controlled gates) on an instance raises. Use .to_mutable() or pass label/duration/unit at construction; use c_if for condition.",
 [N45+"singletons-83782de8bd062cbc.yaml",N1+"singletonize-instructions-78723f68cd0ac03f.yaml"],None,"write",
 [T(c,m,False) for c in ["qiskit.circuit.Measure","qiskit.circuit.Reset"] for m in ["label","duration","unit","condition"]],
 "Before: `m = Measure(); m.label = 'x'`. After: `m = Measure(label='x')` or `m = Measure().to_mutable(); m.label = 'x'`.",
 True,"Only Measure and Reset are listed as patterns; the 29 singleton gates (XGate, HGate, CXGate, ...) and generic `gate.label = ...` writes on untraced receivers are not enumerated.")
add("In 1.0 qiskit.circuit no longer re-exports Int1, Int2, BooleanFunction, classical_function; import from qiskit.circuit.classicalfunction (requires tweedledum). Previously served by a lazy `__getattr__` map at 0.23.1 (`\"Int1\": \"qiskit.circuit.classicalfunction.types\"`).",
 [N1+"remove-cfun-toplevel-5d0d58bed83d57ed.yaml"],"alias_removal","reference",mods("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.BooleanFunction","qiskit.circuit.classical_function"),
 "Before: `from qiskit.circuit import classical_function, Int1`. After: `from qiskit.circuit.classicalfunction import classical_function, Int1`.")
add("Removed in 1.0: qiskit.circuit.qpy_serialization (use qiskit.qpy). QPY format emitted by qpy.dump advanced (QPY_VERSION 12 at 1.1.0; files written by 1.1 may be unreadable by old qiskit).",
 ["releasenotes/notes/1.0 (upgrade_qpy note)",N1+"fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml",N11+"storage-var-a00a33fcf9a71f3f.yaml"],"alias_removal","reference",mods("qiskit.circuit.qpy_serialization"),
 "Before: `from qiskit.circuit.qpy_serialization import dump, load`. After: `from qiskit.qpy import dump, load`.")
add("Removed in 1.0: legacy OpenQASM 2 parser package contents of qiskit.qasm (Qasm, QasmError, ...); only .inc library files remain at 1.1.0. Use qiskit.qasm2.",
 [N1+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],"alias_removal","reference",mods("qiskit.qasm"),
 "Before: `from qiskit.qasm import Qasm`. After: `from qiskit import qasm2; qasm2.load(path)` / `qasm2.loads(str)`.")
add("Removed in 1.0: qiskit.converters.ast_to_dag (it consumed the legacy qiskit.qasm AST).",
 [N1+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],"method_removal","reference",mods("qiskit.converters.ast_to_dag"),
 "Parse OpenQASM 2 into a QuantumCircuit with qiskit.qasm2.load/loads, then `circuit_to_dag(circuit)`.")
add("Changed in 1.0: Estimator.run no longer supports a PauliList as observable (wrap in SparsePauliOp). NOT confirmed from source (no PauliList handling found in qiskit/primitives at either tag outside BackendEstimator), so no locatable pattern is emitted.",
 [N1+"dep-estimator-paulilist-ef2bb2865b66f012.yaml"],None,"environment",None,
 "Before: `estimator.run(circ, pauli_list)`. After: `estimator.run(circ, SparsePauliOp(pauli_list))`.",True,"Cannot confirm from source; call-argument type is not locatable.")
add("In 1.0 the QuantumCircuit.from_qasm_str/from_qasm_file methods use the Rust-based qasm2 parser (0.25); behaviour of edge cases may differ. Also in 1.0 the functions process_fidelity, average_gate_fidelity, gate_error, diamond_norm no longer coerce inputs: pass Channel/Operator/Statevector objects of the marked types.",
 [N25+"new-circuit-qasm2-methods-b1a06ee2859e2cce.yaml","releasenotes/notes/1.0 (upgrade_quantum_info note)"],None,"call",
 [T("qiskit.quantum_info."+n) for n in ["process_fidelity","average_gate_fidelity","gate_error","diamond_norm"]],
 "Convert the arguments explicitly, e.g. `process_fidelity(Operator(U), Operator(V))` instead of raw arrays.",
 True,"Which inputs were previously coerced was not read at source for each function.")
add("In 1.0 the default matplotlib circuit drawer style is 'iqp' (previously 'clifford'-like); output of circuit_drawer('mpl')/QuantumCircuit.draw('mpl') changes. plot_histogram (1.1) no longer hard-codes style options.",
 [N1+"iqp-default-1.0-d9335e866ac8fdbc.yaml",N11+"histogram-style-03807965c3cc2e8a.yaml"],None,"call",[T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.plot_histogram")],
 "Pass `style='clifford'` to circuit_drawer to keep the old look.",True,"Visual change only; no code break.")
add("Environment/dependency changes (unverified against package metadata): Python 3.7 dropped (0.25); rustworkx >=0.14.0, symengine >=0.11 now hard requirements, psutil dropped (default parallel process count may change), Windows 10+ for binaries (1.1), Rust 1.70 to build (MSRV). Hard requirement on symengine on all platforms.",
 [N25+"drop-python3.7-8689e1fa349a49df.yaml",N1+"platform-support-f7f693aaf5dec044.yaml",N1+"symengine_1-c907ed541eeb9a02.yaml",N1+"psutil-dependancy-removed-bf5366f516d92378.yaml",N1+"add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml"],None,"environment",None,
 "Run on a supported Python (3.7 unsupported from 0.25); install rustworkx>=0.14 and symengine>=0.11 (installed automatically by pip for qiskit 1.1).",False)
add("Behavioural changes in transpilation/primitives results with the same signature: sabre routing RNG changes (0.24), level 2 preset pass manager reworked (1.1), QuantumVolume random-number usage and label changes (1.1), TwoQubitWeylDecomposition no longer self-specializes (1.1), PrimitiveJob.submit no longer blocks (0.24), make_data_bin returns DataBin always (1.1), Sabre default at optimization level 1 for control flow (0.25), VF2 trial limits (0.25), plugin name 'default' reserved (0.45), transpile no longer remaps faulty qubits for BackendV1 (0.24), BackendV2 fake names lose '_v2' suffix (0.24).",
 [N24+"sabre-sort-rng-056f26f205e38bab.yaml",N11+"optimization-level2-2c8c1488173aed31.yaml",N11+"qv-perf-be76290f472e4777.yaml",N11+"rust-two-qubit-weyl-ec551f3f9c812124.yaml",N24+"primitive-job-submit-a7633872e2ae3c7b.yaml",N11+"databin-construction-72ec041075410cb2.yaml",N25+"sabre-ctrl-flow-o1-431cd25a19adbcdc.yaml",N25+"preset-pm-vf2-max-trials-958bb8a36fff472f.yaml",N45+"default-reserved-plugin-name-3825c2000a579e38.yaml",N24+"remove-faulty-qubits-support-00850f69185c365e.yaml",N24+"rename-fake-backends-b08f8a66bc19088b.yaml"],None,"environment",None,
 "Re-validate numerical results/fixed-seed circuits; construct DataBin directly instead of subclasses of make_data_bin output.",
 True,"Result-level changes with no fixed signature break; not locatable.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
