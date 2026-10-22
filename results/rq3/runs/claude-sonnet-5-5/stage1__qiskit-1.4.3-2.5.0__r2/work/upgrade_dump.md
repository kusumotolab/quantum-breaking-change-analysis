## releasenotes/notes/2.0/64-bit-only-4132f330ec7804b3.yaml [upgrade]
  - |
    Qiskit no longer supports Linux i686 and 32 bit Windows. Starting in Qiskit
    2.0 a 64 bit platform is needed to run Qiskit. The user base for 32bit
    architectures is relatively small and as Qiskit continues to focus on
    improving performance to handle the increased scale in the complexity
    of quantum computing hardware maintaining support for 32 bit platforms
    is proving increasingly difficult. This coupled with the larger
    scientific/numeric Python community's trend away from 32 bit platform
    support maintaining support for 32bit platforms is no longer viable.
    Qiskit 1.x will still continue to support 32 bit platforms, but starting
    in this 2.0.0 release Qiskit no longer supports these platforms, will
    not publish pre-compiled binaries for these platforms any longer, and
    there is no longer any guarantee of being able to build from source on
    32 bit platforms.

## releasenotes/notes/2.0/add-bit-register-rust-979dd113aefb3563.yaml [upgrade_circuits]
  - |
    :class:`.Bit` and :class:`.Register` as well as their subclassess are no
    longer guaranteed to be comparable using ``is`` checks, due to conversions to
    and from Python which may re-allocate each instance exposed to Python.
  - |
    :class:`.Bit` and :class:`.Register` (and their subclasses) can no longer be
    subclassed.  This was never intended to be supported behavior, and doing so
    would cause unspecified behavior in Qiskit.  It is no longer possible to do
    this as an implementation detail of the classes.
  - |
    It is no longer possible to create instances of the base :class:`.Bit` and
    :class:`.Register` classes is no longer possible. Directly instantiating
    these classes was clearly documented as something that was **not** supported
    and being able to do it was was just an implementation artifact of how the
    class heirarchy in previous releases. Starting in this release it is no longer
    possible to do this.

## releasenotes/notes/2.0/boolean_expression_update-39c19edbbe71ba0d.yaml [upgrade_circuits]
  - |
    The :class:`.PhaseOracle` no longer relies on the `tweedledum` library
    but might not be synthesized as effectively as before.
    :class:`.BitFlipOracleGate` was added as an alternative to
    directly synthesizing :class:`.BooleanExpression`, as this
    class is removed in Qiskit 2.0. A :class:`.PhaseOracleGate`
    was added and will replace :class:`.PhaseOracle` in Qiskit 3.0.

    The interface of :class:`.PhaseOracle` was simplified; it no longer
    accepts a `synthesizer` parameter, and the `expression` parameter
    can only be a string; `ClassicalElement` has been deprecated in Qiskit 1.4.

    :class:`.PhaseOracle` is used exactly as before:
    
    .. code-block:: python
      
      from qiskit.circuit.library.phase_oracle import PhaseOracle
      bool_expr = "(x0 & x1 | ~x2) & x4"
      oracle = PhaseOracle(bool_expr)
      print(oracle)
    
    .. code-block:: text

      q_0: ─o──■──■─
            │  │  │ 
      q_1: ─┼──o──■─
            │  │  │ 
      q_2: ─o──o──┼─
            │  │  │ 
      q_3: ─■──■──■─
                      

## releasenotes/notes/2.0/bump-msrv-f655886d03b493f2.yaml [upgrade]
  - |
    The minimum supported Rust version for building Qiskit from source is now
    1.79. This has been raised from the previous minimum supported Rust
    version of 1.70 in the Qiskit 1.x release series.

## releasenotes/notes/2.0/cc-gate-fidelity-bde7a01dc8c56e29.yaml [upgrade]
  - |
    Increased the minimum threshold for when gates are assumed to be the identity in
    :class:`.RemoveIdentityEquivalent` from machine epsilon to ``1e-12`` to
    account for round-off errors in the fidelity calculation and for consistency with the
    other classes, such as :class:`.CommutationAnalysis` and :class:`.TwoQubitWeylDecomposition`.
  - |
    Updated the metric used to check commutations in :class:`.CommutationChecker`.
    Two gates are assumed to commute if the average gate fidelity of the commutation is
    above ``1 - 1e-12``. This value is chosen to account for round-off errors in the
    fidelity calculation and for consistency with :class:`.RemoveIdentityEquivalent` and
    :class:`.TwoQubitWeylDecomposition`. See the class docstring for more information.

## releasenotes/notes/2.0/closes_12345-2356fd2d919e3f4a.yaml [upgrade_circuits]
  - |
    The method :meth:`.QuantumCircuit.measure_active` has changed the name of the classical register it creates,
    as the previous name conflicted with an OpenQASM reserved word. Instead of ``measure``, it is now called ``meas``,
    aligning with the register name used by :meth:`~.QuantumCircuit.measure_all`.

## releasenotes/notes/2.0/closes_12361-d3ea2c442a4a74a7.yaml [upgrade_visualization]
  - |
    The ``idle_wires`` parameter in all circuit drawers has been extended with a new option, ``"auto"``, which is now
    the default behavior. If you still want to display wires without instructions, explicitly set ``idle_wires=True``.

    When set to ``"auto"``, the behavior is as follows:
    - If the circuit has a defined ``.layout`` attribute, ``idle_wires`` is automatically set to ``False`` (hiding idle wires).
    - Otherwise, ``idle_wires`` remains ``True`` (showing all wires, as previous default).

    Here an example. A circuit without a layout, using ``idle_wires="auto"``:

    .. code-block:: text

      qr_0: ────────
            ┌───┐┌─┐
      qr_1: ┤ H ├┤M├
            └───┘└╥┘
      cr_0: ══════╬═
                  ║
      cr_1: ══════╩═

    Once a layout is applied, ``idle_wires="auto"`` sets ``idle_wires`` to ``False``, hiding idle wires:

    .. code-block:: text

                ┌───┐┌─┐
      qr_1 -> 1 ┤ H ├┤M├
                └───┘└╥┘
          cr_1: ══════╩═

    If you want to display all wires in a laid-out circuit, set ``idle_wires=True`` explicitly:

    .. code-block:: text

           qr_0 -> 0 ────────
                     ┌───┐┌─┐
           qr_1 -> 1 ┤ H ├┤M├
                     └───┘└╥┘
      ancilla_0 -> 2 ──────╫─
                           ║
               cr_0: ══════╬═
                           ║
               cr_1: ══════╩═

    As quantum computers scale to more qubits, even small circuits can produce large circuit representations after
    transpilation. The ``"auto"`` setting helps improve readability by hiding unnecessary wires when possible.

## releasenotes/notes/2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml [upgrade_circuits]
  - |
    :meth:`.DAGCircuit.control_flow_op_nodes` now always returns a list, even if empty.  Previously,
    it returned ``None`` if empty, and never returned the empty list, which required special handling.
    If you need to explicitly test for emptiness in both Qiskit 1.x and 2.x, you can do::

      control_flow_nodes = dag.control_flow_op_nodes()
      if not control_flow_nodes:
          # There are no control-flow nodes.
          pass

## releasenotes/notes/2.0/default-routing-e63e1bf5a1a78891.yaml [upgrade_transpiler]
  - |
    The :ref:`routing plugin stage <transpiler-preset-stage-routing>` name ``default`` is
    now reserved for the Qiskit built-in plugin of the same name.
  - |
    The default :ref:`routing plugin stage <transpiler-preset-stage-routing>` is now
    ``"default"``.  In Qiskit 2.0, this is simply an alias for the previous default ``"sabre"``.
    The underlying default algorithm may change over the course of the Qiskit 2.x series for some or
    all targets, but you can always set ``routing_method="sabre"`` explicitly to maintain
    the current behavior.

## releasenotes/notes/2.0/default-translation-stage-9d0335e354751af0.yaml [upgrade_transpiler]
  - |
    The :ref:`translation plugin stage <transpiler-preset-stage-translation>` name ``default`` is
    now reserved for the Qiskit built-in plugin of the same name.
  - |
    The default :ref:`translation plugin stage <transpiler-preset-stage-translation>` is now
    ``"default"``.  In Qiskit 2.0, this is simply an alias for the previous default ``"translator"``.
    The underlying default algorithm may change over the course of the Qiskit 2.x series for some or
    all targets, but you can always set ``translation_method="translator"`` explicitly to maintain
    the current behavior.

## releasenotes/notes/2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml [upgrade_misc]
  - |
    The ``deprecate_function`` and ``deprecate_arguments`` decorators had been deprecated since 0.24, released
    on May 2023, and have been removed in 2.0.
    Current :func:`deprecate_func`` replaces ``@deprecate_function`` and current
    :func:`deprecate_arg` replaces ``@deprecate_arguments``.

## releasenotes/notes/2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml [upgrade_transpiler]
  - |
    The deprecated transpiler passes ``ASAPSchedule``, ``ALAPSchedule``,
    ``DynamicalDecoupling``, and ``AlignMeasures`` have been removed. These
    passes were marked as deprecated. They have been replaced by the
    :class:`.ALAPScheduleAnalysis`, :class:`.ASAPScheduleAnalysis`,
    :class:`.PadDynamicalDecoupling`, and :class:`.ConstrainedReschedule`
    passes respectively which can be used instead.

## releasenotes/notes/2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml [deprecations_circuits]
  - |
    The deprecated :attr:`.QuantumCircuit.duration` attribute was not removed
    in this release as originally planned, it will be removed as part of the
    Qiskit 3.0.0 release instead. This functionality has been superseded
    by the :meth:`.QuantumCircuit.estimate_duration` method which should be used
    instead.

## releasenotes/notes/2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml [deprecations_transpiler]
  - |
    The deprecated :attr:`.DAGCircuit.duration` attribute was not removed
    in this release as originally planned, it will be removed as part of the
    Qiskit 3.0.0 release instead. This functionality has been superseded
    by the :meth:`.QuantumCircuit.estimate_duration` method which should be used
    instead.

## releasenotes/notes/2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml [upgrade]
  - |
    :meth:`.BlueprintCircuit.copy_empty_like` now returns an empty :class:`.QuantumCircuit` 
    with the same number of qubits/clbits and the same metadata as the original circuit, instead 
    of a :class:`.BlueprintCircuit`. This change is to mitigate unexpected behavior where dealing 
    with an "empty" copy of a blueprint circuit would re-build the circuit data.
    Note that :meth:`.BlueprintCircuit.copy` still returns a :class:`.BlueprintCircuit`.
    Related: `#13535 <https://github.com/Qiskit/qiskit/issues/13535>`__

## releasenotes/notes/2.0/fix-mcmt-to-gate-ec84e1c625312444.yaml [upgrade_synthesis]
  - |
    The plugins for :class:`.LinearFunction` no longer raise an error if another object
    than :class:`.LinearFunction` is passed into the ``run`` method. Instead, ``None`` is 
    returned, which is consistent with the other plugins. If you relied on this error being raised,

## releasenotes/notes/2.0/fixes_11379-4c4d6d71213a1c8c.yaml [upgrade_circuits]
  - |
    Converting a quantum circuit to a gate with :func:`.converters.circuit_to_instruction` fails properly when given
    circuit contains control flow instructions.

## releasenotes/notes/2.0/fixes_13858-2dacfc0431c1a6ea.yaml [upgrade_synthesis]
  - |
    The ``atomic_evolution`` argument to :class:`.ProductFormula` (and its
    subclasses :class:`.QDrift`, :class:`.LieTrotter` and :class:`SuzukiTrotter` ) 
    has a new function signature. Rather than taking some Pauli
    operator and time coefficient and returning the evolution circuit, the new
    function takes in an existing circuit and should append the evolution of the
    provided Pauli and given time to this circuit. This new implementation
    benefits from significantly better performance.

## releasenotes/notes/2.0/followup_13150-5bd0c77248601e1a.yaml [deprecations_circuits]
  - |
    The Multiple-Control-Multiple-Target in :class:`~qiskit.circuit.library.generalized_gates.MCMT` is now deprecated
    and replaced by :class:`.MCMTGate`, which is a proper :class:`.Gate` subclass. Using
    a gate instead of a circuit allows the compiler to reason about the object at a higher
    level of abstraction and allows for multiple synthesis plugins.
  

## releasenotes/notes/2.0/improve-hls-pass-620389dde24e9707.yaml [upgrade_transpiler]
  - |
    In the case that neither a target nor a set of basis gates are specified,
    the :class:`.HighLevelSynthesis` transpiler pass synthesizes circuits with
    annotated operations with fewer layers of wrappings than before (this happens,
    for instance, for the circuit produced by :func:`.multiplier_cumulative_h18`).

## releasenotes/notes/2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml [upgrade_transpiler]
  - |
    The keyword argument ``property_set`` is now reserved in :meth:`.BasePassManager.run`, and
    cannot be used as a ``kwarg`` that will be forwarded to the subclass's conversion from the
    front-end representation to the internal representation.

## releasenotes/notes/2.0/private-add_control-2367872c0f7136c4.yaml [upgrade_circuits]
  - |
    The internal function ``qiskit.circuit.add_control.add_control`` was removed, as it is not part of the
    public API. It had fragile preconditions to uphold and was a common source of bugs. Uses of ``add_control(SomeGate(...), ...)``
    should change to ``SomeGate(...).control(...)`` using :meth:`.Gate.control` instead, which is far safer.

## releasenotes/notes/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml [upgrade_qpy]
  - |
    The :func:`.qpy.load` function can now raise a
    :class:`.MissingOptionalLibrary` exception if a QPY v10, v11, or v12
    payload is passed in that is using symengine symbolic expressions
    and symengine is not installed. Or if sympy is not installed for any
    other QPY payload < v13. In the Qiskit 1.x releases symengine and sympy
    were always guaranteed to be installed, but starting in 2.x this is no
    longer a hard requirement and may only be needed if you're deserializing a QPY
    file that was generated using symengine. Parsing these QPY payloads
    requires symengine (0.11.0 or 0.13.0) as it's usage is baked into the
    format specification for QPY v10, v11, and v12 so if the payload requires
    it there is no option but to install a compatible version of symengine.
    Similarly, sympy was was used for :class:`.ParameterExpression` encoding
    for all QPY versions from 1 through 12.
  - |
    The minimum QPY compatibility version, :attr:`.QPY_COMPATIBILITY_VERSION`,
    has been raised to 13 from 10 in the 1.x release. This version controls
    the minimum version of QPY that can be emitted by the :func:`.qpy.dump`
    function. This means :func:`.qpy.dump` can only emit QPY v13 and v14
    in this release. QPY v13 is still compatible with Qiskit 1.3.x and 1.4.x
    which means payloads can be generated in Qiskit 2.x that can be loaded
    with the Qiskit 1.x release series still.

    This change was necessary as QPY versions 10 through 12 requires either
    the sympy and symengine libraries to generate a serialization for
    :class:`.ParameterExpression` objects, but in Qiskit 2.x neither library
    is required for the :class:`.ParameterExpression` object.

## releasenotes/notes/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml [upgrade_circuits]
  - |
    The :meth:`.ParameterExpression.sympify` method can now raise a
    :class:`.MissingOptionalLibrary` exception if ``sympy`` is not installed.
    In the Qiskit 1.x releases sympy was always guaranteed to be installed,
    but starting in 2.x this is no longer a hard requirement and may only be
    needed if you are using this method. As this functionality explicitly
    requires ``sympy`` you will need to ensure you have ``sympy`` installed
    to use the method.

## releasenotes/notes/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml [upgrade_visualization]
  - |
    The :func:`.array_to_latex` and :meth:`.Operator.draw` methods can now
    raise a :class:`.MissingOptionalLibrary` exception if the ``sympy``
    library is not installed. In the Qiskit 1.x releases symengine and sympy
    were always guaranteed to be installed, but starting in 2.x this is no
    longer a hard requirement. The latex visualization for a matrix relies
    on the sympy library, so if you're using this functionality you should
    ensure that you have sympy installed.

## releasenotes/notes/2.0/removal_13022-13f237b337e3d5fb.yaml [upgrade_circuits]
  - |
    The deprecated argument ``.dag`` for :class:`.DAGNode` and its subclasses :class:`.DAGOpNode`,
    :class:`.DAGOutNode`, and :class:`.DAGInNode`.  ``dag`` was optional parameter when constructing
    these objects that was unused and ignored since the 1.3.0 release. The parameter was deprecated
    in 1.4 and has now been is removed.

## releasenotes/notes/2.0/remove-assemble-2d5d9cea4ca504f5.yaml [upgrade_misc]
  - |
    The ``assemble`` function and related capabilities (contained in the ``assembler`` module)
    have been removed from the codebase following their deprecation in Qiskit 1.2. 
    ``assemble`` was used to generate ``Qobj`` in the context of the
    deprecated  ``BackendV1`` workflow. The conversion is no longer necessary as the
    transpilation and primitives pipeline handles quantum circuits directly, rendering the 
    ``Qobj`` obsolete.

    The removal includes the following public API components:

      * ``qiskit.compiler.assemble`` function
      * ``qiskit.assembler.assemble_circuits`` function
      * ``qiskit.assembler.assemble_schedules`` function
      * ``qiskit.assembler.disassemble`` function
      * ``qiskit.assembler.RunConfig`` class
      * ``qiskit.circuit.Instruction.assemble`` method

## releasenotes/notes/2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml [upgrade_providers]
  - |
    The ``configuration`` method of :class:`.BasicSimulator` has been removed following its deprecation
    in Qiskit 1.3. This method returned a ``BackendConfiguration`` instance, and this class was
    part of the deprecated ``BackendV1`` workflow. The individual configuration elements 
    can be retrieved directly from the backend or from the contained :class:`.Target` instance ``(backend.target)``.

  - |
    The ``run_experiment`` method of :class:`.BasicSimulator` has also been removed. This method took an instance
    of the ``QasmQobjExperiment`` class as an input argument, and the class has been deprecated since Qiskit 1.2.

## releasenotes/notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml [upgrade_transpiler]
  - |
    The following deprecated uses of the ``BackendProperties`` object in the transpilation
    pipeline have been removed in Qiskit 2.0:

    * ``backend_properties`` input argument in :func:`.transpile`
    * ``backend_properties`` input argument in :class:`.PassManagerConfig`
    * ``backend_properties`` input argument in :func:`.generate_preset_pass_manager`
    * ``backend_properties`` input argument in :func:`.generate_routing_passmanager`
    * ``backend_properties`` input argument in :func:`.generate_translation_passmanager`
    * ``backend_properties`` input argument  :meth:`.Target.from_configuration`

    The following passes have also been updated to only accept a ``target`` instead of:
  
    * ``backend_prop`` input argument in :class:`.DenseLayout`
    * ``properties`` input argument in :class:`.VF2Layout`
    * ``properties`` and ``coupling_map`` input arguments in :class:`.VF2PostLayout`
    * ``backend_props`` input argument in :class:`.UnitarySynthesis`

    The ``BackendProperties`` class has been deprecated since Qiskit 1.2, as it was part
    of the BackendV1 workflow. Specific instruction properties such as gate errors or 
    durations can be added to a :class:`.Target` upon construction through the 
    :meth:`.Target.add_instruction` method, and communicated to the relevant transpiler

## releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_providers]
  - |
    The ``BackendV1`` model has been removed following its deprecation in 
    Qiskit 1.2.0. This includes the ``BackendV1`` class as well as related
    modules and utils, as they have been superseded by the :class:`.BackendV2` 
    model. The list of removed items includes:

    * ``BackendV1`` class: the core of the removed model

    * All elements in `qiskit/providers/models`, as they were used to represent 
      components of the ``BackendV1`` model:

        * ``BackendConfiguration``
        * ``BackendProperties``
        * ``BackendStatus``
        * ``QasmBackendConfiguration``
        * ``PulseBackendConfiguration``
        * ``UchannelLO``
        * ``GateConfig`` 
        * ``PulseDefaults`` 
        * ``PulseQobjDef``
        * ``Command``
        * ``GateProperties``  
        * ``Nduv``    
        * ``JobStatus``: This class has been superseded by the more widely used :class:`.JobStatus`
        * ``PulseDefaults``

    * ``BackendV2Converter`` class: used to convert from ``BackendV1`` to :class:`.BackendV2` 

    * ``convert_to_target`` function: used to build a :class:`.Target` instance from 
      legacy ``BackendV1`` components (such as ``BackendConfiguration`` or ``BackendProperties``)

    * ``BackendPropertyError`` and ``BackendConfigurationError``: exceptions linked to removed classes


## releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_primitives]
  - |
   As a consequence of the removal of the ``BackendV1`` model, the :class:`.BackendSamplerV2` and 
   :class:`.BackendEstimatorV2` classes no longer accept inputs of type ``BackendV1`` in their 
   ``backend`` input argument.


## releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler]
 - | 
   As a consequence of the removal of the ``BackendV1`` model, the accepted input types of the following 
   transpiler objects have been updated:
   
    * The :func:`.generate_preset_pass_manager` and :func:`.transpile` functions no longer accept inputs of
      type ``BackendV1`` in their ``backend`` input argument.
    
    * The :meth:`.Target.from_configuration` method no longer accepts a ``backend_properties`` argument

    * The :meth:`.Target.target_to_backend_properties` method has been removed


## releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_visualization]
  - |
   As a consequence of the removal of the ``BackendV1`` model, the :func:`.plot_gate_map`,  :func:`.plot_error_map`
   and :func:`.plot_circuit_layout` functions no longer accept inputs of type ``BackendV1`` in their 
   ``backend`` input argument.


## releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]
  - |
    The ``Qobj`` structure and related classes, deprecated in Qiskit 1.2.0,
    have been removed. They were introduced as part of the ``BackendV1``
    workflow and are no longer necessary for interacting with :class:`.BackendV2` backends.
    This removal includes:

    *    ``QobjExperimentHeader``
    *    ``QobjHeader``
    *    ``QasmQobj``
    *    ``QasmQobjInstruction``
    *    ``QasmQobjExperimentConfig``
    *    ``QasmQobjExperiment``
    *    ``QasmQobjConfig``
    *    ``QasmExperimentCalibrations``
    *    ``GateCalibration``
    *    ``PulseQobj``
    *    ``PulseQobjInstruction``
    *    ``PulseQobjExperimentConfig``
    *    ``PulseQobjExperiment``
    *    ``PulseQobjConfig``
    *    ``QobjMeasurementOption``
    *    ``PulseLibraryItem``

  - |
    The :class:`.MeasLevel` and :class`.MeasReturnType` classes, previously defined in 
    ``qobj/utils.py``, have been migrated to ``result/models.py`` following the removal
    of the ``qobj`` module. These classes were not part of the public API. 
    The import path has been updated 
    from: ``from qiskit.qobj.utils import MeasLevel, MeasReturnType`` to: 
    ``from qiskit.result import MeasLevel, MeasReturnType``.

  - |
    The use of positional arguments in the constructor of :class:`.Result` has been disabled.
    Please set all arguments using kwarg syntax, i.e: ``Result(backend_name="name", ....)``.
    In addition to this, the ``qobj_id`` argument will no longer be used in the construction
    of the :class:`.Result` internals. It is still possible to set ``qobj_id`` as a

## releasenotes/notes/2.0/remove-circuit-cruft-30740668cf2f04e0.yaml [upgrade_circuits]
  - |
    The :class:`.QuantumCircuit` methods:

    * ``cast``
    * ``cbit_argument_conversion``
    * ``cls_instances``
    * ``cls_prefix``
    * ``qbit_argument_conversion``

    have been removed, following their deprecation in Qiskit 1.2.  These methods were internal
    helper functions, and never intended to be public API.  No replacement is provided.

## releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]
  - |
    The deprecated attributes for :class:`~qiskit.circuit.Instruction` and :class:`.Gate`: ``duration`` and ``unit`` have been removed. This includes
    setting the ``unit`` or ``duration`` arguments for any :class:`qiskit.circuit.Instruction`
    or subclass. These attributes were deprecated in Qiskit 1.3.0 and 
    were used to attach a custom execution
    duration and unit for that duration to an individual instruction. However,
    the source of truth of the duration of a gate is the :class:`.BackendV2`
    :class:`.Target` which contains the duration for each instruction supported
    on the backend. The duration of an instruction is not something that's
    typically user adjustable and is an immutable property of the backend. If
    you were previously using this capability to experiment with different
    durations for gates you can mutate the
    :attr:`.InstructionProperties.duration` field in a given :class:`.Target` to
    set a custom duration for an instruction on a backend (the unit is always in
    seconds in the :class:`.Target`).
  - |
    The deprecated attribute for :class:`qiskit.circuit.Instruction` and :class:`.Gate`: ``condition`` has been
    removed. These attributes were deprecated in the 1.3.0 release.
    This functionality has been superseded by the :class:`.IfElseOp` class
    which can be used to describe a classical condition in a circuit.
  - |
    The deprecated methods for :class:`~qiskit.circuit.Instruction` and :class:`.Gate`: ``c_if`` and ``condition_bits``
    have been removed. These methods were deprecated in the 1.3.0 release.
    This functionality has been superseded by the :class:`.IfElseOp` class
    which can be used to describe a classical condition in a circuit.
    For example, a circuit previously using ``Instruction.c_if()`` like::

        from qiskit.circuit import QuantumCircuit

        qc = QuantumCircuit(2, 2)
        qc.h(0)
        qc.x(0).c_if(0, 1)
        qc.z(1.c_if(1, 0)
        qc.measure(0, 0)
        qc.measure(1, 1)

    can be rewritten as::

        qc = QuantumCircuit(2, 2)
        qc.h(0)
        with expected.if_test((expected.clbits[0], True)):
            qc.x(0)
        with expected.if_test((expected.clbits[1], False)):
            qc.z(1)
        qc.measure(0, 0)
        qc.measure(1, 1)

  - |
    The deprecated method ``InstructionSet.c_if`` has been removed. This method
    was deprecated in the 1.3.0 release. This functionality has been superseded
    by the :class:`.IfElseOp` class which can be used to describe a classical
    condition in a circuit.


## releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]
  - |
    The :class:`.ResetAfterMeasureSimplification` transpiler pass now will use an :class:`.IfElseOp`
    to condition the execution of the :class:`.XGate` instead of setting a ``condition`` attribute
    on the gate. This is because the ``condition`` attribute has been removed from the Qiskit data model.
  - |
    The deprecated ``ConvertConditionsToIfOps`` transpiler pass has been removed. The underlying
    ``condition`` attribute of :class:`~qiskit.circuit.Instruction` class has been removed so this transpiler pass
    no longer had anything to convert from. Instead you should directly use :class:`.IfElseOp` to
    classically condition the execution of an operation.
  - |
    The :class:`.PadDelay` and :class:`.PadDynamicalDecoupling` transpiler passes now require a new
    argument when constructed. Either ``target`` or ``durations`` need to be specified with a
    :class:`.Target` or :class:`.InstructionDurations` respectively. Without these the passes will
    not be able to determine the duration of instructions in the circuit and will error. Previously
    these passes would determine these values from the now removed ``duration`` attribute of
    :class:`~qiskit.circuit.Instruction` objects.
  - |
    The previously deprecated argument ``propagate_condition`` on the :class:`.DAGCircuit` methods
    :meth:`~.DAGCircuit.substitute_node_with_dag` and :meth:`~.DAGCircuit.substitute_node` has been
    removed. These arguments were deprecated in Qiskit 1.4.0 and were removed because the larger
    removal of ``Instruction.condition`` it no longer served a purpose.
  - |
    The previously deprecated ``AlignMeasures`` transpiler pass has been removed. This pass was deprecated in Qiskit 1.1.0. Instead the
    :class:`.ConstrainedReschedule` pass should be used. :class:`.ConstrainedReschedule` performs the
    same function and also supports aligning to additional timing constraints.
  - |
    When calling :func:`.generate_preset_pass_manager` or :func:`.transpile` and specifying the ``instruction_durations`` argument
    with a list instead of an :class:`.InstructionDurations` object and the list specifies durations in units of ``dt`` a ``dt`` parameter
    is required if scheduling the circuit.

## releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_providers]
  - |
    The :class:`.BasicSimulator` backend no longer can simulate classical
    control flow. It only supported using ``.c_if()``/``.condition`` for
    modeling control flow, as this has now been removed from Qiskit's
    data model it no longer can support control flow.

## releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_visualization]
  - |
    The timeline drawer now requires the target argument is specified when called. As instructions no
    longer contain duration attributes this extra argument is required to
    specify the durations for all the supported instructions. Without the
    argument the timeline drawer does not have access to this information.


## releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml [deprecations_transpiler]
  - |
    The ``propagate_condition`` argument of :meth:`.DAGCircuit.substitute_node`
    and :meth:`.DAGCircuit.substitute_node_with_dag` has been deprecated. With the removal
    of ``Instruction.condition`` from the Qiskit data model this option no longer serves a
    purpose. If it is set it no longer has any effect. It is not removed from the signature
    to maintain compatibility during the migration from Qiskit 1.x -> 2.0. This option will
    be removed in Qiskit 3.0.

## releasenotes/notes/2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml [upgrade_transpiler]
  - |
    Removed the deprecated ``DAGNode.sort_key`` attribute. This attribute was deprecated
    in the Qiskit 1.4.0 release. As the lexicographical topological sorting is done internally
    and rust and the sort key attribute was unused this was removed to remove the overhead
    from DAG node creation. If you were relying on the sort key you can reproduce it from
    a given node using something like::

        def get_sort_key(node: DAGNode):
            if isinstance(node, (DAGInNode, DAGOutNode)):
                return str(node.wire)
            return ",".join(
                f"{dag.find_bit(q).index:04d}" for q in itertools.chain(node.qargs, node.cargs)
            )

## releasenotes/notes/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml [upgrade_transpiler]
  - |
    The following :func:`.transpile` and :func:`.generate_preset_pass_manager` input arguments,
    deprecated since Qiskit 1.3 , have been removed from the API:

      * `instruction_durations`

      * `timing_constraints`
    
    In addition to this, the specification of custom basis gates through the ``basis`` gate argument of
    :func:`.transpile` and :func:`.generate_preset_pass_manager`, also deprecated in Qiskit 1.3, is
    no longer allowed, and a ``ValueError`` will be raised in these cases.

    The information formerly provided through these can still be specified via the ``backend`` or 
    ``target`` arguments. You can build a `Target` instance with defined instruction durations doing::

      Target.from_configuration(..., instruction_durations=...)

    
    For specific timing constraints::

      Target.from_configuration(..., timing_constraints=...)

    And for custom basis gates, you can manually add them to the target or use ``.from_configuration``
    with a custom name mapping, for example::

        from qiskit.circuit.library import XGate
        from qiskit.transpiler.target import Target
        
        basis_gates = ["my_x", "cx"]
        custom_name_mapping = {"my_x": XGate()}
        target = Target.from_configuration(
            basis_gates=basis_gates, num_qubits=2, custom_name_mapping=custom_name_mapping
        )

  - |
    The :func:`.transpile` and :func:`.generate_preset_pass_manager` interfaces now
    raise a ``UserWarning`` when providing a ``coupling_map`` and/or ``basis_gates`` 
    along with a ``backend``. In these cases there are multiple sources of truth, 
    the user intentions are not always clear, and there can be conflicts that  
    :func:`.generate_preset_pass_manager` may not know how to resolve. In these cases,
    we highly encourage the creation of a custom target that combines the chosen
    constraints.

    One of these situations is the specification of a gate with 3 or more qubits in
    `backend` or `basis_gates` together with a custom coupling map. The coupling map
    does not provide the necessary connectivity details to be able to determine the 
    action of the gate. In these cases, :func:`.transpile` and 

## releasenotes/notes/2.0/remove-fake-v1-backends-b66bc47886702904.yaml [upgrade_providers]
  - |
    All fake backend classes based on the deprecated ``BackendV1`` have been removed from the :mod:`.providers.fake_provider` module.
    These classes have been deprecated since Qiskit 1.2 and were part of the deprecated ``BackendV1`` workflow. Their use in tests
    has been replaced with the :class:`.GenericBackendV2` class, which allows to create custom instances of :class:`.BackendV2` that
    implement a simulated :meth:`.BackendV2.run`. The removal affects:

    * Base classes:

      * ``FakeBackend``
      * ``FakePulseBackend``
      * ``FakeQasmBackend``

    * Fake backends for special testing purposes:
      * ``Fake1Q``
      * ``FakeOpenPulse2Q``
      * ``FakeOpenPulse3Q``

    * Legacy fake backends:

      * ``Fake5QV1``
      * ``Fake20QV1``
      * ``Fake7QPulseV1``
      * ``Fake27QPulseV1``
      * ``Fake127QPulseV1``

## releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_circuits]
  - |
    As part of Pulse removal in Qiskit 2.0, the ``calibrations`` property has been removed
    from the :class:`.QuantumCircuit`, :class:`.DAGCircuit` and :class:`.DAGDependency` classes.
    In addition, the method ``has_calibration_for`` has been removed from the :class:`.QuantumCircuit` and
    :class:`.DAGCircuit` classes and ``add_calibration`` has been removed from :class:`.QuantumCircuit`.

## releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]
  - |
    As part of Pulse removal in Qiskit 2.0, all pulse and calibration related functionality
    in the transpiler has been removed. This includes the following:

    The following passes and function have been removed:

      * ``qiskit.transpiler.passes.PulseGates`` pass
      * ``qiskit.transpiler.passes.ValidatePulseGates``  pass
      * ``qiskit.transpiler.passes.RXCalibrationBuilder`` pass
      * ``qiskit.transpiler.passes.RZXCalibrationBuilder`` pass
      * ``qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho`` pass
      * ``qiskit.transpiler.passes.EchoRZXWeylDecomposition`` pass
      * ``qiskit.transpiler.passes.NoramlizeRXAngle`` pass
      * ``qiskit.transpiler.passes.rzx_templates()`` function

    The ``inst_map`` argument has been removed from the following elements:

      * The :func:`.generate_preset_pass_manager` and :func:`.transpile` functions
      * The :meth:`.Target.from_configuration` method
      * The constructor of the :class:`.PassManagerConfig` class

    Calibration support has been removed:

      * ``calibration`` has been removed from the :class:`.InstructionProperties` 's constructor and is no longer a property of that class.
      * The ``has_calibration``, ``get_calibration``, ``instruction_schedule_map`` and ``update_from_instruction_schedule_map`` methods have been removed from the :class:`.Target` class.



## releasenotes/notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_misc]
  - |
    As part of Pulse removal in Qiskit 2.0, the ``sequence`` and ``schedule_circuit`` functions from :mod:`.qiskit.scheduler`
    together with the ``ScheduleConfig`` class have been removed.

## releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml [upgrade]
  - |
    Qiskit Pulse has been completely removed in this release, following its deprecation in Qiskit 1.3.
    This include all pulse module files, pulse visualization functionality, support for ``ScheduleBlock``
    and pulse-gate serialization/deserialization capability in QPY, calibrations management in
    :class:`.QuantumCircuit`, :class:`.Target` and :class:`.DAGCircuit` and pulse-based fake backends.
    For more details about the removed components related to pulse, see the corresponding sections below.

    Note that Pulse migration to Qiskit Dynamics, as was the initial plan following the deprecation of Pulse,
    has been put on hold due to Qiskit Dynamics development priorities. Users wanting to use Qiskit Pulse
    as a frontend to supporting backends or in other uses-cases can still use it via Qiskit versions prior
    to 2.0, which include Pulse functionality.


## releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml [upgrade_providers]
  - |
    As part of Pulse removal in Qiskit 2.0, the following methods have been removed:

      * ``qiskit.providers.BackendV2.instruction_schedule_map``
      * ``qiskit.providers.BackendV2.drive_channel``
      * ``qiskit.providers.BackendV2.measure_channel``
      * ``qiskit.providers.BackendV2.acquire_channel``
      * ``qiskit.providers.BackendV2.control_channel``

## releasenotes/notes/2.0/remove-pulse-eb43f66499092489.yaml [upgrade_visualization]
  - |
    As part of the Pulse removal in Qiskit 2.0, support for pulse drawing via
    ``qiskit.visualization.pulse_drawer`` has been removed.


## releasenotes/notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml [upgrade_providers]
  - |
    As part of Pulse removal in Qiskit 2.0, pulse support has been removed from
    :class:`.GenericBackendV2`. This includes the ability to initialize the backend
    with custom calibrations (``calibrate_instructions`` argument) and pulse channels information.

## releasenotes/notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml [upgrade_qpy]
  - |
    With the removal of Pulse in Qiskit 2.0, support for serializing ``ScheduleBlock`` programs
    via the :func:`qiskit.qpy.dump` function has been removed. Users can still load payloads
    containing pulse gates using the :func:`qiskit.qpy.load` function, however those will be
    treated as opaque custom instructions. Loading ``ScheduleBlock`` payloads is not supported
    anymore and will result with a :class:`.QpyError` exception.

## releasenotes/notes/2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml [upgrade_misc]
  - |
    The ``qiskit.result.mitigation`` module has been removed following its deprecation in Qiskit 1.3.
    The removal includes the ``LocalReadoutMitigator`` and ``CorrelatedReadoutMitigator`` classes 
    as well as the associated utils. 

    There is no alternative path in Qiskit, as their functionality had been superseded by the mthree package, 
    found in https://github.com/Qiskit/qiskit-addon-mthree.

## releasenotes/notes/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml [upgrade]
  - |
    The functions ``sequence`` and  ``schedule`` from the :mod:`.compiler` 
    module have been removed following their deprecation in Qiskit 1.3.
    They relied on being able to translate circuits to pulse using backend
    definitions, a capability that is no longer present. For this reason
    they have been removed with no proposed alternative.
    Note that this removals relate to the Pulse package which is 

## releasenotes/notes/2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml [upgrade_transpiler]
  - |
    The deprecated ``StochasticSwap`` transpiler pass, and its associated
    built-in routing stage plugin `"stochastic"`, have been removed. These
    were marked as deprecated in the Qiskit 1.3.0 release. The pass has
    been superseded by the :class:`.SabreSwap` which should be used instead
    as it offers better performance and output quality. For example if the
    pass was previously invoked via the transpile function such as with::

      from qiskit import transpile
      from qiskit.circuit import QuantumCircuit
      from qiskit.transpiler import CouplingMap
      from qiskit.providers.fake_provider import GenericBackendV2


      qc = QuantumCircuit(4)
      qc.h(0)
      qc.cx(0, range(1, 4))
      qc.measure_all()

      cmap = CouplingMap.from_heavy_hex(3)
      backend = GenericBackendV2(num_qubits=cmap.size(), coupling_map=cmap)

      tqc = transpile(
          qc,
          routing_method="stochastic",
          layout_method="dense",
          seed_transpiler=12342,
          target=backend.target
      )

    this should be replaced with::


      tqc = transpile(
          qc,
          routing_method="sabre",
          layout_method="dense",
          seed_transpiler=12342,
          target=backend.target
      )

## releasenotes/notes/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml [upgrade_primitives]
  - |
    Primitive V1 implementations and V1-exclusive non-versioned type aliases, deprecated in
    Qiskit 1.2, have been removed. These interfaces have been superseded by their V2 counterparts. 
    The removal includes the following classes implementing V1 interfaces:

    * :class:`.Estimator`, in favor of the V2 equivalent, :class:`.StatevectorEstimator`
    * :class:`.Sampler`, in favor of the V2 equivalent, :class:`.StatevectorSampler`
    * :class:`.BackendEstimator`, in favor of the V2 equivalent, :class:`.BackendEstimatorV2`
    * :class:`.BackendSampler`, in favor of the V2 equivalent, :class:`.BackendSamplerV2`

    As well as the following non-versioned type aliases:
    
    * :class:`.BaseEstimator`, alias for :class:`.BaseEstimatorV1`
    * :class:`.BaseSampler`, alias for :class:`.BaseSamplerV1`

    This removal does NOT affect the explicitly-versioned :class:`BaseEstimatorV1` 
    and :class:`BaseSamplerV1` abstract
    interface definitions or related result and job classes, which have been kept to maintain
    backward compatibitily.

    In addition, the following utility functions have been removed. These functions were only
    used in Primitive V1 implementations:

    * :func:`.init_circuit`, to initialize a circuit from a :class:`.Statevector`,
      use :meth:`.QuantumCircuit.initialize` instead,
    * :func:`.init_observable`, use the constructor of :class:`.SparsePauliOp` instead,
    * :func:`.final_measurement_mapping`, use :meth:`.QuantumCircuit.layout` and
      :meth:`.SparsePauliOp.apply_layout` to adjust an operator for a layout.
      Otherwise, use ``mthree.utils.final_measurement_mapping``.
      See `Mthree Utility functions <https://qiskit-extensions.github.io/mthree/apidocs/utils.html>`__
      for details.


## releasenotes/notes/2.0/remove_classical_function-7d9057bc5c77d268.yaml [upgrade_circuits]
  - |
    The :mod:`.classical_function` was removed. This module was dependent on the
    `tweedledum` library which is no longer compatible with newer versions of Python.
    As an alternative, the :class:`.PhaseOracleGate` and :class:`.BitFlipOracleGate` classes
    can be used to generate circuits from boolean expressions.

## releasenotes/notes/2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml [upgrade_transpiler]
  - |
    The pass ``qiskit.transpiler.passes.CXCancellation`` was removed. It was deprecated in favor of
    class:`.InverseCancellation`, which is more generic.
    ``CXCancellation`` is fully semantically equivalent to ``InverseCancellation([CXGate()])``.

## releasenotes/notes/2.0/remove_provider_abc-87b611c223311a40.yaml [upgrade_providers]
  - |
    Removed the abstract base classes ``Provider`` and ``ProviderV1`` which have been deprecated since Qiskit 1.1.0.
    The abstraction provided by these interface definitions were not providing a huge value, solely just the attributes
    ``name``, ``backends``, and a ``get_backend()`` method. A _provider_, as a concept, will continue existing as a collection
    of backends. If you're implementing a provider currently you can adjust your
    code by simply removing ``ProviderV1`` as the parent class of your
    implementation. As part of this you probably would want to add an
    implementation of ``get_backend`` for backwards compatibility. For example::

      def get_backend(self, name=None, **kwargs):
        backend = self.backends(name, **kwargs)
        if len(backends) > 1:
          raise QiskitBackendNotFoundError("More than one backend matches the criteria")
        if not backends:
          raise QiskitBackendNotFoundError("No backend matches the criteria")
        return backends[0]

## releasenotes/notes/2.0/sk-ignore-unsupported-ops-8d7d5f6fca255ffb.yaml [upgrade_transpiler]
  - |
    The :class:`.SolovayKitaev` transpiler pass no longer raises an exception on circuits
    that contain single-qubit operations without a ``to_matrix`` method (such as measures,
    barriers, control-flow operations) or parameterized single-qubit operations,
    but will leave them unchanged.

## releasenotes/notes/2.0/translation-direction-40059e267f77e178.yaml [upgrade_transpiler]
  - |
    Plugins for the :ref:`translation stage of the preset compiler <transpiler-preset-stage-translation>`
    are now required to respect gate directionality in the :class:`.Target` in their output.
    Previously, :func:`.transpile` and :func:`.generate_preset_pass_manager` would generate a
    :class:`.PassManager` that contained fix-up passes if needed.  You must now include these in
    your own custom stage, if your stage does not guarantee that it respects directionality.

    You can use the :class:`.GateDirection` pass to perform the same fix-ups that Qiskit used to do.
    For example::

      from qiskit.transpiler import PassManager
      from qiskit.transpiler.passes import GateDirection
      from qiskit.transpiler.preset_passmanagers.plugin import PassManagerStagePlugin

      class YourTranslationPlugin(PassManagerStagePlugin):
          def pass_manager(self, pass_manager_config, optimization_level):
              pm = PassManager([
                  # ... whatever your current setup is ...
              ])
              # Add the two-qubit directionality-fixing pass.
              pm.append(GateDirection(
                  pass_manager_config.coupling_map,
                  pass_manager_config.target,
              ))
              return pm
  - |
    The :ref:`preset pass managers <transpiler-preset>` no longer populate the implicit ``pre_optimization``
    stage of their output :class:`.StagedPassManager`.  You can now safely assign your own
    :class:`.PassManager` to this field.  You could previously only append to the existing
    :class:`.PassManager`.

## releasenotes/notes/2.0/translation-direction-40059e267f77e178.yaml [deprecations_transpiler]
  - |
    The function :func:`.generate_pre_op_passmanager` is deprecated.  It is no longer used in the
    Qiskit preset pass managers, and its purpose is defunct; it originally generated a fix-up stage
    for translation plugins that did not respect ISA directionality.  Translation stages are now
    required to respect directionality, so the functionality is not needed, and most likely,
    no replacement is required.

## releasenotes/notes/2.0/unitary-gate-rs-e51f0928d053accd.yaml [upgrade_circuits]
  - |
    The internal representation of :class:`.UnitaryGate` has changed when they're
    added to a :class:`.QuantumCircuit`. The object stored in the circuit will
    not necessarily share a common reference to the object added to the circuit
    anymore. This was never guaranteed to be the case and mutating the
    :class:`.UnitaryGate` object directly or by reference was unsound and always
    likely to corrupt the circuit, especially if you changed the matrix.
    If you need to mutate an element in the circuit (which is **not** recommended
    as it’s inefficient and error prone) you should ensure that you do something
    like::

      from qiskit.circuit import QuantumCircuit
      from qiskit.quantum_info import random_unitary
      from qiskit.circuit.library import UnitaryGate
      import numpy as np

      qc = QuantumCircuit(2)
      qc.unitary(np.eye(2, dtype=complex))

      new_op = UnitaryGate(random_unitary(2))
      qc.data[0] = qc.data[0].replace(operation=new_op)

    This also applies to :class:`.DAGCircuit` too, but you can use
    :meth:`.DAGCircuit.substitute_node` instead.
  - |
    The :attr:`.CircuitInstruction.params` attribute for a :class:`.CircuitInstruction`
    that contains an :class:`.UnitaryGate` for its :attr:`~.CircuitInstruction.operation`
    will no longer contain the underlying unitary matrix for the gate.
    This is because the internal representation of the gate no longer
    treats the matrix object as a parameter. If you need to access the
    matrix of the gate you can do this either via the
    :attr:`.CircuitInstruction.matrix` or the :attr:`.UnitaryGate.params`
    field of the :attr:`.CircuitInstruction.operation`.

## releasenotes/notes/2.0/vf2-order-3ef2b4ca5ebd0588.yaml [upgrade_transpiler]
  - |
    The default value for the :func:`.generate_routing_passmanager` argument
    ``seed_transpiler`` has changed from ``None`` to ``-1``. This was done
    because this flag was only used to configure the :class:`.VF2PostLayout`
    transpiler pass in the output, and for that pass in particular the
    randomization typically only hurts performance and is not desirable.
    If you were relying on the previous default value you can restore this
    behavior by explicitly setting the argument ``seed_transpiler=None``. If
    you were explicitly setting a seed value for this parameter there is no
    change in behavior.

## releasenotes/notes/2.1/add-new-half-adder-6532be58252b2a86.yaml [upgrade_circuits]
  - |
    The circuit definition of :class:`.HalfAdderGate` has been upgraded to use
    :func:`.adder_ripple_r25`. To obtain the old behaviour, use the definition of

## releasenotes/notes/2.1/deprecate-3.9-b0c1d363a38cafbd.yaml [deprecations]
  - |
    Support for running Qiskit with Python 3.9 has been deprecated and will
    be removed in the Qiskit 2.3.0 release. The 2.3.0 is the first release after
    Python 3.9 goes end of life and is no longer supported. [1] This means that
    starting in the 2.3.0 release you will need to upgrade the Python version
    you're using to Python 3.9 or above.

    [1] https://devguide.python.org/versions/

## releasenotes/notes/2.1/deprecate-library-circuits-4f8b234500f90d50.yaml [deprecations_circuits]
  - |
    The circuit library underwent a refactoring in the Qiskit 1.3 release,
    in which alternatives for objects of type :class:`.QuantumCircuit` were provided
    that are either a :class:`.Instruction` or a Python function for construction. This refactoring
    allows the compiler to reason about high-level instructions, and reduces the
    overhead for circuits that do not require high-level optimizations.

    All :class:`.QuantumCircuit` subclasses are now deprecated in favor of their
    alternatives introduced in Qiskit 1.3. As part of this, the :class:`.BlueprintCircuit`
    is also deprecated. All have an extended deprecation period and will only be removed for
    Qiskit 3.0.

    The :class:`.BlueprintCircuit` does not have a direct replacement, instead use
    a :class:`.QuantumCircuit` directly or a function that generates circuits.
    See :mod:`qiskit.circuit.library` and the migration guide for more details, but some
    common circuits have the following replacements:

      * :class:`.QFT` ``-->`` :class:`.QFTGate`
      * :class:`.TwoLocal` ``-->`` :func:`~qiskit.circuit.library.n_local.n_local`
        (this is not a typo, this function covers the :class:`.NLocal` and :class:`.TwoLocal` functionality)
      * :class:`.EfficientSU2` ``-->`` :func:`~qiskit.circuit.library.efficient_su2.efficient_su2`
      * :class:`.RealAmplitudes` ``-->`` :func:`~qiskit.circuit.library.real_amplitudes.real_amplitudes`
      * :class:`.ZZFeatureMap` ``-->`` :func:`.zz_feature_map`
      * :class:`.QuantumVolume` ``-->`` :func:`.quantum_volume`
      * :class:`.EvolvedOperatorAnsatz` ``-->`` :func:`.evolved_operator_ansatz`
      * :class:`.MCXGrayCode` ``-->``  :func:`.synth_mcx_gray_code`
      * :class:`.MCXRecursive` ``-->``  :func:`.synth_mcx_n_dirty_i15`
      * :class:`.MCXVChain` ``-->`` :func:`.synth_mcx_n_clean_m15`

## releasenotes/notes/2.1/excitation-preserving-xx-plus-yy-7c72028cd09f9d04.yaml [upgrade_circuits]
  - |
    :func:`~.circuit.library.excitation_preserving` and :class:`~.circuit.library.ExcitationPreserving` now use a
    single :class:`~.circuit.library.XXPlusYYGate` where before it used an :class:`~.circuit.library.RXXGate`

## releasenotes/notes/2.1/extend-deprecation-tuple-inst-f24ab7a5632191e3.yaml [deprecations_circuits]
  - |
    The deprecated tuple-like interface for :class:`~.circuit.CircuitInstruction` was not
    removed in this release as originally planned. It will be removed in Qiskit 3.0.0
    instead. Instead, use the
    :class:`~.circuit.CircuitInstruction.operation`,
    :class:`~.circuit.CircuitInstruction.qubits`, and
    :class:`~.circuit.CircuitInstruction.clbits` named attributes.

## releasenotes/notes/2.1/improve-controlled-UnitaryGate-5f3aa3d44034cfa7.yaml [upgrade_circuits]
  - |
    The `control` method of :class:`.UnitaryGate` now uses :func:`.qs_decomposition` instead of :class:`.Isometry` for decomposition.
    This change reduces the number of :class:`.CXGate` by approximately 2x.

## releasenotes/notes/2.1/improve-standard-gate-definitions-1be3d27996cf15b6.yaml [upgrade_circuits]
  - |
    The definitions of certain standard gates have been updated
    according to the following principles:

    * When available, a definition using Clifford gates is preferred over
      one that includes non-Clifford gates.
    * When available, a definition using Clifford+T gates is preferred over
      one that includes ``UGate``.
    * The use of ``PhaseGate`` is preferred over ``U1Gate``.
    * The use of ``UGate`` is preferred over ``U2Gate`` and ``U3Gate``.

    Crucially, the following invariant still holds: by recursively expanding
    gate definitions, any gate can be ultimately expressed using only the
    ``["cx", "u"]`` basis.

## releasenotes/notes/2.1/minor-mcx-improvements-a1ed81f83275ce35.yaml [upgrade_synthesis]
  - |
    The synthesis function :func:`.synth_mcx_1_clean_b95` now produces a circuit
    with fewer layers of wrappings.

## releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml [upgrade]
  - |
    The ``python-dateutil`` library is no longer a dependency of Qiskit. Since
    Qiskit 2.0.0 nothing in the library was actively using the library anymore
    and Qiskit didn't actually depend on the library anymore. This release
    removes it from the dependency list so it is not automatically installed
    as a prerequisite anymore. If you were relying on Qiskit to install
    dateutil for you as a dependency you will now need to ensure you're manually
    installing it (which is best practice for direct dependencies).

## releasenotes/notes/2.1/no-layout-presets-87e0bcde698f002e.yaml [upgrade_transpiler]
  - |
    :ref:`The built-in layout plugins <transpiler-preset-stage-layout>` for the present pass
    managers will no longer contain their principal component (e.g. a :class:`.SabreLayout` instance
    for :ref:`the "sabre" stage <transpiler-preset-stage-layout-sabre>`) if no coupling constraints
    are provided.  Previously, the plugins would construct invalid instances of their layout passes,
    under an assumption that separate logic would prevent the passes from executing and raising
    exceptions.

    This should have no meaningful effect on the use of the preset pass managers or the plugins,
    since it was already never valid to call the passes in an invalid state .

## releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml [upgrade]
  - |
    ``sympy`` is no longer a requirement for installing Qiskit. After the migration to
    a Rust based symbolic engine for the :class:`.ParameterExpression` class the uses
    of SymPy are isolated to some visualization utilities, the :class:`.TemplateOptimization`
    transpiler pass, :meth:`.ParameterExpression.sympify` (which is explicitly for SymPy interoperability)
    and :meth:`.SparsePauliOp.simplify` if using parameterized coefficients. This functionality is
    not the most commonly used so SymPy is now treated as an optional dependency and those functions
    will raise a :class:`.MissingOptionalLibrary` exception if they're used and SymPy is not
    installed.

## releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml [upgrade_circuits]
  - |
    Qiskit now uses its own, Rust-based symbolic expression library to implement
    the internals of :class:`.ParameterExpression` and :class:`.Parameter`. As this is
    a new implementation of the core symbolic math engine used for
    :class:`.ParameterExpression` there might be minor differences in
    the exact behavior of some functionality. It should always produce
    equivalent results for the documented API. Please open an issue if there
    are any problems with correctness found.

## releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml [upgrade]
  - |
    The dependency on ``symengine`` which was used for building :class:`.ParameterExpression`
    objects has been removed. It has been replaced by a internal symbolic engine and is no
    longer required for core functionality in Qiskit. The only exception is that symengine
    was embedded into QPY formats 10, 11, and 12 so it is still required if you are
    deserializing those formats. The dependency on symengine for :func:`.qpy.load` was made
    explicitly optional in 2.0.0, but if you were previously relying on symengine getting
    installed by default for this functionality you will now need to manually install it
    to load the payload.

## releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml [upgrade_synthesis]
  - |
    The serialization format in for basic approximations in the Solovay Kitaev algorithms has
    been changed from ``.npy`` to another binary format, based on Rust's ``serde`` and ``bincode``.
    All routines loading basic approximations (such as :func:`.generate_basic_approximations`,
    :meth:`.SolovayKitaevDecomposition.load_basic_approximations` or the initializer of
    :class:`.SolovayKitaev`) still support loading the legacy format.  Any new file, however, will
    be stored in the new format.  If you relied on the old format, downgrade Qiskit to <2.2
    and store the required files.
  - |
    The default values for :class:`.SolovayKitaev` (and related classes) have increased to
    ``depth=12`` and ``reps=5``. This is due to the underlying implementation now being in Rust,
    which allows us to increase the default precision, while still being significantly faster
    than the previous Python version.

## releasenotes/notes/2.2/VanRentergem_modular_adder-957957b56b8e57fb.yaml [upgrade_circuits]
  - |
    The circuit definition of :class:`.ModularAdderGate` has been upgraded to use
    :func:`.adder_modular_v17`. To obtain the old behaviour, use the definition of

## releasenotes/notes/2.2/bump-msrv-185-42b9306217cb816a.yaml [upgrade]
  - |
    The minimum support Rust version for building Qiskit from source (including
    building the C API in standalone mode) has been increased from Rust 1.79 to
    Rust 1.85. This change was necessary to enable using a newer version of the
    Rust linear algebra library `faer <https://crates.io/crates/faer>`__ that is
    used inside Qiskit. There were issues identified when running Qiskit on
    Windows with the previous version of faer. These were fixed in the newer
    release, however a newer version of the Rust compiler is required to build
    the newer version of faer.

## releasenotes/notes/2.2/c-api-version-support-55b018bf9552db1f.yaml [deprecations_c]
  - |
    Deprecated the macro ``QISKIT_VERSION_NUMERIC`` in favor of the direct replacement
    ``QISKIT_GET_VERSION_HEX``. This macro can be used to generate a hexanumeric version format
    from decimal version numbers.

## releasenotes/notes/2.2/cbindgen-usize-to-size_t-544294518fdfcbb0.yaml [upgrade_c]
  - |
    Changed the behavior of `cbindgen` to map Rust's `usize` type to C's `size_t` in the generated C API. This makes `usize`
    struct fields, function parameters and function return values accurately aligned in their variable type to their intended
    usage in C.

## releasenotes/notes/2.2/default-transpile-properties-610c0f16ec967f34.yaml [upgrade_transpiler]
  - |
    The circuit :class:`.PassManager` now always sets the properties ``original_circuit_indices``
    and ``num_input_qubits`` before execution starts on individual passes.  These are properties of
    the input circuit, which it was previously up to individual passes to set, often as a side
    effect of their primary purpose.

## releasenotes/notes/2.2/deprecate-circuit-libraries-d39877bc0e962f05.yaml [deprecations_circuits]
  - |
    The following classes in the circuit library are deprecated as of Qiskit 2.2
    and will be removed in Qiskit 3.0. They have been replaced with modern gate equivalents.

      * :class:`.ExactReciprocal` ``-->`` :class:`.ExactReciprocalGate`
      * :class:`.LinearAmplitudeFunction` ``-->`` :class:`.LinearAmplitudeFunctionGate`
      * :class:`.PhaseOracle` ``-->`` :class:`.PhaseOracleGate`
      * :class:`.PiecewisePolynomialPauliRotations` ``-->`` :class:`.PiecewisePolynomialPauliRotationsGate`
      * :class:`.QuantumVolume` ``-->`` :func:`.quantum_volume`

## releasenotes/notes/2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml [upgrade_circuits]
  - |
    The methods :meth:`.XGate.control`, :meth:`.CXGate.control`, :meth:`.CCXGate.control`,
    :meth:`.C3XGate.control`, :meth:`.C4XGate.control`, and  :meth:`.MCXGate.control` no
    longer return an :class:`.AnnotatedOperation` when the argument ``annotated`` is set to
    ``True``, and instead return the same explicit :class:`.MCXGate` that one would get when 
    ``annotated`` is ``False``. This is consistent with how the argument ``annotated`` is
    used across the standard circuit library, where we generally avoid introducing an
    :class:`.AnnotatedOperation` when a native gate class is already available. In practice,
    this leads to more efficient decompositions of control-annotated gates in the MCX family.

## releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml [upgrade_synthesis]
  - |
    The default values of the arguments ``opt_a1`` and ``opt_a2`` of :func:`.qs_decomposition`
    are now ``opt_a1 = None`` and ``opt_a2 = None``. The new defaults will choose the
    optimal value based on whether the input unitary for the ``mat`` argument is controlled
    or not to result in the minimal :class:`.CXGate` count by default. If you require the previous
    behavior you can explicitly call ``opt_a1 = True`` and ``opt_a2 = True`` to maintain the same
    behavior as previous releases.

## releasenotes/notes/2.2/sparsepauliop-assign_parameters-dtype-c0fef1f957beb1b2.yaml [upgrade_quantum_info]
  - |
    :meth:`.SparsePauliOp.assign_parameters` will now set the dtype of the output
    :attr:`~.SparsePauliOp.coeffs` array to :class:`complex` if all parameters are fully bound to
    numeric values.

## releasenotes/notes/2.3/add-name-field-targetentry-1643769a9bf3554d.yaml [upgrade_c]
  - |
    The :c:func:`qk_target_entry_new_fixed` functions have a new parameter ``name`` to set the name of the target entry.

## releasenotes/notes/2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml [upgrade]
  - |
    QPY has been upgraded to version 17 to support :class:`.SparseObservable` serialization
    by introducing the ``SPARSE_OBSERVABLE`` format.
    In particular, this allows to serialize :class:`.PauliEvolutionGate` objects that internally 
    use this operator and the payload of the evolution gate is updated. 
    See :mod:`qiskit.qpy` for more details on the updated payloads.

## releasenotes/notes/2.3/clib-definition-noname-75d0daf1355f4038.yaml [upgrade_circuits]
  - |
    The names of the circuits produced as definitions of standard circuit library gates are now set to ``None``.
    Previously, these circuits had the same name as the gate, making it very easy to construct
    opaque gates with names matching a standard gate. This violates a common assumption in Qiskit,
    where standard gate names should be unique.

## releasenotes/notes/2.3/control-flow-rs-639506776f571c86.yaml [upgrade_circuits]
  - |
    The internal representation of :class:`.ControlFlowOp`\ s has changed when
    they're added to a :class:`.QuantumCircuit`. The object stored in the circuit 
    and returned on future access will not necessarily be the same instance added
    to the circuit. This was never guaranteed to be the case and mutating control
    flow operation objects directly or by reference was unsound and always
    likely to corrupt the circuit.

    As with all in-place mutations to Python objects stored within a :class:`.QuantumCircuit` or
    :class:`.DAGCircuit`, you must re-assign the instruction to the circuit in order for Rust space
    to pick up the modifications.  For example, when adding annotations to a :class:`.BoxOp` that is
    already on a circuit, a transpiler pass should make sure to use :meth:`.DAGCircuit.substitute_node`
    to update the Rust-space object::

      from qiskit.circuit import QuantumCircuit, Annotation

      class MyAnnotation(Annotation):
          namespace = "my"

      qc = QuantumCircuit(2)
      with qc.box():
          qc.cx(0, 1)
      dag = qc.to_dag()

      # Modifications to the box's annotations in-place require
      # writing back the information to Rust space.
      box_node = next(dag.topological_op_nodes())
      box_node.op.annotations.append(MyAnnotation())

      # Write back the operation.
      dag.substitute_node(box_node, box_node.op)
  - |
    Transpiler performance in the presence of :class:`.ControlFlowOp` instructions, including
    :class:`.BoxOp`, is expected to be temporarily worse in Qiskit 2.3, as we transition the internal
    representation of control flow from its previously Python-centred version to a Rust-native one.
    We expect the performance to improve again in Qiskit 2.4, and to enable us to resolve
    long-standing API deficiencies in transpiler passes acting on control-flow operations.
  - |
    The blocks of :class:`.ControlFlowOp` instances will no longer track :attr:`~.QuantumCircuit.name`
    or :attr:`~.QuantumCircuit.metadata` fields.  These were already unsettable with the control-flow
    builder interface, and their existence was an unintended implementation detail rather than an
    intentional API.

## releasenotes/notes/2.3/deprecate-control-annotated-none-223bda4f23ce74e9.yaml [deprecations_circuits]
  - |
    Since Qiskit 1.0, the methods :meth:`.Gate.control` and :meth:`.QuantumCircuit.control`
    accept the argument ``annotated`` which can be either ``False``, ``True`` or ``None``.
    Presently, a controlled gate is represented using a dedicated controlled-gate class
    when it exists, regardless of the value of ``annotated``, for instance a two-controlled
    version of an  :class:`.XGate` is a :class:`.CCXGate`. If a dedicated controlled-gate
    class does not exist, the controlled gate is represented as a :class:`.ControlledGate`
    when ``annotated=False`` and as an :class:`.AnnotatedOperation` when ``annotated=True``.
    The default value ``annotated=None`` is treated exactly the same as ``False``. 
    
    In Qiskit 3.0, we will no longer allow setting ``annotated=None`` and instead change
    set the default to ``annotated=True``. This is recommended, as it defers the
    construction of the controlled circuit from the circuit construction to the transpiler,
    and enables additional controlled-gate optimizations, typically leading to higher-quality
    circuits (especially for hierarhical circuits).

    However, you will still be able to explicitly set ``annotated=False`` to preserve the
    previous behavior.

## releasenotes/notes/2.3/deprecate-sk-legacy-format-7e2770aa302ce6d3.yaml [deprecations_transpiler]
  - |
    Deprecated the legacy serialization format used in :class:`.SolovayKitaevDecomposition`,
    which was based on pickling the basic approximations in form of a Python dictionary.
    The loading process is a potential security vulnerability and should only be used with trusted files.
    The new serialization format avoids this vulnerability.
    The functions to generate the legacy format, :func:`.generate_basic_approximations`, and load it,
    :meth:`.SolovayKitaevDecomposition.load_basic_approximations` and in the initializer
    of :class:`.SolovayKitaevDecomposition`, have been deprecated.
    Instead, use :meth:`.SolovayKitaevDecomposition.save_basic_approximations` to generate a format
    that can safely be loaded in the class initializer.

## releasenotes/notes/2.3/drop-python3.9-6aedf82b4aa9ad54.yaml [upgrade_misc]
  - |
    The minimum supported version of Python is now 3.10, following the end of life of Python 3.9
    and deprecation warnings in Qiskit since version 2.1.

## releasenotes/notes/2.3/fix-consolidate-blocks-reuse-a18828999cef56ee.yaml [upgrade]
  - |
    :class:`.ConsolidateBlocks` now reads a :class:`.PropertySet` key ``ConsolidateBlocks_qubit_map``
    on entry.  This key and its value are not public and should not be read or written to by other
    passes.

## releasenotes/notes/2.3/macos-x86_64-tier-2-023a00d34984665f.yaml [upgrade]
  - |
    Support for macOS x86_64 has been downgraded from tier 1 to tier 2. This means that
    tests are no longer run on the platform for every proposed change to Qiskit and that
    the platform is only tested when building the wheels for publishing at release time.
    This change was due to Apple marking the platform support as deprecated and will no
    longer continue supporting the CPU architecture on their platform. Subsequently
    Github decreasing their support for using the platform in Github actions which Qiskit
    relies on for CI resources to run tests.

    While platform support hasn't been removed yet it is worth pointing out that this
    will likely happen in the lead up to Fall 2027 when Github has documented that they
    will retire the only images with support for running on x86_64 macOS. [#]_

    .. [#] https://github.blog/changelog/2025-09-19-github-actions-macos-13-runner-image-is-closing-down/

## releasenotes/notes/2.3/move-wrap-angles-registry-7fa4f1eb8dd6cdc0.yaml [upgrade_transpiler]
  - |
    The preferred location for the default registry for the :class:`.WrapAngles` transpiler pass is
    now :attr:`.WrapAngles.DEFAULT_REGISTRY`.  The previous deeply nested
    :data:`.WRAP_ANGLES_REGISTRY` path will continue to work for backwards compatibility, but we
    encourage downstream packages to use the new location.  The previous path was an oversight in
    Qiskit 2.2, and traverse modules that were never intended to be part of the public API.

## releasenotes/notes/2.3/reduce-vf2post-limits-6a6ff25491f8ac4f.yaml [upgrade_transpiler]
  - |
    The maximum call and trial limits for the exact-matching run of :class:`.VF2PostLayout` at
    ``optimization_level=3`` have been reduced to avoid excessive runtimes for highly symmetric
    trial circuits being mapped to large coupling maps.

## releasenotes/notes/2.3/statevector-identity-expval-performance-2b1a7b9f5d86c1d5.yaml [upgrade_quantum_info]
  - |
    Improved the performance of :meth:`.Statevector.expectation_value` for
    all-identity Pauli operators by relying on the optimized general-case
    implementation instead of a dedicated shortcut that scaled poorly with
    the number of qubits.

## releasenotes/notes/2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml [upgrade_circuits]
  - |
    The method ``gate.control`` no longer returns an :class:`.AnnotatedOperation` when
    the argument ``annotated`` is set to ``True`` when a native controlled-gate class
    is available. This change is consistent with how the argument ``annotated``
    is used across the standard circuit library, and enables more efficient decompositions
    of control-annotated gates. The affected gates are:

    * Single-controlled ``H``, ``S``, ``Sdg``, ``U3``, ``Y``, ``Z``, ``SX``, ``RX``, ``RY``,
      ``RZ``, ``Swap`` and ``CZ`` gates;

    * Double-controlled ``Z``-gate;

    * arbitrarily-controlled ``Phase``, ``CPhase``, ``MCPhase``, ``U1``, ``CU1``, ``MCU1``
      and ``MCMT`` gates.

  - |
    The default value of the argument ``annotated`` in :meth:`QuantumCircuit.control` is now
    ``None`` instead of ``False``. This does not affect the actual circuits, but is consistent
    with the default value of ``annotated`` used across the circuit library.

## releasenotes/notes/2.3/vf2-updates-51c215bb041f2c0f.yaml [upgrade_transpiler]
  - |
    While the interface to :class:`.VF2Layout` and :class:`.VF2PostLayout` remain logically the
    same, the ``max_trials`` argument now has much less effect as a runtime limiter, other than when
    set to the value ``1``.  This is because, with the new on-the-fly score-and-prune algorithm used
    internally by the class, "complete" layouts are encountered far more rarely, and the count of
    "trials" only increments when a new layout is encountered that is better in error rate than a
    previous one.  You should instead use ``call_limit`` as the deterministic runtime limiter; where
    ``max_trials`` measures complete layouts encountered, ``call_limit`` measures partial-layout
    extensions.

## releasenotes/notes/2.3/vf2-updates-51c215bb041f2c0f.yaml [deprecations_c]
  - |
    The function :c:func:`qk_transpiler_pass_standalone_vf2_layout` is deprecated, as callers should
    now use :c:func:`qk_transpiler_pass_standalone_vf2_layout_average`.  The new function name is
    more descriptive of the scoring heuristic, and the API allows encapsulated access to the whole
    new configuration object, including the two-limit form of ``call_limit``.

    This deprecation is not entirely necessary for users, but with the C API still explicitly
    unstable, we are using this as a trial of managing deprecations and compiler-specific warnings
    in the C API, before we reach stability guarantees.

## releasenotes/notes/2.4/bump-manylinux-1e139c60ca73b7b4.yaml [upgrade_misc]
  - |
    Qiskit now builds on the `manylinux_2_28 image <https://github.com/pypa/manylinux?tab=readme-ov-file#manylinux_2_28-almalinux-8-based>`__,
    which effectively increases the required version of ``glibc`` on Linux hosts to 2.28, up from 2.17.
    This should be supported on Debian 10+ (buster), Ubuntu 18.10+ (cosmic), Fedora 29+ and RHEL 8+.

    NumPy on Python 3.14 already requires glibc 2.28, so in practice, Qiskit was already not usable on platforms limited to the manylinux2014 dependencies
    with later Python versions.  The glibc version was updated for all Python versions for consistency
    in the build.

    It may continue to be possible to build Qiskit from source using older versions of ``glibc``, though this will no longer be tested in CI.

## releasenotes/notes/2.4/c-python-circuit-8134e518a12612af.yaml [upgrade_c]
  - :c:func:`qk_circuit_to_python` no longer returns a complete :class:`.QuantumCircuit`, but only the type of
    :attr:`.QuantumCircuit._data`.  The new method :c:func:`qk_circuit_to_python_full` provides the old functionality.

## releasenotes/notes/2.4/c-python-obs-07a063ccc4a75e6c.yaml [upgrade_c]
  - :c:func:`qk_obs_to_python` now both requires and takes ownership of the given observable.  You
    now must not free the observable after calling this function.  This is consistent with all other
    ``*_to_python`` functions in the C API, and avoids the overhead of cloning the data.

## releasenotes/notes/2.4/csplayout-seed-change-907ae581a22ed14a.yaml [upgrade_transpiler]
  - |
    The internal random number generator usage for the :class:`.CSPLayout` pass
    has been changed. This means that for a fixed seed the pass will potentially
    return different results from previous releases. The seed for seed results
    are not a guaranteed between releases for the :mod:`~qiskit.transpiler`
    but if you were relying on the exact results from this pass you can run the
    pass in an early release and use :mod:`~qiskit.qpy` to save the output and
    load it with the latest release.

## releasenotes/notes/2.4/deprecate-c-optimize-1q-754e351607af84e8.yaml [deprecations_c]
  - Deprecate the :c:func:`qk_transpiler_standalone_optimize_1q_sequences`
    in favor of using :c:func:`qk_transpiler_pass_standalone_optimize_1q_sequences`
    as it sticks closer to the naming convention of the C standalone

## releasenotes/notes/2.4/fix_qasm3_export_for_loop-23429092276a53fa.yaml [upgrade_qasm]
  - |
    Previous OpenQASM 3 code generated by :mod:`qiskit.qasm3` did not include the type in the iterator variable. The exporter now includes an explicit type, following the OpenQASM 3.0 specification.

## releasenotes/notes/2.4/qk-gate-param-e86fb60fa75bd7e8.yaml [upgrade_c]
  - |
    :c:member:`QkInstruction.params` was changed from a pointer to ``double`` to a pointer
    to ``const QkParam *`` objects. This change happened because gate parameters in the
    C API are no longer restricted to fixed numeric values, but may also be parameterized
    expressions with unbound symbols, which are represented by a ``QkParam *``.

## releasenotes/notes/2.4/remove-old-c-version-b44a21055da7d293.yaml [upgrade_c]
  - |
    The `QISKIT_VERSION_NUMERIC` symbol was removed from the header file, after being
    marked deprecated in Qiskit 2.2.  Use `QISKIT_VERSION_HEX` instead, which correctly
    includes information about the pre-release status.

## releasenotes/notes/2.4/target-c-api-qkparams-12c6c57e99582b2b.yaml [upgrade_c]
  - Modified :c:struct:`QkTargetOp` to use :c:struct:`QkParam` as the type for its
    :c:member:`QkTargetOp.params` attribute. Allowing users to access any free or fixed

## releasenotes/notes/2.4/upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml [upgrade_synthesis]
  - |
    The serialization format used by
    :meth:`.SolovayKitaevDecomposition.save_basic_approximations` and
    :meth:`.SolovayKitaevDecomposition.load_basic_approximations` has been
    upgraded. Files saved with Qiskit 2.3 or earlier will not be compatible
    with Qiskit 2.4 or later.

## releasenotes/notes/2.4/vf2post-in-c-transpile-0228cfd71fcbf18b.yaml [upgrade_c]
  - |
    The :c:func:`qk_transpile_stage_optimization` function has a new required argument, ``layout`` which
    takes a mutable pointer to a :c:struct:`QkTranspileLayout` object which represents the layout of
    the transpile pipeline up until that point. Typically this will be the object as returned from
    :c:func:`qk_transpile_stage_layout` and :c:func:`qk_transpile_stage_routing`. This is necessary
    because at optimization level 3 the optimization stage will run the :class:`.VF2PostLayout` pass
    which can change the layout and that needs to be tracked when running the stage.



## releasenotes/notes/2.5/bump-numpy-1d0810023b17c90c.yaml [upgrade_misc]
  - The minimum required version of NumPy is now 2.0, consistent with `SPEC 0
    recommendations <https://scientific-python.org/specs/spec-0000/>`__.

## releasenotes/notes/2.5/deprecation_15004-27fdb0281d08d502.yaml [deprecations_synthesis]
  - |
    Several behaviors of arguments of :func:`.qs_decomposition` are now deprecated and will be
    removed in Qiskit v3.0.

    * Setting ``opt_a1`` and ``opt_a2`` is no longer necessary; the function automatically determines
      whether the optimizations can apply.

    * ``decomposer_1q`` and ``decomposer_2q`` should be instances of
      :class:`.OneQubitEulerDecomposer` or :class:`.TwoQubitBasisDecomposer`, respectively; using
      arbitrary Python callables is non-performant compared to the Rust core.

## releasenotes/notes/2.5/numpy-policy-97fd8af2da27715b.yaml [upgrade_misc]
  - |
    Qiskit now has a formal dependency-version policy, tracked in the
    `repository's contributing documentation
    <https://github.com/Qiskit/qiskit/blob/main/CONTRIBUTING.md#using-dependencies>`__.
    This is:

    * NumPy and SciPy follow the scientific Python community's `SPEC 0
      <https://scientific-python.org/specs/spec-0000/>`__ (two years of support);
    * All other Python and Rust dependencies have no constraints beyond platform support;
    * Optional, build-only, and developer-only Python dependencies have no constraints, and do not need
      to support all runtime versions of Python or host platforms.

## releasenotes/notes/2.5/remove_commutation_cache-545d7a087023f735.yaml [deprecations_circuits]
  - |
    The :class:`.CommutationChecker` no longer maintains an internal cache of commutation
    relationships.  The following items are therefore now deprecated, and will be removed in Qiskit
    v3.0:

    * the ``cache_max_entries`` argument of the contructor; setting this now has no effect.
    * :meth:`~.CommutationChecker.clear_cached_commutations` method; calling this has no effect.
    * the :meth:`~.CommutationChecker.num_cached_entries` method; calling this will always return 0.

## releasenotes/notes/unitary-synthesis-transpile-clifford-t-6fa8e5f7dd04028a.yaml [upgrade_transpiler]
  - The :func:`.transpile` function now uses a different, more efficient compiler workflow
    when compiling to a Clifford+T basis.  In this workflow, it no longer uses the generic unitary
    synthesis plugins to synthesize single-qubit unitaries into Clifford+T sequences. Newly, it
    relies on compiling to :math:`R_Z` gates and directly synthesizing these, which allows for
    better quality and runtime performance.

    As the result, the ``"unitary_synthesis_method"`` and ``"unitary_synthesis_plugin_config"``
    arguments no longer affect Clifford+T synthesis in :func:`.transpile`. Instead, the
    accuracy can either be set globally by setting the ``approximation_degree``, or
    by using :func:`.generate_preset_clifford_t_pass_manager` which exposes
    ``rz_synthesis_config`` argument to pass a configuration for the :math:`R_Z` synthesis.
