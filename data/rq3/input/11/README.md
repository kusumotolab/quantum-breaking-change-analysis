# Task 11: qiskit 1.2.0 -> 2.0.0

Move this client from qiskit 1.2.0 to qiskit 2.0.0 and make the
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
qiskit 1.2.0 -> 2.0.0 into `stage1/`; then run Stage 2:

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
  - uv pip install --no-deps --exclude-newer 2025-05-23T11:34:06+02:00 -r /locks/new.txt --find-links /tools/wheelhouse
  - uv pip install --no-deps -e /w
validation_commands:
  - cd /w && python -c "import quantum_gates._qiskit_provider.ng_provider"
  - cd /w && python -c "import quantum_gates._utility.simulations_utility"
  - cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/gates/test_gates.py --deselect tests/gates/test_gates.py::test_gates_speed_ tests/gates/test_integrator.py --deselect tests/gates/test_integrator.py::test_integrator_caching tests/gates/test_pulse.py tests/simulation/test_backend.py --deselect tests/simulation/test_backend.py::test_one_backend_is_faster_than_efficient_backend --deselect "tests/simulation/test_backend.py::test_backend_performance_just_fail_and_print[" tests/simulation/test_circuit.py tests/utility/test_device_parameters.py::test_device_parameters_check_T1_and_T2_times_bad tests/utility/test_device_parameters.py::test_device_parameters_check_T1_and_T2_times_bad_with_exception tests/utility/test_device_parameters.py::test_device_parameters_get_as_tuple tests/utility/test_device_parameters.py::test_device_parameters_get_as_tuple_sizes tests/utility/test_device_parameters.py::test_device_parameters_get_as_tuple_type tests/utility/test_device_parameters.py::test_device_parameters_is_complete tests/utility/test_device_parameters.py::test_device_parameters_is_complete_while_it_is_not tests/utility/test_device_parameters.py::test_device_parameters_load_from_json tests/utility/test_device_parameters.py::test_device_parameters_load_from_texts tests/utility/test_device_parameters.py::test_device_parameters_load_from_texts_with_invalid_input tests/utility/test_device_parameters.py::test_load_device_parameters_is_equal tests/utility/test_simulation_utility.py
```
