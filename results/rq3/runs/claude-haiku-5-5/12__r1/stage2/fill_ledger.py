"""Fill the Stage-2 repair ledger with dispositions (scratch script, stage2 only)."""
import json
import sys

STAGE2 = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/12__r1/stage2"
REPORT = f"{STAGE2}/repair_report.json"
PREFLIGHT = f"{STAGE2}/preflight.json"

report = json.load(open(REPORT))
preflight = json.load(open(PREFLIGHT))
entries = {e["bc_id"]: e for e in report["entries"]}

LOCATE = "locate-run.json: complete AST run, 0 hits for this BC"
SUPP = "supplemental-run.json (text-only, low): every hit reviewed, see notes"

repaired = {
    4: dict(
        changed_files=["client/purplecaffeine/core.py", "client/tests/test_trial.py"],
        evidence=[
            "locate-run.json: core.py:16,259,260; tests/test_trial.py:9,58 (pattern 4, high)",
            "sandbox seq 8: baseline ImportError on `from qiskit import __qiskit_version__` under qiskit 1.0.2",
            "sandbox: qiskit 1.0.2 exposes __version__ (probed); release note __qiskit_version__11305 maps "
            "__qiskit_version__['qiskit-terra'] -> __version__",
        ],
        notes=(
            "core.py: import changed to __version__; __exit__ records one entry "
            "add_version('qiskit-terra', __version__) instead of looping over the removed dict. "
            "Stored key stays 'qiskit-terra' per the release note mapping, but the value is now the "
            "qiskit metapackage version (1.0.2), not the terra version. Other keys of the old dict "
            "(qiskit-aer, etc.) are no longer recorded. "
            "test_trial.py: import changed; the expectation became [['qiskit-terra', __version__]], "
            "the same strictness against the new source of the value."
        ),
    ),
    6: dict(
        changed_files=["docs/guides/03_tracking_qubo.ipynb", "requirements-dev.txt"],
        evidence=[
            "locate-run.json: notebook 03_tracking_qubo.ipynb lines 1,2 (imports, high), calls at 24,26,49,52 (high)",
            "sandbox seq 13: qiskit_algorithms.minimum_eigensolvers QAOA/SamplingVQE and "
            "qiskit_algorithms.optimizers COBYLA import under qiskit 1.0.2 (qiskit-algorithms 0.2.1, --no-deps)",
            "sandbox seq 13: signatures accept the notebook's call keywords (sampler, optimizer, callback, ansatz)",
            "bc_final_list RequireInfo: QuantumInstance has no replacement; the notebook uses none",
        ],
        notes=(
            "Only the two import lines were renamed qiskit.algorithms -> qiskit_algorithms. Calls are unchanged. "
            "The string labels 'qiskit.algorithms.optimizers.COBYLA' passed to trial.add_parameter are recorded "
            "text, not API uses; left as-is. "
            "Companion package qiskit-algorithms==0.2.1 added to requirements-dev.txt (the root dev manifest, "
            "where qiskit_optimization for this guide is declared). "
            "CAVEAT: qiskit-algorithms 0.2.1 declares a dependency on qiskit-terra (resolved as 0.46.1 by a dry run), "
            "which qiskit 1.0.2 does not use; it was installed with --no-deps and the imports work, but a "
            "normal `pip install -r requirements-dev.txt` would pull qiskit-terra alongside qiskit 1.0.2. "
            "The notebook was NOT executed end-to-end: qiskit_optimization is not in the environment, and the "
            "notebook is not a declared validation command."
        ),
    ),
    51: dict(
        changed_files=["client/purplecaffeine/widget.py"],
        evidence=[
            "bc_final_list BC 51: default matplotlib style changed to 'iqp'; old look is 'clifford'; "
            "affects calls that do not pass style",
            "AST locator missed this call (receiver `circuit` is untraced, from self.selected_trial.circuits); "
            "found by text sweep of client/ for `.draw(`",
            "sandbox seq 19/20: validation passes after the edit",
        ],
        notes=(
            "widget.py:337 circuit.draw('mpl', ax=axis) -> circuit.draw('mpl', ax=axis, style='clifford') "
            "to keep the pre-upgrade output (the BC's documented adaptation). Trade-off: style is now passed "
            "explicitly, so a user's circuit_mpl_style config no longer applies to this widget tab. "
            "Drop style= to accept the new 'iqp' default instead. "
            "Other draw(fold=-1) in docs/guides/01_* is the text drawer, not affected."
        ),
    ),
}

environment = {
    55: "client/setup.py declares python_requires='>=3.7' (unchanged). Sandbox runs Python 3.11.17, which "
        "satisfies qiskit 1.0.2 (>=3.8). The declaration still admits 3.7, which qiskit 1.0.2 cannot install on; "
        "left for the maintainer, as it is a support-policy decision.",
    56: "Sandbox probe: symengine 0.11.0 installed (lock new.txt), meets >=0.11.",
    57: "Sandbox probe: rustworkx 0.14.2 installed (lock new.txt), meets >=0.14.0.",
    58: "Sandbox probe: numpy 1.26.4 installed (lock new.txt), within <2.",
    59: "Sandbox probe: psutil absent; client does not import psutil or pass num_processes-dependent calls.",
    60: "Client does not call plot_gate_map, plot_coupling_map, plot_error_map or plot_circuit_layout "
        "(text sweep). graphviz is not installed in the sandbox and is not needed by the client.",
}

not_found_notes = {
    44: "Pauli keyword args (x, z, label) are not used; the notebook's Pauli('YIIZ') is positional output text.",
    48: "No apply_operation_back/front use in the client.",
    52: "XGate() is constructed only inside Operator(XGate()) in test_trial.py; no assignment to "
        "label/condition/duration/unit anywhere in client/.",
}

unaffected_notes = {
    7: "docs/conf.py `extensions = [` matched the name 'extensions' (Sphinx config, not qiskit.extensions).",
    19: "Text hits are the string/path 'test' in client tests and api_server, not qiskit.test.",
    25: "Hits are admin.site.register / router.register (Django), not Bit.register/index.",
    33: "Hits are notebook prose, not pulse builder calls.",
    40: "Hit is a 'utils' name collision (purplecaffeine.utils), not qiskit.utils backend modules.",
    41: "Hits are Django settings strings (postgresql, template backends), not qiskit fake providers.",
    53: "Hits are purplecaffeine.utils imports (TrialEncoder/Decoder), not qiskit.scheduler.utils.",
}

for bc_id, e in entries.items():
    if bc_id in repaired:
        e.update(status="repaired", **repaired[bc_id])
    elif bc_id in environment:
        e.update(status="environment_checked", changed_files=[], evidence=[
            {55: "client/setup.py; sandbox python 3.11.17 (version probe)",
             60: "text sweep of client/ for plot_* gate-map calls"}.get(
                bc_id, "sandbox probe after the install commands (exec seq 16)")
        ], notes=environment[bc_id])
    elif bc_id in unaffected_notes:
        e.update(status="unaffected", changed_files=[], evidence=[SUPP],
                 notes=unaffected_notes[bc_id])
    else:
        e.update(status="not_found", changed_files=[], evidence=[LOCATE],
                 notes=not_found_notes.get(bc_id, "No text or AST hit for this BC in the client."))

report["extra_install_commands"] = [
    "uv pip install --no-deps --exclude-newer 2024-03-18T16:20:31-04:00 qiskit-algorithms==0.2.1",
]

declared_validation = preflight["validation_commands"]
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": declared_validation[0], "status": "passed", "exec_seq": 19},
        {"command": declared_validation[1], "status": "passed", "exec_seq": 20},
    ],
}

json.dump(report, open(REPORT, "w"), indent=2)
open(REPORT, "a").write("\n")
print("statuses:", {s: sum(1 for e in report["entries"] if e["status"] == s)
                     for s in sorted({e["status"] for e in report["entries"]})})
sys.exit(0)
