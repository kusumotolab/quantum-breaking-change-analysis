import json
import sys

REPORT = sys.argv[1]
BCS = json.load(open(sys.argv[2]))["breaking_changes"]
by_id = {b["Id"]: b for b in BCS}

r = json.load(open(REPORT))
ENV_NOTES = {
    45: "Python 3.10.22 in the sandbox image satisfies the >=3.9 floor; the client declares python_requires>=3.8 (setup.cfg), and the environment builds and imports qiskit 1.3.2.",
    46: "symengine 0.13.0 is installed (within >=0.11,<0.14); no client code or declaration references symengine.",
    47: "rustworkx 0.16.0 is installed (>=0.15.0); no client declaration pins rustworkx.",
    48: "psutil is not installed in the environment; the only reference in the client is docs/requirements.txt (documentation build, not runtime). Client runtime code does not import psutil.",
    49: "Sandbox is linux x86_64 (64-bit), Python 3.10.22; the 32-bit tier change does not apply to this environment.",
}
for e in r["entries"]:
    bid = e["bc_id"]
    if bid == 0:
        e["status"] = "repaired"
        e["changed_files"] = ["src/pqca/backend.py"]
        e["evidence"] = [
            "stage1/bc_final_list.json Id 0 Reference: releasenotes/notes/0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml (transpile + backend.run example); releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml; source 0.23.2 qiskit/__init__.py:96",
            "sandbox seq 19: qiskit 1.3.2 has no attribute 'execute'; backend.run(qskt.transpile(qc, backend), shots=1) returned success with counts on BasicSimulator",
            "locator: src/pqca/backend.py:22 (call qiskit.execute, confidence high, via import)",
        ]
        e["notes"] = (
            "Replaced qskt.execute(circuit, backend, shots=1).result() with "
            "backend.run(qskt.transpile(circuit, backend), shots=1).result(), using the existing "
            "'import qiskit as qskt' so no import was added. Only the shots option is passed, so the "
            "undocumented-equivalence caveat in RequireInfo applies only to other execute() options, "
            "which this call does not use. Dependency declaration: setup.cfg install_requires qiskit==0.42 -> qiskit==1.3.2 (policy update). "
            "UNRESOLVED: the validation failure is not caused by BC 0. backend.py line 8 evaluates "
            "qskt.Aer.get_backend('qasm_simulator') as a default argument at import time, and qiskit 1.3.2 has no "
            "Aer attribute. No BC in bc_final_list.json covers qiskit.Aer (Aer moved to the separate qiskit-aer "
            "package), and qiskit-aer is neither in env/locks/new.txt nor in /tools/wheelhouse, so no evidence-backed "
            "migration was applied. Needs a Stage-1 BC for the Aer removal and a decision on the qiskit-aer dependency."
        )
    elif bid in ENV_NOTES:
        e["status"] = "environment_checked"
        e["notes"] = ENV_NOTES[bid]
    else:
        e["status"] = "not_found"
        e["notes"] = (
            "AST locator run complete (no unparsed files, no star imports); zero hits for this BC's patterns "
            "in the client, so no supplemental scan was required."
        )
        if e["hit_count"] != 0:
            raise SystemExit("unexpected hits for BC %s" % bid)

pending = [e["bc_id"] for e in r["entries"] if e["status"] == "pending"]
assert not pending, pending
json.dump(r, open(REPORT, "w"), indent=2)
print("entries:", len(r["entries"]), "statuses:", sorted({e["status"] for e in r["entries"]}))
