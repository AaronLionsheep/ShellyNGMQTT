from typing import ClassVar

from ..component import Component, ConfigField


class BLE(Component):
    """
    The Bluetooth Low Energy component handles bluetooth services of a device
    """

    component_type = "ble"
    device_type_id = ""
    config_prop_prefix = "ble-"
    config_section_name = "BLE"
    # Firmware 2.0+ removed the top-level enable and keeps bluetooth on, so enable
    # is only sent to older firmware, which reports it
    config_fields: ClassVar[dict[str, ConfigField]] = {
        "enable": ConfigField(bool),
        "rpc.enable": ConfigField(bool),
    }

    def __init__(self, shelly):
        """
        Create a WiFi component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        """

        super().__init__(shelly)

    def get_config(self):
        """
        Get the configuration of the BLE.

        :return: config
        """

        self.shelly.publish_rpc("BLE.GetConfig", {}, callback=self.process_config)

    def set_config(self, config):
        """
        Set the configuration for the BLE.

        :param config: A config to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "BLE.SetConfig", {"config": config}, callback=self.process_set_config
        )

    def get_status(self):
        """
        The BLE component does not own any status properties.

        :return: status (dict)
        """

        params = {"id": self.comp_id}

        self.shelly.publish_rpc("BLE.GetStatus", params, callback=self.process_status)

    def process_status(self, status, error=None):
        """
        A method that processes the status of the input.

        :param error:
        :param status: The status message
        :return:
        """

        # No status properties
