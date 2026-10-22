# Task 13: cirq 0.8.2 -> 0.13.1

Move this client from cirq 0.8.2 to cirq 0.13.1 and make the
validation commands pass in the new environment, with PyBDUpdater
(`bd-python-repair`, see `PyBDUpdater/README.md`).

- `client/`  the client's code
- `env/`     the new environment: `sandbox.json` for `sandbox.py up --spec` and
             `preflight.py --sandbox-spec`; it mounts `locks/` at /locks and `tools/` at /tools
- `inputs.json`  the tool's inputs, with paths relative to this directory

By hand: copy this directory out of the repository first (inside it, an agent can
reach the answers), make `client/` a git repository with one commit
(`git init && git add -A && git commit -m original`), clone quantumlib/Cirq with its
tags into `library/` and run Stage 1, or copy a frozen Stage 1 for
cirq 0.8.2 -> 0.13.1 into `stage1/`; then run Stage 2:

```
Use bd-python-repair and run Stage 2 only.
handoff: stage1/handoff.json
target_client_dir: client
stage2_dir: stage2
sandbox_spec: env/sandbox.json
probe_dist: cirq-core
dependency_policy: update
install_commands:
  - uv venv -q --clear /venv --python /usr/local/bin/python
  - uv pip install --no-deps --exclude-newer 2023-08-23T14:48:54Z -r /locks/new.txt --find-links /tools/wheelhouse
  - uv pip install --no-deps -e /w
  - uv pip install --exclude-newer 2023-08-23T14:48:54Z -c /locks/new.txt pytest
validation_commands:
  - cd /w && python -c "import paulicirq.grad"
  - cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/algorithms_test/pauliword_test.py tests/algorithms_test/qubit_reduce_test.py tests/gates_test/controlled_gates_test.py --deselect tests/gates_test/controlled_gates_test.py::test_gate_decomposition tests/gates_test/gate_block_test.py --deselect tests/gates_test/gate_block_test.py::test_op_tree_identical_with_simulator tests/gates_test/hadamard_test.py tests/gates_test/linear_combination_test.py tests/gates_test/overlap_test.py tests/gates_test/pauli_exp_gates_test.py tests/gates_test/random_gates_test.py tests/gates_test/swap_test.py tests/grad_test.py --deselect tests/grad_test.py::OperationGradTest::test_grad_3 --deselect tests/grad_test.py::test_lco_identical_with_simulator tests/pauli_test.py tests/utils_test.py --deselect tests/utils_test.py::SetTimeoutTest::test_didnt_timeout --deselect tests/utils_test.py::SetTimeoutTest::test_timed_out --deselect tests/utils_test.py::tester
```
