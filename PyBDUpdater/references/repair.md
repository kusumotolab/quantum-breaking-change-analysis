# Stage 2 — Repair decision criteria

The locator gives candidate locations (recall). You provide precision and the
actual fix. For each context snippet (ast_context.py) and the matching BC (via
`pattern_id` = `changelogId`), decide and act. BDUpdater's repair rules, ported.

## Decide: is this snippet actually affected?
- Confirm the snippet is **definitively** hit by the BC per `BC_description`.
- Watch for **same-named but unrelated APIs**. Judge from the imports and the
  receiver's origin. `low` confidence (untraced receiver, star import, text
  hit) is an explicit signal to check provenance before changing anything.
- Some uses remain valid under the new version — confirm a change is needed
  (a call that already passes the parameter whose default changed is not
  affected by the default change).
- If the break depends on runtime state and the snippet only *might* be
  affected, do **not** edit. Note what would decide it, and move on.
- Run the validation commands in the sandbox before editing, to see how the
  client actually fails under the new version. The error is evidence; it is not
  the whole list — a client can fail at the first break and hide the rest.

## Act: when affected
- Apply the evidence-backed `Adaptation_method` (Before → After). If it looks
  unsafe or incomplete, do not invent a better migration from memory: reopen the
  cited upstream evidence (the library clone at `upstream_new_tag`, the migration
  guide), record what you used in the report's `evidence`, or leave the hit as
  `manual` and say why.
- Edit in place and preserve structure and formatting — indentation, quoting,
  line breaks — so the change is a drop-in replacement.
- A new `import` may be added next to the existing library imports of the file,
  if it does not shadow a name the file already uses.
- If a repair needs changes elsewhere in the file, do a whole-file pass for
  that file rather than an unsafe local edit.
- Do not restructure the client: no Python 2 → 3 rewrites, no reformatting, no
  unrelated refactors or cleanups.
- If the BC only **adds** behaviour behind a new option with no side effects, you
  may conservatively pass the option that preserves the pre-upgrade behaviour.
- Notebooks (`.ipynb`): edit the cell source the location's `cell` /
  `cell_line` points to; keep the notebook JSON valid; do not clear or rewrite
  outputs.

## Do not
- No speculative or heuristic changes; no edits to unaffected or uncertain snippets.
- Never make validation pass by deleting or skipping tests, loosening
  assertions, catching and ignoring the new exception, editing the validation
  commands, or pinning the library back to the old version.

## Dependencies
- After repairing a client for distribution `L` at version `V`, update every
  manifest declaration of `L` so it admits `V` (`L==V`, or a range that
  includes `V`) when the policy is `update`. Leave manifests byte-identical when
  it is `preserve`.
- When the install commands build a pinned environment (a lock or constraints
  file installed exactly), never move a pin. If the fix needs a companion
  package the environment lacks, add it to the manifest and install it in the
  sandbox the way the install commands install theirs — the same installer and
  the same options (`--no-deps`, an index, a date cutoff) — as
  `'<name>==<version>'`, plus any of its own dependencies the environment lacks.
  List those commands in the report's `extra_install_commands`, so whoever
  checks the repair can rebuild the same environment. Never reinstall or
  upgrade a pinned package.
- A newly required dependency goes in at a stable released version, never a
  pre-release.
- Do not hand-edit lock or freeze files that a tool generates. When the client
  keeps one (`poetry.lock`, `uv.lock`, `Pipfile.lock`, `pdm.lock`) and the policy
  is `update`, regenerate it with the client's own tool inside the sandbox;
  otherwise leave it. Say which in the report's notes.

## Completion ledger
Initialize `repair_report.json` from the validated handoff, the preflight and
the locate run(s) so it is hash-bound to the exact inputs. Every BC must end as
one of `repaired`, `unaffected`, `not_found`, `environment_checked` — or
`manual` / `blocked`, which mean the stage is **not** complete. Record changed
files, evidence and notes for each.

Then run, in the sandbox and in this order: the declared install commands, any
`extra_install_commands`, `sandbox.py version --dist <probe_dist> --module <import root>`, and every
declared validation command exactly as declared. Record each validation command
with the `exec_seq` that `sandbox.py exec` printed and `status: passed`. If you
edit anything afterwards, validate again: the validator rejects source files
modified after validation started.

`validation.overall` is `passed` only when every declared command passed; use
`unverified` only when validation genuinely cannot run (and say why), and never
record a failure as a pass.

## Config-type BCs
For `Changed_object.type == "config"`, the locator does not apply. Scan the
client for the named file(s) (`moduleName`) and apply the same decide/act
criteria to their contents.
