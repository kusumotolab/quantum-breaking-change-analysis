Use the `bd-python-repair` skill and run **Stage 1 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.4.4-2.2.0__r3/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

package_name: qiskit
upstream_repo: Qiskit/qiskit
import_roots:
  - qiskit
old_version: 1.4.4
new_version: 2.2.0
library_repo: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.4.4-2.2.0__r3/library
upstream_old_tag: 1.4.4
upstream_old_commit: 4e9c0233e125b2f9392a15daec2eb419c04df9ad
upstream_new_tag: 2.2.0
upstream_new_commit: c3e4977ee262a9770e27394cb6897e396b84138c
work_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.4.4-2.2.0__r3/work

Mine the breaking changes between the two versions from the release notes,
migration guides and the library source, confirm each against the source, and
write bc_final_list.json, locator.json, the precision-reviewed locatorN.json and
handoff.json (pass --old-commit and --new-commit) into work_dir. Report that
`handoff.py validate` passed. Where evidence is missing, record that instead of
guessing. This stage is about the library only; there is no client to look at.
