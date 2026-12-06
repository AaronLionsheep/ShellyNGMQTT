import pytest
from shelly.devices.catalog import DEVICE_CLASSES
from shelly.devices.mqtt.shelly_1 import (
    Shelly1Gen3,
    Shelly1Gen4,
    ShellyPlus1,
    _Shelly1Base,
)
from shelly.devices.registry import DeviceRegistry

NEW_GENERATIONS = [
    (Shelly1Gen3, "Shelly 1 Gen3", "shelly-1-gen3", 3, "S3SW-001X16EU"),
    (Shelly1Gen4, "Shelly 1 Gen4", "shelly-1-gen4", 4, "S4SW-001X16EU"),
]


@pytest.mark.parametrize(
    "model_class, display_name, type_id, generation, model", NEW_GENERATIONS
)
class TestNewGenerations:
    def test_display_name(self, model_class, display_name, type_id, generation, model):
        """Display name matches the Devices.xml label used for the device model"""
        assert model_class.display_name == display_name

    def test_shares_plus_1_components(
        self, model_class, display_name, type_id, generation, model
    ):
        """Newer generations have the same switch and input as the Plus 1, so they reuse its setup"""
        assert issubclass(model_class, _Shelly1Base)
        assert model_class.__init__ is ShellyPlus1.__init__

    def test_no_power_metering(
        self, model_class, display_name, type_id, generation, model
    ):
        """Like the Plus 1, the non-PM Shelly 1 has no power meter in any generation"""
        assert model_class.power_metering is False

    def test_found_by_model(
        self, model_class, display_name, type_id, generation, model
    ):
        """The model ID from Shelly.GetDeviceInfo maps to this generation's class"""
        registry = DeviceRegistry(DEVICE_CLASSES)

        assert registry.for_model(model) is model_class
        assert registry.for_type_id(type_id) is model_class
        assert model_class.generation == generation
