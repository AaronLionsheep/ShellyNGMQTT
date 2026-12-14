from shelly.components.component import Component
from shelly.components.system.ble import BLE
from shelly.components.system.ethernet import Ethernet
from shelly.components.system.ht_ui import HT_UI
from shelly.components.system.system import System
from shelly.components.system.wifi import WiFi

# GetConfig responses shaped like a Plug US Gen4 on firmware 2.2.0
SYS_CONFIG = {
    "device": {
        "name": "Garage",
        "mac": "AABBCCDDEEFF",
        "fw_id": "20250101-000000/2.2.0-abcdef0",
        "discoverable": True,
        "eco_mode": False,
        "addon_type": None,
    },
    "location": {"tz": "America/New_York", "lat": 38.4732, "lon": -77.9967},
    "debug": {
        "level": 2,
        "file_level": None,
        "mqtt": {"enable": False},
        "websocket": {"enable": False},
        "udp": {"addr": None},
    },
    "ui_data": {},
    "rpc_udp": {"dst_addr": None, "listen_port": None},
    "sntp": {"server": "time.google.com"},
    "cfg_rev": 54,
}
SYS_REPORTED = frozenset(Component.flatten_config(SYS_CONFIG))

WIFI_CONFIG = {
    "ap": {
        "ssid": "ShellyPlugUSG4-AABBCC",
        "is_open": True,
        "enable": False,
        "range_extender": {"enable": False},
    },
    "sta": {
        "ssid": "Home",
        "is_open": False,
        "enable": True,
        "ipv4mode": "static",
        "ip": "192.168.1.50",
        "netmask": "255.255.255.0",
        "gw": "192.168.1.1",
        "nameserver": "192.168.1.2",
    },
    "sta1": {
        "ssid": None,
        "is_open": True,
        "enable": False,
        "ipv4mode": "dhcp",
        "ip": None,
        "netmask": None,
        "gw": None,
        "nameserver": None,
    },
    "roam": {"rssi_thr": -80, "interval": 60},
}
WIFI_REPORTED = frozenset(Component.flatten_config(WIFI_CONFIG))
WIFI_PROPS = {
    **WiFi.props_from_config(WIFI_CONFIG),
    "wifi-ap-password": "ap-secret",
    "wifi-1-password": "home-secret",
    "wifi-2-password": "backup-secret",
}

# A Pro 1 on a static address, as Eth.GetConfig returns it
ETH_CONFIG = {
    "enable": True,
    "server_mode": False,
    "ipv4mode": "static",
    "ip": "192.168.1.60",
    "netmask": "255.255.255.0",
    "gw": "192.168.1.1",
    "nameserver": None,
}
ETH_REPORTED = frozenset(Component.flatten_config(ETH_CONFIG))


class TestSystem:
    def test_props(self):
        """Each reported setting fills its existing dialog field, so no field ids change"""
        props = System.props_from_config(SYS_CONFIG)
        assert props == {
            "system-device-name": "Garage",
            "system-device-eco-mode": False,
            "system-device-mac-address": "AABBCCDDEEFF",
            "system-device-firmware": "20250101-000000/2.2.0-abcdef0",
            "system-location-timezone": "America/New_York",
            "system-location-lat": "38.4732",
            "system-location-lon": "-77.9967",
            "system-debug-mqtt": False,
            "system-debug-websocket": False,
            "system-debug-udp-address": "",
            "system-sntp-server": "time.google.com",
            "version": "2.2.0-abcdef0",
        }

    def test_version_without_firmware(self):
        """A config without a firmware id gives a blank version instead of failing"""
        assert System.props_from_config({})["version"] == ""

    def test_settings(self):
        """Each writable setting is sent in its SetConfig section, and the read-only MAC and firmware aren't"""
        props = {
            **System.props_from_config(SYS_CONFIG),
            "system-device-eco-mode": True,
            "system-debug-mqtt": True,
            "system-debug-udp-address": "192.168.1.10:514",
        }
        assert System.config_from_props(props, SYS_REPORTED) == {
            "device": {"name": "Garage", "eco_mode": True},
            "location": {"tz": "America/New_York", "lat": 38.4732, "lon": -77.9967},
            "debug": {
                "mqtt": {"enable": True},
                "websocket": {"enable": False},
                "udp": {"addr": "192.168.1.10:514"},
            },
            "sntp": {"server": "time.google.com"},
        }

    def test_unchanged_write_sends_nothing(self):
        """Props read from the device build the same config back, so a write without changes sends nothing"""
        props = System.props_from_config(SYS_CONFIG)
        config = System.config_from_props(props, SYS_REPORTED)
        assert System.changed_config(config, config) == {}
        assert config["location"] == {
            "tz": "America/New_York",
            "lat": 38.4732,
            "lon": -77.9967,
        }

    def test_blank_text_cleared(self):
        """Blank text and location settings are sent as None so the device clears them"""
        props = {
            "system-device-name": "",
            "system-location-timezone": "",
            "system-location-lat": "",
            "system-location-lon": "",
            "system-debug-udp-address": "",
            "system-sntp-server": "",
        }
        config = System.config_from_props(props, SYS_REPORTED)

        assert config["device"]["name"] is None
        assert config["location"] == {"tz": None, "lat": None, "lon": None}
        assert config["debug"]["udp"]["addr"] is None
        assert config["sntp"] == {"server": None}

    def test_ntp_server_changed(self):
        """Typing a new NTP server sends only that server, since nothing else changed"""
        old = System.config_from_props(
            System.props_from_config(SYS_CONFIG), SYS_REPORTED
        )
        props = {
            **System.props_from_config(SYS_CONFIG),
            "system-sntp-server": "pool.ntp.org:123",
        }
        new = System.config_from_props(props, SYS_REPORTED)
        assert System.changed_config(new, old) == {
            "sntp": {"server": "pool.ntp.org:123"}
        }

    def test_missing_ntp_server(self):
        """A config without sntp gives a blank field and sends nothing for it"""
        config = {k: v for k, v in SYS_CONFIG.items() if k != "sntp"}
        assert System.props_from_config(config)["system-sntp-server"] == ""
        reported = frozenset(Component.flatten_config(config))
        props = {"system-sntp-server": "pool.ntp.org"}
        assert "sntp" not in System.config_from_props(props, reported)

    def test_zero_coordinates_kept(self):
        """A location on the equator or prime meridian isn't mistaken for a blank one"""
        config = System.config_from_props(
            {"system-location-lat": "0", "system-location-lon": "0"}, SYS_REPORTED
        )
        assert config["location"]["lat"] == 0
        assert config["location"]["lon"] == 0

    def test_invalid_coordinates_sent_as_typed(self):
        """Text that isn't a number is kept as typed, so invalid_numbers can stop the write"""
        config = System.config_from_props(
            {"system-location-lat": "north", "system-location-lon": " x "},
            SYS_REPORTED,
        )
        assert config["location"]["lat"] == "north"
        assert config["location"]["lon"] == "x"

    def test_invalid_coordinates_refused(self):
        """Coordinates that aren't numbers stop the write, since the device would ignore them"""
        props = {
            **System.props_from_config(SYS_CONFIG),
            "system-location-lat": "north",
        }
        assert System.invalid_numbers(props, SYS_REPORTED) == ["location.lat"]

    def test_unreported_setting_not_sent(self):
        """A setting the firmware doesn't report, like websocket debug on older firmware, isn't sent"""
        reported = SYS_REPORTED - {"debug.websocket.enable"}
        config = System.config_from_props({"system-debug-websocket": True}, reported)
        assert "websocket" not in config["debug"]


class TestWiFi:
    def test_props(self):
        """Each reported setting fills its existing dialog field, with nulls blank and numbers as text"""
        props = WiFi.props_from_config(WIFI_CONFIG)

        assert props["wifi-ap-ssid"] == "ShellyPlugUSG4-AABBCC"
        assert props["wifi-1-open-network"] is False
        assert props["wifi-1-ipv4-mode"] == "static"
        assert props["wifi-1-ip-address"] == "192.168.1.50"
        assert props["wifi-2-ssid"] == ""
        assert props["wifi-2-gateway"] == ""
        assert props["wifi-roaming-rssi-threshold"] == "-80"
        assert props["wifi-roaming-interval"] == "60"

    def test_password_placeholder(self):
        """A secured network shows the placeholder and an open one stays blank, so the dialog shows which have a password"""
        props = WiFi.props_from_config(WIFI_CONFIG)
        assert props["wifi-ap-password"] == ""
        assert props["wifi-1-password"] == WiFi.password_placeholder
        assert props["wifi-2-password"] == ""

    def test_password_never_saved(self):
        """A password in GetConfig is never saved, only the placeholder"""
        config = {**WIFI_CONFIG, "sta": {**WIFI_CONFIG["sta"], "pass": "leaked-secret"}}
        assert WiFi.props_from_config(config)["wifi-1-password"] == (
            WiFi.password_placeholder
        )

    def test_placeholder_without_is_open(self):
        """A section that doesn't report is_open gets a blank password, since it may have none"""
        props = WiFi.props_from_config({"sta": {"ssid": "Home"}})
        assert props["wifi-1-password"] == ""

    def test_settings(self):
        """Each Wi-Fi setting is sent in its access point, station, or roaming section"""
        config = WiFi.config_from_props(WIFI_PROPS, WIFI_REPORTED)

        assert config["ap"] == {
            "ssid": "ShellyPlugUSG4-AABBCC",
            "pass": "ap-secret",
            "is_open": True,
            "enable": False,
        }
        assert config["sta"] == {
            "ssid": "Home",
            "pass": "home-secret",
            "enable": True,
            "ipv4mode": "static",
            "ip": "192.168.1.50",
            "netmask": "255.255.255.0",
            "gw": "192.168.1.1",
            "nameserver": "192.168.1.2",
        }
        assert config["roam"] == {"rssi_thr": -80, "interval": 60}

    def test_station_open_network_not_sent(self):
        """A station's open network flag is read-only on the device, so it's never sent"""
        config = WiFi.config_from_props(WIFI_PROPS, WIFI_REPORTED)
        assert "is_open" not in config["sta"]
        assert "is_open" not in config["sta1"]

    def test_blank_addresses_cleared(self):
        """Blank station SSIDs and addresses are sent as None so the device clears them"""
        sta1 = WiFi.config_from_props(WIFI_PROPS, WIFI_REPORTED)["sta1"]

        assert sta1["ssid"] is None
        assert sta1["ip"] is None
        assert sta1["netmask"] is None
        assert sta1["gw"] is None
        assert sta1["nameserver"] is None

    def test_blank_ap_ssid_restores_default(self):
        """A blank access point SSID is sent as None, which restores the device's default"""
        props = {**WIFI_PROPS, "wifi-ap-ssid": ""}
        assert WiFi.config_from_props(props, WIFI_REPORTED)["ap"]["ssid"] is None

    def test_blank_passwords_left_out(self):
        """Blank passwords are left out, because sending them would erase the saved ones"""
        props = {
            **WiFi.props_from_config(WIFI_CONFIG),
            "wifi-2-ssid": "Backup",
            "wifi-2-open-network": False,
        }
        config = WiFi.config_from_props(props, WIFI_REPORTED)

        assert "pass" not in config["ap"]
        assert "pass" not in config["sta"]
        assert "pass" not in config["sta1"]

    def test_placeholder_not_sent(self):
        """The placeholder means "keep the saved password", so it's never sent"""
        props = {**WIFI_PROPS, "wifi-1-password": WiFi.password_placeholder}
        assert "pass" not in WiFi.config_from_props(props, WIFI_REPORTED)["sta"]

    def test_placeholder_with_open_network(self):
        """Ticking Open Network clears the password even while the field shows the placeholder"""
        props = {
            **WIFI_PROPS,
            "wifi-1-password": WiFi.password_placeholder,
            "wifi-1-open-network": True,
        }
        assert WiFi.config_from_props(props, WIFI_REPORTED)["sta"]["pass"] == ""

    def test_open_network_sends_empty_password(self):
        """A station marked as an open network gets an empty password, which the device takes as removing it (it ignores null)"""
        props = {**WIFI_PROPS, "wifi-1-open-network": True}
        config = WiFi.config_from_props(props, WIFI_REPORTED)
        assert config["sta"]["pass"] == ""
        assert config["sta1"]["pass"] == ""

    def test_open_network_overrides_typed_password(self):
        """A password left in the greyed-out field isn't sent while Open Network is ticked"""
        props = {**WIFI_PROPS, "wifi-1-open-network": True, "wifi-1-password": "x"}
        assert WiFi.config_from_props(props, WIFI_REPORTED)["sta"]["pass"] == ""

    def test_access_point_open_network_is_its_own_setting(self):
        """The access point's Open Network is sent as is_open, not as an empty password"""
        props = {**WIFI_PROPS, "wifi-ap-open-network": True}
        ap = WiFi.config_from_props(props, WIFI_REPORTED)["ap"]
        assert ap["is_open"] is True
        assert ap["pass"] == "ap-secret"

    def test_blank_roaming_left_out(self):
        """The roaming threshold and interval aren't nullable, so blank ones leave the device values alone"""
        props = {
            **WIFI_PROPS,
            "wifi-roaming-rssi-threshold": "",
            "wifi-roaming-interval": " ",
        }
        assert "roam" not in WiFi.config_from_props(props, WIFI_REPORTED)

    def test_invalid_roaming_sent_as_typed(self):
        """Text that isn't a number is kept as typed, so invalid_numbers can stop the write"""
        props = {**WIFI_PROPS, "wifi-roaming-interval": "often"}
        config = WiFi.config_from_props(props, WIFI_REPORTED)
        assert config["roam"]["interval"] == "often"


class TestWiFiInvalidNumbers:
    def test_roaming_interval(self):
        """A Plug US Gen4 answered success to roam.interval "abc" and ignored it, so it's refused here"""
        props = {**WIFI_PROPS, "wifi-roaming-interval": "abc"}
        assert WiFi.invalid_numbers(props, WIFI_REPORTED) == ["roam.interval"]

    def test_read_values_valid(self):
        """Numbers read from the device are stored as text that still passes the check"""
        assert WiFi.invalid_numbers(WIFI_PROPS, WIFI_REPORTED) == []


class TestWiFiConfigErrors:
    def test_numbers_and_passwords(self):
        """Number and password errors are reported together, so one write highlights every bad field"""
        props = {
            **WIFI_PROPS,
            "wifi-roaming-interval": "abc",
            "wifi-ap-password": "abcd",
        }
        assert WiFi.config_errors(props, WIFI_REPORTED) == {
            "roam.interval": "must be a number",
            "ap.pass": "must be 8 to 63 characters from a standard US keyboard",
        }

    def test_valid(self):
        """Valid settings have no errors, so the write goes ahead"""
        assert WiFi.config_errors(WIFI_PROPS, WIFI_REPORTED) == {}

    def test_keys_have_fields(self):
        """Every error key is in config_fields, so write_config can find the dialog field to highlight"""
        props = {
            **WIFI_PROPS,
            "wifi-roaming-rssi-threshold": "x",
            "wifi-1-password": "a",
            "wifi-2-ssid": "Backup",
            "wifi-2-open-network": False,
            "wifi-2-password": "b",
        }
        errors = WiFi.config_errors(props, WIFI_REPORTED)
        assert set(errors) <= set(WiFi.config_fields)
        assert [WiFi.config_prop(key, WiFi.config_fields[key]) for key in errors] == [
            "wifi-roaming-rssi-threshold",
            "wifi-1-password",
            "wifi-2-password",
        ]


class TestWiFiChangedConfig:
    def old(self):
        """The config built from the props last read from the device"""
        props = WiFi.props_from_config(WIFI_CONFIG)
        return WiFi.config_from_props(props, WIFI_REPORTED)

    def test_password_adds_ssid(self):
        """A section whose password is sent also gets its SSID, because the device needs them together"""
        props = {**WiFi.props_from_config(WIFI_CONFIG), "wifi-1-password": "secret"}
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {
            "sta": {"pass": "secret", "ssid": "Home"}
        }

    def test_ssid_not_added_without_password(self):
        """A section without a password change doesn't get its SSID sent"""
        props = {**WiFi.props_from_config(WIFI_CONFIG), "wifi-roaming-interval": "30"}
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {"roam": {"interval": 30}}

    def test_open_network_adds_ssid(self):
        """Ticking Open Network sends an empty password with the SSID, because the device needs them together"""
        props = {**WiFi.props_from_config(WIFI_CONFIG), "wifi-1-open-network": True}
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {
            "sta": {"pass": "", "ssid": "Home"}
        }

    def test_already_open_sends_nothing(self):
        """A station the device already reports as open builds the same empty password, so nothing is sent"""
        props = WiFi.props_from_config(WIFI_CONFIG)
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert self.old()["sta1"]["pass"] == ""
        assert WiFi.changed_config(new, self.old()) == {}

    def test_untick_with_password(self):
        """Unticking Open Network and typing a password secures the network"""
        props = {
            **WiFi.props_from_config(WIFI_CONFIG),
            "wifi-2-ssid": "Backup",
            "wifi-2-open-network": False,
            "wifi-2-password": "secret",
        }
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {
            "sta1": {"pass": "secret", "ssid": "Backup"}
        }

    def test_untick_without_password_sends_nothing(self):
        """Unticking Open Network without a password sends nothing, since the device can't secure a network without one"""
        props = {**WiFi.props_from_config(WIFI_CONFIG), "wifi-2-open-network": False}
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {}

    def test_unchanged_placeholder_sends_nothing(self):
        """Props read from a secured network build the same config back, so an unchanged write sends nothing"""
        props = WiFi.props_from_config(WIFI_CONFIG)
        assert props["wifi-1-password"] == WiFi.password_placeholder
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {}

    def test_replaced_placeholder_sent(self):
        """Typing over the placeholder sends the new password with its SSID"""
        props = {**WiFi.props_from_config(WIFI_CONFIG), "wifi-1-password": "new-secret"}
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {
            "sta": {"pass": "new-secret", "ssid": "Home"}
        }

    def test_cleared_ssid_removes_password(self):
        """Clearing a station's SSID sends an empty password, because the device refuses an SSID without one"""
        props = {**WiFi.props_from_config(WIFI_CONFIG), "wifi-1-ssid": ""}
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {
            "sta": {"ssid": None, "pass": ""}
        }

    def test_cleared_ssid_ignores_typed_password(self):
        """A password typed while clearing the SSID isn't sent, since it has no network to belong to"""
        props = {
            **WiFi.props_from_config(WIFI_CONFIG),
            "wifi-1-ssid": "",
            "wifi-1-password": "new-secret",
        }
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old())["sta"]["pass"] == ""

    def test_cleared_ssid_skips_password_check(self):
        """A too-short password left in the field doesn't stop the network being removed"""
        props = {
            **WiFi.props_from_config(WIFI_CONFIG),
            "wifi-1-ssid": "",
            "wifi-1-password": "abc",
        }
        config = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.invalid_passwords(config) == []

    def test_no_ssid_already_sends_nothing(self):
        """A station the device reports without an SSID builds the same empty password, so nothing is sent"""
        props = {**WiFi.props_from_config(WIFI_CONFIG), "wifi-2-open-network": False}
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {}

    def test_unreported_ssid_not_cleared(self):
        """A station the device didn't report isn't treated as having a cleared SSID"""
        config = WiFi.config_from_props({"wifi-1-password": "secret"}, frozenset())
        assert config == {"sta": {"pass": "secret"}}

    def test_new_ssid_without_password(self):
        """A new SSID without a password is sent alone, since only the user knows the new network's password"""
        props = {**WiFi.props_from_config(WIFI_CONFIG), "wifi-1-ssid": "Other"}
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {"sta": {"ssid": "Other"}}

    def test_cleared_access_point_ssid(self):
        """The access point's SSID restores its default when cleared, which needs no password"""
        props = {**WiFi.props_from_config(WIFI_CONFIG), "wifi-ap-ssid": ""}
        new = WiFi.config_from_props(props, WIFI_REPORTED)
        assert WiFi.changed_config(new, self.old()) == {"ap": {"ssid": None}}

    def test_password_without_reported_ssid(self):
        """A password for a section whose SSID wasn't reported is sent alone instead of failing"""
        props = {"wifi-1-password": "secret"}
        new = WiFi.config_from_props(props, frozenset())
        assert WiFi.changed_config(new, {}) == {"sta": {"pass": "secret"}}


class TestBLE:
    def test_rpc_enable(self):
        """Firmware 2.0+ only reports rpc.enable, so the removed top-level enable isn't sent"""
        props = {"ble-enable": True, "ble-rpc-enable": False}
        assert BLE.config_from_props(props, {"rpc.enable"}) == {
            "rpc": {"enable": False}
        }

    def test_enable_before_2_0(self):
        """Older firmware still reports enable, which turns bluetooth on for BLU relay"""
        props = {"ble-enable": True, "ble-rpc-enable": False}
        reported = Component.flatten_config(
            {"enable": False, "rpc": {"enable": False}, "observer": {"enable": False}}
        )
        assert BLE.config_from_props(props, reported) == {
            "enable": True,
            "rpc": {"enable": False},
        }

    def test_props(self):
        """The RPC checkbox shows rpc.enable, and enable is off when 2.0+ firmware doesn't report it"""
        assert BLE.props_from_config({"rpc": {"enable": True}}) == {
            "ble-enable": False,
            "ble-rpc-enable": True,
        }


class TestHTUI:
    def test_props(self):
        """The display unit fills the dialog's ht-ui-temperature-unit menu"""
        assert HT_UI.props_from_config({"temperature_unit": "C"}) == {
            "ht-ui-temperature-unit": "C"
        }

    def test_settings(self):
        """The display unit is sent as the only SetConfig key"""
        props = {"ht-ui-temperature-unit": "F"}
        assert HT_UI.config_from_props(props, {"temperature_unit"}) == {
            "temperature_unit": "F"
        }


class TestWiFiInvalidPasswords:
    def test_valid(self):
        """Passwords of 8 and 63 characters are WPA2's limits, so both are accepted"""
        config = {"ap": {"pass": "x" * 8}, "sta": {"pass": "x" * 63}}
        assert WiFi.invalid_passwords(config) == []

    def test_too_short(self):
        """The device ignores a password under 8 characters without an error, so it's caught here"""
        assert WiFi.invalid_passwords({"ap": {"pass": "abcd"}}) == ["ap.pass"]

    def test_too_long(self):
        """A password over 63 characters isn't a valid WPA2 passphrase"""
        assert WiFi.invalid_passwords({"sta1": {"pass": "x" * 64}}) == ["sta1.pass"]

    def test_each_section_named(self):
        """Every invalid password is named by its config key, in dialog order, so one write reports them all"""
        config = {"sta1": {"pass": "a"}, "ap": {"pass": "b"}, "sta": {"pass": "c"}}
        assert WiFi.invalid_passwords(config) == ["ap.pass", "sta.pass", "sta1.pass"]

    def test_not_ascii(self):
        """WPA2 passwords are printable ASCII, so other characters are refused"""
        assert WiFi.invalid_passwords({"sta": {"pass": "pässwörd"}}) == ["sta.pass"]
        assert WiFi.invalid_passwords({"sta": {"pass": "tab\there!"}}) == ["sta.pass"]

    def test_space_and_symbols_allowed(self):
        """Spaces and keyboard symbols are valid WPA2 characters"""
        assert WiFi.invalid_passwords({"sta": {"pass": "a b~!@#$%^&*()"}}) == []

    def test_placeholder_is_invalid(self):
        """The placeholder can never be a real password, so it can't clash with one"""
        config = {"ap": {"pass": WiFi.password_placeholder}}
        assert WiFi.invalid_passwords(config) == ["ap.pass"]

    def test_edited_placeholder(self):
        """Typing into the middle of the placeholder leaves dots in it, so it's refused instead of sent"""
        password = (
            WiFi.password_placeholder[:4] + "abcd" + WiFi.password_placeholder[4:]
        )
        assert WiFi.invalid_passwords({"sta": {"pass": password}}) == ["sta.pass"]

    def test_kept_placeholder_not_checked(self):
        """An untouched placeholder isn't in the config, so the check doesn't refuse an ordinary write"""
        props = WiFi.props_from_config(WIFI_CONFIG)
        assert (
            WiFi.invalid_passwords(WiFi.config_from_props(props, WIFI_REPORTED)) == []
        )

    def test_open_network_ignored(self):
        """An empty password from Open Network removes the saved one, so it isn't refused as too short"""
        assert WiFi.invalid_passwords({"sta": {"pass": ""}}) == []

    def test_no_passwords(self):
        """A config without typed passwords has nothing to check"""
        assert WiFi.invalid_passwords(WiFi.config_from_props({}, WIFI_REPORTED)) == []


def test_profile_mismatch_false_when_profiles_match():
    """A Shelly using the profile its device was set up with has nothing to warn about"""
    assert (
        System.profile_mismatch(current="cover", previous=None, configured="cover")
        is False
    )


def test_profile_mismatch_switch_device_cover_shelly():
    """A switch device whose Shelly moved to cover is a mismatch"""
    assert (
        System.profile_mismatch(current="cover", previous=None, configured="switch")
        is True
    )


def test_profile_mismatch_cover_device_switch_shelly():
    """A cover device whose Shelly moved to switch is a mismatch"""
    assert (
        System.profile_mismatch(current="switch", previous="cover", configured="cover")
        is True
    )


def test_profile_mismatch_false_when_not_reported():
    """A Shelly that reports no profile is skipped since there is nothing to compare"""
    assert (
        System.profile_mismatch(current=None, previous=None, configured="switch")
        is False
    )


def test_profile_mismatch_missing_prop_defaults_to_switch():
    """A device with no profile prop is compared as switch, as the caller defaults it"""
    assert (
        System.profile_mismatch(current="switch", previous=None, configured="switch")
        is False
    )


def test_profile_mismatch_not_repeated_when_unchanged():
    """The same mismatched profile reported again doesn't warn on every config fetch"""
    assert (
        System.profile_mismatch(current="cover", previous="cover", configured="switch")
        is False
    )


class TestEthernet:
    def test_props(self):
        """Each reported setting fills its existing dialog field, with a null name server blank"""
        assert Ethernet.props_from_config(ETH_CONFIG) == {
            "ethernet-enable": True,
            "ethernet-ipv4-mode": "static",
            "ethernet-ip-address": "192.168.1.60",
            "ethernet-network-mask": "255.255.255.0",
            "ethernet-gateway": "192.168.1.1",
            "ethernet-nameserver": "",
        }

    def test_config_from_props(self):
        """Props build the config again, sending a blank name server as null to clear it and never server_mode"""
        props = Ethernet.props_from_config(ETH_CONFIG)
        assert Ethernet.config_from_props(props, ETH_REPORTED) == {
            "enable": True,
            "ipv4mode": "static",
            "ip": "192.168.1.60",
            "netmask": "255.255.255.0",
            "gw": "192.168.1.1",
            "nameserver": None,
        }

    def test_changed_config(self):
        """Only the changed setting is sent, so writing doesn't resend settings that need a restart"""
        old = Ethernet.config_from_props(
            Ethernet.props_from_config(ETH_CONFIG), ETH_REPORTED
        )
        props = {
            **Ethernet.props_from_config(ETH_CONFIG),
            "ethernet-gateway": "10.0.0.1",
        }
        new = Ethernet.config_from_props(props, ETH_REPORTED)
        assert Ethernet.changed_config(new, old) == {"gw": "10.0.0.1"}

    def test_unreported_settings_not_sent(self):
        """A device that reports only some settings never gets the others written"""
        reported = frozenset({"enable"})
        props = Ethernet.props_from_config(ETH_CONFIG)
        assert Ethernet.config_from_props(props, reported) == {"enable": True}
