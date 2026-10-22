# Task 16: qiskit 1.2.4 -> 2.1.1

Move this client from qiskit 1.2.4 to qiskit 2.1.1 and make the
validation commands pass in the new environment, with PyBDUpdater
(`bd-python-repair`, see `PyBDUpdater/README.md`).

- `client/`  the client's code
- `env/`     the new environment: `sandbox.json` for `sandbox.py up --spec` and
             `preflight.py --sandbox-spec`; it mounts `locks/` at /locks and `tools/` at /tools
- `inputs.json`  the tool's inputs, with paths relative to this directory

By hand: copy this directory out of the repository first (inside it, an agent can
reach the answers), make `client/` a git repository with one commit
(`git init && git add -A && git commit -m original`), clone Qiskit/qiskit with its
tags into `library/` and run Stage 1, or copy a frozen Stage 1 for
qiskit 1.2.4 -> 2.1.1 into `stage1/`; then run Stage 2:

```
Use bd-python-repair and run Stage 2 only.
handoff: stage1/handoff.json
target_client_dir: client
stage2_dir: stage2
sandbox_spec: env/sandbox.json
probe_dist: qiskit
dependency_policy: update
install_commands:
  - uv venv -q --clear /venv --python /usr/local/bin/python
  - uv pip install --no-deps --exclude-newer 2025-07-18T15:07:22-04:00 -r /locks/new.txt --find-links /tools/wheelhouse
  - uv pip install --no-deps -e /w
validation_commands:
  - cd /w && python -c "import cutqc2.core.cut_circuit"
  - cd /w && python -c "import cutqc2.core.dag"
  - cd /w && python -c "import cutqc2.io.h5"
  - cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/test_cudaq.py tests/test_cut_circuit.py --deselect tests/test_cut_circuit.py::test_cut_circuit_figure4_cut --deselect tests/test_cut_circuit.py::test_cut_circuit_figure4_to_file --deselect tests/test_cut_circuit.py::test_cut_circuit_find_cuts tests/test_dag.py tests/test_dynamic_definition.py tests/test_misc.py tests/test_qiskit_to_cudaq.py tests/test_reconstruction.py tests/test_subcircuit_combinations.py
```
