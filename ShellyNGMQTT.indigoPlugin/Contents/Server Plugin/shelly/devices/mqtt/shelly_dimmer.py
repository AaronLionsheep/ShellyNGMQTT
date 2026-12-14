from ...components.functional.input import Input
from ...components.functional.light import Light
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class _ShellyDimmerBase(ShellyMQTT):
    """
    Components shared by Shelly dimmers: one light and two inputs.

    Shelly's Gen2+ dimmers (Plus 0-10V, Dimmer Gen3/Gen4, Dimmer US Gen4, and
    Dimmer 0/1-10V PM Gen3/Gen4) all use light:0, input:0, and input:1, so each
    model subclasses this one base. The WallDimmer (no inputs, WD_UI component) and
    the DALI D Dimmer (lights added at runtime) don't fit and have their own classes.
    """

    power_metering = False
    """Whether the light measures power and energy (ex: the 0/1-10V PM models)"""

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
            ComponentSpec(
                Light, name="Light", props=metering if cls.power_metering else None
            ),
            *(ComponentSpec(Input, name=f"Input {n + 1}", comp_id=n) for n in range(2)),
        ]


class ShellyPlus010VDimmer(_ShellyDimmerBase):
    """
    Creates a Shelly Plus 0-10V Dimmer device class.
    """

    display_name = "Shelly Plus 0-10V Dimmer"
    indigo_type_id = "shelly-plus-0-10v-dimmer"
    generation = 2
    models = ("SNDM-00100WW",)


class ShellyDimmerGen3(_ShellyDimmerBase):
    """
    Creates a Shelly Dimmer Gen3 device class.

    Only measures power when wired with a neutral.
    """

    display_name = "Shelly Dimmer Gen3"
    indigo_type_id = "shelly-dimmer-gen3"
    generation = 3
    models = ("S3DM-0A101WWL",)
    power_metering = True


class ShellyDimmer0110VPMGen3(_ShellyDimmerBase):
    """
    Creates a Shelly Dimmer 0/1-10V PM Gen3 device class.
    """

    display_name = "Shelly Dimmer 0/1-10V PM Gen3"
    indigo_type_id = "shelly-dimmer-0110v-pm-gen3"
    generation = 3
    models = ("S3DM-0010WW",)
    power_metering = True


class ShellyDimmerGen4(_ShellyDimmerBase):
    """
    Creates a Shelly Dimmer Gen4 device class.

    Only measures power when wired with a neutral.
    """

    display_name = "Shelly Dimmer Gen4"
    indigo_type_id = "shelly-dimmer-gen4"
    generation = 4
    models = ("S4DM-0A101WWL",)
    power_metering = True


class ShellyDimmerGen4US(_ShellyDimmerBase):
    """
    Creates a Shelly Dimmer Gen4 US device class.

    Only measures power when wired with a neutral.
    """

    display_name = "Shelly Dimmer Gen4 US"
    indigo_type_id = "shelly-dimmer-gen4-us"
    generation = 4
    models = ("S4DM-0A102US",)
    power_metering = True


class ShellyDimmer0110VPMGen4(_ShellyDimmerBase):
    """
    Creates a Shelly Dimmer 0/1-10V PM Gen4 device class.
    """

    display_name = "Shelly Dimmer 0/1-10V PM Gen4"
    indigo_type_id = "shelly-dimmer-0110v-pm-gen4"
    generation = 4
    models = ("S4DM-0010WW",)
    power_metering = True
