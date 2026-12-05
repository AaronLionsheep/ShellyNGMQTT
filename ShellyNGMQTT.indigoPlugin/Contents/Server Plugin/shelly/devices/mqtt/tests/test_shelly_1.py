from shelly.devices.catalog import DEVICE_CLASSES
from shelly.devices.mqtt.shelly_1 import Shelly1Gen3, ShellyPlus1, _Shelly1Base
from shelly.devices.registry import DeviceRegistry


class TestShelly1Gen3:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert Shelly1Gen3.display_name == "Shelly 1 Gen3"

    def test_shares_plus_1_components(self):
        """The Gen3 has the same switch and input as the Plus 1, so it reuses its setup"""
        assert issubclass(Shelly1Gen3, _Shelly1Base)
        assert Shelly1Gen3.__init__ is ShellyPlus1.__init__

    def test_no_power_metering(self):
        """Like the Plus 1, the Shelly 1 Gen3 has no power meter"""
        assert Shelly1Gen3.power_metering is False

    def test_found_by_model(self):
        """The model ID from Shelly.GetDeviceInfo maps to the Gen3 class, not the Plus 1"""
        registry = DeviceRegistry(DEVICE_CLASSES)

        assert registry.for_model("S3SW-001X16EU") is Shelly1Gen3
        assert registry.for_type_id("shelly-1-gen3") is Shelly1Gen3
        assert Shelly1Gen3.generation == 3
