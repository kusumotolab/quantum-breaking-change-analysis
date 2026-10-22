Use the `bd-python-repair` skill and run **Stage 1 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.30.1-0.37.0__r2/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

package_name: qiskit
upstream_repo: Qiskit/qiskit
import_roots:
  - qiskit
old_version: 0.30.1
new_version: 0.37.0
library_repo: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.30.1-0.37.0__r2/library
upstream_old_tag: 0.18.3
upstream_old_commit: 3f89c853e673100fcb81c2949805673f7f4a9f1d
upstream_new_tag: 0.21.0
upstream_new_commit: 0f377f7a2cdbd7eaa46e8e2b5de974c8c22b9612
work_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.30.1-0.37.0__r2/work

Mine the breaking changes between the two versions from the release notes,
migration guides and the library source, confirm each against the source, and
write bc_final_list.json, locator.json, the precision-reviewed locatorN.json and
handoff.json (pass --old-commit and --new-commit) into work_dir. Report that
`handoff.py validate` passed. Where evidence is missing, record that instead of
guessing. This stage is about the library only; there is no client to look at.
