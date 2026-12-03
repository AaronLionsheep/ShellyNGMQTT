from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_pro_dimmer_1_pm import ShellyProDimmer1PM


class TestShellyProDimmer1PM:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyProDimmer1PM.display_name == "Shelly Pro Dimmer 1 PM"

    def test_is_shelly_mqtt(self):
        """Wi-Fi and Ethernet MQTT handling is inherited from ShellyMQTT"""
        assert issubclass(ShellyProDimmer1PM, ShellyMQTT)
