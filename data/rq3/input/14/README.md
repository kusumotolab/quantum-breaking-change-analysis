# Task 14: pennylane 0.30.0 -> 0.31.0

Move this client from pennylane 0.30.0 to pennylane 0.31.0 and make the
validation commands pass in the new environment, with PyBDUpdater
(`bd-python-repair`, see `PyBDUpdater/README.md`).

- `client/`  the client's code
- `env/`     the new environment: `sandbox.json` for `sandbox.py up --spec` and
             `preflight.py --sandbox-spec`; it mounts `locks/` at /locks and `tools/` at /tools
- `inputs.json`  the tool's inputs, with paths relative to this directory

By hand: copy this directory out of the repository first (inside it, an agent can
reach the answers), make `client/` a git repository with one commit
(`git init && git add -A && git commit -m original`), clone PennyLaneAI/pennylane with its
tags into `library/` and run Stage 1, or copy a frozen Stage 1 for
pennylane 0.30.0 -> 0.31.0 into `stage1/`; then run Stage 2:

```
Use bd-python-repair and run Stage 2 only.
handoff: stage1/handoff.json
target_client_dir: client
stage2_dir: stage2
sandbox_spec: env/sandbox.json
probe_dist: pennylane
dependency_policy: update
install_commands:
  - uv venv -q --clear /venv --python /usr/local/bin/python
  - uv pip install --no-deps --exclude-newer 2023-07-17T13:24:24-07:00 -r /locks/new.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
validation_commands:
  - cd /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE && python /tools/nb2py.py /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb /tmp/nb.py && python /tmp/nb.py
```
