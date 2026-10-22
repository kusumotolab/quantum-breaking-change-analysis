# Classification of the 48 AexPy detections on zero-BC pairs

Of the 200 pairs in which this tool detected no breaking change, AexPy could check 85.
In those pairs, AexPy judged 48 changes (15 pairs) as `rank >= 60` (Medium or above,
belonging to the distribution under analysis). Each of them was classified one by one
against the source diff between the two commits and the wheels on PyPI.

The data are `results/rq1/aexpy_zero_bc_issues.csv` (48 rows) and
`results/rq1/aexpy_zero_bc_pairs.csv` (200 pairs).

## Conclusion

| Verdict | Detections | Pairs |
|---|---:|---:|
| Not missed by this tool | 36 (75%) | 5 |
| Missed by this tool | 12 (25%) | 10 |
| Total | 48 | 15 |

| Cause | Verdict | Detections | Pairs |
|---|---|---:|---:|
| A-1 Instance attributes not extracted by AexPy | Not missed | 28 | 1 |
| A-2 Modules lost to an import failure in AexPy's environment | Not missed | 3 | 1 |
| A-3 Different versions of a dependency in AexPy's environments | Not missed | 4 | 2 |
| A-4 A name from an external import | Not missed | 1 | 1 |
| B-1 A class nested inside another class | **Missed** | 8 | 7 |
| B-2 A constructor generated from field declarations | **Missed** | 3 | 2 |
| B-3 `__hash__` disabled by defining `__eq__` | **Missed** | 1 | 1 |

## Pairs AexPy could run on

In `results/rq1/pair_summary.csv`, 227 pairs have `n_issues == 0`. The detector did not
analyse 27 of them (4 pairs with no change to a `.py` file, and 23 pairs whose changed
`.py` files were all excluded by the filter), which leaves the **200 pairs** whose files
were analysed and gave zero. All 200 were tried, and each failure was recorded with its reason.

| | Pairs |
|---|---:|
| AexPy could run | **85** |
| AexPy could not run | 115 |

| Why AexPy could not run | Pairs | Breakdown |
|---|---:|---|
| `extract` (the wheel does not install / import fails) | 105 | pyqrack 50, dwave-system 16, mqt-qmap 13, ddsim 11, mitiq 9, openfermion 3, Braket 2, dwave-cloud-client 1 |
| `empty-api` (installed, but 0 entities) | 10 | pyqrack 6, dwave-graphs 1, openfermion 1, qbraid 1, qiskit-aer 1 |

The 85 pairs are Braket 70, dwave-system 10, mitiq 3, dimod 1 and openfermion 1.

## The 12 missed changes

| # | Pair | Versions | Target | Change | AexPy kind | rank | Cause |
|---|---|---|---|---|---|---:|---|
| 1 | Braket #93 | v1.86.1 → v1.87.0 | `Devices._IonQ.Harmony` | Renamed to `_Harmony` | `RemoveAttribute` | 100 | B-1 |
| 2 | Braket #94 | v1.87.1 → v1.88.0 | `Devices._Rigetti.AspenM3` | Renamed to `_AspenM3` | `RemoveAttribute` | 100 | B-1 |
| 3 | Braket #95 | v1.88.3 → v1.89.0 | `Devices._Rigetti.Ankaa2` | Renamed to `_Ankaa2` | `RemoveAttribute` | 100 | B-1 |
| 4 | Braket #110 | v1.103.0 → v1.104.0 | `Devices._IonQ.Aria2` | Renamed to `_Aria2` | `RemoveAttribute` | 100 | B-1 |
| 5 | Braket #119 | v1.112.1 → v1.113.0 | `Devices._IonQ.Aria1` | Renamed to `_Aria1` | `RemoveAttribute` | 100 | B-1 |
| 6 | Braket #122 | v1.115.0 → v1.116.0 | `Devices._Rigetti.Ankaa3` | Renamed to `_Ankaa3` | `RemoveAttribute` | 100 | B-1 |
| 7 | dwave-system #39 | 1.30.0 → 1.31.0 | `LeapHybridNLSampler.SampleResult.__new__` | Field `info` added | `AddRequiredParameter` | 100 | B-1 |
| 8 | dwave-system #39 | 1.30.0 → 1.31.0 | Same as above | Field `timing` removed | `RemoveRequiredParameter` | 100 | B-1 |
| 9 | Braket #57 | v1.50.0 → v1.51.0 | `AnalogHamiltonianSimulationQuantumTaskResult.__init__` | Required field `additional_metadata` inserted into the dataclass | `AddRequiredParameter` | 100 | B-2 |
| 10 | Braket #57 | v1.50.0 → v1.51.0 | Same as above | `measurements` moves from the 3rd to the 4th argument | `MoveParameter` | 100 | B-2 |
| 11 | Braket #71 | v1.64.2 → v1.65.0 | `MomentsKey.__new__` | `subindex: int = 0` added to the NamedTuple | `AddOptionalParameter` | 60 | B-2 |
| 12 | Braket #55 | v1.48.1 → v1.49.0 | `BasisState` | No longer hashable because `__eq__` was added | `DeimplementAbstractBaseClass` | 100 | B-3 |

## The 36 detections that are not misses

**A-1. dwave-system #40 (`1.31.0 → 1.32.0`), 28 detections**, all `RemoveInstanceAttribute`
at rank 100. The shipped source is identical: `dwave/system/samplers/dwave_sampler.py` has
the same md5 (`bfa3cd925a8abcbe469f3ac46caf93b4`) in the wheels of both versions, and does
not appear in the diff between the commits. AexPy's extraction of 1.32.0 lost the
attributes set in `__init__`.

| Class | Attributes | Detections |
|---|---|---:|
| `EmbeddingComposite` | `embedding_parameters`, `find_embedding`, `scale_aware`, `target_structure` | 4 |
| `MockDWaveSampler` | `exact_solver_cutoff`, `flux_biases_flag`, `mocked_parameters`, `parameter_warnings`, `substitute_kwargs`, `substitute_sampler` | 6 |
| `DWaveSampler` | `client`, `failover`, `retry_interval`, `solver` | 4 |
| `LeapHybridSampler` | `client`, `solver` | 2 |
| `LeapHybridCQMSampler` | `client`, `solver` | 2 |
| `LeapHybridDQMSampler` | `client`, `solver` | 2 |
| `LeapHybridNLSampler` | `client`, `solver` | 2 |
| `VirtualGraphComposite` | `chain_strength`, `flux_biases` | 2 |
| `MockLeapHybridDQMSampler` | `parameters`, `properties` | 2 |
| `DWaveCliqueSampler` | `child` | 1 |
| `WarningHandler` | `saved` | 1 |

**A-2. Braket #25 (`v1.18.2 → v1.19.0`), 3 detections**: `RemoveModule` of `braket: aws`,
`braket: circuits` and `braket: tasks`. The directories exist in both wheels and in both
commits. In AexPy's 1.19.0 environment, `import braket.circuits` fails: the new
`src/braket/circuits/unitary_calculation.py` imports `braket.default_simulator`, whose
`numba 0.66.0` requires `coverage >= 7`, while `coverage 5.5` was resolved.

**A-3. Different dependency versions, 4 detections.** The package's source did not change.

- openfermion #16 (`v1.4.0 → v1.5.0`), 3 detections: `RemoveAttribute` of
  `utils.channel_state: log2` and `sqrt`, and `ChangeAttributeType` of
  `HartreeFockFunctional.nvirt`. numpy was resolved as 1.26.4 and 2.5.1; the import line
  `from numpy import array, dot, eye, kron, log2, sqrt` is the same in both versions, and
  `hasattr(channel_state, 'log2')` is `True` in both environments.
- mitiq #39 (`v0.39.0 → v0.40.0`), 1 detection: `ChangeAttributeType` of
  `mirror_circuits.cliffords`. `mirror_circuits.py` has no diff in this pair; the element
  type changed in cirq.

**A-4. dwave-system #34 (`1.25.0 → 1.26.0`), 1 detection**: `RemoveAlias` of `dnx`, after
`import dwave_networkx as dnx` was removed from `dwave/system/samplers/clique.py`. This tool
does not treat a name bound by an external import as public API (`bc_detector/README.md`,
"What counts as public API").
