from ..component import Component


class BLE(Component):
    """
    The Bluetooth Low Energy component handles bluetooth services of a device
    """

    component_type = "ble"
    device_type_id = ""

    def __init__(self, shelly):
        """
        Create a WiFi component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        """

        super().__init__(shelly)

    @classmethod
    def config_from_props(cls, props, reported_config) -> dict:
        """
        Build the BLE config from the device's settings.

        :param props: The settings dialog values.
        :param reported_config: Unused; every system setting in the dialog is always sent.
        :return: The config for BLE.SetConfig.
        """

        return {"enable": props.get("ble-enable")}

    def get_config(self):
        """
        Get the configuration of the BLE.

        :return: config
        """

        self.shelly.publish_rpc("BLE.GetConfig", {}, callback=self.process_config)

    def process_config(self, config, error=None):
        """
        A method that processes the configuration message.

        :param config: The returned configuration data.
        :param error: Any errors.
        :return: None
        """

        if error:
            self.log_rpc_error("read configuration", error)
            return

        self.latest_config = {"ble-enable": config.get("enable", False)}

        props = self.shelly.device.pluginProps
        props.update(self.latest_config)
        self.shelly.device.replacePluginPropsOnServer(props)

    def set_config(self, config):
        """
        Set the configuration for the BLE.

        :param config: A config to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "BLE.SetConfig", {"config": config}, callback=self.process_set_config
        )

    def process_set_config(self, status, error=None):
        """
        A method that processes the response from setting the config.

        :param status: The status.
        :param error: The error.
        :return: None
        """

        if error:
            self.log_rpc_error("write configuration", error)
            return

        if status.get("restart_required", False):
            self.log_command_received("rebooting...")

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
