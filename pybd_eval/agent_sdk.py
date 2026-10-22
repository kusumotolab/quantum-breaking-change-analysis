"""Run one prepared run through the Claude API with the Claude Agent SDK.

The SDK is the Claude Code harness as a library (it bundles the CLI), so the
agent, its tools and its context handling are those of the `claude -p` backend;
what changes is that it bills the API key, and that every tool call passes a
PreToolUse hook before it runs. The hook applies the audit's own rules
(audit.call_violations): a call that would reach the study repository, another
run, Claude's config, or (in Stage 2) GitHub is refused, not just recorded. A
refused call reaches the transcript as a tool result carrying REFUSED, and the
audit counts it as the fence holding rather than as a violation.

The transcript is written in Claude Code's stream-json shape (system/init,
assistant, user, result), so audit.py reads both backends the same way.
"""
import asyncio
import dataclasses
import json
import time
from pathlib import Path

from . import audit

REFUSED = "[refused by the run's isolation]"


def block_json(block) -> dict:
    """An SDK content block as the stream-json content block it stands for."""
    name = type(block).__name__
    kind = {"TextBlock": "text", "ThinkingBlock": "thinking", "ToolUseBlock": "tool_use",
            "ToolResultBlock": "tool_result"}.get(name, name)
    data = dataclasses.asdict(block) if dataclasses.is_dataclass(block) else {"value": str(block)}
    data.pop("signature", None)
    return {"type": kind, **{k: v for k, v in data.items() if k != "type"}}


def message_json(msg) -> dict:
    from claude_agent_sdk import AssistantMessage, ResultMessage, SystemMessage, UserMessage
    if isinstance(msg, SystemMessage):
        # the init message's data carries its own "type"; ours wins
        return {**(msg.data or {}), "type": "system", "subtype": msg.subtype}
    if isinstance(msg, AssistantMessage):
        return {"type": "assistant", "message": {
            "model": msg.model, "content": [block_json(b) for b in msg.content],
            "usage": getattr(msg, "usage", None), "stop_reason": getattr(msg, "stop_reason", None)},
            "error": getattr(msg, "error", None)}
    if isinstance(msg, UserMessage):
        content = msg.content if isinstance(msg.content, str) else [block_json(b) for b in msg.content]
        return {"type": "user", "message": {"role": "user", "content": content}}
    if isinstance(msg, ResultMessage):
        fields = ("subtype", "is_error", "num_turns", "duration_ms", "duration_api_ms",
                  "total_cost_usd", "usage", "model_usage", "session_id", "result",
                  "stop_reason", "terminal_reason", "permission_denials", "errors",
                  "api_error_status")
        return dict(type="result", **{f: getattr(msg, f, None) for f in fields})
    return {"type": type(msg).__name__}


def guard(run_dir: Path, stage: int):
    async def hook(input_data, tool_use_id, context):
        rules = audit.call_violations(input_data.get("tool_name", ""),
                                      input_data.get("tool_input") or {}, run_dir, stage)
        if not rules:
            return {}
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": f"{REFUSED} {'; '.join(rules)}. Work only inside "
                                        f"{run_dir} and the paths the task gives you."}}
    return hook


async def _run(prompt: str, run_dir: Path, stage: int, tools: list, disallowed: list, env: dict,
               model: str, effort, max_turns: int, max_budget_usd: float, add_dirs: list,
               transcript: Path, stderr_path: Path, cli_path=None) -> dict:
    from claude_agent_sdk import ClaudeAgentOptions, HookMatcher, ResultMessage, query
    err = stderr_path.open("w")
    options = ClaudeAgentOptions(
        model=model, effort=effort,
        system_prompt={"type": "preset", "preset": "claude_code"},
        tools=list(tools), allowed_tools=list(tools), disallowed_tools=list(disallowed),
        permission_mode="dontAsk",
        setting_sources=[],              # no user/project/local settings, no CLAUDE.md
        cwd=str(run_dir), add_dirs=[str(d) for d in add_dirs], env=env,
        max_turns=max_turns, max_budget_usd=max_budget_usd,
        hooks={"PreToolUse": [HookMatcher(matcher=None, hooks=[guard(run_dir, stage)])]},
        stderr=lambda line: err.write(line + "\n"),
        cli_path=cli_path,               # the run's private-/tmp wrapper (private_tmp.py)
    )
    result = {}
    try:
        with transcript.open("w") as out:
            async for msg in query(prompt=prompt, options=options):
                # never raise inside the loop: the SDK cannot close a generator mid-iteration
                try:
                    rec = message_json(msg)
                except Exception as exc:
                    rec = {"type": "unserialized", "class": type(msg).__name__, "error": repr(exc)[:300]}
                out.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
                out.flush()
                if isinstance(msg, ResultMessage):
                    result = rec
    finally:
        err.close()
    return result


def run(prompt: str, run_dir: Path, stage: int, tools: list, disallowed: list, env: dict,
        model: str, effort, max_turns: int, max_budget_usd: float, timeout: int, add_dirs: list,
        agent_dir: Path, cli_path=None) -> dict:
    """-> {"result": the ResultMessage as stream-json, "timed_out", "error"}."""
    t0 = time.time()
    try:
        result = asyncio.run(asyncio.wait_for(
            _run(prompt, run_dir, stage, tools, disallowed, env, model, effort, max_turns,
                 max_budget_usd, add_dirs, agent_dir / "transcript.jsonl", agent_dir / "stderr.log",
                 cli_path),
            timeout=timeout))
        return {"result": result, "timed_out": False, "error": None,
                "wall_s": round(time.time() - t0, 1)}
    except asyncio.TimeoutError:
        return {"result": {}, "timed_out": True, "error": "timeout", "wall_s": round(time.time() - t0, 1)}
    except Exception as exc:          # the SDK's errors: a missing key, an API error, the CLI dying
        return {"result": {}, "timed_out": False, "error": f"{type(exc).__name__}: {exc}"[:2000],
                "wall_s": round(time.time() - t0, 1)}


CONFIG = Path("~/.config/experiment-pybdupdater").expanduser()


def credentials(environ, config: Path = CONFIG):
    """-> (variables to set for the agent, how it authenticates, workspace id or None).

    The key is ANTHROPIC_API_KEY if the shell exported it, else the one-line file
    $PYBD_ANTHROPIC_KEY_FILE (default <config>/anthropic_api_key, mode 600). The
    workspace is WORKSPACE_ID or ANTHROPIC_WORKSPACE_ID, else <config>/workspace_id;
    Claude Code sends it as the anthropic-workspace-id header (ANTHROPIC_CUSTOM_HEADERS).
    """
    updates = {}
    key_file = Path(environ.get("PYBD_ANTHROPIC_KEY_FILE", config / "anthropic_api_key")).expanduser()
    if environ.get("ANTHROPIC_API_KEY"):
        auth = "api_key (environment)"
    elif key_file.is_file():
        if key_file.stat().st_mode & 0o077:
            raise SystemExit(f"{key_file} is readable by others; chmod 600 {key_file}")
        updates["ANTHROPIC_API_KEY"] = key_file.read_text().strip()
        auth = f"api_key ({key_file})"
    else:
        auth = "claude_login"
    ws_file = config / "workspace_id"
    workspace = (environ.get("WORKSPACE_ID") or environ.get("ANTHROPIC_WORKSPACE_ID")
                 or (ws_file.read_text().strip() if ws_file.is_file() else None))
    if workspace:
        headers = [h for h in (environ.get("ANTHROPIC_CUSTOM_HEADERS") or "").splitlines()
                   if h.strip() and not h.lower().startswith("anthropic-workspace-id:")]
        updates["ANTHROPIC_CUSTOM_HEADERS"] = "\n".join(headers + [f"anthropic-workspace-id: {workspace}"])
    return updates, auth, workspace
