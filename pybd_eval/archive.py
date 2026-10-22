"""Keep everything a run recorded, in the repository: results/rq3/runs/<model>/<run>/.

The run itself lives outside the repository (runs.py). When it ends, pybd_eval/launch.py
copies here what the agent was given and what it did, so the study keeps every tool
call and every command the agent ran, whatever later happens to the runs root:

    run.json, prompt.md, inputs.json   what the run was given
    agent/transcript.jsonl.gz          every message, tool call and tool result (gzip)
    agent/launch.json, summary.json, stderr.log
    outputs/                           usage.json (tokens, cost, time), patch.diff,
                                       new_files.txt, agent_commit.txt, and changed_files/:
                                       every file the agent changed or added, as it is after
                                       the migration (the whole file, not only the diff)
    stage2/   (Stage 2)                the tool's records: preflight, locations, repair
                                       report, every sandbox command and its output
    work/     (Stage 1)                the mined breaking changes, locators, handoff, and the
                                       scripts and notes the agent wrote there

Left out, because they are kept elsewhere or rebuilt from what is kept: library/
(a clone of the library), skill/ (PyBDUpdater/ at run.json's skill_sha256),
workspace/ (input/<task>/client plus patch.diff; in the run it is a git repository
whose commits are `original` and the agent's result, see commit_result), env/
(input/<task>/env), stage1/ (the pair's frozen Stage 1, below), tmp/. Inside work/ and
stage2/, a folder of more than BULK files (an agent's copy of the library's source, say) is
kept as <folder>.MANIFEST.tsv -- path, size and sha256 of each file -- since it can be
rebuilt from the library at its tags and the transcript shows how it was made; __pycache__
is left out.

A Stage-1 record also gets frozen/ when prepare.freeze_stage1 accepts it: the handoff with its
paths made local, and freeze.json. That is what Stage-2 runs copy. Archiving a run again
(after a relaunch with --force) drops it, since the new run has to be frozen again.
"""
import gzip
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from . import RESULTS

ARCHIVE = RESULTS / "runs"
FILES = ("run.json", "prompt.md", "inputs.json")
DIRS = ("stage2", "work")
FILE_LIMIT = 5 * 1024 * 1024           # a changed file larger than this is in patch.diff only
BULK = 200                             # a folder with more files than this is kept as a manifest


def mask_workspace(workspace):
    """A workspace id as it is recorded: enough to tell two apart, not the id itself."""
    return f"{workspace[:7]}…{workspace[-2:]}" if workspace else workspace


def copy_records(src: Path, dest: Path) -> None:
    """Copy a work/ or stage2/ tree; a bulk folder becomes a manifest, __pycache__ is dropped."""
    dest.mkdir(parents=True, exist_ok=True)
    for p in sorted(src.iterdir()):
        if p.name == "__pycache__":
            continue
        if p.is_dir() and not p.is_symlink():
            files = [f for f in sorted(p.rglob("*")) if f.is_file() and "__pycache__" not in f.parts]
            if len(files) > BULK:
                lines = ["path\tsize\tsha256"] + [
                    f"{f.relative_to(p).as_posix()}\t{f.stat().st_size}\t"
                    f"{hashlib.sha256(f.read_bytes()).hexdigest()}" for f in files]
                (dest / f"{p.name}.MANIFEST.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
            else:
                copy_records(p, dest / p.name)
        elif p.is_symlink():
            (dest / p.name).symlink_to(p.readlink())
        else:
            shutil.copyfile(p, dest / p.name)
GIT = ["git", "-c", "user.name=pybd", "-c", "user.email=pybd@local", "-c", "commit.gpgsign=false"]


def commit_result(run_dir: Path, model: str):
    """Commit what the agent left in a Stage-2 workspace, on top of `original`, so the
    migrated code is a commit of its own (empty when it changed nothing) -> its hash.
    Ignored files stay out, as they do from patch.diff."""
    run_dir = Path(run_dir)
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    if run.get("stage") != 2:
        return None
    ws = run_dir / run["workspace"]
    subprocess.run(GIT + ["-C", str(ws), "add", "-A"], check=True, capture_output=True)
    subprocess.run(GIT + ["-C", str(ws), "commit", "-q", "--allow-empty", "-m",
                          f"agent: {model} ({run_dir.name})"], check=True, capture_output=True)
    head = subprocess.run(["git", "-C", str(ws), "rev-parse", "HEAD"], capture_output=True,
                          text=True, check=True).stdout.strip()
    (run_dir / "outputs").mkdir(exist_ok=True)
    (run_dir / "outputs" / "agent_commit.txt").write_text(f"{head}\n")
    return head


def archive(run_dir: Path, model: str, dest_root: Path = ARCHIVE) -> Path:
    """Copy one run's records to <dest_root>/<model>/<run>/ (replacing an earlier copy)."""
    run_dir = Path(run_dir)
    dest = dest_root / model / run_dir.name
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for name in FILES:
        if (run_dir / name).is_file():
            shutil.copyfile(run_dir / name, dest / name)
    agent = run_dir / "agent"
    if agent.is_dir():
        (dest / "agent").mkdir()
        for p in sorted(agent.iterdir()):
            if p.name == "transcript.jsonl":
                with p.open("rb") as src, gzip.open(dest / "agent" / (p.name + ".gz"), "wb") as out:
                    shutil.copyfileobj(src, out)
            elif p.is_file():
                shutil.copyfile(p, dest / "agent" / p.name)
    outputs = run_dir / "outputs"
    if outputs.is_dir():
        shutil.copytree(outputs, dest / "outputs")
        run = json.loads((run_dir / "run.json").read_text(encoding="utf-8")) \
            if (run_dir / "run.json").is_file() else {}
        ws = run_dir / run.get("workspace", "workspace")
        if run.get("original_commit") and ws.is_dir():
            changed = subprocess.run(["git", "-C", str(ws), "diff", "--name-only", "-z",
                                      "--diff-filter=d", run["original_commit"]],
                                     capture_output=True, text=True).stdout
            for rel in (p for p in changed.split("\0") if p):
                src = ws / rel
                if src.is_file() and not src.is_symlink() and src.stat().st_size <= FILE_LIMIT:
                    (dest / "outputs" / "changed_files" / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, dest / "outputs" / "changed_files" / rel)
    for name in DIRS:
        if (run_dir / name).is_dir():
            copy_records(run_dir / name, dest / name)
    return dest
