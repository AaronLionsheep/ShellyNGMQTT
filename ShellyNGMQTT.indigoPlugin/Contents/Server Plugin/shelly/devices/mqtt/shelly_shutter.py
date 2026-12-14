from ...components.functional.cover import Cover
from ...components.functional.input import Input
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class _ShellyShutterBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly Shutter: one metered cover and two inputs.
    """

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
            ComponentSpec(BLE),
            ComponentSpec(MQTT),
            ComponentSpec(Script),
            ComponentSpec(Cover, name="Cover", props=metering),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(2)),
        ]


class ShellyShutterGen3(_ShellyShutterBase):
    """
    Creates a Shelly Shutter Gen3 device class.
    """

    display_name = "Shelly Shutter Gen3"
    indigo_type_id = "shelly-shutter-gen3"
    generation = 3
    models = ("S3SH-0A2P4EU",)
