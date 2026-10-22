"""Run the whole test suite (no -x) in a subject's ② environment, built as RUN.md says,
and count the exception types that fail it."""
import re, shlex, subprocess, sys
sys.path.insert(0, "/home/usr/workspace/rq3_work/audit")
import run_md_audit as A
import json
for no in sys.argv[1:]:
    sdir = A.BENCH / "subjects" / no
    sj = json.loads((sdir / "subject.json").read_text())
    sec = [s for s in A.sections((sdir / "RUN.md").read_text()) if s["title"].startswith("②")][0]
    argv = shlex.split(sec["cmds"][0].replace('"$PWD/', '"' + str(sdir) + "/"))
    argv = [a for a in argv[:-1] if a != "-it"]
    argv[2:2] = ["--label", "rq3v2=1", "--memory", "3g", "--cpus", "2", "-v", "rq3v2-uvcache:/cache",
                 "-e", f"UV_CACHE_DIR=/cache/py{sj['python_new']}"]
    setup = [c for c in sec["cmds"][1:] if not c.startswith("cd /w")]
    script = "\n".join(["set -e"] + setup + ["set +e", "cd /w && timeout 1200 python -m pytest -q -p no:cacheprovider 2>&1 | tail -400 > /tmp/t.out",
                         "grep -E '^E +[A-Za-z_.]*(Error|Exception)' /tmp/t.out | sed -E 's/^E +//' | cut -c1-110 | sort | uniq -c | sort -rn | head -8",
                         "tail -1 /tmp/t.out"])
    p = subprocess.run(argv + ["bash", "-c", script], capture_output=True, text=True, timeout=3000)
    print(f"==== {no} {sj['name']}\n{p.stdout.strip()}\n{p.stderr.strip()[-300:]}", flush=True)
