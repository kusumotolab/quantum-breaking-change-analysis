# dimod 0.9.16 -> 0.10.6: Stage 1 verification record

Library: `library/` (tags `0.9.16` = 40988c3b, `0.10.6` = 74ac365d; both match the inputs).
Scripts: `work/scratch/` (`api_snapshot.py`, `api_diff.py`, `make_candidates.py`). Nothing was imported or executed from the library; sources were read with `git show` and parsed with `ast`.

## Sources read
- Release notes: `releasenotes/notes/` (58 reno files, all added in this range). Read every file with an `upgrade`, `deprecations` or `fixes` section, and the keyword hits (remove, deprecat, replac, renamed, default).
- `docs/release_notes.rst` is a stub (`.. release-notes::`); no separate migration guide exists in `docs/`.
- Commits in `0.9.16..0.10.6` (404): subjects and bodies matching remove, deprecat, promote, move, `BREAKING`, `!:`.
- Source: top-level package exports, class bases and members (AST, with import and base-class resolution), and each candidate's body at both tags.
- `api_snapshot.py` / `api_diff.py`: the public-name and signature diff, cross-checked by hand for each BC.

## Limits
- Cython (`.pyx`/`.pxd`) is not parsed. Cython-implemented members (for example `Variables` base `cyVariables`, `AdjVectorBQM`) were checked by grep, not by signature. The AST diff reports them as unknown, not as removed.
- The AST diff also reports star-import and import-alias artifacts as "removed" (e.g. `dimod.random`, `dimod.eq`). Those were discarded; only names with a definition or public export were kept.
- No API diff directory was given, so the signature diff is the AST comparison above.
- No test was run and no client was involved (Stage 1 scope).

## Result
- `bc_final_list.json`: 29 BCs (Ids 0-28), 73 patterns after `transform_targets.py`.
- `bc_candidate_list.json`: the 29 confirmed BCs plus 14 candidates dropped with their reasons.
- `locator.json`: 73 patterns. `locatorN.json`: same array; every `?` was reviewed (see below).
- `handoff.json`: created with `--old-commit 40988c3b...` and `--new-commit 74ac365d...`; `handoff.py validate` passed.

## Precision pass (`?` on untraced receivers)
All 14 `?` patterns are kept: BC 3/4 `is_writeable` (SampleSet), BC 11 `to_serializable`/`from_serializable`, BC 12 `iter_linear`, BC 13 `iter_interactions`, BC 14 `remove_offset`, BC 16 `add_offset`, BC 22/23 Variables `is_writeable`. The members are dimod-specific, and BQM/SampleSet/Variables objects are often passed around unannotated. None of them is a generic name, so none was removed. Members that are generic or reached through a direct import were set `uncertain: false` in the BC list (`index`, `base`, `info`, `relabel`, `from_numpy_vectors`, `to_numpy_vectors`, `__init__`).

## Dropped candidates (not breaking for 0.9.16 -> 0.10.6)
- AdjVectorBQM / AdjDictBQM deprecation: still present at 0.10.6; removal scheduled for 0.11.0.
- ExtendedVartypeLike / dimod.typing removal: absent at 0.9.16.
- symbolic() context and BQM arithmetic: added and removed inside the range; absent at 0.9.16.
- QuadraticModel, CQM and DQM additions: new in the range.
- Top-level `fix_variables`: depends on whether the compiled extension is present at 0.9.16; standard builds agree.
- `dimod/bqm/make.py`: build helper.
- `parse_initial_states` / `as_samples` copy fixes: bug fixes.
- Superset energies; optional Spin/Binary/Integer labels: relaxations.
- Additive optional parameters; numpy-alias internal fixes; cyBQM cimport; DQM internal C++ BQM; BQM.shapeable and to_networkx_graph deprecations (deprecation only, not checked against the old tag).

## Unresolved (recorded as RequireInfoFlag true)
- BC 2 `lockable_method`, BC 6/7 AdjArrayBQM / AdjMapBQM, BC 8 `ExtendedVartype` semantics, BC 9 subclassing BQM, BC 11 `to_serializable` / `from_serializable`, BC 20 `FileView` class-type uses, BC 21 `Variables.relabel`, BC 24 `Variables.index` on unknown labels, BC 18 `to_numpy_vectors` result dtype, BC 28 default float64 storage. Each has no upstream migration in the sources, or the migration depends on how the client uses the value.
