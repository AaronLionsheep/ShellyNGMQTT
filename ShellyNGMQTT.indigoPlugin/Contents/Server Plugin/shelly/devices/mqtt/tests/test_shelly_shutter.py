from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_shutter import ShellyShutterGen3


class TestShellyShutterGen3:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyShutterGen3.display_name == "Shelly Shutter Gen3"

    def test_is_shelly_mqtt(self):
        """MQTT messages and RPC handling are routed to ShellyMQTT subclasses"""
        assert issubclass(ShellyShutterGen3, ShellyMQTT)

    def test_generation_and_models(self):
        """The Shutter is a Gen3 device and is matched by its Shelly model ID"""
        assert ShellyShutterGen3.generation == 3
        assert ShellyShutterGen3.models == ("S3SH-0A2P4EU",)

    def test_no_cover_profile(self):
        """The cover is fixed, so the device profile menu is never offered"""
        assert ShellyShutterGen3.supports_cover_profile is False
