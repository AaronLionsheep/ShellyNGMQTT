from typing import ClassVar

from ..component import Component, ConfigField


class WiFi(Component):
    """
    The WiFi component handles wireless connection services of a device.
    """

    component_type = "wifi"
    device_type_id = ""
    config_prop_prefix = "wifi-"
    config_fields: ClassVar[dict[str, ConfigField]] = {
        "ap.ssid": ConfigField(nullable=True),
        "ap.pass": ConfigField(write_only=True, prop="wifi-ap-password"),
        "ap.is_open": ConfigField(bool, prop="wifi-ap-open-network"),
        "ap.enable": ConfigField(bool),
        "sta.ssid": ConfigField(nullable=True, prop="wifi-1-ssid"),
        "sta.pass": ConfigField(write_only=True, prop="wifi-1-password"),
        "sta.is_open": ConfigField(bool, read_only=True, prop="wifi-1-open-network"),
        "sta.enable": ConfigField(bool, prop="wifi-1-enable"),
        "sta.ipv4mode": ConfigField(prop="wifi-1-ipv4-mode"),
        "sta.ip": ConfigField(nullable=True, prop="wifi-1-ip-address"),
        "sta.netmask": ConfigField(nullable=True, prop="wifi-1-network-mask"),
        "sta.gw": ConfigField(nullable=True, prop="wifi-1-gateway"),
        "sta.nameserver": ConfigField(nullable=True, prop="wifi-1-nameserver"),
        "sta1.ssid": ConfigField(nullable=True, prop="wifi-2-ssid"),
        "sta1.pass": ConfigField(write_only=True, prop="wifi-2-password"),
        "sta1.is_open": ConfigField(bool, read_only=True, prop="wifi-2-open-network"),
        "sta1.enable": ConfigField(bool, prop="wifi-2-enable"),
        "sta1.ipv4mode": ConfigField(prop="wifi-2-ipv4-mode"),
        "sta1.ip": ConfigField(nullable=True, prop="wifi-2-ip-address"),
        "sta1.netmask": ConfigField(nullable=True, prop="wifi-2-network-mask"),
        "sta1.gw": ConfigField(nullable=True, prop="wifi-2-gateway"),
        "sta1.nameserver": ConfigField(nullable=True, prop="wifi-2-nameserver"),
        "roam.rssi_thr": ConfigField(float, prop="wifi-roaming-rssi-threshold"),
        "roam.interval": ConfigField(float, prop="wifi-roaming-interval"),
    }

    def __init__(self, shelly):
        """
        Create a WiFi component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        """

        super().__init__(shelly)

    @classmethod
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the Wi-Fi config, sending a null password for a station marked as an
        open network.

        A blank password field means "keep the saved password", so a station's Open
        Network checkbox is the only way to remove it. A device that already reports
        the network as open builds the same null password from its props, so nothing
        extra is sent.

        :param props: The settings dialog values (or pluginProps).
        :param reported_config_keys: The dotted paths of the config values the device
            returned from GetConfig.
        :return: The config for WiFi.SetConfig.
        """
        config = super().config_from_props(props, reported_config_keys)
        for key, prop in (
            ("sta", "wifi-1-open-network"),
            ("sta1", "wifi-2-open-network"),
        ):
            if props.get(prop):
                config.setdefault(key, {})["pass"] = None
        return config

    @classmethod
    def changed_config(cls, new, old) -> dict:
        """
        Find the changed Wi-Fi settings, adding the SSID to any section whose password
        is sent, because the device needs them together.

        Passwords are never read from the device, so a typed one always counts as
        changed.

        :param new: The config built from the settings dialog.
        :param old: The config built from the settings last read from the device.
        :return: The parts of new that differ from old.
        """
        changed = super().changed_config(new, old)
        for key in ("ap", "sta", "sta1"):
            if "pass" in changed.get(key, {}) and "ssid" in new[key]:
                changed[key]["ssid"] = new[key]["ssid"]
        return changed

    @classmethod
    def invalid_passwords(cls, config) -> list[str]:
        """
        Find the passwords in a config that the device would ignore.

        WPA2 passwords are 8 to 63 characters. The device accepts a shorter one
        without an error but doesn't save it, so the write would look like it worked.

        :param config: The config built from the settings dialog.
        :return: The dialog section names of the passwords that are too short or too
            long, such as ["Access Point"].
        """
        sections = (("ap", "Access Point"), ("sta", "WiFi 1"), ("sta1", "WiFi 2"))
        return [
            name
            for key, name in sections
            if isinstance(password := config.get(key, {}).get("pass"), str)
            and not 8 <= len(password) <= 63
        ]

    def write_config(self, values_dict):
        """
        Send the changed Wi-Fi settings, unless a typed password would be ignored.

        :param values_dict: The settings dialog values.
        :return: None
        """
        config = self.config_from_props(values_dict, self.reported_config_keys)
        invalid = self.invalid_passwords(config)
        if invalid:
            self.logger.error(
                f'"{self.device.name}" {", ".join(invalid)} password must be 8 to 63 characters; nothing was written'
            )
            return

        super().write_config(values_dict)

    def get_config(self):
        """
        Get the configuration of the wifi.

        :return: config
        """

        self.shelly.publish_rpc("WiFi.GetConfig", {}, callback=self.process_config)

    def set_config(self, config):
        """
        Set the configuration for the wifi.

        :param config: A wifi config to upload to the device.
        :return: None
        """

        self.shelly.publish_rpc(
            "Wifi.SetConfig", {"config": config}, callback=self.process_set_config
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

        self.shelly.publish_rpc("Wifi.GetStatus", params, callback=self.process_status)

    def process_status(self, status, error=None):
        """
        A method that processes the status of the WiFi.

        :param error:
        :param status: The status message
        :return:
        """

        if error:
            self.log_rpc_error("read status", error)
            return

        if status and status.get("ssid", None):
            self.shelly.device.updateStatesOnServer(
                [
                    {"key": "ssid", "value": status.get("ssid", None)},
                    {"key": "rssi", "value": status.get("rssi", None)},
                    {"key": "ip-address", "value": status.get("sta_ip", None)},
                ]
            )
