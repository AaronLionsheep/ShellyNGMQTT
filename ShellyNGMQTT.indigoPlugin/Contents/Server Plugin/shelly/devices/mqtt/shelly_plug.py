from ...components.computed.status_led import StatusLED
from ...components.functional.illuminance import Illuminance
from ...components.functional.switch import Switch
from ...components.spec import ComponentSpec
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.plugs_ui import PlugsUI, PlugUKUI
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class _ShellyPlugBase(ShellyMQTT):
    """
    Components shared by every Shelly plug: a metered switch with no input.

    Plugs differ only in their model IDs and region, so every plug model and
    generation subclasses this one base.
    """

    ui_component = None
    """The component with the plug's LED and button settings, or None when it has none"""

    @classmethod
    def restart_props(cls) -> list[str]:
        """The Status LED device is created or left out when the plug starts"""
        return [*super().restart_props(), PlugsUI.led_prop]

    @classmethod
    def component_specs(cls, props):
        specs = [
            ComponentSpec(System),
            ComponentSpec(WiFi),
            ComponentSpec(BLE),
            ComponentSpec(MQTT),
            ComponentSpec(Script),
        ]
        ui = cls.ui_component
        if ui:
            specs.append(ComponentSpec(ui))
            # The LED color device is optional, and set in the settings dialog
            if ui.supports_led_device and props.get(ui.led_prop, False):
                specs.append(ComponentSpec(StatusLED, name=StatusLED.model_name))
        specs.append(
            ComponentSpec(
                Switch,
                name="Switch",
                props={
                    "SupportsPowerMeter": "true",
                    "SupportsEnergyMeter": "true",
                    "SupportsEnergyMeterCurPower": "true",
                },
            )
        )
        return specs


class ShellyPlusPlug(_ShellyPlugBase):
    """
    Creates a Shelly Plus Plug device class.
    """

    display_name = "Shelly Plus Plug"
    indigo_type_id = "shelly-plus-plug"
    generation = 2
    models = ("SNPL-00116US", "SNPL-00110IT")


class ShellyPlusPlugS(_ShellyPlugBase):
    """
    Creates a Shelly Plus Plug S device class.
    """

    display_name = "Shelly Plus Plug S"
    indigo_type_id = "shelly-plus-plug-s"
    generation = 2
    models = ("SNPL-00112EU", "SNPL-10112EU")
    ui_component = PlugsUI


class ShellyPlusPlugUK(_ShellyPlugBase):
    """
    Creates a Shelly Plus Plug UK device class.
    """

    display_name = "Shelly Plus Plug UK"
    indigo_type_id = "shelly-plus-plug-uk"
    generation = 2
    models = ("SNPL-00112UK",)
    ui_component = PlugUKUI


class ShellyPlugSGen3(_ShellyPlugBase):
    """
    Creates a Shelly Plug S Gen3 device class.
    """

    display_name = "Shelly Plug S Gen3"
    indigo_type_id = "shelly-plug-s-gen3"
    generation = 3
    models = ("S3PL-00112EU",)
    ui_component = PlugsUI


class ShellyPlugMGen3(_ShellyPlugBase):
    """
    Creates a Shelly Plug M Gen3 device class.
    """

    display_name = "Shelly Plug M Gen3"
    indigo_type_id = "shelly-plug-m-gen3"
    generation = 3
    models = ("S3PL-30110EU",)
    ui_component = PlugsUI


class ShellyOutdoorPlugSGen3(_ShellyPlugBase):
    """
    Creates a Shelly Outdoor Plug S Gen3 device class.
    """

    display_name = "Shelly Outdoor Plug S Gen3"
    indigo_type_id = "shelly-outdoor-plug-s-gen3"
    generation = 3
    models = ("S3PL-20112EU",)
    ui_component = PlugsUI


class ShellyPlugCNGen3(_ShellyPlugBase):
    """
    Creates a Shelly Plug CN Gen3 device class.
    """

    display_name = "Shelly Plug CN Gen3"
    indigo_type_id = "shelly-plug-cn-gen3"
    generation = 3
    models = ("S3PL-00110CN",)


class ShellyPlugUSGen4(_ShellyPlugBase):
    """
    Creates a Shelly Plug US Gen4 device class.
    """

    display_name = "Shelly Plug US Gen4"
    indigo_type_id = "shelly-plug-us-gen4"
    generation = 4
    models = ("S4PL-00116US",)
    ui_component = PlugsUI

    @classmethod
    def component_specs(cls, props):
        return [
            *super().component_specs(props),
            ComponentSpec(Illuminance, name="Illuminance"),
        ]
