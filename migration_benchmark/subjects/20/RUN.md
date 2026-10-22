# 20 malteschade/Quantum-Wave-Equation-Solver

Qiskit 0.46.0 -> 1.0.0 (declared `~=0.44` -> `~=1.0`)

before: `ea8d717dfa0731ccb73285a005b5e935951db188`
after : `645bc31147d7c20d9e3a17ee520a7c2802f76fef` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==0.46.0 and breaks with 1.0.0.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-02-06T19:19:18Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import utility.backends"
```

- `utility/backends.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-02-17T23:07:23+01:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import utility.backends"
```

- `utility/backends.py`: fails: ImportError: cannot import name 'FakeBackendV2' from 'qiskit.providers.fake_provider' (/venv/lib/python3.10/site-packages/qiskit/providers/fake_provider/__init__.py)

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-02-17T23:07:23+01:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import utility.backends"
```

- `utility/backends.py`: runs (exit 0)

## Review notes

Qiskit 1.0 removed the fake backends such as FakeBackendV2 from qiskit.providers.fake_provider (moved to qiskit_ibm_runtime.fake_provider), and the import in utility/backends.py fails. after is the commit that upgraded the version, 645bc311 "Fixes/Changes: Qiskit v1.0" (code: 3 files, +10/-15), which moved the import to qiskit_ibm_runtime.fake_provider. The 5 commits that follow in the window are not included. RQ1 records the removal of FakeBackendV2 in 0.46.3->1.0.0.
