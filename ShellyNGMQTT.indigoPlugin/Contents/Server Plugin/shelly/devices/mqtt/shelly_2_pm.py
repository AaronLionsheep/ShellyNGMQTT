from ...components.functional.cover import Cover
from ...components.functional.input import Input
from ...components.functional.switch import Switch
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class _Shelly2PMBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly 2 PM.
    Supports profile=switch (default: two relay channels) and profile=cover (roller/shutter).
    """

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


class ShellyPlus2PM(_Shelly2PMBase):
    """
    Creates a Shelly Plus 2 PM device class.
    """

    display_name = "Shelly Plus 2 PM"
    indigo_type_id = "shelly-plus-2-pm"
    generation = 2
    models = ("SNSW-002P16EU", "SNSW-002P15UL")


class Shelly2PMGen3(_Shelly2PMBase):
    """
    Creates a Shelly 2PM Gen3 device class.
    """

    display_name = "Shelly 2PM Gen3"
    indigo_type_id = "shelly-2pm-gen3"
    generation = 3
    models = ("S3SW-002P16EU",)


class Shelly2PMGen4(_Shelly2PMBase):
    """
    Creates a Shelly 2PM Gen4 device class.
    """

    display_name = "Shelly 2PM Gen4"
    indigo_type_id = "shelly-2pm-gen4"
    generation = 4
    models = ("S4SW-002P16EU",)
