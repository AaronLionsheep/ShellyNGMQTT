import pytest
from shelly.devices.mqtt.shelly_i4 import ShellyI4Gen3, ShellyI4Gen4, ShellyPlusI4


@pytest.mark.parametrize(
    "cls, display_name, type_id, generation, models",
    [
        (ShellyI4Gen3, "Shelly I4 Gen3", "shelly-i4-gen3", 3, ("S3SN-0024X",)),
        (ShellyI4Gen4, "Shelly I4 Gen4", "shelly-i4-gen4", 4, ("S4SN-0A24X",)),
    ],
)
def test_metadata(cls, display_name, type_id, generation, models):
    """Each I4 generation has its own name, type ID, generation and model IDs so the registry finds it"""
    assert cls.display_name == display_name
    assert cls.indigo_type_id == type_id
    assert cls.generation == generation
    assert cls.models == models


@pytest.mark.parametrize("cls", [ShellyPlusI4, ShellyI4Gen3, ShellyI4Gen4])
def test_plugin_props(cls):
    """The I4 is a plain Wi-Fi main device with no on/off state or sensor value"""
    assert cls.plugin_props() == {
        "SupportsStatusRequest": True,
        "SupportsOnState": False,
        "SupportsSensorValue": False,
    }
