from ...components.functional.input import Input
from ...components.functional.light import Light
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.ethernet import Ethernet
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class ShellyProDimmer0110VPM(ShellyMQTT):
    """
    Creates a Shelly Pro Dimmer 0/1-10V PM device class.
    """

    display_name = "Shelly Pro Dimmer 0/1-10V PM"
    indigo_type_id = "shelly-pro-dimmer-0110v-pm"
    generation = 2
    models = ("SPCC-001PE10EU",)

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
            ComponentSpec(Light, name="Light", props=metering),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(2)),
        ]
