# 21 recruit-communications/pyqubo

dimod 0.7.4 -> 0.8.4 (declared `==0.7.4` -> `>=0.8.4`)

before: `16dba91ea91aeb909411e2f62698e80cd3a55e7c`
after : `ac59a7e615c7107944c590ac637ec805a3690d41`

## Task

`before/` runs with dimod==0.7.4 and breaks with 0.8.4.
Repair it so that it runs as before with the new version. `after/` is the developers' own answer.

## Environments

Each side's environment is built by installing the lock of `locks/` as it is. Nothing is resolved again.
The image is `tools/Dockerfile` (`docker build --build-arg PY=<python> -t rq3v3-py:<python> tools`).

## ① before/ @ old version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.7 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2019-01-29T09:09:30Z -r /locks/before_old.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/notebooks && python /tools/nb2py.py /w/notebooks/integer_partition.ipynb /tmp/nb.py && python /tmp/nb.py
```

- `notebooks/integer_partition.ipynb`: runs (exit 0)

## ② before/ @ new version

```
docker run --rm -it -v "$PWD/before":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.7 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2019-01-29T09:14:14Z -r /locks/before_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/notebooks && python /tools/nb2py.py /w/notebooks/integer_partition.ipynb /tmp/nb.py && python /tmp/nb.py
```

- `notebooks/integer_partition.ipynb`: fails: AttributeError: 'SampleSet' object has no attribute 'variable_labels'

## ③ after/ @ new version

```
docker run --rm -it -v "$PWD/after":/src:ro -v "$PWD/locks":/locks:ro -v "$PWD/../../tools":/tools:ro rq3v3-py:3.7 bash
cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python && export VIRTUAL_ENV=/venv PATH=/venv/bin:$PATH
uv pip install --no-deps --exclude-newer 2019-01-29T09:14:14Z -r /locks/after_new.txt --find-links /tools/wheelhouse
export PYTHONPATH=/w MPLBACKEND=Agg PYTHONHASHSEED=0
cd /w/notebooks && python /tools/nb2py.py /w/notebooks/integer_partition.ipynb /tmp/nb.py && python /tmp/nb.py
```

- `notebooks/integer_partition.ipynb`: runs (exit 0)

## Review notes

dimod 0.8 renamed SampleSet.variable_labels to variables, and notebooks/integer_partition.ipynb fails with AttributeError through pyqubo itself (decode_solution in pyqubo/core/model.py). The old version is 0.7.4, the lower bound of before's declaration dimod>=0.7.4. The developers rewrote variable_labels / variable_order as variables and adjusted the tests (6 commits in the window, 8 files, +43/-28, all for dimod 0.8). The upgrading commit 8719e44 only changes the version and does not fix the code on its own.
