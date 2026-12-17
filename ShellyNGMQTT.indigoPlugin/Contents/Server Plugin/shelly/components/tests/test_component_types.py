import pytest
from shelly.components.functional.cover import Cover
from shelly.components.functional.humidity import Humidity
from shelly.components.functional.illuminance import Illuminance
from shelly.components.functional.input import Input
from shelly.components.functional.light import Light
from shelly.components.functional.pm1 import PM1
from shelly.components.functional.switch import Switch
from shelly.components.functional.temperature import Temperature
from shelly.components.system.ble import BLE
from shelly.components.system.device_power import DevicePower
from shelly.components.system.ethernet import Ethernet
from shelly.components.system.ht_ui import HT_UI
from shelly.components.system.mqtt import MQTT
from shelly.components.system.plugs_ui import PlugPMUI, PlugsUI, PlugUKUI
from shelly.components.system.script import Script
from shelly.components.system.system import System
from shelly.components.system.wifi import WiFi

# Computed components have no Shelly component, so they have no type to check
SHELLY_TYPES = [
    (Switch, "switch"),
    (Light, "light"),
    (Cover, "cover"),
    (Input, "input"),
    (Temperature, "temperature"),
    (Humidity, "humidity"),
    (Illuminance, "illuminance"),
    (PM1, "pm1"),
    (System, "sys"),
    (WiFi, "wifi"),
    (Ethernet, "eth"),
    (BLE, "ble"),
    (MQTT, "mqtt"),
    (Script, "script"),
    (DevicePower, "devicepower"),
    (HT_UI, "ht_ui"),
    (PlugsUI, "plugs_ui"),
    (PlugUKUI, "pluguk_ui"),
    (PlugPMUI, "plugpm_ui"),
]


@pytest.mark.parametrize(
    ("component_class", "shelly_type"),
    SHELLY_TYPES,
    ids=lambda v: getattr(v, "__name__", v),
)
def test_component_type_is_shelly_type(component_class, shelly_type):
    """Status notifications are routed by Shelly's component type, so a mismatched component_type silently drops them"""
    assert component_class.component_type == shelly_type
