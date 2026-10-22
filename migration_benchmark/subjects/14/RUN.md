# 14 amazon-braket/amazon-braket-examples

PennyLane 0.30.0 -> 0.31.0 (declared `==0.30.0` -> `==0.31.0`)

before: `87acedb84573eb661fa254d27d566b88d19a4c41`
after : `ad1319a102fc7fd544ac27919923f2bdfcd8e7af` (the commit that upgraded the version itself)

## Task

`before/` runs with pennylane==0.30.0 and breaks with 0.31.0.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2023-06-30T22:26:14Z -r /locks/before_old.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE && python /tools/nb2py.py /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb /tmp/nb.py && python /tmp/nb.py
```

- `examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2023-07-17T13:24:24-07:00 -r /locks/before_new.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE && python /tools/nb2py.py /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb /tmp/nb.py && python /tmp/nb.py
```

- `examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb`: fails: AttributeError: module 'pennylane' has no attribute 'grouping'

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.10 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2023-07-17T13:24:24-07:00 -r /locks/after_new.txt --find-links /tools/wheelhouse --find-links https://download.pytorch.org/whl/torch_stable.html
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE && python /tools/nb2py.py /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb /tmp/nb.py && python /tmp/nb.py
```

- `examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb`: runs (exit 0)

## Review notes

PennyLane 0.31 removed qml.grouping (deprecated with a warning in 0.30), and the notebook of the hydrogen molecule VQE fails with AttributeError. after is the commit that upgraded the version itself, ad1319a (#306), and the fix is one line, to qml.pauli.group_observables. The commits that follow in the window (a pulse-control notebook and so on) are unrelated and not included.
