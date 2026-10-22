"""The locator pattern language: what TAPIR's access paths become for Python.

TAPIR patterns name a JavaScript access path from an import origin. The Python
equivalent is a fully qualified name, because impact_analyzer's resolver already
rewrites every client reference through the file's own import aliases into the
name the library knows it by. A pattern therefore only has to say which name and
which kind of use:

    <kind> <target>[?] [filter ...]

    kind     ref | import | call | read | write | subclass
             ref matches every kind; the others match only that use
    target   numpy.asscalar                    a module, class or function
             pandas.DataFrame#append           a member reached through an
                                               object of that class
    ?        only after #member: also match `.append` on a receiver the resolver
             could not trace to the library (low confidence). TAPIR's `?`.
    filter   only on call patterns
             [n,m]            between n and m positional+keyword arguments
             kw:NAME          the call passes NAME as a keyword
             omits:NAME[@P]   the call does not pass NAME -- neither as a
                              keyword nor positionally at index P (0-based).
                              This is how a default-value change is located:
                              only calls relying on the default are affected.

Filters narrow. A wrong filter hides affected code, the one failure this design
exists to avoid, so they are emitted only from evidence (see bc-extraction.md).
"""
import re
from typing import Any, Dict, List

KINDS = ("ref", "import", "call", "read", "write", "subclass")
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
FQN_RE = re.compile(rf"^{IDENT}(?:\.{IDENT})*$")
TARGET_RE = re.compile(rf"^(?P<fqn>{IDENT}(?:\.{IDENT})*)(?:#(?P<member>{IDENT}))?(?P<q>\?)?$")
ARITY_RE = re.compile(r"^\[(\d+),(\d+)\]$")
KW_RE = re.compile(rf"^kw:({IDENT})$")
OMITS_RE = re.compile(rf"^omits:({IDENT})(?:@(\d+))?$")


def parse_pattern(text: str) -> Dict[str, Any]:
    """-> {kind, fqn, member, uncertain, filters}; raises ValueError."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("empty pattern")
    parts = text.split()
    if len(parts) < 2:
        raise ValueError(f"pattern needs a kind and a target: {text!r}")
    kind, target, filters = parts[0], parts[1], parts[2:]
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r} in {text!r}")
    m = TARGET_RE.match(target)
    if not m:
        raise ValueError(f"malformed target {target!r} in {text!r}")
    member, uncertain = m.group("member"), bool(m.group("q"))
    if uncertain and not member:
        raise ValueError(f"'?' needs a #member target: {text!r}")
    if member and kind in ("import", "subclass"):
        raise ValueError(f"{kind} cannot target a member: {text!r}")
    out: Dict[str, Any] = {"kind": kind, "fqn": m.group("fqn"), "member": member,
                           "uncertain": uncertain, "arity": None,
                           "keywords": [], "omits": []}
    if filters and kind != "call":
        raise ValueError(f"filters are only meaningful on call patterns: {text!r}")
    for f in filters:
        if (a := ARITY_RE.match(f)):
            lo, hi = int(a.group(1)), int(a.group(2))
            if lo > hi:
                raise ValueError(f"arity [{lo},{hi}] is empty")
            if out["arity"] is not None:
                raise ValueError(f"two arity filters in {text!r}")
            out["arity"] = (lo, hi)
        elif (k := KW_RE.match(f)):
            out["keywords"].append(k.group(1))
        elif (o := OMITS_RE.match(f)):
            pos = int(o.group(2)) if o.group(2) is not None else None
            out["omits"].append((o.group(1), pos))
        else:
            raise ValueError(f"unknown filter {f!r} in {text!r}")
    return out


def format_pattern(kind: str, fqn: str, member=None, uncertain=False,
                   arity=None, keywords=(), omits=()) -> str:
    target = fqn + (f"#{member}" if member else "") + ("?" if uncertain else "")
    parts = [kind, target]
    if arity is not None:
        parts.append(f"[{arity[0]},{arity[1]}]")
    parts += [f"kw:{k}" for k in keywords]
    parts += [f"omits:{n}" + (f"@{p}" if p is not None else "") for n, p in omits]
    text = " ".join(parts)
    parse_pattern(text)          # the formatter never emits what the parser refuses
    return text


def validate_pattern_file(value: Any) -> List[Dict[str, Any]]:
    """A pattern file is a non-empty JSON array of {pattern, changelogId, ...}."""
    if not isinstance(value, list) or not value:
        raise ValueError("pattern file must be a non-empty JSON array")
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise ValueError(f"pattern #{index} must be an object")
        cid = item.get("changelogId")
        if isinstance(cid, bool) or not isinstance(cid, int) or cid < 0:
            raise ValueError(f"pattern #{index}: changelogId must be a BC Id (an integer >= 0)")
        try:
            parse_pattern(item.get("pattern"))
        except ValueError as exc:
            raise ValueError(f"pattern #{index}: {exc}") from exc
    return value
