#!/usr/bin/env python3
"""Recall of this tool against AexPy, using AexPy's own breaking ranks as GT.

Ground truth
    Every row of results/rq1/aexpy_issues.csv with rank >= --min-rank
    (default 60 = Medium). AexPy assigns Low to private members and to aliases
    pointing outside the package, so a Medium+ cut is AexPy's own "this breaks
    the public API" judgement rather than a filter invented here.

    Entries whose module belongs to another distribution are dropped. AexPy
    inspects an installed environment, so under the dwave namespace it also
    reports dwave.cloud and dwave.optimization while analysing dwave-system;
    those are the dependencies' breaking changes, not this pair's.

Locating a change
    A match also has to agree on *where* the change is, or a common name such
    as __init__ matches anything in the release pair. AexPy's location means
    two different things, so the comparison follows suit:

      line > 0  the entry is a definition, and location.module is the module
                it lives in. The detection has to come from that module.
      line = 0  the entry is a module rather than something inside one, which
                is how RemoveAlias and RemoveModule are reported: the location
                is the namespace that lost the name, not the file whose source
                changed. With a re-export chain those differ by design
                (AexPy: qiskit lost qiskit.schedule; this tool: compiler/
                __init__.py stopped importing it), so only the name is
                compared.

    module, not file: AexPy fills file from inspect.getsourcefile(), which
    returns the decorator's module for a wrapped function, so 14.8% of entries
    point somewhere unrelated (143 of them at qiskit/utils/deprecation.py).

Match levels (reported together; L1 <= L2 <= L3 by construction)
    L1 exact    same bc_type (via KIND_MAP) and same API element
    L2 alias    Either the two describe the same namespace, or one end of an
                alias. AexPy reports an alias disappearing and this tool
                reports the removal at what it pointed at ("... => target" in
                AexPy's own message); or AexPy reports a module-level attribute
                going and this tool reports the re-export that provided it,
                which for a module are the same thing. Both tests read AexPy's
                output, so neither is a judgement about the pair.
    L3 element  the element and its location agree but the categories do not
                line up by either rule; whether they describe the same edit
                needs a person.

Confidence interval
    A 95% percentile interval from --bootstrap resamples (default 10,000,
    seed 42) of the release pairs that have ground truth. The pair is the unit,
    not the change: the changes of one release are not independent, and a
    single pair can hold most of them.

Usage:
    python scripts/rq1/recall_vs_aexpy.py
    python scripts/rq1/recall_vs_aexpy.py --min-rank 100 --sensitivity
    python scripts/rq1/recall_vs_aexpy.py --bootstrap 0   # no interval
"""

import argparse
import csv
import random
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# AexPy change kind -> bc_type used by this project (mirrors scripts/rq1/aexpy_issues.py).
# Both files list every kind AexPy emitted, so the two sides of the comparison
# spell a category identically. slug() is only the fallback for a kind neither
# taxonomy has named yet.
KIND_MAP = {
    "RemoveClass": "class_removal",
    "RemoveFunction": "method_removal",
    "RemoveMethod": "method_removal",
    "RemoveAttribute": "field_removal",
    "RemoveInstanceAttribute": "field_removal",
    "AddRequiredParameter": "required_param_addition",
    "RemoveRequiredParameter": "required_param_removal",
    "MoveParameter": "param_reordering",
    "AddOptionalParameter": "optional_param_addition",
    "RemoveOptionalParameter": "optional_param_removal",
    "AddParameterDefault": "default_value_addition",
    "RemoveParameterDefault": "default_value_removal",
    "ChangeParameterDefault": "default_value_change",
    "RemoveAlias": "alias_removal",
    "RemoveExternalAlias": "external_alias_removal",
    "RemoveBaseClass": "base_class_removal",
    "ChangeAttributeType": "attribute_type_change",
    "RemoveVarPositional": "var_positional_removal",
    "RemoveVarKeyword": "var_keyword_removal",
    "RemoveModule": "module_removal",
    "ChangeReturnType": "return_type_change",
    "ChangeParameterType": "param_type_change",
    "DeimplementAbstractBaseClass": "abstract_base_class_deimplementation",
}

# bc_types this tool never emits: no detection rule exists, because each needs
# information a single-file AST diff does not have (resolved types, or the
# module/class graph across files). They stay in the ground truth and in the
# denominator: dropping them would shrink the denominator and overstate recall.
OUT_OF_SCOPE = {
    "module_removal",                        # file-level deletion, not a file diff
    "abstract_base_class_deimplementation",  # needs the resolved class hierarchy
    "return_type_change",                    # needs inferred types
    "param_type_change",                     # needs inferred types
}

# bc_types that report something being taken away. An alias can only vanish
# because whatever it pointed at did, so this is what may sit at its target.
REMOVAL_TYPES = {"alias_removal", "method_removal", "class_removal",
                 "field_removal"}

# Parameter-level changes: the element that identifies them is the function,
# not the parameter, because both tools name the parameter differently in
# different message slots.
PARAM_TYPES = {
    "required_param_addition", "required_param_removal",
    "optional_param_addition", "optional_param_removal",
    "default_value_addition", "default_value_removal", "default_value_change",
    "param_reordering", "var_positional_removal", "var_keyword_removal",
}

# Import package each distribution owns. AexPy inspects an installed
# environment, so for a namespace package it also walks the siblings a
# dependency brought in: analysing dwave-system reports changes in
# dwave.cloud (dwave-cloud-client) and dwave.optimization (dwave-optimization),
# which this tool never sees because it diffs the dwave-system repository.
# Entries outside the distribution under test are not its breaking changes.
# An unmapped project keeps every entry, so anything AexPy is pointed at has to
# be listed here or its dependencies get counted as its own changes. The import
# package is the one the repository ships, not the distribution name: mqt-qmap
# ships python/mqt/qmap, qiskit-aer ships qiskit_aer.
OWNED_PACKAGE = {
    "Braket": "braket",
    "Qiskit": "qiskit",
    "dimod": "dimod",
    "dwave-cloud-client": "dwave.cloud",
    "dwave-graphs": "dwave_networkx",
    "dwave-system": "dwave.system",
    "mitiq": "mitiq",
    "openfermion": "openfermion",
    "qutip": "qutip",
    "PennyLane": "pennylane",
    "qbraid": "qbraid",
    "pyqrack": "pyqrack",
    "mqt-qmap": "mqt.qmap",
    "ddsim": "mqt.ddsim",
    "qiskit-aer": "qiskit_aer",
    "Cirq": "cirq",
    "simulaqron": "simulaqron",
    "tequila": "tequila",
}

# A distribution can share its top-level name with its own dependencies, and
# then the prefix above is not enough. Installing amazon-braket-sdk also brings
# amazon-braket-default-simulator (braket.default_simulator) and
# amazon-braket-schemas (braket.ir, braket.device_schema, braket.task_result,
# braket.schema_common), all under `braket`. dwave avoids this only because its
# distributions split at the second level, which the prefix already separates.
#
# For such a project, ownership is the set of subpackages the repository ships,
# which is also exactly the scope this tool can see: it diffs that repository
# and nothing else. Anything else under the namespace is a dependency's, so a
# new one appearing later is excluded by default rather than silently counted.
#
# The set below is the union over all 198 commits pairs.csv names for
# Braket. To regenerate:
#   git -C repos/amazon-braket__amazon-braket-sdk-python ls-tree -d \
#       --name-only <commit>:src/braket
OWNED_SUBPACKAGES = {
    "Braket": {
        "_sdk", "ahs", "annealing", "aws", "circuits", "devices", "emulation",
        "error_mitigation", "experimental_capabilities", "jobs", "parametric",
        "program_sets", "pulse", "quantum_information", "registers", "tasks",
        "timings", "tracking",
    },
}


def owned_by_project(project, module, message=""):
    """True if the entry belongs to the distribution being analysed.

    The module alone is not enough. Anything built by collections.namedtuple
    has __module__ set to a synthetic "namedtuple_<Name>", which matches no
    package and would be read as foreign even though it is the project's own
    code: dwave.system.samplers.leap_hybrid_sampler.LeapHybridNLSampleset
    reports its module as namedtuple_SampleResult.

    So an entry rejected on its module is tested again against the owner path
    in its message, which carries the real dotted path. The fallback can only
    restore entries, never drop them, and leaves the case this test exists for
    untouched: dwave.cloud entries read "(dwave.cloud): ..." and stay foreign.
    """
    pkg = OWNED_PACKAGE.get(project)
    if not pkg:
        return True          # unknown project: keep the entry
    subs = OWNED_SUBPACKAGES.get(project)
    for name in (module, _owner_path(message)):
        if not name:
            continue
        if name == pkg:
            return True
        if name.startswith(pkg + "."):
            if subs is None:
                return True
            if name[len(pkg) + 1:].split(".")[0] in subs:
                return True
    return not module        # no module and no usable owner path: keep it


def _owner_path(message):
    """The dotted path in "<verb> (<owner path>): <name>"."""
    found = re.search(r"\(([^)]*)\)", message or "")
    return found.group(1).strip() if found else ""

# Kinds whose location is the namespace that lost a name rather than the source
# that changed, so they are located by their alias target instead.
NAMESPACE_KINDS = {"RemoveAlias", "RemoveModule"}


def slug(kind):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", kind).lower()


def _last(dotted):
    return dotted.rsplit(".", 1)[-1].strip() if dotted else ""


def aexpy_element(bc_type, message):
    """The API element an AexPy message is about.

    Messages look like "<verb> (<owner path>): <name>[ => <target>]", but which
    half carries the element depends on the category, so each shape is handled
    explicitly instead of always taking the tail.
    """
    owner = re.search(r"\(([^)]*)\)", message)
    owner = owner.group(1) if owner else ""
    tail = message.split("):", 1)[1].strip() if "):" in message else ""
    tail = tail.split("=>")[0].strip().rstrip(".")

    if bc_type in PARAM_TYPES:
        return _last(owner)              # owner path ends with the function
    if bc_type == "attribute_type_change":
        return _last(owner)              # owner ends with the attribute; tail is a type
    if bc_type == "base_class_removal":
        return (_last(owner), _last(tail))   # (derived, base)
    return _last(tail) or _last(owner)


# The function a parameter message is about. Taking the last quoted string
# instead picks up the default value when it is a string literal, as in
# "Default value of parameter 'header' in 'Circuit.to_qasm' changed from
# 'Generated from Cirq' to ...", where the function is not last.
_FUNCTION_SLOT = (
    re.compile(r"in '([^']+)' changed from "),
    re.compile(r"in '([^']+)' \(now required\)"),
    re.compile(r"(?:removed from|added to|in) '([^']+)'\.\s*$"),
)


def bc_element(bc_type, message):
    """The API element one of this tool's messages is about."""
    quoted = re.findall(r"'([^']+)'", message)
    if not quoted:
        return None
    if bc_type in PARAM_TYPES:
        # AexPy names the function alone, and the class is already covered by
        # the module check, so compare on the last component.
        for pattern in _FUNCTION_SLOT:
            found = pattern.search(message)
            if found:
                return _last(found.group(1))
        return _last(quoted[-1])
    if bc_type == "base_class_removal":
        # "Class '<derived>' no longer inherits from '<base>'."
        return (quoted[0], quoted[1]) if len(quoted) > 1 else None
    return quoted[0]


def in_module(module, path):
    """True if a repository path is the module AexPy names.

    'qiskit.circuit.quantumcircuit' matches qiskit/circuit/quantumcircuit.py
    and src/qiskit/circuit/quantumcircuit.py, or the package's __init__.
    """
    if not module or not path:
        return False
    stem = module.replace(".", "/")
    path = path.replace("\\", "/").strip("/")
    for ext in (".py", ".pyx"):
        for cand in (stem + ext, stem + "/__init__" + ext):
            if path == cand or path.endswith("/" + cand):
                return True
    return False


def path_to_module(path):
    """qiskit/circuit/foo.py -> qiskit.circuit.foo (repo prefixes stay on)."""
    path = path.replace("\\", "/").strip("/")
    for ext in (".py", ".pyx"):
        if path.endswith("/__init__" + ext):
            path = path[: -len("/__init__" + ext)]
            break
        if path.endswith(ext):
            path = path[: -len(ext)]
            break
    return path.replace("/", ".")


def on_path_to(target, path):
    """True if a detection sits on the dotted path leading to `target`.

    A dropped re-export can legitimately be reported anywhere along the chain:
    AexPy says qiskit.circuit.library lost `mcrx`, naming the target
    ...standard_gates.multi_control_rotation_gates.mcrx, and this tool reports
    it at standard_gates/__init__.py, an ancestor of that target. Both describe
    the same removal. The leading part of the repo path (src/, cirq-core/) is
    unknown, so every suffix of the detection's module is tried.
    """
    if not target or not path:
        return False
    parts = path_to_module(path).split(".")
    for i in range(len(parts)):
        cand = ".".join(parts[i:])
        if target == cand or target.startswith(cand + "."):
            return True
    return False


def alias_target(kind, message):
    """The dotted path an alias pointed at, i.e. where the change originates.

    "Remove alias (qiskit): schedule => qiskit.compiler.scheduler.schedule"
    "Remove module (qiskit.circuit): add_control." -> qiskit.circuit.add_control
    """
    if "=>" in message:
        return message.split("=>")[-1].strip().rstrip(".")
    owner = re.search(r"\(([^)]*)\)", message)
    name = message.split("):", 1)[1].strip().rstrip(".") if "):" in message else ""
    if kind == "RemoveModule" and owner and name:
        return f"{owner.group(1)}.{name}"
    return ""


def load_detections(issues_csv):
    """(project, pair) -> list of (element, bc_type, file) for every detection."""
    det = defaultdict(list)
    with open(issues_csv, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            el = bc_element(r["bc_type"], r["message"])
            if el is None:
                continue
            det[(r["project"], r["pair_no"])].append((el, r["bc_type"], r["file"]))
    return det


def is_alias_source(target, det_bc_type, det_file):
    """The detection removed the very thing an alias pointed at.

    AexPy names the target in its message, so no judgement is involved: if a
    removal is reported at the target's module, that removal is why the alias
    is gone.
    """
    return (bool(target) and det_bc_type in REMOVAL_TYPES
            and on_path_to(target, det_file))


def is_module_namespace(kind, message, module, det_bc_type):
    """A module losing a name, stated two ways.

    AexPy models "from x import Y" as an attribute of the importing module;
    this tool models it as a re-export. A module's attributes *are* its
    namespace, so when the attribute belongs to the module itself rather than
    to a class inside it, the two statements are the same fact. The owner in
    AexPy's message says which: it equals the module for a module-level
    attribute, and ends with the class name otherwise.
    """
    if kind != "RemoveAttribute" or det_bc_type != "alias_removal":
        return False
    owner = re.search(r"\(([^)]*)\)", message)
    return bool(owner) and owner.group(1) == module


def load_gt(aexpy_csv, min_rank):
    gt = []
    with open(aexpy_csv, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pair = (r["project"], r["pair_no"])
            if not owned_by_project(r["project"], r["module"], r["message"]):
                continue
            if int(r["rank"] or 0) < min_rank:
                continue
            kind = r["aexpy_kind"]
            bc_type = KIND_MAP.get(kind, slug(kind))
            el = aexpy_element(bc_type, r["message"])
            if not el:
                continue
            # Where the change has to be found. For an alias or a module the
            # location AexPy gives is the namespace that lost the name, never
            # the source that changed, so the alias target is used instead and
            # anything on the path to it counts. Otherwise a definition
            # (line > 0) must come from the module AexPy names; a module-level
            # entry has no definition to pin down.
            if kind in NAMESPACE_KINDS:
                where = ("alias", (r["module"], alias_target(kind, r["message"])))
            else:
                where = ("module", r["module"])
            gt.append((pair, kind, bc_type, el, where, r["message"]))
    return gt


def score(gt, det, locate=True):
    """Count L1/L2/L3 hits per AexPy kind.

    locate=False drops the module check, which is the older name-only
    comparison; --loose reports it as the upper bound.
    """
    per_kind = defaultdict(lambda: [0, 0, 0, 0])  # total, L1, L2, L3
    for pair, kind, bc_type, el, (how, where), message in gt:
        row = per_kind[kind]
        row[0] += 1
        cands = [c for c in det[pair] if c[0] == el]
        if isinstance(el, tuple):
            # base_class_removal is keyed by (derived, base); a class_removal
            # detection names the derived class alone.
            cands += [c for c in det[pair]
                      if c[0] == el[0] and c[1] == "class_removal"]
        if locate and where:
            if how == "alias":
                # Either end of the alias counts: the module that lost the name
                # (a dropped re-export is reported right there) or anything on
                # the path to what it pointed at (an inherited member is
                # reported where it was actually defined).
                owner, target = where
                cands = [c for c in cands
                         if in_module(owner, c[2]) or on_path_to(target, c[2])]
            else:
                cands = [c for c in cands if in_module(where, c[2])]
        target = alias_target(kind, message) if kind in NAMESPACE_KINDS else ""
        module = where if how == "module" else ""
        row[1] += any(t == bc_type for _, t, _ in cands)
        row[2] += any(t == bc_type or is_alias_source(target, t, f)
                      or is_module_namespace(kind, message, module, t)
                      for _, t, f in cands)
        row[3] += bool(cands)
    return per_kind


def by_pair(gt, det, locate=True):
    """[(GT, L1, L2, L3)] for each release pair that has ground truth, in GT order."""
    rows = defaultdict(list)
    for g in gt:
        rows[g[0]].append(g)
    return [tuple(sum(r[i] for r in score(rs, det, locate).values()) for i in range(4))
            for rs in rows.values()]


def bootstrap(pairs, resamples, seed):
    """95% percentile interval of the L1/L2/L3 recall, resampling whole pairs."""
    rng = random.Random(seed)
    stats = [[], [], []]
    for _ in range(resamples):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        t = sum(p[0] for p in s)
        for i in range(3):
            stats[i].append(sum(p[i + 1] for p in s) / t)
    lo, hi = int(.025 * resamples), int(.975 * resamples) - 1
    return [(sorted(v)[lo], sorted(v)[hi]) for v in stats]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--issues", default=str(ROOT / "results/rq1/bc_issues.csv"))
    ap.add_argument("--aexpy", default=str(ROOT / "results/rq1/aexpy_issues.csv"))
    ap.add_argument("--min-rank", type=int, default=60,
                    help="AexPy BreakingRank floor for GT (30 Low, 60 Medium, 100 High)")
    ap.add_argument("--sensitivity", action="store_true",
                    help="also print recall at every rank threshold")
    ap.add_argument("--loose", action="store_true",
                    help="drop the module check (name-only upper bound)")
    ap.add_argument("--bootstrap", type=int, default=10000, metavar="N",
                    help="resamples of the release pairs for the 95%% interval (0: none)")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    det = load_detections(args.issues)
    gt = load_gt(args.aexpy, args.min_rank)
    per_kind = score(gt, det, locate=not args.loose)

    n = sum(r[0] for r in per_kind.values())
    l1 = sum(r[1] for r in per_kind.values())
    l2 = sum(r[2] for r in per_kind.values())
    l3 = sum(r[3] for r in per_kind.values())

    where = "name only" if args.loose else "name + module"
    print(f"GT = AexPy entries with rank >= {args.min_rank}, "
          f"own distribution only : {n}   (match on {where})\n")
    print(f"{'AexPy kind':32} {'GT':>5} {'L1':>5} {'L2':>5} {'L3':>5}  scope")
    for kind in sorted(per_kind, key=lambda k: -per_kind[k][0]):
        t, a, b, c = per_kind[kind]
        bc_type = KIND_MAP.get(kind, slug(kind))
        mark = "out of scope" if bc_type in OUT_OF_SCOPE else ""
        print(f"{kind:32} {t:>5} {a:>5} {b:>5} {c:>5}  {mark}")

    def split(pred):
        rows = [r for k, r in per_kind.items()
                if pred(KIND_MAP.get(k, slug(k)) in OUT_OF_SCOPE)]
        return (sum(r[0] for r in rows), sum(r[1] for r in rows),
                sum(r[2] for r in rows), sum(r[3] for r in rows))

    on, o1, o2, o3 = split(lambda x: x)
    sn, s1, s2, s3 = split(lambda x: not x)
    print(f"\n{'':32} {'GT':>5} {'L1':>5} {'L2':>5} {'L3':>5}")
    print(f"{'out of scope (no rule exists)':32} {on:>5} {o1:>5} {o2:>5} {o3:>5}")
    print(f"{'in scope':32} {sn:>5} {s1:>5} {s2:>5} {s3:>5}"
          f"   ({s2/sn*100:.1f}% at L2)" if sn else "")
    print(f"{'TOTAL':32} {n:>5} {l1:>5} {l2:>5} {l3:>5}")
    print(f"\nRecall   L1 exact {l1/n*100:5.1f}%   "
          f"L2 equiv {l2/n*100:5.1f}%   L3 element {l3/n*100:5.1f}%")
    if args.bootstrap:
        pairs = by_pair(gt, det, locate=not args.loose)
        (a0, a1), (b0, b1), (c0, c1) = bootstrap(pairs, args.bootstrap, args.seed)
        print(f"95% CI   L1 {a0*100:.1f}-{a1*100:.1f}%   L2 {b0*100:.1f}-{b1*100:.1f}%   "
              f"L3 {c0*100:.1f}-{c1*100:.1f}%   (percentile, {args.bootstrap} resamples "
              f"of the {len(pairs)} pairs with GT, seed {args.seed})")

    if args.sensitivity:
        print("\nSensitivity to the GT rank threshold:")
        print(f"  {'min-rank':>9} {'GT':>6} {'L1':>8} {'L2':>8} {'L3':>8}")
        for mr in (30, 60, 100):
            g = load_gt(args.aexpy, mr)
            pk = score(g, det, locate=not args.loose)
            t = sum(r[0] for r in pk.values())
            a = sum(r[1] for r in pk.values())
            b = sum(r[2] for r in pk.values())
            c = sum(r[3] for r in pk.values())
            print(f"  {mr:>9} {t:>6} {a/t*100:>7.1f}% {b/t*100:>7.1f}% {c/t*100:>7.1f}%")


if __name__ == "__main__":
    main()
