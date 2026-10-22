# Task 09: qiskit 1.4.4 -> 2.2.0

Move this client from qiskit 1.4.4 to qiskit 2.2.0 and make the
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
qiskit 1.4.4 -> 2.2.0 into `stage1/`; then run Stage 2:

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
  - uv pip install --no-deps --exclude-newer 2025-09-24T20:03:24-05:00 -r /locks/new.txt --find-links /tools/wheelhouse
validation_commands:
  - cd /w/run && python /w/run/state_prep.py
  - cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/test_circuit.py tests/test_conventions.py --deselect tests/test_conventions.py::test_matrix_element_data_are_valid_d_2_T1 --deselect tests/test_conventions.py::test_matrix_element_data_are_valid_d_3_2_T2 tests/test_electric_helper.py tests/test_givens.py tests/test_lattice_registers.py tests/test_parsed_lattice_result.py --deselect tests/test_parsed_lattice_result.py::test_inconsistent_boundary_conds_arg
```
