import logging

import pytest
from shelly.devices.blu.base import ShellyBLU
from shelly.devices.blu.shelly_blu_ht import (
    ShellyBLUHT,
    ShellyBLUHTDisplayZB,
    ShellyBLUHTZB,
)
from shelly.devices.blu.tests.test_base import make_data


class TestShellyBLUHT:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyBLUHT.display_name == "Shelly BLU H&T"

    def test_button_count(self):
        """Number of buttons offered when configuring button triggers"""
        assert ShellyBLUHT.button_count == 1

    def test_is_shelly_blu(self):
        """BLE packets and MAC address handling are routed to ShellyBLU subclasses"""
        assert issubclass(ShellyBLUHT, ShellyBLU)

    def test_plugin_props(self):
        """Base ShellyBLU props plus the model's on state and sensor value support"""
        assert ShellyBLUHT.plugin_props() == {
            "SupportsStatusRequest": False,
            "SupportsBatteryLevel": True,
            "SupportsOnState": False,
            "SupportsSensorValue": True,
        }

    def test_plugin_props_returns_new_dict(self):
        """Each call returns a separate dict so devices never share props"""
        assert ShellyBLUHT.plugin_props() is not ShellyBLUHT.plugin_props()


class TestValidateConfigUi:
    @pytest.mark.parametrize(
        "offset", ["0", "1", "-2", "1.5", "-0.25", "1e1", " 3 ", "", "   "]
    )
    def test_valid_temp_offset(self, offset):
        """Whole, decimal, and blank (no adjustment) offsets are accepted"""
        assert ShellyBLUHT.validate_config_ui({"temp-offset": offset}) == {}

    def test_missing_temp_offset(self):
        """Settings without an offset (ex: created before it existed) are valid"""
        assert ShellyBLUHT.validate_config_ui({}) == {}

    @pytest.mark.parametrize(
        "offset", ["abc", "1,5", "2F", "--1", "nan", "inf", "-inf"]
    )
    def test_invalid_temp_offset(self, offset):
        """Offsets that would fail or corrupt every temperature reading are rejected"""
        assert ShellyBLUHT.validate_config_ui({"temp-offset": offset}) == {
            "temp-offset": "Must be a number."
        }

    def test_other_values_ignored(self):
        """Only the offset is validated, since the unit is picked from a menu"""
        assert ShellyBLUHT.validate_config_ui({"temp-unit": "abc"}) == {}


class TestShellyBLUHTZB:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyBLUHTZB.display_name == "Shelly BLU H&T ZB"

    def test_button_count(self):
        """Number of buttons offered when configuring button triggers"""
        assert ShellyBLUHTZB.button_count == 1

    def test_is_shelly_blu_ht(self):
        """It broadcasts the same BTHome data as the BLU H&T, so it shares its logic"""
        assert issubclass(ShellyBLUHTZB, ShellyBLUHT)

    def test_plugin_props(self):
        """Base ShellyBLU props plus the model's on state and sensor value support"""
        assert ShellyBLUHTZB.plugin_props() == {
            "SupportsStatusRequest": False,
            "SupportsBatteryLevel": True,
            "SupportsOnState": False,
            "SupportsSensorValue": True,
        }

    def test_validate_config_ui(self):
        """The temperature offset is validated like the BLU H&T's"""
        assert ShellyBLUHTZB.validate_config_ui({"temp-offset": "1.5"}) == {}
        assert ShellyBLUHTZB.validate_config_ui({"temp-offset": "abc"}) == {
            "temp-offset": "Must be a number."
        }


def get_display_zb_state_updates(sensors: dict) -> list[dict]:
    # Skip __init__, which looks up the Indigo device
    shelly = object.__new__(ShellyBLUHTDisplayZB)
    shelly.logger = logging.getLogger("Plugin.ShellyNGMQTT")
    return shelly.get_state_updates(make_data(sensors))


class TestShellyBLUHTDisplayZB:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyBLUHTDisplayZB.display_name == "Shelly BLU H&T Display ZB"

    def test_button_count(self):
        """Number of buttons offered when configuring button triggers"""
        assert ShellyBLUHTDisplayZB.button_count == 1

    def test_is_shelly_blu_ht(self):
        """Temperature, humidity and settings validation are shared with the BLU H&T"""
        assert issubclass(ShellyBLUHTDisplayZB, ShellyBLUHT)

    def test_plugin_props(self):
        """Same props as the BLU H&T: a sensor value and no on state"""
        assert ShellyBLUHTDisplayZB.plugin_props() == {
            "SupportsStatusRequest": False,
            "SupportsBatteryLevel": True,
            "SupportsOnState": False,
            "SupportsSensorValue": True,
        }

    def test_validate_config_ui(self):
        """The temperature offset is validated like the BLU H&T's"""
        assert ShellyBLUHTDisplayZB.validate_config_ui({"temp-offset": "abc"}) == {
            "temp-offset": "Must be a number."
        }


class TestDisplayZBGetStateUpdates:
    @pytest.mark.parametrize(
        ("level", "value", "ui_value"),
        [(0, "dark", "Dark"), (1, "twilight", "Twilight"), (2, "bright", "Bright")],
    )
    def test_light_level(self, level, value, ui_value):
        """Each level is written as the enumeration value Indigo triggers match on"""
        assert get_display_zb_state_updates({"light_level": level})[-1] == {
            "key": "lightLevel",
            "value": value,
            "uiValue": ui_value,
        }

    def test_unknown_light_level(self, caplog):
        """An unknown level is skipped and logged, since the enumeration can't hold it"""
        updates = get_display_zb_state_updates({"light_level": 7})
        assert "lightLevel" not in [update["key"] for update in updates]
        assert "Unknown light level 7" in caplog.text

    @pytest.mark.parametrize("light", [True, False])
    def test_light_detected(self, light):
        """Light detected is written both when light is and isn't detected"""
        assert {"key": "light", "value": light} in get_display_zb_state_updates(
            {"light": light}
        )

    def test_humidity_and_light(self):
        """Inherited H&T states are written in the same update as the light states"""
        keys = [
            update["key"]
            for update in get_display_zb_state_updates(
                {"humidity": 50, "light": True, "light_level": 2}
            )
        ]
        assert keys == ["pid", "rssi", "address", "humidity", "light", "lightLevel"]

    def test_missing_sensors(self):
        """Sensors not in the packet are not written, keeping their previous values"""
        keys = [update["key"] for update in get_display_zb_state_updates({})]
        assert keys == ["pid", "rssi", "address"]
