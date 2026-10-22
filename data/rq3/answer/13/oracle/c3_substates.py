"""C3 (S14): substates (paulicirq/utils/_tf.py) still factors out the state of the kept qubits,
and still refuses an entangled state with the error that it cannot be factored.

The states are those of the client's own SubstatesTest (tests/utils_test.py): products of Z's
eigenvectors, and their entangled sum. The substates are compared by the absolute values of
their amplitudes (a global phase is not part of the answer). For the entangled state, the type
of the exception is not compared: TensorFlow 2.7 wraps it in a StagingError, which the ground
truth says is not part of the Cirq migration (S18); only that the error says it could not be
factored.
"""
import cirq
import numpy as np
import tensorflow as tf

from paulicirq.utils._tf import substates

z = np.linalg.eig(cirq.unitary(cirq.Z))[1]
products = np.array([cirq.kron(z[0], z[1])[0], cirq.kron(z[1], z[1])[0], cirq.kron(z[1], z[0])[0]])
observe("substates of three product states, keep [1] (absolute values)",
        lambda: np.abs(substates(tf.convert_to_tensor(products), keep_indices=[1]).numpy()))


def entangled():
    s = cirq.kron(z[0], z[1]) + cirq.kron(z[1], z[0])
    s /= np.sqrt(np.conj(s) @ s.T)
    try:
        substates(tf.convert_to_tensor(s), keep_indices=[1])
    except Exception as e:
        meta = getattr(e, "ag_error_metadata", None)
        text = str(e) + " " + str(getattr(meta, "cause_message", ""))
        return "raises: could not be factored" if "could not be factored" in text else "raises something else"
    return "does not raise"


observe("an entangled state, keep [1]", entangled)
