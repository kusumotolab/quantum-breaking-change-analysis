# Stage 1 notes: qiskit 1.4.4 -> 2.2.0 (library only)

Evidence used: release notes added in 2.x (releasenotes/notes/2.0, 2.1, 2.2), the deleted/renamed
file list, package export diffs (scratch/exports_removed.txt), signature dumps of both tags, and
git grep of the 2.2.0 tree. No api_diff_dir was given, so signature checks were done by hand.

Emitted: 50 BCs (bc_final_list.json), 132 patterns (locator.json, locatorN.json). Precision pass kept
every `?` (each names a specific member; generic names such as draw, condition, duration, unit carry none).

Checked and NOT emitted (claim not confirmed by source, or no locatable API):
- add-bit-register-rust: "Bit/Register can no longer be subclassed" -- contradicted: crates/circuit/src/bit.rs
  at 2.2.0 still declares #[pyclass(subclass)] for Bit and Register. Instantiation claim not confirmed.
- closes_12361 / timeline: "timeline drawer now requires target" -- not confirmed: visualization/timeline/interface.py
  draw() has target=None at both tags.
- remove-deadweight: "PadDelay / PadDynamicalDecoupling require target or durations" -- PadDynamicalDecoupling
  signature is unchanged (durations=None, target=None at both tags); requirement, if any, is runtime. PadDelay not checked further.
- remove-deadweight / removal_13022: DAGCircuit.substitute_node(_with_dag) propagate_condition -- release note says removed,
  but 2.2.0 dag_circuit.rs keeps it as a deprecated argument (no effect). Not a removal in range.
- removal_13022 / remove-deprecated-sort-key: DAGNode `.dag` argument and `sort_key` -- not verified (Rust side); not emitted.
- remove-deprecated-transpile-args / basis_gates: custom basis gates now raise ValueError -- runtime condition, no signature change; not emitted.
- sabre defaults, CommutationChecker tolerance, translation-direction stage, BasicSimulator control flow,
  default routing/translation aliases, UnitaryGate internals, sparse-pauli fixes -- behaviour without a locatable API; not emitted.
- GateSequence / commutator_decompose module paths -- not bound by any package __init__ at 1.4.4; not public API; not emitted.
- Python 3.9 deprecation (2.1), deprecate-circuit-libraries (2.2), MCMT, ExactReciprocal and other circuit classes -- deprecated, not removed in range.

Environment records (no locator patterns): dateutil, sympy, symengine, 32-bit platforms, Rust MSRV.
