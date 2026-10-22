"""C1 (S1): the table of simulated devices (utility/backends.py FAKE_PROVIDERS) still holds the same
devices: for each name, the class of the fake backend and its number of qubits."""
from utility.backends import FAKE_PROVIDERS

observe("FAKE_PROVIDERS", lambda: {k: [type(v).__name__, v.num_qubits] for k, v in FAKE_PROVIDERS.items()})
