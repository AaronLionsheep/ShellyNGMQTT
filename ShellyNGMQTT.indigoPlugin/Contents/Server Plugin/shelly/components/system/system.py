from datetime import UTC, datetime, timedelta
from typing import ClassVar

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ..component import Component, ConfigField


class System(Component):
    """
    The Input component handles external SW input terminals of a device.
    """

    component_type = "sys"
    device_type_id = ""
    config_prop_prefix = "system-"
    config_section_name = "System"
    config_fields: ClassVar[dict[str, ConfigField]] = {
        "device.name": ConfigField(nullable=True),
        "device.eco_mode": ConfigField(bool),
        "device.mac": ConfigField(read_only=True, prop="system-device-mac-address"),
        "device.fw_id": ConfigField(read_only=True, prop="system-device-firmware"),
        "location.tz": ConfigField(nullable=True, prop="system-location-timezone"),
        "location.lat": ConfigField(float, nullable=True),
        "location.lon": ConfigField(float, nullable=True),
        "debug.mqtt.enable": ConfigField(bool, prop="system-debug-mqtt"),
        "debug.websocket.enable": ConfigField(bool, prop="system-debug-websocket"),
        "debug.udp.addr": ConfigField(nullable=True, prop="system-debug-udp-address"),
        "sntp.server": ConfigField(nullable=True),
    }

    def __init__(self, shelly, device_id=None, comp_id=0):
        super().__init__(shelly, device_id, comp_id)

        self._last_ntp_sync_ts: float = None

    def get_device_state_list(self):
        """
        The device and firmware states, which process_status and process_config update.

        :return: The System states.
        """
        return [
            indigo.activePlugin.getDeviceStateDictForStringType(
                "mac-address", "Mac Address", "Mac Address"
            ),
            indigo.activePlugin.getDeviceStateDictForNumberType(
                "uptime", "Uptime (seconds)", "Uptime (seconds)"
            ),
            indigo.activePlugin.getDeviceStateDictForStringType(
                "available-firmware",
                "Available Firmware Version",
                "Available Firmware Version",
            ),
            indigo.activePlugin.getDeviceStateDictForStringType(
                "available-beta-firmware",
                "Available Beta Firmware Version",
                "Available Beta Firmware Version",
            ),
            indigo.activePlugin.getDeviceStateDictForStringType(
                "current-firmware",
                "Current Firmware Version",
                "Current Firmware Version",
            ),
        ]

    @classmethod
    def props_from_config(cls, config) -> dict:
        """
        Build the device's props from a GetConfig response, adding the firmware
        version that Indigo shows for the device.

        :param config: The config the device returned from GetConfig.
        :return: The props to save on the device.
        """
        props = super().props_from_config(config)
        props["version"] = config.get("device", {}).get("fw_id", "").split("/")[-1]
        return props

    def get_config(self):
        """
        Get the configuration of the input.

        :return: config
        """

        self.shelly.publish_rpc("Sys.GetConfig", {}, callback=self.process_config)

    def process_config(self, config, error=None):
        """
        Save a GetConfig response as the device's props, and its firmware as a state.

        :param config: The config the device returned from GetConfig.
        :param error: The RPC error, if the read failed.
        :return: None
        """

        super().process_config(config, error)
        if error:
            return

        self.device.updateStateOnServer(
            "current-firmware", config.get("device", {}).get("fw_id", "")
        )
        current_profile = config.get("device", {}).get("profile")
        if current_profile and self.shelly.supports_cover_profile:
            configured = self.device.pluginProps.get("profile", "switch")
            if self.profile_mismatch(
                current=current_profile,
                previous=self.shelly._detected_profile,
                configured=configured,
            ):
                self.logger.warning(
                    f'"{self.device.name}" is set up with the {configured} profile, '
                    f"but the Shelly is using the {current_profile} profile. Change "
                    f"the profile on the Shelly back to {configured}, or delete this "
                    f"device and add it again with the {current_profile} profile."
                )
            self.shelly._detected_profile = current_profile

    @staticmethod
    def profile_mismatch(current, previous, configured):
        """
        Check whether a Shelly's profile no longer matches its Indigo setup, only
        when the reported profile changed so the warning isn't repeated.

        :param current: The profile the Shelly reports, or None.
        :param previous: The profile the Shelly reported last time, or None.
        :param configured: The profile the Indigo device was set up with.
        :return: True if the mismatch should be warned about.
        """
        return bool(current) and current != previous and current != configured

    def set_config(self, config):
        """
        Set the configuration for the system.

        :param config: A system config to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "Sys.SetConfig", {"config": config}, callback=self.process_set_config
        )

    def get_status(self):
        """
        The status of the Input component contains information about the state
        of the chosen input instance.

        :return: status (dict)
        """

        params = {"id": self.comp_id}

        self.shelly.publish_rpc("Sys.GetStatus", params, callback=self.process_status)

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

        if "last_sync_ts" in status:
            self._last_ntp_sync_ts = status["last_sync_ts"]

        # NotifyStatus only carries the fields that changed, so leave the rest
        states = []
        if "mac" in status:
            states.append({"key": "mac-address", "value": status["mac"]})
        if "uptime" in status:
            states.append({"key": "uptime", "value": status["uptime"]})
        if "available_updates" in status:
            updates = status["available_updates"]
            states.append(
                {
                    "key": "available-firmware",
                    "value": updates.get("stable", {}).get("version", None),
                }
            )
            states.append(
                {
                    "key": "available-beta-firmware",
                    "value": updates.get("beta", {}).get("version", None),
                }
            )

        if states:
            self.device.updateStatesOnServer(states)

    def clock_trusted(self) -> bool:
        """
        Determine if the system clock has been synchronized recently.
        """
        if self._last_ntp_sync_ts is None:
            return False

        now = datetime.now(UTC)
        last_sync = datetime.fromtimestamp(self._last_ntp_sync_ts, tz=UTC)

        return (now - last_sync) < timedelta(hours=4)
