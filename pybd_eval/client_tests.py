"""The client's own tests (or, without tests, its own program) as more validation (2026-10-15).

The benchmark validates a task with the commands that showed the break: a program,
a notebook, a test suite or, for 10 of the 23, only an import. An import passes as
soon as the module loads, so a change inside a function body never reaches it (13's
`_resolve_parameters_`, 16's `id()`), and the agent reports success. BDUpdater takes
"the validation commands that define success for this client (tests/build/lint/smoke
checks)", so where the client ships tests they are added to its validation, and where it
ships none but has a program that runs before the upgrade, breaks after it and runs with
the developer's migration (20's main.py), that program is added (PROGRAMS).

Which tests: those that pass on before/ at the old version twice and on after/ at the
new version twice. The developer's own migration passes them, so they ask nothing the
fix could not give; two runs per side keep out tests that depend on chance (sampling).
The benchmark's own commands stay first and unchanged, and the fact that before/ breaks
at the new version is still read from them alone (judge.reproduce_one).

    PROBE, outcomes()    the run that lists every test's outcome on one side
    select(runs, id)     the ids that passed in all four runs, less UNSTABLE
    command(selected)    one pytest command: the files holding selected tests, every
                         other test of those files deselected
    probe_installs(side, id)  pytest and TEST_DEPS, where the side's lock does not have them
    task_field(id)       what the task spec records: the commands added, in order
    installs(side, id)   what those commands need installed (probe_installs, when tests are added)

scripts/rq3/select_tests.py runs the probe and writes data/rq3/client_tests/<id>.json;
tasks.make() adds the commands, judge.plan() runs them on every side.
"""
import json
import re
from pathlib import Path

from . import ROOT, benchmark

DIR = ROOT / "data" / "rq3" / "client_tests"
RUNS = (("before_old", 1), ("before_old", 2), ("before_new", 1), ("after_new", 1), ("after_new", 2))
# -o addopts= : a project's own addopts (coverage, plugins the lock lacks) would stop pytest
# before it runs anything; the same options are used to select and to validate
BASE = "python -m pytest -q -p no:cacheprovider -o addopts="
PROBE = "cd /w && python -m pytest -v -p no:cacheprovider --continue-on-collection-errors -o addopts="
OUTCOME = re.compile(r"^(\S.*?::.+?) (PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)\b")
SAFE = re.compile(r"^[\w./:-]+$")
# what the tests import beyond the lock, pinned as the client declares it (pyproject.toml
# [project.optional-dependencies] dev); only what the tests import, not the linters
TEST_DEPS = {
    "03": ["mock==5.1.0", "requests-mock==1.10.0"],
    "10": ["mock==5.1.0", "requests-mock==1.10.0"],
}
# a client without tests whose own program runs on before/ at the old version (twice), fails
# on it at the new version and runs on after/ (twice): tried 2026-10-15 for the import-only
# tasks without tests. 06's main.py runs its search for 20,000 epochs by default and does not
# end in 15 minutes; Hydra's command-line overrides (no code changed) shorten it to two epochs
# (one of warm-up) and one generation, for both of its configurations, whose YAML names the
# classes it instantiates (2026-10-16). The two with no program that runs were dropped.
SHORT = ("search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 "
         "search.qas.ea_pop_size=2")
PROGRAMS = {
    "06": [f"cd /w && python main.py search=h2 {SHORT}", f"cd /w && python main.py search=kagome {SHORT}"],
    "20": ["cd /w && python main.py"],
}
# tests whose outcome depends on the machine, not on the code, read by hand (prefixes of ids):
# wall-clock assertions, and a test that failed once in eight old/after runs of the first probe
UNSTABLE = {
    "11": ["tests/gates/test_gates.py::test_gates_speed_",          # creation time, factor 1.2/1.5
           "tests/simulation/test_backend.py::test_one_backend_is_faster_than_efficient_backend",
           "tests/gates/test_integrator.py::test_integrator_caching"],  # second call faster
    "13": ["tests/utils_test.py::SetTimeoutTest::test_didnt_timeout",   # sleeps, then times itself
           "tests/utils_test.py::SetTimeoutTest::test_timed_out",
           "tests/grad_test.py::OperationGradTest::test_grad_3"],       # failed 1 of 8 (2026-10-15)
}
# a test suite that is not one, decided by reading it
NOT_TESTS = {
    "02": "the test_*.py files are the study's own experiment scripts (collecting them runs "
          "the experiments), not tests",
    "14": "the tests execute every example notebook against AWS (test/integ_tests needs an "
          "account); none is about this client's migration",
}


def outcomes(text: str) -> dict:
    """`pytest -v` output -> {test id: outcome}."""
    out = {}
    for line in text.splitlines():
        m = OUTCOME.match(line.strip())
        if m:
            out[m.group(1)] = m.group(2)
    return out


def probe_installs(side: dict, task_id: str) -> list:
    """pytest, and the test-only packages the client declares (TEST_DEPS), as of the side's
    date and constrained by the side's lock (-c), so nothing the lock pins moves. A package
    the lock already has is not installed again."""
    have = benchmark.lock_versions(side["lock"])
    wanted = ["pytest"] + TEST_DEPS.get(task_id, [])
    missing = [w for w in wanted if re.split(r"[=<>!~ ]", w)[0].lower() not in have]
    if not missing:
        return []
    return [f"uv pip install --exclude-newer {side['exclude_newer']} -c /locks/new.txt " + " ".join(missing)]


def benchmark_runs_pytest(side: dict) -> bool:
    return any("pytest" in c for c in side["commands"])


def select(runs: dict, task_id: str = "") -> list:
    """runs: {"before_old#1": {id: outcome}, ...} -> the ids that passed in all four
    runs of before_old and after_new, less the task's UNSTABLE ones."""
    keep = None
    for side, k in RUNS:
        if side == "before_new":
            continue
        passed = {t for t, o in runs.get(f"{side}#{k}", {}).items() if o == "PASSED"}
        keep = passed if keep is None else keep & passed
    unstable = tuple(UNSTABLE.get(task_id, ()))
    return sorted(t for t in keep or () if not (unstable and t.startswith(unstable)))


def quote(arg: str) -> str:
    # double quotes, so the command can itself be passed in single quotes to sandbox.py exec
    if SAFE.match(arg):
        return arg
    if re.search(r'[$`"\\]', arg):
        raise ValueError(f"test id needs quoting that the command cannot carry: {arg!r}")
    return f'"{arg}"'


def command(selected: list, seen: set, unstable=()) -> str:
    """The files that hold selected tests, with every other test seen in them deselected.

    pytest's --deselect drops every id that STARTS with the given string, so a deselect
    that is a prefix of a selected id would drop it too; such a file is given test by test.
    An UNSTABLE prefix is passed as it is (it covers every parametrisation at once).
    """
    files = sorted({t.split("::", 1)[0] for t in selected})
    args = []
    for f in files:
        mine = sorted(t for t in selected if t.split("::", 1)[0] == f)
        prefixes = sorted(u for u in unstable if u.split("::", 1)[0] == f)
        other = sorted(t for t in seen if t.split("::", 1)[0] == f and t not in selected
                       and not t.startswith(tuple(prefixes) or ("\0",)))
        # every parametrisation of a function left out -> one prefix `file::function[`
        fold = {t.split("[", 1)[0] + "[" for t in other if "[" in t}
        fold = {b for b in fold if not any(m.startswith(b) for m in mine)}
        other = prefixes + sorted(fold) + [t for t in other if not t.startswith(tuple(fold) or ("\0",))]
        if any(s.startswith(o) for o in other for s in mine):
            args += mine
        else:
            args.append(f)
            args += [x for o in other for x in ("--deselect", o)]
    return "cd /w && " + BASE + " " + " ".join(quote(a) for a in args)


def selection(task_id: str):
    p = DIR / f"{task_id}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


def task_field(task_id: str):
    """What a task records (tasks.make): the commands added after the benchmark's, or None."""
    rec = selection(task_id)
    tests = [rec["command"]] if rec and rec.get("command") else []
    programs = PROGRAMS.get(task_id, [])
    if not tests and not programs:
        return None
    return {"commands": tests + programs,
            "tests_selected": len(rec["selected"]) if tests else 0,
            "tests_failing_before_repair": len(rec["breaks_on_new"]) if tests else 0,
            "programs": len(programs)}


def installs(side: dict, task_id: str) -> list:
    field = task_field(task_id)
    return probe_installs(side, task_id) if field and field["tests_selected"] else []
