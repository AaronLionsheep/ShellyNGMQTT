import pytest
from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_2_pm import (
    Shelly2PMGen3,
    Shelly2PMGen4,
    ShellyPlus2PM,
    _Shelly2PMBase,
)

GEN3_GEN4 = [
    (Shelly2PMGen3, "Shelly 2PM Gen3", "shelly-2pm-gen3", 3, ("S3SW-002P16EU",)),
    (Shelly2PMGen4, "Shelly 2PM Gen4", "shelly-2pm-gen4", 4, ("S4SW-002P16EU",)),
]


@pytest.mark.parametrize("cls,name,type_id,generation,models", GEN3_GEN4)
class TestShelly2PMGen3Gen4:
    def test_metadata(self, cls, name, type_id, generation, models):
        """Display name, type ID, generation, and model IDs match Devices.xml and the Shelly KB"""
        assert cls.display_name == name
        assert cls.indigo_type_id == type_id
        assert cls.generation == generation
        assert cls.models == models

    def test_is_shelly_mqtt(self, cls, name, type_id, generation, models):
        """MQTT messages and RPC handling are routed to ShellyMQTT subclasses"""
        assert issubclass(cls, ShellyMQTT)

    def test_shares_2_pm_family(self, cls, name, type_id, generation, models):
        """Gen3 and Gen4 reuse the 2 PM components, including the switch and cover profiles"""
        assert issubclass(cls, _Shelly2PMBase)
        assert cls.supports_cover_profile is True


def test_models_do_not_overlap_plus_2_pm():
    """Each model ID belongs to exactly one product so lookup by model ID is unambiguous"""
    ids = [m for c in (ShellyPlus2PM, Shelly2PMGen3, Shelly2PMGen4) for m in c.models]
    assert len(ids) == len(set(ids))
