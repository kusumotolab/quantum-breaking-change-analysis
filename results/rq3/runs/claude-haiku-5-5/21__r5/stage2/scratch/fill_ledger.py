import json
import sys

path = sys.argv[1]
r = json.load(open(path))

COMMANDS = [
    "cd /w/notebooks && python /tools/nb2py.py /w/notebooks/integer_partition.ipynb /tmp/nb.py && python /tmp/nb.py",
    "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= test/test_array.py test/test_asserts.py test/test_binaryprod.py test/test_coefficient.py test/test_constraint.py test/test_express_compile.py test/test_express_equality.py test/test_logic.py test/test_model.py test/test_placeholderprod.py test/test_solver.py",
]
EV_LOC = "py_locate: 0 hits (locate-run.json, complete=true)"
EV_GREP = "grep over .py/.ipynb/.cfg/.txt/.toml: no matches for the removed names"
SEMI = "text hits only"

done = {
    0: ("not_found", [], [EV_LOC, EV_GREP],
        "OrderedBinaryQuadraticModel is not referenced anywhere in the client."),
    1: ("not_found", [], [EV_LOC, EV_GREP],
        "to_json/from_json/to_bson/from_bson are not called anywhere in the client."),
    2: ("unaffected", [], [EV_LOC, "supplemental grep: dimod.io matches are docstring URLs (dimod.readthedocs.io) only"],
        "No code imports or references dimod.io; the 5 hits are the import-root text matches in docstrings and notebooks."),
    3: ("not_found", [], [EV_LOC, EV_GREP],
        "dimod.embedding is not imported or referenced; the client imports no embedding names."),
    4: ("not_found", [], [EV_LOC, EV_GREP],
        "No top-level embed_bqm/embed_ising/embed_qubo/unembed_response/chain_break_frequency usage."),
    5: ("unaffected", [], [
            "pyqubo/core/model.py:345 reads bqm.to_ising() into new dicts and never writes to h/J",
            "test/test_model.py:43,52 call pyqubo Model.to_ising, not dimod (same-named, unrelated)"],
        "Only reads of the returned h, J, offset; the snapshot-vs-view change does not affect them. "
        "The test_model to_ising failures (pyqubo Model.to_ising reaching dimod with int biases) are a separate, "
        "untracked change; see the validation section and the final report."),
    6: ("not_found", [], [EV_LOC, EV_GREP],
        "to_numpy_vectors is not called anywhere in the client."),
    7: ("not_found", [], [EV_LOC, EV_GREP],
        "data_vectors and samples_matrix are not used in the client."),
    8: ("not_found", [], [EV_LOC, EV_GREP],
        "assert_response_correct_energy is not used in the client."),
    9: ("unaffected", [], [
            "py_locate: 3 hits in test/test_model.py:135,143,177 (sa.sample results passed to decode_dimod_response)",
            "The call sites use only the result as an argument; no Response isinstance check or Response constructor kwargs"],
        "The sampler result type change does not affect these call sites by itself. The break is reached through "
        "variable_labels inside decode_dimod_response, which is recorded under BC 10 and repaired there."),
    10: ("repaired", ["pyqubo/core/model.py", "pyqubo/utils/solver.py"], [
            "py_locate: pyqubo/core/model.py:223 (response.variable_labels, low confidence, untraced receiver)",
            "supplemental grep + validation run: pyqubo/utils/solver.py:48 and :83 (sa_computation.variable_labels on neal SampleSet; the AST locator did not read this file because it does not import dimod)",
            "dimod 0.8.4 probe in sandbox: SampleSet has no variable_labels; list(SampleSet.variables) gives the labels in order",
            "validation after edit: notebook passed; the 3 variable_labels sites no longer appear in a failure"],
        "Replaced variable_labels with variables (the adaptation in the BC). Iteration order matches variable_labels, so zip is unchanged."),
    11: ("not_found", [], [EV_LOC, EV_GREP],
        "Response.from_samples and data_struct_array are not called in the client."),
}

for e in r["entries"]:
    status, files, evidence, notes = done[e["bc_id"]]
    e["status"] = status
    e["changed_files"] = files
    e["evidence"] = evidence
    e["notes"] = notes

json.dump(r, open(path, "w"), indent=2)
print("entries:", len(r["entries"]))

r["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": COMMANDS[0], "status": "passed", "exec_seq": 9},
        {"command": COMMANDS[1], "status": "failed", "exec_seq": 10},
    ],
}
json.dump(r, open(path, "w"), indent=2)
print("validation:", r["validation"]["overall"])
