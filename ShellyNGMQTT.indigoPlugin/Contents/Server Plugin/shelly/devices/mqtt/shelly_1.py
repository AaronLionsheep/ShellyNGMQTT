from ...components.functional.input import Input
from ...components.functional.switch import Switch
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _Shelly1Base(ShellyMQTT):
    """
    Components shared by every generation of the Shelly 1 and 1 PM: one switch and one input.
    """

    power_metering = False
    """Whether the switch measures power and energy (the PM models)"""

    def __init__(self, device_id):
        super().__init__(device_id)

        self.system_components = {
            "system": System(self),
            "wifi": WiFi(self),
            "ble": BLE(self),
            "mqtt": MQTT(self),
            "script": Script(self),
        }
        self.blu_relay = BluRelayScript(self.system_components["script"])
        self.blu_relay.sync()

        metering_props = {
            "SupportsPowerMeter": "true",
            "SupportsEnergyMeter": "true",
            "SupportsEnergyMeterCurPower": "true",
        }
        self.switch = self.register_component(
            Switch, "Switch", props=metering_props if self.power_metering else None
        )
        self.input = self.register_component(Input, "Input")


class ShellyPlus1(_Shelly1Base):
    """
    Creates a Shelly Plus 1 device class.
    """

    display_name = "Shelly Plus 1"
    indigo_type_id = "shelly-plus-1"
    generation = 2
    models = ("SNSW-001X16EU", "SNSW-001X15UL", "SNSW-001X8EU")


class ShellyPlus1PM(_Shelly1Base):
    """
    Creates a Shelly Plus 1 PM device class.
    """

    display_name = "Shelly Plus 1 PM"
    indigo_type_id = "shelly-plus-1-pm"
    generation = 2
    models = ("SNSW-001P16EU", "SNSW-001P15UL", "SNSW-001P8EU")
    power_metering = True


class Shelly1Gen3(_Shelly1Base):
    """
    Creates a Shelly 1 Gen3 device class.
    """

    display_name = "Shelly 1 Gen3"
    indigo_type_id = "shelly-1-gen3"
    generation = 3
    models = ("S3SW-001X16EU",)


class Shelly1Gen4(_Shelly1Base):
    """
    Creates a Shelly 1 Gen4 device class.
    """

    display_name = "Shelly 1 Gen4"
    indigo_type_id = "shelly-1-gen4"
    generation = 4
    models = ("S4SW-001X16EU",)


class Shelly1MiniGen3(_Shelly1Base):
    """
    Creates a Shelly 1 Mini Gen3 device class.
    """

    display_name = "Shelly 1 Mini Gen3"
    indigo_type_id = "shelly-1-mini-gen3"
    generation = 3
    models = ("S3SW-001X8EU",)


class Shelly1PMGen3(_Shelly1Base):
    """
    Creates a Shelly 1PM Gen3 device class.
    """

    display_name = "Shelly 1PM Gen3"
    indigo_type_id = "shelly-1pm-gen3"
    generation = 3
    models = ("S3SW-001P16EU",)
    power_metering = True


class Shelly1PMMiniGen3(_Shelly1Base):
    """
    Creates a Shelly 1PM Mini Gen3 device class.
    """

    display_name = "Shelly 1PM Mini Gen3"
    indigo_type_id = "shelly-1pm-mini-gen3"
    generation = 3
    models = ("S3SW-001P8EU",)
    power_metering = True


class Shelly1MiniGen4(_Shelly1Base):
    """
    Creates a Shelly 1 Mini Gen4 device class.
    """

    display_name = "Shelly 1 Mini Gen4"
    indigo_type_id = "shelly-1-mini-gen4"
    generation = 4
    models = ("S4SW-001X8EU",)


class Shelly1PMGen4(_Shelly1Base):
    """
    Creates a Shelly 1PM Gen4 device class.
    """

    display_name = "Shelly 1PM Gen4"
    indigo_type_id = "shelly-1pm-gen4"
    generation = 4
    models = ("S4SW-001P16EU",)
    power_metering = True


class Shelly1PMMiniGen4(_Shelly1Base):
    """
    Creates a Shelly 1PM Mini Gen4 device class.
    """

    display_name = "Shelly 1PM Mini Gen4"
    indigo_type_id = "shelly-1pm-mini-gen4"
    generation = 4
    models = ("S4SW-001P8EU",)
    power_metering = True
