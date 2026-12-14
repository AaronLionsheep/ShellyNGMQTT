from ...components.functional.input import Input
from ...components.functional.switch import Switch
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.ethernet import Ethernet
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class ShellyPro4PM(ShellyMQTT):
    """
    Creates a Shelly Pro 4 PM device class.
    """

    display_name = "Shelly Pro 4 PM"
    indigo_type_id = "shelly-pro-4-pm"
    generation = 2
    models = ("SPSW-004PE16EU", "SPSW-104PE16EU")

    @classmethod
    def component_specs(cls, props):
        metering = {
            "SupportsPowerMeter": "true",
            "SupportsEnergyMeter": "true",
            "SupportsEnergyMeterCurPower": "true",
        }
        return [
            ComponentSpec(System),
            ComponentSpec(WiFi),
            ComponentSpec(Ethernet),
            ComponentSpec(BLE),
            ComponentSpec(MQTT),
            ComponentSpec(Script),
            *(
                ComponentSpec(Switch, name=f"Switch {n + 1}", comp_id=n, props=metering)
                for n in range(4)
            ),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(4)),
        ]
