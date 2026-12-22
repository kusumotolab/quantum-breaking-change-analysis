"""Write a confirmed window into migration_benchmark/ (subject format 2: locks).

A window is written only when its lock replay reproduced
(rq3_work/replay/<SRC's last part>/replay.json): the harness found it, the manual
pass accepted it, and the shipped locks alone give 1 runs / 2 breaks / 3 resolved
again.

  subjects/<id>/before, after   the commits' trees (kept as they are when present)
  subjects/<id>/locks/          before_old.txt, before_new.txt, after_new.txt: what
                                each side ran on, name==version (uv pip freeze)
  subjects/<id>/subject.json    schema rq3-subject-2; run_command / mode / verdict /
                                kind / break are kept for the older readers
  subjects/<id>/RUN.md          the procedure, from the locks; nothing upgraded in place
  index.csv                     the row added or updated; three columns appended

Subjects are numbered 001, 002, ... in the order they are confirmed, and a number
is never reused; `name` (the window id, or the first benchmark's id) is what
finds a subject again.

usage: python migration_benchmark/mining/publish.py SRC NAME KIND NOTE
  SRC   the run under rq3_work (runs/<window>, pilot_v7/<subject>, narrow/<window>)
  NAME  the subject's name: the window id for a new subject
  KIND  stops working | results change
  NOTE  the manual pass's note (one paragraph)
"""
import csv
import json
import shlex
import shutil
import sys
from datetime import date
from pathlib import Path

from packaging.version import Version

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare  # noqa: E402
import harness  # noqa: E402
import trees  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT.parent / "rq3_work"
BENCH = ROOT / "migration_benchmark"
SIDES = (("before_old", "A_before_old", "before_sha"), ("before_new", "B_before_new", "before_sha"),
         ("after_new", "C_after_new", "after_sha"))
OLD_COLS = ["id", "name", "repo", "url", "library", "from_version", "to_version", "before_sha", "after_sha", "python", "kind",
            "run", "break", "after_result", "extra_packages", "system_packages", "build_steps"]
NEW_COLS = ["python_new", "locks", "verified"]
OWN_INDEX = {"torch": "https://download.pytorch.org/whl/torch_stable.html",
             "torchvision": "https://download.pytorch.org/whl/torch_stable.html",
             "torchaudio": "https://download.pytorch.org/whl/torch_stable.html",
             "jaxlib": "https://storage.googleapis.com/jax-releases/jax_releases.html"}


def command(e):
    """The entry as a shell line. Paths are quoted (qvtsim's notebook is
    `QV fitter example.ipynb`). The test suite runs whole, without the
    harness's -x: its first failure can be another library's (piQture's was
    numpy's), and the reader should see the library's own."""
    q = shlex.quote
    if e["mode"] == "notebook":
        return f"python /tools/nb2py.py {q('/w/' + e['path'])} /tmp/nb.py && python /tmp/nb.py"
    if e["mode"] == "script":
        return f"python -m {e['as_module']}" if e.get("as_module") else f"python {q('/w/' + e['path'])}"
    if e["mode"] == "import":
        return f'python -c "import {e["module"]}"'
    return " ".join(["python -m pytest -q -p no:cacheprovider"] + [q(a) for a in e.get("args", [])])


def lock_lines(side_dir):
    return [l for l in (side_dir / "freeze.txt").read_text().splitlines()
            if l.strip() and not l.startswith("#") and "file:///w" not in l]


def links(lock):
    out = ["--find-links /tools/wheelhouse"]
    for l in lock:
        name = l.split("==")[0].lower()
        if name in OWN_INDEX and (name != "jaxlib" or Version(l.split("==")[1]) < Version("0.4.18")):
            out.append("--find-links " + OWN_INDEX[name])
    return sorted(set(out), key=out.index)


def project_step(job, env):
    if not job.get("install_project"):
        return None
    pdir = "/w/" + job.get("project_dir", "")
    notes = " ".join(env.get("notes", []))
    if "using PYTHONPATH" in notes:
        return None
    pre = "SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 " if "installed as 0.0.0" in notes else ""
    flag = "" if "non-editable" in notes else "-e "
    return f"{pre}uv pip install --no-deps {flag}{pdir.rstrip('/')}"


def main():
    src, name, kind, note = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    sid = subject_no(name)
    d = WORK / src
    rep = json.loads((WORK / "replay" / d.name / "replay.json").read_text())
    if not rep.get("reproduced") or rep.get("dir") not in (None, str(src)):
        raise SystemExit(f"{src}: no reproduced lock replay of this run")
    s = json.loads((d / "window.json").read_text())
    w = s["window"]
    full = {k: json.loads((d / n / "result.json").read_text()) for k, n, _ in SIDES if (d / n / "result.json").exists()}
    cand = [p for p in s["per_entry"] if p["verdict"] in ("breaks", "silent")
            and (p["verdict"] == "silent" or p.get("where", "").split(":")[0] in ("client", "target"))
            and rep["entries"].get(p["id"], {}).get("reproduced")
            # a break the developer's after does not resolve is no part of the task
            and (p["verdict"] == "silent" or p.get("after") == "runs")]
    if not cand:
        raise SystemExit(f"{src}: no reproduced candidate entry")
    out = BENCH / "subjects" / sid
    out.mkdir(parents=True, exist_ok=True)
    old = json.loads((out / "subject.json").read_text()) if (out / "subject.json").exists() else {}
    if old.get("manual_fix"):
        # corrected by hand after a check the harness does not make; regenerating
        # from the run would put the harness's reading back
        raise SystemExit(f"{sid}: manual_fix set ({old['manual_fix']}); edit it by hand")
    for tree, sha_key in (("before", "before_sha"), ("after", "after_sha")):
        if (out / tree).exists():
            if old.get(sha_key) and old[sha_key] != w[sha_key]:
                raise SystemExit(f"{sid}/{tree} holds {old[sha_key][:12]}, the run used {w[sha_key][:12]}")
            continue
        shutil.copytree(trees.materialise(w["repo"], w[sha_key]), out / tree, symlinks=True)
    (out / "locks").mkdir(exist_ok=True)
    locks, pys, steps = {}, {}, {}
    for side, n, _ in SIDES:
        if n not in [x[1] for x in SIDES] or not (d / n / "freeze.txt").exists():
            continue
        r = json.loads((d / n / "result.json").read_text())
        locks[side] = lock_lines(d / n)
        (out / "locks" / f"{side}.txt").write_text("\n".join(locks[side]) + "\n")
        pys[side] = ".".join(r["env"]["python"].split(".")[:2])
        steps[side] = {"date": r["job"]["date"], "project": project_step(r["job"], r["env"]),
                       "pythonpath": ":".join(["/w"] + ["/w/" + p for p in r["job"].get("pythonpath", [])]),
                       "env": {k: r["env"].get(k) for k in ("partial", "fetched", "overridden", "notes") if r["env"].get(k)}}
    ents_a = {e["id"]: e for e in full["before_old"]["job"]["entries"]}
    ents_c = {e["id"]: e for e in full.get("after_new", {}).get("job", {}).get("entries", [])}
    entries = []
    for p in cand:
        e, ec = ents_a[p["id"]], ents_c.get(p["id"])
        rec = {"mode": e["mode"], "path": e.get("path"), "cwd": e.get("cwd", ""), "command": command(e),
               "before_old": "runs (exit 0)",
               "before_new": (f"fails: {p.get('exception')}" if p["verdict"] == "breaks"
                              else f"runs, output differs: {p.get('first_diff')}"),
               "after_new": {"runs": "runs (exit 0)", "restores_old": "runs, prints what before_old printed",
                             "keeps_new": "runs, prints what before_new printed"}.get(p.get("after"), p.get("after"))}
        if ec and ec.get("path") != e.get("path"):
            rec["after_path"], rec["after_cwd"], rec["after_command"] = ec.get("path"), ec.get("cwd", ""), command(ec)
        entries.append(rec)
    first = entries[0]
    tot, code = __import__("review").diffstat(w["repo"], w["before_sha"], w["after_sha"])
    subject = {
        "no": sid, "schema": "rq3-subject-2", "id": sid, "name": name, "repo": w["repo"], "project": w["project"],
        "dist": w["dist"], "to_dist": w.get("to_dist") or w["dist"],
        "from": s["old_version"], "to": s["new_version"],
        "declared": {"before": w["old_spec"], "after": w["new_spec"],
                     # the file each spec was read from in its commit (harness.tree_spec)
                     "file": ((s.get("declared") or {}).get("before") or [None] * 3)[2] or w.get("spec_path"),
                     "after_file": ((s.get("declared") or {}).get("after") or [None] * 3)[2] or w.get("spec_path")},
        "before_sha": w["before_sha"], "after_sha": w["after_sha"],
        "before_date": w["before_date"], "after_date": w["after_date"],
        "after_is_bump": src.parts[0] == "narrow",
        "python": pys.get("before_old"), "python_new": pys.get("before_new"),
        "image": "rq3v3-py:<python> (tools/Dockerfile)",
        "kind": kind, "verdict": "task_silent" if kind == "results change" else "task",
        "entries": entries,
        "run_command": first["command"], "mode": first["mode"],
        "break": first["before_new"].replace("fails: ", "", 1),
        "change": f"{tot[0]} files +{tot[1]}/-{tot[2]}; code {code[0]} files +{code[1]}/-{code[2]}",
        "sides": steps,
        "verified": {"harness": str(src), "lock_replay": "reproduced", "date": str(date.today())},
        "review": note,
    }
    if old.get("note_v1") or old.get("note"):
        subject["note_v1"] = old.get("note_v1") or old["note"]   # the first benchmark's note
    (out / "subject.json").write_text(json.dumps(subject, ensure_ascii=False, indent=1) + "\n")
    (out / "RUN.md").write_text(run_md(subject, locks))
    update_index(subject)
    print(f"wrote {out.relative_to(ROOT)}: {len(entries)} entries, locks {sorted(locks)}")


def run_md(sj, locks):
    L = [f"# {sj['no']} {sj['repo']}", "", f"{sj['project']} {sj['from']} -> {sj['to']}"
         f" (declared `{sj['declared']['before']}` -> `{sj['declared']['after']}`)", "",
         f"before: `{sj['before_sha']}`", f"after : `{sj['after_sha']}`"
         + (" (the commit that upgraded the version itself)" if sj["after_is_bump"] else ""), "",
         "## Task", "",
         f"`before/` runs with {sj['dist']}=={sj['from']}"
         + (f", and its results change with {sj['to']}." if sj["kind"] == "results change"
            else f" and breaks with {sj['to']}."),
         "Repair it so that it runs as before with the new version. `after/` is the developers' own answer.", "",
         "## Environments", "",
         "Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.",
         "The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).", ""]
    titles = {"before_old": ("① before/ @ old version", "before"), "before_new": ("② before/ @ new version", "before"),
              "after_new": ("③ after/ @ new version", "after")}
    for side, (title, tree) in titles.items():
        if side not in locks:
            continue
        st = sj["sides"][side]
        py = sj["python"] if side == "before_old" else sj["python_new"]
        L += [f"## {title}", "", "```",
              f'docker run --rm -it -v "$PWD/{tree}":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:{py} bash',
              "cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH",
              f"uv pip install --no-deps --exclude-newer {st['date']} -r /locks/{side}.txt " + " ".join(links(locks[side]))]
        if st["project"]:
            L.append(st["project"])
        L.append(f"export PYTHONPATH={st['pythonpath']} MPLBACKEND=Agg PYTHONHASHSEED=0")
        for e in sj["entries"]:
            cwd = e.get("after_cwd", e["cwd"]) if side == "after_new" else e["cwd"]
            cmd = e.get("after_command", e["command"]) if side == "after_new" else e["command"]
            L.append(f"cd {shlex.quote(('/w/' + cwd).rstrip('/'))} && {cmd}")
        L += ["```", ""]
        L += [f"- `{e['path'] or 'pytest'}`: {e[side]}" for e in sj["entries"]] + [""]
    if sj.get("review"):
        L += ["## Review notes", "", sj["review"], ""]
    return "\n".join(L)


def subject_no(name):
    """The number of the subject called `name`, or the next free one."""
    nums = []
    for d in (BENCH / "subjects").iterdir():
        if d.name.isdigit():
            nums.append(int(d.name))
            sj = json.loads((d / "subject.json").read_text())
            if sj.get("name") == name:
                return d.name
    return f"{max(nums, default=0) + 1:03d}"


def update_index(sj):
    path = BENCH / "index.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    cols = OLD_COLS + [c for c in NEW_COLS]
    row = next((r for r in rows if r["id"] == sj["id"]), None)
    if row is None:
        row = {c: "" for c in cols}
        rows.append(row)
        row.update({"after_result": "runs", "extra_packages": "", "system_packages": "", "build_steps": ""})
    row.update({"id": sj["id"], "name": sj["name"], "url": f"https://github.com/{sj['repo']}", "repo": sj["repo"], "library": sj["project"], "from_version": sj["from"],
                "to_version": sj["to"], "before_sha": sj["before_sha"], "after_sha": sj["after_sha"],
                "python": sj["python"], "kind": sj["kind"], "run": sj["run_command"], "break": sj["break"],
                "python_new": sj["python_new"], "locks": "locks/", "verified": f"lock replay {sj['verified']['date']}"})
    with path.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols)
        wr.writeheader()
        for r in rows:
            wr.writerow({c: r.get(c, "") for c in cols})


if __name__ == "__main__":
    main()
