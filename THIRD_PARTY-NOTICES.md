# Third-party notices

The original authors retain the rights to their work. Their terms also apply to
excerpts of their material in data files, patches, prompts and transcripts.

## Migration benchmark

The [task list](migration_benchmark/README.md#the-tasks) links to the upstream repositories.
The [index](migration_benchmark/index.csv) records the full commit IDs in `before_sha` and
`after_sha`. Tasks 03 and 10 cover two upgrades of the same repository.

| Location | Contents |
|---|---|
| `migration_benchmark/subjects/<id>/before/` and `after/` | Client snapshots at the two recorded commits |
| `data/rq3/input/<id>/client/` | The client code given to the agent |
| `data/rq3/answer/<id>/answer.patch` | The developers' changes between the two snapshots |
| `results/rq3/runs/` | Agent patches, transcripts and other records that may contain client code, library source, documentation or release notes |

The table lists the top-level license files in the [snapshots](migration_benchmark/subjects).
Check individual files and bundled components for their own terms and notices.

| Tasks | License in both snapshots unless indicated |
|---|---|
| 01, 20 | GNU GPL v3 |
| 02 | No top-level license in `before/`. [MIT in `after/`](migration_benchmark/subjects/02/after/LICENSE) |
| 03, 05, 07, 08, 10, 12, 14, 17, 18, 21, 22 | Apache License 2.0. Task 14 also includes a [NOTICE](migration_benchmark/subjects/14/before/NOTICE) |
| 04, 11, 16, 19 | MIT |
| 06 | [Apache NON-AI License 2.0](migration_benchmark/subjects/06/before/LICENSE). Section 2.1 restricts use in AI training datasets |
| 09 | No top-level license in either snapshot. Some files carry their own terms, including [decompose_pauli.py](migration_benchmark/subjects/09/before/archived-work/decompose_pauli.py) |
| 13 | No top-level license in `before/`. [Apache License 2.0 in `after/`](migration_benchmark/subjects/13/after/LICENSE) |

Task 05 includes [c2q-dataset](migration_benchmark/subjects/05/before/src/c2q-dataset/LICENSE)
under CC BY 4.0. Task 16 includes a separate
[CutQC license](migration_benchmark/subjects/16/before/src/cutqc2/cutqc/LICENSE).

For tasks 02, 09 and 13, check the terms for the specific revision before reusing
or redistributing the code. This package supplies no license for files missing one.

## Bundled dependencies

The [wheelhouse](migration_benchmark/tools/wheelhouse/README.md) contains wheels built
from upstream source distributions. Copies appear in `data/rq3/input/<id>/env/tools/wheelhouse/`.

| Distribution | License | Notice inside the wheel |
|---|---|---|
| [python-constraint 1.4.0](https://pypi.org/project/python-constraint/1.4.0/) | BSD 2-Clause | `constraint/__init__.py` |
| pandocfilters [1.4.2](https://pypi.org/project/pandocfilters/1.4.2/) and [1.4.3](https://pypi.org/project/pandocfilters/1.4.3/) | BSD 3-Clause | `pandocfilters-<version>.dist-info/LICENSE` |
| [PyYAML 5.4.1](https://pypi.org/project/PyYAML/5.4.1/) | MIT | `PyYAML-5.4.1.dist-info/LICENSE` |

## Analysis and migration tools

- The [detector](bc_detector/README.md) extends the detection rules and file selection
  of `AIDev_BC_Analyser` from [Ferdous et al.](https://arxiv.org/abs/2603.27524).
- The [impact analyzer](impact_analyzer/README.md) extends Algorithm 1 of DLocator
  from Wang et al., *Exploring How Deprecated Python Library APIs Are (Not) Handled*
  (ESEC/FSE 2020).
- [PyBDUpdater](PyBDUpdater/README.md) adapts the two-stage workflow of
  [BDUpdater](https://github.com/EvanXiaa/BDUpdater) by Xia et al. (FSE 2026)
  to Python. Its README maps the components of the two tools.
