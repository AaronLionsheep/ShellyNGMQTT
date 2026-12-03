import ast
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from shelly.devices.base import ShellyMQTT
from shelly.devices.catalog import DEVICE_CLASSES
from shelly.devices.registry import DeviceRegistry
from shelly.devices.shelly_2_pm import _Shelly2PMBase
from shelly.devices.shelly_ht import _ShellyHTBase

DEVICES_DIR = Path(__file__).resolve().parents[1]
DEVICES_XML = DEVICES_DIR.parents[1] / "Devices.xml"

MQTT_CLASSES = [cls for cls in DEVICE_CLASSES if issubclass(cls, ShellyMQTT)]


def relative_imports(path):
    """The sibling modules a devices/ module imports with `from .x import ...`."""
    tree = ast.parse(path.read_text())
    return {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.level == 1
    }


class TestCatalog:
    def test_registry_builds(self):
        """Every class sets a unique type ID and unique model IDs"""
        DeviceRegistry(DEVICE_CLASSES)

    def test_matches_devices_xml(self):
        """A class missing from DEVICE_CLASSES or a type missing from Devices.xml can't be started"""
        device_types = {
            device.get("id")
            for device in ET.parse(DEVICES_XML).getroot().iter("Device")
            if not device.get("id").startswith("component-")
        }

        assert device_types == DeviceRegistry(DEVICE_CLASSES).type_ids()

    def test_no_family_bases(self):
        """Family bases only share component setup and must never be offered as a model"""
        assert not [cls for cls in DEVICE_CLASSES if cls.__name__.startswith("_")]

    @pytest.mark.parametrize("model_class", MQTT_CLASSES)
    def test_mqtt_classes_set_generation_and_models(self, model_class):
        """Wi-Fi/Ethernet models declare their generation and model IDs for model lookup"""
        assert model_class.generation in (2, 3, 4)
        assert model_class.models
        # Shelly model IDs are upper case, so a typo'd lower case ID would never match
        assert all(model == model.upper() for model in model_class.models)


class TestImportDirection:
    def test_registry_imports_nothing(self):
        """The registry is tested with fake classes, so it must not load any device module"""
        assert relative_imports(DEVICES_DIR / "registry.py") == set()

    def test_base_imports_only_shelly(self):
        """Every device module imports base, so base importing a device module would be circular"""
        assert relative_imports(DEVICES_DIR / "base.py") == {"shelly"}

    @pytest.mark.parametrize(
        "path",
        [p for p in DEVICES_DIR.glob("*.py") if p.name != "catalog.py"],
        ids=lambda p: p.name,
    )
    def test_only_catalog_imports_device_list(self, path):
        """Device modules never import the catalog, so importing one family doesn't load them all"""
        assert "catalog" not in relative_imports(path)


class TestFamilies:
    @pytest.mark.parametrize(
        "model_class", [c for c in DEVICE_CLASSES if issubclass(c, _Shelly2PMBase)]
    )
    def test_2_pm_offers_cover_profile(self, model_class):
        """Every 2 PM generation can run as a cover, so each offers the cover profile (#173)"""
        assert model_class.supports_cover_profile is True

    @pytest.mark.parametrize(
        "model_class", [c for c in DEVICE_CLASSES if hasattr(c, "power_metering")]
    )
    def test_power_metering_matches_name(self, model_class):
        """Families shared by PM and non-PM models meter power exactly on the PM models"""
        assert model_class.power_metering == ("PM" in model_class.display_name.split())

    @pytest.mark.parametrize(
        "model_class", [c for c in DEVICE_CLASSES if issubclass(c, _ShellyHTBase)]
    )
    def test_ht_sleeps(self, model_class):
        """Every H&T generation sleeps between readings, so it can't answer status requests"""
        props = model_class.plugin_props()

        assert props["SupportsStatusRequest"] is False
        assert props["SupportsBatteryLevel"] is True
