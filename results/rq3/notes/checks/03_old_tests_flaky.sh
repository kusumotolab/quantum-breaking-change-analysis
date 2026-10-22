# The developer's code (after/) with tests/local/test_simulation.py and test_backend.py as they were
# before the migration (no seed_transpiler), run 3 times in a fresh container of the new environment.
# The old test files were inlined into the script that ran (base64); here they are copied in instead.
#   /w = the developer's after/ tree; /old_tests = data/rq3/input/03/client/tests/local
cp /old_tests/test_simulation.py /old_tests/test_backend.py /w/tests/local/
cd /w && for i in 1 2 3; do python -m pytest -q -p no:cacheprovider -o addopts= tests/local/test_simulation.py tests/local/test_backend.py 2>&1 | grep -E "^FAILED|passed|failed" | sed 's/ - .*//'; done
# 2026-10-17: 2 failed (test_interpolated_cat, test_translation_plugin), 1 failed, all passed.
