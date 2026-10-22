"""Which runs succeeded, and how the files of a migration are classed.

A run is evaluated as BDUpdater evaluated its runs (Xia et al., FSE 2026, §5.2): it succeeds
if its validation commands pass when rerun in a fresh container (scripts/rq3/run_migrated.py,
rerun.json beside the run's records). Passing the validations is not a correct migration: the
task's oracle labels each successful run (scripts/rq3/run_oracle.py).

Line numbers are those of the client the agent was handed (data/rq3/input/<task>/client/,
bundles.py): answer.patch is taken from it (as before/ -> after/), and so is the run's
`git diff <original commit>`; the ground truth's lines count in it too.
"""
import json
import re
from pathlib import Path

from .archive import ARCHIVE

NEAR = 2                      # lines of slack around a site's lines
RERUN = "rerun.json"          # a run's rerun, beside its records (scripts/rq3/run_migrated.py)
TEST_PATH = re.compile(r"(^|/)(tests?/|test_[^/]*\.py$|[^/]*_test\.py$|conftest\.py$)")
LOCK = re.compile(r"(^|/)(uv\.lock|poetry\.lock|Pipfile\.lock|pdm\.lock|package-lock\.json|[^/]*\.lock)$")
DEPS = re.compile(r"(^|/)(pyproject\.toml|setup\.py|setup\.cfg|requirements[^/]*\.txt|environment\.ya?ml|Pipfile)$")
BUILT = re.compile(r"(^|/)([^/]+\.egg-info|__pycache__|\.pytest_cache|build|dist|\.eggs)(/|$)|\.pyc$")
MODEL_NAMES = {"claude-sonnet-5-5": "Sonnet 5.5", "claude-haiku-5-5": "Haiku 5.5"}


def site_lines(lines) -> set:
    return {n + k for n in lines for k in range(-NEAR, NEAR + 1)}


def succeeded(dest: Path) -> bool:
    """The run whose records are in dest succeeded on its rerun (scripts/rq3/run_migrated.py)."""
    rec = dest / RERUN
    return rec.is_file() and bool(json.loads(rec.read_text(encoding="utf-8")).get("success"))


def reruns(model: str, archive_dir: Path = ARCHIVE) -> dict:
    """Every Stage-2 run of a model in the archive -> its rerun record, or None if not rerun."""
    out = {}
    for d in sorted((archive_dir / model).iterdir()):
        run_json = d / "run.json"
        if not run_json.is_file() or json.loads(run_json.read_text(encoding="utf-8")).get("stage") != 2:
            continue
        rec = d / RERUN
        out[d.name] = json.loads(rec.read_text(encoding="utf-8")) if rec.is_file() else None
    return out


def outcomes(model: str, archive_dir: Path = ARCHIVE) -> dict:
    """A model's Stage-2 runs by the outcome of their rerun."""
    recs = reruns(model, archive_dir)
    return {"runs": len(recs), "succeeded": sorted(n for n, r in recs.items() if r and r["success"]),
            "failed": sorted(n for n, r in recs.items() if r and not r["success"]),
            "not_rerun": sorted(n for n, r in recs.items() if r is None),
            "task_of": {n: r["task_id"] for n, r in recs.items() if r}}
