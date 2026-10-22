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

from typing import cast

from qiskit.circuit import ControlFlowOp, ParameterExpression
from qiskit.dagcircuit import DAGCircuit, DAGOpNode
from qiskit.transpiler import PassManager, PassManagerConfig, TranspilerError
from qiskit.transpiler.instruction_durations import InstructionDurations
from qiskit.transpiler.passes import (
    ASAPScheduleAnalysis,
    PadDelay,
    TimeUnitConversion,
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
        The circuit calibration durations used to be included here too, but
        QuantumCircuit calibrations were removed in Qiskit 2.0.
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


class CustomASAPScheduleAnalysis(ASAPScheduleAnalysis):
    """
    This is a replacement of the base ASAPScheduleAnalysis pass to look up the
    durations of the instruction object, parameters included.

    Qiskit 2.x passes only the instruction name to the durations, so the
    parameter-dependent durations of Alice & Bob's processors (e.g. the
    initialize gates) cannot be found. ProcessorInstructionDurations.get()
    accepts the instruction and reads its parameters.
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
    This is a replacement of the base PadDelay pass to read the durations of
    the instructions from the ProcessorInstructionDurations of Alice & Bob
    targets.

    Qiskit 2.x reads the durations from the target's instruction properties,
    which hold no duration for the all-to-all entries of these targets, so the
    padding would get no duration.
    """

    def get_duration(self, node: DAGOpNode, dag: DAGCircuit):
        if node.name in {'delay', 'barrier'}:
            return super().get_duration(node, dag)

        indices = [dag.find_bit(qarg).index for qarg in node.qargs]
        duration = self.target.durations().get(node.op, indices, unit='s')
        if self.target.dt is None:
            return duration
        return self.target.seconds_to_dt(duration)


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

        # pm.replace() takes the index of the task (one pass per task here),
        # so the position comes from the outer loop.
        for index, task in enumerate(pm._tasks):
            for subtask in task:
                # Substitute the default TimeUnitConversion with our
                # custom implementation.
                if isinstance(subtask, TimeUnitConversion):
                    pm.replace(
                        index,
                        CustomTimeUnitConversion(
                            target=pass_manager_config.target
                        ),
                    )
                if isinstance(subtask, PadDelay):
                    # Substitute the default PadDelay pass with our custom
                    # implementation, which reads the target durations.
                    pm.replace(
                        index,
                        CustomPadDelay(
                            fill_very_end=subtask.fill_very_end,
                            target=pass_manager_config.target,
                        ),
                    )
                if isinstance(subtask, ASAPScheduleAnalysis):
                    # Substitute the default ASAPScheduleAnalysis with our
                    # custom implementation, which looks up durations by
                    # instruction.
                    subtask = CustomASAPScheduleAnalysis(
                        durations=subtask.durations,
                        target=pass_manager_config.target,
                    )
                    pm.replace(index, subtask)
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
