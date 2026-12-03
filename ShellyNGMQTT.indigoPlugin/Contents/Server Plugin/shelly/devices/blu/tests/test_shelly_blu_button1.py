from shelly.devices.blu.base import ShellyBLU
from shelly.devices.blu.shelly_blu_button1 import (
    ShellyBLUButton1,
    ShellyBLUButtonTough1ZB,
)


class TestShellyBLUButton1:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyBLUButton1.display_name == "Shelly BLU Button1"

    def test_button_count(self):
        """Number of buttons offered when configuring button triggers"""
        assert ShellyBLUButton1.button_count == 1

    def test_is_shelly_blu(self):
        """BLE packets and MAC address handling are routed to ShellyBLU subclasses"""
        assert issubclass(ShellyBLUButton1, ShellyBLU)

    def test_plugin_props(self):
        """Base ShellyBLU props plus the model's on state and sensor value support"""
        assert ShellyBLUButton1.plugin_props() == {
            "SupportsStatusRequest": False,
            "SupportsBatteryLevel": True,
            "SupportsOnState": False,
            "SupportsSensorValue": False,
        }

    def test_plugin_props_returns_new_dict(self):
        """Each call returns a separate dict so devices never share props"""
        assert ShellyBLUButton1.plugin_props() is not ShellyBLUButton1.plugin_props()


class TestShellyBLUButtonTough1ZB:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyBLUButtonTough1ZB.display_name == "Shelly BLU Button Tough 1 ZB"

    def test_is_shelly_blu_button1(self):
        """Behaves exactly like the BLU Button1, so it inherits its buttons and props"""
        assert issubclass(ShellyBLUButtonTough1ZB, ShellyBLUButton1)

    def test_button_count(self):
        """Number of buttons offered when configuring button triggers"""
        assert ShellyBLUButtonTough1ZB.button_count == 1

    def test_plugin_props(self):
        """Same props as the BLU Button1: battery level, no on state or sensor value"""
        assert ShellyBLUButtonTough1ZB.plugin_props() == {
            "SupportsStatusRequest": False,
            "SupportsBatteryLevel": True,
            "SupportsOnState": False,
            "SupportsSensorValue": False,
        }
