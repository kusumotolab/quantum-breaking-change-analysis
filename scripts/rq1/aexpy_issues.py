#!/usr/bin/env python3
"""Run AexPy on release pairs and emit rows in bc_issues.csv format.

AexPy imports the target package to enumerate its API, so each version must be
installed first. This script builds a throwaway virtualenv per version,
installs AexPy plus the target release into it, extracts the API description,
diffs the two, and rewrites the result into the same schema the project's own
detector produces:

    project,pair_no,pre_release,post_release,file,git_status,bc_type,
    zhang_index,aexpy_kind,rank,message

aexpy_kind and rank are AexPy's own labels, carried through so the ground
truth can be defined from the CSV alone. rank is AexPy's BreakingRank:
0 Compatible, 30 Low, 60 Medium, 100 High. AexPy caps private members and
aliases pointing outside the package at Low, so "rank >= 60" is its own
judgement of what breaks the public API, and reproduces by construction the
filtering that would otherwise have to be reimplemented downstream.
--min-rank only sets the floor written out (default 1, i.e. everything that
is not Compatible); filter further when consuming the CSV.

Sampling is what runs by default, with the settings behind the reported
comparison:

    ./scripts/rq1/aexpy_issues.py                       # --sample 50 --seed 42
    ./scripts/rq1/aexpy_issues.py --sample 15 --seed 7

Pairs are drawn one per project first, then at random, and the script keeps
going until --sample of them succeed. A pair outside the PYPI map, or whose
wheel will not install, is skipped and the next candidate tried.

Naming a pair switches to single-pair mode:

    ./scripts/rq1/aexpy_issues.py --project dwave-cloud-client --pair-no 11
    ./scripts/rq1/aexpy_issues.py --index 0
    ./scripts/rq1/aexpy_issues.py --list

Old releases usually have no wheel for a current Python, so picking a pair by
hand often ends in "No matching distribution found". --list shows what is
there; sampling avoids the problem by moving on to the next candidate.

Notes:
  * git_status is left empty: AexPy works from the PyPI wheel and has no
    notion of a git diff status.
  * File paths come from the wheel, so a project using a src/ layout will
    report braket/... where the repository has src/braket/... .
  * Prefer `module` over `file` when locating a change. AexPy fills `file`
    from inspect.getsourcefile(), which returns the *decorator's* module for a
    wrapped function: 143 of Qiskit 2.0's entries point at
    qiskit/utils/deprecation.py rather than the class they belong to, and
    Cython modules point at a .so. `module` comes from the entity's namespace
    and is not affected.
  * `line` is 0 when the entry is the module itself rather than a definition
    inside it, which is how AexPy reports RemoveAlias and RemoveModule: the
    location is then the namespace that lost the name, not the file whose
    source changed. Those two are unrelated whenever a re-export chain is
    involved, so a location-based comparison only makes sense for line > 0.
"""

import argparse
import csv
import json
import random
import re
import shutil
import subprocess
import sys
import venv
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------- config

# project name in pairs.csv -> PyPI distribution name.
# Restricted to projects confirmed to work with AexPy on Python 3.12.
# Excluded: Cirq (meta-package, misaligns with our bc_detector scope),
#   pyqrack (requires GPU/OpenCL), simulaqron (dependency build failures),
#   qbraid (0 entries), mqt-qmap/ddsim/qiskit-aer (C++ build failures),
#   tequila (old versions not on PyPI).
PYPI = {
    "Braket": "amazon-braket-sdk",
    "PennyLane": "pennylane",
    "Qiskit": "qiskit",
    "dimod": "dimod",
    "dwave-system": "dwave-system",
    "dwave-cloud-client": "dwave-cloud-client",
    "dwave-graphs": "dwave-networkx",
    "mitiq": "mitiq",
    "openfermion": "openfermion",
    "qutip": "qutip",
}

# AexPy change kind -> (bc_type used by this project, Zhang et al. Table II index)
# Every kind AexPy emitted over the compared pairs is listed, including the ones
# this tool has no detection rule for, so that both sides of the comparison spell
# a category the same way. slug() remains only as the fallback for a kind neither
# taxonomy has named yet.
KIND_MAP = {
    "RemoveClass": ("class_removal", 1),
    "RemoveFunction": ("method_removal", 3),
    "RemoveMethod": ("method_removal", 3),
    "RemoveAttribute": ("field_removal", 13),
    "RemoveInstanceAttribute": ("field_removal", 13),
    "AddRequiredParameter": ("required_param_addition", 5),
    "RemoveRequiredParameter": ("required_param_removal", 6),
    "MoveParameter": ("param_reordering", 7),
    "AddOptionalParameter": ("optional_param_addition", 8),
    "RemoveOptionalParameter": ("optional_param_removal", 9),
    "AddParameterDefault": ("default_value_addition", 10),
    "RemoveParameterDefault": ("default_value_removal", 11),
    "ChangeParameterDefault": ("default_value_change", 12),
    # No Zhang et al. index: these come from AexPy's taxonomy alone.
    "RemoveAlias": ("alias_removal", ""),
    "RemoveExternalAlias": ("external_alias_removal", ""),
    "RemoveBaseClass": ("base_class_removal", ""),
    "ChangeAttributeType": ("attribute_type_change", ""),
    "RemoveVarPositional": ("var_positional_removal", ""),
    "RemoveVarKeyword": ("var_keyword_removal", ""),
    # Out of this tool's scope, but kept named so the comparison can say so.
    "RemoveModule": ("module_removal", ""),
    "ChangeReturnType": ("return_type_change", ""),
    "ChangeParameterType": ("param_type_change", ""),
    "DeimplementAbstractBaseClass": ("abstract_base_class_deimplementation", ""),
}

OUT_COLS = ["project", "pair_no", "pre_release", "post_release", "file",
            "git_status", "bc_type", "zhang_index", "aexpy_kind", "rank",
            "module", "line", "message"]

# The pairs a run covered. results/rq1/aexpy_issues.csv cannot stand in for this:
# a pair AexPy found nothing in contributes no rows, so 19 of the 50 pairs
# behind the reported comparison leave no trace there. Without the list the
# denominator of the comparison ("50 processed, 23 with changes") cannot be
# checked, and --pairs-from has nothing to replay.
PAIR_COLS = ["project", "pair_no", "pre_release", "post_release",
             "pypi", "pre_version", "post_version", "status", "n_rows", "note"]

# AexPy BreakingRank values (aexpy/models/difference.py). Kept here so the CSV
# can be filtered without re-running AexPy: the rank is what separates a public
# API break from a private-member or external-alias change, because AexPy caps
# both at Low ("if fa.private: rank = min(rank, Low)").
BREAKING_RANK = {"Compatible": 0, "Low": 30, "Medium": 60, "High": 100}
# the AexPy the reported comparison ran with
AEXPY = "aexpy==0.4.3"

ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------- helpers

def version_of(tag):
    """v1.2.3 / vm6502q.v1.2.3 -> 1.2.3"""
    return re.sub(r"^[A-Za-z.\-_]*v?\.?", "", tag.strip())


def slug(kind):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", kind).lower()


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, encoding="utf-8",
                          errors="replace", **kw)


def driver_venv(workdir, timeout):
    """A small persistent venv holding only AexPy, used for the diff step."""
    env_dir = Path(workdir) / "venv-aexpy"
    aex = env_dir / "bin" / "aexpy"
    if aex.exists():
        return aex
    print("  preparing AexPy ...", flush=True)
    venv.create(env_dir, with_pip=True, clear=False)
    py = env_dir / "bin" / "python"
    r = run([str(py), "-m", "pip", "install", "-q", "--upgrade", "pip", AEXPY],
            timeout=timeout)
    if r.returncode != 0 or not aex.exists():
        sys.exit(f"error: could not install aexpy: {r.stderr.strip()[-300:]}")
    return aex


def extract(pkg, version, out_json, workdir, keep, timeout):
    """Build a venv with pkg==version installed, then run `aexpy extract`.

    Returns True on success, False on any failure (no wheel, import error,
    timeout, etc.).
    """
    if out_json.exists():
        print(f"    {version:<12}cached", flush=True)
        return True

    env_dir = Path(workdir) / f"venv-{pkg}-{version}".replace("/", "_")
    try:
        if not (env_dir / "bin" / "python").exists():
            print(f"    {version:<12}creating venv ...", flush=True)
            venv.create(env_dir, with_pip=True, clear=True)
        py, aex = env_dir / "bin" / "python", env_dir / "bin" / "aexpy"

        r = run([str(py), "-m", "pip", "install", "-q", "--upgrade", "pip",
                 AEXPY], timeout=timeout)
        if r.returncode != 0:
            print(f"    {version:<12}NG  installing aexpy: "
                  f"{r.stderr.strip()[-160:]}", flush=True)
            return False

        print(f"    {version:<12}installing {pkg}=={version} ...", flush=True)
        r = run([str(py), "-m", "pip", "install", "-q", f"{pkg}=={version}"],
                timeout=timeout)
        if r.returncode != 0:
            print(f"    {version:<12}NG  {r.stderr.strip()[-200:]}", flush=True)
            return False

        out_json.parent.mkdir(parents=True, exist_ok=True)
        r = run([str(aex), "extract", "-", str(out_json), "-r", "--no-temp"],
                input=f"{pkg}@{version}", timeout=timeout)
        if r.returncode != 0 or not out_json.exists():
            print(f"    {version:<12}NG  extract: "
                  f"{(r.stderr or r.stdout).strip()[-200:]}", flush=True)
            return False

        d = json.loads(out_json.read_text(encoding="utf-8"))
        n_cls, n_fn = len(d.get("classes", {})), len(d.get("functions", {}))
        if n_cls + n_fn == 0:
            out_json.unlink(missing_ok=True)
            print(f"    {version:<12}NG  extracted 0 classes/functions "
                  f"(import failed)", flush=True)
            return False

        print(f"    {version:<12}OK  {n_cls} classes, {n_fn} functions",
              flush=True)
        return True
    except subprocess.TimeoutExpired:
        print(f"    {version:<12}NG  timeout", flush=True)
        return False
    finally:
        if not keep:
            shutil.rmtree(env_dir, ignore_errors=True)


def diff_pair(pair, aex, api_dir, diff_dir, min_rank, timeout):
    """Run aexpy diff for one pair. Returns rows list or None on failure."""
    pkg = PYPI.get(pair["project"])
    if not pkg:
        return None

    pre_v = version_of(pair["pre_release"])
    post_v = version_of(pair["post_release"])
    changes = diff_dir / f"{pair['project']}_{pair['pair_no']}.json"

    if not changes.exists():
        r = run([str(aex), "diff",
                 str(api_dir / f"{pkg}@{pre_v}.json"),
                 str(api_dir / f"{pkg}@{post_v}.json"),
                 str(changes)],
                timeout=timeout)
        if r.returncode != 0 or not changes.exists():
            print(f"    NG  diff: {(r.stderr or r.stdout).strip()[-200:]}",
                  flush=True)
            return None

    rows, kinds, unmapped = to_rows(changes, pair, min_rank)
    print(f"    OK  {len(rows)} rows (rank >= {min_rank})", flush=True)
    if unmapped:
        print(f"    {sum(unmapped.values())} row(s) use an AexPy-only kind.",
              flush=True)
    return rows


def to_rows(changes_path, pair, min_rank):
    """Convert an AexPy diff into bc_issues-shaped rows."""
    d = json.loads(Path(changes_path).read_text(encoding="utf-8"))
    rows, kinds, unmapped = [], Counter(), Counter()

    for e in d.get("entries", {}).values():
        if e.get("rank", 0) < min_rank:
            continue
        kind = e.get("kind", "")
        kinds[kind] += 1

        bc_type, zhang = KIND_MAP.get(kind, (slug(kind), ""))
        if kind not in KIND_MAP:
            unmapped[kind] += 1

        loc = {}
        for side in ("old", "new"):
            o = e.get(side)
            if isinstance(o, dict) and o.get("location"):
                loc = o["location"]
                break

        rows.append({
            "project": pair["project"],
            "pair_no": pair["pair_no"],
            "pre_release": pair["pre_release"],
            "post_release": pair["post_release"],
            "file": loc.get("file", ""),
            "git_status": "",
            "bc_type": bc_type,
            "zhang_index": zhang,
            "aexpy_kind": kind,
            "rank": e.get("rank", 0),
            "module": loc.get("module", ""),
            "line": loc.get("line", 0),
            "message": e.get("message", ""),
        })
    rows.sort(key=lambda r: (r["file"], r["bc_type"], r["message"]))
    return rows, kinds, unmapped


def write_pairs(records, out_path):
    """Record every pair a run touched, successful or not."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=PAIR_COLS, lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(records)


def write_csv(rows, out_path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=OUT_COLS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    except PermissionError:
        sys.exit(f"error: cannot write {out_path} (permission denied)")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs-file",
                    default=str(ROOT / "data" / "rq1" / "pairs.csv"))
    # single-pair selectors
    ap.add_argument("--project")
    ap.add_argument("--pair-no")
    ap.add_argument("--index", type=int, default=None,
                    help="row index in the pairs file (single-pair mode)")
    # sampling mode
    ap.add_argument("--sample", type=int, default=50, metavar="N",
                    help="sample until N pairs succeed (default 50; the run "
                         "the reported comparison uses)")
    ap.add_argument("--seed", type=int, default=42,
                    help="random seed for reproducible sampling (default 42)")
    ap.add_argument("--pairs-from", metavar="CSV", default=None,
                    help="replay the pairs listed in a --pairs-out file "
                         "instead of sampling")
    ap.add_argument("--pairs-out",
                    default=str(ROOT / "results" / "rq1" / "aexpy_pairs.csv"),
                    help="where to record the pairs this run covered")
    # common options
    ap.add_argument("--out",
                    default=str(ROOT / "results" / "rq1" / "aexpy_issues.csv"))
    ap.add_argument("--work", default=str(ROOT / "aexpy_work"))
    ap.add_argument("--min-rank", type=int, default=1)
    ap.add_argument("--keep-venvs", action="store_true")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if not Path(args.pairs_file).exists():
        sys.exit(f"error: not found: {args.pairs_file}")
    with open(args.pairs_file, newline="", encoding="utf-8") as f:
        all_pairs = list(csv.DictReader(f))

    if args.list:
        for i, p in enumerate(all_pairs):
            pkg = PYPI.get(p["project"], "?")
            print(f"  [{i:>3}] {p['project']:<20}pair {p['pair_no']:>3}  "
                  f"{pkg:<20}{version_of(p['pre_release'])} -> "
                  f"{version_of(p['post_release'])}")
        return

    work = Path(args.work)
    api_dir = work / "api"
    diff_dir = work / "diff"
    diff_dir.mkdir(parents=True, exist_ok=True)
    aex = driver_venv(work, args.timeout)

    # ---- sampling mode --------------------------------------------------
    # Sampling is the default. Naming a pair switches to single-pair mode,
    # which is otherwise easy to enter by accident: with no arguments the old
    # default was row 0 of the pairs file, an amazon-braket-sdk 0.1.2 release
    # PyPI has no wheel for on any current Python, so the run always failed.
    single = (args.project is not None or args.pair_no is not None
              or args.index is not None)

    if args.pairs_from and not single:
        # Replay: the seed fixes the order candidates are tried in, but not
        # whether each one succeeds. extract() caches per version, so a pair
        # that got one side installed and failed on the other leaves that side
        # cached; a later run retries only the failing half and may get it,
        # which changes how many candidates are needed and therefore which 50
        # pairs the run ends on. Replaying a recorded list removes that.
        wanted = []
        with open(args.pairs_from, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("status") == "ok":
                    wanted.append((r["project"], r["pair_no"]))
        by_key = {(p["project"], p["pair_no"]): p for p in all_pairs}
        missing = [k for k in wanted if k not in by_key]
        if missing:
            sys.exit(f"error: {len(missing)} pair(s) in {args.pairs_from} are "
                     f"not in {args.pairs_file}: {missing[:3]}")
        print(f"Replaying {len(wanted)} pairs from {args.pairs_from}\n",
              flush=True)
        all_rows, attempts = [], []
        aex = driver_venv(work, args.timeout)
        for i, key in enumerate(wanted, 1):
            pair = by_key[key]
            pkg = PYPI.get(pair["project"])
            pre_v, post_v = (version_of(pair["pre_release"]),
                             version_of(pair["post_release"]))
            record = {"project": pair["project"], "pair_no": pair["pair_no"],
                      "pre_release": pair["pre_release"],
                      "post_release": pair["post_release"], "pypi": pkg or "",
                      "pre_version": pre_v, "post_version": post_v,
                      "status": "skipped", "n_rows": 0, "note": ""}
            attempts.append(record)
            print(f"[{i}/{len(wanted)}] {pair['project']} pair "
                  f"{pair['pair_no']} ({pkg} {pre_v} -> {post_v})", flush=True)
            if not pkg:
                record["note"] = "project not in the PyPI map"
                continue
            if not (extract(pkg, pre_v, api_dir / f"{pkg}@{pre_v}.json",
                            work, args.keep_venvs, args.timeout)
                    and extract(pkg, post_v, api_dir / f"{pkg}@{post_v}.json",
                                work, args.keep_venvs, args.timeout)):
                record["note"] = "extraction failed"
                continue
            rows = diff_pair(pair, aex, api_dir, diff_dir, args.min_rank,
                             args.timeout)
            if rows is None:
                record["note"] = "diff failed"
                continue
            record["status"] = "ok"
            record["n_rows"] = len(rows)
            all_rows.extend(rows)
        ok = sum(1 for r in attempts if r["status"] == "ok")
        print(f"\nReplayed {ok}/{len(wanted)} pairs.")
        if ok < len(wanted):
            print("Warning: some pairs could not be reproduced; the rows below "
                  "cover fewer pairs than the list.")
        all_rows.sort(key=lambda r: (r["project"], int(r["pair_no"]),
                                     r["file"], r["bc_type"], r["message"]))
        write_csv(all_rows, Path(args.out))
        write_pairs(attempts, Path(args.pairs_out))
        print(f"wrote {args.out} ({len(all_rows)} rows, {ok} pairs)")
        print(f"wrote {args.pairs_out} ({len(attempts)} pairs)")
        return

    if not single:
        target = args.sample
        rng = random.Random(args.seed)

        # Stratified two-phase sampling:
        # Phase 1 — for each project (in shuffled order), try random pairs
        #   from that project until one succeeds.  This gives every project
        #   a fair shot at contributing exactly one pair to the result.
        # Phase 2 — if more pairs are needed, draw randomly from all
        #   untried pairs across all projects.
        projects_pairs: dict = {}
        for p in all_pairs:
            if p["project"] in PYPI:
                projects_pairs.setdefault(p["project"], []).append(p)
        for v in projects_pairs.values():
            rng.shuffle(v)
        project_names = list(projects_pairs.keys())
        rng.shuffle(project_names)

        all_rows = []
        attempts: list = []      # one record per candidate, for --pairs-out
        done, tried = 0, 0
        tried_keys: set = set()  # (project, pair_no) already attempted

        def try_pair(pair):
            nonlocal done, tried
            key = (pair["project"], pair["pair_no"])
            if key in tried_keys:
                return False
            tried_keys.add(key)
            tried += 1
            pkg = PYPI[pair["project"]]
            pre_v = version_of(pair["pre_release"])
            post_v = version_of(pair["post_release"])
            label = (f"{pair['project']} pair {pair['pair_no']} "
                     f"({pkg} {pre_v} -> {post_v})")
            print(f"[{done+1}/{target}] trying {label} ...", flush=True)
            record = {"project": pair["project"], "pair_no": pair["pair_no"],
                      "pre_release": pair["pre_release"],
                      "post_release": pair["post_release"], "pypi": pkg,
                      "pre_version": pre_v, "post_version": post_v,
                      "status": "skipped", "n_rows": 0, "note": ""}
            attempts.append(record)
            print("  extract", flush=True)
            ok = extract(pkg, pre_v, api_dir / f"{pkg}@{pre_v}.json",
                         work, args.keep_venvs, args.timeout)
            if not ok:
                record["note"] = f"extraction failed for {pkg}=={pre_v}"
                print(f"  skip: extraction failed for {pkg}=={pre_v}\n",
                      flush=True)
                return False
            ok = extract(pkg, post_v, api_dir / f"{pkg}@{post_v}.json",
                         work, args.keep_venvs, args.timeout)
            if not ok:
                record["note"] = f"extraction failed for {pkg}=={post_v}"
                print(f"  skip: extraction failed for {pkg}=={post_v}\n",
                      flush=True)
                return False
            print("  diff", flush=True)
            rows = diff_pair(pair, aex, api_dir, diff_dir,
                             args.min_rank, args.timeout)
            if rows is None:
                record["note"] = "diff failed"
                print(f"  skip: diff failed\n", flush=True)
                return False
            record["status"] = "ok"
            record["n_rows"] = len(rows)
            all_rows.extend(rows)
            done += 1
            print(f"  done ({done}/{target}, {len(rows)} rows)\n", flush=True)
            return True

        print(f"Sampling mode: target={target} pairs, "
              f"projects={len(projects_pairs)}\n", flush=True)

        # Phase 1: one success per project (try all pairs of that project
        # in random order before moving on)
        print("-- Phase 1: one per project --", flush=True)
        for proj in project_names:
            if done >= target:
                break
            for pair in projects_pairs[proj]:
                if try_pair(pair):
                    break  # got one success from this project

        # Phase 2: fill remaining slots from all untried pairs, randomly
        if done < target:
            print(f"\n-- Phase 2: random fill ({target - done} remaining) --",
                  flush=True)
            phase2 = [p for proj in project_names
                      for p in projects_pairs[proj]
                      if (proj, p["pair_no"]) not in tried_keys]
            rng.shuffle(phase2)
            for pair in phase2:
                if done >= target:
                    break
                try_pair(pair)

        print(f"Completed {done}/{target} pairs after trying {tried} candidates.")
        if done < target:
            print(f"Warning: only {done} pairs succeeded "
                  f"(not enough PyPI wheels available).")

        # Same order as replay, so the two modes produce the same file for
        # the same set of pairs rather than differing by sampling sequence.
        all_rows.sort(key=lambda r: (r["project"], int(r["pair_no"]),
                                     r["file"], r["bc_type"], r["message"]))
        out = Path(args.out)
        write_csv(all_rows, out)
        write_pairs(attempts, Path(args.pairs_out))
        print(f"wrote {args.pairs_out} "
              f"({len(attempts)} candidates, {done} ok)")
        print(f"\nwrote {out} ({len(all_rows)} rows, {done} pairs)")
        return

    # ---- single-pair mode (original behaviour) --------------------------
    if args.project:
        cand = [p for p in all_pairs if p["project"] == args.project
                and (args.pair_no is None or p["pair_no"] == str(args.pair_no))]
        if not cand:
            sys.exit(f"error: no pair for {args.project}"
                     + (f" #{args.pair_no}" if args.pair_no else ""))
        pair = cand[0]
    else:
        idx = args.index if args.index is not None else 0
        if not 0 <= idx < len(all_pairs):
            sys.exit(f"error: --index out of range (0..{len(all_pairs)-1})")
        pair = all_pairs[idx]

    pkg = PYPI.get(pair["project"])
    if not pkg:
        sys.exit(f"error: no PyPI name mapped for {pair['project']}; "
                 f"add it to PYPI in this script")

    pre_v, post_v = version_of(pair["pre_release"]), version_of(pair["post_release"])
    print(f"{pair['project']} pair {pair['pair_no']}: "
          f"{pkg} {pre_v} -> {post_v}\n")

    print("  extract")
    ok = extract(pkg, pre_v, api_dir / f"{pkg}@{pre_v}.json",
                 work, args.keep_venvs, args.timeout)
    ok &= extract(pkg, post_v, api_dir / f"{pkg}@{post_v}.json",
                  work, args.keep_venvs, args.timeout)
    if not ok:
        sys.exit("\nextraction failed; try another pair "
                 "(old releases often have no wheel for a modern Python)")

    print("\n  diff")
    rows = diff_pair(pair, aex, api_dir, diff_dir, args.min_rank, args.timeout)
    if rows is None:
        sys.exit("diff failed")

    out = Path(args.out)
    write_csv(rows, out)

    _, kinds, unmapped = to_rows(diff_dir / f"{pair['project']}_{pair['pair_no']}.json",
                                 pair, args.min_rank)
    print("\n  kinds")
    for k, v in kinds.most_common():
        mark = "" if k in KIND_MAP else "   <- no bc_type counterpart"
        print(f"    {v:>4}  {k}{mark}")
    if unmapped:
        print(f"\n  {sum(unmapped.values())} row(s) use an AexPy-only kind.")
    changes = diff_dir / f"{pair['project']}_{pair['pair_no']}.json"
    print(f"\nwrote {out}")
    print(f"raw diff kept at {changes}")


if __name__ == "__main__":
    main()
