Use the `bd-python-repair` skill and run **Stage 2 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/09__r2/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

handoff: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/09__r2/stage1/handoff.json
target_client_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/09__r2/workspace
stage2_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/09__r2/stage2
sandbox_spec: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/09__r2/env/sandbox.json
probe_dist: qiskit
dependency_policy: update
install_commands:
  - uv venv -q --clear /venv --python /usr/local/bin/python
  - uv pip install --no-deps --exclude-newer 2025-09-24T20:03:24-05:00 -r /locks/new.txt --find-links /tools/wheelhouse
validation_commands:
  - cd /w/run && python /w/run/state_prep.py
  - cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/test_circuit.py tests/test_conventions.py --deselect tests/test_conventions.py::test_matrix_element_data_are_valid_d_2_T1 --deselect tests/test_conventions.py::test_matrix_element_data_are_valid_d_3_2_T2 tests/test_electric_helper.py tests/test_givens.py tests/test_lattice_registers.py tests/test_parsed_lattice_result.py --deselect tests/test_parsed_lattice_result.py::test_inconsistent_boundary_conds_arg

The client is a git working tree whose HEAD is the original code. Validate the
handoff and run the preflight; locate affected code with the locator; extract
context; repair what is affected; update the dependency declarations; build the
new environment and run every validation command inside the sandbox; record a
disposition for every breaking change in repair_report.json and validate it.
Do not record a failure or an unverified check as a pass. Finally report the
dispositions, `git diff`, and the validation result.
