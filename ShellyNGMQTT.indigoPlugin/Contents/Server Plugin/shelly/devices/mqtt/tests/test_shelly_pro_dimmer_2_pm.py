from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_pro_dimmer_2_pm import ShellyProDimmer2PM


class TestShellyProDimmer2PM:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyProDimmer2PM.display_name == "Shelly Pro Dimmer 2 PM"

    def test_is_shelly_mqtt(self):
        """MQTT message handling and BLU gateway support come from ShellyMQTT"""
        assert issubclass(ShellyProDimmer2PM, ShellyMQTT)

    def test_plugin_props(self):
        """The device itself has no on state or sensor value; its components do"""
        assert ShellyProDimmer2PM.plugin_props() == {
            "SupportsStatusRequest": True,
            "SupportsOnState": False,
            "SupportsSensorValue": False,
        }
