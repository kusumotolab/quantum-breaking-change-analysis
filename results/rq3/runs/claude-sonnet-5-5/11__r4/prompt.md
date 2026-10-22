Use the `bd-python-repair` skill and run **Stage 2 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/11__r4/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

handoff: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/11__r4/stage1/handoff.json
target_client_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/11__r4/workspace
stage2_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/11__r4/stage2
sandbox_spec: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/11__r4/env/sandbox.json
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

The client is a git working tree whose HEAD is the original code. Validate the
handoff and run the preflight; locate affected code with the locator; extract
context; repair what is affected; update the dependency declarations; build the
new environment and run every validation command inside the sandbox; record a
disposition for every breaking change in repair_report.json and validate it.
Do not record a failure or an unverified check as a pass. Finally report the
dispositions, `git diff`, and the validation result.
