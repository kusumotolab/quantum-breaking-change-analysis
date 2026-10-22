# Manual check of the 40 priority windows (2026-10-12)

The verdicts are from `runs/` (the main run, started at 12:01, image rq3v3). The criteria are
those of migration_benchmark/README: (1) runs with the old version, (2) breaks with the new
version, (3) fixed by after; and the reasons for exclusion (nondeterminism, a peripheral
dependency, a patch that is not a migration, a change in display only). The harness's
conditions are A (before @ old), B (before @ new) and C (after @ new).

## Accepted (10 migrations)

| Window | Library | How it breaks | Notes |
|---|---|---|---|
| ACE07-Sev/Qoin 0.45.2→1.0.2 | Qiskit | `execute` removed | Already accepted in the pilot |
| AlessandroPoggiali/QVAR 1.2.4→2.1.2 | Qiskit | `Sampler` (V1) removed | Already accepted in the pilot |
| Alice-Bob 1.2.4→1.3.1 | Qiskit | `_additional_wires` removed | Already accepted in the pilot |
| Alice-Bob 1.3.1→2.5.2 | Qiskit | `ProviderV1` removed | New. "feat!: migrate to Qiskit 2.5". The window also holds fixes to control flow and tests |
| C2-Q/C2Q 1.4.3→2.5.0 | Qiskit | `Estimator` (V1) removed | Already accepted in the pilot. With this window's after (56837ba), C fails because qiskit-aer does not support 2.5 yet. Fixed with the benchmark's after (42e9cb6) |
| CERN-QTI/quantum-gates 1.2→2.0 | Qiskit | `ProviderV1` removed | New. "Update to Qiskit 2.0 (#32)" |
| IceKhan13/purplecaffeine 0.43→1.3.0 | Qiskit | `__qiskit_version__` removed | New. Replaced by `__version__` |
| Psrit/paulicirq 0.8.2→0.13.1 | Cirq | `TrialResult` removed | New. To `cirq.Result`. tensorflow is upgraded in the same commit. py3.7 |
| ddinesan/PennyLane 0.7→0.8 | PennyLane | IndexError with p=2 (with p=1 too, the result changes: the objective goes from 4.0 to 3.0) | New. A fork of PennyLaneAI/qml. The fix is 2 lines. py3.7 |
| cirKITers/masKIT 0.14.1→0.15.1 | PennyLane | `analytic=` raises DeviceError | Already accepted in the pilot |

## Conditional (1)

- amazon-braket-pennylane-plugin 0.14.1→0.15.1 (PennyLane): fixes the removal of `pennylane.qnodes`.
  The window ran for the first time after the measure against yanked releases. It includes a
  feature unrelated to the window (#66, a density matrix simulator).
  ShoosounS47's window of the same change is a duplicate from a fork.

## Dropped (18)

| Window | Reason |
|---|---|
| CartwheelX/QuRiFT 0.38→0.39 | (3) does not hold (after also fails on `qiskit.providers.aer`) |
| ColibrITD-SAS/mpqp 0.45→1.1 | (3) does not hold. No code change in the window |
| MatchCake 0.39→0.43 | (3) does not hold (`>=0.43` resolves to 0.44 by date, and after also fails on the removal of `AnyWires`) |
| MatchCake 0.32→0.39 | A false silent (only the output of `qml.about()`). same after the fix to compare.py |
| ddinesan 0.8→0.9 | As above |
| inojeon/pennylane-kq 0.20→0.40 | after reorganises the modules (29 files +4472/-1242); (3) cannot be confirmed |
| qNetVO 0.20→0.21 | With v0.21's mandatory `requires_grad`, B fails inside PennyLane (an example for the paper). But the developers deleted the notebook folder and wrote new demos: not a migration patch |
| qNetVO 0.20→0.22, 0.21→0.22 | (3) does not hold (after also fails on the PauliRot generator) |
| ChitambarLab/qNetTI 0.27→0.28 | `quantum_fn` is an API of qnetvo (a peripheral library of the same lab). It showed as client because the TypeError is raised at the call site |
| JoelMathewC 0.39.2→0.39.3 | The optional dependency pylatexenc is missing; (3) does not hold |
| ReCirq, 2 windows; unitary, 2 windows | Sampled values differ because Cirq's random sequence changed (unitary is a copy of ReCirq) |
| quantify, 2 windows (emapuljak, quantumresource) | Only the repr, `cirq.TOFFOLI.on(...)` → `cirq.TOFFOLI(...)` |
| ShoosounS47 plugin 0.14.1→0.15.1 | A duplicate from a fork |

## Changes to the harness

- compare.normalise now drops the block of `qml.about()` (output that contains "Installed devices:").
  This does not affect the processes already running, so every window is judged again with
  reverdict once all have finished.
- A TypeError raised at the call site (an unexpected keyword) cannot be attributed to a
  library's API from the traceback. It is picked up in the manual check.

## Round 2 (10 candidates, 15:00)

- Accepted (narrow window): amazon-braket-examples, PennyLane 0.30→0.31, with after set to the
  commit that upgraded the version, ad1319a (#306). The fix is one line, `qml.grouping` → `qml.pauli`.
  (1)(2)(3) confirmed in narrow/, and the lock replay reproduced.
- Dropped: qNetVO 0.27→0.28 (the fix is mixed into a feature commit, and the upgrading commit alone
  does not fix it), Qcover 0.31→0.33 (a commit of only "update" with ±7k lines; qiskit.aqua was
  dropped from the metapackage), KOSASIH, 3 windows, and Le-Poisson ((3) does not hold), rizkyikiw42
  (a duplicate from a fork of the plugin), Luj8n (Grover only picks at random among equally likely
  solutions), Manideep (updated calibration data of a fake backend; recorded for the paper as an
  example of a behaviour change that raises no exception, not taken into the benchmark).

## Writing into migration_benchmark (15:30)

The 17 confirmed windows were written with rq3/publish.py (format rq3-subject-2, with locks/).

Correction: in piQture, B's first failure is numpy 1.24's ValueError on ragged arrays, and the
harness had recorded it as the break (pytest -x). Run without -x in the lock environment, Qiskit
1.0's AttributeErrors on `cnot` (20) and `mct` appear. As a Qiskit migration it is right, and numpy
is a co-migration. subject.json was fixed by hand and manual_fix set. triage.py gained the flag
"judged by tests on the first failure only".

## Round 3 (8 candidates, 15:40)

- Accepted: TSP_QAOA 0.45.1→1.0.1 (`qiskit.execute_function` removed, one commit), qvtsim
  0.30.1→0.37.0 (`.type` of DAG nodes → `hasattr(nd, 'op')`, one commit), cutqc2 1.2.4→2.1.1 (narrow
  window: after set to the upgrading commit c7563c7; where `DAGOpNode` is imported from changed). The
  lock replay of all three reproduced, and they were written.
- On hold: LukasMoninger/QML-Toolbox 0.30→1.2.4. What broke is `qiskit.providers.aer` (a namespace
  that qiskit-aer provided), not an API of Qiskit itself. Whether to treat it as a peripheral
  dependency needs a decision.
- Dropped: quantum-xyz, 2 windows; QaCoCo; qmeans ((3) does not hold).
- replay.py's verdict fixed: an entry that breaks only needs A to run, not the output to match (the
  QV fitter of qvtsim gives different output on every run). A silent entry still needs the output to
  match.
- A limit of matching against RQ1: before Qiskit 1.0, RQ1 has the versions of terra and the windows
  those of the metapackage, so the ranges do not overlap and the matching does not work.

## WSL stopped (16:11) and resumed (17:50)

The free space on the host's C: drive fell to 21 GB (uv cache 424 GB, VHD 839 GB), and Windows
stopped the VM. The cache and old images were deleted, and the VHD was compacted (272 GB; 550 GB
free on C:). The 6 windows that had stopped were moved aside to runs_incomplete_crash/, and the run
resumed with 3 in parallel (run_all_part2.log).

## Round 4 (2 candidates, 17:55)

- Accepted: UST-QuAntiL/circuit-cutting-service 0.43→1.0.2 (`circ.qasm()` → `qasm2.dumps(circ)`;
  judged by the tests, and the first failure was confirmed to be qasm). Lock replay reproduced, and
  written.
- Dropped: UST-QuAntiL/quantum-circuit-generator 0.39.5→0.44.0 (the fix to `linear_solvers` is mixed
  into feature commits such as adding Shor, and the upgrading commit 2b34507 changes only
  requirements.txt).

## Round 5 (5 that had been missed, 18:10)

After the restart, the sorting looked at the wrong range, and 4 windows sorted before the stop and
1 new one had not been seen.
- Accepted: UTokyo-ICEPP/qc-workbook 1.4.2→2.1.0 (`BackendPropertyError` and `properties()` removed,
  one file) → 022. Zhaoyilunnn/qdao 0.39→1.1.1 (narrow window: the upgrading commit 25f0398,
  `qiskit.qasm.exceptions` → `qiskit.qasm2`; a latent bug, importing `QASM2Error` and raising
  `Qasm2Error`; example.py/ipynb also fail with after, so they are left out) → 023.
- On hold (no longer bundled in the metapackage): UST-QuAntiL/Quokka (`qiskit.providers.ibmq`),
  UST-QuAntiL/qiskit-service (`qiskit.ignis`). Same treatment as QML-Toolbox
  (`qiskit.providers.aer`); needs a decision.
- Dropped: VAgarwal46/Google-Capstone ((3) does not hold; the diff does not touch the name).

## Numbering the benchmark (the authors' proposal, 18:20)

The confirmed windows were renamed subjects/001.. (in the order confirmed; numbers are never
reassigned). index.csv's id became the number, and columns name (the original ID) and url were
added. The 5 unconfirmed ones of the earlier benchmark keep their names. publish.py finds an
existing number by name and gives a new window the next number. Fixed at the same time: an entry
that breaks and is not fixed by after is not listed (003's substitute_node_with_dag.py was left
out), and rewriting carries the earlier benchmark's note over as note_v1 (QVAR's restored from git).

## Round 6 (8 candidates, 18:50)

Nothing accepted.
- Dropped: FragQC, bg-wa, codeWithUtkarsh, cometta 0.41→1.1.0 ((3) does not hold), cometta
  1.1.0→2.1.1 (after is the same commit as 007's, 361c5579: part of 007's window), QuanONet (silent,
  but the difference is environmental: whether mindquantum / torchquantum is present),
  quantum_linear_solvers (an unfinished migration the developers describe as "imports updated, tests
  failing", 70 files including generated ones).
- Recorded for the paper: Zhaoyilunnn/quantum-computing-resources 1.1.1→1.3.0,
  learning/qec/IBM_nature_2024/heavy_hex_code.py. The probabilities stay the same, but the measured
  syndrome bits change from 000 to 010 in every row (no exception). The developers' after also keeps
  the new values (keeps_new), so it is not a task. The cause was not investigated.

## Round 7 (8 candidates, 19:30)

- Accepted: hmillerbakewell/partitioned-quantum-cellular-automata 0.42→1.3.2 (`qiskit.Aer` and
  `execute` → SamplerV2 and a pass manager, 6 files +31/-15) → 024.
- Dropped: zx 1.1.0→2.3 (the same commits as 008, before and after), qmuvi, 2 windows (the same
  before as 009, only after differs), ymcirc 1.2→2.1 (the same before as 011),
  dlyongemallo/quantum-computation ((3) does not hold), haiqu-ai/rivet and exfil0/FalconOne-IMSI
  (silent, but after also keeps the new values, so there is nothing to fix).
- A window with the same before commit is treated as the same migration as the confirmed one (only
  the end point of after differs).

## Final check (21:00–22:30, the authors' instruction: "ship only what is truly usable")

- The 4 on hold (the Braket plugin, and the 3 no longer bundled in the metapackage) were excluded.
- Every window got the rule "if (1)(2)(3) hold with the upgrading commit, make it after", and 10
  were replaced (001 003 004 007 008 009 011 012 013 014 024). 007 became one migration, 0.41→1.1.
- Running each shipped RUN.md as it is in a fresh container (rq3_work/audit/run_md_audit.py): all 24
  as stated for (1)(2)(3). Faults of RUN.md found by the check: a path with spaces not quoted (019),
  and -x on the tests (in 010, numpy's failure shows first).
- Entries that the lock replay had lost before the verdict criteria were fixed were restored (002's
  test.py, 016's QAOA). The notes were matched mechanically against the entries, and the notes of
  007 (qiskit.algorithms) and 020 (quantumregister) were completed.

## Round 8 (8 candidates, 23:00–23:50)

- Accepted: malteschade/Quantum-Wave-Equation-Solver 0.46→1.0.2 (narrow window: the upgrading commit
  645bc311; FakeBackendV2 and others to qiskit_ibm_runtime.fake_provider) → 025. Passed both the
  lock replay and the RUN.md check.
- Dropped: pauliopt (keeps_new), shidsa6 and snagies ((3) does not hold),
  munich-quantum-toolkit/problemsolver (the upgrading commit is a feature PR, #152, and the
  migration cannot be cut out), qiskit-scaleway (the window mixes in features such as IQM
  integration, and the upgrading commit is a WIP that does not fix everything),
  sevetseh28/quantum_studies (entries that are not fixed remain), ruihao-li 0.23.1→1.0.2 ((1)(2)(3)
  hold with the upgrading commit, but the old side's lock mixes qiskit-terra 0.23.1 and qiskit 1.0.2
  and cannot be reproduced from the lock: filling in a missing import pulled in Qiskit 1.0).

## Misread declarations (pointed out by the authors, 23:50–00:40)

The record of 023 (qiskit==0.39.0) disagrees with before/. from_spec/to_spec in windows.csv are
read from the history of the declarations and can disagree with the declarations in the before/after
commits: only the operator changed (==0.43.0 → >=0.43.0), the declaration disappeared (qdao), or the
version was upgraded again inside the window (after declares a newer version than recorded). All
1,033 windows were checked; the 252 whose resolved old or new version, or distribution name, changes
were moved aside to runs_stale_spec/, and windows with no declaration are undeclared.
harness.tree_spec reads the declaration from the before/after commits (a pin with == / ~= first;
otherwise the range resolved by date, the authors' decision). Of the 25 confirmed, 009, 012, 014 and
023 were moved aside to held_subjects/ (and removed from index.csv). For the other 21, the version
resolved from the commit's declaration was confirmed to match the record. Whether to accept 009, 012
and 014 is decided again when the windows moved aside are redone (023, with no declaration, is out).
- Added (00:50): for 009, 012 and 014, the lock replay itself had reproduced (matching another
  session's 24/24). The only problem was that the old version did not follow the commit's
  declaration, so the narrow windows were redone with the fixed harness. 009 with the pin
  qiskit==0.45.1 in before's requirements.txt, and 012 with 1.4.6, qiskit>=1.3.1,<2.0 resolved by
  date, passed (1)(2)(3), the lock replay and the RUN.md check, and were restored under the same
  numbers. 014 was excluded: qiskit>=0.43.0 resolved at before's date (2024-02-21) gives 1.0.0, which
  does not run on the old side (old_fails). 023 was excluded for having no declaration. 23 confirmed
  (014 and 023 are missing numbers).

## Round 9 (10 candidates, 01:20, unattended)

Windows that came back from the rerun with the harness whose declarations were fixed. Nothing new
accepted.
- The same migration as one already confirmed: Alice-Bob 1.3.1→2.5 (012), purplecaffeine (014).
- Dropped: qNetVO 0.20→0.22, Qcover, Quokka (for the same reasons as before), mpqp 0.45.0→1.1 and
  2.2.3→2.3.0, CartwheelX 0.32.1→0.38.0, HelloblueAI/Bleu.js 1.1.0→1.4.2, quantum-circuit-generator
  0.36.1→0.39.2 ((3) does not hold).

## Round 10 (8 candidates, 01:40)

Nothing new accepted. cometta 0.41→1.1.0 (the same migration as 007) and qmuvi 0.39.4→2.1.2 (009)
are already confirmed. quantum_linear_solvers, problemsolver, rivet and qmuvi 0.39.4→0.45.1
(qiskit.providers.aer) are dropped for the same reasons as before. quantum-circuit-generator
0.39.2→0.39.5 is same with the upgrading commit 8864721 (a feature PR adding Knapsack); it breaks
only after a second upgrade inside the window, and the fix is mixed into feature work, so it is
dropped.

## Round 11 (9 candidates, 02:50–03:20)

- Accepted: recruit-communications/pyqubo, dimod 0.7.4→0.8.4 (SampleSet.variable_labels →
  variables) → 026. The old version is the lower bound of the declaration dimod>=0.7.4. The
  upgrading commit alone does not fix it, so the whole window (6 commits, 8 files +43/-28, all for
  dimod 0.8). Passed both the lock replay and the RUN.md check. The first dimod task.
- Dropped: the qiskit-aer windows of QVAR, CERN and TSP_QAOA (what breaks is Qiskit itself, the same
  migrations as 002, 013 and 018), orquestra-qiskit (qiskit.providers.ibmq), QaCoCo ((3) does not
  hold), the dimod / dwave-system windows of dwave-ocean-sdk (what broke is dwavebinarycsp.factories,
  a peripheral), pyRiemann-qiskit (with the upgrading commit, the removal from
  qiskit-machine-learning fails first, and the whole window is a co-migration of Qiskit,
  qiskit-machine-learning and qiskit-algorithms that cannot be cut apart).

## The main run completed (10-13 07:14)

All 1,033 windows finished (the watcher confirmed "0 to run" last and stopped). The last 7
candidates: nothing accepted. Every window was judged again with reverdict on the latest compare.py
(the only change: ddinesan 0.8→0.9, silent→same. reverdict had rewritten undeclared as no_runs, so
43 windows were restored, and undeclared was excluded from harness.reverdict).
Verdicts: same 357, old_fails 191, unresolved 120, no_upgrade 85, breaks:client 76, undeclared 43,
no_entry 42, old_env_fails 37, breaks:peripheral 22, nondeterministic 15, new_env_fails 14, silent
14, breaks:target 6, breaks:unknown 6, breaks:missing_module 5. All 96 candidate windows of the
harness were checked by hand.
The benchmark has 26 tasks (Qiskit 21, PennyLane 3, Cirq 1, dimod 1; 25 stop working, 1 changes its
results).
