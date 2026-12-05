import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ..component import Component


class Input(Component):
    """
    The Input component handles external SW input terminals of a device.
    """

    component_type = "input"
    device_type_id = "component-input"

    @classmethod
    def plugin_props(cls) -> dict:
        props = super().plugin_props()
        props.update(SupportsOnState=True, SupportsSensorValue=False)
        return props

    def __init__(self, shelly, device_id, comp_id=0):
        """
        Create an Input component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        :param comp_id: The integer identifier for the component
        """

        super().__init__(shelly, device_id, comp_id)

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

        Look for button presses sent when the component is configured as a button.

        :param event: The event from the device.
        :return: None
        """

        super().handle_notify_event(event)

        if event["name"] == "btn_down":
            self.device.updateStateOnServer(key="onOffState", value=True)
        elif event["name"] == "btn_up":
            self.device.updateStateOnServer(key="onOffState", value=False)

    @classmethod
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the Input.SetConfig config from the config dialog values.

        Only keys the device reported in Input.GetConfig are sent. A blank name is
        sent as None to clear it on the device.

        :param props: The config dialog values.
        :param reported_config_keys: The config keys the device returned from Input.GetConfig.
        :return: The config dict to send.
        """

        config = {}
        if "name" in reported_config_keys:
            config["name"] = props.get("name", "") or None
        for key, default in (("type", ""), ("invert", False)):
            if key in reported_config_keys:
                config[key] = props.get(key, default)
        return config

    def get_config(self):
        """
        Get the configuration of the switch.

        :return: config
        """

        self.shelly.publish_rpc(
            "Input.GetConfig", {"id": self.comp_id}, callback=self.process_config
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
            "type": config.get("type", ""),
            "invert": config.get("invert", False),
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
            "Input.SetConfig",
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

        self.shelly.publish_rpc("Input.GetStatus", params, callback=self.process_status)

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

        state = status.get("state", False)
        if state is not None:
            self.device.updateStateOnServer(key="onOffState", value=state)
