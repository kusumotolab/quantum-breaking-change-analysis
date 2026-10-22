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

from types import MethodType
from typing import cast

from qiskit.circuit import ControlFlowOp, ParameterExpression
from qiskit.transpiler.exceptions import TranspilerError
from qiskit.transpiler import PassManager, PassManagerConfig
from qiskit.transpiler.instruction_durations import InstructionDurations
from qiskit.transpiler.passes import ASAPScheduleAnalysis, TimeUnitConversion
from qiskit.transpiler.passes.scheduling.padding.base_padding import (
    BasePadding,
)
from qiskit.transpiler.preset_passmanagers.common import generate_scheduling
from qiskit.transpiler.preset_passmanagers.plugin import PassManagerStagePlugin

from qiskit_alice_bob_provider.local.instruction_durations import (
    ProcessorInstructionDurations,
)


class CustomTimeUnitConversion(TimeUnitConversion):
    """
    This is a replacement of the base TimeUnitConversion pass to handle the
    ProcessorInstructionDurations object created for Alice & Bob backends.

    The pass overrides the _update_inst_durations method to apply the base
    durations from Alice & Bob's ProcessorInstructionDuration instead of
    the generic InstructionDurations class from Qiskit.
    """

    def _update_inst_durations(self, dag) -> InstructionDurations:
        """Update instruction durations with circuit information.
        The priority order for instruction durations is: target > standalone.
        """
        if not isinstance(self.inst_durations, ProcessorInstructionDurations):
            return self.inst_durations

        circ_durations = ProcessorInstructionDurations(
            self.inst_durations._proc
        )

        if self._durations_provided:
            # We cast dt to float for mypy, to match the signature required by
            # update(), but the real type of dt is indeed Optional[float].
            circ_durations.update(
                self.inst_durations,
                cast(float, getattr(self.inst_durations, 'dt', None)),
            )

        return circ_durations


def _get_node_duration(self, node, dag):
    """Replacement of the ASAPScheduleAnalysis._get_node_duration method.

    Since Qiskit 2.0, the base method queries the durations with the name of
    the instruction only. We need the whole instruction, so that
    ProcessorInstructionDurations knows its parameters (e.g., the state of an
    initialize) and handles control flow operations.
    """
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


def _get_padding_duration(self, node, dag):
    """Replacement of the BasePadding.get_duration method.

    Since Qiskit 2.0, the base method reads the duration from the target
    properties, which have no duration for parameter-dependent instructions.
    We rely on the target's instruction durations instead (see
    ProcessorInstructionDurations), queried with the whole instruction.
    """
    if node.name == 'delay':
        return node.op.duration
    if node.name == 'barrier':
        return 0
    durations = (
        self.target.durations() if self.target is not None else self.durations
    )
    if durations is None:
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
                if isinstance(subtask, BasePadding):
                    subtask.get_duration = MethodType(
                        _get_padding_duration, subtask
                    )
                if isinstance(subtask, ASAPScheduleAnalysis):
                    subtask._get_node_duration = MethodType(
                        _get_node_duration, subtask
                    )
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
