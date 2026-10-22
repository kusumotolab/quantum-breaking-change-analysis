# 19 hmillerbakewell/partitioned-quantum-cellular-automata

Qiskit 0.42.0 -> 1.3.2 (declared `==0.42` -> `>=1.0`)

before: `136963b8f199cc897c9e0fdc772fd76eb959339d`
after : `1a98df6824dfa2a5cd25d529968485323b30a985` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==0.42.0 and breaks with 1.3.2.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2023-03-16T08:24:06Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import pqca.automaton"
cd /w && python -c "import pqca.backend"
cd /w && python -c "import pqca.update_frame"
cd /w && python -m pytest -q -p no:cacheprovider
```

- `src/pqca/automaton.py`: runs (exit 0)
- `src/pqca/backend.py`: runs (exit 0)
- `src/pqca/update_frame.py`: runs (exit 0)
- `pytest`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-02-06T15:16:41+00:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import pqca.automaton"
cd /w && python -c "import pqca.backend"
cd /w && python -c "import pqca.update_frame"
cd /w && python -m pytest -q -p no:cacheprovider
```

- `src/pqca/automaton.py`: fails: AttributeError: module 'qiskit' has no attribute 'Aer'
- `src/pqca/backend.py`: fails: AttributeError: module 'qiskit' has no attribute 'Aer'
- `src/pqca/update_frame.py`: fails: AttributeError: module 'qiskit' has no attribute 'Aer'
- `pytest`: fails: AttributeError: module 'qiskit' has no attribute 'Aer'

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-02-06T15:16:41+00:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import pqca.automaton"
cd /w && python -c "import pqca.backend"
cd /w && python -c "import pqca.update_frame"
cd /w && python -m pytest -q -p no:cacheprovider
```

- `src/pqca/automaton.py`: runs (exit 0)
- `src/pqca/backend.py`: runs (exit 0)
- `src/pqca/update_frame.py`: runs (exit 0)
- `pytest`: runs (exit 0)

## Review notes

Qiskit 1.0 removed qiskit.Aer and qiskit.execute, and the modules of src/pqca and the tests fail with AttributeError. after is the commit that upgraded the version, 1a98df68 "Update for qiskit 1.0" (code: 6 files, +22/-10), which rewrote them with qiskit_aer's AerSimulator and backend.run. The following e0bced7 "Use Sampler method to get results" and others are not included. RQ1 records the removal of Aer in 0.46.3->1.0.0.
