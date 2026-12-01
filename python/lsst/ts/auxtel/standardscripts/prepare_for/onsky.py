# This file is part of ts_auxtel_standardscripts.
#
# Developed for the Vera C. Rubin Observatory Telescope and Site Systems.
# This product includes software developed by the LSST Project
# (https://www.lsst.org).
# See the COPYRIGHT file at the top-level directory of this distribution
# for details of code ownership.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

__all__ = ["PrepareForOnSky"]

import asyncio

import yaml
from lsst.ts import salobj
from lsst.ts.observatory.control.auxtel import ATCS, LATISS, ATCSUsages, LATISSUsages
from lsst.ts.observatory.control.auxtel.atbuilding import ATBuilding, ATBuildingUsages
from lsst.ts.xml.enums.ATBuilding import VentGateState

# Index of the vent gate to check and close when preparing to go on sky.
VENT_GATE_INDEX = 2


class PrepareForOnSky(salobj.BaseScript):
    """Run ATTCS startup.

    Parameters
    ----------
    index : `int`
        Index of Script SAL component.

    Notes
    -----
    **Checkpoints**

    None

    """

    def __init__(self, index):
        super().__init__(index=index, descr="Run ATCS startup.")

        self.config = None

        self.atcs = None
        self.latiss = None
        self.atbuilding = None

        self.track_for_time = 5.0

    @classmethod
    def get_schema(cls):
        schema_yaml = """
            $schema: http://json-schema.org/draft-07/schema#
            $id: https://github.com/lsst-ts/ts_standardscripts/auxtel/enable_atcs.yaml
            title: EnableATTCS v1
            description: Configuration for EnableATTCS. Only include those CSCs that are configurable.
            type: object
            properties:
                ignore:
                    description: >-
                        CSCs from the group to ignore, e.g.; atdometrajectory.
                    type: array
                    items:
                        type: string
                skip_vent_gates:
                    description: >-
                        If true, skip all vent gate and extraction fan
                        operations.
                    type: boolean
                    default: false
            additionalProperties: false
        """
        return yaml.safe_load(schema_yaml)

    async def configure(self, config):
        # This script does not require any configuration

        if self.atcs is None:
            self.atcs = ATCS(
                self.domain, intended_usage=ATCSUsages.StartUp, log=self.log
            )
            await self.atcs.start_task

        if self.latiss is None:
            self.latiss = LATISS(
                self.domain, intended_usage=LATISSUsages.TakeImage, log=self.log
            )
            await self.latiss.start_task

        if self.atbuilding is None:
            self.atbuilding = ATBuilding(
                self.domain, intended_usage=ATBuildingUsages.Setup, log=self.log
            )
            await self.atbuilding.start_task

        self.config = config

        if hasattr(config, "ignore"):
            self.atcs.disable_checks_for_components(components=config.ignore)
            self.latiss.disable_checks_for_components(components=config.ignore)

    def set_metadata(self, metadata):
        metadata.duration = 600.0

    async def run(self):
        await self.atcs.assert_all_enabled(
            message="All ATCS components need to be enabled to prepare for sky observations."
        )
        await self.latiss.assert_all_enabled(
            message="All LATISS components need to be enabled to prepare for sky observations."
        )

        await self.latiss.take_bias(
            nbias=3,
            program="prepare_for_onsky",
            reason="bias_ccd_clear",
        )

        if self.config.skip_vent_gates:
            self.log.info(
                "skip_vent_gates=True; skipping vent gate and extraction fan."
            )
        else:
            await self.close_vent_gates_if_open()

        await self.atcs.prepare_for_onsky()

        # TO-DO (SSW-3283): Remove once the pointing and scheduler are fixed.
        await self.atcs.start_tracking()
        await asyncio.sleep(self.track_for_time)
        await self.atcs.stop_tracking()

    async def close_vent_gates_if_open(self) -> None:
        """Stop the extraction fan and close the vent gate if open.

        Reads the current ``ventGateState`` event and, if gate index
        ``VENT_GATE_INDEX`` is not ``CLOSED``, stops the extraction fan first
        and then closes it.
        """
        vent_gate_state = await self.atbuilding.rem.atbuilding.evt_ventGateState.aget(
            timeout=self.atbuilding.fast_timeout
        )

        if (
            VentGateState(vent_gate_state.state[VENT_GATE_INDEX])
            == VentGateState.CLOSED
        ):
            self.log.info("Vent gate is already closed.")
            return

        self.log.warning(
            f"Vent gate {VENT_GATE_INDEX} is not closed. "
            "Stopping extraction fan and closing gate."
        )

        await self.atbuilding.stop_extraction_fan()
        await self.atbuilding.close_vent_gates([VENT_GATE_INDEX])
