#!/usr/bin/env python
"""Label a task's runs by its oracle, with no judgement at the run.

The oracle (data/rq3/answer/<task>/oracle.json and its oracle/ scripts) is the correct-migration
criterion turned into checks: each check runs code that reaches one or more of the ground truth's
sites and observes what comes back. It is the one part a person reviews. Here every check is run,
in a fresh container per side, on

    orig            the client before the migration, in the old environment: the behaviour to keep
                    (a check whose reference is dev compares with the next side instead)
    dev             the developer's migration, in the new environment
    broken          the client before the migration, in the new environment
    <model>/<run>   every run of the task whose validations passed on a rerun (rerun.json)

and a run gets

    plausible but not equivalent   some observation differs from the reference's
    semantically equivalent        every observation equals the reference's
    identical                      ... and its code is the developer's migration (the client with the
                                   hunks of the developer's commit that migrate, results/rq3/quality/
                                   dev_hunks.csv): every source or test file that either changed
                                   (dependency files aside) parses to the same AST, docstrings aside

Two facts about the oracle itself are recorded with the labels: the developer's migration passes
every check (except one whose "developer_fails" says why it should not: a site the developer
missed, a test the developer skipped), and the code before the migration
fails at least one check in the new environment. A run whose validations never passed is not
labelled.

Writes results/rq3/oracle/<task>.json.

Usage:
    python scripts/rq3/run_oracle.py 21
"""
import argparse
import ast
import base64
import concurrent.futures as cf
import hashlib
import json
import shlex
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import RESULTS, ROOT, TASKS, judge  # noqa: E402
from pybd_eval.archive import ARCHIVE  # noqa: E402
from pybd_eval.bundles import ANSWER  # noqa: E402
from pybd_eval import quality  # noqa: E402
from pybd_eval.compare import BUILT, DEPS, outcomes  # noqa: E402
from pybd_common import load_json, write_json_atomic  # noqa: E402

PRELUDE = ROOT / "pybd_eval" / "oracle_prelude.py"
OUT = RESULTS / "oracle"
MARK = "ORACLE "


def sources(check: dict, base: Path) -> list:
    """The files a check runs: the prelude, its script, and the shared files it names ("with")."""
    return [PRELUDE, base / check["script"]] + [base / w for w in check.get("with", [])]


def put(check: dict) -> list:
    """The repository files a check has written into the container first ("put": {container path:
    path in the repository}), e.g. the developer's own tests from the benchmark's after/."""
    return [(dest, ROOT / src) for dest, src in sorted(check.get("put", {}).items())]


def command(check: dict, base: Path) -> str:
    b64 = base64.b64encode("\n".join(f.read_text() for f in sources(check, base)).encode()).decode()
    first = "".join(f"mkdir -p {shlex.quote(str(Path(dest).parent))} && echo "
                    f"{base64.b64encode(src.read_bytes()).decode()} | base64 -d > {shlex.quote(dest)} && "
                    for dest, src in put(check))
    return f"cd /w && {first}echo {b64} | base64 -d > /tmp/oracle.py && PYTHONPATH=/w python /tmp/oracle.py"


def run_checks(task: dict, side: str, oracle: dict, base: Path) -> dict:
    """Every check on one side, in one container -> {status, version, checks: {id: observations}}."""
    out = judge.probe(task, side, [command(c, base) for c in oracle["checks"]], "oracle")
    res = {"status": out.get("status"), "version": (out.get("version") or {}).get("version"), "checks": {}}
    if not out.get("runs"):
        res["install_failed"] = "\n".join(i["tail"] for i in out["installs"] if i["exit_code"])[-1500:]
    for c, r in zip(oracle["checks"], out.get("runs", [])):
        text = judge.output(r)
        lines = [ln[len(MARK):] for ln in text.splitlines() if ln.startswith(MARK)]
        res["checks"][c["id"]] = json.loads(lines[-1]) if lines else None
        if not lines or r["exit_code"]:
            res.setdefault("tails", {})[c["id"]] = text[-1500:]
    return res


def differences(got, want) -> list:
    """The observations of one check that differ from the reference's (all of them, if it did not run)."""
    if got is None:
        return [{"observation": "(the check did not run to the end)", "expected": None, "got": None}]
    return [{"observation": k, "expected": want.get(k), "got": got.get(k)}
            for k in sorted(set(want) | set(got)) if want.get(k) != got.get(k)]


def strip_docstrings(tree):
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if (isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and body
                and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)):
            node.body = body[1:] or [ast.Pass()]
    return tree


def code_of(path: Path):
    """A source file's code as one comparable string (the AST for .py; the code cells for .ipynb)."""
    if not path.is_file():
        return None
    text = path.read_text(errors="replace")
    if path.suffix == ".ipynb":
        cells = json.loads(text).get("cells", [])
        return "\n".join("".join(c.get("source", "")) for c in cells if c.get("cell_type") == "code")
    try:
        return ast.dump(strip_docstrings(ast.parse(text)))
    except SyntaxError:
        return text


def changed(a: Path, b: Path) -> set:
    """The source and test files (.py, .ipynb; dependency files and build artifacts aside) that
    differ between two trees."""
    names = set()
    for root in (a, b):
        names |= {str(p.relative_to(root)) for p in root.rglob("*")
                  if p.suffix in (".py", ".ipynb") and p.is_file() and ".git" not in p.parts}

    def differs(n: str) -> bool:
        fa, fb = a / n, b / n
        return not (fa.is_file() and fb.is_file()) or fa.read_bytes() != fb.read_bytes()

    return {n for n in names
            if not DEPS.search(n) and not BUILT.search(n) and differs(n)}


def identical(task_id: str, run_tree: Path) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        dev = Path(tmp) / "dev"
        quality.developer_tree(task_id, dev)
        client = judge.INPUT / task_id / "client"
        files = changed(client, dev) | changed(client, run_tree)
        return all(code_of(run_tree / n) == code_of(dev / n) for n in files)


def label_of(failed: dict, same_code: bool) -> str:
    return "plausible_not_equivalent" if failed else "identical" if same_code else "semantically_equivalent"


def runs_of(task_id: str) -> dict:
    """{<model>/<run>: validations passed on a rerun} for every run of the task."""
    out = {}
    for m in sorted(p.name for p in ARCHIVE.iterdir() if p.is_dir()):
        o = outcomes(m)
        for run in o["succeeded"] + o["failed"] + o["not_rerun"]:
            if o["task_of"].get(run, run.split("__")[0]) == task_id:
                out[f"{m}/{run}"] = run in o["succeeded"]
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task", help="the task id (21)")
    ap.add_argument("--workers", type=int, default=4,
                    help="containers at once (each takes up to 3 GB of the WSL VM's memory)")
    args = ap.parse_args()
    task = load_json(TASKS / f"{args.task}.json")
    spec_file = ANSWER / args.task / "oracle.json"
    oracle = load_json(spec_file)
    runs = runs_of(args.task)
    sides = ["orig", "dev", "broken"] + [r for r, ok in runs.items() if ok]
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        results = dict(zip(sides, ex.map(lambda s: run_checks(task, s, oracle, spec_file.parent), sides)))

    want = {}
    for c in oracle["checks"]:
        ref = results[c.get("reference", "orig")]["checks"].get(c["id"])
        if ref is None:
            raise SystemExit(f"{c['id']} did not run on its reference side ({c.get('reference', 'orig')}):\n"
                             + (results[c.get("reference", "orig")].get("tails") or {}).get(c["id"], ""))
        want[c["id"]] = ref

    def failed(side: str) -> dict:
        return {cid: d for cid in want if (d := differences(results[side]["checks"].get(cid), want[cid]))}

    def unbuilt(side: str) -> bool:      # the side's environment could not be built: nothing observed
        return results[side]["status"] == "install_failed"

    dev_missed = {c["id"] for c in oracle["checks"] if c.get("developer_fails")}   # with the reason
    sanity = {"dev_fails": None if unbuilt("dev") else sorted(set(failed("dev")) - dev_missed),
              "broken_fails": None if unbuilt("broken") else sorted(failed("broken"))}
    labels = {}
    for side, ok in runs.items():
        if not ok:
            labels[side] = {"validations_passed": False, "label": None}
            continue
        if unbuilt(side):
            labels[side] = {"validations_passed": True, "label": None,
                            "install_failed": results[side]["install_failed"]}
            continue
        f = failed(side)
        model, run = side.split("/")
        same = identical(args.task, judge.run_code(args.task, model, run))
        labels[side] = {"validations_passed": True, "label": label_of(f, same), "failed": f,
                        "same_code_as_developer": same, "observations": results[side]["checks"]}
    record = {"task_id": args.task, "oracle": str(spec_file.relative_to(ROOT)),
              "oracle_status": oracle.get("status"),
              "oracle_sha256": hashlib.sha256(b"".join(
                  p.read_bytes() for p in [spec_file] + [f for c in oracle["checks"]
                                                         for f in sources(c, spec_file.parent)
                                                         + [src for _, src in put(c)]])).hexdigest(),
              "judged": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "reference": want, "sanity": sanity,
              "sides": {s: results[s] for s in ("orig", "dev", "broken")}, "runs": labels}
    OUT.mkdir(parents=True, exist_ok=True)
    write_json_atomic(OUT / f"{args.task}.json", record)

    print(f"oracle {args.task} ({oracle.get('status')}): {len(oracle['checks'])} checks")
    if sanity["dev_fails"] is None:
        print("  dev: its environment could not be built here")
    else:
        print(f"  dev passes every check: {not sanity['dev_fails']}" +
              (f" (fails {', '.join(sanity['dev_fails'])})" if sanity["dev_fails"] else ""))
    if sanity["broken_fails"] is None:
        print("  the code before the migration: its new environment could not be built here")
    else:
        print(f"  the code before the migration fails in the new environment: "
              f"{', '.join(sanity['broken_fails']) or 'NO CHECK (the oracle does not see the break)'}")
    for side, v in labels.items():
        model, run = side.split("/")
        what = v["label"] or ("(environment not built)" if v.get("install_failed") else "(validations never passed)")
        line = f"  {side:32s} {what:26s}"
        if v.get("failed"):
            cid, d = next(iter(v["failed"].items()))
            line += f" {cid}: {d[0]['observation']}"
        print(line)
    print(f"wrote {(OUT / f'{args.task}.json').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
