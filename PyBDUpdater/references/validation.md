# Stage 1b — Refining breaking changes with evidence

Refine any BC with `RequireInfoFlag: true` or with issue/PR/commit/URL
references until it is clear, complete and locatable. BDUpdater's rules, with
the library clone and, when one is given, a signature-level API diff as
additional evidence.

## Which evidence to gather, by cue

| Cue in the BC | Action |
|---|---|
| Issue/PR of **this** library (`#11789`, `/pull/11789`) | `gh pr view N --repo <upstream_repo> --json title,body,files,commits` / `gh issue view N --repo <upstream_repo>` |
| Issue/PR of **another** project, or a doc URL | fetch that page |
| A commit SHA | `git -C <library_repo> show <sha>` |
| No migration steps and no reference; an API was removed | search: `gh search issues --repo <upstream_repo> "<name>"`, `git -C <library_repo> log -S<name> <old_tag>..<new_tag>` |
| Unsure which modules offered the name | `api_diff_evidence.py --symbol <name>` (`offered_before`, with an API diff), and `git -C <library_repo> grep -n "<name>" <old_tag> -- '*/__init__.py'` |
| Unsure what replaced it | the migration guide; the new version's tests and examples (`git -C <library_repo> grep -n <new_name> <new_tag> -- test/`) |

Prefer detailed issue/PR context over guessing. When a PR is referenced, its
changed files and commit messages are the strongest evidence for the exact
affected entities.

Source proves that an entity or signature exists and what it does. It does
**not** by itself prove that an old usage should migrate to a new one. The
old → new mapping needs a migration guide, PR/commit diff, versioned tests or
examples, or another explicit upstream source.

## Never infer the migration from release-note wording
Release notes say *that* something broke, rarely *how to fix it*. Treat these
verbs as a hard trigger to open the PR or source before writing
`Adaptation_method`: **refactored, reworked, split, merged, replaced, renamed,
moved, consolidated, unified, redesigned, folded into, superseded**.

Before finalising `Adaptation_method`, require all of:
- the replacement API (if any) **exists** at `new_version`;
- its **signature and semantics** are read from the source: do the parameters
  differ, does the return type or shape differ, is it a public API;
- the old → new mapping is backed by the guide/PR/tests, not invented.

A replacement that exists is not automatically a drop-in. When the new API
returns a different kind of result (a different type, shape or meaning), say so
in the adaptation and in the BC description.

If the sources give no concrete migration, set `RequireInfoFlag: true` and state
that no official migration exists and the fix depends on how the client used
the old API. Do not fabricate a Before → After.

## GitHub access
- No API keys in this skill. Use the `gh` CLI (already authenticated) or a web
  fetch for public pages.
- Breaking commits between the versions: `git -C <library_repo> log
  --format=%H%n%B <old_tag>..<new_tag>`, or `gh api
  repos/<upstream_repo>/compare/<old_tag>...<new_tag>`; inspect subject, body and
  footer for `BREAKING CHANGE:` and conventional-commit `!` markers.

## Source-code verification (before final alignment)
Release notes are vague, incomplete or stale. Before a BC becomes a pattern,
confirm the change is real between the two tags in the library clone:
- **Removed / renamed name**: absent (or moved) at `upstream_new_tag`, present
  at `upstream_old_tag`. With an API diff, `api_diff_evidence.py --symbol <name>`
  shows the release pair in which it saw the name go.
- **Signature change**: open the definition at both tags; confirm the
  parameter added/removed/reordered or the default changed.
- **Behaviour change behind an unchanged signature**: an API diff cannot see these.
  Confirm from the function body at both tags, or from a test that asserts the
  new behaviour.
- **Replacement API** named in `Adaptation_method`: confirm it exists at
  `upstream_new_tag`.
- **Module removed or moved**: the path is gone at the new tag
  (`git -C <library_repo> ls-tree -r --name-only <new_tag> | grep <path>`), and
  the exact old import no longer resolves: a missing file is not enough when the
  package re-exports the name from `__init__.py`, keeps a compatibility shim
  module, or answers it from a module-level `__getattr__` (often with a
  `DeprecationWarning`). Check those at the new tag.
- **Argument-conditional break** (before writing `argFilters`): confirm in the
  source, at both tags, that the break really depends on the arguments — the
  parameter whose default changed, the keyword that was removed. `omits:NAME@P`
  counts P in the old signature as a client writes the call (`self` not
  counted). If the condition cannot be confirmed, write no filter
  (locator-language.md).

Outcome per BC:
- **Confirmed** → keep; tighten `Changed_object` to what the code shows.
- **Cannot confirm** → no locatable pattern: drop the BC, or keep it as a
  non-locatable record (`environment`, with the doubt stated in `RequireInfo`);
  never keep a locatable type with the doubt hidden in prose.

## Refinement criteria (when a BC is done)
Clear `RequireInfoFlag` only when all hold:
- **Clarity** — every entity is explicit.
- **Scope** — `targets` list *all* affected APIs and entry points; nothing
  vague; nothing unrelated pulled in from noisy context.
- **Migration** — explicit Before → After, ideally from library examples/tests.
- No hallucination.

Keep the JSON shape identical to the schema.

## Final alignment
One pass over each BC so `targets` cover every API named in `BC_description`
and `Adaptation_method`.

## (Optional) Undocumented BCs from tests
Diff the library's tests between the tags. A test signals a BC when it asserts
a new error, stricter input validation, a changed return or default, new
immutability, or a renamed or removed API. Ignore tests that only cover internal
logic, formatting, non-breaking additions or performance. Author such findings
with the same schema and merge them into the list, consolidating near-duplicates
that describe the same underlying change.
