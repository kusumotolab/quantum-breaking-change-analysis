"""C1 (S1): cost_func_vqe still estimates the energy with the error of 1000 shots, as before the
migration (estimator.run(circuit, hamiltonian, theta, shots=1000)).

The model and the parameters are those of results/rq3/notes/checks/05_vqe_cost.py. The cost is
evaluated 200 times; what is observed:

- that each value is a number (float() of it works) and their mean is within 0.01 of the exact
  energy (about 7 standard errors of the mean of 200 such estimates);
- the spread, as the ratio of the standard deviation of the 200 values to sqrt(Var(H) / 1000),
  the standard deviation of a 1000-shot estimate, put in a class: "exact" (below 0.5),
  "like 1000 shots" (0.7 to 1.35), "noisier than 1000 shots" (above 1.35), "between" otherwise.
  The ratio of 200 values has a relative standard error of about 5 %, so a code with the
  original's spread (about 1.0) stays in its class.

Which classes are right is the criterion this check carries; see oracle.json.
"""
import sys

import numpy as np

sys.path.insert(0, "/w/src/algorithms/VQE")
import VQE as V  # noqa: E402
from qiskit.circuit.library import TwoLocal  # noqa: E402
from qiskit.quantum_info import Statevector  # noqa: E402

qubo = np.array([[-1.0, 2.0, 0.0], [0.0, -1.0, 2.0], [0.0, 0.0, -1.0]])
ising, offset = V.convert_qubo_to_ising(qubo)
circ = TwoLocal(3, "ry", "cz", insert_barriers=True, reps=1)
theta = [0.3, 1.1, -0.7, 0.5, 2.0, -1.3][: circ.num_parameters]
sv = Statevector(circ.assign_parameters(theta))
exact = sv.expectation_value(ising).real
one_shot_sd = np.sqrt((sv.expectation_value(ising @ ising).real - exact ** 2) / 1000)

vals = []


def draw():
    vals.extend(float(V.cost_func_vqe(theta, circ, ising)) for _ in range(200))
    return True


def spread():
    r = float(np.std(vals)) / one_shot_sd
    return ("exact" if r < 0.5 else "like 1000 shots" if 0.7 <= r <= 1.35
            else "noisier than 1000 shots" if r > 1.35 else "between")


observe("200 costs are numbers", draw)
observe("mean within 0.01 of the exact energy", lambda: abs(float(np.mean(vals)) - exact) < 0.01)
observe("spread", spread)
