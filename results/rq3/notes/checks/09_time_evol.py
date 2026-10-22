import contextlib, io, os, runpy, sys
os.chdir("/w/run"); sys.path.insert(0, "/w"); sys.path.insert(0, "/w/run"); sys.argv = ["time_evol.py"]
import qiskit
import run.functions as F
box = {}
class Stop(Exception):
    pass
def stop(circuit, script_options):
    box["c"] = circuit
    raise Stop
F.run_circuit_simulations = stop
try:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        runpy.run_path("/w/run/time_evol.py", run_name="__main__")
except Stop:
    pass
c = box["c"]
ops = dict(sorted(c.count_ops().items(), key=lambda kv: -kv[1]))
print("qiskit", qiskit.__version__, "| time_evol.py circuit after line 66: qubits", c.num_qubits)
print("mcx gates left:", sorted(k for k in ops if k.startswith("mcx")) or "none")
print("cx", ops.get("cx"), "| ops", ops)
