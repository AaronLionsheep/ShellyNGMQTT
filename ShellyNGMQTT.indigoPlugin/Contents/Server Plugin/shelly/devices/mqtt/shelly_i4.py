from ...components.functional.input import Input
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _ShellyI4Base(ShellyMQTT):
    """
    Components shared by every generation of the Shelly I4.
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

        self.input_0 = self.register_component(Input, "Input 1", comp_id=0)
        self.input_1 = self.register_component(Input, "Input 2", comp_id=1)
        self.input_2 = self.register_component(Input, "Input 3", comp_id=2)
        self.input_3 = self.register_component(Input, "Input 4", comp_id=3)


class ShellyPlusI4(_ShellyI4Base):
    """
    Creates a Shelly Plus I4 device class.
    """

    display_name = "Shelly Plus I4"
    indigo_type_id = "shelly-plus-i-4"
    generation = 2
    models = ("SNSN-0024X", "SNSN-0D24X")
