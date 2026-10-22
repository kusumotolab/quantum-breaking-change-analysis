#!/usr/bin/env python3
"""Compile bc_final_list.json into locator patterns (the TAPIR transform, for Python).

    transform_targets.py bc_final_list.json --import-root pandas [--out locator.json]

The transformer is the validation boundary between the BC list an agent wrote and
the patterns the locator runs. It fails on anything malformed instead of skipping
or broadening it: a silently dropped pattern is an affected call site nobody looks
at, which is the failure this whole pipeline exists to prevent.

Change *category* and *usage* are separate fields: `bc_type` is one of the 16
signature-level categories of references/bc-extraction.md (or null for a change
no signature diff can see), and `Changed_object.type` says how a client touches
the API, which is what decides the pattern kind.
"""
import argparse
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locator_lang import FQN_RE, format_pattern  # noqa: E402
from pybd_common import load_json, write_json_atomic  # noqa: E402

# The 16 signature-level categories (references/bc-extraction.md), the ones an
# API diff reports. A BC from the docs that fits none of them -- a behaviour
# change behind an unchanged signature -- carries null.
BC_TYPES = frozenset((
    "class_removal", "method_removal", "required_param_addition",
    "required_param_removal", "param_reordering", "optional_param_addition",
    "optional_param_removal", "default_value_addition", "default_value_removal",
    "default_value_change", "field_removal", "alias_removal", "base_class_removal",
    "attribute_type_change", "var_positional_removal", "var_keyword_removal",
))
USAGE_TO_KINDS = {
    "reference": ["ref"],
    "import": ["import"],
    "call": ["call", "read"],     # the callee read before invocation, e.g. a callback
    "read": ["read"],
    "write": ["write"],
    "subclass": ["subclass"],
}
LOCATABLE = frozenset(USAGE_TO_KINDS)
CHANGED_TYPES = LOCATABLE | {"config", "environment"}
REQUIRED_BC_FIELDS = ("Id", "Reference", "BC_description", "bc_type",
                      "Changed_object", "Adaptation_method", "RequireInfo",
                      "RequireInfoFlag")
IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def validate_bc_list(value: Any, import_roots) -> Dict[int, Dict[str, Any]]:
    """-> BCs by Id. Raises ValueError naming the first problem."""
    if not isinstance(value, dict) or not isinstance(value.get("breaking_changes"), list):
        raise ValueError("bc_final_list.json must be {'breaking_changes': [...]}")
    by_id: Dict[int, Dict[str, Any]] = {}
    for index, bc in enumerate(value["breaking_changes"]):
        where = f"BC #{index}"
        if not isinstance(bc, dict):
            raise ValueError(f"{where} must be an object")
        missing = [f for f in REQUIRED_BC_FIELDS if f not in bc]
        if missing:
            raise ValueError(f"{where} missing fields: {missing}")
        extra = sorted(set(bc) - set(REQUIRED_BC_FIELDS))
        if extra:
            raise ValueError(f"{where} has fields outside the schema: {extra}")
        bc_id = bc["Id"]
        if isinstance(bc_id, bool) or not isinstance(bc_id, int) or bc_id < 0:
            raise ValueError(f"{where} has an invalid Id")
        if bc_id in by_id:
            raise ValueError(f"Duplicate BC Id: {bc_id}")
        where = f"BC Id={bc_id}"
        if bc["bc_type"] is not None and bc["bc_type"] not in BC_TYPES:
            raise ValueError(f"{where}: bc_type {bc['bc_type']!r} is not one of the "
                             "16 categories (use null for a change none of them names)")
        if not isinstance(bc["Reference"], list) or not all(isinstance(r, str) for r in bc["Reference"]):
            raise ValueError(f"{where}: Reference must be a list of strings")
        for field in ("BC_description", "Adaptation_method", "RequireInfo"):
            if not isinstance(bc[field], str):
                raise ValueError(f"{where}: {field} must be a string")
        if not bc["BC_description"].strip():
            raise ValueError(f"{where}: BC_description must be non-empty")
        if not isinstance(bc["RequireInfoFlag"], bool):
            raise ValueError(f"{where}: RequireInfoFlag must be boolean")
        if bc["RequireInfoFlag"] and not bc["RequireInfo"].strip():
            raise ValueError(f"{where}: an unresolved flag needs a RequireInfo explanation")
        if not bc["RequireInfoFlag"] and bc["RequireInfo"].strip():
            raise ValueError(f"{where}: RequireInfo must be empty when RequireInfoFlag is false")
        validate_changed_object(bc["Changed_object"], where, import_roots)
        by_id[bc_id] = bc
    return by_id


def validate_changed_object(co: Any, where: str, import_roots) -> None:
    if not isinstance(co, dict):
        raise ValueError(f"{where}: Changed_object must be an object")
    allowed = {"type", "targets", "argFilters", "moduleName"}
    extra = sorted(set(co) - allowed)
    if extra:
        raise ValueError(f"{where}: Changed_object has unknown fields {extra}")
    kind = co.get("type")
    if kind not in CHANGED_TYPES:
        raise ValueError(f"{where}: Changed_object.type must be one of {sorted(CHANGED_TYPES)}")
    targets = co.get("targets", [])
    if not isinstance(targets, list):
        raise ValueError(f"{where}: targets must be a list")
    if kind in LOCATABLE and not targets:
        raise ValueError(f"{where}: a {kind} change needs at least one target")
    for t_index, t in enumerate(targets):
        tw = f"{where} target #{t_index}"
        if not isinstance(t, dict) or set(t) - {"fqn", "member", "uncertain"}:
            raise ValueError(f"{tw} must be {{fqn, member, uncertain}}")
        fqn, member = t.get("fqn"), t.get("member")
        if not isinstance(fqn, str) or not FQN_RE.match(fqn):
            raise ValueError(f"{tw}: fqn must be a dotted Python name")
        if fqn.split(".")[0] not in import_roots:
            raise ValueError(f"{tw}: {fqn} is outside the import roots {sorted(import_roots)}")
        if member is not None and (not isinstance(member, str) or not IDENT.match(member)):
            raise ValueError(f"{tw}: member must be an identifier or null "
                             "(no wildcards: enumerate the members instead)")
        if member is not None and not isinstance(t.get("uncertain"), bool):
            # generation is recall-first: say for every member whether untraced receivers count
            raise ValueError(f"{tw}: a member target must set uncertain to true or false")
        if not isinstance(t.get("uncertain", False), bool):
            raise ValueError(f"{tw}: uncertain must be boolean")
        if t.get("uncertain") and member is None:
            raise ValueError(f"{tw}: uncertain only applies to a member target")
        if member is not None and kind in ("import", "subclass"):
            raise ValueError(f"{tw}: an {kind} change targets a module or class, not a member")
    filters = co.get("argFilters")
    if filters is not None:
        if kind != "call":
            raise ValueError(f"{where}: argFilters only apply to call changes")
        if not isinstance(filters, dict) or set(filters) - {"minArgs", "maxArgs", "keywords", "omits"}:
            raise ValueError(f"{where}: argFilters has unknown fields")
        if ("minArgs" in filters) != ("maxArgs" in filters):
            raise ValueError(f"{where}: minArgs and maxArgs go together")
        if "minArgs" in filters:
            lo, hi = filters["minArgs"], filters["maxArgs"]
            if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in (lo, hi)) or lo > hi:
                raise ValueError(f"{where}: minArgs/maxArgs must be integers with 0 <= min <= max")
        keywords = filters.get("keywords", [])
        if not isinstance(keywords, list) or not all(isinstance(k, str) and IDENT.match(k) for k in keywords):
            raise ValueError(f"{where}: keywords must be a list of identifiers")
        omits = filters.get("omits", [])
        if not isinstance(omits, list):
            raise ValueError(f"{where}: omits must be a list")
        for o in omits:
            pos = o.get("position") if isinstance(o, dict) else None
            if (not isinstance(o, dict) or set(o) - {"name", "position"}
                    or not IDENT.match(str(o.get("name", "")))
                    or (pos is not None and (isinstance(pos, bool) or not isinstance(pos, int) or pos < 0))):
                raise ValueError(f"{where}: omits entries are {{name, position}} with position an "
                                 "integer >= 0 or null")
        if not ("minArgs" in filters or keywords or omits):
            raise ValueError(f"{where}: argFilters is empty; leave it out instead")
    if kind == "config":
        names = co.get("moduleName")
        if (not isinstance(names, list) or not names
                or not all(isinstance(n, str) and n.strip() for n in names)):
            raise ValueError(f"{where}: a config change names its file(s) in moduleName")


def patterns_for(bc: Dict[str, Any]) -> List[Dict[str, Any]]:
    co = bc["Changed_object"]
    kinds = USAGE_TO_KINDS.get(co["type"])
    if not kinds:
        return []                       # config / environment: not a code location
    filters = co.get("argFilters") or {}
    arity = ((filters["minArgs"], filters["maxArgs"]) if "minArgs" in filters else None)
    keywords = filters.get("keywords", [])
    omits = [(o["name"], o.get("position")) for o in filters.get("omits", [])]
    if filters:
        kinds = ["call"]                # filters only mean something on a call
    out = []
    for target in co["targets"]:
        for kind in kinds:
            call = kind == "call"
            out.append({
                "pattern": format_pattern(
                    kind, target["fqn"], target.get("member"),
                    bool(target.get("uncertain")),
                    arity if call else None,
                    keywords if call else (), omits if call else ()),
                "changelogId": bc["Id"],
            })
    return out


def transform(bc_list: Dict[str, Any], import_roots) -> List[Dict[str, Any]]:
    by_id = validate_bc_list(bc_list, import_roots)
    patterns, seen = [], set()
    for bc in by_id.values():
        for p in patterns_for(bc):
            key = (p["changelogId"], p["pattern"])
            if key not in seen:            # two targets can compile to one pattern
                seen.add(key)
                patterns.append(p)
    patterns.sort(key=lambda p: p["changelogId"])   # stable: deterministic for one list
    if not patterns:
        raise ValueError("no locatable BC: nothing for Stage 2 to locate")
    return patterns


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bc_list")
    ap.add_argument("--import-root", action="append", required=True,
                    help="top-level import name(s) of the library, e.g. sklearn")
    ap.add_argument("--out", default="locator.json")
    args = ap.parse_args()
    try:
        patterns = transform(load_json(Path(args.bc_list)), set(args.import_root))
    except ValueError as exc:
        raise SystemExit(f"Pattern generation failed: {exc}") from exc
    write_json_atomic(Path(args.out), patterns)
    print(f"Wrote {len(patterns)} patterns to {args.out}")


if __name__ == "__main__":
    main()
