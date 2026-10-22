# 08 SaashaJoshi/piQture

Qiskit 0.44.0 -> 1.0.2 (declared `==0.44.0` -> `>=1.0.0`)

before: `16b80d175d9c7aa57cfa505d2402f942a29e4f91`
after : `d88d34e104f2a9af1db18c77a02f40015de2e7ec`

## Task

`before/` runs with qiskit==0.44.0 and breaks with 1.0.2.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-03-23T21:53:35Z -r /locks/before_old.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-04-26T07:42:38Z -r /locks/before_new.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: fails: AttributeError: 'QuantumCircuit' object has no attribute 'cnot' (and 'mct'). Removed in Qiskit 1.0. With -x, a test that checks numpy 1.24's ragged arrays (ValueError) fails first. Without -x, 20 AttributeErrors from cnot, 5 from mct, and 1 from numpy

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-04-26T07:42:38Z -r /locks/after_new.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: runs (exit 0)

## Review notes

Qiskit 1.0 removed QuantumCircuit.cnot and .mct, and the tests fail with AttributeError (judged by the tests). Resolving after's declarations as of its date gives numpy 1.26, and one test that passes a ragged list to np.array also fails (numpy 1.24's change, a co-migration). The harness looked only at the first failure of pytest -x, so it had recorded the break as numpy's. Confirmed by running every test without -x in the lock environment (2026-10-12). after passes every test.
