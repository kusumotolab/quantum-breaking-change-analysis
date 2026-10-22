"""RQ3: run PyBDUpdater on the migration benchmark, and judge what it did.

`PyBDUpdater/` is the tool and knows nothing of this study. This package is the
experiment around it: it turns migration_benchmark/ into task specs, prepares
isolated runs, audits the agent's transcript, and judges the result with the
benchmark's own environments. The entry points are scripts/rq3/*.py.

The runs are of one condition, A: the tool, BDUpdater ported to Python, as it ships.

Where things are:

    PyBDUpdater/             the tool (condition A)
    migration_benchmark/     the subjects, read only
    data/rq3/tasks/          the public task specs (scripts/rq3/make_tasks.py)
    results/rq3/reference/   the judge's reproduction of each subject
    results/rq3/runs/<model>/<run>/  every run's records (archive.py); a frozen Stage 1 is
                             the frozen/ of its Stage-1 run's record (runs.frozen_stage1)
    judge_work/              the judge's scratch trees (holds after/; gitignored)
    ~/experiment-pybdupdater/runs/<model>/
                             the runs themselves, outside the repository so an agent
                             cannot reach the answers

The model is settings.MODEL ($PYBD_MODEL overrides it for one shell). Each model mines
its own Stage 1 and repairs with it, so the runs and the frozen Stage 1 of one model
are kept apart from another's. $PYBD_RUNS_ROOT and $PYBD_STAGE1_DIR override the two places.
"""
import os
import sys
from pathlib import Path

try:
    import packaging  # noqa: F401  -- the tool's scripts need it; the system Python lacks it
except ImportError:
    raise SystemExit("Run this with a venv of requirements.txt (.venv/bin/python scripts/...)")

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "PyBDUpdater"
BENCH = ROOT / "migration_benchmark"
TASKS = ROOT / "data" / "rq3" / "tasks"
RESULTS = ROOT / "results" / "rq3"
REFERENCE = RESULTS / "reference"
JUDGE_WORK = ROOT / "judge_work"
from . import settings  # noqa: E402

MODEL = os.environ.get("PYBD_MODEL") or settings.MODEL
RUNS_BASE = Path("~/experiment-pybdupdater/runs").expanduser().resolve()
RUNS_ROOT = Path(os.environ.get("PYBD_RUNS_ROOT") or RUNS_BASE / MODEL).expanduser().resolve()
# a trial freeze can be kept out of the experiment's (runs.frozen_stage1)
STAGE1_DIR = Path(os.environ["PYBD_STAGE1_DIR"]).expanduser().resolve() \
    if os.environ.get("PYBD_STAGE1_DIR") else None

# the tool's own modules (sandbox, manifests) are used as they ship
if str(TOOL / "scripts") not in sys.path:
    sys.path.append(str(TOOL / "scripts"))
