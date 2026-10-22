"""Verdicts for a window run by harness.py.

Per entry, from the runs A1, A2 (before tree, old release), B (before tree, new
release, after's environment) and C (after tree, new release):

  old_fails        A1 did not run: the entry is not usable as an oracle
  breaks           A ran, B raised; `where` says whose code raised it
  silent           A ran twice the same, B ran, and its output differs from A
  same             B's output equals A's
  nondeterministic A1 and A2 differ everywhere they could be compared

A failure in B is located from its traceback, by the frame that raised it:

  client           the repository's own code (/w)
  target           inside the library under study
  peripheral       inside another installed package (qiskit_algorithms, a plug-in)
  missing_module   ModuleNotFoundError for a module the new environment lacks

Only `client` and `target` breaks are candidate migrations; `peripheral` and
`missing_module` are the dependency drift the benchmark excludes. Output that
varies between A1 and A2 makes the output comparison inconclusive
(nondeterministic); timestamps, durations and addresses are normalised away
first, so a seeded program with a clock in its log still counts.
"""
import re

ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
NUM = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?j?")
NOISE = [
    (re.compile(r"0x[0-9a-fA-F]{6,}"), "0xADDR"),
    (re.compile(r"\d{4}-\d{2}-\d{2}[ T_]\d{2}[:\-]\d{2}[:\-]\d{2}(?:[.,]\d+)?(?:Z|[+-]\d{2}:?\d{2})?"), "TIMESTAMP"),
    (re.compile(r"\d{4}_\d{2}_\d{2}_\d{2}-\d{2}-\d{2}"), "TIMESTAMP"),
    (re.compile(r"/venv/lib/python3\.\d+/site-packages"), "SITE"),
    (re.compile(r"/tmp/[^\s'\"]+"), "/tmp/X"),
    (re.compile(r"\bin \d+(?:\.\d+)?\s*(?:s|sec|seconds|ms)\b"), "in Ts"),
    (re.compile(r"\b(?:took|elapsed|time)[:=]?\s*[\d.]+\s*(?:s|sec|seconds|ms)?\b", re.I), "TIME"),
]


VERSION_ECHO = re.compile(r"version", re.I)
# `qml.about()`: pip's description of PennyLane, the platform and the device
# list, all of which name the installed versions (MatchCake and ddinesan were
# `silent` on this block alone)
ABOUT = re.compile(r"^(Name|Summary|Home-page|Author|Author-email|License|Location|Requires|Required-by|"
                   r"Platform info|Installed devices):|^- [\w.]+ \([\w.-]+-[\w.+]+\)$")


def normalise(text):
    """Lines worth comparing. A line that reports a version (`qiskit.__version__`,
    `RayContext(... ray_version=...)`) differs by construction across the
    upgrade and says nothing about behaviour, so it is dropped."""
    text = ANSI.sub("", text or "")
    for pat, rep in NOISE:
        text = pat.sub(rep, text)
    about = "Installed devices:" in text
    return [l.rstrip() for l in text.splitlines() if l.strip() and not VERSION_ECHO.search(l)
            and not (about and ABOUT.search(l.strip()))]


def tokens(lines):
    out = []
    for i, line in enumerate(lines):
        pos = 0
        for m in NUM.finditer(line):
            if line[pos:m.start()].strip():
                out.append(("s", line[pos:m.start()].strip()))
            s = m.group(0)
            try:
                out.append(("n", complex(s) if s.endswith("j") else float(s)))
            except ValueError:
                out.append(("s", s))
            pos = m.end()
        if line[pos:].strip():
            out.append(("s", line[pos:].strip()))
        out.append(("s", "\n"))
    return out


def close(a, b, rtol=1e-6, atol=1e-9):
    return abs(a - b) <= atol + rtol * max(abs(a), abs(b))


def compare(x, y, mask=None):
    """-> (equal, n_differences, first difference). mask: token indexes to ignore."""
    tx, ty = tokens(normalise(x)), tokens(normalise(y))
    if len(tx) != len(ty):
        return False, abs(len(tx) - len(ty)) or 1, f"token count {len(tx)} vs {len(ty)}"
    diffs, first = 0, None
    for i, (a, b) in enumerate(zip(tx, ty)):
        if mask and i in mask:
            continue
        if a[0] != b[0] or (a[0] == "s" and a[1] != b[1]) or (a[0] == "n" and not close(a[1], b[1])):
            diffs += 1
            first = first or f"#{i}: {a[1]!r} -> {b[1]!r}"
    return diffs == 0, diffs, first


def varying(x, y):
    """Token indexes where two runs of the same thing differ (None if shapes differ)."""
    tx, ty = tokens(normalise(x)), tokens(normalise(y))
    if len(tx) != len(ty):
        return None
    return {i for i, (a, b) in enumerate(zip(tx, ty))
            if a[0] != b[0] or (a[0] == "s" and a[1] != b[1]) or (a[0] == "n" and not close(a[1], b[1]))}


def test_counts(out):
    """pytest's final tally, without warnings: {'passed': 20, 'skipped': 1, ...}."""
    tail = "\n".join((out or "").strip().splitlines()[-3:])
    return {k: int(n) for n, k in re.findall(r"(\d+) (passed|failed|errors?|skipped|xfailed|xpassed)", tail)}


FRAME = re.compile(r'^\s*File "([^"]+)", line \d+', re.M)


PYTEST_FRAME = re.compile(r"^(/?[^\s:]+\.py):\d+:", re.M)
PYTEST_E = re.compile(r"^E\s+([A-Za-z_][\w.]*(?:Error|Exception)\b.*)$", re.M)


def locate(stderr, target_imports, stdout=""):
    """-> (where, exception line). where: client|target|peripheral|missing_module|timeout|unknown.

    Reads Python's traceback, and pytest's own format (`path.py:12: in f` and
    `E   SomeError: ...`, on stdout) when the entry was a test run."""
    err = (stderr or "") + "\n" + (stdout or "")
    pe = PYTEST_E.findall(err)
    exc = pe[-1] if pe else next((l.strip() for l in reversed(err.splitlines())
                                  if re.match(r"^[A-Za-z_][\w.]*(Error|Exception|Exit|Interrupt)\b.*", l.strip())), "")
    m = re.search(r"ModuleNotFoundError: No module named '([^']+)'", exc)
    if m and m.group(1).split(".")[0] not in target_imports:
        return "missing_module", exc
    frames = FRAME.findall(err)
    if pe:
        # pytest: the last `file.py:N:` before the E lines is the raising frame;
        # relative paths are the repository's own files
        frames = [f if f.startswith("/") else "/w/" + f for f in PYTEST_FRAME.findall(err)] or frames
    if not frames:
        return "unknown", exc
    last = frames[-1]
    sp = re.search(r"site-packages/([^/]+)", last)
    if sp:
        pkg = sp.group(1).split(".")[0]
        return ("target" if pkg in target_imports else "peripheral:" + pkg), exc
    if last.startswith("/w/") or last.startswith("/tmp/nb_") or last == "<string>":
        # raised in the client, but by a name another installed package no
        # longer has: cirq-scaleway's `from scaleway_qaas_client import
        # QaaSClient` broke with scaleway-qaas-client, not with Cirq
        m = re.search(r"cannot import name '[^']+' from '([\w.]+)' \([^)]*site-packages/([^/]+)/", exc)
        if m and m.group(1).split(".")[0] not in target_imports:
            return "peripheral:" + m.group(1).split(".")[0], exc
        return "client", exc
    return "unknown", exc


def entry_verdict(eA, eB, eC, target_imports):
    a = eA["runs"]
    if not a or a[0]["rc"] != 0:
        return {"verdict": "old_fails",
                "why": None if not a else ("timeout", "") if a[0].get("timed_out")
                else locate(a[0]["stderr"], target_imports, a[0]["stdout"])}
    mask = None
    det = True
    if len(a) > 1:
        if a[1]["rc"] != 0:
            det = False
        else:
            mask = varying(a[0]["stdout"], a[1]["stdout"])
            det = mask is not None
    b = eB["runs"][0] if eB and eB["runs"] else None
    c = eC["runs"][0] if eC and eC["runs"] else None
    out = {"deterministic": det and not mask, "masked_tokens": len(mask) if mask else 0}
    if b is None:
        return dict(out, verdict="no_B")
    if b["timed_out"]:
        return dict(out, verdict="B_timeout")
    if b["rc"] != 0:
        where, exc = locate(b["stderr"], target_imports, b["stdout"])
        out.update(verdict="breaks", where=where, exception=exc[:300])
        out["after"] = ("runs" if c and c["rc"] == 0 else
                        "fails" if c else "entry_gone")
        return out
    if eA.get("mode") == "tests":
        # a test run's output is a log (warning counts, timings, deprecation
        # notes) and not a result; only the outcome counts are compared
        ca_, cb_ = test_counts(a[0]["stdout"]), test_counts(b["stdout"])
        if ca_ == cb_:
            return dict(out, verdict="same")
        return dict(out, verdict="silent", n_diffs=1, first_diff=f"{ca_} -> {cb_}",
                    after="restores_old" if c and test_counts(c["stdout"]) == ca_ else "differs")
    if not det or mask:
        # A already varies from run to run. Masking the positions that moved is
        # not enough: a random program's other positions agree between two runs
        # by chance. Its output is no oracle here; a crash still is (above).
        return dict(out, verdict="nondeterministic")
    eq, n, first = compare(a[0]["stdout"], b["stdout"], mask)
    if eq:
        return dict(out, verdict="same")
    out.update(verdict="silent", n_diffs=n, first_diff=first)
    if c and c["rc"] == 0:
        ca = compare(a[0]["stdout"], c["stdout"], mask)[0]
        cb = compare(b["stdout"], c["stdout"])[0]
        out["after"] = "restores_old" if ca else "keeps_new" if cb else "differs"
    else:
        out["after"] = "fails" if c else "entry_gone"
    return out


RANK = ["breaks:client", "breaks:target", "silent", "breaks:peripheral", "breaks:missing_module",
        "breaks:unknown", "same", "nondeterministic", "B_timeout", "old_fails", "no_B"]


def window_verdict(full, target_imports):
    """full: {'A': result.json, 'B': ..., 'C': ...} -> (verdict, per-entry list)."""
    by = {k: {e["id"]: e for e in full[k].get("entries", [])} for k in ("A", "B", "C") if k in full}
    per = []
    for eid, eA in by.get("A", {}).items():
        v = entry_verdict(eA, by.get("B", {}).get(eid), by.get("C", {}).get(eid), target_imports)
        v.update(id=eid, path=eA.get("path"), mode=eA.get("mode"))
        per.append(v)
    if not per:
        return "no_runs", per

    def key(v):
        k = v["verdict"]
        if k == "breaks":
            k += ":" + v["where"].split(":")[0]
        return RANK.index(k) if k in RANK else len(RANK)
    best = min(per, key=key)
    k = best["verdict"] + (":" + best["where"].split(":")[0] if best["verdict"] == "breaks" else "")
    return k, per
