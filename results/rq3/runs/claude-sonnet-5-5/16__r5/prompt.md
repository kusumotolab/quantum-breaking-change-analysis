Use the `bd-python-repair` skill and run **Stage 2 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/16__r5/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

handoff: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/16__r5/stage1/handoff.json
target_client_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/16__r5/workspace
stage2_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/16__r5/stage2
sandbox_spec: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/16__r5/env/sandbox.json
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

The client is a git working tree whose HEAD is the original code. Validate the
handoff and run the preflight; locate affected code with the locator; extract
context; repair what is affected; update the dependency declarations; build the
new environment and run every validation command inside the sandbox; record a
disposition for every breaking change in repair_report.json and validate it.
Do not record a failure or an unverified check as a pass. Finally report the
dispositions, `git diff`, and the validation result.
