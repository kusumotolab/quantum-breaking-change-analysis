#!/usr/bin/env python
"""The correct migrations against the developers' as code (pybd_eval/quality.py says what and how).

    hunks    -> results/rq3/quality/dev_hunks.csv   every hunk of each developer commit, the rule's
                call and the decision; the hunks the rule leaves to a person get decision and
                reason by hand, and survive a rerun
    measure  -> results/rq3/quality/patches.csv     one row per patch: each task's developer
                migration and each correct run (by the task's oracle), every measure
                results/rq3/quality/left_out.csv    the files left out of the runs' changes
                (build artifacts, files that running the client wrote), with why
    gumtree  -> judge_work/gumtree/*/actions.json       GumTree on the file pairs that measure left
                there (run on the host, it needs Docker); then measure again to fill ast_actions
    deprecations -> results/rq3/quality/deprecations.csv   each patch's validation commands, and the
                client's before any patch (model "before"), run in a fresh sandbox with every
                deprecation warning shown, and the warnings raised from the client's code (run on
                the host, it needs Docker); then measure (or merge) again
    merge    -> results/rq3/quality/patches.csv     deprecations.csv into it again, as measure does at
                its end, without measuring
    summary  -> results/rq3/quality/summary.csv     the three measures the paper reports (PRIMARY), the
                agent (both models' correct runs together) against the developers: the tasks with
                a correct run, the developer's and the agent's medians (the agent's per task: the
                median of its correct runs), how many runs are above, equal to and below the
                developer, the Wilcoxon signed-rank test over the tasks with the matched-pairs
                rank-biserial correlation, and Holm's correction over the three
                results/rq3/quality/summary_by_model.csv   the same for each model, its correct runs
                of a task summarized by their minimum, median and maximum (per_task), and Holm's
                correction over the nine tests of the model (the paper's table)
                results/rq3/quality/summary_supplementary.csv   the same for every other measure
                (SUPPLEMENTARY), exploratory and not corrected

Run it in a venv of requirements.txt with radon, complexipy, Pylint and scipy added (the versions
measure used are written to results/rq3/quality/versions.json), e.g. in the benchmark's Python 3.12
image:

    docker run --rm -v "$PWD":/repo -v <venv dir>:/qenv -w /repo pybd-py:3.12 \\
        /qenv/venv/bin/python scripts/rq3/patch_quality.py measure
"""
import argparse
import csv
import json
import os
import statistics
import subprocess
import sys
import tempfile
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import JUDGE_WORK  # noqa: E402
from pybd_eval import quality as q  # noqa: E402

PATCHES = q.QUALITY / "patches.csv"
LEFT_OUT = q.QUALITY / "left_out.csv"
SUMMARY = q.QUALITY / "summary.csv"
SUMMARY_SUPP = q.QUALITY / "summary_supplementary.csv"
SUMMARY_BY_MODEL = q.QUALITY / "summary_by_model.csv"
CACHE = JUDGE_WORK / "quality_cache.json"
TASKS = [f"{i:02d}" for i in range(1, 23)]

# The paper reports one measure per question (2026-10-18/19): the size of the diff, the
# complexity of the code it leaves, and its maintainability. Holm's correction covers these only.
# The files beyond the developer's migration and src_files (the spread of the diff, which
# overlaps its size) were also considered and are reported among the SUPPLEMENTARY measures.
PRIMARY = ["churn", "d_cc", "d_mi_mean"]
# everything else measure computes, for the replication package: exploratory, not corrected
SUPPLEMENTARY = ["la", "ld", "src_files", "src_dirs", "entropy", "src_hunks", "src_functions", "ast_actions",
                 "la_all", "ld_all", "dep_files", "dep_lines", "other_files",
                 "d_cognitive", "d_sloc", "d_halstead_volume", *[f"d_{k}" for k in q.DEFENSIVE],
                 "pylint_added", "pylint_removed", "pylint_net",
                 "deprecation_sites", "deprecation_messages",
                 "files_changed", "lock_files", "files_not_in_dev", "added_not_in_dev", "deleted_not_in_dev",
                 "test_files_not_in_dev", *[f"extra_{k}" for k in q.EXTRA_KINDS],
                 "file_precision", "file_recall", "file_jaccard"]


def hunks(args) -> None:
    counts = q.write_dev_hunks(args.task or TASKS)
    print(f"{q.DEV_HUNKS}: {counts['migration']} migration, {counts['unrelated']} unrelated, "
          f"{counts['review']} to decide by hand")


def versions() -> dict:
    from importlib.metadata import version
    return ({p: version(p) for p in ("radon", "complexipy", "pylint", "astroid", "scipy")}
            | {"python": sys.version.split()[0]})


def measure(args) -> None:
    cache = q.Cache(CACHE)
    correct = q.correct_runs()
    rows, left_out, dev_sets = [], [], {}
    tasks = args.task or TASKS
    for task in tasks:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            applied = q.developer_tree(task, tmp / "dev")
            m = q.patch_measures(q.INPUT / task / "client", tmp / "dev", cache, tmp / "w")
        dev_sets[task] = q.file_sets(m.pop("_files"))
        rows.append({"model": "developer", "run": task, "task": task, "hunks_applied": len(applied), **m})
        print(f"{task} developer: {m['la']}+/{m['ld']}- in {m['src_files']} source files", flush=True)
    for model in q.MODELS:
        for run in correct[model]:
            task = run.split("__")[0]
            if task not in tasks:
                continue
            with tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp)
                out = q.agent_tree(model, run, tmp / "agent")
                m = q.patch_measures(q.INPUT / task / "client", tmp / "agent", cache, tmp / "w")
            left_out += [{"model": model, "run": run, "path": p, "why": w} for p, w in out]
            m.update(q.against(q.file_sets(m.pop("_files")), dev_sets[task], task))
            rows.append({"model": model, "run": run, "task": task, **m})
            print(f"{model} {run}: {m['la']}+/{m['ld']}- in {m['src_files']} source files", flush=True)
    cache.lint(args.jobs)
    for r in rows:
        q.lint_delta(r, cache)
    for r in rows:                            # the developer against itself: the reference values
        if r["model"] == "developer":
            r.update(q.against(dev_sets[r["task"]], dev_sets[r["task"]], r["task"]))
            r.update(q.dev_reach(r["task"], dev_sets[r["task"]]))
    cache.save()
    merge_deprecations(rows)
    q.QUALITY.mkdir(parents=True, exist_ok=True)
    head = list(dict.fromkeys(k for r in rows for k in r))
    with PATCHES.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, head)
        w.writeheader()
        w.writerows(rows)
    with LEFT_OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, ["model", "run", "path", "why"])
        w.writeheader()
        w.writerows(left_out)
    (q.QUALITY / "versions.json").write_text(json.dumps({**versions(), "correct_runs": "results/rq3/oracle"}, indent=2) + "\n")
    print(f"{PATCHES}: {len(rows)} patches; {LEFT_OUT}: {len(left_out)} files left out")


def gumtree(args) -> None:
    loop = ('n=0; for d in /w/*/; do [ -s "$d/actions.json" ] && continue; '
            '/opt/gumtree/bin/gumtree textdiff -f JSON "$d/before.py" "$d/after.py" > "$d/actions.json" '
            '|| echo "failed: $d"; n=$((n+1)); done; echo "$n pairs diffed"')
    subprocess.run(["docker", "run", "--rm", "-u", f"{os.getuid()}:{os.getgid()}", "-v", f"{q.GUMTREE}:/w",
                    "--entrypoint", "sh", q.GUMTREE_IMAGE, "-c", loop], check=True)


def patch_regions(model: str, run: str, task: str) -> list:
    """The hunks of a patch, as the lines they touch on either side (q.hunk_regions)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        if model == "developer":
            q.developer_tree(task, tmp / "tree")
        else:
            q.agent_tree(model, run, tmp / "tree")
        return q.hunk_regions(q.INPUT / task / "client", tmp / "tree", tmp)


def merge_deprecations(rows: list) -> None:
    """deprecations.csv into the patches' rows: the deprecation sites and messages the patch adds
    (q.added_warnings, against the client before it), and those raised from anywhere in the
    client's code (_all)."""
    if not q.DEPRECATIONS.is_file():
        return
    with q.DEPRECATIONS.open(encoding="utf-8", newline="") as fh:
        dep = {(r["model"], r["run"]): r for r in csv.DictReader(fh)}
    sites = {k: [tuple(s) for s in json.loads(r["warnings"])] for k, r in dep.items()}
    for r in rows:
        d = dep.get((r["model"], r["run"]))
        r["warnings_status"] = d["status"] if d else ""
        if not d or ("before", r["task"]) not in dep:
            for k in ("deprecation_sites", "deprecation_messages", "deprecation_sites_all", "deprecation_messages_all"):
                r[k] = ""
            continue
        added = q.added_warnings(sites[("before", r["task"])], sites[(r["model"], r["run"])],
                                 patch_regions(r["model"], r["run"], r["task"]))
        r["deprecation_sites"] = len(added)
        r["deprecation_messages"] = len({(c, m) for c, _, _, m in added})
        r["deprecation_sites_all"] = d["deprecation_sites"]
        r["deprecation_messages_all"] = d["deprecation_messages"]


def merge(args) -> None:
    """deprecations.csv into patches.csv again, without measuring."""
    with PATCHES.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    merge_deprecations(rows)
    write_rows(PATCHES, rows)
    print(f"{PATCHES}: {len(rows)} patches")


def deprecations(args) -> None:
    """Run each patch of patches.csv (measure first) with every deprecation warning shown (on the
    host: the sandboxes need Docker). A rerun skips the patches already in the file."""
    from concurrent.futures import ThreadPoolExecutor
    done = {}
    if q.DEPRECATIONS.is_file():
        with q.DEPRECATIONS.open(encoding="utf-8", newline="") as fh:
            done = {(r["model"], r["run"]): r for r in csv.DictReader(fh)}
    tasks = args.task or TASKS
    with PATCHES.open(encoding="utf-8", newline="") as fh:     # the patches measure took (the correct runs)
        jobs = [(r["model"], r["run"], r["task"]) for r in csv.DictReader(fh) if r["task"] in tasks]
    jobs += [("before", task, task) for task in sorted({j[2] for j in jobs})]
    jobs = [j for j in jobs if (j[0], j[1]) not in done]

    def one(job):
        model, run, task = job
        r = q.run_with_warnings(model, run, task, JUDGE_WORK / "quality_trees" / model / run)
        print(f"{model} {run}: {r['status']}, {r['deprecation_sites']} deprecation sites "
              f"({r['commands_failed']} of {r['commands']} commands failed)", flush=True)
        return r

    with ThreadPoolExecutor(args.jobs) as ex:
        for r in ex.map(one, jobs):
            done[(r["model"], r["run"])] = r
            with q.DEPRECATIONS.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, q.DEP_HEAD)
                w.writeheader()
                w.writerows(sorted(done.values(), key=lambda x: (x["model"] != "developer", x["model"], x["run"])))
    print(f"{q.DEPRECATIONS}: {len(done)} patches")


def rank_biserial(diffs: list) -> float:
    """Matched-pairs rank-biserial correlation (Kerby 2014) of the non-zero differences."""
    from scipy.stats import rankdata
    nz = [d for d in diffs if d != 0]
    if not nz:
        return 0.0
    ranks = rankdata([abs(d) for d in nz])
    pos = sum(r for r, d in zip(ranks, nz) if d > 0)
    neg = sum(r for r, d in zip(ranks, nz) if d < 0)
    return (pos - neg) / (pos + neg)


def value(r: dict, key: str) -> str:
    """A measure of a patch row; churn is la + ld (rows measured before it was a column)."""
    if key == "churn" and not r.get("churn"):
        return str(int(r["la"]) + int(r["ld"]))
    return r.get(key, "")


def compare(rows: list, dev: dict, models, keys, group: str, per_task_value=statistics.median) -> list:
    """Per measure, the runs of models against the developers' migrations, paired by task (a task's
    runs summarized by per_task_value)."""
    from scipy.stats import wilcoxon
    out = []
    runs = [r for r in rows if r["model"] in models]
    for key in keys:
        per_task, above = {}, [0, 0, 0]
        for r in runs:
            a, d = value(r, key), value(dev[r["task"]], key)
            if a == "" or d == "":
                continue
            a, d = float(a), float(d)
            per_task.setdefault(r["task"], []).append(a)
            above[0 if a > d else 1 if a == d else 2] += 1
        tasks = sorted(per_task)
        ag = [per_task_value(per_task[t]) for t in tasks]
        dv = [float(value(dev[t], key)) for t in tasks]
        diffs = [a - d for a, d in zip(ag, dv)]
        p = round(float(wilcoxon(ag, dv, zero_method="wilcox").pvalue), 4) if any(diffs) else ""
        out.append({"group": group, "measure": key, "tasks": len(tasks), "runs": sum(above),
                    "dev_median": round(statistics.median(dv), 4) if dv else "",
                    "agent_median": round(statistics.median(ag), 4) if ag else "",
                    "dev_total": round(sum(dv), 4), "agent_total": round(sum(ag), 4),
                    "runs_above": above[0], "runs_equal": above[1], "runs_below": above[2],
                    "tasks_above": sum(d > 0 for d in diffs), "tasks_equal": sum(d == 0 for d in diffs),
                    "tasks_below": sum(d < 0 for d in diffs), "wilcoxon_p": p,
                    "rank_biserial": round(rank_biserial(diffs), 4) if tasks else ""})
    return out


def holm(rows: list) -> None:
    """Holm's correction over the rows that were tested (p_holm), in place."""
    tested = sorted((r for r in rows if r["wilcoxon_p"] != ""), key=lambda r: r["wilcoxon_p"])
    running = 0.0
    for i, r in enumerate(tested):
        running = max(running, min(1.0, (len(tested) - i) * r["wilcoxon_p"]))
        r["p_holm"] = round(running, 4)
    for r in rows:
        r.setdefault("p_holm", "")


def write_rows(path: Path, rows: list) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def summary(args) -> None:
    with PATCHES.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    dev = {r["task"]: r for r in rows if r["model"] == "developer"}
    # the agent against the developers, both models' correct runs together
    primary = compare(rows, dev, q.MODELS, PRIMARY, "agent")
    holm(primary)
    supplementary = compare(rows, dev, q.MODELS, SUPPLEMENTARY, "agent")
    # each model, as the paper's table: a task's correct runs summarized by their minimum, median
    # and maximum, which shows runs that change much more or much less than the median one
    by_model = []
    for model in q.MODELS:
        tests = [{"group": r["group"], "per_task": name, **r}
                 for name, f in (("min", min), ("median", statistics.median), ("max", max))
                 for r in compare(rows, dev, (model,), PRIMARY, model, f)]
        holm(tests)
        by_model += tests
    write_rows(SUMMARY, primary)
    write_rows(SUMMARY_SUPP, supplementary)
    write_rows(SUMMARY_BY_MODEL, by_model)
    print(f"{SUMMARY}: {len(primary)} rows (Holm over {len(PRIMARY)} measures); "
          f"{SUMMARY_SUPP}: {len(supplementary)} rows (exploratory, not corrected); "
          f"{SUMMARY_BY_MODEL}: {len(by_model)} rows (Holm over each model's {len(by_model) // len(q.MODELS)})")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("hunks")
    h.add_argument("--task", action="append")
    m = sub.add_parser("measure")
    m.add_argument("--task", action="append")
    m.add_argument("--jobs", type=int, default=4)
    sub.add_parser("gumtree")
    d = sub.add_parser("deprecations")
    d.add_argument("--task", action="append")
    d.add_argument("--jobs", type=int, default=3)
    sub.add_parser("merge")
    sub.add_parser("summary")
    args = ap.parse_args()
    warnings.simplefilter("ignore", SyntaxWarning)         # the clients' invalid escapes, as ast parses them
    {"hunks": hunks, "measure": measure, "gumtree": gumtree, "deprecations": deprecations,
     "merge": merge, "summary": summary}[args.cmd](args)


if __name__ == "__main__":
    main()
