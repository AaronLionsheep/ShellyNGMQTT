from ..component import Component


class DevicePower(Component):
    """
    The Input component handles the monitoring of device's battery charge and is only available on battery-operated devices.
    """

    component_type = "devicepower"
    device_type_id = ""

    def __init__(self, shelly):
        """
        Create a System component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        """

        super().__init__(shelly)

    def get_config(self):
        """
        Get the configuration of the input.

        :return: config
        """

        self.shelly.publish_rpc(
            "DevicePower.GetConfig", {}, callback=self.process_config
        )

    def process_config(self, config, error=None):
        """
        A method that processes the configuration message.

        :param config: The returned configuration data.
        :param error: Any errors.
        :return: None
        """
        return

    def set_config(self, config):
        """
        Set the configuration for the system.

        :param config: A system config to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "DevicePower.SetConfig",
            {"config": config},
            callback=self.process_set_config,
        )

    def get_status(self):
        """
        The status of the Input component contains information about the state
        of the chosen input instance.

        :return: status (dict)
        """

        params = {"id": self.comp_id}

        self.shelly.publish_rpc(
            "DevicePower.GetStatus", params, callback=self.process_status
        )

    @staticmethod
    def states_from_status(status) -> list:
        """
        Build the state updates for a DevicePower status.

        :param status: The status of the component. A status notification only has
            the values that changed, so a value that is missing or null is left alone.
        :return: The states to update.
        """
        states = []
        battery = status.get("battery") or {}
        if (voltage := battery.get("V")) is not None:
            states.append(
                {"key": "battery-voltage", "value": voltage, "uiValue": f"{voltage} V"}
            )
        if (level := battery.get("percent")) is not None:
            states.append(
                {"key": "batteryLevel", "value": level, "uiValue": f"{level}%"}
            )
        if (present := (status.get("external") or {}).get("present")) is not None:
            states.append({"key": "external-power", "value": present})
        return states

    def process_status(self, status, error=None):
        """
        A method that processes the status of the input.

        :param error:
        :param status: The status message
        :return:
        """

        if error:
            self.log_rpc_error("read status", error)
            return

        self.shelly.device.updateStatesOnServer(self.states_from_status(status))
        self.shelly.update_state_image()
