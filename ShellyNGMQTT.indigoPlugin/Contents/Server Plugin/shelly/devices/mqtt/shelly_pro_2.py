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


class ShellyPro2(ShellyMQTT):
    """
    Creates a Shelly Pro 2 device class.
    """

    display_name = "Shelly Pro 2"
    indigo_type_id = "shelly-pro-2"
    generation = 2
    models = ("SPSW-002XE16EU", "SPSW-202XE16EU")

    @classmethod
    def component_specs(cls, props):
        return [
            ComponentSpec(System),
            ComponentSpec(WiFi),
            ComponentSpec(Ethernet),
            ComponentSpec(BLE),
            ComponentSpec(MQTT),
            ComponentSpec(Script),
            *(
                ComponentSpec(Switch, name=f"Switch {n + 1}", comp_id=n)
                for n in range(2)
            ),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(2)),
        ]
