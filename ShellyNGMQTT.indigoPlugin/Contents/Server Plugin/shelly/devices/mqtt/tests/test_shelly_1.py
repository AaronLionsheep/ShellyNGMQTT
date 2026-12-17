import pytest
from shelly.devices.catalog import DEVICE_CLASSES
from shelly.devices.mqtt.shelly_1 import (
    Shelly1Gen3,
    Shelly1Gen4,
    Shelly1MiniGen3,
    Shelly1MiniGen4,
    Shelly1PMGen3,
    Shelly1PMGen4,
    Shelly1PMMiniGen3,
    Shelly1PMMiniGen4,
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
        assert (
            model_class.component_specs.__func__ is ShellyPlus1.component_specs.__func__
        )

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


CASES = (
    (
        Shelly1MiniGen3,
        "Shelly 1 Mini Gen3",
        "shelly-1-mini-gen3",
        3,
        ("S3SW-001X8EU",),
        False,
    ),
    (Shelly1PMGen3, "Shelly 1PM Gen3", "shelly-1pm-gen3", 3, ("S3SW-001P16EU",), True),
    (
        Shelly1PMMiniGen3,
        "Shelly 1PM Mini Gen3",
        "shelly-1pm-mini-gen3",
        3,
        ("S3SW-001P8EU",),
        True,
    ),
    (
        Shelly1MiniGen4,
        "Shelly 1 Mini Gen4",
        "shelly-1-mini-gen4",
        4,
        ("S4SW-001X8EU",),
        False,
    ),
    (Shelly1PMGen4, "Shelly 1PM Gen4", "shelly-1pm-gen4", 4, ("S4SW-001P16EU",), True),
    (
        Shelly1PMMiniGen4,
        "Shelly 1PM Mini Gen4",
        "shelly-1pm-mini-gen4",
        4,
        ("S4SW-001P8EU",),
        True,
    ),
)


@pytest.mark.parametrize("cls,name,type_id,generation,models,metering", CASES)
def test_metadata(cls, name, type_id, generation, models, metering):
    """Each Gen3/Gen4 Shelly 1 product keeps its own name, type ID, model IDs, and metering flag"""
    assert cls.display_name == name
    assert cls.indigo_type_id == type_id
    assert cls.generation == generation
    assert cls.models == models
    assert bool(cls.power_metering) is metering
