# Stage 1 notes: pennylane 0.30.0 -> 0.31.0

Evidence used: `doc/releases/changelog-0.31.0.md` (Breaking changes, Deprecations,
Operators, Handling shots), `doc/development/deprecations.rst` at v0.31.0, commit
messages between v0.30.0 and v0.31.0 (no `BREAKING CHANGE:` footers and no `!`
subjects in range), and the library source at both tags (`git show` / `git grep`).
No API diff was given. PR bodies were not fetched with `gh`. No tests-derived BCs
were mined.

Tags checked: v0.30.0 -> 4b4e693f, v0.31.0 -> 18603e2f (both match the inputs).

## Included (see bc_final_list.json)
16 BCs, 55 patterns (locator.json), precision pass in locatorN.json: `?` removed from
`Operator#data` and `Tensor#data` (generic name). `?` kept on `ExecutionConfig#shots`
(unannotated parameters in device code).

## Considered and left out
- Deprecated, still present at v0.31.0 (not a 0.31 break): `LieAlgebraOptimizer`,
  `Operation.base_name`, `qml.math.reduced_dm` (verified present); `do_queue`,
  `zyz_decomposition` / `xyx_decomposition`, `QuantumScript.name`,
  `grouping_type` / `grouping_method` in `molecular_hamiltonian`, `ExpvalCost`,
  public `DefaultQubit` methods, `qml.specs` direct keys (per deprecations.rst only).
- `qml.math.purity / vn_entropy / mutual_info / fidelity / relative_entropy /
  max_entropy` state-vector input: still accepted at v0.31.0 (`_dispatch_as_state_vector`
  in math/quantum.py); removal is scheduled for v0.32.
- `QubitDevice.statistics` `observables` argument: already absent at v0.30.0 (the
  signatures are identical at both tags), so not in range.
- `Evolution` `-1` change: applied in v0.30 (outside the range). `seed_recipes` removal:
  v0.30 (outside the range).
- `grad_on_execution`, `use_device_gradient`, the `"best"` -> `None` change: these
  ExecutionConfig fields do not exist at v0.30.0, so they are not breaks from 0.30.
- `pulse_generator` (gradients): new in v0.31 (absent at v0.30.0).
- `qml.CZ` now subclasses ControlledOp and supports non-integer `pow`: additive, no
  breaking note.
- `qcut` node identity `(op, id(op))` (#4227): internal graph structure, no client API.
- ShotAdaptiveOptimizer shot-axis fix (#4240): bug fix, no upgrade note.
- `drawable_layers` / CircuitGraph no longer relying on Operator equality (#4143): internal.
- Jax trainable parameters now `Tracer` instead of `JVPTracer` (#4075, listed under
  Breaking changes): a jax-internal type, not a PennyLane import root target, so it
  cannot be located with the pattern language. Not included; a client that checks
  `JVPTracer` would need a jax-side check.
- Jax-JIT symbolic zeros for trainable parameters (#4075, Improvements): behaviour
  change inside the jit path, no fqn to locate. Not included.

## Not confirmed, needs a focused review (not included)
- `ParametrizedEvolution` now raises when the params length does not match the number
  of coefficients (#4216, Improvements). v0.31.0 has the check at
  `pennylane/pulse/parametrized_evolution.py:405`; v0.30.0 has a similar check in
  `parametrized_hamiltonian.py:237`. I did not confirm whether v0.30.0 silently
  accepted mismatched inputs on the `ParametrizedEvolution` path. If it did, this is a
  BC by the skill's definition.
- `qml.qchem.molecular_hamiltonian` zero-imaginary coefficients removed and coefficients
  real-ified (#4050, #4094, Improvements). The diff in `qchem/openfermion_obs.py` changes
  `h.coeffs` handling, but I did not verify the exact result change, so it is not in the
  list. This is a silent result change and needs a check.
