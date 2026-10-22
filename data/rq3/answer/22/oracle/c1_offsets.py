"""C1 (S1, S3): bqm_induced_by and bqm_reduced_to (with keep_offset True and False) give the same
sub-BQMs as before the migration: linear and quadratic biases, and offset.

As results/rq3/notes/checks/22_offset_roof_duality.py: a 4-variable BQM and the sample
{a:1, b:0, c:1, d:0}. bqm_reduced_to(..., keep_offset=False) is not reached by the validation's
tests; before the migration it returned the sub-BQM with offset 0 (S3, which the developer left).
The type of the biases (object before, float64 after) is not compared, only their values.
"""
import warnings

warnings.simplefilter("ignore")
import dimod  # noqa: E402
from hybrid.utils import bqm_induced_by, bqm_reduced_to  # noqa: E402

bqm = dimod.BinaryQuadraticModel({"a": 1.0, "b": -1.0, "c": 0.5, "d": 2.0},
                                 {("a", "b"): 2.0, ("b", "c"): -1.5, ("c", "d"): 1.0, ("a", "d"): -0.5},
                                 3.0, "BINARY")
sample = {"a": 1, "b": 0, "c": 1, "d": 0}


def show(m):
    return {"linear": {str(k): float(v) for k, v in m.linear.items()},
            "quadratic": sorted([sorted(map(str, k)), float(v)] for k, v in m.quadratic.items()),
            "offset": float(m.offset)}


for keep in (True, False):
    observe("bqm_reduced_to(['a', 'b'], keep_offset=%s)" % keep,
            lambda: show(bqm_reduced_to(bqm, ["a", "b"], sample, keep_offset=keep)))
observe("bqm_induced_by(['a', 'b'])", lambda: show(bqm_induced_by(bqm, ["a", "b"], sample)))
