from functools import partial
from typing import ClassVar

import indigo  # pyright: ignore[reportMissingImports]

from ..component import Component, ConfigField


class Cover(Component):
    """
    The Cover component handles a roller/shutter with position control.
    position 0 = closed, 100 = open.
    Mapped to Indigo dimmer: brightness = position, TurnOn = open, TurnOff = close.
    """

    component_type = "cover"
    reset_counters_namespace = "Cover"
    device_type_id = "component-cover"
    config_fields: ClassVar[dict[str, ConfigField]] = {
        "name": ConfigField(nullable=True),
        "in_mode": ConfigField(),
        "initial_state": ConfigField(),
    }

    def __init__(self, shelly, device_id, comp_id=0):
        super().__init__(shelly, device_id, comp_id)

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
            "Cover.GetStatus",
            {"id": self.comp_id},
            callback=partial(self.process_status, full=True),
        )

    @staticmethod
    def error_state_to_set(status, full, current):
        """
        Decide the Indigo error state for a status.

        A NotifyStatus only carries changed fields, so a partial status without
        `errors` says nothing about them. `errors` is a list while errors are
        present, and Shelly doesn't document how a partial status reports that
        they cleared, so an empty list or null counts as cleared.

        :param status: The status dict
        :param full: True for a Cover.GetStatus result or NotifyFullStatus
        :param current: The device's current error state ("" when none)
        :return: The error state to set ("" clears it), or None when no call is needed
        """

        if "errors" not in status and not full:
            return None
        errors = status.get("errors")
        new = ", ".join(errors) if isinstance(errors, list) else ""
        return new if new != current else None

    def process_status(self, status, error=None, full=None):
        if full is None:
            full = self.shelly.notify_full_status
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

        error_state = self.error_state_to_set(status, full, self.device.errorState)
        if error_state is not None:
            self.device.setErrorStateOnServer(error_state or None)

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

        # The device reports watt-hours, but Indigo's accumEnergyTotal is
        # defined in kilowatt-hours.
        energy_total = status.get("aenergy", {}).get("total", None)
        if energy_total is not None and "accumEnergyTotal" in self.device.states:
            energy_total_kwh = energy_total / 1000
            updated_states.append(
                {
                    "key": "accumEnergyTotal",
                    "value": energy_total_kwh,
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

    def set_config(self, config):
        self.shelly.publish_rpc(
            "Cover.SetConfig",
            {"id": self.comp_id, "config": config},
            callback=self.process_set_config,
        )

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
