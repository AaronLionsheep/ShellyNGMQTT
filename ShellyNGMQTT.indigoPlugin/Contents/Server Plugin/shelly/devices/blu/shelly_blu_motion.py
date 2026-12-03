from typing import Any

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from .base import BLEData, ShellyBLU
from .bthome import LightLevel


class ShellyBLUMotion(ShellyBLU):
    """
    Creates a Shelly BLU Motion device class.
    """

    display_name = "Shelly BLU Motion"
    indigo_type_id = "shelly-blu-motion"
    button_count = 1

    @classmethod
    def plugin_props(cls) -> dict[str, Any]:
        props = super().plugin_props()
        props.update(
            SupportsOnState=True,
            SupportsSensorValue=False,
        )
        return props

    def get_device_state_list(self):
        """
        Build the device state list for the device.
        """
        states = super().get_device_state_list()
        states.extend(
            [
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "illuminance", "Illuminance", "Illuminance"
                )
            ]
        )
        return states

    def get_state_updates(self, data: BLEData) -> list[dict[str, Any]]:
        """
        Build the state updates for a BTHome data packet.
        """
        state_updates = super().get_state_updates(data)

        if (illuminance := data.sensors.get("illuminance")) is not None:
            state_updates.append({"key": "illuminance", "value": illuminance})

        if (motion := data.sensors.get("motion")) is not None:
            state_updates.append({"key": "onOffState", "value": motion})

        return state_updates

    def update_state_image(self):
        motion = self.device.states.get("onOffState", False)
        image = (
            indigo.kStateImageSel.MotionSensorTripped
            if motion
            else indigo.kStateImageSel.MotionSensor
        )
        self.device.updateStateImageOnServer(image)


class ShellyBLUMotionZB(ShellyBLUMotion):
    """
    Creates a Shelly BLU Motion ZB device class.

    Motion is reported like the Shelly BLU Motion, but the light sensor sends a
    light level (dark, twilight, or bright) instead of illuminance in lux.
    """

    display_name = "Shelly BLU Motion ZB"
    indigo_type_id = "shelly-blu-motion-zb"

    def get_device_state_list(self):
        """
        Build the device state list for the device.
        """
        # Skip the BLU Motion's illuminance state, which this model never sends
        states = ShellyBLU.get_device_state_list(self)
        states.append(
            indigo.activePlugin.getDeviceStateDictForEnumType(
                "lightLevel", "Light Level Changed", "Light Level"
            )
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
