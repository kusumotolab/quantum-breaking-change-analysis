import json
from collections import Counter

STAGE2 = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/09__r1/stage2"

report = json.load(open(f"{STAGE2}/repair_report.json"))
preflight = json.load(open(f"{STAGE2}/preflight.json"))
locations = json.load(open(f"{STAGE2}/locations.json"))
bcs = {b["Id"]: b for b in json.load(open("/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/09__r1/stage1/bc_final_list.json"))["breaking_changes"]}

hits = Counter(loc["pattern_id"] for loc in locations)

ENV_SCAN = ("grep of workspace *.py/*.ipynb/Makefile/*.md for the named APIs, modules and "
            "file types (dateutil, sympy, sympify, latex, symengine, SolovayKitaev, .npy, rustc, i686): no matches")

decisions = {
    16: ("unaffected", [
        "run/functions.py:409, run/state_prep.py:62, run/time_evol.py:66, ymcirc/circuit.py:617, "
        "archived-work/matrix_trunc_level_comparison.py:151, archived-work/n_trotter_steps_comparison.py:203: "
        "every transpile call passes only optimization_level=3; no inst_map argument"],
        "", []),
    17: ("unaffected", [
        "same six transpile calls as BC 16 (optimization_level=3 only); no backend_properties argument"],
        "", []),
    19: ("unaffected", [
        "same six transpile calls as BC 16 (optimization_level=3 only); no instruction_durations/timing_constraints"],
        "", []),
    24: ("unaffected", [
        "run/functions.py:340 qpy.dump(circuit, qpy_file) omits use_symengine",
        "qiskit 2.2.0 installed in sandbox: qpy.dump docstring says use_symengine 'will have no impact on the generated QPY payload except to set a field in a QPY v13 file header which is unused'"],
        "The default change does not change the payload, so the symengine adaptation (and a new symengine dependency) is not applied. Note: the BC 24 adaptation text predates this docstring.", []),
    25: ("repaired", [
        "run/functions.py:340 qpy.dump(circuit, qpy_file) -> qpy.dump(circuit, qpy_file, version=13)"],
        "Pins the pre-upgrade QPY version (13) so the emitted payload stays what 1.4.4 wrote. The client loads its own files through qpy.load and reads v16, so pinning is a choice to keep 1.x-readable output; drop version=13 to accept v16.",
        ["run/functions.py"]),
    26: ("unaffected", [
        "run/functions.py:340 qpy.dump omits version, so no explicit version 10-12 is passed"], "", []),
    28: ("repaired", [
        "run/functions.py:344 circuit.draw(output='mpl', filename=..., fold=False) -> adds idle_wires=True"],
        "Keeps idle wires visible as before the 2.0 default change. Checked by an out-of-band call of save_circuit in the sandbox (PDF produced).",
        ["run/functions.py"]),
    41: ("not_found", [
        "locator run complete (locate-run.json complete=true); pattern 'call qiskit.circuit.library.*#control kw:annotated' has 0 hits; grep for 'annotated' and '.control(' finds only RXGate(...).control(num_ctrl_qubits=..., ctrl_state=...) with no annotated keyword"],
        "", []),
    49: ("unaffected", [
        "run/functions.py:306 save_circuit(circuit: QuantumCircuit): the only caller passes a transpile() or qpy.load() QuantumCircuit (run/time_evol.py:73), never a ScheduleBlock"],
        "", []),
    67: ("manual", [
        "archived-work/trailhead_III_B1.py:13 (import), :161 (use)",
        "archived-work/trailhead_IV_A1.py:13 (import)"],
        "RequireInfoFlag is true: the V2 primitives have different PUB-based call shapes and the repo has no before/after example, so no migration was applied. Only archived-work scripts are affected; none is run by the validation commands, which collect tests/ only. Needs a decision on whether archived code should be ported or left as is.",
        []),
}

for entry in report["entries"]:
    bc_id = entry["bc_id"]
    bc = bcs[bc_id]
    entry["hit_count"] = hits.get(bc_id, 0)
    if bc_id in decisions:
        status, evidence, notes, changed = decisions[bc_id]
        entry["status"] = status
        entry["evidence"] = evidence
        entry["notes"] = notes
        entry["changed_files"] = changed
    elif bc["Changed_object"]["type"] == "environment":
        entry["status"] = "environment_checked"
        entry["evidence"] = [ENV_SCAN]
        entry["notes"] = bc["BC_description"][:160]
        entry["changed_files"] = []
    else:
        entry["status"] = "not_found"
        entry["evidence"] = [f"locator complete, {entry['hit_count']} hits for this BC"]
        entry["notes"] = ""
        entry["changed_files"] = []

report["extra_install_commands"] = []
state_prep_cmd, pytest_cmd = preflight["validation_commands"]
report["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": state_prep_cmd, "status": "passed", "exec_seq": 14},
        {"command": pytest_cmd, "status": "failed", "exec_seq": 15},
    ],
}

json.dump(report, open(f"{STAGE2}/repair_report.json", "w"), indent=2)
print("entries:", len(report["entries"]))
print(Counter(e["status"] for e in report["entries"]))
print("preflight keys:", list(preflight.keys()))
