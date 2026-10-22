"""C2 (S2): src/problems/factorization.py imports (it is on the main path: json_engine, parser and
generator import it), and the VQE module still imports (S1)."""
import importlib
import sys

sys.path.insert(0, "/w/src/algorithms/VQE")
for name in ("src.problems.factorization", "VQE"):
    observe("import " + name, lambda: importlib.import_module(name) is not None)
