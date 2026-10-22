"""Rewrite all numbered subjects: the ten switched to the bump commit, the rest
regenerated from their current source (quoted paths, whole test suite)."""
import json, shutil, subprocess, sys
from pathlib import Path
REPO = Path("/home/usr/workspace/quantum-breaking-change-analysis")
B = REPO / "migration_benchmark" / "subjects"
plan = dict(l.split() for l in open("/home/usr/workspace/rq3_work/audit/narrow_plan.txt"))
notes = {
 "001": "Qiskit 1.0 removed qiskit.execute, and the import in qoin/qrng.py fails. after is the commit that upgraded the version, c56ae8f0 \"Qoin v1.0.5\" (code: 5 files, +170/-68). The 11 commits that follow in the window (moving the docs, among others) are not included. RQ1 records the removal of execute in 0.46.3->1.0.0.",
 "003": "Qiskit 1.3 removed qiskit.dagcircuit.dagcircuit._additional_wires (a private name), and the import of each of the provider's modules fails. after is the commit that upgraded the version, 7034b932 \"feat: update to qiskit 1.3\" (code: 4 files, +7/-324). The 12 commits that follow in the window (CI, release settings and so on) are not included. The name does not appear in RQ1's record of breaking changes (matched by name).",
 "004": "PennyLane 0.15 replaced the analytic= argument with shots=None, and main.py raises a DeviceError when it creates a device (the exception is raised inside the library). after is the commit that upgraded the version, c22e462c \"updated pennylane requirement\": 2 lines that rewrite analytic as shots in get_device (code: 1 file, +2/-2). The 12 commits that follow in the window (adding the masking feature and so on) are not included.",
 "007": "Qiskit 1.0 removed qiskit.opflow, and the imports in hamiltonian/h2.py, kagome.py and vqe/custom_vqe.py fail. after is the commit that upgraded the version, 1f56da13 \"support qiskit 1.0\" (code: 6 files, +63/-166), which moved PauliSumOp to SparsePauliOp. The earlier benchmark made one task of two steps, up to the following 361c557 \"upgraded to qiskit 2.1.1\" (migrating fake_backend); it was narrowed to one migration.",
 "009": "Qiskit 1.0 removed qiskit.IBMQ, and the imports in qmuvi/quantum_simulation.py and video_generation.py fail. after is the commit that upgraded the version, cc247bfe \"upgraded to qiskit v2.1.2 and moviepy v2.2.1, …\" (code: 19 files, +428/-354). The same commit also migrates moviepy 1 -> 2 (a co-migration). The 12 commits that follow in the window (CI and so on) are not included.",
 "011": "No exception is raised; with Qiskit 2, a number in the output of run/state_prep.py changes from 1296 to 144. after is the commit that upgraded the version, 60f61e8a \"Feature/qiskit 2 update (#63)\" (code: 4 files, +56/-13), and its output keeps the new value (in the earlier manual check, the assertion on the number of MCX gates in the repository's tests had been relaxed).",
 "012": "Qiskit 2.0 removed ProviderV1, and the imports of the local and remote providers fail. after is the commit that upgraded the version, 19d13f4e \"feat!: migrate to Qiskit 2.5\" (code: 15 files, +628/-236). The 4 commits that follow in the window (fixes to control flow, added tests) are not included. RQ1 records the removal in 1.4.6->2.0.0.",
 "013": "Qiskit 2.0 removed ProviderV1, and the import in _qiskit_provider fails. after is the commit that upgraded the version, dfc6cf2b \"[main] Update src files for Qiskit 2.0\" (code: 5 files, +8/-18). The following a7c5c93 \"Update to Qiskit 2.0 (#32)\" is not included. RQ1 records the removal in 1.4.6->2.0.0.",
 "014": "Qiskit 1.0 removed qiskit.__qiskit_version__, and the import in client/purplecaffeine/core.py fails. after is the commit that upgraded the version, 1b1a05ea \"Upgrade Qiskit & Django (#138)\" (code: 4 files, +7/-11). The same commit also upgrades Django (on the api_server side). The 10 commits that follow in the window (dependabot) are not included. The name does not appear in RQ1's record of breaking changes (matched by name).",
 "024": "Qiskit 1.0 removed qiskit.Aer and qiskit.execute, and the modules of src/pqca and the tests fail with AttributeError. after is the commit that upgraded the version, 1a98df68 \"Update for qiskit 1.0\" (code: 6 files, +22/-10), which rewrote them with qiskit_aer's AerSimulator and backend.run. The following e0bced7 \"Use Sampler method to get results\" and others are not included. RQ1 records the removal of Aer in 0.46.3->1.0.0.",
}
for d in sorted(B.glob("0*")):
    no = d.name
    sj = json.loads((d / "subject.json").read_text())
    if no == "010":
        continue                                  # manual_fix: edited by hand
    if no in notes:
        src, note = "narrow/" + plan[no], notes[no]
        shutil.rmtree(d / "after"); shutil.rmtree(d / "locks")
    else:
        src, note = sj["verified"]["harness"], sj["review"]
    r = subprocess.run([str(REPO / ".venv/bin/python"), "rq3/publish.py", src, sj["name"], sj["kind"], note],
                       cwd=REPO, capture_output=True, text=True)
    print(no, (r.stdout or r.stderr).strip().splitlines()[-1][:150], flush=True)
