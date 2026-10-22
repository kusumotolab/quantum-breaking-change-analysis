"""C1 (S1): the device that main.py asks for (get_device(sim_local, wires=wires), with nothing
else, at lines 83 and 185) computes expectation values exactly, as before the migration.

expval(PauliZ(0)) after RX(0.7) is evaluated three times: exact computation gives the same
cos(0.7) each time; a device that samples (finite shots) gives three values that differ from it.
"""
import pennylane as qml

import main

dev = main.get_device(True, wires=2)


@qml.qnode(dev)
def f(x):
    qml.RX(x, wires=0)
    return qml.expval(qml.PauliZ(0))


observe("expval(PauliZ) after RX(0.7), three times", lambda: [float(f(0.7)) for _ in range(3)])
