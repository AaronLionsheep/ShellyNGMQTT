from ...components.functional.input import Input
from ...components.functional.switch import Switch
from ...components.system.ble import BLE
from ...components.system.ethernet import Ethernet
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _ShellyPro1Base(ShellyMQTT):
    """
    Components shared by the Shelly Pro 1 and Pro 1 PM: one switch and two inputs.
    """

    power_metering = False
    """Whether the switch measures power and energy (the PM models)"""

    def __init__(self, device_id):
        super().__init__(device_id)

        self.system_components = {
            "system": System(self),
            "wifi": WiFi(self),
            "ethernet": Ethernet(self),
            "ble": BLE(self),
            "mqtt": MQTT(self),
            "script": Script(self),
        }
        self.blu_relay = BluRelayScript(self.system_components["script"])
        self.blu_relay.sync()

        metering_props = {
            "SupportsPowerMeter": "true",
            "SupportsEnergyMeter": "true",
            "SupportsEnergyMeterCurPower": "true",
        }
        self.switch = self.register_component(
            Switch, "Switch", props=metering_props if self.power_metering else None
        )
        self.input_0 = self.register_component(Input, "Input 1", comp_id=0)
        self.input_1 = self.register_component(Input, "Input 2", comp_id=1)


class ShellyPro1(_ShellyPro1Base):
    """
    Creates a Shelly Pro 1 device class.
    """

    display_name = "Shelly Pro 1"
    indigo_type_id = "shelly-pro-1"
    generation = 2
    models = ("SPSW-001XE16EU", "SPSW-201XE16EU")


class ShellyPro1PM(_ShellyPro1Base):
    """
    Creates a Shelly Pro 1 PM device class.
    """

    display_name = "Shelly Pro 1 PM"
    indigo_type_id = "shelly-pro-1-pm"
    generation = 2
    models = ("SPSW-001PE16EU", "SPSW-201PE16EU")
    power_metering = True
