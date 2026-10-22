import json
import sys

report_path = sys.argv[1]
report = json.load(open(report_path))

NOT_FOUND = "grep over the whole client (workspace/, all files) and the AST locator: no use of the named API."

dispositions = {
    0: ("not_found", [], [NOT_FOUND + " No dimod.meta / samplemixinmethod / SamplerABCMeta."]),
    1: ("not_found", [], [NOT_FOUND + " No lockable_method."]),
    2: ("not_found", [], [NOT_FOUND + " No LockableDict."]),
    3: ("not_found", [], [NOT_FOUND + " No SampleSet.is_writeable assignment."]),
    4: ("not_found", [], [NOT_FOUND + " No Variables.is_writeable."]),
    5: ("not_found", [], [NOT_FOUND + " No Variables.relabel() call."]),
    6: ("repaired", ["hybrid/utils.py"], [
        "Baseline validation (before edits): 12 failures, TypeError at hybrid/utils.py:601 "
        "('builtin_function_or_method' object is not subscriptable).",
        "Edit: hybrid/utils.py:601 `variables.index[v]` -> `variables.index(v)`; no KeyError handler around it.",
        "Post-repair validation: 259 passed, exit 0 (sandbox exec_seq 14).",
    ]),
    7: ("not_found", [], [NOT_FOUND + " No ExtendedVartype / DISCRETE use."]),
    8: ("not_found", [], [NOT_FOUND + " No resolve_label_conflict call."]),
    9: ("not_found", [], [NOT_FOUND + " No FixedVariableComposite use; 'child_sampler' occurs only in test names."]),
    10: ("not_found", [], [NOT_FOUND + " No RoofDualityComposite; RoofDualityDecomposer is hybrid's own class, not a dimod composite subclass."]),
    11: ("not_found", [], [
        "No client class subclasses a dimod BinaryQuadraticModel/BQM alias. The only class over a dimod class is "
        "hybrid/core.py:67 `class SampleSet(dimod.SampleSet)`, which is outside this BC.",
        "The 334 hits in the supplemental text scan are the name 'BQM' appearing in ordinary code, not subclasses; the AST locator found none.",
    ]),
    12: ("repaired", ["hybrid/utils.py"], [
        "Baseline validation (before edits): 23 failures, AttributeError: 'BinaryQuadraticModel' object has no attribute 'remove_offset' at hybrid/utils.py:156.",
        "Edits: hybrid/utils.py:95 and :156 `subbqm.remove_offset()` -> `subbqm.offset -= subbqm.offset` (the adaptation given in the BC: the 0.9.16 body, which keeps the type).",
        "Post-repair validation: 259 passed, exit 0 (sandbox exec_seq 14).",
        "Locator hits (lines 95 and 156) were low confidence (untraced receiver); both were checked and are real calls on a BQM.",
        "Not located by name and not checked statically: iter_linear, iter_interactions, base, to_serializable and from_serializable are absent from the client (grep); implicit iteration and membership (`for v in bqm`, `v in bqm`) cannot be found by pattern. Covered only by the test suite.",
    ]),
    13: ("not_found", [], [NOT_FOUND + " No AdjArrayBQM."]),
    14: ("not_found", [], [NOT_FOUND + " No AdjMapBQM."]),
    15: ("not_found", [], [NOT_FOUND + " No FileView."]),
    16: ("not_found", [], [NOT_FOUND + " No fileview constants."]),
    17: ("not_found", [], [NOT_FOUND + " No discrete_quadratic_model.VERSION."]),
    18: ("repaired", ["hybrid/utils.py"], [
        "The locator's 91 hits are all in tests/ (90) and scripts/generate.py:49 (1). None are in hybrid/, because the locator's patterns do not include BinaryQuadraticModel.empty().",
        "Library site found by sweeping hybrid/ for BQM constructions: hybrid/utils.py:144 `BinaryQuadraticModel.empty(bqm.vartype)`. In 0.10.6, empty() is `return cls(vartype)` (inspected in the sandbox), so it now gets float64 biases; the 0.9.16 behaviour was object.",
        "Edit: hybrid/utils.py:144 -> `dimod.BinaryQuadraticModel(bqm.vartype, dtype=object)`, the BC's adaptation, which restores the pre-upgrade bias dtype.",
        "Left unchanged, with reason: the test and script constructions (tests/, scripts/generate.py:49) omit dtype but the suite passes (259) with the new default. The only dtype assertions in tests/ are on sample arrays (test_composers.py:84-93, test_utils.py:181, 198-205), not on bias types.",
        "Unverified and left unchanged: from_coo (examples/, perf/, docs/). The BC says it may or may not inherit the default, and it is not exercised by the validation command.",
    ]),
    19: ("environment_checked", [], [
        "Sandbox runs Python 3.8.20 (sandbox.py version probe, exec_seq 12/13), which is above the 3.6 floor. setup.py python_requires is '>=3.6' and was not changed.",
    ]),
    20: ("repaired", ["requirements.txt", "setup.py"], [
        "requirements.txt: added `dwave-preprocessing==0.3.0` (the version in env/locks/new.txt). setup.py: added `'dwave-preprocessing>=0.3,<0.4'` to install_requires.",
        "Installed in the sandbox: dwave-preprocessing 0.3.0 (exec_seq 16). dimod 0.10.6's own metadata requires dwave-preprocessing (<0.4,>=0.3).",
        "Observed hazard, not fixed by the client: in this pairing, `import dwave.preprocessing` before `import dimod` fails with a circular-import ImportError (exec_seq 15). `import dimod` first works. The client never imports dwave.preprocessing directly.",
        "hybrid/decomposers.py:465 still calls dimod.fix_variables (deprecated, still works; roof-duality tests pass). The BC recommends dwave.preprocessing.roof_duality, which is not required for validation, so it was left as is. Follow-up.",
    ]),
    21: ("environment_checked", [], [
        "Sandbox has numpy 1.21.2 (exec_seq 16), which is not one of the excluded 1.21.0 / 1.21.1, and within <2.0.0.",
        "dimod 0.10.6 metadata requires numpy (!=1.21.0,!=1.21.1,<2.0.0,>=1.17.3).",
        "Not changed: requirements.txt `numpy>=1.19.4` and setup.py `numpy>=1.15.0` admit the excluded versions and no upper bound. dimod's own requirement makes pip skip them, so this is a declaration gap, not an install failure.",
    ]),
    22: ("environment_checked", [], [
        "networkx 2.6.3 is installed (exec_seq 16). hybrid/composers.py:20 imports networkx, and it is declared in requirements.txt and setup.py.",
        "The client has no pandas or pymongo imports (grep), so neither needs declaring.",
    ]),
}

by_id = {e["bc_id"]: e for e in report["entries"]}
for bc_id, (status, files, evidence) in dispositions.items():
    e = by_id[bc_id]
    e["status"] = status
    e["changed_files"] = files
    e["evidence"] = evidence
    e["notes"] = " ".join(evidence)

missing = [i for i, e in by_id.items() if e["status"] == "pending"]
assert not missing, missing

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider", "status": "passed", "exec_seq": 14},
    ],
}

json.dump(report, open(report_path, "w"), indent=2)
print("updated", report_path, "entries:", len(report["entries"]))
