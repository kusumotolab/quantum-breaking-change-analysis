# The oracle's prelude (pybd_eval/oracle_prelude.py). scripts/rq3/run_oracle.py puts it before every
# check script of data/rq3/answer/<task>/oracle/ and runs the two in the side's container, with the
# side's Python (3.7 for the oldest subjects, so nothing newer than 3.7 here).
#
# A check calls observe(name, fn) for each thing it looks at; at exit the observations are printed
# as one line, "ORACLE {json}", which the runner compares with the reference side's.
import atexit as _atexit
import json as _json

_OBS = {}


def canon(v):
    """A value as JSON that compares the same way on every side: floats rounded to 6 places,
    numpy scalars and arrays as Python, a complex number as [real, imaginary], tuples as lists,
    sets sorted, and a dict whose keys are not
    all strings as a sorted list of [key, value] (so a key's own order, ('x', 'y') or ('y', 'x'),
    is kept). An int and the same float are equal (0 == 0.0), as they are in Python."""
    if hasattr(v, "tolist") and not isinstance(v, (str, bytes)):
        v = v.tolist()
    if v is None or isinstance(v, (bool, str, int)):
        return v
    if isinstance(v, float):
        r = round(v, 6)
        return 0.0 if r == 0 else r
    if isinstance(v, complex):
        return [canon(v.real), canon(v.imag)]
    if isinstance(v, dict):
        if all(isinstance(k, str) for k in v):
            return {k: canon(x) for k, x in v.items()}
        return sorted(([canon(k), canon(x)] for k, x in v.items()), key=repr)
    if isinstance(v, (set, frozenset)):
        return sorted((canon(x) for x in v), key=repr)
    if isinstance(v, (list, tuple)):
        return [canon(x) for x in v]
    return repr(v)


def observe(name, fn):
    """Record canon(fn()); if fn raises, the exception's type is the observation (its message
    varies with the library's version)."""
    try:
        _OBS[name] = canon(fn())
    except Exception as e:
        _OBS[name] = {"raised": type(e).__name__}


@_atexit.register
def _emit():
    print("ORACLE " + _json.dumps(_OBS, sort_keys=True), flush=True)

# ---- the check ----
