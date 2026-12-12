import pytest
from shelly.components.component import Component
from shelly.components.functional.cover import Cover
from shelly.components.functional.humidity import Humidity
from shelly.components.functional.input import Input
from shelly.components.functional.light import Light
from shelly.components.functional.pm1 import PM1
from shelly.components.functional.switch import Switch
from shelly.components.functional.temperature import Temperature


@pytest.mark.parametrize(
    ("component_class", "method"),
    [
        (Switch, "Switch.ResetCounters"),
        (Light, "Light.ResetCounters"),
        (Cover, "Cover.ResetCounters"),
        (PM1, "PM1.ResetCounters"),
    ],
)
def test_reset_counters_rpc_resets_active_energy(component_class, method):
    """Metering components reset only the aenergy counter behind accumEnergyTotal, using their own namespace"""
    assert component_class.reset_counters_rpc(2) == (
        method,
        {"id": 2, "type": ["aenergy"]},
    )


@pytest.mark.parametrize("component_class", [Component, Input, Temperature, Humidity])
def test_reset_counters_rpc_none_without_energy_counter(component_class):
    """Components with no energy counter build no RPC, so the caller can warn instead"""
    assert component_class.reset_counters_rpc(0) is None
