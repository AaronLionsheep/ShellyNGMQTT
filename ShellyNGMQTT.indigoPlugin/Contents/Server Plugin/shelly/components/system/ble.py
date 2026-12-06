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
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the BLE config from the device's settings.

        Firmware 2.0+ removed the top-level enable key and keeps bluetooth on, so
        enable is only sent to a device that reported it.

        :param props: The settings dialog values.
        :param reported_config_keys: The config keys the device returned from GetConfig.
        :return: The config for BLE.SetConfig.
        """

        config = {"rpc": {"enable": props.get("ble-rpc-enable")}}
        if "enable" in reported_config_keys:
            config["enable"] = props.get("ble-enable")
        return config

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

        self.reported_config_keys = frozenset(config)
        config_props = {
            "ble-enable": config.get("enable", False),
            "ble-rpc-enable": config.get("rpc", {}).get("enable", False),
        }

        props = self.shelly.device.pluginProps
        props.update(config_props)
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
