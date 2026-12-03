from ...components.functional.switch import Switch
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _ShellyPlugBase(ShellyMQTT):
    """
    Components shared by every Shelly plug: a metered switch with no input.

    Plugs differ only in their model IDs and region, so every plug model and
    generation subclasses this one base.
    """

    # TODO: Support the plugs' LED/button settings component. The config (leds.mode,
    # leds.colors, leds.night_mode, controls.switch:0.in_mode) is identical on every
    # plug that has it, and it reports no status; only its name and availability differ:
    #   - PLUGS_UI: Plus Plug S, Plug S Gen3, Plug US Gen4
    #   - PLUGUK_UI: Plus Plug UK (same schema, different name)
    #   - None: Plus Plug US, Plus Plug IT
    # Plan: add a PlugsUI system component (like HT_UI) and a PlugUKUI subclass that
    # only changes component_type to "pluguk_ui", which also sets the RPC method names.
    # Add `ui_component = None` here, set it on each plug class below, and add it to
    # system_components when set. Include a ConfigurePlugsUI.xml template only in the
    # Devices.xml types that have one, with a single plugin.py write handler.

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

        self.switch = self.register_component(
            Switch,
            "Switch",
            props={
                "SupportsPowerMeter": "true",
                "SupportsEnergyMeter": "true",
                "SupportsEnergyMeterCurPower": "true",
            },
        )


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


class ShellyPlusPlugUK(_ShellyPlugBase):
    """
    Creates a Shelly Plus Plug UK device class.
    """

    display_name = "Shelly Plus Plug UK"
    indigo_type_id = "shelly-plus-plug-uk"
    generation = 2
    models = ("SNPL-00112UK",)
