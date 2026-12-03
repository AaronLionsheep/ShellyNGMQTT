from ...components.functional.light import Light
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _ShellyWallDimmerBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly WallDimmer.
    """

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

        self.light = self.register_component(
            Light,
            "Light",
            props={
                "SupportsPowerMeter": "true",
                "SupportsEnergyMeter": "true",
                "SupportsEnergyMeterCurPower": "true",
            },
        )


class ShellyPlusWallDimmer(_ShellyWallDimmerBase):
    """
    Creates a Shelly Plus WallDimmer device class.
    """

    display_name = "Shelly Plus WallDimmer"
    indigo_type_id = "shelly-plus-walldimmer"
    generation = 2
    models = ("SNDM-0013US",)
