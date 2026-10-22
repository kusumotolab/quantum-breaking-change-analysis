"""C2 (S7-S19): the client's tests (the validation runs them all) are still all there and pass: the
numbers of passed, failed, skipped and erroring tests. Skipping a test class (as the developer did
with TestINEQR) or deleting a test changes them.
"""
import contextlib
import io
import os

import pytest

os.chdir("/w")


class Count:
    def __init__(self):
        self.n = {"passed": 0, "failed": 0, "skipped": 0, "error": 0}

    def pytest_runtest_logreport(self, report):
        if report.when == "call" or report.outcome != "passed":
            key = "error" if report.when != "call" and report.outcome == "failed" else report.outcome
            self.n[key] = self.n.get(key, 0) + 1


c = Count()
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    pytest.main(["-q", "-p", "no:cacheprovider", "-o", "addopts="], plugins=[c])
observe("client tests", lambda: c.n)
