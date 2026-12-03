from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_pro_dual_cover_pm import ShellyProDualCoverPM


class TestShellyProDualCoverPM:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyProDualCoverPM.display_name == "Shelly Pro Dual Cover PM"

    def test_is_shelly_mqtt(self):
        """MQTT messages and RPC handling are routed to ShellyMQTT subclasses"""
        assert issubclass(ShellyProDualCoverPM, ShellyMQTT)

    def test_no_cover_profile(self):
        """The covers are fixed, so the device profile menu is never offered"""
        assert ShellyProDualCoverPM.supports_cover_profile is False
