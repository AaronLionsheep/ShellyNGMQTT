from ...components.functional.input import Input
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class _ShellyI4Base(ShellyMQTT):
    """
    Components shared by every generation of the Shelly I4.
    """

    @classmethod
    def component_specs(cls, props):
        return [
            ComponentSpec(System),
            ComponentSpec(WiFi),
            ComponentSpec(BLE),
            ComponentSpec(MQTT),
            ComponentSpec(Script),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(4)),
        ]


class ShellyPlusI4(_ShellyI4Base):
    """
    Creates a Shelly Plus I4 device class.
    """

    display_name = "Shelly Plus I4"
    indigo_type_id = "shelly-plus-i-4"
    generation = 2
    models = ("SNSN-0024X", "SNSN-0D24X")


class ShellyI4Gen3(_ShellyI4Base):
    """
    Creates a Shelly I4 Gen3 device class.
    """

    display_name = "Shelly I4 Gen3"
    indigo_type_id = "shelly-i4-gen3"
    generation = 3
    models = ("S3SN-0024X",)


class ShellyI4Gen4(_ShellyI4Base):
    """
    Creates a Shelly I4 Gen4 device class.
    """

    display_name = "Shelly I4 Gen4"
    indigo_type_id = "shelly-i4-gen4"
    generation = 4
    models = ("S4SN-0A24X",)
