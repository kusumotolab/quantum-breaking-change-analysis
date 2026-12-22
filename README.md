# Replication Package for "Understanding API Breaking Changes in Quantum Software: From Empirical Analysis to Agentic Migration"

![Requires Docker](https://img.shields.io/badge/Requires-Docker-blue?logo=docker)
![Requires Python 3.12](https://img.shields.io/badge/Requires-Python%203.12-blue?logo=python)

[Quick start](#quick-start) · [Citation](#citation) · [Licensing](#subject-programs-and-licensing) · [Contact](#contact)

## Overview

This package contains the tools, data and results for our study of API breaking changes
in quantum software libraries. Each section describes how to reproduce one part of the study.

- **RQ1 (libraries)** compares the abstract syntax trees of 573 release pairs across
  18 quantum software libraries to detect potentially breaking API changes.
- **RQ2 (clients)** estimates how many of 15,228 GitHub repositories each change could
  affect by resolving clients' imports and references to fully qualified names.
- **RQ3 (migration)** evaluates PyBDUpdater, our Python port of BDUpdater (Xia et al.,
  FSE 2026), on 22 migration tasks. Claude Sonnet 5.5 and Claude Haiku 5.5 each attempted
  every task five times. The archive contains 210 runs that identified breaking changes
  (Stage 1) and 220 migration attempts (Stage 2).

Run the commands from the repository root. The scripts use relative paths under
`data/`, `results/`, `repos/` and `clients/`.

## Artifact Summary

The package includes the following materials.

- **Code that retrieves the data**
  - RQ1: clones the libraries and reads the source at each release commit
    (`scripts/rq1/detect_bc.py`)
  - RQ2: finds the clients with GitHub code search, fetches their source and confirms their
    imports (`scripts/rq2/`)
  - RQ3: the code that mined the migration tasks from the history of the RQ2 clients, with its
    records (`migration_benchmark/mining/`)
- **Code that analyses the data**
  - Tools: the breaking change detector (`bc_detector/`), the impact analyzer
    (`impact_analyzer/`), the model of the libraries both share (`library_model/`), and the
    migration agent (`PyBDUpdater/`)
  - The RQ3 harness: preparing the tasks, launching and auditing the agent, rerunning the
    validations, and labelling the runs with each task's oracle (`pybd_eval/`)
  - The entry points of each RQ (`scripts/rq1/`, `scripts/rq2/`, `scripts/rq3/`)
- **Data**
  - Inputs: the release pairs and their commits, the table the libraries were selected from,
    the population of clients and the commits measured, and the migration benchmark
  - Results: the CSV files behind the paper's tables and figures, and the records of all 430
    runs of RQ3, including the complete transcripts of the agent
- **Instructions**: the sections RQ1, RQ2 and RQ3 below, and the README of each directory

## Directory Structure

```text
.
├── README.md
├── CITATION.cff              citation metadata for the package and paper
├── THIRD_PARTY-NOTICES.md    sources and terms for third-party materials
├── requirements.txt          Python dependencies (RQ1, RQ2, and scoring and counting in RQ3)
├── requirements-rq3.txt      added to run the agent in RQ3 (claude-agent-sdk)
├── Dockerfile, compose.yaml  the container that runs the RQ1 detector
├── bc_detector/              RQ1: the breaking change detector (its 16 categories in README.md)
├── library_model/            RQ1 and RQ2: the re-export reachability graph, and reading the findings
├── impact_analyzer/          RQ2: the impact analyzer, extending DLocator (README.md)
├── PyBDUpdater/              RQ3: the migration agent, a port of BDUpdater's Skill (README.md)
├── pybd_eval/                RQ3: the experiment harness (README.md)
├── migration_benchmark/      RQ3: the migration benchmark of 22 tasks (README.md)
│   ├── subjects/<id>/        before/, after/, the locks, RUN.md and subject.json of each task
│   ├── tools/                the environment image (Dockerfile) and the tools that run notebooks
│   └── mining/               the code that mined the tasks, and its records (README.md)
├── scripts/
│   ├── rq1/                  the entry points of RQ1 (5)
│   ├── rq2/                  the entry points of RQ2 (6)
│   └── rq3/                  the entry points of RQ3 (11)
├── data/
│   ├── rq1/                  the release pairs (pairs.csv), the selection table, each library's namespaces
│   ├── rq2/                  the population of clients (clients_final.csv) and the records of its
│   │                         collection (corpus/, README.md)
│   └── rq3/                  the task specifications (tasks/), what the agent is given (input/), the
│                             answers for scoring (answer/), the client tests added to the validations
│                             (client_tests/)
└── results/
    ├── rq1/                  the breaking changes, the comparison with AexPy, the precision sample
    ├── rq2/                  the reach per breaking change, per client and per release pair
    └── rq3/                  the records of the runs (runs/), the benchmark reproduced (reference/), the
                              oracle's labels (oracle/), cost and time, the causes of the runs without a
                              correct migration, the code of the migrations (quality/), and the checks
                              behind the causes (notes/checks/)
```

Not in the package, and created at the root when the scripts run: `repos/` (the library
clones), `clients/` (the client source), `aexpy_work/` (AexPy's cache) and `judge_work/` (the
workspace of the RQ3 reruns).

## Quick Start

You can inspect the results without installing dependencies, downloading client repositories
or running the agent.

| Research question | Start here |
|---|---|
| RQ1. What changed in the libraries? | [Summary by release pair](results/rq1/pair_summary.csv) and [individual changes](results/rq1/bc_issues.csv) |
| RQ2. Which clients could be affected? | Counts by [release pair](results/rq2/impact_pairs.csv), [change](results/rq2/impact_issues.csv) and [client](results/rq2/impact_clients.csv) |
| RQ3. How well did the agent migrate clients? | [Oracle verdicts](results/rq3/oracle), [run costs](results/rq3/usage.csv), [failure causes](results/rq3/causes.csv) and [code quality by model](results/rq3/quality/summary_by_model.csv) |

For a worked example, compare the [developers' patch for task 01](data/rq3/answer/01/answer.patch)
with [Sonnet's first attempt](results/rq3/runs/claude-sonnet-5-5/01__r1/outputs/patch.diff).
The [validation record](results/rq3/runs/claude-sonnet-5-5/01__r1/rerun.json) shows which
commands passed. The [oracle report](results/rq3/oracle/01.json) explains why the run
`claude-sonnet-5-5/01__r1` was classified as semantically equivalent.

To run the scripts, clone the package and work from its root. Use a separate checkout for
reruns because some scripts write to the same paths as the archived results.

```bash
git clone https://github.com/kusumotolab/quantum-breaking-change-analysis.git
cd quantum-breaking-change-analysis
```

## Prerequisites

| | RQ1 | RQ2 | RQ3 |
|---|---|---|---|
| Python 3.12 with a venv of `requirements.txt` | yes | yes | yes |
| git and network access (GitHub) | yes: clones the libraries (about 2.6 GB) | yes: fetches the clients | yes: clones the libraries; the agent reads release notes |
| Docker | yes, to run the detector with Compose | | yes: the tasks' environments (images for Python 3.7 to 3.12) |
| GitHub CLI (`gh`), logged in | | yes: code search and GraphQL | |
| An Anthropic API key and `requirements-rq3.txt` | | | yes, to run the agent |
| Disk | about 12 GB for the AexPy comparison | about 84 GB for the client source | about 15 GB of images and about 67 GB of uv cache |

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-rq3.txt     # only to run the agent in RQ3
```

## Tested Environment

| Item | Version |
|---|---|
| OS | Ubuntu 24.04.4 LTS (x86_64) |
| CPU and memory | 12 cores, 19 GB |
| Python | 3.12.3 |
| Docker | 29.4.0, Docker Compose v5.1.2 |
| git | 2.43.0 |
| GitHub CLI | 2.45.0 |
| AexPy | 0.4.3 |
| Agent | Claude Agent SDK 0.2.165 (Claude Code), claude-sonnet-5-5, claude-haiku-5-5 |

---

## RQ1: Detecting Breaking Changes in the Libraries

### Inputs

| File | Contents |
|---|---|
| `data/rq1/selected_projects.csv` | The 153 candidate libraries, the selection criteria (releases, age), and whether each was selected |
| `data/rq1/pairs.csv` | The 573 release pairs of the 18 libraries: the repository URL, and the tags and commit SHAs of the two releases |
| `data/rq1/library_modules.csv` | The import namespaces each library ships across all its releases (also used by the search in RQ2) |

### Steps

With Docker (`repos/`, `results/` and `data/` stay on the host):

```bash
# Small example. The first three dimod pairs have 10, 0 and 60 reported changes.
docker compose run --rm bc python scripts/rq1/detect_bc.py --project dimod --limit 3 --out-dir results/rq1-dimod
# Full run. This replaces the three detector CSV files in results/rq1/.
docker compose run --rm bc python scripts/rq1/detect_bc.py
```

With the venv:

```bash
python scripts/rq1/detect_bc.py           # results/rq1/{bc_files,bc_issues,pair_summary}.csv
python scripts/rq1/library_modules.py     # to rebuild data/rq1/library_modules.csv (reads repos/)
```

`detect_bc.py` clones a library missing from `repos/` first. Each pair is read at the commit
SHAs of `pairs.csv`, so the results do not change as the libraries' repositories move on.

The comparison with AexPy (slow: it builds a venv per release from PyPI; the cache is
`aexpy_work/`):

```bash
python scripts/rq1/aexpy_issues.py        # a sample of 50 pairs (seed 42) -> results/rq1/aexpy_{issues,pairs}.csv
python scripts/rq1/recall_vs_aexpy.py     # the recall, with a 95% interval bootstrapped over the pairs
# Of the 227 pairs with no breaking change, the detector analysed no .py file in 27 (none
# changed, or every changed one was filtered out), so AexPy is run on the other 200
python scripts/rq1/aexpy_on_zero_bc.py    # -> results/rq1/aexpy_zero_bc_*.csv
```

### Outputs

| File | One row per | Main columns |
|---|---|---|
| `results/rq1/bc_issues.csv` | breaking change | `project`, `pair_no`, `file`, `bc_type` (16 categories), `zhang_index` (Table II of Zhang et al., SANER 2020), `message`, `module`, `offered_before`/`offered_after` (the modules the name could be imported from) |
| `results/rq1/bc_files.csv` | file with breaking changes | `n_issues`, `issues` |
| `results/rq1/pair_summary.csv` | release pair | changed `.py` files, files analysed, files with breaking changes, `n_issues`, `status` |
| `results/rq1/precision_sample.csv` | sampled breaking change (101) | `bc_type`, `message`, URLs to the source of the two releases, `verdict` (TP / FP) |

The definitions of the categories, and how they correspond to those of Zhang et al. and
AexPy, are in `bc_detector/README.md`.

### Notes

- The precision sample is 101 breaking changes drawn on 2026-08-02. Two of the authors judged
  each independently (agreement measured with Fleiss's kappa) and resolved the one
  disagreement through discussion. Only the final verdicts are included. A row that could not
  be decided counts as a false positive.
- The comparison used AexPy 0.4.3, which `aexpy_issues.py` installs.

---

## RQ2: The Impact on Client Repositories

### Inputs and Population

| File | Contents |
|---|---|
| `data/rq2/clients_final.csv` | The population: 23,680 rows of (library, client repository) over 15,228 repositories, with the commit measured (`commit_sha`, `commit_status`) and flags such as generated code or a committed virtual environment (recorded, not used to exclude) |
| `data/rq2/clients.csv` | The candidates the search found, before confirmation |
| `data/rq2/corpus/` | The records of each step of the collection: the search hits, the record that each of the 136 searches came back whole, the confirmed imports, the detection of copies, near duplicates, and the commits (`data/rq2/corpus/README.md`) |

### Replay the recorded population

First run RQ1 for all libraries to populate `repos/`. To measure the clients at the
commits used in the paper, start with an empty `clients/` directory. The download
reuses any existing client checkout. Use a new output directory because the measurement
script skips libraries already present in its output, including the packaged CSVs.

```bash
python scripts/rq2/verify_clients.py --at-recorded-commits
python scripts/rq2/measure_impact.py --out-dir results/rq2-replay
```

The downloader repeats the original 40 MB cap and retries up to 250 MB if the truncated
archive contains no matching import. On 30 random repositories and six that were truncated
or fetched twice, the files matched the August 2026 downloads byte for byte.
We verified the recorded commit for 14,898 repositories (97.8%). The replay skips the
other 330, which the paper's results include. See [Data That Cannot Be Shared](#data-that-cannot-be-shared).

### Collect a new population

GitHub search results and default branches change over time. To repeat the collection,
use a separate checkout with the RQ1 library clones and an empty `clients/` directory.
Move the bundled collection records aside once so the scripts start a new search.

```bash
mv data/rq2 data/rq2-archived
mkdir -p data/rq2/corpus
# 1. Find the candidates (code search through the gh CLI; clients_queries.csv records that
#    each search was walked up to GitHub's own total)
python scripts/rq2/collect_clients.py
# 2. Fetch the source and confirm the imports (about 84 GB in clients/, about 5 hours)
python scripts/rq2/verify_clients.py
# 3. Separate the clients from copies, installed copies and vendored copies of the libraries
#    (matched by git blob SHA)
python scripts/rq2/classify_clients.py --jobs 8
# 4. Measure near duplicates (recorded, not used to exclude)
python scripts/rq2/near_duplicates.py --min-files 20
# 5. Decide the population
python scripts/rq2/build_corpus.py
# 6. Measure the reach (about 40 minutes; appended per library, so a rerun continues)
python scripts/rq2/measure_impact.py --out-dir results/rq2-new
```

### Outputs

| File | One row per | Main columns |
|---|---|---|
| `results/rq2/impact_issues.csv` | RQ1 change with a known module (35,282) | `owner`, `member`, `module`, `n_L0` (clients the name reaches), `n_L1` (clients that use the changed element) |
| `results/rq2/impact_clients.csv` | (library, client) with at least one L0 match (21,814) | `n_bc_L0`, `n_bc_L1` |
| `results/rq2/impact_pairs.csv` | release pair with at least one change with a known module (345) | `n_bc`, `n_clients`, `n_L0`/`pct_L0`, `n_L1`/`pct_L1` |

The definitions of L0 and L1, and how the analysis extends DLocator's Algorithm 1, are in
`impact_analyzer/README.md`.

---

## RQ3: Migrating Clients with an LLM Agent

### Benchmark

`migration_benchmark/` holds 22 tasks from 21 client repositories. The tasks cover
Qiskit (17), PennyLane (2), dimod (2) and Cirq (1). Each task pairs the client code
affected by the upgrade with the developers' fix. Installing the pinned dependencies
reproduces the following behavior for each task.

```text
(1) before/ @ old version   runs
(2) before/ @ new version   breaks (or its results change)
(3) after/  @ new version   runs
```

The format and the environments are described in `migration_benchmark/README.md`, and how the
tasks were mined in `migration_benchmark/mining/README.md`.

### Setting and Evaluation

- The agent is PyBDUpdater (`PyBDUpdater/`). Stage 1 mines the breaking changes between the
  two versions of the library; Stage 2 locates the affected sites of the client, repairs
  them, and validates the repair in a sandbox.
- Each model attempted every task five times. Tasks 12 and 17 share the same library upgrade,
  so each repetition shares one Stage 1 result between those tasks. This gives 105 Stage 1
  runs and 110 Stage 2 runs per model. The paper reports migration rates over Stage 2 runs.
- **Validated**: a run is validated if the task's validation commands (the benchmark's commands
  and the client's own tests) complete without errors on the migrated code in a fresh container,
  as in BDUpdater. A run that is not validated is rerun up to 30 times and is validated if any
  rerun passes.
- **Correct migration**: each task's oracle (the criteria in `data/rq3/answer/<id>/oracle.json`
  and the checks in `oracle/`) compares every validated run with the developers' migration
  and labels it identical, semantically equivalent, or plausible but not equivalent. No person
  judges individual runs; one of the authors reviewed the criteria of every task. In the paper,
  identical and semantically equivalent runs are *correct*, plausible but not equivalent runs
  are *incorrect*, and runs that fail the validations are *not validated*.
- **The developers' migration**: `data/rq3/answer/<id>/ground_truth.json` separates the hunks of
  the developers' commit that migrate from the others, and says what each migrating change does
  and why it is needed. One of the authors reviewed it for every task.

### Check the archived runs

With the base Python dependencies installed, these commands read the archived runs
without Docker, a model API key or any new API calls.

```bash
python scripts/rq3/count_runs.py
python scripts/rq3/summarize_usage.py --runs-out - --out -
```

The first command counts runs that passed validation. The [oracle reports](results/rq3/oracle)
also show how many produced a correct migration.

| Model | Migration attempts | Passed validation | Correct migration |
|---|---:|---:|---:|
| Claude Sonnet 5.5 | 110 | 108 | 71 |
| Claude Haiku 5.5 | 110 | 63 | 44 |

### Setup for new agent runs

```bash
# the images of the tasks' environments, one per Python version (3.7 to 3.12)
for py in 3.7 3.8 3.9 3.10 3.11 3.12; do
  docker build --build-arg PY=$py -t pybd-py:$py migration_benchmark/tools
done
# the agent's dependencies and the API key (handed to the agent's process only)
pip install -r requirements-rq3.txt
export ANTHROPIC_API_KEY=...        # or ~/.config/experiment-pybdupdater/anthropic_api_key (mode 600)
```

The commands below use the default workspace `~/experiment-pybdupdater/runs/<model>/`.
Keep each model's runs separate and outside this repository so the agent cannot read the
answers in `data/rq3/answer/`. Each run sees a private `/tmp`, so a workspace under
`/tmp` would be invisible to it.

### Run the agent and evaluate the results

The task definitions and inputs are included. To rebuild them from the benchmark, run
this optional step.

```bash
python scripts/rq3/make_tasks.py
python scripts/rq3/select_tests.py && python scripts/rq3/make_tasks.py
python scripts/rq3/reproduce_tasks.py --jobs 2      # establish the three facts again in this harness
python scripts/rq3/make_inputs.py
```

For a fresh experiment, start with empty external run directories for both models.
In the checkout for reruns, move the archived runs aside **once**. Otherwise the
harness reuses the frozen Stage 1 results and can overwrite Stage 2 records.
Keep the new records in place when resuming an interrupted experiment.

```bash
mv results/rq3/runs results/rq3/runs-archived
python scripts/rq3/run_task.py 01 --rep 1 --dry-run
```

The next block makes paid API calls. The 430 archived runs cost about USD 295 at list
price. To try a single migration, run `python scripts/rq3/run_task.py 01 --rep 1`.

```bash
(
  set -e
  for model in claude-sonnet-5-5 claude-haiku-5-5; do
    for task in $(seq -w 1 22); do
      for rep in 1 2 3 4 5; do
        PYBD_MODEL="$model" python scripts/rq3/run_task.py "$task" --rep "$rep"
      done
    done
  done
)
```

After both models finish, rerun failed validations, score the migrations and
recompute the summaries.

```bash
# Retry failed validations up to 30 times in all
python scripts/rq3/run_migrated.py sonnet --tries 30
python scripts/rq3/run_migrated.py haiku --tries 30

# Label the validated runs with each task's oracle
for task in $(seq -w 1 22); do python scripts/rq3/run_oracle.py $task; done

# Compute the summary statistics
python scripts/rq3/count_runs.py                # validated runs, pass@5 and pass^5
python scripts/rq3/summarize_usage.py           # tokens, cost and time
python scripts/rq3/patch_quality.py hunks       # then measure, gumtree, measure, deprecations, measure, summary
```

`run_task.py` skips a step already done and stops at a failed one. A run stopped by the
infrastructure (an API limit, an outage) is set aside under `.failed/` and redone when the
command is run again. The agent's own outcome (its turn or budget cap, the timeout) is a
result and stays.

To see the migrated code of one run without running anything, apply its
`outputs/patch.diff` to `data/rq3/input/<id>/client` (`git apply --ignore-whitespace`).
`scripts/rq3/probe.py` does this itself, and runs a check from `results/rq3/notes/checks/` on
the original code, on the developers' fix and on the run's migration, each in a fresh
container.

**Cost**: the 430 included runs cost about 295 USD at list price (Sonnet 190 USD, Haiku
104 USD), and their wall-clock times add up to about 47 hours (`results/rq3/usage.csv`; the
two models ran at the same time, so the elapsed time was shorter).

### Outputs: the Record of a Run

`results/rq3/runs/<model>/<run>/`, where `<run>` is `stage1__<library>-<old>-<new>__r<rep>`
for Stage 1 and `<task>__r<rep>` for Stage 2.

| Path | Contents |
|---|---|
| `prompt.md`, `inputs.json`, `run.json` | The instruction and inputs given to the agent, and the run's settings |
| `agent/transcript.jsonl.gz` | The complete transcript of the agent (Claude Code's stream-json) |
| `agent/launch.json`, `summary.json` | The launch settings (model, limits, isolation), and how the run ended, its cost, its tool calls and its audit |
| `outputs/usage.json` | Tokens, cost and time |
| `outputs/patch.diff` | The migration of Stage 2 (a diff to the client) |
| `frozen/` (Stage 1) | What Stage 2 was handed: the list of breaking changes, the locator patterns and `handoff.json` |
| `stage2/` (Stage 2) | The located sites, the repair report, and the record of the commands run in the sandbox |
| `rerun.json`, `rerun/` | The validations rerun in a fresh container: whether the run is validated (`success`), and each command's exit code |

### Outputs: Aggregates

| File | One row per | Contents |
|---|---|---|
| `results/rq3/reference/<id>.json` | task | The three facts established again in this harness |
| `results/rq3/oracle/<id>.json` | task | The oracle's label of each validated run, with what its checks observed |
| `results/rq3/usage.csv` | run | Tokens, cost, the agent's and the API's time, turns |
| `results/rq3/usage_summary.csv` | model and unit | The mean of a Stage 1, a Stage 2, and one migration |
| `results/rq3/causes.csv` | run without a correct migration (105) | How the run went wrong, whether Stage 1 listed the breaking change, the failing validation, whether the cause is quantum-specific or classical (`knowledge`), its category, and the basis. Two of the authors classified each run independently (Fleiss's kappa 0.817) and resolved the 14 disagreements through discussion; only the final classification is included |
| `results/rq3/quality/dev_hunks.csv` | hunk of a developers' commit | Whether the hunk is part of the migration (from `ground_truth.json`), the basis of comparing the code |
| `results/rq3/quality/summary.csv` | measure | The correct runs against the developers' migrations in size, complexity and maintainability (Wilcoxon signed-rank test with Holm's correction) |
| `results/rq3/quality/summary_by_model.csv` | model, per-task summary and measure | The same for each model, with a task's correct runs summarized by their minimum, median and maximum, and Holm's correction over the nine tests of the model |
| `results/rq3/quality/patches.csv` | correct run | The value of each measure; `deprecation_sites` counts the deprecation warnings the migration adds at the lines it changes |
| `results/rq3/quality/deprecations.csv` | patch, and each client before it | The deprecation warnings raised from the client's code when the validation commands run with every deprecation warning shown |
| `results/rq3/quality/summary_supplementary.csv` | measure | The comparison of `summary.csv` for every other measure, the deprecation warnings among them (exploratory, not corrected) |

### Notes

- The agent's output differs from run to run, so the same steps do not give the same runs.
  This is why the records of all 430 runs, with the complete transcripts, are included.
- A model can no longer be used once the API retires it.
- Some validations are nondeterministic (sampled results of quantum simulations, flaky
  tests), so they are rerun up to 30 times.
- Run `patch_quality.py` in a venv of `requirements.txt` with radon 6.0.1, complexipy 8.0.1,
  Pylint 4.1.3 (astroid 4.3.4) and scipy 1.18.1 added (`results/rq3/quality/versions.json`),
  for example in the image `pybd-py:3.12`, as its usage says. Its `gumtree` step runs GumTree
  from a Docker image pinned by digest. Run this way, `measure` and `summary` give the included
  `patches.csv`, `summary.csv`, `summary_by_model.csv` and `summary_supplementary.csv` again,
  byte for byte.

---

## Data That Cannot Be Shared

| What | Why | What is included instead |
|---|---|---|
| The source of the RQ2 clients (about 84 GB) | It is third-party code, much of which may not be redistributed: 62% of 400 randomly chosen repositories have no license (as GitHub detects it). Files of 702 repositories (324 in the population) contain what appear to be IBM Quantum API tokens. The size also exceeds the limit of a Zenodo record (50 GB) | The population and the commit measured for each repository (`data/rq2/clients_final.csv`, `data/rq2/corpus/clients_commits.csv`), the code that fetches them again at those commits (`verify_clients.py --at-recorded-commits`), and the analysis code |
| 330 client repositories that cannot be fetched again (2.2% of the population; 542 of its 23,680 rows) | Since the fetch in August 2026, 248 have been deleted, made private or emptied, the default branch of 59 no longer contains the commit fetched, and the history of 23 has been rewritten. We do not redistribute code its owners have withdrawn. Software Heritage holds 23% of the files of these 330 (all files of 32 of the 248) | The status of each (`commit_status`). The paper's numbers were measured on the source fetched in August 2026, these repositories included |
| The results of GitHub code search | The search index changes over time, and the same search does not return the same results | The hits of each search, and the record that each came back whole (`data/rq2/corpus/clients_index.csv`, `clients_queries.csv`) |
| The agent's output | The output of an LLM is not deterministic, and models are retired | The complete records of all 430 runs |
| The intermediate data of mining the tasks (about 79 GB) | Mirrors of repositories and commit trees, deleted once the benchmark was published | The mining code and the records of each step (`migration_benchmark/mining/records/`) |
| The library clones (`repos/`) and AexPy's cache | They can be rebuilt from public sources | The clones are read at the commits of `pairs.csv`, and are made on the first run |

---

## Subject Programs and Licensing

For permission to reuse the authors' own code, configuration files or research data,
please [contact the authors](#contact).

The [benchmark index](migration_benchmark/index.csv) identifies the source repository and
both commits for each task. Tasks 03 and 10 use different upgrades of the same client.
Third-party code, patches, documentation, bundled dependencies and excerpts in the run
records retain their original terms. We grant no additional rights to these materials.

See [Third-party notices](THIRD_PARTY-NOTICES.md) for the sources and license files.
Task 09 has no top-level license in either snapshot. Tasks 02 and 13 include one only
in `after/`. Task 06 has a restriction on AI training.

## Citation

If you use this package, please cite the paper and record the Git commit you used
(`git rev-parse HEAD`). [CITATION.cff](CITATION.cff) provides machine-readable metadata.

```bibtex
@unpublished{ohto2026quantum,
  author = {Ohto, Haruto and Ishimoto, Yuta and Matsumoto, Shinsuke and Kusumoto, Shinji},
  title  = {Understanding {API} Breaking Changes in Quantum Software: From Empirical Analysis to Agentic Migration},
  year   = {2026},
  note   = {Manuscript}
}
```

## Contact

Haruto Ohto, The University of Osaka, Japan

For questions or bug reports, [open a GitHub issue](https://github.com/kusumotolab/quantum-breaking-change-analysis/issues).
For replication problems, include the commit, the command you ran and the relevant release
pair or task ID. Remove credentials and private paths from any logs you share.
