import json
import sys

report_path, inputs_path = sys.argv[1], sys.argv[2]
report = json.load(open(report_path))
declared = json.load(open(inputs_path))["validation_commands"]
seqs = [19, 20, 21]  # exec_seq of the final validation run, from exec_log.main.jsonl
assert len(declared) == len(seqs)

LOCATE = "stage2/locate-run.json: status passed, complete true, supplemental_required false"
NOT_FOUND_EVIDENCE = (
    f"{LOCATE}; AST locator reported 0 hits for this BC's patterns; "
    "grep of src/tests/docs for its removed names found no client use"
)
ENV = {
    50: ("environment_checked",
         "Sandbox venv runs Python 3.9.25 (version probe, exec seq 17); setup.cfg python_requires >=3.9 is met. "
         "Client supports 3.9, so nothing to change."),
    51: ("environment_checked",
         "Sandbox host is x86_64 with sys.maxsize > 2**32 (exec seq 13). No 32-bit target is declared by the client."),
    52: ("environment_checked",
         "Environment pins symengine==0.13.0 (env/locks/new.txt), below 0.14 (exec seq 13 printed the installed version). "
         "The client does not declare symengine itself."),
    53: ("environment_checked",
         "Install used prebuilt Qiskit wheels, so no Rust source build ran (exec seq 15). "
         "The client's own editable install (exec seq 16) is pure Python. The Rust minimum was not exercised."),
}
UNAFFECTED = {
    18: ("ng_backend.py:244 constructs Result with keyword arguments only. In 2.0.0 Result.__init__ is keyword-only "
         "(sandbox signature check, exec seq 12). qobj_id is passed as a kwarg, goes to metadata, and nothing in the client reads result.qobj_id."),
    19: ("Every transpile() call in the client passes only surviving arguments: ng_backend.py:114, "
         "simulations_utility.py:140,146,267, tests/qiskit_provider/test_ng_provider.py:90,145, the notebook cells and docs/tutorials/simulation_demo.py:64. "
         "None passes inst_map, backend_properties, instruction_durations or timing_constraints."),
    20: ("Every transpile() call passes at most circuits and backend positionally; all other arguments are keywords "
         "(same call sites as BC 19). Positions 0 and 1 are unchanged between 1.2.0 and 2.0.0."),
    21: ("Transpiled circuits are built from QuantumCircuit gates that start in |0> (no initialize, StatePreparation or prepare_state "
         "anywhere in src, tests or docs). The simulator's psi0 is passed to the simulator, not to transpile. "
         "The result changes only for a circuit that starts from another state; not edited. Decider: a client circuit that prepares a non-|0> input state before transpile."),
    40: ("Every QuantumCircuit.draw() call without idle_wires draws an untranspiled circuit with no layout: "
         "notebook cells and docs/tutorials/simulation_demo.py:56. For such circuits 'auto' renders the same as True "
         "(sandbox check, exec seq 12: text output equal for draw() and draw(idle_wires=True)). "
         "The transpiled-circuit draws already pass idle_wires=False."),
}
REPAIRED = {
    13: ("src/quantum_gates/_qiskit_provider/ng_provider.py: removed the ProviderV1 import and base class "
         "(class NoisyGatesProvider:). environment.yml: qiskit==1.2 -> qiskit==2.0.0 (policy update). "
         "setup.cfg and docs/requirements.txt already declare qiskit>=1.2, which admits 2.0.0, so they are unchanged."),
}
CHANGED = {13: ["src/quantum_gates/_qiskit_provider/ng_provider.py", "environment.yml"]}
EVIDENCE_REPAIRED = {
    13: [
        "stage2/locations.json: ng_provider.py:1 import and ng_provider.py:8 subclass (pattern 13)",
        "baseline: `import quantum_gates._qiskit_provider.ng_provider` failed with ImportError on ProviderV1 (exec seq 6)",
        "exec seq 19: validation import of ng_provider passes; exec seq 21: 310 passed",
        "exec seq 22: NoisyGatesProvider() instantiates and ibm_backends() returns backends (smoke check, outside the declared set)",
    ],
}

entries = []
for entry in report["entries"]:
    bc = entry["bc_id"]
    if bc in REPAIRED:
        entry["status"] = "repaired"
        entry["changed_files"] = CHANGED[bc]
        entry["evidence"] = EVIDENCE_REPAIRED[bc]
        entry["notes"] = REPAIRED[bc]
    elif bc in UNAFFECTED:
        entry["status"] = "unaffected"
        entry["evidence"] = [LOCATE]
        entry["notes"] = UNAFFECTED[bc]
    elif bc in ENV:
        entry["status"], entry["notes"] = ENV[bc]
        entry["evidence"] = [LOCATE]
    elif entry["hit_count"] == 0:
        entry["status"] = "not_found"
        entry["evidence"] = [NOT_FOUND_EVIDENCE]
        entry["notes"] = "No client code uses this BC's API; the complete locator run found no hit."
    else:
        raise SystemExit(f"BC {bc} has {entry['hit_count']} hit(s) but no disposition was written")
    entries.append(entry)
report["entries"] = entries

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": cmd, "status": "passed", "exec_seq": seq}
        for cmd, seq in zip(declared, seqs)
    ],
}
json.dump(report, open(report_path, "w"), indent=2)
print("entries:", len(entries), "statuses:",
      {s: sum(1 for e in entries if e["status"] == s) for s in sorted({e["status"] for e in entries})})
