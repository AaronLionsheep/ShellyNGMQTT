from shelly.components.system.ble import BLE
from shelly.components.system.ht_ui import HT_UI
from shelly.components.system.system import System
from shelly.components.system.wifi import WiFi

WIFI_PROPS = {
    "wifi-ap-ssid": "ShellyAP",
    "wifi-ap-password": "ap-secret",
    "wifi-ap-open-network": False,
    "wifi-ap-enable": True,
    "wifi-1-ssid": "Home",
    "wifi-1-password": "home-secret",
    "wifi-1-open-network": False,
    "wifi-1-enable": True,
    "wifi-1-ipv4-mode": "static",
    "wifi-1-ip-address": "192.168.1.50",
    "wifi-1-network-mask": "255.255.255.0",
    "wifi-1-gateway": "192.168.1.1",
    "wifi-1-nameserver": "192.168.1.2",
    "wifi-2-ssid": "Backup",
    "wifi-2-password": "backup-secret",
    "wifi-2-open-network": True,
    "wifi-2-enable": False,
    "wifi-2-ipv4-mode": "dhcp",
    "wifi-2-ip-address": "",
    "wifi-2-network-mask": "",
    "wifi-2-gateway": "",
    "wifi-2-nameserver": "",
    "wifi-roaming-rssi-threshold": "-80",
    "wifi-roaming-interval": "60",
}


class TestSystem:
    def test_settings(self):
        """Each system setting is sent in its SetConfig section"""
        props = {
            "system-device-name": "Garage",
            "system-device-eco-mode": True,
            "system-location-timezone": "America/New_York",
            "system-location-lat": "40.7",
            "system-location-lon": "-74.0",
            "system-debug-mqtt": True,
            "system-debug-websocket": False,
            "system-debug-udp-address": "192.168.1.10:514",
        }
        assert System.config_from_props(props, set()) == {
            "device": {"name": "Garage", "eco_mode": True},
            "location": {"tz": "America/New_York", "lat": 40.7, "lon": -74},
            "debug": {
                "mqtt": {"enable": True},
                "websocket": {"enable": False},
                "udp": {"addr": "192.168.1.10:514"},
            },
        }

    def test_blank_text_cleared(self):
        """Blank text and location settings are sent as None so the device clears them"""
        props = {
            "system-device-name": "",
            "system-location-timezone": "",
            "system-location-lat": "",
            "system-location-lon": "",
            "system-debug-udp-address": "",
        }
        config = System.config_from_props(props, set())

        assert config["device"]["name"] is None
        assert config["location"] == {"tz": None, "lat": None, "lon": None}
        assert config["debug"]["udp"]["addr"] is None

    def test_zero_coordinates_kept(self):
        """A location on the equator or prime meridian isn't mistaken for a blank one"""
        config = System.config_from_props(
            {"system-location-lat": "0", "system-location-lon": "0"}, {}
        )
        assert config["location"]["lat"] == 0
        assert config["location"]["lon"] == 0

    def test_coordinates_sent_as_numbers(self):
        """Coordinates saved as text go back as the same numbers, so the device sees no change"""
        config = System.config_from_props(
            {"system-location-lat": "38.4732", "system-location-lon": "-77.9967"},
            set(),
        )
        assert config["location"]["lat"] == 38.4732
        assert config["location"]["lon"] == -77.9967

    def test_invalid_coordinates_sent_as_typed(self):
        """Text that isn't a number is sent as typed so the device rejects it and the error is logged"""
        config = System.config_from_props(
            {"system-location-lat": "north", "system-location-lon": " x "}, set()
        )
        assert config["location"]["lat"] == "north"
        assert config["location"]["lon"] == "x"


class TestWiFi:
    def test_settings(self):
        """Each Wi-Fi setting is sent in its access point, station, or roaming section"""
        config = WiFi.config_from_props(WIFI_PROPS, set())

        assert config["ap"] == {
            "ssid": "ShellyAP",
            "pass": "ap-secret",
            "is_open": False,
            "enable": True,
        }
        assert config["sta"] == {
            "ssid": "Home",
            "pass": "home-secret",
            "is_open": False,
            "enable": True,
            "ipv4mode": "static",
            "ip": "192.168.1.50",
            "netmask": "255.255.255.0",
            "gw": "192.168.1.1",
            "nameserver": "192.168.1.2",
        }
        assert config["roam"] == {"rssi_thr": -80, "interval": 60}

    def test_blank_addresses_cleared(self):
        """Blank station addresses are sent as None so the device clears them"""
        sta1 = WiFi.config_from_props(WIFI_PROPS, set())["sta1"]

        assert sta1["ip"] is None
        assert sta1["netmask"] is None
        assert sta1["gw"] is None
        assert sta1["nameserver"] is None

    def test_blank_ssid_cleared(self):
        """A blank station SSID is sent as None so the device forgets the network"""
        config = WiFi.config_from_props({**WIFI_PROPS, "wifi-2-ssid": ""}, set())
        assert config["sta1"]["ssid"] is None

    def test_blank_passwords_left_out(self):
        """Reading the config never fills in passwords, so blank ones would erase the saved ones"""
        props = {
            **WIFI_PROPS,
            "wifi-ap-password": "",
            "wifi-1-password": "",
            "wifi-2-password": "",
        }
        config = WiFi.config_from_props(props, set())

        assert "pass" not in config["ap"]
        assert "pass" not in config["sta"]
        assert "pass" not in config["sta1"]

    def test_each_password_checked(self):
        """Only the blank password is left out, so the others still change"""
        config = WiFi.config_from_props({**WIFI_PROPS, "wifi-1-password": ""}, set())

        assert config["ap"]["pass"] == "ap-secret"
        assert "pass" not in config["sta"]
        assert config["sta1"]["pass"] == "backup-secret"

    def test_blank_roaming_left_out(self):
        """The roaming threshold and interval aren't nullable, so blank ones leave the device values alone"""
        props = {
            **WIFI_PROPS,
            "wifi-roaming-rssi-threshold": "",
            "wifi-roaming-interval": " ",
        }
        assert WiFi.config_from_props(props, set())["roam"] == {}

    def test_invalid_roaming_sent_as_typed(self):
        """Text that isn't a number is sent as typed so the device rejects it and the error is logged"""
        props = {**WIFI_PROPS, "wifi-roaming-interval": "often"}
        assert WiFi.config_from_props(props, set())["roam"]["interval"] == "often"


class TestWiFiChangedConfig:
    def test_password_adds_ssid(self):
        """A section whose password is sent also gets its SSID, because the device needs them together"""
        new = WiFi.config_from_props(
            {**WIFI_PROPS, "wifi-ap-password": "", "wifi-2-password": ""}, set()
        )
        # Passwords are never read from the device, so the saved props have none
        old = WiFi.config_from_props(
            {
                **WIFI_PROPS,
                "wifi-ap-password": "",
                "wifi-1-password": "",
                "wifi-2-password": "",
            },
            set(),
        )
        assert WiFi.changed_config(new, old) == {
            "sta": {"pass": "home-secret", "ssid": "Home"}
        }

    def test_ssid_not_added_without_password(self):
        """A section without a password change doesn't get its SSID sent"""
        new = WiFi.config_from_props({**WIFI_PROPS, "wifi-1-password": ""}, set())
        old = WiFi.config_from_props(
            {**WIFI_PROPS, "wifi-1-password": "", "wifi-roaming-interval": "30"},
            set(),
        )
        assert WiFi.changed_config(new, old) == {"roam": {"interval": 60}}


class TestBLE:
    def test_rpc_enable(self):
        """Firmware 2.0+ only has rpc.enable, so the removed top-level enable isn't sent"""
        props = {"ble-enable": True, "ble-rpc-enable": False}
        assert BLE.config_from_props(props, {"rpc"}) == {"rpc": {"enable": False}}

    def test_enable_before_2_0(self):
        """Older firmware still reports enable, which turns bluetooth on for BLU relay"""
        props = {"ble-enable": True, "ble-rpc-enable": False}
        assert BLE.config_from_props(props, {"enable", "rpc"}) == {
            "enable": True,
            "rpc": {"enable": False},
        }


def test_ht_ui():
    """The H&T display unit is sent as the only SetConfig key"""
    assert HT_UI.config_from_props({"ht-ui-temperature-unit": "F"}, set()) == {
        "temperature_unit": "F"
    }
