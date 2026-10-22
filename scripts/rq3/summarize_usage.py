#!/usr/bin/env python
"""The tokens, cost and time of every run, and per model their mean for a Stage-1 run, a
Stage-2 run, and one migration.

usage.csv is one row per run, Stage 1 and Stage 2, from each run's outputs/usage.json
(written when the run ends, pybd_eval/audit.py): model, tokens (input, output, cache read,
cache write), cost, the agent's time, API time, wall clock, turns. Run names repeat across
models; the `model` column tells them apart.

A migration is one task in one repetition: the Stage 1 of its library pair in that
repetition plus its own Stage 2 (pybd_eval/README.md, Running the experiment). Tasks on
the same pair (12 and 17) share one Stage 1, which is counted in full for each of them, so the
per-migration mean is what one task costs when it is migrated on its own; the
Stage-1 and Stage-2 rows are per run and count every run once.

Time is the agent's own (Claude Code's duration) and the API's; runs of several
models at once share the machine, so their times are longer than one model's alone.
Tokens are input, output, cache read, cache write and their sum, as Claude Code
reports them; cost is its estimate at list price, not the bill. A run that ended on
the infrastructure and was set aside (.failed/) is not counted.

Input:  results/rq3/runs/<model>/<run>/outputs/usage.json (--runs-base; the runs root
        ~/experiment-pybdupdater/runs holds the same files)
Output: results/rq3/usage.csv, the table on stdout, and results/rq3/usage_summary.csv

Usage:
    python scripts/rq3/summarize_usage.py
    python scripts/rq3/summarize_usage.py --runs-base ~/experiment-pybdupdater/runs --out -
"""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import RESULTS  # noqa: E402
from pybd_eval.archive import ARCHIVE  # noqa: E402

TOKENS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
FIELDS = ["run", "stage", "task_id", "stage1_key", "condition", "backend", "auth", "workspace_id",
          "model", "effort", "input_tokens", "output_tokens", "cache_read_input_tokens",
          "cache_creation_input_tokens", "cost_usd", "agent_duration_s", "api_duration_s",
          "wall_s", "turns", "is_error", "result_subtype", "started"]
REP = re.compile(r"__r(\d+)$")


def measures(u: dict) -> dict:
    t = u.get("tokens") or {}
    m = {k: t.get(k) or 0 for k in TOKENS}
    m["total_tokens"] = sum(m.values())
    m.update(agent_min=(u.get("agent_duration_s") or 0) / 60, api_min=(u.get("api_duration_s") or 0) / 60,
             cost_usd=u.get("cost_usd") or 0)
    return m


def add(a: dict, b: dict) -> dict:
    return {k: a[k] + b[k] for k in a}


def summary(rows: list) -> dict:
    return {"n": len(rows), **{k: mean(r[k] for r in rows) for k in rows[0]}} if rows else {"n": 0}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs-base", type=Path, default=ARCHIVE)
    ap.add_argument("--runs-out", default=str(RESULTS / "usage.csv"), help="'-' for none")
    ap.add_argument("--out", default=str(RESULTS / "usage_summary.csv"), help="'-' for none")
    args = ap.parse_args()
    args.runs_base = args.runs_base.expanduser()
    runs, s1, s2 = [], defaultdict(dict), defaultdict(list)   # model -> {(pair, rep): m}, model -> [(pair, rep, m)]
    for path in sorted(args.runs_base.glob("*/*/outputs/usage.json")):
        model_dir, run = path.parts[-4], path.parts[-3]
        if run.startswith("."):
            continue
        u = json.loads(path.read_text(encoding="utf-8"))
        runs.append({**{k: u.get(k) for k in FIELDS if k in u}, **(u.get("tokens") or {})})
        rep = int(REP.search(run).group(1)) if REP.search(run) else 1
        model = u.get("model") or model_dir
        if u.get("stage") == 1:
            s1[model][(u.get("stage1_key"), rep)] = measures(u)
        else:
            s2[model].append((u.get("stage1_key"), rep, measures(u)))
    table = []
    for model in sorted(set(s1) | set(s2)):
        both = [add(s1[model][(k, r)], m) for k, r, m in s2[model] if (k, r) in s1[model]]
        for what, rows in (("Stage 1 (per run)", list(s1[model].values())),
                           ("Stage 2 (per run)", [m for _, _, m in s2[model]]),
                           ("migration (Stage 1 + Stage 2)", both)):
            table.append({"model": model, "unit": what, **summary(rows)})
    if args.runs_out != "-":
        with open(args.runs_out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(runs)
        print(f"wrote {args.runs_out}: {len(runs)} run(s)")
    cols = ["n", "agent_min", "api_min", *TOKENS, "total_tokens", "cost_usd"]
    head = f"{'model':20s} {'unit':31s} {'n':>4s} {'agent min':>9s} {'API min':>8s} {'input':>8s} " \
           f"{'output':>8s} {'cache rd':>10s} {'cache wr':>9s} {'total':>10s} {'USD':>7s}"
    print(head)
    for r in table:
        if not r["n"]:
            print(f"{r['model']:20s} {r['unit']:31s} {0:4d}")
            continue
        print(f"{r['model']:20s} {r['unit']:31s} {r['n']:4d} {r['agent_min']:9.1f} {r['api_min']:8.1f} "
              f"{r['input_tokens']:8,.0f} {r['output_tokens']:8,.0f} {r['cache_read_input_tokens']:10,.0f} "
              f"{r['cache_creation_input_tokens']:9,.0f} {r['total_tokens']:10,.0f} {r['cost_usd']:7.2f}")
    print("means; a migration counts its pair's Stage 1 in full (12 and 17 share one)")
    if args.out != "-":
        with open(args.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["model", "unit", *cols], extrasaction="ignore")
            w.writeheader()
            w.writerows(table)
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
