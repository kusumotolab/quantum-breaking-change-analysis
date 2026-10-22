"""Execute each subject's RUN.md as written, and check every expected outcome.

For subjects/NNN: each of the three sections (① ② ③) is one fresh container started
with the RUN.md docker line (plus the shared uv cache, for speed only: the locks pin
every version), the setup lines run in order, then every entry command; the exit code
and the last exception line are compared with the `- path: outcome` lines under it.

usage: python run_md_audit.py NNN [NNN ...]   -> audit/<NNN>.json, one line per subject
"""
import json, re, shlex, subprocess, sys
from pathlib import Path

BENCH = Path("/home/usr/workspace/quantum-breaking-change-analysis/migration_benchmark")
OUT = Path(__file__).resolve().parent
EXC = re.compile(r"^([A-Za-z_][\w.]*(?:Error|Exception|Exit)\b.*)$")


def sections(text):
    out, cur = [], None
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("## ") and l[3] in "①②③":
            cur = {"title": l[3:], "cmds": [], "expect": []}
            out.append(cur)
        elif cur is not None and l == "```" and not cur["cmds"]:
            i += 1
            while lines[i] != "```":
                cur["cmds"].append(lines[i]); i += 1
        elif cur is not None and l.startswith("- `"):
            m = re.match(r"- `([^`]*)`: (.*)$", l)
            cur["expect"].append((m.group(1), m.group(2)))
        i += 1
    return out


def run_section(sdir, sec, py):
    docker = sec["cmds"][0].replace('"$PWD/', '"' + str(sdir) + "/")
    argv = shlex.split(docker)
    assert argv[-1] == "bash"
    argv = [a for a in argv[:-1] if a != "-it"]
    argv[2:2] = ["--label", "rq3v2=1", "--memory", "3g", "--memory-swap", "3g", "--cpus", "2",
                 "-v", "rq3v2-uvcache:/cache", "-e", f"UV_CACHE_DIR=/cache/py{py}"]
    is_entry = lambda c: c.startswith(("cd /w", "cd '/w"))
    setup = [c for c in sec["cmds"][1:] if not is_entry(c)]
    entries = [c for c in sec["cmds"][1:] if is_entry(c)]
    script = ["set -e"] + setup + ["set +e"]
    for k, c in enumerate(entries):
        script += [f"( {c} ) > /tmp/e{k}.out 2>&1; echo \"@@RC {k} $?\"",
                   f"grep -E '^(E +)?[A-Za-z_][A-Za-z0-9_.]*(Error|Exception|Exit)' /tmp/e{k}.out | sed -E 's/^E +//' | sort -u | tail -40 | sed 's/^/@@EXC {k} /'",
                   f"md5sum /tmp/e{k}.out | sed 's/^/@@SUM {k} /'"]
    p = subprocess.run(argv + ["bash", "-c", "\n".join(script)], capture_output=True, text=True, timeout=5400)
    rc = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r"^@@RC (\d+) (\d+)$", p.stdout, re.M)}
    exc = {}
    for m in re.finditer(r"^@@EXC (\d+) (.*)$", p.stdout, re.M):
        exc.setdefault(int(m.group(1)), []).append(m.group(2))
    return rc, exc, p.returncode, p.stderr[-800:]


def check(no):
    sdir = BENCH / "subjects" / no
    sj = json.loads((sdir / "subject.json").read_text())
    secs = sections((sdir / "RUN.md").read_text())
    res = {"no": no, "name": sj["name"], "sections": [], "ok": True}
    for sec in secs:
        py = sj["python"] if sec["title"].startswith("①") else sj["python_new"]
        rc, exc, prc, perr = run_section(sdir, sec, py)
        rows = []
        for k, (path, want) in enumerate(sec["expect"]):
            got_rc, got_all = rc.get(k), exc.get(k, [])
            got_exc = got_all[-1] if got_all else ""
            if want.startswith("runs"):
                ok = got_rc == 0
            elif want.startswith("fails: "):
                key = want[len("fails: "):].split(" (/venv")[0].split("。")[0][:90]
                names = re.findall(r"'([^']+)'", key)
                # the exception's type, and most of the names it quotes: a test run may
                # surface the same removal through another gate class first
                ok = got_rc not in (None, 0) and any(
                    g.startswith(key.split(":")[0]) and (not names or 2 * sum(x in g for x in names) >= len(names))
                    for g in got_all)
                if ok:
                    got_exc = next(g for g in got_all if g.startswith(key.split(":")[0]))
            else:
                ok = got_rc == 0
            rows.append({"path": path, "want": want[:120], "rc": got_rc, "exc": got_exc[:160], "ok": ok})
            res["ok"] &= ok
        if not rc:
            res["ok"] = False
            rows.append({"setup_failed": perr})
        res["sections"].append({"title": sec["title"], "rows": rows})
    (OUT / f"{no}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    bad = [f"{s['title'][:6]}:{r.get('path')}" for s in res["sections"] for r in s["rows"] if not r.get("ok")]
    print(("PASS " if res["ok"] else "FAIL ") + no + " " + sj["name"] + ("" if res["ok"] else "  " + "; ".join(bad)), flush=True)


if __name__ == "__main__":
    for no in sys.argv[1:]:
        try:
            check(no)
        except Exception as e:
            print(f"FAIL {no} harness error: {type(e).__name__}: {e}", flush=True)
