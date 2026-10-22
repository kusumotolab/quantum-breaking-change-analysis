import contextlib, hashlib, io, logging, sys
import numpy as np
sys.argv = ["main.py"]
logging.disable(logging.CRITICAL)
from simulation.experiment import ForwardExperiment1D
import main as M
cap = {}
orig = ForwardExperiment1D.run
def run(self, *a, **k):
    out = orig(self, *a, **k); cap["self"] = self; return out
ForwardExperiment1D.run = run
with contextlib.redirect_stdout(io.StringIO()):
    M.main()
exp = cap["self"]
def walk(x, path, depth=0):
    if isinstance(x, np.ndarray):
        if x.dtype.kind in "fc":
            r = np.round(np.asarray(x, dtype=complex), 6)
            if ".field." in path:
                print(f"{path}: shape {x.shape} hash {hashlib.sha1(r.tobytes()).hexdigest()[:10]} last row {np.round(x.reshape(x.shape[0], -1)[-1].real, 6).tolist()}")
        elif x.dtype == object and depth < 4:
            for i, y in enumerate(x[:3]):
                walk(y, f"{path}[{i}]", depth + 1)
    elif isinstance(x, dict) and depth < 4:
        for k, v in x.items():
            walk(v, f"{path}.{k}", depth + 1)
    elif isinstance(x, (list, tuple)) and depth < 4 and x:
        try:
            a = np.array(x, dtype=complex)
            walk(a, path, depth + 1)
        except Exception:
            for i, y in enumerate(x[:3]):
                walk(y, f"{path}[{i}]", depth + 1)
    elif hasattr(x, "__dict__") and depth < 3:
        for k, v in vars(x).items():
            walk(v, f"{path}.{k}", depth + 1)
print("data type:", type(exp.data).__name__)
for idx, d in (exp.data.items() if isinstance(exp.data, dict) else enumerate(exp.data)):
    walk(d, f"solver{idx}")
