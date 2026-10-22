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

from qiskit.circuit import ControlFlowOp
from qiskit.dagcircuit import DAGCircuit, DAGOpNode
from qiskit.circuit import ParameterExpression
from qiskit.transpiler import PassManager, PassManagerConfig
from qiskit.transpiler.exceptions import TranspilerError
from qiskit.transpiler.passes import (
    ASAPScheduleAnalysis,
    PadDelay,
    TimeUnitConversion,
)
from qiskit.transpiler.preset_passmanagers.common import generate_scheduling
from qiskit.transpiler.preset_passmanagers.plugin import PassManagerStagePlugin


class CustomTimeUnitConversion(TimeUnitConversion):
    """
    This is a replacement of the base TimeUnitConversion pass to handle the
    ProcessorInstructionDurations object created for Alice & Bob backends.

    Since Qiskit 2.0, the pass takes the durations straight from the target
    (target.durations()), which holds Alice & Bob's
    ProcessorInstructionDurations, so nothing needs to be overridden.
    """


class CustomASAPScheduleAnalysis(ASAPScheduleAnalysis):
    """
    This is a replacement of the base ASAPScheduleAnalysis pass.

    Since Qiskit 2.0, the base scheduler only queries the durations by
    instruction name and qubits. Alice & Bob's ProcessorInstructionDurations
    needs the instruction itself, as the duration may depend on its
    parameters (e.g. the angle of a rotation).
    """

    def _get_node_duration(self, node: DAGOpNode, dag: DAGCircuit) -> int:
        """A helper method to get duration from node"""
        indices = [dag.find_bit(qarg).index for qarg in node.qargs]

        if node.name == 'delay':
            # `TimeUnitConversion` already handled the unit conversions.
            duration = node.op.duration
        else:
            unit = 's' if self.durations.dt is None else 'dt'
            duration = self.durations.get(node.op, indices, unit=unit)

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
    This is a replacement of the base PadDelay pass.

    Since Qiskit 2.0, the base pass reads the durations from the properties
    of the target, which hold no duration for Alice & Bob backends.
    The durations are instead queried from the target's
    ProcessorInstructionDurations, with the instruction itself, as they may
    depend on its parameters.
    """

    def get_duration(self, node: DAGOpNode, dag: DAGCircuit):
        """Get duration of a given node in the circuit."""
        if node.name == 'delay':
            return node.op.duration
        if node.name == 'barrier':
            return 0
        durations = self.target.durations() if self.target else self.durations
        if not durations:
            return None
        indices = [dag.find_bit(qarg).index for qarg in node.qargs]
        return durations.get(node.op, indices)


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

        for task in pm._tasks:
            for i, subtask in enumerate(task):
                # Substitute the default TimeUnitConversion with our
                # custom implementation.
                if isinstance(subtask, TimeUnitConversion):
                    pm.replace(
                        i,
                        CustomTimeUnitConversion(
                            target=pass_manager_config.target
                        ),
                    )
                if isinstance(subtask, PadDelay):
                    # Substitute the default PadDelay with our custom
                    # implementation (see above).
                    task[i] = CustomPadDelay(
                        target=pass_manager_config.target,
                        durations=pass_manager_config.instruction_durations,
                    )
                if isinstance(subtask, ASAPScheduleAnalysis):
                    # Substitute the default ASAPScheduleAnalysis with our
                    # custom implementation (see above).
                    subtask = CustomASAPScheduleAnalysis(
                        pass_manager_config.instruction_durations,
                        target=pass_manager_config.target,
                    )
                    task[i] = subtask
                    # By default, the ASAPScheduleAnalysis pass only supports
                    # conditionals for Gate & Delay instructions. We add the
                    # support for ControlFlowOp (which itself allows for
                    # If-Else, For-Loop, While-Loop and Switch-Case
                    # to be supported)
                    subtask.CONDITIONAL_SUPPORTED = (
                        *subtask.CONDITIONAL_SUPPORTED,
                        ControlFlowOp,
                    )

        return pm
