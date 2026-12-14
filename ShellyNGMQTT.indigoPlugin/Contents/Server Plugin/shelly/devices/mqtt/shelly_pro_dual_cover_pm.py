from ...components.functional.cover import Cover
from ...components.functional.input import Input
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.ethernet import Ethernet
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class ShellyProDualCoverPM(ShellyMQTT):
    """
    Creates a Shelly Pro Dual Cover PM device class.
    """

    display_name = "Shelly Pro Dual Cover PM"
    indigo_type_id = "shelly-pro-dual-cover-pm"
    generation = 2
    models = ("SPSH-002PE16EU",)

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
                ComponentSpec(Cover, name=f"Cover {n + 1}", comp_id=n, props=metering)
                for n in range(2)
            ),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(4)),
        ]
