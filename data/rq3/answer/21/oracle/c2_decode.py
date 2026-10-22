"""C2 (S3): Model.decode_dimod_response turns a sampler's answer into (solution, broken constraints,
energy) per sample, lowest energy first, and keeps only the top k when asked.

The answer is dimod.ExactSolver's on the model's own BQM (every assignment). The eight energies
are all different (1.3, 1.1, -1.0, 0.7, 0.5, 3.1, -1.6, 2.5), so the order is unique.
"""
import dimod
from pyqubo import Constraint, Qbit

x, y, z = Qbit("x"), Qbit("y"), Qbit("z")
model = (1.1 * x - 2.3 * y + 0.7 * z + 1.7 * x * y
         + Constraint(1.3 * (x + z - 1) ** 2, label="xz")).compile()
answer = dimod.ExactSolver().sample(model.to_dimod_bqm())
observe("decode all", lambda: model.decode_dimod_response(answer))
observe("decode top 3", lambda: model.decode_dimod_response(answer, topk=3))
