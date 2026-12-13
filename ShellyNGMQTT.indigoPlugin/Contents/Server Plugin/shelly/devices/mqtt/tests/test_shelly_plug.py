import pytest
from shelly.components.system.plugs_ui import PlugsUI
from shelly.devices.catalog import DEVICE_CLASSES
from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_plug import (
    ShellyOutdoorPlugSGen3,
    ShellyPlugCNGen3,
    ShellyPlugMGen3,
    ShellyPlugSGen3,
    ShellyPlugUSGen4,
    ShellyPlusPlugS,
)
from shelly.devices.registry import DeviceRegistry

GEN3_PLUGS = [
    (
        ShellyPlugSGen3,
        "Shelly Plug S Gen3",
        "shelly-plug-s-gen3",
        ("S3PL-00112EU",),
        PlugsUI,
    ),
    (
        ShellyPlugMGen3,
        "Shelly Plug M Gen3",
        "shelly-plug-m-gen3",
        ("S3PL-30110EU",),
        PlugsUI,
    ),
    (
        ShellyOutdoorPlugSGen3,
        "Shelly Outdoor Plug S Gen3",
        "shelly-outdoor-plug-s-gen3",
        ("S3PL-20112EU",),
        PlugsUI,
    ),
    (
        ShellyPlugCNGen3,
        "Shelly Plug CN Gen3",
        "shelly-plug-cn-gen3",
        ("S3PL-00110CN",),
        None,
    ),
]


@pytest.mark.parametrize("cls,display_name,type_id,models,ui_component", GEN3_PLUGS)
def test_gen3_plug_metadata(cls, display_name, type_id, models, ui_component):
    """Each Gen3 plug claims its own name, type ID, model IDs, and LED settings component so devices match the class"""
    assert cls.display_name == display_name
    assert cls.indigo_type_id == type_id
    assert cls.generation == 3
    assert cls.models == models
    assert cls.ui_component is ui_component


@pytest.mark.parametrize("cls", [row[0] for row in GEN3_PLUGS])
def test_gen3_plug_props_match_plus_plug_s(cls):
    """The Gen3 plugs share the metered plug base, so their props match the Plus Plug S"""
    assert cls.plugin_props() == ShellyPlusPlugS.plugin_props()


class TestShellyPlugUSGen4:
    def test_display_name(self):
        """Display name matches the Devices.xml name used for the device type"""
        assert ShellyPlugUSGen4.display_name == "Shelly Plug US Gen4"

    def test_is_shelly_mqtt(self):
        """MQTT messages and RPC handling are routed to ShellyMQTT subclasses"""
        assert issubclass(ShellyPlugUSGen4, ShellyMQTT)

    def test_generation_and_models(self):
        """The plug is a Gen4 device and is matched by its Shelly model ID"""
        assert ShellyPlugUSGen4.generation == 4
        assert ShellyPlugUSGen4.models == ("S4PL-00116US",)

    def test_indigo_type_id(self):
        """The device type ID is the one declared in Devices.xml"""
        assert ShellyPlugUSGen4.indigo_type_id == "shelly-plug-us-gen4"

    def test_has_plugs_ui(self):
        """The plug has LED and button settings, so it gets the plug settings component"""
        assert ShellyPlugUSGen4.ui_component is PlugsUI

    def test_in_catalog_and_registry(self):
        """The plug is offered by the plugin and found by type ID and model ID"""
        registry = DeviceRegistry(DEVICE_CLASSES)
        assert ShellyPlugUSGen4 in DEVICE_CLASSES
        assert registry.for_type_id("shelly-plug-us-gen4") is ShellyPlugUSGen4
        assert registry.for_model("S4PL-00116US") is ShellyPlugUSGen4


def test_plug_restarts_for_led_color_control():
    """Changing LED Color Control restarts the plug, which creates or leaves out the Status LED device"""
    assert ShellyPlugUSGen4.restart_props() == [
        *ShellyMQTT.restart_props(),
        PlugsUI.led_prop,
    ]
