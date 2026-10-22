import sys, tempfile
sys.path.insert(0, "/w/client")
from purplecaffeine.core import Trial, LocalStorage
d = tempfile.mkdtemp()
with Trial(name="t", storage=LocalStorage(d), uuid="u1") as trial:
    trial.add_metric("m", 1)
print("recorded versions:", trial.versions)
