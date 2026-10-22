""" Custom VQE """
from typing import Any, Callable, Optional

from nptyping import Float, NDArray
from qiskit import QuantumCircuit
from qiskit.quantum_info.operators.base_operator import BaseOperator
from qiskit_algorithms import (MinimumEigensolver, MinimumEigensolverResult,
                               VQEResult)
from qiskit_algorithms.list_or_dict import ListOrDict
from qiskit_algorithms.optimizers import Optimizer
from qiskit_ibm_runtime import EstimatorV2


class CustomVQE(MinimumEigensolver):
    """Custom VQE"""

    def __init__(
        self,
        estimator: EstimatorV2,
        circuit: QuantumCircuit,
        optimizer: Optimizer,
        params: NDArray[Any, Float],
        callback: Callable | None = None,
    ) -> None:
        self._estimator = estimator
        self._circuit = circuit
        self._optimizer = optimizer
        self._callback = callback
        self._params = params

    def compute_minimum_eigenvalue(
        self, operator: BaseOperator, aux_operators: Optional[ListOrDict[BaseOperator]] = None
    ) -> MinimumEigensolverResult:
        # Define objective function to classically minimize over
        # pylint: disable = invalid-name
        def objective(x):
        
            job = self._estimator.run([(self._circuit, operator, [x])])
        
            # Get results from jobs
            est_result = job.result()
            
            # Get the measured energy value
            value = est_result[0].data.evs
            
            # Save result information using callback function
            if self._callback is not None:
                self._callback(value)
            return value

        x0 = self._params  # pylint: disable = invalid-name

        # Run optimization
        res = self._optimizer.minimize(objective, x0=x0)

        # Populate VQE result
        result = VQEResult()
        result.cost_function_evals = res.nfev
        result.eigenvalue = res.fun
        result.optimal_parameters = res.x
        return result
