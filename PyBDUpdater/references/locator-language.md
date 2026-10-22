# Locator patterns — syntax, generation, and `?` refinement

The Python counterpart of BDUpdater's TAPIR access-path patterns. Stage 1 emits a
pattern file; Stage 2 runs `py_locate.py` with it.

## Pattern file contract
A JSON **array**. Each entry:
- `pattern` (string, required) — the pattern, below.
- `changelogId` (required) — the BC `Id` a match belongs to.

`transform_targets.py` produces exactly this from `bc_final_list.json`. Keep it an
array.

## Pattern syntax

    <kind> <target>[?] [filter ...]

- **kind**: `ref` (every use) | `import` | `call` | `read` | `write` | `subclass`.
- **target**:
  - `lib.run_job` — a module, class or function by its fully qualified name.
    A module target also matches everything under it (`lib.legacy` matches
    `from lib.legacy import OldTable`).
  - `lib.core.Table#old_method` — a member reached through an object of
    that class (`t.old_method(...)` after `t = Table(3)`, or `self.old_method` in a
    subclass). `#__init__` matches calls of the class itself.
- **`?`** (member targets only): also match `.old_method` on a receiver the locator
  cannot trace to the library (low confidence). TAPIR's `?`.
- **filters** (call patterns only):
  - `[n,m]` — between n and m arguments (positional + keyword).
  - `kw:NAME` — the call passes keyword NAME.
  - `omits:NAME` or `omits:NAME@P` — the call does not pass NAME, neither as a
    keyword nor positionally at index P (0-based, counting the arguments the
    caller writes). Locates calls that rely on a default — a default-value
    change affects only those.
  - A call with `*args` or `**kwargs` cannot be evaluated; it is kept, marked
    `low` with `filter: undecidable`. So is the callee read without being
    called (`{".yaml": lib.load}`, `callback=lib.load`): it is called somewhere
    the filter cannot see.

### Three different confidence concepts
- **Evidence confidence**: the upstream sources prove the break is conditional
  on this argument condition. This decides whether an `argFilters` entry may
  exist at all.
- **Filter soundness**: the condition covers exactly the affected calls. A wrong
  condition creates false negatives even when the locator evaluates it
  perfectly.
- **Match confidence**: whether the locator can decide the condition at a given
  call. A call written out in full can be decided; `*args`, `**kwargs` and a
  function passed around uncalled cannot (`filter: undecidable`, `low`).

Filters are a **narrowing** operation. A wrong or over-tight filter removes true
matches — affected code silently missed, the one failure this approach exists to
avoid.

### Hard rule: write argFilters only when the condition is evidence-backed
Write `argFilters` only when the notes, issue, PR or source clearly state that the
break depends on the arguments ("the default of `level` changed", "the `timeout`
keyword was removed"), and validation.md's source check confirms it at both tags.
Otherwise **leave `argFilters` out** and let the plain call pattern match
broadly; the agent filters at repair time.

- An arity `[n,m]` is safe only when the affected arity is explicitly proven.
- `omits:NAME@P` must name the position P a client would pass NAME at in the
  old signature, or calls that pass it positionally are misread.
- **When in doubt, no filter.** Broader recall plus the agent's judgment beats a
  false negative. The transformer fails on a malformed filter rather than
  broadening or narrowing it silently.

## How names are resolved
The locator does not guess from spelling. Every reference in a client file is
resolved by the bundled `impact_analyzer` (DLocator's Algorithm 1, extended):
import aliases (`from lib import core as c; c.Table`), dotted
imports, local bindings (`t = Table(2); t.old_method(...)`), annotations
(`def f(t: Table)`), `with` targets and `getattr(obj, "name")`. A
location is reported only where the resolver saw the name. What it keeps no
line for is found directly:

| Found | Confidence |
|---|---|
| a name resolved through an import alias, the class itself | `high` |
| a member whose receiver was traced to the class | `high` |
| the same class read off another entry point (`lib.Table` vs `lib.core.Table`) | `medium` |
| `self.member` inside a subclass of the class | `medium` |
| a member of an object another client module made at module level and this file imports (`from .extensions import db`, where `db = SQLAlchemy()`) | `medium` |
| a name the resolver saw only through a binding or star import | `medium` / `low` |
| `?`: `.member` on an untraced receiver | `low` |
| a grep_locate.py text hit | `low` |

Import statements are reported with `kind: import` and `high` confidence —
they are literal — except a star import that may carry the name, which is `low`.

## BC → pattern mapping (what transform_targets.py does)
| `Changed_object.type` | patterns per target |
|---|---|
| `reference` | `ref` |
| `import` | `import` |
| `call` | `call` + `read` (the callee read before use, e.g. passed as a callback); with `argFilters`, a single filtered `call`, which also reports the callee read uncalled as `low` / `undecidable` |
| `read` / `write` / `subclass` | that kind |
| `config` / `environment` | none (handled by file scan / recorded only) |

A BC usually yields several patterns (one per target, sometimes two kinds), so
one source location can match more than once; the locator deduplicates by
`(changelogId, file, line, column)` and keeps the higher confidence.

## `?` refinement → locatorN.json (precision pass)
`?` buys recall at the price of false positives. After generating
`locator.json`, decide per pattern whether each `?` is justified and write
`locatorN.json`. Keep the array identical; only edit `pattern` strings.

Remove `?` when:
- the member name is **generic** (`run`, `data`, `result`, `name`, `get`,
  `size`, `append`) — it would match unrelated objects everywhere;
- clients reach the object through a direct import anyway.

Keep `?` when:
- the member name is **specific** to the library — a name no other
  object in the client is likely to have, or
- objects of the class are commonly passed around without annotations, so the
  receiver loses its provenance (the resolver is per-file and does not follow
  function parameters).

The pass is mandatory (`precision_reviewed: true` in the handoff). Low-confidence
matches stay visible for review at repair time.

## Locator backends
**`py_locate.py` is the mandatory baseline.** What it cannot read makes the
run incomplete (`complete: false`, `supplemental_required: true`), never "no
matches": a file that mentions the library but does not parse, a notebook that
is not valid JSON, a file it cannot read, and a file that names the library
outside .py/.ipynb (`unsupported_sources`: .pyw, Cython, stubs, python-shebang
scripts). Star-import files require the supplemental scan as well. The run
report counts hits for every BC and every pattern, zeros included — a zero is
what the `?` pass reads.

**`grep_locate.py` is the supplemental scan.** With `--scope incomplete` (the
default) it scans exactly the files the baseline could not read. Those files had
no AST coverage at all, so a filtered call pattern is searched there without its
filter, as `low` with `filter: "not-evaluated"`; nothing is skipped. With
`--scope all` it is extra recall over files the baseline already covered: there
it refuses filtered patterns unless run with `--allow-partial`, and lists every
skipped pattern. A constructor pattern (`#__init__`) is searched as a call of
the class name. Every grep hit is `low`. The ledger (repair_report.py) refuses a
supplemental run that left a required file unscanned.
