# Stage 1 evidence log: qiskit 1.3.1 -> 2.5.2

Library clone: `../library` (tags `1.3.1` = b7b26e000, `2.5.2` = c1c01ada3, both verified as commits).
No client was consulted (library-only stage). No API diff was supplied, so every signature claim
comes from `git show <tag>:<path>` / `git grep` at both tags.

## Sources read
- Reno notes added in range: 102 notes carry `upgrade*`, `deprecations*` or `critical*` sections.
  Extracted by `scratch/extract_notes.py` from each note's adding commit (some notes were moved
  root -> `2.x/` later, so the tree listing alone is incomplete). Output: `scratch/notes_sections.txt`.
  No 0.x/1.x notes were added after the 1.3.1 tag.
- The clone has no `docs/migration_guides/`; no migration guide was available.
- Removal-scheduled deprecations at 1.3.1 (`removal_timeline="in ... 2.0"`, about 95 sites) were
  cross-checked against the notes; the list of removed names is in the BCs.

## Included: 58 BCs (see `bc_final_list.json`)
Grouped: removed packages and classes (pulse, qobj, providers.models, BackendV1, Provider ABCs, V1
primitives, V1 fakes, result.mitigation, classicalfunction, several transpiler passes, DAGNode.sort_key);
removed keywords and positions in transpile / generate_preset_pass_manager / generate_routing_passmanager
/ InstructionProperties / GenericBackendV2 / PhaseOracle; changed defaults (generate_routing_passmanager
seed_transpiler, qs_decomposition opt_a1/opt_a2, SolovayKitaev recursion_degree, idle_wires);
behavioural changes with a source-confirmed signature or return change; environment items.

## Dropped or not included, with the reason
- **MCMT / MCMTVChain removal** (note `mcmt-remove-deprecations`, commit bac43128a): reverted by
  95c22e0ec ("Revert Follow through on MCMT deprecations"). Both classes are still defined and exported
  at 2.5.2 (deprecated since 1.4). Not a BC.
- **`propagate_condition` removal** (a 2.0 note in the transpiler block): the 2.5.2 Rust signature of
  `substitute_node_with_dag` still takes `propagate_condition`, documented as DEPRECATED. A later note
  says it was kept. Not a BC.
- **`QuantumCircuit.control` default `annotated` False -> None**: the note says it does not change circuits,
  and the deprecation note says `annotated=None` behaves as False. No effect; not a BC.
- **Timeline drawer "now requires target"**: at 2.5.2 `target: Target | None = None`. The requirement is
  not in the signature and no runtime raise was located. Not a BC.
- **PadDelay / PadDynamicalDecoupling "must give target or durations"**: signatures unchanged (both
  default None). The runtime check was not located. Mentioned only inside the DynamicalDecoupling BC.
- **transpile `basis_gates` ValueError for custom basis**: no matching raise found at 2.5.2. Not a BC.
- **Bit / Register not subclassable and not instantiable**: Rust-side; not confirmed. Not a BC.
- **SparsePauliOp.assign_parameters dtype -> complex**, **BasicSimulator no longer simulates classical
  control**, **SolovayKitaev serialization format (.npy -> bincode; save/load format)**, **CSPLayout seed**,
  **LitinskiTransformation representation**, **ControlFlowOp / UnitaryGate identity and params**,
  **standard gate definitions**, **ModularAdder/HalfAdder definitions**, **pass_manager property_set
  reserved**, **default routing/translation stage alias**: behaviour not checked at both tags. Not included.
- **deprecations-only notes** (deprecate-circuit-libraries, deprecate-library-circuits, followup_13150,
  remove_commutation_cache, extend-deprecation-*, deprecate-sk-legacy-format, deprecate-c-optimize,
  deprecation_15004 qs_decomposition args, deprecate-3.9): still present at 2.5.2 where checked
  (BlueprintCircuit, PhaseOracle, MCMT, SolovayKitaev) or left out as not breaking in range. Not BCs.
  deprecation_15004 (qs_decomposition decomposer args) was not verified at 2.5.2; it may deserve a check.
- **C API changes** (qk_*, QkParam, cbindgen usize, QISKIT_VERSION_NUMERIC): outside the Python scope.
- **Result positional args**: kept (verified: keyword-only `__init__`).

## Refinement decisions
- Module-level removals use `bc_type: null`. Removed classes or functions use the matching category.
  Changed_object.type follows the removal guidance (`reference`) or `read` for removed properties.
- argFilters are used only when the note or source states the condition: a keyword that was removed
  (`keywords`), a default that changed (`omits` with the position counted in the 1.3.1 signature).
- `default_value_change` for `generate_routing_passmanager.seed_transpiler` uses `omits` at position 5
  (1.3.1: routing_pass 0, target 1, coupling_map 2, vf2_call_limit 3, backend_properties 4, seed_transpiler 5).
- `SolovayKitaev.recursion_degree` default: `omits` at position 0.
- Notes whose replacement is stated in prose only (ASAP/ALAP/AlignMeasures/DynamicalDecoupling/
  ConvertConditionsToIfOps/PhaseOracle-to-Gate/mthree) keep `RequireInfoFlag: true`.

## Precision pass (`locator2.json`)
- 14 `?` patterns, all from `uncertain: true`: BackendV2 pulse-channel methods (instruction_schedule_map,
  drive_channel, measure_channel, acquire_channel, control_channel) and Target calibration methods
  (has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map).
- Decision: keep all 14. The names are specific to the pulse-era API, and clients usually reach the
  object through an untyped `backend.target` or a provider-returned backend, which the resolver cannot trace.
- No `?` was removed. The handoff validator only allows `?` removals, so `uncertain` decisions were made
  in the BC list and regenerated. `locator2.json` is `locator.json` unchanged.
- Subclass receivers are not covered by the base-class targets (Gate.duration/unit/c_if for XGate and other
  gates; DAGNode.sort_key for DAGOpNode; Gate.control overrides). Recorded in RequireInfo where it matters.

## Handoff
`handoff.py create` with `--old-commit b7b26e000cd4baf3dcd28ca2f4607404bf736e2b --new-commit c1c01ada399af13e495c27b9b22b4ff942bbad7e`,
then `handoff.py validate handoff.json` passed (bc_count 58, pattern_count 161).
