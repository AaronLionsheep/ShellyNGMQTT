from ...components.functional.cover import Cover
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


class ShellyPro2PM(ShellyMQTT):
    """
    Creates a Shelly Pro 2 PM device class.
    """

    display_name = "Shelly Pro 2 PM"
    indigo_type_id = "shelly-pro-2-pm"
    generation = 2
    models = ("SPSW-002PE16EU", "SPSW-202PE16EU")
    supports_cover_profile = True

    @classmethod
    def component_specs(cls, props):
        metering = {
            "SupportsPowerMeter": "true",
            "SupportsEnergyMeter": "true",
            "SupportsEnergyMeterCurPower": "true",
        }
        specs = [
            ComponentSpec(System),
            ComponentSpec(WiFi),
            ComponentSpec(Ethernet),
            ComponentSpec(BLE),
            ComponentSpec(MQTT),
            ComponentSpec(Script),
        ]
        profile = props.get("profile", "switch")
        if profile == "cover":
            specs.append(ComponentSpec(Cover, name="Cover", props=metering))
        elif profile == "switch":
            specs += [
                ComponentSpec(Switch, name=f"Switch {n + 1}", comp_id=n, props=metering)
                for n in range(2)
            ]
        else:
            raise ValueError(f"Unknown profile: {profile}")
        specs += [
            ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(2)
        ]
        return specs
