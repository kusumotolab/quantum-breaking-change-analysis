"""What a quantum library ships, and what a change to it says.

Both halves of the study need this and neither owns it. `bc_detector` reads a
release pair and reports what broke; `impact_analyzer` reads client code and
reports who was using it. They meet at `results/rq1/bc_issues.csv`, whose
`offered_before` column one of them writes and the other interprets.

That column is why this is one package and not a copy on each side. Every wrong
answer the matcher ever gave came from the two sides disagreeing about where a
name could be read from -- an internal import read as a re-export, a wildcard
read as carrying a name, `__all__` not read at all. A second copy of the graph
is a second chance to disagree, silently, with nothing to fail.

    exports    which modules offer which names, and whether a removed name is
               still reachable elsewhere
    messages   the vocabulary the detector writes its findings in, and the rule
               from a file path to an import path
"""

from .exports import Library, build
from .messages import (NON_PACKAGE, bc_identifiers, module_in, module_of,
                       parse_message)

__all__ = ["Library", "build", "bc_identifiers", "module_in", "module_of",
           "parse_message", "NON_PACKAGE"]
