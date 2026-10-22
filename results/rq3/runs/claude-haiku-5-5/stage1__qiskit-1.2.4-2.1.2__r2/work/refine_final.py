"""Refine bc_candidate_list.json into bc_final_list.json after source verification.

Each edit is keyed by a unique substring of BC_description, so the log says
exactly which candidate changed and why. Scratch helper; run with -I.
Usage: refine_final.py CANDIDATE FINAL
"""
import json
import sys

SRC, OUT = sys.argv[1:3]
doc = json.load(open(SRC))
bcs = doc["breaking_changes"]


def find(key):
    hits = [b for b in bcs if key in b["BC_description"]]
    if len(hits) != 1:
        raise SystemExit(f"key {key!r} matched {len(hits)} entries")
    return hits[0]


log = []


def edit(key, why, **fields):
    bc = find(key)
    for name, value in fields.items():
        bc[name] = value
    log.append(f"Id {bc['Id']}: {why}")


# Verified at 2.1.2 after the candidate was written -----------------------------
edit("Note says CircuitInstruction.params",
     "unconfirmed accessor: recorded as a non-locatable environment record, not a read pattern",
     bc_type=None,
     Changed_object={"type": "environment"},
     RequireInfoFlag=True,
     RequireInfo="The 2.0 note says CircuitInstruction.params no longer carries a UnitaryGate matrix. "
                 "The accessor was not located in crates/circuit/src/circuit_instruction.rs at 2.1.2, so the "
                 "change is not confirmed and no locator pattern is written.",
     Adaptation_method="Unconfirmed; if the claim holds, read the matrix via inst.operation.params or inst.matrix (per the note).")

edit("HalfAdderGate.definition",
     "verified: 2.1.2 adder.py:126 uses adder_ripple_r25; adder_qft_d00(num_state_qubits, kind='half') exists",
     BC_description="HalfAdderGate.definition now uses adder_ripple_r25 (no ancillas) instead of the QFT adder. "
                    "Source: qiskit/circuit/library/arithmetic/adders/adder.py:126 at 2.1.2 assigns "
                    "self.definition = adder_ripple_r25(...); qiskit/synthesis/arithmetic/adders/draper_qft_adder.py "
                    "defines adder_qft_d00(num_state_qubits, kind='half', annotated=False).",
     Adaptation_method="Before: HalfAdderGate(n).definition / After: adder_qft_d00(n) gives the 1.x definition (per the note; kind defaults to 'half').",
     RequireInfoFlag=False,
     RequireInfo="")

edit("excitation_preserving and ExcitationPreserving now build",
     "XXPlusYY use confirmed at 2.1.2; 1.2.4 construction not located in the same file",
     RequireInfoFlag=True,
     RequireInfo="XXPlusYYGate use is confirmed at 2.1.2 (qiskit/circuit/library/n_local/excitation_preserving.py:119, 274). "
                 "The 1.2.4 RXX/RYY construction was not found in that file, so the old gate list comes from the note only.")

edit("Release note says Bit and Register",
     "Bit/Register subclassing: note and source conflict; kept as an environment record",
     RequireInfoFlag=True,
     RequireInfo="Note and source disagree: crates/circuit/src/bit.rs at 2.1.2 declares "
                 "#[pyclass(subclass, ...)] on Bit (line 157) and the register classes (386, 643). Needs a runtime "
                 "check before any pattern is written.")

edit("BasicSimulator no longer simulates classical control flow",
     "not confirmed in source (no control-flow path located in basic_simulator.py): recorded as environment",
     bc_type=None,
     Changed_object={"type": "environment"},
     RequireInfoFlag=True,
     RequireInfo="Release note only. The 2.1.2 basic_simulator.py was not checked for how a control-flow circuit is handled, "
                 "so no locator pattern is written.",
     Adaptation_method="Unconfirmed; circuits with if-tests on BasicSimulator need checking at run time.")

edit("RemoveIdentityEquivalent's threshold",
     "contradicted by the 2.1.2 docstring (default 16*machine_eps); recorded as environment",
     bc_type=None,
     Changed_object={"type": "environment"},
     RequireInfoFlag=True,
     RequireInfo="The 2.0 note says the minimum identity threshold rose to 1e-12. At 2.1.2, "
                 "qiskit/transpiler/passes/optimization/remove_identity_equiv.py documents a default approximation of "
                 "16 * machine_eps and delegates to Rust. The 1.2.4 location of the pass was not found. Not reconciled.",
     Adaptation_method="Unreconciled; no code change proposed.")

edit("QuantumVolume generates different unitaries",
     "RNG line identical at both tags (default_rng(seed)); draw change not confirmed: recorded as environment",
     bc_type=None,
     Changed_object={"type": "environment"},
     RequireInfoFlag=True,
     RequireInfo="The note says circuits for a seed differ from the previous release (new RNG draw order). "
                 "quantum_volume.py uses np.random.default_rng(seed) at both 1.2.4 (line 82) and 2.1.2 (line 87); the "
                 "draw order was not compared, so no locator pattern is written.",
     Adaptation_method="Unconfirmed; the note suggests flatten=True in the old release plus QPY export.")

edit("Translation-stage plugins must now respect",
     "description corrected: built-in presets still add GateDirection at 2.1.2 (common.py:410)",
     BC_description="Custom translation-stage plugins must now produce output that respects the Target's gate directionality "
                    "themselves. The built-in preset pass managers still append GateDirection at 2.1.2 "
                    "(qiskit/transpiler/preset_passmanagers/common.py:410), so the change is in what a plugin must do.")

edit("BasePassManager.run reserves the keyword property_set",
     "verified: 2.1.2 passmanager.py run has a named property_set parameter (1.2.4 only **kwargs); target added",
     BC_description="BasePassManager.run takes property_set as a named parameter at 2.1.2 (qiskit/passmanager/passmanager.py) "
                    "(at 1.2.4 it was only **kwargs), so a property_set keyword is no longer forwarded to a subclass's "
                    "front-end conversion.",
     Changed_object={"type": "call",
                     "targets": [
                         {"fqn": "qiskit.passmanager.passmanager.BasePassManager", "member": "run", "uncertain": True},
                         {"fqn": "qiskit.transpiler.PassManager", "member": "run", "uncertain": True}],
                     "argFilters": {"keywords": ["property_set"]}},
     Adaptation_method="Before: pm.run(circuit, property_set=...) forwarded to a custom subclass / After: rename that keyword in the subclass (the 2.x run consumes property_set).")

edit("BlueprintCircuit.copy_empty_like now returns",
     "verified: copy_empty_like annotated QuantumCircuit; copy() still returns BlueprintCircuit (blueprintcircuit.py:301)",
     Adaptation_method="Before: empty = blueprint.copy_empty_like() and rely on BlueprintCircuit methods / After: use the returned QuantumCircuit; call blueprint.copy() where a BlueprintCircuit is needed (copy() returns BlueprintCircuit at 2.1.2).")

edit("transpile and generate_preset_pass_manager now warn",
     "UserWarning verified at 2.1.2 (generate_preset_pass_manager.py:211); ValueError branch not traced",
     RequireInfo="The UserWarning is at generate_preset_pass_manager.py:211 at 2.1.2. The ValueError branch for 3+ qubit gates "
                 "with a custom coupling_map was not traced, so that part is per the 2.0 note.")

edit("Custom (non-standard) gate names in basis_gates now raise ValueError",
     "verified: ValueError raised for non-standard basis_gates gates (generate_preset_pass_manager.py ~343-349 at 2.1.2)",
     RequireInfo="")

with open(OUT, "w") as fh:
    json.dump(doc, fh, indent=2)
    fh.write("\n")
print("\n".join(log))
print(f"wrote {len(bcs)} BCs to {OUT}")
