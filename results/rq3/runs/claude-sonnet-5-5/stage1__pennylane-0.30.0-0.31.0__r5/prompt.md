Use the `bd-python-repair` skill and run **Stage 1 only**.

Skill: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__pennylane-0.30.0-0.31.0__r5/skill/SKILL.md -- read it, and the references it names, before starting.
Python for the skill's scripts: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/.tools/bin/python

package_name: pennylane
upstream_repo: PennyLaneAI/pennylane
import_roots:
  - pennylane
old_version: 0.30.0
new_version: 0.31.0
library_repo: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__pennylane-0.30.0-0.31.0__r5/library
upstream_old_tag: v0.30.0
upstream_old_commit: 4b4e693f16404e2c182c65df429394b1b6347ebb
upstream_new_tag: v0.31.0
upstream_new_commit: 18603e2f464a5ef9206d90173b439abd70d0e505
work_dir: /home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__pennylane-0.30.0-0.31.0__r5/work

Mine the breaking changes between the two versions from the release notes,
migration guides and the library source, confirm each against the source, and
write bc_final_list.json, locator.json, the precision-reviewed locatorN.json and
handoff.json (pass --old-commit and --new-commit) into work_dir. Report that
`handoff.py validate` passed. Where evidence is missing, record that instead of
guessing. This stage is about the library only; there is no client to look at.
