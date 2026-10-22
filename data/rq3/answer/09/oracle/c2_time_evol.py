"""C2 (S1, S2): the client's other program, run/time_evol.py (not run by the validation), still
simulates its circuit with Aer, which knows no mcx_vchain* gate and no rccx.

As results/rq3/notes/checks/09_time_evol_sim.py: the program is run up to its call of
run_circuit_simulations, and the circuit is simulated at t = 0 and t = 1.0 with 2000 shots. At
t = 0 the vacuum persistence probability is 1 exactly; at t = 1.0 it is sampled, so only that it
is a probability is observed.
"""
import contextlib
import io
import os
import runpy
import sys

import numpy as np

os.chdir("/w/run")
sys.path.insert(0, "/w")
sys.path.insert(0, "/w/run")
sys.argv = ["time_evol.py"]
import run.functions as F  # noqa: E402

real = F.run_circuit_simulations
box = {}


class Stop(Exception):
    pass


def stop(circuit, script_options):
    box["c"], box["o"] = circuit, script_options
    raise Stop


F.run_circuit_simulations = stop
try:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        runpy.run_path("/w/run/time_evol.py", run_name="__main__")
except Stop:
    pass
opts = dict(box["o"])
opts["sim_times"] = np.array([0.0, 1.0])
opts["n_shots"] = 2000
out = {}


def simulate():
    with contextlib.redirect_stdout(io.StringIO()):
        out["p"] = [float(v) for v in real(box["c"], opts)["vacuum_persistence_probability"]]
    return True


observe("the simulation runs", simulate)
observe("vacuum persistence at t = 0", lambda: out["p"][0])
observe("vacuum persistence at t = 1.0 is a probability", lambda: 0.0 <= out["p"][1] <= 1.0)
