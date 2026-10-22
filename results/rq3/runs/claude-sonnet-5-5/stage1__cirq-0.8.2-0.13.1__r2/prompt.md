Use the `bd-python-repair` skill and run **Stage 1 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__cirq-0.8.2-0.13.1__r2/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

package_name: cirq
upstream_repo: quantumlib/Cirq
import_roots:
  - cirq
old_version: 0.8.2
new_version: 0.13.1
library_repo: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__cirq-0.8.2-0.13.1__r2/library
upstream_old_tag: v0.8.2
upstream_old_commit: 1b05c0ec860de8d61eacbb53e2968cd38ad5f815
upstream_new_tag: v0.13.1
upstream_new_commit: 782c14e0cc821794d21e82f30df8e6998f4b9992
work_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__cirq-0.8.2-0.13.1__r2/work

Mine the breaking changes between the two versions from the release notes,
migration guides and the library source, confirm each against the source, and
write bc_final_list.json, locator.json, the precision-reviewed locatorN.json and
handoff.json (pass --old-commit and --new-commit) into work_dir. Report that
`handoff.py validate` passed. Where evidence is missing, record that instead of
guessing. This stage is about the library only; there is no client to look at.
