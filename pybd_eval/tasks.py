"""A benchmark subject as the PUBLIC task spec both conditions receive.

A task is "client commit x library x old version x new version" (RQ3 guide
section 8), and its spec is everything an agent may know about one: the
library's identities, the two versions, the environment and the commands that
define success: the benchmark's own, then the client's tests that pass before the
upgrade and after the developer's migration, or its own program where it has no tests
(client_tests.py, 2026-10-15). It
deliberately leaves out what the benchmark knows and the
agent must not: how the code breaks (`break`), whether it fails or silently
changes its answer (`kind`), and where the developer's fix lives (`after/`,
`locks/after_new.txt`). Those stay in migration_benchmark/ and are read only by
the judge.

Only confirmed subjects are tasks: subject format 2 (rq3-subject-2), whose
lock replay reproduced. The environments are the benchmark's own procedure,
read from RUN.md (benchmark.py): a fresh venv, the side's lock installed
exactly with --no-deps, the client project as the benchmark installed it, and
the same PYTHONPATH. Nothing is resolved anew. The image is the benchmark's
tools/Dockerfile built as pybd-py:<python>, a tag of this experiment's own so
that a rebuild of the benchmark's images cannot change a run underneath it.

Qiskit before 0.45 was a metapackage over qiskit-terra, whose code -- and tags,
and RQ1's release pairs -- live in Qiskit/qiskit under the terra version; the
side's lock says which terra it ran. The upstream tag is therefore recorded
separately from the pip version.
"""
import subprocess
from pathlib import Path

from manifests import declarations

from . import ROOT, benchmark, client_tests

LIBRARIES = {
    "Qiskit": {"import_roots": ["qiskit"], "upstream_repo": "Qiskit/qiskit",
               "library_repo": "repos/Qiskit__qiskit", "tag": "{v}", "rq1_project": "Qiskit"},
    "PennyLane": {"import_roots": ["pennylane"], "upstream_repo": "PennyLaneAI/pennylane",
                  "library_repo": "repos/PennyLaneAI__pennylane", "tag": "v{v}", "rq1_project": "PennyLane"},
    "Cirq": {"import_roots": ["cirq"], "upstream_repo": "quantumlib/Cirq",
             "library_repo": "repos/quantumlib__Cirq", "tag": "v{v}", "rq1_project": "Cirq"},
    "dimod": {"import_roots": ["dimod"], "upstream_repo": "dwavesystems/dimod",
              "library_repo": "repos/dwavesystems__dimod", "tag": "{v}", "rq1_project": "dimod"},
}


def padded(v: str) -> str:
    parts = v.split(".")
    while len(parts) < 3:
        parts.append("0")
    return ".".join(parts)


def upstream_version(project: str, version: str, lock: Path) -> str:
    if project == "Qiskit":
        major, minor = (int(x) for x in version.split(".")[:2])
        terra = benchmark.lock_versions(lock).get("qiskit-terra")
        if (major, minor) < (0, 45) and terra:
            return terra
    return version


def upstream(lib: dict, version: str):
    """-> (tag, commit) in the library clone, or (tag, None) when the clone lacks it."""
    repo = ROOT / lib["library_repo"]
    for candidate in (lib["tag"].format(v=version), lib["tag"].format(v=padded(version))):
        proc = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "-q",
                               f"{candidate}^{{commit}}"], capture_output=True, text=True)
        if proc.returncode == 0:
            return candidate, proc.stdout.strip()
    return lib["tag"].format(v=version), None


def make(subject_dir: Path, s: dict, bench: Path) -> dict:
    lib = LIBRARIES[s["project"]]
    old = benchmark.side(subject_dir, "before_old", s)
    new = benchmark.side(subject_dir, "before_new", s)
    if old["commands"] != new["commands"]:
        raise ValueError(f"{subject_dir.name}: before/ runs different commands on the two sides")
    old_tag, old_commit = upstream(lib, upstream_version(s["project"], s["from"], old["lock"]))
    new_tag, new_commit = upstream(lib, upstream_version(s["project"], s["to"], new["lock"]))
    decls = declarations(subject_dir / "before", s["dist"])
    tests = client_tests.task_field(subject_dir.name)
    installs, validation = benchmark.install_commands(new, "new"), list(new["commands"])
    if tests:
        installs += client_tests.installs(new, subject_dir.name)
        validation += tests["commands"]
    return {
        "schema": "pybd-task-2",
        "task_id": subject_dir.name,
        "name": s["name"],
        "repo": s["repo"],
        "client_commit": s["before_sha"],
        "library": s["project"],
        "package_name": s["dist"],
        # what to probe in the new environment: Cirq 0.13 is installed as cirq-core
        "probe_dist": s.get("to_dist") or s["dist"],
        "import_roots": lib["import_roots"],
        "upstream_repo": lib["upstream_repo"],
        "library_repo": lib["library_repo"],
        "rq1_project": lib["rq1_project"],
        "old_version": s["from"],
        "new_version": s["to"],
        "upstream_old_tag": old_tag, "upstream_old_commit": old_commit,
        "upstream_new_tag": new_tag, "upstream_new_commit": new_commit,
        "old_python": old["python"], "python": new["python"],
        "old_image": benchmark.IMAGE.format(python=old["python"]),
        "image": benchmark.IMAGE.format(python=new["python"]),
        "old_environment": old["environment"], "environment": new["environment"],
        "locks": {"old": old["lock"].relative_to(bench).as_posix(),
                  "new": new["lock"].relative_to(bench).as_posix()},
        "old_install_commands": benchmark.install_commands(old, "old"),
        "install_commands": installs,
        # the benchmark's commands, then the client's own tests (or program) where it has some
        "validation_commands": validation,
        "client_tests": tests,
        "modes": [e["mode"] for e in s["entries"]],
        "dependency_policy": "update" if decls else "none",
    }
