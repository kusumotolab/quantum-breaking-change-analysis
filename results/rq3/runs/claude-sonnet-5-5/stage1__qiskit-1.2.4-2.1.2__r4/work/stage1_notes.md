# Stage 1 notes (qiskit 1.2.4 -> 2.1.2)
Dropped / not emitted because source did not confirm the release note:
- `DAGCircuit.substitute_node(_with_dag)` `propagate_condition`: release note says removed, but 2.1.2 (crates/circuit/src/dag_circuit.rs) still accepts it and only emits a DeprecationWarning (removal planned for 3.0). No BC.
- "Bit/Register can no longer be subclassed": bit.rs marks PyBit/PyRegister `subclass`; not confirmed, no subclass pattern (only the direct-instantiation BC, Id 49).
- Not locatable / behaviour-only notes not listed as BCs: default routing/translation stage name `default` (alias of sabre/translator in 2.0), standard-gate definition changes (2.1), HalfAdderGate/ExcitationPreserving definition changes (2.1), Bit/Register/DAGNode identity (`is`) semantics, UnitaryGate internal representation, BackendSamplerV2 metadata no longer cleared, C API changes (2.1), SolovayKitaev file format change.
- BCs with RequireInfoFlag true (no upstream migration text): primitives base module renames, utils.parallel constants, mcrx/mcry/mcrz functions, z/zz_feature_map module paths, removed synthesis helpers.
- Positional use of removed keyword args (transpile inst_map etc.) is not caught by `kw:` filters.
