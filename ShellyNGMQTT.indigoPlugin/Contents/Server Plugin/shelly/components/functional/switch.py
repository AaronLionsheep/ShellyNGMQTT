import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ..component import Component


class Switch(Component):
    """
    The Switch component handles a switch (relay) output terminal with optional power metering capabilities.
    """

    component_type = "switch"
    device_type_id = "component-switch"

    def __init__(self, shelly, device_id, comp_id=0):
        """
        Create a Switch component and assign it to a ShellyNG device.

        :param shelly: The main ShellyNG device object.
        :param comp_id: The integer identifier for the component
        """

        super().__init__(shelly, device_id, comp_id)
        self.latest_reported_config = {}

    def get_device_state_list(self):
        """
        Build the device state list for the device.

        Possible state helpers are:
        - getDeviceStateDictForNumberType
        - getDeviceStateDictForRealType
        - getDeviceStateDictForStringType
        - getDeviceStateDictForBoolOnOffType
        - getDeviceStateDictForBoolYesNoType
        - getDeviceStateDictForBoolOneZeroType
        - getDeviceStateDictForBoolTrueFalseType

        :return: The device state list.
        """
        states = super().get_device_state_list()

        states.extend(
            [
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "temperature_c", "Temperature", "Temperature"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "temperature_f", "Temperature", "Temperature"
                ),
            ]
        )

        if self.device.pluginProps.get("SupportsPowerMeter", "false") == "true":
            states.extend(
                [
                    indigo.activePlugin.getDeviceStateDictForNumberType(
                        "voltage", "Voltage (volts)", "Voltage (volts)"
                    ),
                    indigo.activePlugin.getDeviceStateDictForNumberType(
                        "current", "Current (Amps)", "Current (Amps)"
                    ),
                    indigo.activePlugin.getDeviceStateDictForNumberType(
                        "power_factor", "Power Factor", "Power Factor"
                    ),
                ]
            )

        return states

    def handle_action(self, action):
        """
        The handler for an action.

        :param action: The Indigo action to handle.
        :return: None
        """

        super().handle_action(action)

        if action.deviceAction == indigo.kDeviceAction.TurnOn:
            self.set(True)
        elif action.deviceAction == indigo.kDeviceAction.TurnOff:
            self.set(False)
        elif action.deviceAction == indigo.kDeviceAction.Toggle:
            self.toggle()

    def get_config(self):
        """
        Get the configuration of the switch.

        :return: config
        """

        self.shelly.publish_rpc(
            "Switch.GetConfig", {"id": self.comp_id}, callback=self.process_config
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

        self.latest_reported_config = config
        self.latest_config = {
            "name": config.get("name", ""),
            "in-mode": config.get("in_mode", ""),
            "initial-state": config.get("initial_state", ""),
            "auto-on": config.get("auto_on", False),
            "auto-on-delay": config.get("auto_on_delay", ""),
            "auto-off": config.get("auto_off", False),
            "auto-off-delay": config.get("auto_off_delay", ""),
            "input-id": config.get("input_id", ""),
            "power-limit": config.get("power_limit", ""),
            "voltage-limit": config.get("voltage_limit", ""),
            "current-limit": config.get("current_limit", ""),
        }

        props = self.device.pluginProps
        props.update(self.latest_config)
        props["has-input-id"] = "input_id" in config
        self.device.replacePluginPropsOnServer(props)

    @classmethod
    def build_set_config(cls, values_dict, reported_config):
        """
        Build the Switch.SetConfig dict from the config dialog values.

        Only keys the device reported in Switch.GetConfig are sent. Numeric fields are sent as
        numbers; text that isn't a number is sent as-is so the device's error is logged. An empty
        limit resets it to the default (null); an empty delay or input_id is left out so the
        device keeps its value.

        :param values_dict: The config dialog values.
        :param reported_config: The raw config the device returned from Switch.GetConfig.
        :return: The config dict to send.
        """

        config = {}
        if "name" in reported_config:
            config["name"] = values_dict.get("name", "") or None

        for key, default in (
            ("in_mode", ""),
            ("initial_state", ""),
            ("auto_on", False),
            ("auto_off", False),
        ):
            if key in reported_config:
                config[key] = values_dict.get(key.replace("_", "-"), default)

        for key in (
            "auto_on_delay",
            "auto_off_delay",
            "input_id",
            "power_limit",
            "voltage_limit",
            "current_limit",
        ):
            if key not in reported_config:
                continue
            text = str(values_dict.get(key.replace("_", "-"), "")).strip()
            if text == "":
                if key.endswith("_limit"):
                    config[key] = None
                continue
            try:
                number = float(text)
            except ValueError:
                config[key] = text
                continue
            config[key] = int(number) if number.is_integer() else number

        return config

    def set_config(self, config):
        """
        Set the configuration for the input.

        :param config: An InputConfig object to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "Switch.SetConfig",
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
        The status of the Switch component contains information about the
        temperature, voltage, energy level and other physical characteristics
        of the switch instance.

        :return: status (dict)
        """

        params = {"id": self.comp_id}

        self.shelly.publish_rpc(
            "Switch.GetStatus", params, callback=self.process_status
        )

    def process_status(self, status, error=None):
        """
        A method that processes the status of the switch.

        :param status: The status message
        :param error:
        :return:
        """

        if error:
            self.log_rpc_error("read status", error)
            return

        updated_states = []

        # Process output
        output = status.get("output", None)
        if output is True and self.device.states.get("onOffState", None) is not True:
            updated_states.append({"key": "onOffState", "value": True})
            self.log_command_received("on")
        elif (
            output is False and self.device.states.get("onOffState", None) is not False
        ):
            updated_states.append({"key": "onOffState", "value": False})
            self.log_command_received("off")

        # Process temperature
        temp_c = status.get("temperature", {}).get("tC", None)
        if temp_c is not None and "temperature_c" in self.device.states:
            updated_states.append(
                {
                    "key": "temperature_c",
                    "value": temp_c,
                    "uiValue": f"{temp_c} °C",
                }
            )
        temp_f = status.get("temperature", {}).get("tF", None)
        if temp_f is not None and "temperature_f" in self.device.states:
            updated_states.append(
                {
                    "key": "temperature_f",
                    "value": temp_f,
                    "uiValue": f"{temp_f} °F",
                }
            )

        # Process Power
        power = status.get("apower", None)
        if power is not None and "curEnergyLevel" in self.device.states:
            updated_states.append(
                {
                    "key": "curEnergyLevel",
                    "value": power,
                    "uiValue": f"{power} W",
                }
            )

        # Process Voltage
        voltage = status.get("voltage", None)
        if voltage is not None and "voltage" in self.device.states:
            updated_states.append(
                {"key": "voltage", "value": voltage, "uiValue": f"{voltage} V"}
            )

        # Process Current
        current = status.get("current", None)
        if current is not None and "current" in self.device.states:
            updated_states.append(
                {"key": "current", "value": current, "uiValue": f"{current} A"}
            )

        # Process Power Factor
        power_factor = status.get("pf", None)
        if power_factor is not None and "power_factor" in self.device.states:
            updated_states.append({"key": "power_factor", "value": power_factor})

        # Process Energy
        energy_total = status.get("aenergy", {}).get("total", None)
        if energy_total is not None and "accumEnergyTotal" in self.device.states:
            energy_total_kwh = energy_total / 1000
            updated_states.append(
                {
                    "key": "accumEnergyTotal",
                    "value": energy_total,
                    "uiValue": f"{energy_total_kwh:.3f} kWh",
                }
            )

        self.device.updateStatesOnServer(updated_states)

    def set(self, on, toggle_after=None):
        """
        This method sets the output of the Switch component to on or off.

        :param on: True to turn the switch on, False otherwise.
        :param toggle_after: Optional time in seconds to undo the action.
        :return: None
        """

        params = {"id": self.comp_id, "on": on}
        if toggle_after is not None:
            params["toggle_after"] = toggle_after

        self.shelly.publish_rpc(
            "Switch.Set",
            params,
            callback=self.command_callback("turn on" if on else "turn off"),
        )

        if on is True:
            self.device.updateStateOnServer(key="onOffState", value=True)
            self.log_command_sent("on")
        if on is False:
            self.device.updateStateOnServer(key="onOffState", value=False)
            self.log_command_sent("off")

    def toggle(self):
        """
        This method toggles the output state.
        """
        self.shelly.publish_rpc(
            "Switch.Toggle",
            {"id": self.comp_id},
            callback=self.command_callback("toggle"),
        )
        self.log_command_sent("toggle")
