from ...components.functional.cover import Cover
from ...components.functional.input import Input
from ...components.functional.switch import Switch
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _Shelly2PMBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly 2 PM.
    Supports profile=switch (default: two relay channels) and profile=cover (roller/shutter).
    """

    supports_cover_profile = True

    def __init__(self, device_id):
        super().__init__(device_id)

        self.system_components = {
            "system": System(self),
            "wifi": WiFi(self),
            "ble": BLE(self),
            "mqtt": MQTT(self),
            "script": Script(self),
        }
        self.blu_relay = BluRelayScript(self.system_components["script"])
        self.blu_relay.sync()

        profile = self.device.pluginProps.get("profile", "switch")

        if profile == "cover":
            self.cover_0 = self.register_component(
                Cover,
                "Cover",
                comp_id=0,
                props={
                    "SupportsPowerMeter": "true",
                    "SupportsEnergyMeter": "true",
                    "SupportsEnergyMeterCurPower": "true",
                },
            )
            self.input_0 = self.register_component(Input, "Input 1", comp_id=0)
            self.input_1 = self.register_component(Input, "Input 2", comp_id=1)
        elif profile == "switch":
            self.switch_0 = self.register_component(
                Switch,
                "Switch 1",
                comp_id=0,
                props={
                    "SupportsPowerMeter": "true",
                    "SupportsEnergyMeter": "true",
                    "SupportsEnergyMeterCurPower": "true",
                },
            )
            self.switch_1 = self.register_component(
                Switch,
                "Switch 2",
                comp_id=1,
                props={
                    "SupportsPowerMeter": "true",
                    "SupportsEnergyMeter": "true",
                    "SupportsEnergyMeterCurPower": "true",
                },
            )
            self.input_0 = self.register_component(Input, "Input 1", comp_id=0)
            self.input_1 = self.register_component(Input, "Input 2", comp_id=1)
        else:
            raise ValueError(f"Unknown profile: {profile}")


class ShellyPlus2PM(_Shelly2PMBase):
    """
    Creates a Shelly Plus 2 PM device class.
    """

    display_name = "Shelly Plus 2 PM"
    indigo_type_id = "shelly-plus-2-pm"
    generation = 2
    models = ("SNSW-002P16EU", "SNSW-002P15UL")


class Shelly2PMGen3(_Shelly2PMBase):
    """
    Creates a Shelly 2PM Gen3 device class.
    """

    display_name = "Shelly 2PM Gen3"
    indigo_type_id = "shelly-2pm-gen3"
    generation = 3
    models = ("S3SW-002P16EU",)


class Shelly2PMGen4(_Shelly2PMBase):
    """
    Creates a Shelly 2PM Gen4 device class.
    """

    display_name = "Shelly 2PM Gen4"
    indigo_type_id = "shelly-2pm-gen4"
    generation = 4
    models = ("S4SW-002P16EU",)
