"""C2 (S2): hstack_samplesets puts each variable's values in its own column when it joins sample
sets whose variables come in different orders, as before the migration.

Two sample sets of two samples each, one over (c, a), one over (b, d, a), are joined; what comes
back is read per variable, sample by sample.
"""
import warnings

warnings.simplefilter("ignore")
import dimod  # noqa: E402
from hybrid.utils import hstack_samplesets  # noqa: E402

one = dimod.SampleSet.from_samples(([[1, 0], [0, 1]], ["c", "a"]), "BINARY", energy=[0, 0])
two = dimod.SampleSet.from_samples(([[1, 1, 0], [0, 0, 1]], ["b", "d", "a"]), "BINARY", energy=[0, 0])
observe("hstack_samplesets(one, two)",
        lambda: [{str(k): int(v) for k, v in s.items()} for s in hstack_samplesets(one, two).samples()])
