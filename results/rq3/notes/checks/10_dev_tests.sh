# The developer's whole tests/ (migration_benchmark/subjects/10/after/tests, the new tests included),
# run on one side's code in a fresh container of the new environment. The tests/ directory was
# packed and inlined into the script that ran (scratchpad probe10g.sh); here it is copied in instead.
#   /w = the client's tree of the side (developer's after/, or a run's migrated workspace)
#   /dev_tests = migration_benchmark/subjects/10/after/tests
rm -rf /w/tests && cp -r /dev_tests /w/tests
cd /w && timeout 1500 python -m pytest -q -p no:cacheprovider tests 2>&1 | grep -E "^FAILED|^ERROR|passed|failed" | sed 's/ - .*//'
