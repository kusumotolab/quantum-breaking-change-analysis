Use the `bd-python-repair` skill and run **Stage 1 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__dimod-0.7.4-0.8.4__r3/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

package_name: dimod
upstream_repo: dwavesystems/dimod
import_roots:
  - dimod
old_version: 0.7.4
new_version: 0.8.4
library_repo: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__dimod-0.7.4-0.8.4__r3/library
upstream_old_tag: 0.7.4
upstream_old_commit: 6041ecfa5b9bb89a7fa1502fe4d26868dc749b94
upstream_new_tag: 0.8.4
upstream_new_commit: 8e7a2b51c6add6c7885b2e62e280b0ab20bdc53d
work_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__dimod-0.7.4-0.8.4__r3/work

Mine the breaking changes between the two versions from the release notes,
migration guides and the library source, confirm each against the source, and
write bc_final_list.json, locator.json, the precision-reviewed locatorN.json and
handoff.json (pass --old-commit and --new-commit) into work_dir. Report that
`handoff.py validate` passed. Where evidence is missing, record that instead of
guessing. This stage is about the library only; there is no client to look at.
