# 15 Quantinuum/qvtsim

Qiskit 0.30.1 -> 0.37.0 (declared `==0.30.1` -> `==0.37.0`)

before: `0df8b9d9ede7d88e38ecc8799fd10ad242a44f59`
after : `2a2a89fb4b5fe7c430b8c48bdc300a8b0f8fd50e`

## Task

`before/` runs with qiskit==0.30.1 and breaks with 0.37.0.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.9 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2022-06-24T20:29:41Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/notebooks && python /tools/nb2py.py '/w/notebooks/QV fitter example.ipynb' /tmp/nb.py && python /tmp/nb.py
```

- `notebooks/QV fitter example.ipynb`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.9 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2022-07-05T16:53:20Z -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/notebooks && python /tools/nb2py.py '/w/notebooks/QV fitter example.ipynb' /tmp/nb.py && python /tmp/nb.py
```

- `notebooks/QV fitter example.ipynb`: fails: AttributeError: 'DAGOpNode' object has no attribute 'type'

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.9 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2022-07-05T16:53:20Z -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/notebooks && python /tools/nb2py.py '/w/notebooks/QV fitter example.ipynb' /tmp/nb.py && python /tmp/nb.py
```

- `notebooks/QV fitter example.ipynb`: runs (exit 0)

## Review notes

In Qiskit 0.37.0 (terra 0.21), DAG nodes have no type attribute, and nd.type == 'op' in qvtsim/transpiler_passes.py fails with AttributeError (judged with the QV fitter notebook). The developers rewrote it as hasattr(nd, 'op') (commit 2a2a89f). The old version's notebook gives different output on every run, but the judgement only uses whether it fails.
