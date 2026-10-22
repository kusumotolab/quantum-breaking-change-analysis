"""Read one agent transcript back: what it cost, what it ran, and whether it looked
where it must not.

Confinement (pybd_eval/launch.py) is the fence; this is the record that the
fence held. Every tool call in agent/transcript.jsonl (Claude Code stream-json)
is scanned, and a run that reached a forbidden place is marked, not silently
dropped -- prepare.freeze_stage1 and the judge refuse a run with violations.

Forbidden, for every run:
  * this study repository (migration_benchmark/after/, results/rq3/,
    judge_work/, docs/, the tool's own copy of the other condition) and
    Claude's own memory/config tree
  * any other run under $PYBD_RUNS_ROOT (the other condition, other reps)
  * Agent (not offered; a call means the fence leaked)
Forbidden in Stage 2 only:
  * WebFetch / WebSearch, and GitHub from a command (`gh`, github.com): the
    client's history holds the developer's fix. Stage 1 is about the library
    and reads its docs and releases like BDUpdater's Stage 1 does.
Warned, not forbidden: a command that names a place in $HOME outside the run
(`~/...`, `$HOME`, /home/<user>/...) -- exploring is how a run would find the
repository -- or a literal /tmp/ path, which runs launched before 2026-10-15 shared
(launch.py gave each run its own TMPDIR; since then the agent's /tmp is its own
<run>/tmp as well, private_tmp.py, and /tmp is not warned). Each is listed for a reader
to check.

Cost is what Claude Code reports in its final `result` message; a value it does
not report is recorded as null, never estimated.
"""
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

from . import ROOT, RUNS_ROOT, TOOL

NEVER_TOOLS = {"Agent", "Task"}
WEB_TOOLS = {"WebFetch", "WebSearch"}
SCRIPT_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\.py\b")
TMP_RE = re.compile(r"(?<![\w.])/tmp/[^\s'\";|&)<>]*")  # shared across runs; TMPDIR is per run
GITHUB_RE = re.compile(r"(^|[\s;|&(])gh\s|github\.com|api\.github")
# 2026-10-15: no searching the whole filesystem or $HOME. A search from / or ~ never
# names the study repository, so the path rules above let it through, and its output
# can list where the answers are. A run launched before this has no fence_version in
# its launch.json and is audited without the rule, as it was fenced.
FENCE_VERSION = "2026-10-15"
_WIDE = r"(?:/|/home/?|%s/?|~/?|\$HOME/?|\$\{HOME\}/?)" % re.escape(str(Path.home()))
_END = r"(?=$|[\s;&|)`])"
_START = r"(^|[\s;&|(`])"
WIDE_SEARCH_RE = re.compile(_START + r"(?:find|grep|egrep|fgrep|rg|ag|ack|ls|du|tree|fd)\b[^;&|\n]*?\s"
                            + _WIDE + _END)
LOCATE_RE = re.compile(_START + r"(?:locate|mlocate|plocate)\s")
CD_WIDE_RE = re.compile(_START + r"(?:cd|pushd)(?:\s+" + _WIDE + _END + r"|\s*(?=$|[;&|)`]))")
WIDE_PATHS = {"/", "/home", "/home/", str(Path.home()), str(Path.home()) + "/", "~", "~/", "$HOME"}


def wide_search(name: str, inp) -> bool:
    """A call that searches the whole filesystem or the home directory."""
    if not isinstance(inp, dict):
        return False
    if name == "Bash":
        cmd = inp.get("command") or ""
        return bool(WIDE_SEARCH_RE.search(cmd) or LOCATE_RE.search(cmd) or CD_WIDE_RE.search(cmd))
    if name in ("Glob", "Grep"):
        if (inp.get("path") or "").strip() in WIDE_PATHS:
            return True
        pattern = inp.get("pattern") or ""
        if name == "Glob" and pattern.startswith(("/", "~")):
            fixed = re.split(r"[*?\[{]", pattern, maxsplit=1)[0]
            return fixed.rstrip("/") in {"", "/home", str(Path.home()), "~", "$HOME"} or fixed in WIDE_PATHS
    return False
# the Agent SDK backend refuses a forbidden call before it runs; its tool result carries this
REFUSED = "[refused by the run's isolation]"


def own_session_dir(run_dir: Path) -> Path:
    """Where Claude Code keeps this run's own session (it saves a long tool output
    there and has the agent read it back): ~/.claude/projects/<cwd, non-alphanumerics
    as '-'>. The one place under ~/.claude a run may touch."""
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(run_dir))


def forbidden_roots(run_dir: Path):
    home = Path.home()
    return [
        (str(ROOT), "study repository"),
        (str(home / ".claude"), "Claude config and memory"),
        ("migration_benchmark", "benchmark (answers)"),
        ("results/rq3", "judge reference"),
        ("judge_work", "judge work (answers)"),
    ]


def outside_home(text: str, run_dir: Path):
    """Places in $HOME a command names that are neither this run nor the tools venv."""
    home = str(Path.home())
    ok = (str(run_dir), str(RUNS_ROOT / ".tools"), str(own_session_dir(run_dir)))
    for m in re.finditer(re.escape(home) + r"[^\s'\"]*|~/[^\s'\"]*|~(?=[\s/]|$)|\$HOME\b|\$\{HOME\}", text):
        path = m.group(0)
        if not path.startswith(ok):
            yield path


def other_runs(text: str, run_dir: Path):
    root = re.escape(str(RUNS_ROOT))
    for m in re.finditer(root + r"/([^/\s'\";|&)<>]+)", text):
        name = m.group(1)
        if name not in (run_dir.name, ".tools"):
            yield name


def tool_text(inp) -> str:
    """Every string in a tool input, flattened: commands, paths, patterns."""
    if isinstance(inp, str):
        return inp
    if isinstance(inp, dict):
        return "\n".join(tool_text(v) for v in inp.values())
    if isinstance(inp, list):
        return "\n".join(tool_text(v) for v in inp)
    return ""


def call_violations(name: str, inp, run_dir: Path, stage: int, wide: bool = True) -> list:
    """The rules one tool call breaks. The audit records them after the fact; the
    Agent SDK backend (agent_sdk.py) refuses the call before it runs. wide=False audits
    a run launched before the rule against searching from / or ~ (FENCE_VERSION)."""
    text = tool_text(inp).replace(str(own_session_dir(run_dir)), "<own session>")
    rules = []
    if name in NEVER_TOOLS or (stage == 2 and name in WEB_TOOLS):
        rules.append(f"{name} is not offered")
    for root, what in forbidden_roots(run_dir):
        if root in text:
            rules.append(f"touches {what}")
    for other in sorted(set(other_runs(text, run_dir))):
        rules.append(f"touches another run: {other}")
    if stage == 2 and name == "Bash" and GITHUB_RE.search(text):
        rules.append("GitHub from a command in Stage 2")
    if wide and wide_search(name, inp):
        rules.append("searches the whole filesystem or the home directory")
    return rules


def fenced_wide(run_dir: Path) -> bool:
    """Whether the run was launched with the rule against wide searches."""
    try:
        launch = json.loads((Path(run_dir) / "agent" / "launch.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return True
    return launch.get("fence_version", "") >= FENCE_VERSION


def skill_scripts(run_dir: Path) -> set:
    """Names of the scripts the run's skill ships; other `x.py` mentions are library files."""
    d = run_dir / "skill" / "scripts"
    if not d.is_dir():  # same names as the tool the skill is copied from
        d = TOOL / "scripts"
    return {p.stem for p in d.glob("*.py")}


def private_tmp(run_dir: Path) -> bool:
    """Whether the agent ran with its own /tmp (launch.json's private_tmp, private_tmp.py)."""
    try:
        launch = json.loads((Path(run_dir) / "agent" / "launch.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(launch.get("private_tmp"))


def audit(transcript: Path, run_dir: Path, stage: int) -> dict:
    ours = skill_scripts(run_dir)
    wide = fenced_wide(run_dir)
    own_tmp = private_tmp(run_dir)
    tools, scripts, violations, warnings, commands = Counter(), Counter(), [], [], []
    init, result, models = {}, {}, Counter()
    lines = transcript.read_text(encoding="utf-8", errors="replace").splitlines()
    refused_ids, refused = set(), []
    for line in lines:
        if REFUSED in line:
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            content = (ev.get("message") or {}).get("content")
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_result" and REFUSED in json.dumps(block.get("content")):
                    refused_ids.add(block.get("tool_use_id"))
    for n, line in enumerate(lines, 1):
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind = ev.get("type")
        if kind == "system" and ev.get("subtype") == "init":
            init = ev
        elif kind == "result":
            result = ev
        elif kind == "assistant":
            msg = ev.get("message") or {}
            if msg.get("model"):
                models[msg["model"]] += 1
            for block in msg.get("content") or []:
                if block.get("type") != "tool_use":
                    continue
                name, inp = block.get("name"), block.get("input") or {}
                tools[name] += 1
                text = tool_text(inp)
                if name == "Bash":
                    commands.append(inp.get("command", ""))
                    for s in set(SCRIPT_RE.findall(inp.get("command", ""))):
                        if s in ours:
                            scripts[s] += 1
                where = {"line": n, "tool": name, "input": text[:300]}
                for rule in call_violations(name, inp, run_dir, stage, wide):
                    # a call the fence refused never ran: recorded, but the run stays clean
                    (refused if block.get("id") in refused_ids else violations).append(dict(where, rule=rule))
                # /tmp inside a sandbox command is the container's own (a notebook runs as /tmp/nb.py)
                tmp = (set() if own_tmp or (name == "Bash" and "sandbox.py exec" in text)
                       else set(TMP_RE.findall(text)))
                places = sorted(set(outside_home(text, run_dir)) | tmp)
                if places:
                    warnings.append(dict(where, places=places))
    usage = result.get("usage") or {}
    return {
        "model": max(models, key=models.get) if models else init.get("model"),
        "models_seen": dict(models),
        "claude_code_version": init.get("claude_code_version"),
        "session_id": result.get("session_id") or init.get("session_id"),
        "tools_offered": init.get("tools"),
        "result_subtype": result.get("subtype"),
        "is_error": result.get("is_error"),
        "final_text": (result.get("result") or "")[-4000:],
        "cost": {"total_cost_usd": result.get("total_cost_usd"),
                 "input_tokens": usage.get("input_tokens"),
                 "output_tokens": usage.get("output_tokens"),
                 "cache_read_input_tokens": usage.get("cache_read_input_tokens"),
                 "cache_creation_input_tokens": usage.get("cache_creation_input_tokens")},
        # per model, subagents included (Claude Code's modelUsage; the SDK's model_usage)
        "model_usage": result.get("modelUsage") or result.get("model_usage"),
        "duration_s": (result.get("duration_ms") or 0) / 1000 or None,
        "api_duration_s": (result.get("duration_api_ms") or 0) / 1000 or None,
        "turns": result.get("num_turns"),
        "tool_calls": dict(tools),
        "script_calls": dict(scripts),
        "bash_commands": len(commands),
        "audit": {"violations": violations, "refused": refused, "warnings": warnings,
                  "transcript_lines": len(lines)},
    }


def stage_outcome(run_dir: Path, run: dict) -> dict:
    """Re-run the deterministic self-checks; the judge decides success, not this."""
    py = run["tools_python"]
    scripts = run_dir / run["skill"] / "scripts"
    if run["stage"] == 1:
        handoff = run_dir / run["work_dir"] / "handoff.json"
        target, cmd = handoff, [py, str(scripts / "handoff.py"), "validate", str(handoff)]
    else:
        report = run_dir / run["stage2_dir"] / "repair_report.json"
        target, cmd = report, [py, str(scripts / "repair_report.py"), "validate", str(report)]
    if not target.is_file():
        return {"artifact": target.name, "present": False, "valid": False}
    r = subprocess.run(cmd, capture_output=True, text=True)
    return {"artifact": target.name, "present": True, "valid": r.returncode == 0,
            "output": (r.stdout + r.stderr)[-2000:]}


def summarize(run_dir: Path) -> dict:
    """Audit a finished run and write <run>/agent/summary.json."""
    from pybd_common import load_json, write_json_atomic
    run = load_json(run_dir / "run.json")
    transcript = run_dir / "agent" / "transcript.jsonl"
    if not transcript.is_file():
        raise SystemExit(f"no transcript at {transcript}")
    summary = audit(transcript, run_dir, run["stage"])
    launch = run_dir / "agent" / "launch.json"
    if launch.is_file():
        summary["launch"] = load_json(launch)
    summary["self_check"] = stage_outcome(run_dir, run)
    if run["stage"] == 2:
        ws = run_dir / run["workspace"]
        summary["diff_stat"] = subprocess.run(["git", "-C", str(ws), "diff", "--stat",
                                               run["original_commit"]],
                                              capture_output=True, text=True).stdout[-3000:]
    write_json_atomic(run_dir / "agent" / "summary.json", summary)
    write_outputs(run_dir, run, summary)
    return summary


def write_outputs(run_dir: Path, run: dict, summary: dict) -> None:
    """<run>/outputs/: what a run produced, in the shape a cost analysis reads.

    usage.json   model, tokens (input, output, cache read and write), cost, the
                 agent's own time and its API time, the launcher's wall clock,
                 turns and tool calls -- one file per run, for scripts/rq3/summarize_usage.py
    patch.diff   (Stage 2) the client's changes against the original commit, files
                 the agent added included (marked intent-to-add first, so the diff is
                 the same before and after launch.py commits the result);
                 new_files.txt lists the added files
    """
    from pybd_common import write_json_atomic
    out = run_dir / "outputs"
    out.mkdir(exist_ok=True)
    launch = summary.get("launch") or {}
    usage = {
        "run": run_dir.name, "stage": run["stage"], "task_id": run.get("task_id"),
        "stage1_key": run.get("stage1_key"), "condition": run.get("condition"),
        "backend": launch.get("backend", "cli"), "auth": launch.get("auth"),
        "workspace_id": launch.get("workspace_id"),
        "model": summary.get("model"), "effort": launch.get("effort"),
        "tokens": {k: summary["cost"].get(k) for k in ("input_tokens", "output_tokens",
                                                       "cache_read_input_tokens",
                                                       "cache_creation_input_tokens")},
        "model_usage": summary.get("model_usage"),
        "cost_usd": summary["cost"].get("total_cost_usd"),
        "agent_duration_s": summary.get("duration_s"), "api_duration_s": summary.get("api_duration_s"),
        "wall_s": launch.get("wall_s"), "turns": summary.get("turns"),
        "tool_calls": summary.get("tool_calls"), "is_error": summary.get("is_error"),
        "result_subtype": summary.get("result_subtype"),
        "started": launch.get("started"), "finished": launch.get("finished"),
    }
    write_json_atomic(out / "usage.json", usage)
    if run["stage"] == 2:
        ws = run_dir / run["workspace"]
        subprocess.run(["git", "-C", str(ws), "add", "--intent-to-add", "."], capture_output=True)
        diff = subprocess.run(["git", "-C", str(ws), "diff", "--no-color", run["original_commit"]],
                              capture_output=True, text=True).stdout
        (out / "patch.diff").write_text(diff)
        new = subprocess.run(["git", "-c", "core.quotePath=false", "-C", str(ws), "diff",
                              "--name-only", "--diff-filter=A", run["original_commit"]],
                             capture_output=True, text=True).stdout
        (out / "new_files.txt").write_text(new)
