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

__all__ = ["OpenDome"]


import yaml
from lsst.ts import salobj, utils
from lsst.ts.observatory.control.auxtel.atcs import ATCS

# ESS SAL index for the outdoor weather station at the AuxTel site.
ESS_INDEX = 301

# Time (s) to wait for an ESS airFlow sample.
WIND_READ_TIMEOUT = 5.0

# Maximum age (s) of an ESS airFlow sample for it to be considered valid.
WIND_MAX_AGE = 600.0


class OpenDome(salobj.BaseScript):
    """Run open dome shutter on ATCS.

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
        super().__init__(index=index, descr="Open the main ATDome shutter.")

        self.atcs = None
        self.config = None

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
            $id: https://github.com/lsst-ts/ts_auxtel_standardscripts/OpenDome.yaml
            title: OpenDome v1
            description: Configuration for OpenDome.
            type: object
            properties:
                point_away_from_wind:
                    description: >-
                        If true, point the dome opening 180 degrees away from
                        the incoming wind while the dome shutter moves (only
                        when the wind speed is at least 10 m/s), then return
                        the dome to its original azimuth. Ignored if no recent
                        wind data is available.
                    type: boolean
                    default: true
            additionalProperties: false
        """
        return yaml.safe_load(schema_yaml)

    async def configure(self, config):
        self.config = config

        if self.atcs is None:
            self.atcs = ATCS(domain=self.domain, log=self.log)
            self.atcs.wind_checkpoint = self.checkpoint
            await self.atcs.start_task

    def set_metadata(self, metadata):
        metadata.duration = 240.0

    async def run(self):
        wind_speed, wind_direction = await self.get_wind()

        await self.atcs.open_dome_shutter(
            wind_speed=wind_speed, wind_direction=wind_direction
        )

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
