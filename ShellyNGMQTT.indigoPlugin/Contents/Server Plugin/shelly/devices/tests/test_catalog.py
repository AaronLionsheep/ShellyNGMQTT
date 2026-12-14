import ast
import os
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from shelly.devices.catalog import DEVICE_CLASSES
from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_2_pm import _Shelly2PMBase
from shelly.devices.mqtt.shelly_ht import _ShellyHTBase
from shelly.devices.registry import DeviceRegistry

DEVICES_DIR = Path(__file__).resolve().parents[1]
PLUGIN_DIR = DEVICES_DIR.parents[1]
DEVICES_XML = PLUGIN_DIR / "Devices.xml"

MQTT_CLASSES = [cls for cls in DEVICE_CLASSES if issubclass(cls, ShellyMQTT)]


def relative_imports(path, level=1):
    """The modules a devices/ module imports with `from .x import ...` (one dot per level)."""
    tree = ast.parse(path.read_text())
    return {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.level == level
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
            if not device.get("id").startswith(("component-", "computed-"))
        }

        assert device_types == DeviceRegistry(DEVICE_CLASSES).type_ids()

    def test_template_files_exist(self):
        """A template name in the wrong case only loads on a case-insensitive disk"""
        for node in ET.parse(DEVICES_XML).getroot().iter("Template"):
            path = PLUGIN_DIR / node.get("file")

            assert path.is_file(), (
                f"Devices.xml points at {node.get('file')}, "
                f"but {path.parent.name}/ has {path.name!r} under another name"
            )
            # is_file() is case-insensitive on macOS; the listing is not
            assert path.name in os.listdir(path.parent)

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

    def test_base_imports_no_device_module(self):
        """Every device module imports base, so base importing a device module would be circular"""
        assert relative_imports(DEVICES_DIR / "base.py") == set()

    def test_mqtt_base_imports_no_model(self):
        """Every MQTT model imports mqtt/base, so it importing a model would be circular"""
        assert relative_imports(DEVICES_DIR / "mqtt" / "base.py") == set()

    def test_blu_base_imports_only_bthome(self):
        """Every BLU model imports blu/base, so it importing a model would be circular"""
        assert relative_imports(DEVICES_DIR / "blu" / "base.py") == {"bthome"}

    def test_bthome_imports_nothing(self):
        """blu/base imports bthome, so bthome importing a device module would be circular"""
        path = DEVICES_DIR / "blu" / "bthome.py"
        assert relative_imports(path) | relative_imports(path, level=2) == set()

    @pytest.mark.parametrize(
        "path",
        [
            p
            for p in DEVICES_DIR.rglob("*.py")
            if p.name != "catalog.py"
            and "tests" not in p.relative_to(DEVICES_DIR).parts
        ],
        ids=lambda p: str(p.relative_to(DEVICES_DIR)),
    )
    def test_only_catalog_imports_device_list(self, path):
        """Device modules never import the catalog, so importing one family doesn't load them all"""
        assert "catalog" not in relative_imports(path) | relative_imports(path, level=2)


class TestFamilies:
    @pytest.mark.parametrize(
        "model_class", [c for c in DEVICE_CLASSES if issubclass(c, _Shelly2PMBase)]
    )
    def test_2_pm_offers_cover_profile(self, model_class):
        """Every 2 PM generation can run as a cover, so each offers the cover profile (#173)"""
        assert model_class.supports_cover_profile is True

    @pytest.mark.parametrize(
        "model_class",
        [
            c
            for c in DEVICE_CLASSES
            if hasattr(c, "power_metering")
            and c.display_name
            not in ("Shelly Dimmer Gen3", "Shelly Dimmer Gen4", "Shelly Dimmer Gen4 US")
        ],
    )
    def test_power_metering_matches_name(self, model_class):
        """Families shared by PM and non-PM models meter power exactly on the PM models (the neutral-wired Gen3/Gen4 dimmers are exempt because they meter without PM in the name)"""
        assert model_class.power_metering == ("PM" in model_class.display_name)

    @pytest.mark.parametrize(
        "model_class", [c for c in DEVICE_CLASSES if issubclass(c, _ShellyHTBase)]
    )
    def test_ht_sleeps(self, model_class):
        """Every H&T generation sleeps between readings, so it can't answer status requests"""
        props = model_class.plugin_props()

        assert props["SupportsStatusRequest"] is False
        assert props["SupportsBatteryLevel"] is True
