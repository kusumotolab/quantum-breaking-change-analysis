#!/bin/bash
# Which Qiskit release makes S18 (task 10) raise: run 10_layout_routing.py on Sonnet r1's migrated
# code under several Qiskit versions, each in a fresh pybd-py:3.12 container. Unlike the other
# checks this is not run through scripts/rq3/probe.py, because it swaps the Qiskit version in the lock.
# Sonnet r1 fixed SK and left S18 as in the original, so S18 is the only site that can raise.
#
#   bash results/rq3/notes/checks/10_s18_bisect.sh 2.1.2 2.2.0
#
# Result (2026-10-19): 2.1.0 and 2.1.2 transpile every circuit (layout and measured qubits still
# disagree at levels 1-3, as with the original code on 1.3.1); 2.2.0, 2.3.0, 2.4.0, 2.5.0 and 2.5.2
# raise KeyError in TranspileLayout.from_property_set, called from ApplyLayout._apply_layout.
# ApplyLayout gained that call in "Port ApplyLayout to Rust" (Qiskit PR #14904, merged 2025-08-26,
# in 2.2.0), which adds no release note. 1.3.1, 1.4.0 and 2.0.0 need symengine, which the new lock
# does not have, so they were not run.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../../../.." && pwd)
WORK=$ROOT/judge_work/10/s18_bisect
mkdir -p "$WORK"
if [ ! -d "$WORK/r1" ]; then
    cp -r "$ROOT/data/rq3/input/10/client" "$WORK/r1"
    (cd "$WORK/r1" && git init -q && git apply --binary --ignore-whitespace --whitespace=nowarn \
        "$ROOT/results/rq3/runs/claude-sonnet-5-5/10__r1/outputs/patch.diff")
fi
for v in "$@"; do
    grep -v -E '^(qiskit|qiskit-aer)==' "$ROOT/migration_benchmark/subjects/10/locks/before_new.txt" > "$WORK/lock_$v.txt"
    printf 'qiskit==%s\nqiskit-aer==0.17.2\n' "$v" >> "$WORK/lock_$v.txt"
    echo "== qiskit $v"
    docker run --rm -e UV_CACHE_DIR=/cache/py3.12 -e PYTHONHASHSEED=0 -e MPLBACKEND=Agg \
        -v pybd-uvcache:/cache -v "$WORK/r1":/src:ro -v "$WORK/lock_$v.txt":/lock.txt:ro \
        -v "$ROOT/results/rq3/notes/checks/10_layout_routing.py":/probe.py:ro \
        pybd-py:3.12 bash -c '
            cp -r /src /w && uv venv -q /venv --python /usr/local/bin/python &&
            VIRTUAL_ENV=/venv uv pip install -q --no-deps -r /lock.txt &&
            VIRTUAL_ENV=/venv uv pip install -q --no-deps -e /w &&
            cd /w && PYTHONPATH=/w /venv/bin/python /probe.py'
done
