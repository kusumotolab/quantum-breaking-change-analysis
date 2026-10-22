import inspect
import pennylane as qml
import main
print("signature:", inspect.signature(main.get_device))
for kw in ({}, {"analytic": True}, {"analytic": False}, {"shots": 1000}):
    try:
        d = main.get_device(True, 2, **kw)
        @qml.qnode(d)
        def f(x):
            qml.RX(x, wires=0)
            return qml.expval(qml.PauliZ(0))
        vals = [float(f(0.7)) for _ in range(3)]
        print(f"get_device(True, 2, **{kw}): shots={d.shots} analytic={getattr(d, 'analytic', '-')} expval(RX(0.7)) x3 = {[round(v, 4) for v in vals]}")
    except Exception as e:
        print(f"get_device(True, 2, **{kw}): {type(e).__name__}: {str(e)[:120]}")
