# Task 05: qiskit 1.4.3 -> 2.5.0

Move this client from qiskit 1.4.3 to qiskit 2.5.0 and make the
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
qiskit 1.4.3 -> 2.5.0 into `stage1/`; then run Stage 2:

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
  - uv pip install --no-deps --exclude-newer 2026-07-08T08:11:10Z -r /locks/new.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
  - uv pip install --no-deps -e /w
validation_commands:
  - cd /w/src/algorithms/VQE && python -c "import VQE"
  - cd /w && python -m pytest -q -p no:cacheprovider -o addopts= src/tests/unit/test_optional_dependency_fallbacks.py src/tests/unit/test_recommender_metadata_fallback.py
```
