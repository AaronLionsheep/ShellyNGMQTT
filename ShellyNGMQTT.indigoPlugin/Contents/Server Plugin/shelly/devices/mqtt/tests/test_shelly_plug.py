import pytest
from shelly.components.system.plugs_ui import PlugsUI
from shelly.devices.mqtt.shelly_plug import (
    ShellyOutdoorPlugSGen3,
    ShellyPlugCNGen3,
    ShellyPlugMGen3,
    ShellyPlugSGen3,
    ShellyPlusPlugS,
)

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
