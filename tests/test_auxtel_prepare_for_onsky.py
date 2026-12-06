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

import logging
import random
import unittest
from unittest.mock import AsyncMock

from lsst.ts import standardscripts
from lsst.ts.auxtel.standardscripts.prepare_for import PrepareForOnSky
from lsst.ts.observatory.control.auxtel import ATCS, LATISS, ATCSUsages, LATISSUsages

random.seed(47)  # for set_random_lsst_dds_partition_prefix

logging.basicConfig()


class TestPrepareForOnSky(
    standardscripts.BaseScriptTestCase, unittest.IsolatedAsyncioTestCase
):
    async def basic_make_script(self, index):
        self.script = PrepareForOnSky(index=index)
        self.script.attcs = ATCS(
            domain=self.script.domain,
            log=self.script.log,
            intended_usage=ATCSUsages.DryTest,
        )
        self.script.latiss = LATISS(
            domain=self.script.domain,
            log=self.script.log,
            intended_usage=LATISSUsages.DryTest,
        )

        return (self.script,)

    async def test_configure(self):
        async with self.make_script():
            # works with no configuration
            await self.configure_script()

    async def test_configure_ignore(self):
        async with self.make_script():
            await self.configure_script(
                ignore=["atpneumatics", "ataos", "atspectrograph"]
            )

            assert not self.script.attcs.check.atpneumatics
            assert not self.script.attcs.check.ataos
            assert not self.script.latiss.check.atspectrograph

    async def test_configure_ignore_inexistent(self):
        async with self.make_script():
            await self.configure_script(ignore=["inexistent"])

            assert not hasattr(self.script.latiss.check, "inexistent")

    async def test_run_passes_wind(self):
        async with self.make_script():
            await self.configure_script(skip_vent_gates=True)
            self.script.get_wind = AsyncMock(return_value=(12.0, 30.0))
            self.script.atcs.assert_all_enabled = AsyncMock()
            self.script.atcs.prepare_for_onsky = AsyncMock()
            self.script.atcs.start_tracking = AsyncMock()
            self.script.atcs.stop_tracking = AsyncMock()
            self.script.latiss.assert_all_enabled = AsyncMock()
            self.script.latiss.take_bias = AsyncMock()
            self.script.track_for_time = 0.0
            await self.script.run()
            self.script.atcs.prepare_for_onsky.assert_awaited_once_with(
                wind_speed=12.0, wind_direction=30.0
            )


if __name__ == "__main__":
    unittest.main()
