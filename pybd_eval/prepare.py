"""Set up the runs and freeze a finished Stage 1: the steps scripts/rq3/run_task.py takes.

prepare_stage1 creates $PYBD_RUNS_ROOT/stage1__<package>-<old>-<new>__r<rep>/ to mine one
library's breaking changes between two versions:

    library/    a local clone of the library (all tags), no remote
    work/       empty; the Stage-1 artifacts go here
    skill/      condition A's skill. Each repetition mines its own Stage 1, shared
                by the tasks on the pair in that repetition (decided 2026-10-15)
    inputs.json the tool's Stage-1 inputs (pybd_eval/inputs.py)
    run.json, prompt.md

The task is used only for the library's identities and the version pair. No
client code, and nothing from migration_benchmark/, is copied: Stage 1 is about
the library. RQ1's detected changes are not given (the tool's optional API diff is
not an input of BDUpdater; decided 2026-10-14). Each model mines its own Stage 1:
give each model its own $PYBD_RUNS_ROOT and $PYBD_STAGE1_DIR.

freeze_stage1 writes results/rq3/runs/<model>/stage1__<pair>__r<n>/frozen/ (beside the
run's record; $PYBD_STAGE1_DIR/<pair>/ instead, for a trial), the common input of every
A and B run on its pair:

    handoff.json            the run's handoff, with its two artifact paths made
                            local (same bytes otherwise, so the recorded hashes hold)
    bc_final_list.json      the artifacts the handoff points at
    locatorN.json
    bc_candidate_list.json  and, when present, the intermediate ones, for the record
    locator.json
    freeze.json             where it came from: run, model, cost, audit, hashes

It refuses unless the handoff validates with the run's own scripts, the handoff's
identities match the run's library pair, and the agent's audit is clean.
Freezing is a decision, so an existing freeze is replaced only with force.

prepare_run creates $PYBD_RUNS_ROOT/<task>__r<rep>/ (runs.run_name): one task x one
condition x one repetition, isolated from every other.

    workspace/   data/rq3/input/<task>/client/, made a git repository whose only
                 commit is the code the agent is handed
    env/         data/rq3/input/<task>/env/: sandbox.json (a PyBDUpdater sandbox spec,
                 mounts relative to it), locks/new.txt, tools/
                 -- both copied as they are from data/rq3/input/<task>/
                 (scripts/rq3/make_inputs.py), so a run by hand from input/ and a run
                 prepared here see the same thing
    stage1/      the frozen Stage-1 output for the task's library pair, of the same
                 repetition (runs.frozen_stage1: the frozen/ of stage1__<pair>__r<rep>'s record)
    stage2/      empty; Stage-2 artifacts and the sandbox log go here
    skill/       the condition's skill (pybd_eval/runs.py: A is PyBDUpdater/ as it
                 ships), so the run sees exactly one
    inputs.json  the tool's Stage-2 inputs (pybd_eval/inputs.py)
    prompt.md    the Stage-2 request: the inputs, listed
    run.json     task, condition, hashes of skill, Stage 1, sandbox and workspace

The agent is given prompt.md and nothing else of this repository. after/ and
its lock are never copied anywhere a run can reach, and neither the run's name
nor the commit message names the client's GitHub repository, whose history
holds the developer's fix.
"""
import json
import shutil
import subprocess
import time
from pathlib import Path

from . import MODEL, RESULTS, ROOT, STAGE1_DIR, TASKS, bundles, inputs
from .runs import (SKILL_NAMES, copy_skill, frozen_stage1, new_run_dir, run_name, stage1_key,
                   tools_freeze, tools_python, tree_hash)
from pybd_common import load_json, write_json_atomic

OPTIONAL = ("bc_candidate_list.json", "locator.json")


def prepare_stage1(task_id: str, rep: int = 1, force: bool = False) -> Path:
    """Set up one Stage-1 run for the library pair of a task. -> the run directory."""
    task = load_json(TASKS / f"{task_id}.json")
    key = stage1_key(task)
    for tag, commit in ((task["upstream_old_tag"], task["upstream_old_commit"]),
                        (task["upstream_new_tag"], task["upstream_new_commit"])):
        if commit is None:
            raise SystemExit(f"{task['library_repo']} has no tag {tag}; fetch the library's tags")
    # repos/ is not part of the package: the first Stage 1 of a library clones it, as RQ1 does
    upstream = ROOT / task["library_repo"]
    if not upstream.exists():
        url = f"https://github.com/{task['upstream_repo']}.git"
        print(f"cloning {url} into {upstream}", flush=True)
        upstream.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", url, str(upstream)], check=True)
    run_dir = new_run_dir(f"stage1__{key}__r{rep}", force)

    library = run_dir / "library"
    subprocess.run(["git", "clone", "-q", "--no-checkout", str(upstream), str(library)], check=True)
    subprocess.run(["git", "-C", str(library), "remote", "remove", "origin"], check=True)
    for tag, commit in ((task["upstream_old_tag"], task["upstream_old_commit"]),
                        (task["upstream_new_tag"], task["upstream_new_commit"])):
        got = subprocess.run(["git", "-C", str(library), "rev-parse", f"{tag}^{{commit}}"],
                             capture_output=True, text=True).stdout.strip()
        if got != commit:
            raise SystemExit(f"tag {tag} is {got or 'missing'} in the clone, task says {commit}")
    subprocess.run(["git", "-C", str(library), "checkout", "-q", task["upstream_new_tag"]],
                   check=True)
    (run_dir / "work").mkdir()
    skill_sha = copy_skill("A", run_dir / "skill")

    python = tools_python()
    inputs.write(run_dir, 1, inputs.stage1(task, run_dir), SKILL_NAMES["A"], python)
    write_json_atomic(run_dir / "run.json", {
        "stage": 1, "stage1_key": key, "rep": rep, "condition": "A",
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "library": {k: task[k] for k in ("package_name", "upstream_repo", "import_roots",
                                         "old_version", "new_version", "upstream_old_tag",
                                         "upstream_old_commit", "upstream_new_tag",
                                         "upstream_new_commit", "rq1_project")},
        "prepared_from_task": task["task_id"],
        "inputs": "inputs.json",
        "skill": "skill", "skill_sha256": skill_sha,
        "tools_python": str(python), "tools_freeze": tools_freeze(),
        "work_dir": "work",
    })
    print(f"prepared {run_dir}\n  prompt: {run_dir / 'prompt.md'}")
    return run_dir


def freeze_stage1(run_dir: Path, force: bool = False) -> Path:
    """Freeze a finished Stage-1 run as the common input of the Stage-2 runs on its pair."""
    run = load_json(run_dir / "run.json")
    if run.get("stage") != 1:
        raise SystemExit(f"{run_dir} is not a Stage-1 run")
    work = run_dir / run["work_dir"]
    handoff_path = work / "handoff.json"
    if not handoff_path.is_file():
        raise SystemExit(f"no handoff at {handoff_path}")
    summary_path = run_dir / "agent" / "summary.json"
    summary = load_json(summary_path) if summary_path.is_file() else None
    if summary is None:
        raise SystemExit("no agent/summary.json: the run was not audited (pybd_eval/launch.py)")
    if summary["audit"]["violations"]:
        raise SystemExit(f"audit has violations: {summary['audit']['violations'][:5]}")

    check = subprocess.run([run["tools_python"], str(run_dir / run["skill"] / "scripts" / "handoff.py"),
                            "validate", str(handoff_path)], capture_output=True, text=True)
    if check.returncode:
        raise SystemExit(f"handoff does not validate:\n{check.stdout}{check.stderr}")
    validated = json.loads(check.stdout)
    handoff = load_json(handoff_path)
    lib = run["library"]
    for field in ("package_name", "upstream_repo", "import_roots", "old_version", "new_version"):
        if handoff[field] != lib[field]:
            raise SystemExit(f"handoff.{field}={handoff[field]!r} but the run is for {lib[field]!r}")
    for field, want in (("old_commit", lib["upstream_old_commit"]),
                        ("new_commit", lib["upstream_new_commit"])):
        if handoff[field] != want:
            raise SystemExit(f"handoff.{field}={handoff[field]!r} but the run's tag is {want}")

    dest = (STAGE1_DIR / run["stage1_key"] if STAGE1_DIR       # a trial
            else RESULTS / "runs" / MODEL / run_dir.name / "frozen")
    if dest.exists():
        if not force:
            raise SystemExit(f"{dest} is already frozen (use --force to replace it)")
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    bc_src, pat_src = Path(validated["bc_list"]), Path(validated["pattern_file"])
    shutil.copy2(bc_src, dest / "bc_final_list.json")
    shutil.copy2(pat_src, dest / pat_src.name)
    for name in OPTIONAL:
        if (work / name).is_file() and not (dest / name).exists():
            shutil.copy2(work / name, dest / name)
    write_json_atomic(dest / "handoff.json",
                      dict(handoff, bc_list="bc_final_list.json", pattern_file=pat_src.name))
    recheck = subprocess.run([run["tools_python"], str(run_dir / run["skill"] / "scripts" / "handoff.py"),
                              "validate", str(dest / "handoff.json")], capture_output=True, text=True)
    if recheck.returncode:
        shutil.rmtree(dest)
        raise SystemExit(f"frozen handoff does not validate:\n{recheck.stdout}{recheck.stderr}")
    write_json_atomic(dest / "freeze.json", {
        "frozen": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "source_run": run_dir.name, "library": lib, "skill_sha256": run["skill_sha256"],
        "agent": {k: summary.get(k) for k in ("model", "claude_code_version", "cost", "duration_s",
                                              "turns", "tool_calls")},
        "bc_count": validated["bc_count"], "pattern_count": validated["pattern_count"],
        "run_handoff_sha256": validated["handoff_sha256"],
        "frozen_tree_sha256": tree_hash(dest),
    })
    print(f"froze {run_dir.name} -> {dest}  ({validated['bc_count']} BCs, "
          f"{validated['pattern_count']} patterns)")
    return dest


def prepare_run(task_id: str, rep: int = 1, condition: str = "A", force: bool = False) -> Path:
    """Set up one Stage-2 run on the frozen Stage 1 of the same repetition. -> the run directory."""
    task = load_json(TASKS / f"{task_id}.json")
    frozen = frozen_stage1(stage1_key(task), rep)
    if not (frozen / "handoff.json").is_file():
        raise SystemExit(f"no frozen Stage 1 at {frozen}; run Stage 1 first (scripts/rq3/run_task.py)")
    given = bundles.INPUT / task_id
    if not (given / "inputs.json").is_file():
        raise SystemExit(f"no input at {given}; run scripts/rq3/make_inputs.py --task {task_id}")
    if load_json(given / "inputs.json") != bundles.agent_inputs(task):
        raise SystemExit(f"{given} is stale (the task changed); rerun scripts/rq3/make_inputs.py")
    run_dir = new_run_dir(run_name(task_id, condition, rep), force)

    ws = run_dir / "workspace"
    shutil.copytree(given / "client", ws, symlinks=True)
    original = bundles.git_init(ws)
    shutil.copytree(given / "env", run_dir / "env", symlinks=True)
    spec = run_dir / "env" / "sandbox.json"
    shutil.copytree(frozen, run_dir / "stage1", ignore=shutil.ignore_patterns("freeze.json"))
    (run_dir / "stage2").mkdir()
    skill_sha = copy_skill(condition, run_dir / "skill")

    python = tools_python()
    inputs.write(run_dir, 2, inputs.stage2(task, run_dir, spec), SKILL_NAMES[condition], python)
    write_json_atomic(run_dir / "run.json", {
        "stage": 2, "task_id": task_id, "condition": condition, "rep": rep,
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "stage1_key": stage1_key(task), "stage1_run": frozen.parent.name,
        "stage1_sha256": tree_hash(run_dir / "stage1"),
        "stage1_model": (load_json(frozen / "freeze.json").get("agent") or {}).get("model"),
        "skill": "skill", "skill_sha256": skill_sha,
        "tools_python": str(python), "tools_freeze": tools_freeze(),
        "workspace": "workspace", "original_commit": original, "stage2_dir": "stage2",
        "inputs": "inputs.json", "sandbox_spec": "env/sandbox.json",
        "env_sha256": tree_hash(run_dir / "env"),
    })
    print(f"prepared {run_dir}\n  prompt: {run_dir / 'prompt.md'}")
    return run_dir
