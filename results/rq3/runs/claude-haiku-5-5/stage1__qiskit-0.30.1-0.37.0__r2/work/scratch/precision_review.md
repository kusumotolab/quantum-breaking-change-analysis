# Precision pass (locator1.json)

Input: locator.json (414 patterns from transform_targets.py over bc_final_list.json).
Output: locator1.json, identical to locator.json.

Decisions:
- The 4 `?` patterns (changelogId 30, Instruction.mirror, call and read on both
  entry points) are kept. `mirror` is a specific name, and Instruction receivers
  often reach the code through gate subclasses or unannotated parameters, where
  the resolver loses provenance.
- No other `?` exists. Member targets without `?` match only receivers the
  resolver traces to the class. Generic names (optimize, random, name, data,
  shift, insert, assign) therefore stay precise without `?` removal, so no
  pattern was edited.
- Environment-type BCs (44, 57-61) have no patterns by design.
