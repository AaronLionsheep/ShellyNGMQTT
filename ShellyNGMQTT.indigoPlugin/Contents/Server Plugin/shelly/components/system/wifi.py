from ..component import Component


class WiFi(Component):
    """
    The WiFi component handles wireless connection services of a device.
    """

    component_type = "wifi"
    device_type_id = ""

    def __init__(self, shelly):
        """
        Create a WiFi component and assign it to a Shelly device.

        :param shelly: The Shelly device object.
        """

        super().__init__(shelly)

    @classmethod
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the wifi config from the device's settings.

        A blank password is left out, because reading the config never fills in the
        password, so sending it would clear the saved one. Blank station SSIDs and
        addresses are sent as None to clear them on the device. The roaming threshold
        and interval are sent as numbers, and left out when blank.

        :param props: The settings dialog values.
        :param reported_config_keys: Unused; every system setting in the dialog is always sent.
        :return: The config for WiFi.SetConfig.
        """

        config = {
            "ap": {
                "ssid": props.get("wifi-ap-ssid"),
                "pass": props.get("wifi-ap-password"),
                "is_open": props.get("wifi-ap-open-network"),
                "enable": props.get("wifi-ap-enable"),
            },
            "roam": {},
        }
        for key, prop in (
            ("rssi_thr", "wifi-roaming-rssi-threshold"),
            ("interval", "wifi-roaming-interval"),
        ):
            value = cls.number_from_prop(props.get(prop, ""))
            if value is not None:
                config["roam"][key] = value
        for key, prefix in (("sta", "wifi-1"), ("sta1", "wifi-2")):
            config[key] = {
                "ssid": props.get(f"{prefix}-ssid") or None,
                "pass": props.get(f"{prefix}-password"),
                "is_open": props.get(f"{prefix}-open-network"),
                "enable": props.get(f"{prefix}-enable"),
                "ipv4mode": props.get(f"{prefix}-ipv4-mode"),
                "ip": props.get(f"{prefix}-ip-address") or None,
                "netmask": props.get(f"{prefix}-network-mask") or None,
                "gw": props.get(f"{prefix}-gateway") or None,
                "nameserver": props.get(f"{prefix}-nameserver") or None,
            }

        for key in ("ap", "sta", "sta1"):
            if not config[key]["pass"]:
                del config[key]["pass"]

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
            if "pass" in changed.get(key, {}):
                changed[key]["ssid"] = new[key]["ssid"]
        return changed

    def get_config(self):
        """
        Get the configuration of the wifi.

        :return: config
        """

        self.shelly.publish_rpc("WiFi.GetConfig", {}, callback=self.process_config)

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

        rssi_thr = config.get("roam", {}).get("rssi_thr")
        interval = config.get("roam", {}).get("interval")
        config_props = {
            # AP
            "wifi-ap-ssid": config.get("ap", {}).get("ssid", ""),
            "wifi-ap-password": "",  # Never save the password
            "wifi-ap-open-network": config.get("ap", {}).get("is_open", False),
            "wifi-ap-enable": config.get("ap", {}).get("enable", ""),
            # WiFi 1
            "wifi-1-ssid": config.get("sta", {}).get("ssid", ""),
            "wifi-1-password": "",  # Never save the password
            "wifi-1-open-network": config.get("sta", {}).get("is_open", False),
            "wifi-1-enable": config.get("sta", {}).get("enable", ""),
            "wifi-1-ipv4-mode": config.get("sta", {}).get("ipv4mode", ""),
            "wifi-1-ip-address": config.get("sta", {}).get("ip", ""),
            "wifi-1-network-mask": config.get("sta", {}).get("netmask", ""),
            "wifi-1-gateway": config.get("sta", {}).get("gw", ""),
            "wifi-1-nameserver": config.get("sta", {}).get("nameserver", ""),
            # WiFi 2
            "wifi-2-ssid": config.get("sta1", {}).get("ssid", ""),
            "wifi-2-password": "",  # Never save the password
            "wifi-2-open-network": config.get("sta1", {}).get("is_open", False),
            "wifi-2-enable": config.get("sta1", {}).get("enable", ""),
            "wifi-2-ipv4-mode": config.get("sta1", {}).get("ipv4mode", ""),
            "wifi-2-ip-address": config.get("sta1", {}).get("ip", ""),
            "wifi-2-network-mask": config.get("sta1", {}).get("netmask", ""),
            "wifi-2-gateway": config.get("sta1", {}).get("gw", ""),
            "wifi-2-nameserver": config.get("sta1", {}).get("nameserver", ""),
            # Roaming
            # Numbers are saved as text, because Indigo stores number props at
            # 32-bit precision
            "wifi-roaming-rssi-threshold": "" if rssi_thr is None else str(rssi_thr),
            "wifi-roaming-interval": "" if interval is None else str(interval),
        }

        props = self.shelly.device.pluginProps
        props.update(config_props)
        self.shelly.device.replacePluginPropsOnServer(props)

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
