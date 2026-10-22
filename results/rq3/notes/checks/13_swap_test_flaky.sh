# swap_test.py and overlap/hadamard tests, 8 times each, on this side
cd /w && for i in 1 2 3 4 5 6 7 8; do python -m pytest -q -p no:cacheprovider -o addopts= tests/gates_test/swap_test.py 2>&1 | grep -E "passed|failed" | tail -1; done
# 2026-10-17: developer's code 1 failure in 8 (test_unequal); original x 0.8.2 and Sonnet r3 8 of 8 passed.
