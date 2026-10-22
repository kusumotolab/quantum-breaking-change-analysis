"""C2 (S13): simulate_linear_combination_of_operations still adds up the final state vectors of
its terms: 0.5 X|0> + 0.5 H|0> on one qubit, and 0.3 (X x I) - 0.7 (I x Y) on |00> of two."""
import cirq

from paulicirq.linear_combinations import (LinearCombinationOfOperations,
                                           simulate_linear_combination_of_operations)

q0, q1 = cirq.LineQubit.range(2)
one = LinearCombinationOfOperations({(cirq.X(q0),): 0.5, (cirq.H(q0),): 0.5})
two = LinearCombinationOfOperations({(cirq.X(q0), cirq.I(q1)): 0.3, (cirq.I(q0), cirq.Y(q1)): -0.7})
observe("0.5 X + 0.5 H on |0>", lambda: simulate_linear_combination_of_operations(one, 0))
observe("0.3 XI - 0.7 IY on |00>", lambda: simulate_linear_combination_of_operations(two, 0))
