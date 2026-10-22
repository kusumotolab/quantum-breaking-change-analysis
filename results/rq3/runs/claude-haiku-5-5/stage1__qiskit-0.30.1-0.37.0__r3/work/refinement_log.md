# Stage 1 refinement log — qiskit 0.30.1 -> 0.37.0 (terra tags 0.18.3 -> 0.21.0)

Library clone checked read-only. Tags resolve to 3f89c853e (0.18.3) and 0f377f7a2 (0.21.0), matching the inputs.
The pip versions map to terra tags as given in the inputs; the metapackage pin itself was not checked.
No api_diff_dir was given, so every signature claim comes from `git show` / `git grep` at the two tags.
Outputs: bc_final_list.json (57 BCs), locator.json (340 patterns), locatorN.json (precision-reviewed), handoff.json (validate passed).

## Sources read
- 75 reno notes with `upgrade:` or `deprecations:` sections in releasenotes/notes/0.19, 0.20, 0.21.
- 612 commits in 0.18.3..0.21.0; breaking-marked subjects checked (`!`, remove/deprecat, BREAKING CHANGE).
- Each removal or signature claim checked at both tags (`git grep`, `git show`).

## Notes contradicted by source (recorded with the source evidence)
- 0.20 `PhaseEstimationResult.most_likely_phase` removed: **not removed** (phase_estimation_result.py L76 at 0.21). Only the Hamiltonian variant is removed (BC 16).
- 0.19 `Instruction.assign` removed: **already absent at 0.18.3**, so not a change in range. Only Channel and ParametricPulse `assign` are removed (BC 32).
- 0.19 `qiskit.util` "will be removed in 0.20": **restored** by commit 6d88dd055 and present at 0.21. Not a BC.
- 0.20 `MSGate` "removed from qiskit.circuit.library": only the standard_gates path is removed; the name is still exported (deprecated GMS-based class). BC 11, RequireInfo.
- 0.20 `PiecewiseLinearPauliRotations.num_ancilla_qubits` removed: the override is removed, but the FunctionalPauliRotations property is inherited at 0.21. Not a removal; only WeightedAdder is kept (BC 7).
- 0.20 `C3XGate` angle: removed as the first positional argument; at 0.18.3 `C3XGate(angle)` returned a C3SXGate (BC 9, RequireInfo).
- 0.21 note: csp extra named `csp-layout`; setup.py at 0.21 names it `csp-layout-pass` (BC 55, RequireInfo).
- 0.19 note on Operator `*`/`@`: "no longer supported"; source keeps `@` as dot and `*` as scalar multiply, so the change is silent (BC 23, environment record).
- 0.19 note on assign: Pulse and Waveform `assign_parameters` are removed too; the note names only ParametricPulse (BC 33).

## Dropped as not in range or not removed
- ParametrizedSchedule (0.20 note): absent already at 0.18.3.
- FakeMumbaiV2 rename (0.20 note): FakeMumbaiV2 absent at 0.18.3.
- PauliEvolutionGate name (0.20 note): class absent at 0.18.3.
- max_credits (0.20 deprecation): still a parameter at 0.21 (execute_function.py L52).
- MCMT label (0.19 deprecation): still a parameter at 0.21.
- qiskit.test.mock (0.21 deprecation): still present.
- AlignMeasures / ConstrainedReschedule changes (commit 859e3a14f): reverted; no break.
- Operation base class (commit 5e2d4852d): class added in range, not removed.
- Primitives broadcasting (commit 8105a80c8): Estimator/Sampler absent at 0.18.3.
- XXPlusYYGate definition (0.21 note): class added in range.
- Deprecation-only items: CouplingMap.subgraph, DAGCircuit.to_networkx, execute qobj_id/qobj_header, Pauli x/z/label init args, SparsePauliOp.table, SPSA.optimize, measurement-fitter paths, QuantumInstance mitigation classes, timeline_drawer unscheduled input, qpy.dump circuits= argument, AlignmentKind.to_dict.

## Considered and not recorded (no locatable name, or not a client-code break)
- `from qiskit import *` no longer imports submodules (0.19): would need a pattern matching every `from qiskit import X`; Stage 2 must review star imports.
- Qubit/Clbit `__slots__` (0.20): no attribute name to target.
- Gate params as np.ndarray removed (0.20): depends on argument types, not names.
- QuantumCircuit.data elements are CircuitInstruction; qubits/clbits are tuples (0.21): compatibility aliases remain; list mutation is not named.
- Instruction label type-checked (0.21); HoareOptimizer error type (0.20); circuit bit-argument resolver (0.20); `_append` no longer type-checks (0.20).
- Statevector.draw "ket" output (0.19); circuit drawers choose format from extension (0.19); Result attributes always set (0.21, no break).
- BasicAer shot limit removed (0.21): relaxation.
- QASM node `proc`/`nested_scope` kwargs (0.19) and pulse drawer legacy args (0.19): not verified in source; dropped rather than guessed.
- Warning-filter behaviour (0.19 remove-manual-warning-filters): visibility only.
- manylinux2014 (0.20): packaging.

## Precision pass (locatorN.json)
- 122 patterns had `?` in locator.json before the pass. 14 `?` removed, where the member name also exists on a class that survives at 0.21 and is commonly used (timeslots, ch_start_time, ch_stop_time, _children, most_likely_phase, to_spmatrix). The removed-class uses are still covered by traced patterns.
- 108 `?` kept: names that exist only on removed classes, or where receivers are commonly passed in unannotated (optimize x48, Pauli-only helpers, DAG-only names, VQE/VariationalAlgorithm getters). Expect false positives for `optimize` on other libraries' objects; they are low confidence and reviewed at repair time.
- Array length, order and changelogId unchanged (340 patterns).

## Locator limits to know at Stage 2
- The locator resolves subclass receivers only through the class named in the pattern; `self.m` inside a subclass is handled, but `obj.m` on a subclass instance is not. Subclasses that inherited a removed method were listed explicitly (Optimizer family, QAOA, Gate/Instruction, VariationalAlgorithm).
- Star imports and files the AST locator cannot read need the supplemental grep scan in Stage 2.

## Flagged for RequireInfo (19)
- 7 WeightedAdder.num_ancilla_qubits: num_ancillas replacement not found at 0.21.
- 9 C3XGate(angle): the power() replacement is not verified to give the same gate.
- 10 C3SXGate(angle): no documented replacement.
- 11 standard_gates MSGate: MSGate vs GMS choice.
- 13 qiskit.schemas / qiskit.validation: no code replacement (external schema repo).
- 14 qobj validate_qobj_against_schema: no code replacement.
- 15 to_dict(validate=...): no in-tree validation.
- 17 VQE sort_parameters_by_name: no replacement documented.
- 22 pauli_group(): no replacement documented.
- 23 Operator @ and * (environment; not locatable).
- 25 ScheduleComponent: no alternative class.
- 30 align_* transforms: per-call mapping not verified.
- 32 assign() on Channel/ParametricPulse: program-level pattern, per-call mapping client-specific.
- 33 assign_parameters() on pulse library objects: migration target is program-level, per-call mapping client-specific.
- 36 BaseBackend/BaseJob/BaseProvider: BackendV1 method sets not compared.
- 44 TimeUnitConversion: depends on whether the client relies on the pass.
- 46 StochasticSwap: output may change for the same seed; no restore path.
- 50 QPY version 5 (environment; not locatable).
- 55 csp extra name: note and setup.py disagree.
