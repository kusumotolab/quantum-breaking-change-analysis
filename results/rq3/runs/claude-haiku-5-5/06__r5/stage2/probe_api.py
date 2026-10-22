import inspect
from qiskit.quantum_info import SparsePauliOp
from qiskit_algorithms import NumPyEigensolver, MinimumEigensolver, VQEResult
from qiskit_algorithms.minimum_eigensolvers import MinimumEigensolverResult
from qiskit_algorithms.optimizers import SPSA
from qiskit_nature.second_q.mappers import JordanWignerMapper, LogarithmicMapper
from qiskit_ibm_runtime.fake_provider import FakeCasablanca, FakeGuadalupe
from qiskit.providers.fake_provider.fake_backend import FakeBackend
from qiskit.providers.fake_provider import FakeBackend as FB2
print("apply_layout:", inspect.signature(SparsePauliOp.apply_layout))
print(inspect.getdoc(SparsePauliOp.apply_layout)[:900])
print("NumPy.compute_eigenvalues:", inspect.signature(NumPyEigensolver.compute_eigenvalues))
print("MinEig.compute_minimum_eigenvalue:", inspect.signature(MinimumEigensolver.compute_minimum_eigenvalue))
print("JW.map:", inspect.signature(JordanWignerMapper.map))
print("Log.map:", inspect.signature(LogarithmicMapper.map))
print("FakeCasablanca MRO:", [c.__name__ for c in FakeCasablanca.__mro__][:5], issubclass(FakeCasablanca, FakeBackend))
print("FakeGuadalupe MRO:", [c.__name__ for c in FakeGuadalupe.__mro__][:5])
print("MinimumEigensolverResult in qiskit_algorithms.minimum_eigensolvers:", MinimumEigensolverResult)
