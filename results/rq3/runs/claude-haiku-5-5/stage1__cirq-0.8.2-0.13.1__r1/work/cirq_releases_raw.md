=== v0.13.1 2021-10-26T18:07:36Z
This release removes the `measurement_key` and `measurement_keys` protocols. These protocols were supposed to be removed in Cirq 0.13.0, but were missed.

Complete list of changes:

7d74e3cff2957ffc165f94020a886ff262d4b55e Flush missed v0.13 backlog items. (#4600)
=== v0.13.0 2021-10-15T19:21:43Z
# Cirq v0.13.0 release


## Highlights

### ProjectorString + ProjectorSum

Added cirq.ProjectorString and cirq.ProjectorSum for compact representations and calculations involving projection operations.

### Gatesets

Construct `cirq.GateFamily` and `cirq.Gateset` to test gates and operations for membership in well-defined groups.

### NamedTopologies

Basic circuit to device placement routines (`get_placements`, `draw_placements`) have been added to Cirq, powered by `NamedTopology`.

### Simulator performance improvements

Cirq's built-in simulators now dynamically factorize the simulated state into non-entangled subsets of qubits (when possible). This dramatically improves performance for circuits consisting of disconnected subsystems, and permits simulation of larger numbers of qubits for such circuits.

### Clifford Tableau Decomposition

Upgraded existing clifford operations and circuits to make use of Tableau representation where appropriate and implemented baseline tableau to circuit decomposition using methods outlined in [this paper](https://arxiv.org/abs/quant-ph/0406196).


## Breaking changes

* Retain log_of_measurement_results throughout simulation (#4465):
    * Step results will include all measurements from previous moments in the simulation.
* Exponent should be drawn on target qubit in CX and CCX gates (#4462):
    * Tests depending upon diagrams of CX and CCX can now fail.
* Replace isinstance(op, GateOperation) checks in cirq_google optimizers to support other operation types (#4459):
    * Note that TaggedOperations which were earlier ignored by the optimizers would now be considered, and hence this is potentially a breaking change if people were implicitly relying on TaggedOperations not getting compiled by the optimizers.
* Resolve inconsistencies in using controlled gates & controlled operations (#4167):
    * `gate_operation.controlled_by()` can now return a `cirq.GateOperation` instead of `cirq.ControlledOperation` in cases where the underlying gates have specialized `gate.controlled()` implementations. 
    * This also leads to a change in diagram of the controlled gates with specialized controlled implementations. For eg: Controlled S gate is now plotted as `CZPowGate` (`@ --- @ ** 0.5`) instead of `ControlledOperation` with Z ** 0.5 as subgate(`@ ---- S`)
    * `op.controlled_by` for 3Q gates like `CCX`, `CCZ`,  `CSWAP` will now return `ControlledOperation` with `sub_operation = <underlying non-controlled gate>`. Eg: `CCCX` (i.e. `sub_gate = X`) instead of `CTOFFOLI` (i.e. `sub_gate = TOFFOLI`) etc.
    * Diagrams for `ControlledOperations` will now always have the exponent drawn on the target qubit (in case of multi qubit `sub_operation`, the exponent will always be on the first qubit if not the underlying gate does not explicitly specify a target index). 


### Changes to top level objects


#### cirq-core 

**New top level objects**

+    `NamedTopology`
+    `draw_gridlike`
+    `LineTopology`
+    `TiltedSquareLattice`
+    `get_placements`
+    `draw_placements`
+    `estimate_parallel_single_qubit_readout_errors`
+    `AnyIntegerPowerGateFamily`
+    `AnyUnitaryGateFamily`
+    `GateFamily`
+    `Gateset`
+    `measure_paulistring_terms`
+    `measure_single_paulistring`
+    `ParallelGate`
+    `ParallelGateFamily`
+    `parallel_gate_op`
+    `PauliMeasurementGate`
+    `StatePreparationChannel`
+    `ProjectorSum`
+    `decompose_clifford_tableau_to_operations`
+    `choi_to_kraus`
+    `choi_to_superoperator`
+    `kraus_to_superoperator`
+    `operation_to_superoperator`
+    `superoperator_to_choi`
+    `superoperator_to_kraus`
+    `state_vector_to_probabilities`
+    `dataclass_json_dict`
+    `measurement_key_name`
+    `measurement_key_obj`
+    `measurement_key_names`
+    `measurement_key_objs`
+    `SupportsKraus`


**Objects or parameters that are marked as deprecated and will be removed in coming releases**

* cirq.SupportsOnEachGate
* cirq.TwoQubitGate -> Define _num_qubits_ manually
* cirq.ThreeQubitGate -> Define _num_qubits_ manually
* cirq.ParallelGateOperation -> Use cirq.ParallelGate(gate, num_copies).on(qubits)
* cirq.measurement_key_names -> parameter allow_decompose removed
* cirq.is_measurement -> parameter allow_decompose removed
* cirq.kraus_to_channel_matrix -> Use cirq.kraus_to_superoperator instead
* cirq.operation_to_channel_matrix -> Use cirq.operation_to_superoperator instead
* cirq.CompletionOrderedAsyncWorkPool -> Use duet.AsyncCollector instead
* cirq.SerializableGateSet.gate_set_name -> Use name instead

#### cirq-google

**New top-level objects**

+    `Serializer`
+    `ExecutableSpec`
+    `KeyValueExecutableSpec`
+    `QuantumExecutable`
+    `QuantumExecutableGroup`
+    `BitstringsMeasurement`
+    `SharedRuntimeInfo`
+    `RuntimeInfo`
+    `ExecutableResult`


## A Huge Thank You

Thank you to all our contributors for this release:

Adam Zalcman, Alapan Chaudhuri, Ali Panahi, Ana Sofia Uzsoy, Animesh Sinha, Antoine (Tony) Bruguier, Balint Pato, Bicheng Ying, cognigami, Dave Bacon, Dax Fohl, Doug Strain, Eric Hulburd, Guen Prawiroatmodjo, ishmum123, Ishmum Jawad Khan, Mark Daoust, Matthew Harrigan, Matthew Neeley, melonwater211, MichaelBroughton, Nathanael Thompson, Orion Martin, Pieter Eendebak, Ryan LaRose, Shrill Shrestha, Smit Sanghavi, Tanuj Khattar, twojno, Victory Omole, Zeeshan Ahmed

## Full change list

8a7d6f84 Removing 0.13.0.dev -> 0.13.0
50271af8 Made the Density Matrix Plotter (#4493)
aaf969d8 Allow any qubit type in quimb density matrix (#4547)
e4e90197 GateFamily & Gatesets cleanups and bugfixes (#4569)
686e6b1a Removes sections related to experimental features. (#4573)
5aca52d0 Roll forward "Enable CircuitOp serialization" (#4511)
1f14edf6 Fix "tex" -> "text" (#4571)
888aeb7a Make Instance GateFamily check for equality ignoring global phase (#4542)
66c694a9 [cirqflow] Quantum runtime skeleton - part 1 (#4565)
033c604c Remove v0.13 deprecations. (#4567)
9f3034cb Replace `isinstance(op, GateOperation)` checks in cirq_google optimizers to support other operation types. (#4459)
bd2e63c0 Boolean Hamiltonian gate yields fewer gates (#4386)
3d509219 [cirqflow] Provide concrete ExecutableSpec (#4559)
978dbacf Add `measurement_key_obj` and `measurement_key_objs` protocols. (#4497)
f11846ec Add copyright notices to conftests (#4561)
e66ac537 Document conversion tools between channel representations (#4554)
09da3914 Fix variational algorithm tutorial (#4541)
eaa7f333 [cirqflow] QuantumExecutableGroup (#4551)
7e0d5d24 Add Azure Quantum docs and tutorials (#4530)
0d9eb4ef More channel representation conversion tools (#4553)
02b46580 Compute a Kraus representation from the Choi matrix (#4549)
241695a3 Acctually assert in kraus_protocol_test.py (#4546)
f48efe0f Resolve inconsistencies in using controlled gates & controlled operations (#4167)
9d0ac9cb Add Clifford Tableau decomposition function  (#4183)
e6dc1e08 Use Gatesets in cirq/neutral_atoms (#4525)
bd1cdbcd [cirqflow] Quantum Executable (#4527)
da635241 Fixed test_clifford_circuit_3 (#4534)
5daaec6d Fix resolving integer divisions (#4521)
88be1ef1 Fix broken path instructions in setting up a dev environment (#4519)
004eed10 Add separators argument to to_json function. (#4537)
6d9bbacd Re-add `all_measurement_keys` and deprecate it (#4540)
34d0f8b5 Replace the underlying representation of SingleCliffordGate by CliffordTableau (#4165)
44e063b9 Code Quality Fixes in StatePreparationChannel (#4503)
e2564235 [Named Topologies] LineTopology nodes_as_linequbits (#4536)
95916155 Idiomatic use of "segments" in floquet calibration tutorial (#4528)
3a287c28 Use Gatesets in cirq/optimizers/* (#4526)
2868382e Use Gatesets in cirq_ionq/* (#4524)
dfc33a10 Use Gatesets in cirq_pasqal/* (#4523)
61718ca2 Use Gatesets in cirq/ion (#4522)
4d1b9c00 Add common gate families as part of adopting gatesets across Cirq.  (#4517)
f8ffbea1 Fix docstring for fsim gate (#4520)
f1964e5b Explicitly throw TimeoutError when job times out (#4514)
9f6c359e Exponent should be drawn on target qubit in CX and CCX gates (#4462)
9f371b0d Consolidate SQRT_ISWAP gate defs (#4229)
cf5b45db Little json things (#4506)
7759c05f Add type annotation on FrozenCircuit.to_op (#4505)
0041657c Add cirq.GateFamily and cirq.Gateset (#4491)
464ef048 Fix broken tutorials depending on cirq pre-release (#4504)
f1e676fa Fix incorrect index in intro.ipynb (#4502)
3725c6a2 Implemented State Preparation Gate (#4482)
b80c2656 Fix broken Floquet tutorial (#4496)
91bfb5c1 [Docs] Add calibration FAQ (#4442)
b3fa1bf5 Abstract out auth+device+sampler boilerplate from cirq_google tutorials (#4286)
578c956b Bump the proto requirements to match the generated data. (#4473)
eb3d84c4 Replace decomposition in measurement_key_protocol with explicit implementations (#4471)
676431da Adds PauliMeasurementGate (#4444)
9349802d Append list of wrapped `finders` in `sys.meta_path` with list of `non-wrapped` finders (#4467)
3b6ddfb9 Refactor ActOnArgs.kron/factor/transpose to reduce code duplication (#4463)
7951f84a Deprecate `Two/ThreeQubitGate` (#4207)
0dce2c1a [Obs] 4.5 - High-level API (#4392)
2988803b Retain log_of_measurement_results throughout simulation (#4465)
9130e2ab cirq-google: Export Serializer on top-level cirq_google namespace (#4474)
d8004c67 Enable missing-param-doc pylint rule. (#4457)
6ce9a06d Upgrade notebook (#4468)
b44387aa Bring back nest-asyncio to allow running notebooks with latest release (#4472)
de31ee92 Use duet for asynchrony, in particular for Collector (#4009)
58cda7a4 Serialize SingleQubitCliffordGate (#4421)
932f0659 Added r(theta, phi) gate (#4455)
886fc516 dataclass_json_dict (#4391)
6ecaf079 Named Topologies (#4370)
1c2eafb3 Add missing code for ProjectorSum serialization in TFQ (#4456)
454c1a3c Allow initialization of MeasurementKeys with empty strings (#4445)
9ad0db17 install pyquil qvm and compiler (#4435)
c8dca6bc Noise validate and docs (#4447)
1532975d Fix typing for Google measurements functions (#4450)
82a76988 Rename kraus.py to kraus_protocol.py (#4454)
743c5bad Fix reference to np.random.poisson (#4452)
d4717d89 Do not sort qubits by default in pauli_string to fix inconsistencies with pauli_string.gate (#4446)
91f4c765 Fix repr for MeasurementGate so that `eval(repr(g)) == g` (#4443)
4f881d71 state vector to probability utility method (#4439)
662de03c Replace `from numpy.random import poisson` with `import numpy as np` in `cirq-core/cirq/contrib/acquaintance/gates_test.py` (#4451)
11f751fa Add ParallelGate and deprecate ParallelGateOperation (#4398)
a99fef97 Add tutorial on comparing current performance to latest calibration (#4180)
b1db3fa7 Fix MeasurementKey repr s.t. `eval(repr(k)) == k` (#4441)
e0c4a8af Add tutorial on circuit optimization, gate alignment, & spin echoes (#4373)
d259a8c2 Add name to circuit serializers (#4422)
739808df ProjectorSum object for TFQ (#4364)
e6c584b6 Calibration to fidelity (#4431)
aa8184c7 Replace existing calls of `SupportsChannel` to `SupportsKraus` (#4438)
5ee2288f Add `SupportsKraus` to `cirq/__init__.py` (#4437)
8d02bde2 Change definition of rise time for coupler pulse (#4427)
601a9237 Channel matrix -> superoperator (#4433)
ac873c6c Metrics to noise (#4389)
cad0c336 Allow ActOnArgsContainer to support protocols.act_on (#4371)
9d615c5e Improve speed of random circuit generation (take 2) (#4430)
fb4cf437 updated `cirq.Circuit` to `cirq.AbstractCircuit` (#4372)
6e5d6844 Add missing-raises-doc rule to the linter and subsequent refactor. (#4345)
04dea0cb Deperecate property test. (#4432)
36904401 Rename `measurement_key` protocol to `measurement_key_str` (#4403)
5a248eb6 Revert "Improve speed of random circuit generation" (#4429)
75eccd33 Improve speed of random circuit generation (#4428)
782efcd0 pre-release notebooks -> stable (#4423)
37dfc636 Simultaneous readout (#4415)
28feee1f [Docs] Remove redundant note about cirq pre install in noise guide (#4413)
8e1a08d9 Add modules to book yaml (#4419)
e4645d1f Fix XL size labeling everywhere. (#4420)
4aeb719c Size labels (#4402)
eb42d4a6 Updates release.md and verification scripts. (#4417)
db1b310d Bump dev version to v0.13.0.dev. (#4416)



=== v0.12.0 2021-08-11T22:05:18Z
# Cirq v0.12.0 release


## Highlights

### All Cirq vendor modules have been extracted

Following the example of cirq-google now we have cirq.aqt, cirq.pasqal and cirq.ionq extracted to their corresponding new cirq modules. These are standalone packages that can be installed on their own with `pip install cirq-<module>`. 

### Rigetti support 

In collaboration with Rigetti, the cirq-rigetti module is now avaiable to access the Rigetti QVM and Rigetti Quantum Computing Service runtimes. 

### Two-qubit unitary decomposition for (inverse) sqrt-iSWAP

Arbitrary two-qubit unitaries can be now decomposed to single and two-qubit gates using only 3 sqrt-iSWAP gates, compared to the previous 6 sqrt-iSWAP gates. This is an exact analytical compiler based on https://arxiv.org/abs/2105.06074

### Typescript development and 3D Circuits 

The cirq-web module adds the framework to develop new, interactive, Typescript based widgets for notebook environments. Two new widgets are added as an example: [BlochSphere](https://github.com/quantumlib/Cirq/blob/master/cirq-web/bloch_sphere_example.ipynb) visualization and [3D Circuits](https://colab.research.google.com/github/quantumlib/Cirq/blob/master/cirq-web/circuit_example.ipynb). 

![](https://i.imgur.com/3E3S2QS.png)

### Python 3.9 support 

We now officially support python 3.9, it is included in our testing suite.

### Performance boost for low entanglement circuits

Starting with https://github.com/quantumlib/Cirq/pull/4100 all simulators now dynamically allocate/deallocate memory when entangling between qubits or measuring/resetting qubits. This allows users to simulate larger number of qubits than otherwise would have been possible, with the requirement that not too much entanglement between qubits exist at any given moment in the circuit.

## Breaking changes

- `cirq.MergeInteractions` behavior change (#4288): 
   - MergeInteractions skips merging CZ gates if there are already equal or fewer in a sequence than the synthesized result (to prevent increasing the gate count). Previously, a tagged partial CZ gate could slip through and not be optimized even if allow_partial_czs=False. 
- changes in mutability of `step_result.get_state(copy=False)` (#4110):
    - Manual changes made to a `step_result.get_state(copy=False)` array are no longer preserved by default. If this behavior is required, it will continue to work if `split_untangled_qubits=False`, but this PR sets `split_untangled_qubits=True`.


### Changes to top level objects


#### cirq-core 

**New top level objects**

* `SymmetricalQidPair`
* `is_cptp`
* `BooleanHamiltonian`
* `KrausChannel`
* `MixedUnitaryChannel`
* `ProjectorString`
* `reset_each`
* `SQRT_ISWAP`
* `SQRT_ISWAP_INV`
* `MergeInteractionsToSqrtIswap`
* `two_qubit_matrix_to_sqrt_iswap_operations`
* `entanglement_fidelity`
* `kraus_to_channel_matrix`
* `kraus_to_choi`
* `operation_to_channel_matrix`
* `operation_to_choi`
* `ActOnArgsContainer`
* `OperationTarget`
* `StepResultBase`
* `GenericMetaImplementAnyOneOf`
* `MEASUREMENT_KEY_SEPARATOR`
* `has_kraus`
* `kraus`
* `SupportsActOnQubits`


**Objects or parameters that are marked as deprecated and will be removed in coming releases**

* cirq.aqt, deadline v0.14
* cirq.pasqal, deadline v0.14
* cirq.ionq, deadline v0.14
* cirq.channel -> cirq.kraus, deadline v0.13
* cirq.has_channel -> cirq.has_kraus, deadline v0.13
* cirq.SupportChannel -> cirq.SupportKraus, deadline v0.13
* cirq.ActOnArgs.axes will be removed, use `protocols.act_on` instead, deadline v0.13
* cirq_google.GateOpDeserializer.serialized_gate_id -> serialized_id
* cirq_google.SerializableGateSet.serialize parameter use_constants_table_for_tokens -> use_constants, deadline v0.13
* cirq_google.SerializableGateSet.with_added_gates -> with_added_types, deadline v0.13
* cirq_google.SerializableGateSet.supported_gate_types -> supported_interal_types, deadline v0.13

#### cirq-google

No changes to top level objects.

## New modules 

* cirq-aqt
* cirq-pasqal
* cirq-ionq 
* cirq-rigetti
* cirq-web

## A Huge Thank You

Thank you to all our contributors for this release:

Adam Zalcman, Ana Sofia Uzsoy, Antoine (Tony) Bruguier, Balint Pato, Bicheng Ying, Casey Duckering, Craig Gidney, Dax Fohl, Dmytro Fedoriaka, Doug Strain, Eric Hulburd, Jannes Stubbemann, Laurent AJDNIK, madcpf, Malice, Mark Daoust, Martin Leib, Matthew Harrigan, Matthew Neeley, Michael Broughton, MichaelBroughton, Nathanael Thompson, Niko Savola, Noureldin, Orion Martin, Ryan LaRose, Seun Omonije, Smit Sanghavi, Tanuj Khattar, Victory Omole, Wojciech Mruczkiewicz

## Full change list

8cba3246 Update serialization.md to include deprecation of serializable values (#4411)
1168164c Fix link on jupyter notebook (#4409)
abc71590 Revert "Simultaneous readout" (#4406)
66fd2473 implement aspen qubits and devices (#4378)
0d4a31bd 3D circuit visualization using Typescript dev environment (#4334)
10c78c92 Add print_version and replace_version to module.py  (#4399)
eb72fb54 Simultaneous readout (#4307)
10b15e07 Fix cirq-core dependencies (#4369)
8c505fb2 update json serialization docs + add module docs (#4397)
9d695c50 Fix BooleanHamiltonian.with_qubits() to work with not only NamedQubits (#4396)
3810349a Reorganize serializers (#4385)
78db1026 Add missing `import cirq` (#4387)
c3f9a5d6 T1 decay for simulator (#4326)
e56e15d2 Boolean Hamiltonian gate (#4309)
2466bc3a Throw `TypeError` around `any` call in `if hasattr(obj, '__iter__') and not isinstance(obj, str):` to deal with a numpy special case (#4382)
120eb873 [Obs] 4.4 - Checkpointing (#4352)
b1dc9735 Proto serialization v25 (#4333)
fb915780 GeneralizedAmplitudeDampingChannel docstring (#4374)
f7b882ce Measureable channels and mixtures (#4194)
409a412d Disallow empty measurement keys and fix tests using empty keys (#4060)
9c230536 Lazily create TrialResult.final_simulator_state (#4317)
9467ad3c Add is_cptp predicate (#4365)
2b1e4070 Updated calls to np.prod to use dtype=np.int64. (#4363)
9a38c2d2 Projectors for TensorFlow quantum (#4331)
2467e390 IdentityGate optimizations for act_on and independent states (S) (#4340)
0f9fa3fa Optimize swap gates (#4169)
fb43b84c Fix floquet quirk url (#4347)
bae702c3 Revert "Enable CircuitOp serialization." (#4355)
809fe66f Revert "Allow CircuitOperations in cirq.optimized_for_sycamore" (#4356)
ecb02021 [Obs] 4.4 - Readout error mitigation (#4323)
187915d4 Allow CircuitOperations in cirq.optimized_for_sycamore (#4336)
0209c651 Complete implementation of the permit_mixed_moments option (#4342)
4d956c57 Enable CircuitOp serialization. (#4344)
055db683 Allow intercepting decomposer while preserving structure. (#4343)
912110f2 Adds cirq-rigetti (#4302)
7a279173 Floquet notebook missed review nits (#4341)
093c1715 Fix citation and explanation in Floquet calibration example (#4335)
b92f379f Make `(cirq.X, cirq.Y, cirq.Z)**1` returned type as _Pauli{X,Y,Z} instead of {X,Y,Z}PowGate (#4330)
dc013726 Attempt to Fix PauliSumCollector.collect_async warning under notebook(short-term solution) (#4004)
16dd1bb2 better error messaging when deprecated module can't be imported (#4324)
c629c382 Re-alias TrialResult to Result in json. (#4319)
b8e05873 Fix cirq_web README from large Typescript development PR merge (#4314)
a3109a77 pauli_sum_collector.estimate_energy() should return float when energy.imag == 0 (#4313)
0d8bf311 Add missing quote in circuits.ipynb (#4320)
68f76980 T1 constant calculation (#4290)
d9e1f937 Fix `NameError` in visualizing calibration metrics tutorial (#4316)
d624a55e Add docstyle rule to the linter and subsequent refactor. (#4311)
7407a28b Test deserializer on infinite recursion. (#4315)
c28646fe Sample independent qubit sets without merging state space (#4110)
5ca4ab6e Move on_each to Gate, and deprecate SupportsOnEachGate (#4303)
4852c468 Fix automerge checks (#4308)
ada1b09c Add an option to build a PauliSum from a Sympy Boolean expression (#4282)
b1a35bf5 Revert "Switch to using the incremental pylint. Turn on documentation linters. (#4267)" (#4306)
52aba59a Switch to using the incremental pylint. Turn on documentation linters. (#4267)
cea9eece Return self in Operation.with_tags if adding no tags (#4301)
c8be2069 Add reset_each function by analogy with measure_each (#4294)
418d0678 Remove bazel from repo (#4297)
4ec906d3 Allow on_each for multi-qubit gates (#4281)
e2b44774 Use `partial_trace` to factor density matrix (#4300)
6cfdda73 [XEB] Cycle depths during analysis (#4278)
5c3125e9 Add py39 testing to CI test matrix. (#4296)
d850bd0f Add Circuit Optimizer for sqrt-iSWAP (#4224)
504bdbb9 Fix behavior of MergeInteractions for tagged partial CZ gates (#4288)
c80e4637 Add two-qubit unitary decomposition for (inverse) sqrt-iSWAP (#4213)
24bac557 Typescript development in Cirq and prototype Bloch sphere implementation (#4171)
6282c067 SimulatorBase independent qubits optimization (#4100)
6b6fc980 fix for issue #4087 (#4103)
680f8973 Revert "Support qubits in `MeasurementKey` and update JSON serialization of keys" (#4277)
14336215 Fix docker (#4230)
55417eea Extract cirq-pasqal (#4241)
608e678b Remove cirq.IonDevice.can_add_operation_into_moment (#4271)
534b9518 Add qubits as a param of PauliSum.matrix() (#4203)
d3795718 Refactor private static methods to module functions. (#4231)
b1801aba Add coupler pulse gate (#4130)
6d2cd169 No DeprecationWarning deduping during testing (#4239)
ff230df1 Update tutorials on calibration (#4258)
36e5f60e Add method to get "mapped_circuit" from CircuitOperations (#4188)
09a2ea5f Support sqrt(iSWAP) and Sycamore gates in Floquet calibration (#4248)
aba9fa95 [Docs] Fix dev group link on support page (#4259)
2f07cc9e Fix the CZ ops on the Clifford Tableau Implementation (#4182)
700a6c02 add cancel workflow (#4256)
418e08df Propagate _channel_ from GateOperation to its Gate (#4255)
02f39513 add flynt to pytest-minimal (#4250)
fb289677 Add Optional `name` to `MatrixGate` parameter (#4201)
d7a5b9ba Removes direct URL requirements from cirq[dev-env] (#4249)
81d2097d Support decompose protocol on `cirq.Moment` (#4251)
81436fee Support qubits in `MeasurementKey` and update JSON serialization of keys (#4123)
7d9e6035 [4173] Add atol/rtol for unitary checks in MatrixGate (#4220)
42782774 update python version to 3.8 (#4245)
4960e177 Fix extras_require for the cirq metapackage setup.py (#4246)
a2f107cd Expand Floquet calibration to arbitrary FSim gates (#4164)
ba2cd7fd Removing noise model check in Simulator initialization (#4216)
099fc740 Draw zero-target operations below circuit text diagrams as annotations (#4234)
ef5ae035 Qasm for pauli X sqrts (#4113)
65711e10 Remove axes from ActOnArgs, pass qubits explicitly to act_on (#4089)
566ce2bc Extracting cirq-ionq (#4205)
59d80187 Fix EjectPhasedPaulis incorrectly treating X**0 as X**1 (#4219)
87f2961f Add `cirq-aqt` to `pip install` command in `development.md` (#4221)
73359bf8 fix aqt ref (#4212)
72993b50 Density matrix simulator EVs (#3979)
0d7534a8 Update Google Best Practices (#4168)
1f2328f1 fix AQT link + logo (#4206)
b5c0f803 Rename channel.py to kraus.py (#4204)
6af64a27 Fixing isolation in isolated notebook tests (#4202)
e151a669 Add two-qubit interaction heatmap to parallel xeb tutorial (#4199)
2dafb29a fixing notebook test errors when no tests collected (#4196)
55873b90 Rename cirq.channel to cirq.kraus (#4195)
b43eaaa8 Extract cirq_aqt (#4157)
020008b6 sharding isolated notebook tests (#4192)
1d1f3a8e Triage party config and docs (#3740)
2d7641b8 Allow to pass Circuit to single-qubit gates compensation (#4118)
007a3cdc Fix path in `__version__` docstring for `setup.py` in `cirq-google` (#4174)
3b315cdf Optimize `is_measurement` protocol (#4140)
8e7e302b GH actions ubuntu 20 04 (#4148)
db8baea4 Fix codeowners for docs and modularized folder structure (#4160)
8b5866ff Minor improvements to echoes tutorial (#4128)
66b2102d Fix the typo in clifford_gate_test::test_commutes_pauli (#4149)
06b34df8 Add edges to device (#3993)
074c4e4a Entanglement fidelity of a quantum channel (#4158)
7065c6d8 Channel matrix (#4146)
0311e174 Update cirq_google to import from cirq directly (#4156)
bc4123ef Rename `_channel_` to `_kraus_` (#4139)
b95c3657 Fix contrib-requirements (#4155)
3ea9c873 Consistent parameter indentation in README.rst (#4150)
705f37bd Slight speed up to notebook tests (#4147)
fec7710b Improve docstring for operation_to_choi (#4143)
836bbda9 Consolidate dependencies (#4131)
b28b1633 Choi representation (#4132)
6c72b5b9 Fix pathname in misc check tool (#4133)
71285d21 (De-)serialization of CircuitOperations (#3923)
0c0366b3 Add `inverse` method for Clifford tableau (#4111)
7d1e1685 Add `then` method for composing two Clifford tableaux (#4096)
edbee2c8 bump cirq to v0.12.0.dev (#4121)
51d68847 Add tutorial on selecting qubits and calibrating for an experiment (#4108)
3e06fdf2 Add to_phased_xz_gate function for SingleQubitCliffordGate (#4050)
38ed9ac2 add binary_paintshop example to ionq (#4101)
83b211b8 floquet.ipynb - idiomatic numpy indexing (#4107)
ce58f422 [XEB] Multiprocessing spawn (#4090)
5fdb80d9 [XEB] Theory notebook: fix pauli vs. depol error number (#4097)
115e50ed Remove separate script for nightly devsite diff (#4105)
f7c1156c Updating notebook `pip install`s after v0.11 release (#4102)
849849d5 Provide sweep-iterator API. (#4094)
b4c445f3 Use `MeasurementKey` in `CircuitOperation` (#4086)
=== v0.11.1 2021-07-26T19:17:34Z
This point release fixes the JSON compatibility of cirq.TrialResult and cirq.Result. There are no changes in any other user-facing functionality.

Complete list of changes:

02a45f90 Bumps version to 0.11.1
12b438ac Re-alias TrialResult to Result in json. (#4319)

=== v0.11.0 2021-05-11T20:58:10Z
# Cirq v0.11.0 release 

Warning: **Please make sure to uninstall all older (<0.11) versions of Cirq** otherwise `pip install cirq` will result in an invalid installation where cirq is an empty namespace package. If you have older versions, run `pip uninstall cirq` before upgrading.

### Highlights

**Modular Cirq**

We introduced a new structure, where cirq.google is now extracted to a separate package `cirq-google`, cirq itself became `cirq-core` and the `cirq` metapackage only contains these two subpackages as dependencies. The package extraction was done in a backwards compatible way - existing code that uses `cirq.google` will still run! However, you will get a `DeprecationWarning`. In order to switch over, ensure that you have `cirq-google` installed and change `import cirq.google` to `import cirq_google`. Everything else should work!

**Histograms** 

* We have support for integrated histograms or CDFs to display characterization metrics from quantum chips

![image](https://user-images.githubusercontent.com/635073/117863952-264efe80-b249-11eb-8437-9d326db1d5cf.png)

### Breaking changes

* as mentioned in the top notice, `pip install --upgrade cirq` will not suffice to upgrade cirq - please run `pip uninstall cirq` before upgrading.
* cirq.rx, ry and rz are now returning a new class cirq.Rx, Ry and Rz respectively. This should work in most cases, unless your code explicitly depends on the type of the return value. 
* `cirq_google.SQRT_ISWAP_PARAMETERS` got renamed to `cirq_google.SQRT_ISWAP_INV_PARAMETERS`
*  `cirq.Heatmap.plot()` now takes all valid heatmap config arguments as `**kwargs` instead of just `**collection_options`, which is now a nested config argument (dict). Please see the tests / tutorials for more details. 

### Changes to top level objects

#### cirq-core 

**New top level objects**

- `get_state_histogram`
- `integrated_histogram`
- `ActOnArgs`
- `ActOnDensityMatrixArgs`
- `CliffordTableau`
- `DiagonalGate`
- `SimulatesExpectationValues`
- `SimulatorBase`
- `MeasurementKey`
- `Rx`,`Ry`,`Rz`

**Removed objects that were deprecated**

* Removed support for the `func` parameter in `Circuit.transform_qubits()`, you now must use `qubit_map` instead
* `TrialResult` is now officially unsupported, use `cirq.Result` instead. If you have old JSONs lying around, you can just search and replace `TrialResult` to `Result`
* If you have old gate implementations with `_resolve_parameter` that doesn't support the `recursive` parameter, you will get an error message: `TypeError: _resolve_parameters_() takes 2 positional arguments but 3 were given`, you will need to add support for the `recursive:bool` parameter
* Removed support for the `density_matrix` parameter in `cirq.von_neumann_entropy` you now must use `state` instead
* `stabilizers` and `destabilizers` methods are now removed from the `CliffordSimulator` class, you can find these on the `CliffordTableau` instead
* `perform_measurement` is now renamed to `apply_measurement` in `CliffordSimulator`
* When implementing a subclass of the `Simulator` class, `_simulator_iterator` won't work, you will have to use `_base_iterator`
* `cirq.vis.heatmap.relative_luminance` is now moved to `cirq.vis.relative_luminance`

**Objects or parameters that are marked as deprecated and will be removed in coming releases**

- `cirq.study.visualize.plot_state_histogram` was moved to `cirq.vis.plot_state_histogram`
- `cirq.google`, deadline v0.14
- `cirq.sim.clifford.CliffordTableau` moved to a different package, you should use `cirq.CliffordTableau` instead 
- `cirq.contrib.routing.xmon_device_to_graph` is deprecated, use `cirq.contrib.grid_qubits_to_graph_device` instead 
- `cirq.contrib.quantum_volume` parameter `device_or_qubits` is deprecated, use `device_graph` instead. 

#### cirq-google

**New top level objects**

- `PhasedFSimCalibrationError`
- `PhasedFSimCalibrationOptions`
- `XEBPhasedFSimCalibrationOptions`
- `XEBPhasedFSimCalibrationRequest`
- `LocalXEBPhasedFSimCalibrationOptions`
- `LocalXEBPhasedFSimCalibrationRequest`
- `prepare_characterization_for_moments`
- `prepare_characterization_for_moment`
- `prepare_characterization_for_operations`


## A Huge Thank You

Thank you to all our contributors for this release

- Andriy Kushnarov
- Anna Nachesa
- Antoine (Tony) Bruguier
- Bicheng Ying
- Bálint Pató
- Chen Jialin
- Craig Gidney
- Dave Bacon
- Dax Fohl
- Doug Strain
- FallenApart
- Jimmy Yao
- Kevin J. Sung
- Martin Ganahl
- Matthew Harrigan
- Matthew Neeley
- Orion Martin
- Ryan LaRose
- Ryan Levy
- Smit Sanghavi
- Tanuj Khattar
- Unai Corzo
- Victory Omole
- Wojciech Mruczkiewicz
- Zijun "Jimmy" Chen

Full change list:

6f9eedca flush deprecation backlog for v0.11 (#4099)
44114ed5 format + added fixes to the release process
5ad517f2 Bump cirq version to 0.12.0
8825c078 fix notebook failure
bd02fb68 flush deprecation backlog for v0.11
2f8326c5 [XEB] Allow default angles to be inferred from a gate (#4092)
d9baa897 Add tutorial for state histograms (#4024)
ca38fa33 Modify heatmaps tutorials to include demo of config params (#4026)
2337bbf8 [XEB] Add LocalXEBPhasedFSimCalibration to cirq_google __init__.py (#4091)
d485de8d Eliminate simulator boilerplate by pushing iteration into base class (#4035)
226ca20a Move CliffordTableau and add unit test (#4085)
30c337fd Example of stabilizer code (#3935)
2ce47aee Allow to pass a list of circuits to Floquet preparation method (#4058)
642fc97f Fix tetris_concat docstring align arg and restore FIRST alignment option (#4084)
a41df7f9 Store job identifiers in calibration results (#4053)
97ce418d Speed up notebook tests by adding extra replacements file (#4077)
8db1515d Update documentation on parallel readout errors (#4076)
97f9f3ef import networkx (#4073)
db801bbf [XEB] Local wrapper for characterization functionality (#4047)
8e90bd6d A few more numpy warning squashes (#4072)
b8334a19 Fix flakey test in engine_simulator_test (#4069)
dd364466 pylint recognizes cirq_google as known third_party (#4071)
902e737d Narrow pytest execution check in deprecation warning (#4032)
83e0bd3a Add option to manipulate Floquet readout thresholds. (#4052)
9d9eeb32 Raise calibration exception for calibration failures (#4070)
5693c6da Make PhasedFSimCalibrationOptions public (#4061)
fbd9c1e1 Fix numpy warnings (#4065)
64fa7d44 Implement automatic inference of qid shape for quantum states (#3789)
d448a359 Fix indentation in docs (#3974)
6c99f0b2 Fix google notebooks (#4056)
7bdf41d8 Set default remote host for IonQ API (#4062)
ebf8fa38 Speed up MPS simulator test (#4063)
5f51fffa Update floquet notebook to the latest changes (#4057)
58bebc82 Allow using plain qubits as keys for single-qubit heatmaps (#4028)
ebce56cf Add a `MeasurementKey` class and make it the internal representation in `MeasurementGate` (#4039)
b2f8d43a Forrelation (#3748)
08bce1e5 Add IonQ to list of quantum service providers (#4055)
7aeab3b1 Fix naming of sqrt(iswap) gate constants (#4051)
0df0cdcc Use sampler instead of engine as a primary run_calibrations runner (#4054)
b61d1c90 Fix pytest-changed-files-and-incremental-coverage (#4046)
81de7251 Speed up cirq import by removing scipy.stats import (#4041)
cafe985a Factorise circuit into parallelizable components (will fix #3409) (#3873)
8fc6a2f7 Add and cleanup some gate docs (#4044)
18a66048 adding editable installs to development.md (#4043)
336ab46a fix bad import (#4042)
6188c646 [XEB] Generalize cirq.google.calibration for XEB (#3881)
d923a0f8 Fix omitted coverage (#4036)
3953052d Add multi-module version of build_api_docs.py (#4038)
574652c9 Fix cirq_google notebooks (#4037)
5919a17b fix versioning of new modules (#4033)
1514cecb Split the simulators' creation of ActOnArgs and iteration (#3970)
d995a9c5 Include py.typed files in cirq-core and cirq-google (#4031)
12530f15 Merge pull request #3957 from balopat/master
5589c318 extracted cirq_google.
0cd59ea7 cirq.google -> cirq_google renames
a9768d82 creating compatibility tests for cirq_google JSON files
5de9bdad new files before moving cirq.google package
fd257e6c in-place changes before actually moving the cirq.google package
51b56288 Add @rmlarose as a maintainer for cirq/docs/* (#4027)
bbaf47a1 Fix links in calibration visualization tutorial (#4025)
310f579f Add tutorial on qubit picking with Loschmidt echoes (#4021)
40757b8f Support passing config params in heatmap.plot() (#4018)
b47b8b95 Some minor doc reorganizing (#3966)
83238b1f fix networkx / decorator dependency issue (#4019)
4799246c Improve plot_state_histogram configuration options. (#4015)
76edeb13 Better import for sometimes failing mypy test (#4016)
eff9583b [obs] 4.3 - Stopping criteria (#3969)
83d163ef Fix DepolarizingChannel documentation (#4011)
9c710fb6 Fix most numpy type errors in cirq/linalg (#4000)
845836ac Fix most numpy errors in cirq/qis and friends (#4002)
259dd91e Fix most numpy type errors in cirq/ops (#3997)
aaa13851 Fix Rounding error while printing solution of "Exercise: Custom Controlled Rx gate" in docs/tutorials/educators/intro.ipynb (#4006)
71c7467b Skip measurement gates in DropNegligible optimizer (#4003)
c9c6d1f5 minor fixes to cirq intro (#3994)
ff516d00 Fix numpy mypy and add mypy-next (#3995)
e3fc5743 Update docstring to fix href to MSGate. (#3992)
e0365e4c patch fixing a serialization issue with rx,ry and rz gates. (#3837)
ff8fb574 Fix qid dimension conflict (#3983)
0a29dc23 minor updates to cirq intro (#3981)
c791db7a Change the remaining format string to f-string (#3973)
eccc219a Fix docstring for wait helper function (#3978)
150f95c3 Fix and add docstrings to set_state_vector() (#3972)
4bb484ae Coefficient fix (#3971)
c162e10c Migrate MPS to act_on protocol (#3961)
24e98fa9 [obs] 4.2 - Basic sampling loop (#3855)
f12e221e Improve Cirq Intro Tutorial (#3967)
96a639ab Update visualizing calibration metrics tutorial (#3956)
8fb3efe0 Make EqualsTester notice incorrect delegation (#3809)
ce9fde6b Type annotations for `optimization_pass` (#3962)
966fc02d Remove go/ link from colab.ipynb (#3963)
46efaaef Refactor state histograms (#3953)
40bc8565 Add link to Jupyter Notebooks in README.rst (#3959)
51dc0966 Fix load_module wrapping (#3948)
c27dcffc Simulator doc update (#3955)
13908f6a Allow deprecation for freezegun (#3950)
f7ccb4ca Fix name collision in program proto (#3949)
985b411c Return type annotations for `def _eigen_components()` (#3924)
7aff0dd2 Add docstring for cirq.QasmOutput (#3934)
b190b40f filter pre-release job for only main repo (#3945)
4f50559e support pytest.skip() in subprocess tests in _compat_test.py (#3947)
bee1a448 Add integrated histogram visualizations (#3942)
cfb25594 Adds git-blame-ignore-rev and instructions (#3940)
0d371281 Fix a bug in module deprecator (#3937)
0baadeb5 Fix calibration API timestamp (#3931)
f49ab35b Removed unused param in DFE example (#3936)
916e3558 Module deprecator (#3917)
06e0f1c8 Pytest without cirq.google  (#3894)
2128257e remove cirq.google dependency from three qubit gates test (#3928)
fa55cbba Add Rx, Ry, Rz gates (#3920)
3d369a00 Simplify type annotations in mps_simulator.py (#3926)
47f5908b Clean up _resolve_parameters_ method signatures (#3925)
9c7a862d Make SimulatesExpectationValues public (#3927)
584b221e Adds a tutorial for single/two qubit heatmaps (#3880)
2b591a54 decompose_preserving_structure (#3899)
d27b9a4c Fix for issue #2777: it makes no sense to call simulator.run when ignore_measurement_results has been set to True (#3618)
aa6ec849 Change type signature of cirq.resolve_parameters to preserve types (#3922)
38cb2f27 Allow custom definition for _sympy_pass_through (#3921)
229b2041 CircuitOperation proto (#3891)
06e48928 Density Matrix Simulator ActOn migration (#3841)
8cf78255 Add seconds to engine program id generation (#3906)
9465afcd Make assert_logs levels interval based (#3914)
39faafc4 Pin pandas version to >= 1.1.4 (#3918)
504d4679 assert_deprecated improvements (#3919)
69daec18 [Docs] Fix links in Floquet tutorial (#3911)
08c4b9bd Diagonal gate (#3890)
8301dfcd cleanup _assert_equivalent_op_tree (#3909)
4d46863a cleanup _assert_equivalent_op_tree (#3909)
bfb7aa31 make flynt incremental (#3905)
745790e4 Remove cirq.google reference from contrib.quantum_volume and contrib.routing (#3888)
05a499c0 Propagate global phase in diagram from sub circuits (#3892)
3f90c62c [Docs] Patch multiplicative group in Shor tutorial (#3819)
7a335e3e Format automatically covered lines with flynt (#3786)
2b948baa fixing small issues (#3896)
0c2a65c9 Update codeowners test following #3877 (#3878)
d4f3fc9e Replace _get_op_circuit with op.untagged (#3893)
eab2b489 narrow qiskit dependency (#3889)
2ef656c0 Add approximate equality for all common_channels except `ResetChannel` (#3887)
8cef3d9d Version bump 0.11.0 (#3882)

=== v0.10.0 2021-03-05T23:32:04Z
# Cirq v0.10.0 release 


### Major usability changes

**Cirq core**

- We now have support for `TwoQubitHeatmaps`. Single qubit `Heatmaps` are also easier to use.
- Add PauliSumExponential for commuting Pauli terms (#3427)
- Circuit transformations:
    - realign operations: `cirq.AlignLeft`, `cirq.AlignRight`
    - concatenate multiple circuits via `cirq.Circuit.tetris_add` 
- You can now decompose arbitrary 3 qubit unitaries with `cirq.three_qubit_matrix_to_operations` 
- JSON serialization now supports GZIP
- Create more structure in your circuits by using subcircuits with `cirq.CircuitOperation` 

**Platforms**

- cirq.ionq (NEW!): 
    - We proudly announce our IonQ integration - Have a look at the [tutorials](https://quantumai.google/cirq/tutorials/ionq/getting_started)!
- cirq.google: 
    - Introduced tools for [Floquet Calibration](https://quantumai.google/cirq/tutorials/google/floquet)

**Contrib**

- [new!] We introduced a new matrix product state representation based simulator: `cirq.contrib.quimb.MPSSimulator`

### Breaking changes
- `Heatmap` is redesigned and configuration parameters are now passed via `**kwargs` instead of setter/getter functions. 
- `cirq.experiments` changes: the default value of the parameter `two_qubit_op_factory` in `random_rotations_between_grid_interaction_layers_circuit` and `random_rotations_between_two_qubit_circuit` changed to `cirq.CZ` instead of `cirq.google.SYC`
- `cirq.google.api.v2.results.MeasureInfo` is now a dataclass which also contains tags corresponding to the circuit passed to `cirq.google.api.v2.find_measurements`.
- `cirq.CliffordSimulator` behavior changed: if you relied on the old (incorrect) ability to mutate the simulator state from a step result, your workflow would be broken by this. (see [#3664](https://github.com/quantumlib/Cirq/pull/3664) for details)
- `measurement_keys` protocol now returns `AbstractSet[str]` instead of `Tuple[str, ...]`
- `cirq.resolve_parameters` changes - in most cases you should not see a change (see [#3546](https://github.com/quantumlib/Cirq/pull/3546) for details): 
    - Parameter resolution no longer depends on alphabetization of parameters involved - see [#3544](https://github.com/quantumlib/Cirq/issues/3544) for an example
    - Cirq will raise a `RecursionError` when encountering a loop in parameter resolution
    - Resolver is more zealous in its conversion of `int` to `float`
- `cirq.protocols.json_serialization.RESOLVER_CACHE` goes away -- you should not see a change in most cases is it was not a part of the public API. 

### New protocols

- `read_json_gzip`
- `resolve_parameters_once`
- `SerializableByKey`
- `to_json_gzip`

### Changes to top level objects 

**New top level objects**

- `AbstractCircuit`
- `Alignment`
- `CircuitOperation`
- `ionq`
- `FrozenCircuit`
- `PauliSumExponential`
- `PhasedFSimGate`
- `wait`
- `AlignLeft`
- `AlignRight`
- `two_qubit_matrix_to_diagonal_and_operations`
- `three_qubit_matrix_to_operations`
- `density_matrix`
- `QUANTUM_STATE_LIKE`
- `QuantumState`
- `quantum_state`
- `validate_density_matrix`
- `read_json_gzip`
- `resolve_parameters_once`
- `SerializableByKey`
- `to_json_gzip`
- `with_measurement_key_mapping`
- `TwoQubitInteractionHeatmap`

**Removed top level objects that were deprecated**
- `subwavefunction`
- `wavefunction_partial_trace_as_mixture`
- `QFT`
- `decompose_two_qubit_interaction_into_four_fsim_gates_via_b`
- `validate_normalized_state`
- `final_wavefunction`
- `SimulatesIntermediateWaveFunction`
- `WaveFunctionSimulatorState`
- `WaveFunctionStepResult`
- `WaveFunctionTrialResult`
- `has_mixture_channel`
- `mixture_channel`


**Top level objects or parameters that are marked as deprecated and will be removed in coming releases**

- parameter deprecation:`cirq.Circuit.transform_qubits` Use `qubit_map` instead of `func`
- parameter deprecation:`cirq.Moment.transform_qubits` Use `qubit_map` instead of `func`
- parameter deprecation:`cirq.Operation.transform_qubits` Use `qubit_map` instead of `func`
- parameter deprecation:`cirq.von_neumann_entropy` Use `state` instead of `density_matrix`
- `cirq.CliffordState.perform_measurement`
- `cirq.SimulatesIntermediateState._simulator_iterator`
- `cirq.vis.heatmap.relative_luminance`



## A Huge Thank You

Thank you to all our contributors for this release

- Adam Zalcman
- Albert Frisch
- Andriy Kushnarov
- Antoine (Tony) Bruguier
- Balint Pato
- Bao Nguyen
- Billy Lamberta
- Craig Gidney
- Dave Bacon
- Dax Fohl
- Doug Strain
- Henrique Silvério
- Kevin J. Sung
- Matthew Harrigan
- Matthew Neeley
- Orion Martin
- Paweł Pamuła
- Purva Thakre
- Rhea Parekh
- Ryan LaRose
- Sagar Dollin
- Seun Omonije
- Spencer Churchill
- Tanuj Khattar
- Tim Gates
- Victory Omole
- Wojciech Mruczkiewicz
- YBC
- gwhitehawk
- lilies
- m-szalay
- smitsanghavi
- wing


Full change list:
77de283b Bump cirq version to 0.11.0
41fcc6a1 Add empty results fallback for Result.repetitions (#3875)
3da5fa92 Ensure density matrix doesn't restart at zero between repetitions (#3851)
8d17c738 [Docs] Add support page for issues, requests, and questions (#3835)
3435a2ce Add PauliSumExponential for commuting Pauli terms (#3427)
d890784b Exclude names from concise serialization. (#3863)
1a614232 fail cirq's use of deprecated features in tests (#3860)
e937b199 Add two qubit interaction heatmaps (#3861)
59d9e73d Remove unused perform_measurements argument from sparse simulator (#3869)
4ca1c1da Add support for using physical-Z phase matching on 2-qubit gates (#3862)
af0d9f30 Add circuit Alignment and use it for zip and tetris_concat (#3821)
d4a12a22 Update reference link in readme (#3859)
7fe025f1 Refactor MPS simulator to add noise, after #3829 (#3857)
2105e0c2 Deprecate 0.9 deprecated items (#3856)
a7f7129a Deprecate 0.10.0 deprecated items (#3854)
3df8aa3d Documentation for accessing the IonQ API (#3755)
9a88acfa [obs] 4.1 - Pre-requisites (#3792)
0679a128 fix grpcio-tools version (#3849)
384b9a28 [XEB] Enable characterizing other gates (#3842)
5977bf39 Allow noise on sparse simulator (#3829)
4b068e69 circuit = circuit.freeze() (#3845)
f3d89826 [XEB] Generate calibrations from circuits (#3834)
94724fa5 Task, design discussion, project health issue templates (#3839)
d7bd940b Airspeed Velocity (asv) performance benchmarks setup: part-1 (#3822)
f2bf60f3 Expose new calibration methods (#3830)
aa2af6f2 Fixes for older envs (#3836)
a938495c Fix _measurement_keys_ in repeated CircuitOperation and update the separator (#3823)
9ab0f6d0 [XEB] Optimize/characterize by pair (#3795)
e3c673fa Ensure only measured subcircuits cause full simulator sweeps (#3827)
f9a82f18 Move google noisemodel to cirq.google (#3824)
c0600fb4 Add option to do per-operation compensation (#3812)
31f44ec0 Add prepare_floquet_characterization_for_operations function (#3813)
31c3728e [Docs] Move Floquet calibration docs to tutorials/google (#3826)
38a6c983 Allow quantum engine timeslots to handle missing start/end values (#3796)
7b2abd80 Improve type safety with generics on simulators (#3818)
e46f62eb Don't serialize GridQubit hash when pickling (#3791)
6ea7c76f Add Floquet calibration docs (#3765)
a616ae87 Add Circuit.tetris_concat and FrozenCircuit.tetris_concat (#3805)
6bad7bfe Adding two options for the MPS simulator: max_bond and method (#3793)
6aa46d7c adding standard header to characterization notebooks (#3817)
a276f9fe Improve naming and docstrings of characterization methods (#3810)
98d950a9 pylint print version + verbose mode (#3811)
3f965a4b Fix Result constructing a pandas dataframe to compute repetitions (#3801)
0677d608 Enforce unique serialization keys (#3673)
1e9323c3 Revert "Drop python 3.6 support" (#3798)
2959dcc0 Add from_moment to PhasedFSimCalibrationRequest (#3720)
1590ff13 [XEB] Split into three files (#3794)
bbf6245e Notebooks guide (#3781)
e8697ded [XEB] Support parallel execution (#3760)
bc108f94 Add key/value type annotations to cirq.PauliString.items() (#3790)
2e5c45bc Remove cirq.google references from circuit_test and circuit_dag_test (#3738)
2c904da8 Add support for WaitGate and inverse of sqrt(iSWAP) to characterization and compilation (#3750)
18e11b38 Add the ability to do hybrid MPS/dense/inbetween simulations by having qubit grouping (#3735)
e8824756 Fix DepolarizingChannel._circuit_diagram_info_ assuming it is a single qubit gate (#3780)
942b2c9b Modular JSON serialization protocol (#3539)
64af70f3 adding wojtek to the codeowners in cirq.experiments (#3776)
ca65d5de Updated, Multi-Stage Dockerfile (#3553)
2aa20b3d Add ISWAP and its inverse to FSIM_GATESET (#3743)
387ad42d Add and use QuantumState class (#3419)
3882d593 Accept qubit maps in transform_qubits (#3727)
7088690f refactor: move relative luminance (#3757)
90bf207e [XEB] Faster and more extensible simulation (#3753)
e9b802ae removing cirq.google references from random circuit generation  (#3764)
1958f2e1 Revert "Updated secretmanager ref to v1 (#3762)" (#3770)
1e49f88a Rename calibration methods (#3752)
f08b3444 Avoid run_sweep_sample when subcircuits exist (#3745)
d57fa67b Updated secretmanager ref to v1 (#3762)
451b2f16 Repetition IDs for CircuitOperation (#3741)
d14eb7c5 Notebook tests against both released Cirq and PRs (#3751)
c24e2b9a [XEB] Optimize two qubit circuits (#3739)
a163a39b Backwards-compatibility behavior for resolve_parameters. (#3719)
abfa2af0 Add ability to overwrite characterized parameters with a fixed value (#3746)
0f87bb3d Remove unused imports (#3747)
d4a18746 Add functionality that compensate (calibrate out) for a single-qubit phases of the circuit's PhasedFSimGates (#3731)
bbaacd35 update the zenodo metadata + removing confusing bibtex (#3742)
5571b76d Update build status badge (#3744)
03f3a2f5 Add guide on operators and observables (#3654)
1ed3176e Cross Entropy Benchmarking sample and simulate two qubits (#3706)
4f9eb60c Add ability to construct service via environment variables (#3707)
65b86386 import os before using os (#3733)
2a121ecd Fix a bug in Depol channel with multi qubits (#3715)
c626db04 Add PhasedFSimEngineSimulator which allows to simulate calibration requests and unitary shifts of the PhasedFSimGate (#3725)
7eb27cfb make three qubit decomposition tests scipy version dependent (#3726)
d8598dcd Support even powers of SWAP gate in CliffordSimulator (#3661)
3c566d27 Support gzip serialization (#3662)
97e9a915 Sync _has_stabilizer_effect_ implementations and use that for Clifford checks (#3656)
fa9d941d Fix: tutorial index headings do not match tutorial content page (#3724)
b0023c24 Add utilities that allow to characterize circuits using Floquet calibration (#3711)
c52e52f5 MPS simulator can handle any topology (still required to have 1- or 2-qubit gates) (#3670)
239936db only test notebooks that are checked into git (#3713)
18c97b3f Fix bug of in IonQ result conversion (#3710)
ed07465b SimulatesExpectationValues (#3698)
6036851f Remove unused imports that were triggering pylint failures (#3718)
141f9571 Add IonQ API device (#3665)
373f1546 Add more test for heatmap colorbar (#3689)
2f9864b0 Cross entropy benchmarking spruce up (#3669)
32a806ee Add a convenience interface that allows to issue Floquet calibration requests on cirq.google.Engine (#3690)
c5c2d954 Proposed fix for #3529 (Functionality decoupling for _strat_commutes_… (#3548)
1e849cb5 Add hash values to tags in cirq.google (#3701)
59cd7be2 Pin codeowners to 0.1.2 (#3703)
fbafbd5a Add tags to MeasureInfo (#3694)
680ae219 Add Circuit.are_any_matches_terminal() (#3697)
1ec80807 Observable Measurement - 3.5 - Readout Correction (#3649)
014514c3 Copy instead of assign input state for ProductState multiplication (#3692)
e9c09d35 Add PhasedFSimCharacterization container that describes cirq.PhasedFSimGate unitary angles (#3646)
057382cf Remove extraneous copies in StabilizerStateChForm JSON parsing (#3680)
187cc238 Remove CliffordTableau from CliffordState (#3645)
df12015f Add align-left and align-right optimizers (#3643)
dd966902 Wrap input json_dict entries in np.array to avoid wrong type deduction (#3679)
dae89114 Simplify recursive sweepable cast (#3644)
3a882342 Fix for issue #1622: Some QASM annotations missing (#3637)
71cdf331 Fix assumption about order in MPSSimulator (#3671)
5fa8a3b3 Push redundant simulator iterator code into base classes (#3650)
989abada An MPS (approximate) simulator (#3630)
2a9fff78 Copy states in Clifford simulator (#3664)
e6a89fb0 Fix TaggedOperation not delegating _act_on_ to its sub_operation (#3660)
1a9ee180 Fix SWAP and ResetChannel not working with CliffordSimulator (#3659)
6dfa6280 Add qasm output support to ResetChannel (#3657)
1fbcd9a8 Validate that CircuitOperation is provided a FrozenCircuit (#3653)
bd3d95a2 Update chemistry tutorial docs for OpenFermion 1.0 (#3635)
ae9c7bdf Fix quantum volume notebooks (#3604)
9bad962c Perform CliffordState measurements via method dispatch (#3503)
47cfc790 Observable Measurement - 3 - Data (#3374)
19497154 Add sampler to IonQ Service (#3607)
0ff2894e add JSON serialization to ParallelGateOperation (#3632)
bd8801c9 docs: fix simple typo, sigificant -> significant (#3631)
2188c07e Add transform_qubits/__neg__/__pos__ to MutablePauliString (#3629)
f98ece88 Avoid going through `CliffordSimulator` to test `StabilizerStateChForm` (#3628)
0b58a1a4 Add measurement support to `ActOnStabilizerChFormArgs` and use it in `MeasurementGate` (#3610)
888d535c temporary fix for chemistry notebook (#3626)
a70cb529 Three qubit decomposition (#2873)
2d647f70 CircuitOperation (#3580)
4b08f85d Add list calibrations to IonQ service (#3606)
e20099e6 Remove repetition number in calibration calls (#3615)
9edf75a7 Add concise serialization tools. (#3601)
56160e4b Measure using StabilizerStateChForm (#3564)
2e211332 Update tutorial links on readme (#3609)
06a2bd72 Circuits can now be multiplied by numpy ints (#3590)
905083cf Directly use Clifford tableaux for direct fidelity estimation (#3571)
dd332325 Refactor cirq.Moment to support efficiently finding operations by qubit (#3592)
70b08f06 Update noise docs (#3598)
5369b9ba Add list jobs to IonQ service (#3602)
7fabf03b Make string for powered gates consistent (#3521)
b31d2d81 Add run method to IonQ service (#3600)
3440836a Format links in simulation docs (#3596)
7dad8359 Remove unused dependency (#3595)
4f24415c Add get current calibration to IonQ service (#3570)
baddb11a Serialize measurement keys through IonQ metadata (#3562)
9885e432 Remove stale rtd_docs/docs_coverage_test.py references from check/* scripts (#3593)
4c98d376 Retire ReadTheDocs (#3587)
a0ee113f Docs: update notebook buttons (#3591)
8f9d8597 Add module docstrings and fix formatting (#3589)
3a095e98 JSON Serialization for CalibrationResult and CalibrationLayer (#3540)
86661594 [docs] Fixes in install.md, rabi tutorial, variational algo and reservations tutorial (#3585)
ae6509b4 Remove bad delete char from docstring (#3583)
0701327b Polish noise docs (#3569)
1409d686 Fixes indentations on development.md (#3579)
b4e958ef [docs] small formatting errors (#3578)
9d7ba9c0 Fix formatter on deleted or moved files (#3576)
a4740353 Avoid triggering KeyError to check key presence in dicts (#3568)
09bb8ebc ParamResolver composition. (#3538)
e99fe921 Drop python 3.6 support (#3574)
2219adec Switching to pre-releases instead of cirq-unstable (#3527)
ed37d2f8 Provide one-step and recursive parameter resolution (#3546)
0276ea0c Allow strings as targets of metrics in Calibration objects. (#3536)
cdfa4bcd Remove print debugs from tests (#3563)
d6c6f9b1 [doc] Fix a newline in the Google Getting started tutorial. (#3558)
150f5c37 Adds alfrisch to AQT codeowners (#3557)
28764bef Fix adjacent string literals (#3559)
fda14a5f Remove todos from protocols documentation (#3485)
226d52f5 Update requirements.txt (#3551)
556dcda7 Docs nits (#3545)
a61e51b5 Format
2496fc9a Switch to black for formatting
1bd083a8 [doc] remove CircuitDag methods from API doc that are inherited from networkx (#3531)
5b99b856 [3 qubit decomposition] Extract diagonal (#3472)
ff36e02a Reorganize tutorials landing page (#3522)
c429a027 Canonicalize theta and phi for the FSimGate (#3543)
d6005ff0 Fix WAIT_GATE_SERIALIZER to work with multi-qubit waits (#3537)
47d34182 Refactor how we generate default json resolver (#3532)
92e928e5 Fix type error in (X/Y)PowGate._act_on_ (#3533)
c5b58f8e Tweak formatting to prepare for switching to black (#3534)
baef78da Tweak coverage to prepare for switching to black (#3535)
16a906d5 Complete serializer for IonQ gates (#3520)
cf556d35 Add command to track upstream repo. (#3530)
c425c8a1 Add JSON serialization for Calibration metrics (#3508)
0693f797 Fix symmetry of PhasedFSimGate under qubit exchange (#3524)
69cc1b89 Implement cirq.commute for Moment and Operation (#3519)
0de53fb0 aqt, pasqal, ionq owners (#3526)
e6de69cd codeowners file (#3525)
ed5cbffa Add cancel and delete to IonQ job (#3523)
8a828258 Fixes run_batch requiring param list (#3507)
8cc0befa Add PhasedFSimGate (#3505)
269af717 Make WaitGate variadic and add wait helper function (#3514)
cdb62eba Generalize types for basic qubit experiments (#3513)
8e884b8f Update/polish neutral atom device tutorial. (#3491)
1f638b3f Update/polish QAOA educators tutorial. (#3486)
7cd4cc15 Adding missing ecosystem nav (#3510)
956845e8 New landing page for tutorials (#3506)
7d737500 Initial IonQ service (#3500)
00f29904 Fixes transform.ipynb and adds notebook testing (#3497)
b12ddf3c Add measurement key remapping protocol. (#3495)
0c2ee9f3 update code of conduct steward (#3496)
359a1023 Add initial Engine client for Calibration API (#3474)
8bf262e9 Make dtype optional in state validation routines (#3428)
4d15fd7c Remove "python" symbolic link (#3489)
979025bd moving freezegun dependency to dev dependencies (#3487)
f9588f5b Change initial backoff in engine client. (#3488)
58f139a0 Fix notebook authentication (#3484)
debc6fb5 AbstractCircuits and FrozenCircuits (#3481)
512d2568 Modify EngineProgram.get_circuit() to work with BatchPrograms (#3483)
e937268a Update/polish textbook algorithms tutorial from educators workshop (#3476)
4fc8a851 Add serialization of tokens (#3480)
fcabf198 Fix a typo in basics.ipynb (#3482)
0c36d621 Fix iterator name in channel docstrings (#3477)
51000046 Reorder const methods in Circuit (#3478)
03155955 Update and polish educators workshop intro notebook (#3473)
28048eee Delete docs _index.yaml file. (#3470)
825adc4b Restructure tutorials into beginner, intermediate, and advanced sections (#3469)
a913530b Fix typo in custom gates guide (#3468)
ae3de3ff fix educators links in book.yaml (#3465)
3045bd06 Pasqal access file (#3466)
d8c07aa5 Update basics.ipynb (#3467)
862ba0a0 Add educators workshop heading and contents (#3464)
4a3274c1 Move to method dispatch using act_on for CliffordState, Tableau and ChForm (#3456)
4676aa9b placeholder for protocols docs (#3461)
be9d1473 Qubits docs (#3463)
78222c2c adds circuit transformations page (#3462)
ce4ff472 mention hardware/simulation options in Devices page (#3455)
c4c8f29d Add ion device tutorial. (#3450)
d000355f Fix equation rendering in custom gates guide (#3460)
a9b1549a Polish QAOA tutorial (#3457)
690f0eed First steps docs (#3449)
98ce452d Fix Tableau act_on for GlobalPhaseOp (#3458)
1f27aa2d Document Cirq ecosystem (#3446)
a7810c84 Make args_from_proto public (#3453)
37196ab9 Adds guide on custom gates. (#3442)
699bd641 Fix StabilizerStateChForm omega data type (#3451)
786822bc Change measurement_keys protocol to return AbstractSet[str] (#3454)
c04dd6e2  Add _act_on_ for StabilizerStateChForm to GlobalPhaseOp (#3448)
e4c191d5 Support ActOnStabilizerCHFormArgs in the common gates and testing (#3203)
e1754ecb Replace `Study` with `sweep` in docs (#3439)
5253f54e Document private protocol methods for devsite (#3440)
70aad196 Standardize notebook pip installs (#3431)
47189e59 fix some cirq.google missing coverage issues (#3434)
a9040d62 Fix typos in quantum computing service start guide (#3436)
be5fb906 Docs nav fixes (#3437)
cfce4490 Fix engine processor test (#3435)
382db24b Address doc-cleanup items (#3432)
6a151afc Observable Measurement - 2 - Grouping (#3372)
7a41a70d Removing Quantum chess tutorial from cirq (#3430)
4a278469 fix AQT access & authentication nav (#3424)
73ce7ad7 Dedup noise doc (#3426)
87bb1d4e Update README.rst (#3425)
d787f5a2 AQT doc devices and getting started tutorial (#3420)
ae6172f0 Fix all latex expressions without enclosing $ signs (#3407)
94984893 Observable Measurement - 1 - Settings (#3371)
9811ce80 Add CalibrationTag (#3423)
3d5c323c Add access and authentication page for Google doc (#3422)
36aa4958 New left nav for devsite (#3416)
784cbfcd Adding citation doc for devsite (#3418)
657188a6 Verify that Cliffords fix Pauli group (#3417)
96abdcd7 Add Moment.to_text_diagram (#3403)
a07b0d20 Update single-qubit cliffords to fix XZ decomposition. (#3414)
f3948921 Add SerializableGateSet.is_supported (#3410)
ca307cd7 Add optional arguments to calibration API (#3395)
50d9be88 fix readme (#3405)
6ddbfd94 strip license info for RTD pages (#3404)
ffc5352c Remove unnecessary conditional (#3401)
0b610391 adds zenodo config (#3392)
3468b27e fix protobuf serialization test issue (#3400)
415babee Fix freezegun related issues (#3399)
cfa2f101 fixing stale issue action (#3396)
497c19fb Docs frontmatter and some cleanup (#3393)
a2942236 Add mock to env_config_test (#3398)
c15990f8 Adds the stale issue Github Actions workflow (#3389)
b8e8d2f1 upgrade to pylint 2.6 (#3387)
13375da8 Fix duration documentation for Physical Z (#3385)
72c1a543 remove accidental print (#3383)
7c8c959e Fix TrialResult deprecation (#3381)
3e86ad63 Bump cirq version to 0.10.0 (#3379)
=== v0.9.1 2020-10-02T22:50:41Z
This point release fixes the deprecation of `cirq.TrialResult` to `cirq.Result` in a backward compatible way with regards to the JSON parsing as well. There are no changes in any other user-facing functionality.

No other changes to cirq functionality. No protocol changes, top-level changes or other changes.

Complete list of changes:

804c3381 Merge branch 'v0.9.1-dev' of github.com:quantumlib/Cirq into v0.9.1-dev
d58423a3 remove accidental print (#3384)
a7790f22 remove accidental print
a95a2e35 Fix TrialResult deprecation (#3381) (#3382)
785ffafd Bump cirq version to 0.9.1

=== v0.9.0 2020-10-01T21:47:58Z
Major usability changes:

- Batching support in Google's Quantum Engine API as well as in Samplers in general
- Faster parameter resolution for a wider set of types
- You can now use `cirq.parameter_names`, `cirq.parameter_symbols` to extract parameter names from your circuit
- Default values for Arg serializers are being introduced in two steps: first the deserializer (#3280), later the serializer will be introduced 
- Extensive documentation on Pasqal
- Extensive documentation on Google's Quantum Computing Service
- Google Quantum Engine can list jobs and programs 
- Python 3.7 and 3.8 are now continuously tested and dependency issues are resolved 
- Experimental support for Quimb Tensor Network Simulators (#3129)
- We removed `wavefunction`, `wave_function`, or `state` - now, `state_vector` is consistently used instead

Breaking changes: 
- `cirq.approx_eq` now raises an `AttributeError` if the symbolic evaluation can't unambiguously decide the equality, before it returned `False` #3195
- `cirq.google.Engine` methods `run`, `run_sweep` and `create_program` now raise ValueError if `gate_set` is not specified #3138
- `cirq.google.Engine` constructor signature change: `context` is now last to signal that direct usage isn't recommended #3151
- `cirq.google.is_native_xmon_gate`,  `cirq.google.is_native_xmon_op`, `cirq.google.pack_results`, `cirq.google.unpack_results` are now removed, they are still accessible but through the deprecated `cirq.google.api.v1.programs` module #3204
-  `circuit + gate` behavior changed, it won't create an extra moment, instead packs the new gate efficiently #3364

New protocols:
- cirq.act_on
- cirq.pauli_expansion

New top level objects:

- [`cirq.QuilOutput`](https://cirq.readthedocs.io/en/latest/generated/cirq.QuilOutput.html#cirq.QuilOutput)
- [`cirq.least_squares_xeb_fidelity_from_expectations`](https://cirq.readthedocs.io/en/latest/generated/cirq.least_squares_xeb_fidelity_from_expectations.html#cirq.least_squares_xeb_fidelity_from_expectations)
- [`cirq.least_squares_xeb_fidelity_from_probabilities`](https://cirq.readthedocs.io/en/latest/generated/cirq.least_squares_xeb_fidelity_from_probabilities.html#cirq.least_squares_xeb_fidelity_from_probabilities)
- [`cirq.deconstruct_single_qubit_matrix_into_angles`](https://cirq.readthedocs.io/en/latest/generated/cirq.deconstruct_single_qubit_matrix_into_angles.html#cirq.deconstruct_single_qubit_matrix_into_angles)
- [`cirq.matrix_commutes`](https://cirq.readthedocs.io/en/latest/generated/cirq.matrix_commutes.html#cirq.matrix_commutes)
- [`cirq.num_cnots_required`](https://cirq.readthedocs.io/en/latest/generated/cirq.num_cnots_required.html#cirq.num_cnots_required)
- [`cirq.partial_trace_of_state_vector_as_mixture`](https://cirq.readthedocs.io/en/latest/generated/cirq.partial_trace_of_state_vector_as_mixture.html#cirq.partial_trace_of_state_vector_as_mixture)
- [`cirq.subwavefunction`](https://cirq.readthedocs.io/en/latest/generated/cirq.subwavefunction.html#cirq.subwavefunction)
- [`cirq.sub_state_vector`](https://cirq.readthedocs.io/en/latest/generated/cirq.sub_state_vector.html#cirq.sub_state_vector)
- [`cirq.to_special`](https://cirq.readthedocs.io/en/latest/generated/cirq.to_special.html#cirq.to_special)
- [`cirq.cphase`](https://cirq.readthedocs.io/en/latest/generated/cirq.cphase.html#cirq.cphase)
- [`cirq.MutablePauliString`](https://cirq.readthedocs.io/en/latest/generated/cirq.MutablePauliString.html#cirq.MutablePauliString)
- [`cirq.NamedQid`](https://cirq.readthedocs.io/en/latest/generated/cirq.NamedQid.html#cirq.NamedQid)
- [`cirq.RandomGateChannel`](https://cirq.readthedocs.io/en/latest/generated/cirq.RandomGateChannel.html#cirq.RandomGateChannel)
- [`cirq.qft`](https://cirq.readthedocs.io/en/latest/generated/cirq.qft.html#cirq.qft)
- [`cirq.QubitPermutationGate`](https://cirq.readthedocs.io/en/latest/generated/cirq.QubitPermutationGate.html#cirq.QubitPermutationGate)
- [`cirq.TwoQubitDiagonalGate`](https://cirq.readthedocs.io/en/latest/generated/cirq.TwoQubitDiagonalGate.html#cirq.TwoQubitDiagonalGate)
- [`cirq.VirtualTag`](https://cirq.readthedocs.io/en/latest/generated/cirq.VirtualTag.html#cirq.VirtualTag)
- [`cirq.compute_cphase_exponents_for_fsim_decomposition`](https://cirq.readthedocs.io/en/latest/generated/cirq.compute_cphase_exponents_for_fsim_decomposition.html#cirq.compute_cphase_exponents_for_fsim_decomposition)
- [`cirq.decompose_cphase_into_two_fsim`](https://cirq.readthedocs.io/en/latest/generated/cirq.decompose_cphase_into_two_fsim.html#cirq.decompose_cphase_into_two_fsim)
- [`cirq.validate_indices`](https://cirq.readthedocs.io/en/latest/generated/cirq.validate_indices.html#cirq.validate_indices)
- [`cirq.validate_normalized_state_vector`](https://cirq.readthedocs.io/en/latest/generated/cirq.validate_normalized_state_vector.html#cirq.validate_normalized_state_vector)
- [`cirq.validate_qid_shape`](https://cirq.readthedocs.io/en/latest/generated/cirq.validate_qid_shape.html#cirq.validate_qid_shape)
- [`cirq.ActOnCliffordTableauArgs`](https://cirq.readthedocs.io/en/latest/generated/cirq.ActOnCliffordTableauArgs.html#cirq.ActOnCliffordTableauArgs)
- [`cirq.ActOnStabilizerCHFormArgs`](https://cirq.readthedocs.io/en/latest/generated/cirq.ActOnStabilizerCHFormArgs.html#cirq.ActOnStabilizerCHFormArgs)
- [`cirq.ActOnStateVectorArgs`](https://cirq.readthedocs.io/en/latest/generated/cirq.ActOnStateVectorArgs.html#cirq.ActOnStateVectorArgs)
- [`cirq.final_state_vector`](https://cirq.readthedocs.io/en/latest/generated/cirq.final_state_vector.html#cirq.final_state_vector)
- [`cirq.SimulatesIntermediateStateVector`](https://cirq.readthedocs.io/en/latest/generated/cirq.SimulatesIntermediateStateVector.html#cirq.SimulatesIntermediateStateVector)
- [`cirq.StabilizerSampler`](https://cirq.readthedocs.io/en/latest/generated/cirq.StabilizerSampler.html#cirq.StabilizerSampler)
- [`cirq.StateVectorSimulatorState`](https://cirq.readthedocs.io/en/latest/generated/cirq.StateVectorSimulatorState.html#cirq.StateVectorSimulatorState)
- [`cirq.StateVectorStepResult`](https://cirq.readthedocs.io/en/latest/generated/cirq.StateVectorStepResult.html#cirq.StateVectorStepResult)
- [`cirq.StateVectorTrialResult`](https://cirq.readthedocs.io/en/latest/generated/cirq.StateVectorTrialResult.html#cirq.StateVectorTrialResult)
- [`cirq.dict_to_product_sweep`](https://cirq.readthedocs.io/en/latest/generated/cirq.dict_to_product_sweep.html#cirq.dict_to_product_sweep)
- [`cirq.dict_to_zip_sweep`](https://cirq.readthedocs.io/en/latest/generated/cirq.dict_to_zip_sweep.html#cirq.dict_to_zip_sweep)
- [`cirq.to_sweeps`](https://cirq.readthedocs.io/en/latest/generated/cirq.to_sweeps.html#cirq.to_sweeps)
- [`cirq.Result`](https://cirq.readthedocs.io/en/latest/generated/cirq.Result.html#cirq.Result)
- [`cirq.TParamKey`](https://cirq.readthedocs.io/en/latest/generated/cirq.TParamKey.html#cirq.TParamKey)
- [`cirq.KET_PLUS`](https://cirq.readthedocs.io/en/latest/generated/cirq.KET_PLUS.html#cirq.KET_PLUS)
- [`cirq.KET_MINUS`](https://cirq.readthedocs.io/en/latest/generated/cirq.KET_MINUS.html#cirq.KET_MINUS)
- [`cirq.KET_IMAG`](https://cirq.readthedocs.io/en/latest/generated/cirq.KET_IMAG.html#cirq.KET_IMAG)
- [`cirq.KET_MINUS_IMAG`](https://cirq.readthedocs.io/en/latest/generated/cirq.KET_MINUS_IMAG.html#cirq.KET_MINUS_IMAG)
- [`cirq.KET_ZERO`](https://cirq.readthedocs.io/en/latest/generated/cirq.KET_ZERO.html#cirq.KET_ZERO)
- [`cirq.KET_ONE`](https://cirq.readthedocs.io/en/latest/generated/cirq.KET_ONE.html#cirq.KET_ONE)
- [`cirq.PAULI_STATES`](https://cirq.readthedocs.io/en/latest/generated/cirq.PAULI_STATES.html#cirq.PAULI_STATES)
- [`cirq.ProductState`](https://cirq.readthedocs.io/en/latest/generated/cirq.ProductState.html#cirq.ProductState)
- [`cirq.act_on`](https://cirq.readthedocs.io/en/latest/generated/cirq.act_on.html#cirq.act_on)
- [`cirq.JsonResolver`](https://cirq.readthedocs.io/en/latest/generated/cirq.JsonResolver.html#cirq.JsonResolver)
- [`cirq.measurement_keys`](https://cirq.readthedocs.io/en/latest/generated/cirq.measurement_keys.html#cirq.measurement_keys)
- [`cirq.parameter_names`](https://cirq.readthedocs.io/en/latest/generated/cirq.parameter_names.html#cirq.parameter_names)
- [`cirq.parameter_symbols`](https://cirq.readthedocs.io/en/latest/generated/cirq.parameter_symbols.html#cirq.parameter_symbols)
- [`cirq.quil`](https://cirq.readthedocs.io/en/latest/generated/cirq.quil.html#cirq.quil)
- [`cirq.QuilFormatter`](https://cirq.readthedocs.io/en/latest/generated/cirq.QuilFormatter.html#cirq.QuilFormatter)
- [`cirq.SupportsActOn`](https://cirq.readthedocs.io/en/latest/generated/cirq.SupportsActOn.html#cirq.SupportsActOn)
- [`cirq.SupportsConsistentApplyUnitary`](https://cirq.readthedocs.io/en/latest/generated/cirq.SupportsConsistentApplyUnitary.html#cirq.SupportsConsistentApplyUnitary)
- [`cirq.SupportsPauliExpansion`](https://cirq.readthedocs.io/en/latest/generated/cirq.SupportsPauliExpansion.html#cirq.SupportsPauliExpansion)
- [`cirq.trace_distance_from_angle_list`](https://cirq.readthedocs.io/en/latest/generated/cirq.trace_distance_from_angle_list.html#cirq.trace_distance_from_angle_list)
- [`cirq.ZerosSampler`](https://cirq.readthedocs.io/en/latest/generated/cirq.ZerosSampler.html#cirq.ZerosSampler)

Top level objects that are marked as deprecated and will be removed in coming releases:

 - cirq.QFT
 - cirq.final_wavefunction
 - cirq.has_mixture_channel
 - cirq.mixture_channel
 - cirq.subwavefunction
 - cirq.validate_normalized_state
 - cirq.wavefunction_partial_trace_as_mixture
 - cirq.SimulatesIntermediateWaveFunction
 - cirq.TrialResult
 - cirq.WaveFunctionSimulatorState
 - cirq.WaveFunctionStepResult
 - cirq.WaveFunctionTrialResult
 - cirq.google.engine_from_environment

A Huge Thank You to all our contributors for this release:

- AJ Hanus
- Abhik Banerjee
- Adam Zalcman
- Alexis Shaw
- Animesh Sinha
- Billy Lamberta
- Bálint Pató
- Craig Gidney
- Dave Bacon
- David Yonge-Mallo
- Dmytro Fedoriaka
- Doug Strain
- Henrique Silvério
- Kevin J. Sung
- KevinVillela
- Mark Daoust
- Matteo Pompili
- Matthew Harrigan
- Matthew Neeley
- MichaelBroughton
- Oliver O'Brien
- Orion Martin
- Peter Karalekas
- Ryan LaRose
- Samarth Vadia
- Seb Grijalva
- Shadab Hussain
- Shaswata Das
- Tanuj Khattar
- Tony Bruguier
- Yash Katariya
- Yusheng Zhao
- Zachary Crockett
- crystalzhaizhai
- karlunho
- smitsanghavi
- tonybruguier-google
- yourball

Full change list:

65abd007 releasing v0.9.0
2c0c4817 Fix quimb version checking (#3378)
ddb40716 Fix np.pad issue in numpy 1.16 (#3377)
67444ea2 Fixing sympy imports (#3376)
8d5a3af0 Improve GridQubit dictionary lookup performance 3x (#3375)
88026853 Un-invert B gate (#3373)
5029af4e Do not perform extra optimizations in "via B" decomposition (#3370)
0d961ad3 Python 3.8 support (#3365)
0bb9239d Change names of focused calibration protos for consistency. (#3369)
be1d024a Greedy router (#3360)
46f8df7d Extending types for symbol resolution fast pass-through (#3366)
fa80d4ca Add extensions to document public constants (#3367)
e852d58d Add cirq.StabilizerSampler (#3355)
b65e0b4e Adjust `Circuit.__add__` behavior to match `Circuit.__iadd__` (#3364)
83c1f234 Docs for listing jobs and programs (#3362)
fb164bb0 Adds cirq.num_cnots_required and cirq.to_special (#2892)
bba01532 Execute TODO to have the prob mass auto added (#3363)
fa995853 Add symmetric depol (#3361)
730cc242 Adding default values to op serializers and deserializers (#3280)
fa433c39 s|TrialResult|Result (#3344)
43aed78e ignore q in gridqubit ids (#3357)
e0a078af Fix NumPy 0.19 related issues (#3358)
89d33836 feat(cirq): Add greedy implementation of aligning 1-qubit, and 2-qubit gates optimizer (#2869)
37f5cb20 Generalize asymmetric depolarization channel to multiple qubits (#3262)
8a69e8e7 Make PauliString's key type generic (#3325)
4406b2db Various updates to automerge script deployment (#3334)
9bb96d2d adds pasqal pages to devsite (#3352)
b73a53b7 adding 3.7 to the tests (#3348)
7c63a42d Added Moment operation at (#3339)
4298a97f Refactor to_resolvers to use to_sweeps (#3343)
77eed438 added NamedQid and GridQid to the qudit concept page (#3338)
64939e53 Explaining Engine API access (#3337)
01058084 Add methods for converting dict to product or zip sweep and deprecate implicit cartesian product (#3333)
b5a42690 pygment 2.6.1 to fix readthedocs (#3336)
85114262 Moving style.md to the developer documentation (#3335)
896c03ad Add ActOnStabilizerCHFormArgs (#3326)
d95682b8 Implement cphase (#3332)
c2c7d609 Automerge bot on GCP (#3317)
1a3c53cc Fix link to RFC process in CONTRIBUTING.md (#3331)
11933d1a Improve parameter-related types and documentation (#3330)
946665d1 Change _book.yaml to point to /reference/python (#3328)
50eba00d Add TensorProductState, a state-vector-like object (#3171)
b0f42a1e List Engine jobs (#3322)
a0247877 Update book for api gen changes (cl/331666270) (#3321)
dd3df775 Change MutablePauliString from private to public (#3299)
bfedcbca List programs (#3320)
0f29faeb cleanup engine docstrings (#3319)
c53ef33e Improve initial_state handling for CliffordTableau and StabilizerStateChForm (#3309)
20df07e7 Add cirq.QubitPermutationGate (#3298)
054fa07e Add CPMG to T2 experiment (#3255)
e2f1ec54 Add docs for batched_result (#3314)
01ae4726 Implement speckle purity benchmarking as part of grid XEB (#3291)
a98808a6 Add run_batch to Sampler and QuantumEngineSampler (#3265)
09dc1782 moving cirq-unstable publishing to Github Actions (#3311)
c652c88c Update gates.ipynb (#3312)
6b1422a4 Add parameter_names and parameter_symbols protocols. (#3273)
ae590932 Adjust docs for Getting started guide (#3307)
f0666bfa Adding documentation on Request for proposals (#3097)
dca2cb4e Fix a bug in validating computational basis limits (#3306)
55502f1a Split right multiplication into separate methods in StabilizerStateCHForm (#3259)
ecd53266 Add batched_results() to retrieve BatchResult (#3303)
61321290 Add Moment.with_operations and use in Circuit.batch_insert_into (#3282)
60b4ad30 Fix command-line engine start up guide (#3304)
e61e277a Add information on downloading historical results (#3300)
a97479e9 Add a few extra links to documentation (#3301)
0c17bc95 Add information about batching restrictions (#3296)
0fc057a8 Update documentation on bell_inequality.py example (#3281)
e04187cd Quantum Engine documentation (#3283)
1a41835c Add more information about gates and best practices (#3287)
a62ed8be removing readthedocs.io references (#3294)
65876a9b fix hanging docs build + bad cleanup logic (#3284)
1699cb33 Minimum required version of quimb. (#3272)
431d986b Add SupportsPauliExpansion (#3270)
39e6fb8a docstrings for type aliases in devsite API docs (#3275)
749468b0 Update book/index (#3268)
52a2c499 Give mypy a hint (#3271)
898a1ff9 Add allow_decompose flag on has_channel (#3249)
77d01700 Fix copyright notes: Google LLC -> The Cirq Developers (#3264)
40413621 Added qid version of Named Qubit (#3187)
e0fbadcd [automerge/cirqbot] paging for PR events (#3251)
dbf0bcf1 Calibration proto fixes (#3261)
b38b8d16 Add shortcut for get_engine_calibration (#3258)
df755d9f Use num_qubits protocol in ActOnCliffordTableauArgs (#3260)
3a08c52d Add protos for Focused Calibration (#3222)
2a4222e0 Fix documentation of [Engine, EngineProgram].run_batch (#3254)
ac21df5f Fixing a bunch of typos (#3252)
826db476 [qpolish] dev-site & readthedocs hybrid (#3227)
140fb95b Add pow function to arg_func_lang (#3218)
a77bec69 Feature request template (#3236)
b9c47029 Upgrade to sphinx 3.2.* and fix warnings (#3247)
1e2c30e4 Add get_engine_device shortcut (#3225)
3e008964 A example of Qec using Shor's Code (#2922)
656e3887 Escape special characters in Jupyter circuit diagram (#3221)
29e6c524 Add JsonResolver mypy type for custom json resolvers (#3223)
aff27b8b Add Moment.__sub__ and generalize Moment.__add__ (#3216)
72c2a9ff Minor Correction to Dev Docs. (#3217)
d244bf71 Disable cirq v1 api docs (#3215)
1aabcb7d Add initial support for converting Quil programs into Cirq circuits (#3211)
193c35d3 Add jupyter-compatible repr for SerializableDevice (#3207)
b878d061 Add missing factor of pi to parameterized Quil gate output (#3206)
0caaeb59 Remove cirq v1 programs from namespace (#3204)
9de43905 Rewrite sympy in 20 lines (#3205)
059006d9 Qc render fix (#3186)
4bab2d2f Approximately equal circuits with symbols not detected by cirq.approx_eq (#3195)
3c7fc5da Document matrices for parity gates (#3199)
4e9681fa Fix docs build (#3201)
143ac083 Quimb Tensor Network Simulators (#3129)
4539bb9c Adding Pasqal documentation (#3193)
335aba84 Cosmetics: e.g. vs i.e. (#3191)
d8486111 [Pasqal updates] Adding PasqalVirtualDevice (#3181)
cf272309 Fix signs of rotation gates in gate tutorial (#3180)
b21baea2 [Pasqal updates] Updated gate set (#3160)
4f30b573 Fixed Issue #3178 (#3179)
f3acfbdd Adding a DFE Jupyter notebook (#2932)
c5584c08 adding rstcheck for rst files (#3177)
2bc99732 Fix readme section headers (#3176)
53fe161b fixing broken deprecation namings (#3174)
d16f3a16 Preserve (and resolve) tags when resolving TaggedOperation (#3172)
3577ea2e Add Hidden Shift Algorithm example (#3052)
a7a8689b cirq-dev and other updates to README.rst (#3167)
75e5f749 Unit test for Clifford check skipping multi-qubit unitaries (#3168)
7bf16e1b Use device instead of gateset validation in ZerosSampler (#3142)
6f24531b Test the right order finder (#3166)
7a4ccaf2 Skip unitary in Clifford check (#3165)
09529581 Remove q from calibrations.py (#3163)
74c0aa82 Add get_engine and deprecate engine_from_environment (#3151)
3076bbad [Pasqal updates] Removing ThreeDGridQubit (#3161)
a7b13170 Adding Quantum Chess tutorial (#3162)
a16824f7 CI check for uncommitted generated proto files (#3159)
4bf14c18 Fix calibration metric names in docs (#3155)
65f2b16e fix bug in deprecated collapse_wavefunction (#3156)
ea20a181 Adding documentation about big endian values (#3146)
d1b374ca checkout@v1 to v2 (#3158)
4f20b008 [Pasqal updates] PasqalDevice class generalization (#3141)
4abff182 Propose a bug report issue (#3119)
ee35ee98 Remove ProtoVersion.V1 from Engine (#3147)
88779d48 Create double_val in oneof for program (#3140)
8ad51869 get_engine_sampler (#2767)
8ccca1bd Modify PointOptimizer to handle multiple modified gates acting on the same qubit in a moment (#3016)
12a2a9a8 std dev on fidelity (#2977)
8afb02c4 Add ZerosSampler (#2912)
b3728aaf release process nits (#3137)
72808f36 [Pasqal updates] New qubit classes (#3133)
8071b0cb Remove XMON as engine default (#3138)
12492761 Add docs for circuit batching (#3134)
fb9fbac0 Add ActOnCliffordTableauArgs. Support it in _act_on_ for common gates and measurements. (#3063)
adc89646 Bump protobuf requirement to 3.12.x (#3132)
c869e0e5 Support adding numpy arrays to GridQubits (#3131)
190e842b Add getitem to EngineJob (#3128)
1a6c6f6a Add grid parallel two-qubit XEB (#2834)
62ef7f7a Fix some test incompatibilities with latest numpy (#3107)
b21294ba Add batch support to cirq Engine client (#3114)
df52d1c6 Add KakDecomposition._decompose_ by fixing factor of 2 error in exp(PauliString) (#3125)
4e444468 Add MeasurementGate.with_key to change measurement key (#3123)
b37f2260 Improve docstrings for controlled common gate overrides (#3117)
76472fdb Add a code of conduct (#3118)
a06be715 Defensively copy state vector in simulator (#3115)
a610aab5 Only override control when global phase is zero (#3113)
5934b5a0 Defensively copy density matrices in simulator (#3109)
bbd8a2d7 Change Operation.with_qubits return type to match self type (#3112)
7cfef7ac Preserve external simulator recommendations. (#3108)
f3fec914 Expose methods in contrib.noise_models (#3102)
a69b82f0 Reduce numpy version
d75467de Implement unitary protocol for linear combinations (#3096)
b0a4599a Fix split_into_unitary_then_general not spreading blocks across operation (#3095)
037afff4 Fix cirq.Simulator assuming a reset is safe to cache before sampling (#3093)
b0b398e0 Add _circuit_diagram_info_ to cirq.PauliString (#3094)
7f0bb626 Api builds (#3090)
c866d236 Fix Quirk import extra gates bug
d3ce7cc4 Fix flakes in random_circuit_test (#3084)
2b5e1766 Add generated code for batch.proto (#3086)
f55090a1 Support multi-qubit measurement in plot_state_histogram (#3054)
20fb7175 [SVG] Noise hack and font fix (#3076)
e1e00384 Make LinearDict json serializable (#3072)
c69af97e Fix build-doc github action failure (#3082)
8cc7d93e Add Circuit.zip method (#3075)
2b8b0851 Fix IdentityGate.on_each failing when given a qubit that is iterable (#3036)
03a7dc82 Disentangle MS gate and XXPowGate.  (#3015)
d998b3af Add Batched requests to Google's cirq messages (#3064)
4860f5c1 Add missing methods to cirq namespace (#3070)
369ed548 Use FromString classmethod for protos (#3066)
d9c02211 Add .gitattributes file to hide proto generated code in PRs (#3065)
7191cb57 Adds pylint on only changed files. (#3038)
008eab47 Fix VirtualTag (#3051)
caab356e Fix methods missing from doc strings (#3048)
eb4ad794 Add a docstring to testing default gate domain constant (#3047)
fd625307 Fix empty gate domain problem in random_circuit (#3037)
b45b7ef4 Heed deprecation notice for has_mixture_channel (#3040)
e301b404 Add support for monte carlo channel simulation (quantum trajectories) (#3043)
79d83e04 Add _mixture_ support to Controlled{Operation,Gate} (#3042)
0068c4ea Deprecate QFT to qft (#3039)
9f0b49b5 Add increment proto build and use in CI (#3012)
804c8e56 Deprecate mixture_channel in favor of just mixture (#3026)
28962e6d Updates random_circuit for single qubit circuits (#3029)
127fdae8 Fix Gate.on_each failing when a Qid class has an __iter__ method (#3030)
e9ac2ba2 Deprecation: State_vector not wavefunction, wave_function, or state. (#3022)
e697284a Add `with_probability` modifier to Gate and Operation (#3024)
a344fb71 Add act_on protocol (#3019)
77efcbc5 Add support for PhasedXZ in EjectZ optimizer (#2951)
36314604 Fix local lint warnings in text_diagram_drawer.py (#3025)
f48e0c61 ContextManager for testing logs (#3009)
5c76c2c3 Generalize `measurement_key` to `measurement_keys` protocol (#2944)
70dc5eff No longer need to install asteroid in CI
505ee1f6 Bump pytest-asyncio version to remove warning (#3014)
93ecd240 [SVG Circuits] Give up gracefully on gates with big labels (#3007)
5d6b8bc1 Fix an equation which does not display correctly in nbsphinx. (#3008)
1d21e960 Fixes obvious typo (#3005)
e907109a Update contributing markdown links
6d72b981 Fix some documentation for engine
3d645b7e Enable serialization of non-GridQubits. (#2966)
6bdcb1c8 Initial T2 experiment (#2725)
c7a8c190 Add the release procedure to the markdown file in cirq (#2992)
17e27e6e Add timeout to engine object (#2996)
8e30cf68 Add tests for module wrapping in _compat
047421d9 set __dict__ when wrapping module
e5af689f Fix PauliString exponentiation (#2989)
f532a862 Harden arg function serialization
03a91feb Enforce argument types in engine client
a98041d0 First iteration of the outputting to Quil. (#2903)
4a0ded7c Add TwoQubitDiagonalGate  (#2891)
f0be329e Doctest fix. (#2987)
32c769ff Make circuit rendering of swap-like gates consistent (#2945)
502a5f34 Decompose cphase to two fSim gates (#2955)
6aa0a025 Update protobuf version
720ea341 Pipe seed into quantum teleportation example
2899c1f5 Update asteroid version (#2976)
78fc4c22 Cleanup TODOs and corresponding Github issues
0915ac20 Fix Problem with Y gates in Clifford Simulator (#2960)
8e980fd0 Bump version of master to 0.9.0.dev


