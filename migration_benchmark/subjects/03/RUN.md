# 03 Alice-Bob-SW/qiskit-alice-bob-provider

Qiskit 1.2.4 -> 1.3.1 (declared `==1.2.4` -> `==1.3.1`)

before: `43bee3d6ed84ac92135defdacc9dbe11a747cd26`
after : `7034b9326753d84e602e989e93e25091e819fe02` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==1.2.4 and breaks with 1.3.1.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-12-19T16:39:02Z -r /locks/before_old.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/qiskit_alice_bob_provider && python /w/qiskit_alice_bob_provider/custom_instructions.py
cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors
```

- `qiskit_alice_bob_provider/custom_instructions.py`: runs (exit 0)
- `qiskit_alice_bob_provider/local/quantum_errors.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-12-19T18:11:13+01:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/qiskit_alice_bob_provider && python /w/qiskit_alice_bob_provider/custom_instructions.py
cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors
```

- `qiskit_alice_bob_provider/custom_instructions.py`: fails: ImportError: cannot import name '_additional_wires' from 'qiskit.dagcircuit.dagcircuit' (/venv/lib/python3.12/site-packages/qiskit/dagcircuit/dagcircuit.py)
- `qiskit_alice_bob_provider/local/quantum_errors.py`: fails: ImportError: cannot import name '_additional_wires' from 'qiskit.dagcircuit.dagcircuit' (/venv/lib/python3.12/site-packages/qiskit/dagcircuit/dagcircuit.py)

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2024-12-19T18:11:13+01:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/qiskit_alice_bob_provider && python /w/qiskit_alice_bob_provider/custom_instructions.py
cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors
```

- `qiskit_alice_bob_provider/custom_instructions.py`: runs (exit 0)
- `qiskit_alice_bob_provider/local/quantum_errors.py`: runs (exit 0)

## Review notes

Qiskit 1.3 removed qiskit.dagcircuit.dagcircuit._additional_wires (a private name), and the import of each of the provider's modules fails. after is the commit that upgraded the version, 7034b932 "feat: update to qiskit 1.3" (code: 4 files, +7/-324). The 12 commits that follow in the window (CI, release settings and so on) are not included. The name does not appear in RQ1's record of breaking changes (matched by name).
