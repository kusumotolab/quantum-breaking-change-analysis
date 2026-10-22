# 04 cirKITers/masKIT

PennyLane 0.14.1 -> 0.15.1 (declared `~=0.14.1` -> `~=0.15.0`)

before: `75acc73316a23a65ca166dab76fd90d6c6ab73c7`
after : `c22e462cb641eb5efc0d0cfa0af0db82c0a12dfc` (the commit that upgraded the version itself)

## Task

`before/` runs with pennylane==0.14.1 and breaks with 0.15.1.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.8 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2021-05-12T17:16:06Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python /w/main.py
```

- `main.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.8 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2021-05-17T19:57:29+02:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python /w/main.py
```

- `main.py`: fails: pennylane._device.DeviceError: The analytic argument has been replaced by shots=None. Please use shots=None instead of analytic=True.

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.8 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2021-05-17T19:57:29+02:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python /w/main.py
```

- `main.py`: runs (exit 0)

## Review notes

PennyLane 0.15 replaced the analytic= argument with shots=None, and main.py raises a DeviceError when it creates a device (the exception is raised inside the library). after is the commit that upgraded the version, c22e462c "updated pennylane requirement": 2 lines that rewrite analytic as shots in get_device (code: 1 file, +2/-2). The 12 commits that follow in the window (adding the masking feature and so on) are not included.
