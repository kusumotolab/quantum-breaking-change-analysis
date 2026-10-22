"""C1 (S1, S2): a Trial used with `with` still records the version of Qiskit when it exits, as one
[name, version] pair per package (not one per character of a version string).

As results/rq3/notes/checks/12_trial_versions.py: a LocalStorage in a fresh folder, a Trial with
one metric, and its versions after the `with`. What is observed is not the list itself (before
the migration it held nine packages of the Qiskit metapackage, which 1.0 no longer has), but that
an entry carries the installed qiskit's own version, and that every name is longer than a letter.
"""
import sys
import tempfile

sys.path.insert(0, "/w/client")
import qiskit  # noqa: E402
from purplecaffeine.core import LocalStorage, Trial  # noqa: E402

box = {}


def run():
    with Trial(name="t", storage=LocalStorage(tempfile.mkdtemp()), uuid="u1") as trial:
        trial.add_metric("m", 1)
    box["v"] = trial.versions
    return True


observe("the trial exits", run)
observe("qiskit's version is recorded", lambda: any(v == qiskit.__version__ for _, v in box["v"]))
observe("every name is longer than a letter", lambda: all(len(str(k)) > 1 for k, _ in box["v"]))
