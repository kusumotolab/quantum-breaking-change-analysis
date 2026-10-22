# Run as the probe of 10_layout_routing.py (copied to /tmp/check.py), on a copy of a run's code.
# Put only the developer's layout change (state_preparation.py: TrivialLayout and the embedding run
# only when the circuit has no layout yet) into this side's code, then the routing check.
import re, subprocess, sys
from pathlib import Path
f = Path("/w/qiskit_alice_bob_provider/plugins/state_preparation.py")
t = f.read_text()
head = "        custom_pm.append(TrivialLayout(pass_manager_config.target))\n"
tail = re.compile(r"        custom_pm \+= generate_embed_passmanager\(\n\s*pass_manager_config\.coupling_map\n\s*\)\n        return custom_pm\n")
assert t.count(head) == 1 and len(tail.findall(t)) == 1, "the original lines are not there"
t = t.replace(head, "")
t = tail.sub("        embed = PassManager([TrivialLayout(pass_manager_config.target)])\n"
             "        embed += generate_embed_passmanager(pass_manager_config.coupling_map)\n"
             "        custom_pm.append(\n            ConditionalController(\n"
             "                embed.to_flow_controller(),\n"
             "                condition=lambda props: props['layout'] is None,\n            )\n        )\n"
             "        return custom_pm\n", t)
t = "from qiskit.passmanager import ConditionalController\n" + t
f.write_text(t)
print("patched")
sys.stdout.flush()
subprocess.run([sys.executable, "/tmp/check.py"], cwd="/w", check=False)
