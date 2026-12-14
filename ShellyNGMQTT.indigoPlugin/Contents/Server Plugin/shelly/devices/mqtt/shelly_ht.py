import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ...components.functional.humidity import Humidity
from ...components.functional.temperature import Temperature
from ...components.system.ble import BLE
from ...components.system.device_power import DevicePower
from ...components.system.ht_ui import HT_UI
from ...components.system.mqtt import MQTT
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class _ShellyHTBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly H&T.
    """

    @classmethod
    def plugin_props(cls) -> dict:
        props = super().plugin_props()
        props.update(SupportsStatusRequest=False, SupportsBatteryLevel=True)
        return props

    def __init__(self, device_id):
        super().__init__(device_id)

        self.system_components = {
            "system": System(self),
            "wifi": WiFi(self),
            "ble": BLE(self),
            "mqtt": MQTT(self),
            "devicepower": DevicePower(self),
            "ht-ui": HT_UI(self),
        }

        # The H&T sleeps between readings, so status requests would never be answered
        sleeping_props = {"SupportsStatusRequest": False}
        self.temperature = self.register_component(
            Temperature, "Temperature", comp_id=0, props=sleeping_props
        )
        self.humidity = self.register_component(
            Humidity, "Humidity", comp_id=0, props=sleeping_props
        )

    def get_device_state_list(self):
        """
        Build the device state list for the device.

        Possible state helpers are:
        - getDeviceStateDictForNumberType
        - getDeviceStateDictForRealType
        - getDeviceStateDictForStringType
        - getDeviceStateDictForBoolOnOffType
        - getDeviceStateDictForBoolYesNoType
        - getDeviceStateDictForBoolOneZeroType
        - getDeviceStateDictForBoolTrueFalseType

        :return: The device state list.
        """
        states = super().get_device_state_list()
        states.extend(
            [
                indigo.activePlugin.getDeviceStateDictForRealType(
                    "battery-voltage", "Battery Voltage (V)", "Battery Voltage (V)"
                ),
                indigo.activePlugin.getDeviceStateDictForBoolYesNoType(
                    "external-power", "External Power", "External Power"
                ),
            ]
        )
        return states

    def get_device_display_state_id(self):
        """
        Determine which device state should be shown in the device list.

        :return: The state name.
        """
        return "batteryLevel"

    def update_state_image(self):
        """
        Update the state image for the device based on current properties.

        The main Indigo device will display battery information, so battery icon
        enumerations should be chosen.

        :return: None
        """
        # A new device has no external-power state until the plugin builds its states
        if self.device.states.get("external-power", False):
            self.device.updateStateImageOnServer(indigo.kStateImageSel.BatteryChargerOn)
        else:
            battery_level = self.device.batteryLevel or 0
            if battery_level > 75:
                self.device.updateStateImageOnServer(
                    indigo.kStateImageSel.BatteryLevelHigh
                )
            elif battery_level > 50:
                self.device.updateStateImageOnServer(
                    indigo.kStateImageSel.BatteryLevel75
                )
            elif battery_level > 25:
                self.device.updateStateImageOnServer(
                    indigo.kStateImageSel.BatteryLevel50
                )
            elif battery_level > 10:
                self.device.updateStateImageOnServer(
                    indigo.kStateImageSel.BatteryLevel25
                )
            else:
                self.device.updateStateImageOnServer(
                    indigo.kStateImageSel.BatteryLevelLow
                )


class ShellyPlusHT(_ShellyHTBase):
    """
    Creates a Shelly Plus H&T device class.
    """

    display_name = "Shelly Plus H&T"
    indigo_type_id = "shelly-plus-ht"
    generation = 2
    models = ("SNSN-0013A",)


class ShellyHTGen3(_ShellyHTBase):
    """
    Creates a Shelly H&T Gen3 device class.
    """

    display_name = "Shelly H&T Gen3"
    indigo_type_id = "shelly-ht-gen3"
    generation = 3
    models = ("S3SN-0U12A",)
