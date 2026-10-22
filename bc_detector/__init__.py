"""What a release pair broke.

The library model this leans on -- which modules offer which names, and the
vocabulary the findings are written in -- lives in `library_model`, because
`impact_analyzer` reads the same two things and neither tool owns them.
"""

from .detector import BreakingChangeDetector
from .filters import is_core_python_file

__all__ = ["BreakingChangeDetector", "is_core_python_file"]
