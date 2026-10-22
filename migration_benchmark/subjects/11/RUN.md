# 11 CERN-QTI/quantum-gates

Qiskit 1.2.0 -> 2.0.0 (declared `==1.2` -> `==2.0`)

before: `abea6413bc3c9de1e8d003e1f05650a89e9f2014`
after : `dfc6cf2b640ae7e38baeed1955b66a49edcdc428` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==1.2.0 and breaks with 2.0.0.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.9 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-05-16T06:38:25Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import quantum_gates._qiskit_provider.ng_provider"
cd /w && python -c "import quantum_gates._utility.simulations_utility"
```

- `src/quantum_gates/_qiskit_provider/ng_provider.py`: runs (exit 0)
- `src/quantum_gates/_utility/simulations_utility.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.9 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-05-23T11:34:06+02:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import quantum_gates._qiskit_provider.ng_provider"
cd /w && python -c "import quantum_gates._utility.simulations_utility"
```

- `src/quantum_gates/_qiskit_provider/ng_provider.py`: fails: ImportError: cannot import name 'ProviderV1' from 'qiskit.providers' (/venv/lib/python3.9/site-packages/qiskit/providers/__init__.py)
- `src/quantum_gates/_utility/simulations_utility.py`: fails: ImportError: cannot import name 'ProviderV1' from 'qiskit.providers' (/venv/lib/python3.9/site-packages/qiskit/providers/__init__.py)

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.9 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-05-23T11:34:06+02:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import quantum_gates._qiskit_provider.ng_provider"
cd /w && python -c "import quantum_gates._utility.simulations_utility"
```

- `src/quantum_gates/_qiskit_provider/ng_provider.py`: runs (exit 0)
- `src/quantum_gates/_utility/simulations_utility.py`: runs (exit 0)

## Review notes

Qiskit 2.0 removed ProviderV1, and the import in _qiskit_provider fails. after is the commit that upgraded the version, dfc6cf2b "[main] Update src files for Qiskit 2.0" (code: 5 files, +8/-18). The following a7c5c93 "Update to Qiskit 2.0 (#32)" is not included. RQ1 records the removal in 1.4.6->2.0.0.
