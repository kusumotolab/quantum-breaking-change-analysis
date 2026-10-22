# Stage 1 notes: qiskit 1.1.2 -> 2.3.1 (library only)

Sources read: release-note yaml under releasenotes/notes/ (the 91 added files with
upgrade/deprecation sections, 1.2 through 2.3), commit subjects and bodies between the
tags (no `!:` markers and no `BREAKING CHANGE:` footers found), and source at both tags.
No api_diff_dir was given, so every signature claim comes from reading source directly.
No `gh` calls were made; PR/issue numbers are taken from commit subjects only.

## Note claims contradicted by source (not emitted as breaking changes)
- `propagate_condition` (2.0 note: removed). It is still in the 2.3.1 Rust crate
  (crates/circuit/src/dag_circuit.rs:3050-3057, marked DEPRECATED). The 2.0 deprecation
  note ("kept until 3.0") is what the source shows.
- `Bit` / `Register` "can no longer be subclassed" (2.0 note). crates/circuit/src/bit.rs:163
  is `#[pyclass(subclass, name = "Bit", ...)]`. `Register` was not checked.
- `BooleanExpression` "removed" (2.0 note). It moved to qiskit/synthesis/boolean and is no
  longer a ClassicalElement. Recorded in BC 17, not as a plain removal.
- `Gate.control` / `QuantumCircuit.control` default `annotated=None` (2.3 note). The 2.3.1
  code treats None as False, so the circuits are unchanged. Not emitted. The
  `annotated=None` deprecation has removal in 3.0, so it is not breaking now.
- `qpy.dump(use_symengine=...)` default True -> False. The 2.3.1 docstring says the flag is
  no longer used by the supported QPY versions. Not emitted.

## Evidence missing (recorded here, no pattern emitted)
- `DAGCircuit.control_flow_op_nodes` returns a list in 2.x (2.0 note). The method is not
  found in qiskit/ or crates/ at either tag. Cannot confirm.
- `DAGNode.sort_key` removal and the `dag=` argument of the DAGNode constructor (2.0 note).
  DAGNode is Rust-backed at 2.3.1 and has no Python signature to compare. Not confirmed.
- `transpile(basis=...)` / custom `basis_gates` ValueError (2.0 note). Not checked.
- `qiskit.primitives.init_circuit`, `init_observable`, `final_measurement_mapping` removal
  (2.0 note). Not checked in source. Not targeted.
- `ParameterExpression` Rust engine behaviour differences (2.1 note). No API-level target.
- Standard-gate definition changes (2.1 improve-standard-gate-definitions) and the
  PauliEvolution / HLS / ResetAfterMeasure behaviour changes (1.2, 1.3, 2.1). Behavioural
  only, no entry point to locate. Not emitted.
- HalfAdderGate / ModularAdderGate definition changes (2.1, 2.2): not exported at 1.1.2
  from qiskit.circuit.library, so the old entry point cannot be confirmed. Not emitted.
- `generate_routing_passmanager` (seed_transpiler default None -> -1, backend_properties
  removed): module is internal (preset_passmanagers.common). Not emitted.
- `WrapAngles.DEFAULT_REGISTRY`, `DAGNode.sort_key`: additive or unverified, not emitted.
- The 9 deleted release-note files in the range were not reviewed.

## Gaps in the sources
- releasenotes/notes/ has no 1.4 directory in the tree. Changes that the 2.0 notes attribute
  to 1.4 (ClassicalElement deprecation, DAGNode.dag deprecation, propagate_condition
  deprecation) were confirmed only through the 2.0 notes and source, not 1.4 notes.
- No migration guide exists in docs/ at either tag (no docs/migration_guides/).

## Naming
- Precision-reviewed pattern file is `locator2.json` (the "N" in locatorN). `locator.json`
  is the transformer output before the precision pass.
- Member `?` removed for generic names: calibrations, calibration, configuration,
  condition, duration, unit, draw, control (26 markers). All others keep `?`.
