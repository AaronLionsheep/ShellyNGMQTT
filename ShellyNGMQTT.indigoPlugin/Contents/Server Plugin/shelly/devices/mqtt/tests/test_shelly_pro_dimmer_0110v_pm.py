from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_pro_dimmer_0110v_pm import ShellyProDimmer0110VPM


class TestShellyProDimmer0110VPM:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyProDimmer0110VPM.display_name == "Shelly Pro Dimmer 0/1-10V PM"

    def test_is_shelly_mqtt(self):
        """MQTT messages are routed to ShellyMQTT subclasses"""
        assert issubclass(ShellyProDimmer0110VPM, ShellyMQTT)

    def test_plugin_props(self):
        """The main device hides the on/off state and sensor value it doesn't have"""
        assert ShellyProDimmer0110VPM.plugin_props() == {
            "SupportsStatusRequest": True,
            "SupportsOnState": False,
            "SupportsSensorValue": False,
        }
