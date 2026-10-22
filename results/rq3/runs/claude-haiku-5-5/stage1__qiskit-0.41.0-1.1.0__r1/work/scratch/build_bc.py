"""Builds work/bc_final_list.json from the BCs mined and verified in Stage 1 (qiskit 0.23.1 -> 1.1.0)."""
import json
import sys

OUT = sys.argv[1]
N = "releasenotes/notes/"
SRC = "0.23.1 vs 1.1.0 source check"


def T(fqn, member=None):
    # member targets also match untraced receivers (`?`); the precision pass decides which keep it
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = True
    return t


def bc(bc_type, ctype, targets, desc, adapt, refs, flag=False, info="", filters=None):
    obj = {"type": ctype}
    if targets is not None:
        obj["targets"] = targets
    if filters:
        obj["argFilters"] = filters
    return {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": obj,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info if flag else "",
    }


BCS = []
add = BCS.append

# ---- removed public functions, classes and methods -------------------------------------
add(bc("method_removal", "reference", [T("qiskit.execute"), T("qiskit.execute_function.execute")],
       "qiskit.execute (defined in qiskit.execute_function) was removed in Qiskit 1.0. "
       "Verified: 0.23.1 qiskit/__init__.py:96 imports execute; qiskit/execute_function.py is absent at 1.1.0 "
       "and qiskit.execute is not exported. The max_credits argument was removed earlier (0.24).",
       "Before: `from qiskit import execute; job = execute(circuit, backend)`. "
       "After: `from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)` "
       "(1.0 note). Alternatively qiskit.primitives.BackendSampler(backend).run(circuit) (same note).",
       [N + "1.0/remove-execute-699e9aca1662c174.yaml", N + "0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.quantum_info.decompose_clifford")],
       "qiskit.quantum_info.decompose_clifford was removed in 1.0 after its deprecation in 0.40. "
       "Verified: exported from qiskit/quantum_info/__init__.py at 0.23.1 (line 162); absent at 1.1.0.",
       "Before: `decompose_clifford(cliff)`. After: `qiskit.synthesis.synth_clifford_full` (1.0 note; the function exists at 1.1.0).",
       [N + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", SRC]))

add(bc("class_removal", "reference", [T("qiskit.qobj.Qobj")],
       "The class qiskit.qobj.Qobj was removed (deprecated in 0.19). Verified: class Qobj present at 0.23.1 under "
       "qiskit/qobj; absent at 1.1.0 (qiskit/qobj exposes QasmQobj and PulseQobj).",
       "Before: `Qobj(...)`. After: use `qiskit.qobj.QasmQobj` or `qiskit.qobj.PulseQobj` (0.45 note).",
       [N + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", SRC]))

add(bc("class_removal", "reference", [T("qiskit.quantum_info.PauliTable"), T("qiskit.quantum_info.StabilizerTable")],
       "qiskit.quantum_info.PauliTable and StabilizerTable were removed (deprecated 0.24). Verified: both classes "
       "defined and exported at 0.23.1; class definitions absent at 1.1.0.",
       "Before: PauliTable / StabilizerTable. After: qiskit.quantum_info.PauliList (0.24 and 0.45 notes).",
       [N + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", N + "0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.quantum_info.random_pauli_table"), T("qiskit.quantum_info.random_stabilizer_table")],
       "The functions random_pauli_table and random_stabilizer_table were removed. Verified: defined at 0.23.1; absent at 1.1.0.",
       "Before: random_pauli_table(...) / random_stabilizer_table(...). After: qiskit.quantum_info.random_pauli_list (0.45 note; exists at 1.1.0).",
       [N + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", N + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", SRC]))

add(bc("optional_param_removal", "call", [T("qiskit.quantum_info.pauli_basis"), T("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis")],
       "The pauli_list argument of pauli_basis was removed. Verified: 0.23.1 signature pauli_basis(num_qubits, weight=False, pauli_list=None); "
       "1.1.0 signature pauli_basis(num_qubits, weight=False). The old argument already had no effect (deprecated 0.22).",
       "Before: pauli_basis(n, pauli_list=True). After: pauli_basis(n) (the argument had no effect; source docstring at 0.23.1).",
       [N + "0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml", SRC]))

add(bc("optional_param_removal", "call", [T("qiskit.quantum_info.Pauli", "__init__"), T("qiskit.quantum_info.operators.symplectic.pauli.Pauli", "__init__")],
       "Pauli.__init__ lost the keyword arguments x, z and label (removed 0.45, deprecated 0.17). Verified: 0.23.1 "
       "signature Pauli(data=None, x=None, *, z=None, label=None); 1.1.0 signature Pauli(data=None).",
       "Before: Pauli(z=..., x=...) or Pauli(label=\"XYZ\"). After: Pauli((z, x[, phase])) with a tuple, or Pauli(\"XYZ\") with the label passed positionally (0.45 note).",
       [N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", SRC]))

add(bc("class_removal", "reference", [T("qiskit.utils.QuantumInstance")],
       "qiskit.utils.QuantumInstance was removed in 1.0 after deprecation in 0.44. Verified: class present at 0.23.1; absent at 1.1.0.",
       "Use primitives (qiskit.primitives Sampler / Estimator) instead; QuantumInstance migration guide https://qisk.it/qi_migration (1.0 note).",
       [N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", SRC], flag=True,
       info="The migration is to primitives, but the code shape depends on how the client built the QuantumInstance; the in-repo note only links the migration guide."))

add(bc("method_removal", "reference", [T("qiskit.transpiler.CouplingMap", "subgraph")],
       "CouplingMap.subgraph was removed (deprecated 0.20). Verified: defined at 0.23.1 (transpiler/coupling.py:119); absent at 1.1.0.",
       "Use CouplingMap.reduce (0.20 deprecation text and 0.45 note). reduce takes reduce(mapping, check_if_connected=True), while subgraph took nodelist, so the call must be adapted.",
       [N + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml", N + "0.24/add-cmap-componets-7ed56cdf294150f1.yaml", SRC], flag=True,
       info="reduce() exists at 1.1.0 but its signature differs from subgraph(nodelist); the mapping argument is not derived from the notes."))

add(bc("method_removal", "reference", [T("qiskit.pulse.ScheduleBlock", "scoped_parameters"), T("qiskit.pulse.ScheduleBlock", "search_parameters"),
                                    T("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters"), T("qiskit.pulse.schedule.ScheduleBlock", "search_parameters")],
       "ScheduleBlock.scoped_parameters and search_parameters were removed in 1.0 (their returned parameters did not assign correctly). "
       "Verified: defined in 0.23.1 qiskit/pulse/schedule.py; absent at 1.1.0.",
       "Use ScheduleBlock.parameters, and iterate ScheduleBlock.references and compare with Schedule.parameters to find the subroutine (1.0 note).",
       [N + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.pulse.builder.call_gate"), T("qiskit.pulse.builder.cx"), T("qiskit.pulse.builder.u1"),
                                    T("qiskit.pulse.builder.u2"), T("qiskit.pulse.builder.u3"), T("qiskit.pulse.builder.x"),
                                    T("qiskit.pulse.builder.active_transpiler_settings"), T("qiskit.pulse.builder.active_circuit_scheduler_settings"),
                                    T("qiskit.pulse.builder.transpiler_settings"), T("qiskit.pulse.builder.circuit_scheduler_settings")],
       "Circuit/gate injection into the pulse builder was removed in 1.0: call_gate, cx, u1, u2, u3, x, and the transpiler / circuit-scheduler "
       "settings helpers. Verified: all are defined at 0.23.1 qiskit/pulse/builder.py and absent at 1.1.0.",
       "Build the schedule with pulse builder context only. Schedules for gate operations come from backend.defaults().instruction_schedule_map.get('x', (0,)) "
       "or backend.target['x'][(0,)].calibration; circuits are scheduled with qiskit.schedule(qc, backend) and inserted with pulse.call (1.0 and 0.25 notes).",
       [N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", SRC]))

add(bc("optional_param_removal", "call", [T("qiskit.pulse.builder.build")],
       "pulse.builder.build lost the default_transpiler_settings and default_circuit_scheduler_settings arguments (1.0). Verified: 0.23.1 signature "
       "includes both; 1.1.0 signature is build(backend, schedule, name, default_alignment).",
       "Drop the two arguments; pass transpile/schedule settings explicitly to transpile() and schedule() (1.0 note).",
       [N + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", SRC]))

add(bc("class_removal", "reference", [T("qiskit.pulse.library.ParametricPulse")],
       "The class ParametricPulse and its subclasses were removed in 1.0 after deprecation in 0.39. Verified: ParametricPulse is exported from "
       "qiskit.pulse.library at 0.23.1; the class is absent at 1.1.0. The subclass list is not enumerated here.",
       "Use SymbolicPulse (1.0 note). Subclass-by-subclass mapping is not in the sources checked.",
       [N + "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", SRC], flag=True,
       info="Subclasses of ParametricPulse were not enumerated against the 0.23.1 tag; each subclass needs its own target list before it is treated as covered."))

add(bc("class_removal", "reference", [T("qiskit.pulse.instructions.Call")],
       "The pulse instruction Call was removed in 1.0 after its deprecation in 0.25. Verified: qiskit/pulse/instructions/call.py exists at 0.23.1 and is absent at 1.1.0.",
       "Use the pulse builder function qiskit.pulse.call inside an active building context (0.25 note).",
       [N + "1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", N + "0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml", SRC]))

add(bc("class_removal", "reference", [T("qiskit.providers.fake_provider.FakeProvider"), T("qiskit.providers.fake_provider.FakeJob"),
                                   T("qiskit.providers.fake_provider.FakeBackendV2")],
       "The legacy fake providers and backends were removed from qiskit.providers.fake_provider in 1.0 (migrated to qiskit-ibm-runtime). "
       "Verified: FakeProvider, FakeJob and FakeBackendV2 are exported at 0.23.1; the classes are absent from the fake_provider package at 1.1.0 "
       "(only GenericBackendV2 is defined there).",
       "Use qiskit_ibm_runtime.fake_provider for the FakeProvider and named fake backends; use qiskit.providers.fake_provider.GenericBackendV2 for "
       "generic BackendV2 fakes (1.0 note). The note says GenericBackendV2 gives different results from FakeBackendV2.",
       [N + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", SRC], flag=True,
       info="Named fake backends now live in qiskit-ibm-runtime (a different distribution) and GenericBackendV2 returns different results; the replacement that preserves the client's results is not in this repository."))

add(bc("class_removal", "reference", [T("qiskit.providers.fake_provider.ConfigurableFakeBackend")],
       "ConfigurableFakeBackend was removed in 1.0 after deprecation in 0.46. Verified: exported from qiskit.providers.fake_provider at 0.23.1; absent at 1.1.0.",
       "The 1.0 note says a suitable FakeBackend can be used. No direct mapping is given.",
       [N + "1.0/remove-configfake-c009f3d28b4fa12b.yaml", SRC], flag=True,
       info="No concrete replacement is given in the sources; the fix depends on which configurable behaviour the client used."))

add(bc("class_removal", "reference", [T("qiskit.transpiler.passes.Unroller")],
       "The Unroller transpiler pass was removed in 1.0 (deprecated 0.45). Verified: exported from qiskit.transpiler.passes at 0.23.1; not exported at 1.1.0 "
       "(there is no passes/basis/unroller.py at 1.1.0).",
       "Before: PassManager([Unroller(basis_gates)]). After (1.0 note): "
       "PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) with std_eqlib = "
       "StandardEquivalenceLibrary from qiskit.circuit.library.standard_gates.equivalence_library.",
       [N + "1.0/remove-deprecated-unroller-4693330708c681e0.yaml", N + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml", SRC]))

add(bc(None, "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile")],
       "The 'unroller' value of translation_method for transpile() and generate_preset_pass_manager() was removed (deprecated 0.45). "
       "Verified: the string 'unroller' no longer occurs in transpiler/preset_passmanagers/__init__.py at 1.1.0.",
       "Use translation_method='translator' (the default translation stage, per the 0.45 note).",
       [N + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml", SRC], flag=True,
       info="The call pattern matches every transpile() call; only calls that pass translation_method='unroller' break. The keyword value cannot be matched by the pattern language."))

add(bc("class_removal", "reference", [T("qiskit.transpiler.passes.CXDirection"), T("qiskit.transpiler.passes.CheckCXDirection")],
       "The passes CXDirection and CheckCXDirection were removed (deprecated 0.21, removed 0.45). Verified: exported at 0.23.1; not exported at 1.1.0.",
       "Use GateDirection and CheckGateDirection (verified exported from qiskit.transpiler.passes at 1.1.0).",
       [N + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", SRC]))

add(bc("class_removal", "reference", [T("qiskit.transpiler.passes.BIPMapping")],
       "The routing pass BIPMapping was removed (deprecated 0.24, removed 0.45). Verified: exported at 0.23.1; absent at 1.1.0.",
       "The pass moved to the external plugin package qiskit-bip-mapper (0.24 and 0.45 notes). The plugin integration is not in this repository.",
       [N + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml", N + "0.24/deprecate-bip-mapping-f0025c4c724e1ec8.yaml", SRC], flag=True,
       info="The replacement is an external package, and the client's pass-manager setup must be rewritten against its plugin interface, which these sources do not show."))

add(bc("class_removal", "reference", [T("qiskit.transpiler.passes.LinearFunctionsSynthesis")],
       "The LinearFunctionsSynthesis pass was removed in 1.0 after deprecation in 0.40. Verified: exported at 0.23.1; absent at 1.1.0.",
       "Use HighLevelSynthesis (1.0 note; exported from qiskit.transpiler.passes at 1.1.0).",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", SRC]))

add(bc("class_removal", "reference", [T("qiskit.transpiler.passes.NoiseAdaptiveLayout")],
       "The NoiseAdaptiveLayout pass was removed in 1.0 (deprecated 0.46), together with the 'noise_adaptive' layout plugin. "
       "Verified: exported at 0.23.1; absent at 1.1.0.",
       "VF2Layout and VF2PostLayout are the superseding passes (1.0 note; both exported at 1.1.0).",
       [N + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", SRC], flag=True,
       info="The note says the replacement 'largely supersedes' the pass; the layout chosen can differ, so the client needs a per-case check."))

add(bc("class_removal", "reference", [T("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule")],
       "The CrosstalkAdaptiveSchedule pass was removed in 1.0 (deprecated 0.46). Verified: exported at 0.23.1; absent at 1.1.0.",
       "No replacement is named in the 1.0 note; the pass depended on custom BackendProperties fields that no backend sets.",
       [N + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", SRC], flag=True,
       info="No replacement exists in the sources. The fix depends on whether the client's workflow still needs the crosstalk schedule."))

add(bc("method_removal", "reference", [T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
       "get_vf2_call_limit was removed in 1.0 (deprecated 0.25). Verified: defined at 0.23.1; absent at 1.1.0.",
       "Use get_vf2_limits (1.0 note; defined at 1.1.0).",
       [N + "1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.visualization.state_visualization.num_to_latex_ket"), T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
       "num_to_latex_ket and numbers_to_latex_terms were removed from qiskit.visualization.state_visualization in 1.0 (removed in 0.40 per the note). "
       "Verified: defined at 0.23.1; absent at 1.1.0.",
       "The note points to sympy's nsimplify and latex functions; no direct in-repo replacement is given.",
       [N + "1.0/fix_11143-d32a262538873a9d.yaml", SRC], flag=True,
       info="The sources give only a general pointer to sympy; the exact replacement depends on the client's LaTeX formatting."))

add(bc("method_removal", "reference", [T("qiskit.converters.ast_to_dag")],
       "qiskit.converters.ast_to_dag was removed in 1.0 (deprecated 0.46). Verified: defined at 0.23.1; absent at 1.1.0.",
       "Parse with QuantumCircuit.from_qasm_file / from_qasm_str (or qiskit.qasm2.load/loads), then convert with circuit_to_dag (1.0 note).",
       [N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "qasm")],
       "QuantumCircuit.qasm() was removed in 1.0 (deprecated 0.46). Verified: defined at 0.23.1 (quantumcircuit.py:1570); absent at 1.1.0.",
       "Before: qc.qasm(). After: qiskit.qasm2.dumps(qc) (or qasm2.dump to a file). The pygments output needs the openqasm-pygments package (1.0 note).",
       [N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.circuit.Instruction", "qasm")],
       "Instruction.qasm and all overriding subclass methods were removed in 1.0 (deprecated 0.45). Verified: defined at 0.23.1 (instruction.py:450); absent at 1.1.0.",
       "Export the whole QuantumCircuit with qiskit.qasm2.dumps (1.0 note). There is no replacement for generating OpenQASM 2 for an isolated instruction (0.25 note).",
       [N + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml", N + "0.25/deprecate-instruction-qasm-9380f721e7bdaf6b.yaml", SRC], flag=True,
       info="No replacement for an isolated instruction exists in the sources; the fix depends on whether the client exported single instructions."))

add(bc("method_removal", "reference", [T("qiskit.circuit.QuantumRegister", "qasm"), T("qiskit.circuit.ClassicalRegister", "qasm")],
       "The qasm() methods of QuantumRegister and ClassicalRegister were removed in 1.0. Verified: defined at 0.23.1 (quantumregister.py); absent at 1.1.0.",
       "No replacement is needed; export the circuit with qiskit.qasm2.dumps (1.0 note).",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "bind_parameters")],
       "QuantumCircuit.bind_parameters was removed in 1.0 (deprecated 0.45). Verified: defined at 0.23.1; absent at 1.1.0.",
       "Before: qc.bind_parameters(values). After: qc.assign_parameters(values) (drop-in per the 1.0 note).",
       [N + "1.0/remove-bind-parameters-13da38072c28a881.yaml", N + "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "cnot"), T("qiskit.circuit.QuantumCircuit", "toffoli"),
                                    T("qiskit.circuit.QuantumCircuit", "fredkin"), T("qiskit.circuit.QuantumCircuit", "mct"),
                                    T("qiskit.circuit.QuantumCircuit", "i")],
       "The duplicate gate methods QuantumCircuit.cnot, toffoli, fredkin, mct and i were removed in 1.0 (deprecated 0.45). Verified: defined at 0.23.1 "
       "(quantumcircuit.py); absent at 1.1.0.",
       "Before: qc.cnot / qc.toffoli / qc.fredkin / qc.mct / qc.i. After: qc.cx / qc.ccx / qc.cswap / qc.mcx / qc.id (1.0 note).",
       [N + "1.0/remove-extensions-ce520ba419c93c58.yaml", N + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "snapshot"), T("qiskit.circuit.QuantumCircuit", "squ"),
                                    T("qiskit.circuit.QuantumCircuit", "diagonal"), T("qiskit.circuit.QuantumCircuit", "hamiltonian"),
                                    T("qiskit.circuit.QuantumCircuit", "isometry"), T("qiskit.circuit.QuantumCircuit", "iso"),
                                    T("qiskit.circuit.QuantumCircuit", "uc"), T("qiskit.circuit.QuantumCircuit", "ucrx"),
                                    T("qiskit.circuit.QuantumCircuit", "ucry"), T("qiskit.circuit.QuantumCircuit", "ucrz")],
       "The circuit methods that the extensions module attached to QuantumCircuit were removed in 1.0: snapshot, squ, diagonal, hamiltonian, "
       "isometry/iso, uc, ucrx, ucry, ucrz. Verified: 0.23.1 attaches snapshot, squ, diagonal, isometry, ucrx in qiskit/extensions/; absent at 1.1.0.",
       "The 1.0 note says these operations are still possible by appending the matching instruction (DiagonalGate, HamiltonianGate, Isometry, UCGate, "
       "UCRXGate, UCRYGate, UCPauliRotGate, UnitaryGate from qiskit.circuit.library; snapshot from Aer save instructions). "
       "The method-to-class argument mapping is not given in the sources.",
       [N + "1.0/remove-extensions-ce520ba419c93c58.yaml", N + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml", SRC], flag=True,
       info="The sources list the replacement classes but not how each circuit method's arguments map onto them; snapshot is an Aer instruction outside this repository."))

add(bc("field_removal", "read", [T("qiskit.circuit.QuantumCircuit", "header"), T("qiskit.circuit.QuantumCircuit", "extension_lib")],
       "QuantumCircuit.header and extension_lib were removed in 1.0 (deprecated 0.45). Verified: class attributes at 0.23.1 (quantumcircuit.py:223); absent at 1.1.0.",
       "No replacement is provided; these were OpenQASM 2 exporter internals (1.0 note).",
       [N + "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml", SRC], flag=True,
       info="No replacement is provided. Client code that read these attributes must be rewritten, and the sources do not say what to use instead."))

add(bc("field_removal", "read", [T("qiskit.circuit.bit.Bit", "register"), T("qiskit.circuit.bit.Bit", "index"), T("qiskit.circuit.Bit", "register"), T("qiskit.circuit.Bit", "index")],
       "The Bit.register and Bit.index properties were removed in 1.0 (deprecated 0.25). Verified: defined at 0.23.1 (circuit/bit.py); absent at 1.1.0.",
       "Use QuantumCircuit.find_bit(bit) to get the registers and the index of the bit inside a circuit (1.0 note; find_bit exists at 1.1.0).",
       [N + "1.0/fixes_10744-83e5f33f5db74a22.yaml", SRC]))

add(bc("field_removal", "read", [T("qiskit.circuit.register.Register", "name_format")],
       "Register.name_format was removed in 1.0 (deprecated 0.40). Verified: defined at 0.23.1 (register.py:48); absent at 1.1.0.",
       "The note says there is no restriction on register names now; the reader of name_format has no replacement.",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", SRC], flag=True,
       info="No replacement is provided; code that validated names through name_format needs its own check."))

add(bc("field_removal", "read", [T("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits")],
       "IntegerComparator.num_ancilla_qubits was removed in 1.0 (deprecated 0.23). Verified: defined at 0.23.1 (integer_comparator.py:104); absent at 1.1.0.",
       "Use IntegerComparator.num_ancillas (1.0 note); the property is defined on QuantumCircuit (quantumcircuit.py:3404) and inherited.",
       [N + "1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", SRC]))

add(bc("field_removal", "read", [T("qiskit.transpiler.Target", "aquire_alignment")],
       "The misspelled Target.aquire_alignment attribute was removed in 1.0 (deprecated 0.24). Verified: defined at 0.23.1 (transpiler/target.py:267); absent at 1.1.0 "
       "(attribute renamed to acquire_alignment).",
       "Before: target.aquire_alignment. After: target.acquire_alignment (1.0 note).",
       [N + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml", N + "0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml", SRC]))

add(bc("optional_param_removal", "call", [T("qiskit.transpiler.Target", "__init__"), T("qiskit.transpiler.target.Target", "__init__")],
       "Target.__init__ lost the misspelled keyword aquire_alignment in 1.0. Verified: 0.23.1 signature has aquire_alignment=1; 1.1.0 signature has acquire_alignment=1.",
       "Before: Target(..., aquire_alignment=1). After: Target(..., acquire_alignment=1).",
       [N + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml", SRC]))

add(bc("field_removal", "read", [T("qiskit.dagcircuit.DAGDepNode", "condition")],
       "DAGDepNode.condition attribute was removed in 0.24 (deprecated since 0.18). Verified: property defined at 0.23.1 (dagdepnode.py:103); absent at 1.1.0.",
       "Use DAGDepNode.op.condition when the node is an op node (0.24 note).",
       [N + "0.24/6110-709f6fa891bdb26b.yaml", SRC]))

add(bc("optional_param_removal", "call", [T("qiskit.circuit.InstructionSet", "__init__")],
       "InstructionSet lost the circuit_cregs argument (removed 0.25, deprecated 0.19). Verified: 0.23.1 signature has circuit_cregs; absent at 1.1.0.",
       "Pass a callable to resource_requester instead (0.25 note gives a worked example).",
       [N + "0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.primitives.PrimitiveJob", "submit"), T("qiskit.primitives.primitive_job.PrimitiveJob", "submit")],
       "PrimitiveJob.submit was removed in 1.0 (deprecated 0.46). Verified: defined at 0.23.1; absent at 1.1.0. The 1.0 note says it was never meant to be public.",
       "No migration is given; the note says the method was an inheritance artefact.",
       [N + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml", SRC], flag=True,
       info="No replacement is provided; the fix depends on whether client code called submit() directly."))

add(bc("method_removal", "reference", [T("qiskit.transpiler.PassManager", "passes")],
       "PassManager.passes (the list-of-dicts description of the passes) was removed in 1.0. Verified: defined at 0.23.1; absent at 1.1.0.",
       "Use pm.to_flow_controller().tasks, which returns the linearised task tuple (1.0 note; to_flow_controller exists at 1.1.0).",
       [N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", SRC]))

add(bc("optional_param_removal", "call", [T("qiskit.transpiler.PassManager", "append"), T("qiskit.transpiler.PassManager", "replace")],
       "PassManager.append and replace lost max_iteration and the flow-controller keyword arguments (condition=, do_while=) in 1.0. Verified: "
       "0.23.1 append(passes, max_iteration=None, **flow_controller_conditions) and replace(index, passes, max_iteration=None, **...); 1.1.0 append(passes) and replace(index, passes).",
       "Build flow controllers explicitly: pm.append(ConditionalController(DoWhileController(task, do_while=f), condition=g)) (1.0 note). "
       "Set max_iteration on PassManager(...) instead.",
       [N + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml", SRC]))

add(bc("optional_param_removal", "call", [T("qiskit.assemble"), T("qiskit.compiler.assemble"), T("qiskit.compiler.assembler.assemble")],
       "assemble() lost the max_credits argument (removed 0.24; it had no effect). Verified: 0.23.1 assembler.py signature has max_credits; absent at 1.1.0.",
       "Drop max_credits=...; no alternative is needed (0.24 note).",
       [N + "0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml", SRC]))

add(bc("optional_param_removal", "call", [T("qiskit.providers.models.PulseBackendConfiguration", "control")],
       "PulseBackendConfiguration.control lost the channel argument (deprecated 0.33, removed 0.45). Verified: 0.23.1 control(qubits=None, channel=None); "
       "1.1.0 control(qubits=None).",
       "Pass qubits instead of channel (0.45 note).",
       [N + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml", SRC]))

add(bc("optional_param_removal", "call", [T("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__")],
       "RZXCalibrationBuilder lost the qubit_channel_mapping argument (removed 0.45; deprecated 0.22). Verified: 0.23.1 rzx_builder.py has the argument; absent at 1.1.0.",
       "No replacement is given in the sources.",
       [N + "0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml", SRC], flag=True,
       info="No replacement is named; a client that relied on a custom qubit-to-channel mapping has no in-repo migration path."))

add(bc("optional_param_removal", "call", [T("qiskit.visualization.plot_state_hinton"), T("qiskit.visualization.plot_bloch_multivector"),
                                       T("qiskit.visualization.plot_state_city"), T("qiskit.visualization.plot_state_paulivec"),
                                       T("qiskit.visualization.plot_state_qsphere")],
       "The rho keyword argument of the state plotting functions was removed (0.45). Verified: rho is a keyword-only parameter at 0.23.1 in all five "
       "functions and absent from the signatures at 1.1.0.",
       "Before: plot_state_hinton(rho=rho). After: pass the density matrix as the first argument, state=rho (0.45 note).",
       [N + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml", SRC]))

add(bc("method_removal", "reference", [T("qiskit.transpiler.passes.scheduling.rzx_templates"), T("qiskit.transpiler.passes.scheduling.calibration_creators")],
       "The import paths qiskit.transpiler.passes.scheduling.rzx_templates and ...scheduling.calibration_creators were removed in 1.0. Verified: both files exist at 0.23.1; "
       "absent at 1.1.0. RZXCalibrationBuilder itself is still exported from qiskit.transpiler.passes.",
       "Import rzx_templates and RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho directly from qiskit.transpiler.passes (1.0 note).",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", SRC]))
BCS[-1]["bc_type"] = None
BCS[-1]["Changed_object"]["type"] = "import"

# ---- removed modules / packages (import) -----------------------------------------------
add(bc(None, "import", [T("qiskit.execute_function")],
       "The module qiskit.execute_function was removed in 1.0. Verified: qiskit/execute_function.py exists at 0.23.1 and is absent at 1.1.0.",
       "Import the replacement workflow from qiskit (transpile) and the backend (run), or qiskit.primitives (1.0 note on execute).",
       [N + "1.0/remove-execute-699e9aca1662c174.yaml", SRC]))

add(bc(None, "import", [T("qiskit.algorithms")],
       "The qiskit.algorithms package was removed in 1.0 (deprecated 0.24 and 0.25). Verified: qiskit/algorithms/__init__.py exists at 0.23.1; absent at 1.1.0.",
       "Install qiskit-algorithms and change imports from qiskit.algorithms to qiskit_algorithms (0.25 note). Algorithms built on QuantumInstance or opflow were not moved and need primitive-based rewrites.",
       [N + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", N + "0.25/deprecate-algorithms-7149dee2da586549.yaml", SRC], flag=True,
       info="The import rename is concrete, but algorithms that took QuantumInstance or opflow inputs have no drop-in replacement in the sources; their rewrite depends on the client."))

add(bc(None, "import", [T("qiskit.opflow")],
       "The qiskit.opflow package was removed in 1.0 (deprecated 0.24). Verified: qiskit/opflow/__init__.py exists at 0.23.1; absent at 1.1.0.",
       "The sources point to the Opflow Migration Guide (https://qisk.it/opflow_migration); no in-repo code mapping is given.",
       [N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", N + "0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml", SRC], flag=True,
       info="The migration is described only by an external guide; the mapping from each opflow operator to a primitive-based or Operator-based equivalent depends on the client."))

add(bc(None, "import", [T("qiskit.extensions")],
       "The qiskit.extensions module was removed in 1.0 (pending deprecation 0.45). Verified: qiskit/extensions/__init__.py exists at 0.23.1; absent at 1.1.0. "
       "The public operations moved to qiskit.circuit.library.",
       "Before: from qiskit.extensions import UnitaryGate. After: from qiskit.circuit.library import UnitaryGate (the 1.0 note lists the moved classes; "
       "UnitaryGate, Initialize, Isometry, DiagonalGate, UCGate and the UC*Gate classes exist in qiskit.circuit.library at 1.1.0). "
       "Snapshot and SingleQubitUnitary were removed with no in-repo replacement (SingleQubitUnitary: use UnitaryGate per the 0.45 note).",
       [N + "1.0/remove-extensions-ce520ba419c93c58.yaml", N + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml", SRC], flag=True,
       info="Snapshot is an Aer save instruction outside this repository; the client's use of Snapshot and ExtensionError needs its own rewrite."))

add(bc(None, "import", [T("qiskit.providers.basicaer")],
       "The qiskit.providers.basicaer module was removed in 1.0 (deprecated 0.46). Verified: qiskit/providers/basicaer/__init__.py exists at 0.23.1; absent at 1.1.0.",
       "Use qiskit.providers.basic_provider (BasicProvider, BasicSimulator, BasicProviderJob). Statevector simulator: qiskit.quantum_info.Statevector(qc); unitary: qiskit.quantum_info.Operator(qc).data (1.0 note).",
       [N + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", SRC]))

add(bc("alias_removal", "reference", [T("qiskit.BasicAer")],
       "qiskit.BasicAer (top-level alias for the basicaer provider) was removed in 1.0. Verified: 0.23.1 qiskit/__init__.py:90 imports BasicAer; no BasicAer name at 1.1.0.",
       "Before: from qiskit import BasicAer; BasicAer.get_backend(...). After: from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend(...). "
       "The provider is not a global instance any more (1.0 note).",
       [N + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml", SRC]))

add(bc("alias_removal", "reference", [T("qiskit.IBMQ")],
       "The deprecated qiskit.IBMQ alias was removed in 1.0 (deprecated 0.40). Verified: 0.23.1 qiskit/__init__.py references IBMQ; no IBMQ at 1.1.0.",
       "Migrate to the qiskit-ibm-provider package (1.0 note links its migration guide).",
       [N + "1.0/remove-ibmq-4bb57a04991da9af.yaml", SRC], flag=True,
       info="The replacement lives in a separate distribution (qiskit-ibm-provider) that is not in this repository; the code changes depend on the client's IBMQ usage."))

add(bc("alias_removal", "reference", [T("qiskit.__qiskit_version__")],
       "The qiskit.__qiskit_version__ dictionary was removed in 1.0 (deprecated 0.44). Verified: 0.23.1 qiskit/__init__.py:103 defines it; no such name at 1.1.0.",
       "Use qiskit.__version__ (1.0 note).",
       [N + "1.0/__qiskit_version__11305-bcf134513641462b.yaml", SRC]))

add(bc("alias_removal", "reference", [T("qiskit.circuit.Int1"), T("qiskit.circuit.Int2"), T("qiskit.circuit.classical_function"), T("qiskit.circuit.BooleanExpression")],
       "Int1, Int2, classical_function and BooleanExpression can no longer be imported from qiskit.circuit (1.0). Verified: 0.23.1 qiskit/circuit/__init__.py "
       "maps them in _DEPRECATED_NAMES; the mapping is absent at 1.1.0.",
       "Import them from qiskit.circuit.classicalfunction (1.0 note; this path needs the tweedledum package).",
       [N + "1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml", SRC]))

add(bc(None, "import", [T("qiskit.util")],
       "The qiskit.util module was removed (deprecated 0.17, removed 0.25). Verified: qiskit/util.py exists at 0.23.1; absent at 1.1.0.",
       "Import from qiskit.utils (0.25 note).",
       [N + "0.25/remove-util-3cd9eae2efc95176.yaml", SRC]))

add(bc(None, "import", [T("qiskit.tools")],
       "The qiskit.tools package was removed in 1.0 (deprecated 0.46): tools.visualization, tools.events, tools.progressbar, tools.jupyter, tools.monitor. "
       "Verified: qiskit/tools/ exists at 0.23.1; absent at 1.1.0.",
       "tools.visualization: use qiskit.visualization. tools.parallel_map: use qiskit.utils.parallel_map (verified exported at 1.1.0). Jupyter magics and monitor: "
       "qiskit_ibm_provider.jupyter (1.0 note).",
       [N + "1.0/remove-tools-2d13fc5ec1f45336.yaml", N + "1.0/remove-ibmq-4bb57a04991da9af.yaml", SRC], flag=True,
       info="The jupyter and monitor tools have no in-repo replacement; the client's use of them needs its own migration."))

add(bc(None, "import", [T("qiskit.test")],
       "The qiskit.test package is no longer public (removed 1.0). Verified: qiskit/test/ exists at 0.23.1; absent at 1.1.0.",
       "No alternative is provided; the 1.0 note says to include the needed helpers in the client's own test harness.",
       [N + "1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml", SRC], flag=True,
       info="No alternative is provided. The fix depends on which qiskit.test helper (e.g. the mock backends) the client used."))

add(bc(None, "import", [T("qiskit.scheduler.utils")],
       "The qiskit.scheduler.utils module was removed in 0.45. Verified: qiskit/scheduler/utils.py exists at 0.23.1; absent at 1.1.0.",
       "Before: from qiskit.scheduler.utils import format_meas_map / measure / measure_all. After: qiskit.pulse.utils.format_meas_map (verified at 1.1.0) and "
       "qiskit.pulse.macros.measure / measure_all (0.45 note).",
       [N + "0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml", N + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml", SRC]))

add(bc(None, "import", [T("qiskit.quantum_info.operators.pauli")],
       "The import path qiskit.quantum_info.operators.pauli was removed in 0.45 (deprecated 0.21). Verified: qiskit/quantum_info/operators/pauli.py exists at 0.23.1; absent at 1.1.0 "
       "(the module is operators/symplectic/pauli.py).",
       "Before: from qiskit.quantum_info.operators.pauli import Pauli. After: from qiskit.quantum_info import Pauli (0.45 note).",
       [N + "0.45/remove_8070-09b64e3a2aca1c2d.yaml", SRC]))

add(bc(None, "import", [T("qiskit.utils.backend_utils"), T("qiskit.utils.mitigation"), T("qiskit.utils.measurement_error_mitigation"), T("qiskit.utils.run_circuits")],
       "The legacy execution utilities in qiskit.utils were removed in 1.0 (deprecated 0.44): backend_utils, mitigation, measurement_error_mitigation and run_circuits. "
       "Verified: all four exist at 0.23.1; absent at 1.1.0.",
       "The 1.0 note says their functionality is superseded by primitives; QuantumInstance migration guide https://qisk.it/qi_migration.",
       [N + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", SRC], flag=True,
       info="Superseded by primitives per the note, but the rewrite depends on how the client used the mitigation and run helpers."))

add(bc(None, "import", [T("qiskit.utils.algorithm_globals"), T("qiskit.utils.validation")],
       "qiskit.utils.algorithm_globals and qiskit.utils.validation were removed in 1.0 (deprecated 0.45). Verified: both exist at 0.23.1; absent at 1.1.0.",
       "Import the same utilities from qiskit_algorithms.utils (1.0 note; the algorithm utils in arithmetic, circuit_utils, entangler_map and name_unnamed_args were removed too).",
       [N + "1.0/remove-algorithm-utils-707648b69af439dc.yaml", N + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml", SRC]))

add(bc(None, "import", [T("qiskit.transpiler.synthesis")],
       "The qiskit.transpiler.synthesis module was removed in 1.0 (deprecated 0.46). Verified: qiskit/transpiler/synthesis/ exists at 0.23.1; absent at 1.1.0.",
       "aqc moved to qiskit.synthesis.unitary.aqc (verified package at 1.1.0); graysynth moved to qiskit.synthesis.synth_cnot_phase_aam; cnot_synth moved to "
       "qiskit.synthesis.synth_cnot_count_full_pmh (1.0 note; the synth functions exist at 1.1.0).",
       [N + "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml", SRC]))

add(bc(None, "import", [T("qiskit.quantum_info.synthesis")],
       "The qiskit.quantum_info.synthesis module was removed in 1.0 (deprecated 0.46). Verified: qiskit/quantum_info/synthesis/ exists at 0.23.1; absent at 1.1.0.",
       "OneQubitEulerDecomposer -> qiskit.synthesis.one_qubit; TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose -> qiskit.synthesis.two_qubit; "
       "decompose_clifford -> synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full (1.0 note; the target modules exist at 1.1.0). "
       "cnot_rxx_decompose was removed with no replacement.",
       [N + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml", N + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", SRC]))

add(bc(None, "import", [T("qiskit.circuit.qpy_serialization")],
       "The module qiskit.circuit.qpy_serialization was removed in 1.0 (deprecated 0.40). Verified: qiskit/circuit/qpy_serialization.py exists at 0.23.1; absent at 1.1.0.",
       "Use qiskit.qpy (1.0 note).",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", SRC]))

add(bc(None, "import", [T("qiskit.visualization.qcstyle")],
       "The deprecated module qiskit.visualization.qcstyle was removed in 1.0 (deprecated 0.39). Verified: exists at 0.23.1; absent at 1.1.0.",
       "Use qiskit.visualization.circuit.qcstyle, which exists at 1.1.0 (1.0 note).",
       [N + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", SRC]))

add(bc(None, "import", [T("qiskit.qasm.qasmparser")],
       "The legacy OpenQASM 2 parser module qiskit.qasm.qasmparser was removed in 1.0 (deprecated 0.46). Verified: qiskit/qasm/qasmparser.py exists at 0.23.1; absent at 1.1.0 "
       "(qiskit/qasm/ itself remains).",
       "Parse with qiskit.qasm2.load / qiskit.qasm2.loads (the 1.0 note calls the new parser faster and more correct; it exists at 1.1.0).",
       [N + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", SRC], flag=True,
       info="The new parser is a different implementation; accepted OpenQASM inputs and output circuits can differ, and the note does not list the differences."))

add(bc(None, "import", [T("qiskit.pulse.library.discrete")],
       "The discrete pulse library qiskit.pulse.library.discrete was removed in 1.0 (deprecated 0.46). Verified: qiskit/pulse/library/discrete.py exists at 0.23.1; absent at 1.1.0.",
       "The removed pulses have SymbolicPulse counterparts; the 1.0 note refers to the 0.46 release notes for the mapping, which are not in this repository.",
       [N + "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml", SRC], flag=True,
       info="The per-pulse mapping to SymbolicPulse classes is in the 0.46 release notes, which are not in this clone; the replacement for each pulse used by the client is unverified."))

# ---- changed defaults, values and behaviour -------------------------------------------
add(bc("default_value_change", "call", [T("qiskit.providers.backend_compat.convert_to_target")],
       "convert_to_target changed the default of add_delay from False to True and added filter_faulty (default True) (1.0). Verified: 0.23.1 signature "
       "add_delay: bool = False; 1.1.0 add_delay: bool = True, filter_faulty: bool = True.",
       "Pass add_delay=False and filter_faulty=False explicitly to keep the 0.23.1 behaviour (note: delay instructions are now added and faulty instructions removed by default).",
       [N + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml", SRC],
       filters={"omits": [{"name": "add_delay", "position": 4}]}))

add(bc("default_value_change", "call", [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
       "generate_preset_pass_manager changed the default of approximation_degree from None to 1.0 (1.0): the implicit approximation is disabled. "
       "Verified: 0.23.1 approximation_degree=None; 1.1.0 approximation_degree=1.0.",
       "Pass approximation_degree explicitly. To keep the 0.23.1 behaviour pass approximation_degree=None; to keep exact synthesis keep 1.0.",
       [N + "1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml", SRC],
       filters={"omits": [{"name": "approximation_degree", "position": 14}]}))

add(bc(None, "write", [T("qiskit.circuit.QuantumCircuit", "metadata")],
       "Setting QuantumCircuit.metadata to None is no longer allowed (1.0; deprecated 0.43). Verified: 1.1.0 setter raises TypeError unless the value is a dict. "
       "At 0.23.1 the attribute could be None.",
       "Before: qc.metadata = None. After: qc.metadata = {} to clear it (1.0 note).",
       [N + "1.0/rollup-removals-ce8326ea90c0ad99.yaml", N + "0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml", SRC]))

add(bc(None, "read", [T("qiskit.dagcircuit.DAGCircuit", "metadata")],
       "The default of DAGCircuit.metadata changed from None to {} (0.24). Verified: self.metadata = None at 0.23.1 (dagcircuit.py:63); self.metadata = {} at 1.1.0 (dagcircuit.py:82).",
       "Client code that tests dag.metadata is None must test for an empty dict instead.",
       [N + "0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml", SRC], flag=True,
       info="Whether a client check of 'is None' is affected depends on the client's code; the adaptation is not a fixed rewrite."))

add(bc(None, "write", [T("qiskit.circuit.Instruction", "label"), T("qiskit.circuit.Instruction", "duration"), T("qiskit.circuit.Instruction", "unit"), T("qiskit.circuit.Instruction", "condition")],
       "Instances of the standard singleton gates and of Measure and Reset no longer accept writes to label, duration, unit and condition (0.45, 1.0). "
       "Verified: singleton.py:73 documents that modifying properties raises TypeError; the Instruction base setters are at instruction.py:387 and 166.",
       "Before: gate.label = 'x' on a singleton gate. After: mutable = gate.to_mutable(); mutable.label = 'x' (0.45 and 1.0 notes); use c_if(...) for condition.",
       [N + "0.45/singletons-83782de8bd062cbc.yaml", N + "1.0/singletonize-instructions-78723f68cd0ac03f.yaml", SRC], flag=True,
       info="The targets are the base Instruction attributes, so every write matches; only writes on singleton/Measure/Reset receivers raise. The precision pass must narrow to those receivers, which the pattern language cannot express."))

add(bc(None, "call", [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back"), T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front")],
       "DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs or cargs (1.0; deprecated 0.45). "
       "Source check at 1.1.0 found no None branch in the methods, so this rests on the release note.",
       "Pass an empty tuple () instead of None (1.0 note).",
       [N + "1.0/remove-dag-none-be220777dc246803.yaml", N + "0.45/dag-deprecate-none-args-e6ef868148da275d.yaml", SRC], flag=True,
       info="The call pattern matches every call; only calls that pass None break. The pattern language cannot match argument values."))

add(bc(None, "call", [T("qiskit.compiler.transpile"), T("qiskit.transpile")],
       "transpile() no longer broadcasts lists of values for its arguments other than the circuit list (0.25). A list passed for a per-circuit argument is no longer expanded.",
       "Call transpile once per circuit with the matching argument, e.g. results = [transpile(qc, coupling_map=cm) for cm in cmaps] (0.25 note).",
       [N + "0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml", SRC], flag=True,
       info="The call pattern matches every transpile() call; only calls passing a list for a non-circuit argument break, and the value shape cannot be matched by the pattern."))

add(bc(None, "call", [T("qiskit.visualization.plot_histogram")],
       "plot_histogram no longer accepts a QuasiDistribution, ProbDistribution or a distribution dict as data (1.0; deprecated 0.39).",
       "Use qiskit.visualization.plot_distribution for those inputs (1.0 note).",
       [N + "1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml", SRC], flag=True,
       info="The call pattern matches every plot_histogram call; only calls passing a distribution object or dict break, which the pattern cannot match."))

# ---- environment and platform (not locatable) -----------------------------------------
add(bc(None, "environment", None,
       "Python floor: Qiskit 0.25 dropped Python 3.7 (0.23.1 setup.py python_requires >=3.7; 1.1.0 pyproject requires-python >=3.8). "
       "Qiskit 1.1 deprecates Python 3.8, which is removed in 1.3.0 (Python 3.9 or above then).",
       "Run the client on Python >= 3.8 for this version (>= 3.9 from 1.3.0).",
       [N + "0.25/drop-python3.7-8689e1fa349a49df.yaml", N + "1.1/deprecate-3.8-a9db071fa3c85b1a.yaml", SRC]))

add(bc(None, "environment", None,
       "symengine is a hard requirement at 1.0 on every platform. Verified: 0.23.1 requirements.txt makes symengine conditional on the platform; "
       "1.1.0 requirements.txt lists symengine>=0.11 unconditionally. i686 Linux, 32-bit Windows and s390x need a source build.",
       "Install symengine>=0.11 in the environment (it is installed by the qiskit requirement); build from source on the listed platforms.",
       [N + "1.0/platform-support-f7f693aaf5dec044.yaml", N + "1.0/symengine_1-c907ed541eeb9a02.yaml", SRC]))

add(bc(None, "environment", None,
       "The psutil dependency was removed at 1.0. Verified: requirements.txt at 0.23.1 lists psutil>=5; absent at 1.1.0. The default process count of parallel_map, "
       "transpile and PassManager.run changed as a result.",
       "Set num_processes (new argument) or QISKIT_NUM_PROCS if the process count matters (1.0 note).",
       [N + "1.0/psutil-dependancy-removed-bf5366f516d92378.yaml", SRC]))

add(bc(None, "environment", None,
       "The minimum rustworkx version rose from 0.12.0 (0.23.1 requirements.txt) to 0.13.0 at 0.25 and to 0.14.0 at 1.0. Verified: 1.1.0 requirements.txt lists rustworkx>=0.14.0.",
       "Upgrade rustworkx to >=0.14.0 in the environment.",
       [N + "0.25/token-swapper-rustworkx-9e02c0ab67a59fe8.yaml", N + "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", SRC]))

add(bc(None, "environment", None,
       "Platform support changed: Windows 10 is the minimum for published binaries (1.1); macOS wheels need macOS 10.12 or later (1.0); 32-bit platforms on Python < 3.10 are Tier 3 (1.0).",
       "Use Windows 10+, macOS 10.12+ or build from source on older platforms.",
       [N + "1.1/prepare-1.1.0-732e167b70ab4d01.yaml", N + "1.0/platform-support-f7f693aaf5dec044.yaml", SRC]))

add(bc(None, "environment", None,
       "The qiskit metapackage was replaced: Qiskit Terra is now distributed as the single qiskit package (commit e91947e1b; 0.45 note 'Now Qiskit Terra is called Qiskit'). "
       "Verified: 1.1.0 requirements.txt is the single distribution's dependency list.",
       "Install the qiskit distribution only; the separate qiskit-terra package name is no longer the install target.",
       [N + "0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml", SRC]))

# ---- write output -----------------------------------------------------------------------
for i, b in enumerate(BCS):
    b["Id"] = i
    if b["Changed_object"].get("targets") is None and b["Changed_object"]["type"] not in ("config", "environment"):
        raise SystemExit(f"BC {i} has no targets")
    assert set(b) == {"Id", "BC_description", "Reference", "bc_type", "Changed_object", "Adaptation_method", "RequireInfoFlag", "RequireInfo"}, i
out = {"breaking_changes": BCS}
with open(OUT, "w") as f:
    json.dump(out, f, indent=2)
    f.write("\n")
print("wrote", len(BCS), "BCs to", OUT)
