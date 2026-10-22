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

from qiskit.circuit import ControlFlowOp
from qiskit.transpiler import PassManager, PassManagerConfig
from qiskit.transpiler.instruction_durations import InstructionDurations
from qiskit.transpiler.passes import ASAPScheduleAnalysis, TimeUnitConversion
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
        """Update instruction durations with the durations provided by the
        user, if any. Qiskit 2.x removed circuit calibrations (BC 48), so the
        durations no longer come from the DAG.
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
    durations of instructions with parameters.

    Qiskit 2.x looks durations up by instruction name only, but the durations
    of Alice & Bob processor instructions depend on their parameters (e.g.
    Initialize('0') and Initialize('+') take different times). The operation
    is therefore passed to the lookup, so that the parameters are known.
    """

    def _get_node_duration(self, node, dag) -> int:
        if (
            not isinstance(self.durations, ProcessorInstructionDurations)
            or node.name == 'delay'
            or not node.op.params
        ):
            return super()._get_node_duration(node, dag)
        indices = [dag.find_bit(qarg).index for qarg in node.qargs]
        unit = 's' if self.durations.dt is None else 'dt'
        return self.durations.get(node.op, indices, unit=unit)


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
                if isinstance(subtask, ASAPScheduleAnalysis):
                    # Substitute the default ASAPScheduleAnalysis with our
                    # custom implementation, which looks durations up with the
                    # operation rather than its name.
                    subtask = CustomASAPScheduleAnalysis(
                        durations=subtask.durations
                    )
                    pm.replace(i, subtask)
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
