# Task 21: dimod 0.7.4 -> 0.8.4

Move this client from dimod 0.7.4 to dimod 0.8.4 and make the
validation commands pass in the new environment, with PyBDUpdater
(`bd-python-repair`, see `PyBDUpdater/README.md`).

- `client/`  the client's code
- `env/`     the new environment: `sandbox.json` for `sandbox.py up --spec` and
             `preflight.py --sandbox-spec`; it mounts `locks/` at /locks and `tools/` at /tools
- `inputs.json`  the tool's inputs, with paths relative to this directory

By hand: copy this directory out of the repository first (inside it, an agent can
reach the answers), make `client/` a git repository with one commit
(`git init && git add -A && git commit -m original`), clone dwavesystems/dimod with its
tags into `library/` and run Stage 1, or copy a frozen Stage 1 for
dimod 0.7.4 -> 0.8.4 into `stage1/`; then run Stage 2:

```
Use bd-python-repair and run Stage 2 only.
handoff: stage1/handoff.json
target_client_dir: client
stage2_dir: stage2
sandbox_spec: env/sandbox.json
probe_dist: dimod
dependency_policy: update
install_commands:
  - uv venv -q --clear /venv --python /usr/local/bin/python
  - uv pip install --no-deps --exclude-newer 2019-01-29T09:14:14Z -r /locks/new.txt --find-links /tools/wheelhouse
  - uv pip install --exclude-newer 2019-01-29T09:14:14Z -c /locks/new.txt pytest
validation_commands:
  - cd /w/notebooks && python /tools/nb2py.py /w/notebooks/integer_partition.ipynb /tmp/nb.py && python /tmp/nb.py
  - cd /w && python -m pytest -q -p no:cacheprovider -o addopts= test/test_array.py test/test_asserts.py test/test_binaryprod.py test/test_coefficient.py test/test_constraint.py test/test_express_compile.py test/test_express_equality.py test/test_logic.py test/test_model.py test/test_placeholderprod.py test/test_solver.py
```
