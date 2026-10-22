"""Decide how far a client goes towards a breaking change: L0 or L1.

Xavier et al. (SANER 2017) measure client impact by looking for the API's name in
the client's imports, and they are explicit about the granularity: "For types, we
perform a direct analysis by looking for their qualified names. For methods and
fields ... we assess the imports of their enclosing type." In Java `import
com.foo.Bar` names the class, so that rule is class-level.

Read as module-level it is vacuous in Python: `import qiskit` pulls in the whole
package, so every client of qiskit would match every change in qiskit. That
reading was measured once, at a median of 100% of clients per release pair, and
is not carried any further -- importing the module still gates the match, but it
is not a level.

  L0  the client names the enclosing type -- Xavier's rule, made class-level
  L1  the client names the changed member itself

The gap between L0 and L1 is a result, not an implementation detail: over 231
changes with an enclosing type, dimod's clients gave 38,394 pairs at L0 and 1,297
at L1, and `BinaryQuadraticModel.to_json` had 479 at L0 and none at L1. The
systematic literature review on breaking changes (2026) makes the same point for
the field as a whole -- theoretical exposure far exceeds real breakage -- so
reporting only the loose bound would overstate the finding by an order of
magnitude.
"""

# A change to one of these is a change to a syntax form, not to a name any
# client writes. `__init__` is 3,745 of the 4,338 dunder changes and the only
# one worth resolving: the client wrote `Owner(...)`, so the class being called
# is the evidence. The rest -- `__eq__` behind `a == b`, `__call__` behind
# `obj(...)` -- come to 593 and are left as a stated limitation rather than
# half-handled.
CONSTRUCTOR = frozenset(("__init__", "__new__"))


def is_dunder(member):
    """A change on a name the client never writes."""
    return bool(member) and member.startswith("__") and member.endswith("__")


def match(u, owner, member, mod, offered=frozenset()):
    """-> "L0", "L1" or None, the strongest evidence this client shows.

    `offered` is where the name could be read from before the change --
    detect_bc.py works it out while it holds the commit open, which is the only
    point where the question is cheap and unambiguous. Rebuilding it from git
    afterwards is where every wrong answer this matcher gave came from: an
    internal import read as a re-export, a wildcard read as carrying a name,
    `qc.draw()` read as evidence for a change to qiskit.pulse.schedule.draw.

    It disambiguates, it does not narrow. Every change is measured, and every
    API is taken to be public, which is the assumption Xavier et al. make and
    the one their 2.54% has to be compared against. Whether a name survived at
    some other entry point is recorded beside the change and left out of the
    match: acting on it would answer a different question from theirs.
    """
    if not (u.covers(mod) or u.names or u.star):
        return None

    if owner:
        # The class has to be named, through a module the change applies to.
        if not (set(u.by_member.get(owner, ())) & offered):
            return None
        # A constructor is written as the class, so calling the class is the use.
        if member in CONSTRUCTOR:
            return "L1" if owner in u.call_tails else "L0"
        if is_dunder(member):
            return "L0"                      # `a == b` is not a name; see changes.py
        return "L1" if (owner, member) in u.pairs else "L0"

    # A class, a module-level function or a re-exported name: naming it is both
    # the enclosing reference and the use, so L0 and L1 coincide.
    return "L1" if set(u.by_member.get(member, ())) & offered else None
