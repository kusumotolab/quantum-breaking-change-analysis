import json
import sys

REPORT = sys.argv[1]
LOCATE = sys.argv[2]

report = json.load(open(REPORT))
hits = json.load(open(LOCATE))["hits_per_bc"]

CLIENT = "qvtsim/transpiler_passes.py"

special = {
    1: dict(
        status="not_found",
        evidence=[
            "locate-run hits_per_bc[1] = 0 (complete run)",
            "grep scan: DAGCircuit.compose is never called; compose calls are on QuantumCircuit (qvtsim/utils.py:88,91; qvtsim/transpiler_passes.py:347-364) and QuantumError (qvtsim/error_models.py:98,107)",
        ],
        notes="No DAGCircuit.compose call site in the client. The compose calls found by text scan are QuantumCircuit / QuantumError receivers, outside this BC.",
    ),
    2: dict(
        status="repaired",
        changed_files=[CLIENT],
        evidence=[
            "locator hits: transpiler_passes.py:176 (affected), :217 (unaffected: two arguments), :232 (affected)",
            "0.37 signature in sandbox: DAGCircuit.apply_operation_back(self, op, qargs=(), cargs=()); reads the condition from op.condition",
            "probe (seq 11, not a validation command): conditional u2/u1 ops keep their condition through the pass",
            "validation exec_seq 9 passed",
        ],
        notes=(
            "Removed the fourth positional argument (the old node condition) at :176-180 and :232-237. "
            "The BC's c_if Adaptation is not needed: in 0.37 the condition is read from op.condition, so it travels with the instruction. "
            "Line :217 passes two arguments and is unchanged. "
            "Limit: the 0.18.3 source could not be checked in this stage (GitHub access refused by the isolation hook), so the claim that the old node condition always equals op.condition is not verified against the old version; "
            "the QV notebook does not exercise conditional ops, so validation does not cover this branch; the probe does."
        ),
    ),
    3: dict(
        status="repaired",
        changed_files=[CLIENT],
        hit_count=1,
        evidence=[
            "validation exec_seq 6 (unedited code) failed: AttributeError 'DAGOpNode' object has no attribute 'type' at transpiler_passes.py:146",
            "locator: 0 hits (nd is untraced via dag.predecessors); found by the supplemental text scan at :146",
            "0.37: DAGOpNode is exported from qiskit.dagcircuit; DAGNode has no type attribute (sandbox probe)",
            "validation exec_seq 9 passed",
        ],
        notes=(
            "Replaced nd.type == 'op' with isinstance(nd, DAGOpNode) and added DAGOpNode to the qiskit.dagcircuit import. "
            "RequireInfo asked for a per-call-site check: dag.predecessors() yields in/out wire nodes as well as op nodes, so the isinstance test matches the old 'op' filter. "
            "The other DAGNode attribute reads (op/qargs/cargs at :177-179, :185, :201-203, :233-235) are on block nodes that are DAGOpNodes, and those attributes remain on DAGOpNode in 0.37; unchanged."
        ),
    ),
    4: dict(
        status="not_found",
        evidence=["locate-run hits_per_bc[4] = 0 (complete run)", "grep scan: no Pauli import or use; text hits are np.kron and np.random only"],
        notes="No qiskit.quantum_info.Pauli use in the client. np.kron (error_models.py:60) and np.random (analysis_functions.py, confidence_interval_funcs.py, utils.py) are numpy, not Pauli.",
    ),
    13: dict(
        status="unaffected",
        hit_count=2,
        evidence=[
            "locator hits: transpiler_passes.py:118 (self.mirror = mirror) and :209 (self.mirror in mirror_decomposer call)",
            "source context: self is ApproxBlocks(TransformationPass); mirror is its own __init__ parameter, not an Instruction",
            "grep scan: no .mirror() call anywhere in the client",
        ],
        notes="Both low-confidence hits are attribute reads/writes on the pass object, not Instruction.mirror(). Nothing to repair.",
    ),
    21: dict(
        status="not_found",
        evidence=["locate-run hits_per_bc[21] = 0 (complete run)", "grep scan: the only 'optimize' text hit is the import of scipy.optimize.root_scalar (utils.py:24)"],
        notes="The client does not call Optimizer.optimize(). The text hit is an import from scipy, not qiskit.",
    ),
    36: dict(
        status="environment_checked",
        evidence=[
            "grep: no python-constraint / constraint / CSPLayout reference in the client (setup.py, requirements.txt, qvtsim/, notebooks/)",
            "env/locks/new.txt does not list python-constraint",
        ],
        notes="The client needs no csp-layout extra and does not import python-constraint. Nothing to change.",
    ),
    35: dict(
        status="environment_checked",
        evidence=["workspace/setup.py python_requires='>=3.8'", "sandbox image pybd-py:3.9 (Python 3.9.25 per uv venv)"],
        notes="The client's minimum Python is 3.8, above the 3.7 minimum; the image is 3.9. Nothing to change.",
    ),
    37: dict(
        status="environment_checked",
        evidence=["env/locks/new.txt pins retworkx==0.11.0 (installed in sandbox)", "client does not declare retworkx"],
        notes="The installed retworkx meets the 0.11.0 minimum. Declared by the lock, not by the client; nothing to change.",
    ),
    38: dict(
        status="environment_checked",
        evidence=["env/locks/new.txt pins matplotlib==3.5.1 (installed in sandbox)", "workspace/setup.py matplotlib>=3.5.1"],
        notes="The installed matplotlib meets the 3.3 minimum for the mpl drawers. Nothing to change.",
    ),
    39: dict(
        status="environment_checked",
        evidence=["the sandbox install of env/locks/new.txt succeeded without any source build (42 packages installed; wheels only)"],
        notes="No Rust build is needed in this environment. The only source build in the install step is the client itself (pure Python).",
    ),
}

for entry in report["entries"]:
    bc = entry["bc_id"]
    spec = special.get(bc)
    if spec is None:
        entry.update(
            status="not_found",
            hit_count=hits.get(str(bc), 0),
            changed_files=[],
            evidence=[f"locate-run hits_per_bc[{bc}] = {hits.get(str(bc), 0)} (complete run)"],
            notes="No affected use in the client; the locator is complete and no text-scan candidate for this BC is affected.",
        )
    else:
        entry.setdefault("hit_count", hits.get(str(bc), 0))
        entry.setdefault("changed_files", [])
        entry.update(spec)
        entry.setdefault("notes", "")
        entry["hit_count"] = spec.get("hit_count", entry["hit_count"])

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {
            "command": "cd /w/notebooks && python /tools/nb2py.py '/w/notebooks/QV fitter example.ipynb' /tmp/nb.py && python /tmp/nb.py",
            "status": "passed",
            "exec_seq": 12,
        }
    ],
}

json.dump(report, open(REPORT, "w"), indent=2)
print("entries:", len(report["entries"]))
