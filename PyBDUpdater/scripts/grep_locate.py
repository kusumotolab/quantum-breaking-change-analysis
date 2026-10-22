#!/usr/bin/env python3
"""Supplemental, text-only candidates: the ripgrep backend, for Python.

    grep_locate.py <target_dir> <pattern_file> --locate-run locate-run.json \
        [--scope incomplete|all] [--allow-partial] \
        --out supplemental-locations.json --run-report supplemental-run.json

Never a replacement for py_locate.py. It exists for what the AST locator cannot
read: files that do not parse (Python 2, syntax a newer grammar rejects),
notebooks that are not valid JSON, files that name the library outside
.py/.ipynb, and names a star import hid. It proves nothing about provenance, so
every hit is `low`.

`--scope incomplete` (default) scans exactly the files the locate run could not
fully read. Those files had no AST coverage at all, so a filtered call pattern
is searched there without its filter (`filter: "not-evaluated"`): a text match
cannot evaluate `omits:` or an arity, and skipping the pattern would leave the
file unsearched for that BC. `--scope all` is extra recall over every client
file the locate run already covered; there it refuses filtered patterns unless
told to skip them (`--allow-partial`), as BDUpdater's ripgrep backend does.
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locator_lang import parse_pattern, validate_pattern_file  # noqa: E402
from py_locate import CONSTRUCTOR  # noqa: E402
from pybd_common import (iter_client_sources, load_json, sha256,  # noqa: E402
                        split_lines, write_json_atomic)


def regexes(pat):
    """-> [(compiled regex, what it stands for)] for one pattern."""
    out = []
    if pat["member"] in CONSTRUCTOR:
        # calling the class is the use: `Table(...)`, `core.Table(...)`
        tail = re.escape(pat["fqn"].split(".")[-1])
        out.append((re.compile(rf"\b{tail}\s*\("), "constructor"))
    elif pat["member"]:
        m = re.escape(pat["member"])
        out.append((re.compile(rf"\.\s*{m}\b"), "attribute"))
        out.append((re.compile(rf"""getattr\([^)]*['"]{m}['"]"""), "getattr"))
    else:
        tail = re.escape(pat["fqn"].split(".")[-1])
        out.append((re.compile(rf"\b{tail}\b"), "name"))
        if "." in pat["fqn"]:
            out.append((re.compile(rf"\b{re.escape(pat['fqn'])}\b"), "dotted"))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target_dir")
    ap.add_argument("pattern_file")
    ap.add_argument("--locate-run", required=True,
                    help="the py_locate.py run report this supplements")
    ap.add_argument("--scope", choices=["incomplete", "all"], default="incomplete")
    ap.add_argument("--allow-partial", action="store_true",
                    help="--scope all: skip filtered call patterns (listed in the report) instead of failing")
    ap.add_argument("--out", default="supplemental-locations.json")
    ap.add_argument("--run-report", required=True)
    args = ap.parse_args()

    target = Path(args.target_dir).resolve()
    pattern_path = Path(args.pattern_file).resolve()
    patterns = validate_pattern_file(load_json(pattern_path))
    locate_run = load_json(Path(args.locate_run))
    if locate_run.get("status") != "passed" or locate_run.get("backend") != "pylocate":
        raise SystemExit("grep_locate supplements a passed pylocate run, which this is not")
    if locate_run.get("pattern_file_sha256") != sha256(pattern_path):
        raise SystemExit("pattern file differs from the one the locate run used")
    if Path(locate_run["target_dir"]).resolve() != target:
        raise SystemExit("target differs from the one the locate run used")

    wanted = None
    if args.scope == "incomplete":
        wanted = {u["file"] for u in locate_run.get("unparsed_files", [])}
        wanted |= set(locate_run.get("star_import_files", []))
        wanted |= set(locate_run.get("unsupported_sources", []))

    compiled, skipped, attempted = [], [], set()
    for index, item in enumerate(patterns):
        pat = parse_pattern(item["pattern"])
        filtered = bool(pat["arity"] or pat["keywords"] or pat["omits"])
        if filtered and args.scope == "all":
            if not args.allow_partial:
                raise SystemExit(f"pattern #{index} has call filters a text scan cannot "
                                 "evaluate; rerun with --allow-partial to skip it explicitly")
            skipped.append({"index": index, "pattern": item["pattern"],
                            "changelogId": item["changelogId"]})
            continue
        attempted.add(item["changelogId"])
        compiled.append((index, item, regexes(pat), "not-evaluated" if filtered else None))

    def texts():
        """(rel, text, source or None) for every file in scope: client sources as the
        locator reads them, and -- in incomplete scope -- the raw text of files it
        could not read as Python (a broken notebook, a .pyw)."""
        seen = set()
        for source in iter_client_sources(target):
            if wanted is not None and source.rel not in wanted:
                continue
            seen.add(source.rel)
            if source.error:
                yield source.rel, (target / source.rel).read_bytes().decode("utf-8", "replace"), None
            else:
                yield source.rel, source.text, source
        for rel in sorted((wanted or set()) - seen):
            path = target / rel
            if path.is_file():
                yield rel, path.read_bytes().decode("utf-8", "replace"), None

    hits, scanned = {}, []
    for rel, body, source in texts():
        scanned.append(rel)
        for number, text in enumerate(split_lines(body), 1):
            for index, item, rx, filter_state in compiled:
                for regex, what in rx:
                    for m in regex.finditer(text):
                        col = len(text[: m.start()].encode("utf-8"))
                        key = (item["changelogId"], rel, number, col)
                        if key in hits:
                            continue
                        cell, cell_line = source.origin(number) if source else (None, number)
                        hits[key] = {
                            "pattern_id": item["changelogId"], "pattern_index": index,
                            "pattern": item["pattern"], "file": rel,
                            "line": number, "col": col, "end_line": number,
                            "end_col": col + len(m.group(0).encode("utf-8")),
                            "kind": "text", "path": None, "match": what,
                            "confidence": "low", "via": "text", "backend": "grep",
                            "filter_applied": False, "cell": cell,
                            "cell_line": cell_line if cell is not None else None,
                        }
                        if filter_state:
                            hits[key]["filter"] = filter_state
    ordered = sorted(hits.values(), key=lambda h: (h["file"], h["line"], h["col"], h["pattern_id"]))
    out = Path(args.out).resolve()
    write_json_atomic(out, ordered)
    per_bc = defaultdict(int)
    for h in ordered:
        per_bc[str(h["pattern_id"])] += 1
    write_json_atomic(Path(args.run_report), {
        "schema_version": "py-1",
        "status": "passed",
        "backend": "grep",
        "scope": args.scope,
        "target_dir": str(target),
        "pattern_file": str(pattern_path),
        "pattern_file_sha256": sha256(pattern_path),
        "locate_run": str(Path(args.locate_run).resolve()),
        "locate_run_sha256": sha256(Path(args.locate_run)),
        "locations_file": str(out),
        "locations_file_sha256": sha256(out),
        "files_scanned": scanned,
        # incomplete scope: every file the locate run could not read was scanned, no pattern skipped
        "complete": not skipped and (wanted is None or wanted <= set(scanned)),
        "attempted_bc_ids": sorted(attempted),
        "skipped_patterns": skipped,
        "hits_per_bc": dict(per_bc),
    })
    print(f"grep: {len(ordered)} low-confidence candidate(s) in {len(scanned)} file(s); "
          f"{len(skipped)} filtered pattern(s) skipped")


if __name__ == "__main__":
    main()
