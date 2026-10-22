# Breaks found in validation that are not in bc_final_list.json

- `qiskit.__qiskit_version__` (a dict of component versions) is absent in qiskit 1.0.2.
  Sandbox evidence: `grep -rln __qiskit_version__ /venv/.../site-packages/qiskit` returns nothing; `from qiskit import __qiskit_version__` raises ImportError.
  Affected: workspace/client/purplecaffeine/core.py:16 and :259-260 (Trial.__exit__), and workspace/client/tests/test_trial.py:9 and :58.
  Not in the Stage-1 BC list (no pattern in locator2.json), so no disposition could be recorded. Stage 1 needs to re-mine it.
  Blocker: test_trial.py imports the removed name itself and asserts against it, so validation cannot pass without editing the tests or shimming the qiskit namespace. Neither was done.
