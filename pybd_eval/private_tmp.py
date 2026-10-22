"""Each agent sees its own run's tmp/ as /tmp (2026-10-15).

pybd_eval/launch.py gives every run its own TMPDIR, but an agent often writes /tmp/x by
name (24 pilot runs did, 69 times), and the host's /tmp is shared by every run: runs
of several models at once overwrite each other's files, and a later run can read an
earlier one's notes. Refusing such calls by their text would also refuse calls that
name the container's /tmp (a notebook's validation command runs /tmp/nb.py inside the
sandbox, and the agent passes that command to preflight.py), so instead the agent runs
where /tmp *is* its TMPDIR. Claude Code is started through a wrapper that enters a new
mount namespace -- an unprivileged user namespace, mapped back to the user's own uid
and gid -- and binds <run>/tmp over /tmp. Nothing else changes: the same files, the
same uid, the same Docker (the daemon, and with it the sandbox's own /tmp, is outside
the namespace).

The wrapper is written into the run (agent/claude-private-tmp), so the record shows how
the agent was started. It also drops this experiment's PYBD_* variables, which the SDK
would otherwise pass on from the launcher's environment.
"""
import os
import shlex
import subprocess
from pathlib import Path

NAME = "claude-private-tmp"
WRAPPER = """#!/bin/bash
# Claude Code for run {run}, with /tmp = $TMPDIR ({tmp}). Written by pybd_eval/private_tmp.py.
for v in $(compgen -e); do case $v in PYBD_*) unset "$v";; esac; done
[ "$TMPDIR" = {tmp_q} ] || {{ echo "private /tmp: TMPDIR is not {tmp}" >&2; exit 97; }}
exec unshare --user --map-root-user --mount -- /bin/bash -c \\
  'mount --bind "$TMPDIR" /tmp || exit 97; exec unshare --user --map-user={uid} --map-group={gid} -- "$0" "$@"' \\
  {cli} "$@"
"""


def wrapper(run_dir: Path, agent_dir: Path, cli: str) -> Path:
    """Write the run's wrapper around the Claude Code executable `cli`; -> its path."""
    tmp = Path(run_dir) / "tmp"
    tmp.mkdir(exist_ok=True)
    path = Path(agent_dir) / NAME
    path.write_text(WRAPPER.format(run=Path(run_dir).name, tmp=tmp, tmp_q=shlex.quote(str(tmp)),
                                   uid=os.getuid(), gid=os.getgid(), cli=shlex.quote(str(cli))))
    path.chmod(0o755)
    return path


def check(path: Path, env: dict) -> str:
    """Start the wrapped Claude Code once (`--version`) and confirm that it ran; -> its version.
    A host without unprivileged user namespaces fails here, before the agent starts."""
    proc = subprocess.run([str(path), "--version"], env=env, capture_output=True, text=True, timeout=60)
    if proc.returncode:
        raise SystemExit(f"private /tmp does not work here ({path}): {proc.stderr.strip()[-500:]}")
    return proc.stdout.strip()
