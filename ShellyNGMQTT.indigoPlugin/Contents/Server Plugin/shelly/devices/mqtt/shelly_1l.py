from ...components.functional.input import Input
from ...components.functional.switch import Switch
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _Shelly1LBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly 1L: one switch and two inputs.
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

        self.switch = self.register_component(Switch, "Switch")
        self.input_0 = self.register_component(Input, "Input 1", comp_id=0)
        self.input_1 = self.register_component(Input, "Input 2", comp_id=1)


class Shelly1LGen3(_Shelly1LBase):
    """
    Creates a Shelly 1L Gen3 device class.
    """

    display_name = "Shelly 1L Gen3"
    indigo_type_id = "shelly-1l-gen3"
    generation = 3
    models = ("S3SW-0A1X1EUL",)


class Shelly1LGen4(_Shelly1LBase):
    """
    Creates a Shelly 1L Gen4 device class.
    """

    display_name = "Shelly 1L Gen4"
    indigo_type_id = "shelly-1l-gen4"
    generation = 4
    models = ("S4SW-0A1X1EUL",)
