"""Build bc_candidate_list.json from the verified findings (Stage 1, qiskit 0.41.0 -> 1.1.0).

Every entry was checked against both tags in the library clone (see verification notes).
"""
import json
import pathlib

WORK = pathlib.Path(__file__).resolve().parent.parent
SCRATCH = WORK / "scratch"

def tgt(fqn, member=None):
    t = {"fqn": fqn}
    if member is not None:
        t["member"] = member
    return t

def cobj(kind, targets=None, arg=None):
    c = {"type": kind}
    if targets is not None:
        c["targets"] = targets
    if arg is not None:
        c["argFilters"] = arg
    return c

NOTES = "releasenotes/notes/"
bcs = []

def add(bc_type, changed, desc, refs, adapt, req=None):
    bcs.append({
        "Id": len(bcs),
        "BC_description": desc,
        "Reference": refs,
        "bc_type": None if bc_type == "null" else bc_type,
        "Changed_object": changed,
        "Adaptation_method": adapt,
        "RequireInfoFlag": req is not None,
        "RequireInfo": req or "",
    })

# ---- top-level names and modules --------------------------------------
add("method_removal",
    cobj("reference", [tgt("qiskit.execute"), tgt("qiskit.execute_function")]),
    "qiskit.execute (qiskit/execute_function.execute, re-exported in qiskit/__init__.py) and the module qiskit.execute_function were removed in 1.0. Present at 0.23.1 (qiskit/__init__.py:96, qiskit/execute_function.py); absent at 1.1.0. Release note: 1.0 remove-execute. Optional qobj_id/qobj_header arguments were already removed in 0.45.",
    [NOTES + "1.0/remove-execute-699e9aca1662c174.yaml@1.1.0", NOTES + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml@1.1.0", "qiskit/__init__.py@0.23.1:96", "qiskit/execute_function.py@0.23.1"],
    "Replace execute(circuit, backend, **opts) with new = transpile(circuit, backend, **transpile_opts); job = backend.run(new, **run_opts). Before: job = execute(circuit, backend) / After: new_circuit = transpile(circuit, backend); job = backend.run(new_circuit). For the Sampler form: from qiskit.primitives import BackendSampler; job = BackendSampler(backend).run(circuit).")

add("alias_removal",
    cobj("reference", [tgt("qiskit.BasicAer")]),
    "The top-level alias qiskit.BasicAer (bound in qiskit/__init__.py:90 at 0.23.1) was removed in 1.0 following deprecation in 0.46. Absent from qiskit/__init__.py at 1.1.0. Release note: 1.0 refactor-basicaer.",
    [NOTES + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml@1.1.0", "qiskit/__init__.py@0.23.1:90"],
    "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator'). After: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator'). The provider has no global instance; instantiate it.")

add("null",
    cobj("import", [tgt("qiskit.providers.basicaer")]),
    "The module qiskit.providers.basicaer (BasicAerProvider, BasicAerJob, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy) was removed in 1.0. Present at 0.23.1; absent at 1.1.0. Its replacement qiskit.providers.basic_provider (BasicProvider, BasicProviderJob, BasicSimulator) is new in 1.1.0.",
    [NOTES + "1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml@1.1.0"],
    "BasicAerProvider -> BasicProvider; BasicAerJob -> BasicProviderJob; QasmSimulatorPy -> BasicSimulator; UnitarySimulatorPy -> quantum_info.Operator(circuit).data; StatevectorSimulatorPy -> quantum_info.Statevector(circuit). Example from the note: from qiskit.providers.basic_provider import BasicSimulator; backend = BasicSimulator(); result = backend.run(qc).result().")

add("alias_removal",
    cobj("reference", [tgt("qiskit.__qiskit_version__")]),
    "The dict qiskit.__qiskit_version__ (qiskit/__init__.py:103 at 0.23.1) was removed in 1.0; it was deprecated in 0.44/0.45. Absent at 1.1.0. Release notes: 0.25 qiskit_version, 1.0 __qiskit_version__11305.",
    [NOTES + "1.0/__qiskit_version__11305-bcf134513641462b.yaml@1.1.0", NOTES + "0.25/qiskit_version-956916f7b8d7bbb9.yaml@1.1.0", "qiskit/__init__.py@0.23.1:103"],
    "Use qiskit.__version__ (a plain string) instead of qiskit.__qiskit_version__['qiskit-terra'] or similar keys.")

add("alias_removal",
    cobj("reference", [tgt("qiskit.IBMQ")]),
    "The lazy alias qiskit.IBMQ (IBMQWrapper, qiskit/__init__.py:199 at 0.23.1) was removed in 1.0. Absent at 1.1.0. Release note: 1.0 remove-ibmq.",
    [NOTES + "1.0/remove-ibmq-4bb57a04991da9af.yaml@1.1.0", "qiskit/__init__.py@0.23.1:199"],
    "Migrate to the qiskit-ibm-provider package (the note links its migration guide). No in-tree Before->After code exists for this change.",
    "The replacement is a separate distribution with its own API (qiskit_ibm_provider); the release note gives a migration guide link only. The exact replacement calls are not in the sources checked, so the adaptation is not written out.")

add("null",
    cobj("import", [tgt("qiskit.extensions")]),
    "The module qiskit.extensions was removed in 1.0 (pending deprecation 0.45, deprecated 0.46). It held UnitaryGate, Initialize, Isometry, DiagonalGate, HamiltonianGate, UCGate/UCPauliRotGate/UCRXGate/UCRYGate/UCRZGate, MCGupDiag, Snapshot, SingleQubitUnitary and ExtensionError. Present at 0.23.1 (qiskit/extensions/__init__.py); the directory is absent at 1.1.0.",
    [NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml@1.1.0", NOTES + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml@1.1.0", "qiskit/extensions/__init__.py@0.23.1"],
    "The circuit-library classes are in qiskit.circuit.library: from qiskit.extensions import UnitaryGate -> from qiskit.circuit.library import UnitaryGate (same for Initialize, Isometry, DiagonalGate, HamiltonianGate, UCGate, UCRXGate, UCRYGate, UCRZGate). SingleQubitUnitary -> UnitaryGate. Snapshot has no Terra replacement (see the RequireInfo).",
    "Snapshot (and its QuantumCircuit.snapshot method) was superseded by Qiskit Aer's save instructions in the note; no in-tree replacement in 1.1.0 was verified. MCGupDiag and ExtensionError destinations were not verified in the source.")

# ---- QuantumCircuit methods --------------------------------------------
add("method_removal",
    cobj("reference", [tgt("qiskit.circuit.QuantumCircuit", m) for m in ["cnot", "toffoli", "fredkin", "mct", "i"]] + [tgt("qiskit.circuit.quantumcircuit.QuantumCircuit", m) for m in ["cnot", "toffoli", "fredkin", "mct", "i"]]),
    "The duplicate gate methods QuantumCircuit.cnot, toffoli, fredkin, mct and i were removed in 1.0 (deprecated in 0.45). Present at 0.23.1 (quantumcircuit.py:3744, 3817, 3524, 3918, 2924); no defs at 1.1.0 quantumcircuit.py.",
    [NOTES + "0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml@1.1.0", NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml@1.1.0", "qiskit/circuit/quantumcircuit.py@0.23.1:3744"],
    "qc.cnot(a, b) -> qc.cx(a, b); qc.toffoli(a, b, c) -> qc.ccx(a, b, c); qc.fredkin(c, a, b) -> qc.cswap(c, a, b); qc.mct(...) -> qc.mcx(...); qc.i(q) -> qc.id(q).")

add("method_removal",
    cobj("reference", [tgt("qiskit.circuit.QuantumCircuit", m) for m in ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]] + [tgt("qiskit.circuit.quantumcircuit.QuantumCircuit", m) for m in ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"]]),
    "The QuantumCircuit methods snapshot, squ, diagonal, hamiltonian, isometry/iso, uc, ucrx, ucry and ucrz were removed in 1.0 with the qiskit.extensions module. At 0.23.1 they were attached in qiskit/extensions/* (e.g. QuantumCircuit.iso = iso at quantum_initializer/isometry.py:627); none is defined at 1.1.0.",
    [NOTES + "1.0/remove-extensions-ce520ba419c93c58.yaml@1.1.0", NOTES + "0.45/deprecate-extensions-d7ab3fca19962e2e.yaml@1.1.0", "qiskit/extensions/quantum_initializer/isometry.py@0.23.1:627"],
    "Append the library instruction instead: qc.diagonal(d, q) -> qc.append(DiagonalGate(d), [q]); qc.iso/isometry -> qc.append(Isometry(...), qargs); qc.hamiltonian -> HamiltonianGate; qc.uc/ucrx/ucry/ucrz -> UCGate/UCRXGate/UCRYGate/UCRZGate; qc.squ -> UnitaryGate. snapshot has no Terra replacement.",
    "The argument order of each replacement class constructor was not compared with the old method signatures, and snapshot has no Terra replacement (Aer save instructions in the note). Each call site needs the constructor arguments checked.")

add("method_removal",
    cobj("reference", [tgt("qiskit.circuit.QuantumCircuit", "bind_parameters"), tgt("qiskit.circuit.quantumcircuit.QuantumCircuit", "bind_parameters")]),
    "QuantumCircuit.bind_parameters was removed in 1.0 (deprecated in 0.45). Present at 0.23.1 (quantumcircuit.py:2653); at 1.1.0 only assign_parameters exists (quantumcircuit.py:4151).",
    [NOTES + "1.0/remove-bind-parameters-13da38072c28a881.yaml@1.1.0", NOTES + "0.45/deprecate-bind-parameters-283c94069e8a9142.yaml@1.1.0", "qiskit/circuit/quantumcircuit.py@0.23.1:2653"],
    "Before: qc.bind_parameters(values). After: qc.assign_parameters(values). The note says assign_parameters is a drop-in replacement with the same defaults.")

add("method_removal",
    cobj("reference", [tgt("qiskit.circuit.QuantumCircuit", "qasm"), tgt("qiskit.circuit.quantumcircuit.QuantumCircuit", "qasm")]),
    "QuantumCircuit.qasm() (OpenQASM 2 text) was removed in 1.0 (deprecated in 0.46). Present at 0.23.1 (quantumcircuit.py:1570); no qasm method on QuantumCircuit at 1.1.0.",
    [NOTES + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml@1.1.0", "qiskit/circuit/quantumcircuit.py@0.23.1:1570"],
    "Before: text = qc.qasm(). After: from qiskit import qasm2; text = qasm2.dumps(qc). For a file, use qasm2.dump(qc, fileobj). Pygments-formatted output: the note points to the standalone openqasm-pygments package.")

add("method_removal",
    cobj("reference", [tgt("qiskit.circuit.Instruction", "qasm"), tgt("qiskit.circuit.QuantumRegister", "qasm"), tgt("qiskit.circuit.ClassicalRegister", "qasm")]),
    "The qasm() methods of Instruction (deprecated 0.25, removed 1.0), QuantumRegister and ClassicalRegister (removed 1.0) were removed. Present at 0.23.1 (instruction.py:450, quantumregister.py:66, classicalregister.py:66); none at 1.1.0 under qiskit/circuit.",
    [NOTES + "0.25/deprecate-instruction-qasm-9380f721e7bdaf6b.yaml@1.1.0", NOTES + "1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml@1.1.0", NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.1.0"],
    "Build a QuantumCircuit containing the instruction and export it with qiskit.qasm2.dumps(circuit). The note says there is no replacement for an isolated instruction.",
    "There is no per-instruction replacement; the wrap-in-a-circuit route is inferred, not stated by the notes.")

# ---- circuit attributes -------------------------------------------------
add("field_removal",
    cobj("reference", [tgt("qiskit.circuit.Bit", "register"), tgt("qiskit.circuit.Bit", "index"), tgt("qiskit.circuit.Qubit", "register"), tgt("qiskit.circuit.Qubit", "index"), tgt("qiskit.circuit.Clbit", "register"), tgt("qiskit.circuit.Clbit", "index")]),
    "Bit.register and Bit.index properties were removed in 1.0 (deprecated 0.25). Present at 0.23.1 (circuit/bit.py:55-72); qiskit/circuit/bit.py at 1.1.0 defines neither.",
    [NOTES + "1.0/fixes_10744-83e5f33f5db74a22.yaml@1.1.0", "qiskit/circuit/bit.py@0.23.1:55"],
    "Use the circuit: loc = qc.find_bit(bit); loc.index and loc.registers (BitLocations is a namedtuple at quantumcircuit.py:76). Bits no longer know their register outside a circuit.")

add("field_removal",
    cobj("reference", [tgt("qiskit.circuit.Register", "name_format"), tgt("qiskit.circuit.QuantumRegister", "name_format"), tgt("qiskit.circuit.ClassicalRegister", "name_format")]),
    "Register.name_format was removed in 1.0 (deprecated 0.40). Present at 0.23.1 (circuit/register.py:48 as _NameFormat); absent at 1.1.0.",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.1.0", "qiskit/circuit/register.py@0.23.1:48"],
    "Remove the reference. Register names no longer have a restriction (the regex was [a-z][a-zA-Z0-9_]*).")

add("field_removal",
    cobj("reference", [tgt("qiskit.circuit.QuantumCircuit", "header"), tgt("qiskit.circuit.QuantumCircuit", "extension_lib")]),
    "The data attributes QuantumCircuit.header and QuantumCircuit.extension_lib were removed in 1.0 (deprecated 0.45). Present at 0.23.1 (quantumcircuit.py:222-223); absent at 1.1.0.",
    [NOTES + "1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml@1.1.0", NOTES + "0.45/qasm2-new-api-4e1e4803d6a5a175.yaml@1.1.0", "qiskit/circuit/quantumcircuit.py@0.23.1:222"],
    "No replacement; these were internal OpenQASM 2 exporter details. Remove reads of qc.header / qc.extension_lib; for OpenQASM 2 text use qasm2.dumps(qc).")

add("field_removal",
    cobj("reference", [tgt("qiskit.dagcircuit.DAGDepNode", "condition"), tgt("qiskit.dagcircuit.dagdepnode.DAGDepNode", "condition")]),
    "DAGDepNode.condition was removed (deprecated since 0.18; removed in 0.24). Present at 0.23.1 (dagdepnode.py:103-117); absent at 1.1.0.",
    [NOTES + "0.24/6110-709f6fa891bdb26b.yaml@1.1.0", "qiskit/dagcircuit/dagdepnode.py@0.23.1:103"],
    "Before: node.condition. After: node.op.condition, for nodes whose op is an instruction (the note's guidance). Instruction.condition exists at 1.1.0 (instruction.py:161).")

# ---- transpiler Target and PassManager ---------------------------------
add("field_removal",
    cobj("reference", [tgt("qiskit.transpiler.Target", "aquire_alignment"), tgt("qiskit.transpiler.target.Target", "aquire_alignment")]),
    "The misspelled attribute Target.aquire_alignment was removed in 1.0 (deprecated 0.24/0.43). Present at 0.23.1 (transpiler/target.py:267); at 1.1.0 only acquire_alignment is set (target.py:315).",
    [NOTES + "0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml@1.1.0", NOTES + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml@1.1.0", "qiskit/transpiler/target.py@0.23.1:267"],
    "Before: target.aquire_alignment. After: target.acquire_alignment.")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.transpiler.Target", "__init__"), tgt("qiskit.transpiler.target.Target", "__init__")]),
    "The Target constructor keyword aquire_alignment was removed in 1.0 and replaced by acquire_alignment (same default 1). Present at 0.23.1 (target.py:208); at 1.1.0 the keyword is acquire_alignment (target.py:252).",
    [NOTES + "0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml@1.1.0", NOTES + "1.0/deprecate_aquire_alignment-28f64480ed838328.yaml@1.1.0", "qiskit/transpiler/target.py@0.23.1:208"],
    "Before: Target(..., aquire_alignment=n). After: Target(..., acquire_alignment=n).")

add("method_removal",
    cobj("reference", [tgt("qiskit.transpiler.PassManager", "passes"), tgt("qiskit.transpiler.StagedPassManager", "passes")]),
    "The passes property of PassManager and StagedPassManager (returning a list of dicts) was removed in 1.0. Present at 0.23.1 (transpiler/passmanager.py:313, 517); absent at 1.1.0. The note's typo 'passess' refers to this property.",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml@1.1.0", "qiskit/transpiler/passmanager.py@0.23.1:313"],
    "Before: pm.passes. After: pm.to_flow_controller().tasks (linearized task instances in tuple form). to_flow_controller exists at 1.1.0 (transpiler/passmanager.py:442).")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.transpiler.PassManager", "append"), tgt("qiskit.transpiler.passmanager.PassManager", "append")]),
    "PassManager.append no longer accepts max_iteration (also removed from replace in 1.0). Present at 0.23.1 (transpiler/passmanager.py:49-52); at 1.1.0 append(passes) only (passmanager.py:142).",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml@1.1.0", "qiskit/transpiler/passmanager.py@0.23.1:49"],
    "Pass the loop limit to the flow controller that owns the loop (explicit DoWhileController / ConditionalController, per the note). Exact replacement keyword was not verified in the sources read.",
    "The note removes max_iteration from append and replace but does not give a replacement argument; the DoWhileController signature was not checked, so the migration is not written out.")

add("var_keyword_removal",
    cobj("call", [tgt("qiskit.transpiler.PassManager", "append"), tgt("qiskit.transpiler.passmanager.PassManager", "append")]),
    "PassManager.append no longer takes **flow_controller_conditions: the keyword sugar pm.append(task, condition=..., do_while=...) was removed in 1.0. Present at 0.23.1 (transpiler/passmanager.py:49-53); append(passes) only at 1.1.0.",
    [NOTES + "1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml@1.1.0", NOTES + "0.45/add-passmanager-module-3ae30cff52cb83f1.yaml@1.1.0", "qiskit/transpiler/passmanager.py@0.23.1:49"],
    "Before: pm.append([t1, t2], condition=cond). After: pm.append(ConditionalController([t1, t2], condition=cond)). Nested flow controllers: pass them to the constructor, e.g. PassManager(ConditionalController(DoWhileController(p, do_while=f), condition=c)).")

add("method_removal",
    cobj("reference", [tgt("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")]),
    "get_vf2_call_limit (qiskit.transpiler.preset_passmanagers.common) was removed in 1.0 (deprecated 0.25). Present at 0.23.1 (common.py:504); absent at 1.1.0, which has get_vf2_limits (common.py:617).",
    [NOTES + "1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml@1.1.0", NOTES + "0.25/deprecate-get_vf2_call_limit-826e0f9212fb27b9.yaml@1.1.0", "qiskit/transpiler/preset_passmanagers/common.py@0.23.1:504"],
    "Before: get_vf2_call_limit(...). After: get_vf2_limits(...) (same module), as the note says. The argument mapping was not compared.",
    "The argument list of get_vf2_limits was not compared against get_vf2_call_limit, so only the function name mapping is confirmed.")

add("method_removal",
    cobj("reference", [tgt("qiskit.transpiler.CouplingMap", "subgraph")]),
    "CouplingMap.subgraph was removed (deprecated in 0.20; removed in 0.45). Present at 0.23.1 (transpiler/coupling.py:119); absent at 1.1.0, which has reduce(mapping, check_if_connected=True) (coupling.py:254).",
    [NOTES + "0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml@1.1.0", "qiskit/transpiler/coupling.py@0.23.1:119"],
    "Before: cmap.subgraph(nodelist). After: cmap.reduce(mapping) as the note says.",
    "subgraph took a node list; reduce takes a mapping. Whether every subgraph call maps onto reduce with the same semantics was not checked against the function bodies.")

add("method_removal",
    cobj("reference", [tgt("qiskit.qobj.converters.InstructionToQobjConverter", m) for m in ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot", "convert_parametric"]] + [tgt("qiskit.qobj.converters.QobjToInstructionConverter", m) for m in ["convert_acquire", "convert_set_phase", "convert_shift_phase", "convert_set_frequency", "convert_shift_frequency", "convert_delay", "bind_pulse", "convert_parametric", "convert_snapshot"]]),
    "The public convert_* and bind_pulse methods of InstructionToQobjConverter and QobjToInstructionConverter were removed in 1.0 and replaced by protected methods called from the class call. Present at 0.23.1 (qobj/converters/pulse_instruction.py); none of these names is defined in qiskit/qobj at 1.1.0.",
    [NOTES + "1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml@1.1.0", "qiskit/qobj/converters/pulse_instruction.py@0.23.1:96"],
    "Call the converter itself instead of its methods: before converter.convert_play(instr); after converter(instr). The note says the single entry point is calling the class like a function.")

add("class_removal",
    cobj("reference", [tgt("qiskit.qobj.Qobj")]),
    "The class qiskit.qobj.Qobj was removed in 0.45 (deprecated 0.33). Present at 0.23.1 (qobj/__init__.py:81); absent at 1.1.0.",
    [NOTES + "0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml@1.1.0", "qiskit/qobj/__init__.py@0.23.1:81"],
    "Use qiskit.qobj.QasmQobj or qiskit.qobj.PulseQobj instead (the note).")

add("class_removal",
    cobj("reference", [tgt("qiskit.pulse.library.ParametricPulse"), tgt("qiskit.pulse.library.parametric_pulses.ParametricPulse")]),
    "The class ParametricPulse (and its parametric subclasses) was removed in 1.0 (deprecated 0.39). Present at 0.23.1 (pulse/library/parametric_pulses.py:54, exported from pulse/library/__init__.py:115); the module is absent at 1.1.0.",
    [NOTES + "1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml@1.1.0", "qiskit/pulse/library/parametric_pulses.py@0.23.1:54"],
    "Use SymbolicPulse instead (the note says to check its documentation for details).",
    "The parametric subclasses removed with ParametricPulse are not enumerated in the source read; the replacement SymbolicPulse subclasses were not mapped one-to-one.")

add("class_removal",
    cobj("reference", [tgt("qiskit.pulse.Call"), tgt("qiskit.pulse.instructions.Call")]),
    "The Call instruction (pulse/instructions/call.py) was removed in 1.0 (deprecated 0.25). Present at 0.23.1 (exported from qiskit/pulse/__init__.py:129 and instructions/__init__.py:63); absent at 1.1.0.",
    [NOTES + "1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml@1.1.0", NOTES + "0.25/deprecate-pulse-Call-instruction-538802d8fad7e257.yaml@1.1.0", "qiskit/pulse/instructions/call.py@0.23.1:23"],
    "Use the builder function: from qiskit import pulse; with pulse.build(backend) as s: pulse.call(schedule) (builder call exists at 1.1.0, pulse/builder.py:1706).")

add("null",
    cobj("import", [tgt("qiskit.pulse.library.discrete")]),
    "The discrete pulse library module qiskit.pulse.library.discrete was removed in 1.0 (deprecated 0.46). Present at 0.23.1 (pulse/library/discrete.py); absent at 1.1.0.",
    [NOTES + "1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml@1.1.0", "qiskit/pulse/library/discrete.py@0.23.1"],
    "Use the SymbolicPulse counterparts (the note says each removed pulse has one; consult the 0.46 notes).",
    "The per-pulse SymbolicPulse replacement names were not mapped from the 0.46 notes, which are not in the library clone's 0.23.1..1.1.0 range; the discrete pulse list is not enumerated.")

add("method_removal",
    cobj("reference", [tgt("qiskit.pulse.ScheduleBlock", "scoped_parameters"), tgt("qiskit.pulse.ScheduleBlock", "search_parameters"), tgt("qiskit.pulse.schedule.ScheduleBlock", "scoped_parameters"), tgt("qiskit.pulse.schedule.ScheduleBlock", "search_parameters")]),
    "ScheduleBlock.scoped_parameters and search_parameters were removed in 1.0. Present at 0.23.1 (pulse/schedule.py:1228, 1636, both in class ScheduleBlock); absent at 1.1.0.",
    [NOTES + "1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml@1.1.0", "qiskit/pulse/schedule.py@0.23.1:1228"],
    "Before: sched.scoped_parameters() / sched.search_parameters(regex). After: sched.parameters for the set of parameters; to tell subroutines apart, iterate sched.references and compare with each subroutine's parameters (the note).")

add("method_removal",
    cobj("reference", [tgt("qiskit.pulse.builder." + n) for n in ["cx", "u1", "u2", "u3", "x", "call_gate", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]]),
    "The pulse builder gate and settings functions were removed in 1.0 (deprecated 0.46): cx, u1, u2, u3, x, call_gate, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings. Present at 0.23.1 (pulse/builder.py:1500, 1532, 2531-2690); absent from the builder at 1.1.0.",
    [NOTES + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml@1.1.0", "qiskit/pulse/builder.py@0.23.1:2584"],
    "Build schedules from pulse primitives in a pulse context, not from circuits or gates. Schedules for calibrated gates come from backend.defaults().instruction_schedule_map.get('x', (0,)) (BackendV1) or backend.target['x'][(0,)].calibration (BackendV2), and are inserted with pulse.call(sched) inside a pulse.build(backend) context (the note's examples).",
    "The note gives the schedule-retrieval and call replacements; a replacement for each gate-level builder function (cx, u1, u2, u3, x) is not spelled out, so these call sites need manual pulse-level construction.")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.pulse.builder.build")]),
    "pulse.builder.build no longer accepts default_transpiler_settings and default_circuit_scheduler_settings (removed in 1.0 with the legacy pulse-builder commands). Present at 0.23.1 (pulse/builder.py:559); absent at 1.1.0 build signature (builder.py:777).",
    [NOTES + "1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml@1.1.0", "qiskit/pulse/builder.py@0.23.1:559"],
    "Drop default_transpiler_settings / default_circuit_scheduler_settings from build(...) calls (the note says they are similarly removed).")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.visualization.plot_state_hinton"), tgt("qiskit.visualization.plot_state_city"), tgt("qiskit.visualization.plot_state_paulivec"), tgt("qiskit.visualization.plot_state_qsphere"), tgt("qiskit.visualization.plot_bloch_multivector"), tgt("qiskit.visualization.state_visualization.plot_state_hinton"), tgt("qiskit.visualization.state_visualization.plot_state_city"), tgt("qiskit.visualization.state_visualization.plot_state_paulivec"), tgt("qiskit.visualization.state_visualization.plot_state_qsphere"), tgt("qiskit.visualization.state_visualization.plot_bloch_multivector")], {"keywords": ["rho"]}),
    "The keyword-only rho argument of plot_state_hinton, plot_state_city, plot_state_paulivec, plot_state_qsphere and plot_bloch_multivector was removed in 1.0 (rho deprecated in favour of state in 0.23). In each function at 0.23.1 rho is keyword-only (state_visualization.py:40-41, 255-256, 343-352, 600-601, 772-780); none of the five has it at 1.1.0.",
    [NOTES + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml@1.1.0", "qiskit/visualization/state_visualization.py@0.23.1:38"],
    "Before: plot_state_hinton(rho=dm). After: plot_state_hinton(state=dm), the replacement argument the note names.")

add("method_removal",
    cobj("reference", [tgt("qiskit.visualization.state_visualization.num_to_latex_ket"), tgt("qiskit.visualization.state_visualization.numbers_to_latex_terms")]),
    "The public helpers num_to_latex_ket and numbers_to_latex_terms (state_visualization.py:1271, 1294 at 0.23.1) were removed; only underscore-prefixed versions remain at 1.1.0. The note states they were removed in 0.40, but the 0.23.1 source defines them, so the removal falls in this range.",
    [NOTES + "1.0/fix_11143-d32a262538873a9d.yaml@1.1.0", "qiskit/visualization/state_visualization.py@0.23.1:1271"],
    "Sympy's nsimplify and latex functions are the note's suggested alternatives for similar output.",
    "The note offers only a generic alternative (Sympy), not a one-to-one replacement, so the migration is not written out.")

add("alias_removal",
    cobj("import", [tgt("qiskit.visualization.qcstyle")]),
    "The module qiskit.visualization.qcstyle was removed in 1.0 (deprecated 0.39). Present at 0.23.1 (visualization/qcstyle.py); absent at 1.1.0 (the module moved to visualization.circuit.qcstyle).",
    [NOTES + "1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml@1.1.0", "qiskit/visualization/qcstyle.py@0.23.1"],
    "Use: from qiskit.visualization.circuit.qcstyle import ...")

add("class_removal",
    cobj("reference", [tgt("qiskit.visualization.pulse.qcstyle.SchedStyle"), tgt("qiskit.visualization.pulse.qcstyle.PulseStyle"), tgt("qiskit.visualization.pulse.matplotlib.EventsOutputChannels"), tgt("qiskit.visualization.pulse.matplotlib.WaveformDrawer"), tgt("qiskit.visualization.pulse.matplotlib.ScheduleDrawer")]),
    "The pulse visualization classes SchedStyle, PulseStyle, EventsOutputChannels, WaveformDrawer and ScheduleDrawer were removed in 1.0 (deprecated 0.40). Present at 0.23.1 (visualization/pulse/qcstyle.py:30, 173; pulse/matplotlib.py:50, 284, 384); no matching class at 1.1.0.",
    [NOTES + "1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml@1.1.0", "qiskit/visualization/pulse/qcstyle.py@0.23.1:30"],
    "Use the new interface: qiskit.visualization.pulse_drawer for pulse visualization (the note).")

# ---- quantum_info -------------------------------------------------------
add("alias_removal",
    cobj("import", [tgt("qiskit.quantum_info.operators.pauli")]),
    "The module path qiskit.quantum_info.operators.pauli is not importable in 1.1.0 (deprecated 0.21, removed 0.45 per the note). Present at 0.23.1 (quantum_info/operators/pauli.py); absent at 1.1.0.",
    [NOTES + "0.45/remove_8070-09b64e3a2aca1c2d.yaml@1.1.0", "qiskit/quantum_info/operators/pauli.py@0.23.1"],
    "Before: from qiskit.quantum_info.operators.pauli import Pauli. After: from qiskit.quantum_info import Pauli.")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.quantum_info.Pauli", "__init__"), tgt("qiskit.quantum_info.operators.Pauli", "__init__")]),
    "The Pauli constructor no longer accepts the arguments x and z (as separate arrays) or the keyword label, deprecated in 0.17 and removed in 0.45. Signature at 0.23.1: __init__(self, data=None, x=None, *, z=None, label=None) (pauli.py:153); at 1.1.0: __init__(self, data=None) (pauli.py:162).",
    [NOTES + "0.45/remove_8070-09b64e3a2aca1c2d.yaml@1.1.0", "qiskit/quantum_info/operators/symplectic/pauli.py@0.23.1:153"],
    "Before: Pauli(z=z, x=x) or Pauli(x_array, z_array) or Pauli(label=s). After: Pauli((z, x)) with an optional phase, and Pauli('XYZ') with the label passed positionally (the note's examples).")

add("class_removal",
    cobj("reference", [tgt("qiskit.quantum_info.PauliTable"), tgt("qiskit.quantum_info.operators.PauliTable"), tgt("qiskit.quantum_info.StabilizerTable"), tgt("qiskit.quantum_info.operators.StabilizerTable")]),
    "The classes PauliTable and StabilizerTable were removed in 0.45 (deprecated 0.24; the note also says they were removed). Present at 0.23.1 (quantum_info/__init__.py:32-33, 126); not exported at 1.1.0.",
    [NOTES + "0.24/deprecate-pauli-table-fc6dcdb5eeb6e0c4.yaml@1.1.0", NOTES + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml@1.1.0", "qiskit/quantum_info/__init__.py@0.23.1:32"],
    "Use PauliList in place of PauliTable and StabilizerTable (the note). For Clifford tables, use Clifford.tableau instead of Clifford.table.")

add("method_removal",
    cobj("reference", [tgt("qiskit.quantum_info.random_pauli_table"), tgt("qiskit.quantum_info.random_stabilizer_table")]),
    "random_pauli_table (removed 0.45) and random_stabilizer_table (removed 0.45; deprecated 0.22) were removed. Present at 0.23.1 (quantum_info/operators/symplectic/random.py:83, 111); not exported at 1.1.0.",
    [NOTES + "0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml@1.1.0", NOTES + "0.22/deprecate-stabilizer-table-9efd08c7de1a5b4d.yaml@1.1.0", "qiskit/quantum_info/operators/symplectic/random.py@0.23.1:83"],
    "Use qiskit.quantum_info.random_pauli_list (exists at 1.1.0, quantum_info/operators/symplectic/random.py:56) instead.",
    "random_pauli_list takes its own arguments; they were not compared with the removed functions' signatures.")

add("method_removal",
    cobj("reference", [tgt("qiskit.quantum_info.decompose_clifford"), tgt("qiskit.quantum_info.synthesis.clifford_decompose.decompose_clifford"), tgt("qiskit.quantum_info.synthesis.cnotdihedral_decompose.decompose_cnotdihedral")]),
    "decompose_clifford and decompose_cnotdihedral were removed in 1.0 (deprecated 0.40). Present at 0.23.1 (quantum_info/synthesis/clifford_decompose.py:24, cnotdihedral_decompose.py:23, exported from quantum_info/__init__.py:121); none at 1.1.0.",
    [NOTES + "1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml@1.1.0", NOTES + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml@1.1.0", "qiskit/quantum_info/synthesis/clifford_decompose.py@0.23.1:24"],
    "decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full (both exist at 1.1.0 under qiskit/synthesis).")

add("alias_removal",
    cobj("reference", [tgt("qiskit.quantum_info.OneQubitEulerDecomposer"), tgt("qiskit.quantum_info.TwoQubitBasisDecomposer"), tgt("qiskit.quantum_info.XXDecomposer"), tgt("qiskit.quantum_info.two_qubit_cnot_decompose"), tgt("qiskit.quantum_info.synthesis")]),
    "The synthesis classes and functions re-exported by qiskit.quantum_info (OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose) and the module qiskit.quantum_info.synthesis were removed in 1.0. Exported at 0.23.1 (quantum_info/__init__.py:117-122, 158-163); absent at 1.1.0.",
    [NOTES + "1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml@1.1.0", "qiskit/quantum_info/__init__.py@0.23.1:117"],
    "Import from qiskit.synthesis: OneQubitEulerDecomposer and TwoQubitBasisDecomposer (qiskit.synthesis.one_qubit / qiskit.synthesis.two_qubits), XXDecomposer and two_qubit_cnot_decompose (qiskit.synthesis.two_qubits). The note gives these package names.")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.quantum_info.pauli_basis"), tgt("qiskit.quantum_info.operators.pauli_basis")]),
    "pauli_basis no longer accepts pauli_list (the PauliTable-returning mode was removed in 0.22). At 0.23.1: pauli_basis(num_qubits, weight=False, pauli_list=None) (quantum_info/operators/symplectic/pauli_utils.py:20); at 1.1.0: pauli_basis(num_qubits, weight=False) (pauli_utils.py:21), always a PauliList.",
    [NOTES + "0.22/remove-deprecated-methods-in-pauli-c874d463ba1f7a0e.yaml@1.1.0", NOTES + "0.23/fix-pauli-basis-dep-27c0a4506ad38d2c.yaml@1.1.0", "qiskit/quantum_info/operators/symplectic/pauli_utils.py@0.23.1:20"],
    "Drop the pauli_list argument: pauli_basis(n, pauli_list=True) -> pauli_basis(n). pauli_basis always returns a PauliList.")

# ---- transpiler passes and modules --------------------------------------
add("method_removal",
    cobj("reference", [tgt("qiskit.transpiler.synthesis.graysynth"), tgt("qiskit.transpiler.synthesis.cnot_synth"), tgt("qiskit.transpiler.synthesis")]),
    "The module qiskit.transpiler.synthesis was removed in 1.0 (deprecated 0.46): graysynth was renamed to synth_cnot_phase_aam and cnot_synth to synth_cnot_count_full_pmh; the aqc module moved to qiskit.synthesis.unitary.aqc. Present at 0.23.1 (transpiler/synthesis/); absent at 1.1.0.",
    [NOTES + "1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml@1.1.0", "qiskit/transpiler/synthesis@0.23.1"],
    "graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (the AQCSynthesisPlugin class moved to qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin).")

add("null",
    cobj("import", [tgt("qiskit.qasm.qasmparser"), tgt("qiskit.qasm.qasmlexer"), tgt("qiskit.qasm.qasm"), tgt("qiskit.qasm.pygments"), tgt("qiskit.qasm.node"), tgt("qiskit.qasm.exceptions")]),
    "The legacy OpenQASM 2 parser modules under qiskit.qasm (qasmparser, qasmlexer, qasm.py, node, pygments, exceptions) were removed in 1.0 (deprecated 0.46). At 0.23.1 the package holds these modules; at 1.1.0 qiskit/qasm contains only libs/.",
    [NOTES + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml@1.1.0", "qiskit/qasm/qasmparser.py@0.23.1"],
    "Use the OpenQASM 2 importer: QuantumCircuit.from_qasm_str / from_qasm_file, or qiskit.qasm2.load / qiskit.qasm2.loads (the note; the Rust-based parser).")

add("method_removal",
    cobj("reference", [tgt("qiskit.converters.ast_to_dag")]),
    "qiskit.converters.ast_to_dag was removed in 1.0 (deprecated 0.46) together with the legacy OpenQASM 2 parser it consumed. Present at 0.23.1 (converters/ast_to_dag.py); absent at 1.1.0.",
    [NOTES + "1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml@1.1.0", "qiskit/converters/ast_to_dag.py@0.23.1"],
    "Before: circuit_to_dag-less chain through ast_to_dag. After: qc = QuantumCircuit.from_qasm_str(text); dag = circuit_to_dag(qc).")

add("alias_removal",
    cobj("import", [tgt("qiskit.test.mock"), tgt("qiskit.test")]),
    "The import path qiskit.test.mock (a redirect to qiskit.providers.fake_provider) was removed in 1.0, and the qiskit.test module is no longer public. Present at 0.23.1 (qiskit/test/); absent at 1.1.0.",
    [NOTES + "1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml@1.1.0", NOTES + "1.0/remove-ibmq-4bb57a04991da9af.yaml@1.1.0"],
    "Before: from qiskit.test.mock import FakeBackend5QV2. After: from qiskit.providers.fake_provider import ... (the note's path); FakeBackend5QV2 -> GenericBackendV2(num_qubits=5) (see the fake-provider BC).",
    "qiskit.test had no public replacement (the note says it was never public); non-mock uses need the caller's own test harness.")

add("alias_removal",
    cobj("import", [tgt("qiskit.tools")]),
    "The qiskit.tools package was removed in 1.0 (deprecated 0.46): tools.visualization (a redirect to qiskit.visualization), tools.parallel_map (now qiskit.utils.parallel_map), tools.events/progressbar, tools.jupyter widgets and magics, tools.monitor. Present at 0.23.1; absent at 1.1.0.",
    [NOTES + "1.0/remove-tools-2d13fc5ec1f45336.yaml@1.1.0", NOTES + "1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml@1.1.0", "qiskit/tools/parallel.py@0.23.1"],
    "Before: from qiskit.tools import parallel_map. After: from qiskit.utils import parallel_map (exported at 1.1.0, qiskit/utils/__init__.py:73). tools.visualization -> qiskit.visualization. Jupyter and monitor tools: qiskit_ibm_provider.jupyter (the note).",
    "The Jupyter widgets, monitor and events modules have no in-tree replacement in 1.1.0; the note points to qiskit_ibm_provider.jupyter only.")

add("alias_removal",
    cobj("import", [tgt("qiskit.util")]),
    "The module qiskit.util (a redirect to qiskit.utils) was removed in 1.0 after deprecation in 0.17. Present at 0.23.1 (qiskit/util.py); absent at 1.1.0.",
    [NOTES + "0.25/remove-util-3cd9eae2efc95176.yaml@1.1.0", "qiskit/util.py@0.23.1"],
    "Use qiskit.utils instead of qiskit.util (the note).")

add("alias_removal",
    cobj("import", [tgt("qiskit.circuit.qpy_serialization")]),
    "The module qiskit.circuit.qpy_serialization was removed in 1.0 (deprecated 0.40). Present at 0.23.1 (circuit/qpy_serialization.py); absent at 1.1.0.",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.1.0", "qiskit/circuit/qpy_serialization.py@0.23.1"],
    "Use qiskit.qpy (the note): from qiskit import qpy; qpy.dump / qpy.load.")

add("alias_removal",
    cobj("import", [tgt("qiskit.scheduler.utils")]),
    "The module qiskit.scheduler.utils was removed in 0.45 (its functions moved in 0.20). Present at 0.23.1 (scheduler/utils.py); absent at 1.1.0.",
    [NOTES + "0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml@1.1.0", NOTES + "0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml@1.1.0", "qiskit/scheduler/utils.py@0.23.1"],
    "format_meas_map -> qiskit.pulse.utils.format_meas_map (exists at 1.1.0, pulse/utils.py:24); measure -> qiskit.pulse.macros.measure (macros.py:29); measure_all -> qiskit.pulse.macros.measure_all (macros.py:209).")

add("alias_removal",
    cobj("import", [tgt("qiskit.transpiler.passes.scheduling.rzx_templates")]),
    "The import path qiskit.transpiler.passes.scheduling.rzx_templates was removed in 1.0. Present at 0.23.1 (transpiler/passes/scheduling/rzx_templates.py); the function now lives at qiskit/transpiler/passes/calibration/rzx_templates.py and is exported from qiskit.transpiler.passes (passes/__init__.py:273 at 1.1.0).",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.1.0", "qiskit/transpiler/passes/scheduling/rzx_templates.py@0.23.1"],
    "Before: from qiskit.transpiler.passes.scheduling.rzx_templates import rzx_templates. After: from qiskit.transpiler.passes import rzx_templates.")

add("class_removal",
    cobj("reference", [tgt("qiskit.transpiler.passes.Unroller"), tgt("qiskit.transpiler.passes.basis.unroller.Unroller")]),
    "The Unroller transpiler pass was removed in 1.0 (deprecated 0.45). Present at 0.23.1 (transpiler/passes/basis/unroller.py); absent at 1.1.0. The translation_method='unroller' plugin was also deprecated in 0.45.",
    [NOTES + "1.0/remove-deprecated-unroller-4693330708c681e0.yaml@1.1.0", NOTES + "0.45/deprecate-unroller-2081d35d6d83e7e9.yaml@1.1.0", "qiskit/transpiler/passes/basis/unroller.py@0.23.1"],
    "Before: PassManager([Unroller(basis_gates)]). After: PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) with std_eqlib = StandardEquivalenceLibrary (qiskit/circuit/library/standard_gates/equivalence_library.py). Both classes take an equivalence library at 1.1.0 (basis_translator.py:105, unroll_custom_definitions.py:25).",
    "The translation_method='unroller' string value is not a class reference and is not located by a pattern.")

add("class_removal",
    cobj("reference", [tgt("qiskit.transpiler.passes.CXDirection"), tgt("qiskit.transpiler.passes.CheckCXDirection"), tgt("qiskit.transpiler.passes.utils.cx_direction.CXDirection")]),
    "The passes CXDirection and CheckCXDirection were removed in 0.45 (deprecated 0.37). Present at 0.23.1 (transpiler/passes/utils/cx_direction.py; exported from passes/__init__.py:177-179); absent at 1.1.0.",
    [NOTES + "0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml@1.1.0", "qiskit/transpiler/passes/utils/cx_direction.py@0.23.1:22"],
    "Before: CXDirection(coupling_map). After: GateDirection(coupling_map) (the note's replacement; the constructor takes coupling_map first, gate_direction.py:76). CheckCXDirection -> CheckGateDirection (exists at 1.1.0).")

add("class_removal",
    cobj("reference", [tgt("qiskit.transpiler.passes.LinearFunctionsSynthesis")]),
    "The LinearFunctionsSynthesis pass was removed in 1.0 (deprecated 0.40). Present at 0.23.1 (exported from transpiler/passes/__init__.py:145, 262); absent at 1.1.0.",
    [NOTES + "1.0/rollup-removals-ce8326ea90c0ad99.yaml@1.1.0", "qiskit/transpiler/passes/__init__.py@0.23.1:262"],
    "Use HighLevelSynthesis (the note says it was a thin wrapper around it).",
    "The constructor and run arguments of HighLevelSynthesis were not compared with LinearFunctionsSynthesis; no code mapping is given.")

add("class_removal",
    cobj("reference", [tgt("qiskit.transpiler.passes.NoiseAdaptiveLayout"), tgt("qiskit.transpiler.passes.layout.noise_adaptive_layout.NoiseAdaptiveLayout")]),
    "The NoiseAdaptiveLayout pass was removed in 1.0 (deprecated 0.46), together with the layout_method='noise_adaptive' plugin. Present at 0.23.1 (transpiler/passes/layout/noise_adaptive_layout.py); absent at 1.1.0.",
    [NOTES + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml@1.1.0", "qiskit/transpiler/passes/layout/noise_adaptive_layout.py@0.23.1"],
    "The note says VF2Layout and VF2PostLayout (both exist at 1.1.0) largely supersede it by setting a layout from backend noise characteristics.",
    "The note calls the replacement 'largely superseded', not a drop-in; no Before->After code is given. layout_method='noise_adaptive' string values are not located.")

add("class_removal",
    cobj("reference", [tgt("qiskit.transpiler.passes.CrosstalkAdaptiveSchedule"), tgt("qiskit.transpiler.passes.optimization.CrosstalkAdaptiveSchedule")]),
    "The CrosstalkAdaptiveSchedule pass was removed in 1.0 (deprecated 0.46). Present at 0.23.1 (exported from transpiler/passes/__init__.py:87); absent at 1.1.0.",
    [NOTES + "1.0/remove-old-noise-passes-7e157023a04f5f16.yaml@1.1.0", "qiskit/transpiler/passes/__init__.py@0.23.1:87"],
    "No replacement in 1.1.0. The note says the pass depended on custom BackendProperties fields that no backend sets; remove the usage or reimplement it.",
    "No upstream replacement exists in the sources checked; the note says the 0.46.x release still contains it.")

add("class_removal",
    cobj("reference", [tgt("qiskit.transpiler.passes.BIPMapping"), tgt("qiskit.transpiler.passes.routing.BIPMapping"), tgt("qiskit.transpiler.passes.routing.bip_mapping.BIPMapping")]),
    "The BIPMapping routing pass was removed in 0.45 (deprecated 0.43) and moved to the external qiskit-bip-mapper plugin. Present at 0.23.1 (transpiler/passes/routing/bip_mapping.py:31, exported from passes/__init__.py:212); absent at 1.1.0.",
    [NOTES + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml@1.1.0", NOTES + "0.24/deprecate-bip-mapping-f0025c4c724e1ec8.yaml@1.1.0", "qiskit/transpiler/passes/routing/bip_mapping.py@0.23.1:31"],
    "Install the qiskit-bip-mapper plugin (https://github.com/qiskit-community/qiskit-bip-mapper) and use it through transpile. The optional extra bip-mapper was also removed in 0.45.",
    "The plugin's transpile routing-method name and its arguments are not in the library clone and were not checked, so no code mapping is written.")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.transpiler.passes.RZXCalibrationBuilder", "__init__"), tgt("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho", "__init__"), tgt("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder", "__init__"), tgt("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilderNoEcho", "__init__")]),
    "The argument qubit_channel_mapping of RZXCalibrationBuilder and RZXCalibrationBuilderNoEcho was removed in 0.45 (deprecated 0.22: 'no longer used'). At 0.23.1 __init__(instruction_schedule_map=None, qubit_channel_mapping=None, verbose=True) (rzx_builder.py:64); at 1.1.0 __init__(instruction_schedule_map=None, verbose=True, target=None) (rzx_builder.py:68). The positional slot of verbose moved from 2 to 1.",
    [NOTES + "0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml@1.1.0", NOTES + "0.22/upgrade_rzx_builder_skip_direct_cx-d0beff9b2b86ab8d.yaml@1.1.0", "qiskit/transpiler/passes/calibration/rzx_builder.py@0.23.1:64"],
    "Before: RZXCalibrationBuilder(ism, qubit_channel_mapping=m). After: RZXCalibrationBuilder(ism). The argument had no effect since 0.22 (the note).",
    "A positional call that passed verbose as the third argument now passes it second, and would bind to verbose; the new target keyword is also added. Positional call sites need checking.")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.circuit.InstructionSet", "__init__"), tgt("qiskit.circuit.instructionset.InstructionSet", "__init__")]),
    "The deprecated positional argument circuit_cregs of InstructionSet.__init__ was removed in 0.25 (deprecated 0.19). At 0.23.1 __init__(self, circuit_cregs=None, *, resource_requester=None) (circuit/instructionset.py:95); at 1.1.0 __init__(self, *, resource_requester=None) (instructionset.py:33).",
    [NOTES + "0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml@1.1.0", "qiskit/circuit/instructionset.py@0.23.1:95"],
    "Pass a callable to resource_requester= in place of circuit_cregs (the note includes a complete example).")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.compiler.assemble")]),
    "The max_credits argument of assemble was removed in 0.24 (the credit system was no longer used). At 0.23.1 assemble(..., max_credits=None, ...) (compiler/assembler.py:56); at 1.1.0 it is gone (compiler/assembler.py:42).",
    [NOTES + "0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml@1.1.0", "qiskit/compiler/assembler.py@0.23.1:56"],
    "Drop max_credits=... from assemble(...) calls and from the Qobj configuration fields; the note says no alternative is necessary.",
    "The argument's position in the 0.23.1 signature was not compared, so only keyword use is covered here.")

add("default_value_change",
    cobj("call", [tgt("qiskit.providers.backend_compat.convert_to_target")], {"omits": [{"name": "add_delay", "position": 4}]}),
    "convert_to_target now defaults add_delay to True (it was False). Signature at 0.23.1: convert_to_target(configuration, properties=None, defaults=None, custom_name_mapping=None, add_delay=False) (backend_compat.py:33); at 1.1.0 add_delay=True (backend_compat.py:32). Release note: 1.0 Update_backend_model_up_conversion_logic.",
    [NOTES + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml@1.1.0", "qiskit/providers/backend_compat.py@0.23.1:33"],
    "To keep the old behaviour, pass add_delay=False explicitly: convert_to_target(conf, props, defs, add_delay=False).")

add("optional_param_addition",
    cobj("call", [tgt("qiskit.providers.backend_compat.convert_to_target")]),
    "convert_to_target gained filter_faulty (default True), so faulty qubits and gates are removed by default in 1.1.0. It is absent at 0.23.1 (backend_compat.py:33-40) and present at 1.1.0 (backend_compat.py:32-40). Release note: 1.0 Update_backend_model_up_conversion_logic.",
    [NOTES + "1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml@1.1.0", "qiskit/providers/backend_compat.py@1.1.0:32"],
    "To keep the 0.23 behaviour (faulty entries kept), pass filter_faulty=False explicitly.")

add("method_removal",
    cobj("reference", [tgt("qiskit.circuit.library.IntegerComparator", "num_ancilla_qubits"), tgt("qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator", "num_ancilla_qubits")]),
    "IntegerComparator.num_ancilla_qubits was removed in 1.0 (deprecated 0.23). Present at 0.23.1 (circuit/library/arithmetic/integer_comparator.py:104, with 'Use num_ancillas instead'); absent at 1.1.0 (IntegerComparator is a BlueprintCircuit, which inherits num_ancillas from QuantumCircuit at quantumcircuit.py:3404).",
    [NOTES + "1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml@1.1.0", "qiskit/circuit/library/arithmetic/integer_comparator.py@0.23.1:104"],
    "Before: cmp.num_ancilla_qubits. After: cmp.num_ancillas (the deprecation message in the 0.23.1 source names the same replacement).")

add("null",
    cobj("call", [tgt("qiskit.compiler.transpile")]),
    "transpile no longer broadcasts list arguments: passing a list for a non-circuit argument such as coupling_map, initial_layout or backend_properties is rejected. The list form for the circuits argument is still accepted. Deprecated in 0.23; removed in 0.25. At 0.23.1 the list handling is in compiler/transpiler.py (e.g. isinstance(value, list) at line 705).",
    [NOTES + "0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml@1.1.0", "qiskit/compiler/transpiler.py@0.23.1:705"],
    "Call transpile once per circuit with a single value of each argument, as the note's example shows: [transpile(qc, coupling_map=cm) for cm in cmaps].",
    "Only calls that pass a list for a non-circuit argument are affected; that is a value-level condition that no argFilter can express. Every transpile call site must be checked.")

add("null",
    cobj("call", [tgt("qiskit.dagcircuit.DAGCircuit", "apply_operation_back"), tgt("qiskit.dagcircuit.DAGCircuit", "apply_operation_front")]),
    "DAGCircuit.apply_operation_back and apply_operation_front no longer accept None for qargs or cargs (deprecated 0.45, removed 1.0). At 0.23.1 defaults are qargs=(), cargs=() (dagcircuit.py:568, 604).",
    [NOTES + "1.0/remove-dag-none-be220777dc246803.yaml@1.1.0", NOTES + "0.45/dag-deprecate-none-args-e6ef868148da275d.yaml@1.1.0", "qiskit/dagcircuit/dagcircuit.py@0.23.1:568"],
    "Pass () instead of None for qargs or cargs (the note).",
    "Only calls that pass None are affected; that is a value-level condition, so the locator cannot narrow it.")

# ---- primitives ----------------------------------------------------------
add("method_removal",
    cobj("reference", [tgt("qiskit.primitives.PrimitiveJob", "submit")]),
    "PrimitiveJob.submit was removed in 1.0 (deprecated 0.46). Present at 0.23.1 (primitives/primitive_job.py:39); absent at 1.1.0. Since 0.24 run() no longer blocks until results are ready.",
    [NOTES + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml@1.1.0", NOTES + "0.24/primitive-job-submit-a7633872e2ae3c7b.yaml@1.1.0", "qiskit/primitives/primitive_job.py@0.23.1:39"],
    "The note does not give a replacement call. Drop the submit() call if run() already submits the job; this is not stated explicitly in the sources.",
    "The note and source give no explicit migration for submit(); the adaptation is not confirmed.")

add("base_class_removal",
    cobj("subclass", [tgt("qiskit.primitives.PrimitiveJob")]),
    "PrimitiveJob no longer inherits from JobV1; it now inherits from the new abstract BasePrimitiveJob (added in 1.0). At 0.23.1: class PrimitiveJob(JobV1) (primitive_job.py:22); at 1.1.0: class PrimitiveJob(BasePrimitiveJob[...]) (primitive_job.py:25).",
    [NOTES + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml@1.1.0", "qiskit/primitives/primitive_job.py@0.23.1:22"],
    "Code that relies on JobV1 behaviour inherited by PrimitiveJob should use the methods of BasePrimitiveJob instead.",
    "The JobV1 methods that PrimitiveJob lost, and the BasePrimitiveJob methods that replaced them, are not enumerated in the sources read.")

add("optional_param_removal",
    cobj("call", [tgt("qiskit.primitives.BaseSampler", "__init__"), tgt("qiskit.primitives.Sampler", "__init__"), tgt("qiskit.primitives.BaseEstimator", "__init__"), tgt("qiskit.primitives.Estimator", "__init__")]),
    "The positional circuits, observables and parameters arguments of the Sampler and Estimator constructors were removed in 1.0 (deprecated 0.22), and options became keyword-only. At 0.23.1: Sampler.__init__(circuits=None, parameters=None, options=None) (primitives/sampler.py:55; base_sampler.py:104) and Estimator.__init__(circuits, observables, parameters, options) (estimator.py:56, base_estimator.py:112); at 1.1.0 both are __init__(self, *, options=None) (estimator.py:54, sampler.py:55, base_estimator.py:106, base_sampler.py:99).",
    [NOTES + "0.22/primitive-run-5d1afab3655330a6.yaml@1.1.0", NOTES + "1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml@1.1.0", "qiskit/primitives/estimator.py@0.23.1:56"],
    "Before: Estimator(circuits, observables, parameters). After: Estimator(options=...) and pass circuits and observables to run(): estimator.run(circuits, observables, parameter_values).result(). run() does not accept parameters; the caller resorts parameter values (the note).")

add("method_removal",
    cobj("reference", [tgt("qiskit.primitives.BaseSampler", "__call__"), tgt("qiskit.primitives.BaseEstimator", "__call__")]),
    "The __call__ methods of BaseSampler and BaseEstimator were removed in 1.0 (deprecated 0.22). At 0.23.1 they are base_sampler.py:285 and base_estimator.py:368; neither defines __call__ at 1.1.0. Note: an implicit call such as sampler(circuits) has no attribute reference for the pattern to match; see RequireInfo.",
    [NOTES + "0.22/primitive-run-5d1afab3655330a6.yaml@1.1.0", "qiskit/primitives/base/base_sampler.py@0.23.1:285"],
    "Before: sampler(circuits, parameter_values).result(). After: sampler.run(circuits, parameter_values).result() (the note's example).",
    "An implicit call through __call__ is not a named attribute, so the pattern can only match the explicit .__call__ form. The call sites must be found by review.")

# ---- providers ----------------------------------------------------------
add("class_removal",
    cobj("reference", [tgt("qiskit.providers.fake_provider." + n) for n in ["FakeProvider", "FakeProviderForBackendV2", "FakeProviderFactory", "FakeQasmSimulator", "FakeJob", "FakeQobj", "FakeBackendV2", "FakeBackend5QV2", "FakeBackendSimple", "FakeBackendV2LegacyQubitProps"]]),
    "The provider, job, Qobj and V2 fake-backend classes of qiskit.providers.fake_provider were removed in 1.0 (deprecated 0.46): FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeQasmSimulator, FakeJob, FakeQobj, FakeBackendV2, FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps. All are exported at 0.23.1 (fake_provider/__init__.py); none is at 1.1.0.",
    [NOTES + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml@1.1.0", "qiskit/providers/fake_provider/__init__.py@0.23.1:93"],
    "FakeProvider -> from qiskit_ibm_runtime.fake_provider import FakeProvider (the note's migration example). FakeBackend5QV2 -> GenericBackendV2(num_qubits=5) from qiskit.providers.fake_provider (the note says it generates different results). The others have no replacement in the note.",
    "The note gives replacements only for FakeProvider and FakeBackend5QV2; FakeQasmSimulator, FakeJob, FakeQobj, FakeBackendV2, FakeBackendSimple and FakeBackendV2LegacyQubitProps are not mapped. The replacement classes in qiskit_ibm_runtime were not checked.")

add("class_removal",
    cobj("reference", [tgt("qiskit.providers.fake_provider." + n) for n in sorted(open(SCRATCH / "fake_v1_removed.txt").read().split())]),
    "The version-1 fake backend classes (FakeAthens, FakeBelem, FakeBoeblingen, FakeGuadalupe, FakeMontreal, FakeSherbrooke, ... and their V2 variants) were removed from qiskit.providers.fake_provider in 1.0 (deprecated 0.46). Each of these classes is defined under qiskit/providers/fake_provider at 0.23.1 and none is defined there at 1.1.0; the generic Fake5QV1, Fake20QV1 and Fake*QPulseV1 classes are new in 1.1.0. The removed set is every Fake* class present at 0.23.1 and absent at 1.1.0, minus the classes covered by the BC for FakeProvider and the V2 fake-backend classes.",
    [NOTES + "1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml@1.1.0", "qiskit/providers/fake_provider/__init__.py@0.23.1:93"],
    "Use the classes from qiskit_ibm_runtime.fake_provider, as the note shows: from qiskit_ibm_runtime.fake_provider import FakeSherbrooke; backend = FakeSherbrooke().",
    "The note names the replacement package and import path, but the classes in qiskit_ibm_runtime were not checked for these names. Local Fake5QV1 / Fake20QV1 generic backends exist at 1.1.0, but they do not replace specific device backends.")

add("class_removal",
    cobj("reference", [tgt("qiskit.providers.fake_provider.utils.configurable_backend.ConfigurableFakeBackend")]),
    "ConfigurableFakeBackend was removed in 1.0 (the note states it was deprecated in 0.46). Present at 0.23.1 (fake_provider/utils/configurable_backend.py:34); absent at 1.1.0.",
    [NOTES + "1.0/remove-configfake-c009f3d28b4fa12b.yaml@1.1.0", "qiskit/providers/fake_provider/utils/configurable_backend.py@0.23.1:34"],
    "Use a suitable FakeBackend subclass (the note), or GenericBackendV2 from qiskit.providers.fake_provider for a generic configuration.",
    "The note gives no exact replacement for ConfigurableFakeBackend's configuration options.")

# ---- opflow, algorithms and QuantumInstance -----------------------------
add("null",
    cobj("import", [tgt("qiskit.opflow")]),
    "The module qiskit.opflow was removed in 1.0 (deprecated in Qiskit 0.44, per the 1.0 note). Present at 0.23.1 (qiskit/opflow); absent at 1.1.0.",
    [NOTES + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml@1.1.0", NOTES + "0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml@1.1.0", "qiskit/opflow@0.23.1"],
    "No code replacement in the note; it points to the Opflow migration guide (https://qisk.it/opflow_migration) for moving to primitives.",
    "The migration depends on what the client computes with opflow. The note gives only a guide link, so no Before->After code is written.")

add("null",
    cobj("import", [tgt("qiskit.algorithms")]),
    "The module qiskit.algorithms was removed in 1.0 (deprecated in Qiskit 0.44; the 0.25 notice moved it to the standalone qiskit-algorithms package). Its primitive-based algorithms are in qiskit_algorithms. The factorizers and linear_solvers modules (HHL, Shor) were removed earlier, in the 0.24 notes. Present at 0.23.1 (qiskit/algorithms); absent at 1.1.0.",
    [NOTES + "1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml@1.1.0", NOTES + "0.25/deprecate-algorithms-7149dee2da586549.yaml@1.1.0", NOTES + "0.24/remove-deprecated-factorizers-linear-solvers-4631870129749624.yaml@1.1.0", "qiskit/algorithms/__init__.py@0.23.1"],
    "Install qiskit-algorithms and rename the import: from qiskit.algorithms import X -> from qiskit_algorithms import X (the 0.25 note). Algorithms built on QuantumInstance or opflow are not in the new package; they need the primitives-based version.",
    "The classes and signatures of qiskit_algorithms were not compared with qiskit.algorithms, and the note gives no replacement for QuantumInstance- or opflow-based algorithms.")

add("class_removal",
    cobj("reference", [tgt("qiskit.utils.QuantumInstance"), tgt("qiskit.utils.quantum_instance.QuantumInstance")]),
    "The class QuantumInstance was removed in 1.0 (deprecated in Qiskit 0.44). Present at 0.23.1 (qiskit/utils/quantum_instance.py:126; exported from qiskit/utils/__init__.py:66); absent at 1.1.0.",
    [NOTES + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml@1.1.0", NOTES + "0.24/deprecate-opflow-qi-32f7e27884deea3f.yaml@1.1.0", "qiskit/utils/quantum_instance.py@0.23.1:126"],
    "Use the primitives instead (the note says their functionality is superseded by primitives); the QuantumInstance migration guide is https://qisk.it/qi_migration.",
    "QuantumInstance code needs a case-by-case move to primitives; the note gives the guide link only, so no Before->After is written.")

add("null",
    cobj("import", [tgt("qiskit.utils.run_circuits"), tgt("qiskit.utils.backend_utils"), tgt("qiskit.utils.measurement_error_mitigation")]),
    "The modules qiskit.utils.run_circuits, qiskit.utils.backend_utils and qiskit.utils.measurement_error_mitigation were removed in 1.0 (deprecated in Qiskit 0.44). Present at 0.23.1; absent at 1.1.0.",
    [NOTES + "1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml@1.1.0", "qiskit/utils/run_circuits.py@0.23.1", "qiskit/utils/backend_utils.py@0.23.1", "qiskit/utils/measurement_error_mitigation.py@0.23.1"],
    "Use the primitives, as for QuantumInstance (the note).",
    "The note gives only the migration guide link for these modules; no Before->After is written.")

add("null",
    cobj("import", [tgt("qiskit.utils.arithmetic"), tgt("qiskit.utils.circuit_utils"), tgt("qiskit.utils.entangler_map"), tgt("qiskit.utils.name_unnamed_args"), tgt("qiskit.utils.validation"), tgt("qiskit.utils.algorithm_globals")]),
    "The algorithm support utilities of qiskit.utils were removed in 1.0: arithmetic, circuit_utils, entangler_map and name_unnamed_args (used only by qiskit.algorithms and opflow), and validation and algorithm_globals (deprecated 0.45 when the algorithms moved out). Present at 0.23.1 (qiskit/utils/*.py); absent at 1.1.0; the utilities that moved are in qiskit_algorithms.utils.",
    [NOTES + "1.0/remove-algorithm-utils-707648b69af439dc.yaml@1.1.0", NOTES + "0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml@1.1.0", "qiskit/utils/validation.py@0.23.1", "qiskit/utils/algorithm_globals.py@0.23.1"],
    "from qiskit.utils import algorithm_globals / validation -> from qiskit_algorithms.utils import algorithm_globals / validation (the 0.45 note).",
    "The note says legacy functionality was not migrated to qiskit_algorithms. Whether arithmetic, circuit_utils, entangler_map or name_unnamed_args exist in qiskit_algorithms.utils was not checked.")

add("alias_removal",
    cobj("reference", [tgt("qiskit.circuit.Int1"), tgt("qiskit.circuit.Int2"), tgt("qiskit.circuit.classical_function")]),
    "Importing Int1, Int2 and classical_function from qiskit.circuit was disabled in 1.0 (the import was deprecated in 0.22, when tweedledum became optional). They are lazily exported at 0.23.1 (circuit/__init__.py:345-347); not exported at 1.1.0.",
    [NOTES + "1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml@1.1.0", NOTES + "0.22/begin-tweedledum-removal-25bb68fc72804f00.yaml@1.1.0", "qiskit/circuit/__init__.py@0.23.1:345"],
    "from qiskit.circuit import Int1, Int2, classical_function -> from qiskit.circuit.classicalfunction import Int1, Int2, classical_function. The classicalfunction submodule requires the tweedledum package (the note).")

# ---- environment -------------------------------------------------------
add("null",
    {"type": "environment"},
    "The distribution changed: at 0.23.1 the library is built from setup.py with name='qiskit-terra' (setup.py:56); at 1.1.0 pyproject.toml names the single distribution 'qiskit' (pyproject.toml:6). Clients that pin or import the qiskit-terra distribution, or read the qiskit-terra version, must move to qiskit.",
    [NOTES + "0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml@1.1.0", NOTES + "0.25/qiskit_version-956916f7b8d7bbb9.yaml@1.1.0", "setup.py@0.23.1:56", "pyproject.toml@1.1.0:6"],
    "Depend on qiskit==1.1.0 instead of qiskit-terra. The probe distribution for the new environment is qiskit.")

add("null",
    {"type": "environment"},
    "Python version floor: 1.1.0 requires Python >=3.8 (pyproject.toml requires-python). 0.23.1 declared python_requires >=3.7 (setup.py:85). Python 3.7 support was dropped in 0.25; Python 3.8 support is deprecated in 1.1 and will be removed in 1.3.",
    [NOTES + "0.25/drop-python3.7-8689e1fa349a49df.yaml@1.1.0", NOTES + "1.1/deprecate-3.8-a9db071fa3c85b1a.yaml@1.1.0", "pyproject.toml@1.1.0:8", "setup.py@0.23.1:85"],
    "Use Python 3.8 or newer in the new environment; plan for 3.9+ before Qiskit 1.3.")

add("null",
    {"type": "environment"},
    "Hard dependency floors at 1.1.0: symengine>=0.11 (now required on every platform, not only where wheels exist) and rustworkx>=0.14.0 (requirements.txt). Earlier releases had symengine optional with a sympy fallback, and rustworkx floor 0.13 at 0.25.",
    [NOTES + "1.0/platform-support-f7f693aaf5dec044.yaml@1.1.0", NOTES + "1.0/symengine_1-c907ed541eeb9a02.yaml@1.1.0", NOTES + "1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml@1.1.0", NOTES + "0.25/token-swapper-rustworkx-9e02c0ab67a59fe8.yaml@1.1.0", "requirements.txt@1.1.0"],
    "Install the new environment with its declared requirements; symengine and rustworkx are installed with qiskit.")

add("null",
    {"type": "environment"},
    "Platform and build toolchain: Windows 10 is the minimum for published binaries (1.1); 32-bit Linux and Windows downgraded to tier 3 on Python <3.10 (1.0); macOS wheels need 10.12 or newer (1.0); building from source needs Rust >= 1.70 (1.0). The 0.23 source built with an older Rust.",
    [NOTES + "1.1/prepare-1.1.0-732e167b70ab4d01.yaml@1.1.0", NOTES + "1.0/platform-support-f7f693aaf5dec044.yaml@1.1.0", NOTES + "1.0/bump-msrv-f1449061b057cac5.yaml@1.1.0"],
    "Use a supported platform or build from source with Rust >= 1.70.")

add("null",
    {"type": "environment"},
    "Optional extras removed at 1.1.0: 'bip-mapper' (cplex, docplex) and 'toqm' (qiskit-toqm). Both extras exist in 0.23.1 setup.py (lines 51-53, 89, 92); neither is declared in 1.1.0 pyproject.toml.",
    [NOTES + "0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml@1.1.0", NOTES + "0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml@1.1.0", "setup.py@0.23.1:89"],
    "Install the qiskit-bip-mapper or qiskit-toqm plugin package directly, as the notes say, if the client used those extras.")

out = SCRATCH / "bc_candidate_list.json"
out.write_text(json.dumps({"breaking_changes": bcs}, indent=2, ensure_ascii=False) + "\n")
print("wrote", len(bcs), "candidates to", out)
