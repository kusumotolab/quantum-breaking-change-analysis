#!/usr/bin/env python3
"""Check everything Stage 2 needs before it touches the client, and sign it.

    preflight.py --handoff handoff.json --target-client-dir DIR \
        (--sandbox-spec SANDBOX.json | --image IMAGE) [--probe-dist DIST] \
        --dependency-policy update|preserve|none \
        --install-command CMD [...] --validation-command CMD [...] --out preflight.json

The Python counterpart of BDUpdater's preflight. What changes is what a
"dependency" is: no package.json, so every manifest declaration of the
distribution is found (manifests.py) and the policy is checked against all of
them; and no single lockfile, so the environment is defined by the install
commands, which run inside the sandbox and are part of the signed contract.
The sandbox spec is signed with them, and so is every file under its read-only
mounts: a constraints file or wheelhouse edited later is caught.

  update     the client declares the library; every declaration must admit the
             new version when Stage 2 finishes
  preserve   manifests must be byte-identical at the end
  none       the client declares nothing (common in research code); nothing
             to update

The target must be a clean git working tree. The original commit is the
baseline every later check diffs against -- which files changed, whether a
change came after the last validation run, and what the old side was.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from handoff import validate_handoff  # noqa: E402
from manifests import declarations, manifest_files  # noqa: E402
from pybd_common import sha256, write_json_atomic  # noqa: E402
from sandbox import load_spec, mounted_hashes  # noqa: E402


def git(target: Path, *args) -> str:
    proc = subprocess.run(["git", "-C", str(target), *args], capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed in {target}: {proc.stderr.strip()}")
    return proc.stdout.strip()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--handoff", required=True)
    ap.add_argument("--target-client-dir", required=True)
    how = ap.add_mutually_exclusive_group(required=True)
    how.add_argument("--sandbox-spec", help="the sandbox spec sandbox.py up --spec is given")
    how.add_argument("--image", help="the sandbox image, when there is no spec")
    ap.add_argument("--probe-dist", help="the distribution that provides the library in the "
                    "new environment, when it is not the package name")
    ap.add_argument("--dependency-policy", choices=["update", "preserve", "none"], required=True)
    ap.add_argument("--install-command", action="append", required=True,
                    help="repeat, in order: how the new-version environment is built")
    ap.add_argument("--validation-command", action="append", required=True,
                    help="repeat: the commands that define success for this client")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    target = Path(args.target_client_dir).resolve()
    if not target.is_dir():
        raise SystemExit(f"target client directory not found: {target}")
    handoff_path = Path(args.handoff).resolve()
    try:
        summary = validate_handoff(handoff_path)
    except ValueError as exc:
        raise SystemExit(f"handoff validation failed: {exc}") from exc

    if not (target / ".git").exists():
        raise SystemExit("target must be a git working tree (the original commit is the baseline)")
    original = git(target, "rev-parse", "HEAD")
    dirty = git(target, "status", "--porcelain", "--untracked-files=no")
    if dirty:
        raise SystemExit("target has uncommitted changes; commit the original state first:\n" + dirty)
    # untracked files already there are not the repair's changes
    untracked = sorted(filter(None, git(target, "ls-files", "--others", "--exclude-standard").splitlines()))

    if shutil.which("docker") is None:
        raise SystemExit("docker is required: client code only runs inside the sandbox")
    spec_path = Path(args.sandbox_spec).resolve() if args.sandbox_spec else None
    spec = load_spec(spec_path) if spec_path else {"image": args.image}
    image = spec["image"]
    if subprocess.run(["docker", "image", "inspect", image], capture_output=True).returncode:
        raise SystemExit(f"sandbox image not found: {image}")

    dist = summary["package_name"]
    decls = declarations(target, dist)
    if args.dependency_policy == "update" and not decls:
        raise SystemExit(f"dependency-policy=update, but no manifest declares {dist!r}")
    if args.dependency_policy == "none" and decls:
        raise SystemExit(f"dependency-policy=none conflicts with declarations of {dist!r}: "
                         + ", ".join(f"{d['file']}:{d['line']}" for d in decls))
    for field in ("install_command", "validation_command"):
        if not all(c.strip() for c in getattr(args, field)):
            raise SystemExit(f"{field.replace('_', ' ')}s must be non-empty")

    report = {
        "schema_version": "py-1",
        "status": "passed",
        "handoff": str(handoff_path),
        "handoff_sha256": sha256(handoff_path),
        "package_name": dist,
        "import_roots": summary["import_roots"],
        "old_version": summary["old_version"],
        "new_version": summary["new_version"],
        "target_client_dir": str(target),
        "original_commit": original,
        "untracked_at_baseline": untracked,
        "image": image,
        "sandbox_spec": str(spec_path) if spec_path else None,
        "sandbox_spec_sha256": sha256(spec_path) if spec_path else None,
        "mounted_sha256": mounted_hashes(spec),
        "probe_dist": args.probe_dist or dist,
        "dependency_policy": args.dependency_policy,
        "declarations": decls,
        "manifest_sha256": {p.relative_to(target).as_posix(): sha256(p)
                            for p in manifest_files(target)},
        "install_commands": [c.strip() for c in args.install_command],
        "validation_commands": [c.strip() for c in args.validation_command],
    }
    write_json_atomic(Path(args.out), report)
    print(f"Stage-2 preflight passed; wrote {args.out}")
    print(f"  {dist} {summary['old_version']} -> {summary['new_version']}, "
          f"{len(decls)} declaration(s), baseline {original[:12]}, image {image}")


if __name__ == "__main__":
    main()
