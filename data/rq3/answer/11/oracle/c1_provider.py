"""C1 (S1): the provider module imports, NoisyGatesProvider can be made, and it still gives the
backend it exists to give (get_ibm_backend('fake_brisbane'))."""
from quantum_gates._qiskit_provider.ng_provider import NoisyGatesProvider

observe("NoisyGatesProvider()", lambda: type(NoisyGatesProvider()).__name__)
observe("get_ibm_backend('fake_brisbane')",
        lambda: type(NoisyGatesProvider().get_ibm_backend("fake_brisbane")).__name__)
