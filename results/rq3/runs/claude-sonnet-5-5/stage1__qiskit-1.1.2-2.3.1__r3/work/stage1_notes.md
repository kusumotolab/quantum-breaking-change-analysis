# Stage 1 notes (qiskit 1.1.2 -> 2.3.1)

Sources read: reno notes added between the tags (upgrade*/deprecations*/critical sections of all 481 added notes), the 1.4 notes from tag 1.4.0 (1.4 notes are not in the 2.3.1 tree; 2.0 branched from main), signatures via git/AST at both tags, package `__init__` binding diffs. No API diff was supplied. The clone has no BREAKING CHANGE commit footers (0 found in 1.1.2..2.3.1).

## Dropped / not emitted (evidence missing or contradicts source)
- `propagate_condition` removal from DAGCircuit.substitute_node/substitute_node_with_dag: the 2.0 note says removed, but a later note says deprecated-and-ignored and crates/circuit/src/dag_circuit.rs at 2.3.1 still accepts it (warns). Not a break.
- Bit/Register "can no longer be subclassed": crates/circuit/src/bit.rs at 2.3.1 declares `#[pyclass(subclass, ...)]`, so the note is not confirmed by source. No pattern.
- DAGCircuit.control_flow_op_nodes returning list: method does not exist at 1.1.2 (added after), so not a break for a 1.1.2 client.
- QuantumCircuit.duration/unit, DAGCircuit.duration/unit, CircuitInstruction tuple-iteration, QuantumCircuit-subclass library circuits (QFT, TwoLocal, ...), QuantumVolume class, MCMT: only deprecated (removal moved to 3.0), still present at 2.3.1.
- `transition_visualization` deprecation (1.2): function `visualize_transition` is still bound at 2.3.1.
- Not-locatable behaviour/performance notes not turned into patterns: shared-reference/copy semantics of ops, DAG nodes, Bit/Register `is`, UnitaryGate, ControlFlowOp; commutation/identity tolerances; changed gate definitions (HalfAdder, ModularAdder, ExcitationPreserving, standard-gate definitions, clib definition names); QuantumVolume RNG; PauliEvolution sqrt(X) basis; HLS fewer wrappings; VF2 trial limits; default routing/translation plugin name "default"; reserved `property_set` kwarg in BasePassManager.run; BasicSimulator no control flow (folded into c_if BC); LinearFunction plugins returning None; SolovayKitaev serialisation (folded into BC 47); C API changes (not Python); build/MSRV changes; macOS tier change.
- BC 38 (DAG node `dag` ctor arg) is flagged: Rust constructor signature not independently read.
- BCs 0,1,2,3,5,6,11,13,14,15,17,25,26,30,32,33,46,54 carry RequireInfoFlag=true: no concrete Before->After migration in the sources.
