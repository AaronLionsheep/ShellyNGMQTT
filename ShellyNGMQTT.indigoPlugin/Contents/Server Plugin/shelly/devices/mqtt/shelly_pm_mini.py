from ...components.functional.pm1 import PM1
from ...components.system.ble import BLE
from ...components.system.mqtt import MQTT
from ...components.system.plugs_ui import PlugPMUI
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class _ShellyPMMiniBase(ShellyMQTT):
    """
    Components shared by every generation of the Shelly PM Mini.

    The PM Mini is a metering-only device: it measures the circuit it is
    attached to and has no relay, so it registers a PM1 component rather than
    a Switch.
    """

    ui_component = None
    """The component with the LED settings, or None when the model has none"""

    def __init__(self, device_id):
        super().__init__(device_id)

        self.system_components = {
            "system": System(self),
            "wifi": WiFi(self),
            "ble": BLE(self),
            "mqtt": MQTT(self),
            "script": Script(self),
        }
        if self.ui_component:
            self.system_components["ui"] = self.ui_component(self)
        self.blu_relay = BluRelayScript(self.system_components["script"])
        self.blu_relay.sync()

        self.pm1 = self.register_component(PM1, "Power Meter")


class ShellyPlusPMMini(_ShellyPMMiniBase):
    """
    Creates a Shelly Plus PM Mini device class.
    """

    display_name = "Shelly Plus PM Mini"
    indigo_type_id = "shelly-plus-pm-mini"
    generation = 2
    models = ("SNPM-001PCEU16",)


class ShellyPMMiniGen3(_ShellyPMMiniBase):
    """
    Creates a Shelly PM Mini Gen3 device class.
    """

    display_name = "Shelly PM Mini Gen3"
    indigo_type_id = "shelly-pm-mini-gen3"
    generation = 3
    models = ("S3PM-001PCEU16",)


class ShellyPlugPMGen3(_ShellyPMMiniBase):
    """
    Creates a Shelly Plug PM Gen3 device class.
    """

    display_name = "Shelly Plug PM Gen3"
    indigo_type_id = "shelly-plug-pm-gen3"
    generation = 3
    models = ("S3PL-30116EU",)
    ui_component = PlugPMUI
