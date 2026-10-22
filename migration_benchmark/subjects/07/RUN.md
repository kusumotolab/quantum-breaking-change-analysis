# 07 dlyongemallo/qiskit-zx-transpiler

Qiskit 1.1.2 -> 2.3.1 (declared `~=1.1.0` -> `>=2.3`)

before: `5452623db58cae1d6a6d082e1706e2ab1abe1d05`
after : `8d7288e58d427e73f2cd0d3775c164e82d9924fd` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==1.1.2 and breaks with 2.3.1.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-03-22T07:07:56Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-03-22T21:58:48+01:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: fails: AttributeError: '_SingletonXGate' object has no attribute 'condition'

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-03-22T21:58:48+01:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: runs (exit 0)

## Review notes

Qiskit 2.0 removed Instruction.condition (c_if), and the tests fail with AttributeError (all 19 failures of the full run without -x come from condition). after is the commit that upgraded the version itself, 8d7288e "build: upgrade qiskit to >=2.3 (#57)", which removed the handling of condition from zxpass.py and fixed the tests concerned in test_zxpass.py (5 files, +100/-50). The earlier benchmark's after (e93c2c06) included the 9 feature commits that followed (#58–#66), so it was replaced by the upgrading commit.
