#!/usr/bin/env python3
"""Create and validate the Stage-1 -> Stage-2 handoff contract (Python port).

    handoff.py create --package-name scikit-learn --upstream-repo scikit-learn/scikit-learn \
        --import-root sklearn --old-version 0.19.2 --new-version 0.20.0 \
        [--old-commit SHA --new-commit SHA] \
        --bc-list bc_final_list.json --pattern-file locatorN.json \
        --precision-reviewed --out handoff.json
    handoff.py validate handoff.json

Same contract as BDUpdater's: Stage 2 starts cold from this file, so it carries
every identity Stage 2 needs and hashes of the two artifacts it points at. The
three identities stay independent -- the pip distribution (`scikit-learn`),
the upstream repository (`scikit-learn/scikit-learn`) and the import roots
(`sklearn`) differ often enough in Python (`beautifulsoup4` vs `bs4`, `PyYAML`
vs `yaml`) that inferring one from another is a bug.
"""
import argparse
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locator_lang import validate_pattern_file  # noqa: E402
from pybd_common import (load_json, resolve_artifact, sha256,  # noqa: E402
                        write_json_atomic)
from transform_targets import LOCATABLE, transform, validate_bc_list  # noqa: E402

SCHEMA_VERSION = "py-1"
HANDOFF_FIELDS = {
    "schema_version", "package_name", "upstream_repo", "import_roots",
    "old_version", "new_version", "old_commit", "new_commit", "bc_list",
    "pattern_file", "precision_reviewed", "bc_list_sha256", "pattern_file_sha256",
}
REPO_RE = re.compile(r"^[^/\s]+/[^/\s]+$")
HEX64 = re.compile(r"^[a-f0-9]{64}$")


def validate_metadata(value: Any) -> Dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("handoff.json must be a JSON object")
    missing = sorted(HANDOFF_FIELDS - set(value))
    extra = sorted(set(value) - HANDOFF_FIELDS)
    if missing:
        raise ValueError(f"handoff.json missing fields: {missing}")
    if extra:
        raise ValueError(f"handoff.json has unsupported fields: {extra}")
    if value["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"unsupported handoff schema_version={value['schema_version']!r}")
    for field in ("package_name", "old_version", "new_version", "bc_list", "pattern_file"):
        if not isinstance(value[field], str) or not value[field].strip():
            raise ValueError(f"handoff.{field} must be a non-empty string")
    if not isinstance(value["upstream_repo"], str) or not REPO_RE.fullmatch(value["upstream_repo"]):
        raise ValueError("upstream_repo must be exactly owner/repo")
    roots = value["import_roots"]
    if (not isinstance(roots, list) or not roots
            or not all(isinstance(r, str) and r.isidentifier() for r in roots)):
        raise ValueError("import_roots must be a non-empty list of top-level module names")
    for field in ("old_commit", "new_commit"):
        if value[field] is not None and (not isinstance(value[field], str) or not value[field].strip()):
            raise ValueError(f"handoff.{field} must be null or non-empty")
    if value["precision_reviewed"] is not True:
        raise ValueError("handoff precision_reviewed must be true before Stage 2")
    for field in ("bc_list_sha256", "pattern_file_sha256"):
        if not isinstance(value[field], str) or not HEX64.match(value[field]):
            raise ValueError(f"handoff.{field} must be a SHA-256 hex digest")
    return value


def validate_patterns_cover(patterns, bc_by_id) -> None:
    covered = set()
    for index, p in enumerate(patterns):
        if p["changelogId"] not in bc_by_id:
            raise ValueError(f"pattern #{index} references unknown changelogId={p['changelogId']!r}")
        covered.add(p["changelogId"])
    missing = [i for i, bc in bc_by_id.items()
               if bc["Changed_object"]["type"] in LOCATABLE and i not in covered]
    if missing:
        raise ValueError(f"locatable BCs have no pattern: {missing}")


def validate_precision_pass(patterns, bc_list, import_roots) -> None:
    """The pattern file is the transformer's output, with nothing changed but `?`
    taken off where the precision pass decided an untraced receiver is not worth
    matching. Hand-written, broadened or reordered patterns are refused."""
    generated = transform(bc_list, set(import_roots))
    if len(patterns) != len(generated):
        raise ValueError(f"pattern file has {len(patterns)} patterns, the transformer makes "
                         f"{len(generated)}: only `?` may be edited after generation")
    for index, (p, g) in enumerate(zip(patterns, generated)):
        if p["changelogId"] != g["changelogId"] or p["pattern"] not in (g["pattern"],
                                                                          g["pattern"].replace("?", "", 1)):
            raise ValueError(f"pattern #{index} {p['pattern']!r} is not the transformer's "
                             f"{g['pattern']!r} (with or without its `?`)")


def validate_handoff(handoff_path: Path) -> Dict[str, Any]:
    handoff_path = Path(handoff_path).resolve()
    value = validate_metadata(load_json(handoff_path))
    bc_path = resolve_artifact(handoff_path, value["bc_list"])
    pattern_path = resolve_artifact(handoff_path, value["pattern_file"])
    if not bc_path.is_file() or not pattern_path.is_file():
        raise ValueError("handoff artifacts do not exist")
    if sha256(bc_path) != value["bc_list_sha256"]:
        raise ValueError("bc_final_list.json hash does not match handoff.json")
    if sha256(pattern_path) != value["pattern_file_sha256"]:
        raise ValueError("pattern file hash does not match handoff.json")
    bc_list = load_json(bc_path)
    bc_by_id = validate_bc_list(bc_list, set(value["import_roots"]))
    patterns = validate_pattern_file(load_json(pattern_path))
    validate_patterns_cover(patterns, bc_by_id)
    validate_precision_pass(patterns, bc_list, value["import_roots"])
    return {
        "package_name": value["package_name"],
        "import_roots": value["import_roots"],
        "old_version": value["old_version"],
        "new_version": value["new_version"],
        "bc_count": len(bc_by_id),
        "pattern_count": len(patterns),
        "handoff_sha256": sha256(handoff_path),
        "bc_list_sha256": value["bc_list_sha256"],
        "pattern_file_sha256": value["pattern_file_sha256"],
        "bc_list": str(bc_path),
        "pattern_file": str(pattern_path),
    }


def create(args: argparse.Namespace) -> None:
    out = Path(args.out).resolve()
    bc_path = Path(args.bc_list).resolve()
    pattern_path = Path(args.pattern_file).resolve()
    if not bc_path.is_file() or not pattern_path.is_file():
        raise SystemExit("bc-list and pattern-file must exist")
    value = {
        "schema_version": SCHEMA_VERSION,
        "package_name": args.package_name,
        "upstream_repo": args.upstream_repo,
        "import_roots": args.import_root,
        "old_version": args.old_version,
        "new_version": args.new_version,
        "old_commit": args.old_commit,
        "new_commit": args.new_commit,
        "bc_list": os.path.relpath(bc_path, out.parent),
        "pattern_file": os.path.relpath(pattern_path, out.parent),
        "precision_reviewed": args.precision_reviewed,
        "bc_list_sha256": sha256(bc_path),
        "pattern_file_sha256": sha256(pattern_path),
    }
    try:
        validate_metadata(value)
    except ValueError as exc:
        raise SystemExit(f"Invalid handoff metadata: {exc}") from exc
    write_json_atomic(out, value)
    print(f"Wrote handoff contract to {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("create")
    c.add_argument("--package-name", required=True, help="pip distribution name")
    c.add_argument("--upstream-repo", required=True, help="owner/repo")
    c.add_argument("--import-root", action="append", required=True)
    c.add_argument("--old-version", required=True)
    c.add_argument("--new-version", required=True)
    c.add_argument("--old-commit")
    c.add_argument("--new-commit")
    c.add_argument("--bc-list", required=True)
    c.add_argument("--pattern-file", required=True)
    c.add_argument("--precision-reviewed", action="store_true")
    c.add_argument("--out", required=True)
    v = sub.add_parser("validate")
    v.add_argument("handoff")
    args = ap.parse_args()
    if args.command == "create":
        create(args)
        return
    try:
        summary = validate_handoff(Path(args.handoff))
    except ValueError as exc:
        raise SystemExit(f"Handoff validation failed: {exc}") from exc
    import json
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
