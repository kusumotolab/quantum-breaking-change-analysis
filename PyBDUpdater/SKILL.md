---
name: bd-python-repair
description: Agent-led, two-stage repair of Python dependency breaking changes — BDUpdater's workflow ported to Python. Use when upgrading a Python library across versions and adapting the client code that depends on it. Stage 1 mines the library's breaking changes between two versions and compiles locator patterns; Stage 2 locates affected client code with an AST locator, repairs it, and validates the result inside a container sandbox. The agent itself is the reasoning model; only deterministic scripts are bundled.
---

# Dependency Breaking-Change Repair (Python)

## Overview
Upgrade a Python library across a breaking version boundary and adapt the code
that depends on it. Two mandatory stages:

1. **Upstream change mining** — read the library's release notes, migration
   guides, commits and source, author a structured breaking-change (BC) list, and
   compile it into **locator patterns** (`locator.json`, refined to `locatorN.json`).
2. **Downstream locate & repair** — run the **AST locator** on the client to get
   candidate locations, extract their context, decide which are truly affected,
   edit, and validate inside the sandbox.

You are the model. There are no LLM API calls; the criteria you apply live in
`references/`. Only deterministic work is scripted. GitHub access uses `gh` —
no API keys.

## The two stages are decoupled — run them independently
Stage 1 and Stage 2 share **no conversation context**. They communicate only
through files: Stage 1 produces `bc_final_list.json` + `locatorN.json` +
`handoff.json` (the contract), and Stage 2 validates that handoff before touching
a client. Consequences:
- Stage 2 can run in a **fresh session** with no access to the mining discussion.
  Prefer this to keep context small.
- One Stage-1 output can be **reused across many clients**.
- If only one stage is asked for, do only that stage. Do not re-mine in Stage 2,
  and do not require Stage-2 inputs when only mining.

## Inputs — confirm before running (do not guess)
Before starting a stage, check its required inputs and **ask for any that are
missing or ambiguous**. Never invent paths, versions or names.

**Stage 1 (mining) requires:**
- `package_name` — the pip distribution name (`scikit-learn`). Do not infer it
  from the repository name.
- `upstream_repo` — exact `owner/repo` (`scikit-learn/scikit-learn`). Do not infer it
  from `package_name`.
- `import_roots` — the top-level module name(s) clients import (`sklearn`). Do
  not infer from either of the above; the three identities differ often.
- `old_version`, `new_version` — the pip versions the client moves between.
- `library_repo` — a local clone of the library with both versions' tags, and
  the two versions' tags and commits in it (`upstream_old_tag`,
  `upstream_old_commit`, `upstream_new_tag`, `upstream_new_commit`). A tag can
  differ from the pip version: a `v` prefix, or a metapackage whose code is
  released under another distribution's version.
- `api_diff_dir`, `api_diff_project` (optional) — a signature-level API diff of
  the library's releases (`bc_issues.csv`, `pairs_resolved.csv`; the format is
  described in `scripts/api_diff_evidence.py`) and the project name it uses.
- `work_dir` — where Stage-1 artifacts are written. Keep every scratch file
  (helper scripts, drafts) here too; write nothing outside the paths you were given.

**Stage 2 (locate & repair) requires:**
- `handoff.json` from a completed Stage 1.
- `target_client_dir` — the client to repair, as a **clean git working tree**
  whose HEAD is the original code (the baseline every check diffs against).
- `stage2_dir` — where Stage-2 artifacts and the sandbox log are written, and
  any scratch file.
- `sandbox_spec` — the container the client runs in: the image, environment
  variables, extra mounts (read-only host paths such as a constraints file or a
  wheelhouse; writable named volumes such as a package cache) and a memory cap
  (`references/schemas/sandbox.schema.json`). An image alone (`--image`) is
  enough when nothing else is needed.
- `probe_dist` (optional) — the distribution that provides the library in the
  new environment, when it is not `package_name`.
- `dependency_policy` (`update` / `preserve` / `none`), the **install commands**
  that build the new-version environment inside the sandbox, and the
  **validation commands** that define success for this client.

**Client code never runs on the host.** Every install, test or script run goes
through `scripts/sandbox.py exec`, inside the container.

**The install commands build the environment; nothing else does.** Never
install, upgrade or downgrade the library itself by hand: an in-place change of
version leaves the other version's distributions behind and breaks the
environment in ways that are not the client's fault. If the environment gets
into a bad state, stop the sandbox, start it again and rerun the install
commands.

## Scripts (deterministic, no LLM, no keys)
Run with the Python interpreter you were given. All under `scripts/`.
- `transform_targets.py <bc_final_list.json> --import-root ROOT [--out locator.json]`
  → BC list to locator patterns. Fails on anything malformed.
- `handoff.py create|validate ...` → the self-describing Stage-1 handoff:
  identities, hashes, schema and pattern coverage.
- `api_diff_evidence.py --api-diff-dir DIR --project P --from OLD --to NEW [--symbol S] [--summary]`
  → the signature-level changes the API diff recorded in that range, with the
  modules a removed name was offered from (`offered_before`). Source evidence for
  Stage 1 when `api_diff_dir` is given; blind to behaviour changes behind an
  unchanged signature.
- `sandbox.py up|exec|version|status|down --state-dir <stage2_dir> ...`
  → the container sandbox. `up --workspace <target_client_dir> --spec <sandbox_spec>`
  starts it with the client at `/w` and the spec's mounts; `exec` runs one
  command and logs it with its exit code; `version --dist D --module M` records
  which version of D is actually installed and whether M imports.
  Pass each command as **one quoted argument, exactly as declared**:
  `sandbox.py exec --state-dir S -- 'python -m pytest -x -q'`.
- `preflight.py --handoff ... --target-client-dir ... --sandbox-spec ... [--probe-dist ...] --dependency-policy ... --install-command ... --validation-command ... --out preflight.json`
  → validates handoff, git baseline, the sandbox image and spec, dependency
  declarations and commands, and signs them, with every file under the spec's
  read-only mounts.
- `py_locate.py <target_dir> <pattern_file> --import-root ROOT --out locations.json --run-report locate-run.json`
  → the mandatory AST locator. Names are resolved through each file's import
  aliases and local bindings by the bundled `impact_analyzer` (unchanged); the
  locator adds column, use kind and confidence.
- `grep_locate.py <target_dir> <pattern_file> --locate-run locate-run.json [--scope incomplete|all] [--allow-partial] --out ... --run-report ...`
  → supplemental text candidates for files the AST locator could not read (syntax
  errors, star imports). All `low`. Never a replacement.
- `ast_context.py <file> --target-root DIR --locations-file locations.json [--locations-file supplemental-locations.json] [--json]`
  → smallest enclosing function/class/statement per location, with the file's
  library imports and every attached BC id, backend and confidence.
- `repair_report.py init|validate ...` → the per-BC disposition ledger, checked
  against the sandbox log.

## Stage 1 — Upstream change mining
Read **references/bc-extraction.md** for the criteria, **references/validation.md**
for refinement, and **references/schemas/bc.schema.json** for the BC shape.

1. **Collect candidate docs** for every release in `(old_version, new_version]`
   — the client may cross several releases, and each can break it. Use the
   library clone: release notes and changelogs (reno notes live under
   `releasenotes/notes/`, changelogs in files such as `CHANGELOG.md` or
   `doc/whatsnew/`), migration / upgrade guides, README, deprecation docs.
   `git -C <library_repo> diff --name-only <upstream_old_tag> <upstream_new_tag>`
   finds the files that changed; for a cumulative file (`CHANGELOG.md`, a README)
   read the diff itself (`git diff <old_tag> <new_tag> -- <file>`) and keep only
   the added lines and the sections for versions in range. Plus breaking commits
   between the tags: read whole messages (`git -C <library_repo> log --format=%H%n%B
   <old_tag>..<new_tag>` when the clone has the history, otherwise
   `gh api repos/<upstream_repo>/compare/<old_tag>...<new_tag>`), and include
   conventional-commit `!` subjects and `BREAKING CHANGE:` bodies or footers, not
   only subjects that start with that phrase. GitHub releases via
   `gh api repos/<upstream_repo>/releases` when the clone lacks notes. Keep upgrade
   notes, removals, deprecations-turned-removals and changed defaults.
2. **Extract BCs** into `work_dir/bc_candidate_list.json` following the schema and
   the evidence-first / RequireInfoFlag rules. Choose `Changed_object.type`
   carefully (it decides the pattern kind) and set `bc_type` to one of the 16
   categories or `null`.
3. **Verify against source** — do not trust the notes alone. For every locatable
   BC, confirm in the library clone that the change is real between the two tags
   (`git show <tag>:<path>`, `git diff <old>..<new> -- <path>`). When an API
   diff is given, use `api_diff_evidence.py` to confirm signature-level changes
   and to enumerate every module the old name was importable from
   (`offered_before`). Drop or downgrade a BC you cannot confirm rather than emit
   a pattern that fires on nothing. An API diff cannot see a behaviour change
   behind an unchanged signature (a changed default inside a function body):
   confirm those from source.
4. **Refine** every BC with `RequireInfoFlag: true` or with issue/PR/commit
   references (validation.md), then a final alignment pass so `Changed_object`
   covers every API named in the description and adaptation. Write
   `work_dir/bc_final_list.json` = `{"breaking_changes": [...]}`.
5. **Generate patterns** (read **references/locator-language.md**):
   `transform_targets.py bc_final_list.json --import-root <root> --out work_dir/locator.json`.
   List every entry point as its own target (`lib.run_job` *and*
   `lib.jobs.runner.run_job`). Do not hand-write patterns; the transformer
   is the compiler and the validation boundary.
6. **Precision pass** — decide per pattern whether each `?` (untraced receiver)
   is justified and write `work_dir/locatorN.json` (same array, only `pattern`
   strings edited). Mandatory: `--precision-reviewed` in the handoff.
7. **Create and validate the handoff**:
   `handoff.py create ... --bc-list bc_final_list.json --pattern-file locatorN.json --precision-reviewed --out handoff.json`,
   then `handoff.py validate handoff.json`. Stage 1 is incomplete until it passes.

Stage-1 deliverables: `bc_final_list.json`, `locator.json`, `locatorN.json`,
`handoff.json`.

## Stage 2 — Downstream locate & repair
Read **references/repair.md** for decision criteria. This stage needs only a
validated `handoff.json` and a client; it can start cold. Do not re-mine.

1. **Preflight**: `handoff.py validate`; start the sandbox
   (`sandbox.py up --state-dir <stage2_dir> --workspace <target_client_dir> --spec <sandbox_spec>`);
   run `preflight.py ... --sandbox-spec <sandbox_spec> --out <stage2_dir>/preflight.json`,
   passing every install command and every validation command as given. Stop if
   it fails.
2. **Locate** (mandatory baseline):
   `py_locate.py <target_client_dir> <handoff.pattern_file> --import-root <root> --out locations.json --run-report locate-run.json`.
   An empty result is meaningful only after a complete run. If the run report
   says `supplemental_required: true` (files it could not read, or star imports), the
   supplemental scan is mandatory: run `grep_locate.py ... --locate-run
   locate-run.json` (default `--scope incomplete`: the files the locator could
   not read, every pattern searched, filtered ones without their filter) and
   review its candidates too. It may also run as extra recall over every file
   (`--scope all`, with `--allow-partial` to skip filtered patterns, which it then
   lists for review), never as a replacement for the locator.
3. **Extract context** for every file with a location:
   `ast_context.py <file> --target-root <target_client_dir> --locations-file locations.json [--locations-file supplemental-locations.json]`.
4. **Initialize the ledger**:
   `repair_report.py init --handoff ... --preflight ... --locate-run ... [--supplemental-run ...] --state-dir <stage2_dir> --out <stage2_dir>/repair_report.json`.
   Every BC, including environment/config/not-found ones, must end with a
   final disposition.
5. **Decide & repair** each snippet: map `pattern_id` → BC in `bc_final_list.json`;
   apply repair.md (confirm real impact, watch same-named unrelated APIs, treat
   `low` confidence cautiously, preserve formatting, edit in place). Skip
   uncertain or unaffected snippets.
6. **Update dependency declarations** per policy: with `update`, every manifest
   declaration of `package_name` (requirements*.txt, pyproject.toml, setup.py,
   setup.cfg, environment.yml) must admit `new_version`; add any newly required
   dependency there too, at a stable released version. If the client keeps a
   lockfile (`poetry.lock`, `uv.lock`, `Pipfile.lock`, `pdm.lock`), regenerate it
   with the client's own tool inside the sandbox; never hand-edit it.
7. **Config / environment BCs**: scan for the named config files and check
   runtime requirements; record dispositions even when nothing is edited.
8. **Validate in the sandbox**: run the declared install commands (and any
   extra install your repair needs — record those in
   `extra_install_commands`), then `sandbox.py version --dist <probe_dist>
   --module <import root>` (`probe_dist` defaults to `package_name`), then each
   validation command via `sandbox.py exec`, exactly as declared.
   Record every validation command with its `exec_seq` (printed by
   `sandbox.py exec`) and status in `repair_report.json`. A failing validation
   means the stage is not complete; go back to step 5. If you change any file,
   run the validation again.
9. **Validate the ledger**: `repair_report.py validate <stage2_dir>/repair_report.json`.
   It rejects missing BC ids, pending/manual/blocked dispositions, artifact
   tampering, validation commands that differ from preflight, did not run in the
   sandbox or did not pass, a stale version probe, source edits made after
   validation, claimed edits that never happened, and dependency declarations
   that violate the policy.
10. **Stop the sandbox** (`sandbox.py down --state-dir <stage2_dir>`) and report:
   the dispositions, the diff (`git -C <target_client_dir> diff`), and the
   validation result.

## Notes
- Keep pattern files as JSON arrays.
- `environment`-type BCs are recorded but not locatable.
- Locations are exact relative paths with 1-based lines and 0-based UTF-8 byte
  columns; in a notebook, `cell` / `cell_line` say where to edit. Never match
  locations by basename.
- Never delete or weaken tests, rewrite validation commands, catch-and-ignore the
  new error, or pin the library back to the old version to make validation pass.
- Prefer running one client end-to-end and reviewing the diff before batching.
