# Stage 1 notes: qiskit 1.2.0 -> 2.0.0 (library only)

Artifacts: `bc_candidate_list.json` (77 BCs), `bc_final_list.json` (same content after review), `locator.json` (356 patterns, compiled), `locator2.json` (precision-reviewed, 68 `?` remain), `handoff.json` (validated).

## Evidence used
- Release notes: `releasenotes/notes/{1.2,1.3,2.0}/` added in `1.2.0..2.0.0` (`added_notes.txt`, digest in `notes_digest.txt`).
- Commits: `git log 1.2.0..2.0.0` (removal/deprecation subjects reviewed; no commit carries a `BREAKING CHANGE:` footer or `!:` subject).
- Source: static AST surfaces of `qiskit/` at both tags (`api_surface.py`, `surf_*.json`, `check_api.py`), `git diff --name-status` for removed/renamed modules, `git grep` for Rust-backed names in `crates/`.
- Migration guide: https://quantum.cloud.ibm.com/docs/guides/qiskit-2.0 (used for c_if, duration, transpile argument and pulse replacements).

## Dropped or not emitted
- Release note `add-bit-register-rust`: "Bit and Register (and subclasses) can no longer be subclassed". **Contradicted by source**: `crates/circuit/src/bit.rs` at 2.0.0 declares `#[pyclass(subclass, name = "Bit" ...)]` (and the register class). Not emitted. The same note's "cannot instantiate Bit/Register directly" and "`is` identity no longer guaranteed" are not emitted: no locatable target.
- `Target.target_to_backend_properties`: named in the 1.x->2.0 note, but absent in the 1.2.0 source too, so no change to report.
- `BackendV2(pulse_channels=, calibrate_instructions=)`: named as deprecated in 1.3, absent from the 1.2.0 `BackendV2` source. Not emitted (the GenericBackendV2 args are emitted).
- `QuantumCircuit.duration/unit`, `DAGCircuit.duration`, `CircuitInstruction` tuple interface: deprecation extended, still present at 2.0.0 (source checked). Excluded.
- `MCMT` (deprecated, not removed), `generate_pre_op_passmanager` (deprecated, still present): excluded.
- `SolovayKitaev` (no longer raises on non-`to_matrix` ops), `RemoveIdentityEquivalent` tolerance 1e-12, commutation-checker tolerance: behaviour-only, not confirmed against source, not emitted.
- `LieTrotter` now derives from `SuzukiTrotter` at 2.0.0 (source): no break found for isinstance-style use; not emitted.
- `BaseEstimatorV1` now inherits `BasePrimitiveV1` (`base_primitive.py` renamed): covered in the deep-module-path BC, not a separate BC.

## Conflicts between notes and source (recorded, not silently resolved)
- `deprecate-StochasticSwap` (1.3) pass example: `SabreSwap(backend.target, "basic")`. The 2.0.0 signature is `SabreSwap(coupling_map, heuristic=..., seed=, fake_run=, trials=)`; the BC uses `coupling_map`.
- `DAGNode` `dag` argument removal: the 1.2.0 nodes are Rust-backed, so the AST surface cannot confirm the constructor signature; evidence is the release note and commit cc64dd72d. Marked in RequireInfo.
- `DAGNode.sort_key` and `DAGCircuit.calibrations`: confirmed absent from 2.0.0 Python and the `dag_circuit.rs` public surface.

## Choices made
- `bc_type` is `null` for behaviour changes with no signature-level default change (idle_wires auto, transpile optimization default, qubits_initially_zero, measure_active register name, control_flow_op_nodes return value, copy_empty_like, Result positional, QuantumVolume RNG, qpy version floor). The 16-category list does not name them.
- Keyword-removal BCs (inst_map, backend_properties, instruction_durations, timing_constraints, calibration, duration, unit, dag, synthesizer, pulse_channels, calibrate_instructions) use `keywords` filters. Positional uses of the removed slot are not matched; this is said in the BC text.
- `omits` filters use the 1.2.0 (client-side) positions: transpile `optimization_level`@16, `qpy.dump` `use_symengine`@3, `draw` `idle_wires`@9, `circuit_drawer` `idle_wires`@10, `generate_routing_passmanager` `seed_transpiler`@5.
- `?` (uncertain) only for library-specific member names (calibration APIs, `c_if`, `condition_bits`, `sort_key`, pulse channel methods, `run_experiment`, `copy_empty_like`, `control_flow_op_nodes`); removed for internal helpers and the generic `calibration`.
- Environment BCs (5): 64-bit only, Rust >= 1.79 for source builds, Python >= 3.9, optional sympy/symengine, ScheduleBlock QPY payloads. No locator targets.

## Not checked
- No client code, no runtime import of qiskit (the library is not built here); all checks are static.
- Pulse-only items and V1->V2 backend/primitive migrations have no mechanical Before->After in the sources; they are RequireInfoFlag=true.
