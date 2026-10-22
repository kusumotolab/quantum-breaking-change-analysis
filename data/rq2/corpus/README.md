# Client corpus records

The records behind `data/rq2/clients_final.csv`, the population RQ2 measures. Each file is
written by one step of `scripts/rq2/`.

| File | Written by | What it holds |
|---|---|---|
| `clients_index.csv` | `collect_clients.py` | Every search hit: (library, module, form of the import, language, repository) |
| `clients_queries.csv` | `collect_clients.py` | Each of the 136 searches: the files walked and GitHub's own total, the record that it came back whole |
| `clients_metadata.csv` | `collect_clients.py` | Repository metadata: fork, archived, stars, dates |
| `clients_verified.csv` | `verify_clients.py` | Whether each candidate imports the library, confirmed by parsing its files |
| `clients_provenance.csv` | `classify_clients.py` | Whether a repository is a client, or a copy, an installed copy or a vendored copy of a library |
| `clients_nearcopy.csv` | `near_duplicates.py` | The share of near-duplicate files (recorded, not applied) |
| `clients_commits.csv` | `verify_clients.py --recover-commits` | The commit each client repository was fetched at |

## Commits of the client repositories

The client repositories were fetched on 2026-08-21 as tarballs of their default branch,
and the commit each tarball came from was not recorded at the time. Without it, the same
source cannot be fetched again, since the default branches have moved on since.

For replication, the commits were recovered afterwards (2026-10-20) for all 15,228
repositories of `clients_final.csv`, as far as possible. The candidate is the last commit on
the default branch before the files were written to disk. It is accepted only when the git
blob SHA of the files kept on disk (up to five per repository) equals the blob at the same
path in that commit. The time alone does not prove it.

Not every commit could be recovered:

| `status` | Repositories | Meaning |
|---|---:|---|
| `verified` | 14,898 (97.8%) | The commit was found, and every checked file equals its blob in that commit |
| `unavailable` | 248 (1.6%) | The repository has been deleted, made private or emptied since the fetch, so its source cannot be fetched again |
| `mismatch` | 59 (0.4%) | A commit was found, but some checked files differ from it: the default branch no longer shows the commit that was fetched. `commit_sha` is the nearest candidate, not a confirmed one |
| `no_commit` | 23 (0.2%) | The default branch has no commit before the fetch any more, as when its history was rewritten |

`build_corpus.py` copies the commit and its status into `clients_final.csv`
(`commit_sha`, `commit_status`), so each row of the population says which source was
measured. The 330 repositories that are not verified account for 542 of its 23,680
(library, repository) rows. They stay in the population, so the results of RQ2 are those
measured on the source fetched in August, but their source cannot be fetched again as it was.

A verified repository can be fetched again at its commit from
`https://codeload.github.com/<owner>/<name>/tar.gz/<commit_sha>`.
`verify_clients.py --at-recorded-commits` does this for every verified repository of the
population, with the download caps of the first fetch, so that the same files are kept.
Repositories fetched by
`verify_clients.py` from now on get their commit recorded from the tarball itself, with
status `fetched`.
