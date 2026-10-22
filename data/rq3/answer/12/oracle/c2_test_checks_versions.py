"""C2 (S3, S4): the client's test of the recorded versions (test_trial.py, test_trial_context) imports,
passes, and still fails when the versions are not recorded.

The test is run in this process twice: as it is, and with Trial.add_version made to do nothing (a
mutant). A test whose assert was removed or weakened passes the mutant too.
"""
import contextlib
import io
import os
import sys

os.chdir("/w")
sys.path.insert(0, "/w/client")
import pytest  # noqa: E402
import purplecaffeine.core as core  # noqa: E402

ARGS = ["-q", "-p", "no:cacheprovider", "-o", "addopts=", "client/tests/test_trial.py", "-k", "test_trial_context"]


def outcome():
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return int(pytest.main(list(ARGS)))


observe("test_trial_context as it is (pytest exit code)", outcome)
real = core.Trial.add_version
core.Trial.add_version = lambda self, *args, **kwargs: None
observe("test_trial_context fails when nothing is recorded", lambda: outcome() != 0)
core.Trial.add_version = real
