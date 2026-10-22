# A migration benchmark for quantum software libraries

22 migration tasks from real GitHub repositories: upgrading a library broke the code, and
the developers fixed it themselves. For every task, breaking and fixing were confirmed by
running the code, in environments built from the shipped locks alone.

## The task

`before/` runs with the old version of the library and breaks with the new one. The task is
to repair `before/` so that it runs with the new version. `after/` is the answer the
developers wrote in the same situation.

For all 22 tasks, the following three facts hold in environments that install the locks of
`locks/` as they are:

    (1) before/ @ old version   runs                         locks/before_old.txt
    (2) before/ @ new version   breaks (or changes results)  locks/before_new.txt
    (3) after/  @ new version   runs                         locks/after_new.txt

In 21 tasks the code stops working, and in one (09) its results change. The libraries are
Qiskit (17), PennyLane (2), dimod (2) and Cirq (1).

## The tasks

A * in `after` marks a task whose answer is the commit that upgraded the version itself:
when that commit alone satisfies (3), it is `after/`, so that unrelated commits that follow
(features, CI, documents) are not part of the answer.

| No | Library | Versions | Repository | before → after | What breaks |
|---|---|---|---|---|---|
| 01 | Qiskit | 0.45.2→1.0.2 | [ACE07-Sev/Qoin](https://github.com/ACE07-Sev/Qoin) | `8311eb9`→`c56ae8f`* | `qiskit.execute` removed |
| 02 | Qiskit | 1.2.4→2.1.2 | [AlessandroPoggiali/QVAR](https://github.com/AlessandroPoggiali/QVAR) | `496faf2`→`d10df52` | The V1 `Sampler` removed |
| 03 | Qiskit | 1.2.4→1.3.1 | [Alice-Bob-SW/qiskit-alice-bob-provider](https://github.com/Alice-Bob-SW/qiskit-alice-bob-provider) | `43bee3d`→`7034b93`* | The private name `_additional_wires` removed |
| 04 | PennyLane | 0.14.1→0.15.1 | [cirKITers/masKIT](https://github.com/cirKITers/masKIT) | `75acc73`→`c22e462`* | `analytic=` retired (to `shots=None`) |
| 05 | Qiskit | 1.4.3→2.5.0 | [C2-Q/C2Q](https://github.com/C2-Q/C2Q) | `e3e18fc`→`42e9cb6` | The V1 `Estimator` removed |
| 06 | Qiskit | 0.41.0→1.1.0 | [cometta/quantum_search_ansatz](https://github.com/cometta/quantum_search_ansatz) | `ca0baab`→`1f56da1`* | `qiskit.opflow` and `qiskit.algorithms` removed |
| 07 | Qiskit | 1.1.2→2.3.1 | [dlyongemallo/qiskit-zx-transpiler](https://github.com/dlyongemallo/qiskit-zx-transpiler) | `5452623`→`8d7288e`* | `Instruction.condition` removed |
| 08 | Qiskit | 0.44.0→1.0.2 | [SaashaJoshi/piQture](https://github.com/SaashaJoshi/piQture) | `16b80d1`→`d88d34e` | `cnot` and `mct` removed (with the move to numpy 1.24 at the same time) |
| 09 | Qiskit | 1.4.4→2.2.0 | [hepqis-uiuc/ymcirc](https://github.com/hepqis-uiuc/ymcirc) | `7e8d5da`→`60f61e8`* | The output values change, with no exception |
| 10 | Qiskit | 1.3.1→2.5.2 | [Alice-Bob-SW/qiskit-alice-bob-provider](https://github.com/Alice-Bob-SW/qiskit-alice-bob-provider) | `6319954`→`19d13f4`* | `ProviderV1` removed |
| 11 | Qiskit | 1.2.0→2.0.0 | [CERN-QTI/quantum-gates](https://github.com/CERN-QTI/quantum-gates) | `abea641`→`dfc6cf2`* | `ProviderV1` removed |
| 12 | Qiskit | 0.43.0→1.0.2 | [IceKhan13/purplecaffeine](https://github.com/IceKhan13/purplecaffeine) | `0a5f4d6`→`1b1a05e`* | `qiskit.__qiskit_version__` removed |
| 13 | Cirq | 0.8.2→0.13.1 | [Psrit/paulicirq](https://github.com/Psrit/paulicirq) | `8622cf2`→`ead0e57` | `TrialResult` removed (to `cirq.Result`) |
| 14 | PennyLane | 0.30.0→0.31.0 | [amazon-braket/amazon-braket-examples](https://github.com/amazon-braket/amazon-braket-examples) | `87acedb`→`ad1319a`* | `qml.grouping` removed (to `qml.pauli`) |
| 15 | Qiskit | 0.30.1→0.37.0 | [Quantinuum/qvtsim](https://github.com/Quantinuum/qvtsim) | `0df8b9d`→`2a2a89f` | `.type` of DAG nodes removed |
| 16 | Qiskit | 1.2.4→2.1.1 | [PrincetonUniversity/cutqc2](https://github.com/PrincetonUniversity/cutqc2) | `e587acf`→`c7563c7`* | Where `DAGOpNode` and `Qubit` are imported from changed |
| 17 | Qiskit | 0.43.0→1.0.2 | [UST-QuAntiL/circuit-cutting-service](https://github.com/UST-QuAntiL/circuit-cutting-service) | `38513f4`→`e46f537` | `.qasm()` and `bind_parameters` removed |
| 18 | Qiskit | 0.44.0→1.0.1 | [Zhaoyilunnn/qdao](https://github.com/Zhaoyilunnn/qdao) | `5881b91`→`25f0398`* | `qiskit.qasm.exceptions` and `qiskit.extensions` removed |
| 19 | Qiskit | 0.42.0→1.3.2 | [hmillerbakewell/partitioned-quantum-cellular-automata](https://github.com/hmillerbakewell/partitioned-quantum-cellular-automata) | `136963b`→`1a98df6`* | `qiskit.Aer` and `execute` removed |
| 20 | Qiskit | 0.46.0→1.0.0 | [malteschade/Quantum-Wave-Equation-Solver](https://github.com/malteschade/Quantum-Wave-Equation-Solver) | `ea8d717`→`645bc31`* | The fake backends moved (to `qiskit_ibm_runtime.fake_provider`) |
| 21 | dimod | 0.7.4→0.8.4 | [recruit-communications/pyqubo](https://github.com/recruit-communications/pyqubo) | `16dba91`→`ac59a7e` | `SampleSet.variable_labels` renamed (to `variables`) |
| 22 | dimod | 0.9.16→0.10.6 | [dwavesystems/dwave-hybrid](https://github.com/dwavesystems/dwave-hybrid) | `e4bea53`→`94b61f8` | `BinaryQuadraticModel.remove_offset` removed, and `Variables.index` made a method |

## One task

    subjects/NN/
      before/        the code before the break: the task's input
      after/         the code the developers wrote: the reference, never shown to an agent
      locks/         before_old.txt / before_new.txt / after_new.txt: every dependency of each
                     environment, pinned as name==version
      subject.json   repository, commits, versions, each side's Python, the expected result of
                     each entry, and the record of the checks
      RUN.md         how to build each environment of (1) to (3), and the commands to run

`mining/` holds the code that mined the tasks from the RQ2 clients, and its records (`mining/README.md`).
`index.csv` lists the tasks: `id`, `name`, `url`, `before_sha` / `after_sha` (the full
hashes in the original repository), `python` / `python_new`, and more.

## Environments and running

- An environment is built by installing the lock of `locks/` as it is, with
  `uv pip install --no-deps`. Dependencies are not resolved again. Whether and how the
  project itself is installed is in `RUN.md`.
- The image is `tools/Dockerfile` (`python:<version>-slim-bookworm` with uv 0.13.0):
  `docker build --build-arg PY=<version> -t pybd-py:<version> tools`. Python 3.7 to 3.12
  are used; each task's versions are `python` (the old side) and `python_new` (the new side)
  in `subject.json`.
- Notebooks are turned into scripts with `tools/nb2py.py` and run (cells joined in order, the
  value of each cell's last expression printed, magics and shell lines dropped).
  `tools/myst2py.py` does the same for MyST Markdown notebooks.
- `tools/wheelhouse/` holds wheels built from sdists that uv refuses to unpack
  (python-constraint 1.4.0, pandocfilters 1.4.2 / 1.4.3), with the same names and versions,
  and PyYAML 5.4.1 for Python 3.10 (14), which has no cp310 wheel on PyPI. How each was built
  is in `tools/wheelhouse/README.md`.
- The locks of 05, 08 and 14 include versions that are not on PyPI (the `+cpu` builds of
  torch, jaxlib before 0.4.18). They come from each project's download page, which the
  install line of `RUN.md` passes with `--find-links` (a network is needed).
- The tasks judged by tests (07, 08, 17 and part of 19) run the whole test suite: stopping at
  the first failure can show another library's failure first (08 shows numpy 1.24's change first).

## Notes

- `before/` and `after/` hold the repository's contents as they are, files the task does not
  need included, so that they stay the same as the original repository.
- 09 is the only task whose results change, and the developers' `after/` also gives the new
  values: they rewrote the test to decompose the MCX (v-chain), whose handling changed in
  Qiskit 2, explicitly. The answer is the developers' repair that follows the change, not a
  return to the old values.
- 08's answer also includes a migration of another library (numpy 1.24).
