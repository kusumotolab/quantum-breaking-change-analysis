# How the benchmark was mined

These scripts selected the 22 benchmark tasks from the RQ2 client repositories. The
records of each step are in `records/`. You can use the [published tasks](../README.md)
and analyse the saved results without running the mining scripts.

## Check the inputs offline

Run the following commands from the repository root with Python 3.11 or later.

```sh
python -m pip install -r requirements.txt
python migration_benchmark/mining/test_inputs.py
```

The tests reconstruct the population from `data/rq2/clients_final.csv` and compare it
with `records/population.csv` (8,986 rows across 5,662 repositories). They also check
the module names in `data/rq1/library_modules.csv` and repeat the lookup of breaking
changes in `results/rq1/bc_issues.csv` for the recorded candidates. Once the Python
dependencies are installed, the tests need no network access, GitHub account or Docker.

## Repeat the mining

The scripts locate the package from their own files. They share `../rq3_work/` next to
the repository. The original mirrors and commit trees occupied about 79 GB and were
deleted after publication. Step 1 fetches the histories again, so the commits available
today can differ from the ones in the records. Use the default work directory throughout.

Step 1 needs Git and an authenticated GitHub CLI (`gh`). Step 3 needs Docker. Build the
images from the repository root before running the harness.

```sh
for py in 3.7 3.8 3.9 3.10 3.11 3.12
do
  docker build --build-arg PY="$py" -t "rq3v3-py:$py" migration_benchmark/tools
done
```

The harness maps import names to distributions using `MOD2DIST` in `harness.py`. If
available, `../rq3_work/pip_name_map.json` supplies additional entries under `PIP_NAME`.
The package does not include this optional map.

`publish.py` writes to `migration_benchmark/subjects/` and `migration_benchmark/index.csv`.
Use a separate checkout to preserve the shipped tasks. Task 22's `RUN.md` was written by hand.

## The steps

| Step | Code | What it does |
|---|---|---|
| 1 | `fetch_history.py` | Fetches the history of every repository in the population (`records/population.csv`: the RQ2 clients that declare a version of a library), as blobless clones |
| 2 | `windows.py` (`manifests.py`, `pypi.py`, `trees.py`) | Finds the windows: the commits where a repository moved a library to a newer version, from its dependency declarations (`records/windows.csv`) |
| 3 | `run_all.py`, `harness.py`, `incontainer/run_side.py`, `compare.py` | Runs every window whose old version was pinned with `==` or `~=` under the three conditions, each in a fresh container with the environment of the time, and records a verdict per window (`records/verdicts.csv`) |
| 4 | `triage.py` | Automatic checks on the candidate windows, ahead of the manual pass (`records/triage.csv`, `triage.md`) |
| 5 | `review.py` | One card per candidate, for checking by hand that the developers' fix is a migration (`records/review_tier1.md`) |
| 6 | `narrow.py` | Runs a window with its after side ended at the commit that upgraded the version, when that commit alone fixes the code |
| 7 | `publish.py`, `replay.py` | Writes a confirmed window into `migration_benchmark/subjects/` with its locks, and replays it from the locks alone, as the benchmark ships it (`records/audit/`: each subject run as its `RUN.md` says) |

`pilot.py` ran the harness on the windows of an earlier, smaller benchmark.

The windows of step 3 are the paper's "913 commits from 376 repositories": the rows of
`records/windows.csv` whose old version is declared with `==` or `~=`, counted as distinct
(repository, upgrading commit).

## Numbering

The records use the three-digit numbers the tasks had when they were mined. The current
two-digit numbers correspond as follows (— marks a task dropped later):

| Now | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | — | 15 | 16 | 17 | — | 18 | 19 | 20 | 21 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mined | 001 | 002 | 003 | 004 | 005 | 007 | 008 | 010 | 011 | 012 | 013 | 014 | 015 | 017 | 018 | 019 | 020 | 021 | 022 | 023 | 024 | 025 | 026 |

- 006, 009 and 016 were dropped after the manual pass: the developers' fix was not a complete
  migration (006), the library's part of it was one unused import (009), or the break was a bug
  of the library fixed in its next release (016).
- 018 and 022 were dropped because no program of the client runs: a notebook that fails in
  any version for a reason unrelated to the library, and course material with unfilled
  exercises and a cloud account.
- 22 (dwave-hybrid, dimod 0.9.16 → 0.10.6) was added by hand from the windows whose output
  differed between two runs on the old version, which step 3 had set aside: its developers
  repaired code that the harness's script did not reach, so the window was narrowed to the
  migration commit and judged by the client's own tests.
