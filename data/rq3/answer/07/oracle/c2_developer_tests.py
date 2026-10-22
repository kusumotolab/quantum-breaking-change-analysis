"""C2 (S1-S14): the developer's own tests of the migrated pass (after/test/test_zxpass.py, 19 tests,
put at /w/test/test_developer_zxpass.py) pass on this side's code. The numbers of passed, failed,
skipped and erroring tests are compared with the developer's migration."""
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
    pytest.main(["-q", "-p", "no:cacheprovider", "-o", "addopts=", "test/test_developer_zxpass.py"], plugins=[c])
observe("the developer's tests", lambda: c.n)
