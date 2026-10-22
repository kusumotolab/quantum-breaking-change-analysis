# Stage 1 (qiskit 1.2.0 -> 2.0.0): candidates not promoted to breaking changes

Source checks were made at tags 1.2.0 (7e2e835e) and 2.0.0 (88df8ee7). The 1.3 notes
(in range) were read from the 2.0.0 tree, since they are not in the 1.2.0 tree.

## Dropped after source verification (in bc_candidate_list.json, removed by refine.py)
- control_flow_op_nodes returns [] not None: the method is absent at 1.2.0, so a 1.2 client cannot call it.
- Bit / Register "can no longer be subclassed or instantiated": 2.0.0 still declares
  `#[pyclass(subclass)]` on both; the instantiation claim was not checked.
- QuantumVolume different output per seed (1.3): the RNG use changed, but the per-seed output change is not shown by the source.
- PadDelay / PadDynamicalDecoupling "error without target or durations": the new
  durations=None parameter is not breaking by itself; the error path was not located.
- Commutation/identity tolerance 1e-12 (2.0 cc-gate-fidelity): the old threshold was not located at 1.2.0.
- sympy / symengine "no longer a hard requirement": requirements.txt at 2.0.0 still declares sympy>=1.3.
- property_set reserved in BasePassManager.run: already a named parameter of run() at 1.2.0; the claimed change is not visible in the signature.

## Not breaking, or not an API change (no BC)
- QuantumCircuit.duration: deprecated, explicitly NOT removed in 2.0 (still defined in 2.0.0).
- CircuitInstruction tuple interface: deprecation extended, not removed.
- MCMT: deprecated (2.0), still present.
- default routing / translation stage named "default": an alias for sabre / translator in 2.0.0.
- DAGCircuit.substitute_node propagate_condition: deprecated, still accepted.
- generate_pre_op_passmanager: deprecated, still present.

## Behaviour or output changes without an API break (not recorded; review if wanted)
- PauliEvolutionGate / EvolvedOperatorAnsatz / PauliFeatureMap change the Y diagonalisation basis to sqrt(X) (1.3): output circuits change, no API change.
- HighLevelSynthesis synthesises annotated operations with fewer wrapper layers (2.0): output structure only.
- SolovayKitaev no longer raises on unsupported ops but leaves them unchanged (2.0): error-to-no-op.
- UnitaryGate stored in a circuit is no longer the same object (2.0): identity only.
- DAGNode identity across DAGCircuit method returns (1.3, dag-oxide): identity only.
- BackendSamplerV2 no longer clears circuit metadata before run (1.3): affects backend-side metadata only.
- Translation plugins must respect target directionality (2.0): plugin-author contract, not client code.
- BackendV2.run guidance to reject classical variables / Store (1.3): backend-implementer guidance.
- VF2PostLayout seed default in generate_routing_passmanager: included as BC 48 (signature default changed).

## Unverified mentions in notes (no BC; not checked in this pass)
- remove-deprecated-transpile-args: custom basis-gate specification now raises ValueError (1.3 deprecation of `basis`). The 2.0 transpile signature has basis_gates; the ValueError path was not checked.
- remove-backend-props-transpiler: backend_properties removed from generate_routing_passmanager and generate_translation_passmanager. Not checked; only transpile, generate_preset_pass_manager, PassManagerConfig, DenseLayout and Target.from_configuration were verified.
- DAGInNode / DAGOutNode constructors: the note says `dag` was removed from them too; only DAGOpNode's 1.2.0 signature was verified (dag is keyword-only). In/Out nodes are Rust-side.
- Environment items from release notes only (no source check): 32-bit platforms dropped (BC 50); Rust MSRV 1.79 (BC 52).
- `Target.from_configuration` as a member target: the locator may not treat a classmethod call as a member access. Check that pattern's matches at repair time.

## No migration guide exists in the tree
docs/ at 2.0.0 has no migration guide; docs/release_notes.rst is the index. Migration text in the BCs comes from release notes, the 2.0.0 docstrings, or the 1.2.0 deprecation messages, as cited per BC.
