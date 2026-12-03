from shelly.devices.mqtt.shelly_pro_3 import ShellyPro3


class TestShellyPro3:
    def test_display_name(self):
        """The display name must match the Devices.xml name so the model is found"""
        assert ShellyPro3.display_name == "Shelly Pro 3"

    def test_plugin_props(self):
        """The Pro 3 is a plain Wi-Fi main device with no on/off state or sensor value"""
        assert ShellyPro3.plugin_props() == {
            "SupportsStatusRequest": True,
            "SupportsOnState": False,
            "SupportsSensorValue": False,
        }
