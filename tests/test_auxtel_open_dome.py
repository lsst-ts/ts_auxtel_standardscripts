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

import unittest
from unittest.mock import AsyncMock

from lsst.ts import standardscripts
from lsst.ts.auxtel.standardscripts.atdome import OpenDome
from lsst.ts.observatory.control.mock import ATCSMock


class TestOpenDome(
    standardscripts.BaseScriptTestCase, unittest.IsolatedAsyncioTestCase
):

    async def basic_make_script(self, index):
        self.script = OpenDome(index=index)
        self.atcs_mock = ATCSMock()

        return self.script, self.atcs_mock

    async def test_run_passes_wind(self):
        async with self.make_script():
            await self.configure_script()
            self.script.get_wind = AsyncMock(return_value=(12.0, 30.0))
            self.script.atcs.open_dome_shutter = AsyncMock()
            await self.script.run()
            self.script.atcs.open_dome_shutter.assert_awaited_once_with(
                wind_speed=12.0, wind_direction=30.0
            )


if __name__ == "__main__":
    unittest.main()
