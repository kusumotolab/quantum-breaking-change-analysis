import json, sys

path = sys.argv[1]
r = json.load(open(path))
loc = json.load(open("stage2/locate-run.json"))
hits = {int(k): v for k, v in loc["hits_per_bc"].items()}
grep_note = ("AST locator complete (complete=true, no unparsed/star-import files); "
             "text grep of workspace *.py found no client use of this API")

special = {
    10: dict(
        status="repaired",
        changed_files=["main.py"],
        evidence=[
            "main.py:22 get_device: qml.device(..., analytic=analytic) -> shots=None if analytic else 1000",
            "tests/utils.py:8 device(): unchanged, see notes",
            "sandbox seq 9-16: DeviceError 'analytic argument has been replaced by shots=None' seen at seq 7 before repair",
        ],
        notes=(
            "Two locator hits: main.py:22 and tests/utils.py:8 (device() with no shots/analytic). "
            "main.py fixed: get_device defaults analytic=True (both callers, main.py:83 and :185, use the default), "
            "so analytic=True maps to shots=None (exact) and analytic=False keeps the pre-upgrade 1000 shots. "
            "tests/utils.py:8 is NOT edited: under 0.15.1 its device is shots=None (exact) and both test modules pass "
            "unchanged. Whether the 0.14.1 default for analytic was True (exact) or the device gave 1000-shot estimates "
            "could not be verified here: GitHub/upstream access is refused in Stage 2 and no 0.14.1 source is in the run. "
            "Open point for review."
        ),
    ),
    12: dict(
        status="repaired",
        changed_files=["main.py"],
        evidence=["main.py:22 analytic= keyword removed (see BC 10)",
                  "sandbox seq 7: DeviceError on analytic=True under 0.15.1 (before repair)"],
        notes="Same call as BC 10; analytic keyword replaced by shots as above.",
    ),
    17: dict(
        status="environment_checked",
        changed_files=[],
        evidence=["grep: no hessian / qml.jacobian-based Hessian call in workspace *.py",
                  "sandbox image pybd-py:3.8 (Python 3.8.20), pennylane 0.15.1 installed and imported"],
        notes="Environment BC (Hessian error on unsupported trainable ops); client does not call the parameter-shift Hessian. Not locatable.",
    ),
}

for e in r["entries"]:
    bid = e["bc_id"]
    e["hit_count"] = hits.get(bid, 0)
    if bid in special:
        e.update(special[bid])
    else:
        e["status"] = "not_found"
        e["changed_files"] = []
        e["evidence"] = [grep_note]
        e["notes"] = "No locator candidate; no client use of the named API (locator hits 0)."

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": "cd /w && python /w/main.py", "status": "passed", "exec_seq": 15},
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/test_ensembles.py tests/test_masks.py",
         "status": "passed", "exec_seq": 16},
    ],
}
json.dump(r, open(path, "w"), indent=2)
print("ok")
