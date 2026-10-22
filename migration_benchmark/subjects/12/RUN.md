# 12 IceKhan13/purplecaffeine

Qiskit 0.43.0 -> 1.0.2 (declared `==0.43.0` -> `>=1.0.0`)

before: `0a5f4d64d51a35c13940a00861cc6f976af7145b`
after : `1b1a05ea64577234432e0c757ee8d096d66ce72f` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==0.43.0 and breaks with 1.0.2.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-02-21T11:21:41Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w/client
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/client && python -c "import purplecaffeine.core"
```

- `client/purplecaffeine/core.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-03-18T16:20:31-04:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w/client
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/client && python -c "import purplecaffeine.core"
```

- `client/purplecaffeine/core.py`: fails: ImportError: cannot import name '__qiskit_version__' from 'qiskit' (/venv/lib/python3.11/site-packages/qiskit/__init__.py)

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.11 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-03-18T16:20:31-04:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w/client
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/client && python -c "import purplecaffeine.core"
```

- `client/purplecaffeine/core.py`: runs (exit 0)

## Review notes

Qiskit 1.0 removed qiskit.__qiskit_version__, and the import in client/purplecaffeine/core.py fails. The old version is 0.43.0, the lower bound of before's declaration qiskit>=0.43.0 (client/requirements.txt). after is the commit that upgraded the version, 1b1a05ea "Upgrade Qiskit & Django (#138)" (code: 4 files, +7/-11). The same commit also upgrades Django (on the api_server side). The 10 commits that follow in the window (dependabot) are not included. The name does not appear in RQ1's record of breaking changes (matched by name).
