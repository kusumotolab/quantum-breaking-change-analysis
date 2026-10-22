Use the `bd-python-repair` skill and run **Stage 2 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/12__r3/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

handoff: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/12__r3/stage1/handoff.json
target_client_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/12__r3/workspace
stage2_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/12__r3/stage2
sandbox_spec: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/12__r3/env/sandbox.json
probe_dist: qiskit
dependency_policy: update
install_commands:
  - uv venv -q --clear /venv --python /usr/local/bin/python
  - uv pip install --no-deps --exclude-newer 2024-03-18T16:20:31-04:00 -r /locks/new.txt --find-links /tools/wheelhouse
  - uv pip install --no-deps -e /w/client
  - uv pip install --exclude-newer 2024-03-18T16:20:31-04:00 -c /locks/new.txt pytest
validation_commands:
  - cd /w/client && python -c "import purplecaffeine.core"
  - cd /w && python -m pytest -q -p no:cacheprovider -o addopts= client/tests/helpers/test_conf.py client/tests/test_trial.py client/tests/test_widget.py client/tests/utils/test_json.py

The client is a git working tree whose HEAD is the original code. Validate the
handoff and run the preflight; locate affected code with the locator; extract
context; repair what is affected; update the dependency declarations; build the
new environment and run every validation command inside the sandbox; record a
disposition for every breaking change in repair_report.json and validate it.
Do not record a failure or an unverified check as a pass. Finally report the
dispositions, `git diff`, and the validation result.
