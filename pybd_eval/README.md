# pybd_eval

`PyBDUpdater/` is the tool and knows nothing of the benchmark.
This package is the RQ3 experiment around it: it runs PyBDUpdater on the tasks of
`migration_benchmark/`, and judges the result independently of the agent.
Nothing here is run directly; the entry points are `scripts/rq3/`.

## What the tool is given (`inputs.py`)

The tool's inputs are generic (`PyBDUpdater/SKILL.md`, Inputs).
Every decision that turns a benchmark task into those inputs is in `inputs.py`.
It writes each run's `inputs.json`, and the run's `prompt.md`, which lists those inputs and nothing else.

| Stage | Given | Taken from |
|---|---|---|
| 1 | Distribution name, upstream repository, import roots, the pip versions, tags and commits of both versions | The task (`data/rq3/tasks/<id>.json`) |
| 1 | `library_repo` | A clone of `repos/<library>` (all tags, no remote) |
| 1 | (not given) `api_diff_dir`, `api_diff_project` | An optional input of the tool, but BDUpdater has no such input, so RQ1's detected changes are not given |
| 2 | `handoff` | The frozen Stage 1 of the same repetition (`results/rq3/runs/<model>/stage1__<pair>__r<n>/frozen/`) |
| 2 | `target_client_dir` | A copy of the client, as a git work tree whose only commit is the original code |
| 2 | `sandbox_spec` | The benchmark's new environment: image `pybd-py:<python>`, RUN.md's environment variables, the lock (`/locks/new.txt`), `tools/` (`/tools`), the uv cache |
| 2 | `install_commands`, `validation_commands` | As RUN.md says, plus the client's own tests (`client_tests.py`) |
| 2 | `dependency_policy`, `probe_dist` | The task |

Never given: the old version's environment, anything of `after/`, and the client's GitHub
name (its history holds the developer's fix).
The judge builds its sandboxes with the same `inputs.write_sandbox()`, so the agent's
environment and the judge's are made the same way.

## What is handed over, and what is kept for scoring (`bundles.py`)

| Directory | Contents | Used by |
|---|---|---|
| `data/rq3/input/<id>/` | `client/` (the code handed over, as plain files), `env/` (`sandbox.json`, `locks/new.txt`, `tools/`; mounts relative to `sandbox.json`), `inputs.json` (the tool's inputs, paths relative to this directory), `README.md` (how to ask for the task by hand) | The agent. A run copies it as it is |
| `data/rq3/answer/<id>/` | `answer.patch` (client → the developer's `after/`), `ground_truth.json` (the migration sites, reviewed by one of the authors), `oracle.json` and `oracle/` (the criterion of a correct migration and its checks) | Scoring only. Never handed to the agent |

- `client/` is the benchmark's `before/`, kept as it is. In 06, 13 and 20 the new
  environment also upgraded another library, and the developer's own changes for that
  library were applied to `client/` by hand.
- `input/` holds none of `after/`, the break, or the client's GitHub name.
- A run whose `input/` no longer matches its task is refused.

## Environments: the benchmark's locks, as they are

Every environment is built the way the benchmark's `RUN.md` says (`benchmark.py` reads it
line by line). Nothing is resolved anew.

1. `uv venv --clear /venv` makes a new venv
2. `uv pip install --no-deps --exclude-newer <date> -r /locks/new.txt` installs the lock
3. the client's project is installed as the benchmark does
4. `PYTHONPATH` is set as the benchmark does

A run's `env/` (written by `inputs.write_sandbox()`) holds what the sandbox mounts:

| File | Contents |
|---|---|
| `sandbox.json` | The image (`pybd-py:<python>`), environment variables (venv, `PYTHONPATH`, `UV_CACHE_DIR`), and the mounts below and the uv cache |
| `locks/new.txt` | The new version's environment (the benchmark's `before_new`), mounted read-only at `/locks` |
| `tools/` | `nb2py.py` and the wheelhouse, mounted read-only at `/tools` |

- The `before_old` and `after/` locks are never put in a run.
- The uv cache is the Docker volume `pybd-uvcache`, one directory per Python version.
- The judge refuses to score a run made from a task that no longer matches the benchmark's `RUN.md`.
- The judge's working place `judge_work/` holds copies of `after/`; it is outside git and out of the runs' reach.

## Isolation (`launch.py`)

The agent is Claude Code, run on a prepared run's `prompt.md` and nothing else.

| Kept out | How |
|---|---|
| CLAUDE.md, auto-memory | `--safe-mode`, `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` |
| User settings, hooks, skills, MCP | `--safe-mode`, `--disable-slash-commands`, `CLAUDE_CODE_DISABLE_*_SKILLS=1`, `--setting-sources project`, `--strict-mcp-config` |
| Subagents | Agent is not offered (one transcript per run) |
| The web (Stage 2) | WebFetch / WebSearch are not offered. Stage 1 reads the library's documents, so it may |
| Reading this repository or other runs | Denied to the file tools by permission rules. With the SDK backend (`agent_sdk.py`), every tool call also passes a PreToolUse hook that refuses what the audit would flag; a refused call is recorded as refused, not as a violation |
| Temporary files of other runs | Each run gets its own `/tmp` (`private_tmp.py`) |

**Bash cannot be fully confined.** Claude Code's sandbox needs bubblewrap, which does not
coexist with Docker, and the tool's `sandbox.py` drives Docker. So the run directory holds no
path into this repository, and `audit.py` checks every command afterwards. A run with a
violation is refused by `prepare.freeze_stage1` and by the judge.

Runs are made **outside the repository** (`~/experiment-pybdupdater/runs/<model>/`): inside
it, the agent would load CLAUDE.md, and `..` would lead to `after/` and the judge's records.
Tasks and runs are called by number, so that no run name carries the client's GitHub name.

## Records (`audit.py`, `archive.py`)

When a run ends, `audit.py` writes `agent/summary.json` and `outputs/`:

- `usage.json`: model, tokens (input, output, cache read and write), cost, the agent's time,
  API time, wall clock, turns, tool calls, the kind of authentication
- `patch.diff` (Stage 2): the client's changes against the original commit; added files in `new_files.txt`

Then `archive.py` copies every record of the run (the transcript, every tool call, every
command run in the sandbox and its output, usage) into `results/rq3/runs/<model>/<run>/`.

## Modules

```text
pybd_eval/
  __init__.py      where things are: the repository, the runs root ($PYBD_RUNS_ROOT), the model ($PYBD_MODEL)
  settings.py      the agent's configuration: model, effort, budget and turn caps, repetitions
  benchmark.py     reads each subject's RUN.md line by line, and checks it against subject.json
  tasks.py         a subject as the public task spec (only what the agent may see)
  bundles.py       a task as data/rq3/input/ (handed over) and data/rq3/answer/ (scoring)
  client_tests.py  the client's own tests (or, without tests, its own program) added to validation
  inputs.py        a task as the tool's inputs and its sandbox; writes a run's env/, inputs.json, prompt.md
  runs.py          where runs live, their names, the copy of the skill, the git baseline, the tools' venv
  prepare.py       prepares a Stage-1 run and a Stage-2 run, and freezes a finished Stage 1
  launch.py        launches the agent on a prepared run, audits it and archives it
  agent_sdk.py     runs the agent through the Claude Agent SDK on the API, with the PreToolUse fence
  private_tmp.py   gives each run its own /tmp
  audit.py         reads a transcript back: cost, what it ran, any touch of a forbidden place
  archive.py       copies a run's records into results/rq3/runs/
  judge.py         the independent judge: sandboxes the agent never sees (reruns, the oracle, probes)
  compare.py       which runs succeeded on their rerun, and how the files of a migration are classed
  oracle_prelude.py  put before every check of a task's oracle; prints what the check observed
  quality.py       how the correct migrations compare with the developers' as code
```

## Running the experiment

Before the first run, see `scripts/rq3/run_task.py` (the venv, the Docker images
`pybd-py:<python>`, the API key, and where runs may live).
The model is `settings.MODEL`; `$PYBD_MODEL` runs another one. Each model mines its own Stage 1,
and its runs and records are kept apart from another model's.

```bash
# 0. The tasks from the benchmark (made once; data/rq3/ ships the result): the public task
#    specs, the client's own tests added to validation, the three facts of every task
#    re-established in this harness's own sandbox, and what the agent is handed
python scripts/rq3/make_tasks.py
python scripts/rq3/select_tests.py && python scripts/rq3/make_tasks.py
python scripts/rq3/reproduce_tasks.py --jobs 2
python scripts/rq3/make_inputs.py

# 1. Every task, repetitions 1 to 5: Stage 1 (once per library pair and repetition, shared
#    by the tasks on the same pair), Stage 2, and the rerun of the validations
for task in $(seq -w 1 22); do for rep in 1 2 3 4 5; do
  python scripts/rq3/run_task.py $task --rep $rep; done; done

# 2. A run that failed its validations is rerun until it passes once, up to 30 times in all
python scripts/rq3/run_migrated.py sonnet --tries 30

# 3. The label of every successful run, by each task's oracle
for task in $(seq -w 1 22); do python scripts/rq3/run_oracle.py $task; done

# 4. The numbers
python scripts/rq3/count_runs.py               # successes, pass@5 and pass^5 per model
python scripts/rq3/summarize_usage.py          # tokens, cost and time
python scripts/rq3/patch_quality.py hunks      # then measure, gumtree, deprecations, measure, summary
                                               # (in an environment with radon, complexipy, Pylint, scipy)
python scripts/rq3/probe.py <task> results/rq3/notes/checks/<check> orig dev <model>/<run>
                                               # a check behind the causes of the runs without a correct migration
```

`run_task.py` skips a step already done, and stops at a failed one. After an infrastructure
failure (an API or credit limit, an outage, the machine sleeping), run it again: the failed
attempt is set aside under `.failed/` and the run is redone. An agent's own outcome (its
turn or budget cap, the timeout) is a result and stays.
