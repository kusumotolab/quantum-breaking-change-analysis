"""What PyBDUpdater is given for a task, and the sandbox around it.

PyBDUpdater's inputs are generic (PyBDUpdater/SKILL.md, "Inputs"): a library's
identities, versions and clone for Stage 1; a handoff, a client, a sandbox spec,
install and validation commands for Stage 2. None of them is about this
benchmark. This module is where a benchmark task becomes those inputs, so every
decision about what a run is shown is made here, once, and written into the run
as inputs.json beside the prompt that lists it:

  Stage 1   the library's identities and versions, from the task; a clone of
            repos/<library> with every tag and no remote. Not RQ1's rows: the
            tool's optional API diff (api_diff_dir) is not BDUpdater's input, and
            RQ3 measures the method as BDUpdater ships it (decided 2026-10-14)
  Stage 2   the client as a git tree whose only commit is before/; the frozen
            Stage-1 handoff; the benchmark's before_new side as the sandbox --
            its image, its environment variables, its lock read-only at
            /locks/new.txt, the benchmark's tools/ at /tools, this experiment's
            uv cache volume; the install and validation commands exactly as
            RUN.md runs them

Left out on purpose: the before_old side and everything of after/ (neither is
an input of the tool), and the client's GitHub name, whose history holds the
developer's fix.

The judge builds its sandboxes with write_sandbox() as well, so the agent and
the judge run the same environment by construction.
"""
import json
import shutil
from pathlib import Path

from . import BENCH, benchmark

UV_CACHE_VOLUME = "pybd-uvcache"
TOOLS = ("nb2py.py", "wheelhouse")     # what the commands and the install lines use
# set in every benchmark sandbox: the venv the lock is installed into comes first
BASE_ENV = {"VIRTUAL_ENV": "/venv",
            "PATH": "/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"}


def write_sandbox(dest: Path, side: dict, tools: Path = BENCH / "tools") -> Path:
    """A PyBDUpdater sandbox spec for one benchmark side -> dest/sandbox.json.

    side: {"lock", "python", "environment"}. Writes dest/locks/new.txt (the
    sandbox always holds the environment the client moves to) and dest/tools/.
    """
    dest = Path(dest).resolve()
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "locks").mkdir(parents=True)
    shutil.copyfile(side["lock"], dest / "locks" / "new.txt")
    (dest / "tools").mkdir()
    for item in TOOLS:
        src = tools / item
        if src.is_dir():
            shutil.copytree(src, dest / "tools" / item)
        else:
            shutil.copyfile(src, dest / "tools" / item)
    spec = {
        "image": benchmark.IMAGE.format(python=side["python"]),
        # uv's cache, one directory per interpreter: a wheel uv builds from an sdist
        # on one Python can be tagged py3 and would be reused, wrongly, by another
        "environment": dict(BASE_ENV, **side["environment"],
                            UV_CACHE_DIR=f"/cache/py{side['python']}"),
        # relative to sandbox.json, so the directory can be copied anywhere
        "mounts": [{"source": "locks", "target": "/locks"},
                   {"source": "tools", "target": "/tools"},
                   {"volume": UV_CACHE_VOLUME, "target": "/cache"}],
    }
    path = dest / "sandbox.json"
    path.write_text(json.dumps(spec, indent=2) + "\n")
    return path


def new_side(task: dict) -> dict:
    """The task's before_new side, the environment Stage 2 repairs into."""
    return {"lock": BENCH / task["locks"]["new"], "python": task["python"],
            "environment": task["environment"]}


def stage1(task: dict, run_dir: Path) -> dict:
    return {
        "package_name": task["package_name"],
        "upstream_repo": task["upstream_repo"],
        "import_roots": task["import_roots"],
        "old_version": task["old_version"],
        "new_version": task["new_version"],
        "library_repo": str(run_dir / "library"),
        "upstream_old_tag": task["upstream_old_tag"],
        "upstream_old_commit": task["upstream_old_commit"],
        "upstream_new_tag": task["upstream_new_tag"],
        "upstream_new_commit": task["upstream_new_commit"],
        "work_dir": str(run_dir / "work"),
    }


def stage2(task: dict, run_dir: Path, spec: Path, client: str = "workspace") -> dict:
    return {
        "handoff": str(run_dir / "stage1" / "handoff.json"),
        "target_client_dir": str(run_dir / client),
        "stage2_dir": str(run_dir / "stage2"),
        "sandbox_spec": str(spec),
        "probe_dist": task["probe_dist"],
        "dependency_policy": task["dependency_policy"],
        "install_commands": task["install_commands"],
        "validation_commands": task["validation_commands"],
    }


HEAD = """Use the `{skill_name}` skill and run **Stage {stage} only**.

Skill: {skill}/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: {python}

"""
TAIL = {
    1: """
Mine the breaking changes between the two versions from the release notes,
migration guides and the library source, confirm each against the source, and
write bc_final_list.json, locator.json, the precision-reviewed locatorN.json and
handoff.json (pass --old-commit and --new-commit) into work_dir. Report that
`handoff.py validate` passed. Where evidence is missing, record that instead of
guessing. This stage is about the library only; there is no client to look at.
""",
    2: """
The client is a git working tree whose HEAD is the original code. Validate the
handoff and run the preflight; locate affected code with the locator; extract
context; repair what is affected; update the dependency declarations; build the
new environment and run every validation command inside the sandbox; record a
disposition for every breaking change in repair_report.json and validate it.
Do not record a failure or an unverified check as a pass. Finally report the
dispositions, `git diff`, and the validation result.
""",
}


def listing(inputs: dict) -> str:
    lines = []
    for key, value in inputs.items():
        if isinstance(value, list):
            lines.append(f"{key}:")
            lines += [f"  - {v}" for v in value]
        else:
            lines.append(f"{key}: {value}")
    return "\n".join(lines) + "\n"


def write(run_dir: Path, stage: int, inputs: dict, skill_name: str, python) -> None:
    """inputs.json and the prompt that lists exactly those inputs."""
    (run_dir / "inputs.json").write_text(json.dumps(inputs, indent=2) + "\n")
    (run_dir / "prompt.md").write_text(
        HEAD.format(skill_name=skill_name, stage=stage, skill=run_dir / "skill", python=python)
        + listing(inputs) + TAIL[stage])
