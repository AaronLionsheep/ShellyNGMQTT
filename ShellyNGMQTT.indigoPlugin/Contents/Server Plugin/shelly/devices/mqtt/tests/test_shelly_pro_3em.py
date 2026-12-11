from shelly.devices.mqtt.base import ShellyMQTT
from shelly.devices.mqtt.shelly_pro_3em import ShellyPro3EM


def test_display_name():
    """The display name must match the Devices.xml name so the model is found"""
    assert ShellyPro3EM.display_name == "Shelly Pro 3EM"


def test_indigo_type_id():
    """The Indigo type ID is the slug of the display name and can't change once released"""
    assert ShellyPro3EM.indigo_type_id == "shelly-pro-3em"


def test_models():
    """Both the documented model ID and the 63 A variant ID reported by real hardware must be claimed"""
    assert ShellyPro3EM.models == ("SPEM-003CEBEU", "SPEM-003CEBEU63")
    assert ShellyPro3EM.generation == 2


def test_plugin_props_match_base():
    """The main device shows no on/off state and no sensor value, like the other Wi-Fi and Ethernet models"""
    assert ShellyPro3EM.plugin_props() == ShellyMQTT.plugin_props()
