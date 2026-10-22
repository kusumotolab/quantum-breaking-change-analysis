# 06 cometta/quantum_search_ansatz

Qiskit 0.41.0 -> 1.1.0 (declared `==0.41.0` -> `==1.1.0`)

before: `ca0baabb5f015882c1287f3b415541ee98ae3450`
after : `1f56da1302e317e7d512b5d0fc154b3517ce3ed7` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==0.41.0 and breaks with 1.1.0.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2023-06-04T04:18:30Z -r /locks/before_old.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/hamiltonian && python -c "import h2"
cd /w/hamiltonian && python -c "import kagome"
cd /w/vqe && python -c "import custom_vqe"
```

- `hamiltonian/h2.py`: runs (exit 0)
- `hamiltonian/kagome.py`: runs (exit 0)
- `vqe/custom_vqe.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-06-12T21:32:51+08:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/hamiltonian && python -c "import h2"
cd /w/hamiltonian && python -c "import kagome"
cd /w/vqe && python -c "import custom_vqe"
```

- `hamiltonian/h2.py`: fails: ModuleNotFoundError: No module named 'qiskit.opflow'
- `hamiltonian/kagome.py`: fails: ModuleNotFoundError: No module named 'qiskit.opflow'
- `vqe/custom_vqe.py`: fails: ModuleNotFoundError: No module named 'qiskit.algorithms'

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-06-12T21:32:51+08:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/hamiltonian && python -c "import h2"
cd /w/hamiltonian && python -c "import kagome"
cd /w/vqe && python -c "import custom_vqe"
```

- `hamiltonian/h2.py`: runs (exit 0)
- `hamiltonian/kagome.py`: runs (exit 0)
- `vqe/custom_vqe.py`: runs (exit 0)

## Review notes

Qiskit 1.0 removed qiskit.opflow and qiskit.algorithms, and the imports in hamiltonian/h2.py and kagome.py (opflow) and vqe/custom_vqe.py (algorithms) fail. after is the commit that upgraded the version, 1f56da13 "support qiskit 1.0" (code: 6 files, +63/-166), which moved PauliSumOp to SparsePauliOp and qiskit.algorithms to qiskit_algorithms. The earlier benchmark made one task of two steps, up to the following 361c557 "upgraded to qiskit 2.1.1" (migrating fake_backend); it was narrowed to one migration.
