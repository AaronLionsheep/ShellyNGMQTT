from ...components.functional.cover import Cover
from ...components.functional.input import Input
from ...components.system.ble import BLE
from ...components.system.ethernet import Ethernet
from ...components.system.mqtt import MQTT
from ...components.system.script import Script
from ...components.system.system import System
from ...components.system.wifi import WiFi
from ...scripts.blu_relay import BluRelayScript
from .base import ShellyMQTT


class ShellyProDualCoverPM(ShellyMQTT):
    """
    Creates a Shelly Pro Dual Cover PM device class.
    """

    display_name = "Shelly Pro Dual Cover PM"
    indigo_type_id = "shelly-pro-dual-cover-pm"
    generation = 2
    models = ("SPSH-002PE16EU",)

    def __init__(self, device_id):
        super().__init__(device_id)

        self.system_components = {
            "system": System(self),
            "wifi": WiFi(self),
            "ethernet": Ethernet(self),
            "ble": BLE(self),
            "mqtt": MQTT(self),
            "script": Script(self),
        }
        self.blu_relay = BluRelayScript(self.system_components["script"])
        self.blu_relay.sync()

        power_props = {
            "SupportsPowerMeter": "true",
            "SupportsEnergyMeter": "true",
            "SupportsEnergyMeterCurPower": "true",
        }
        self.cover_0 = self.register_component(
            Cover, "Cover 1", comp_id=0, props=power_props
        )
        self.cover_1 = self.register_component(
            Cover, "Cover 2", comp_id=1, props=power_props
        )
        self.input_0 = self.register_component(Input, "Input 1", comp_id=0)
        self.input_1 = self.register_component(Input, "Input 2", comp_id=1)
        self.input_2 = self.register_component(Input, "Input 3", comp_id=2)
        self.input_3 = self.register_component(Input, "Input 4", comp_id=3)

    def handle_notify_status(self, component_type, instance_id, status):
        """
        Handler for NotifyStatus RPC messages.

        :param component_type: The component type.
        :param instance_id: The identifier of the component.
        :param status: Data for the notification.
        :return: None
        """

        super().handle_notify_status(component_type, instance_id, status)

    def handle_notify_event(self, component_type, instance_id, event):
        """
        Handler for NotifyEvent RPC messages.

        :param component_type: The component type.
        :param instance_id: The identifier of the component.
        :param event: The event to handle.
        :return: None
        """

        super().handle_notify_event(component_type, instance_id, event)

    def handle_action(self, action):
        """
        The method that gets called when an Indigo action takes place.

        :param action: The Indigo action.
        :return: None
        """

        super().handle_action(action)
