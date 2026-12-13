from ...components.computed.status_led import StatusLED
from ...components.functional.illuminance import Illuminance
from ...components.functional.switch import Switch
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.plugs_ui import PlugsUI, PlugUKUI
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _ShellyPlugBase(ShellyMQTT):
    """
    Components shared by every Shelly plug: a metered switch with no input.

    Plugs differ only in their model IDs and region, so every plug model and
    generation subclasses this one base.
    """

    ui_component = None
    """The component with the plug's LED and button settings, or None when it has none"""

    @classmethod
    def restart_props(cls) -> list[str]:
        """The Status LED device is created or left out when the plug starts"""
        return [*super().restart_props(), PlugsUI.led_prop]

    def __init__(self, device_id):
        super().__init__(device_id)

        self.system_components = {
            "system": System(self),
            "wifi": WiFi(self),
            "ble": BLE(self),
            "mqtt": MQTT(self),
            "script": Script(self),
        }
        if self.ui_component:
            self.system_components["ui"] = self.ui_component(self)
        self.blu_relay = BluRelayScript(self.system_components["script"])
        self.blu_relay.sync()

        # The LED color device is optional, and set in the settings dialog
        ui = self.system_components.get("ui")
        if (
            ui
            and ui.supports_led_device
            and self.device.pluginProps.get(ui.led_prop, False)
        ):
            self.register_component(StatusLED, StatusLED.model_name)

        self.switch = self.register_component(
            Switch,
            "Switch",
            props={
                "SupportsPowerMeter": "true",
                "SupportsEnergyMeter": "true",
                "SupportsEnergyMeterCurPower": "true",
            },
        )


class ShellyPlusPlug(_ShellyPlugBase):
    """
    Creates a Shelly Plus Plug device class.
    """

    display_name = "Shelly Plus Plug"
    indigo_type_id = "shelly-plus-plug"
    generation = 2
    models = ("SNPL-00116US", "SNPL-00110IT")


class ShellyPlusPlugS(_ShellyPlugBase):
    """
    Creates a Shelly Plus Plug S device class.
    """

    display_name = "Shelly Plus Plug S"
    indigo_type_id = "shelly-plus-plug-s"
    generation = 2
    models = ("SNPL-00112EU", "SNPL-10112EU")
    ui_component = PlugsUI


class ShellyPlusPlugUK(_ShellyPlugBase):
    """
    Creates a Shelly Plus Plug UK device class.
    """

    display_name = "Shelly Plus Plug UK"
    indigo_type_id = "shelly-plus-plug-uk"
    generation = 2
    models = ("SNPL-00112UK",)
    ui_component = PlugUKUI


class ShellyPlugSGen3(_ShellyPlugBase):
    """
    Creates a Shelly Plug S Gen3 device class.
    """

    display_name = "Shelly Plug S Gen3"
    indigo_type_id = "shelly-plug-s-gen3"
    generation = 3
    models = ("S3PL-00112EU",)
    ui_component = PlugsUI


class ShellyPlugMGen3(_ShellyPlugBase):
    """
    Creates a Shelly Plug M Gen3 device class.
    """

    display_name = "Shelly Plug M Gen3"
    indigo_type_id = "shelly-plug-m-gen3"
    generation = 3
    models = ("S3PL-30110EU",)
    ui_component = PlugsUI


class ShellyOutdoorPlugSGen3(_ShellyPlugBase):
    """
    Creates a Shelly Outdoor Plug S Gen3 device class.
    """

    display_name = "Shelly Outdoor Plug S Gen3"
    indigo_type_id = "shelly-outdoor-plug-s-gen3"
    generation = 3
    models = ("S3PL-20112EU",)
    ui_component = PlugsUI


class ShellyPlugCNGen3(_ShellyPlugBase):
    """
    Creates a Shelly Plug CN Gen3 device class.
    """

    display_name = "Shelly Plug CN Gen3"
    indigo_type_id = "shelly-plug-cn-gen3"
    generation = 3
    models = ("S3PL-00110CN",)


class ShellyPlugUSGen4(_ShellyPlugBase):
    """
    Creates a Shelly Plug US Gen4 device class.
    """

    display_name = "Shelly Plug US Gen4"
    indigo_type_id = "shelly-plug-us-gen4"
    generation = 4
    models = ("S4PL-00116US",)
    ui_component = PlugsUI

    def __init__(self, device_id):
        super().__init__(device_id)

        self.illuminance = self.register_component(Illuminance, "Illuminance")
