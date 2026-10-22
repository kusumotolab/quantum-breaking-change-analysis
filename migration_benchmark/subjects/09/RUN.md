# 09 hepqis-uiuc/ymcirc

Qiskit 1.4.4 -> 2.2.0 (declared `~=1.2` -> `~=2.1`)

before: `7e8d5da50863a9763e85b15253a991a9e418cd71`
after : `60f61e8abeb055e6f67e51096eafe7757eaeb401` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==1.4.4, and its results change with 2.2.0.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-09-18T18:21:58Z -r /locks/before_old.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/run && python /w/run/state_prep.py
```

- `run/state_prep.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-09-24T20:03:24-05:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/run && python /w/run/state_prep.py
```

- `run/state_prep.py`: runs, output differs: #743: 1296.0 -> 144.0

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2025-09-24T20:03:24-05:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/run && python /w/run/state_prep.py
```

- `run/state_prep.py`: differs

## Review notes

No exception is raised; with Qiskit 2, a number in the output of run/state_prep.py changes from 1296 to 144. after is the commit that upgraded the version, 60f61e8a "Feature/qiskit 2 update (#63)" (code: 4 files, +56/-13), and its output keeps the new value. The developers rewrote tests/test_circuit.py to build the MCX (v-chain), whose handling changed in Qiskit 2, by decomposing it explicitly, and adjusted run/functions.py and ymcirc/givens.py to match.
