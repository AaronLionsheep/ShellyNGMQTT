from ...components.functional.input import Input
from ...components.functional.switch import Switch
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class _Shelly1LBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly 1L: one switch and two inputs.
    """

    @classmethod
    def component_specs(cls, props):
        return [
            ComponentSpec(System),
            ComponentSpec(WiFi),
            ComponentSpec(BLE),
            ComponentSpec(MQTT),
            ComponentSpec(Script),
            ComponentSpec(Switch, name="Switch"),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(2)),
        ]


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
