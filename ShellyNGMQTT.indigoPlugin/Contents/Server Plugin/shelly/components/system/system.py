from datetime import UTC, datetime, timedelta
from typing import ClassVar

from ..component import Component, ConfigField


class System(Component):
    """
    The Input component handles external SW input terminals of a device.
    """

    component_type = "sys"
    device_type_id = ""
    config_prop_prefix = "system-"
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
    }

    def __init__(self, shelly):
        """
        Create a System component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        """

        super().__init__(shelly)

        self._last_ntp_sync_ts: float = None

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
        if not error:
            self.device.updateStateOnServer(
                "current-firmware", config.get("device", {}).get("fw_id", "")
            )

    def set_config(self, config):
        """
        Set the configuration for the system.

        :param config: A system config to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "Sys.SetConfig", {"config": config}, callback=self.process_set_config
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
            self.shelly.device.updateStatesOnServer(states)

    def clock_trusted(self) -> bool:
        """
        Determine if the system clock has been synchronized recently.
        """
        if self._last_ntp_sync_ts is None:
            return False

        now = datetime.now(UTC)
        last_sync = datetime.fromtimestamp(self._last_ntp_sync_ts, tz=UTC)

        return (now - last_sync) < timedelta(hours=4)
