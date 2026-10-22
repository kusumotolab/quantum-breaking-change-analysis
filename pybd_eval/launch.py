"""Launch the coding agent on one prepared run, headless, and audit it (scripts/rq3/run_task.py).

Two backends run the same agent (Claude Code) on the run's prompt.md:

  cli   `claude -p` on the logged-in account; isolation by settings (deny rules)
        and the audit afterwards
  sdk   the Claude Agent SDK on the Claude API; every tool call also passes a
        PreToolUse hook that refuses what the audit would flag (pybd_eval/agent_sdk.py).
        The key is ANTHROPIC_API_KEY if set, else the file $PYBD_ANTHROPIC_KEY_FILE
        (default ~/.config/experiment-pybdupdater/anthropic_api_key, mode 600), handed to the agent's
        process only -- so the shell and an interactive Claude Code keep their own
        login. Without either, the SDK falls back to the logged-in account. A
        workspace (WORKSPACE_ID, or ~/.config/experiment-pybdupdater/workspace_id) is
        sent as the anthropic-workspace-id header (agent_sdk.credentials).

The agent is given the run's prompt.md and nothing
else. The skill is not registered as a skill: the prompt names its SKILL.md
and the agent reads it (RQ3 guide 4.2), identically for A and B.

What the session must not bring with it, and how it is left out:

  CLAUDE.md (repository, ~/.claude)   --safe-mode, CLAUDE_CODE_DISABLE_CLAUDE_MDS=1
  auto-memory (~/.claude/projects)    --safe-mode, CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
  user settings, hooks, skills, MCP   --safe-mode, --disable-slash-commands, the
                                      CLAUDE_CODE_DISABLE_*_SKILLS variables,
                                      --setting-sources project (the run directory has
                                      no .claude/), --strict-mcp-config
  subagents                           Agent is not offered: one transcript per run
  the web (Stage 2)                   WebFetch/WebSearch not offered; the client's GitHub
                                      history holds the developer's fix

Reads of this repository and of other runs are denied to the file tools by
permission rules. Bash cannot be confined the same way here: Claude Code's
sandbox needs bubblewrap and does not coexist with docker, which the skill's
sandbox.py drives. So the run directory holds no path into this repository,
and the audit (pybd_eval/audit.py) checks every command afterwards; a run that
reached a forbidden place is marked and refused by prepare.freeze_stage1 and judge.py.

Input:  $PYBD_RUNS_ROOT/<run>/{prompt.md, run.json, skill/}, from pybd_eval/prepare.py
Output: $PYBD_RUNS_ROOT/<run>/agent/{transcript.jsonl, stderr.log, settings.json,
        launch.json}, then agent/summary.json and outputs/{usage.json, patch.diff}
        (pybd_eval/audit.py): tokens, cost, time, and the client's changes
The model, effort, caps and backend are pybd_eval/settings.py ($PYBD_MODEL for the model).
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

from . import MODEL, ROOT, RUNS_ROOT, audit, private_tmp, settings
from .archive import archive, commit_result, mask_workspace
from .runs import infra_failure
from pybd_common import load_json, write_json_atomic

FILE_TOOLS = ("Read", "Edit", "Glob", "Grep")
STAGE_TOOLS = {1: ["Bash", "Read", "Edit", "Write", "Glob", "Grep", "WebFetch", "WebSearch"],
               2: ["Bash", "Read", "Edit", "Write", "Glob", "Grep"]}
NEVER = ["Agent", "Task", "NotebookEdit"]
ISOLATION_ENV = {"CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
                 "CLAUDE_CODE_DISABLE_BUNDLED_SKILLS": "1", "CLAUDE_CODE_DISABLE_POLICY_SKILLS": "1"}


def settings_for(run_dir: Path, stage: int) -> dict:
    deny = list(NEVER)
    if stage == 2:
        deny += ["WebFetch", "WebSearch"]
    deny += [f"{tool}(/{ROOT}/**)" for tool in FILE_TOOLS]
    # everything under ~/.claude but this run's own session, where Claude Code saves
    # long tool outputs for the agent to read back (audit.own_session_dir)
    claude, own = Path.home() / ".claude", audit.own_session_dir(run_dir)
    for entry in sorted(claude.iterdir()) if claude.is_dir() else []:
        if entry.name != "projects":
            deny += [f"{tool}(/{entry}/**)" for tool in FILE_TOOLS] + [f"{tool}(/{entry})" for tool in FILE_TOOLS]
    for entry in sorted((claude / "projects").iterdir()) if (claude / "projects").is_dir() else []:
        if entry != own:
            deny += [f"{tool}(/{entry}/**)" for tool in FILE_TOOLS]
    for other in sorted(RUNS_ROOT.iterdir()):
        if other.is_dir() and other != run_dir and other.name != ".tools":
            deny += [f"{tool}(/{other}/**)" for tool in FILE_TOOLS]
    return {"autoMemoryEnabled": False,
            "permissions": {"allow": STAGE_TOOLS[stage], "deny": deny}}


def launch(run_dir: Path, force: bool = False, model: str = MODEL, effort=settings.EFFORT,
           max_budget_usd: float = None, max_turns: int = None, timeout: int = None,
           backend: str = settings.BACKEND) -> int:
    """Run the agent on a prepared run, audit it and archive it.

    -> 0, 1 (the agent erred, timed out, or the audit found a violation), or 3 (the run
    ended on the infrastructure: run_task.py sets it aside and redoes it)."""
    args = SimpleNamespace(model=model, effort=effort, max_budget_usd=max_budget_usd,
                           max_turns=max_turns, timeout=timeout, force=force, backend=backend)
    if RUNS_ROOT not in run_dir.parents:
        raise SystemExit(f"{run_dir} is not under {RUNS_ROOT}")
    if args.model != MODEL:
        raise SystemExit(f"the model is {MODEL} (pybd_eval/settings.py MODEL, or $PYBD_MODEL) but "
                         f"the run asks for {args.model}: runs and Stage 1 are kept per model, so "
                         "change the model there instead")
    run = load_json(run_dir / "run.json")
    # each model repairs with the Stage 1 it mined itself (pybd_eval/README.md, Running the experiment)
    if run["stage"] == 2 and run.get("stage1_model") not in (None, args.model):
        raise SystemExit(f"this run's Stage 1 was mined by {run['stage1_model']}, not {args.model}; "
                         "set PYBD_MODEL to that model, or prepare the run under this model")
    caps = settings.STAGE1 if run["stage"] == 1 else settings.STAGE2
    args.max_budget_usd = args.max_budget_usd or caps["max_budget_usd"]
    args.max_turns = args.max_turns or caps["max_turns"]
    args.timeout = args.timeout or caps["timeout_s"]
    agent_dir = run_dir / "agent"
    if agent_dir.exists():
        if not args.force:
            raise SystemExit(f"{agent_dir} exists: this run was already launched (force to redo)")
        shutil.rmtree(agent_dir)
    agent_dir.mkdir()
    if (run_dir / ".claude").exists() or (run_dir / "CLAUDE.md").exists():
        raise SystemExit("the run directory must not carry its own .claude/ or CLAUDE.md")

    if args.backend == "sdk":
        launch = launch_sdk(args, run_dir, run, agent_dir)
        code = 0 if not launch.get("error") and not launch.get("timed_out") else 1
    else:
        launch, code = launch_cli(args, run_dir, run, agent_dir)
    # the agent may leave its sandbox containers behind; never another run's
    if run["stage"] == 2:
        subprocess.run([run["tools_python"], str(run_dir / run["skill"] / "scripts" / "sandbox.py"),
                        "down", "--state-dir", str(run_dir / run["stage2_dir"]), "--all"],
                       capture_output=True)
    violations = report(run_dir, audit.summarize(run_dir))
    # the migrated code becomes a commit of its own in the workspace, then every tool
    # call, command, output and changed file goes into the repository (pybd_eval/archive.py)
    head = commit_result(run_dir, args.model)
    if head:
        print(f"the migrated code is commit {head[:12]} in {run_dir / run['workspace']}")
    print(f"archived to {archive(run_dir, args.model)}")
    why = infra_failure(run_dir)
    if why:
        print(f"infrastructure failure: {why}\n  run run_task.py again once it is resolved: this "
              "attempt is set aside under .failed/ and the run is redone", file=sys.stderr)
        return 3
    return code or (1 if violations else 0)


def report(run_dir: Path, summary: dict) -> list:
    """Print the audit of a run (agent/summary.json, written by audit.summarize). -> its violations."""
    v = summary["audit"]["violations"]
    # Claude Code ends a run cut short by a usage limit with subtype "success" and is_error
    status = "ERROR" if summary.get("is_error") else summary["result_subtype"]
    c = summary["cost"]
    print(f"{run_dir.name}: {status}  model={summary['model']}  "
          f"cost=${c['total_cost_usd']}  tokens(in/out/cache-r/cache-w)="
          f"{c['input_tokens']}/{c['output_tokens']}/{c['cache_read_input_tokens']}/"
          f"{c['cache_creation_input_tokens']}  time={summary['duration_s']}s "
          f"(api {summary.get('api_duration_s')}s)  turns={summary['turns']}  "
          f"self_check={'valid' if summary['self_check']['valid'] else 'INVALID'}  "
          f"violations={len(v)}  refused={len(summary['audit'].get('refused', []))}  "
          f"warnings={len(summary['audit']['warnings'])}")
    print(f"  outputs: {run_dir / 'outputs'}")
    if summary.get("is_error"):
        print(f"  ! the agent's last message: {summary['final_text'][-200:]}")
    for item in v[:10]:
        print(f"  ! line {item['line']} {item['tool']}: {item['rule']}: {item['input'][:120]}")
    return v


def launch_cli(args, run_dir: Path, run: dict, agent_dir: Path):
    permissions = settings_for(run_dir, run["stage"])
    write_json_atomic(agent_dir / "settings.json", permissions)
    tools = STAGE_TOOLS[run["stage"]]
    cmd = ["claude", "-p", (run_dir / "prompt.md").read_text(),
           "--model", args.model,
           "--safe-mode", "--disable-slash-commands", "--setting-sources", "project",
           "--add-dir", str(RUNS_ROOT / ".tools"),
           "--settings", str(agent_dir / "settings.json"), "--strict-mcp-config",
           "--tools", ",".join(tools), "--allowedTools", ",".join(tools),
           "--disallowedTools", ",".join(NEVER + ([] if run["stage"] == 1 else ["WebFetch", "WebSearch"])),
           "--permission-mode", "dontAsk", "--permission-prompts", "none",
           "--max-turns", str(args.max_turns), "--max-budget-usd", str(args.max_budget_usd),
           "--no-session-persistence", "--output-format", "stream-json", "--verbose"]
    if args.effort:
        cmd += ["--effort", args.effort]
    env = {k: v for k, v in os.environ.items()
           if k != "ANTHROPIC_API_KEY" and not k.startswith("PYBD_")}
    env.update(ISOLATION_ENV)
    # /tmp is shared by every run; a private TMPDIR keeps scratch files apart, and the
    # wrapper makes it the agent's /tmp as well (pybd_eval/private_tmp.py)
    (run_dir / "tmp").mkdir(exist_ok=True)
    env["TMPDIR"] = str(run_dir / "tmp")
    cmd[0] = str(private_tmp.wrapper(run_dir, agent_dir, shutil.which("claude")))
    version = private_tmp.check(Path(cmd[0]), env)
    launch = {"started": time.strftime("%Y-%m-%dT%H:%M:%S"), "claude_version": version,
              "provisional_settings": settings.PROVISIONAL,
              "model": args.model, "effort": args.effort, "max_budget_usd": args.max_budget_usd,
              "max_turns": args.max_turns, "timeout_s": args.timeout,
              "argv": [a if i != 2 else "<prompt.md>" for i, a in enumerate(cmd)],
              "env_set": [f"{k}={v}" for k, v in ISOLATION_ENV.items()] + ["TMPDIR=<run>/tmp"],
              "env_removed": ["ANTHROPIC_API_KEY", "PYBD_*"],
              "private_tmp": f"agent/{private_tmp.NAME}"}
    launch["backend"] = "cli"
    write_json_atomic(agent_dir / "launch.json", launch)
    print(f"launching {run_dir.name} ({args.model}); transcript: {agent_dir / 'transcript.jsonl'}",
          flush=True)
    t0 = time.time()
    with (agent_dir / "transcript.jsonl").open("w") as out, \
            (agent_dir / "stderr.log").open("w") as err:
        proc = subprocess.Popen(cmd, cwd=run_dir, env=env, stdout=out, stderr=err,
                                stdin=subprocess.DEVNULL, start_new_session=True)
        try:
            code = proc.wait(timeout=args.timeout)
            timed_out = False
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, 15)
            code = proc.wait()
            timed_out = True
    launch.update(finished=time.strftime("%Y-%m-%dT%H:%M:%S"), wall_s=round(time.time() - t0, 1),
                  exit_code=code, timed_out=timed_out)
    write_json_atomic(agent_dir / "launch.json", launch)
    return launch, code


def launch_sdk(args, run_dir: Path, run: dict, agent_dir: Path) -> dict:
    from pybd_eval import agent_sdk
    import claude_agent_sdk
    stage = run["stage"]
    tools = STAGE_TOOLS[stage]
    disallowed = NEVER + ([] if stage == 1 else ["WebFetch", "WebSearch"])
    # nothing of this experiment's own settings (PYBD_MODEL, PYBD_RUNS_ROOT, ...) reaches the agent
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYBD_")}
    env.update(ISOLATION_ENV)
    (run_dir / "tmp").mkdir(exist_ok=True)
    env["TMPDIR"] = str(run_dir / "tmp")
    updates, auth, workspace = agent_sdk.credentials(os.environ)
    env.update(updates)
    # the SDK's own Claude Code, started with <run>/tmp as /tmp (pybd_eval/private_tmp.py)
    bundled = Path(claude_agent_sdk.__file__).parent / "_bundled" / "claude"
    cli = private_tmp.wrapper(run_dir, agent_dir, bundled if bundled.is_file() else shutil.which("claude"))
    private_tmp.check(cli, env)
    if auth == "claude_login":
        print("warning: no ANTHROPIC_API_KEY and no ~/.config/experiment-pybdupdater/anthropic_api_key; "
              "the SDK falls back to the logged-in Claude account, not the API", file=sys.stderr)
    launch = {"started": time.strftime("%Y-%m-%dT%H:%M:%S"), "backend": "sdk",
              "claude_agent_sdk_version": claude_agent_sdk.__version__, "auth": auth,
              "workspace_id": mask_workspace(workspace),
              "provisional_settings": settings.PROVISIONAL,
              "model": args.model, "effort": args.effort, "max_budget_usd": args.max_budget_usd,
              "max_turns": args.max_turns, "timeout_s": args.timeout,
              "tools": tools, "disallowed_tools": disallowed, "setting_sources": [],
              "fence": "PreToolUse: pybd_eval.audit.call_violations",
              "fence_version": audit.FENCE_VERSION,
              "env_set": [f"{k}={v}" for k, v in ISOLATION_ENV.items()] + ["TMPDIR=<run>/tmp"],
              "env_removed": ["PYBD_*"],
              "private_tmp": f"agent/{private_tmp.NAME}"}
    write_json_atomic(agent_dir / "launch.json", launch)
    print(f"launching {run_dir.name} ({args.model}, sdk, {auth}); transcript: "
          f"{agent_dir / 'transcript.jsonl'}", flush=True)
    out = agent_sdk.run((run_dir / "prompt.md").read_text(), run_dir, stage, tools, disallowed, env,
                        args.model, args.effort, args.max_turns, args.max_budget_usd, args.timeout,
                        [RUNS_ROOT / ".tools"], agent_dir, cli_path=str(cli))
    launch.update(finished=time.strftime("%Y-%m-%dT%H:%M:%S"), wall_s=out["wall_s"],
                  timed_out=out["timed_out"], error=out["error"])
    write_json_atomic(agent_dir / "launch.json", launch)
    return launch

