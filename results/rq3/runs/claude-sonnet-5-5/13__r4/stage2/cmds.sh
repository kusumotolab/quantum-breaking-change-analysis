INSTALL=(
"uv venv -q --clear /venv --python /usr/local/bin/python"
"uv pip install --no-deps --exclude-newer 2023-08-23T14:48:54Z -r /locks/new.txt --find-links /tools/wheelhouse"
"uv pip install --no-deps -e /w"
"uv pip install --exclude-newer 2023-08-23T14:48:54Z -c /locks/new.txt pytest"
)
VAL=(
'cd /w && python -c "import paulicirq.grad"'
'cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/algorithms_test/pauliword_test.py tests/algorithms_test/qubit_reduce_test.py tests/gates_test/controlled_gates_test.py --deselect tests/gates_test/controlled_gates_test.py::test_gate_decomposition tests/gates_test/gate_block_test.py --deselect tests/gates_test/gate_block_test.py::test_op_tree_identical_with_simulator tests/gates_test/hadamard_test.py tests/gates_test/linear_combination_test.py tests/gates_test/overlap_test.py tests/gates_test/pauli_exp_gates_test.py tests/gates_test/random_gates_test.py tests/gates_test/swap_test.py tests/grad_test.py --deselect tests/grad_test.py::OperationGradTest::test_grad_3 --deselect tests/grad_test.py::test_lco_identical_with_simulator tests/pauli_test.py tests/utils_test.py --deselect tests/utils_test.py::SetTimeoutTest::test_didnt_timeout --deselect tests/utils_test.py::SetTimeoutTest::test_timed_out --deselect tests/utils_test.py::tester'
)
