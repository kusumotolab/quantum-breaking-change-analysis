"""C1 (S1): the notebook's grouping cell splits the H2 Hamiltonian into the same qubit-wise
commuting groups, with the same coefficients.

The notebook is run whole, as the validation runs it (nb2py), and the two names the cell defines,
groups and coeffs, are read at the end. An observable is compared as it prints without the
measurement it was last used in: one of h.ops that a QNode has already measured prints as
expval(...), so a cell that groups those very objects (h.compute_grouping and h.grouping_indices)
would otherwise differ from group_observables, which makes new ones (2026-10-22).
"""
import os
import re
import runpy
import subprocess

NB_DIR = "/w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE"
subprocess.run(["python", "/tools/nb2py.py", NB_DIR + "/3_Hydrogen_Molecule_geometry_with_VQE.ipynb",
                "/tmp/oracle_nb.py"], check=True)
os.chdir(NB_DIR)
ns = runpy.run_path("/tmp/oracle_nb.py", run_name="__main__")


def name(o):
    return re.sub(r"^(?:expval|var|sample|probs)\((.*)\)$", r"\1", repr(o))


observe("groups", lambda: [[name(o) for o in g] for g in ns["groups"]])
observe("coeffs", lambda: ns["coeffs"])
