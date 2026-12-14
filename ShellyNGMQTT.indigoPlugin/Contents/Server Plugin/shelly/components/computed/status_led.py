import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from .computed import ComputedComponent


class StatusLED(ComputedComponent):
    """
    The status LED of a plug with a PLUGS_UI (or PLUGUK_UI) component, as a color device.

    Indigo only offers its color controls on dimmer devices, so the LED is a grouped
    dimmer that reads and writes the leds section of the plug's PLUGS_UI config.
    PlugsUI.process_config passes it every GetConfig response.
    """

    device_type_id = "computed-status-led"
    model_name = "Status LED"
    """The grouped device's model, which is how the plug finds it"""

    @classmethod
    def plugin_props(cls) -> dict:
        """Default pluginProps, which add the color support Indigo needs to show its color controls."""
        return {
            **super().plugin_props(),
            "SupportsColor": True,
            "SupportsRGB": True,
            "SupportsWhite": False,
        }

    @staticmethod
    def config_for_action(on=None, rgb=None, brightness=None) -> dict:
        """
        Build the PLUGS_UI SetConfig config for a change to the LED.

        Turning the LED off sets the mode to off, and anything else sets it to switch.
        The color and brightness are written to both the on and off colors, so the LED
        looks the same whatever the relay does. A brightness of 0 counts as off.

        :param on: True or False to turn the LED on or off, or None when the action
            only sets a color or brightness.
        :param rgb: Red, green, and blue from 0 to 100, or None to keep the color.
        :param brightness: The brightness from 0 to 100, or None to keep it.
        :return: The config, such as {"leds": {"mode": "switch", "colors": ...}}.
        :raises ValueError: When a level isn't a number (TypeError for None).
        """

        # Indigo can send levels as strings, such as "50" from an action's fields
        def level(value):
            return min(100, max(0, round(float(value))))

        if brightness is not None:
            brightness = level(brightness)
        if on is False or brightness == 0:
            return {"leds": {"mode": "off"}}
        color = {}
        if rgb is not None:
            color["rgb"] = [level(value) for value in rgb]
        if brightness is not None:
            color["brightness"] = brightness
        leds = {"mode": "switch"}
        if color:
            leds["colors"] = {"switch:0": {"on": dict(color), "off": dict(color)}}
        return {"leds": leds}

    @staticmethod
    def states_from_config(config) -> list[dict]:
        """
        Build the LED device's states from a GetConfig response.

        The LED is on only in switch mode, and shows the brightness and color of the
        on color. The levels are left out when the config doesn't have them, and a null
        color is skipped. The brightness is 0 when the LED is off.

        :param config: The config the device returned from GetConfig.
        :return: The states to update, as key and value pairs.
        """
        leds = config.get("leds", {})
        mode = leds.get("mode")
        states = []
        if mode is not None:
            states.append({"key": "ledMode", "value": mode})
            states.append({"key": "onOffState", "value": mode == "switch"})
        color = leds.get("colors", {}).get("switch:0", {}).get("on", {})
        rgb = color.get("rgb")
        if isinstance(rgb, list) and len(rgb) == 3:
            states.extend(
                {"key": key, "value": level}
                for key, level in zip(("redLevel", "greenLevel", "blueLevel"), rgb)
            )
        brightness = color.get("brightness")
        if mode is not None and mode != "switch":
            brightness = 0
        if brightness is not None:
            states.append({"key": "brightnessLevel", "value": brightness})
        return states

    @property
    def ui(self):
        """The PLUGS_UI component that holds the LED's config."""
        return self.shelly.get_component(component_class=self.shelly.ui_component)

    def get_device_state_list(self):
        """
        Build the device state list for the device.

        :return: The dimmer's states and the ledMode state.
        """
        states = super().get_device_state_list()
        states.append(
            indigo.activePlugin.getDeviceStateDictForStringType(
                "ledMode", "LED Mode", "LED Mode"
            )
        )
        return states

    def handle_action(self, action):
        """
        The handler for an action.

        :param action: The Indigo action to handle.
        :return: None
        """
        super().handle_action(action)

        states = self.device.states
        brightness = states.get("brightnessLevel", 0)
        if action.deviceAction == indigo.kDeviceAction.TurnOn:
            self.set(on=True)
        elif action.deviceAction == indigo.kDeviceAction.TurnOff:
            self.set(on=False)
        elif action.deviceAction == indigo.kDeviceAction.Toggle:
            self.set(on=not states.get("onOffState", False))
        elif action.deviceAction == indigo.kDeviceAction.SetBrightness:
            self.set(brightness=action.actionValue)
        elif action.deviceAction == indigo.kDeviceAction.BrightenBy:
            self.set(brightness=min(100, brightness + action.actionValue))
        elif action.deviceAction == indigo.kDeviceAction.DimBy:
            self.set(brightness=max(0, brightness - action.actionValue))
        elif action.deviceAction == indigo.kDeviceAction.SetColorLevels:
            # Channels the action leaves out keep their last level. Indigo has no
            # brightness for a color, so it keeps the current one, or is full when the
            # LED is off, because a brightness of 0 would turn it off.
            levels = action.actionValue
            rgb = [
                levels.get(key, states.get(key, 0))
                for key in ("redLevel", "greenLevel", "blueLevel")
            ]
            self.set(rgb=rgb, brightness=brightness or 100)

    def set(self, on=None, rgb=None, brightness=None):
        """
        Write a change to the LED, then read the config back so the states show what
        the Shelly now has.

        :param on: True or False to turn the LED on or off, or None.
        :param rgb: Red, green, and blue from 0 to 100, or None.
        :param brightness: The brightness from 0 to 100, or None.
        :return: None
        """
        try:
            config = self.config_for_action(on, rgb, brightness)
        except (ValueError, TypeError):
            self.logger.error(
                f'"{self.device.name}" color and brightness levels must be numbers from 0 to 100; nothing was sent'
            )
            return

        def callback(result, error=None):
            if error:
                self.log_rpc_error("set the LED", error)
            self.get_config()

        self.shelly.publish_rpc(
            f"{self.ui.component_type.upper()}.SetConfig",
            {"config": config},
            callback=callback,
        )
        self.log_command_sent(f"set to {config['leds']['mode']}")

    def get_config(self):
        """Read the PLUGS_UI config, which updates the LED's states."""
        self.ui.get_config()

    def get_status(self):
        """The LED's states come from the config."""
        self.get_config()

    def process_config(self, config, error=None):
        """
        Update the LED's states from a PLUGS_UI config.

        :param config: The config the device returned from GetConfig.
        :param error: Unused, because the PLUGS_UI component logs read errors.
        :return: None
        """
        self.device.updateStatesOnServer(self.states_from_config(config))
