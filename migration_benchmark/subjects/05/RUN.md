# 05 C2-Q/C2Q

Qiskit 1.4.3 -> 2.5.0 (declared `==1.4.3` -> `==2.5.0`)

before: `e3e18fcb10b090d376a1741e29a1b88df40a3c74`
after : `42e9cb642d4300662274c859e96f131a26d0a714`

## Task

`before/` runs with qiskit==1.4.3 and breaks with 2.5.0.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-07-07T11:15:23Z -r /locks/before_old.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/src/algorithms/VQE && python -c "import VQE"
```

- `src/algorithms/VQE/VQE.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-07-08T08:11:10Z -r /locks/before_new.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/src/algorithms/VQE && python -c "import VQE"
```

- `src/algorithms/VQE/VQE.py`: fails: ImportError: cannot import name 'Estimator' from 'qiskit.primitives' (/venv/lib/python3.12/site-packages/qiskit/primitives/__init__.py). Did you mean: 'EstimatorPub'?

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-07-08T08:11:10Z -r /locks/after_new.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
uv pip install --no-deps -e /w
export PYTHONPATH=/w:/w/src MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/src/algorithms/VQE && python -c "import VQE"
```

- `src/algorithms/VQE/VQE.py`: runs (exit 0)

## Review notes

Qiskit 2.0 removed the V1 qiskit.primitives.Estimator, and the import in src/algorithms/VQE/VQE.py fails. RQ1 records the removal in 1.4.6->2.0.0. The after of the window collection (windows.csv), 56837ba, fails because qiskit-aer does not support qiskit 2.5 yet, so the benchmark's existing after (42e9cb6) is used here.
