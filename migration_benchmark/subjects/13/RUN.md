# 13 Psrit/paulicirq

Cirq 0.8.2 -> 0.13.1 (declared `==0.8.2` -> `==0.13.1`)

before: `8622cf20ce9bd51dcce4efa02dde1d5a8aa653f2`
after : `ead0e574bfa79f4ea28da2b0b9a81163b3423670`

## Task

`before/` runs with cirq==0.8.2 and breaks with 0.13.1.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.7 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2020-09-27T02:29:31Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import paulicirq.grad"
```

- `paulicirq/grad.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.7 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2023-08-23T14:48:54Z -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import paulicirq.grad"
```

- `paulicirq/grad.py`: fails: ImportError: cannot import name 'TrialResult' from 'cirq' (unknown location)

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.7 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2023-08-23T14:48:54Z -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -c "import paulicirq.grad"
```

- `paulicirq/grad.py`: runs (exit 0)

## Review notes

Cirq removed TrialResult (renamed cirq.Result), and the import in paulicirq/grad.py fails. The developers rewrote it as cirq.Result. The same commit also upgrades tensorflow 2.3.1 -> 2.7.0. Python 3.7.
