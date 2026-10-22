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

from qiskit.circuit import ParameterExpression
from qiskit.dagcircuit import DAGCircuit, DAGOpNode
from qiskit.transpiler import PassManager, PassManagerConfig
from qiskit.transpiler.exceptions import TranspilerError
from qiskit.transpiler.passes import ASAPScheduleAnalysis, PadDelay
from qiskit.transpiler.preset_passmanagers.common import generate_scheduling
from qiskit.transpiler.preset_passmanagers.plugin import PassManagerStagePlugin


class CustomASAPScheduleAnalysis(ASAPScheduleAnalysis):
    """
    This is a replacement of the base ASAPScheduleAnalysis pass to handle the
    ProcessorInstructionDurations object created for Alice & Bob backends.

    Since Qiskit 2.0, the base pass looks up the duration of an instruction
    from its name only, which loses the parameters the duration of Alice & Bob
    instructions may depend on (e.g. rz(theta), initialize). The pass
    overrides the _get_node_duration method to look up the duration of the
    whole operation instead.
    """

    def _get_node_duration(self, node: DAGOpNode, dag: DAGCircuit) -> int:
        indices = [dag.find_bit(qarg).index for qarg in node.qargs]

        if node.name == 'delay':
            # `TimeUnitConversion` already handled the unit conversions.
            duration = node.op.duration
        else:
            unit = 's' if self.durations.dt is None else 'dt'
            try:
                duration = self.durations.get(node.op, indices, unit=unit)
            except TranspilerError:
                duration = None

        if isinstance(duration, ParameterExpression):
            try:
                duration = duration.numeric()
            except TypeError as exc:
                raise TranspilerError(
                    f'Parameterized duration ({duration}) '
                    f'of {node.op.name} on qubits {indices} is not bounded.'
                ) from exc

        if duration is None:
            raise TranspilerError(
                f'Duration of {node.op.name} on qubits {indices} is not found.'
            )

        return duration


class CustomPadDelay(PadDelay):
    """
    This is a replacement of the base PadDelay pass to handle the
    ProcessorInstructionDurations object created for Alice & Bob backends.

    The Alice & Bob targets do not store durations in their instruction
    properties. The pass overrides the get_duration method to look them up
    from the target's ProcessorInstructionDurations instead.
    """

    def get_duration(self, node: DAGOpNode, dag: DAGCircuit):
        if node.name == 'delay':
            return node.op.duration
        if node.name == 'barrier':
            return 0
        durations = (
            self.target.durations() if self.target else self.durations
        )
        if not durations:
            return None
        indices = [dag.find_bit(qarg).index for qarg in node.qargs]
        unit = 's' if durations.dt is None else 'dt'
        return durations.get(node.op, indices, unit=unit)


class AliceBobASAPSchedulingPlugin(PassManagerStagePlugin):
    """A pass manager to compute scheduling of a circuit to run on
    Alice & Bob's local backends with the ASAP strategy."""

    def pass_manager(
        self,
        pass_manager_config: PassManagerConfig,
        optimization_level=None,
    ) -> PassManager:
        pm = generate_scheduling(
            instruction_durations=pass_manager_config.instruction_durations,
            scheduling_method='asap',
            timing_constraints=pass_manager_config.timing_constraints,
            target=pass_manager_config.target,
        )

        for i, task in enumerate(pm._tasks):
            for subtask in task:
                # Substitute the default ASAPScheduleAnalysis with our
                # custom implementation.
                if isinstance(subtask, ASAPScheduleAnalysis):
                    pm.replace(
                        i,
                        CustomASAPScheduleAnalysis(
                            pass_manager_config.instruction_durations,
                            target=pass_manager_config.target,
                        ),
                    )
                if isinstance(subtask, PadDelay):
                    pm.replace(
                        i,
                        CustomPadDelay(
                            target=pass_manager_config.target,
                            durations=(
                                pass_manager_config.instruction_durations
                            ),
                        ),
                    )

        return pm
