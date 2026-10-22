import warnings
warnings.simplefilter("ignore")
import dimod, hybrid
from hybrid.utils import bqm_reduced_to, bqm_induced_by
bqm = dimod.BinaryQuadraticModel({"a": 1.0, "b": -1.0, "c": 0.5, "d": 2.0},
                                 {("a", "b"): 2.0, ("b", "c"): -1.5, ("c", "d"): 1.0, ("a", "d"): -0.5}, 3.0, "BINARY")
sample = {"a": 1, "b": 0, "c": 1, "d": 0}
def show(m):
    return f"linear {dict(sorted(m.linear.items()))} quadratic {dict(sorted((tuple(sorted(k)), v) for k, v in m.quadratic.items()))} offset {m.offset}"
for keep in (True, False):
    try:
        print(f"bqm_reduced_to(['a','b'], keep_offset={keep}): {show(bqm_reduced_to(bqm, ['a', 'b'], sample, keep_offset=keep))}")
    except Exception as e:
        print(f"bqm_reduced_to(['a','b'], keep_offset={keep}): {type(e).__name__}: {str(e)[:120]}")
try:
    m = bqm_induced_by(bqm, ["a", "b"], sample)
    print(f"bqm_induced_by(['a','b']): dtype {getattr(m, 'dtype', '-')} {show(m)}")
except Exception as e:
    print(f"bqm_induced_by: {type(e).__name__}: {str(e)[:120]}")
for strict in (True, False):
    try:
        st = hybrid.State.from_sample(sample, bqm)
        out = hybrid.RoofDualityDecomposer(sampling_mode=strict).run(st).result()
        print(f"RoofDualityDecomposer(sampling_mode={strict}): subproblem variables {sorted(out.subproblem.variables)} fixed sample {dict(sorted(out.samples.first.sample.items()))}")
    except Exception as e:
        print(f"RoofDualityDecomposer(sampling_mode={strict}): {type(e).__name__}: {str(e)[:150]}")
