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
from lsst.ts import salobj, utils
from lsst.ts.observatory.control.auxtel import ATCS, LATISS, ATCSUsages, LATISSUsages
from lsst.ts.observatory.control.auxtel.atbuilding import ATBuilding, ATBuildingUsages
from lsst.ts.xml.enums.ATBuilding import VentGateState

# Index of the vent gate to check and close when preparing to go on sky.
VENT_GATE_INDEX = 2

# ESS SAL index for the outdoor weather station at the AuxTel site.
ESS_INDEX = 301

# Time (s) to wait for an ESS airFlow sample.
WIND_READ_TIMEOUT = 5.0

# Maximum age (s) of an ESS airFlow sample for it to be considered valid.
WIND_MAX_AGE = 600.0


class PrepareForOnSky(salobj.BaseScript):
    """Run ATTCS startup.

    Parameters
    ----------
    index : `int`
        Index of Script SAL component.

    Notes
    -----
    **Checkpoints**

    Before the dome slews to point away from the wind, and before it slews
    back after the shutter moves (only when the wind is strong enough).

    """

    def __init__(self, index):
        super().__init__(index=index, descr="Run ATCS startup.")

        self.config = None

        self.atcs = None
        self.latiss = None
        self.atbuilding = None

        self.track_for_time = 5.0

        self.ess_remote = salobj.Remote(
            domain=self.domain,
            name="ESS",
            index=ESS_INDEX,
            include=["airFlow"],
        )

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
                point_away_from_wind:
                    description: >-
                        If true, point the dome opening 180 degrees away from
                        the incoming wind while the dome shutter moves (only
                        when the wind speed is at least 10 m/s), then return
                        the dome to its original azimuth. Ignored if no recent
                        wind data is available.
                    type: boolean
                    default: true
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
            self.atcs.wind_checkpoint = self.checkpoint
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

        wind_speed, wind_direction = await self.get_wind()

        await self.atcs.prepare_for_onsky(
            wind_speed=wind_speed, wind_direction=wind_direction
        )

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

    async def get_wind(self) -> tuple[float | None, float | None]:
        """Read the current wind speed and direction from ESS.

        Never raises: if the feature is disabled, or no valid and recent
        data is available, returns ``(None, None)`` so the shutter operation
        proceeds without pointing the dome away from the wind.

        Returns
        -------
        speed : `float` or `None`
            Wind speed (m/s).
        direction : `float` or `None`
            Direction the wind is coming from (deg, 0=north, 90=east).
        """
        if self.ess_remote is None or not self.config.point_away_from_wind:
            return None, None

        try:
            air_flow = await self.ess_remote.tel_airFlow.aget(timeout=WIND_READ_TIMEOUT)
        except Exception:
            self.log.warning(
                f"Could not read wind from ESS:{ESS_INDEX}. "
                "Continuing without wind information.",
                exc_info=True,
            )
            return None, None

        speed, direction = air_flow.speed, air_flow.direction

        age = utils.current_tai() - air_flow.private_sndStamp
        if age > WIND_MAX_AGE:
            self.log.warning(f"ESS wind data is {age:.0f} s old. Ignoring.")
            return None, None

        return float(speed), float(direction)
