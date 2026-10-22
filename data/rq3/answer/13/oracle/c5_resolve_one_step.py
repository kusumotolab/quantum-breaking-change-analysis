REC = False
# C5 (S4-S9, S11): with recursive=False, every object is resolved one step only (a -> b), as Cirq
# resolves its own gates. The rest is oracle/common_resolve.py (see "with" in oracle.json).
