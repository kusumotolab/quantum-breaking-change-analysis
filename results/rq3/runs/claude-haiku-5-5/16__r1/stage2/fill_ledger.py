import json
import sys

REPORT = sys.argv[1]
LOG = sys.argv[2]

report = json.load(open(REPORT))
entries = {e["bc_id"]: e for e in report["entries"]}

REPAIRED = 15
ENV = {54, 55, 56}

entries[REPAIRED].update(
    status="repaired",
    changed_files=["src/cutqc2/cutqc/helper_functions/schedule.py"],
    evidence=[
        "py_locate schedule.py:9 import qiskit.compiler.assemble (high)",
        "py_locate schedule.py:126 call assemble (high)",
        "BC 15 adaptation: BackendV2.run(run_input, **options) takes circuits directly (qiskit 2.1.1 providers/backend.py)",
    ],
    notes=(
        "Dropped the assemble import and the qobj step; job_circuits are passed to "
        "device.run / Aer qasm_simulator.run with shots= and memory=True, which keeps the "
        "options assemble used to carry. Not exercised by any declared validation command: "
        "schedule.py is not imported by them, and they fail earlier. "
        "Dependency declarations updated under policy update (not attributed to a BC): "
        "requirements.txt:122 qiskit==1.2.4 -> qiskit==2.1.1; pyproject.toml:17 qiskit==1.2 -> qiskit==2.1.1. "
        "UNCOVERED BREAKS (no BC in bc_final_list.json; not edited, validation blocked by them): "
        "(a) src/cutqc2/core/dag.py:2 and tests/test_dynamic_definition.py:2 import "
        "qiskit.circuit.quantumregister, which does not exist in 2.1.1 (Qubit and QuantumRegister "
        "are importable from qiskit.circuit); "
        "(b) src/cutqc2/core/cut_circuit.py:11 imports DAGOpNode from qiskit.dagcircuit.dagcircuit, "
        "which is not there in 2.1.1 (importable from qiskit.dagcircuit). "
        "A Stage-1 addendum BC for these is needed before the client can validate."
    ),
)

for bc in ENV:
    entries[bc].update(
        status="environment_checked",
        evidence=[
            "host uname -m: x86_64; sandbox python 3.12.15 (client requires-python >=3.12)",
            "env/locks/new.txt pins sympy==1.14.0, symengine==0.13.0, python-dateutil==2.9.0.post0",
            "grep of client src/tests: no qpy, sympy, symengine or dateutil use",
        ],
        notes={
            54: "No i686 or 32-bit Windows target; the sandbox is 64-bit Linux on Python 3.12.",
            55: "The lock installs sympy and dateutil; the client does not call the sympy-dependent APIs.",
            56: "The lock installs symengine and sympy; the client does not use qpy.",
        }[bc],
    )

for bc, e in entries.items():
    if bc in ENV or bc == REPAIRED:
        continue
    e.update(
        status="not_found",
        evidence=["py_locate complete run (locate-run.json: status passed, complete true, supplemental_required false): no location for this BC"],
        notes="No client code matches this BC's patterns.",
    )

# Validation: latest run of each declared command, from the sandbox exec log
latest = {}
for line in open(LOG):
    r = json.loads(line)
    if "command" in r and r.get("label") != "version-probe":
        latest[r["command"]] = r
commands = []
for cmd in report["validation"].get("commands", []):
    pass

declared = [
    'cd /w && python -c "import cutqc2.core.cut_circuit"',
    'cd /w && python -c "import cutqc2.core.dag"',
    'cd /w && python -c "import cutqc2.io.h5"',
]
pytest_prefix = 'cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/test_cudaq.py'
declared.append(next(c for c in latest if c.startswith(pytest_prefix)))
for cmd in declared:
    r = latest[cmd]
    commands.append({
        "command": cmd,
        "status": "passed" if r["exit_code"] == 0 else "failed",
        "exec_seq": r["seq"],
    })

report["validation"] = {"overall": "failed" if any(c["status"] == "failed" for c in commands) else "passed", "commands": commands}
report["entries"] = [entries[k] for k in sorted(entries)]
json.dump(report, open(REPORT, "w"), indent=2)
print(json.dumps(report["validation"], indent=2))
