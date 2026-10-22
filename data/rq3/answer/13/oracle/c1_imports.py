"""C1 (S1, S2, S3): the three gate modules that annotated with cirq.TrialResult import, and
paulicirq.grad (the validation's import) with them."""
import importlib

for name in ("paulicirq.gates.hadamard_test_gate", "paulicirq.gates.overlap_test_gate",
             "paulicirq.gates.swap_test_gate", "paulicirq.grad"):
    observe("import " + name, lambda: importlib.import_module(name) is not None)
