import json, sys

ledger_path, preflight_path, log_path = sys.argv[1], sys.argv[2], sys.argv[3]
ledger = json.load(open(ledger_path))
preflight = json.load(open(preflight_path))
declared = preflight["validation_commands"]

# Latest exec_seq per exact command string, with its exit code, from the sandbox log.
latest = {}
for line in open(log_path):
    rec = json.loads(line)
    if "exit_code" in rec:
        latest[rec["command"]] = (rec["seq"], rec["exit_code"])

commands = []
for cmd in declared:
    seq, code = latest[cmd]
    commands.append({
        "command": cmd,
        "status": "passed" if code == 0 else "failed",
        "exec_seq": seq,
    })

ledger["validation"] = {
    "overall": "passed" if all(c["status"] == "passed" for c in commands) else "failed",
    "commands": commands,
}
json.dump(ledger, open(ledger_path, "w"), indent=2)
print(json.dumps(ledger["validation"], indent=1)[:900])
