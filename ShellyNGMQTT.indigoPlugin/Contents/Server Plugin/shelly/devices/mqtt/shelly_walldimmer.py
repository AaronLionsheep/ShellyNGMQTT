from ...components.functional.light import Light
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class _ShellyWallDimmerBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly WallDimmer.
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
            ComponentSpec(Light, name="Light", props=metering),
        ]


class ShellyPlusWallDimmer(_ShellyWallDimmerBase):
    """
    Creates a Shelly Plus WallDimmer device class.
    """

    display_name = "Shelly Plus WallDimmer"
    indigo_type_id = "shelly-plus-walldimmer"
    generation = 2
    models = ("SNDM-0013US",)
