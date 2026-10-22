Use the `bd-python-repair` skill and run **Stage 2 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/10__r3/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

handoff: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/10__r3/stage1/handoff.json
target_client_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/10__r3/workspace
stage2_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/10__r3/stage2
sandbox_spec: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/10__r3/env/sandbox.json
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

The client is a git working tree whose HEAD is the original code. Validate the
handoff and run the preflight; locate affected code with the locator; extract
context; repair what is affected; update the dependency declarations; build the
new environment and run every validation command inside the sandbox; record a
disposition for every breaking change in repair_report.json and validate it.
Do not record a failure or an unverified check as a pass. Finally report the
dispositions, `git diff`, and the validation result.
