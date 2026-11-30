from shelly.devices.shelly_mqtt import ShellyMQTT
from shelly.devices.shelly_plus_0_10v_dimmer import ShellyPlus010VDimmer


class TestShellyPlus010VDimmer:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyPlus010VDimmer.display_name == "Shelly Plus 0-10V Dimmer"

    def test_is_shelly_mqtt(self):
        """MQTT message handling is routed to ShellyMQTT subclasses"""
        assert issubclass(ShellyPlus010VDimmer, ShellyMQTT)
