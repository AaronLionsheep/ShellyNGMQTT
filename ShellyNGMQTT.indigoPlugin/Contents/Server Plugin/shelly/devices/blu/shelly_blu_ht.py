import math
from typing import Any

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from .base import BLEData, ShellyBLU
from .bthome import LightLevel


class ShellyBLUHT(ShellyBLU):
    """
    Creates a Shelly BLU H&T device class.
    """

    display_name = "Shelly BLU H&T"
    indigo_type_id = "shelly-blu-ht"
    button_count = 1

    @classmethod
    def plugin_props(cls) -> dict[str, Any]:
        props = super().plugin_props()
        props.update(SupportsOnState=False, SupportsSensorValue=True)
        return props

    @classmethod
    def validate_config_ui(cls, values_dict) -> dict[str, str]:
        errors = super().validate_config_ui(values_dict)

        try:
            valid = math.isfinite(
                float(values_dict.get("temp-offset", "").strip() or 0)
            )
        except ValueError:
            valid = False
        if not valid:
            errors["temp-offset"] = "Must be a number."

        return errors

    def update_state_image(self):
        self.device.updateStateImageOnServer(indigo.kStateImageSel.TemperatureSensor)

    def get_device_state_list(self):
        """
        Build the device state list for the device.
        """
        states = super().get_device_state_list()
        states.extend(
            [
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "temperature", "Temperature", "Temperature"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "humidity", "Humidity", "Humidity"
                ),
            ]
        )
        return states

    def get_state_updates(self, data: BLEData) -> list[dict[str, Any]]:
        """
        Build the state updates for a BTHome data packet.
        """
        state_updates = super().get_state_updates(data)

        if (temperature := data.sensors.get("temperature")) is not None:
            unit = self.device.pluginProps.get("temp-unit", "F")
            offset = self.get_number_prop("temp-offset") or 0

            # Convert the temperature reading to fahrenheit if desired
            if unit == "F":
                temperature = (9 / 5) * temperature + 32.0

            # Apply a temperature offset after converting units
            temperature += offset

            state_updates.append(
                {
                    "key": "temperature",
                    "value": temperature,
                    "uiValue": f"{temperature:.1f} °{unit}",
                    "decimalPlaces": 1,
                }
            )
            state_updates.append(
                {
                    "key": "sensorValue",
                    "value": temperature,
                    "uiValue": f"{temperature:.1f} °{unit}",
                    "decimalPlaces": 1,
                }
            )

        if (humidity := data.sensors.get("humidity")) is not None:
            state_updates.append(
                {"key": "humidity", "value": humidity, "uiValue": f"{humidity}%"}
            )

        return state_updates


class ShellyBLUHTZB(ShellyBLUHT):
    """
    Creates a Shelly BLU H&T ZB device class.

    It broadcasts the same BTHome data as the BLU H&T.
    """

    display_name = "Shelly BLU H&T ZB"
    indigo_type_id = "shelly-blu-ht-zb"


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
