"""C6 (S18): the client's test of the entangled state (tests/utils_test.py::SubstatesTest::
test_entangled_state) passes, and fails when the factoring error says something else.

The test is run in this process twice: as it is, and with Cirq's factoring function made to raise
ValueError("an unrelated error") (a mutant; sub_state_vector and subwavefunction, wherever cirq and
cirq.linalg have them). A test that no longer looks at the message passes the mutant too.
"""
import contextlib
import io
import os

import cirq
import pytest

os.chdir("/w")
ARGS = ["-q", "-p", "no:cacheprovider", "-o", "addopts=", "tests/utils_test.py::SubstatesTest::test_entangled_state"]


def outcome():
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return int(pytest.main(list(ARGS)))


observe("test_entangled_state as it is (pytest exit code)", outcome)


def unrelated(*args, **kwargs):
    raise ValueError("an unrelated error")


for owner in (cirq, getattr(cirq, "linalg", None), getattr(getattr(cirq, "linalg", None), "transformations", None)):
    for name in ("sub_state_vector", "subwavefunction"):
        if owner is not None and hasattr(owner, name):
            setattr(owner, name, unrelated)
observe("test_entangled_state fails on another error", lambda: outcome() != 0)
