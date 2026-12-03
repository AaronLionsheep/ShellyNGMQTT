import pytest
from shelly.devices.mqtt.shelly_1l import Shelly1LGen3, Shelly1LGen4


@pytest.mark.parametrize(
    "cls, name, type_id, generation, models",
    [
        (Shelly1LGen3, "Shelly 1L Gen3", "shelly-1l-gen3", 3, ("S3SW-0A1X1EUL",)),
        (Shelly1LGen4, "Shelly 1L Gen4", "shelly-1l-gen4", 4, ("S4SW-0A1X1EUL",)),
    ],
)
def test_metadata(cls, name, type_id, generation, models):
    """Each generation is its own product with Shelly's name, type ID, and model IDs so Indigo and the Shelly model ID both find it"""
    assert cls.display_name == name
    assert cls.indigo_type_id == type_id
    assert cls.generation == generation
    assert cls.models == models


@pytest.mark.parametrize("cls", [Shelly1LGen3, Shelly1LGen4])
def test_plugin_props(cls):
    """The 1L is a plain Wi-Fi main device with no on/off state or sensor value"""
    assert cls.plugin_props() == {
        "SupportsStatusRequest": True,
        "SupportsOnState": False,
        "SupportsSensorValue": False,
    }
