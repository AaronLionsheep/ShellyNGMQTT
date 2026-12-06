from ...components.functional.cover import Cover
from ...components.functional.input import Input
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _ShellyShutterBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly Shutter: one metered cover and two inputs.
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

        self.cover = self.register_component(
            Cover,
            "Cover",
            props={
                "SupportsPowerMeter": "true",
                "SupportsEnergyMeter": "true",
                "SupportsEnergyMeterCurPower": "true",
            },
        )
        self.input_0 = self.register_component(Input, "Input 1", comp_id=0)
        self.input_1 = self.register_component(Input, "Input 2", comp_id=1)


class ShellyShutterGen3(_ShellyShutterBase):
    """
    Creates a Shelly Shutter Gen3 device class.
    """

    display_name = "Shelly Shutter Gen3"
    indigo_type_id = "shelly-shutter-gen3"
    generation = 3
    models = ("S3SH-0A2P4EU",)
