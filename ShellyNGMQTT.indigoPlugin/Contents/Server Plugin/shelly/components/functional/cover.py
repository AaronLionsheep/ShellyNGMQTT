import indigo  # pyright: ignore[reportMissingImports]

from ..component import Component


class Cover(Component):
    """
    The Cover component handles a roller/shutter with position control.
    position 0 = closed, 100 = open.
    Mapped to Indigo dimmer: brightness = position, TurnOn = open, TurnOff = close.
    """

    component_type = "cover"
    device_type_id = "component-cover"

    def __init__(self, shelly, device_id, comp_id=0):
        super().__init__(shelly, device_id, comp_id)
        self.latest_reported_config = {}

    @classmethod
    def build_set_config(cls, values_dict, reported_config):
        """Build the Cover.SetConfig config, sending only keys the device reported (in_mode only when an input is linked)"""
        config = {}
        if "name" in reported_config:
            config["name"] = values_dict.get("name", "") or None
        for key in ("in_mode", "initial_state"):
            if key in reported_config:
                config[key] = values_dict.get(key.replace("_", "-"), "")
        return config

    def get_device_state_list(self):
        states = super().get_device_state_list()
        states.extend(
            [
                indigo.activePlugin.getDeviceStateDictForStringType(
                    "cover_state", "Cover State", "Cover State"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "temperature_c", "Temperature (C)", "Temperature (C)"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "temperature_f", "Temperature (F)", "Temperature (F)"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "voltage", "Voltage (V)", "Voltage (V)"
                ),
            ]
        )
        return states

    def get_device_display_state_id(self):
        return "cover_state"

    def handle_action(self, action):
        super().handle_action(action)

        if action.deviceAction == indigo.kDeviceAction.TurnOn:
            self.open()
        elif action.deviceAction == indigo.kDeviceAction.TurnOff:
            self.close()
        elif action.deviceAction == indigo.kDeviceAction.Toggle:
            if self.device.brightness == 0:
                self.open()
            else:
                self.close()
        elif action.deviceAction == indigo.kDeviceAction.SetBrightness:
            self.go_to_position(action.actionValue)
        elif action.deviceAction == indigo.kDeviceAction.BrightenBy:
            new_pos = min(100, self.device.brightness + action.actionValue)
            self.go_to_position(new_pos)
        elif action.deviceAction == indigo.kDeviceAction.DimBy:
            new_pos = max(0, self.device.brightness - action.actionValue)
            self.go_to_position(new_pos)

    def get_status(self):
        self.shelly.publish_rpc(
            "Cover.GetStatus", {"id": self.comp_id}, callback=self.process_status
        )

    def process_status(self, status, error=None):
        if error:
            self.log_rpc_error("read status", error)
            return

        updated_states = []

        pos = status.get("current_pos", None)
        if pos is not None:
            updated_states.append({"key": "brightnessLevel", "value": int(pos)})
            updated_states.append({"key": "onOffState", "value": int(pos) > 0})

        cover_state = status.get("state", None)
        if cover_state is not None and "cover_state" in self.device.states:
            updated_states.append({"key": "cover_state", "value": cover_state})
            self.log_command_received(cover_state)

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

        errors = status.get("errors")
        if isinstance(errors, list) and errors:
            self.device.setErrorStateOnServer(", ".join(errors))
        else:
            self.device.setErrorStateOnServer(None)

        apower = status.get("apower", None)
        if apower is not None and "curEnergyLevel" in self.device.states:
            updated_states.append(
                {
                    "key": "curEnergyLevel",
                    "value": apower,
                    "uiValue": f"{apower} W",
                }
            )

        voltage = status.get("voltage", None)
        if voltage is not None and "voltage" in self.device.states:
            updated_states.append(
                {"key": "voltage", "value": voltage, "uiValue": f"{voltage} V"}
            )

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

        if updated_states:
            self.device.updateStatesOnServer(updated_states)

    def handle_notify_status(self, status):
        self.process_status(status)

    def get_config(self):
        self.shelly.publish_rpc(
            "Cover.GetConfig", {"id": self.comp_id}, callback=self.process_config
        )

    def process_config(self, config, error=None):
        if error:
            self.log_rpc_error("read configuration", error)
            return
        self.latest_reported_config = config
        self.latest_config = {
            "name": config.get("name", ""),
            "initial-state": config.get("initial_state", ""),
            "has-in-mode": "in_mode" in config,
        }
        if "in_mode" in config:
            self.latest_config["in-mode"] = config["in_mode"]
        props = self.device.pluginProps
        props.update(self.latest_config)
        self.device.replacePluginPropsOnServer(props)

    def set_config(self, config):
        self.shelly.publish_rpc(
            "Cover.SetConfig",
            {"id": self.comp_id, "config": config},
            callback=self.process_set_config,
        )

    def process_set_config(self, status, error=None):
        if error:
            self.log_rpc_error("write configuration", error)

    def open(self):
        self.shelly.publish_rpc(
            "Cover.Open", {"id": self.comp_id}, callback=self.command_callback("open")
        )
        self.log_command_sent("open")

    def close(self):
        self.shelly.publish_rpc(
            "Cover.Close", {"id": self.comp_id}, callback=self.command_callback("close")
        )
        self.log_command_sent("close")

    def stop(self):
        self.shelly.publish_rpc(
            "Cover.Stop", {"id": self.comp_id}, callback=self.command_callback("stop")
        )
        self.log_command_sent("stop")

    def go_to_position(self, pos):
        pos = max(0, min(100, int(pos)))
        self.shelly.publish_rpc(
            "Cover.GoToPosition",
            {"id": self.comp_id, "pos": pos},
            callback=self.command_callback(f"go to {pos}%"),
        )
        self.log_command_sent(f"go to {pos}%")
