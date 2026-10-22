#!/usr/bin/env python
"""Turn migration_benchmark/ into the public task specs both conditions receive.

What a task holds, and what it leaves out, is pybd_eval/tasks.py. Only confirmed
subjects become tasks (subject format 2, lock replay reproduced); a subject
whose RUN.md disagrees with its subject.json is skipped and named.

When a subject is added or republished, run this again and then
scripts/rq3/reproduce_tasks.py: the judge refuses to score
a run made from a task file that no longer matches the benchmark. A subject the
benchmark dropped loses its task file and its reference, moved (not deleted) to
data/rq3/tasks/dropped/ and results/rq3/reference/dropped/.

Input:  migration_benchmark/subjects/<id>/{subject.json, RUN.md, locks/, before/}
        repos/<library clone>        for the upstream tags of the two versions
Output: data/rq3/tasks/<id>.json

Usage:
    python scripts/rq3/make_tasks.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pybd_eval import BENCH, REFERENCE, TASKS, benchmark  # noqa: E402
from pybd_eval.tasks import make  # noqa: E402
from pybd_common import write_json_atomic  # noqa: E402


def main() -> None:
    made, problems, current = 0, [], set()
    for subject_dir, s in benchmark.subjects(BENCH):
        current.add(subject_dir.name)
        try:
            task = make(subject_dir, s, BENCH)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        write_json_atomic(TASKS / f"{task['task_id']}.json", task)
        made += 1
        missing = [t for t, c in ((task["upstream_old_tag"], task["upstream_old_commit"]),
                                  (task["upstream_new_tag"], task["upstream_new_commit"])) if c is None]
        print(f"{task['task_id']} {task['name'][:48]:48s} {task['library']} {task['old_version']} -> "
              f"{task['new_version']} (upstream {task['upstream_old_tag']} -> {task['upstream_new_tag']}), "
              f"py {task['python']}, {len(task['validation_commands'])} command(s), "
              f"policy {task['dependency_policy']}"
              + (f"  ! no tag {missing} in {task['library_repo']}" if missing else ""))
    for old in sorted(TASKS.glob("[0-9]*.json")):
        if old.stem not in current:
            for d in (TASKS, REFERENCE):
                f = d / old.name
                if f.is_file():
                    (d / "dropped").mkdir(exist_ok=True)
                    f.rename(d / "dropped" / f.name)
            print(f"dropped: {old.stem} is no longer a confirmed subject")
    print(f"\n{made} task(s) in {TASKS}")
    for p in problems:
        print("skipped:", p)


if __name__ == "__main__":
    main()
