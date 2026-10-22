# Stage 1a — Mining breaking changes from upstream sources

You are the analyst. There is no separate LLM to call; you read the sources and
author the structured BC list yourself. These criteria are BDUpdater's
extraction rules, ported to Python libraries.

## Scope
- Every breaking change introduced in a release **after `old_version` and up to
  and including `new_version`**. A client that moves 0.39 → 1.2 crosses every
  release in between, and each one can break it.
- Python-visible changes only: what a client's `import`, call, attribute access,
  subclass or configuration can hit — `_`-prefixed names included when clients
  can reach them (a removed `_internal` helper breaks a client that imported it).
  Ignore changes to compiled internals, build tooling and type-stub-only changes.
- A breaking change is any modification that makes previously-working client
  code fail (error at import or run time) **or silently change behaviour** —
  a changed default, a changed return type or shape, a changed result.

## Where to look, ranked by relevance
1. Release notes / changelogs for every release in range, wherever the project
   keeps them: reno notes (`releasenotes/notes/**/*.yaml`, sections `upgrade`,
   `deprecations`, and `features` that replace something), changelog files
   (`CHANGELOG.md`, `doc/releases/changelog-*.md`, sections "Breaking changes"
   and "Deprecations"), "what's new" pages (`doc/source/whatsnew/`), or GitHub
   release notes.
2. Migration / upgrade guides (`docs/migration_guides/`, "migrating to 2.0",
   "upgrading to …").
3. Deprecation notices in the *old* version's docs and source
   (`DeprecationWarning`, `@deprecate_func`, `@deprecated`): a deprecation in
   range is usually a removal by `new_version`.
4. `README` and deprecation docs.
5. External pages referenced by the above.
6. Commits between the two tags whose subject, body or footer marks a break:
   `BREAKING CHANGE:`, conventional-commit `!` (`feat!:`), or equivalent explicit
   language (`remove`, `deprecat`). Read whole messages (`git log --format=%B`, or
   `gh api .../compare/<old>...<new>`; see validation.md).

Filter cumulative documents to the sections for versions in range. When the old
and new copies of a document both exist, diff them and keep only the added lines.

Keyword hints: `breaking`, `remove`, `deprecat`, `migrat`, `replac`,
`no longer`, `default`, `renamed`, `moved`.

## Evidence-first / non-hallucination
- Prefer explicitly marked BCs ("upgrade note", "breaking change", "removed").
- If none are marked, infer only from the provided content.
- Every description, example and claim must be backed by the sources. Do not
  guess entities, versions or adaptation code from general knowledge.

## Authoring each BC (schema: references/schemas/bc.schema.json)
- **`bc_type`** — one of 16 signature-level change categories, each an AexPy
  change kind and the vocabulary an API diff reports, or `null` for a change
  none of them names. Do not invent categories, and do not stretch one to fit:

  | `bc_type` | the signature change |
  |---|---|
  | `class_removal` | a public class is gone (a rename counts) |
  | `method_removal` | a public function or method is gone (a rename counts) |
  | `alias_removal` | a module no longer binds a name, so importing it from there fails |
  | `field_removal` | a public attribute is gone, `@property` included |
  | `base_class_removal` | a class no longer inherits one of its bases |
  | `attribute_type_change` | an attribute's declared type is a different type |
  | `required_param_addition` | a parameter without a default is added |
  | `required_param_removal` | a parameter without a default is removed |
  | `optional_param_addition` | a parameter with a default is added |
  | `optional_param_removal` | a parameter with a default is removed |
  | `param_reordering` | parameters on both sides change position |
  | `default_value_addition` | a required parameter gets a default |
  | `default_value_removal` | a parameter loses its default and becomes required |
  | `default_value_change` | a default becomes a different value |
  | `var_positional_removal` | `*args` is removed |
  | `var_keyword_removal` | `**kwargs` is removed |

  Everything else is `null`: a changed return type or value (`encode` returning
  `str` instead of `bytes`), a changed result or exception behind the same
  signature, an environment requirement.
- **`Changed_object.type`** — how a client touches the API. It decides the
  pattern kind:
  - `reference` — any use: import, call, attribute read, base class. The
    right type for **removals and renames**: `from sklearn.cross_validation
    import train_test_split` breaks at the import, not at the call.
  - `import` — only import statements matter (a module moved or removed).
  - `call` — calls change (signature, arguments, return value). Add
    `argFilters` only when the evidence says the break depends on the arguments.
  - `read` / `write` — attribute get / set changes.
  - `subclass` — clients that inherit from a class break (an abstract method
    added, a base class removed, a hook renamed).
  - `config` — an external file (set `moduleName` to the file name).
  - `environment` — Python version, platform, optional dependency (not
    locatable; still record it).
- **`Changed_object.targets`** — fully qualified names a client can write:
  - module, class or function: `{"fqn": "lib.run_job", "member": null}`
  - a member reached through an object: `{"fqn": "lib.core.Table",
    "member": "old_method"}`; a constructor change: `"member": "__init__"`.
  - **List every entry point as its own target.** A name importable from
    `lib`, `lib.core` and `lib.core.table` needs all
    three, or clients importing it the other way are missed. When an API diff
    is given, `api_diff_evidence.py` prints `offered_before`, the modules the old
    name was importable from.
  - No wildcard members: if the member set cannot be enumerated, keep the BC
    and say so in `RequireInfo`; do not write `"*"`.
  - `uncertain: true` allows matching `.member` on receivers the locator cannot
    trace to the library. Use it when objects of this class commonly lose their
    provenance (function parameters without annotations, attributes of `self`);
    the precision pass decides (locator-language.md).
- **`argFilters`** (call only) — `minArgs`/`maxArgs`, `keywords` (the call
  passes this keyword), `omits` (the call relies on this parameter's default:
  `{"name": "level", "position": 2}`). `omits` is how a
  **default-value change** is located: only calls that do not pass the
  parameter are affected. Write filters only when the evidence states the
  condition; a wrong filter hides affected code.
- **`Adaptation_method`** — explicit Before → After code. Ban vague phrasing
  ("use the new API") unless truly no alternative exists. Do **not** infer the
  migration from the release-note sentence — especially when it says
  *refactored / split / reworked / replaced / renamed / merged / moved*. The fix
  must come from the migration guide, PR, source or tests, or the BC gets
  `RequireInfoFlag: true` (validation.md).
- **`Reference`** — every source: note file paths with tags, URLs, PR/issue
  numbers, commit SHAs.

## RequireInfoFlag — when to defer to Stage 1b
Set `RequireInfoFlag: true` and say exactly what is missing in `RequireInfo` when:
- the enumeration is incomplete ("such as", "etc.") and you cannot make it exact;
- adaptation guidance is generalised or missing;
- terminology or parameters are undefined.

## Output
`bc_candidate_list.json`, refined to `bc_final_list.json`, as
`{"breaking_changes": [ ... ]}`. Ids are unique non-negative integers from 0.
After pattern generation and the precision pass, create and validate
`handoff.json`; Stage 1 is incomplete without it.
