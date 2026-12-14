import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ..component import Component


class DevicePower(Component):
    """
    The Input component handles the monitoring of device's battery charge and is only available on battery-operated devices.
    """

    component_type = "devicepower"
    device_type_id = ""

    def get_device_state_list(self):
        """
        The battery states, which process_status updates along with Indigo's own
        batteryLevel state.

        :return: The DevicePower states.
        """
        return [
            indigo.activePlugin.getDeviceStateDictForRealType(
                "battery-voltage", "Battery Voltage (V)", "Battery Voltage (V)"
            ),
            indigo.activePlugin.getDeviceStateDictForBoolYesNoType(
                "external-power", "External Power", "External Power"
            ),
        ]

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

        voltage = status.get("battery", {}).get("V", None)
        level = status.get("battery", {}).get("percent", None)
        external = status.get("external", {}).get("present", False)

        self.device.updateStatesOnServer(
            [
                {
                    "key": "battery-voltage",
                    "value": voltage,
                    "uiValue": f"{voltage} V",
                },
                {"key": "batteryLevel", "value": level, "uiValue": f"{level}%"},
                {"key": "external-power", "value": external},
            ]
        )
        self.shelly.update_state_image()
