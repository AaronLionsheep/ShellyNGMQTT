import pytest
from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_dimmer import (
    ShellyDimmer0110VPMGen3,
    ShellyDimmer0110VPMGen4,
    ShellyDimmerGen3,
    ShellyDimmerGen4,
    ShellyDimmerGen4US,
    ShellyPlus010VDimmer,
    _ShellyDimmerBase,
)

GEN3_GEN4 = (
    (
        ShellyDimmerGen3,
        "Shelly Dimmer Gen3",
        "shelly-dimmer-gen3",
        3,
        ("S3DM-0A101WWL",),
    ),
    (
        ShellyDimmer0110VPMGen3,
        "Shelly Dimmer 0/1-10V PM Gen3",
        "shelly-dimmer-0110v-pm-gen3",
        3,
        ("S3DM-0010WW",),
    ),
    (
        ShellyDimmerGen4,
        "Shelly Dimmer Gen4",
        "shelly-dimmer-gen4",
        4,
        ("S4DM-0A101WWL",),
    ),
    (
        ShellyDimmerGen4US,
        "Shelly Dimmer Gen4 US",
        "shelly-dimmer-gen4-us",
        4,
        ("S4DM-0A102US",),
    ),
    (
        ShellyDimmer0110VPMGen4,
        "Shelly Dimmer 0/1-10V PM Gen4",
        "shelly-dimmer-0110v-pm-gen4",
        4,
        ("S4DM-0010WW",),
    ),
)


class TestShellyPlus010VDimmer:
    def test_display_name(self):
        """Display name matches the Devices.xml label used for the device model"""
        assert ShellyPlus010VDimmer.display_name == "Shelly Plus 0-10V Dimmer"

    def test_is_shelly_mqtt(self):
        """MQTT message handling is routed to ShellyMQTT subclasses"""
        assert issubclass(ShellyPlus010VDimmer, ShellyMQTT)

    def test_no_power_metering(self):
        """The Plus 0-10V Dimmer doesn't measure power, so metering stays off by default"""
        assert ShellyPlus010VDimmer.power_metering is False


class TestShellyDimmerGen3Gen4:
    @pytest.mark.parametrize("cls,name,type_id,generation,models", GEN3_GEN4)
    def test_metadata(self, cls, name, type_id, generation, models):
        """Each dimmer has Shelly's product name, a slug type ID, its generation, and its model ID"""
        assert cls.display_name == name
        assert cls.indigo_type_id == type_id
        assert cls.generation == generation
        assert cls.models == models

    @pytest.mark.parametrize("cls", [row[0] for row in GEN3_GEN4])
    def test_shares_dimmer_base(self, cls):
        """Every Gen3/Gen4 dimmer reuses the shared dimmer components and MQTT handling"""
        assert issubclass(cls, _ShellyDimmerBase)
        assert issubclass(cls, ShellyMQTT)

    @pytest.mark.parametrize("cls", [row[0] for row in GEN3_GEN4])
    def test_power_metering(self, cls):
        """Gen3/Gen4 dimmers report power, so their light gets power meter support"""
        assert cls.power_metering is True
