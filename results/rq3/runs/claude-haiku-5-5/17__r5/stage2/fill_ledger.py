import json, sys

path = sys.argv[1]
report = json.load(open(path))
entries = {e["bc_id"]: e for e in report["entries"]}

def put(bc_id, status, changed=(), evidence=(), notes=""):
    e = entries[bc_id]
    e["status"] = status
    e["changed_files"] = list(changed)
    e["evidence"] = list(evidence)
    e["notes"] = notes

NOT_FOUND = "Locator complete (no unparsed files, no star imports); 0 hits on this BC's pattern(s)."
for bc_id in [0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22,
              23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40,
              41, 42, 43, 44, 45, 47, 48, 49]:
    put(bc_id, "not_found", notes=NOT_FOUND)

put(7, "repaired",
    changed=["test/test_gate_cutting.py", "test/test_partition.py",
             "test/test_reconstruction.py", "test/test_reconstruction_gate_cutting.py"],
    evidence=["stage2/locations.json: 4 hits (test_gate_cutting.py:39, test_partition.py:21, "
              "test_reconstruction.py:49, test_reconstruction_gate_cutting.py:51)",
              "stage2/exec_log seq 5 (pre-edit): 8x AttributeError 'bind_parameters'",
              "stage2/exec_log seq 10 (post-edit): no bind_parameters error"],
    notes="bind_parameters -> assign_parameters (Adaptation_method; same positional list argument). "
          "Receivers are QuantumCircuit from EfficientSU2(...).decompose(). "
          "Remaining failures in those files are not this BC: see the validation notes.")

put(8, "repaired",
    changed=["app/model/response_cut_circuits.py", "app/model/response_gate_cut_circuits.py",
             "test/test_gate_cutting.py", "test/test_reconstruction.py"],
    evidence=["stage2/locations.json: 8 hits (app/model/response_cut_circuits.py:44,46; "
              "app/model/response_gate_cut_circuits.py:39; test_gate_cutting.py:137; "
              "test_reconstruction.py:67,69,109,133)",
              "Receivers confirmed as QuantumCircuit: cutter outputs in app/wire_cutter.py and "
              "app/gate_cutter.py, and generated test circuits"],
    notes="circ.qasm() / sc.qasm() / circuit.qasm() -> qasm2.dumps(...) (Adaptation_method). "
          "Added `from qiskit import qasm2` beside the existing qasm3 import in the two app model files, "
          "and in test_gate_cutting.py; test_reconstruction.py joins it to its existing qiskit import. "
          "The qasm2 round trip is consumed by QuantumCircuit.from_qasm_str in app/wire_cutter.py.")

put(9, "unaffected",
    evidence=["stage2/locations.json: 8 low-confidence 'Instruction#qasm?' hits, all on the same lines as BC 8",
              "Each hit's receiver is a QuantumCircuit (see BC 8 evidence), not an Instruction"],
    notes="No call on an Instruction was found. The untraced hits are BC 8's QuantumCircuit.qasm calls, "
          "already repaired under BC 8.")

ENV = {
    50: ("environment_checked", ["requirements.txt"],
         ["requirements.txt: qiskit==0.43.0 -> qiskit==1.0.2 (policy update)",
          "stage2/exec_log seq 9 (version-result): qiskit 1.0.2 at /venv/.../qiskit/__init__.py"],
         "No qiskit-terra reference in the client (grep). The single qiskit distribution is installed in the sandbox."),
    51: ("environment_checked", [],
         ["Dockerfile: FROM python:3.8-slim-buster; .github/workflows/test.yml: python-version 3.8",
          "stage2/exec_log seq 9 (version-result): sandbox python 3.10.22"],
         "The client declares Python 3.8, which meets qiskit 1.0.2's requires-python>=3.8. "
         "Validation ran on the sandbox's Python 3.10.22 image; the client's 3.8 image was not exercised."),
    52: ("environment_checked", [],
         ["stage2/exec_log seq 2 (install): symengine==0.11.0, rustworkx==0.14.2 installed from /locks/new.txt"],
         "The sandbox satisfies the >=0.11 symengine and >=0.14 rustworkx floors. NOT FIXED: requirements.txt still "
         "pins symengine==0.9.2, which is below the floor. It is not a package_name declaration, so the update "
         "policy does not cover it; the version choice is left to the user."),
    53: ("environment_checked", [],
         ["grep of the client for plot_gate_map, plot_coupling_map, plot_error_map, plot_circuit_layout: no matches"],
         "The client does not call the graphviz-dependent plotting functions, so no graphviz requirement applies."),
}
for bc_id, (status, changed, evidence, notes) in ENV.items():
    put(bc_id, status, changed=changed, evidence=evidence, notes=notes)

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider", "status": "failed", "exec_seq": 10}
    ],
}
json.dump(report, open(path, "w"), indent=2)
print("entries:", len(report["entries"]), "statuses:",
      {s: sum(1 for e in report["entries"] if e["status"] == s) for s in sorted({e["status"] for e in report["entries"]})})
