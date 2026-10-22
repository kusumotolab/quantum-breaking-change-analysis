# PyBDUpdater

A Skill for coding agents that repairs client code against the breaking changes of a Python
dependency when it is upgraded to a new version.
It ports the two-stage design of BDUpdater (Xia et al., FSE 2026) from JavaScript to Python.

The agent that reads the Skill (Claude Code, for example) does all of the investigating,
judging, editing and progress management.
The bundled scripts take only the deterministic work, and never call an LLM API.

This directory is the Skill itself.

- [`SKILL.md`](SKILL.md): the two-stage procedure and the input contract
- [`references/`](references): extracting changes, confirming them with evidence, repairing, the pattern language, and the JSON shapes (`schemas/`)
- [`scripts/`](scripts): generating patterns, locating, extracting context, the handoff, preflight, the sandbox, and verifying completion

## Running it yourself

As with BDUpdater, there is no dedicated run command. Install the Skill in a coding agent (here, Claude Code) and ask for Stage 1 and Stage 2 in separate sessions.
The agent asks back for any missing input (SKILL.md: "ask, do not guess").
The example below upgrades pandas 1.5.3 → 2.0.0, with `~/mig/` as the working place.

### 0. Check the prerequisites

```bash
docker info > /dev/null && echo docker ok          # client code runs only inside containers
python3 -c "import packaging" && echo packaging ok  # the Skill's scripts run on the host's Python 3.10+
gh auth status                                      # Stage 1 reads releases and PRs
claude --version                                    # Claude Code
```

### 1. Install the Skill (not into the target repository)

```bash
mkdir -p ~/.claude/skills && cp -r PyBDUpdater ~/.claude/skills/bd-python-repair
```

The target repository is the side that gets rewritten and diffed, so do not put the Skill there.
Instead of installing it as a skill, you may also hand it over in the prompt as "read `<path>/SKILL.md`" (the experiment does this).
For Codex and similar agents, `agents/openai.yaml` (the same shape as BDUpdater's) gives the display name and the default invocation.

### 2. Gather the materials

```bash
mkdir -p ~/mig && cd ~/mig
# the library (tags for both versions are needed; used in Stage 1 only)
git clone https://github.com/pandas-dev/pandas pandas
git -C pandas tag | grep -x -e v1.5.3 -e v2.0.0
# the repository to repair: a separate clone or a branch, committed with no changes (HEAD is the baseline)
git clone <your repository> client && git -C client status --short   # nothing printed is right
# the new version's environment: if an image is enough, this is all
echo '{"image": "python:3.11-slim"}' > sandbox.json && docker pull python:3.11-slim
```

Decide the install and validation commands.

- Install: the commands that build the new version's environment from an empty container. Even if requirements pin the old version, installing the new version explicitly at the end gives the new environment (e.g. `pip install -r requirements.txt`, `pip install "pandas==2.0.0"`)
- Validation: the commands whose success means "repaired" (e.g. `python -m pytest -q`, a script you actually want to run)

### 3. Stage 1: investigate the library's changes

Start Claude Code in `~/mig` (`cd ~/mig && claude`) and paste the following.

```text
Use bd-python-repair and run Stage 1 only.
package_name: pandas
upstream_repo: pandas-dev/pandas
import_roots: [pandas]
old_version: 1.5.3
new_version: 2.0.0
library_repo: ~/mig/pandas
upstream_old_tag: v1.5.3
upstream_new_tag: v2.0.0
work_dir: ~/mig/stage1
```

It is done when the agent reports that `handoff.py validate` passed. Look over `~/mig/stage1/bc_final_list.json` (the list of breaking changes).
For the same pair of versions, this result can be reused for other repositories.

### 4. Stage 2: repair the repository (in a new session)

So as not to carry over the Stage 1 conversation, restart Claude Code (or `/clear`) and paste the following.

```text
Use bd-python-repair and run Stage 2 only.
handoff: ~/mig/stage1/handoff.json
target_client_dir: ~/mig/client
stage2_dir: ~/mig/stage2
sandbox_spec: ~/mig/sandbox.json
dependency_policy: update
install_commands:
  - pip install -r requirements.txt
  - pip install "pandas==2.0.0"
validation_commands:
  - python -m pytest -q
```

`dependency_policy` is `update` to bring the dependency declarations to the new version, `preserve` to keep them untouched, and `none` when there are no declarations.

### 5. Check the result

```bash
git -C ~/mig/client diff                                                   # the repaired code
python3 ~/.claude/skills/bd-python-repair/scripts/repair_report.py validate ~/mig/stage2/repair_report.json
```

- `repair_report.json`: what was done for each breaking change (repaired / not affected / not found / environment checked), and the validation result
- `locations.json`: the places the locator found. `exec_log.main.jsonl`: the commands run in the sandbox and their exit codes
- `validate` checks against the execution record, not against the report. When it fails, it shows what does not match

| What you prepare | Its counterpart in BDUpdater |
|---|---|
| The repository to repair (a git work tree with no changes) | `target_client_dir` |
| A clone of the library (with the tags of both versions) | `new_version_source` |
| The new version's environment: a Docker image and the install commands | package manager / lockfile policy |
| The validation commands | validation commands |

## Procedure

### Stage 1: investigate the upstream changes

It deals with the library only. The agent:

1. collects the release notes, migration guides, commits and source between the old and the new version
2. writes the list of breaking changes, `bc_final_list.json`
3. confirms each change against the library's source (the tags of both versions)
4. converts the list into locator patterns, `locator.json`
5. reviews the patterns' precision and writes `locatorN.json`
6. creates `handoff.json` and validates it

Made once per pair of versions, the Stage 1 result can be reused for several clients on the same pair.

### Stage 2: locate the client's code and repair it

In a new session that does not inherit the Stage 1 conversation, with only `handoff.json` and the client as input. The agent:

1. passes preflight (checks the handoff, the git baseline commit, the sandbox, the dependency declarations and the commands, and signs them)
2. finds the affected places with the AST locator (`py_locate.py`), and fills in with a text search (`grep_locate.py`) for files it cannot read
3. extracts the context of each place, judges whether it is really affected, and repairs it
4. brings the dependency declarations to the new version
5. builds the new version's environment in the container sandbox and runs the validation commands
6. records what was done for every change, and checks it with `repair_report.py validate`

## Inputs

BDUpdater's input contract, replaced item by item for Python.
No input assumes a particular library or benchmark.

### Stage 1

| BDUpdater | PyBDUpdater | What it is |
|---|---|---|
| `package_name` | `package_name` | The pip distribution name (`scikit-learn`) |
| `upstream_repo` | `upstream_repo` | `owner/repo` (`scikit-learn/scikit-learn`) |
| `tapir_client_name` | `import_roots` | The top-level module names a client imports (`sklearn`). Not guessed from the two above |
| `old_version`, `new_version` | `old_version`, `new_version` | The pip versions the client moves from and to |
| `new_version_source` | `library_repo`, and the tags and commits of both versions | A clone of the library with the tags of both versions. Tags can differ from the pip versions |
| — | `api_diff_dir`, `api_diff_project` (optional) | A record of a signature-level API diff (`bc_issues.csv`, `pairs_resolved.csv`). If given, it is used to confirm changes and to list the modules that could be imported |
| `work_dir` | `work_dir` | Where the artifacts go |

### Stage 2

| BDUpdater | PyBDUpdater | What it is |
|---|---|---|
| `handoff.json` | `handoff` | The Stage 1 handoff |
| `target_client_dir` | `target_client_dir` | The client to repair: a git work tree with no changes, its original code at HEAD |
| — | `stage2_dir` | Where the Stage 2 artifacts and the sandbox's execution record go |
| TAPIR's runtime | (bundled; nothing to prepare) | |
| — | `sandbox_spec` | The container the client runs in: image, environment variables, extra mounts, memory limit. An image alone is fine |
| package manager and lockfile policy | `install_commands`, `dependency_policy` | The commands that build the new version's environment inside the sandbox, and how the dependency declarations are treated (`update / preserve / none`) |
| validation commands | `validation_commands` | The commands that decide this client's success |
| — | `probe_dist` (optional) | The distribution that provides the library in the new environment, only when it differs from `package_name` |

An example of the sandbox spec (`references/schemas/sandbox.schema.json`):

```json
{"image": "python:3.11-slim",
 "environment": {"PIP_CONSTRAINT": "/constraints/new.txt"},
 "mounts": [{"source": "/abs/path/constraints", "target": "/constraints"},
            {"volume": "pip-cache", "target": "/root/.cache/pip"}]}
```

- Host paths are mounted read-only. Named volumes (package caches) are writable
- The client is mounted at `/w`
- Preflight signs the hash of the spec file and of every file under a read-only mount. If a lock or constraints file is rewritten afterwards, `repair_report.py validate` refuses

## Requirements

- docker: client code never runs on the host, only inside the sandbox
- the host's Python (3.10 or later) with packaging
- `gh` for the research (Stage 1)

## Correspondence with BDUpdater

The files correspond as follows. SKILL.md's sections are in the same order as BDUpdater's.

| BDUpdater | PyBDUpdater |
|---|---|
| `SKILL.md` (`dep-bc-repair`) | `SKILL.md` (`bd-python-repair`) |
| `references/bc-extraction.md`, `validation.md`, `repair.md` | Same names |
| `references/pattern-language.md` | `references/locator-language.md` |
| The 7 files of `references/schemas/` (bc, bc-list, handoff, preflight, repair-report, supplemental-run, tapir-run) | The 7 that correspond to them (bc, handoff, preflight, repair-report, supplemental-run, locate-run, sandbox; bc-list is described in bc.schema.json) |
| `scripts/transform_patterns.py` | `scripts/transform_targets.py` |
| `scripts/tapir_locate.py` | `scripts/py_locate.py` (the pattern syntax is `locator_lang.py`) |
| `scripts/ripgrep_locate.py` | `scripts/grep_locate.py` |
| `scripts/ast_context.py`, `handoff.py`, `preflight.py`, `repair_report.py` | Same names |
| `static_components/` (TAPIR) | `scripts/impact_analyzer/`, `scripts/library_model/` (name resolution) |
| — | `scripts/sandbox.py`, `manifests.py`, `api_diff_evidence.py`, `pybd_common.py` |

What each component was replaced with:

| BDUpdater (JavaScript) | PyBDUpdater (Python) |
|---|---|
| TAPIR's access path patterns | `locator_lang.py`, of the form `<kind> <fully qualified name>[#member][?] [filter]` |
| Locating with TAPIR | `py_locate.py`. Name resolution uses the bundled `impact_analyzer`; columns and usage kinds are added here |
| Supplemental search with ripgrep | `grep_locate.py`, only for files the AST cannot read (syntax errors, star imports) |
| Context extraction with tree-sitter | `ast_context.py`, with Python's ast; it also returns notebook cell positions |
| package.json and the lockfile policy | `manifests.py`. Picks up every declaration (requirements / pyproject / setup.py and so on) and checks it under `update / preserve / none` |
| The self-report of `npm test` | `sandbox.py`. Runs in a container and keeps the exit codes in the execution record; `repair_report.py validate` checks against this record |

A `bc_type`, which BDUpdater does not have, was added to the shape of a BC.
The change category (`bc_type`, 16 kinds) and the usage kind (`Changed_object.type`) are separate fields.
The 16 kinds classify signature-level changes, and each corresponds to an AexPy change kind. `api_diff_evidence.py` returns the same vocabulary.

## What is bundled

`scripts/impact_analyzer/` and `scripts/library_model/` are the name resolution (an extension of DLocator's Algorithm 1).
They are here so that PyBDUpdater runs on its own, just as BDUpdater bundles TAPIR.
They are copies of what this study's RQ2 measurement used, so they are not edited: they must stay byte-identical to `impact_analyzer/` and `library_model/` at the repository's root.
That is why the docstrings' examples are quantum libraries.

## How this study uses it

RQ3 runs this Skill as BDUpdater ported to Python.
What the Skill is given for a benchmark task, and how the environment around it is built, is decided on the experiment's side, in [`../pybd_eval/inputs.py`](../pybd_eval/inputs.py); the entry point is `../scripts/rq3/run_task.py`.
PyBDUpdater itself knows nothing of the benchmark or of the study's repository.
