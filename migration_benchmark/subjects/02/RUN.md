# 02 AlessandroPoggiali/QVAR

Qiskit 1.2.4 -> 2.1.2 (declared `==1.2.4` -> `==2.1.2`)

before: `496faf20a2359ec87309982c517bac71bebc7f9a`
after : `d10df52f3d09221b72ab8dd489a3402cf1be1534`

## Task

`before/` runs with qiskit==1.2.4 and breaks with 2.1.2.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-01-12T11:30:13Z -r /locks/before_old.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python /w/test.py
cd /w && python -c "import qvar"
```

- `test.py`: runs (exit 0)
- `qvar.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-09-28T08:01:23Z -r /locks/before_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python /w/test.py
cd /w && python -c "import qvar"
```

- `test.py`: fails: ImportError: cannot import name 'Sampler' from 'qiskit.primitives' (/venv/lib/python3.12/site-packages/qiskit/primitives/__init__.py)
- `qvar.py`: fails: ImportError: cannot import name 'Sampler' from 'qiskit.primitives' (/venv/lib/python3.12/site-packages/qiskit/primitives/__init__.py)

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-09-28T08:01:23Z -r /locks/after_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python /w/test.py
cd /w && python -c "import qvar"
```

- `test.py`: runs (exit 0)
- `qvar.py`: runs (exit 0)

## Review notes

Qiskit 2.0 removed the V1 qiskit.primitives.Sampler, and the import in qvar.py fails. The developers rewrote the import to bring in the V2 StatevectorSampler under the name Sampler. RQ1 records the removal of Sampler in 1.4.6->2.0.0.
