"""Release history from PyPI, for resolving a declaration as of a date.

A requirement the developer left open (`qiskit>=1.0`, `pennylane~=0.16.0`)
names a version only together with a date: the newest release that satisfied it
on the day the commit was made. That is what a fresh install on that day would
have produced, so it is the reading that adds nothing of ours.
"""
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import InvalidVersion, Version

CACHE = Path(__file__).resolve().parent.parent.parent / "rq3_work" / "pypi"


def releases(dist):
    """-> [(Version, first upload datetime UTC, requires_python or None, yanked)] sorted by version."""
    name = canonicalize_name(dist)
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{name}.json"
    if not f.exists() or time.time() - f.stat().st_mtime > 7 * 86400:
        r = subprocess.run(["curl", "-sf", "--max-time", "30", f"https://pypi.org/pypi/{name}/json"],
                           capture_output=True, text=True)
        if r.returncode:
            return []
        f.write_text(r.stdout)
    data = json.loads(f.read_text())
    out = []
    for v, files in data.get("releases", {}).items():
        if not files:
            continue
        try:
            ver = Version(v)
        except InvalidVersion:
            continue
        up = min(datetime.fromisoformat(x["upload_time_iso_8601"].replace("Z", "+00:00")) for x in files)
        rp = next((x.get("requires_python") for x in files if x.get("requires_python")), None)
        yanked = all(x.get("yanked") for x in files)
        out.append((ver, up, rp, yanked))
    return sorted(out)


def resolve(dist, spec, when):
    """Newest non-yanked, non-pre release satisfying spec uploaded at or before `when`.

    `when` is an ISO date/datetime string or datetime. -> Version or None.
    An exact pin resolves to that release even if it was uploaded later than
    `when` (a commit can pin a version tagged the same day before upload).
    """
    if isinstance(when, str):
        when = datetime.fromisoformat(when.replace("Z", "+00:00"))
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    ss = SpecifierSet(spec or "")
    rel = releases(dist)
    exact = [s.version for s in ss if s.operator in ("==", "===") and "*" not in s.version]
    if exact:
        want = Version(exact[0])
        hits = [v for v, _, _, _ in rel if v == want]
        return hits[0] if hits else None
    cands = [v for v, up, _, y in rel if up <= when and not y and not v.is_prerelease and v in ss]
    return max(cands) if cands else None


def upload_time(dist, version):
    for v, up, _, _ in releases(dist):
        if v == Version(str(version)):
            return up
    return None
