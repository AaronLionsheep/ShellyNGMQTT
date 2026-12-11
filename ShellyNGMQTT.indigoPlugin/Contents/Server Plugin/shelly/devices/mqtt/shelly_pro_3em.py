from ...components.functional.em import EM
from ...components.system.ble import BLE
from ...components.system.ethernet import Ethernet
from ...components.system.mqtt import MQTT
from ...components.system.system import System
from ...components.system.wifi import WiFi
from .base import ShellyMQTT


class ShellyPro3EM(ShellyMQTT):
    """
    Creates a Shelly Pro 3EM device class.

    Only the three-phase profile is supported, where the device has a single EM
    component. The monophase profile reports three EM1 components instead.
    """

    display_name = "Shelly Pro 3EM"
    indigo_type_id = "shelly-pro-3em"
    generation = 2
    models = ("SPEM-003CEBEU", "SPEM-003CEBEU63")

    def __init__(self, device_id):
        super().__init__(device_id)

        self.system_components = {
            "system": System(self),
            "wifi": WiFi(self),
            "ethernet": Ethernet(self),
            "ble": BLE(self),
            "mqtt": MQTT(self),
        }

        self.em = self.register_component(EM, "Energy Meter")

    def handle_notify_status(self, component_type, instance_id, status):
        """
        Handler for NotifyStatus RPC messages.

        The accumulated energy is reported as its own emdata component, which
        has no Indigo device of its own and is shown by the EM component.

        :param component_type: The component type.
        :param instance_id: The identifier of the component.
        :param status: Data for the notification.
        :return: None
        """

        if component_type == "emdata":
            if instance_id == self.em.comp_id:
                self.em.process_emdata_status(status)
            return

        super().handle_notify_status(component_type, instance_id, status)
