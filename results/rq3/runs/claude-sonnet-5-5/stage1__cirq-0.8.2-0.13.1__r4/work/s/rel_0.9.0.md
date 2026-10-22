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


