"""The agent configuration of the RQ3 runs (fixed 2026-10-20).

Every run records what it actually used (agent/launch.json), so changing a
value here changes later runs only. All 430 runs the paper reports (Stage 1 and
Stage 2, both models) used these values; MODEL is the default, and the Haiku
runs set $PYBD_MODEL.

Why these values: the one trial on Qoin (2026-10-11) ran on Sonnet 5.5 at the
CLI's default effort and cost 1.56 USD for Stage 1 and 0.22 USD per Stage-2
run. The caps are several times that, so a run that ends on a cap is a run that
went wrong, not one that was cut short.
"""
PROVISIONAL = False

# cli: Claude Code (`claude -p`) on the logged-in account; sdk: the Claude Agent SDK on the
# API (ANTHROPIC_API_KEY), the same harness with a PreToolUse fence (pybd_eval/agent_sdk.py)
BACKEND = "sdk"               # the runs are on the API (2026-10-13)
MODEL = "claude-sonnet-5-5"     # the default; runs and Stage 1 are kept per model
EFFORT = None                 # the CLI's default; recorded as such in launch.json

STAGE1 = {"max_budget_usd": 25.0, "max_turns": 300, "timeout_s": 3 * 3600}
STAGE2 = {"max_budget_usd": 10.0, "max_turns": 300, "timeout_s": 2 * 3600}
REPS = 5                      # the whole process five times per task and model, Stage 1
                              # included (it is an agent too, and varies); the steps without
                              # an LLM (tasks, inputs, reference) are made once (2026-10-15)
CONDITIONS = ("A",)           # PyBDUpdater as it ships
