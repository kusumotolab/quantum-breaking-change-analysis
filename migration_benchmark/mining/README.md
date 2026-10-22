# How the benchmark was mined

The code that mined the 22 tasks of this benchmark from the client repositories of RQ2, and
the records it left. Using the benchmark needs none of it; it is here so that the selection
can be traced.

The code is kept as it was when it last ran (the package `rq3/` at the repository's root, git
commit `41dc8539^`), except that the text it writes is in English, as the benchmark's files
are: `publish.py` writes the shipped `RUN.md` of every task but 22, which was added by hand.
It does not run as is: it read and wrote an intermediate store beside
the repository (`../rq3_work/`, about 79 GB of repository mirrors and commit trees), which was
deleted once the benchmark was published.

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
