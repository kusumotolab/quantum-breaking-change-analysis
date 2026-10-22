##############################################################################
# Copyright 2023 Alice & Bob
#
#    Licensed under the Apache License, Version 2.0 (the "License");
#    you may not use this file except in compliance with the License.
#    You may obtain a copy of the License at
#
#        http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS,
#    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#    See the License for the specific language governing permissions and
#    limitations under the License.
##############################################################################
from inspect import isclass
from typing import Set

from qiskit.circuit import ControlFlowOp, Instruction
from qiskit.circuit.library.standard_gates import (
    get_standard_gate_name_mapping,
)
from qiskit.transpiler import PassManager, PassManagerConfig, Target
from qiskit.transpiler.passes.synthesis import UnitarySynthesis
from qiskit.transpiler.preset_passmanagers.plugin import PassManagerStagePlugin

from .state_preparation import StatePreparationPlugin


class SKSynthesisPlugin(PassManagerStagePlugin):
    """This plugin configures the Solavay-Kitaev synthesis for the special
    case of logical qubits made out of physical cat qubits.

    Here's what it does:
    * Compute the basis gates to be used for unitary synthesis. This is
      actually different from the basis gates supported by the backend: not
      all backend basis gates can be used as basis gates for the SK synthesis.
      Unfortunately, Qiskit does not allow setting a different basis gate
      set for the synthesis step, so we hack our way around it.
    * Make the SK synthesis compute its approximations using only the 1-qubit
      gates of the SK basis gate set
    * Mix the SK synthesis with the transpilation passes from
      StatePreparationPlugin

    This plugin wouldn't exist if Qiskit's transpile exposed more options to
    configure the synthesis method (and didn't override the available options
    in strange ways)."""

    def pass_manager(
        self,
        pass_manager_config: PassManagerConfig,
        optimization_level=None,
    ) -> PassManager:
        # Compute the discrete basis gates for the Solovay-Kitaev synthesis
        target: Target = pass_manager_config.target
        discrete_basis_gates: Set[str] = set()
        discrete_1q_basis_gates: Set[str] = set()
        for instr, _ in target.instructions:
            # At this point, the control flow operations
            # are not yet instantiated which means the
            # instruction can be a class. We have to check if
            # the class is a subclass of 'ControlFlowOp',
            # in which case we can skip the rest of the loop
            # iteration to avoid throwing any errors.
            if isclass(instr) and issubclass(instr, ControlFlowOp):
                continue

            assert isinstance(instr, Instruction)
            if len(instr.params) != 0 or instr.name in {
                'measure',
                'measure_x',
                'reset',
                'delay',
                'cz',
                'ccz',
                'cswap',
            }:
                continue
            if instr.num_qubits == 1:
                discrete_1q_basis_gates.add(instr.name)
            discrete_basis_gates.add(instr.name)

        # List gates to synthesize (all gates except basis gates)
        synth_gates: Set[str] = set()
        for name, instr in get_standard_gate_name_mapping().items():
            if name in {
                'measure',
                'measure_x',
                'reset',
                'delay',
                'cz',
                'ccz',
                'cswap',
            }:
                continue
            synth_gates.add(name)
        synth_gates -= set(discrete_basis_gates)

        # The default synthesis method is Solovay-Kitaev
        pass_manager_config.unitary_synthesis_method = (
            'sk'
            if pass_manager_config.unitary_synthesis_method == 'default'
            else pass_manager_config.unitary_synthesis_method
        )

        # Use a default depth of 5 for the SK approximations
        pass_manager_config.unitary_synthesis_plugin_config = {
            'depth': 5,
            **(pass_manager_config.unitary_synthesis_plugin_config or {}),
        }

        # Use as basis the same pass manager as the LocalStatePreparationPlugin
        pm = StatePreparationPlugin().pass_manager(
            pass_manager_config=pass_manager_config,
            optimization_level=optimization_level,
        )

        # Update the UnitarySynthesis pass (which controls the
        # SolovayKitaevSynthesis plugin) with the gates to synthesize and basis
        # gates computed above.
        if pass_manager_config.unitary_synthesis_method == 'sk':
            for task in pm._tasks:
                for subtask in task:
                    if (
                        isinstance(subtask, UnitarySynthesis)
                        and subtask.method == 'sk'
                    ):
                        # There is no option to manually set the gates to
                        # synthesize in UnitarySynthesis, and the default
                        # _synth_gates is just 'unitary'!
                        subtask._synth_gates = synth_gates
                        # Can't pass basis gates in
                        # unitary_synthesis_plugin_config because overridden
                        # by global basis_gates.
                        # This seems to be a Qiskit bug (why give the
                        # possibility to specify basis gates in the plugin
                        # config if that was not the intent?)
                        subtask._basis_gates = discrete_basis_gates
                        # Since Qiskit 2.0, the SK plugin refuses to be given
                        # both basis gates and approximations, and generates
                        # its approximations from its basis gates: they must
                        # be the 1-qubit gates only.
                        subtask._plugin_kwargs_update = {
                            'basis_gates': discrete_1q_basis_gates
                        }
                        # The default synthesis, used for the gates on more
                        # than 1 qubit, can't target a Clifford+T basis (nor
                        # a target without 'u'): it decomposes them into
                        # 'cx' and 'u', and the 'u' gates are synthesized
                        # with SK afterwards.
                        subtask._default_kwargs_update = {
                            'basis_gates': {'cx', 'u'},
                            'target': None,
                        }

        return pm
