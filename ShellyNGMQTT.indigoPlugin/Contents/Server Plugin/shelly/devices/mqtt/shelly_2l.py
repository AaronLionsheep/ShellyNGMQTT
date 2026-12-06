from ...components.functional.input import Input
from ...components.functional.switch import Switch
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _Shelly2LBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly 2L: two switches and two inputs.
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

        self.switch_0 = self.register_component(Switch, "Switch 1", comp_id=0)
        self.switch_1 = self.register_component(Switch, "Switch 2", comp_id=1)
        self.input_0 = self.register_component(Input, "Input 1", comp_id=0)
        self.input_1 = self.register_component(Input, "Input 2", comp_id=1)


class Shelly2LGen3(_Shelly2LBase):
    """
    Creates a Shelly 2L Gen3 device class.
    """

    display_name = "Shelly 2L Gen3"
    indigo_type_id = "shelly-2l-gen3"
    generation = 3
    models = ("S3SW-0A2X4EUL",)


class Shelly2LGen4(_Shelly2LBase):
    """
    Creates a Shelly 2L Gen4 device class.
    """

    display_name = "Shelly 2L Gen4"
    indigo_type_id = "shelly-2l-gen4"
    generation = 4
    models = ("S4SW-0A2X4EUL",)
