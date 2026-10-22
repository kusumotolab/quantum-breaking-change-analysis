"""C2 (S2): main.py (the validation's program) computes the same wave fields with its three solvers
as before the migration; the 'local' one goes through the quantum circuits and the tomography whose
results S2 splits per circuit.

As results/rq3/notes/checks/20_wave_field.py: ForwardExperiment1D.run is wrapped to keep the
experiment, main() is run (its random seed is 0 in its settings), and every array under a field of
the experiment's data is compared (6 decimal places).
"""
import contextlib
import io
import logging
import sys

import numpy as np

sys.argv = ["main.py"]
logging.disable(logging.CRITICAL)
from simulation.experiment import ForwardExperiment1D  # noqa: E402
import main as M  # noqa: E402

cap = {}
real = ForwardExperiment1D.run


def run(self, *a, **k):
    out = real(self, *a, **k)
    cap["self"] = self
    return out


ForwardExperiment1D.run = run
with contextlib.redirect_stdout(io.StringIO()):
    M.main()
exp = cap["self"]
fields = {}


def walk(x, path, depth=0):
    if isinstance(x, np.ndarray):
        if x.dtype.kind in "fc" and ".field." in path:
            fields[path] = x
        elif x.dtype == object and depth < 4:
            for i, y in enumerate(x[:3]):
                walk(y, "%s[%d]" % (path, i), depth + 1)
    elif isinstance(x, dict) and depth < 4:
        for k, v in x.items():
            walk(v, "%s.%s" % (path, k), depth + 1)
    elif isinstance(x, (list, tuple)) and depth < 4 and x:
        try:
            walk(np.array(x, dtype=complex), path, depth + 1)
        except Exception:
            for i, y in enumerate(x[:3]):
                walk(y, "%s[%d]" % (path, i), depth + 1)
    elif hasattr(x, "__dict__") and depth < 3:
        for k, v in vars(x).items():
            walk(v, "%s.%s" % (path, k), depth + 1)


for idx, d in (exp.data.items() if isinstance(exp.data, dict) else enumerate(exp.data)):
    walk(d, "solver%s" % idx)
observe("the field arrays found", lambda: sorted(fields))
for path, x in sorted(fields.items()):
    observe(path, lambda: x)
