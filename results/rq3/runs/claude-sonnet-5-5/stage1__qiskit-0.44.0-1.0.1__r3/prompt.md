Use the `bd-python-repair` skill and run **Stage 1 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.1__r3/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

package_name: qiskit
upstream_repo: Qiskit/qiskit
import_roots:
  - qiskit
old_version: 0.44.0
new_version: 1.0.1
library_repo: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.1__r3/library
upstream_old_tag: 0.25.0
upstream_old_commit: fa0491b87736f5244c0e604df71cfcd91683aa43
upstream_new_tag: 1.0.1
upstream_new_commit: ee81e3ea75193cf207f425f6228df30d45078788
work_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.1__r3/work

Mine the breaking changes between the two versions from the release notes,
migration guides and the library source, confirm each against the source, and
write bc_final_list.json, locator.json, the precision-reviewed locatorN.json and
handoff.json (pass --old-commit and --new-commit) into work_dir. Report that
`handoff.py validate` passed. Where evidence is missing, record that instead of
guessing. This stage is about the library only; there is no client to look at.
