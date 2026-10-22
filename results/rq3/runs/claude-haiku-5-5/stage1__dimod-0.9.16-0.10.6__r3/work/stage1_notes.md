# Stage 1 notes: dimod 0.9.16 -> 0.10.6

Evidence: library clone at `../library` (tags 0.9.16 = 40988c3b, 0.10.6 = 74ac365d).
No api_diff_dir was given, so the signature checks are an AST comparison of
public functions and methods between the two tags (scratch/sig_diff.py,
scratch/api_names.py). Nothing in the library was imported or executed.

## Candidates examined and not carried into bc_final_list.json
- BinaryQuadraticModel.data.vartype() (release note): `data` does not exist on the
  BQM at 0.9.16 (no matches in dimod/binary_quadratic_model.py, core/bqm.py,
  bqm/adjdictbqm.py), so there is no old behaviour to break. Added in range.
- Symbolic BQM arithmetic with mixed vartypes now creating a QuadraticModel
  (release note): no BQM __mul__/__add__ at 0.9.16; the symbolic arithmetic is new
  in range (dimod/sym.py is added). Not a change against 0.9.16.
- ConstrainedQuadraticModel notes (objective type, objective variables, labels
  attribute, variables.vartypes/lower_bounds/upper_bounds deprecation): the CQM
  module (dimod/constrained.py) is added in range; nothing existed at 0.9.16.
- ExtendedVartypeLike removal (release note): the name is absent at both tags
  (dimod/typing.py is added in range). Not confirmed as a removal; dropped. The
  ExtendedVartype alias change is kept as BC 18.
- Deprecations without removal in range: AdjVectorBQM and AdjDictBQM (deprecated,
  the note says removal in 0.11.0), the six preprocessing composites (DeprecationWarning
  only; classes still exist), and the SampleSet.is_writeable getter (covered in BC 8).
  Not breaking at 0.10.6. Recorded only where the body changed behaviour (BC 8, BC 12,
  BC 15).
- Variables.count: listed as removed by the AST diff, but the Cython base
  (dimod/cyvariables.pyx:249, cpdef count) still provides it. Not a break.
- BinaryQuadraticModel.copy and .empty, and the BQM.__init__ parameters: still present
  on the moved class (dimod/binary/binary_quadratic_model.py:838, :875). The
  AST diff flags them only because the class moved between files.
- Fixes (not upgrade notes, not removals): energies on supersets of variables,
  number minus BQM, is_equal returning bool, as_samples/parse_initial_states copy,
  integer deepcopy, label conflicts, bounds checks. The extraction criteria keep
  upgrade notes, removals, deprecations-turned-removals and changed defaults only,
  so these are excluded. Several change results silently; a reviewer may want them.
- Optional-parameter additions (Initialized.parse_initial_states copy_always,
  DiscreteQuadraticModel.from_numpy_vectors offset, to_numpy_vectors return_offset,
  converters dtype): additive, not breaking.
- np.int / np.float default spellings in degrees, to_numpy_vectors, energies:
  replaced by int / float, same type. Not a change.
- Compiled internals (ignored per scope): cimport of cyBQM/cyQM, C++ BQM under the DQM,
  dimod/include headers, cppbqm.pxd, roof_duality/_fix_variables.pyx, libcpp.pxd.
  dimod/bqm/make.py (a generator build script) is removed; not client API.
- serialization/fileview.Section.dump_data / dumps / load signature changes: Section is
  not in fileview's __all__; excluded as internal.
- dimod.utils: the release note names dimod.utils.LockableDict. No such module exists at
  either tag; the path used in BC 3 is dimod/utilities.py.

## Items whose evidence is incomplete (RequireInfoFlag true)
- BC 0, 1, 3, 4, 5, 6, 8, 9, 10, 11, 12, 18, 19: no replacement or migration is
  stated in the release notes, migration guides (none exist in the range), or the
  source; the fix depends on client usage. BC 7 has a documented replacement, so it
  is not flagged. BC 16 has an explicit docstring for the new parameter, so it is not
  flagged either.
- BC 19 and BC 20: dwave-preprocessing source is not in the library clone; its API
  and the inherited composite behaviour are not verified here.
- BC 11: the 0.10.6 JSON decoder (serialization/json.py:84) still calls the removed
  BinaryQuadraticModel.from_serializable. Read from source, not executed.

## Precision pass (locator2.json)
- Removed `?` on generic member names: relabel, index, to_serializable,
  from_serializable (those names occur on many classes).
- Kept `?` on is_writeable (Variables and SampleSet; library-specific name, objects
  passed around without annotations).
- Constructor targets (`#__init__`) are traced through the class name; no `?`.
