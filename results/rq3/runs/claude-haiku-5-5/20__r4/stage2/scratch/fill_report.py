import json, sys

REPORT = sys.argv[1]
r = json.load(open(REPORT))
hits = {e['bc_id']: e for e in r['entries']}  # template entries, keyed by bc_id

NOT_FOUND = ("Locator run complete (passed, no unparsed or star-import files); "
             "0 locator hits for this BC's patterns. Grep of the client for the removed names "
             "finds no use.")

def set_entry(i, status, changed=(), evidence=(), notes=None, hit_count=None):
    e = hits[i]
    e['status'] = status
    e['changed_files'] = list(changed)
    e['evidence'] = list(evidence)
    e['notes'] = notes if notes is not None else NOT_FOUND
    if hit_count is not None:
        e['hit_count'] = hit_count

# Locator hits: 18:1, 20:1, 28:8, 29:2; BC 30 had 0 hits (missed by the locator, found by validation).
for i in range(0, 34):
    if i in (18, 20, 28, 29, 30):
        continue
    set_entry(i, 'not_found')

# Not in the locator's hit set, but the client's use is checked below.
set_entry(18, 'unaffected', hit_count=1,
    evidence=["utility/circuits.py:132-137: transpile(qc_measurement, backend=..., optimization_level=..., seed_transpiler=...)"
              " passes no translation_method"],
    notes="The only transpile call in the client does not pass translation_method, so the default translation path is "
          "used and the removed 'unroller' value is never given. No edit.")
set_entry(20, 'unaffected', hit_count=1,
    evidence=["utility/circuits.py:132-137: the same transpile call passes no layout_method"],
    notes="The transpile call does not pass layout_method, so 'noise_adaptive' is never used. No edit.")

set_entry(28, 'repaired', hit_count=8, changed=['utility/backends.py'],
    evidence=[
        "utility/backends.py:33 (original): from qiskit.providers.fake_provider import (FakeBackendV2, FakeSherbrooke, FakeGuadalupeV2)",
        "utility/backends.py:33 (now): from qiskit_ibm_runtime.fake_provider import (FakeSherbrooke, FakeGuadalupeV2)",
        "sandbox: qiskit_ibm_runtime 0.19.1 (the locked version) exports both fakes (seq 8)",
        "sandbox: 'python -c \"import utility.backends\"' passes after the change (seq 23)"],
    notes="FakeSherbrooke and FakeGuadalupeV2 moved to the runtime package (the Stage-1 adaptation). The runtime fakes may "
          "not match the 0.46.0 fakes' results (coupling map and noise model derived from them); the BC's RequireInfo says "
          "this was not verified here, and it has not been verified in this run either. "
          "requirements.txt: 'qiskit ~= 0.44' changed to 'qiskit ~= 1.0' (update policy); the lock pins qiskit==1.0.0.")

set_entry(29, 'repaired', hit_count=2, changed=['utility/backends.py'],
    evidence=[
        "utility/backends.py:36 (original): FAKE_PROVIDERS: Dict[str, FakeBackendV2] annotation",
        "utility/backends.py:36 (now): Dict[str, BackendV2] with 'from qiskit.providers import BackendV2'",
        "sandbox: FakeSherbrooke and FakeGuadalupeV2 subclass qiskit.providers.backend.BackendV2 (seq 9)"],
    notes="FakeBackendV2 was used only as a type annotation, never instantiated, so the annotation was switched to "
          "qiskit.providers.BackendV2, the base of the replacement fakes. Type-only change; no runtime behaviour changes. "
          "GenericBackendV2 was not needed because no test fake is constructed here.")

set_entry(30, 'repaired', hit_count=0, changed=['utility/tomography.py'],
    evidence=[
        "stage2/exec_log seq 16: 'cd /w && python main.py' failed: AttributeError: 'SamplerResult' object has no attribute 'decompose' (utility/tomography.py:64)",
        "utility/tomography.py:63-65 (now): measurements rebuilt as SamplerResult(quasi_dists=[qd], metadata=[md]) from result_group.quasi_dists / .metadata",
        "sandbox seq 17: qiskit 1.0.0 SamplerResult(quasi_dists, metadata) signature and per-circuit fields confirmed",
        "Stage-1 adaptation: 'use the result's own fields (data / metadata) directly'"],
    notes="Missed by the locator: the receiver result_group is an untraced parameter, so no SamplerResult pattern matched; "
          "the validation run found it. The 0.46.0 decompose() source could not be re-read: GitHub access was refused by "
          "this run's isolation hook. The per-circuit split is inferred from the BC's adaptation and from the client's own "
          "use of the split results (m.quasi_dists[0], measurements[0].metadata). main.py completes; the tomography numbers "
          "are not checked against the old output, so this repair needs review. experiments / num_experiments and "
          "EstimatorResult are not used by the client.")

env_note = "Environment BC; recorded, not locatable (Stage-1 type 'environment')."
set_entry(34, 'environment_checked', notes=env_note + " symengine==0.11.0 is in the locked environment (/locks/new.txt); the new environment installs and imports qiskit 1.0.0.")
set_entry(35, 'environment_checked', notes=env_note + " rustworkx==0.14.0 is in the locked environment, meeting the >=0.14.0 minimum.")
set_entry(36, 'environment_checked', notes=env_note + " The client does not import psutil or ply. The locked environment still lists psutil==5.9.8; it was left as locked (a pin is not moved).")
set_entry(37, 'environment_checked', notes=env_note + " The install log shows wheel installs only (no source build), so the Rust MSRV does not apply to this environment.")
set_entry(38, 'environment_checked', notes=env_note + " The sandbox is Linux; the macOS wheel floor does not apply to this environment.")

r['extra_install_commands'] = []
r['validation'] = {
    'overall': 'passed',
    'commands': [
        {'command': 'cd /w && python -c "import utility.backends"', 'status': 'passed', 'exec_seq': 23},
        {'command': 'cd /w && python main.py', 'status': 'passed', 'exec_seq': 24},
    ],
}
json.dump(r, open(REPORT, 'w'), indent=2)
print('entries:', len(r['entries']), 'overall:', r['validation']['overall'])
