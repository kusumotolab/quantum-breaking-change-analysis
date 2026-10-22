"""A task as two directories: what the agent is handed, and what the scoring keeps.

    data/rq3/input/<task>/      handed to the agent, and nothing else
        client/                 the client's code, as plain files (prepare.prepare_run makes the
                                run's copy a git repository whose only commit is this tree)
        env/                    the new environment: sandbox.json (a PyBDUpdater sandbox spec,
                                mounts relative to it), locks/new.txt, tools/
        inputs.json             PyBDUpdater's Stage-1 and Stage-2 inputs, paths relative to here
        README.md               the task in prose, and how to run it by hand
    data/rq3/answer/<task>/     for scoring, never handed over
        ground_truth.json       the migration sites, written by hand
        answer.patch            client/ -> the developer's after/, as a unified diff

Only the tasks the study uses are here; the benchmark itself is migration_benchmark/.
Nothing in input/ names after/, the break, or the client's GitHub repository.

client/ starts as the benchmark's before/ and is then kept as it is. In 06, 13
and 20 the new environment also upgraded another library, and the developer's own
changes for that library were applied to client/ by hand, because BDUpdater moves a
client across one library's update (ground_truth.json, `co_migration`). So make()
writes client/ only when it is missing, and always takes answer.patch from client/
as it stands. The benchmark pipeline's marker files (MARKERS) are left out.
"""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import BENCH, ROOT, inputs

INPUT = ROOT / "data" / "rq3" / "input"
ANSWER = ROOT / "data" / "rq3" / "answer"
MARKERS = (".rq3_complete",)           # written into before/ and after/ by the benchmark's fetch


def git_init(directory: Path) -> str:
    """Make directory a repository whose only commit is its tree -> that commit."""
    git = ["git", "-C", str(directory), "-c", "user.name=pybd", "-c", "user.email=pybd@local",
           "-c", "commit.gpgsign=false"]
    subprocess.run(git[:3] + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "-A", "-f"], check=True)
    subprocess.run(git + ["commit", "-qm", "original"], check=True)
    return subprocess.run(git[:3] + ["rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()


def agent_inputs(task: dict) -> dict:
    """The tool's inputs with paths relative to input/<task>/ -- the same function the
    harness uses, so the two cannot drift. Stage 1's library clone and Stage 2's
    handoff are produced elsewhere and named here only by where they go."""
    here = Path("")
    s1 = inputs.stage1(task, here)
    s1["work_dir"] = "stage1"
    return {"stage1": s1,
            "stage2": inputs.stage2(task, here, here / "env" / "sandbox.json", client="client")}


AGENT_README = """# Task {task_id}: {package} {old} -> {new}

Move this client from {package} {old} to {package} {new} and make the
validation commands pass in the new environment, with PyBDUpdater
(`bd-python-repair`, see `PyBDUpdater/README.md`).

- `client/`  the client's code
- `env/`     the new environment: `sandbox.json` for `sandbox.py up --spec` and
             `preflight.py --sandbox-spec`; it mounts `locks/` at /locks and `tools/` at /tools
- `inputs.json`  the tool's inputs, with paths relative to this directory

By hand: copy this directory out of the repository first (inside it, an agent can
reach the answers), make `client/` a git repository with one commit
(`git init && git add -A && git commit -m original`), clone {upstream} with its
tags into `library/` and run Stage 1, or copy a frozen Stage 1 for
{package} {old} -> {new} into `stage1/`; then run Stage 2:

```
Use bd-python-repair and run Stage 2 only.
{stage2}
```
"""


def make(task: dict, fresh_client: bool = False) -> Path:
    """Write input/<task>/ (client/ only when missing, or when fresh_client) and
    answer/<task>/answer.patch. ground_truth.json is never touched."""
    subject_dir = BENCH / "subjects" / task["task_id"]
    inp, ans = INPUT / task["task_id"], ANSWER / task["task_id"]
    ignore = shutil.ignore_patterns(*MARKERS)
    client = inp / "client"
    if fresh_client and client.exists():
        shutil.rmtree(client)
    if not client.exists():
        shutil.copytree(subject_dir / "before", client, symlinks=True, ignore=ignore)
    inputs.write_sandbox(inp / "env", inputs.new_side(task))
    spec = agent_inputs(task)
    (inp / "inputs.json").write_text(json.dumps(spec, indent=2) + "\n")
    (inp / "README.md").write_text(AGENT_README.format(
        task_id=task["task_id"], package=task["package_name"], old=task["old_version"],
        new=task["new_version"], upstream=task["upstream_repo"],
        stage2=inputs.listing(spec["stage2"]).rstrip()))

    ans.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:       # "before" and "after" as the names in the diff
        shutil.copytree(client, Path(tmp) / "before", symlinks=True)
        shutil.copytree(subject_dir / "after", Path(tmp) / "after", symlinks=True, ignore=ignore)
        diff = subprocess.run(["git", "diff", "--no-index", "--no-color", "before", "after"],
                              cwd=tmp, capture_output=True, text=True,
                              env={**os.environ, "GIT_CEILING_DIRECTORIES": tmp}).stdout
    (ans / "answer.patch").write_text(diff)
    return inp
