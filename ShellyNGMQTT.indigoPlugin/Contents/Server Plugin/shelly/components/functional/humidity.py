import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ..component import Component


class Humidity(Component):
    """
    The Humidity component handles the monitoring of device's humidity sensors.
    """

    component_type = "humidity"
    device_type_id = "component-humidity"

    @classmethod
    def plugin_props(cls) -> dict:
        props = super().plugin_props()
        props.update(SupportsOnState=False, SupportsSensorValue=True)
        return props

    def __init__(self, shelly, device_id, comp_id=0):
        """
        Create a Humidity component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        :param comp_id: The integer identifier for the component
        """
        super().__init__(shelly, device_id, comp_id)

    def update_state_image(self):
        """
        Update the state image for the device based on current properties.

        The main Indigo device will display battery information, so battery icon
        enumerations should be chosen.

        :return: None
        """
        self.device.updateStateImageOnServer(indigo.kStateImageSel.HumiditySensorOn)

    def handle_action(self, action):
        """
        The default handler for an action.

        :param action: The Indigo action to handle.
        :return: None
        """
        if action.deviceAction == indigo.kDeviceAction.RequestStatus:
            self.get_status()

    def handle_notify_event(self, event):
        """
        Handler for events coming from the device.

        :param event: The event from the device.
        :return: None
        """
        super().handle_notify_event(event)

    def handle_notify_status(self, status):
        """
        Handler for status notifications coming from the device.

        :param status: The status of the component.
        :return: None
        """
        self.process_status(status)

    @classmethod
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the Humidity.SetConfig config from the config dialog values.

        Only keys the device reported in Humidity.GetConfig are sent. The report
        threshold and offset are sent as numbers, and left out when blank so the device
        keeps its value. A blank name is sent as None to clear it on the device.

        :param props: The config dialog values.
        :param reported_config_keys: The config keys the device returned from Humidity.GetConfig.
        :return: The config dict to send.
        """

        config = {}
        if "name" in reported_config_keys:
            config["name"] = props.get("name", "") or None
        for key, prop in (("report_thr", "report-threshold"), ("offset", "offset")):
            if key not in reported_config_keys:
                continue
            value = cls.number_from_prop(props.get(prop, ""))
            if value is not None:
                config[key] = value
        return config

    def get_config(self):
        """
        Get the configuration of the switch.

        :return: config
        """

        self.shelly.publish_rpc(
            "Humidity.GetConfig", {"id": self.comp_id}, callback=self.process_config
        )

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
            "name": config.get("name", ""),
            "report-threshold": config.get("report_thr", ""),
            "offset": config.get("offset", ""),
        }

        props = self.device.pluginProps
        props.update(config_props)
        self.device.replacePluginPropsOnServer(props)

    def set_config(self, config):
        """
        Set the configuration for the input.

        :param config: An InputConfig object to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "Humidity.SetConfig",
            {"id": self.comp_id, "config": config},
            callback=self.process_set_config,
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
        The status of the Input component contains information about the state
        of the chosen input instance.

        :return: status (dict)
        """

        params = {"id": self.comp_id}

        self.shelly.publish_rpc(
            "Humidity.GetStatus", params, callback=self.process_status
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

        updated_states = []

        humidity = status.get("rh", None)
        updated_states.append(
            {
                "key": "sensorValue",
                "value": humidity,
                "uiValue": f"{humidity}%",
                "decimalPlaces": 1,
            }
        )

        self.device.updateStatesOnServer(updated_states)
        self.update_state_image()
