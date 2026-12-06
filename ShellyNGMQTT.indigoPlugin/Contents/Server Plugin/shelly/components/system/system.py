from datetime import UTC, datetime, timedelta

from ..component import Component


class System(Component):
    """
    The Input component handles external SW input terminals of a device.
    """

    component_type = "sys"
    device_type_id = ""

    def __init__(self, shelly):
        """
        Create a System component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        """

        super().__init__(shelly)

        self._last_ntp_sync_ts: float = None

    @classmethod
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the system config from the device's settings.

        Blank text fields are sent as None to clear them on the device. The latitude
        and longitude are sent as numbers, or None when blank.

        :param props: The settings dialog values.
        :param reported_config_keys: Unused; every system setting in the dialog is always sent.
        :return: The config for Sys.SetConfig.
        """

        return {
            "device": {
                "name": props.get("system-device-name") or None,
                "eco_mode": props.get("system-device-eco-mode"),
            },
            "location": {
                "tz": props.get("system-location-timezone") or None,
                "lat": cls.number_from_prop(props.get("system-location-lat", "")),
                "lon": cls.number_from_prop(props.get("system-location-lon", "")),
            },
            "debug": {
                "mqtt": {"enable": props.get("system-debug-mqtt")},
                "websocket": {"enable": props.get("system-debug-websocket")},
                "udp": {"addr": props.get("system-debug-udp-address") or None},
            },
        }

    def get_config(self):
        """
        Get the configuration of the input.

        :return: config
        """

        self.shelly.publish_rpc("Sys.GetConfig", {}, callback=self.process_config)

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

        lat = config.get("location", {}).get("lat")
        lon = config.get("location", {}).get("lon")
        config_props = {
            "system-device-name": config.get("device", {}).get("name", ""),
            "system-device-eco-mode": config.get("device", {}).get("eco_mode", ""),
            "system-device-mac-address": config.get("device", {}).get("mac", ""),
            "system-device-firmware": config.get("device", {}).get("fw_id", ""),
            "system-location-timezone": config.get("location", {}).get("tz", ""),
            # Numbers are saved as text, because Indigo stores number props at
            # 32-bit precision and the location would be written back changed
            "system-location-lat": "" if lat is None else str(lat),
            "system-location-lon": "" if lon is None else str(lon),
            "system-debug-mqtt": config.get("debug", {})
            .get("mqtt", {})
            .get("enable", ""),
            "system-debug-websocket": config.get("debug", {})
            .get("websocket", {})
            .get("enable", ""),
            "system-debug-udp-address": config.get("debug", {})
            .get("udp", {})
            .get("addr", ""),
            "version": config.get("device", {}).get("fw_id", "").split("/")[-1],
        }

        props = self.shelly.device.pluginProps
        props.update(config_props)
        self.shelly.device.replacePluginPropsOnServer(props)
        self.shelly.device.updateStateOnServer(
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
