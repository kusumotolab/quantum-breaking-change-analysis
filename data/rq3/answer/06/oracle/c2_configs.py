"""C2 (S11-S14): the two search configs (conf/search/h2.yaml, kagome.yaml) still make the same
device (the same number of qubits and the same coupling) and the same optimizer (SPSA) through
hydra.utils.instantiate, as main.py makes them."""
import os
import sys

os.chdir("/w")
sys.path.insert(0, "/w")
import hydra  # noqa: E402
from omegaconf import OmegaConf  # noqa: E402


def coupling(device):
    cm = getattr(device, "coupling_map", None)
    if cm is None and hasattr(device, "configuration"):
        cm = device.configuration().coupling_map
    edges = cm.get_edges() if hasattr(cm, "get_edges") else cm
    return sorted(sorted(map(int, e)) for e in edges)


def qubits(device):
    n = getattr(device, "num_qubits", None)
    return n if isinstance(n, int) else device.configuration().n_qubits


for name in ("h2", "kagome"):
    cfg = OmegaConf.load("/w/conf/search/%s.yaml" % name)
    observe(name + " device",
            lambda: (lambda d: {"qubits": qubits(d), "coupling": coupling(d)})(hydra.utils.instantiate(cfg.device)))
    observe(name + " optimizer", lambda: type(hydra.utils.instantiate(cfg.vqe.optimizer)).__name__)
