import sys
import numpy as np
sys.path.insert(0, "/w/src/algorithms/VQE")
import VQE as V
from qiskit.circuit.library import TwoLocal
from qiskit.quantum_info import Statevector

qubo = np.array([[-1.0, 2.0, 0.0], [0.0, -1.0, 2.0], [0.0, 0.0, -1.0]])
ising, offset = V.convert_qubo_to_ising(qubo)
circ = TwoLocal(3, "ry", "cz", insert_barriers=True, reps=1)
theta = [0.3, 1.1, -0.7, 0.5, 2.0, -1.3][: circ.num_parameters]
sv = Statevector(circ.assign_parameters(theta))
exact = sv.expectation_value(ising).real
var = sv.expectation_value(ising @ ising).real - exact ** 2
print(f"ising = {ising.to_list()}; exact <H> = {exact:.6f}; Var(H) = {var:.6f}; sqrt(Var/1000) = {np.sqrt(var / 1000):.6f}")
try:
    vals = [V.cost_func_vqe(theta, circ, ising) for _ in range(200)]
    print(f"cost_func_vqe x200: type {type(vals[0]).__name__}, mean {np.mean(vals):.6f}, std {np.std(vals):.6f}, "
          f"min {np.min(vals):.6f}, max {np.max(vals):.6f}")
except Exception as e:
    print("cost_func_vqe failed:", type(e).__name__, str(e)[:300])
try:
    np.random.seed(0)
    out = V.vqe_optimization(qubo, 1)
    e = Statevector(circ.assign_parameters(out["theta"])).expectation_value(ising).real
    print(f"vqe_optimization: minimum_objective_value {float(out['minimum_objective_value']):.6f}, exact <H> at its theta {e:.6f}")
except Exception as ex:
    print("vqe_optimization failed:", type(ex).__name__, str(ex)[:300])
