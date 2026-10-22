# 16 PrincetonUniversity/cutqc2

Qiskit 1.2.4 -> 2.1.1 (declared `==1.2.4` -> `==2.1.1`)

before: `e587acf7dcb3ab21858c70c656bd31a1d7fecc85`
after : `c7563c7df31519bc5ca55ceac4868a68255283f8` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==1.2.4 and breaks with 2.1.1.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-07-18T13:03:18Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import cutqc2.core.cut_circuit"
cd /w && python -c "import cutqc2.core.dag"
cd /w && python -c "import cutqc2.io.h5"
```

- `src/cutqc2/core/cut_circuit.py`: runs (exit 0)
- `src/cutqc2/core/dag.py`: runs (exit 0)
- `src/cutqc2/io/h5.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-07-18T15:07:22-04:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import cutqc2.core.cut_circuit"
cd /w && python -c "import cutqc2.core.dag"
cd /w && python -c "import cutqc2.io.h5"
```

- `src/cutqc2/core/cut_circuit.py`: fails: ImportError: cannot import name 'DAGOpNode' from 'qiskit.dagcircuit.dagcircuit' (/venv/lib/python3.12/site-packages/qiskit/dagcircuit/dagcircuit.py)
- `src/cutqc2/core/dag.py`: fails: ModuleNotFoundError: No module named 'qiskit.circuit.quantumregister'
- `src/cutqc2/io/h5.py`: fails: ImportError: cannot import name 'DAGOpNode' from 'qiskit.dagcircuit.dagcircuit' (/venv/lib/python3.12/site-packages/qiskit/dagcircuit/dagcircuit.py)

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-07-18T15:07:22-04:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import cutqc2.core.cut_circuit"
cd /w && python -c "import cutqc2.core.dag"
cd /w && python -c "import cutqc2.io.h5"
```

- `src/cutqc2/core/cut_circuit.py`: runs (exit 0)
- `src/cutqc2/core/dag.py`: runs (exit 0)
- `src/cutqc2/io/h5.py`: runs (exit 0)

## Review notes

In the Qiskit 2.0 series, DAGOpNode can no longer be imported from qiskit.dagcircuit.dagcircuit, nor Qubit from qiskit.circuit.quantumregister, and the imports in cut_circuit.py, dag.py and h5.py fail. The developers rewrote them to import from qiskit.dagcircuit and qiskit.circuit. after is the commit that upgraded the version itself, c7563c7 "upgraded qiskit to latest version", and the features added later in the window (dask, zarr and so on) are not included.
