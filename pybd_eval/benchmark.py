"""Read migration_benchmark/ (subject format 2) the way its RUN.md ships it.

A subject's environment is not resolved here. Each side -- before/ @ old,
before/ @ new, after/ @ new -- is rebuilt from that side's lock exactly
(`uv pip install --no-deps -r locks/<side>.txt`), and RUN.md is the procedure
the benchmark verified by replaying those locks. So the procedure is read from
RUN.md, line by line, and checked against subject.json, rather than derived a
second time from subject.json: two derivations of one procedure are what
disagree silently.

In a PyBDUpdater sandbox the side's lock is mounted as /locks/new.txt (the
agent sees the environment it moves to, not which benchmark side it came from),
the benchmark's tools/ at /tools, and the client tree is bind-mounted at /w
instead of copied there. inputs.write_sandbox() writes that sandbox spec.

    side(subject_dir, "before_new") -> {python, lock, exclude_newer, install_line,
                                        project_lines, environment, commands}
"""
import json
import re
import shlex
from pathlib import Path

SIDES = {"①": "before_old", "②": "before_new", "③": "after_new"}
BLOCK = re.compile(r"^## ([①②③]) [^\n]*\n\n```\n(.*?)\n```", re.S | re.M)
IMAGE_LINE = re.compile(r"\brq3v3-py:(\d+\.\d+) bash$")
INSTALL = re.compile(r"^uv pip install --no-deps --exclude-newer (\S+) -r /locks/(\w+)\.txt(?: (.*))?$")
VENV = "uv venv -q --clear /venv --python /usr/local/bin/python"
IMAGE = "pybd-py:{python}"


def subjects(bench: Path):
    """-> [(subject_dir, subject)] for every confirmed format-2 subject, in number order."""
    out = []
    for d in sorted((bench / "subjects").iterdir()):
        sj = d / "subject.json"
        if not d.name.isdigit() or not sj.is_file():
            continue
        s = json.loads(sj.read_text(encoding="utf-8"))
        if s.get("schema") == "rq3-subject-2" and s.get("verdict") in ("task", "task_silent"):
            out.append((d, s))
    return out


def find(bench: Path, key: str):
    """A subject by number (`01`) or by name (`ACE07-Sev__Qoin`)."""
    for d, s in subjects(bench):
        if key in (d.name, s.get("name")):
            return d, s
    raise SystemExit(f"no confirmed subject {key!r} in {bench}")


def blocks(subject_dir: Path) -> dict:
    text = (subject_dir / "RUN.md").read_text(encoding="utf-8")
    return {SIDES[m.group(1)]: m.group(2).splitlines() for m in BLOCK.finditer(text)}


def side(subject_dir: Path, name: str, subject: dict = None) -> dict:
    """One side's procedure, from RUN.md, checked against subject.json."""
    subject = subject or json.loads((subject_dir / "subject.json").read_text(encoding="utf-8"))
    lines = blocks(subject_dir).get(name)
    if not lines:
        raise ValueError(f"{subject_dir.name}: RUN.md has no block for {name}")
    m = IMAGE_LINE.search(lines[0])
    if not m or not lines[1].startswith("cp -r /src /w && uv venv "):
        raise ValueError(f"{subject_dir.name}/{name}: unexpected RUN.md head: {lines[:2]}")
    python = m.group(1)
    m = INSTALL.match(lines[2])
    if not m or m.group(2) != name:
        raise ValueError(f"{subject_dir.name}/{name}: unexpected install line: {lines[2]}")
    date, links = m.group(1), m.group(3) or ""
    i, project = 3, []
    while i < len(lines) and not lines[i].startswith("export "):
        project.append(lines[i])
        i += 1
    if i == len(lines):
        raise ValueError(f"{subject_dir.name}/{name}: no export line")
    environment = dict(kv.split("=", 1) for kv in shlex.split(lines[i][len("export "):]))
    commands = lines[i + 1:]
    if not all(c.startswith("cd ") and " && " in c for c in commands):
        raise ValueError(f"{subject_dir.name}/{name}: unexpected command lines: {commands}")
    # the shipped procedure and the subject record must be about the same thing
    entries = subject.get("entries") or []
    if len(commands) != len(entries):
        raise ValueError(f"{subject_dir.name}/{name}: {len(commands)} commands, {len(entries)} entries")
    sides = subject.get("sides") or {}
    if name in sides and sides[name].get("date") != date:
        raise ValueError(f"{subject_dir.name}/{name}: RUN.md date {date} != subject {sides[name].get('date')}")
    want_py = subject.get("python") if name == "before_old" else subject.get("python_new")
    if want_py and want_py != python:
        raise ValueError(f"{subject_dir.name}/{name}: RUN.md python {python} != subject {want_py}")
    lock = subject_dir / "locks" / f"{name}.txt"
    if not lock.is_file():
        raise ValueError(f"{subject_dir.name}: no {lock.name}")
    return {"side": name, "python": python, "lock": lock, "exclude_newer": date,
            "find_links": links, "project_lines": project, "environment": environment,
            "commands": commands}


def install_commands(s: dict, mounted_as: str) -> list:
    """The side's environment build, as sandbox commands: a fresh venv, the lock, the project."""
    lock_line = f"uv pip install --no-deps --exclude-newer {s['exclude_newer']} -r /locks/{mounted_as}.txt"
    if s["find_links"]:
        lock_line += " " + s["find_links"]
    return [VENV, lock_line] + list(s["project_lines"])


def lock_versions(lock: Path) -> dict:
    out = {}
    for line in lock.read_text().splitlines():
        if "==" in line and not line.startswith("#"):
            name, _, version = line.partition("==")
            out[re.sub(r"[-_.]+", "-", name.strip().lower())] = version.split(";")[0].strip()
    return out

