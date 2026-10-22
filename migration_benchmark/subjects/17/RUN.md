# 17 UST-QuAntiL/circuit-cutting-service

Qiskit 0.43.0 -> 1.0.2 (declared `==0.43.0` -> `==1.0.2`)

before: `38513f4a854f4e67a7d1ebda1a0ba633e6152e53`
after : `e46f5373522ffda2e2c458c230b006175de40866`

## Task

`before/` runs with qiskit==0.43.0 and breaks with 1.0.2.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-04-26T12:45:34Z -r /locks/before_old.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-04-29T10:18:10Z -r /locks/before_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: fails: AttributeError: 'QuantumCircuit' object has no attribute 'qasm'

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-04-29T10:18:10Z -r /locks/after_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: runs (exit 0)

## Review notes

Qiskit 1.0 removed QuantumCircuit.qasm(), and the tests fail with AttributeError (judged by the tests; the first failure was confirmed to be qasm). The developers rewrote it as qasm2.dumps(circ) (commits d05fcb4 / e46f537, 8 files, +31/-24). RQ1 records the removal of qasm in 0.46.3->1.0.0.
