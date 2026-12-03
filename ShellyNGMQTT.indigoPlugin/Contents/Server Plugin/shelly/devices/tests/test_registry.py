import pytest
from shelly.devices.registry import DeviceRegistry


class FakeGen2:
    indigo_type_id = "fake-gen2"
    generation = 2
    models = ("FAKE-002", "FAKE-002-UL")


class FakeGen3:
    indigo_type_id = "fake-gen3"
    generation = 3
    models = ("FAKE-003",)


class FakeBLU:
    indigo_type_id = "fake-blu"
    generation = None
    models = ()


class TestLookups:
    def test_for_type_id(self):
        """Device startup finds the class from the Indigo device type ID"""
        registry = DeviceRegistry([FakeGen2, FakeGen3])

        assert registry.for_type_id("fake-gen2") is FakeGen2
        assert registry.for_type_id("fake-gen3") is FakeGen3

    def test_for_model(self):
        """Every model ID a class claims, including regional variants, maps back to it"""
        registry = DeviceRegistry([FakeGen2, FakeGen3])

        assert registry.for_model("FAKE-002") is FakeGen2
        assert registry.for_model("FAKE-002-UL") is FakeGen2
        assert registry.for_model("FAKE-003") is FakeGen3

    def test_unknown_lookups(self):
        """Component device types and unknown models aren't errors, they just have no class"""
        registry = DeviceRegistry([FakeGen2])

        assert registry.for_type_id("component-switch") is None
        assert registry.for_model("S9SW-001X16EU") is None

    def test_type_ids(self):
        """type_ids() lists every registered type so Devices.xml can be checked against it"""
        assert DeviceRegistry([FakeGen2, FakeBLU]).type_ids() == {
            "fake-gen2",
            "fake-blu",
        }

    def test_class_without_models(self):
        """BLU classes have no Shelly model IDs but are still found by type ID"""
        registry = DeviceRegistry([FakeBLU])

        assert registry.for_type_id("fake-blu") is FakeBLU

    def test_empty(self):
        """An empty registry answers every lookup with None"""
        registry = DeviceRegistry([])

        assert registry.type_ids() == set()
        assert registry.for_type_id("fake-gen2") is None


class TestValidation:
    def test_missing_type_id(self):
        """A family base class registered by mistake has no type ID, so it's rejected"""

        class FamilyBase:
            indigo_type_id = None
            models = ()

        with pytest.raises(TypeError, match="FamilyBase"):
            DeviceRegistry([FamilyBase])

    def test_duplicate_type_id(self):
        """Two classes for one Indigo type would make startup pick one silently"""

        class Copy(FakeGen2):
            models = ("FAKE-COPY",)

        with pytest.raises(ValueError, match="fake-gen2"):
            DeviceRegistry([FakeGen2, Copy])

    def test_duplicate_model(self):
        """A subclass that forgets to override models would claim its parent's model IDs"""

        class Gen3Copy(FakeGen2):
            indigo_type_id = "fake-gen3-copy"

        with pytest.raises(ValueError, match="FAKE-002"):
            DeviceRegistry([FakeGen2, Gen3Copy])
