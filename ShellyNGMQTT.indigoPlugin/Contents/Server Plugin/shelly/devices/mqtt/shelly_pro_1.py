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


class _ShellyPro1Base(ShellyMQTT):
    """
    Components shared by the Shelly Pro 1 and Pro 1 PM: one switch and two inputs.
    """

    power_metering = False
    """Whether the switch measures power and energy (the PM models)"""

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
            ComponentSpec(
                Switch, name="Switch", props=metering if cls.power_metering else None
            ),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(2)),
        ]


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
