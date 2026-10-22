"""What every run shares: where runs live, how a condition's skill is copied, and
the one Python the skill's scripts are run with.

A run is executed OUTSIDE this repository ($PYBD_RUNS_ROOT, default ~/experiment-pybdupdater/runs).
Inside it an agent would pick up the repository's CLAUDE.md, and one `ls ..`
away are migration_benchmark/after/ and results/rq3/reference/ -- the answers.
So a run directory carries everything it needs:

    skill/              the condition's skill: A is PyBDUpdater/ as it ships
                        (impact_analyzer and library_model are bundled in its
                        scripts/)
    $RUNS_ROOT/.tools   a venv with the two packages the scripts import on the
                        host (packaging, numpy), so no path into this repository
                        is ever handed to the agent
"""
import hashlib
import os
import shutil
import subprocess
import venv
from pathlib import Path

from . import RUNS_ROOT, TOOL

TOOLS_VENV = RUNS_ROOT / ".tools"
TOOLS_PACKAGES = ["packaging==26.3", "numpy==2.5.1"]
SKILL_NAMES = {"A": "bd-python-repair"}
# what a run's copy of the skill leaves out: the tool's README is not an instruction
RUN_IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "README.md")


def tree_hash(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(Path(root).rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            h.update(p.relative_to(root).as_posix().encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def tools_python() -> Path:
    """The host interpreter for skill scripts, built once outside the repository.
    Runs prepared in parallel share it, so it is built under a lock and marked
    ready only when complete."""
    import fcntl
    py, ready = TOOLS_VENV / "bin" / "python", TOOLS_VENV / ".ready"
    if ready.exists():
        return py
    RUNS_ROOT.mkdir(parents=True, exist_ok=True)
    with (RUNS_ROOT / ".tools.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not ready.exists():
            venv.EnvBuilder(with_pip=True, clear=True).create(TOOLS_VENV)
            subprocess.run([str(py), "-m", "pip", "install", "-q", *TOOLS_PACKAGES], check=True)
            ready.touch()
    return py


def tools_freeze() -> list:
    out = subprocess.run([str(tools_python()), "-m", "pip", "freeze"], capture_output=True,
                         text=True, check=True).stdout
    return out.split()


def copy_skill(condition: str, dest: Path, python=None) -> str:
    """A self-contained copy of the condition's skill; -> its tree hash."""
    if condition not in SKILL_NAMES:
        raise SystemExit(f"no condition {condition!r}; the runs are of condition A")
    shutil.copytree(TOOL, dest, ignore=RUN_IGNORE)
    # the copy must stand alone: pybd_common imports the impact_analyzer bundled beside it
    probe = subprocess.run([str(python or tools_python()), "-c",
                            "import pybd_common, impact_analyzer; print(impact_analyzer.__file__)"],
                           cwd=dest / "scripts", env={k: v for k, v in os.environ.items()
                                                      if k != "PYTHONPATH"},
                           capture_output=True, text=True)
    if probe.returncode or (dest / "scripts").resolve() not in Path(probe.stdout.strip()).resolve().parents:
        raise SystemExit(f"skill copy is not self-contained: {probe.stdout}{probe.stderr}")
    return tree_hash(dest)


def stage1_key(task: dict) -> str:
    """Stage 1 is about the library, so one frozen output serves every task on the same pair."""
    return f"{task['package_name']}-{task['old_version']}-{task['new_version']}"


def git_snapshot(directory: Path, message: str) -> str:
    git = ["git", "-C", str(directory), "-c", "user.name=pybd", "-c", "user.email=pybd@local"]
    subprocess.run(git[:3] + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "-A", "-f"], check=True)
    subprocess.run(git + ["commit", "-qm", message], check=True)
    return subprocess.run(git[:3] + ["rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()


def find_run(arg: str) -> Path:
    """A run given by its path, by its name under this model's RUNS_ROOT, or by a task
    number alone (04: its first Stage-2 run, 04__r1, or 04__A__r1 as named before)."""
    p = Path(arg).expanduser()
    if p.exists() or p.is_absolute() or "/" in arg:
        return p.resolve()
    if arg.isdigit():
        for name in (run_name(arg, "A", 1), f"{arg}__A__r1"):
            if (RUNS_ROOT / name).exists():
                return RUNS_ROOT / name
        return RUNS_ROOT / run_name(arg, "A", 1)
    return RUNS_ROOT / arg


def model_named(arg: str):
    """'sonnet', 'haiku' or a whole model id -> the model whose records are kept under that
    name (results/rq3/runs/<model>/), or None if the argument names no model or several."""
    from .archive import ARCHIVE
    models = sorted(d.name for d in ARCHIVE.iterdir() if d.is_dir()) if ARCHIVE.is_dir() else []
    if arg in models:
        return arg
    hit = [m for m in models if f"-{arg}-" in m]
    return hit[0] if len(hit) == 1 else None


def stage1_name(key: str, rep: int) -> str:
    return f"stage1__{key}__r{rep}"


def frozen_stage1(key: str, rep: int) -> Path:
    """Where repetition <rep>'s frozen Stage 1 of a library pair is, for this model: the
    frozen/ of that Stage-1 run's record, results/rq3/runs/<model>/stage1__<pair>__r<rep>/frozen/
    ($PYBD_STAGE1_DIR/<pair>/ instead, for a trial). The whole process repeats (decided
    2026-10-15): Stage 2's repetition n reads Stage 1's repetition n, never another one."""
    from . import MODEL, RESULTS, STAGE1_DIR
    if STAGE1_DIR:
        return STAGE1_DIR / key
    return RESULTS / "runs" / MODEL / stage1_name(key, rep) / "frozen"


def run_name(task: str, condition: str, rep: int) -> str:
    """A Stage-2 run's name: <task>__r<rep>. Only condition A (PyBDUpdater) runs now, so it
    goes unmarked; another condition, when one comes back, is named in it (<task>__B__r1)."""
    return f"{task}__r{rep}" if condition == "A" else f"{task}__{condition}__r{rep}"


def new_run_dir(name: str, force: bool) -> Path:
    run_dir = RUNS_ROOT / name
    if run_dir.exists():
        if not force:
            raise SystemExit(f"{run_dir} exists (use --force to recreate)")
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    return run_dir


AGENT_OUTCOMES = ("error_max_turns", "error_max_budget_usd")


def infra_failure(run_dir: Path):
    """Why a launched run ended on the infrastructure rather than on the agent, or None.

    Redone (pybd_eval/README.md, Running the experiment): an API error -- a usage or credit limit, an outage,
    an overload; Claude Code ends the run with terminal_reason "api_error" --, the SDK or
    the CLI dying, and a run that never recorded its end (the machine slept, the process
    was killed). Counted as results, never redone: the agent's own caps (turns, budget)
    and the wall-clock timeout."""
    import json
    agent = Path(run_dir) / "agent"
    try:
        launch = json.loads((agent / "launch.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None if not agent.exists() else "no launch record"
    if "finished" not in launch:
        return "interrupted: the launch never recorded its end"
    result = {}
    try:
        for line in (agent / "transcript.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
            if '"result"' in line:
                ev = json.loads(line)
                if ev.get("type") == "result":
                    result = ev
    except (OSError, json.JSONDecodeError):
        pass
    if result.get("terminal_reason") == "api_error" or result.get("api_error_status"):
        return f"API error {result.get('api_error_status')}: {str(result.get('result'))[:200]}"
    if launch.get("timed_out") or result.get("subtype") in AGENT_OUTCOMES:
        return None
    if launch.get("error"):
        return f"launch error: {launch['error'][:200]}"
    return None


def set_aside(run_dir: Path, why: str) -> Path:
    """Keep a failed attempt, run and record, under .failed/ (never deleted) so the run can be
    prepared again under its own name; -> where the run went."""
    import json
    import time
    from . import MODEL, RESULTS
    stamp = time.strftime("%Y%m%d-%H%M%S")
    run_dir = Path(run_dir)
    dest = RUNS_ROOT / ".failed" / f"{run_dir.name}__{stamp}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(run_dir), dest)
    (dest / "FAILED.json").write_text(json.dumps({"why": why, "set_aside": stamp}, ensure_ascii=False) + "\n")
    record = RESULTS / "runs" / MODEL / run_dir.name
    if record.exists():
        rdest = RESULTS / "runs" / MODEL / ".failed" / dest.name
        rdest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(record), rdest)
        (rdest / "FAILED.json").write_text(json.dumps({"why": why, "set_aside": stamp}, ensure_ascii=False) + "\n")
    return dest

