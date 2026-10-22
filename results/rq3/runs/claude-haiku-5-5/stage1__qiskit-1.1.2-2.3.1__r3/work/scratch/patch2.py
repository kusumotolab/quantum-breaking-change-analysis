path = "build_bc.py"
src = open(path, encoding="utf-8").read()
reps = [
 # F: ExcitationPreserving evidence
 ('"ExcitationPreserving (and excitation_preserving) now use one XXPlusYYGate where they used RXXGate followed by RYYGate (2.1). "\n    "Confirmed in the library at 2.3.1 (circuit/library/n_local/excitation_preserving.py:142, :26)."',
  '"ExcitationPreserving (and excitation_preserving) now use one XXPlusYYGate where they used RXXGate followed by RYYGate (2.1). "\n    "Confirmed: 2.3.1 n_local/excitation_preserving.py uses XXPlusYYGate; the 1.1.2 docstring circuit diagrams show RXX then RYY."'),
 # G: BlueprintCircuit evidence
 ('"Confirmed: 1.1.2 blueprintcircuit.py:203 vs 2.3.1 :281 (the method still exists; its return type changes per the note)."',
  '"Confirmed: 2.3.1 blueprintcircuit.py:281 builds `cpy = QuantumCircuit(...)` and returns it; 1.1.2 counterpart at :203 returns a BlueprintCircuit."'),
 # H: measure_active evidence
 ('"an OpenQASM reserved word. Confirmed as a behaviour change in the code path of the method at 2.3.1."',
  '"an OpenQASM reserved word. Confirmed: 1.1.2 quantumcircuit.py:3831 creates the register as \'measure\'; 2.3.1 measure_active creates \'meas\'."'),
 # I: MCX evidence
 ('"(2.2): XGate, CXGate, CCXGate, C3XGate, C4XGate and MCXGate.",',
  '"(2.2): XGate, CXGate, CCXGate, C3XGate, C4XGate and MCXGate. The control overloads exist at 2.3.1 (standard_gates/x.py:99, :237, :396); the annotated-return path was not read.",'),
 # J: VF2 max_trials, downgrade
 ('"Before: `VF2Layout(max_trials=n)` as a runtime limiter. After: `VF2Layout(call_limit=n)`.",\n    False, ""))',
  '"Before: `VF2Layout(max_trials=n)` as a runtime limiter. After: `VF2Layout(call_limit=n)`.",\n    True, "The 2.3.1 docstring (vf2_layout.py:103) still says max_trials counts complete layouts; the note\'s counting change is not confirmed in source."))'),
 # K: LieTrotter wrap, downgrade
 ('"Before: `circuit.decompose()` once to reach the Pauli evolutions. After: decompose one level less, or pass `wrap=True`.",\n    False, ""))',
  '"Before: `circuit.decompose()` once to reach the Pauli evolutions. After: decompose one level less, or pass `wrap=True`.",\n    True, "2.3.1 has wrap=False in the signature (product_formula.py:45); the 1.1.2 always-wrapped behaviour comes from the note and was not compared in source."))'),
 # L: translation plugin, downgrade
 ('"Before: a translation plugin returns a PassManager without directionality. After: append `GateDirection(coupling_map, target)`.",\n    False, ""))',
  '"Before: a translation plugin returns a PassManager without directionality. After: append `GateDirection(coupling_map, target)`.",\n    True, "2.3.1 common.py:409 still appends CheckGateDirection to pre_opt, so the claim that the preset pass managers no longer fix direction is not confirmed."))'),
 # N: BasicSimulator, state what was not confirmed
 ('"BasicSimulator no longer simulates classical control flow (2.0), because c_if/condition has been removed from the data model.",',
  '"BasicSimulator no longer simulates classical control flow (2.0), per the note. Not confirmed in source: no control-flow rejection was found under basic_provider/ at 2.3.1.",'),
]
for old, new in reps:
    n = src.count(old)
    assert n == 1, (n, old[:70])
    src = src.replace(old, new)
# M: add Instruction/Gate constructor BC before the DAGNode.sort_key block
anchor = 'B.append(bc(\n    "DAGNode.sort_key is removed in 2.0'
assert src.count(anchor) == 1
new_bc = '''B.append(bc(
    "Instruction.__init__ and Gate.__init__ lose their duration and unit arguments in 2.0 (deprecated 1.3). Confirmed: "
    "1.1.2 instruction.py:62 `(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None)` and gate.py:28 "
    "`(name, num_qubits, params, label=None, duration=None, unit='dt')`; 2.3.1 instruction.py:60 and gate.py:29 have neither.",
    [f"{REL}/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml@2.3.1"],
    "optional_param_removal", "call",
    [M("qiskit.circuit.Instruction", "__init__"), M("qiskit.circuit.Gate", "__init__")],
    "Before: `Gate.__init__(..., duration=d, unit='ns')` in a subclass. After: remove the arguments; set durations on the backend Target.",
    True, "Subclass constructors that forward duration/unit through super().__init__ are not traced by the locator; check them by hand."))

'''
src = src.replace(anchor, new_bc + anchor)
open(path, "w", encoding="utf-8").write(src)
print("ok")
