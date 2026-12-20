from ...components.functional.input import Input
from ...components.functional.switch import Switch
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class _Shelly2LBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly 2L: two switches and two inputs.
    """

    @classmethod
    def component_specs(cls, props):
        return [
            ComponentSpec(System),
            ComponentSpec(WiFi),
            ComponentSpec(BLE),
            ComponentSpec(MQTT),
            ComponentSpec(Script),
            *(
                ComponentSpec(Switch, name=f"Switch {n + 1}", comp_id=n)
                for n in range(2)
            ),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(2)),
        ]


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
