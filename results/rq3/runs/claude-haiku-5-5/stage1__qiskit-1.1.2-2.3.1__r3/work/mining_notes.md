# Stage 1 mining notes: qiskit 1.1.2 -> 2.3.1

Inputs: package `qiskit`, upstream `Qiskit/qiskit`, import root `qiskit`.
Library clone: `../library`. Tags verified to peel to the given commits:
`1.1.2^{commit}` = a7e6f665, `2.3.1^{commit}` = 913f8911.

## Output

- `bc_candidate_list.json`, `bc_final_list.json`: 74 BCs (ids 0..73). 68 are locatable, 6 are environment records.
- `locator.json`: 241 patterns from `transform_targets.py` (validation boundary, exit 0).
- `locator1.json`: precision-reviewed copy (only `pattern` strings edited, 7 `?` marks removed).
- `handoff.json`: `handoff.py create` with `--old-commit`/`--new-commit`, then `handoff.py validate` **passed**.
- `scratch/`: `sigs.py` (AST signature dump at a tag), `build_bc.py` (BC table), `precision.py`.

## Evidence used

- Reno notes added between the tags: 481 files, 91 with `upgrade*`/`deprecations` sections (1.2, 1.3, 2.0, 2.1, 2.2, 2.3). The 1.4 notes sit under `releasenotes/notes/1.3/` in the 2.3.1 tree (no `1.4/` directory).
- Commit subjects scanned for break/remove/deprecate (1355 commits). Commit bodies scanned for `BREAKING CHANGE:` and `!:` subjects: **0 matches** in the range.
- No migration guide exists in the clone (`docs/migration_guides` absent).
- Source checked at both tags: AST signatures (`sigs.py`), `git grep` for definitions and exports, `requirements.txt` and `pyproject.toml`, the Rust `pyclass`/`#[new]` definitions in `crates/circuit`.
- **Not used:** no `api_diff_dir` was given, so no API-diff evidence. No `gh` PR or issue lookups were made. Those would help the 36 `RequireInfoFlag: true` entries.

## Dropped or corrected (note claim contradicted or not located)

| Claim | Finding |
|---|---|
| 2.0: `DAGCircuit.substitute_node(propagate_condition)` removed | **Contradicted.** 2.3.1 `crates/circuit/src/dag_circuit.rs:3321` still accepts it and warns it is deprecated and has no effect. Not a BC. |
| 2.0: `Bit` / `Register` cannot be subclassed | **Contradicted.** 2.3.1 `bit.rs:163` declares `#[pyclass(subclass, name = "Bit")]`. Only the direct-instantiation part is kept (BC 49). |
| 2.0: `BasicSimulator.run_experiment` removed | **Not confirmed.** No definition at 1.1.2, so nothing to remove in range. |
| 2.0: `DAGCircuit.control_flow_op_nodes` now always returns a list | **Not confirmed.** No definition in `qiskit/` or `crates/` at 1.1.2. |
| 2.0: translation stage no longer populates `pre_optimization` | **Not in source.** No `pre_optimization` attribute at 2.3.1 (`common.py:409` still appends `CheckGateDirection`). Dropped. |
| 1.3: Pauli-Y diagonalised with sqrt(X) | **Not located** in the evolution code at either tag. Dropped. |
| 2.0: `timeline_drawer` requires `target` | **Not checked** (2.3.1 exports `timeline.draw` as `timeline_drawer`). Dropped. |
| 2.1/2.2: `HalfAdderGate`, `ModularAdderGate` definitions "upgraded" | Classes **absent at 1.1.2**, so they are additions in range, not breaks. Dropped. |
| 2.0: `Target.target_to_backend_properties` (method) | At 1.1.2 it is a **module-level function** (`transpiler/target.py:1440`). BC 28 uses that fqn. |
| 2.1: SolovayKitaev defaults `depth=12`, `reps=5` | Source: `recursion_degree` 3 -> 5 (BC 43); `depth=12` is keyword-only. The note's names do not match the signature. |
| 2.0: `BooleanExpression` removed | The removed class was `qiskit.circuit.classicalfunction.BooleanExpression`. A **different** class with the same name exists at `qiskit.synthesis.boolean` in 2.3.1 (not a drop-in). Recorded in BC 15. |
| 2.0: PhaseOracle expression is string-only | 2.3.1 signature types it `str \| BooleanExpression` (new class). BC 40 is `RequireInfoFlag: true`. |
| 2.0: PadDelay / PadDynamicalDecoupling "will error" without target/durations | 2.3.1 `base_padding.py:80` returns `None` (no padding), not an error. BCs 41 and 42 are `RequireInfoFlag: true`. |
| 2.0: `Provider` etc. | Confirmed. Note the 2.0 note calls it `Provider` ABC; source confirmed removal. |

## Behaviour changes not recorded as BCs (no stable call site, or source not checked)

- Object-identity and mutation semantics (1.2 `DAGOpNode.op`, `CircuitInstruction.operation`; 1.3 DAG identity; 2.0 `UnitaryGate` params; 2.3 control-flow mutation and `name`/`metadata`). No stable call site, and `op` is too generic to locate.
- Output-only changes with no API change: 2.0 `CommutationChecker`/`RemoveIdentityEquivalent` tolerance; 2.0 HLS wrapping; 2.1 `synth_mcx_1_clean_b95` layers; 2.1 standard-gate definitions; 2.1 ParameterExpression numeric differences; 2.1 layout presets; 2.2 ConsolidateBlocks property key; 2.2 default transpile properties; 2.2 VF2PostLayout limits; 2.3 clib definition names set to None.
- Exception and return behaviour: 2.0 `SolovayKitaev` no longer raises on unsupported ops; 2.0 `LinearFunction` plugin returns None; 2.0 `circuit_to_instruction` error on control flow; 2.0 `transpile` `basis` raising ValueError (mentioned inside BC 30).
- Not Python API: C API changes (1.2 to 2.3); Rust MSRV (2.0, 2.2).
- Serialization: 2.1 Solovay-Kitaev basis file format changed (legacy still loads; new files need Qiskit >= 2.1 to read). Recorded here only.
- Deprecation-only notes with no removal in range (1.3 pulse deprecation, 1.4 ClassicalElement deprecation, 1.2 `QPY` deprecations): not breaks until removed. The removals appear as BCs.
- `move-wrap-angles-registry` (2.3): the old path still works. Not a break.
- 1.2 `use-target-in-generate-preset-pm`, 1.2 `annotated` default discussed in BC 50.

## Precision pass (`locator1.json`)

Kept `?` (receivers are often unannotated) on: `Gate#control`, `QuantumCircuit#control`, `Instruction#c_if`/`condition_bits`/`assemble`, `InstructionSet#c_if`, the BackendV2 channel accessors.

Removed `?` on: `XGate#control` ... `MCXGate#control` (BC 53, concrete classes that the resolver traces) and `Backend#configuration` (generic name; BC 27).

Member-target filters were used only where the note or source states the argument condition: `transpile`/`optimization_level` (old position 16), `generate_routing_passmanager`/`seed_transpiler` (5), `qpy.dump`/`version` (4) and `use_symengine` (3), `Gate.control` and `QuantumCircuit.control` `annotated` (3), `circuit_drawer` `idle_wires` (10), `QuantumCircuit.draw` `idle_wires` (9), `SolovayKitaev` `recursion_degree` (0). `qs_decomposition` has **no** filter: both defaults change together and an omits-AND would miss calls that omit only one.

## Open items for the reviewer

- 36 entries still carry `RequireInfoFlag: true`. The most important: BackendV1 port (BC 0), pulse removal (BCs 4-7, 26, 28, 67), `ClassicalFunction` replacement (BC 15), Primitive V1 (BC 20), `final_measurement_mapping` (BC 22), `Target.from_configuration` `inst_map` (BC 29), `Gate.control` behaviour (BC 52), the `qpy.dump` `use_symengine` default (BC 46).
- Environment records (BCs 68-73) are not locatable and have no targets, by design.
- Stage 2 needs `handoff.json` as validated; re-run `handoff.py create` if any artifact changes, since the hashes change.
