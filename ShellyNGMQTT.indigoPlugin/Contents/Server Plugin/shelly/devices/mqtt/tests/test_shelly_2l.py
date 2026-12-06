import pytest
from shelly.devices.mqtt.shelly_2l import Shelly2LGen3, Shelly2LGen4


@pytest.mark.parametrize(
    "cls, display_name, type_id, generation, models",
    [
        (Shelly2LGen3, "Shelly 2L Gen3", "shelly-2l-gen3", 3, ("S3SW-0A2X4EUL",)),
        (Shelly2LGen4, "Shelly 2L Gen4", "shelly-2l-gen4", 4, ("S4SW-0A2X4EUL",)),
    ],
)
def test_metadata(cls, display_name, type_id, generation, models):
    """Each generation has its own name, type ID, generation, and model ID so it is found by the registry"""
    assert cls.display_name == display_name
    assert cls.indigo_type_id == type_id
    assert cls.generation == generation
    assert cls.models == models


@pytest.mark.parametrize("cls", [Shelly2LGen3, Shelly2LGen4])
def test_plugin_props(cls):
    """The 2L is a plain Wi-Fi main device with no on/off state or sensor value"""
    assert cls.plugin_props() == {
        "SupportsStatusRequest": True,
        "SupportsOnState": False,
        "SupportsSensorValue": False,
    }
