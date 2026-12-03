from typing import Any

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from .shelly_blu import BLEData, ShellyBLU


class ShellyBLURemoteControlZB(ShellyBLU):
    """
    Creates a Shelly BLU Remote Control ZB device class.
    """

    display_name = "Shelly BLU Remote Control ZB"
    indigo_type_id = "shelly-blu-remote-control-zb"
    button_count = 2

    @classmethod
    def plugin_props(cls) -> dict[str, Any]:
        props = super().plugin_props()
        props.update(SupportsOnState=False, SupportsSensorValue=False)
        return props

    def get_device_state_list(self):
        """
        Build the device state list for the device.
        """
        states = super().get_device_state_list()
        states.extend(
            [
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "channel", "Channel", "Channel"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "wheel", "Wheel Steps", "Wheel Steps"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "rotationX", "Rotation X", "Rotation X"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "rotationY", "Rotation Y", "Rotation Y"
                ),
                indigo.activePlugin.getDeviceStateDictForNumberType(
                    "rotationZ", "Rotation Z", "Rotation Z"
                ),
            ]
        )
        return states

    def get_state_updates(self, data: BLEData) -> list[dict[str, Any]]:
        """
        Build the state updates for a BTHome data packet.
        """
        state_updates = super().get_state_updates(data)

        if (channel := data.sensors.get("channel")) is not None:
            state_updates.append({"key": "channel", "value": channel})

        # Magic wand angles, sent as one rotation object per axis in X, Y, Z order
        for index, axis in enumerate("XYZ", start=1):
            if (rotation := data.sensors.get(f"rotation_{index}")) is not None:
                state_updates.append({"key": f"rotation{axis}", "value": rotation})

        # Wheel rotation is an event, so only packets with a rotation update it.
        # The remote sends rotate_left when scrolled up and rotate_right when
        # scrolled down, so steps are positive up and negative down.
        for event_type, properties in data.events.get("dimmer", {}).items():
            steps = (properties or {}).get("steps", 0)
            if event_type == "rotate_right":
                steps = -steps
            state_updates.append({"key": "wheel", "value": steps})

        return state_updates
