import json
import sys

report_path = sys.argv[1]
r = json.load(open(report_path))

HU = "hybrid/utils.py"
DEPS = ["requirements.txt", "setup.py"]
LOC_PASS = "stage2/locations.json: pattern hits"

NOT_FOUND = "text search over workspace (excl. .git) found no use of the removed name; locator 0 hits"

disp = {}

def put(bc, status, hits, files, evidence, notes):
    disp[bc] = dict(status=status, hit_count=hits, changed_files=files, evidence=evidence, notes=notes)

put(0, "not_found", 0, [], [NOT_FOUND],
    "dimod.meta / SamplerABCMeta / samplemixinmethod not referenced by the client.")
put(1, "not_found", 0, [], [NOT_FOUND],
    "LockableDict not referenced by the client.")
put(2, "not_found", 0, [], [NOT_FOUND],
    "lockable_method not referenced by the client.")
put(3, "not_found", 0, [], [NOT_FOUND],
    "SampleSet.is_writeable setter not used by the client.")
put(4, "not_found", 0, [], [NOT_FOUND],
    "SampleSet.is_writeable getter not used by the client.")
put(5, "unaffected", 1, [], [
    "stage2/locations.json: hybrid/composers.py:374 read dimod.SampleSet.info",
    "hybrid/composers.py:374 is `ss2 = dimod.SampleSet(record, variables, ss2.info, ss2.vartype)`",
],
    "The only located read of .info passes the dict through to a constructor; no is_writeable attribute access, so the 0.10.6 plain-dict change does not break it.")
put(6, "not_found", 0, [], [NOT_FOUND],
    "AdjArrayBQM not referenced by the client.")
put(7, "not_found", 0, [], [NOT_FOUND],
    "AdjMapBQM not referenced by the client.")
put(8, "not_found", 0, [], [
    NOT_FOUND,
    "grep for Vartype iteration and `.name == 'DISCRETE'`: none; Vartype only used as BINARY/SPIN constants",
],
    "ExtendedVartype is not referenced; the Vartype uses found are constants (hybrid/core.py:108, hybrid/utils.py:477, scripts/generate.py:37), not iteration or name comparisons.")
put(9, "not_found", 0, [], [
    NOT_FOUND,
    "grep for `class ...(...BinaryQuadraticModel|BQM|AdjDictBQM)`: no matches",
],
    "The client does not subclass BinaryQuadraticModel.")
put(10, "unaffected", 110, [], [
    LOC_PASS + " pattern 10 (110 hits, `ref dimod.BinaryQuadraticModel`)",
    "every unique site listed (examples/, hybrid/, perf/, scripts/, tests/) is a BQM constructor or factory call, except hybrid/core.py:579 (isinstance check)",
    "grep for `for x in <bqm>`, `x in <bqm>`, iter()/list()/set() of a BQM: no matches",
],
    "No iteration over or membership test on a BQM exists in the client, so the removal of __iter__/__contains__ does not break it. The 110 hits are reference hits, not iteration sites.")
put(11, "not_found", 0, [], [NOT_FOUND],
    "to_serializable / from_serializable not referenced by the client.")
put(12, "not_found", 0, [], [NOT_FOUND],
    "iter_linear not referenced by the client.")
put(13, "not_found", 0, [], [NOT_FOUND],
    "iter_interactions not referenced by the client.")
put(14, "repaired", 2, [HU], [
    "stage2/locations.json pattern 14: hybrid/utils.py:95 and :156 (remove_offset, untraced receiver)",
    "baseline run: 23 tests failed with AttributeError: 'BinaryQuadraticModel' object has no attribute 'remove_offset' (stage2/diag_tb_line.log)",
    "installed dimod 0.10.6 (sandbox seq 8-9): BinaryQuadraticModel has no remove_offset; offset setter exists; `bqm.offset -= bqm.offset` zeroes the offset",
    "validation: sandbox seq 15, 259 passed",
],
    "Replaced `subbqm.remove_offset()` with `subbqm.offset -= subbqm.offset`, the 0.9.16 method body written at the call site, at both sites, preserving the surrounding indentation and the keep_offset condition.")
put(15, "not_found", 0, [], [NOT_FOUND],
    "BinaryQuadraticModel.base not referenced by the client.")
put(16, "not_found", 0, [], [NOT_FOUND],
    "add_offset not referenced by the client.")
put(17, "not_found", 0, [], [NOT_FOUND],
    "from_numpy_vectors not referenced by the client.")
put(18, "not_found", 0, [], [NOT_FOUND],
    "to_numpy_vectors not referenced by the client.")
put(19, "not_found", 0, [], [NOT_FOUND],
    "resolve_label_conflict not referenced by the client.")
put(20, "not_found", 0, [], [NOT_FOUND],
    "FileView not referenced by the client.")
put(21, "not_found", 0, [], [NOT_FOUND],
    "Variables.relabel not referenced by the client.")
put(22, "not_found", 0, [], [NOT_FOUND],
    "Variables.is_writeable getter not referenced by the client.")
put(23, "not_found", 0, [], [NOT_FOUND],
    "Variables.is_writeable setter not referenced by the client.")
put(24, "repaired", 0, [HU], [
    "baseline run: 12 tests failed with TypeError: 'builtin_function_or_method' object is not subscriptable at hybrid/utils.py:601 (stage2/diag_tb_line.log)",
    "hybrid/utils.py:601 `variables` is SampleSet.variables (a dimod Variables); sandbox seq 9: `Variables.index(v)` works, `.index` is a method",
    "validation: sandbox seq 15, 259 passed",
],
    "Replaced `variables.index[v]` with `variables.index(v)`, the 0.9.16 call form. The AST locator reported 0 hits for this pattern (receiver not traced to Variables); the site was found by the failing tests and a text search for `.index[`. Only one such site exists in the client.")
put(25, "environment_checked", 0, [], [
    NOT_FOUND,
    "sandbox seq 16-17: dwave-preprocessing 0.3.0 probe; sandbox seq 19: `import dimod` then `import dwave.preprocessing` works",
    "sandbox seq 20: `import dwave.preprocessing` as the first import fails (circular import, FixVariablesComposite)",
],
    "The client does not reference the six composites. dwave-preprocessing is installed by the pinned environment (/locks/new.txt). Importing dwave.preprocessing before dimod fails in this environment; the client never does this, and the test suite passes. The pin was not moved.")
put(26, "not_found", 0, [], [NOT_FOUND],
    "FixedVariableComposite / RoofDualityComposite not referenced by the client; the child_sampler matches are test function names only.")
put(27, "environment_checked", 0, DEPS, [
    "python 3.8.20 in the sandbox (>= 3.6, sandbox seq 18); numpy 1.21.2 installed (not 1.21.0/1.21.1, sandbox seq 18)",
    "requirements.txt: dimod==0.9.16 -> dimod==0.10.6",
    "setup.py: 'dimod>=0.8.11,<0.10' -> 'dimod>=0.8.11,<0.11'",
    "validation: sandbox seq 15, 259 passed",
],
    "Runtime interpreter and numpy are within the new ranges. Both manifest declarations of dimod now admit 0.10.6 (policy: update). No lockfile exists in the client. The client's own python_requires >=3.6 is unchanged.")
put(28, "unaffected", 110, [], [
    LOC_PASS + " pattern 28 (110 hits, same sites as BC 10)",
    "sites are constructors of BQMs with int or float biases; no code in the client reads or branches on the bias type or dtype",
    "validation: sandbox seq 15, 259 passed",
],
    "The float64 default changes the stored type of biases, not their values; no client code depends on the int type. Nothing needed a dtype=object.")

for e in r["entries"]:
    bc = e["bc_id"]
    if bc not in disp:
        sys.exit("missing disposition for BC %s" % bc)
    e.update(disp[bc])

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "passed",
    "commands": [
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider",
            "status": "passed",
            "exec_seq": 15,
        }
    ],
}

json.dump(r, open(report_path, "w"), indent=2)
print("entries:", len(r["entries"]))
