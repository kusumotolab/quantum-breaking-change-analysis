# Task 06: qiskit 0.41.0 -> 1.1.0

Move this client from qiskit 0.41.0 to qiskit 1.1.0 and make the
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
qiskit 0.41.0 -> 1.1.0 into `stage1/`; then run Stage 2:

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
  - uv pip install --no-deps --exclude-newer 2024-06-12T21:32:51+08:00 -r /locks/new.txt --find-links /tools/wheelhouse
validation_commands:
  - cd /w/hamiltonian && python -c "import h2"
  - cd /w/hamiltonian && python -c "import kagome"
  - cd /w/vqe && python -c "import custom_vqe"
  - cd /w && python main.py search=h2 search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2
  - cd /w && python main.py search=kagome search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2
```
