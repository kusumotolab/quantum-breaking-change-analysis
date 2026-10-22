"""Client-side impact of breaking changes: DLocator's Algorithm 1, extended.

`bc_detector` says what a library broke. This says who was using it. Neither
imports the other; both read `library_model` for what the library offers and
what a finding means.
"""

from .matcher import CONSTRUCTOR, is_dunder, match
from .resolver import Usage
from .source import (ENV_DIRS, KEEP_SUFFIX, blob_sha, client_files, in_env,
                     library_blobs, notebook_source, read_source)

__all__ = ["Usage", "match", "is_dunder", "CONSTRUCTOR", "client_files",
           "library_blobs", "read_source", "notebook_source", "blob_sha",
           "in_env", "ENV_DIRS", "KEEP_SUFFIX"]
