from enum import IntEnum
from typing import Any

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from .shelly_blu import BLEData
from .shelly_blu_ht import ShellyBLUHT


class LightLevel(IntEnum):
    """Light level values sent in BTHome object 0x64"""

    DARK = 0
    TWILIGHT = 1
    BRIGHT = 2


class ShellyBLUHTDisplayZB(ShellyBLUHT):
    """
    Creates a Shelly BLU H&T Display ZB device class.

    Reports everything the BLU H&T does, plus a light sensor.
    """

    display_name = "Shelly BLU H&T Display ZB"
    indigo_type_id = "shelly-blu-ht-display-zb"

    def get_device_state_list(self):
        """
        Build the device state list for the device.
        """
        states = super().get_device_state_list()
        states.extend(
            [
                indigo.activePlugin.getDeviceStateDictForBoolTrueFalseType(
                    "light", "Light Detected", "Light Detected"
                ),
                indigo.activePlugin.getDeviceStateDictForEnumType(
                    "lightLevel", "Light Level Changed", "Light Level"
                ),
            ]
        )
        # Indigo sets one true/false state per level, for triggers and conditions
        states.extend(
            indigo.activePlugin.getDeviceStateDictForBoolTrueFalseType(
                f"lightLevel.{level.name.lower()}",
                f"Light Level Is {level.name.title()}",
                f"Light Level {level.name.title()}",
            )
            for level in LightLevel
        )
        return states

    def get_state_updates(self, data: BLEData) -> list[dict[str, Any]]:
        """
        Build the state updates for a BTHome data packet.
        """
        state_updates = super().get_state_updates(data)

        if (light := data.sensors.get("light")) is not None:
            state_updates.append({"key": "light", "value": light})

        if (light_level := data.sensors.get("light_level")) is not None:
            try:
                level = LightLevel(light_level)
            except ValueError:
                self.logger.warning(
                    f"Unknown light level {light_level} from {data.packet.address}, "
                    "please report it"
                )
            else:
                state_updates.append(
                    {
                        "key": "lightLevel",
                        "value": level.name.lower(),
                        "uiValue": level.name.title(),
                    }
                )

        return state_updates
