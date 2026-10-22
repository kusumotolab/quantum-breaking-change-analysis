# 10 Alice-Bob-SW/qiskit-alice-bob-provider

Qiskit 1.3.1 -> 2.5.2 (declared `==1.3.1` -> `<3.0,>=2.5`)

before: `6319954400f624bdba6fd89c51068270986e92e7`
after : `19d13f4e5ea096249d47727162893de514feca4e` (the commit that upgraded the version itself)

## Task

`before/` runs with qiskit==1.3.1 and breaks with 2.5.2.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-09-25T13:32:23Z -r /locks/before_old.txt --find-links /tools/wheelhouse
SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors
cd /w && python -c "import qiskit_alice_bob_provider.local.provider"
cd /w && python -c "import qiskit_alice_bob_provider.plugins.ab_asap"
cd /w && python -c "import qiskit_alice_bob_provider.plugins.sk_synthesis"
```

- `qiskit_alice_bob_provider/local/quantum_errors.py`: runs (exit 0)
- `qiskit_alice_bob_provider/local/provider.py`: runs (exit 0)
- `qiskit_alice_bob_provider/plugins/ab_asap.py`: runs (exit 0)
- `qiskit_alice_bob_provider/plugins/sk_synthesis.py`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-09-28T12:51:07+02:00 -r /locks/before_new.txt --find-links /tools/wheelhouse
SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors
cd /w && python -c "import qiskit_alice_bob_provider.local.provider"
cd /w && python -c "import qiskit_alice_bob_provider.plugins.ab_asap"
cd /w && python -c "import qiskit_alice_bob_provider.plugins.sk_synthesis"
```

- `qiskit_alice_bob_provider/local/quantum_errors.py`: fails: ImportError: cannot import name 'ProviderV1' from 'qiskit.providers' (/venv/lib/python3.12/site-packages/qiskit/providers/__init__.py)
- `qiskit_alice_bob_provider/local/provider.py`: fails: ImportError: cannot import name 'ProviderV1' from 'qiskit.providers' (/venv/lib/python3.12/site-packages/qiskit/providers/__init__.py)
- `qiskit_alice_bob_provider/plugins/ab_asap.py`: fails: ImportError: cannot import name 'ProviderV1' from 'qiskit.providers' (/venv/lib/python3.12/site-packages/qiskit/providers/__init__.py)
- `qiskit_alice_bob_provider/plugins/sk_synthesis.py`: fails: ImportError: cannot import name 'ProviderV1' from 'qiskit.providers' (/venv/lib/python3.12/site-packages/qiskit/providers/__init__.py)

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.12 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2026-09-28T12:51:07+02:00 -r /locks/after_new.txt --find-links /tools/wheelhouse
SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 uv pip install --no-deps -e /w
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors
cd /w && python -c "import qiskit_alice_bob_provider.local.provider"
cd /w && python -c "import qiskit_alice_bob_provider.plugins.ab_asap"
cd /w && python -c "import qiskit_alice_bob_provider.plugins.sk_synthesis"
```

- `qiskit_alice_bob_provider/local/quantum_errors.py`: runs (exit 0)
- `qiskit_alice_bob_provider/local/provider.py`: runs (exit 0)
- `qiskit_alice_bob_provider/plugins/ab_asap.py`: runs (exit 0)
- `qiskit_alice_bob_provider/plugins/sk_synthesis.py`: runs (exit 0)

## Review notes

Qiskit 2.0 removed ProviderV1, and the imports of the local and remote providers fail. The old version is 1.3.1, the lower bound of before's declaration qiskit>=1.3.1,<2.0. after is the commit that upgraded the version, 19d13f4e "feat!: migrate to Qiskit 2.5" (code: 15 files, +628/-236). The 4 commits that follow in the window (fixes to control flow, added tests) are not included. RQ1 records the removal in 1.4.6->2.0.0.
