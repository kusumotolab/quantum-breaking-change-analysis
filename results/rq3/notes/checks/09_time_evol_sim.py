import contextlib, io, os, runpy, sys
import numpy as np
os.chdir("/w/run"); sys.path.insert(0, "/w"); sys.path.insert(0, "/w/run"); sys.argv = ["time_evol.py"]
import qiskit
import run.functions as F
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
opts = dict(box["o"]); opts["sim_times"] = np.array([0.0, 1.0, 2.5]); opts["n_shots"] = 20000
print("qiskit", qiskit.__version__, "| simulating the time_evol.py circuit at t = 0, 1.0, 2.5 with 20000 shots")
try:
    with contextlib.redirect_stdout(io.StringIO()):
        df = real(box["c"], opts)
    print(df[["vacuum_persistence_probability", "electric_energy"]].to_string())
except Exception as e:
    print("simulation failed:", type(e).__name__, str(e)[:300])
