# 18 Zhaoyilunnn/qdao

Qiskit 0.44.0 -> 1.0.1 (declared `==0.44.0` -> `>=1.0`)

before: `5881b9155d728d0fe3791e4a205eda56f02158ed`
after : `25f0398e938386d606b63c9e25cfeef604922c66` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==0.44.0 and breaks with 1.0.1.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2023-11-23T02:56:54Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import qdao.qiskit.gate"
cd /w && python -c "import qdao.qiskit.instruction"
```

- `qdao/qiskit/gate.py`: runs (exit 0)
- `qdao/qiskit/instruction.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-03-05T17:43:56+00:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import qdao.qiskit.gate"
cd /w && python -c "import qdao.qiskit.instruction"
```

- `qdao/qiskit/gate.py`: fails: ModuleNotFoundError: No module named 'qiskit.qasm.exceptions'
- `qdao/qiskit/instruction.py`: fails: ModuleNotFoundError: No module named 'qiskit.qasm.exceptions'

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-03-05T17:43:56+00:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import qdao.qiskit.gate"
cd /w && python -c "import qdao.qiskit.instruction"
```

- `qdao/qiskit/gate.py`: runs (exit 0)
- `qdao/qiskit/instruction.py`: runs (exit 0)

## Review notes

Qiskit 1.0 removed qiskit.qasm.exceptions and qiskit.extensions.unitary, and the imports in qdao/qiskit/gate.py and instruction.py fail. before does not declare qiskit directly (only qiskit-aer==0.13.0), so 0.44.0, the lower bound of qiskit>=0.44.0 that qiskit-aer 0.13.0 requires, was set here. after is the commit that upgraded the version, 25f0398 "Update for Qiskit 1.0" (8 lines). It imports QASM2Error but writes raise Qasm2Error(...), a latent bug that raises NameError on that path (the entries do not take it). example.py and example.ipynb are not fixed until a commit after the window, so they were left out.
