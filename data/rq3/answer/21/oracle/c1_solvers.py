"""C1 (S1, S2): solve_qubo and solve_ising return the lowest-energy sample as {label: value}.

neal's annealing is random, so it is swapped for dimod.ExactSolver (every assignment), which
makes the answer unique. The labels are registered in an order (z, x, y) that is not their sorted
order, so pairing the sample's columns with the wrong labels moves the values.
"""
import dimod
import neal


class Exact(object):
    def __init__(self, *args, **kwargs):
        pass

    def sample_qubo(self, Q, **kwargs):
        return dimod.ExactSolver().sample_qubo(Q)

    def sample_ising(self, h, J, **kwargs):
        return dimod.ExactSolver().sample_ising(h, J)

    def sample(self, bqm, **kwargs):
        return dimod.ExactSolver().sample(bqm)


neal.SimulatedAnnealingSampler = Exact
from pyqubo import solve_ising, solve_qubo  # noqa: E402  (after the swap, so a from-import gets it too)

# the minimum is z=1, x=0, y=1 (energy -2), and no other assignment reaches it
Q = {("z", "z"): -1.0, ("x", "x"): 2.0, ("y", "y"): -1.0, ("z", "x"): 1.5, ("x", "y"): -0.5}
observe("solve_qubo", lambda: solve_qubo(Q))
# the minimum is z=-1, x=+1, y=-1 (energy -2.7)
h, J = {"z": 1.0, "x": -1.0, "y": 0.5}, {("z", "x"): 0.2}
observe("solve_ising", lambda: solve_ising(h, J))
