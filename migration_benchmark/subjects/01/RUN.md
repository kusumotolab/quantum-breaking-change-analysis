# 01 ACE07-Sev/Qoin

Qiskit 0.45.2 -> 1.0.2 (declared `==0.45.2` -> `==1.0.2`)

before: `8311eb9ff6eff0100ba7f7dba88d3025a90b336d`
after : `c56ae8f058402261bd6dd192cd7762e3f3357a99` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==0.45.2 and breaks with 1.0.2.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-03-04T12:09:00Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/notebooks && python /tools/nb2py.py /w/notebooks/package_demo.ipynb /tmp/nb.py && python /tmp/nb.py
cd /w && python -c "import qoin.qrng"
```

- `notebooks/package_demo.ipynb`: runs (exit 0)
- `qoin/qrng.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-03-28T22:28:08+08:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/notebooks && python /tools/nb2py.py /w/notebooks/package_demo.ipynb /tmp/nb.py && python /tmp/nb.py
cd /w && python -c "import qoin.qrng"
```

- `notebooks/package_demo.ipynb`: fails: ImportError: cannot import name 'execute' from 'qiskit' (/venv/lib/python3.11/site-packages/qiskit/__init__.py)
- `qoin/qrng.py`: fails: ImportError: cannot import name 'execute' from 'qiskit' (/venv/lib/python3.11/site-packages/qiskit/__init__.py)

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-03-28T22:28:08+08:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/notebooks && python /tools/nb2py.py /w/notebooks/Tutorial.ipynb /tmp/nb.py && python /tmp/nb.py
cd /w && python -c "import qoin.qrng"
```

- `notebooks/package_demo.ipynb`: runs (exit 0)
- `qoin/qrng.py`: runs (exit 0)

## Review notes

Qiskit 1.0 removed qiskit.execute, and the import in qoin/qrng.py fails. after is the commit that upgraded the version, c56ae8f0 "Qoin v1.0.5" (code: 5 files, +170/-68). The 11 commits that follow in the window (moving the docs, among others) are not included. RQ1 records the removal of execute in 0.46.3->1.0.0.
