# Task 10: qiskit 1.3.1 -> 2.5.2

Move this client from qiskit 1.3.1 to qiskit 2.5.2 and make the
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
qiskit 1.3.1 -> 2.5.2 into `stage1/`; then run Stage 2:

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
  - uv pip install --no-deps --exclude-newer 2026-09-28T12:51:07+02:00 -r /locks/new.txt --find-links /tools/wheelhouse
  - SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 uv pip install --no-deps -e /w
  - uv pip install --exclude-newer 2026-09-28T12:51:07+02:00 -c /locks/new.txt pytest mock==5.1.0 requests-mock==1.10.0
validation_commands:
  - cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors
  - cd /w && python -c "import qiskit_alice_bob_provider.local.provider"
  - cd /w && python -c "import qiskit_alice_bob_provider.plugins.ab_asap"
  - cd /w && python -c "import qiskit_alice_bob_provider.plugins.sk_synthesis"
  - cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/local/test_backend.py tests/local/test_control_flow_operators.py tests/local/test_coupling_maps.py tests/local/test_instruction_durations.py tests/local/test_noise_model.py tests/local/test_proc_to_qiskit.py tests/local/test_provider.py tests/local/test_quantum_errors.py tests/local/test_readout_errors.py tests/local/test_scheduling.py --deselect tests/local/test_scheduling.py::test_unbound_parameter_delay_raises_transpiler_error --deselect tests/local/test_scheduling.py::test_unbound_parameter_duration_raises_transpiler_error tests/local/test_simulation.py tests/local/test_target.py tests/plugins/test_state_preparation.py tests/processor/serialization/test_interpolation.py tests/processor/test_custom_cat.py tests/processor/test_interpolated_cat.py tests/processor/test_logical_cat.py tests/processor/test_physical_cat.py tests/processor/test_utils.py tests/remote/test_api.py tests/remote/test_backend.py tests/remote/test_provider.py tests/remote/test_qir_to_qiskit.py tests/remote/test_version.py tests/test_custom_instructions.py
```
