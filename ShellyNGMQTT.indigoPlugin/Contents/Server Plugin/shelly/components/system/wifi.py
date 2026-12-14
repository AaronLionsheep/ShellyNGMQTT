from typing import ClassVar

import indigo  # pyright: ignore[reportMissingImports, reportMissingModuleSource]

from ..component import Component, ConfigField


class WiFi(Component):
    """
    The WiFi component handles wireless connection services of a device.
    """

    component_type = "wifi"
    device_type_id = ""
    config_prop_prefix = "wifi-"
    config_section_name = "WiFi"
    password_placeholder = "\u2022" * 8
    """Shown in a password field when the device has a password saved. WPA2 passwords
    are printable ASCII, so this can never be a real one."""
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

    @classmethod
    def props_from_config(cls, config) -> dict:
        """
        Build the device's props from a GetConfig response, filling the password of
        each network the device reports as secured with the placeholder.

        GetConfig never returns passwords, but is_open says whether one is saved, so
        the dialog shows dots instead of a blank field.

        :param config: The config the device returned from GetConfig.
        :return: The props to save on the device.
        """
        props = super().props_from_config(config)
        for key in ("ap", "sta", "sta1"):
            if config.get(key, {}).get("is_open") is False:
                field = cls.config_fields[f"{key}.pass"]
                props[cls.config_prop(f"{key}.pass", field)] = cls.password_placeholder
        return props

    @classmethod
    def config_from_props(cls, props, reported_config_keys) -> dict:
        """
        Build the Wi-Fi config, keeping saved passwords and sending an empty password
        for a station marked as an open network or with its SSID cleared.

        A password field holding the placeholder (or blank) means "keep the saved
        password", so it isn't sent. A station's Open Network checkbox removes its
        password, and so does clearing its SSID, since a password needs a network and
        the device refuses an SSID without one. A device that already reports the
        network as open, or has no SSID, builds the same empty password from its
        props, so nothing extra is sent. The device removes a station's password for
        "" but ignores null.

        :param props: The settings dialog values (or pluginProps).
        :param reported_config_keys: The dotted paths of the config values the device
            returned from GetConfig.
        :return: The config for WiFi.SetConfig.
        """
        config = super().config_from_props(props, reported_config_keys)
        for key in ("ap", "sta", "sta1"):
            if config.get(key, {}).get("pass") == cls.password_placeholder:
                del config[key]["pass"]
        for key, prop in (
            ("sta", "wifi-1-open-network"),
            ("sta1", "wifi-2-open-network"),
        ):
            section = config.get(key, {})
            if props.get(prop) or ("ssid" in section and section["ssid"] is None):
                config.setdefault(key, {})["pass"] = ""
        return config

    @classmethod
    def changed_config(cls, new, old) -> dict:
        """
        Find the changed Wi-Fi settings, adding the SSID to any section whose password
        is sent, because the device needs them together.

        A station's SSID also needs a password. A cleared SSID always gets an empty
        one from config_from_props. A new SSID without a typed password is sent as is,
        and the device's "Pass field required" error is logged, since the plugin can't
        know the new network's password.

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

        WPA2 passwords are 8 to 63 printable ASCII characters. The device accepts a
        shorter one without an error but doesn't save it, so the write would look like
        it worked. The ASCII rule also catches a password typed into the middle of the
        placeholder.

        :param config: The config built from the settings dialog.
        :return: The config keys of the invalid passwords, such as ["ap.pass"].
        """
        return [
            f"{key}.pass"
            for key in ("ap", "sta", "sta1")
            # An empty password is Open Network removing the saved one
            if isinstance(password := config.get(key, {}).get("pass"), str)
            and password
            and not (
                8 <= len(password) <= 63 and all(" " <= c <= "~" for c in password)
            )
        ]

    @classmethod
    def config_errors(cls, props, reported_config_keys) -> dict[str, str]:
        """
        Find the settings that can't be written, adding typed passwords the device
        would ignore to the number fields that aren't numbers.

        :param props: The settings dialog values.
        :param reported_config_keys: The dotted paths of the config values the device
            returned from GetConfig.
        :return: A message for each invalid setting, keyed by config key.
        """
        errors = super().config_errors(props, reported_config_keys)
        config = cls.config_from_props(props, reported_config_keys)
        for key in cls.invalid_passwords(config):
            errors[key] = "must be 8 to 63 characters from a standard US keyboard"
        return errors

    def get_device_state_list(self):
        """
        The connection states, which process_status updates. Ethernet also writes
        ip-address on devices that have it.

        :return: The WiFi states.
        """
        return [
            indigo.activePlugin.getDeviceStateDictForStringType(
                "ip-address", "IP Address", "IP Address"
            ),
            indigo.activePlugin.getDeviceStateDictForStringType(
                "ssid", "Connected SSID", "Connected SSID"
            ),
            indigo.activePlugin.getDeviceStateDictForNumberType(
                "rssi", "WiFi Signal Strength (dBms)", "WiFi Signal Strength (dBms)"
            ),
        ]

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
            self.device.updateStatesOnServer(
                [
                    {"key": "ssid", "value": status.get("ssid", None)},
                    {"key": "rssi", "value": status.get("rssi", None)},
                    {"key": "ip-address", "value": status.get("sta_ip", None)},
                ]
            )
