# qiskit 1.3.1 -> 2.5.2: Stage 1 review notes

Artifacts: `bc_candidate_list.json` (83 candidates), `bc_final_list.json` (77 BCs, Ids 0-76),
`locator.json` (434 patterns), `locator2.json` (precision-reviewed), `handoff.json`.
`handoff.py validate handoff.json` passes (bc_count 77, pattern_count 434).
Candidate-to-final Id mapping: `scratch/candidate_to_final.json`. The generator is `scratch/scripts/build_bc.py`.

## Evidence used
- Release notes for 2.0 to 2.5 (`releasenotes/notes/2.x/`): every `upgrade*` and `deprecations*`
  section was read. Notes were checked against the source, not taken on trust.
- Library clone, both tags: `git show` / `git grep` on the cited files. Signatures were diffed by AST
  (`scratch/sig-old.json`, `sig-new.json`).
- Released wheels `qiskit==1.3.1` and `qiskit==2.5.2`, installed in `scratch/venv-old` and `scratch/venv-new`.
  These are not part of the library clone. They were used to run the public API surface and client-style
  snippets. Entries marked "runtime" rest on them.
- `docs/migration_guides/` does not exist in this clone. No `api_diff_dir` was given.

## Refuted or out of range (not in the final list)
- Bit/Register cannot be subclassed (note add-bit-register-rust): REFUTED at runtime, subclassing still works in 2.5.2.
- DAGNode.sort_key removed (note remove-deprecated-sort-key): out of range, it does not exist at 1.3.1.
- transpile() with basis_gates and backend raises ValueError: REFUTED. 2.5.2 only warns (UserWarning).
- qpy.dump use_symengine default True -> False: no effect for QPY >= 13 (docstring at interface.py:143).
- QuantumCircuit.control annotated default False -> None: documented as no behaviour change.
- DAGCircuit.substitute_node propagate_condition: deprecated argument with no effect.

## Precision pass (locator2.json)
69 `?` removed, 71 kept. Removed on generic names, where the untraced-receiver match would flood
the review: control, assemble, configuration, run, assign_parameters, draw, cast, unit, duration, condition.
Kept on Qiskit-specific names or chained receivers: c_if (e.g. `qc.x(0).c_if(...)`), calibration
and channel methods on Target and BackendV2, save/load_basic_approximations, cbit/qbit/cls helpers, and the rest.
Only pattern strings changed; the array, order and changelogIds are as generated.

## Deliberately not recorded
- C API changes (qk_*, cbindgen, QkParam, QISKIT_VERSION_NUMERIC): not Python-visible.
- Deprecations without removal in range: QuantumCircuit.duration, PhaseOracle (2.2), MCMT, the 2.2
  deprecated circuit-library classes, CircuitInstruction tuple access, CommutationChecker cache arguments,
  generate_pre_op_passmanager, legacy SK format loading, the qs_decomposition argument deprecations.
- Behaviour with no locatable API form: standard-gate definitions (2.1, 2.2, 2.3 definition names),
  CommutationChecker/RemoveIdentityEquivalent thresholds (2.0), VF2 max_trials semantics (2.3), HLS output (2.0),
  ControlFlowOp block name/metadata (2.3), in-place mutation of UnitaryGate and ControlFlowOp (2.0, 2.3),
  ParameterExpression engine differences (2.1), property_set reserved kwarg (2.0), the pre_optimization stage (2.0),
  LinearFunction plugin no longer raising (2.0), SolovayKitaev skipping unsupported ops (2.0),
  control-flow circuit_to_instruction error change (2.0), default routing/translation "default" alias (2.0,
  same as sabre).
- Runtime-only finding with no locatable form: `qubit is qubit` identity no longer holds (True in 1.3.1, False
  in 2.5.2). Recorded here only.
- Environment items not recorded: Rust MSRV for source builds (1.79, then 1.85), macOS x86_64 moved to tier 2 (2.3).

## Entries that need more information (RequireInfoFlag true)
Ids 3-8, 10-12, 15, 17-19, 21-25, 27-30, 41-44, 46, 51, 68. Each one has its `RequireInfo` text.
In short: no official migration (pulse, Qobj, Qiskit-less mthree ports, BackendV1 and V1 fakes,
primitive V1 run() args, analysis-pass replacements for ASAP/ALAP, DynamicalDecoupling/AlignMeasures
constructor mapping, ProductFormula callable contract, Instruction.condition reads).

## Open items
- The gate-constructor `duration`/`unit` BCs (ids 13-14) cover 65 classes. Their patterns are constructor calls
  with a keyword filter, so they are narrow, but they will be noisy on untraced code. Stage 2 should review them.
- transpile/generate_preset_pass_manager removed arguments (id 33) match every transpile call, with no filter.
- Stage 2 should check the uncertain `read` patterns for CircuitInstruction.params (id 59), which match any traced
  `.params` read on a CircuitInstruction.
