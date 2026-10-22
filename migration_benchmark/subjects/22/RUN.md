# 22 dwavesystems/dwave-hybrid

dimod 0.9.16 -> 0.10.6 (declared `==0.9.16` -> `==0.10.6`)

before: `e4bea53da9f762bec4922b485b9d691cba0ee906`
after : `94b61f8901bd44f4918e5cff4c407d828deb9999`

## Task

`before/` runs with dimod==0.9.16 and breaks with 0.10.6.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.8 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2021-09-10T14:11:31Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: runs (exit 0) (259 passed, both times)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.8 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2021-09-12T22:36:11Z -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: fails: AttributeError: 'BinaryQuadraticModel' object has no attribute 'remove_offset' (23 tests) and TypeError: 'builtin_function_or_method' object is not subscriptable (Variables.index, 12 tests). 35 of 259 fail

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.8 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2021-09-12T22:36:11Z -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m pytest -q -p no:cacheprovider
```

- `pytest`: runs (exit 0) (259 passed)

## Review notes

dimod 0.10 removed BinaryQuadraticModel.remove_offset(), and Variables.index changed from a mapping to a method. Two places in hybrid/utils.py fail, one for each, and 35 of 259 tests fail (judged by the tests). In 94b61f8 "Upgrade code to work with dimod 0.10", the developers rewrote them as `bqm.offset = 0` and `variables.index(v)`, and marked as `+SKIP` the doctests whose edge order was no longer determinate. Found on 2026-10-15 by rereading the developers' diffs of the 15 windows whose output varied and could not be judged (nondeterministic), and added by hand (`../../mining/README.md`).
